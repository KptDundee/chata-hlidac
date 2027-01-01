#!/usr/bin/env python3
"""Chata Raspberry – brána hlídače na chatě.

Krok 1 (0.1):
  - hodiny: spouští hlídač na GitHubu přesně každých 10 minut (v :03, :13, …) – plánovač GitHubu je nepravidelný
  - měří data, která Raspberry spotřebuje (Wi‑Fi), po dnech a od 13. dne v měsíci (obnova dat)
  - hlášení „zije|…“ do ntfy <téma>-pihb (hlídač ho čte → log a web)
  - samo se aktualizuje z repozitáře (pi/VERSION), když je nová verze
Krok 2 (0.2) – zásuvky a světla Tapo přímo v síti chaty:
  - najde zásuvky a světla Tapo (číslo / značka v první závorce jména: „(7) …“, „(S4) terasa“)
  - povely z webu a od hlídače přes prostředníka (Cloudflare, role „pi“) → hned provede a pošle skutečný stav
  - povely pro zásuvky od hlídače (ntfy <téma>-cmd, např. zásuvka 7 při nabíjení z generátoru)
  - světla podle rozvrhu od hlídače (ntfy <téma>-pis): zdání přítomnosti (4× za hodinu v náhodnou dobu) – přesně na čas,
    nečeká na běh hlídače; co udělalo, hlásí do <téma>-pie
  - 0.22: data jen přes internet (čítače nftables mimo místní síť); bez nftables jako dřív („chybí“ n)
  - 0.23: zásuvka generátoru – po Startu jen nové adresy 1× za minutu (dřív celá síť po 20 s), pak jen její adresa; bez proudu
           prohledání nespouští; prohledání sítě 8 najednou (dřív 32)
  - 0.24: zařízení odpovídá, ale přihlášení nejde (např. 403) → do výpisu
  - 0.25: router – i seznam připojených zařízení (jméno, MAC, IP) v balíku dat
  - 0.26: diagnostika Wi‑Fi – signál zásuvek (RSSI), dosažitelnost všech zařízení po 5 min, kvalita sítí a okolní sítě po 30 min
  - 0.27: opakovač podle MAC z nastavení (opakovac_mac)
  - 0.28: průchod celé sítě (ARP) po 30 min – i neznámá zařízení (např. na EXT); kdo nereaguje na ping, zkusí se ARP
  - 0.29: krok 7c – nabíjení routeru (zásuvka 5, pravidla Brány; dokud řídí Flip jen zkusmo) a hodinová historie zásuvek (-tp-hist)
  - 0.30: ⚡ Načíst na webu (ntfy -wake) → balík dat hned
  - 0.31: Bluetooth – Victron neslyší = chyba jen když měnič běží (zásuvka měniče bere proud)
  - 0.32: zařízení za opakovačem mají jeho MAC (.120 i .147 = aa:42:…) – rozlišují se podle IP; opakovač = adresa ze seznamu routeru
  - 0.33: síť zařízení podle MAC v tabulce sousedů (MAC opakovače = přes opakovač); adresa opakovače z nastavení (opakovac_ip)
  - 0.34: skutečná MAC zásuvek a světel Tapo přímo od Tapa (tmac) – jména sedí i za opakovačem, bez mapy opakovače
  - 0.35: černá skříňka (posledni.log každých 5 min, po restartu se pošle hlídači) + hlídání podpětí (vcgencmd)
  - 0.36: oprava Bluetooth (chyba „Ble nemá st“ každých 30 min z 0.31); černá skříňka zapisuje i paměť a zátěž
  - 0.37: samooprava sítě (bez internetu: 2 min diagnostika, 5 min znovu připojit Wi‑Fi, 15 min vypnout/zapnout Wi‑Fi,
          30 min restart, nejvýš 1× za 2 h); stav sítě v černé skříňce
  - 0.38: živý pohled do Raspberry pro aplikaci (záznam, paměť, síť, zdraví za 24 h, černá skříňka) a restart z aplikace
  - 0.67 (Petr 26. 12.: „zásuvka 7 naběhla prakticky hned“, „systém má tendenci nabíjení vypnout, protože jedna River má 100 %“; „ano,
          připrav“, „za plně nabité pro vynechání z nabíjení považujme 95 % a více“): zásuvka 7, která naskočí s motorem zapnutá, se
          nejdřív vypne a zapne se až po zahřátí; konec nabíjení na jednom místě (Pwr.end_why): dvě River → první plná, jedna → cíl z plánu;
          tlačítko „Nabíjet dál až do plna“ (povel gen „keep“) ukončení vypne pro toto nabíjení
  - 0.82 (Petr 31. 12.: „co může být těžkého na normálním korektním vypnutí?“; „Ano“): povel „vypni“ = jen obyčejné vypnutí systému (stejná cesta
          jako restart), žádné zamykání karty
  - 0.81 (Petr 31. 12.: „když ho jen vypojím, přihlásí se; když zmáčknu tvoje tlačítko, tak ne“): příprava na přepnutí (0.78, 0.79) zrušena
  - 0.80 (Petr 30. 12.: „vyčerpal jsem 2 GB… potřebuju ochranu“; „Ano“): router se čte každé 2 min (jen v místní síti, data nestojí) na jednom
          místě (DataW); zařízení, které za hodinu stáhne přes limit od hlídače (50 MB) a dál stahuje → hned balík a spustit hlídače
  - 0.79 (Petr 30. 12.: „zelené tlačítko bylo a Raspberry dál pracovalo… po přepnutí zase nenaskočilo; hned oprav“): před přepnutím se už
          nevypíná – jen uloží stav a zamkne kartu pro zápis, potvrdí a čeká na odpojení proudu; bez přepnutí do 10 min se restartuje
  - 0.78 (Petr 30. 12.: „než přepnu, zmáčknu tlačítko a ono korektně vypne Raspberry; po naběhnutí nového zdroje se samo zapne“): povel
          „vypni“ z aplikace – uložit stav, dokončit zápis, kartu zamknout pro zápis, potvrdit aplikaci a vypnout
  - 0.77 (Petr 30. 12.: „Ano“ – světla S1, S2 nešla 8 h ovládat a nikde to nebylo vidět): kdo je na Wi‑Fi a odmítá přihlášení, jde
          v balíku hlídači (tpne: adresa, MAC, důvod); světlo, které zmizelo nebo odmítá, se hledá znovu každých 10 min
  - 0.76 (Petr 29. 12.): start generátoru → všem třem River hned povel na nejmenší výkon (vždy, i když ho hlásí); příjezd na chatu →
          hlídač se spustí hned a s čerstvými daty
  - 0.75: zařízení, která nejsou Tapo (regulátor, opakovač), se novým přihlášením neoslovují
  - 0.74: nové přihlášení se zkusí při každém odmítnutí (i „nesedí heslo“), důvod neúspěchu do záznamu hlídače
  - 0.73 (Petr 29. 12.: „Ano“): nové přihlášení Tapo (TPAP) – jen když zařízení odmítne dosavadní (světla S1, S2: HTTP 403)
  - 0.72 (Petr 29. 12.: přepojení na hlavní Wi‑Fi změnilo adresy – .112 bylo světlo S1, teď lednice): povel jen podle čísla nebo jména
  - 0.71 (Petr 29. 12.: „tu zásuvku lednice oprav“): osloví i zařízení, které mlčí (nejen odmítá); verze softwaru zásuvek do záznamu
  - 0.70 (Petr 29. 12.: „zásuvku se Raspberry musí naučit číst, je na Wi‑Fi“): zařízení Tapo, které odmítá místní spojení, se osloví
          (UDP 20002, jako aplikace Tapo) a po otevření spojení se hned přečte – tapo_oslov / tapo_probud, platí i pro hledání zásuvky 7
  - 0.69 (Petr 28. 12.: „bohatě stačí, když bude svítit 5 min“): světlo zapnuté kamerou svítí 5 min (vit.po_cam), podle telefonu dál vit.po
  - 0.68 (Petr 28. 12.: „udělej“): hláška „zásuvka 7 nenaskočila do 2 min“ se počítá od rozběhu motoru, ne od Startu; když motor stojí nebo
          zásuvka v tomhle nabíjení už naskočila, nepřijde; v záznamu „zap N s po rozběhu motoru“
  - 0.66 (Petr: „udělej ty kamery, ať se k tomu nemusíme vracet“): zkouška z aplikace – 5 min jako při příjezdu (CamWatch.test_to)
  - 0.65 (Petr 26. 12.: „terasa se nerozsvítila … spolehlivě, žádná záplata“; „jakmile kamera zachytí, rozsvítit“): světlo na příjezd
          podle kamery u vchodu (třída CamWatch) – za tmy, když jsem pryč, pohyb → terasa hned; bez telefonu a internetu
  - 0.64: verdikty paměť / teplota / signál podle tabulky pravidel od hlídače (sched.rules) – aplikace nemá vlastní hranice
  - 0.63: zásuvka 7 – adresy, které router hlásí jako Tapo bez čísla (P110 …), zkouší přímo (port 80 až 3 s, bez rychlé kontroly),
          i mimo nabíjení každých 5 min; test adresy (ping, port 0,6 / 3 s, přihlášení) do událostí
  - 0.60: zásuvka 7 – zkusí i adresy, které router hlásí jako Tapo bez čísla (P110 …), a přečte číslo
  - 0.59: zásuvka 7 – když neodpovídá na známé adrese, zkusí adresu z kontroly Wi‑Fi; po 2 min zpráva (hlídač 6.487)
  - 0.58: River, která přes 2 min nic nebere, je nezapojená i když zbyla sama (hlídač 6.481)
  - 0.57: rozdělení výkonu mezi River jako samostatná funkce rozdel_vykon – stejnou používá i hlídač (záloha, plán); chování beze změny
  - 0.56: zásuvka 7 se zapne až po zahřátí motoru podle nastavení „Zahřátí motoru“ (hlídač, výchozí 30 s; dřív pevně 15 s)
  - 0.55 (Petr: „přijíždím, ale terasa nesvítí“ – 16. 12. 19:42 běželo zdání (90 s) a vítání ho po 90 s zhasnulo):
          zdání nezhasne světlo, které drží vítání
  - 0.54: adresa prostředníka se pamatuje (po restartu hned připojení) a bez ní se zkouší každé 2 min, ne 1× za hodinu
  - 0.53: zásuvku routeru (5) nikdy nevypínat, když běží nový router bez baterie (je na ní i Raspberry)
  - 0.52: data po zařízeních z nového routeru (bajty ze statistik routeru, pakety od připojení)
  - 0.51: nový router TL‑MR100 – Raspberry ho samo rozpozná a čte z něj data (spotřebu), zařízení, stav 4G a umí ho restartovat
  - 0.50: nastavení routeru – skryté i telefonní číslo SIM
  - 0.49: nastavení routeru se vejde do zprávy pro prostředníka (velké části vynechá)
  - 0.48: přečtení celého nastavení routeru (bez hesel) tlačítkem v aplikaci – pro přechod na nový router
  - 0.47: odezva routeru každou minutu (graf), zátěžový test routeru a test opakovaného připojení z aplikace (jen místní síť)
  - 0.46: Wi‑Fi po výpadku: neomezené pokusy o připojení, každých 5 min výslovně zapnout připojení k síti chaty (zápis odpovědi a jestli síť vidí), restart Raspberry když síť vidí 20 min a nepřipojí se (1× za 30 min)
  - 0.45: výpadek internetu – stav 4G z routeru do záznamů, restart routeru po 10 a 25 min (router v síti odpovídá), tlačítko v aplikaci; znovupřipojení Wi‑Fi opakovaně (ne jen jednou)
  - 0.44: stav světel do ntfy -lt hned po startu a pak při změně (0.43 posílalo jen po přepnutí světla)
  - 0.43: světla z hodinek (ntfy -cmd s „n“ = jméno světla) a stav světel do ntfy -lt pro dlaždici Světla
  - 0.42: data routeru i když je router posílá jako text (od 6. 12. se nepočítala)
  - 0.41: období dat od 13. (dřív 12.)
  - 0.40: zásuvka 7 se zapne až 15 s po naskočení (motor se zahřeje, Petr: „chvíli kolísá“)
  - 0.39: nabíjení River ze soláru zásuvkou 8 (jen přebytek – vypne, když napětí baterie klesne; rozvrh sched.rs)
  - 0.21: balík dat – zařízení neodpovídá → hned prohledat síť a přečíst znovu (nová IP po přepnutí River)
  - 0.20: hledání Tapo – druhý pokus, zařízení se stejnou značkou obě, neodpovídající ponechat 2 h
  - 0.19 (krok 7a/7b): balík dat pro hlídače jako Flip (zásuvky, teploty, Victron, router M7000) přes prostředníka
  - 0.18: Bluetooth – souhrn až po 10 min poslouchání; aktualizace – 3 pokusy, výpadek sítě šedě
  - 0.17 (krok 6): rychlá upozornění – bez 230 V, alarm měniče (záloha Flipu), generátor se zastavil
  - 0.16 (krok 5): kamery Tapo – režim soukromí podle přítomnosti (třída Cams, balíček pytapo)
  - 0.15: Bluetooth – síla signálu, ukázka nepřečtené zprávy, jestli Victron vůbec slyší (ladění)
  - 0.14: Bluetooth vypnutý / zablokovaný → sám ho odblokuje a zapne
  - 0.13 (krok 4): Bluetooth – teploměry Xiaomi a měnič Victron (třída Ble), klíče předá Flip po Wi‑Fi chaty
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
import hmac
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
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

VER = "0.87"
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


LOGBUF = []                                                # 0.35: černá skříňka – posledních ~200 řádků logu
BBOX = "/var/lib/chata-pi/posledni.log"
PREV_LOG = ""                                              # obsah černé skříňky z minulého běhu (pošle se v 1. balíku)


def log(*a):
    ln = " ".join([datetime.now().strftime("%d. %m. %H:%M:%S")] + [str(x) for x in a])
    print(ln, flush=True)
    LOGBUF.append(ln)
    if len(LOGBUF) > 400:
        del LOGBUF[:200]


def throttled():
    """0.35: vcgencmd get_throttled → číslo (bit 0 = podpětí teď, bit 16 = podpětí od startu), None = nejde zjistit"""
    import subprocess
    try:
        r = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=5).stdout
        return int(r.strip().split("=")[1], 16)
    except Exception:
        return None


HEALTH = []                                                # 0.38: zdraví po 5 min za 24 h – [t, volno MB, swap MB, zátěž, °C, podpětí, internet, signál dBm]
NET_STATE = None                                           # 0.38: internet teď (True / False / None = nevím)
NET_OUT = []                                               # 0.38: výpadky internetu [od, do] (do = 0 → trvá)


def mem_num():
    M = {}
    try:
        for ln in open("/proc/meminfo"):
            k, v = ln.split(":", 1)
            M[k] = int(v.split()[0]) // 1024
    except Exception:
        pass
    return M


def wifi_dbm():
    m = re.search(r"signal:\s*(-?\d+)", _sh(["iw", "dev", "wlan0", "link"], 8))
    return int(m.group(1)) if m else None


def mem_info():
    """0.36: volná paměť, swap a paměť programu (MB)"""
    try:
        M = {}
        for ln in open("/proc/meminfo"):
            k, v = ln.split(":", 1)
            M[k] = int(v.split()[0]) // 1024
        rss = next((int(l.split()[1]) // 1024 for l in open("/proc/self/status") if l.startswith("VmRSS:")), 0)
        la = open("/proc/loadavg").read().split()[0]
        return (f"volno {M.get('MemAvailable', 0)} z {M.get('MemTotal', 0)} MB, swap obsazeno "
                f"{M.get('SwapTotal', 0) - M.get('SwapFree', 0)} z {M.get('SwapTotal', 0)} MB, program {rss} MB, zátěž {la}, vláken {threading.active_count()}")
    except Exception as e:
        return f"? ({type(e).__name__})"


NETDIAG = []                                               # 0.37: stav sítě při výpadku internetu (zvlášť – log zaplní chyby)
NET_REBOOT = "/var/lib/chata-pi/net_reboot"


def _sh(cmd, t=15):
    import subprocess
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=t)
        return (r.stdout + r.stderr).strip()
    except Exception as e:
        return f"? {type(e).__name__}"


def net_ok():
    """internet = jde přeložit adresu a spojit se (DNS + TCP)"""
    import socket
    for host in ("ntfy.sh", "api.github.com"):
        try:
            socket.create_connection((host, 443), timeout=8).close()
            return True
        except OSError:
            pass
    return False


NETINFO = {}                                               # 0.45: co se o probíhajícím výpadku zjistilo (router, 4G, restarty)
RTR_BOOT = []                                              # 0.45: časy restartů routeru (nejvýš 2 za hodinu)


def gw_ok():
    """odpovídá router v místní síti?"""
    gw = (_sh(["ip", "route", "show", "default"]).split() + ["", "", ""])[2] or "192.168.0.1"
    return bool(re.search(r"\b[1-9] received", _sh(["ping", "-c", "2", "-W", "2", gw])))


def router_host():
    gw = (_sh(["ip", "route", "show", "default"]).split() + ["", "", ""])[2]
    return gw or "192.168.0.1"


def router_diag():
    """0.45: stav 4G z routeru (síla signálu, připojení…) – text pro rozbor výpadků; prázdné, když to nejde"""
    pw = conf().get("ROUTER_PASSWORD", "")
    if not pw or not HAVE_CRYPTO:
        return ""
    try:
        r = router_read(router_host(), pw)
        txt = r.get("wd") or r.get("err") or ""
        log("Router – stav 4G: " + txt)
        return txt
    except Exception as e:
        return f"chyba {type(e).__name__}"


def router_reboot(why):
    """0.45: restart routeru M7000 přes jeho rozhraní (stejné přihlášení jako čtení dat). True = router povel přijal."""
    pw = conf().get("ROUTER_PASSWORD", "")
    now = time.time()
    RTR_BOOT[:] = [t for t in RTR_BOOT if now - t < 3600]
    if not pw or not HAVE_CRYPTO:
        log("Router: restart nejde – chybí heslo správce nebo balíček cryptography")
        return False
    if len(RTR_BOOT) >= 2:
        log("Router: restart už byl 2× za hodinu – nerestartuji")
        return False
    RTR_BOOT.append(now)
    try:
        r = router_read(router_host(), pw, extra={"module": "reboot", "action": 0})
    except Exception as e:
        r = {"err": f"{type(e).__name__} {str(e)[:80]}"}
    res = (r.get("cmd") or {}).get("result") if isinstance(r.get("cmd"), dict) else None
    ok = not r.get("err") and res in (0, None)
    log(f"Router: restart ({why}) → {'povel přijat' if ok else 'nepovedlo se'}: {r.get('err') or json.dumps(r.get('cmd'), ensure_ascii=False)[:200]}")
    ev("rtr", ok, f"restart routeru ({why})" + ("" if ok else f": {r.get('err') or r.get('cmd')}"))
    return ok


def net_snapshot(tag):
    gw = (_sh(["ip", "route", "show", "default"]).split() + ["", "", ""])[2]
    L = [f"{datetime.now().strftime('%d. %m. %H:%M:%S')} {tag}",
         "  Wi‑Fi: " + " | ".join(x.strip() for x in _sh(["iw", "dev", "wlan0", "link"]).splitlines()[:4]),
         "  adresa: " + " ".join(_sh(["ip", "-4", "-br", "addr", "show", "wlan0"]).split()),
         "  trasy: " + " | ".join(_sh(["ip", "route"]).splitlines()[:3]),
         "  DNS: " + " ".join(l for l in open("/etc/resolv.conf").read().splitlines() if l.startswith("nameserver")) if os.path.exists("/etc/resolv.conf") else "  DNS: ?",
         "  NetworkManager: " + " | ".join(_sh(["nmcli", "-t", "-f", "DEVICE,STATE,CONNECTION", "dev"]).splitlines()[:3]),
         "  router " + (gw or "?") + ": " + ("odpovídá" if gw and "1 received" in _sh(["ping", "-c", "1", "-W", "2", gw]) else "NEODPOVÍDÁ"),
         "  8.8.8.8: " + ("odpovídá" if "1 received" in _sh(["ping", "-c", "1", "-W", "3", "8.8.8.8"]) else "NEODPOVÍDÁ")]
    NETDIAG.extend(L)
    del NETDIAG[:-120]
    log("Síť: " + " · ".join(x.strip() for x in L[1:]))


GWRTT = []                                                 # 0.47: odezva routeru každou minutu za 24 h – [t, průměr ms | None, ztráta %]
RTEST = {"until": 0, "run": ""}                            # 0.47: běžící test routeru (netheal mezitím nic nepodniká)


def gw_ip():
    return (_sh(["ip", "route", "show", "default"]).split() + ["", "", ""])[2] or "192.168.0.1"


def gw_rtt(n=3, extra=None, t=15):
    """0.47: ping na router → (průměr ms | None, ztráta %); provoz jen v místní síti (nespotřebuje mobilní data)"""
    o = _sh(["ping", "-q", "-n", "-W", "1"] + (extra or ["-c", str(n), "-i", "0.3"]) + [gw_ip()], t)
    lo = re.search(r"([\d.]+)% packet loss", o)
    av = re.search(r"= [\d.]+/([\d.]+)/([\d.]+)", o)
    return (round(float(av.group(1)), 1) if av else None, round(float(lo.group(1))) if lo else 100,
            round(float(av.group(2)), 1) if av else None)


def router_load_test():
    """0.47 (Petr: „zátěžový test routeru, ale neplýtvat daty“): 15 min co nejvíc dotazů na router a stahování jeho stránky
    dokola – jen místní síť. Každou minutu zápis ztráty a odezvy; když router přestane odpovídat, test skončí."""
    import urllib.request
    gw = gw_ip()
    R, stop = [], 0
    log("Test routeru (zátěž): začínám, 15 min, jen místní síť")
    for i in range(1, 16):
        st = {"ok": 0, "err": 0, "ms": []}
        end = time.time() + 50

        def web():
            while time.time() < end:
                t0 = time.time()
                try:
                    urllib.request.urlopen(f"http://{gw}/", timeout=3).read()
                    st["ok"] += 1; st["ms"].append((time.time() - t0) * 1000)
                except Exception:
                    st["err"] += 1; time.sleep(0.5)
        th = [threading.Thread(target=web, daemon=True) for _ in range(4)]
        for x in th:
            x.start()
        av, lo, mx = gw_rtt(extra=["-i", "0.01", "-w", "50"], t=60)
        for x in th:
            x.join(5)
        wms = round(sum(st["ms"]) / len(st["ms"])) if st["ms"] else None
        R.append((i, av, lo, mx, st["ok"], st["err"], wms))
        log(f"Test routeru (zátěž) {i}. min: ping ztráta {lo} %, odezva {av} ms (max {mx}), stránka routeru {st['ok']}× ok / {st['err']}× chyba, {wms} ms")
        NETDIAG.append(f"{datetime.now().strftime('%d. %m. %H:%M:%S')} zátěž {i}. min: ztráta {lo} %, {av}/{mx} ms, web {st['ok']}/{st['err']}")
        if not gw_ok():
            stop = i
            break
    los = max(r[2] for r in R); avs = [r[1] for r in R if r[1] is not None]
    txt = (f"ROUTER PŘESTAL ODPOVÍDAT v {stop}. min zátěže" if stop else "zátěž 15 min zvládl") + \
          f" · ztráta nejvýš {los} % · odezva průměr {round(sum(avs) / len(avs), 1) if avs else '?'} ms, nejvýš {max((r[3] or 0) for r in R)} ms" + \
          f" · stránka routeru {sum(r[4] for r in R)}× ok / {sum(r[5] for r in R)}× chyba"
    log("Test routeru (zátěž): " + txt)
    ev("rtst", not stop and los < 20, txt, len(R) * 60)


def wifi_rejoin_test(n=50):
    """0.47: Raspberry se n× odpojí od Wi‑Fi a znovu připojí (pokaždé nové přihlášení a nová adresa od routeru – jako když po
    zapnutí měniče naskočí všechny zásuvky). Po 3 nezdarech za sebou test skončí."""
    prof = wifi_prof()
    if not prof:
        log("Test routeru (připojení): nevím, jak se jmenuje Wi‑Fi profil – test nejde")
        ev("rtst", False, "test připojení nešel: neznámý profil Wi‑Fi")
        return
    log(f"Test routeru (připojení): začínám, {n}× odpojit a připojit")
    T, fail, run_, t_start = [], 0, 0, time.time()
    for i in range(1, n + 1):
        _sh(["nmcli", "device", "disconnect", "wlan0"], 20)
        time.sleep(3)
        t0 = time.time()
        out = _sh(["nmcli", "connection", "up", "id", prof], 50)
        ok = False
        while time.time() - t0 < 60:
            if wlan_up() and gw_ok():
                ok = True
                break
            time.sleep(1)
        dt = round(time.time() - t0, 1)
        if ok:
            T.append(dt); run_ = 0
        else:
            fail += 1; run_ += 1
            log(f"Test routeru (připojení) {i}. pokus: NEPŘIPOJILO SE za 60 s – {out[:120]}")
            NETDIAG.append(f"{datetime.now().strftime('%d. %m. %H:%M:%S')} test připojení {i}: nepřipojilo se – {out[:120]}")
        if i % 10 == 0 or not ok:
            log(f"Test routeru (připojení): {i}/{n}, nezdarů {fail}, poslední {dt} s")
        if run_ >= 3:
            break
    if not wlan_up():
        _sh(["nmcli", "connection", "up", "id", prof], 60)
    tried = len(T) + fail
    txt = (f"připojení {tried}×: {'ROUTER PŘESTAL PŘIJÍMAT PŘIPOJENÍ (3 nezdary za sebou)' if run_ >= 3 else 'vše ok' if not fail else f'{fail}× nepřipojilo'}"
           f" · trvalo průměr {round(sum(T) / len(T), 1) if T else '?'} s, nejdéle {max(T) if T else '?'} s")
    log("Test routeru (připojení): " + txt)
    ev("rtst", not fail, txt, int(time.time() - t_start))


RCFG = {}                                                  # 0.48: přečtené nastavení routeru – jednou do balíku pro hlídač
RCFG_MODS = ["status", "wlan", "wireless", "wlanSettings", "wifi", "lan", "dhcp", "dhcps", "dhcpServer", "apn", "apnManagement",
             "apnSettings", "profileSettings", "mobileNetwork", "networkMode", "network", "dataSwitch", "flowstat", "dataUsage",
             "macFilters", "macFilter", "wps", "time", "simLock", "pin", "powerSaving", "power", "advanced", "update", "upgrade",
             "deviceInfo", "sysInfo", "system", "dns", "nat", "dmz", "upnp", "portTriggering", "virtualServer", "firewall", "sms"]


def _sanit(o, d=0):
    """hesla, PIN, IMEI a podobné se nikam nepošlou – jen kolik mají znaků"""
    if d > 6:
        return "…"
    if isinstance(o, dict):
        return {k: (f"••• ({len(str(v))} znaků)" if v not in (None, "") and re.search(
            r"pass|psk|pwd|pin$|^pin|puk|token|secret|imei|iccid|imsi|msisdn|phone|serial|simnumber|wpakey|wepkey|^key$|key\d", str(k), re.I)
            and not isinstance(v, (dict, list)) else _sanit(v, d + 1)) for k, v in list(o.items())[:80]}
    if isinstance(o, list):
        return [_sanit(x, d + 1) for x in o[:40]]
    if isinstance(o, str):
        return "••• (číslo)" if re.fullmatch(r"\+?\d[\d ]{8,}", o.strip()) else o[:200]   # 0.50: tel. číslo SIM apod.
    return o


def router_cfg():
    """0.48 (Petr: „koupil jsem nový router – načti všechny údaje ze současného M7000, ať je nová síť úplně stejná“):
    přečte všechny části nastavení, které router dá (bez hesel); výsledek do aplikace a jednou do balíku pro hlídač"""
    r = router_read(router_host(), conf().get("ROUTER_PASSWORD", ""), extra=[{"module": m, "action": 0} for m in RCFG_MODS])
    out = {}
    for m, v in (r.get("cmds") or {}).items():
        if isinstance(v, dict) and (v.get("_err") or (v.get("result") not in (None, 0) and len(v) <= 2)):
            continue                                        # router tuhle část nezná
        out[m] = _sanit(v)
    # 0.49: prostředník zahodí zprávu nad 30 000 znaků – největší části vynechat (jen jejich jména), ať se zbytek dostane
    big = []
    while out and len(json.dumps(out, ensure_ascii=False)) > 22000:
        k_ = max(out, key=lambda k: len(json.dumps(out[k], ensure_ascii=False)))
        big.append(k_)
        out.pop(k_)
    RCFG.clear()
    RCFG.update({"t": int(time.time()), "m": out, "err": r.get("err", ""), "bad": sorted(set(RCFG_MODS) - set(out) - set(big)),
                 "big": big})
    log(f"Router – nastavení přečteno: {len(out)} částí ({', '.join(sorted(out))}){' – ' + r['err'] if r.get('err') else ''}")
    ev("rcfg", bool(out), f"{len(out)} částí nastavení routeru")
    return RCFG


def router_test(w):
    if RTEST["run"]:
        log("Test routeru: už běží " + RTEST["run"])
        return
    RTEST["run"] = w
    RTEST["until"] = time.time() + 3 * 3600
    try:
        router_load_test() if w == "rtest1" else wifi_rejoin_test()
    except Exception as e:
        log("Test routeru: chyba", type(e).__name__, str(e)[:100])
    finally:
        RTEST["run"] = ""
        RTEST["until"] = time.time() + 120                     # 2 min na uklidnění, pak teprve netheal


WIFI_PROF = {}                                              # 0.46: profil Wi‑Fi chaty v NetworkManageru (jméno, SSID)


def wifi_prof():
    """0.46: profil Wi‑Fi, přes který je Raspberry připojené (jinak poslední známý nebo první uložený Wi‑Fi profil)"""
    for l in _sh(["nmcli", "-t", "-f", "NAME,TYPE,DEVICE", "connection", "show", "--active"]).splitlines():
        a = l.rsplit(":", 2)
        if len(a) == 3 and "wireless" in a[1] and a[2] == "wlan0" and a[0] != WIFI_PROF.get("name"):
            WIFI_PROF.clear(); WIFI_PROF["name"] = a[0]
    if not WIFI_PROF.get("name"):
        w_ = [l.rsplit(":", 1)[0] for l in _sh(["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show"]).splitlines()
              if l.endswith(":802-11-wireless")]
        if w_:
            WIFI_PROF["name"] = w_[0]
    n_ = WIFI_PROF.get("name")
    if n_ and not WIFI_PROF.get("ssid"):
        WIFI_PROF["ssid"] = _sh(["nmcli", "-g", "802-11-wireless.ssid", "connection", "show", n_]).strip()
    return n_


def wifi_seen():
    """0.46: vidí Raspberry síť chaty? → síla signálu v %, nebo None (jméno sítě se nezapisuje – záznamy jsou veřejné)"""
    s_ = WIFI_PROF.get("ssid")
    if not s_:
        return None
    best = None
    for l in _sh(["nmcli", "-t", "-f", "SIGNAL,SSID", "device", "wifi", "list", "--rescan", "yes"], 30).splitlines():
        sig, _, ss = l.partition(":")
        if ss.replace("\\:", ":") == s_ and sig.strip().isdigit():
            best = max(best or 0, int(sig))
    return best


def wlan_up():
    return "wlan0:connected" in _sh(["nmcli", "-t", "-f", "DEVICE,STATE", "dev"])


def net_reboot(why, min_gap):
    """restart Raspberry kvůli síti (nejvýš 1× za min_gap s); černá skříňka se uloží hned"""
    try:
        last = float(open(NET_REBOOT).read().strip() or 0)
    except (OSError, ValueError):
        last = 0
    if time.time() - last < min_gap:
        log(f"Síť: {why}, ale restart byl před méně než {int(min_gap / 60)} min – nerestartuji")
        return
    log(f"Síť: {why} – restartuji Raspberry")
    net_snapshot("před restartem")
    try:
        with open(NET_REBOOT, "w") as f:
            f.write(str(time.time()))
        with open(BBOX, "w") as f:                     # černá skříňka hned, ať je vidět i tenhle konec
            f.write("\n".join(LOGBUF[-150:]) + "\n--- síť (výpadek internetu) ---\n" + "\n".join(NETDIAG[-60:])
                    + f"\n--- restart kvůli síti · uloženo {datetime.now().strftime('%d. %m. %H:%M')}\n")
    except OSError:
        pass
    _sh(["systemctl", "reboot"])


def netheal():
    """0.37 (Petr 8. 12.: po restartu routeru se Raspberry 3 h nepřipojilo k internetu, pomohl až restart): každou minutu
    kontrola internetu. Bez internetu: po 2 min zápis stavu sítě, po 5 min znovu připojit Wi‑Fi, po 15 min vypnout a zapnout
    Wi‑Fi, po 30 min restart Raspberry (nejvýš 1× za 2 h – při výpadku u operátora se nerestartuje dokola)."""
    t0 = None
    done = set()
    # 0.46 (13. 12.: po restartu routeru se Raspberry 25 min nepřipojilo – NetworkManager po několika nezdarech síť sám
    # přestane zkoušet): neomezený počet pokusů o automatické připojení
    n_ = wifi_prof()
    if n_:
        log("Síť: neomezené pokusy o připojení k Wi‑Fi: " + (_sh(["nmcli", "connection", "modify", n_,
                                                                   "connection.autoconnect-retries", "0"]) or "ok")[:120])
    while True:
        time.sleep(60)
        global NET_STATE
        # 0.47: odezva routeru každou minutu (graf na stránce Raspberry; když se router před zaseknutím zpomaluje, bude to vidět)
        if not RTEST["run"]:
            a_, l_, _m = gw_rtt()
            GWRTT.append([int(time.time()), a_, l_])
            del GWRTT[:-1440]
        if time.time() < RTEST["until"]:                       # 0.47: běží test routeru – výpadky jsou schválně
            t0, done = None, set()
            continue
        if net_ok():
            NET_STATE = True
            wifi_prof()
            if t0:
                log(f"Síť: internet zase jde (výpadek {int((time.time() - t0) / 60)} min)")
                net_snapshot("internet zase jde")
                # 0.45: shrnutí výpadku do záznamů činnosti (hlídač i stránka 🍓): délka, router v místní síti, stav 4G, restart
                mins_ = int((time.time() - t0) / 60)
                if mins_ >= 2:
                    ev("net", None, f"výpadek internetu {mins_} min od {datetime.fromtimestamp(t0).strftime('%H:%M')}"
                                    f" · router v síti {'odpovídal' if NETINFO.get('gw') else 'neodpovídal' if NETINFO.get('gw') is False else '?'}"
                                    f"{' · restart routeru ' + str(NETINFO['rr']) + '×' if NETINFO.get('rr') else ''}"
                                    f" · 4G při výpadku: {NETINFO.get('wd') or '?'}"
                                    f"{' · síť chaty viděl (' + str(NETINFO['seen']) + ' %)' if NETINFO.get('seen') is not None else ' · síť chaty neviděl' if 'seen' in NETINFO else ''}"
                                    f"{' · Wi‑Fi se připojila po ' + str(NETINFO['wl']) + ' min' if NETINFO.get('wl') else ''}", mins_ * 60)
                    wd2_ = router_diag()
                    if wd2_:
                        ev("net", None, "4G po výpadku: " + wd2_)
                NETINFO.clear()
                if NET_OUT and NET_OUT[-1][1] == 0:
                    NET_OUT[-1][1] = int(time.time())
            t0, done = None, set()
            continue
        NET_STATE = False
        if t0 is None:
            t0 = time.time()
            log("Síť: internet nejde")
            NET_OUT.append([int(t0), 0])
            del NET_OUT[:-20]
        m = (time.time() - t0) / 60
        if m >= 2 and "d" not in done:
            done.add("d"); net_snapshot("bez internetu 2 min")
            NETINFO.update(gw=gw_ok(), wd=router_diag())
        # 0.45 (Petr: „Wi‑Fi vypadlo 3× za 3 dny, restart routeru a ok“): když router na místní síti odpovídá, ale internet
        # nejde 10 min (pak znovu po 25 min), Raspberry router restartuje samo – nejvýš 2× za hodinu
        for k_, mm_ in (("rr1", 10), ("rr2", 25)):
            if m >= mm_ and k_ not in done:
                done.add(k_)
                if not gw_ok():
                    log(f"Síť: {mm_} min bez internetu, router neodpovídá ani v místní síti – restart routeru nejde")
                    continue
                NETINFO["rr"] = NETINFO.get("rr", 0) + (1 if router_reboot(f"{mm_} min bez internetu") else 0)
        # 0.45 (12. 12.: router po výpadku restartován, Raspberry se ale samo nepřipojilo – kroky běžely jen jednou, než
        # router naběhl): znovu připojit Wi‑Fi po 5 min a pak každých 10 min, vypnout a zapnout Wi‑Fi po 15 min a pak každých 20 min
        # 0.46 (13. 12.: „device reconnect“ nepomohl): každých 5 min výslovně zapnout připojení k síti chaty a zapsat odpověď
        k_r = f"r{int((m - 5) // 5)}" if m >= 5 else None
        if k_r and k_r not in done:
            done.add(k_r)
            if wlan_up():
                NETINFO.pop("seen_t", None)
                NETINFO.setdefault("wl", int(m))
                log(f"Síť: {int(m)} min bez internetu, Wi‑Fi připojená – chyba je za routerem")
            else:
                n_ = wifi_prof()
                sig = wifi_seen()
                NETINFO["seen"] = sig
                if sig is not None:
                    NETINFO.setdefault("seen_t", time.time())
                else:
                    NETINFO.pop("seen_t", None)
                vid_ = f"síť chaty vidím (signál {sig} %)" if sig is not None else "síť chaty NEVIDÍM"
                log(f"Síť: {int(m)} min bez internetu, Wi‑Fi odpojená, {vid_} – zapínám připojení")
                out_ = _sh(["nmcli", "connection", "up", "id", n_], 60) if n_ else _sh(["nmcli", "device", "reconnect", "wlan0"], 60)
                log("Síť: " + (out_ or "bez odpovědi")[:200])
                NETDIAG.append(f"{datetime.now().strftime('%d. %m. %H:%M:%S')} {vid_} · připojení: {(out_ or 'bez odpovědi')[:160]}")
                net_snapshot("po zapnutí připojení")
                # 0.46: síť chaty vidím 20 min a připojit se nedaří → restart Raspberry (nejvýš 1× za 30 min)
                if NETINFO.get("seen_t") and time.time() - NETINFO["seen_t"] >= 1200 and not wlan_up():
                    net_reboot("síť chaty vidím 20 min, ale nepřipojím se", 1800)
        k_w = f"w{int((m - 15) // 20)}" if m >= 15 else None
        if k_w and k_w not in done:
            done.add(k_w); log(f"Síť: {int(m)} min bez internetu – vypínám a zapínám Wi‑Fi")
            _sh(["nmcli", "radio", "wifi", "off"]); time.sleep(5); _sh(["nmcli", "radio", "wifi", "on"]); time.sleep(40)
            net_snapshot("po vypnutí a zapnutí Wi‑Fi")
        if m >= 30 and "b" not in done:
            done.add("b")
            net_reboot("30 min bez internetu", 7200)

def blackbox():
    """0.35 (Petr 6. 12.: Raspberry zamrzlo, journal po restartu prázdný – ukládá se jen do paměti): každých 5 min přepíše
    malý soubor posledními řádky logu, chybami jádra a stavem napájení. Po restartu se pošle hlídači (vidím, co bylo před
    výpadkem). ~20 kB / 5 min – SD kartu to nezatíží."""
    import subprocess
    last_thr = 0
    n = 0
    while True:
        thr = throttled()
        if thr is not None and thr != last_thr:
            if thr & 0x1:
                log(f"⚡ Raspberry: PODPĚTÍ – napájení je slabé (throttled=0x{thr:x})")
            elif thr & 0x10000 and not last_thr & 0x10000:
                log(f"⚡ Raspberry: od startu bylo podpětí (throttled=0x{thr:x})")
            last_thr = thr
        if n % 5 == 0:
            log("Paměť: " + mem_info())                         # 0.36: hledání zamrznutí (dojde paměť?)
            try:                                               # 0.38: zdraví pro stránku 🍓 (grafy 24 h)
                M_ = mem_num()
                HEALTH.append([int(time.time()), M_.get("MemAvailable"), (M_.get("SwapTotal", 0) - M_.get("SwapFree", 0)),
                               float(open("/proc/loadavg").read().split()[0]), cpu_temp(), 1 if (thr or 0) & 1 else 0,
                               None if NET_STATE is None else (1 if NET_STATE else 0), wifi_dbm()])
                del HEALTH[:-288]
            except Exception:
                pass
            try:
                dm = subprocess.run(["dmesg", "--level=emerg,alert,crit,err,warn", "-T"], capture_output=True, text=True,
                                    timeout=10).stdout.strip().splitlines()[-25:]
            except Exception:
                dm = []
            try:
                tmp = BBOX + ".tmp"
                with open(tmp, "w") as f:
                    f.write("\n".join(LOGBUF[-150:]) + ("\n--- síť (výpadek internetu) ---\n" + "\n".join(NETDIAG[-60:]) if NETDIAG else "")
                            + "\n--- jádro (dmesg) ---\n" + "\n".join(dm)
                            + f"\n--- napájení: throttled=0x{(thr or 0):x} · uloženo {datetime.now().strftime('%d. %m. %H:%M')}\n")
                os.replace(tmp, BBOX)
            except OSError:
                pass
        n += 1
        time.sleep(60)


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
# 0.22 (Petr: „počítadlo dat jen pro internet“ – /proc/net/dev počítá i provoz uvnitř chaty: zásuvky, Bluetooth klíče,
# kamery): čítače nftables jen pro adresy MIMO místní síť (tedy přes mobilní internet M7000). Bez nftables jako dřív.
NFT_RULES = """
table inet chata_net {
  counter rx { }
  counter tx { }
  set lan4 { type ipv4_addr; flags interval; elements = { 10.0.0.0/8, 127.0.0.0/8, 169.254.0.0/16, 172.16.0.0/12, 192.168.0.0/16, 224.0.0.0/4, 255.255.255.255/32 } }
  set lan6 { type ipv6_addr; flags interval; elements = { ::1/128, fc00::/7, fe80::/10, ff00::/8 } }
  chain cin { type filter hook input priority -150; policy accept; ip saddr != @lan4 counter name "rx"; ip6 saddr != @lan6 counter name "rx"; }
  chain cout { type filter hook output priority -150; policy accept; ip daddr != @lan4 counter name "tx"; ip6 daddr != @lan6 counter name "tx"; }
}
"""
NET_INET = None                                         # True = čítače jen internetu běží, False = nejde (nftables chybí)


def nft_counters():
    import subprocess
    global NET_INET
    try:
        if NET_INET is None:
            if subprocess.run(["nft", "list", "table", "inet", "chata_net"], capture_output=True, timeout=10).returncode != 0:
                r = subprocess.run(["nft", "-f", "-"], input=NFT_RULES, capture_output=True, text=True, timeout=10)
                if r.returncode != 0:
                    raise OSError(r.stderr.strip()[:120])
            NET_INET = True
            log("Data: počítám jen internet (nftables)")
        r = subprocess.run(["nft", "-j", "list", "counters", "table", "inet", "chata_net"], capture_output=True, text=True, timeout=10)
        c = {x["counter"]["name"]: int(x["counter"].get("bytes") or 0) for x in json.loads(r.stdout).get("nftables", []) if "counter" in x}
        return c.get("rx", 0), c.get("tx", 0)
    except Exception as e:
        if NET_INET is not False:
            log("Data: čítače jen internetu nejdou (" + type(e).__name__ + " " + str(e)[:80] + ") – počítám celé Wi‑Fi")
        NET_INET = False
        return None


def net_bytes():
    if NET_INET is not False:
        r = nft_counters()
        if r is not None:
            return r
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
    """Datový tarif: počítá se do 12., od 13. znovu (0.41, Petr 9. 12.) → období „od 13.“."""
    y, m = now.year, now.month
    if now.day < 13:
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return f"{y}-{m:02d}-12"                     # klíč ponechán (změna by teď vynulovala čítač uprostřed období)


def count_data(st, now):
    rx, tx = net_bytes()
    with LOCK:
        d = st.setdefault("net", {})
        if d.get("src") != ("i" if NET_INET else "w"):        # 0.22: změna zdroje čítačů → navázat od teď (žádný skok)
            d["src"], d["lrx"], d["ltx"] = ("i" if NET_INET else "w"), rx, tx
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
def dispatch(c, st, wake=False):
    tok = c.get("GH_TOKEN")
    if not tok:
        return
    body = json.dumps({"ref": "main", "inputs": {"test": "false", "wake": "true" if wake else "false"}}).encode()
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


# ---------- oslovení zařízení Tapo (0.70) ----------
# Petr 29. 12.: „Raspberry se ji musí naučit číst“ – zásuvka 4 byla na Wi‑Fi, ale místní spojení (port 80) odmítala. Zásuvky s novějším
# softwarem (P110 od 1.4.6) port 80 po startu samy neotevřou, čekají na oslovení v místní síti (UDP 20002, stejné posílá aplikace Tapo).
# JEDINÉ místo: kdo zjistí, že zařízení port 80 odmítá, zavolá tapo_oslov (jen pošle) nebo tapo_probud (pošle a počká, až se otevře).
TDP_KEY = ("-----BEGIN PUBLIC KEY-----\n" + "\n".join(re.findall(".{1,64}", (
            "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAtsVklIJ0VjMcv3XqzCWuunt3K5CaijSNUXqoSlAWjRZ2H+gbdm+ejW+z"
            "+h9Z6OVDHnzCpjsdOO+tCOvcTvYz/dhX1UDKHhrhKYGJKqMPK6IFnL1Lpa9/6hwUbtMGo7n/yJz4uZwKogvNDiBJtXIbmTK9yU4F"
            "tWO48nkye9Eop/kuFuh/IczCtNp62vi+rjM57TpIV5eNbPzHKLbSVkdq/tLk/DL4NqMcEJEiTaU9v4+cBF733gOIOJ1P79Yvuzyr"
            "CcpDn26xQ5sN6kHtJcm5aDIwz3cpUstR2CAvsU6FIjtyIW0plW3RRY2OgH1AEU5UvVPvfJNKeqaN8SQD7yAWLwIDAQAB"))) + "\n-----END PUBLIC KEY-----\n")
TDP_T = {}                                                 # ip → kdy se naposledy čekalo na otevření (nejvýš 1× za 5 min)


def tdp_paket():
    """Oslovení „kdo jsi“: hlavička 16 B + veřejný klíč (odpověď se nečte tajně – stačí její otevřená část); součet CRC32."""
    body = json.dumps({"params": {"rsa_key": TDP_KEY}}).encode()
    q = bytearray(struct.pack(">BBHHBBII", 2, 0, 1, len(body), 17, 0, int.from_bytes(os.urandom(4), "big"), 0x5A6B7C8D) + body)
    q[12:16] = struct.pack(">I", zlib.crc32(q))
    return bytes(q)


def tapo_oslov(ip, s=None):
    """Pošle jedno oslovení (bez čekání)."""
    try:
        if s is not None:
            s.sendto(tdp_paket(), (ip, 20002))
            return
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s_:
            s_.sendto(tdp_paket(), (ip, 20002))
    except OSError:
        pass


def tapo_port(ip, to):
    """Port 80 otevřený? Když ho zařízení odmítne (je v síti, jen nenabízí spojení), osloví ho – příští pokus už může projít."""
    try:
        with socket.create_connection((ip, 80), timeout=to):
            return True, ""
    except ConnectionRefusedError:
        tapo_oslov(ip)
        return False, "port 80 odmítá spojení (oslovena)"
    except OSError as e:
        return False, f"port 80 neodpovídá ({type(e).__name__})"


def tapo_probud(ip, max_s=24):
    """Oslovuje po 2 s a čeká, až se port 80 otevře → (otevřel se?, text co zařízení odpovědělo)."""
    if time.time() - TDP_T.get(ip, 0) < 300:
        tapo_oslov(ip)
        return False, "oslovena"
    TDP_T[ip] = t0 = time.time()
    odp = "na oslovení neodpověděla"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(1.5)
        while time.time() - t0 < max_s:
            tapo_oslov(ip, s)
            try:
                r = json.loads(s.recvfrom(4096)[0][16:]).get("result") or {}
                m = r.get("mgt_encrypt_schm") or {}
                odp = f"odpověděla {r.get('device_model')}, {m.get('encrypt_type')}, port {m.get('http_port')}"
            except (OSError, ValueError, AttributeError):
                pass
            try:
                with socket.create_connection((ip, 80), timeout=1):
                    pass
                odp += f", spojení otevřela za {int(time.time() - t0)} s"
                log(f"Tapo .{ip.rsplit('.', 1)[-1]}: probuzena – {odp}")
                ev("scan", True, f".{ip.rsplit('.', 1)[-1]} {odp}")
                TDP_T.pop(ip, None)
                return True, odp
            except OSError:
                time.sleep(0.5)
    log(f"Tapo .{ip.rsplit('.', 1)[-1]}: port 80 dál zavřený – {odp}")
    ev("scan", False, f".{ip.rsplit('.', 1)[-1]} {odp}, spojení dál odmítá")
    return False, odp


# ---------- nové přihlášení Tapo – TPAP (0.73) ----------
# Petr 29. 12. („Ano“): světla S1 a S2 po přepojení odmítají dosavadní přihlášení (handshake1 HTTP 403) i se zapnutou „Kompatibilitou
# s třetími stranami“. Novější software Tapo (1.4+) umí druhé přihlášení – SPAKE2+ (RFC 9383, křivka P-256), potom šifra AES-128-CCM.
# Zkouší se JEN když zařízení to dosavadní odmítne (Klap._handshake); kdo funguje postaru, toho se to netýká.
# Odmítnuté heslo si zařízení počítá a po víc pokusech se zamkne → po odmítnutí 6 h nezkoušet (TPAP_STOP).
_EC_P = 2 ** 256 - 2 ** 224 + 2 ** 192 + 2 ** 96 - 1
_EC_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
_EC_B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
_EC_G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296, 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)
TPAP_STOP = {}                                             # ip → (do kdy nezkoušet, proč)
TAPO_NE = {}                                               # 0.77: ip → (proč odmítá přihlášení, kdy) – smaže se, jakmile přihlášení projde
TPAP_EV = {}                                               # ip → naposledy zapsaný výsledek


def ec_add(a, b):
    """součet bodů P-256 (None = nekonečno)"""
    if a is None or b is None:
        return b if a is None else a
    if a[0] == b[0]:
        if (a[1] + b[1]) % _EC_P == 0:
            return None
        k = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, _EC_P) % _EC_P
    else:
        k = (b[1] - a[1]) * pow(b[0] - a[0], -1, _EC_P) % _EC_P
    x = (k * k - a[0] - b[0]) % _EC_P
    return x, (k * (a[0] - x) - a[1]) % _EC_P


def ec_mul(k, a):
    r = None
    while k:
        if k & 1:
            r = ec_add(r, a)
        a, k = ec_add(a, a), k >> 1
    return r


def ec_bod(b):
    """bod z bajtů; musí ležet na křivce"""
    if len(b) not in (33, 65) or b[0] not in ((2, 3) if len(b) == 33 else (4,)):
        raise IOError("TPAP: neplatný bod")
    x = int.from_bytes(b[1:33], "big")
    y2 = (x * x * x - 3 * x + _EC_B) % _EC_P
    y = int.from_bytes(b[33:], "big") if len(b) == 65 else pow(y2, (_EC_P + 1) // 4, _EC_P)
    if len(b) == 33 and y & 1 != b[0] & 1:
        y = _EC_P - y
    if x >= _EC_P or y >= _EC_P or y * y % _EC_P != y2:
        raise IOError("TPAP: bod mimo křivku")
    return x, y


def ec_b(a):
    if a is None:
        raise IOError("TPAP: neplatný bod")
    return b"\x04" + a[0].to_bytes(32, "big") + a[1].to_bytes(32, "big")


def _hkdf(data, n, info, salt=b""):
    k, o, c = hmac.new(salt or bytes(32), data, hashlib.sha256).digest(), b"", b""
    for i in range(1, n // 32 + 2):
        c = hmac.new(k, c + info + bytes([i]), hashlib.sha256).digest()
        o += c
    return o[:n]


_SP_M = "02886e2f97ace46e55ba9dd7242579f2993b64e16ef3dcab95afd497333d8fa12f"      # body M a N pro P-256 (RFC 9383)
_SP_N = "03d8bbd6c639c62937b04d997f38c3770719c629d7014d49a24b4f98baa1292b49"


def spake_w(cred, salt, it):
    d = hashlib.pbkdf2_hmac("sha256", cred, salt, it, 80)
    return int.from_bytes(d[:40], "big") % _EC_N, int.from_bytes(d[40:], "big") % _EC_N


def spake_klice(ctx, X, Y, Z, V, w0):
    """→ (potvrzovací klíč můj, zařízení, společný klíč)"""
    M, N = ec_b(ec_bod(bytes.fromhex(_SP_M))), ec_b(ec_bod(bytes.fromhex(_SP_N)))
    tt = b"".join(len(x).to_bytes(8, "little") + x for x in (ctx, b"", b"", M, N, X, Y, Z, V, w0.to_bytes(32, "big")))
    km = hashlib.sha256(tt).digest()
    kc = _hkdf(km, 64, b"ConfirmationKeys")
    return kc[:32], kc[32:], _hkdf(km, 32, b"SharedKey")


def spake_klient(w0, w1, x, Yb, ctx):
    """→ (moje část, moje potvrzení, očekávané potvrzení zařízení, společný klíč)"""
    Y = ec_bod(Yb)
    X = ec_b(ec_add(ec_mul(x, _EC_G), ec_mul(w0, ec_bod(bytes.fromhex(_SP_M)))))
    wn = ec_mul(w0, ec_bod(bytes.fromhex(_SP_N)))
    T = ec_add(Y, (wn[0], _EC_P - wn[1]))
    k1, k2, ks = spake_klice(ctx, X, ec_b(Y), ec_b(ec_mul(x, T)), ec_b(ec_mul(w1, T)), w0)
    return X, hmac.new(k1, ec_b(Y), hashlib.sha256).digest(), hmac.new(k2, X, hashlib.sha256).digest(), ks


_C64 = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def _c64(d, ix):
    """zápis výsledku unixového crypt(): ix = trojice pořadí bajtů (None = nic)"""
    o = ""
    for tr in ix:
        v = 0
        for i in tr:
            v = v << 8 | (d[i] if i is not None else 0)
        for _ in range(sum(i is not None for i in tr) + 1):
            o += _C64[v & 63]
            v >>= 6
    return o


def crypt_md5(pw, salt):
    pw, s, md = pw.encode(), salt[:8].encode(), lambda x: hashlib.md5(x).digest()
    b = md(pw + s + pw)
    a = pw + b"$1$" + s + (b * (len(pw) // 16 + 1))[:len(pw)]
    n = len(pw)
    while n:
        a += b"\0" if n & 1 else pw[:1]
        n >>= 1
    d = md(a)
    for i in range(1000):
        d = md((pw if i & 1 else d) + (s if i % 3 else b"") + (pw if i % 7 else b"") + (d if i & 1 else pw))
    return f"$1${s.decode()}$" + _c64(d, [(0, 6, 12), (1, 7, 13), (2, 8, 14), (3, 9, 15), (4, 10, 5), (None, None, 11)])


def crypt_sha256(pw, prefix):
    sp, r, vyp = prefix[3:] if prefix.startswith("$5$") else prefix, 5000, ""
    if sp.startswith("rounds="):
        a, _, sp = sp.partition("$")
        r = max(1000, int(re.sub(r"\D", "", a) or 5000))
        vyp = f"rounds={r}$"
    if r > 100000:
        raise IOError("TPAP: moc kol hesla")
    s, p, sh = sp.split("$", 1)[0][:16].encode(), pw.encode(), lambda x: hashlib.sha256(x).digest()
    nas = lambda d, n: (d * (n // 32 + 1))[:n]
    b = sh(p + s + p)
    a, n = p + s + nas(b, len(p)), len(p)
    while n:
        a += b if n & 1 else p
        n >>= 1
    d = sh(a)
    P, S = nas(sh(p * len(p)), len(p)), nas(sh(s * (16 + d[0])), len(s))
    for i in range(r):
        d = sh((P if i & 1 else d) + (S if i % 3 else b"") + (P if i % 7 else b"") + (d if i & 1 else P))
    ix = [(0, 10, 20), (21, 1, 11), (12, 22, 2), (3, 13, 23), (24, 4, 14), (15, 25, 5), (6, 16, 26), (27, 7, 17), (18, 28, 8), (9, 19, 29), (None, 31, 30)]
    return f"$5${vyp}{s.decode()}$" + _c64(d, ix)


def tpap_heslo(ec, user, pw, mac):
    """heslo zapsané tak, jak si zařízení řeklo (extra_crypt)"""
    ec = ec if isinstance(ec, dict) else {}
    typ, q = str(ec.get("type") or "").lower(), ec.get("params")
    if not isinstance(q, dict):
        return f"{user}/{pw}"
    if typ == "password_shadow":
        i, pre = int(q.get("passwd_id") or 0), str(q.get("passwd_prefix") or "")
        if i == 1:
            return crypt_md5(pw, pre[3:].split("$", 1)[0]) if pre.startswith("$1$") else pw
        if i == 2:
            return hashlib.sha1(pw.encode()).hexdigest()
        if i == 3:
            m = re.sub(r"[^0-9A-Fa-f]", "", mac or "").upper()
            return hashlib.sha1((hashlib.md5(user.encode()).hexdigest() + "_" + ":".join(m[k:k + 2] for k in range(0, 12, 2))).encode()).hexdigest()
        return crypt_sha256(pw, pre) if i == 5 and pre else pw
    if typ == "password_authkey":
        k, dc = str(q.get("authkey_tmpkey") or ""), str(q.get("authkey_dictionary") or "")
        if not k or not dc:
            return pw
        at = lambda s_, n: ord(s_[n]) if n < len(s_) else 0xBB
        return "".join(dc[(at(pw, n) ^ at(k, n)) % len(dc)] for n in range(max(len(pw), len(k))))
    if typ == "password_sha_with_salt":
        return hashlib.sha256((("admin" if int(q.get("sha_name", -1)) == 0 else "user") + base64.b64decode(q.get("sha_salt") or "").decode() + pw).encode()).hexdigest()
    return f"{user}/{pw}"


class Tpap:
    """Jedno zařízení přihlášené novým způsobem. login() → hotovo, call(req) → odpověď jako u dosavadního."""

    def __init__(self, host, email, pw):
        self.host, self.email, self.pw = host, email, pw
        self.base, self.ctx, self.ds = f"http://{host}", None, None

    def _post(self, url, body, typ, timeout=10):
        rq = urllib.request.Request(url, data=body, headers={"Content-Type": typ}, method="POST")
        try:
            with urllib.request.urlopen(rq, timeout=timeout, context=self.ctx) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def _krok(self, par):
        code, b = self._post(self.base + "/", json.dumps({"method": "login", "params": par}).encode(), "application/json")
        kr = par["sub_method"]
        try:
            o = json.loads(b)
        except ValueError:
            raise IOError(f"TPAP {kr}: HTTP {code}")
        err, ei = o.get("error_code"), o.get("error_info") if isinstance(o.get("error_info"), dict) else {}
        if err == 0 and code == 200:
            return o.get("result") or {}
        zam = int(ei.get("lockedMinute") or 0)
        if zam or ei.get("remainAttempts") == 0 or kr == "pake_share":      # špatné heslo se počítá → dál nezkoušet
            TPAP_STOP[self.host] = (time.time() + max(6 * 3600, zam * 60 + 60), f"odmítnuto ({err}{f', zamčeno {zam} min' if zam else ''})")
        raise IOError(f"TPAP {kr}: chyba {err}" + (f", zbývá pokusů {ei['remainAttempts']}" if ei.get("remainAttempts") is not None else ""))

    def login(self):
        do, proc = TPAP_STOP.get(self.host, (0, ""))
        if time.time() < do:
            raise IOError(f"TPAP nezkouším do {datetime.fromtimestamp(do).strftime('%H:%M')} – {proc}")
        self.ds = None
        r = self._krok({"sub_method": "discover"})
        q = r.get("tpap")
        if not isinstance(q, dict):
            raise IOError("TPAP: zařízení ho nenabízí")
        pake = {int(x) for x in q.get("pake") or []}
        if not pake & {2, 5}:
            raise IOError(f"TPAP: zařízení nechce heslo účtu (pake {sorted(pake)})")
        port, tls = int(q.get("port") or 0), int(q.get("tls") or 0)
        if tls:                                             # certifikát se neověřuje – totožnost zařízení potvrdí SPAKE2+ (dev_confirm)
            import ssl
            self.ctx = ssl.create_default_context()
            self.ctx.check_hostname, self.ctx.verify_mode = False, ssl.CERT_NONE
        self.base = f"{'https' if tls else 'http'}://{self.host}:{port or (4433 if tls else 80)}"
        ur, b64 = os.urandom(32), lambda x: base64.b64encode(x).decode()
        g = self._krok({"sub_method": "pake_register", "username": hashlib.md5(b"admin").hexdigest(), "user_random": b64(ur), "cipher_suites": [1],
                        "encryption": ["aes_128_ccm"], "passcode_type": "userpw"})
        if g.get("cipher_suites") != 1 or g.get("encryption") != "aes_128_ccm":
            raise IOError(f"TPAP: neznámá šifra {g.get('cipher_suites')} / {g.get('encryption')}")
        it = int(g.get("iterations") or 10000)
        if not 1 <= it <= 100000:
            raise IOError(f"TPAP: nesmyslný počet kol {it}")
        w0, w1 = spake_w(tpap_heslo(g.get("extra_crypt"), self.email, self.pw, r.get("mac")).encode(), base64.b64decode(g["dev_salt"]), it)
        ctx = hashlib.sha256(b"PAKE V1" + ur + base64.b64decode(g["dev_random"])).digest()
        X, moje, jeho, ks = spake_klient(w0, w1, int.from_bytes(os.urandom(40), "big") % (_EC_N - 1) + 1, base64.b64decode(g["dev_share"]), ctx)
        sp = {"sub_method": "pake_share", "user_share": b64(X), "user_confirm": b64(moje)}
        if not tls and q.get("dac") and pake & {0, 5}:
            sp["dac_nonce"] = b64(os.urandom(32))
        s = self._krok(sp)
        if not hmac.compare_digest(str(s.get("dev_confirm") or "").encode(), b64(jeho).encode()):
            raise IOError("TPAP: zařízení nepotvrdilo heslo")
        self.key = _hkdf(ks, 16, b"tp-kdf-info-aes128-key", b"tp-kdf-salt-aes128-key")
        self.iv = _hkdf(ks, 12, b"tp-kdf-info-aes128-iv", b"tp-kdf-salt-aes128-iv")[:8]
        self.seq, self.ds = int(s["start_seq"]), f"{self.base}/stok={s['stok']}/ds"
        return self

    def call(self, req):
        from cryptography.hazmat.primitives.ciphers.aead import AESCCM
        for pokus in (0, 1):
            if self.ds is None:
                self.login()
            c, sq = AESCCM(self.key, tag_length=16), self.seq.to_bytes(4, "big")
            self.seq += 1
            code, b = self._post(self.ds, sq + c.encrypt(self.iv + sq, json.dumps(req).encode(), None), "application/octet-stream")
            try:                                            # nešifrovaná odpověď = jen chyba (relace vypršela → přihlásit znovu)
                o = json.loads(b)
            except ValueError:
                o = None
            if code == 200 and o is None and len(b) >= 20:
                return json.loads(c.decrypt(self.iv + b[:4], b[4:], None))
            self.ds = None
            if pokus:
                raise IOError(f"TPAP: HTTP {code}" + (f", chyba {o.get('error_code')}" if isinstance(o, dict) else ""))


class Klap:
    def __init__(self, host, email, pw):
        self.host, self.ucet, self.tpap = host, (email, pw), None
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
        try:
            code, body, ck = self._post("/app/handshake1", local, timeout=5)
        except urllib.error.URLError as e:                  # 0.70: port 80 zavřený → oslovit, počkat a ještě jednou
            if not isinstance(e.reason, ConnectionRefusedError):
                tapo_oslov(self.host)                       # 0.71: mlčí (29. 12. 12:40) → taky oslovit, jen bez čekání (může být bez proudu)
                raise
            ok, odp = tapo_probud(self.host)
            if not ok:
                raise ConnectionRefusedError(f"odmítá spojení, {odp}")
            code, body, ck = self._post("/app/handshake1", local, timeout=5)
        if code == 401:                                     # 0.75: regulátor (Wi‑Fi modul) a opakovač – není to Tapo, nic dalšího nezkoušet
            raise IOError("není to Tapo (HTTP 401)")
        remote, server_hash = body[:16], body[16:48]
        auth = next((a for a in self.hashes if _sha256(local + remote + a) == server_hash), None) if code == 200 and len(body) >= 48 else None
        if auth is None:                                    # 0.74: dosavadní přihlášení odmítlo (403, jiný kód, nesedí heslo) → nové
            stare = "nesedí e-mail / heslo" if code == 200 and len(body) >= 48 else f"HTTP {code}"
            try:
                self.tpap, txt = Tpap(self.host, *self.ucet).login(), f"nové přihlášení funguje (dosavadní: {stare})"
                TAPO_NE.pop(self.host, None)
                return
            except Exception as e:
                txt = f"dosavadní přihlášení: {stare}, nové: {type(e).__name__ if not isinstance(e, IOError) else ''} {str(e)[:110]}"
                TAPO_NE[self.host] = (stare, time.time())
                raise IOError(txt)
            finally:
                if TPAP_EV.get(self.host) != txt.split(" do ")[0]:
                    TPAP_EV[self.host] = txt.split(" do ")[0]
                    log(f"Tapo .{self.host.rsplit('.', 1)[-1]}: {txt}")
                    ev("scan", self.tpap is not None, f".{self.host.rsplit('.', 1)[-1]} {txt}")
        self.cookie = ck
        code, _, _ = self._post("/app/handshake2", _sha256(remote + local + auth), self.cookie)
        if code != 200:
            raise IOError(f"handshake2 HTTP {code}")
        TAPO_NE.pop(self.host, None)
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
                if self.sess is None and self.tpap is None:
                    self._handshake()
                req = {"method": method, "request_time_milis": int(time.time() * 1000)}
                if params is not None:
                    req["params"] = params
                if self.tpap is not None:
                    return self.tpap.call(req)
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

    def probe(self, ip, to=1.2):
        ok, why = tapo_port(ip, to)
        if not ok:
            (self.__dict__.setdefault("lerr", {}))[ip] = why       # 0.63
            return None
        r = None
        for a_ in (0, 1):                                   # 0.20: druhý pokus (zařízení zrovna obsluhuje Flip / pomalé světlo)
            try:
                r = self.k(ip).call("get_device_info").get("result") or {}
                break
            except Exception as e:
                self.klap.pop(ip, None)
                err = f"{type(e).__name__} {str(e)[:60]}"
                time.sleep(1.5)
        if r is None:
            (self.__dict__.setdefault("lerr", {}))[ip] = err       # 0.61: proč přihlášení nešlo (hledání zásuvky 7 to hlásí)
            # 0.24 (5. 12.: zásuvka 7 v síti, ale přihlášení odmítala – nikde to nebylo vidět): zařízení odpovídá, ale
            # přihlásit se nejde → do výpisu (stejná adresa a chyba nejvýš 1× za 30 min)
            pe = getattr(self, "perr", None)
            if pe is None:
                pe = self.perr = {}
            if pe.get(ip, ("", 0))[0] != err or time.time() - pe[ip][1] > 1800:
                pe[ip] = (err, time.time())
                log(f"Tapo .{ip.rsplit('.', 1)[-1]}: odpovídá, ale přihlášení nejde ({err})")
                if ip not in TPAP_EV and "není to Tapo" not in err:                       # 0.74: důvod i do záznamu hlídače (odmítnuté přihlášení zapsal už Klap)
                    ev("scan", False, f".{ip.rsplit('.', 1)[-1]} {err}")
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
                "on": 1 if r.get("device_on") else 0 if "device_on" in r else None,
                "mac": str(r.get("mac") or "").upper().replace(":", "-")}   # 0.34: skutečná MAC od Tapa (i za opakovačem)

    def scan(self, why=""):
        """Projde síť chaty (port 80 → přihlášení → jméno). Trvá ~20 s, data mobilní sítě nestojí."""
        if not HAVE_CRYPTO or not self.creds()[0]:
            return
        with self.lock:
            pre = self.subnet()
            found = {}
            with ThreadPoolExecutor(8) as ex:              # 0.23: 8 najednou (opakovač nezahltit), dřív 32
                for r in ex.map(self.probe, [pre + str(i) for i in range(2, 255)]):
                    if r:
                        k_ = dev_key(r["name"])
                        if k_ in found:                     # 0.20: dvě zařízení se stejnou značkou (2 žárovky „(S2)“) – obě
                            k_ = f"{k_}@{r['ip'].rsplit('.', 1)[-1]}"
                        r["t"] = time.time()
                        found[k_] = r
            # 0.20 (5. 12.: světlo „(S1) pokoj“ při prohledání neodpovědělo a z Raspberry zmizelo): zařízení, které tentokrát
            # neodpovědělo, ale jeho adresa není obsazená jiným, ponechat ještě 2 h
            ips_ = {d["ip"] for d in found.values()}
            for k_, d in (self.dev or {}).items():
                if k_ not in found and d["ip"] not in ips_ and time.time() - d.get("t", time.time()) < 7200:
                    found[k_] = d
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

    def find_new(self, why=""):
        """0.23 (Petr: „zásuvku 7 hledat jen od Startu, než naskočí“): projde jen adresy, kde není žádné známé zařízení –
        známá zařízení se znovu nepřihlašují (dřív celé prohledání sítě každých 20 s = přihlášení ke všem Tapo).
        Nové zařízení přidá. Vrací počet nových."""
        if not HAVE_CRYPTO or not self.creds()[0]:
            return 0
        if not self.lock.acquire(blocking=False):
            return 0
        try:
            pre = self.subnet()
            known = {d["ip"] for d in (self.dev or {}).values()}
            ips = [pre + str(i) for i in range(2, 255) if pre + str(i) not in known]
            new = []
            with ThreadPoolExecutor(8) as ex:
                for r in ex.map(self.probe, ips):
                    if r:
                        new.append(r)
            for r in new:
                k_ = dev_key(r["name"])
                old = self.dev.get(k_)
                if old and old["ip"] != r["ip"] and any(d is not old and d["ip"] == old["ip"] for d in self.dev.values()):
                    k_ = f"{k_}@{r['ip'].rsplit('.', 1)[-1]}"
                r["t"] = time.time()
                self.dev[k_] = r
            if new:
                with LOCK:
                    self.st["tapo"] = dict(self.dev)
                log(f"Tapo{(' (' + why + ')') if why else ''}: nové {', '.join(r['name'] + ' .' + r['ip'].rsplit('.', 1)[-1] for r in new)}")
            return len(new)
        finally:
            self.lock.release()

    def hledat_chybejici(self):
        """0.77: světlo, které Raspberry zná a teď ho nečte, nebo zařízení, které odmítá přihlášení → 1× za 10 min zkusit znovu."""
        zn = self.st.setdefault("svetla_zn", {})
        now = time.time()
        zn.update({k: now for k, d in (self.dev or {}).items() if d.get("lt") and "@" not in k})
        for k in [k for k, t in zn.items() if now - t > 7 * 86400]:
            zn.pop(k)
        if ([k for k in zn if k not in (self.dev or {})] or TAPO_NE) and now - getattr(self, "chyb_t", 0) > 590:
            self.chyb_t = now
            self.find_new("chybějící")

    @staticmethod
    def odmita():
        """0.77: [[adresa, MAC, proč]] – kdo je na Wi‑Fi, ale v poslední hodině odmítl přihlášení."""
        L = {ip: w for ip, (w, t) in dict(TAPO_NE).items() if time.time() - t < 3600}
        if not L:
            return []
        import subprocess                                  # 0.85: chyběl → MAC se nikdy nezjistila
        try:
            nb = subprocess.run(["ip", "neigh"], capture_output=True, text=True, timeout=5).stdout
        except Exception:
            nb = ""
        mac = dict(re.findall(r"(?m)^(\S+) .*lladdr (\S+)", nb))
        return [[ip, str(mac.get(ip) or "").upper().replace(":", "-"), w] for ip, w in L.items()]

    def find(self, name_or_id):
        return self.dev.get(dev_key(name_or_id))           # 0.72: jen podle čísla / jména, nikdy podle konce adresy (adresy se mění)

    def set(self, name_or_id, on, why=""):
        """Zapne / vypne zařízení a vrátí skutečný stav (1/0) nebo None (nejde). Víc zařízení se stejnou značkou
        (např. dvě žárovky „(S2)“) → přepne všechna (0.20), vrátí stav prvního."""
        k0 = dev_key(name_or_id)
        if (self.find(name_or_id) or {}).get("lt"):
            self.light_t = time.time() + 30                 # 0.65: přepnutí světla vidí kamera jako pohyb → CamWatch ho přeskočí
        twins = [(kk, d) for kk, d in (self.dev or {}).items() if kk.startswith(k0 + "@")]
        res = self.set_one(name_or_id, on, why)
        for kk, d in twins:
            self.set_one(kk, on, why, d)
        if (self.find(name_or_id) or {}).get("lt"):
            self.light_t = time.time()
        return res

    def set_one(self, name_or_id, on, why="", d=None):
        d = d or self.find(name_or_id)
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
def pi_levels(rules, mem_av=None, temp=None, dbm=None):
    """0.64 (hlídač 6.514, Petr 25. 12.: „kde je to potřeba, může být jedno rozhodovací místo v Raspberry“): verdikt
    „ok / warn / crit“ pro živé hodnoty Raspberry – jen podle tabulky pravidel od hlídače (sched.rules), žádné vlastní hranice.
    Bez tabulky „none“."""
    R = rules or {}
    L = {}
    if not R:
        return L
    if mem_av is not None:
        L["mem"] = "crit" if mem_av < R["pi_mem_crit"] else "warn" if mem_av < R["pi_mem_warn"] else "ok"
    if temp is not None:
        L["temp"] = "crit" if temp >= R["pi_hot_C"] else "warn" if temp >= R.get("pi_warm_C", R["pi_hot_C"]) else "ok"
    if dbm is not None:
        L["dbm"] = "warn" if dbm < R["pi_sig_warn"] else "ok"
        L["dbm_q"] = "dobrý" if dbm >= R["pi_sig_good"] else "slušný" if dbm >= R["pi_sig_warn"] else "slabý"
    return L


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
                    self.ws.send(json.dumps(obj, ensure_ascii=False))   # 0.38: čeština bez \uXXXX (prostředník bere max 30 000 znaků)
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
        lt = self.tapo.lights()
        self.pub_lights(lt)
        return self.send({"t": int(time.time()), "lt": lt, "src": "pi"})

    def pub_lights(self, lt=None, force=False):
        """0.43 (Petr: „na hodinkách obrazovku se světly, ať se dá ťuknout“): stav světel i do ntfy <téma>-lt pro dlaždici
        Světla na hodinkách – jen při změně (nebo po povelu z hodinek), jinak nejvýš jednou za 30 min."""
        try:
            lt = self.tapo.lights() if lt is None else lt
            key = json.dumps([[x["n"], x["on"]] for x in lt], ensure_ascii=False)
            now = time.time()
            if not force and key == getattr(self, "_lt_key", None) and now - getattr(self, "_lt_t", 0) < 1800:
                return
            t = conf().get("NTFY_TOPIC", "")
            if not t or not lt:
                return
            self._lt_key, self._lt_t = key, now
            threading.Thread(target=ntfy_post, args=(t + "-lt", json.dumps({"t": int(now), "lt": [{"n": x["n"], "on": x["on"]} for x in lt]},
                                                                             ensure_ascii=False), "svetla"), daemon=True).start()
        except Exception as e:
            log("Světla do ntfy:", type(e).__name__, str(e)[:80])

    def diag(self):
        """0.38: živý pohled do Raspberry pro aplikaci (jen když je stránka otevřená)"""
        try:
            M_ = mem_num()
            try:
                prev = open(BBOX + ".minule").read()
                prev_t = int(os.path.getmtime(BBOX + ".minule"))
            except OSError:
                prev, prev_t = "", 0
            up = float(open("/proc/uptime").read().split()[0])
            ct_, db_ = cpu_temp(), wifi_dbm()
            try:
                with LOCK:
                    ru_ = dict(((ST_REF or {}).get("sched") or {}).get("rules") or {})
            except Exception:
                ru_ = {}
            lv_ = pi_levels(ru_, M_.get("MemAvailable"), ct_, db_)       # 0.64: verdikty podle pravidel od hlídače
            self.send({"pid": {"t": int(time.time()), "ver": VER, "up": int(up), "lv": lv_,
                               "log": [x[:160] for x in LOGBUF[-60:]],
                               "mem": {"av": M_.get("MemAvailable"), "tot": M_.get("MemTotal"),
                                       "sw": M_.get("SwapTotal", 0) - M_.get("SwapFree", 0), "swt": M_.get("SwapTotal")},
                               "rss": next((int(l.split()[1]) // 1024 for l in open("/proc/self/status") if l.startswith("VmRSS:")), None),
                               "load": float(open("/proc/loadavg").read().split()[0]), "temp": ct_, "thr": throttled(),
                               "net": NET_STATE, "out": NET_OUT[-15:], "dbm": db_,
                               "h": HEALTH[::2][-144:], "prev": prev[-3500:], "prev_t": prev_t,
                               "gr": GWRTT[-1440:], "rtest": RTEST["run"]}})
        except Exception as e:
            log("Pohled do Raspberry: chyba", type(e).__name__, str(e)[:80])

    def ctl(self, what):
        """0.38: restart programu / Raspberry z aplikace (potvrzený tlačítkem)"""
        ev("ctl", True, what)
        log("Z aplikace: " + {"restart": "restart programu", "reboot": "restart Raspberry", "vypni": "vypnutí Raspberry"}.get(what, what))
        self.send({"pid": {"t": int(time.time()), "ctl": what}})
        time.sleep(2)
        if what in ("reboot", "vypni"):
            _sh(["systemctl", "reboot" if what == "reboot" else "poweroff"])
        else:
            os._exit(0)                                        # systemd ho do 10 s spustí znovu

    def command(self, m):
        n, on = m.get("n"), bool(m.get("on"))
        if time.time() - float(m.get("t") or 0) > 120:      # starý povel neplatí
            return
        r = self.tapo.set(n, on, "z webu")
        if GEN and r is not None:
            GEN.p7_ext(n, on)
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
                    if isinstance(m, dict) and "fst" in m:
                        self.flip_on, self.flip_t = bool(m["fst"]), time.time()   # 0.17: je Flip připojený?
                    elif isinstance(m, dict) and "n" in m:
                        threading.Thread(target=self.command, args=(m,), daemon=True).start()
                    elif isinstance(m, dict) and m.get("gen") and GEN and time.time() - float(m.get("t") or 0) < 300:
                        GEN.cmd(str(m["gen"]))
                    elif isinstance(m, dict) and "pidiag" in m:   # 0.38: stránka 🍓 v aplikaci – živý pohled do Raspberry
                        threading.Thread(target=self.diag, daemon=True).start()
                    elif isinstance(m, dict) and m.get("pictl") == "router" and time.time() - float(m.get("t") or 0) < 120:
                        threading.Thread(target=lambda: self.send({"pid": {"t": int(time.time()), "ctl": "router",
                                                                           "ok": 1 if router_reboot("z aplikace") else 0}}), daemon=True).start()
                    elif isinstance(m, dict) and m.get("pictl") == "rcfg" and time.time() - float(m.get("t") or 0) < 120:
                        threading.Thread(target=lambda: self.send({"pid": {"t": int(time.time()), "ctl": "rcfg", "ok": 1,
                                                                           "rcfg": router_cfg()}}), daemon=True).start()
                    elif isinstance(m, dict) and m.get("pictl") in ("rtest1", "rtest2") and time.time() - float(m.get("t") or 0) < 120:
                        self.send({"pid": {"t": int(time.time()), "ctl": m["pictl"], "ok": 0 if RTEST["run"] else 1}})
                        threading.Thread(target=router_test, args=(m["pictl"],), daemon=True).start()
                    elif isinstance(m, dict) and m.get("pictl") == "camtest" and CAMW and time.time() - float(m.get("t") or 0) < 120:
                        CAMW.test_to = time.time() + 300    # 0.66: zkouška světla podle kamery
                        ev("camw", None, "zkouška 5 min – projdi před kamerou u vchodu")
                        self.send({"pid": {"t": int(time.time()), "ctl": "camtest", "ok": 1}})
                    elif isinstance(m, dict) and m.get("pictl") in ("restart", "reboot", "vypni") and time.time() - float(m.get("t") or 0) < 120:
                        threading.Thread(target=self.ctl, args=(m["pictl"],), daemon=True).start()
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
        if rl and self.st.get("rl") != rl:                  # 0.54: zapamatovat – po restartu se hned připojí
            with LOCK:
                self.st["rl"] = rl

    def handle(self, topic, msg, t=None):
        if topic.endswith("-wake"):                       # 0.30: tlačítko ⚡ Načíst na webu → balík dat hned
            if PKT is not None and time.time() - float(t or time.time()) < 300:
                PKT.last = 0
                log("Načíst z webu: posílám balík dat hned")
            return
        if topic.endswith("-geo"):
            m = str(msg or "").lower()
            if ("prij" in m or "odj" in m) and time.time() - float(t or time.time()) < 12 * 3600:
                with LOCK:                                  # 0.16: kamery podle příjezdu / odjezdu
                    if float(t or time.time()) >= float((self.st.get("geo_ev") or {}).get("t") or 0):
                        self.st["geo_ev"] = {"ev": "prijezd" if "prij" in m else "odjezd", "t": float(t or time.time())}
            if "prij" in m and time.time() - float(t or time.time()) < 10 * 60 and self.st.get("geo_disp") != float(t or 0):
                # 0.76 (Petr 29. 12.: „příjezd ať je povel zjistit aktuální stav a hláška přijde rychle a aktuální“): hlídač hned,
                # s čerstvým balíkem dat (wake) – nečeká se na :03, :13 …
                with LOCK:
                    self.st["geo_disp"] = float(t or 0)
                threading.Thread(target=dispatch, args=(conf(), self.st, True), daemon=True).start()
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
        if topic.endswith("-cmd") and o.get("n"):
            # 0.43: světlo z hodinek (dlaždice Světla) – podle jména, povel starší než 2 min neplatí
            if time.time() - float(o.get("t") or 0) > 120:
                return
            r = self.tapo.set(str(o["n"]), bool(o.get("on")), "z hodinek")
            ev("hod", r is not None and r == (1 if o.get("on") else 0), f"{o['n']} {'zap' if o.get('on') else 'vyp'}")
            self.relay.pub_lights(force=True)
            self.relay.send_lights()
        elif topic.endswith("-cmd"):
            oid = int(o.get("id") or 0)
            with LOCK:
                if oid <= self.st.get("cmd_done", 0) or time.time() - oid > 3 * 3600:
                    return
                self.st["cmd_done"] = oid
            r = self.tapo.set(str(o.get("ip") or ""), bool(o.get("on")), o.get("why") or "povel hlídače")
            if GEN and r is not None:
                GEN.p7_ext(str(o.get("ip") or ""), bool(o.get("on")), o.get("why") or "povel hlídače")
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
                req = urllib.request.Request(f"https://ntfy.sh/{t}-cmd,{t}-pis,{t}-geo,{t}-wake/json" + (f"?since={since}" if since else ""))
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

    def p7_warm(self):
        """0.56 (Petr 20. 12.: „studený motor houpe, někdy zhasne – zátěž se zpožděním, třeba 30 s, měnit na stránce nabíjení“):
        s od naskočení zásuvky 7 do zapnutí – z rozvrhu od hlídače (gen.warm = nastavení gen_zahrati_s), jinak 30 s."""
        with LOCK:
            w = ((self.st.get("sched") or {}).get("gen") or {}).get("warm")
        try:
            return max(0, int(w)) if w is not None else 30
        except (TypeError, ValueError):
            return 30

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
            self.start_t, self.p7_done, self.p7_seen_run, self.p7_warned, self.p7_no = time.time(), False, False, False, set()
            self.p7_first_off, self.p7_gap = False, True       # 0.62, 0.67
            self.p7_keep = self.p7_hold = self.p7_said = False
            log("Generátor: Start – hlídám zásuvku 7 (naskočí s motorem)")
            ev("gen", True, "start")
        elif c == "keep":
            # 0.67 (Petr 26. 12.: „manuální tlačítko, které vypne vypínání, pokud je jedna už nabitá“): jen pro toto nabíjení
            self.p7_keep = True
            on_ = getattr(self, "p7_first_off", False) and not getattr(self, "p7_hold", False)
            log("Generátor: nabíjet dál až do plna" + (" – zapínám zásuvku 7" if on_ else ""))
            ev("gen", True, "nabíjet dál až do plna")
            if on_:
                self.p7_first_off = self.p7_said = False
                if PWR:
                    PWR.pokracuj()                            # 0.87
                threading.Thread(target=lambda: self.tapo.set(self.cfg()[1], True, "nabíjet dál až do plna"), daemon=True).start()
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
                if r == 0:
                    self.p7_vyp("zmáčkl jsi v aplikaci Stop")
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

    def p7_hunt_start(self, p7):
        th = getattr(self, "p7_th", None)
        if th and th.is_alive():
            return
        self.p7_th = threading.Thread(target=self.p7_hunt, args=(p7, getattr(self, "start_t", 0)), daemon=True)
        self.p7_th.start()

    def p110_ips(self, p7):
        """0.63 (Petr 24. 12.: zásuvka 7 byla na .104, router ji hlásil jako „P110“, na ping odpovídala, ale rychlou kontrolou portu
        (0,6 s) neprošla a Raspberry se k ní vůbec nepřihlásilo): adresy, které router hlásí jako Tapo bez čísla (nebo s číslem 7)
        a nejsou adresou jiné známé očíslované zásuvky."""
        try:
            nm_ = dict(WD.names) if WD is not None else {}
        except Exception:
            nm_ = {}
        known = {d.get("ip") for k, d in (self.tapo.dev or {}).items() if k.split("@")[0] != dev_key(p7)}
        return sorted({v.get("ip") for v in nm_.values() if v.get("ip") and v.get("ip") not in known and (
            dev_key(v.get("n")) == dev_key(p7) or re.match(r"^(P1\d\d|P3\d\d|Tapo)", str(v.get("n") or "")))})

    def p7_test(self, ip, p7):
        """0.63: test adresy – ping, port 80 za 0,6 s a za 3 s, přihlášení (až 3 s) a číslo. Když je to zásuvka 7, zapamatuje ji."""
        tc = lambda t: tapo_port(ip, t)[0]
        try:
            pg = WD.ping(ip)[0] > 0 if WD is not None else None
        except Exception:
            pg = None
        a_, b_ = tc(0.6), tc(3)
        r = self.tapo.probe(ip, to=3)
        er = str((getattr(self.tapo, "lerr", {}) or {}).get(ip) or "")[:60]
        nm_ = (r["name"].split(")")[0] + ")" if r["name"].startswith("(") else r["name"][:12]) if r else ""
        txt = (f".{ip.rsplit('.', 1)[-1]}: ping {'ano' if pg else 'ne' if pg is False else '?'}, port 80 za 0,6 s {'ano' if a_ else 'ne'}, "
               f"za 3 s {'ano' if b_ else 'ne'}, přihlášení " + (f"ano – {nm_}" if r else f"ne ({er})"))
        ok = bool(r and dev_key(r["name"]) == dev_key(p7))
        if ok:
            r["t"] = time.time()
            self.tapo.dev[dev_key(p7)] = r
            with LOCK:
                self.st["p7_ip"] = ip
                self.st["tapo"] = dict(self.tapo.dev)
        return ok, txt

    def p7_bg(self, p7):
        """0.63: mimo nabíjení každých 5 min – adresy z p110_ips otestovat; výsledek do událostí, když se změnil."""
        try:
            for ip in self.p110_ips(p7):
                ok, txt = self.p7_test(ip, p7)
                last = self.__dict__.setdefault("p7_bgl", {})
                if last.get(ip) != txt:
                    last[ip] = txt
                    log("Zásuvka 7 – test adresy " + txt)
                    ev("gen7", True if ok else None, f"test {txt}")
        except Exception as e:
            log("Zásuvka 7 – test:", type(e).__name__, str(e)[:100])

    def p7_why_txt(self, p7):
        """0.61: proč zásuvka 7 nenaskočila – celý důvod (hlídač ho už nezkracuje)."""
        H = getattr(self, "p7_stat", None) or {}
        bad = [f".{ip.rsplit('.', 1)[-1]} {w}" for ip, w in sorted((H.get("why") or {}).items())]
        oth = sorted(set((H.get("other") or {}).values()))
        tst = "; ".join((H.get("test") or {}).values())
        return (f"kol hledání {H.get('n', 0)}, v síti odpovídá {H.get('live', 0)} adres; "
                + (f"test adres z routeru: {tst}; " if tst else "")
                + (f"nejde přečíst: {'; '.join(bad)}; " if bad else "")
                + (f"jiná čísla: {', '.join(oth)}" if oth else "žádné zařízení Tapo s číslem nenašel")
                + f" – s číslem {p7} žádné")

    def p7_hunt(self, p7, run_t):
        """0.61: hledání zásuvky 7 podle čísla po Startu – port 80 na celé síti (jen spojení, bez přihlášení), pak přihlášení ke všem,
        které odpovídají (kromě těch, kde už v tomto běhu bylo jiné číslo), a přečtení čísla. Po 5 s znovu, dokud ji nenajde,
        motor neběží nebo nepřišel nový Start."""
        pre = self.tapo.subnet()
        H = self.p7_stat = {"n": 0, "live": 0, "why": {}, "other": {}}

        op = lambda ip: ip if tapo_port(ip, 0.6)[0] else None
        go = lambda: time.time() < self.active_until and getattr(self, "start_t", 0) == run_t and not self.p7_seen_run
        while go():
            H["n"] += 1
            with ThreadPoolExecutor(16) as ex:
                live = [x for x in ex.map(op, [pre + str(i) for i in range(2, 255)]) if x]
            H["live"] = len(live)
            # 0.63: adresy, které router hlásí jako Tapo bez čísla, zkusit přímo (i když rychlou kontrolou portu neprošly)
            for ip_ in [x for x in self.p110_ips(p7) if x not in live and x not in H["other"]]:
                if not go():
                    return
                ok_, tx_ = self.p7_test(ip_, p7)
                H.setdefault("test", {})[ip_] = tx_
                if ok_:
                    log(f"Generátor: zásuvka {p7} nalezena (adresa z routeru) – {tx_}")
                    ev("gen7", True, f"({p7}) nalezena podle routeru – {tx_}")
                    return
            for ip_ in live:
                if not go():
                    return
                if ip_ in H["other"]:
                    continue
                r = self.tapo.probe(ip_)
                if not r:
                    H["why"][ip_] = "přihlášení nejde (" + str((getattr(self.tapo, "lerr", {}) or {}).get(ip_) or "bez jména")[:50] + ")"
                    continue
                H["why"].pop(ip_, None)
                if dev_key(r["name"]) != dev_key(p7):
                    H["other"][ip_] = r["name"].split(")")[0] + ")" if r["name"].startswith("(") else r["name"][:12]
                    continue
                r["t"] = time.time()
                self.tapo.dev[dev_key(p7)] = r
                with LOCK:
                    self.st["p7_ip"] = ip_
                    self.st["tapo"] = dict(self.tapo.dev)
                log(f"Generátor: zásuvka {p7} nalezena podle čísla na .{ip_.rsplit('.', 1)[-1]} (kolo {H['n']})")
                ev("gen7", True, f"({p7}) nalezena podle čísla na .{ip_.rsplit('.', 1)[-1]} (kolo {H['n']})")
                return
            time.sleep(5)

    def p7_t0(self):
        """0.68: odkdy má zásuvka 7 proud = rozběh motoru (hlásí generátor); motor stojí → None; stav neznámý → od Startu"""
        st_ = getattr(self, "start_t", 0) or 0
        if self.motor == 0:
            return None
        return max(st_, self.motor_t or 0) if self.motor == 1 else st_

    def p7_vyp(self, duvod, poslat=True):
        """0.83 (Petr 31. 12.: „když se zásuvka 7 vypne, chci mít o tom info a důvod – ta zpráva musí přijít okamžitě“): jediné místo zprávy,
        hned po vypnutí a přímo z chaty; za jedno vypnutí jednou. poslat=False: zprávu právě poslal hlídač (dochází benzín)."""
        if getattr(self, "p7_said", False):
            return
        self.p7_said = True
        if not poslat:
            return
        p7 = self.cfg()[1]

        def go():
            t_ = f"🔌 Vypni generátor – zásuvka {p7} je vypnutá"
            ev("alert", ntfy_push(t_, f"Nabíjení skončilo. Důvod: {duvod}. (Raspberry)", 4, "electric_plug"), t_)
        threading.Thread(target=go, daemon=True).start()

    def p7_ext(self, name, on, why=""):
        """0.67: zásuvku 7 někdo přepnul povelem (rukou z aplikace, hlídač – dochází benzín): vypnutou Raspberry samo znovu nezapne
        (dokud ji povel nezapne nebo nezačne nové nabíjení)"""
        d, p7 = self.tapo.find(name), self.tapo.find(self.cfg()[1])
        if d and p7 and d.get("ip") == p7.get("ip"):
            self.p7_hold = not on
            if on:
                self.p7_said = False
                if PWR:
                    PWR.pokracuj()                            # 0.87: dolitý benzín → hlídač zásuvku zapnul, nabíjí se dál
            else:
                w_ = str(why or "")
                if PWR and w_.startswith("benzín"):
                    PWR.konec()                               # 0.87
                self.p7_vyp("zmáčkl jsi v aplikaci Stop" if w_.startswith("Stop") else w_ or "vypnul jsi ji v aplikaci", poslat=not w_.startswith("benzín"))

    def p7_state(self, ip):
        """0.67: → (zapnutá?, kolik s už je zapnutá); (None, 0) = nejde přečíst"""
        try:
            r = self.tapo.k(ip).call("get_device_info")
            if r.get("error_code") != 0:
                raise IOError(str(r)[:80])
            i = r.get("result") or {}
            return bool(i.get("device_on")), int(i.get("on_time") or 0)
        except Exception as e:
            self.tapo.klap.pop(ip, None)
            log("Zásuvka 7: stav nejde přečíst", type(e).__name__, str(e)[:80])
            return None, 0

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
            th_ = getattr(self, "bg_th", None)
            if now - getattr(self, "bg_t", 0) >= 300 and not (th_ and th_.is_alive()):
                self.bg_t = now                               # 0.63: test adres zásuvky 7 i mimo nabíjení
                self.bg_th = threading.Thread(target=self.p7_bg, args=(p7,), daemon=True)
                self.bg_th.start()
            if getattr(self, "watch", False):
                log("Generátor: konec sledování zásuvky")
                self.watch = False
            return
        self.watch = True
        if now - getattr(self, "last_try", 0) < 3:
            return
        self.last_try = now
        d = self.tapo.find(p7)
        if d:
            with LOCK:
                self.st["p7_ip"] = d["ip"]                    # 0.23: poslední adresa zásuvky 7 (příště zkusit nejdřív ji)
        with LOCK:
            ip7 = d["ip"] if d else self.st.get("p7_ip")
        up = bool(ip7) and tapo_port(ip7, 0.8)[0]
        # 0.59 (Petr 22. 12.: „zásuvka 7 nesepnula po 30 s, musel jsem ručně“ – Raspberry se o ni ani nepokusilo, přitom kontrola
        # Wi‑Fi hlásila „připojilo se (7) Nabíjení“): po výměně routeru má zásuvka novou adresu a hledání nových adres ji
        # přeskakovalo (adresa patřila podle starého seznamu jinému zařízení). Když na známé adrese neodpovídá, zkusí adresy,
        # kde ji vidí kontrola Wi‑Fi (WD – podle jména); po 2 min bez zásuvky jedna zpráva, kterou adresu zkoušelo.
        # 0.61 (Petr 23. 12.: „zásuvky jsou očíslované – Raspberry má hledat podle čísla“; zásuvka 7 byla připojená a Raspberry ji
        # hodinu nenašlo): na známé adrese neodpovídá → hledání podle čísla – přihlásí se ke každému zařízení v síti (nic nepřeskočí,
        # ani adresy, které tabulka přiřazuje jinému zařízení) a čte číslo; každých 5 s znovu, dokud ji nenajde. Dřív zkoušelo jen
        # adresy mimo tabulku a jména z kontroly Wi‑Fi.
        # 0.61: na známé adrese něco odpovídá → ověřit číslo (jednou za běh) – na staré adrese může být jiné zařízení
        if up and (not d or (d.get("t") or 0) < (getattr(self, "start_t", 0) or 0)):
            r = self.tapo.probe(ip7)
            if r and dev_key(r["name"]) == dev_key(p7):
                r["t"] = now
                self.tapo.dev[dev_key(p7)] = r
                d = r
            else:
                up = False                                    # jiné zařízení / přihlášení nejde → starou adresu zapomenout, hledá se podle čísla
                self.tapo.dev.pop(dev_key(p7), None)
                with LOCK:
                    self.st.pop("p7_ip", None)
        if not up:
            self.p7_hunt_start(p7)
        # 0.68 (Petr 28. 12.: „udělej“ – 27. 12. hláška přišla, když motor po Startu ještě stál (dolévání benzínu), a pak, když se zastavil):
        # 2 min od rozběhu motoru; motor stojí nebo zásuvka v tomhle nabíjení už naskočila → bez hlášky
        t0_ = self.p7_t0()
        if not up and t0_ and not getattr(self, "p7_warned", False) and not getattr(self, "p7_seen_run", False) and now - t0_ > 120:
            self.p7_warned = True
            ev("gen7", False, f"({p7}) nenaskočila do 2 min – " + self.p7_why_txt(p7))
        if up:
            if getattr(self, "p7_gap", True):                 # 0.67: právě naskočila (start motoru nebo krátký výpadek) → skutečný stav
                on_, sec_ = self.p7_state(ip7)
                if on_ is None:
                    return                                    # nepřečteno → za chvíli znovu
                self.p7_gap = False
                if on_ and sec_ < 120 and not getattr(self, "p7_first_off", False):
                    r = self.tapo.set(p7, False, "naskočila s motorem zapnutá – nejdřív zahřát motor")
                    ev("gen7", r == 0, f"({p7}) naskočila zapnutá – vypínám, zapne se až po zahřátí motoru")
                    self.p7_done, self.up_t = False, now
                elif not on_ and getattr(self, "p7_done", False) and not getattr(self, "p7_first_off", False) and not getattr(self, "p7_hold", False):
                    self.p7_done, self.up_t = False, now      # po výpadku naskočila vypnutá → po zahřátí znovu zapnout
            self.down_t = 0
            self.p7_seen = now                                # 0.17: pro upozornění „generátor se zastavil“
            self.p7_seen_run = True
            # 0.62 (hlídač 6.508, Petr 24. 12.: „nabíjet obě, jen dokud se nabíjejí obě – až se jedna nabije, konec“): plán zvolil
            # tenhle způsob (sched gen.first) → jakmile je první River plná, zásuvku 7 vypnout (jednou za běh)
            with LOCK:
                g_ = dict((self.st.get("sched") or {}).get("gen") or {})
            why_ = PWR.end_why(int(g_.get("first") or 0), g_.get("tgt")) if PWR else ""
            if why_ and not getattr(self, "p7_keep", False) and getattr(self, "p7_done", False) and not getattr(self, "p7_first_off", False):
                r = self.tapo.set(p7, False, "nabíjení podle plánu končí")
                self.p7_first_off = r == 0
                if r == 0:
                    PWR.konec()                               # 0.87
                    self.p7_vyp(why_)
                ev("gen7", r == 0, f"({p7}) vyp – {why_}")
                log("Generátor: vypínám zásuvku 7 –", why_)
                return
            if getattr(self, "p7_first_off", False) or getattr(self, "p7_hold", False):
                return
            if not getattr(self, "p7_done", False):
                # 0.40 (Petr 9. 12.: „motor chvíli kolísá – prodlužme o 15 s, ať se promaže“): zapnout až P7_WARM s po naskočení
                self.up_t = getattr(self, "up_t", 0) or now
                wm_ = self.p7_warm()                          # 0.56: zahřátí z nastavení (hlídač)
                if now - self.up_t < wm_:
                    return
                r = self.tapo.set(p7, True, f"zásuvka generátoru naskočila, motor {wm_} s zahřátý")
                mot_ = self.motor == 1 and self.motor_t
                el = int(now - ((self.motor_t if mot_ else getattr(self, "start_t", 0)) or now))
                ev("gen7", r == 1, f"({p7}) zap {el} s po {'rozběhu motoru' if mot_ else 'Startu'} (po {wm_} s zahřátí)")
                self.p7_done = r == 1
                if r == 1:
                    self.p7_said = False
                self.relay.send_lights()
        else:
            self.up_t, self.p7_gap = 0, True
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


def rada_menic(al):
    """0.86 / hlídač 7.30 (Petr 1. 1. 2027: rady a zprávy = co udělat, kdy a proč): JEDINÉ místo – co udělat při alarmu měniče Victron
    → (nadpis, důvod). Bez importů (hlídač si funkci načte odsud)."""
    a = al.upper()
    if "OVERLOAD" in a:
        return "Vypni hned velké spotřebiče – měnič je přetížený", "Jinak se měnič vypne a chata zůstane bez 230 V."
    if "SHORT" in a:
        return "Odpoj hned spotřebiče od měniče – hlásí zkrat", "Pak je zapojuj po jednom, ať najdeš vadný."
    if "HIGH_TEMP" in a:
        return "Vypni velké spotřebiče a nech měnič vychladnout", "Přehřívá se a mohl by se vypnout, pak by chata zůstala bez 230 V."
    if a.startswith("LOW") and "TEMP" not in a and "AC_OUT" not in a:
        return "Přepni hned chatu na River – měnič hlásí slabou baterii", "Jinak se měnič vypne a chata zůstane bez 230 V."
    return "Zkontroluj měnič – hlásí " + (al or "poruchu"), "Mohl by se vypnout, pak by chata zůstala bez 230 V."


def nadpis_prio(title, prio):
    """0.84 / hlídač 7.27 (Petr 1. 1. 2027: „5. !!!, 4. !!, 3. !“): JEDINÉ místo – důležitost poznat z nadpisu oznámení. Bez importů
    (hlídač si funkci načte odsud)."""
    return {5: "!!! ", 4: "!! ", 3: "! "}.get(prio, "") + title


def ef_ac_in(celkem, ac):
    """0.83 / hlídač 7.22 (Petr 31. 12.: „malá se vůbec nenabíjela“ – EcoFlow u ní visel příjem ze zásuvky 108 W, i když celkový příjem
    byl 0 W): JEDINÉ místo – když River celkem nic nebere, nebere nic ani ze zásuvky. Bez importů (hlídač si funkci načte odsud)."""
    return 0.0 if celkem is not None and celkem <= 0 else ac


def rozdel_vykon(avail, need, outw, rng):
    """0.57 / hlídač 6.479 (Petr 21. 12.: „má se to rozdělovat tak, aby bylo nabíjení co nejhospodárnější – platí i pro malou
    River“): JEDINÉ místo výpočtu rozdělení výkonu generátoru mezi River – používá ho Raspberry (řízení), záloha v hlídači
    i model nabíjení v plánu (hlídač si funkci načte z tohoto souboru). Bez importů a bez stavu.
    avail = W pro River celkem, need = {River: chybějící Wh} (podle toho skončí spolu → generátor běží nejkratší dobu),
    outw = {River: W, které teď dodává chatě} (dostane je navíc), rng = {River: (min W, max W)}. Vrací {River: W} po 10 W."""
    plan, left, todo = {}, avail, dict(need)
    while todo:
        tot = sum(todo.values())
        le_ = max(0.0, left - sum(outw.get(sn, 0.0) for sn in todo))
        cand = {sn: (le_ * n / tot if tot > 0 else le_ / len(todo)) + outw.get(sn, 0.0) for sn, n in todo.items()}
        clamp = {sn: max(rng[sn][0], min(rng[sn][1], w)) for sn, w in cand.items()}
        fixed = [sn for sn in todo if clamp[sn] != cand[sn]]
        if not fixed:
            plan.update(clamp)
            break
        for sn in fixed:
            plan[sn] = clamp[sn]
            left -= clamp[sn]
            del todo[sn]
        left = max(0.0, left)
    # 5.138: jen když se opravdu nevejdou ani minima – nejvíc chybějící dostane zbytek, ostatní minimum
    if sum(rng[sn][0] for sn in plan) > avail + 1 and len(plan) > 1:
        keep = max(plan, key=lambda sn: need[sn])
        mins = sum(rng[sn][0] for sn in plan if sn != keep)
        plan = {sn: (min(rng[sn][1], max(rng[sn][0], avail - mins)) if sn == keep else rng[sn][0]) for sn in plan}
    return {sn: int(round(w / 10) * 10) for sn, w in plan.items()}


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
        self.end_p7 = False                 # 0.87: skončila vypnutím zásuvky 7 (ne Stopem) → „Nabíjet dál“ / dolitý benzín ji smí obnovit
        self.pig_o = None                   # 0.87: poslední hlášení o nabíjení
        self.msgs = [0, 0]                  # zpráv, bajtů (pro odhad dat)
        self.last_pig = 0
        self.last_ask = 0
        self.ctl_on = False

    def reset(self):
        self.first = None                   # od kdy se nabíjí
        self.nul = set()                    # 0.76: River, které po startu generátoru potvrdily nejmenší výkon
        self.rych = False                   # 0.76: některá ještě ne → smyčka po 2 s
        self.dip = None
        self.sig = None
        self.plan_t = 0
        self.nd = {}                        # sn → od kdy nebere (nezapojená)
        self.low = {}                       # sn → od kdy bere málo (pojistka 200 W)
        self.seen = {}                      # sn → kdy naposledy brala (> 20 W) během relace
        self.soc0 = {}                      # 0.67: velká River → % na začátku relace (první čerstvý údaj)
        self.socs = {}
        self.plan = {}

    def end_why(self, first, tgt):
        """0.67: má nabíjení skončit? JEDINÉ místo. Počítají se velké River, které měly na začátku pod 95 % (nabitá se nepočítá):
          • dvě a plán chce „dokud se nabíjejí obě“ (first) → konec, jakmile je jedna plná (≥ 99 %);
          • jen jedna a plán poslal cíl (tgt = [konec čísla River, %]) → konec na cíli. → důvod, nebo prázdné."""
        con = [sn for sn, v in self.soc0.items() if v < 95 and sn in self.seen]
        if len(con) >= 2:
            return "první River plná, dál by se nabíjela jen jedna" if first and any((self.socs.get(sn) or 0) >= 99 for sn in con) else ""
        if len(con) == 1 and len(self.soc0) >= 2 and isinstance(tgt, (list, tuple)) and len(tgt) == 2 and con[0].endswith(str(tgt[0])):
            s_, g_ = self.socs.get(con[0]) or 0, float(tgt[1])
            if self.soc0[con[0]] < g_ <= s_:
                return f"River má {s_:.0f} %, cíl {g_:.0f} % – vydrží do přepnutí na druhou, ta je nabitá"
        return ""

    # --- rozvrh od hlídače ---
    def par(self):
        with LOCK:
            g = dict((self.st.get("sched") or {}).get("gen") or {})
            t = float((self.st.get("sched") or {}).get("t") or 0)
        return g, t

    def cmd(self, c):
        a = c.split(":")
        if a[0] == "start":
            self.start_t, self.end_t, self.end_p7 = time.time(), None, False
            if len(a) > 1 and a[1] in ("lpg", "plyn", "benzin"):
                self.fuel = "lpg" if a[1] in ("lpg", "plyn") else "benzin"
            self.reset()
        elif a[0] == "stop":
            self.stop_t = time.time()
            self.end_t, self.end_p7 = self.end_t or time.time(), False

    def konec(self):
        """0.87 (Petr 1. 1. 2027: generátor vypnul po konci podle plánu a přišlo falešné „sám se zastavil“): zásuvku 7 vypnulo Raspberry
        (end_why) nebo hlídač (dochází benzín) = konec nabíjení. Zastavení motoru potom je v pořádku; další nabíjení až novým Startem."""
        if self.start_t and not self.end_t:
            self.end_t, self.end_p7 = time.time(), True

    def pokracuj(self):
        """0.87: zásuvka 7 je po takovém konci povelem zase zapnutá („Nabíjet dál až do plna“, dolitý benzín) → totéž nabíjení běží dál"""
        if self.end_p7:
            self.end_t, self.end_p7 = None, False

    def po_konci(self, now):
        """0.87: motor po konci podle plánu ještě běží → konec se hlásí dál (à 15 s), ať hlídač zásuvku 7 znovu nezapne a v aplikaci
        zůstane „Nabíjet dál“. Dřív ho hlásila běžící relace."""
        if self.end_p7 and self.pig_o and getattr(GEN, "p7_first_off", False) and now - getattr(GEN, "p7_seen", 0) < 45 and now - self.last_pig >= 15:
            self.last_pig = now
            self.pig_o.update(c=0, end=1, keep=0, t=int(now))
            self.relay.send({"pig": self.pig_o})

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
        ac = ef_ac_in(ef_pick(q, ("pd.wattsInSum",)), ef_pick(q, ("inv.inputWatts",)))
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
            time.sleep(2 if self.cl and self.rych else 10)

    def step(self):
        now = time.time()
        g, _ = self.par()
        C = g.get("c") if isinstance(g.get("c"), dict) else None
        act = self.active(now)
        if not act:
            self.po_konci(now)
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
        if now - self.last_ask > (6 if self.rych else 30):
            self.ask()
        V = {sn: self.val(sn) for sn in R}
        G = self.val(gsn)
        ctl = [sn for sn in R if V[sn]["fresh"] and V[sn]["soc"] is not None]
        if not act:
            self.rych = False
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
        # 0.76 (Petr 29. 12.: „jakmile naběhne generátor, dát hned povel všem třem River na minimum“ – ŽLUT začala na 700 W, i když hlásila
        # nastavených 200 W): povel se pošle vždy, ať River hlásí cokoli; která není ve spojení, dostane ho hned, jak se ozve
        if not man and not (self.first and now - self.first >= 30):
            for sn in [x for x in ctl if x not in self.nul]:
                ok = self.put(sn, R[sn]["safe"])
                if ok:
                    self.nul.add(sn)
                    with self.lk:                           # hlášený výkon už neplatí – platí potvrzený povel
                        (self.q.get(sn) or {}).get("q", {}).pop("mppt.cfgChgWatts", None)
                ev("genw", ok, f"start: {R[sn]['nm']} na minimum {R[sn]['safe']} W")
            now = time.time()
        self.rych = not man and bool(set(R) - self.nul) and now - self.start_t < 600 and not (self.first and now - self.first >= 30)
        fuel = self.fuel or ("lpg" if C.get("fuel") == "lpg" else "benzin")
        bud = float((C.get("bud") or {}).get(fuel) or 0)
        gw = G["gw"] if G["fresh"] else None
        for sn in ctl:
            if V[sn]["acw"] > 20:
                self.seen[sn] = now
        rv_sum = sum(V[sn]["acw"] for sn in ctl)
        charging = (gw is not None and gw > 100) or rv_sum > 150
        if charging:
            self.chg_t = now                                  # 0.17: kdy naposledy nabíjel (upozornění „generátor se zastavil“)
        self.full = bool(ctl) and all(V[sn]["soc"] >= 99 for sn in ctl)
        self.socs = {sn: V[sn]["soc"] for sn in ctl}             # 0.62: % River pro „dokud se nabíjejí obě“
        for sn in ctl:
            if not R[sn]["small"]:
                self.soc0.setdefault(sn, V[sn]["soc"])           # 0.67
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
            if out_:                                          # 0.58 / hlídač 6.481: nezapojená se nepočítá, ani když zbyla sama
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
        plan = rozdel_vykon(avail, nd_, outw, {sn: (R[sn]["mn"], R[sn]["mx"]) for sn in con})   # 0.57: jediné místo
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
        self.pig_o = {"c": 1 if on else 0, "end": 1 if getattr(GEN, "p7_first_off", False) else 0, "keep": 1 if getattr(GEN, "p7_keep", False) else 0,   # 0.67: skončilo podle plánu
                                  "t": int(now), "ver": VER,
                                 "gw": round(G["gw"]) if G and G.get("fresh") and G.get("gw") is not None else None,
                                 "bud": round(bud) if bud is not None else None,
                                 "w": {s6(sn): self.cur(sn, V[sn]) for sn in R if V.get(sn) and V[sn]["fresh"]},
                                 "p": {s6(sn): w for sn, w in self.plan.items()},
                                 "in": {s6(sn): round(V[sn]["acw"]) for sn in R if V.get(sn) and V[sn]["fresh"]},
                                 "soc": {s6(sn): round(V[sn]["soc"]) for sn in R if V.get(sn) and V[sn]["fresh"] and V[sn]["soc"] is not None}}
        self.relay.send({"pig": self.pig_o})


PWR = None


# ---------- krok 4: Bluetooth – teploměry Xiaomi a měnič Victron (jako Flip) ----------
BLE_FILE = "/etc/chata-pi/ble.json"          # klíče od Flipu (tlačítko „Předat klíče Raspberry“), práva 600
BLE_PORT = 8099
MI_UUID = "0000fe95-0000-1000-8000-00805f9b34fb"
VICTRON_ID = 0x02E1
try:
    import bleak                                         # balíček python3-bleak
    HAVE_BLE = True
except ImportError:
    HAVE_BLE = False


def ble_keys():
    try:
        return json.load(open(BLE_FILE))
    except (OSError, ValueError):
        return {}


def hexb(s):
    h = re.sub(r"[^0-9a-fA-F]", "", str(s or ""))
    return bytes.fromhex(h) if len(h) % 2 == 0 else b""


def mi_parse(sd, mac, key):
    """MiBeacon (service data 0xFE95) teploměru Xiaomi LYWSD03MMC – šifrované AES-CCM klíčem „BLE KEY“
    (stejně jako XiaomiParser ve Flipu). → {"t", "h", "b"} (co ve zprávě je) nebo None."""
    if not sd or len(sd) < 5 or len(key) != 16:
        return None
    fc = sd[0] | sd[1] << 8
    enc, has_mac, has_cap, has_obj = fc & 0x08, fc & 0x10, fc & 0x20, fc & 0x40
    ver = (fc >> 12) & 0x0F
    if not has_obj:
        return None
    i = 5
    if has_mac:
        if len(sd) < i + 6:
            return None
        mac_rev = bytes(sd[i:i + 6])
        i += 6
    else:
        h = re.sub(r"[^0-9a-fA-F]", "", mac)
        if len(h) != 12:
            return None
        mac_rev = bytes.fromhex(h)[::-1]
    if has_cap:
        cap = sd[i]
        i += 1
        if ver >= 5 and cap & 0x20:
            i += 2
    if enc:
        if ver < 4 or len(sd) < i + 7 + 3:
            return None
        ct, ext, mic = bytes(sd[i:len(sd) - 7]), bytes(sd[-7:-4]), bytes(sd[-4:])
        nonce = mac_rev + bytes(sd[2:5]) + ext
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESCCM
            obj = AESCCM(key, tag_length=4).decrypt(nonce, ct + mic, b"\x11")
        except Exception:
            return None                                  # špatný klíč
    else:
        obj = bytes(sd[i:])
    r, p = {}, 0
    s16 = lambda b, o: int.from_bytes(b[o:o + 2], "little", signed=True)
    u16 = lambda b, o: int.from_bytes(b[o:o + 2], "little")
    while p + 3 <= len(obj):
        typ, ln = obj[p] | obj[p + 1] << 8, obj[p + 2]
        p += 3
        if p + ln > len(obj):
            break
        if typ == 0x1004 and ln >= 2:
            r["t"] = s16(obj, p) / 10
        elif typ == 0x1006 and ln >= 2:
            r["h"] = u16(obj, p) / 10
        elif typ == 0x100A and ln >= 1:
            r["b"] = obj[p]
        elif typ == 0x100D and ln >= 4:
            r["t"], r["h"] = s16(obj, p) / 10, u16(obj, p + 2) / 10
        p += ln
    return r or None


def victron_parse(d, key):
    """Victron „Instant readout“ (výrobce 0x02E1) měniče – AES-128-CTR (stejně jako VictronParser ve Flipu).
    → {"st", "al", "v", "va"} nebo výjimka (jiný typ, špatný klíč)."""
    if not d or len(d) < 9 or d[0] != 0x10:
        raise ValueError("není Victron readout")
    if d[4] != 0x03:
        raise ValueError(f"typ {d[4]} není měnič")
    if d[7] != key[0]:
        raise ValueError("špatný klíč")
    iv = bytes(d[5:7]) + bytes(14)
    enc = bytes(d[8:8 + 16]).ljust(16, b"\0")
    c = Cipher(algorithms.AES(key), modes.CTR(iv)).decryptor()
    x = c.update(enc) + c.finalize()
    bits = int.from_bytes(x, "little")
    pos = [0]

    def u(n):
        v = (bits >> pos[0]) & ((1 << n) - 1)
        pos[0] += n
        return v

    def s(n):
        v = u(n)
        return v - (1 << n) if v & (1 << (n - 1)) else v
    st = u(8)
    al = u(16)
    bv = s(16)
    va = u(16)
    return {"st": -1 if st == 0xFF else st, "al": al, "v": None if bv == 0x7FFF else bv / 100,
            "va": None if va == 0xFFFF else va}


VIC_ST = {0: "OFF", 1: "LOW_POWER", 2: "FAULT", 9: "INVERTING", 11: "POWER_SUPPLY", 248: "BATTERY_SAFE", -1: ""}
VIC_AL = ["LOW_VOLTAGE", "HIGH_VOLTAGE", "LOW_SOC", "LOW_STARTER_VOLTAGE", "HIGH_STARTER_VOLTAGE", "LOW_TEMPERATURE",
          "HIGH_TEMPERATURE", "MID_VOLTAGE", "OVERLOAD", "DC_RIPPLE", "LOW_V_AC_OUT", "HIGH_V_AC_OUT", "SHORT_CIRCUIT", "BMS_LOCKOUT"]


class Ble:
    """0.13 (krok 4, Petr: „Raspberry ať dělá co nejvíc“ – Flip půjde z Wi‑Fi pryč): trvale poslouchá Bluetooth –
    teploměry Xiaomi (teplota, vlhkost, baterie) a měnič Victron (odběr VA, napětí, stav, alarm) – a každých 5 min
    pošle přes prostředníka {"pib": …}. Klíče předá Flip (tlačítko v Bráně) po Wi‑Fi chaty, šifrovaně klíčem prostředníka.
    Zatím souběžně s Flipem – hlídač obojí porovnává."""

    def __init__(self, relay):
        self.relay = relay
        self.lk = threading.Lock()
        self.th = {}                         # MAC → {"t","h","b","tm", "sn" zachyceno, "ok" přečteno}
        self.vic = {"sum": 0.0, "n": 0, "max": None, "last": None, "tm": 0, "ads": 0, "err": None}
        self.pk = {"sum": 0.0, "n": 0, "max": None}
        self.err = None
        self.last_send = 0
        self.last_ev = 0
        self.sig = None

    def cfg(self):
        k = ble_keys()
        th = {}
        for ln in re.split(r"[\n;]", str(k.get("x") or "")):
            w = ln.strip().split(None, 2)
            if len(w) < 2:
                continue
            m = re.sub(r"[^0-9A-F]", "", w[0].upper())
            kk = hexb(w[1])
            if len(m) == 12 and len(kk) == 16:
                th[":".join(m[i:i + 2] for i in range(0, 12, 2))] = (w[2].strip() if len(w) > 2 else m, kk)
        vm = re.sub(r"[^0-9A-F]", "", str(k.get("vm") or "").upper())
        vm = ":".join(vm[i:i + 2] for i in range(0, 12, 2)) if len(vm) == 12 else ""
        vk = hexb(k.get("vk"))
        return th, vm, (vk if len(vk) == 16 else b"")

    def on_adv(self, dev, ad):
        mac = str(dev.address or "").upper()
        th, vm, vk = self.C
        sd = (ad.service_data or {}).get(MI_UUID)
        rssi = getattr(ad, "rssi", None)
        if mac in th:
            with self.lk:
                e = self.th.setdefault(mac, {"sn": 0, "ok": 0})
                e["rssi"] = rssi                              # 0.15: síla signálu (dosah)
        if sd is not None and mac in th:
            sd = bytes(sd)
            if len(sd) < 2 or not sd[0] & 0x40:
                return                                        # zpráva bez hodnot (jako Flip – nepočítat)
            with self.lk:
                e["sn"] += 1
            r = mi_parse(sd, mac, th[mac][1])
            if not r:
                with self.lk:
                    e["raw"] = sd.hex()                       # 0.15: ukázka nepřečtené zprávy (vysílá se volně, klíč ne)
            if r:
                with self.lk:
                    e["ok"] += 1
                    e.update(r)
                    e["tm"] = int(time.time())
        if vm and mac == vm:
            with self.lk:
                self.vic["seen"] = self.vic.get("seen", 0) + 1     # 0.15: slyší Victron vůbec?
                self.vic["rssi"] = rssi
                self.vic["mids"] = sorted(ad.manufacturer_data or {})
        md = (ad.manufacturer_data or {}).get(VICTRON_ID)
        if md is not None and vm and mac == vm and vk:
            with self.lk:
                self.vic["ads"] += 1
            try:
                r = victron_parse(bytes(md), vk)
            except Exception as e:
                with self.lk:
                    self.vic["err"] = str(e)[:60]
                return
            with self.lk:
                V = self.vic
                V["last"], V["tm"], V["err"] = r, int(time.time()), None
                if r.get("va") is not None:
                    V["sum"] += r["va"]
                    V["n"] += 1
                    V["max"] = max(V["max"] or 0, r["va"])
                    P2 = self.pk                                   # 0.19: zvlášť pro balík dat (jiný interval)
                    P2["sum"] += r["va"]
                    P2["n"] += 1
                    P2["max"] = max(P2["max"] or 0, r["va"])

    def take_pkt(self):
        with self.lk:
            P2 = dict(self.pk)
            self.pk = {"sum": 0.0, "n": 0, "max": None}
            P2["last"], P2["tm"] = self.vic.get("last"), self.vic.get("tm")
        return P2

    def run(self):
        import asyncio
        while True:
            self.C = self.cfg()
            if not HAVE_BLE or not (self.C[0] or self.C[1]):
                time.sleep(60)                          # bez balíčku nebo bez klíčů nic
                self.tick()
                continue
            try:
                asyncio.run(self.scan())
            except Exception as e:
                self.err = f"{type(e).__name__} {str(e)[:80]}"
                log("Bluetooth:", self.err)
                if "powered" in str(e).lower() or "adapter" in str(e).lower():
                    self.power_on()
                if time.time() - self.last_ev > 1800:
                    self.last_ev = time.time()
                    ev("ble", False, self.err)
                time.sleep(30)

    def power_on(self):
        """0.14 (17:41 „No powered Bluetooth adapters found“): Bluetooth bývá po instalaci zablokovaný (rfkill) nebo
        vypnutý – odblokovat a zapnout (služba běží jako root). Jen jednou za 10 min."""
        if time.time() - getattr(self, "pw_t", 0) < 600:
            return
        self.pw_t = time.time()
        import subprocess
        for c in (["rfkill", "unblock", "bluetooth"], ["systemctl", "start", "bluetooth"], ["bluetoothctl", "power", "on"]):
            try:
                r = subprocess.run(c, capture_output=True, text=True, timeout=20)
                log("Bluetooth:", " ".join(c), "→", (r.stdout + r.stderr).strip().replace("\n", " ")[:120] or "ok")
            except Exception as e:
                log("Bluetooth:", " ".join(c), "→", type(e).__name__)

    async def scan(self):
        import asyncio
        sc = bleak.BleakScanner(detection_callback=self.on_adv)
        await sc.start()
        log(f"Bluetooth: poslouchám ({len(self.C[0])} teploměrů{', Victron' if self.C[1] else ''})")
        self.err = None
        self.listen_t = time.time()
        try:
            sig = json.dumps(ble_keys(), sort_keys=True)
            while json.dumps(ble_keys(), sort_keys=True) == sig:   # nové klíče → začít znovu
                await asyncio.sleep(10)
                self.tick()
        finally:
            await sc.stop()

    def tick(self):
        now = time.time()
        if now - self.last_send < 300:
            return
        self.last_send = now
        th, vm, _ = self.C if hasattr(self, "C") else ({}, "", b"")
        with self.lk:
            T = [{"n": th[m][0], "mac": m, **{k: v for k, v in (self.th.get(m) or {}).items()}} for m in th]
            V = dict(self.vic)
            self.vic.update(sum=0.0, n=0, max=None, ads=0, seen=0)
        vic = None
        if vm:
            L = V.get("last") or {}
            fresh = now - (V.get("tm") or 0) < 1800
            vic = {"w": round(V["sum"] / V["n"], 1) if V["n"] else None, "max": V["max"], "n": V["n"], "ads": V["ads"],
                   "v": L.get("v") if fresh else None, "lw": L.get("va") if fresh else None,
                   "st": VIC_ST.get(L.get("st"), f"STATE_{L.get('st')}") if fresh and L else None,
                   "al": (",".join(n for b, n in enumerate(VIC_AL) if (L.get("al") or 0) >> b & 1) or "") if fresh and L else None,
                   "tm": V.get("tm") or None, "err": V.get("err"), "seen": V.get("seen", 0), "rssi": V.get("rssi"), "mids": V.get("mids")}
        ok_th = sum(1 for x in T if x.get("tm") and now - x["tm"] < 1800)
        msg = {"t": int(now), "ver": VER, "th": T, "vic": vic, "err": self.err if HAVE_BLE else "chybí balíček python3-bleak",
               "keys": bool(th or vm),
               "cams": (CAMS.state() if CAMS else []), "cam_ok": HAVE_CAM, "cam_err": (CAMS.err if CAMS else None)}   # 0.16
        self.relay.send({"pib": msg})
        # 0.18 (Petr: „Bluetooth dělá problémy se čtením“ – červené hned po každém restartu): teploměry vysílají jen
        # jednou za pár minut → souhrn do grafu až po 10 min poslouchání, ne hned po startu
        if now - self.last_ev > 1800 and (th or vm) and now - getattr(self, "listen_t", now) >= 600:
            self.last_ev = now
            vic_ok = bool(vic and vic.get("tm") and now - vic["tm"] < 1800)
            # 0.31 (Petr: „Bluetooth samá červená okénka“ – Victron nevysílá, když je měnič vypnutý, a chata jede z River):
            # Victron je chyba jen když měnič běží (zásuvka měniče 1 bere proud)
            with LOCK:
                mp = str((self.st.get("sched") or {}).get("mp") or "1")
            tp_ = ((PKT.o_last or {}).get("tp") if PKT is not None else None) or []
            inv_run = any(str(p.get("ip")) == mp and (p.get("w") or 0) > 5 for p in tp_)
            ev("ble", (ok_th == len(th)) and (vic_ok or not vm or not inv_run), f"teploměry {ok_th}/{len(th)}"
               + (f", Victron {'ano' if vic_ok else 'ne' + ('' if inv_run else ' (měnič vypnutý)')}" if vm else ""))


BLE = None


class SolChg:
    """0.39 (Petr 9. 12.: „nabíjení River ze soláru zásuvkou 8 – jen tím, co solár dává navíc; baterie má vždy přednost“):
    hlídač pošle v rozvrhu sched.rs = {p, ok, von, voff} (ok = den, panely vyrábějí, baterie plná, chata ze soláru,
    nešetří se solár). Raspberry zapne zásuvku, když je napětí baterie z měniče Victron aspoň von, a vypne ji, když je
    3 min pod voff (baterie začala dávat ven – panely na River nestačí) nebo když ok skončí. Znovu nejdřív za 20 min."""

    def __init__(self, st, tapo, relay):
        self.st, self.tapo, self.relay = st, tapo, relay
        self.on = False
        self.low_t = 0
        self.next_t = 0
        self.last = 0
        self.miss = False

    def tick(self):
        now = time.time()
        if now - self.last < 20:
            return
        self.last = now
        with LOCK:
            R = dict((self.st.get("sched") or {}).get("rs") or {})
        p = str(R.get("p") or "").strip()
        if not p:
            return
        V = (BLE.vic if BLE else {}) or {}
        v = ((V.get("last") or {}).get("v")) if now - (V.get("tm") or 0) < 120 else None
        ok = bool(R.get("ok")) and now - float(R.get("t") or 0) < 1800      # rozvrh starší než 30 min neplatí
        von, voff = float(R.get("von") or 13.4), float(R.get("voff") or 13.1)
        if self.on:
            if v is not None and v < voff:
                self.low_t = self.low_t or now
            else:
                self.low_t = 0
            why = None if ok else "konec podmínek (" + str(R.get("why") or "") + ")"
            if self.low_t and now - self.low_t >= 180:
                why = f"baterie {v:.2f} V < {voff} V 3 min – panely na River nestačí"
                self.next_t = now + 1200
            if v is None and ok:
                why = "neznám napětí baterie (Victron)"
                self.next_t = now + 600
            if why:
                r = self.tapo.set(p, False, "nabíjení ze soláru: " + why)
                ev("rsol", r == 0 if r is not None else None, "vyp – " + why[:40])
                log(f"Nabíjení ze soláru: vypínám zásuvku {p} – {why}")
                self.on, self.low_t = False, 0
                self.relay.send_lights()
        elif ok and v is not None and v >= von and now >= self.next_t:
            if not self.tapo.find(p):                          # vypínač před zásuvkou vypnutý → nehledat ji po celé síti
                self.next_t = now + 600
                if not self.miss:
                    self.miss = True
                    log(f"Nabíjení ze soláru: zásuvku {p} nevidím (vypnutý vypínač před ní?)")
                return
            r = self.tapo.set(p, True, "nabíjení ze soláru (přebytek)")
            if r == 1:
                self.on, self.miss = True, False
                ev("rsol", True, f"zap – baterie {v:.2f} V")
                log(f"Nabíjení ze soláru: zapínám zásuvku {p} (baterie {v:.2f} V)")
                self.relay.send_lights()
            else:
                self.next_t = now + 600
                if not self.miss:
                    self.miss = True
                    ev("rsol", False, "zásuvka nejde zapnout (vypínač?)")
                    log(f"Nabíjení ze soláru: zásuvka {p} nejde zapnout (vypnutý vypínač před ní?)")


RSOL = None


def ble_server(relay):
    """Příjem klíčů od Flipu (Brána → „Předat klíče Raspberry“) po Wi‑Fi chaty: POST /ble, tělo „iv.data“ (base64),
    AES-GCM klíčem SHA-256(„chata-ble|“ + klíč prostředníka) – rozšifrovat ho umí jen ten, kdo zná klíč prostředníka.
    Přijímá jen z místní sítě. Uloží do /etc/chata-pi/ble.json (600)."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import ipaddress

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, code, txt):
            b = txt.encode()
            self.send_response(code)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            self.reply(200, "chata-pi " + VER)

        def do_POST(self):
            try:
                if not ipaddress.ip_address(self.client_address[0]).is_private or self.path != "/ble":
                    return self.reply(403, "ne")
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0 or n > 20000:
                    return self.reply(400, "délka")
                body = self.rfile.read(n).decode().strip()
                cfg = relay.cfg if "|" in (relay.cfg or "") else ""
                if not cfg:
                    return self.reply(503, "Raspberry zatím nemá klíč prostředníka – zkus za pár minut")
                iv_, ct_ = body.split(".", 1)
                from cryptography.hazmat.primitives.ciphers.aead import AESGCM
                k = hashlib.sha256(("chata-ble|" + cfg.split("|", 1)[1]).encode()).digest()
                o = json.loads(AESGCM(k).decrypt(base64.b64decode(iv_), base64.b64decode(ct_), None))
                if abs(time.time() - float(o.get("t") or 0)) > 600:
                    return self.reply(400, "starý povel (hodiny?)")
                keys = {"x": str(o.get("x") or ""), "vm": str(o.get("vm") or ""), "vk": str(o.get("vk") or ""), "t": int(time.time())}
                os.makedirs(os.path.dirname(BLE_FILE), exist_ok=True)
                tmp = BLE_FILE + ".tmp"
                fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "w") as f:
                    json.dump(keys, f)
                os.replace(tmp, BLE_FILE)
                nth = len([ln for ln in re.split(r"[\n;]", keys["x"]) if len(ln.split()) >= 2])
                log(f"Bluetooth: klíče od Flipu – {nth} teploměrů" + (", Victron" if keys["vk"] else ""))
                ev("blekey", True, f"{nth} teploměrů" + (", Victron" if keys["vk"] else ""))
                if BLE:
                    BLE.last_send = 0
                self.reply(200, f"OK – Raspberry má klíče: {nth} teploměrů" + (", Victron" if keys["vk"] else "")
                           + ("" if HAVE_BLE else ". POZOR: chybí balíček python3-bleak – nainstaluj ho podle návodu."))
            except Exception as e:
                ev("blekey", False, type(e).__name__)
                self.reply(400, "nejde přečíst (" + type(e).__name__ + ") – jiný klíč prostředníka?")

    while True:
        try:
            ThreadingHTTPServer(("0.0.0.0", BLE_PORT), H).serve_forever()
        except Exception as e:
            log("Příjem klíčů:", type(e).__name__, str(e)[:80])
            time.sleep(60)


# ---------- krok 5: kamery Tapo – režim soukromí podle přítomnosti ----------
CAM_PY = r"""
import json, sys
a = json.loads(sys.stdin.read())
from pytapo import Tapo
c = Tapo(a["ip"], "admin", a["pw"], a["pw"])
if a["cmd"] == "set":
    c.setPrivacyMode(bool(a["priv"]))
r = c.getBasicInfo() or {}
b = (r.get("device_info") or {}).get("basic_info") or r
nm = b.get("device_alias")
if not nm and b.get("nickname"):
    import base64
    try:
        nm = base64.b64decode(b["nickname"]).decode()
    except Exception:
        nm = b["nickname"]
p = c.getPrivacyMode() or {}
print(json.dumps({"name": nm, "model": b.get("device_model") or b.get("model"), "priv": str(p.get("enabled")) == "on"}))
"""
try:
    import importlib.util as _ilu
    HAVE_CAM = _ilu.find_spec("pytapo") is not None          # balíček pytapo (pip)
except Exception:
    HAVE_CAM = False


def cam_key(n):
    """„IN CAMERA (R)“ → „in camera“ (bez závorky, malá písmena) – stejné jméno v nastavení hlídače."""
    return re.sub(r"\s+", " ", re.sub(r"\(.*?\)", " ", str(n or "")).strip().lower())


class Cams:
    """0.16 (krok 5, Petr): kamery Tapo (C200 IN CAMERA, C310 VCHOD, C500 OKO) – režim soukromí podle přítomnosti:
      • pryč → všechny zapnuté (soukromí vypnuté);
      • doma vzhůru → všechny v soukromí;
      • doma a spíš (spaní → vstávání) → „noční“ (IN CAMERA, VCHOD) zapnuté, ostatní (OKO) v soukromí.
    Rozvrh od hlídače (-pis „cam“: okna pryč a spaní, jména); příjezd / odjezd z polohy telefonu platí hned (dokud hlídač
    nepošle novější rozvrh). Kamery najde v síti samo (port 443 → přihlášení účtem Tapo → jméno), IP se může měnit.
    Ovládání přes pytapo v samostatném procesu (kamery mají několik druhů přihlášení podle firmwaru)."""

    def __init__(self, st, tapo):
        self.st, self.tapo = st, tapo
        self.cams = dict((st.get("cams") or {}))            # klíč → {ip, name, model, priv, t}
        self.scan_t = 0
        self.bad = {}                                       # ip → do kdy nezkoušet (chybné přihlášení – zámek kamery)
        self.retry = {}                                     # klíč → kdy zkusit znovu nastavit
        self.err = None

    def call(self, ip, cmd, priv=None):
        import subprocess
        c = conf()
        pw = c.get("TAPO_PASSWORD") or ""
        try:
            r = subprocess.run([sys.executable, "-c", CAM_PY], input=json.dumps({"ip": ip, "pw": pw, "cmd": cmd, "priv": priv}),
                               capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            return None, "TimeoutExpired"
        if r.returncode == 0 and r.stdout.strip():
            try:
                return json.loads(r.stdout.strip().splitlines()[-1]), None
            except ValueError:
                pass
        err = (r.stderr.strip().splitlines() or ["?"])[-1][:160]
        return None, err

    def scan(self):
        """Najde kamery: v síti chaty adresy s otevřeným portem 443 (kromě zásuvek a routeru) → přihlásit, jméno."""
        self.scan_t = time.time()
        pre = self.tapo.subnet()
        plug_ips = {d.get("ip") for d in (self.tapo.dev or {}).values()}

        def open443(ip):
            if ip in plug_ips or ip.endswith(".1") or time.time() < self.bad.get(ip, 0):
                return None
            try:
                with socket.create_connection((ip, 443), timeout=0.6):
                    return ip
            except OSError:
                return None
        with ThreadPoolExecutor(32) as ex:
            ips = [ip for ip in ex.map(open443, [pre + str(i) for i in range(2, 255)]) if ip]
        found = {}
        for ip in ips:
            r, e = self.call(ip, "info")
            if r and r.get("name"):
                found[cam_key(r["name"])] = {"ip": ip, "name": r["name"], "model": r.get("model"), "priv": r.get("priv"), "t": int(time.time())}
            elif e and re.search(r"(?i)password|auth|-40401|-40411|credential|locked|temporary", e):
                self.bad[ip] = time.time() + 6 * 3600       # chybné přihlášení – nezkoušet, ať se kamera nezamkne
                self.err = f"{ip}: {e}"
                log("Kamery:", ip, e)
        if found:
            self.cams = found
            with LOCK:
                self.st["cams"] = found
        ev("camscan", bool(found), f"{len(found)} kamer: " + ", ".join(sorted(v['name'] for v in found.values())) if found else (self.err or "žádná kamera"))
        log(f"Kamery: {len(found)} – " + ", ".join(f"{v['name']} ({v['ip']}, {v.get('model')})" for v in found.values()))

    def away_now(self, now, S):
        """0.65: jsem pryč? (rozvrh od hlídače, novější poloha z telefonu má přednost) → (ano / ne, důvod)"""
        with LOCK:
            g = dict(self.st.get("geo_ev") or {})
        C = S.get("cam") if isinstance(S.get("cam"), dict) else {}
        if g.get("t") and g["t"] > float(S.get("t") or 0) - 60 and now - g["t"] < 12 * 3600:
            return g.get("ev") == "odjezd", "poloha: " + ("odjezd" if g.get("ev") == "odjezd" else "příjezd")
        away = any(a <= now < b for a, b in C.get("away") or [])
        return away, "pryč podle plánu" if away else "doma podle plánu"

    def want(self, now):
        """→ (stav {klíč: True = soukromí}, důvod) podle rozvrhu a polohy, nebo (None, …)."""
        with LOCK:
            S = dict((self.st.get("sched") or {}))
        C = S.get("cam")
        if not isinstance(C, dict) or not C.get("all"):
            return None, ""
        away, why = self.away_now(now, S)
        sleep = (not away) and any(a <= now < b for a, b in C.get("sleep") or [])
        night = {cam_key(n) for n in C.get("night") or []}
        W = {}
        for n in C["all"]:
            k = cam_key(n)
            W[k] = False if away else (not (sleep and k in night))
        wk = CAMW.waiting(now) if CAMW else None            # 0.65: pozdní příjezd – kamera u vchodu čeká, dokud nepřijedu
        if wk in W:
            W[wk] = False
            why += " · čekám na příjezd"
        return W, why + (" · spíš" if sleep else "")

    def find(self, k):
        return self.cams.get(k) or next((v for kk, v in self.cams.items() if kk.startswith(k) or k.startswith(kk)), None)

    def run(self):
        time.sleep(60)
        while True:
            try:
                self.step()
            except Exception as e:
                log("Kamery:", type(e).__name__, str(e)[:120])
            time.sleep(30)

    def step(self):
        now = time.time()
        W, why = self.want(now)
        if W is None:
            return
        if not HAVE_CAM:
            if now - getattr(self, "warn_t", 0) > 6 * 3600:
                self.warn_t = now
                log("Kamery: chybí balíček pytapo – nainstaluj ho podle návodu")
                ev("cam", False, "chybí balíček pytapo")
            return
        if (not self.cams or any(self.find(k) is None for k in W)) and now - self.scan_t > (1800 if self.cams else 600):
            self.scan()
        elif now - self.scan_t > 12 * 3600:
            self.scan()
        for k, priv in W.items():
            d = self.find(k)
            if d is None or d.get("priv") == priv or now < self.retry.get(k, 0):
                continue
            r, e = self.call(d["ip"], "set", priv)
            ok = bool(r) and r.get("priv") == priv
            if r:
                d.update(priv=r.get("priv"), t=int(now))
            if not ok:
                self.retry[k] = now + 300
                if e and re.search(r"(?i)connect|timeout|unreachable|refused", e):
                    self.scan_t = 0                         # adresa se mohla změnit
            with LOCK:
                self.st["cams"] = self.cams
            log(f"Kamery: {d['name']} {'soukromí (vyp)' if priv else 'ZAPNUTA'} – {why}" + ("" if ok else f" ✗ {e or r}"))
            ev("cam", ok, f"{d['name']} {'vyp' if priv else 'zap'} ({why})")

    def state(self):
        return [{"n": v["name"], "ip": v["ip"].rsplit(".", 1)[-1], "m": v.get("model"), "priv": v.get("priv")} for v in self.cams.values()]


CAMS = None


# ---------- 0.65: světlo na příjezd podle kamery u vchodu ----------
CAM_EV_PY = r"""
import json, sys, time
a = json.loads(sys.stdin.readline())
from pytapo import Tapo
c = Tapo(a["ip"], "admin", a["pw"], a["pw"])
def out(o):
    print(json.dumps(o), flush=True)
def last():
    try:
        r = c.executeFunction("getLastAlarmInfo", {"system": {"name": ["last_alarm_info"]}})
        i = r["system"]["last_alarm_info"]
        return [str(i.get("last_alarm_time")), str(i.get("last_alarm_type"))], None
    except Exception as e:
        return None, type(e).__name__ + " " + str(e)[:80]
def events():
    try:
        E = c.getEvents() or []
        if not E:
            return ["0", ""], None
        e = max(E, key=lambda x: x["start_time"])
        # start_time je přepočtený na čas Raspberry – zaokrouhlit, ať se stejná událost nezdá nová
        return [str(int(e["start_time"])), str(e.get("alarm_type"))], None
    except Exception as e:
        return None, type(e).__name__ + " " + str(e)[:80]
info = {}
for k, f in (("pohyb", c.getMotionDetection), ("osoba", c.getPersonDetection)):
    try:
        info[k] = str((f() or {}).get("enabled"))
    except Exception as e:
        info[k] = "? " + type(e).__name__
try:
    b = ((c.getBasicInfo() or {}).get("device_info") or {}).get("basic_info") or {}
    info["hw"] = str(b.get("hw_version")); info["fw"] = str(b.get("sw_version"))[:12]
except Exception:
    pass
l, le = last(); e, ee = events()
info["posledni"] = l or le; info["udalosti"] = e or ee
out({"start": info})
if l is None and e is None:
    sys.exit("kamera nehlásí pohyb: " + str(le) + " / " + str(ee))
n = bad = 0
while True:
    time.sleep(2); n += 1
    hit, fail = None, 0
    if l is not None:
        x, er = last()
        if x is None:
            fail += 1
        elif x[0] != l[0]:
            l, hit = x, "alarm " + x[1]
    if e is not None and (l is None or n % 2 == 0):
        x, er = events()
        if x is None:
            fail += 1
        elif int(x[0]) > int(e[0]) + 2:
            e, hit = x, "udalost " + x[1]
    bad = bad + 1 if fail else 0
    if bad >= 5:
        sys.exit("kamera přestala odpovídat: " + str(er))
    out({"hit": hit} if hit else {"ok": 1})
"""


class CamWatch:
    """0.65: kamera u vchodu (vit.cam z rozvrhu hlídače) hlásí pohyb přímo v síti chaty – jediné místo, které z ní dělá příjezd.
      • sleduje se za tmy, když je kamera zapnutá (pryč, spaní, čekání na pozdní příjezd);
      • pohyb, když jsem pryč nebo se na mě čeká → terasa svítí hned (Lights.welcome), ve spaní se jen zapíše;
      • přepnutí světla kamera vidí jako pohyb → chvíli po něm se nepočítá (Tapo.light_t);
      • čekání: plánovaný návrat za tmy → kamera zůstává zapnutá do prvního pohybu po něm (nejdéle do spaní / rána)."""

    def __init__(self, st, tapo, cams, lights):
        self.st, self.tapo, self.cams, self.lights = st, tapo, cams, lights
        self.p, self.t_out, self.next_t, self.fail_n, self.ev_t, self.test_to = None, 0, 0, 0, 0, 0

    def plan(self, now):
        """→ (jméno kamery, tma, pryč, spím) z rozvrhu; pryč / spím stejně jako kamery (Cams.away_now)."""
        with LOCK:
            S = dict(self.st.get("sched") or {})
        v = S.get("vit") if isinstance(S.get("vit"), dict) else {}
        dark = any(a <= now < b for a, b in v.get("dark") or [])
        away, _ = self.cams.away_now(now, S)
        sleep = not away and any(a <= now < b for a, b in (S.get("cam") or {}).get("sleep") or [])
        return cam_key(v.get("cam") or ""), dark, away, sleep

    def waiting(self, now):
        """Čeká se na příjezd? (volá Cams.want – kvůli tomu zůstane kamera zapnutá i po plánovaném návratu)"""
        k, dark, away, sleep = self.plan(now)
        on = bool(k and dark and not sleep and (away or self.st.get("arr")))   # za tmy pryč → čekat, dokud po návratu něco nezachytí
        with LOCK:
            self.st["arr"] = 1 if on else 0
        return k if (on or (k and now < self.test_to)) and not away else None

    def hit(self, what, now=None):
        """Pohyb z kamery → True = rozsvítit."""
        now = now or time.time()
        if now < getattr(self.tapo, "light_t", 0) + 10:
            log(f"Kamera u vchodu: {what} – hned po přepnutí světla, nepočítám")
            return False
        k, dark, away, sleep = self.plan(now)
        w = self.waiting(now)
        go = bool(k and dark and (away or w))                # w = i zkouška z aplikace
        if w:                                               # po plánovaném návratu: tohle je příjezd → dál nečekat
            with LOCK:
                self.st["arr"] = 0
        if go and self.lights.vit_off:                      # už svítí
            return False
        if go or now - self.ev_t > 600:                     # ve spaní (vítr, zvíře) nejvýš jeden zápis za 10 min
            self.ev_t = now
            log(f"Kamera u vchodu: {what}" + (" → světlo" if go else " (jen zápis)"))
            ev("camw", True, what + (" → světlo" if go else " (jen zápis)"))
        return go

    def stop(self):
        p, self.p = self.p, None                            # nejdřív None – konec na povel není chyba (read)
        if p:
            try:
                p.kill(); p.wait(5)
            except Exception:
                pass

    def start(self, ip):
        import subprocess
        self.p = subprocess.Popen([sys.executable, "-u", "-c", CAM_EV_PY], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True)
        self.p.stdin.write(json.dumps({"ip": ip, "pw": conf().get("TAPO_PASSWORD") or ""}) + "\n")
        self.p.stdin.flush()
        self.t_out = time.time()
        threading.Thread(target=self.read, args=(self.p,), daemon=True).start()

    def read(self, p):
        for ln in p.stdout:
            self.t_out = time.time()
            try:
                o = json.loads(ln)
            except ValueError:
                continue
            if o.get("start"):
                self.fail_n = 0
                t_ = ", ".join(f"{k} {v}" for k, v in o["start"].items())
                log("Kamera u vchodu: sleduji –", t_)
                ev("camw", True, "sleduji: " + t_)
            if o.get("hit") and self.hit(o["hit"]):
                threading.Thread(target=self.lights.welcome, args=("kamera u vchodu",), daemon=True).start()
        err = (p.stderr.read().strip().splitlines() or [""])[-1][:160]
        if p is self.p:                                     # skončil sám (ne stop) → zkusit znovu, čím dál řidčeji
            self.p = None
            self.fail_n += 1
            self.next_t = time.time() + min(600, 30 * self.fail_n)
            log("Kamera u vchodu: sledování skončilo –", err)
            if self.fail_n in (1, 5, 20):
                ev("camw", False, "sledování skončilo: " + err)

    def step(self):
        now = time.time()
        k, dark, away, sleep = self.plan(now)
        d = self.cams.find(k) if k and HAVE_CAM else None
        need = bool(d and d.get("priv") is False and (dark and (away or sleep) or self.waiting(now)))
        if not need:
            if self.p:
                self.stop()
                log("Kamera u vchodu: konec sledování")
            return
        if self.p and now - self.t_out > 120:               # zamrzlo
            log("Kamera u vchodu: 2 min nic – spouštím znovu")
            self.stop()
        if not self.p and now >= self.next_t:
            self.start(d["ip"])

    def run(self):
        time.sleep(75)
        while True:
            try:
                self.step()
            except Exception as e:
                log("Kamera u vchodu:", type(e).__name__, str(e)[:120])
            time.sleep(10)


CAMW = None


# ---------- krok 6: rychlá upozornění přímo z chaty ----------
START_T = time.time()


def ntfy_push(title, msg, prio=4, tags=""):
    """Upozornění do hlavního tématu ntfy (jako hlídač a Flip). Vzácné – denní limit ntfy nevadí."""
    t = conf().get("NTFY_TOPIC", "")
    if not t:
        return False
    try:
        body = json.dumps({"topic": t, "title": nadpis_prio(title, prio), "message": msg, "priority": prio}).encode()
        req = urllib.request.Request("https://ntfy.sh/", data=body, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=20).read()
        log("Upozornění:", title)
        return True
    except Exception as e:
        log("Upozornění nešlo poslat:", title, type(e).__name__, str(e)[:80])
        return False


class Alerts:
    """0.17 (krok 6, Petr: „ano“): rychlá upozornění přímo z Raspberry (do minuty, bez čekání na hlídače na GitHubu):
      • ⚡ chata bez 230 V déle než 1 min / ✓ zase má – pravidla jako Flip (LightWatch 1.9.23): proud je, když měnič
        měří (INVERTING / LOW_POWER), odpovídá světlo či zásuvka v okruhu chaty (ne River, ne generátor), nebo zásuvka
        River → chata dává ≥ 5 W; bez proudu = River nedává a měnič slyším a neměří, nebo chata jela z River;
      • ⚠️ měnič hlásí alarm / ✓ už nehlásí (Victron přes Bluetooth);
      • ⛽ generátor se během nabíjení zastavil (zásuvka 7 zmizela nebo EcoFlow hlásí motor stojí) a nebyl Stop.
    230 V a měnič: dokud je Flip připojený k prostředníkovi, posílá je Flip – Raspberry jen záloha (Flip > 3 min pryč)."""

    def __init__(self, st, tapo, relay):
        self.st, self.tapo, self.relay = st, tapo, relay
        self.np_since, self.np_sent, self.from_river = 0, False, False
        self.vic_al = None
        self.gen_sent = 0

    def backup_only(self):
        r = self.relay
        return getattr(r, "flip_on", False) or (not getattr(r, "flip_t", 0) and time.time() - START_T < 600)

    def power_of(self, d):
        try:
            r = self.tapo.k(d["ip"]).call("get_current_power")
            if r.get("error_code") == 0:
                return float((r.get("result") or {}).get("current_power") or 0)
        except Exception:
            self.tapo.klap.pop(d["ip"], None)
        return None

    def reach(self, d):
        try:
            return self.tapo.k(d["ip"]).call("get_device_info").get("error_code") == 0
        except Exception:
            self.tapo.klap.pop(d["ip"], None)
            return False

    def push(self, kind, title, msg, prio, tags):
        ok = ntfy_push(title, msg, prio, tags)
        ev("alert", ok, title)
        return ok

    def run(self):
        time.sleep(90)
        while True:
            try:
                self.step()
            except Exception as e:
                log("Upozornění:", type(e).__name__, str(e)[:120])
            time.sleep(20)

    def step(self):
        now = time.time()
        with LOCK:
            S = dict(self.st.get("sched") or {})
        A = S.get("al") or {}
        rv_ids = [str(x) for x in A.get("rv") or []]
        gp = str(A.get("gp") or "7")
        # --- měnič (Bluetooth) ---
        iv = None
        if BLE:
            with BLE.lk:
                V = dict(BLE.vic)
            if V.get("last") and now - (V.get("tm") or 0) < 180:
                iv = V["last"]
        # --- 230 V ---
        if rv_ids and self.tapo.dev:
            rvW, circuit = 0.0, False
            for k in rv_ids:
                d = self.tapo.find(k)
                if d:
                    w = self.power_of(d)
                    rvW += w or 0
            others = [d for kk, d in self.tapo.dev.items() if kk not in rv_ids and kk != gp]
            others.sort(key=lambda d: 0 if d.get("lt") else 1)       # světla napřed (jsou v okruhu chaty)
            for d in others[:3]:
                if self.reach(d):
                    circuit = True
                    break
            # odkud chata jede: měnič měří → z měniče; River do chaty dává → z River (i když odpovídá okruh – jinak by se
            # „z River“ nikdy nezapamatovalo a výpadek při vypnutém měniči by se nepoznal)
            if iv and iv.get("st") in (9, 1):
                self.from_river = False
            elif rvW >= 5:
                self.from_river = True
            powered = None
            if (iv and iv.get("st") in (9, 1)) or circuit or rvW >= 5:
                powered = True
            elif iv is not None or self.from_river:
                powered = False
            if powered is False:
                self.np_since = self.np_since or now
                if not self.np_sent and now - self.np_since >= 60 and not self.backup_only():
                    st_ = VIC_ST.get(iv.get("st"), "?") if iv else "neslyším (vypnutý)"
                    if self.push("230", "⚡ Zapni hned zdroj chaty", f"Chata je přes minutu bez 230 V, lednice nejede a jídlo se může zkazit. Měnič: {st_}, River do chaty: 0 W. (Raspberry)", 5, "zap,warning"):
                        self.np_sent = True
            elif powered is True:
                if self.np_sent:
                    if self.push("230", "✓ Chata má zase 230 V", ("Z měniče." if iv and iv.get("st") in (9, 1) else f"Z River ({rvW:.0f} W).") + " (Raspberry)", 3, "white_check_mark"):
                        self.np_sent = False
                self.np_since = 0
            else:
                self.np_since = 0
        # --- alarm měniče ---
        if iv is not None:
            names = [n for b, n in enumerate(VIC_AL) if (iv.get("al") or 0) >> b & 1]
            al = ",".join(names) or ("FAULT" if iv.get("st") == 2 else "")
            if self.vic_al is None:
                self.vic_al = al if self.backup_only() else ""       # po startu: co platí, jen když posílá Flip
            if al != self.vic_al and not self.backup_only():
                v_ = f", baterie {iv['v']:.2f} V".replace(".", ",") if iv.get("v") is not None else ""
                ok = (self.push("vic", "✓ Měnič už alarm nehlásí", f"Victron: {VIC_ST.get(iv.get('st'), '?')} (Raspberry)", 3, "white_check_mark") if not al else
                      self.push("vic", f"⚠️ {rada_menic(al)[0]}", f"{rada_menic(al)[1]} Victron: {al} (stav {VIC_ST.get(iv.get('st'), '?')}){v_}. (Raspberry)", 5, "warning"))
                if ok:
                    self.vic_al = al
            elif self.backup_only():
                self.vic_al = al
        # --- generátor se zastavil ---
        if GEN and PWR:
            # krátké výpadky Wi‑Fi zásuvky 7 (desítky s) při běžícím motoru se stávají → jen když se zároveň přestalo nabíjet
            # (River i generátor) aspoň 60 s, River nejsou plné (běžný konec) a nebyl Stop
            act = PWR.active(now)
            seen = getattr(GEN, "p7_seen", 0)
            gq = PWR.val(str((S.get("gen") or {}).get("sn") or "")) if PWR.cl and (S.get("gen") or {}).get("sn") else None
            motor_off = bool(gq and gq["fresh"] and not gq["motor"])
            chg_t = getattr(PWR, "chg_t", 0)
            # 0.83 (Petr 31. 12.: „zpráva musí přijít okamžitě“): když EcoFlow přímo hlásí, že motor stojí, nečeká se minutu na výpadek Wi‑Fi
            stopped = bool(chg_t) and now - chg_t > (15 if motor_off else 60) and not getattr(PWR, "full", False)
            if act and stopped and chg_t > (PWR.start_t or 0) + 120 and (motor_off or (seen and now - seen > 45)) and now - self.gen_sent > 1800:
                nadrz = None
                if ((S.get("gen") or {}).get("c") or {}).get("fuel") != "lpg" and PWR.fuel != "lpg":
                    with PWR.lk:
                        nadrz = ef_pick((PWR.q.get(str(S["gen"].get("sn"))) or {}).get("q") or {}, ("pd.oilVal",))
                if nadrz is not None and nadrz <= 2:
                    ok = self.push("gen", "⛽ Dolij benzín – generátor se zastavil", "Jestli chceš nabíjet dál, dolij benzín, nastartuj generátor a zmáčkni "
                                   f"v aplikaci Start. Důvod: nádrž hlásí {nadrz:.0f} %. (Raspberry)", 4, "fuelpump")
                else:
                    ok = self.push("gen", "⛽ Zkontroluj generátor – sám se zastavil", "Podívej se, jestli má benzín. Nabíjení běželo a generátor najednou přestal" + (" (EcoFlow: motor stojí)" if motor_off else " (zásuvka 7 zmizela)")
                             + ". Když jsi ho vypnul sám, zmáčkni v aplikaci Stop. (Raspberry)", 4, "fuelpump")
                if ok:
                    self.gen_sent = now


ALERTS = None


# ---------- krok 7a/7b: balík dat pro hlídače (jako Flip) a router M7000 ----------
ROUTER_KIND = {"k": ""}                                    # 0.51: který router běží – „m7000“ (kapesní) / „mr“ (TL‑MR100)
MR_LIB = {"t": 0, "busy": 0}


def mr_lib():
    """0.51: knihovna tplinkrouterc6u (rozhraní routerů TP-Link MR) – když chybí, nainstaluje se na pozadí (nejvýš 1× za 6 h)"""
    try:
        from tplinkrouterc6u.client.mr import TPLinkMRClient, TPLinkMRClientGCM, TPLinkMR600Client
        return (TPLinkMRClientGCM, TPLinkMRClient, TPLinkMR600Client)
    except Exception:
        pass
    if not MR_LIB["busy"] and time.time() - MR_LIB["t"] > 6 * 3600:
        MR_LIB.update(t=time.time(), busy=1)

        def inst():
            log("Router: instaluji knihovnu pro nový router (tplinkrouterc6u)")
            out = _sh(["pip3", "install", "-q", "--break-system-packages", "tplinkrouterc6u"], 900)
            log("Router: instalace knihovny – " + (out[-200:] or "hotovo"))
            MR_LIB["busy"] = 0
        threading.Thread(target=inst, daemon=True).start()
    return None


def router_read_mr(host, password, extra=None):
    """0.51 (13. 12.: nový router TL‑MR100 místo M7000): data, počet a seznam zařízení, stav 4G a restart přes rozhraní
    routerů TP-Link MR (knihovna tplinkrouterc6u). Baterii nový router nemá."""
    C_ = mr_lib()
    if not C_:
        return {"err": "router MR: chybí knihovna (instaluje se)"}
    if isinstance(extra, list):
        return {"err": "nový router: čtení celého nastavení zatím neumím"}
    r, cl = {}, None
    try:
        for K_ in C_:
            c_ = K_("http://" + host, password, timeout=20)
            if c_.supports():
                cl = c_
                break
        if not cl:
            return {"err": "router MR: rozhraní neodpovídá"}
        cl.authorize()
        if extra:                                          # restart
            cl.reboot()
            r["cmd"] = {"result": 0}
            return r
        lte = cl.get_lte_status()
        net = {"totalStatistics": float(lte.total_statistics or 0), "rxSpeed": float(lte.cur_rx_speed or 0),
               "txSpeed": float(lte.cur_tx_speed or 0)}
        try:
            st = cl.get_status()
            net["dev"] = st.clients_total or len(st.devices)
            # 0.52 (Petr: „rozepiš data po zařízeních“): u = bajty od zapnutí statistik v routeru, pk = pakety od připojení
            r["devs"] = [dict({"n": str(d.hostname or "")[:40], "mac": str(d.macaddr).upper().replace(":", "-"), "ip": str(d.ipaddr)},
                              **({"u": int(d.traffic_usage)} if d.traffic_usage is not None else {}),
                              **({"pk": int((d.packets_sent or 0) + (d.packets_received or 0))} if d.packets_sent is not None else {}))
                         for d in (st.devices or [])[:30]]
            r["dt"] = int(time.time())
        except Exception as e:
            log("Router MR: seznam zařízení nejde –", type(e).__name__, str(e)[:100])
        r["net"] = net
        r["wd"] = (f"connectStatus={lte.connect_status}, networkType={lte.network_type}, simStatus={lte.sim_status}, "
                   f"signal={lte.sig_level}, rsrp={lte.rsrp}, rsrq={lte.rsrq}, snr={lte.snr}")
    except Exception as e:
        r = {"err": f"router MR: {type(e).__name__} {str(e)[:100]}"}
    finally:
        try:
            if cl:
                cl.logout()
        except Exception:
            pass
    return r


def router_read(host, password, extra=None):
    """0.51: rozpozná router sám – nejdřív ten, který běžel naposledy, při chybě zkusí druhý"""
    order = ["mr", "m7000"] if ROUTER_KIND["k"] == "mr" else ["m7000", "mr"]
    first = None
    for k_ in order:
        r = (router_read_mr if k_ == "mr" else router_read_m7000)(host, password, extra)
        if not r.get("err"):
            if ROUTER_KIND["k"] != k_:
                log(f"Router: rozpoznán {'TL‑MR100 (bez baterie)' if k_ == 'mr' else 'M7000'}")
                ev("router", True, "rozpoznán " + ("nový router TL‑MR100" if k_ == "mr" else "M7000"))
            ROUTER_KIND["k"] = k_
            r["kind"] = k_
            return r
        if ROUTER_KIND["k"] == k_ and "heslo" in r.get("err", ""):
            return r
        first = {"err": (first["err"] + " · " if first else "") + r.get("err", "")}
    return first


def router_read_m7000(host, password, extra=None):
    """Baterie a data routeru TP-Link M7000 – šifrované rozhraní (stejně jako RouterM7000 ve Flipu):
    nonce + RSA klíč → přihlášení (AES-128-CBC, podpis RSA PKCS#1 v1.5 po kouscích) → stav → odhlášení."""
    from cryptography.hazmat.primitives.asymmetric import rsa as _rsa, padding as _pad
    from cryptography.hazmat.primitives import padding as _sp
    AB = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    base = "http://" + host
    S = {}
    md5 = lambda x: hashlib.md5(x.encode()).hexdigest()

    def post(path, body):
        req = urllib.request.Request(base + path, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "Referer": base + "/", "Origin": base})
        return urllib.request.urlopen(req, timeout=20).read().decode().strip()

    def aes(data, enc):
        c = Cipher(algorithms.AES(S["key"].encode()), modes.CBC(S["iv"].encode()))
        if enc:
            pd = _sp.PKCS7(128).padder()
            e = c.encryptor()
            return base64.b64encode(e.update(pd.update(data.encode()) + pd.finalize()) + e.finalize()).decode()
        d = c.decryptor()
        raw = d.update(base64.b64decode(data)) + d.finalize()
        up = _sp.PKCS7(128).unpadder()
        return (up.update(raw) + up.finalize()).decode()

    def decode(txt):
        if txt.startswith("{"):
            return json.loads(txt)
        if S.get("key"):
            try:
                d = aes(txt, False)
                if d.strip().startswith("{"):
                    return json.loads(d)
            except Exception:
                pass
        d = base64.b64decode(txt).decode().strip()
        if d.startswith("{"):
            return json.loads(d)
        raise ValueError("neznámá odpověď: " + txt[:80])

    def sign(msg):
        pk = _rsa.RSAPublicNumbers(int(S["e"], 16), int(S["n"], 16)).public_key()
        kb = (pk.key_size + 7) // 8
        ch = kb - 11
        m = msg.encode()
        return "".join(pk.encrypt(m[i:i + ch], _pad.PKCS1v15()).hex() for i in range(0, len(m), ch))

    def call(path, obj, login):
        data = aes(json.dumps(obj), True)
        seq = S["seq"] + len(data)
        msg = (f"key={S['key']}&iv={S['iv']}&h={S['h']}&s={seq}" if login else f"h={S['h']}&s={seq}")
        return decode(post(path, {"data": data, "sign": sign(msg)}))

    r, step = {}, "1"
    try:
        a0 = decode(post("/cgi-bin/auth_cgi", {"data": base64.b64encode(json.dumps({"module": "authenticator", "action": 0}).encode()).decode()}))
        nonce = a0.get("nonce", "")
        S.update(n=a0.get("rsaMod", ""), e=a0.get("rsaPubKey", ""), seq=int(a0.get("seqNum") or 0))
        if not nonce or not S["n"]:
            return {"err": "router: nečekaná odpověď na přihlášení"}
        rnd = random.SystemRandom()
        S.update(key="".join(rnd.choice(AB) for _ in range(16)), iv="".join(rnd.choice(AB) for _ in range(16)), h=md5("admin" + password))
        step = "2"
        a1 = call("/cgi-bin/auth_cgi", {"module": "authenticator", "action": 1, "digest": md5(password + ":" + nonce)}, True)
        res = a1.get("result", -999)
        if res == 1:
            return {"err": "router: špatné heslo správce"}
        tok = a1.get("token", "")
        if res != 0 or not tok:
            return {"err": f"router: přihlášení odmítnuto (výsledek {res})"}
        if isinstance(extra, list):                        # 0.48: přečíst víc částí nastavení najednou (migrace routeru)
            step = "nastavení"
            r["cmds"] = {}
            for e_ in extra:
                try:
                    r["cmds"][e_["module"]] = call("/cgi-bin/web_cgi", dict(e_, token=tok), False)
                except Exception as x_:
                    r["cmds"][e_["module"]] = {"_err": f"{type(x_).__name__} {str(x_)[:80]}"}
            return r
        if extra:                                          # 0.45: povel routeru (restart) – odpověď do r["cmd"]
            step = "povel"
            r["cmd"] = call("/cgi-bin/web_cgi", dict(extra, token=tok), False)
            return r
        step = "3"
        try:
            st = call("/cgi-bin/web_cgi", {"module": "status", "action": 0, "token": tok}, False)
            wan = st.get("wan") or {}
            # 0.45 (Petr: „Wi‑Fi vypadlo 3× za 3 dny – proč?“): stav 4G pro rozbor výpadků – signál, připojení, síť, SIM
            r["wd"] = ", ".join(f"{k}={v}" for k, v in sorted(wan.items()) if isinstance(v, (str, int, float))
                                and re.search(r"connect|signal|network|sim|rssi|rsrp|rsrq|sinr|snr|operator|roam|status|band|type|uptime|time", k, re.I))[:400]
            # 0.42 (data od 6. 12. nulová): router posílá čísla i jako text („123456“) – dřív se zahodila, zůstal jen počet zařízení
            def _num(v):
                try:
                    return float(v) if isinstance(v, (int, float)) or (isinstance(v, str) and v.strip()) else None
                except ValueError:
                    return None
            net = {k: _num(v) for k, v in wan.items() if any(x in k.lower() for x in ("statistic", "flow", "speed")) and _num(v) is not None}
            if not net:
                net["_wk"] = ",".join(sorted(wan))[:300]           # pro rozbor: jaké klíče router v „wan“ posílá
            cd = st.get("connectedDevices") or {}
            if "number" in cd:
                net["dev"] = cd["number"]
            r["net"] = net
            bat = st.get("battery") or {}
            pv = bat.get("voltage", bat.get("percent", -1))
            if isinstance(pv, (int, float)) and 0 <= pv <= 100:
                r["b"] = round(pv)
            if "charging" in bat:
                r["c"] = 1 if bat["charging"] in (True, 1, "1", "true") else 0
            # 0.25 (Petr: „hlídat nejen počet připojení, ale i konkrétní zařízení“): seznam zařízení na routeru
            try:
                cd_ = call("/cgi-bin/web_cgi", {"module": "connectedDevices", "action": 0, "token": tok}, False)

                def lists(o):
                    if isinstance(o, list) and o and all(isinstance(x, dict) for x in o):
                        yield o
                    elif isinstance(o, dict):
                        for v in o.values():
                            yield from lists(v)
                L = max(lists(cd_), key=len, default=[])
                pick = lambda x, *ks: next((str(x[k]) for k in ks if x.get(k) not in (None, "")), "")
                devs = []
                for x in L[:20]:
                    nm = pick(x, "name", "hostName", "hostname", "deviceName", "devName")
                    try:
                        if nm and not nm.isascii():
                            pass
                        elif nm and len(nm) % 4 == 0 and re.fullmatch(r"[A-Za-z0-9+/=]+", nm) and nm.endswith("="):
                            nm = base64.b64decode(nm).decode()
                    except Exception:
                        pass
                    devs.append({"n": nm[:40], "mac": pick(x, "mac", "macAddress", "macAddr").upper().replace(":", "-"),
                                 "ip": pick(x, "ip", "ipAddress", "ipAddr")})
                if devs:
                    r["devs"], r["dt"] = devs, int(time.time())
                elif not getattr(router_read, "keys_logged", False):
                    router_read.keys_logged = True
                    log("Router: seznam zařízení – nečekaná odpověď:", json.dumps(cd_, ensure_ascii=False)[:300])
            except Exception as e:
                if not getattr(router_read, "keys_logged", False):
                    router_read.keys_logged = True
                    log("Router: seznam zařízení nejde –", type(e).__name__, str(e)[:100])
        finally:
            try:
                call("/cgi-bin/auth_cgi", {"module": "authenticator", "action": 3, "token": tok}, False)
            except Exception:
                pass
    except Exception as e:
        r["err"] = f"router: krok {step}: {type(e).__name__} {str(e)[:80]}"
    return r


class Pkt:
    """0.19 (krok 7a, Petr: „ano“ – Flip půjde pryč): každých 10 min (při běžícím generátoru po 2 min) stejný balík dat
    jako Flip – všechny zásuvky a světla Tapo (zapnuto, W, Wh dnes, nedostupné), teploměry, Victron (průměr / špička VA
    za interval, napětí, stav, alarm), router M7000 (krok 7b; heslo správce v /etc/chata-pi/conf ROUTER_PASSWORD) –
    přes prostředníka {"pkt": …}. Hlídač ho zatím jen porovnává s Flipem (souběžný provoz)."""

    def __init__(self, st, tapo, relay):
        self.st, self.tapo, self.relay = st, tapo, relay
        self.last = 0
        self.rt_t, self.rt = 0, None
        self.fast_until = 0

    def plug(self, d):
        ip = d["ip"]
        m = re.match(r"^\s*\((\d{1,3})\)", d.get("name") or "")
        pid = str(int(m.group(1))) if m else ip.rsplit(".", 1)[-1]
        p = {"ip": pid, "n": d.get("name"), "a": ip.rsplit(".", 1)[-1]}
        try:
            kl = self.tapo.k(ip)
            inf = kl.call("get_device_info").get("result") or {}
            did = str(inf.get("device_id") or "")
            if len(did) > 6:
                p["d"] = did[-6:]
            model = str(inf.get("model") or d.get("model") or "")
            p["m"] = model
            fw = str(inf.get("fw_ver") or "").split(" Rel")[0]
            with LOCK:
                F_ = self.st.setdefault("tapo_fw", {})         # 0.71: podle čísla zásuvky – přežije prohledání sítě i restart
                fw0, F_[pid] = F_.get(pid), fw or F_.get(pid)
            if fw and fw0 != fw:                               # aktualizace softwaru zásuvky (po ní se zásuvka restartuje) do záznamu
                ev("scan", None, f"{str(d.get('name'))[:20]}: software {fw0 or '?'} → {fw}")
            if inf.get("mac"):                                 # 0.34: skutečná MAC od Tapa
                p["mac"] = d["mac"] = str(inf["mac"]).upper().replace(":", "-")
            if "device_on" in inf:
                p["on"] = 1 if inf["device_on"] else 0
                d["on"] = p["on"]
            if isinstance(inf.get("rssi"), (int, float)):      # 0.26: síla signálu Wi‑Fi (dBm) – diagnostika
                p["rs"] = int(inf["rssi"])
            if model.upper().startswith("L"):
                p["lt"] = 1
                try:
                    u = (kl.call("get_device_usage").get("result") or {}).get("power_usage") or {}
                    if "today" in u:
                        p["wh"] = int(u["today"])
                    else:
                        p["nm"] = 1
                except Exception:
                    p["nm"] = 1
            elif model.upper().startswith(("P100", "P105")):
                p["nm"] = 1
            else:
                e = kl.call("get_energy_usage")
                res = e.get("result") or {}
                if e.get("error_code", 0) == 0 and res:
                    if "current_power" in res:
                        p["w"] = round(float(res["current_power"]) / 1000.0, 1)
                    if "today_energy" in res:
                        p["wh"] = int(res["today_energy"])
                else:
                    p["nm"] = 1
        except Exception as e:
            self.tapo.klap.pop(ip, None)
            msg = f"{type(e).__name__} {str(e)[:80]}"
            if isinstance(e, (socket.timeout, TimeoutError, ConnectionError)) or re.search(r"(?i)timed? ?out|refused|unreachable|no route|urlopen error", str(e)):
                p.update(off=1, ow=(str(e)[:120] if isinstance(e, ConnectionRefusedError) else msg) + " · ." + ip.rsplit(".", 1)[-1])
            else:
                p["err"] = msg
        return p

    def run(self):
        time.sleep(120)
        while True:
            try:
                now = time.time()
                if now - self.last >= (120 if now < self.fast_until else 600):
                    self.last = now
                    self.send()
            except Exception as e:
                log("Balík dat:", type(e).__name__, str(e)[:120])
            time.sleep(15)

    o_last = None

    def send(self):
        now = time.time()
        o = {"ver": 1, "ts": int(now), "src": "pi", "pv": VER}
        self.o_last = o
        # Victron (Bluetooth) – průměr a špička od minulého balíku
        if BLE:
            V = BLE.take_pkt()
            L = V.get("last") or {}
            fresh = now - (V.get("tm") or 0) < 1800
            if V.get("n"):
                o["w"], o["max"] = round(V["sum"] / V["n"], 1), V["max"]
            elif L.get("va") is not None and fresh:
                o["w"], o["age"] = L["va"], int(now - V["tm"])
            else:
                o["w"] = -1
            o["n"] = V.get("n", 0)
            if L and fresh:
                if L.get("v") is not None:
                    o["v"] = L["v"]
                if L.get("va") is not None:
                    o["lw"] = L["va"]
                o["st"] = VIC_ST.get(L.get("st"), f"STATE_{L.get('st')}")
                al_ = L.get("al") or 0
                o["al"] = ",".join(n for b, n in enumerate(VIC_AL) if al_ >> b & 1) or (f"ALARM_{al_}" if al_ else "")
            th_ = []
            with BLE.lk:
                C = getattr(BLE, "C", ({}, "", b""))[0]
                for mac, (nm, _) in C.items():
                    e = dict(BLE.th.get(mac) or {})
                    x = {"n": nm, "sn": e.get("sn", 0), "ok": e.get("ok", 0)}
                    if e.get("tm") and now - e["tm"] <= 3600:
                        x["age"] = int(now - e["tm"])
                        for k in ("t", "h", "b"):
                            if e.get(k) is not None:
                                x[k] = e[k]
                    th_.append(x)
            if th_:
                o["th"] = th_
        # zásuvky a světla Tapo
        devs = list((self.tapo.dev or {}).values())
        if devs:
            with ThreadPoolExecutor(6) as ex:
                tp = list(ex.map(self.plug, devs))
            # 0.21 (Petr: „světlo při přepnutí River dostane jinou IP – proto se řídíme jménem“): zařízení neodpovídá na
            # své adrese → hned prohledat síť (nejvýš 1× za 5 min) a přečíst znovu – jako Flip (1.7.4)
            with LOCK:
                gp0 = str(((self.st.get("sched") or {}).get("al") or {}).get("gp") or "7")
            # 0.23 (Petr: „zásuvku 7 hledat jindy je úplně zbytečné“): zásuvka generátoru bez proudu prohledání nespustí
            off_ = [p for p in tp if p.get("off") and p.get("ip") != gp0]
            if off_ and now - self.tapo.scan_t > 300:
                self.tapo.scan("neodpovídá " + ", ".join(str(p.get("n") or p.get("ip")) for p in off_)[:80])
                devs = list((self.tapo.dev or {}).values())
                with ThreadPoolExecutor(6) as ex:
                    tp = list(ex.map(self.plug, devs))
            o["tp"] = tp
            ne_ = self.tapo.odmita()
            if ne_:
                o["tpne"] = ne_                                # 0.77: kdo odmítá přihlášení
        if RCFG.get("m") and not RCFG.get("sent"):            # 0.48: nastavení routeru jednou pro hlídač
            o["rcfg"] = {k: v for k, v in RCFG.items() if k != "sent"}
            RCFG["sent"] = 1
        global PREV_LOG
        if PREV_LOG:                                           # 0.35: černá skříňka z minulého běhu – jednou
            o["prev"] = PREV_LOG[-6000:]
            PREV_LOG = ""
        thr_ = throttled()
        if thr_ is not None:
            o["thr"] = thr_
        if WD is not None:                                     # 0.26: diagnostika Wi‑Fi
            o["wd"] = WD.snapshot()
            with LOCK:
                gp = str(((self.st.get("sched") or {}).get("al") or {}).get("gp") or "7")
            if any(p.get("ip") == gp and (p.get("w") or 0) > 5 for p in tp):
                self.fast_until = now + 300                    # generátor běží → po 2 min (jako Flip)
        if self.rt is not None:                                # 0.80: router čte DataW každé 2 min
            o["rt"] = self.rt
        # 0.29 (krok 7c): nabíjení routeru a hodinová historie zásuvek (dřív jen Flip)
        try:
            if RCTL is not None:
                rc_ = RCTL.tick(self.rt, self.rt_t, o.get("tp"))
                if rc_:
                    o["rc"] = rc_
            if PHIST is not None:
                threading.Thread(target=PHIST.tick, args=(o.get("tp"),), daemon=True).start()
        except Exception as e:
            log("Router / historie:", type(e).__name__, str(e)[:100])
        ok = self.relay.send({"pkt": o})
        threading.Thread(target=self.tapo.hledat_chybejici, daemon=True).start()
        log(f"Balík dat: {len(o.get('tp') or [])} zásuvek, {len(o.get('th') or [])} teploměrů, Victron {o.get('w')} VA"
            + (f", router {self.rt.get('b')} %" if self.rt and self.rt.get("b") is not None else "") + ("" if ok else " – prostředník nepřipojen"))
        ev("pkt", bool(ok), f"{len(o.get('tp') or [])} zásuvek, {len(o.get('th') or [])} teploměrů")


PKT = None


class DataW:
    """0.80: jediné čtení routeru – každé 2 min; z počítadel zařízení spočítá, kolik které stáhlo za hodinu a za 10 min (rt.dh).
    Rozhoduje a zprávu posílá hlídač; Raspberry ho jen hned spustí, když zařízení překročí jeho limit (sched.dmb) a dál stahuje."""

    def __init__(self, st, pkt, tapo):
        self.st, self.pkt, self.tapo = st, pkt, tapo
        self.u, self.h, self.trig, self.ev_t, self.err = {}, {}, 0, 0, None

    def tick(self, devs, now):
        for x in devs or []:
            m, u = x.get("mac"), x.get("u")
            if not m or u is None:
                continue
            l_ = self.u.get(m)
            self.u[m] = u
            # stejně jako hlídač: první hodnota jen základ, vynulované počítadlo = nový začátek
            d = 0 if l_ is None else u - l_ if u >= l_ else u if u < l_ * 0.5 else 0
            if d > 0:
                self.h.setdefault(m, []).append((now, d, x.get("n") or ""))
        out = []
        for m in list(self.h):
            self.h[m] = [z for z in self.h[m] if now - z[0] < 3600]
            if not self.h[m]:
                self.h.pop(m)
                continue
            s = sum(z[1] for z in self.h[m]) / 1e6
            if s >= 1:
                out.append([self.h[m][-1][2], m, round(s, 1), round(sum(z[1] for z in self.h[m] if now - z[0] < 600) / 1e6, 1)])
        return sorted(out, key=lambda r: -r[2])[:5]

    def step(self, now):
        pw = conf().get("ROUTER_PASSWORD", "")
        if not pw or RTEST["run"]:
            return
        rt = router_read(self.tapo.gateway() if hasattr(self.tapo, "gateway") else self.tapo.subnet() + "1", pw)
        err = rt.get("err")
        if err and err != self.err:
            log("Router:", err)
        if err != self.err or now - self.ev_t >= 1800:
            self.ev_t = now
            ev("router", False if err else None, err or "")
        self.err = err
        rt["dh"] = self.tick(rt.get("devs"), now)
        self.pkt.rt, self.pkt.rt_t = rt, now
        with LOCK:
            lim = float((self.st.get("sched") or {}).get("dmb") or 0)
        if lim and any(r[2] >= lim and r[3] >= 1 for r in rt["dh"]) and now - self.trig >= 600:
            self.trig = now
            log("Data: zařízení stahuje přes limit –", rt["dh"][0])
            self.pkt.last = now
            self.pkt.send()
            dispatch(conf(), self.st)

    def run(self):
        time.sleep(60)
        while True:
            try:
                self.step(time.time())
            except Exception as e:
                log("Router:", type(e).__name__, str(e)[:120])
            time.sleep(120)


# ---------- 0.26: diagnostika Wi‑Fi (Petr: „nástroj, který bude kontrolovat obě Wi‑Fi“) ----------
class WDiag:
    """Každých 5 min dosažitelnost všech známých zařízení (zásuvky a světla Tapo – port 80, ostatní ping; seznam z routeru),
    každých 30 min kvalita sítí z místa Raspberry: signál hlavní sítě a „EXT“, ztráta a odezva k routeru a k opakovači,
    okolní sítě a kanály (iw scan). Výsledky jdou s balíkem dat do hlídače (snapshot)."""

    def __init__(self, st, tapo):
        self.st, self.tapo = st, tapo
        self.av = []                      # [[t, {klíč: 1/0}], …] – posledních 90 min
        self.names = {}                   # klíč → {n, ip, mac}
        self.q = None                     # poslední kvalita sítí
        self.lk = threading.Lock()
        self.arp = {}                     # 0.28: zařízení nalezená průchodem sítě (ARP): ip → {mac, t}

    @staticmethod
    def sh(cmd, t=25):
        import subprocess
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=t).stdout
        except Exception:
            return ""

    def ping(self, ip, n=1):
        out = self.sh(["ping", "-c", str(n), "-i", "0.3", "-W", "1", ip], 5 + n)
        m = re.search(r"(\d+) received", out)
        rtt = re.search(r"= [\d.]+/([\d.]+)/", out)
        return (int(m.group(1)) if m else 0), (float(rtt.group(1)) if rtt else None)

    def tcp80(self, ip):
        return tapo_port(ip, 1.5)[0]

    def neigh(self):
        """ip → mac z tabulky sousedů (jen platné záznamy)."""
        out = {}
        for ln in self.sh(["ip", "neigh"], 5).splitlines():
            m = re.match(r"(\d+\.\d+\.\d+\.\d+) .*lladdr ([0-9a-f:]{17}) (\w+)", ln)
            if m and m.group(3) not in ("FAILED", "INCOMPLETE"):
                out[m.group(1)] = m.group(2).upper().replace(":", "-")
        return out

    def poke(self, ips):
        """Malý UDP paket na každou adresu – jádro se zeptá ARP; odpoví každé připojené zařízení (i bez pingu)."""
        so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        for ip in ips:
            try:
                so.sendto(b"\0", (ip, 9))
            except OSError:
                pass
            time.sleep(0.01)
        so.close()

    def sweep(self):
        """0.28 (Petr: „co je na EXT – i zařízení, která neznáme“): projde celou síť (ARP), najde každé připojené zařízení."""
        pre = self.tapo.subnet()
        ips = [pre + str(i) for i in range(1, 255)]
        for _ in (0, 1):
            self.poke(ips)
            time.sleep(3)
        N = self.neigh()
        now = time.time()
        for ip, mac in N.items():
            if ip.startswith(pre):
                self.arp[ip] = {"mac": mac, "t": now}
        self.arp = {ip: v for ip, v in self.arp.items() if now - v["t"] < 6 * 3600}
        log(f"Wi‑Fi: v síti {len(N)} zařízení (průchod ARP)")

    def targets(self):
        T = {}
        for k, d in list((self.tapo.dev or {}).items()):
            T["t:" + k] = {"n": d.get("name") or k, "ip": d["ip"], "tp": 1, "tmac": d.get("mac") or ""}   # 0.34: tmac = MAC od Tapa
        rt = (PKT.rt if PKT is not None and PKT.rt else {}) or {}
        ips = {v["ip"]: k for k, v in T.items()}
        for x in rt.get("devs") or []:
            ip, mac = x.get("ip") or "", x.get("mac") or ""
            if not ip:
                continue
            if ip in ips:
                T[ips[ip]]["mac"] = mac
            else:
                T["m:" + (mac or ip)] = {"n": x.get("n") or "", "ip": ip, "mac": mac}
        known_ips = {v["ip"] for v in T.values()}
        # 0.32 (Petr 5. 12.: .120 i .147 mají stejnou MAC aa:42:a1:05:73:3b): opakovač „převléká“ zařízení za sebou za svou
        # MAC → MAC, kterou má víc adres, není jedinečná: taková zařízení podle IP (klíč a:IP:…, rep = 1)
        cnt = {}
        for ip, v in self.arp.items():
            cnt[v["mac"]] = cnt.get(v["mac"], 0) + 1
        with LOCK:
            rem = str(((self.st.get("sched") or {}).get("wd") or {}).get("rem") or "").upper().replace(":", "-")
        rt = (PKT.rt if PKT is not None and PKT.rt else {}) or {}
        with LOCK:
            rip_ = str(((self.st.get("sched") or {}).get("wd") or {}).get("rip") or "").strip()
        # 0.33: adresa opakovače z nastavení (opakovac_ip) – router pod jeho MAC ukazuje i zařízení za ním (.147 = EcoFlow)
        rep_ip = rip_ or (self.q or {}).get("xip")
        for ip, v in self.arp.items():                     # 0.28: neznámá zařízení z průchodu sítí
            if ip in known_ips:
                continue
            shared = cnt.get(v["mac"], 0) > 1 or (rem and v["mac"] == rem and ip != rep_ip)
            key = ("a:IP:" + ip) if shared else ("a:" + v["mac"])
            T[key] = {"n": "router" if ip == self.tapo.subnet() + "1" else "", "ip": ip, "mac": v["mac"], "arp": 1, "rep": 1 if shared else 0}
        if rep_ip and not any(v["ip"] == rep_ip for v in T.values()):
            T["m:" + (rem or rep_ip)] = {"n": "opakovač", "ip": rep_ip, "mac": rem}
        for v in T.values():                               # opakovač jen na jeho adrese (ne zařízení se stejnou MAC)
            if v["ip"] == rep_ip:
                v["n"], v["rep"] = "opakovač", 0
        return T

    def check(self):
        T = self.targets()
        if not T:
            return

        def one(it):
            k, v = it
            ok = self.tcp80(v["ip"]) if v.get("tp") else False
            if not ok:
                ok = self.ping(v["ip"])[0] > 0
            return k, 1 if ok else 0
        with ThreadPoolExecutor(6) as ex:
            res = dict(ex.map(one, T.items()))
        # 0.28: kdo neodpověděl a není Tapo → zkusit ARP (telefony a moduly na ping často mlčí); starý záznam nejdřív smazat
        miss = [T[k]["ip"] for k, v in res.items() if not v and not T[k].get("tp")]
        if miss:
            for ip in miss:
                self.sh(["ip", "neigh", "flush", "to", ip], 3)
            self.poke(miss)
            time.sleep(2)
            N = self.neigh()
            for k in res:
                if not res[k] and not T[k].get("tp") and T[k]["ip"] in N:
                    res[k] = 1
        with self.lk:
            # 0.33 (Petr – mapa sítě z opakovače: připojených 11, i .147 = EcoFlow): ve které síti je zařízení, poznám podle MAC
            # v tabulce sousedů – co jde přes opakovač, má MAC opakovače (opakovac_mac), ostatní svou vlastní
            with LOCK:
                wdc = (self.st.get("sched") or {}).get("wd") or {}
            rem = str(wdc.get("rem") or "").upper().replace(":", "-")
            NB = self.neigh()
            for k, v in T.items():
                am = NB.get(v["ip"])
                if am and rem:
                    v["net"] = "x" if am == rem and v["ip"] != wdc.get("rip") else "m"
            self.names.update({k: {kk: v.get(kk) for kk in ("n", "ip", "mac", "rep", "net", "tmac")} for k, v in T.items()})
            self.av.append([int(time.time()), res])
            self.av = [a for a in self.av if a[0] >= time.time() - 5400]
        bad = [T[k]["n"] or T[k]["ip"] for k, v in res.items() if not v]
        ev("wd", None if bad else True, f"{len(res) - len(bad)}/{len(res)} odpovídá" + (": chybí " + ", ".join(bad)[:80] if bad else ""))

    def quality(self):
        gw = self.tapo.subnet() + "1"
        link = self.sh(["iw", "dev", "wlan0", "link"], 10)
        my = {"ssid": (re.search(r"SSID: (.*)", link) or [None, None])[1],
              "sig": int(re.search(r"signal: (-?\d+)", link).group(1)) if re.search(r"signal: (-?\d+)", link) else None,
              "bssid": (re.search(r"Connected to ([0-9a-f:]{17})", link) or [None, None])[1]}
        nets = []
        scan = self.sh(["iw", "dev", "wlan0", "scan"], 30)
        for blk in re.split(r"\nBSS ", "\n" + scan)[1:]:
            mac = blk[:17]
            ss = re.search(r"\n\s*SSID: (.*)", blk)
            fr = re.search(r"freq: (\d+)", blk)
            sg = re.search(r"signal: (-?[\d.]+)", blk)
            ch = re.search(r"primary channel: (\d+)", blk) or re.search(r"DS Parameter set: channel (\d+)", blk)
            nets.append({"ss": (ss.group(1).strip() if ss else "")[:32], "mac": mac.upper(),
                         "ch": int(ch.group(1)) if ch else None, "f": int(fr.group(1)) if fr else None,
                         "sig": round(float(sg.group(1))) if sg else None})
        nets.sort(key=lambda x: x["sig"] if x["sig"] is not None else -999, reverse=True)
        # opakovač = síť se stejným jménem + „EXT“; jeho adresa v síti = MAC v ARP se shodnými prvními 5 bajty
        base = (my.get("ssid") or "").strip()
        ext = next((x for x in nets if base and x["ss"].startswith(base) and x["ss"] != base), None)
        ext_ip = None
        # 0.27 (Petr: MAC opakovače z routeru AA-42-A1-05-73-3B – jiná než vysílač EXT): podle MAC z nastavení – seznam
        # zařízení z routeru, jinak ARP
        with LOCK:
            rem = str(((self.st.get("sched") or {}).get("wd") or {}).get("rem") or "").upper().replace(":", "-")
        with LOCK:
            rip_ = str(((self.st.get("sched") or {}).get("wd") or {}).get("rip") or "").strip()
        ext_ip = rip_ or None                              # 0.33: adresa opakovače z nastavení má přednost
        if rem and not ext_ip:
            rt = (PKT.rt if PKT is not None and PKT.rt else {}) or {}
            ext_ip = next((x.get("ip") for x in rt.get("devs") or [] if str(x.get("mac") or "").upper().replace(":", "-") == rem), None)
            if not ext_ip:
                hits = [m.group(1) for ln in self.sh(["ip", "neigh"], 5).splitlines()
                        for m in [re.match(r"(\d+\.\d+\.\d+\.\d+) .*lladdr ([0-9a-f:]{17})", ln)]
                        if m and m.group(2).upper().replace(":", "-") == rem]
                if len(hits) == 1:                         # 0.32: víc adres se stejnou MAC → nevím, která je opakovač
                    ext_ip = hits[0]
        if ext and not ext_ip:
            pre = ext["mac"].lower()[:14]
            for ln in self.sh(["ip", "neigh"], 5).splitlines():
                m = re.match(r"(\d+\.\d+\.\d+\.\d+) .*lladdr ([0-9a-f:]{17})", ln)
                if m and m.group(2)[:14] == pre:
                    ext_ip = m.group(1)
        r_ok, r_rtt = self.ping(gw, 10)
        x_ok, x_rtt = self.ping(ext_ip, 10) if ext_ip else (None, None)
        q = {"t": int(time.time()), "ss": base, "sig": my.get("sig"), "ch": next((x["ch"] for x in nets if x["mac"].lower() == (my.get("bssid") or "")), None),
             "xs": ext["ss"] if ext else None, "xsig": ext["sig"] if ext else None, "xch": ext["ch"] if ext else None, "xip": ext_ip,
             "rl": 10 - r_ok, "rr": r_rtt, "xl": (10 - x_ok) if x_ok is not None else None, "xr": x_rtt,
             "nets": nets[:25]}
        with self.lk:
            self.q = q
        log(f"Wi‑Fi: {base} {my.get('sig')} dBm, ztráta k routeru {q['rl']}/10" + (f", {q['xs']} {q['xsig']} dBm, ztráta k opakovači {q['xl']}/10" if ext else ", opakovač nevidím")
            + f", okolních sítí {len(nets)}")

    def snapshot(self):
        with self.lk:
            return {"t": int(time.time()), "av": self.av[-18:], "nm": self.names, "q": self.q}

    def run(self):
        time.sleep(180)
        last_q = 0
        while True:
            try:
                if time.time() - last_q >= 1800:
                    self.sweep()
                self.check()
                if time.time() - last_q >= 1800:
                    last_q = time.time()
                    self.quality()
            except Exception as e:
                log("Wi‑Fi diagnostika:", type(e).__name__, str(e)[:120])
            time.sleep(300)


WD = None


# ---------- 0.29: krok 7c – co dělal jen Flip: nabíjení routeru (zásuvka 5) a hodinová historie zásuvek ----------
class RouterCtl:
    """Stejná pravidla jako Brána (Flip 1.9.x): baterie routeru ≤ 40 % → nabíjet; „slunce navíc“ (rfree od hlídače) → do 90 %;
    ≥ 80 % → vypnout a jet z baterie; mezi tím beze změny. Baterii nejde přečíst > 60 min (a poslední < 50 %) → pro jistotu
    nabíjet. Vypnout jen s pojistkou v zásuvce „za 2 h zapnout“ (odpočet; obnovuje se po 30 min); když ji zásuvka nepřijme,
    hned zase zapnout a 6 h nezkoušet. Dokud hlídač bere data z Flipu (rozvrh rc.act = 0), jen zkusmo – nic nepřepíná."""

    def __init__(self, st, tapo):
        self.st, self.tapo = st, tapo
        self.good = (-1, 0)          # poslední úspěšné přečtení (b, čas)
        self.cd_t = 0
        self.cd_err, self.cd_fail_t = "", 0
        self.last = None

    def countdown(self, kl, sec=7200):
        prm = {"delay": sec, "desired_states": {"on": True}, "enable": True, "remain": sec}
        try:
            r = kl.call("add_countdown_rule", prm)
            if r.get("error_code") == 0:
                return None
            err = f"add {str(r)[:60]}"
        except Exception as e:
            err = f"add {type(e).__name__}"
        try:
            g = kl.call("get_countdown_rules")
            rl = ((g.get("result") or {}).get("rule_list") or [])
            if rl:
                er = kl.call("edit_countdown_rule", {"id": rl[0].get("id", ""), **prm})
                if er.get("error_code") == 0:
                    return None
                err += f" | edit {str(er)[:60]}"
            else:
                err += " | žádné pravidlo"
        except Exception as e:
            err += f" | {type(e).__name__}"
        return err

    def tick(self, rt, rt_t, tp):
        with LOCK:
            rc = dict((self.st.get("sched") or {}).get("rc") or {})
        pid = str(rc.get("ip") or "")
        if not pid:
            return None
        act = bool(rc.get("act"))
        cur = next((p for p in tp or [] if str(p.get("ip")) == pid), None)
        if cur is None or cur.get("off") or cur.get("err") or cur.get("on") is None:
            return {"miss": 1, "ip": pid, "why": "zásuvka nenalezena" if cur is None else "zásuvka nejde přečíst"}
        now = time.time()
        b, note = -1, ""
        if rt and rt.get("b") is not None and now - rt_t < 25 * 60:
            b = int(rt["b"])
            self.good = (b, now)
        if b < 0 and self.good[0] >= 50 and now - self.good[1] < 3600:
            b, note = self.good[0], f" (poslední přečtení před {int((now - self.good[1]) / 60)} min)"
        free = bool(rc.get("free"))
        is_on = cur.get("on") == 1
        if (rt or {}).get("kind") == "mr" or ROUTER_KIND.get("k") == "mr":
            # 0.53 (14. 12.: nový router TL‑MR100 nemá baterii a na zásuvce (5) je i Raspberry): zásuvku nikdy nevypínat
            want, why, b = True, "router bez baterie (a Raspberry) – zásuvka vždy zapnutá", -1
        elif b < 0:
            want, why = True, "baterie routeru nejde přečíst déle než hodinu – pro jistotu nabíjí"
        elif b <= 40:
            want, why = True, "pod 40 %"
        elif free and b < 90:
            want, why = True, "slunce navíc"
        elif b >= 80:
            want, why = False, "nabito 80 % – jede z baterie"
        else:
            want, why = is_on, ("nabíjí do 80 %" if is_on else "jede z baterie do 40 %")
        out = {"on": 1 if is_on else 0, "why": why + note, "ip": pid, "want": 1 if want else 0, "act": 1 if act else 0}
        if not act:
            if self.last != (want, is_on):
                self.last = (want, is_on)
                log(f"Router (zkusmo, řídí Flip): baterie {b} %, chtěl bych {'nabíjet' if want else 'nenabíjet'} – {why}")
            return out
        if not want and is_on and self.cd_err and now - self.cd_fail_t < 6 * 3600:
            out.update(why="zásuvka nepřijala pojistku – nechávám zapnutou, zkusím znovu za pár hodin", err=self.cd_err[:120])
            return out
        d = self.tapo.find(pid)
        if want != is_on and d:
            try:
                kl = self.tapo.k(d["ip"])
                r = kl.call("set_device_info", {"device_on": bool(want)})
                if r.get("error_code") == 0:
                    is_on = want
                    if not want:
                        err = self.countdown(kl)
                        if err:
                            r2 = kl.call("set_device_info", {"device_on": True})
                            is_on = True if r2.get("error_code") == 0 else is_on
                            self.cd_err, self.cd_fail_t = err, now
                            log("Router: zásuvka nepřijala pojistku (odpočet) – nechávám zapnutou:", err[:100])
                            ev("rtchg", False, "pojistka nejde – zapnuto")
                            out.update(on=1 if is_on else 0, why="zásuvka nepřijala pojistku – nechávám zapnutou", err=err[:120])
                            return out
                        self.cd_err, self.cd_t = "", now
                    log(f"Nabíjení routeru {'ZAPNUTO' if want else 'VYPNUTO'} ({b} %, {why})")
                    ev("rtchg", True, f"{'zap' if want else 'vyp'} – {b} %, {why}"[:80])
                else:
                    log("Nabíjení routeru: zásuvka odmítla", str(r)[:80])
                    ev("rtchg", False, "zásuvka odmítla")
            except Exception as e:
                log("Nabíjení routeru:", type(e).__name__, str(e)[:80])
                ev("rtchg", False, type(e).__name__)
        if not is_on and not want and now - self.cd_t > 1800 and d:     # obnovit pojistku
            try:
                if self.countdown(self.tapo.k(d["ip"])) is None:
                    self.cd_t = now
            except Exception:
                pass
        out["on"] = 1 if is_on else 0
        return out


class PlugHist:
    """Hodinová energie, kterou si pamatují samy zásuvky (P110…): 1× denně (a když zásuvka znovu naskočí) posledních 7 dní
    do ntfy <téma>-tp-hist ve stejném tvaru jako Brána: {"id":"3","h":{"2026-12-05":[24× Wh]}}. Hlídač podle toho opraví
    denní součty a běhy generátoru."""

    def __init__(self, st, tapo):
        self.st, self.tapo = st, tapo
        self.fail_t = 0

    def tick(self, tp):
        top = conf().get("NTFY_TOPIC", "")
        if not top or time.time() - self.fail_t < 3600:
            return
        today = datetime.now().strftime("%Y-%m-%d")
        with LOCK:
            done = self.st.setdefault("hist_d", {})
        for p in tp or []:
            if p.get("off") or p.get("err") or p.get("nm") or p.get("lt") or p.get("wh") is None:
                continue
            pid = str(p.get("ip"))
            if done.get(pid) == today:
                continue
            d = self.tapo.find(pid)
            if not d:
                continue
            try:
                kl = self.tapo.k(d["ip"])
                days = {}
                base = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                for back in range(7):
                    d0 = base - timedelta(days=back)
                    d1 = d0 + timedelta(days=1)
                    a, b = int(d0.timestamp()), int(d1.timestamp())
                    hours = round((b - a) / 3600)
                    r = kl.call("get_energy_data", {"start_timestamp": a, "end_timestamp": b - 1, "interval": 60})
                    res = r.get("result")
                    if r.get("error_code", 0) != 0 or not res:
                        break
                    data = res.get("data")
                    if data is None:
                        continue
                    days[d0.strftime("%Y-%m-%d")] = [int(data[i]) if i < len(data) and data[i] is not None else -1 for i in range(hours)]
                if days:
                    if not ntfy_post(f"{top}-tp-hist", json.dumps({"id": pid, "h": days}), "tp-hist"):
                        self.fail_t = time.time()
                        return
                    with LOCK:
                        done[pid] = today
                    log(f"Historie zásuvky ({pid}) odeslána: {len(days)} dní")
                    ev("hist", True, f"({pid}) {len(days)} dní")
            except Exception as e:
                log(f"Historie zásuvky ({pid}):", type(e).__name__, str(e)[:80])
                ev("hist", False, f"({pid}) {type(e).__name__}")
                self.fail_t = time.time()
                return


RCTL = None
PHIST = None


GEN = None


class Lights:
    """Rozvrh od hlídače: {"t", "sim": {"win": [[od, do]…], "lights": [jména], "dur": s},
    "vit": {"light": jméno, "po": min (telefon), "po_cam": min (kamera), "dark": [[západ, východ]…]}}."""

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
        log("Příjezd (poloha telefonu)")
        self.welcome("příjezd (poloha)", phone=True)

    def welcome(self, why, phone=False):
        """0.65: JEDINÉ místo, které rozsvítí světlo na příjezd (kamera u vchodu, poloha telefonu). Za tmy; zhasne po vit.po min."""
        now = time.time()
        with LOCK:
            S = dict(self.st.get("sched") or {})
        v = S.get("vit") if isinstance(S.get("vit"), dict) else None
        if self.vit_off and not phone:                      # už svítí
            return
        if not v or not v.get("light"):
            return
        if not any(a <= now < b for a, b in v.get("dark") or []):
            log("Příjezd za světla – světlo netřeba")
            return
        po = int(v.get("po") or 20) * 60 if phone else int(v.get("po_cam") or 5) * 60      # kamera hlásí, až když tam jsem (0.69)
        # telefon hlásí příjezd i dlouho předem → do plánovaného příchodu; kamera až když tam jsem → jen vit.po
        plan_b = max([b for b in v.get("arr") or [] if now - 2 * 3600 < b < now + 2 * 3600], default=0) if phone else 0
        off_t = min(now + 3600, max(now + po, plan_b + po))
        self.vit_off = (off_t, v["light"])                  # 0.55: držet hned (zdání, které právě běží, ho nesmí zhasnout)
        ok = self.tapo.set(v["light"], True, "vítání – " + why)
        self.relay.send_lights()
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
        vo = self.vit_off
        if vo and vo[1] == name and time.time() < vo[0]:     # 0.55: světlo drží vítání (příjezd za běhu zdání) → nezhasínat
            log("Zdání přítomnosti: " + name + " nechávám svítit – drží ho vítání")
            return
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
        + ("m" if not HAVE_MQTT else "") + ("e" if not c.get("ECOFLOW_EMAIL") else "") \
        + ("b" if not HAVE_BLE else "") + ("k" if not os.path.exists(BLE_FILE) else "") + ("n" if NET_INET is False else "")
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
    # 0.18 (Petr: „aktualizace dělá problémy“ – URLError hned po restartu, když síť ještě nenaběhla): 3 pokusy po 20 s,
    # krátký výpadek sítě není chyba (šedá „nevím“), červená jen když nejde 3× za sebou
    for i in range(3):
        try:
            http(RAW + "VERSION", timeout=20)
            break
        except Exception as e:
            if i == 2:
                st["upd_fail"] = st.get("upd_fail", 0) + 1
                log("Aktualizace: síť", type(e).__name__)
                ev("upd", False if st["upd_fail"] >= 3 else None, f"síť ({type(e).__name__})")
                return False
            time.sleep(20)
    st["upd_fail"] = 0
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


ST_REF = None                                             # 0.64: stav (rozvrh od hlídače) pro pi_levels


def main():
    st = load()
    global ST_REF
    ST_REF = st
    log(f"Chata Raspberry {VER} start" + ("" if HAVE_CRYPTO and HAVE_WS else
                                         f" – chybí balíčky ({'cryptography ' if not HAVE_CRYPTO else ''}"
                                         f"{'websocket-client' if not HAVE_WS else ''}) → spusť znovu instalaci"))
    tapo = Tapo(st)
    relay = Relay(tapo)
    if "|" in str(st.get("rl") or ""):                  # 0.54: adresa prostředníka z minula – připojit hned, i bez ntfy
        relay.cfg = st["rl"]
    global RELAY
    RELAY = relay
    orders = Orders(st, tapo, relay)
    lights = Lights(st, tapo, relay)
    orders.lights = lights
    global GEN, PWR
    GEN = Gen(st, tapo, relay)
    global RSOL
    RSOL = SolChg(st, tapo, relay)                        # 0.39: nabíjení River ze soláru (zásuvka 8)
    PWR = Pwr(st, relay)
    if HAVE_CRYPTO and conf().get("TAPO_EMAIL"):
        threading.Thread(target=tapo.scan, args=("start",), daemon=True).start()
        threading.Thread(target=relay.run, daemon=True).start()
        threading.Thread(target=orders.run, daemon=True).start()
    if HAVE_MQTT:
        threading.Thread(target=PWR.run, daemon=True).start()
    global BLE, CAMS, ALERTS, PKT, WD, RCTL, PHIST
    ALERTS = Alerts(st, tapo, relay)                      # 0.17: krok 6 – rychlá upozornění
    PKT = Pkt(st, tapo, relay)                            # 0.19: krok 7a – balík dat pro hlídače
    threading.Thread(target=DataW(st, PKT, tapo).run, daemon=True).start()
    WD = WDiag(st, tapo)                                  # 0.26: diagnostika Wi‑Fi
    RCTL, PHIST = RouterCtl(st, tapo), PlugHist(st, tapo)  # 0.29: krok 7c
    threading.Thread(target=WD.run, daemon=True).start()
    global PREV_LOG
    try:                                                   # 0.35: černá skříňka z minulého běhu
        PREV_LOG = open(BBOX).read()
        os.replace(BBOX, BBOX + ".minule")
        log("Černá skříňka: minulý běh skončil " + (PREV_LOG.strip().splitlines() or ["?"])[-1].split("uloženo ")[-1])
    except OSError:
        pass
    threading.Thread(target=blackbox, daemon=True).start()
    threading.Thread(target=netheal, daemon=True).start()   # 0.37: samooprava sítě
    if HAVE_CRYPTO:
        threading.Thread(target=PKT.run, daemon=True).start()
    threading.Thread(target=ALERTS.run, daemon=True).start()
    CAMS = Cams(st, tapo)                                 # 0.16: krok 5 – kamery
    global CAMW
    CAMW = CamWatch(st, tapo, CAMS, lights)               # 0.65: světlo na příjezd podle kamery u vchodu
    threading.Thread(target=CAMS.run, daemon=True).start()
    threading.Thread(target=CAMW.run, daemon=True).start()
    BLE = Ble(relay)                                      # 0.13: krok 4 – Bluetooth
    BLE.st = st                                           # 0.36: Ble potřebuje stav (0.31 ho používal bez něj → chyba každých 30 min)
    if HAVE_CRYPTO:
        threading.Thread(target=BLE.run, daemon=True).start()
        threading.Thread(target=ble_server, args=(relay,), daemon=True).start()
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
            # 0.54 (14./15. 12.: po restartu bez internetu se Raspberry hodinu nepřipojilo k prostředníkovi – adresa se brala
            # jen při startu a pak 1× za hodinu): bez adresy zkoušet každé 2 min, jinak 1× za hodinu
            if ts - last_fc > (3600 if "|" in (relay.cfg or "") else 120):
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
            try:
                RSOL.tick()
            except Exception as e:
                log("Nabíjení ze soláru:", type(e).__name__, str(e)[:100])
        # hlášení: hned po startu a pak každých 15 min (hlídač podle něj ví, že Raspberry světla obstará)
        if first or (now.minute % 15 == 0 and ts - st.get("hb_last", 0) > 600) or (relay.open and relay.nconn != hb_conn):
            hb_conn = relay.nconn if relay.open else hb_conn
            heartbeat(c, st, now, tapo, relay)
        relay.pub_lights()                           # 0.44: stav světel pro hodinky – po startu hned, pak při změně / po 30 min
        if ts - last_upd > 3600 and not (GEN and getattr(GEN, "watch", False)):   # 0.61: neaktualizovat při nabíjení z generátoru (restart)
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
