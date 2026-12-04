#!/usr/bin/env python3
"""Chata Raspberry – brána hlídače na chatě.

Krok 1 (0.1):
  - hodiny: spouští hlídač na GitHubu přesně každých 10 minut (v :03, :13, …) – plánovač GitHubu je nepravidelný
  - měří data, která Raspberry spotřebuje (Wi‑Fi), po dnech a od 12. dne v měsíci (obnova tarifu M7000)
  - hlášení „zije|…“ do ntfy <téma>-pihb (hlídač ho čte → log a web)
  - samo se aktualizuje z repozitáře (pi/VERSION), když je nová verze
Krok 2 (0.2) – zásuvky a světla Tapo přímo v síti chaty:
  - najde zásuvky a světla Tapo (číslo / značka v první závorce jména: „(7) …“, „(S4) terasa“)
  - povely z webu a od hlídače přes prostředníka (Cloudflare, role „pi“) → hned provede a pošle skutečný stav
  - povely pro zásuvky od hlídače (ntfy <téma>-cmd, např. zásuvka 7 při nabíjení z generátoru)
  - světla podle rozvrhu od hlídače (ntfy <téma>-pis): zdání přítomnosti (4× za hodinu v náhodnou dobu) – přesně na čas,
    nečeká na běh hlídače; co udělalo, hlásí do <téma>-pie
  - 0.12: jiný odběr z generátoru (rozdíl generátor − River) se odečítá jako u hlídače
  - 0.11 (krok 3B): výkon River při nabíjení z generátoru řídí Raspberry samo (třída Pwr) – hlídač jen kontroluje
  - 0.10: Stop na webu → hned vypnout zásuvku 7
  - 0.9 (Petr: „zásuvka 7 nemá proud, dokud neběží motor – zapni ji hned, jak se přihlásí na Wi‑Fi, 25 s čekat nemusíme“):
    po Startu Raspberry každé 3 s zkouší zásuvku 7; jakmile je vidět (motor běží – naskočila a přihlásila se), zapne ji.
    Zmizí (motor stojí) → při dalším objevení zase zapne. EcoFlow (MQTT) k tomu není potřeba – zůstává pro etapu B.
  - 0.8 (krok 3, etapa A – zásuvka 7 podle motoru): po tlačítku Start (web → prostředník {"gen":"start"}) se Raspberry
    přihlásí do EcoFlow jako aplikace (MQTT, účet EcoFlow – ECOFLOW_EMAIL / ECOFLOW_PASSWORD) a sleduje generátor.
    Motor běží 25 s → zapne zásuvku 7 (motor startuje bez zátěže a ustálí se). Motor stojí 20 s → zásuvku 7 vypne
    (příští start zase bez zátěže). Konec: tlačítko Stop, nebo motor stojí 15 min. Sériové číslo generátoru a číslo
    zásuvky posílá hlídač v rozvrhu (ntfy -pis „gen“).
  - 0.7 (Petr: „jsem doma, ale terasa nic“ – telefon hlásí příjezd i 25 min předem): vítání zhasne až 20 min po pozdějším
    z (příjezd podle telefonu, plánovaný příchod z rozpisu), nejdéle 60 min po příjezdu
  - 0.6 (Petr: „graficky pro každou činnost, jestli ji udělalo nebo ne“): každá činnost (spuštění hlídače, povel z webu,
    zásuvka od hlídače, zdání přítomnosti, vítání, prostředník, hledání Tapo, aktualizace) jde jako záznam přes prostředníka
    („druh|čas|jméno|1/0|s“); když prostředník nejede, záznamy čekají ve frontě (max. 300)
  - 0.5: nová verze se hledá každou hodinu (dřív 6 h – GitHub navíc pár minut po změně vrací starou); po spuštění hlídače
    se stav hned uloží (po restartu ho nespustí podruhé)
  - 0.4: hlášení a záznamy světel přes prostředníka (ntfy má denní limit zpráv na adresu – sdílí ho s Flipem);
    ntfy jen záloha (nejvýš 1× za hodinu); nepovedené spuštění hlídače se v tu minutu neopakuje
  - 0.3 (Petr: „světla se mají rozsvítit podle příjezdu, ne podle času“): vítání podle polohy telefonu – zpráva „prijezd“
    z aplikace Chata poloha (ntfy <téma>-geo) za tmy hned rozsvítí terasu, po N min zhasne; po příjezdu konec zdání

Nastavení: /etc/chata-pi/conf (KEY=VALUE, práva 600): GH_TOKEN, NTFY_TOPIC, TAPO_EMAIL, TAPO_PASSWORD.
Adresu a klíč prostředníka posílá hlídač (ntfy <téma>-fc „rl“) – nic se nezadává.
Stav: /var/lib/chata-pi/state.json (ukládá se jen jednou za 10 min – šetří SD kartu).
"""
import base64
import hashlib
import json
import os
import random
import re
import socket
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

VER = "0.12"
REPO = "KptDundee/chata-hlidac"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/pi/"
CONF = "/etc/chata-pi/conf"
STATE = "/var/lib/chata-pi/state.json"
SELF = os.path.abspath(__file__)
IFACES = ("wlan0", "eth0", "usb0")

try:                                                    # krok 2 potřebuje dva balíčky (instaluje install.sh)
    from cryptography.hazmat.primitives import padding as _pad
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False
try:
    import websocket                                    # balíček websocket-client
    HAVE_WS = True
except ImportError:
    HAVE_WS = False
try:
    import paho.mqtt.client as mqtt                     # 0.8: EcoFlow jako aplikace (generátor)
    HAVE_MQTT = True
except ImportError:
    HAVE_MQTT = False

LOCK = threading.RLock()                                 # stav (st) sdílí víc vláken
EVQ = []                                                 # 0.6: záznamy činností čekající na prostředníka
RELAY = None


def ev(kind, ok, name="", dur=0):
    """Záznam činnosti pro hlídač (graf na webu): ok = True / False / None (nevím)."""
    msg = f"{kind}|{int(time.time())}|{str(name).replace('|', '/')}|{'' if ok is None else int(bool(ok))}|{int(dur)}"
    with LOCK:
        EVQ.append(msg)
        del EVQ[:-300]
    if RELAY:
        RELAY.flush()


def log(*a):
    print(datetime.now().strftime("%d. %m. %H:%M:%S"), *a, flush=True)


def conf():
    c = {}
    try:
        for ln in open(CONF):
            k, _, v = ln.strip().partition("=")
            if k and not k.startswith("#"):
                c[k.strip()] = v.strip()
    except OSError:
        pass
    return c


def load():
    try:
        return json.load(open(STATE))
    except (OSError, ValueError):
        return {}


def save(st):
    try:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        tmp = STATE + ".tmp"
        with LOCK:
            txt = json.dumps(st)
        with open(tmp, "w") as f:
            f.write(txt)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, STATE)
    except OSError as e:
        log("Uložení stavu:", e)


def http(url, data=None, headers=None, timeout=20):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def ntfy_post(topic, msg, title="pi"):
    try:
        http(f"https://ntfy.sh/{topic}", msg.encode(), {"Title": title, "Priority": "1", "Tags": "pi"})
        return True
    except Exception as e:
        log("ntfy", topic.rsplit("-", 1)[-1], type(e).__name__, str(e)[:100])
        return False


# ---------- data ----------
def net_bytes():
    rx = tx = 0
    try:
        for ln in open("/proc/net/dev").read().splitlines()[2:]:
            name, _, rest = ln.partition(":")
            if name.strip() in IFACES:
                f = rest.split()
                rx += int(f[0])
                tx += int(f[8])
    except OSError:
        pass
    return rx, tx


def period_key(now):
    """Datový tarif se obnovuje 12. den v měsíci → období „od 12.“."""
    y, m = now.year, now.month
    if now.day < 12:
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return f"{y}-{m:02d}-12"


def count_data(st, now):
    rx, tx = net_bytes()
    with LOCK:
        d = st.setdefault("net", {})
        lrx, ltx = d.get("lrx"), d.get("ltx")
        drx = rx - lrx if lrx is not None and rx >= lrx else (rx if lrx is not None else 0)   # po restartu od nuly
        dtx = tx - ltx if ltx is not None and tx >= ltx else (tx if ltx is not None else 0)
        d["lrx"], d["ltx"] = rx, tx
        dk, pk = now.strftime("%Y-%m-%d"), period_key(now)
        days = d.setdefault("days", {})
        day = days.setdefault(dk, [0, 0])
        day[0] += drx
        day[1] += dtx
        for k in sorted(days)[:-40]:
            days.pop(k, None)
        if d.get("pk") != pk:
            d["pk"], d["prx"], d["ptx"] = pk, 0, 0
        d["prx"] = d.get("prx", 0) + drx
        d["ptx"] = d.get("ptx", 0) + dtx


# ---------- hodiny ----------
def dispatch(c, st):
    tok = c.get("GH_TOKEN")
    if not tok:
        return
    body = json.dumps({"ref": "main", "inputs": {"test": "false", "wake": "false"}}).encode()
    st["disp_last"] = int(time.time())                 # i nepovedený pokus – v tu minutu už znovu ne
    try:
        s, _ = http(f"https://api.github.com/repos/{REPO}/actions/workflows/hlidac.yml/dispatches", body,
                    {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json", "User-Agent": "chata-pi"})
        st["disp_ok"] = st.get("disp_ok", 0) + 1
        st["disp_last"] = int(time.time())
        log("Hlídač spuštěn (HTTP", s, ")")
        ev("disp", True)
    except Exception as e:
        st["disp_fail"] = st.get("disp_fail", 0) + 1
        log("Spuštění hlídače se nepovedlo:", type(e).__name__, str(e)[:120])
        ev("disp", False, type(e).__name__)


# ---------- Tapo (protokol KLAP, jako Brána na Flipu) ----------
def _sha256(b):
    return hashlib.sha256(b).digest()


def _sha1(b):
    return hashlib.sha1(b).digest()


def auth_hash(user, pw):
    return _sha256(_sha1(user.encode()) + _sha1(pw.encode()))


class Klap:
    def __init__(self, host, email, pw):
        self.host = host
        self.hashes = [auth_hash(email, pw), auth_hash("", ""), auth_hash("test@tp-link.net", "test"),
                       auth_hash("kasa@tp-link.net", "kasaSetup")]
        self.cookie = None
        self.sess = None
        self.lock = threading.Lock()                    # s jedním zařízením mluví vždy jen jedno vlákno

    def _post(self, path, body, cookie=None, timeout=8):
        h = {"Content-Type": "application/octet-stream"}
        if cookie:
            h["Cookie"] = cookie
        req = urllib.request.Request(f"http://{self.host}{path}", data=body, headers=h, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                code, data, sc = r.status, r.read(), r.headers.get_all("Set-Cookie") or []
        except urllib.error.HTTPError as e:
            code, data, sc = e.code, e.read(), e.headers.get_all("Set-Cookie") or []
        ck = next((v.split(";", 1)[0] for v in sc if "TP_SESSIONID" in v), None)
        return code, data, ck or cookie

    def _handshake(self):
        local = os.urandom(16)
        code, body, ck = self._post("/app/handshake1", local, timeout=5)
        if code != 200 or len(body) < 48:
            raise IOError(f"handshake1 HTTP {code}")
        self.cookie = ck
        remote, server_hash = body[:16], body[16:48]
        auth = next((a for a in self.hashes if _sha256(local + remote + a) == server_hash), None)
        if auth is None:
            raise IOError("špatný e-mail nebo heslo k účtu Tapo")
        code, _, _ = self._post("/app/handshake2", _sha256(remote + local + auth), self.cookie)
        if code != 200:
            raise IOError(f"handshake2 HTTP {code}")
        full = _sha256(b"iv" + local + remote + auth)
        self.sess = {"key": _sha256(b"lsk" + local + remote + auth)[:16], "iv": full[:12],
                     "seq": struct.unpack(">i", full[28:32])[0], "sig": _sha256(b"ldk" + local + remote + auth)[:28]}

    def _enc(self, msg):
        s = self.sess
        s["seq"] = (s["seq"] + 1 + 2 ** 31) % 2 ** 32 - 2 ** 31
        sq = struct.pack(">i", s["seq"])
        p = _pad.PKCS7(128).padder()
        data = p.update(msg) + p.finalize()
        e = Cipher(algorithms.AES(s["key"]), modes.CBC(s["iv"] + sq)).encryptor()
        ct = e.update(data) + e.finalize()
        return _sha256(s["sig"] + sq + ct) + ct, s["seq"]

    def _dec(self, msg, seq):
        s = self.sess
        d = Cipher(algorithms.AES(s["key"]), modes.CBC(s["iv"] + struct.pack(">i", seq))).decryptor()
        data = d.update(msg[32:]) + d.finalize()
        u = _pad.PKCS7(128).unpadder()
        return u.update(data) + u.finalize()

    def call(self, method, params=None):
        with self.lock:
            for attempt in (0, 1):
                if self.sess is None:
                    self._handshake()
                req = {"method": method, "request_time_milis": int(time.time() * 1000)}
                if params is not None:
                    req["params"] = params
                payload, seq = self._enc(json.dumps(req).encode())
                code, body, _ = self._post(f"/app/request?seq={seq}", payload, self.cookie)
                if code in (401, 403) and attempt == 0:       # relace vypršela → nové přihlášení a ještě jednou
                    self.sess = None
                    continue
                if code != 200:
                    self.sess = None
                    raise IOError(f"HTTP {code}")
                return json.loads(self._dec(body, seq))


ID_RE = re.compile(r"^\s*\((\w{1,4})\)")


def dev_key(name):
    """Klíč zařízení z jména: značka v první závorce („(S4) terasa“ → „s4“, „(7) …“ → „7“), jinak celé jméno."""
    n = str(name or "").replace(" (TP)", "").strip()
    m = ID_RE.match(n)
    if not m:
        return n.lower()
    return m.group(1).lower().lstrip("0") or "0"


class Tapo:
    """Zařízení Tapo v síti chaty: klíč → {ip, name, model, lt, on}."""

    def __init__(self, st):
        self.st = st
        self.dev = dict(st.get("tapo") or {})
        self.klap = {}
        self.scan_t = 0
        self.lock = threading.Lock()

    def creds(self):
        c = conf()
        return c.get("TAPO_EMAIL", ""), c.get("TAPO_PASSWORD", "")

    def k(self, ip):
        e, p = self.creds()
        kl = self.klap.get(ip)
        if kl is None:
            kl = self.klap[ip] = Klap(ip, e, p)
        return kl

    @staticmethod
    def subnet():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("192.168.0.1", 80))                 # žádný paket se neposílá – jen zjistí vlastní adresu
            ip = s.getsockname()[0]
            s.close()
            return ip.rsplit(".", 1)[0] + "."
        except OSError:
            return "192.168.0."

    def probe(self, ip):
        try:
            with socket.create_connection((ip, 80), timeout=1.2):
                pass
        except OSError:
            return None
        try:
            r = self.k(ip).call("get_device_info").get("result") or {}
        except Exception:
            self.klap.pop(ip, None)
            return None
        nick = r.get("nickname") or ""
        try:
            nick = base64.b64decode(nick).decode()
        except Exception:
            pass
        if not nick:
            return None
        model = str(r.get("model") or "")
        return {"ip": ip, "name": nick, "model": model, "lt": model.upper().startswith("L"),
                "on": 1 if r.get("device_on") else 0 if "device_on" in r else None}

    def scan(self, why=""):
        """Projde síť chaty (port 80 → přihlášení → jméno). Trvá ~20 s, data mobilní sítě nestojí."""
        if not HAVE_CRYPTO or not self.creds()[0]:
            return
        with self.lock:
            pre = self.subnet()
            found = {}
            with ThreadPoolExecutor(32) as ex:
                for r in ex.map(self.probe, [pre + str(i) for i in range(2, 255)]):
                    if r:
                        found[dev_key(r["name"])] = r
            self.scan_t = time.time()
            if found:
                ch = sorted(k for k in found if (self.dev.get(k) or {}).get("ip") != found[k]["ip"])
                self.dev = found
                with LOCK:
                    self.st["tapo"] = found
                ev("scan", True, len(found))
                log(f"Tapo{(' (' + why + ')') if why else ''}: {len(found)} zařízení"
                    + (f", nové / jiná adresa: {', '.join(ch)}" if ch else ""))
            else:
                ev("scan", False, 0)
                log("Tapo: v síti", pre + "*", "nic nenalezeno")

    def find(self, name_or_id):
        k = dev_key(name_or_id)
        d = self.dev.get(k)
        if d is None and str(name_or_id).isdigit():         # starší povel: konec IP adresy („157“)
            d = next((x for x in self.dev.values() if x["ip"].endswith("." + str(name_or_id))), None)
        return d

    def set(self, name_or_id, on, why=""):
        """Zapne / vypne zařízení a vrátí skutečný stav (1/0) nebo None (nejde)."""
        d = self.find(name_or_id)
        if d is None and time.time() - self.scan_t > 60:
            self.scan("neznám " + str(name_or_id))
            d = self.find(name_or_id)
        if d is None:
            log(f"Tapo: „{name_or_id}“ neznám")
            return None
        for attempt in (0, 1):
            try:
                kl = self.k(d["ip"])
                r = kl.call("set_device_info", {"device_on": bool(on)})
                if r.get("error_code") != 0:
                    raise IOError(str(r)[:80])
                time.sleep(0.3)
                inf = kl.call("get_device_info").get("result") or {}
                d["on"] = 1 if inf.get("device_on") else 0
                log(f"{d['name']}: {'ZAPNUTO' if d['on'] else 'VYPNUTO'}" + (f" ({why})" if why else ""))
                return d["on"]
            except Exception as e:
                self.klap.pop(d["ip"], None)
                if attempt == 0 and time.time() - self.scan_t > 60:   # adresa se mohla změnit
                    self.scan("nejde " + d["name"])
                    d = self.find(name_or_id) or d
                    continue
                log(f"{d['name']}: povel nejde ({type(e).__name__} {str(e)[:80]})")
                return None

    def lights(self):
        return [{"n": d["name"], "ip": d["ip"].rsplit(".", 1)[-1], "on": d["on"]}
                for d in sorted(self.dev.values(), key=lambda x: x["name"]) if d.get("lt") and d.get("on") is not None]


# ---------- prostředník (Cloudflare) ----------
class Relay:
    def __init__(self, tapo):
        self.tapo = tapo
        self.cfg = ""                                       # „url|klíč“ od hlídače (ntfy -fc „rl“)
        self.ws = None
        self.open = False
        self.nconn = 0                                      # počet připojení (po připojení hned hlášení)
        self.wlock = threading.Lock()

    def send(self, obj):
        try:
            with self.wlock:
                if self.open and self.ws:
                    self.ws.send(json.dumps(obj))
                    return True
        except Exception:
            self.open = False
        return False

    def flush(self):
        """Odeslat čekající záznamy činností (po jednom; když to nejde, zůstanou ve frontě)."""
        while True:
            with LOCK:
                if not EVQ:
                    return
                m = EVQ[0]
            if not self.send({"pie": m}):
                return
            with LOCK:
                if EVQ and EVQ[0] == m:
                    EVQ.pop(0)

    def send_lights(self):
        return self.send({"t": int(time.time()), "lt": self.tapo.lights(), "src": "pi"})

    def command(self, m):
        n, on = m.get("n"), bool(m.get("on"))
        if time.time() - float(m.get("t") or 0) > 120:      # starý povel neplatí
            return
        r = self.tapo.set(n, on, "z webu")
        ev("web", r is not None and r == (1 if on else 0), f"{n} {'zap' if on else 'vyp'}")
        self.send_lights()

    def run(self):
        backoff = 5
        while True:
            cfg = self.cfg
            if not HAVE_WS or "|" not in cfg:
                time.sleep(30)
                continue
            u, k = cfg.split("|", 1)
            url = re.sub(r"^http", "ws", u) + "/ws?role=pi&k=" + urllib.parse.quote(k)
            try:
                ws = websocket.create_connection(url, timeout=20)
                ws.settimeout(70)
                with self.wlock:
                    self.ws, self.open = ws, True
                    self.nconn += 1
                log("Prostředník: připojeno")
                ev("rl", True)
                self.flush()
                backoff = 5
                last_ping = time.time()
                while self.cfg == cfg:
                    if time.time() - last_ping > 55:
                        with self.wlock:
                            ws.send("ping")
                        last_ping = time.time()
                    try:
                        ws.settimeout(max(1, 56 - (time.time() - last_ping)))
                        txt = ws.recv()
                    except websocket.WebSocketTimeoutException:
                        continue
                    if not txt:
                        raise IOError("spojení zavřeno")
                    if txt == "pong":
                        continue
                    try:
                        m = json.loads(txt)
                    except ValueError:
                        continue
                    if isinstance(m, dict) and "n" in m:
                        threading.Thread(target=self.command, args=(m,), daemon=True).start()
                    elif isinstance(m, dict) and m.get("gen") and GEN and time.time() - float(m.get("t") or 0) < 300:
                        GEN.cmd(str(m["gen"]))
            except Exception as e:
                if self.open:
                    log("Prostředník: spojení spadlo", type(e).__name__, str(e)[:80])
                    ev("rl", False, type(e).__name__)
            with self.wlock:
                self.open = False
                try:
                    if self.ws:
                        self.ws.close()
                except Exception:
                    pass
                self.ws = None
            time.sleep(backoff)
            backoff = min(backoff * 2, 300)


# ---------- povely a rozvrh od hlídače (ntfy) ----------
class Orders:
    """ntfy <téma>-cmd (zásuvky), <téma>-pis (rozvrh světel), <téma>-geo (poloha telefonu) – jedno trvalé spojení."""

    def __init__(self, st, tapo, relay):
        self.st, self.tapo, self.relay = st, tapo, relay
        self.lights = None                                  # Lights – příjezd podle polohy

    def topic(self):
        return conf().get("NTFY_TOPIC", "")

    def poll_latest(self, suffix):
        t = self.topic()
        if not t:
            return None
        try:
            _, b = http(f"https://ntfy.sh/{t}-{suffix}/json?poll=1&since=latest", timeout=20)
            last = None
            for ln in b.decode().splitlines():
                m = json.loads(ln)
                if m.get("event") == "message":
                    last = m
            return last
        except Exception as e:
            log("ntfy", suffix, type(e).__name__, str(e)[:80])
            return None

    def fc(self):
        """Adresa a klíč prostředníka od hlídače (stejná zpráva jako pro Flip)."""
        m = self.poll_latest("fc")
        try:
            rl = json.loads(m["message"]).get("rl") if m else None
        except (ValueError, KeyError):
            rl = None
        if rl and rl != self.relay.cfg:
            self.relay.cfg = rl
            log("Prostředník: adresa od hlídače")

    def handle(self, topic, msg, t=None):
        if topic.endswith("-geo"):
            m = str(msg or "").lower()
            if self.lights and time.time() - float(t or time.time()) < 10 * 60:
                if "prij" in m:
                    self.lights.arrive()
                elif "odj" in m:
                    with LOCK:
                        self.st["home_t"] = 0
            return
        try:
            o = json.loads(msg)
        except ValueError:
            return
        if topic.endswith("-cmd"):
            oid = int(o.get("id") or 0)
            with LOCK:
                if oid <= self.st.get("cmd_done", 0) or time.time() - oid > 3 * 3600:
                    return
                self.st["cmd_done"] = oid
            r = self.tapo.set(str(o.get("ip") or ""), bool(o.get("on")), o.get("why") or "povel hlídače")
            ev("cmd", r is not None and r == (1 if o.get("on") else 0), f"({o.get('ip')}) {'zap' if o.get('on') else 'vyp'}")
            self.relay.send_lights()
        elif topic.endswith("-pis"):
            with LOCK:
                if int(o.get("t") or 0) >= int((self.st.get("sched") or {}).get("t") or 0):
                    self.st["sched"] = o

    def run(self):
        m = self.poll_latest("pis")
        if m:
            self.handle(m.get("topic", "-pis"), m.get("message", ""))
        since = None
        while True:
            t = self.topic()
            if not t:
                time.sleep(60)
                continue
            try:
                req = urllib.request.Request(f"https://ntfy.sh/{t}-cmd,{t}-pis,{t}-geo/json" + (f"?since={since}" if since else ""))
                with urllib.request.urlopen(req, timeout=120) as r:
                    for ln in r:
                        m = json.loads(ln)
                        since = m.get("id") or since
                        if m.get("event") == "message":
                            self.handle(m.get("topic", ""), m.get("message", ""), m.get("time"))
            except Exception as e:
                if "timed out" not in str(e):
                    log("ntfy povely:", type(e).__name__, str(e)[:80])
                time.sleep(10)


# ---------- světla podle rozvrhu ----------
# ---------- generátor (EcoFlow jako aplikace, MQTT) ----------
EF_HOSTS = ("api-e.ecoflow.com", "api.ecoflow.com")


def ef_login(email, password):
    """Přihlášení jako aplikace EcoFlow → údaje pro MQTT (jako ecoflow_app.py v hlídači)."""
    def req(url, data=None, headers=None):
        h = {"lang": "en_US", "content-type": "application/json"}
        h.update(headers or {})
        r = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=h,
                                   method="POST" if data is not None else "GET")
        return json.loads(urllib.request.urlopen(r, timeout=25).read())
    errs = []
    for host in EF_HOSTS:
        try:
            d = req(f"https://{host}/auth/login", {"email": email, "password": base64.b64encode(password.encode()).decode(),
                                                   "scene": "IOT_APP", "userType": "ECOFLOW"})
            if str(d.get("code")) != "0" or not d.get("data"):
                errs.append(f"{host}: {d.get('code')}")
                continue
            tok, uid = d["data"].get("token"), (d["data"].get("user") or {}).get("userId")
            cd = req(f"https://{host}/iot-auth/app/certification?userId={uid}", headers={"authorization": f"Bearer {tok}"})
            if str(cd.get("code")) != "0":
                errs.append(f"{host} cert: {cd.get('code')}")
                continue
            cd = cd["data"]
            return {"uid": str(uid), "acct": cd.get("certificateAccount"), "pw": cd.get("certificatePassword"),
                    "url": cd.get("url"), "port": int(cd.get("port") or 8883), "t": int(time.time())}
        except Exception as e:
            errs.append(f"{host}: {type(e).__name__}")
    raise IOError("přihlášení EcoFlow nejde – " + " | ".join(errs))


class Gen:
    """Etapa A: zásuvka 7 podle motoru. Motor (pd.motorState) a výkon (pd.acPower) z MQTT aplikace EcoFlow."""
    WARM, STOP, END = 25, 20, 15 * 60

    def __init__(self, st, tapo, relay):
        self.st, self.tapo, self.relay = st, tapo, relay
        self.active_until = 0
        self.cl = None
        self.motor = None                     # 1 běží / 0 stojí / None nevím
        self.motor_t = 0                      # od kdy je motor v tomhle stavu
        self.last_q = 0                       # kdy přišla poslední data
        self.p7_on = None
        self.lock = threading.Lock()

    def cfg(self):
        with LOCK:
            g = dict((self.st.get("sched") or {}).get("gen") or {})
        return g.get("sn"), str(g.get("p7") or "7")

    def cmd(self, c):
        if PWR:
            PWR.cmd(c)                                        # 0.11: výkon River (krok 3B)
        c = c.split(":")[0]
        if c == "start":
            self.active_until = time.time() + 4 * 3600
            self.start_t, self.p7_done = time.time(), False
            log("Generátor: Start – hlídám zásuvku 7 (naskočí s motorem)")
            ev("gen", True, "start")
        elif c == "stop":
            # 0.10 (Petr: „dal jsem Stop, potvrdilo to, ale nabíjelo se dál, až když jsem vypnul motor“): po Stopu
            # hned vypnout zásuvku 7 – nabíjení skončí a motor doběhne bez zátěže. Znovu ji zapne až další Start.
            self.active_until = 0
            self.p7_done = True
            log("Generátor: Stop – vypínám zásuvku 7")
            _, p7 = self.cfg()

            def off():
                r = self.tapo.set(p7, False, "Stop – konec nabíjení")
                ev("gen7", None if r is None else r == 0, f"({p7}) vyp po Stopu")
                self.relay.send_lights()
            threading.Thread(target=off, daemon=True).start()

    def on_msg(self, cl, ud, m):
        try:
            js = json.loads(m.payload.decode("utf-8"))
        except Exception:
            return
        d = js.get("params") if isinstance(js.get("params"), dict) else ((js.get("data") or {}).get("quotaMap") or {})
        if not isinstance(d, dict):
            return
        self.last_q = time.time()
        if "pd.motorState" in d:
            v = 1 if str(d["pd.motorState"]) in ("1", "True", "true") else 0
            with self.lock:
                if v != self.motor:
                    self.motor, self.motor_t = v, time.time()
                    log(f"Generátor: motor {'BĚŽÍ' if v else 'stojí'}")

    def connect(self, sn):
        c = conf()
        if not c.get("ECOFLOW_EMAIL") or not HAVE_MQTT:
            return False
        with LOCK:
            sess = self.st.get("ef")
        if not sess or time.time() - sess.get("t", 0) > 7 * 86400:
            try:
                sess = ef_login(c["ECOFLOW_EMAIL"], c.get("ECOFLOW_PASSWORD", ""))
                with LOCK:
                    self.st["ef"] = sess
            except Exception as e:
                log("Generátor:", e)
                ev("genmq", False, "přihlášení")
                return False
        import uuid
        uid = sess["uid"]
        cid = f"ANDROID_{uuid.uuid4().hex.upper()}_{uid}"
        try:
            cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid)
        except AttributeError:
            cl = mqtt.Client(client_id=cid)
        cl.username_pw_set(sess["acct"], sess["pw"])
        cl.tls_set()
        cl.on_message = self.on_msg

        def on_conn(cl_, ud, flags, rc, props=None):
            ok = (rc == 0) if isinstance(rc, int) else not rc.is_failure
            if not ok:
                with LOCK:
                    self.st.pop("ef", None)                 # příště nové přihlášení
                log("Generátor: EcoFlow odmítlo přihlášení MQTT")
                return
            cl_.subscribe(f"/app/device/property/{sn}", 1)
            cl_.subscribe(f"/app/{uid}/{sn}/thing/property/get_reply", 1)
            self.ask(cl_, uid, sn)
        cl.on_connect = on_conn
        try:
            cl.connect(sess["url"], sess["port"], 60)
            cl.loop_start()
        except Exception as e:
            log("Generátor: MQTT", type(e).__name__, str(e)[:80])
            ev("genmq", False, type(e).__name__)
            return False
        self.cl, self.uid, self.sn = cl, uid, sn
        ev("genmq", True, "spojeno")
        return True

    @staticmethod
    def ask(cl, uid, sn):
        cl.publish(f"/app/{uid}/{sn}/thing/property/get",
                   json.dumps({"from": "Android", "id": str(999900000 + random.randint(10000, 99999)), "version": "1.1",
                               "moduleType": 0, "operateType": "latestQuotas", "params": {}}), 1)

    def disconnect(self):
        if self.cl:
            try:
                self.cl.loop_stop()
                self.cl.disconnect()
            except Exception:
                pass
        self.cl, self.motor, self.p7_on = None, None, None

    def tick(self):
        now = time.time()
        sn, p7 = self.cfg()
        with LOCK:
            on_ = int(((self.st.get("sched") or {}).get("gen") or {}).get("on") or 0)
        if on_ and on_ != getattr(self, "seen_on", 0) and now - on_ < 4 * 3600:
            self.seen_on = on_                                # Start z hlídače (záloha, kdyby povel přes prostředníka nedošel)
            if now > self.active_until:
                self.cmd("start")
        if now > self.active_until:
            if getattr(self, "watch", False):
                log("Generátor: konec sledování zásuvky")
                self.watch = False
            return
        self.watch = True
        if now - getattr(self, "last_try", 0) < 3:
            return
        self.last_try = now
        d = self.tapo.find(p7)
        up = False
        if d:
            try:
                with socket.create_connection((d["ip"], 80), timeout=0.8):
                    up = True
            except OSError:
                up = False
        if not up and now - getattr(self, "last_scan", 0) > (20 if not d else 30):
            # zásuvku nezná, nebo na známé adrese neodpovídá (po zapnutí mohla dostat jinou) → projít síť
            self.last_scan = now
            threading.Thread(target=self.tapo.scan, args=("zásuvka generátoru",), daemon=True).start()
        if up:
            self.down_t = 0
            if not getattr(self, "p7_done", False):
                r = self.tapo.set(p7, True, "zásuvka generátoru naskočila (motor běží)")
                el = int(now - (getattr(self, "start_t", 0) or now))
                ev("gen7", r == 1, f"({p7}) zap {el} s po Startu")
                self.p7_done = r == 1
                self.relay.send_lights()
        else:
            if getattr(self, "p7_done", False):
                self.down_t = getattr(self, "down_t", 0) or now
                if now - self.down_t > 30:                    # zásuvka zmizela (motor stojí) → příště znovu zapnout
                    self.p7_done = False
                    log("Generátor: zásuvka 7 zmizela (motor stojí?)")
                    ev("gen7", None, f"({p7}) zmizela – motor stojí?")


# ---------- krok 3B: výkon River při nabíjení z generátoru (EcoFlow jako aplikace, MQTT) ----------
EF_SOC = ("pd.soc", "bms_bmsStatus.soc", "bms_emsStatus.lcdShowSoc", "bms_emsStatus.f32LcdShowSoc")
EF_IN = ("pd.wattsInSum", "inv.inputWatts")
EF_OUT = ("pd.wattsOutSum", "inv.outputWatts")
EF_GW = ("pd.acPower", "pd.totalPower", "pd.outputWatts")


def ef_pick(q, names):
    for n in names:
        v = q.get(n)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
    return None


class Pwr:
    """0.11 (krok 3B, Petr: „Raspberry ať dělá co nejvíc“): během nabíjení z generátoru Raspberry samo čte River a generátor
    z EcoFlow (MQTT aplikace, trvalé spojení – jen během nabíjení) a každých 10 s rozděluje výkon mezi River stejnými
    pravidly jako dřív hlídač (rozvrh od hlídače: -pis „gen“ → „c“):
      • rozpočet = max. výkon generátoru podle paliva − rezerva − ubrání pro jiný spotřebič (nebo výkon zadaný z webu),
        minus River bez spojení (jedou na posledním / ručně zadaném výkonu);
      • podle toho, kolik které River chybí do plna (Wh na 1 % po pásmech), + kolik River zrovna dodává do chaty;
      • minimum / maximum každé River; když se nevejdou ani minima, nejprázdnější dostane zbytek, ostatní minimum;
      • nabíjí se každá River, která není plná (≥ 99 % a bere < 100 W = plná); přes 2 min nic nebere → bez podílu;
      • výpočet 30 s po začátku nabíjení (do té doby klidový výkon); pak při změně sestavy hned, jinak po 10 / 5 / 2 min
        (podle nejplnější: < 75 / < 90 / ≥ 90 %) a jen River s rozdílem ≥ 30 W; nejdřív snížení, pak zvýšení;
      • nenabíjí se (generátor stojí / vypadl) → po 90 s (při běžícím motoru) všem klidový výkon; konec nabíjení taky;
      • River pod 90 % bere přes 1 min < 260 W, i když má ≥ 350 W → výkon poslat znovu.
    Stav každých 15 s přes prostředníka {"pig": …} – hlídač podle něj výkon nenastavuje (jen kontroluje); když Raspberry
    přestane hlásit, hlídač řídí sám jako dřív."""

    def __init__(self, st, relay):
        self.st, self.relay = st, relay
        self.cl, self.uid = None, None
        self.subs = set()
        self.q = {}                         # sn → {hodnoty, "t": čas posledních dat, "on": 1/0/None}
        self.lk = threading.Lock()
        self.acks = {}                      # id zprávy → [Event, výsledek]
        self.sets = {}                      # sn → potvrzeně nastavený výkon
        self.reset()
        self.start_t = 0
        self.stop_t = 0
        self.fuel = None
        self.end_t = None                   # konec relace → klidový výkon, pak odpojit
        self.msgs = [0, 0]                  # zpráv, bajtů (pro odhad dat)
        self.last_pig = 0
        self.last_ask = 0
        self.ctl_on = False

    def reset(self):
        self.first = None                   # od kdy se nabíjí
        self.dip = None
        self.sig = None
        self.plan_t = 0
        self.nd = {}                        # sn → od kdy nebere (nezapojená)
        self.low = {}                       # sn → od kdy bere málo (pojistka 200 W)
        self.seen = {}                      # sn → kdy naposledy brala (> 20 W) během relace
        self.plan = {}

    # --- rozvrh od hlídače ---
    def par(self):
        with LOCK:
            g = dict((self.st.get("sched") or {}).get("gen") or {})
            t = float((self.st.get("sched") or {}).get("t") or 0)
        return g, t

    def cmd(self, c):
        a = c.split(":")
        if a[0] == "start":
            self.start_t, self.end_t = time.time(), None
            if len(a) > 1 and a[1] in ("lpg", "plyn", "benzin"):
                self.fuel = "lpg" if a[1] in ("lpg", "plyn") else "benzin"
            self.reset()
        elif a[0] == "stop":
            self.stop_t = time.time()
            self.end_t = self.end_t or time.time()

    def active(self, now):
        """Relace nabíjení: Start z webu (prostředník) nebo „on“ v rozvrhu od hlídače (i relace bez tlačítka).
        Konec: Stop, nebo hlídač relaci ukončil (rozvrh po začátku říká „on“ 0), nejdéle 4 h bez hlídače."""
        g, t = self.par()
        on_ = int(g.get("on") or 0)
        # (hlídač bere čas svého běhu – o minutu dva později než Start z webu; nová relace až o 5 min později)
        if on_ and now - on_ < 6 * 3600 and on_ > self.stop_t + 5 and on_ > self.start_t + 300:
            self.start_t, self.end_t = on_, None          # nová relace od hlídače
            self.reset()
        if self.end_t or not self.start_t:
            return False
        if not on_ and t > self.start_t + 120:
            self.end_t = now                              # hlídač relaci ukončil
            return False
        if now - self.start_t > (6 if on_ else 4) * 3600:
            self.end_t = now
            return False
        return True

    # --- MQTT ---
    def on_msg(self, cl, ud, m):
        self.msgs[0] += 1
        self.msgs[1] += len(m.payload or b"")
        try:
            js = json.loads(m.payload.decode("utf-8"))
        except Exception:
            return
        if m.topic.endswith("set_reply"):
            a = self.acks.get(str(js.get("id")))
            if a:
                d = js.get("data") or {}
                ack = d.get("ack") if isinstance(d, dict) else None
                a[1] = str(js.get("code", 0 if ack in (0, None) else ack)) == "0"
                a[0].set()
            return
        sn = next((x for x in self.subs if x in m.topic), None)
        if not sn:
            return
        if m.topic.endswith("get_reply"):
            d = js.get("data") or {}
            qm = d.get("quotaMap") if isinstance(d, dict) else None
            onl = d.get("online") if isinstance(d, dict) else None
        else:
            qm, onl = js.get("params"), 1
        with self.lk:
            e = self.q.setdefault(sn, {"q": {}, "t": 0, "on": None})
            if onl is not None:
                e["on"] = int(onl or 0)
            if isinstance(qm, dict) and qm:
                e["q"].update(qm)
                e["t"] = time.time()
                if onl is None:
                    e["on"] = 1

    def connect(self, sns):
        c = conf()
        if not c.get("ECOFLOW_EMAIL") or not HAVE_MQTT:
            return False
        with LOCK:
            sess = self.st.get("ef")
        if not sess or time.time() - sess.get("t", 0) > 7 * 86400:
            try:
                sess = ef_login(c["ECOFLOW_EMAIL"], c.get("ECOFLOW_PASSWORD", ""))
                with LOCK:
                    self.st["ef"] = sess
            except Exception as e:
                log("Výkon River:", e)
                ev("genmq", False, "přihlášení")
                return False
        import uuid
        uid = sess["uid"]
        try:
            cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"ANDROID_{uuid.uuid4().hex.upper()}_{uid}")
        except AttributeError:
            cl = mqtt.Client(client_id=f"ANDROID_{uuid.uuid4().hex.upper()}_{uid}")
        cl.username_pw_set(sess["acct"], sess["pw"])
        cl.tls_set()
        cl.on_message = self.on_msg
        self.subs = set(sns)

        def on_conn(cl_, ud, flags, rc, props=None):
            ok = (rc == 0) if isinstance(rc, int) else not rc.is_failure
            if not ok:
                with LOCK:
                    self.st.pop("ef", None)
                log("Výkon River: EcoFlow odmítlo přihlášení MQTT")
                return
            for sn in self.subs:
                cl_.subscribe(f"/app/device/property/{sn}", 1)
                cl_.subscribe(f"/app/{uid}/{sn}/thing/property/get_reply", 1)
                cl_.subscribe(f"/app/{uid}/{sn}/thing/property/set_reply", 1)
            self.ask(cl_)
        cl.on_connect = on_conn
        try:
            cl.connect(sess["url"], sess["port"], 60)
            cl.loop_start()
        except Exception as e:
            log("Výkon River: MQTT", type(e).__name__, str(e)[:80])
            ev("genmq", False, type(e).__name__)
            return False
        self.cl, self.uid = cl, uid
        self.msgs = [0, 0]
        ev("genmq", True, "spojeno")
        log("Výkon River: spojeno s EcoFlow (" + ", ".join(x[-4:] for x in sns) + ")")
        return True

    def ask(self, cl=None):
        cl = cl or self.cl
        self.last_ask = time.time()
        for sn in self.subs:
            cl.publish(f"/app/{self.uid}/{sn}/thing/property/get",
                       json.dumps({"from": "Android", "id": str(999900000 + random.randint(10000, 99999)), "version": "1.1",
                                   "moduleType": 0, "operateType": "latestQuotas", "params": {}}), 1)

    def disconnect(self):
        if self.cl:
            try:
                self.cl.loop_stop()
                self.cl.disconnect()
            except Exception:
                pass
            ev("genmq", None, f"konec · {self.msgs[0]} zpráv, {self.msgs[1] // 1024} kB")
            log(f"Výkon River: odpojeno ({self.msgs[0]} zpráv, {self.msgs[1] // 1024} kB)")
        self.cl = None
        with self.lk:
            self.q = {}

    def put(self, sn, w):
        """Nastavit nabíjecí výkon ze sítě (stejně jako aplikace) a počkat na potvrzení (nejvýš 6 s)."""
        if not self.cl:
            return False
        mid = str(999900000 + random.randint(10000, 99999))
        a = [threading.Event(), None]
        self.acks[mid] = a
        self.cl.publish(f"/app/{self.uid}/{sn}/thing/property/set",
                        json.dumps({"from": "Android", "id": mid, "version": "1.0", "moduleType": 5, "operateType": "acChgCfg",
                                    "params": {"chgWatts": int(w), "chgPauseFlag": 255}}), 1)
        a[0].wait(6)
        self.acks.pop(mid, None)
        if a[1]:
            self.sets[sn] = int(w)
        return bool(a[1])

    # --- údaje ---
    def val(self, sn):
        """→ dict soc, acw (příjem ze sítě), out, cfg (nastavený výkon), fresh (data do 90 s a online)."""
        with self.lk:
            e = self.q.get(sn) or {}
            q, t, on = dict(e.get("q") or {}), e.get("t") or 0, e.get("on")
        ac = ef_pick(q, ("inv.inputWatts",))
        cfgw = q.get("mppt.cfgChgWatts")
        return {"soc": ef_pick(q, EF_SOC), "acw": ac if ac is not None else (ef_pick(q, EF_IN) or 0.0),
                "out": max(0.0, ef_pick(q, EF_OUT) or 0.0), "cfg": int(cfgw) if isinstance(cfgw, (int, float)) else None,
                "fresh": time.time() - t < 90 and on != 0, "t": t,
                "gw": ef_pick(q, EF_GW), "motor": str(q.get("pd.motorState")) in ("1", "True", "true")}

    def cur(self, sn, v):
        return v["cfg"] if v["cfg"] is not None else self.sets.get(sn)

    def apply(self, plan, R, why):
        """Nejdřív snížení, pak zvýšení (generátor ani na chvíli nepřetíží). Záznam činnosti „genw“."""
        done, ok_all = [], True
        V = {sn: self.val(sn) for sn in plan}
        for sn, w in sorted(plan.items(), key=lambda x: x[1] - (self.cur(x[0], V[x[0]]) or 9999)):
            c_ = self.cur(sn, V[sn])
            if c_ is not None and abs(c_ - w) < 20:
                continue
            ok = self.put(sn, w)
            ok_all = ok_all and ok
            done.append(f"{(R.get(sn) or {}).get('nm') or sn[-4:]} {w} W{'' if ok else ' ✗'}")
        if done:
            log(f"Výkon River ({why}): " + ", ".join(done))
            ev("genw", ok_all, f"{why}: " + ", ".join(done))
        return ok_all

    # --- hlavní smyčka ---
    def run(self):
        while True:
            try:
                self.step()
            except Exception as e:
                log("Výkon River:", type(e).__name__, str(e)[:120])
            time.sleep(10)

    def step(self):
        now = time.time()
        g, _ = self.par()
        C = g.get("c") if isinstance(g.get("c"), dict) else None
        act = self.active(now)
        if not C or not g.get("sn"):
            if self.cl:
                self.disconnect()
            return
        R = {r[0]: {"nm": r[1], "small": bool(r[2]), "mn": int(r[3]), "mx": int(r[4]), "safe": int(r[5]),
                    "bins": r[6], "p100": float(r[7] or 768)} for r in C.get("rv") or [] if len(r) >= 8}
        gsn = str(g["sn"])
        if act and not self.cl:
            self.reset()
            self.sets = {}
            if not self.connect(list(R) + [gsn]):
                return
            time.sleep(4)
        if not self.cl:
            return
        if now - self.last_ask > 30:
            self.ask()
        V = {sn: self.val(sn) for sn in R}
        G = self.val(gsn)
        ctl = [sn for sn in R if V[sn]["fresh"] and V[sn]["soc"] is not None]
        if not act:
            # konec relace: všem klidový výkon, pak odpojit
            back = {sn: R[sn]["safe"] for sn in ctl if self.cur(sn, V[sn]) not in (None, R[sn]["safe"])}
            if back and not C.get("man"):
                self.apply(back, R, "konec nabíjení – klidový výkon")
            if not back or now - (self.end_t or now) > 120:
                self.ctl_on = False
                self.pig(False, R, V, G, None)
                self.disconnect()
            return
        man = bool(C.get("man"))
        fuel = self.fuel or ("lpg" if C.get("fuel") == "lpg" else "benzin")
        bud = float((C.get("bud") or {}).get(fuel) or 0)
        gw = G["gw"] if G["fresh"] else None
        for sn in ctl:
            if V[sn]["acw"] > 20:
                self.seen[sn] = now
        rv_sum = sum(V[sn]["acw"] for sn in ctl)
        charging = (gw is not None and gw > 100) or rv_sum > 150
        if not charging:
            if self.first and G["fresh"] and G["motor"] and now - (self.dip or now) < 90:
                self.dip = self.dip or now                 # krátký výpadek – výkony ponechat
            else:
                self.first, self.dip, self.sig = None, None, None
                back = {sn: R[sn]["safe"] for sn in ctl if self.cur(sn, V[sn]) not in (None, R[sn]["safe"])}
                if back and not man:
                    self.apply(back, R, "nenabíjí se – klidový výkon")
            self.pig(True, R, V, G, bud)
            return
        self.dip = None
        self.first = self.first or now
        con = [sn for sn in ctl if (V[sn]["soc"] < 100 or V[sn]["acw"] > 20)
               and not (V[sn]["soc"] >= 99 and V[sn]["acw"] < 100)]
        if now - self.first >= 120:                         # přes 2 min nic nebere → nezapojená, bez podílu
            for sn in con:
                if V[sn]["acw"] > 20:
                    self.nd.pop(sn, None)
                else:
                    self.nd.setdefault(sn, now)
            out_ = [sn for sn in con if now - self.nd.get(sn, now) >= 120]
            if out_ and len(out_) < len(con):
                con = [sn for sn in con if sn not in out_]
        idle = {sn: R[sn]["safe"] for sn in ctl if sn not in con and self.cur(sn, V[sn]) not in (None, R[sn]["safe"])}
        if idle and not man:
            self.apply(idle, R, "přestala se nabíjet – klidový výkon")
        if now - self.first < 30 or not con:
            self.pig(True, R, V, G, bud)
            return
        # River bez spojení: jedou na ručně zadaném / posledním výkonu – odečíst
        off = C.get("off") or {}
        off_w = 0.0
        for sn in R:
            if sn in ctl:
                continue
            if sn in off:
                off_w += float(off[sn])
            elif now - self.seen.get(sn, 0) < 600:
                off_w += float(self.sets.get(sn) or R[sn]["safe"])
        # jiný odběr z generátoru (ztráty nabíječek, spotřebič, River bez spojení): generátor dává víc, než berou River,
        # které Raspberry vidí → odečíst (stejně jako hlídač); River bez spojení jsou v tom rozdílu už zahrnuté
        con_in = sum(V[sn]["acw"] for sn in con)
        unk = max(0.0, gw - con_in) if gw is not None and gw >= 20 else 0.0
        avail = max(0.0, bud - max(off_w, unk))

        def need(sn):
            b = R[sn]["bins"] or [None] * 5
            d = R[sn]["p100"] / 100
            s0 = 100 - max(100 - V[sn]["soc"], 3)
            return sum(max(0.0, min(b_ + 20, 100) - max(b_, s0)) * float(b[i] or d) for i, b_ in enumerate(range(0, 100, 20)))
        nd_ = {sn: need(sn) for sn in con}
        outw = {sn: V[sn]["out"] for sn in con}
        plan, left, todo = {}, avail, dict(nd_)
        while todo:
            tot = sum(todo.values())
            le_ = max(0.0, left - sum(outw[sn] for sn in todo))
            cand = {sn: (le_ * n / tot if tot > 0 else le_ / len(todo)) + outw[sn] for sn, n in todo.items()}
            clamp = {sn: max(R[sn]["mn"], min(R[sn]["mx"], w)) for sn, w in cand.items()}
            fixed = [sn for sn in todo if clamp[sn] != cand[sn]]
            if not fixed:
                plan.update(clamp)
                break
            for sn in fixed:
                plan[sn] = clamp[sn]
                left -= clamp[sn]
                del todo[sn]
            left = max(0.0, left)
        if sum(R[sn]["mn"] for sn in plan) > avail + 1 and len(plan) > 1:
            keep = max(plan, key=lambda sn: nd_[sn])
            mins = sum(R[sn]["mn"] for sn in plan if sn != keep)
            plan = {sn: (min(R[sn]["mx"], max(R[sn]["mn"], avail - mins)) if sn == keep else R[sn]["mn"]) for sn in plan}
        plan = {sn: int(round(w / 10) * 10) for sn, w in plan.items()}
        self.plan = plan
        sig = [sorted(plan), round(bud), round(off_w)]
        top = max((V[sn]["soc"] for sn in con), default=0)
        every = 600 if top < 75 else 300 if top < 90 else 120
        go = {}
        if self.sig != sig:
            go, why = plan, "rozdělení"
        elif now - self.plan_t >= every:
            go = {sn: w for sn, w in plan.items() if abs((self.cur(sn, V[sn]) or 0) - w) >= 30}
            why = "průběžná kontrola"
            self.plan_t = now
        if go and not man:
            if self.apply(go, R, why):
                if self.sig != sig:
                    self.plan_t = now
                self.sig = sig
        # pojistka: River pod 90 % bere přes 1 min < 260 W, i když má ≥ 350 W → poslat znovu
        if now - self.first >= 120 and not man:
            lw = [sn for sn in con if V[sn]["soc"] < 90 and V[sn]["acw"] < 260 and plan.get(sn, 0) >= 350]
            for sn in list(self.low):
                if sn not in lw:
                    self.low.pop(sn)
            re_ = {}
            for sn in lw:
                self.low.setdefault(sn, now)
                if now - self.low[sn] >= 60:
                    self.low[sn] = now
                    self.sets.pop(sn, None)
                    re_[sn] = plan[sn]
            if re_:
                for sn in re_:
                    with self.lk:
                        (self.q.get(sn) or {}).get("q", {}).pop("mppt.cfgChgWatts", None)
                self.apply(re_, R, "bere málo – posílám znovu")
        self.pig(True, R, V, G, avail)

    def pig(self, on, R, V, G, bud):
        now = time.time()
        if on and now - self.last_pig < 15:
            return
        self.last_pig = now
        if on and not self.ctl_on:
            self.ctl_on = True
            ev("genw", True, "řídím výkon River")
        s6 = lambda sn: str(sn)[-6:]
        self.relay.send({"pig": {"c": 1 if on else 0, "t": int(now), "ver": VER,
                                 "gw": round(G["gw"]) if G and G.get("fresh") and G.get("gw") is not None else None,
                                 "bud": round(bud) if bud is not None else None,
                                 "w": {s6(sn): self.cur(sn, V[sn]) for sn in R if V.get(sn) and V[sn]["fresh"]},
                                 "p": {s6(sn): w for sn, w in self.plan.items()},
                                 "in": {s6(sn): round(V[sn]["acw"]) for sn in R if V.get(sn) and V[sn]["fresh"]},
                                 "soc": {s6(sn): round(V[sn]["soc"]) for sn in R if V.get(sn) and V[sn]["fresh"] and V[sn]["soc"] is not None}}})


PWR = None


GEN = None


class Lights:
    """Rozvrh od hlídače: {"t", "sim": {"win": [[od, do]…], "lights": [jména], "dur": s},
    "vit": {"light": jméno, "po": min, "dark": [[západ, východ]…]}}."""

    def __init__(self, st, tapo, relay):
        self.st, self.tapo, self.relay = st, tapo, relay
        self.q = None
        self.at = None
        self.last = 0
        self.vit_off = None                                 # (čas, světlo) – zhasnout po příjezdu

    def arrive(self):
        """Příjezd podle polohy telefonu: konec zdání přítomnosti; za tmy rozsvítit světlo na příjezd."""
        now = time.time()
        with LOCK:
            self.st["home_t"] = now
            S = dict(self.st.get("sched") or {})
        v = S.get("vit") if isinstance(S.get("vit"), dict) else None
        log("Příjezd (poloha telefonu)")
        if not v or not v.get("light"):
            return
        if not any(a <= now < b for a, b in v.get("dark") or []):
            log("Příjezd za světla – světlo netřeba")
            return
        ok = self.tapo.set(v["light"], True, "vítání – příjezd (poloha)")
        self.relay.send_lights()
        po = int(v.get("po") or 20) * 60
        plan_b = max([b for b in v.get("arr") or [] if now - 2 * 3600 < b < now + 2 * 3600], default=0)
        off_t = min(now + 3600, max(now + po, plan_b + po))
        self.event("vit", v["light"], ok == 1 if ok is not None else None, off_t - now)
        self.vit_off = (off_t, v["light"])
        log("Vítání: zhasne v " + datetime.fromtimestamp(off_t).strftime("%H:%M"))

    def event(self, kind, name, ok, dur):
        ev(kind, ok, name, dur)

    def flash(self, name, dur):
        ok = self.tapo.set(name, True, "zdání přítomnosti")
        self.relay.send_lights()
        self.event("sim", name, ok == 1 if ok is not None else None, dur)
        time.sleep(dur)
        self.tapo.set(name, False, "zdání přítomnosti – zhasnout")
        self.relay.send_lights()

    def tick(self):
        now = time.time()
        if self.vit_off and now >= self.vit_off[0]:
            self.tapo.set(self.vit_off[1], False, "vítání – zhasnout")
            self.relay.send_lights()
            self.vit_off = None
        with LOCK:
            S = dict(self.st.get("sched") or {})
        if not S or now - float(S.get("t") or 0) > 6 * 3600:         # rozvrh starší než 6 h neplatí
            return
        with LOCK:
            home = now - float(self.st.get("home_t") or 0) < 12 * 3600     # po příjezdu (poloha) žádné zdání
        sim = S.get("sim") or {}
        L = [x for x in sim.get("lights") or [] if x]
        win = None if home else next(((a, b) for a, b in sim.get("win") or [] if a <= now < b), None)
        if win and L:
            q = int(now // 900 * 900)
            if q != self.q:
                lo = max(q, self.last + 300, win[0])
                hi = min(q + 900 - 150, win[1] - 120)
                self.q, self.at = q, (random.randint(int(lo), int(hi)) if hi > lo else None)
                if self.at:
                    log("Zdání přítomnosti: tahle čtvrthodina ~" + datetime.fromtimestamp(self.at).strftime("%H:%M:%S"))
            if self.at and now >= self.at:
                self.at, self.last = None, now
                threading.Thread(target=self.flash, args=(random.choice(L), int(sim.get("dur") or 90)), daemon=True).start()


# ---------- hlášení ----------
def cpu_temp():
    try:
        return round(int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000, 1)
    except (OSError, ValueError):
        return None


def heartbeat(c, st, now, tapo=None, relay=None):
    top = c.get("NTFY_TOPIC")
    if not top:
        return
    with LOCK:
        d = dict(st.get("net", {}))
        S = st.get("sched") or {}
    day = (d.get("days") or {}).get(now.strftime("%Y-%m-%d"), [0, 0])
    up = int(float(open("/proc/uptime").read().split()[0]))
    miss = ("c" if not HAVE_CRYPTO else "") + ("w" if not HAVE_WS else "") + ("t" if not c.get("TAPO_EMAIL") else "") \
        + ("m" if not HAVE_MQTT else "") + ("e" if not c.get("ECOFLOW_EMAIL") else "")
    msg = "|".join(str(x) for x in ("zije", VER, up, day[0], day[1], d.get("prx", 0), d.get("ptx", 0), d.get("pk", ""),
                                     cpu_temp(), st.get("disp_ok", 0), st.get("disp_fail", 0),
                                     len(tapo.dev) if tapo else 0, 1 if relay and relay.open else 0,
                                     int(S.get("t") or 0), miss))
    st["hb_last"] = int(time.time())
    if relay and relay.send({"pihb": msg, "t": int(time.time())}):
        log("Hlášení (prostředník):", msg)
    elif time.time() - st.get("hb_ntfy", 0) > 3300:        # záloha přes ntfy nejvýš 1× za hodinu (denní limit zpráv)
        if ntfy_post(f"{top}-pihb", msg):
            st["hb_ntfy"] = int(time.time())
            log("Hlášení (ntfy):", msg)


# ---------- aktualizace ----------
def update(st):
    try:
        _, v = http(RAW + "VERSION", timeout=20)
        v = v.decode().strip()
        if not v or v == VER:
            return False
        _, code = http(RAW + "chata_pi.py", timeout=60)
        compile(code, "chata_pi.py", "exec")            # rozbitý soubor se nenainstaluje
        tmp = SELF + ".new"
        with open(tmp, "wb") as f:
            f.write(code)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, SELF)
        log(f"Aktualizováno {VER} → {v}, restart")
        ev("upd", True, f"{VER}→{v}")
        return True
    except Exception as e:
        log("Aktualizace:", type(e).__name__, str(e)[:120])
        ev("upd", False, type(e).__name__)
        return False


def main():
    st = load()
    log(f"Chata Raspberry {VER} start" + ("" if HAVE_CRYPTO and HAVE_WS else
                                         f" – chybí balíčky ({'cryptography ' if not HAVE_CRYPTO else ''}"
                                         f"{'websocket-client' if not HAVE_WS else ''}) → spusť znovu instalaci"))
    tapo = Tapo(st)
    relay = Relay(tapo)
    global RELAY
    RELAY = relay
    orders = Orders(st, tapo, relay)
    lights = Lights(st, tapo, relay)
    orders.lights = lights
    global GEN, PWR
    GEN = Gen(st, tapo, relay)
    PWR = Pwr(st, relay)
    if HAVE_CRYPTO and conf().get("TAPO_EMAIL"):
        threading.Thread(target=tapo.scan, args=("start",), daemon=True).start()
        threading.Thread(target=relay.run, daemon=True).start()
        threading.Thread(target=orders.run, daemon=True).start()
    if HAVE_MQTT:
        threading.Thread(target=PWR.run, daemon=True).start()
    last_save = 0
    last_upd = time.time() - 3600 + 120              # první kontrola aktualizace 2 min po startu, pak každou hodinu
    last_fc = 0
    hb_conn = 0
    first = True
    while True:
        now = datetime.now()
        ts = time.time()
        c = conf()
        count_data(st, now)
        # hodiny: :03, :13, … (stejně jako plán GitHubu), nejvýš jednou za 9 min
        if now.minute % 10 == 3 and ts - st.get("disp_last", 0) > 540:
            dispatch(c, st)
            save(st)
        if HAVE_CRYPTO and c.get("TAPO_EMAIL"):
            if ts - last_fc > 3600:                    # adresa prostředníka (mění se zřídka)
                last_fc = ts
                threading.Thread(target=orders.fc, daemon=True).start()
            if ts - tapo.scan_t > 1800:                # zásuvky mění adresy – projít síť každou půlhodinu
                tapo.scan_t = ts
                threading.Thread(target=tapo.scan, daemon=True).start()
            try:
                lights.tick()
            except Exception as e:
                log("Světla:", type(e).__name__, str(e)[:100])
            try:
                GEN.tick()
            except Exception as e:
                log("Generátor:", type(e).__name__, str(e)[:100])
        # hlášení: hned po startu a pak každých 15 min (hlídač podle něj ví, že Raspberry světla obstará)
        if first or (now.minute % 15 == 0 and ts - st.get("hb_last", 0) > 600) or (relay.open and relay.nconn != hb_conn):
            hb_conn = relay.nconn if relay.open else hb_conn
            heartbeat(c, st, now, tapo, relay)
        if ts - last_upd > 3600:
            last_upd = ts
            if update(st):
                save(st)
                sys.exit(0)                          # systemd spustí novou verzi
        if ts - last_save > 600:
            save(st)
            last_save = ts
        first = False
        time.sleep(5)


if __name__ == "__main__":
    main()
