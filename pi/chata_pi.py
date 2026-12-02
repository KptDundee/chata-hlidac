#!/usr/bin/env python3
"""Chata Raspberry – brána hlídače na chatě.

Krok 1 (0.1):
  - hodiny: spouští hlídač na GitHubu přesně každých 10 minut (v :03, :13, …) – plánovač GitHubu je nepravidelný
  - měří data, která Raspberry spotřebuje (Wi‑Fi), po dnech a od 12. dne v měsíci (obnova tarifu M7000)
  - jednou za hodinu pošle hlášení „zije|…“ do ntfy <téma>-pihb (hlídač ho čte → log a web)
  - samo se aktualizuje z repozitáře (pi/VERSION), když je nová verze

Nastavení: /etc/chata-pi/conf (KEY=VALUE, práva 600): GH_TOKEN, NTFY_TOPIC. Zadává je Petr při instalaci.
Stav: /var/lib/chata-pi/state.json (ukládá se jen jednou za 10 min – šetří SD kartu).
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime

VER = "0.1"
REPO = "KptDundee/chata-hlidac"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/pi/"
CONF = "/etc/chata-pi/conf"
STATE = "/var/lib/chata-pi/state.json"
SELF = os.path.abspath(__file__)
IFACES = ("wlan0", "eth0", "usb0")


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
        with open(tmp, "w") as f:
            json.dump(st, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, STATE)
    except OSError as e:
        log("Uložení stavu:", e)


def http(url, data=None, headers=None, timeout=20):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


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
    d = st.setdefault("net", {})
    lrx, ltx = d.get("lrx"), d.get("ltx")
    drx = rx - lrx if lrx is not None and rx >= lrx else (rx if lrx is not None else 0)   # po restartu počítadla od nuly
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
    try:
        s, _ = http(f"https://api.github.com/repos/{REPO}/actions/workflows/hlidac.yml/dispatches", body,
                    {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json", "User-Agent": "chata-pi"})
        st["disp_ok"] = st.get("disp_ok", 0) + 1
        st["disp_last"] = int(time.time())
        log("Hlídač spuštěn (HTTP", s, ")")
    except Exception as e:
        st["disp_fail"] = st.get("disp_fail", 0) + 1
        log("Spuštění hlídače se nepovedlo:", type(e).__name__, str(e)[:120])


# ---------- hlášení ----------
def cpu_temp():
    try:
        return round(int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000, 1)
    except (OSError, ValueError):
        return None


def heartbeat(c, st, now):
    top = c.get("NTFY_TOPIC")
    if not top:
        return
    d = st.get("net", {})
    day = d.get("days", {}).get(now.strftime("%Y-%m-%d"), [0, 0])
    up = int(float(open("/proc/uptime").read().split()[0]))
    msg = "|".join(str(x) for x in ("zije", VER, up, day[0], day[1], d.get("prx", 0), d.get("ptx", 0), d.get("pk", ""),
                                     cpu_temp(), st.get("disp_ok", 0), st.get("disp_fail", 0)))
    try:
        http(f"https://ntfy.sh/{top}-pihb", msg.encode(), {"Title": "pi", "Priority": "1", "Tags": "pi"})
        st["hb_last"] = int(time.time())
        log("Hlášení odesláno:", msg)
    except Exception as e:
        log("Hlášení se nepovedlo:", type(e).__name__, str(e)[:120])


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
        return True
    except Exception as e:
        log("Aktualizace:", type(e).__name__, str(e)[:120])
        return False


def main():
    st = load()
    log(f"Chata Raspberry {VER} start")
    last_save = 0
    last_upd = time.time() - 6 * 3600 + 120          # první kontrola aktualizace 2 min po startu
    first = True
    while True:
        now = datetime.now()
        ts = time.time()
        c = conf()
        count_data(st, now)
        # hodiny: :03, :13, … (stejně jako plán GitHubu), nejvýš jednou za 9 min
        if now.minute % 10 == 3 and ts - st.get("disp_last", 0) > 540:
            dispatch(c, st)
        # hlášení: hned po startu a pak každou celou hodinu
        if first or (now.minute == 0 and ts - st.get("hb_last", 0) > 3000):
            heartbeat(c, st, now)
        # aktualizace: 2 min po startu a pak každých 6 h
        if ts - last_upd > 6 * 3600:
            last_upd = ts
            if update(st):
                save(st)
                sys.exit(0)                          # systemd spustí novou verzi
        if ts - last_save > 600:
            save(st)
            last_save = ts
        first = False
        time.sleep(20)


if __name__ == "__main__":
    main()
