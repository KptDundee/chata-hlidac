#!/usr/bin/env python3
"""Hlídač chaty: čte Solar Guardian (EPEVER cloud) a posílá upozornění přes ntfy."""
import base64
import hashlib
import hmac
import json
import os
import sys
import re
import time
import urllib.request
import urllib.parse

import chladnuti
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

API_BASE = "https://hncloudapi.epsolarpv.com/usrCloud"
DISPATCH = "https://hncomm.epsolarpv.com:7100/"
APP_ID = "po246089zkljagiusdgq"
DEVICE_NO = "05070616093TM23Y-00076"  # brána regulátoru XTRA-N
TZ = ZoneInfo("Europe/Prague")
DATA_FILE = "data.enc"
KEEP_DETAIL_DAYS = 14

CONFIG_FILE = "nastaveni.txt"
DASHBOARD = "https://kptdundee.github.io/chata-hlidac/"
DEFAULTS = {
    "sirka": 50.08, "delka": 14.42,
    "nabito": True,
    "panely_nevyrabi": True, "panely_min_W": 5, "panely_rezerva_min": 45, "panely_po_dobu_min": 30,
    "baterie_slabne_V": 12.2, "baterie_slabne_reset_V": 12.5,
    "baterie_kriticka_V": 12.0, "baterie_kriticka_reset_V": 12.2, "baterie_setrna_pct": 50, "solar_doma_vyroba_pct": 35,
    "odpojeni_V": 11.6, "odpojeni_reset_V": 12.8,
    "regulator_offline_min": 30, "vecerni_souhrn_hodina": 20,
    "predpoved_noc": True,
    "kapacita_Ah": 200, "kapacita_odhad_Ah": 76, "noc_spotreba_W": 30, "menic_vlastni_W": 6, "desulfator_W": 0.25, "lednice_hlidat": True, "lednice_ticho_h": 3, "lednice_bezi_h": 2,
    "mraz_hlidat": True, "mraz_C": 0, "mraz_hash": 40, "plne_nabiti_dni": 14, "plne_nabiti_od_dni": 7, "ranni_kontrola2_pct": 7, "chladnuti_min_C": 19, "chladnuti_predstih_min": 60, "chladnuti_spat": "0:00", "spani": "", "river_rezerva_noc_pct": 15, "river_nabit_od_pct": 20, "solar_start_pct": 90, "solar_den_od_pct": 70, "svetla_simulace": "vypnuto", "svetla_simulace_svetla": "pokoj", "svetla_simulace_s": 90, "svetla_simulace_od_h": 1, "svetla_simulace_po_odjezdu_min": 15, "svetla_vitani": "vypnuto", "svetla_vitani_svetlo": "terasa", "svetla_vitani_pred_min": 10, "svetla_vitani_po_min": 20, "solar_pryc_pct": 25, "solar_setrit_rezerva_pct": 40, "rt_jmena": "", "opakovac_mac": "", "opakovac_ip": "", "zasuvka_rv_solar": "", "rsol_v_zap": 13.4, "rsol_v_vyp": 13.1, "rsol_plna_pct": 98, "data_limit_MB": 5000, "data_upozornit_MB": 500, "data_dokoupit_MB": 300, "data_zarizeni_MB": 50, "data_zbyva": "", "zdroj_dat": "flip", "zasuvka_prace": "", "prace_od": "", "opakovac_limit": 8, "router_limit": 35, "nabijeni_wifi": "7:ext, generator:ext, river:hlavni", "chladnuti_vyjimky": "",
    "teplomer_baterie": "", "teplomer_lednice": "", "lednice_max_C": 8,
    "teplomery": "", "teplomery_ticho_min": 60, "teplomery_baterie": "10, 5",
    "vlhkost_hlidat": "", "vlhkost_min": 35,
    "river_sn": "",
    "gen_rizeni": True, "gen_rizeni_pi": True, "gen_palivo": "benzin", "gen_max_benzin_W": 1800, "gen_max_lpg_W": 1600, "gen_nadrz_l": 4.0, "gen_benzin_dolit_pct": 5, "gen_benzin_stop_pct": 2, "gen_plyn_min_C": 0, "kanystry": "", "lahve_pb": "", "gen_rezerva_W": 100, "gen_zahrati_s": 30,
    "gen_po_behu_W": 200, "gen_mala_po_behu_W": 100, "gen_povel": "", "zatopeno": "", "hrnec": "", "kamery": "", "kamery_noc": "", "pi_teplota_max": 75, "gen_jine": "", "navic": "", "gen_rucne": "", "gen_spotrebice": "",
    "zasuvky_stale": "1, 4, 5, 9", "zasuvky_stale_min": 8,
    "zasuvka_flip": "9", "flip_nabijeni_rizeni": True, "flip_min_pct": 30, "brana_restart": "22:10", "zasuvka_router": "5", "router_nabijeni_rizeni": True, "chladnuti_teplomer": "Pokoj", "chladnuti_rano": "7:00", "chladnuti_noc_od": "0:00", "chladnuti_noc_do": "7:00", "chladnuti_cil_C": 21, "chladnuti_min_vecery": 5, "venku_sirka": 50.095, "venku_delka": 14.517, "flip_teplota_max_C": 40, "kabely_ubytek_V": 0.35, "kabely_odpor_mOhm": 20, "oprava_spoju": "2026-10-14 18:00", "nutne_river_v": "22:00", "den_do": "22:00",
    "chladnuti_venku_teplomer": "OUTDOOR", "vstavani": "",
    "zasuvka_menic": "", "zasuvky_river": "2, 3, 6", "river_noci_od": "2026-10-15", "zasuvka_generator": "7",
    "river_auto": True, "river_auto_ip": "8", "river_auto_pv_on": 150, "river_auto_pv_off": 100,
    "river_auto_v_off": 12.5, "river_auto_off_min": 20, "river_auto_v_drzet": 13.0, "river_auto_boost": True, "boost_V": 14.4, "float_V": 13.7, "odber_hlidat": True, "odber_z_baterie_A": 2.0, "odber_navic_W": 40, "lednice_max_W": 80, "river_auto_notifikace": False,
    "brana_hlidat": True, "brana_ticho_min": 60, "telefon_baterie_pod": 15, "telefon_upozornit": "50,30,20,10,0",
    "river_vymenit": True, "river_vymenit_pod": 15, "river_Wh": 768, "river_rezerva_pct": 5, "river_nabita": True,
    "zasuvka_lednice": "4", "ostatni_hlidat": True,
    "pocasi": True, "rezim": "auto", "zima_pripojit_od_V": 12.7, "zima_pripojit_do_V": 12.4,
    "sezona_upozornit": True,
    "panely_pocet": 2, "panel_Wp": 410, "pojistka_A": 30, "pojistka_rezerva": 1.0, "panely_doporucit": True,
}

POINTS = {  # klíč: (dataPointId, itemId)
    "pv_w": (101415607, "34"),
    "bat_v": (101415576, "3"),
    "bat_a": (101415595, "22"),
    "bat_soc": (101415615, "42"),
    "bat_t": (101415605, "32"),
    "status": (101415639, "66"),
    "day_kwh": (101415577, "4"),
    "min_v": (101415632, "59"),
    "max_v": (101415625, "52"),
    "month_kwh": (101415599, "26"),
    "total_kwh": (101415619, "46"),
}
STATUS = {0: "nenabíjí", 1: "Float (nabito)", 2: "Boost (nabíjí)", 3: "Equalize"}


def post(url, body, headers):
    h = {"Content-Type": "application/json", "Accept": "*/*", "AppId": APP_ID,
         "languageType": "1", "usr-source": "usr-web"}
    h.update(headers)
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:            # 6.93: u chyby i kterou adresu a co server odpověděl (26. 11. „HTTP 400“ bez detailu)
        try:
            txt = e.read().decode(errors="replace")[:200]
        except Exception:
            txt = ""
        raise RuntimeError(f"HTTP {e.code} {urllib.parse.urlparse(url).path}: {txt}") from None


def find_token(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.lower() == "token" and isinstance(v, str) and v:
                return v
        for v in o.values():
            t = find_token(v)
            if t:
                return t
    return None


def login(account, password):
    body = {"account": account, "password": hashlib.md5(password.encode()).hexdigest(), "isPhone": 0}
    for path in ("/user/login", "/Login/loginByPassword"):
        d = post(API_BASE + path, body, {})
        if d.get("status") == 0 and find_token(d.get("data")):
            return find_token(d.get("data"))
    raise SystemExit(f"Přihlášení selhalo: status={d.get('status')} info={d.get('info')}")


def dev_server(token):
    d = post(DISPATCH + "device/getDevServerAddr", {"type": 3, "deviceNos": [DEVICE_NO]}, {"token": token})
    srv = (d.get("data", d) or {}).get("devServer") or []
    if not srv:
        raise SystemExit(f"Dispatch selhal: {str(d)[:200]}")
    url = srv[0]["url"]
    return (url if url.startswith("http") else "https://" + url).rstrip("/")


# ---- 5.115: vstupní kontrola – hodnota mimo fyzikálně možný rozsah se zahodí (= nevíme), ne použije ----
RANGES = {"bat_v": (8, 17), "bat_a": (-10, 60), "pv_w": (0, 3000), "bat_t": (-40, 80), "bat_soc": (0, 100),
          "status": (0, 10), "day_kwh": (0, 50), "min_v": (0, 17), "max_v": (0, 17), "month_kwh": (0, 2000),
          "total_kwh": (0, 1e6), "inv_v": (8, 17), "inv_w": (0, 4000), "plug_w": (0, 4000), "plug_wh": (0, 200000),
          "temp": (-40, 80), "hum": (0, 100), "pct": (0, 100), "rv_w": (0, 4000)}
REJ = {}                                          # zahozené hodnoty tohoto běhu: klíč → [počet, poslední hodnota]


def ok_val(key, x):
    """x, když je číslo v rozsahu RANGES[key]; jinak None (a zapíše se do REJ). None zůstane None."""
    if x is None:
        return None
    try:
        f = float(x)
    except (TypeError, ValueError):
        f = None
    lo, hi = RANGES[key]
    if f is None or f != f or not lo <= f <= hi:
        r = REJ.setdefault(key, [0, x])
        r[0] += 1
        r[1] = x
        return None
    return x


def rej_log(data, now):
    """Zahozené hodnoty do Deníku – každý druh nejvýš jednou denně."""
    if not REJ:
        return
    st = data.setdefault("state", {})
    seen = st.setdefault("rej_day", {})
    today = now.strftime("%Y-%m-%d")
    new = {k: v for k, v in REJ.items() if seen.get(k) != today}
    if new:
        log("err", "Nesmyslné hodnoty zahozeny (mimo rozsah): " + ", ".join(f"{k} {v[0]}× (např. {v[1]})" for k, v in new.items()))
        for k in new:
            seen[k] = today
    REJ.clear()


HIST_URLS = ("https://hncloudapi.epsolarpv.com:7002",)   # odtud čte historii web Solar Guardian


def history(token, dp_id, start, end, base=None):
    """Historie jednoho údaje (po ~10 min) za období [start, end) jako [(ms, float), ...]."""
    out, offset, page = [], 0, 1000
    urls = ([base] if base else []) + list(HIST_URLS)
    fmt_dt = lambda t: t.strftime("%Y-%m-%d %H:%M:%S")
    while True:
        body = {"devDatapoints": [{"deviceNo": DEVICE_NO, "dataPointId": dp_id}],
                "start": int(start.timestamp() * 1000), "end": int(end.timestamp() * 1000) - 1,
                "startDt": fmt_dt(start), "endDt": fmt_dt(end - timedelta(seconds=1)),
                "limit": page, "row": page, "offset": offset, "timeSort": "asc"}
        d, err = None, None
        for u in urls:
            try:
                d = post(u + "/history/getDatapointHistory0", body, {"token": token})
                if d.get("status") == 0:
                    break
            except Exception as e:
                err = e
                d = None
        if not d or d.get("status") != 0:
            raise RuntimeError(f"historie {dp_id}: {err or str(d)[:150]}")
        items = d.get("data") or []
        if isinstance(items, dict):
            items = items.get("list") or items.get("rows") or []
        key = next((k for k, (dp, _) in POINTS.items() if dp == dp_id), None)
        for it in items:
            try:
                val = float(it["value"])
            except (KeyError, TypeError, ValueError):
                continue
            if key in RANGES and ok_val(key, val) is None:
                continue                                  # 5.115: mimo rozsah = zahodit
            try:
                out.append((int(it["time"]), val))
            except (KeyError, TypeError, ValueError):
                pass
        if len(items) < page or offset > 20000:
            return out
        offset += page


def night_window(date, cfg):
    """Noc končící ráno dne `date`: od západu (předchozí den) + 2 h (odezní povrchový náboj) do východu slunce."""
    _, set_prev = sun_times(cfg["sirka"], cfg["delka"], date - timedelta(days=1))
    rise, _ = sun_times(cfg["sirka"], cfg["delka"], date)
    if not rise or not set_prev:
        return None, None
    return set_prev + timedelta(hours=2), rise


def night_voltages(series, date, cfg):
    """series = [(unix_s, V)] → (V na začátku noci, V na konci noci) jako medián 30 min."""
    ts, te = night_window(date, cfg)
    if not ts:
        return None
    a, b = ts.timestamp(), te.timestamp()
    first = sorted(v for t, v in series if a <= t < a + 1800 and v > 5)
    last = sorted(v for t, v in series if b - 1800 <= t < b and v > 5)
    if not first or not last:
        return None
    return {"vs": round(first[len(first) // 2], 3), "ve": round(last[len(last) // 2], 3),
            "ts": int(a), "te": int(b)}


# ---- 5.112: hodinová energie zásuvek – jeden zdroj, kontrola kvality ----
HIST_KEEP_DAYS = 120


def hourly_merge(store, dk, arr, today):
    """Uloží hodinové Wh dne do store[dk]. Minulý den se nepřepíše horšími daty: energie za uplynulé hodiny
    nemůže ubýt – když nová řada dává o víc než 20 % (a 20 Wh) méně, zůstane stará (zásuvka si podrobnou
    historii po čase nepamatuje a vrací nuly). Vrací True, když se uložilo."""
    new = [None if x is None or x < 0 else x for x in arr]
    old = store.get(dk)
    if old and dk != today:
        so, sn = sum(x for x in old if x), sum(x for x in new if x)
        if sn < so * 0.8 - 20:
            return False
    store[dk] = new
    return True


def inv_hourly(data, cfg, dk):
    """Hodinové Wh zásuvky za měničem za den dk, jen když jim jde věřit, jinak None (= nevíme, ne nula).
    Zdroj: historie zásuvky podle čísla (tp_hist), záloha starší plug_hourly. Kontrola: součet dne musí sedět
    s tím, co hlídač za ten den načítal živě (days.tp), když to bylo aspoň 100 Wh (0,6–1,5×)."""
    mip = str(cfg.get("zasuvka_menic") or (data.get("inverter") or {}).get("mip") or "1")
    arr = ((data.get("tp_hist") or {}).get(mip) or {}).get(dk) or (data.get("plug_hourly") or {}).get(dk)
    if not arr:
        return None
    live = ((data.get("days", {}).get(dk) or {}).get("tp") or {}).get(mip)
    tot = sum(x for x in arr if x)
    lv = ((data.get("days", {}).get(dk) or {}).get("tpl") or {}).get(mip, live)   # tpl = jen živě načítaný součet
    if lv is not None and lv >= 100 and not 0.6 * lv <= tot <= 1.5 * lv:
        return None
    return arr


NH_DAYS = 90          # rozbor nocí: kolik nocí zpět z historie Solar Guardianu


def night_history(token, data, st, now, cfg, budget_s=60):
    """Rozbor nocí z historie Solar Guardianu (napětí, proud, režim, panely, teplota) + hodinová spotřeba
    zásuvky za měničem z Tapo (plug_hourly). data["nh"][večer YYYY-MM-DD] = jedna noc (večer → ráno).
    Postupně po 10 dnech odzadu, nejvýš budget_s za běh; každý den doplní uplynulou noc."""
    nh = data.setdefault("nh", {})
    lat, lon = cfg["sirka"], cfg["delka"]
    idle = cfg.get("menic_vlastni_W") or 6
    today = now.date()
    # noc k je hotová, až je 2 h po východu dne k+1
    want = []
    for back in range(NH_DAYS, 0, -1):
        k = today - timedelta(days=back)
        r1, _ = sun_times(lat, lon, k + timedelta(days=1))
        if r1 and now >= r1 + timedelta(hours=2) and k.isoformat() not in nh:
            want.append(k)
    t0 = time.time()
    while want and time.time() - t0 < budget_s:
        chunk = [want.pop(0)]
        while want and want[0] == chunk[-1] + timedelta(days=1) and len(chunk) < 10:
            chunk.append(want.pop(0))
        start = datetime(chunk[0].year, chunk[0].month, chunk[0].day, tzinfo=TZ)
        end = datetime(chunk[-1].year, chunk[-1].month, chunk[-1].day, tzinfo=TZ) + timedelta(days=2)
        ser = {}
        try:
            for key in ("bat_v", "bat_a", "status", "pv_w", "bat_t"):
                ser[key] = [(ms / 1000, val) for ms, val in history(token, POINTS[key][0], start, end)]
        except Exception as e:
            print("Rozbor nocí (historie):", e)
            break                                   # 5.111: doplnění spotřeby níž proběhne i tak
        for k in chunk:
            nh[k.isoformat()] = night_row(k, ser, data, lat, lon, idle)
        print(f"Rozbor nocí: {chunk[0]} – {chunk[-1]}")
    # 5.111: noci bez spotřeby za měničem doplnit, jakmile Brána pošle hodinovou historii (bez nového stahování SG)
    n_fix = 0
    for kk, row in nh.items():
        if not row.get("x"):                        # 5.112: každý běh znovu – opravená / zamítnutá data se projeví
            had = (row.get("nah"), row.get("dnet"))
            night_plug(row, datetime.fromisoformat(kk).date(), data, lat, lon, idle)
            if (row.get("nah"), row.get("dnet")) != had:
                n_fix += 1
    if n_fix:
        print(f"Rozbor nocí: změněna spotřeba za měničem u {n_fix} nocí")
    for kk in sorted(nh)[:-NH_DAYS - 10]:
        nh.pop(kk)


def night_plug(row, k, data, lat, lon, idle):
    """5.111: spotřeba za měničem v noci k z hodinové historie zásuvky (plug_hourly). Samostatně, protože
    Brána posílá jen celé uplynulé dny – ranní hodiny noci dorazí až další den. Doplňuje se tedy opakovaně,
    dokud data nejsou (dřív se noc spočítala jednou ráno bez ranních hodin a zůstala bez „Ah z bat.“ navždy)."""
    rise, set_ = sun_times(lat, lon, k)
    r1, _ = sun_times(lat, lon, k + timedelta(days=1))
    if not (rise and set_ and r1):
        return
    R, S, R1 = rise.timestamp(), set_.timestamp(), r1.timestamp()
    cfg_ = data.get("cfg") or {}
    for k_ in ("nwh", "nah", "dwh", "dnet"):          # 5.112: vždy znovu z aktuálních (ověřených) dat
        row.pop(k_, None)

    def wh(a, b):
        tot, cov, t = 0.0, 0.0, a
        while t < b:
            dt_ = datetime.fromtimestamp(t, TZ)
            hs = dt_.replace(minute=0, second=0, microsecond=0)
            he = hs + timedelta(hours=1)
            seg = min(b, he.timestamp()) - t
            arr = inv_hourly(data, cfg_, hs.strftime("%Y-%m-%d"))
            # hodina od půlnoci skutečně uplynulá (den změny času má 23 / 25 h)
            mid = hs.replace(hour=0).timestamp()
            hi = int((hs.timestamp() - mid) // 3600)
            if arr and hi < len(arr) and arr[hi] is not None:
                tot += arr[hi] * seg / 3600
                cov += seg
            t += seg
        return tot if cov >= (b - a) * 0.8 else None
    nw, dw = wh(S, R1), wh(R, S)
    if nw is not None:
        row["nwh"] = round(nw)
        row["nah"] = round((nw / 0.88 + idle * (R1 - S) / 3600) / 12.3, 1)        # z baterie přes noc
    if dw is not None:
        row["dwh"] = round(dw)
        if row.get("ai") is not None:
            row["dnet"] = round(row["ai"] - (dw / 0.88 + idle * (S - R) / 3600) / 12.8, 1)   # čistě do baterie přes den


def night_row(k, ser, data, lat, lon, idle):
    rise, set_ = sun_times(lat, lon, k)
    r1, _ = sun_times(lat, lon, k + timedelta(days=1))
    if not (rise and set_ and r1):
        return {"x": 1}
    R, S, R1 = rise.timestamp(), set_.timestamp(), r1.timestamp()
    sel = lambda key, a, b: [(t, v) for t, v in ser.get(key, []) if a <= t < b]
    V = [(t, v) for t, v in sel("bat_v", S, R1 + 5400) if v > 5]
    if len(V) < 6:
        return {"x": 1}
    row = {"hrs": round((R1 - S) / 3600, 2)}
    v0 = sorted(v for t, v in V if S + 2700 <= t <= S + 4500)
    row["v0"] = round(v0[len(v0) // 2], 2) if v0 else None
    row["vmin"] = round(min(v for t, v in V), 2)
    ve = [v for t, v in V if R1 - 3600 <= t <= R1 + 900]
    row["ve"] = round(min(ve), 2) if ve else None
    # přes den: Ah z regulátoru, režimy
    A = sel("bat_a", R, S)
    ai = 0.0
    for (t1, a1), (t2, _) in zip(A, A[1:]):
        if a1 > 0:
            ai += a1 * min(t2 - t1, 1800) / 3600
    row["ai"] = round(ai, 1) if len(A) > 10 else None
    St = sel("status", R - 3600, S + 3600)
    row["fl"] = next((int(t) for t, v in St if int(v) == 1), 0) if St else None
    bm = 0
    for (t1, v1), (t2, _) in zip(St, St[1:]):
        if int(v1) == 2:
            bm += min(t2 - t1, 1800)
    row["bm"] = round(bm / 60) if St else None
    vmax = [v for t, v in sel("bat_v", R, S) if v > 5]
    row["vmax"] = round(max(vmax), 2) if vmax else None
    T = [v for t, v in sel("bat_t", S, R1) if -40 < v < 80]
    row["tn"] = round(min(T), 1) if T else None
    row["prod"] = (data.get("days", {}).get(k.isoformat()) or {}).get("solar_kwh")
    night_plug(row, k, data, lat, lon, idle)
    return row


def day_yield(vals, rise, base0=None):
    """Výroba dne z počítadla regulátoru. Regulátor ho nenuluje o půlnoci (ráno ještě ukazuje včerejšek),
    takže: výroba = hodnota − základ; základ = poslední hodnota před východem slunce (nebo konec předchozího dne);
    když počítadlo spadne pod základ (vynulování), základ = 0. Před východem výroba 0.
    vals = [(t, kWh)] seřazené; vrací (kWh, poslední hodnota)."""
    base, prod, last = base0, 0.0, base0
    for t, r in vals:
        if rise is not None and t < rise:
            base = r
        else:
            if base is None:
                base = 0.0
            elif r < base - 0.01:
                base = 0.0
            prod = max(prod, r - base)
        last = r
    return round(prod, 2), last


def import_history(token, data, st, now, cfg, budget_s=90):
    """Postupně (po měsících, odzadu) doplní denní výrobu, min/max napětí a noční napětí ze Solar Guardianu."""
    if not st.get("hist_v8"):              # 3.87: výroba dne až od vynulování počítadla (ne včerejšek po půlnoci) → projít znovu
        st.update({"hist_v6": False, "hist_v8": True})
    if not st.get("hist_v7"):              # 3.47: min/max dne jen ze vzorků (bez okamžitých propadů regulátoru) → projít znovu
        st.update({"hist_v6": False, "hist_v7": True, "minmax_over": True})
    if not st.get("hist_v6"):              # nová verze importu (+ plná, nejnižší napětí, špička proudu) → projít znovu
        st.update({"hist_v3": True, "hist_v4": True, "hist_v5": True, "hist_v6": True, "hist_done": False, "hist_back": 0, "hist_empty": 0, "hist_err": 0})
        for d in data["days"].values():
            d.pop("nv", None)
            d.pop("h", None)
            if d.get("c") is False:
                d.pop("c")
    if st.get("hist_done"):
        return
    t0 = time.time()
    first = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    back = st.get("hist_back", 0)          # kolik měsíců zpět už je hotovo
    empty = st.get("hist_empty", 0)
    while time.time() - t0 < budget_s:
        y, m = first.year, first.month - back
        while m <= 0:
            y, m = y - 1, m + 12
        start = first.replace(year=y, month=m)
        end = (start + timedelta(days=32)).replace(day=1)
        got = 0
        try:
            daily, vser, full = {}, [], {}
            for key in ("day_kwh", "bat_v", "bat_a", "status"):
                for ms, val in history(token, POINTS[key][0], start, end):
                    if key != "day_kwh":
                        full.setdefault(int(ms / 1000) // 60 * 60, {})[{"bat_v": "v", "bat_a": "a", "status": "s"}[key]] = val
                    if key in ("bat_a", "status"):
                        continue
                    if key == "bat_v":
                        vser.append((ms / 1000, val))
                    dk = datetime.fromtimestamp(ms / 1000, TZ).strftime("%Y-%m-%d")
                    dd = daily.setdefault(dk, {})
                    if key == "day_kwh":
                        dd.setdefault("dk", []).append((ms / 1000, val))
                    elif key == "bat_v" and val > 5:
                        if val < dd.get("min_v", 99):
                            dd["min_t"] = int(ms / 1000)
                        dd["min_v"] = min(dd.get("min_v", 99), val)
                        dd["max_v"] = max(dd.get("max_v", 0), val)
                    got += 1
            last_r = None
            for dk in sorted(daily):
                dd = daily[dk]
                if dd.get("dk"):
                    dt_ = datetime.strptime(dk, "%Y-%m-%d").date()
                    rs_ = sun_times(cfg["sirka"], cfg["delka"], dt_)[0]
                    dd["solar_kwh"], last_r = day_yield(sorted(dd["dk"]), rs_.timestamp() if rs_ else None, last_r)
            for dk, dd in daily.items():
                day = data["days"].setdefault(dk, {})
                if "solar_kwh" in dd and dk != now.strftime("%Y-%m-%d"):     # dnešek počítá record() průběžně
                    day["solar_kwh"] = dd["solar_kwh"]
                over = st.get("minmax_over") and dk != now.strftime("%Y-%m-%d")
                if "min_v" in dd:
                    if over or dd["min_v"] < day.get("min_v", 99):
                        day["min_t"] = dd.get("min_t")
                    day["min_v"] = round(dd["min_v"] if over else min(day.get("min_v", 99), dd["min_v"]), 2)
                if "max_v" in dd:
                    day["max_v"] = round(dd["max_v"] if over else max(day.get("max_v", 0), dd["max_v"]), 2)
            cser = [dict(t=t, **x) for t, x in sorted(full.items())]
            for x in cser:
                if x.get("s") is not None:
                    x["s"] = int(x["s"])
            lf = load_lookup(data, cfg)
            for dk in daily:
                date = datetime.strptime(dk, "%Y-%m-%d").date()
                nv = night_voltages(vser, date, cfg)
                if nv:
                    data["days"][dk]["nv"] = nv
                if "c" not in data["days"][dk] and date < now.date():
                    data["days"][dk]["c"] = charge_metric(cser, date, cfg, lf) or False
                if date < now.date():
                    a0 = datetime(date.year, date.month, date.day, tzinfo=TZ).timestamp()
                    dser = [x for x in cser if a0 <= x["t"] < a0 + 86400]
                    if any(x.get("s") is not None for x in dser):
                        data["days"][dk]["fl"] = next((x["t"] for x in dser if x.get("s") == 1), 0)
                    aa = [x["a"] for x in dser if x.get("a") is not None and x.get("s") != 1]
                    if aa:
                        data["days"][dk]["pa"] = round(max(aa), 1)
                    vv = [x["v"] for x in dser if x.get("v") and x["v"] > 5]
                    if vv:
                        data["days"][dk]["mp"] = round(min(vv), 2)
        except Exception as e:
            print("Import historie:", e)
            st["hist_err"] = st.get("hist_err", 0) + 1
            if st["hist_err"] >= 5:
                st["hist_done"] = True
            return
        print(f"Import historie {start:%Y-%m}: {got} hodnot")
        back += 1
        empty = empty + 1 if got == 0 else 0
        st["hist_back"], st["hist_empty"] = back, empty
        if empty >= 3 or back >= 60:       # 3 prázdné měsíce za sebou = dál už nic není
            st["hist_done"] = True
            st["minmax_over"] = False
            print("Import historie hotový.")
            return


def backfill_points(token, data, now, hours=3):
    """Doplní body historie mezi běhy hlídače (cron běží nepravidelně, v noci i po 30–40 min) z historie
    Solar Guardianu (~10 min) – graf napětí pak ukáže i skutečné minimum dne."""
    ts = int(now.timestamp())
    start = datetime.fromtimestamp(ts - hours * 3600, TZ).replace(second=0, microsecond=0)
    end = now + timedelta(minutes=1)
    ser = {}
    for key in ("bat_v", "bat_a", "pv_w", "status", "bat_soc"):
        for ms, val in history(token, POINTS[key][0], start, end):
            if val is None or key == "bat_soc" and not 0 <= val <= 100:
                continue
            ser.setdefault(int(ms / 1000) // 60 * 60, {})[key] = round(int(val) if key == "status" else val, 2)
    have = sorted(p["t"] for p in data["points"])
    import bisect
    added = 0
    for t, x in sorted(ser.items()):
        if "bat_v" not in x or x["bat_v"] <= 5 or t > ts - 120:
            continue
        i = bisect.bisect_left(have, t)
        if any(abs(have[j] - t) < 300 for j in (i - 1, i) if 0 <= j < len(have)):
            continue
        data["points"].append({"t": t, **x, "bf": 1})
        bisect.insort(have, t)
        added += 1
        day = data["days"].setdefault(datetime.fromtimestamp(t, TZ).strftime("%Y-%m-%d"), {})
        if x["bat_v"] < day.get("min_v", 99):
            day["min_t"] = t
        day["min_v"] = round(min(day.get("min_v", 99), x["bat_v"]), 2)
        day["max_v"] = round(max(day.get("max_v", 0), x["bat_v"]), 2)
        if x.get("bat_soc") is not None:
            day["soc_min"] = min(day.get("soc_min", 999), x["bat_soc"])
            day["soc_max"] = max(day.get("soc_max", -1), x["bat_soc"])
    data["points"].sort(key=lambda p: p["t"])
    if hours > 3:     # první plné doplnění: dnešní min/max přepočítat jen z bodů (dřív v něm byl i okamžitý propad regulátoru)
        dk = now.strftime("%Y-%m-%d")
        today = [p for p in data["points"] if p.get("bat_v") and p["bat_v"] > 5
                 and datetime.fromtimestamp(p["t"], TZ).strftime("%Y-%m-%d") == dk]
        if today:
            lo = min(today, key=lambda p: p["bat_v"])
            day = data["days"].setdefault(dk, {})
            day.update({"min_v": round(lo["bat_v"], 2), "min_t": lo["t"], "max_v": round(max(p["bat_v"] for p in today), 2)})
    if added:
        print(f"Doplněno {added} bodů z historie Solar Guardianu")


DEV_ALIAS = {}


def _dev_norm(n):
    import re as _re
    return _re.sub(r"\s+", " ", str(n or "")).strip().lower()


def dev_alias_fix(data):
    """5.198 (Petr: grafy světel 2×): zařízení bez čísla v názvu (žárovky Tapo) Flip pozná podle adresy v síti. Po restartu
    routeru dostala jinou adresu → nové zařízení se stejným jménem. Teď: stejné jméno = stejné zařízení, drží se první adresa
    (data.dev_alias); záznamy pod novou adresou se k ní jednou přesunou (dny, body) a jméno pod novou adresou zmizí."""
    import re as _re
    global DEV_ALIAS
    names = data.setdefault("plug_names", {})
    al = data.setdefault("dev_alias", {})
    groups = {}
    for ip, n in list(names.items()):                  # pořadí = kdy se zařízení poprvé objevilo
        if n and not _re.match(r"\s*\(\d{1,3}\)", str(n)):
            groups.setdefault(_dev_norm(n), []).append(str(ip))
    for k, ips_ in groups.items():
        c = al.setdefault(k, ips_[0])
        for o in ips_:
            if o == c:
                continue
            for day in (data.get("days") or {}).values():
                for key in ("tp", "tps"):
                    dt = day.get(key)
                    if not dt or o not in dt:
                        continue
                    v = dt.pop(o)
                    if key == "tp":
                        dt[c] = round((dt.get(c) or 0) + (v or 0), 1)
                    elif isinstance(v, dict):
                        cur = dt.setdefault(c, {})
                        for kk, vv in v.items():
                            cur[kk] = round((cur.get(kk) or 0) + (vv or 0), 1)
            for p in data.get("points", []):
                tp = p.get("tp")
                if tp and o in tp:
                    v = tp.pop(o)
                    if c not in tp:
                        tp[c] = v
            names.pop(o, None)
            print(f"Zařízení „{names.get(c) or k}“: adresa .{o} sloučena do .{c} (stejné jméno)")
    DEV_ALIAS = al


def migrate_plug_ids(data, st, cfg):
    """Jednorázově: do 14. 10. 2026 se zásuvky ukládaly pod koncovkou IP adresy, od té doby pod číslem ze jména „(N) …“.
    Zásuvky, které měří pořád totéž – 220 V za měničem, lednice, Wi‑Fi – se ve staré historii přejmenují na nová čísla
    (podle starého jména v aplikaci Tapo). Ostatní staré záznamy zůstanou, web je nezobrazuje."""
    if st.get("tp_mig1"):
        return
    import re as _re
    names = data.get("plug_names") or {}
    new = {k: v for k, v in names.items() if _re.match(r"\s*\(\d{1,3}\)", str(v or ""))}
    old = {k: v for k, v in names.items() if k not in new}
    pats = [("menic", r"m[eě]ni[cč]|inverter|220|230"), ("lednice", r"lednic|fridge|chlad"), ("wifi", r"wi.?fi|router|internet|m7000")]
    want = {"menic": str(cfg.get("zasuvka_menic") or "1"), "lednice": str(cfg.get("zasuvka_lednice") or "4")}
    wf = next((k for k, v in new.items() if _re.search(pats[2][1], v, _re.I)), None)
    if wf:
        want["wifi"] = wf
    mp = {}
    for k, v in old.items():
        for cat, rx in pats:
            if cat in want and _re.search(rx, str(v), _re.I) and k != want[cat]:
                mp[k] = want[cat]
                break
    for day in data.get("days", {}).values():
        dt = day.get("tp")
        if not dt:
            continue
        for o, n in mp.items():
            if o in dt:
                dt[n] = round(dt.get(n, 0) + dt.pop(o), 1)
    for p in data.get("points", []):
        tp = p.get("tp")
        if tp:
            for o, n in mp.items():
                if o in tp:
                    tp[n] = tp.pop(o) if n not in tp else tp[n]
                    tp.pop(o, None)
    data["tp_mig"] = {o: [n, old[o]] for o, n in mp.items()}
    st["tp_mig1"] = True
    print("Přejmenování staré historie zásuvek:", data["tp_mig"])


def mw_avg(inv, prev=None):
    """6.429 (Petr 17. 12.: špička 800 W při rozběhu kompresoru trvá sekundy): odběr měniče pro bod = PRŮMĚR za interval
    z čítače energie zásuvky (ne okamžitá hodnota, která se v # počítá na celých ~10 min). Bez čítače zůstává okamžitá."""
    mw = inv.get("mw")
    mip = str(inv.get("mip") or "")
    if mw is None or not mip:
        return mw
    avg = next((v_ for k_, v_ in (inv.get("avg") or {}).items() if str(k_) == mip), None)
    if avg is None and prev:
        dt = inv["t"] - prev["t"]
        wh = lambda x: next((p.get("wh") for p in x.get("tp", []) if str(p.get("ip")) == mip), None)
        a, b = wh(prev), wh(inv)
        if a is not None and b is not None and b >= a and 100 <= dt <= 1800:
            avg = (b - a) * 3600 / dt
    return round(avg, 1) if avg is not None else mw


def backfill_flip(data, now, cfg):
    """Flip posílá každých 10 min, ale hlídač (cron GitHubu) běží nepravidelně – často jen po 30–45 min. Ze zpráv
    v ntfy (drží 12 h) doplní odběr a zásuvky i do mezer mezi běhy: k bodu regulátoru ze stejné chvíle (±5 min),
    jinak jako samostatný bod jen s údaji z Flipu."""
    msgs = data.pop("_inv_msgs", None) or []
    if len(msgs) < 2:
        return
    import bisect
    ts = now.timestamp()
    cut = ts - KEEP_DETAIL_DAYS * 86400
    pts = data["points"]
    times = [p["t"] for p in pts]
    added = filled = 0
    for n_, m in enumerate(msgs[:-1]):         # poslední zprávu zpracuje běžný běh
        inv = inv_from_msg(m, now, cfg)
        if not inv or inv["t"] < cut:
            continue
        lt_seen(data, inv)                     # 6.103: stav světel z každé zprávy (i té, co bod už má)
        if ts - inv["t"] < 120:
            continue
        t = inv["t"]
        plugs = {p["ip"]: p["w"] for p in inv.get("tp", []) if p.get("w") is not None and p.get("ip")}
        i = bisect.bisect_left(times, t)
        near = [j for j in (i - 1, i) if 0 <= j < len(pts) and abs(pts[j]["t"] - t) <= 300]
        ths = {x["n"]: x["t"] for x in inv.get("th", []) if x.get("t") is not None and t - x["tm"] < 1800}
        hhs = {x["n"]: x["h"] for x in inv.get("th", []) if x.get("h") is not None and t - x["tm"] < 1800}   # 6.230: vlhkost
        if near:
            pt = min((pts[j] for j in near), key=lambda q: abs(q["t"] - t))
            if ths and not pt.get("th"):
                pt["th"] = ths                 # 5.198: teploty i ze zpráv, které Flip poslal opožděně (výpadek Wi‑Fi)
                filled += 1
            if hhs and not pt.get("hh"):
                pt["hh"] = hhs
            if "tp" in pt or "mw" in pt:
                continue                       # už má data z Flipu
            filled += 1
        else:
            pt = {"t": t, "bf": 2}
            pts.insert(i, pt)
            times.insert(i, t)
            added += 1
        if ths and not pt.get("th"):
            pt["th"] = ths
        if hhs and not pt.get("hh"):
            pt["hh"] = hhs
        if inv.get("w") is not None:
            pt["ac_w"] = inv["w"]
        if inv.get("mw") is not None:
            pt["mw"] = mw_avg(inv, inv_from_msg(msgs[n_ - 1], now, cfg) if n_ else None)
        if (inv.get("gen") or {}).get("w") is not None:
            pt["gw"] = inv["gen"]["w"]
        if plugs:
            pt["tp"] = plugs
        lt_est(data, pt, inv)                  # 5.226: příkon žárovek z počítadla Wh
        cs_ = inv_src(inv, cfg)
        if cs_:
            pt["cs"] = cs_                     # 5.113: z čeho chata jela (i se stavem Victronu z té zprávy)
            pt["vs"] = vic_state(inv) or ""    # 5.119: stav Victronu (prázdné = neozval se)
        rcp = next((p for p in inv.get("tp", []) if str(p.get("ip")) == str(cfg.get("river_auto_ip") or "")), None)
        if rcp and rcp.get("on") == 1 and not rcp.get("off"):
            pt["rc"] = 1                       # nabíjení River ze soláru (zásuvka 8, neměří) zapnuté
        # napětí Victronu jen k bodu regulátoru ze stejné chvíle
        if inv.get("v") is not None:
            vt = t - (inv.get("age") or 0)
            k = bisect.bisect_left(times, vt)
            cand = [pts[j] for j in (k - 1, k) if 0 <= j < len(pts) and pts[j].get("bat_v") and abs(pts[j]["t"] - vt) <= 150]
            if cand:
                b = min(cand, key=lambda q: abs(q["t"] - vt))
                if b.get("ivs") is None:
                    b["iv"], b["ivs"] = inv["v"], int(vt - b["t"])
                    if inv.get("lw") is not None:
                        b["lw"] = inv["lw"]
    if added or filled:
        print(f"Flip: doplněno {filled} bodů, přidáno {added} bodů z ntfy")


def attach_flip(data, st, inv, now, cfg, topic):
    """5.114: poslední zpráva Flipu → bod ze stejné chvíle (±5 min, jinak vlastní bod) + denní energie zásuvek."""
    pt = flip_point(data, inv["t"])
    if inv.get("w") is not None:
        pt["ac_w"] = inv["w"]
    if inv.get("mw") is not None:
        pt["mw"] = mw_avg(inv)
    if (inv.get("gen") or {}).get("w") is not None:
        pt["gw"] = inv["gen"]["w"]
    if inv.get("v") is not None:            # napětí měřené měničem → jen k bodu regulátoru ze STEJNÉ chvíle
        sync_inverter_voltage(data, inv)
    plugs = {p["ip"]: p["w"] for p in inv.get("tp", []) if p.get("w") is not None and p.get("ip")}
    if plugs:
        pt["tp"] = plugs
    lt_seen(data, inv)
    data["_lt_log"] = True
    lt_est(data, pt, inv)              # 5.226: příkon žárovek z počítadla Wh
    data.pop("_lt_log", None)
    cs_ = inv_src(inv, cfg)
    if cs_:
        pt["cs"] = cs_                 # 5.113: z čeho chata jede (jeden výpočet, i se stavem Victronu)
        pt["vs"] = vic_state(inv) or ""    # 5.119: stav Victronu (prázdné = neozval se)
    ph_ = inv.get("ph") or {}
    if ph_.get("b") is not None:       # 4.53: baterie Flipu do historie (graf v dlaždici Flip)
        pt["pb"] = ph_["b"]
        pt["pc"] = 1 if ph_.get("c") else 0
        if ph_.get("t") is not None:
            pt["pt"] = ph_["t"]
    if inv.get("fc"):
        pt["fc"] = inv["fc"].get("on")
    if (inv.get("rt") or {}).get("b") is not None:
        pt["rb"] = inv["rt"]["b"]      # baterie routeru (graf, později řízení nabíjení)
        if inv["rt"].get("c") is not None:
            pt["rbc"] = 1 if inv["rt"]["c"] else 0      # 5.42: router se nabíjí (hlásí router)
    if isinstance(inv.get("rc"), dict) and not inv["rc"].get("miss") and inv["rc"].get("on") is not None:
        pt["rcon"] = 1 if inv["rc"]["on"] else 0        # 5.42: zásuvka routeru zapnutá (Flip 1.9)
    # 6.248 (Petr: „hlídat počet připojení – v kartě i s grafem“): zařízení připojená k routeru (limit router_limit, 6.483)
    rdv = ((inv.get("rt") or {}).get("net") or {}).get("dev")
    pr_ = data.get("pi_rdev") if rdv is None else None
    if rdv is None and pr_ and time.time() - (pr_[0] or 0) < 1800:
        rdv = pr_[1]
    if isinstance(rdv, (int, float)):
        pt["rdev"] = int(rdv)
    ths = {x["n"]: x["t"] for x in inv.get("th", []) if x.get("t") is not None and now.timestamp() - x["tm"] < 1800}
    if ths:
        pt["th"] = ths                 # 1.5: teploty z teploměrů Xiaomi
    hhs = {x["n"]: x["h"] for x in inv.get("th", []) if x.get("h") is not None and now.timestamp() - x["tm"] < 1800}
    if hhs:
        pt["hh"] = hhs                 # 6.230: vlhkost (předpověď suchého vzduchu)
    rcp = next((p for p in inv.get("tp", []) if str(p.get("ip")) == str(cfg.get("river_auto_ip") or "")), None)
    if rcp and rcp.get("on") == 1 and not rcp.get("off"):
        pt["rc"] = 1                   # nabíjení River ze soláru (zásuvka 8, neměří) zapnuté
    ow = other_load(data, st, cfg, now, topic, inv, st.get("ra_on"))
    if ow is not None:
        pt["ow"] = ow
    mday = datetime.fromtimestamp(inv["t"], TZ)                 # den podle času měření
    day = data["days"].setdefault(mday.strftime("%Y-%m-%d"), {})
    names = data.setdefault("plug_names", {})
    # denní energie zásuvek z PŘÍRŮSTKŮ počítadla: Tapo nuluje „dnes“ podle svých hodin (ne přesně
    # o půlnoci našeho dne), takže maximum by do nového dne přeneslo kus včerejška
    raw = st.setdefault("tp_raw", {})
    raw_t = st.setdefault("tp_raw_t", {})                     # 5.114: kdy bylo poslední počítadlo změřeno
    first_v2 = not st.get("tp_v2")
    # podíl zdrojů teď: solár (zásuvka 220 V za měničem) vs. River (zásuvky na výstupu River) → rozdělení spotřeby
    # 5.113: podíl solár / River podle jednoho výpočtu cabin_src; „nevíme“ jde do „u“ (web ho do podílu nepočítá)
    cs_now = inv_src(inv, cfg)
    if mday.strftime("%Y-%m-%d") < str(cfg.get("river_noci_od") or "2026-10-15"):
        fs = 1.0
    else:
        fs = {"s": 1.0, "r": 0.0, "0": 1.0}.get(cs_now)     # „0“: nic neodebírá – přírůstky ~0, na zdroji nezáleží
    for p in inv.get("tp", []):
        if p.get("ip") and p.get("n"):
            names[p["ip"]] = p["n"]
        if p.get("ip") and p.get("wh") is not None and not p.get("off") and not p.get("gone"):
            # 5.206: nedostupná zásuvka posílá jen poslední zapamatované počítadlo – do energie se nepočítá
            ip, wh = p["ip"], float(p["wh"])
            dt = day.setdefault("tp", {})
            if first_v2:                          # přechod na nový výpočet: dnešek nejvýš to, co ukazuje počítadlo
                dt[ip] = round(min(dt.get(ip, wh), wh), 1)
            elif raw_t.get(ip) and inv["t"] <= raw_t[ip]:
                continue                          # 5.114: stejné nebo starší měření už je započítané
            else:
                prev = raw.get(ip)
                inc = 0.0 if prev is None else (wh - prev if wh >= prev else wh)   # pokles = počítadlo se vynulovalo
                if 0 <= inc < 3000:
                    # 5.114: přírůstek přes půlnoc rozdělit podle času mezi oba dny
                    for dk_, part in split_days(raw_t.get(ip), inv["t"], inc):
                        d_ = data["days"].setdefault(dk_, {})
                        dt_ = d_.setdefault("tp", {})
                        dt_[ip] = round(dt_.get(ip, 0) + part, 1)
                        tl = d_.setdefault("tpl", {})            # 5.112: jen živě načítaný součet (historie ho nepřepisuje)
                        tl[ip] = round(tl.get(ip, 0) + part, 1)
                        sp = d_.setdefault("tps", {}).setdefault(ip, {"s": 0, "r": 0})
                        if fs is None:
                            sp["u"] = round(sp.get("u", 0) + part, 1)
                        else:
                            sp["s"] = round(sp["s"] + part * fs, 1)
                            sp["r"] = round(sp["r"] + part * (1 - fs), 1)
            raw[ip] = wh
            raw_t[ip] = int(inv["t"])
    st["tp_v2"] = True


def lt_est(data, pt, inv):
    """5.226 (Petr: svítí světlo v pokoji a nejsou vidět data odběru): žárovky Tapo neměří W, jen počítadlo Wh za den.
    Příkon = přírůstek počítadla za posledních ~30 min až 3 h (stejný den) / čas; zhasnuto = 0. Počítadlo se ukládá
    k bodu (tw), příkon do tp jako u zásuvek – graf i „ostatní“ pak světlo vidí."""
    lts = [p for p in inv.get("tp", []) if p.get("lt") and p.get("ip") and not p.get("off") and p.get("wh") is not None]
    if not lts:
        return
    t = pt["t"]
    day = datetime.fromtimestamp(t, TZ).date()
    tw = pt.setdefault("tw", {})
    for p in lts:
        ip = str(p["ip"])
        tw[ip] = p["wh"]
        w = None
        if p.get("on") != 1:
            w = 0.0
        else:
            for q in reversed(data.get("points", [])):
                if q["t"] > t - 1800:
                    continue
                if q["t"] < t - 3 * 3600 or datetime.fromtimestamp(q["t"], TZ).date() != day:
                    break
                w0 = (q.get("tw") or {}).get(ip)
                if w0 is not None:
                    if p["wh"] >= w0:
                        w = round((p["wh"] - w0) / ((t - q["t"]) / 3600), 1)
                    break
        if w is not None:
            pt.setdefault("tp", {})[ip] = w
        if data.get("_lt_log"):
            print(f"Světlo {p.get('n') or ip}: {'svítí' if p.get('on') == 1 else 'nesvítí'}, počítadlo {p['wh']} Wh, příkon "
                  f"{'–' if w is None else f'{w:.1f} W'}")


def flip_point(data, t):
    """Bod pro data z Flipu změřená v čase t: nejbližší bod do 5 min (přednostně bod regulátoru), jinak nový."""
    import bisect
    pts = data["points"]
    near = [q for q in pts[-40:] if abs(q["t"] - t) <= 300]
    if near:
        return min(near, key=lambda q: (q.get("bat_v") is None, abs(q["t"] - t)))
    p = {"t": int(t), "bf": 2}
    pts.insert(bisect.bisect_right([q["t"] for q in pts], t), p)
    return p


def split_days(t0, t1, amount):
    """Rozdělí množství z úseku [t0, t1] mezi dny podle času (půlnoc). Bez t0 nebo při nesmyslném úseku
    (> 2 dny) celé do dne t1. Vrací [(YYYY-MM-DD, díl)]."""
    d1 = datetime.fromtimestamp(t1, TZ)
    if not t0 or t0 >= t1 or t1 - t0 > 2 * 86400:
        return [(d1.strftime("%Y-%m-%d"), amount)]
    out, a = [], t0
    while True:
        da = datetime.fromtimestamp(a, TZ)
        nxt = datetime(da.year, da.month, da.day, tzinfo=TZ) + timedelta(days=1)
        b = min(t1, nxt.timestamp())
        out.append((da.strftime("%Y-%m-%d"), amount * (b - a) / (t1 - t0)))
        if b >= t1:
            return out
        a = b


def attach_rivers(data, rivers, now):
    """EcoFlow (čteno teď) k bodu z téže chvíle (±5 min), jinak vlastní bod."""
    pt = flip_point(data, int(now.timestamp()))
    pt["rv"] = [{k_: v_ for k_, v_ in (("s", r.get("soc")), ("i", r.get("in_w")), ("o", r.get("out_w")),
                                       ("k", str(r.get("sn", ""))[-6:]), ("de", r.get("de")), ("c", dc12_w(r)))
                 if v_ is not None or k_ not in ("de", "c")}
                for r in rivers]       # 5.142: „c“ = 12 V výstup (W)


def dc12_w(r):
    """5.142: kolik W jde 12 V výstupem River (světla). Když EcoFlow hlásí přímo 12 V / autozásuvku, bere se to,
    jinak celkový výstup − 220 V výstup. Bez údajů None."""
    if r.get("car_w") is not None:
        return round(r["car_w"], 1)
    if r.get("out_w") is not None and r.get("ac_out_w") is not None:
        return round(max(0.0, r["out_w"] - r["ac_out_w"]), 1)
    return None       # 4.99: „k“ = konec SN; 5.73: „de“ = počítadlo vybité energie


def sync_inverter_voltage(data, inv, tol=150):
    """Napětí Victronu přiřadí k bodu regulátoru, který je časově nejblíž (nejvýš tol s). Jinak by se porovnávaly
    dvě různé chvíle (Flip posílá po 10 min, regulátor má vlastní takt) a rozdíl napětí by vycházel i záporný.
    5.114: body regulátoru mají čas měření, takže se porovnává přímo s ním."""
    vt = inv["t"] - (inv.get("age") or 0)                       # kdy Victron měřil
    best, bd = None, None
    for p in data["points"][-24:]:
        if not p.get("bat_v"):
            continue
        dd = abs(p["t"] - vt)
        if bd is None or dd < bd:
            best, bd = p, dd
    if best is None or bd > tol:
        return
    best["iv"] = inv["v"]
    best["ivs"] = int(vt - best["t"])                            # posun v s (synchronizováno)
    if inv.get("lw") is not None:
        best["lw"] = inv["lw"]


def fix_ts(cfg):
    """Kdy se naposledy opravovaly spoje / pojistka (nastavení oprava_spoju): starší měření kabelů, přechody do Float
    a testy kapacity neplatí (špatný spoj zkresloval napětí, regulátor mohl přejít do Float dřív, než byla baterie plná)."""
    try:
        return datetime.strptime(str(cfg.get("oprava_spoju") or "").strip()[:16], "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp()
    except ValueError:
        try:
            return datetime.strptime(str(cfg.get("oprava_spoju") or "").strip()[:10], "%Y-%m-%d").replace(tzinfo=TZ).timestamp()
        except ValueError:
            return 0


def wiring_check(data, st, now, topic, cfg):
    """Úbytek napětí na kabelech a spojích (regulátor − Victron, jen časově souhlasná měření, minus stálý rozdíl
    kalibrace přístrojů změřený v klidu). Upozorní na výrazný úbytek hned a na zvýšený odpor spojů jednou denně."""
    ts = now.timestamp()
    idle = (cfg.get("menic_vlastni_W") or 6) + (cfg.get("desulfator_W") or 0)
    rows = []
    prev_pv = None
    for p in data.get("points", []):
        pv_ = p.get("pv_w")
        if p["t"] < max(ts - 3 * 86400, fix_ts(cfg)) or p.get("ivs") is None or not p.get("bat_v") or not p.get("iv"):
            prev_pv = pv_
            continue
        lw = p.get("lw", p.get("mw"))
        if lw is None:
            prev_pv = pv_
            continue
        # 5.79: regulátor a měnič neměří přesně ve stejnou chvíli (až 150 s, regulátor s přesností na minuty). Když jdou
        # mraky, nabíjecí proud a napětí se mění z vteřiny na vteřinu a rozdíl napětí je nesmysl. Platné je jen měření
        # bez slunce (panely < 5 W – napětí se mění pomalu), nebo při stálém slunci (proti předchozímu bodu ± 10 W, posun ≤ 60 s).
        # 5.80: stálé slunce relativně (± 10 % výkonu panelů, aspoň ± 10 W)
        ok = (pv_ or 0) < 5 or (prev_pv is not None and abs((pv_ or 0) - prev_pv) <= max(10, 0.10 * prev_pv) and abs(p["ivs"]) <= 60)
        prev_pv = pv_
        if not ok:
            continue
        ir, ii = max(p.get("bat_a") or 0, 0), (lw / 0.88 + idle) / p["iv"]
        rows.append((p["t"], p["bat_v"] - p["iv"], ir, ii))
    if not rows:
        return
    med = lambda a: sorted(a)[len(a) // 2]
    quiet = [r[1] for r in rows if r[2] < 0.5 and r[3] < 3]
    off = med(quiet) if len(quiet) >= 3 else 0.0
    data["wire_off"] = round(off, 3)
    lim_v = cfg.get("kabely_ubytek_V") or 0.35
    lim_r = cfg.get("kabely_odpor_mOhm") or 20
    t, dv, ir, ii = rows[-1]
    drop = dv - off
    # 5.80: posuzuje se hlavně odpor cesty (mΩ) – nezávisí na proudu, takže špatný spoj se pozná i v noci při malém
    # odběru. Od 5 A (při menším proudu je chyba měření napětí ±0,02 V moc velká). Velký úbytek ve voltech platí dál.
    cur_a = ir + ii
    r_mo = drop / cur_a * 1000 if cur_a >= 5 else None
    exceed = drop >= lim_v or (r_mo is not None and r_mo >= lim_r)
    # 4.46: po poplachu vždy další zpráva z dalšího spárovaného měření – potvrdí (trvá, už N. měření) nebo vyvrátí
    if "wire_acute" not in st and ts - st.get("wire_acute_t", 0) < 6 * 3600:    # poplach z doby před 4.46 (21. 10. 12:01)
        st["wire_acute"] = {"active": True, "t": int(st["wire_acute_t"]), "last_t": st["wire_acute_t"], "n": 1}
    wa = st.get("wire_acute")
    if wa and wa.get("active") and t > wa["last_t"] and ts - t < 1800:
        wa["last_t"] = t
        if exceed:
            wa["n"] += 1
        else:
            wa["active"], wa["end_t"] = False, int(ts)      # 5.95: konec – „✓“ pošle alarm níž
        wa["drop"], wa["a"] = round(drop, 2), round(ir + ii)
    elif ts - t < 1800 and exceed and ts - st.get("wire_acute_t", 0) > 6 * 3600:
        # 5.79: první platné překročení jen zapamatovat – upozornit až když ho potvrdí další platné měření
        pend = st.get("wire_pend")
        if pend and pend.get("t") != t and t - pend["t"] <= 3600:
            st["wire_acute_t"] = ts
            st["wire_acute"] = wa = {"active": True, "t": int(pend["t"]), "last_t": t, "n": 2, "drop": round(drop, 2), "a": round(ir + ii)}
            st.pop("wire_pend", None)
        elif not pend or pend.get("t") != t:
            st["wire_pend"] = {"t": t, "drop": round(drop, 2)}
    elif ts - t < 1800 and not exceed:
        st.pop("wire_pend", None)
    if wa:
        data["wire_state"] = {k: wa.get(k) for k in ("active", "t", "n", "drop", "a", "end_t")}
    # 5.95: jedno upozornění (kategorie 1) – potvrzené dvěma platnými měřeními, trvá do prvního měření v normě
    wa = st.get("wire_acute") or {}
    stale_w = bool(wa.get("active")) and ts - (wa.get("last_t") or 0) >= 7200     # 2 h bez platného měření (noc) → tiše
    alarm(st, topic, "wire", bool(wa.get("active")) and not stale_w, "🔥 Zkontroluj hned pojistku a spoje solární baterie",
          "Podívej se na pojistku, její pouzdro a spoje mezi regulátorem, baterií a měničem, jestli nejsou horké nebo natavené. Některý z nich má velký "
          f"odpor a mohl by se přehřát: regulátor ukazuje o {fmt(wa.get('drop'), 2)} V víc než měnič při {fmt(wa.get('a'), 0)} A ({wa.get('n', 0)}. měření po sobě).",
          5, "fire,warning", ok_title=False if stale_w else "✓ Úbytek na kabelech zase v normě")
    load = [(r[1] - off) / (r[2] + r[3]) for r in rows if r[0] >= ts - 86400 and r[2] + r[3] >= 5]   # 5.80: od 5 A
    if len(load) >= 4:
        mo = med(load) * 1000
        data["wire_mo"] = round(mo, 1)
        day = now.strftime("%Y-%m-%d")
        if mo >= lim_r and st.get("wire_warn_d") != day and ts - st.get("wire_acute_t", 0) > 86400:   # 5.80: ne vedle akutního
            digest(st, "🔧 Zvýšený odpor kabelů a spojů",
                   f"Za 24 h ~{fmt(mo, 0)} mΩ (v pořádku do ~10 mΩ), při 20 A úbytek ~{fmt(mo * 20 / 1000, 2)} V. Zkontroluj pojistku a spoje.")
            st["wire_warn_d"] = day


def night_modes(data, now, cfg, days_back=120):
    """Pro každý den: jak byla zatížená solární baterie v ~6 h před nejnižším napětím dne (obvykle noc → ráno).
    days[k]["mn"] = "s" (chatu napájela solární baterie přes měnič) | "r" (chata na River / měnič bez odběru,
    baterie v klidu) – minima obou druhů nejsou porovnatelná. Bez dat se nic nezapíše."""
    rids = ips(cfg.get("zasuvky_river"))
    od = str(cfg.get("river_noci_od") or "2026-10-15")      # dřív v noci River nejel (zásuvky sloužily jinak)
    pts = data.get("points") or []
    for k in sorted(data.get("days", {}))[-days_back:]:
        day = data["days"][k]
        if k < od:
            day["mn"] = "s"
            continue
        t = day.get("min_t") or datetime.strptime(k + " 06:00", "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp()
        a = t - 6 * 3600
        # 1) body hlídače (posledních 14 dní): odběr za měničem vs. zásuvky River
        sol = riv = 0
        for p in pts:
            if a <= p["t"] <= t:
                cs_ = pt_src(p, cfg)               # 5.113: jeden výpočet; „nevíme“ se nepočítá
                if cs_ == "s":
                    sol += 1
                elif cs_ in ("r", "0"):
                    riv += 1
        mode = None
        src = "p"
        if sol + riv >= 3:
            mode = "s" if sol >= riv else "r"
        else:
            src = "h"
            # 2) hodinová spotřeba zásuvky za měničem (Tapo si ji pamatuje): ~0 Wh = chata nebrala ze solární baterie
            vals, h = [], a
            while h < t:
                dt_ = datetime.fromtimestamp(h, TZ)
                arr = inv_hourly(data, cfg, dt_.strftime("%Y-%m-%d"))      # 5.112: jen ověřená data
                if arr and dt_.hour < len(arr) and arr[dt_.hour] is not None:
                    vals.append(arr[dt_.hour])
                h += 3600
            if len(vals) >= 3:
                mode = "s" if sum(vals) / len(vals) > 5 else "r"
        if mode:
            day["mn"] = mode
            day["mns"] = src
        elif day.get("mns") != "p":
            day.pop("mn", None)                   # 5.112: odhad z hodinové historie bez ověřených dat neplatí
            day.pop("mns", None)


def import_soc_history(token, data, st, now, budget_s=40):
    """Jednorázově (po měsících, odzadu) doplní nejnižší a nejvyšší nabití dne (%) podle regulátoru ze Solar Guardianu."""
    if st.get("soc_hist_done"):
        return
    t0 = time.time()
    first = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    back, empty = st.get("soc_hist_back", 0), st.get("soc_hist_empty", 0)
    while time.time() - t0 < budget_s:
        y, m = first.year, first.month - back
        while m <= 0:
            y, m = y - 1, m + 12
        start = first.replace(year=y, month=m)
        end = (start + timedelta(days=32)).replace(day=1)
        try:
            daily = {}
            for ms, val in history(token, POINTS["bat_soc"][0], start, end):
                if val is None or not (0 <= val <= 100):
                    continue
                dk = datetime.fromtimestamp(ms / 1000, TZ).strftime("%Y-%m-%d")
                lo, hi = daily.get(dk, (999, -1))
                daily[dk] = (min(lo, val), max(hi, val))
        except Exception as e:
            print("Import historie nabití:", e)
            st["soc_hist_err"] = st.get("soc_hist_err", 0) + 1
            if st["soc_hist_err"] >= 5:
                st["soc_hist_done"] = True
            return
        for dk, (lo, hi) in daily.items():
            day = data["days"].setdefault(dk, {})
            day["soc_min"] = min(day.get("soc_min", 999), lo)
            day["soc_max"] = max(day.get("soc_max", -1), hi)
        print(f"Import historie nabití {start:%Y-%m}: {len(daily)} dní")
        back += 1
        empty = empty + 1 if not daily else 0
        st["soc_hist_back"], st["soc_hist_empty"] = back, empty
        if empty >= 3 or back >= 60:
            st["soc_hist_done"] = True
            return


def sg_dev_url(hdr):
    """Adresa datového serveru regulátoru. 6.93 (26. 11. od 5:30: dispatch Solar Guardian vrací „400 Bad Request“,
    i když přihlášení projde – hlídač pak nic nepočítal): poslední funkční adresa se pamatuje a při chybě dispatche použije."""
    st_ = (_DATA or {}).setdefault("state", {}) if _DATA is not None else {}
    try:
        d = post(DISPATCH + "device/getDevServerAddr", {"type": 3, "deviceNos": [DEVICE_NO]}, hdr)
        srv = (d.get("data", d) or {}).get("devServer") or []
        if not srv:
            raise RuntimeError(f"Dispatch selhal: {str(d)[:200]}")
        url = srv[0]["url"]
        url = url if url.startswith("http") else "https://" + url
        st_["sg_srv"] = url
        return url
    except Exception as e:
        if st_.get("sg_srv"):
            print(f"Solar Guardian: dispatch nejde ({str(e)[:120]}) – beru poslední adresu serveru")
            return st_["sg_srv"]
        raise


def read_values(token):
    hdr = {"token": token}
    url = sg_dev_url(hdr)
    pts = [{"deviceNo": DEVICE_NO, "slaveIndex": "1", "itemId": it, "dataPointId": dp} for dp, it in POINTS.values()]
    d = post(url.rstrip("/") + "/history/lastDatapoint", {"devDatapoints": pts}, hdr)
    if d.get("status") != 0:
        raise SystemExit(f"Čtení dat selhalo: {str(d)[:200]}")
    by_id = {i["dataPointId"]: i for i in d["data"]["list"]}
    out, newest = {}, 0
    for k, (dp, _) in POINTS.items():
        i = by_id.get(dp) or {}
        try:
            out[k] = float(i.get("value"))
        except (TypeError, ValueError):
            out[k] = None
        if k in RANGES and out[k] is not None and ok_val(k, out[k]) is None:
            print("Regulátor: nesmyslná hodnota", k, out[k], "– nepoužito")     # 17. 10. 2026 poslal 1446 %
            out[k] = None
        newest = max(newest, int(i.get("time") or 0))
    out["age_min"] = (time.time() * 1000 - newest) / 60000 if newest else None
    return out


EVENTS = []   # události tohoto běhu → data["log"] (deník do večerního souhrnu a na web)


def log(kind, text):
    """kind: 'ev' = událost / upozornění, 'auto' = automatika, 'err' = chyba."""
    EVENTS.append({"t": int(time.time()), "k": kind, "x": str(text)[:160]})


def flush_log(data):
    lg = data.setdefault("log", [])
    for e in EVENTS:
        if e["k"] == "err":          # opakovaná stejná chyba → jeden řádek s počtem
            key = e["x"][:40]
            prev = next((x for x in reversed(lg[-30:]) if x["k"] == "err" and x["x"][:40] == key), None)
            if prev and e["t"] - prev.get("t2", prev["t"]) < 45 * 60:
                prev["t2"], prev["n"], prev["x"] = e["t"], prev.get("n", 1) + 1, e["x"]
                continue
        lg.append(e)
    EVENTS.clear()
    cut = time.time() - 14 * 86400
    data["log"] = [x for x in lg if x.get("t2", x["t"]) >= cut][-600:]


# Priority (4.02) – v aplikaci ntfy má každá vlastní zvuk (Android: Kategorie oznámení):
#   5 Nejvyšší = TEĎ jednej (přepni na River, měnič se vypíná, odpoj spotřebiče, pojistka, Flip skoro vybitý)
#   4 Vysoká   = důležité, vyřeš brzy (nevydrží do rána, alarm měniče, data nechodí, odběr navíc, vyměň River…)
#   3 Výchozí  = doporučení / informace s radou (kabely, kapacita, sezóna, panely, pod 50 #…)
#   2 Malá     = jen pro informaci (nabito / Float, zase posílá, nabíjení River zapnuto, souhrn dne bez chyb)
#   1 Nejnižší = data pro hodinky a probouzení Flipu (jiná témata)
def ntfy(topic, title, msg, prio=3, tags="", note=None, actions=None, delay=None, view=True):
    # 7.27: důležitost na začátku nadpisu (!!! / !! / !); tags se neposílají – ntfy z nich dělá obrázek před nadpis (nadpis má vlastní)
    body = {"topic": topic, "title": nadpis_prio(title, prio), "message": msg, "priority": prio}
    # ťuknutí otevře zprávu v aplikaci ntfy; přehled je tlačítko pod notifikací (ntfy dovolí nejvýš 3 tlačítka)
    body["actions"] = (actions or []) + ([{"action": "view", "label": "Přehled", "url": DASHBOARD, "clear": False}] if view else [])
    if delay:
        body["delay"] = delay                      # ntfy doručí později (např. "5m")
    req = urllib.request.Request("https://ntfy.sh/", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    for attempt in range(3):
        try:
            urllib.request.urlopen(req, timeout=30).read()
            print("NTFY:", body["title"], "|", msg)
            if "bar_chart" not in tags and "test" not in title:
                log("auto" if title.startswith("🔌") else "ev", note or title)
            return
        except Exception as e:  # výpadek ntfy nesmí shodit hlídače
            print("NTFY chyba:", e)
            time.sleep(5)
    log("err", f"Notifikace nedoručena: {title}")


# ---- 5.95: tři druhy upozornění (rozhodnuto 28. 10. 2026) ----
# 1 ohrožení chodu / 2 doporučení s úkolem → alarm(): jedno upozornění s tlačítky Řeším / Za 30 min / Za 1 h,
#   opakuje se po 10 min, dokud to trvá a nepotvrdíš; když se to spraví samo, přijde „✓ …“.
# 3 přehled → digest(): jen do souhrnu ve 22:00 (a do Deníku).
ALARM_REPEAT_S = 570


def fmt_h(h):
    """5.151 (Petr): hodiny všude jako hod:min („2:42 h“)."""
    if h is None:
        return "–"
    m = int(round(abs(h) * 60))
    return f"{'−' if h < 0 else ''}{m // 60}:{m % 60:02d} h"


def digest(st, title, msg=""):
    """Kategorie 3 – žádná zvláštní zpráva, jen řádek do večerního souhrnu."""
    d = st.setdefault("digest", [])
    d.append({"t": int(time.time()), "x": str(title)[:90], "m": str(msg).split("\n")[0][:160]})
    del d[:-30]
    log("ev", f"(do souhrnu) {title}")


def alarm_acks(st, topic):
    """Odpovědi z tlačítek (ntfy <téma>-ack): „ok:<klíč>“, „30:<klíč>“, „60:<klíč>“; staré „ok“ / „30“ / „60“ = noc."""
    al = st.get("al") or {}
    if not al:
        return
    since = min(int(x.get("t0", time.time())) for x in al.values()) - 60
    try:
        got = urllib.request.urlopen(f"https://ntfy.sh/{topic}-ack/json?poll=1&since={since}", timeout=15).read().decode()
    except Exception as e:
        print("Potvrzení (ntfy):", e)
        return
    for ln in got.splitlines():
        try:
            m = json.loads(ln)
        except ValueError:
            continue
        if m.get("event") != "message":
            continue
        txt = str(m.get("message") or "").strip()
        cmd, _, key = txt.partition(":")
        key = key or "night"
        e = al.get(key)
        if not e or int(m.get("time") or 0) < e.get("t0", 0) - 5:
            continue
        if cmd.isdigit():
            until = int(m.get("time") or time.time()) + int(cmd) * 60
            if until > (e.get("snz") or 0):
                e["snz"] = until
                log("ev", f"{e.get('title', key)} – odloženo do {datetime.fromtimestamp(until, TZ).strftime('%H:%M')}")
        elif not e.get("ack"):
            e["ack"] = True
            log("ev", f"{e.get('title', key)} – potvrzeno „Řeším“")


QUIET_CFG = None                                    # nastavení pro in_quiet (vyplní main)


def in_quiet(t=None):
    """6.552 (Petr 29. 12.: „posílat mi upozornění, že až se probudím, je pitomost“): spím teď? Stejné spaní jako plán (asleep / sleep_ivs),
    dřív pevných 0:00–5:45. Tehdy chodí jen upozornění kategorie 1 (ohrožení chodu); rady přijdou až po probuzení."""
    return bool(QUIET_CFG) and asleep(QUIET_CFG, datetime.fromtimestamp(t or time.time(), TZ))


def alarm(st, topic, key, active, title="", msg="", prio=5, tags="rotating_light,warning", ok_title=None, ok_msg="", cat=1, lvl=0, opak=None, tise=False):
    """Kategorie 1 a 2: upozornění s tlačítky. 7.00 (Petr 29. 12.: „na něco naléhavého upozorňovat opakovaně; obyčejný pokyn, kdy nehrozí
    průšvih, stačí jednou“): po 10 min se opakuje jen kategorie 1 (opak=False = ani ta), dokud trvá, není potvrzené ani odložené;
    ostatní přijde jednou (a znovu jen po tlačítku „Za 30 min / Za 1 h“).
    5.131: kategorie 2 (doporučení) v nočním klidu nic neposílá – ani poprvé, ani opakování; když to po skončení klidu
    pořád platí, přijde normálně."""
    al = st.setdefault("al", {})
    e = al.get(key)
    ts = int(time.time())
    if active and cat == 2 and in_quiet(ts):
        return
    if not active:
        if e:
            if not e.get("ack") and ok_title is not False:
                # 5.161: srozumitelně – co skončilo a kdy (dřív obecné „Už to trvá jen v historii.“); v nočním klidu jen do souhrnu
                hm_ = lambda x: datetime.fromtimestamp(x, TZ).strftime("%H:%M")
                body = ok_msg or f"Už neplatí – trvalo {hm_(e.get('t0', ts))}–{hm_(ts)}. Nic dělat nemusíš."
                if in_quiet(ts):
                    digest(st, ok_title or f"✓ Vyřešeno: {e.get('title', key)}", body)
                else:
                    ntfy(topic, ok_title or f"✓ Vyřešeno: {e.get('title', key)}", body, 2, "white_check_mark")
            al.pop(key, None)
        return
    act = lambda lb, b: {"action": "http", "label": lb, "url": f"https://ntfy.sh/{topic}-ack", "method": "POST", "body": f"{b}:{key}", "clear": True}
    btn = [act("Řeším", "ok"), act("Za 30 min", "30"), act("Za 1 h", "60")]
    if not e:
        if not tise:                                       # 7.09: poprvé už řekla zpráva „Přijíždíš na chatu“ (opakování beze změny)
            ntfy(topic, title, msg, prio, tags, actions=btn, view=False)
        al[key] = {"t0": ts, "last": ts, "title": title[:80], "msg": msg, "lvl": lvl}
        return
    e["msg"] = msg                                         # 7.02: v aplikaci stejný a čerstvý text jako ve zprávě (problemy)
    if lvl == (e.get("lvl") or 0):
        e["title"] = title[:80]
    # 6.440 (Petr 19. 12.: „River se vybila, chata bez proudu – nic nepřišlo“; upozornění „má jen 10 %“ už běželo a vypnutí
    # jen tiše změnilo text): zhoršení (vyšší stupeň) = nová zpráva hned, i když bylo potvrzené („Řeším“) nebo odložené
    if lvl > (e.get("lvl") or 0):
        ntfy(topic, title, msg, prio, tags, actions=btn, view=False)
        e.update(last=ts, title=title[:80], lvl=lvl, ack=False, snz=0)
        print(f"Upozornění {key}: zhoršení na stupeň {lvl} – posláno znovu: {title[:80]}")
        return
    if e.get("ack") or ts < (e.get("snz") or 0) or ts - e.get("last", 0) < ALARM_REPEAT_S:
        return
    if not (cat == 1 if opak is None else opak) and (e.get("snz") or 0) <= e.get("last", 0):    # obyčejný pokyn: jednou, znovu jen po odložení
        return
    ntfy(topic, title, msg + "\nPřipomínám – trvá od " + datetime.fromtimestamp(e["t0"], TZ).strftime("%H:%M") + ".", prio, tags, actions=btn, view=False)
    e["last"], e["title"] = ts, title[:80]




def _key(passphrase, salt):
    return hashlib.pbkdf2_hmac("sha256", passphrase.encode(), salt, 200_000, 32)


def load_data(passphrase):
    if not os.path.exists(DATA_FILE):
        return {"state": {}, "points": [], "days": {}}
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    e = json.load(open(DATA_FILE))
    salt, iv, ct = (base64.b64decode(e[k]) for k in ("salt", "iv", "ct"))
    try:
        pt = AESGCM(_key(passphrase, salt)).decrypt(iv, ct, None)
        if e.get("z"):
            import zlib
            pt = zlib.decompress(pt, -15)
        return json.loads(pt)
    except Exception:  # heslo DATA_KEY se změnilo -> začít novou historii
        print("Historii nejde odšifrovat (změněné DATA_KEY?) – začínám novou.")
        return {"state": {}, "points": [], "days": {}}


# 6.539 (Petr 28. 12.: „chtěl bych, aby tam základní údaje byly co nejdřív, zbytek se může dočíst“): malý balíček start.enc jen pro super
# stránku – celá data bez historie do grafů; aplikace ho stáhne souběžně s celými daty a ukáže první. Že super stránka vyjde stejně jako
# z celých dat, ověřuje každý běh (hodinky_obrazek.py)
START_FILE = "start.enc"
START_DROP = ("state", "pi_pkts", "pi_ev", "kontrola", "log", "wdq", "wdrs", "wdav", "tp_hist", "fuel_runs", "nh", "gen_pts", "bsim")


def start_data(data):
    d = {k: v for k, v in data.items() if k not in START_DROP}
    d["points"] = (data.get("points") or [])[-40:]
    days = data.get("days") or {}
    d["days"] = {k: days[k] for k in sorted(days)[-10:]}
    d["start"] = 1
    return d


def save_data(passphrase, data):
    data.pop("_inv_msgs", None)
    data["run_t"] = int(time.time())     # 5.268: kdy hlídač naposledy běžel (web pozná „nepřišla data“ od „regulátor mlčí“)
    rej_log(data, datetime.now(TZ))
    flush_log(data)
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt, iv = os.urandom(16), os.urandom(12)
    raw = json.dumps(data, separators=(",", ":")).encode()
    try:   # 6.395: měření velikosti dat (jen názvy klíčů a bajty – žádné hodnoty) pro zrychlení načítání appky
        import gzip
        sz = sorted(((len(json.dumps(v, separators=(",", ":"))), k) for k, v in data.items()), reverse=True)
        print("Velikost dat: celkem %d B, gzip %d B; největší: %s" % (len(raw), len(gzip.compress(raw, 6)),
              ", ".join("%s=%d" % (k, n) for n, k in sz[:15])))
    except Exception as e:
        print("Velikost dat:", e)
    import zlib
    zc = zlib.compressobj(6, zlib.DEFLATED, -15)   # 6.395: stejný „deflate-raw“, jaký umí prohlížeč (DecompressionStream)
    key_ = _key(passphrase, salt)
    ct = AESGCM(key_).encrypt(iv, zc.compress(raw) + zc.flush(), None)
    b = lambda x: base64.b64encode(x).decode()
    json.dump({"v": 2, "z": 1, "salt": b(salt), "iv": b(iv), "ct": b(ct)}, open(DATA_FILE, "w"))
    raw_s = None
    try:                                           # stejná sůl = telefon počítá klíč jen jednou; iv je vždy nové
        raw_s, iv_s = json.dumps(start_data(data), separators=(",", ":")).encode(), os.urandom(12)
        zs = zlib.compressobj(6, zlib.DEFLATED, -15)
        cs = AESGCM(key_).encrypt(iv_s, zs.compress(raw_s) + zs.flush(), None)
        json.dump({"v": 2, "z": 1, "salt": b(salt), "iv": b(iv_s), "ct": b(cs)}, open(START_FILE, "w"))
        print(f"Balíček pro super stránku: {os.path.getsize(START_FILE) // 1024} kB z {os.path.getsize(DATA_FILE) // 1024} kB")
    except Exception as e:
        print("Balíček pro super stránku:", type(e).__name__, e)
        if os.path.exists(START_FILE):
            os.remove(START_FILE)                  # radši žádný než starý
    # 6.333: kopie pro obrázek chaty do hodinek (hodinky_obrazek.py, další krok běhu) – jen v dočasné složce běhu,
    # nikam se nenahrává; ten krok ji hned po načtení smaže
    if os.environ.get("GITHUB_ACTIONS") and os.environ.get("RUNNER_TEMP"):
        try:
            with open(os.path.join(os.environ["RUNNER_TEMP"], "chata_scene.json"), "w", encoding="utf-8") as f:
                json.dump(data, f, separators=(",", ":"))
            if raw_s:
                with open(os.path.join(os.environ["RUNNER_TEMP"], "chata_start.json"), "wb") as f:
                    f.write(raw_s)
        except Exception as e:
            print("Obrázek pro hodinky – data:", e)


# 6.113 (Petr: „řízení generátoru – vidět změny hned“): během nabíjení z generátoru hlídač každých 30 s uloží malý
# šifrovaný „živý balíček“ (generátor, River) do větve live; web ho při otevřené stránce načítá po ~10 s. Jde jen
# přes GitHub (internet chaty to nestojí nic). Celá data se zveřejňují dál na konci běhu.
LIVE_KEYS = ("gen_plan", "gen_cur", "gen_stop", "gen_pts", "gen_q_run", "gen_refills", "rivers", "rivers_t", "rv_last",
             "ef_gens", "river_sup")


def live_push(data, keys=None):
    if not os.environ.get("GITHUB_ACTIONS") or not os.environ.get("GH_TOKEN"):
        return
    try:
        import subprocess, tempfile
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        snap = {k: data[k] for k in (keys or LIVE_KEYS) if k in data}
        snap["live_t"] = int(time.time())
        salt, iv = os.urandom(16), os.urandom(12)
        ct = AESGCM(_key(os.environ["DATA_KEY"].strip(), salt)).encrypt(iv, json.dumps(snap, separators=(",", ":")).encode(), None)
        b = lambda x: base64.b64encode(x).decode()
        d_ = tempfile.mkdtemp()
        json.dump({"v": 1, "salt": b(salt), "iv": b(iv), "ct": b(ct)}, open(os.path.join(d_, "live.enc"), "w"))
        rep = os.environ.get("GITHUB_REPOSITORY", "KptDundee/chata-hlidac")
        g = lambda *a: subprocess.run(["git", "-C", d_, *a], capture_output=True, timeout=25, check=True)
        g("init", "-q", "-b", "live")
        g("add", "live.enc")
        g("-c", "user.name=hlidac-bot", "-c", "user.email=hlidac-bot@users.noreply.github.com", "commit", "-qm", "live")
        g("push", "-qf", f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{rep}.git", "live")
    except Exception as e:
        print("Živý balíček:", type(e).__name__, str(e)[:80].replace(os.environ.get("GH_TOKEN", "~"), "…"))


def live_main():
    """6.126 (Petr: „živě to celé“): živý běh – spouští ho web, když je otevřený (workflow live.yml, 10 min). Každých 30 s
    přečte EcoFlow (River, generátor) a regulátor a pošle živý balíček do větve live. Nic neřídí, nic neukládá ani
    neposílá upozornění. Během nabíjení z generátoru EcoFlow nečte (to dělá smyčka hlídače – dvě přihlášení by se rušila)."""
    key = os.environ["DATA_KEY"].strip()
    data = load_data(key)
    st = data.setdefault("state", {})
    cfg = load_config()
    end = time.time() + int(os.environ.get("LIVE_S") or 600)
    token = None
    while True:
        t0 = time.time()
        now = datetime.now(TZ)
        snap = {}
        try:
            if token is None:
                token = login(os.environ["SG_ACCOUNT"], os.environ["SG_PASSWORD"])
            v = read_values(token)
            snap["last"] = {k: (round(x, 2) if isinstance(x, float) else x) for k, x in v.items()}
        except (Exception, SystemExit) as e:
            token = None
            print("Živě – regulátor:", str(e)[:120])
        if not data.get("gen_cont"):
            try:
                import ecoflow
                ak, sk = os.environ.get("ECOFLOW_ACCESS_KEY", "").strip(), os.environ.get("ECOFLOW_SECRET_KEY", "").strip()
                if ak and sk:
                    host, rivers = ecoflow.read_rivers(ak, sk, st.get("eco_host"))
                    read_ecoflow_app(rivers, data, st, now)
                    for r in rivers:
                        for k, rk in (("soc", "pct"), ("in_w", "rv_w"), ("out_w", "rv_w")):
                            if r.get(k) is not None and ok_val(rk, r[k]) is None:
                                r[k] = None
                    snap["ef_gens"] = [r for r in rivers if r.get("gen")]
                    snap["rivers"] = [r for r in rivers if not r.get("gen")]
                    snap["rivers_t"] = int(now.timestamp())
                    rl = dict(data.get("rv_last") or {})
                    for r in snap["rivers"]:
                        if r.get("online") and r.get("soc") is not None:
                            rl[str(r.get("sn", ""))[-6:]] = {"soc": r["soc"], "t": int(now.timestamp())}
                    snap["rv_last"] = rl
            except Exception as e:
                print("Živě – EcoFlow:", str(e)[:120])
        if snap:
            try:                                          # 6.514: verdikty i v živém balíčku – stejná funkce jako hlídač
                data.update(snap)
                levels(data, now, cfg)
                snap["lv"] = data["lv"]
            except Exception as e:
                print("Živě – verdikty:", e)
            data_ = dict(snap)
            live_push(data_, keys=tuple(snap))
        if time.time() + 30 > end:
            break
        time.sleep(max(5, 30 - (time.time() - t0)))


def clean_soc(data):
    """Nabití % od regulátoru mimo 0–100 (17. 10. 2026 přišlo 1446 %) z uložených bodů a dnů vyhodit."""
    bad = lambda x: x is not None and not 0 <= x <= 100
    for p in data.get("points", []):
        if bad(p.get("bat_soc")):
            p.pop("bat_soc")
    for k, d in data.get("days", {}).items():
        if bad(d.get("soc_max")) or bad(d.get("soc_min")) and d.get("soc_min") != 999:
            vals = [p["bat_soc"] for p in data.get("points", []) if p.get("bat_soc") is not None
                    and datetime.fromtimestamp(p["t"], TZ).strftime("%Y-%m-%d") == k]
            if vals:
                d["soc_min"], d["soc_max"] = min(vals), max(vals)
            else:
                d.pop("soc_min", None)
                d.pop("soc_max", None)


def record(data, v, now, cfg=None):
    """Uloží bod historie a denní souhrn. 5.114: s časem, kdy regulátor měřil (ne kdy běžel hlídač) – stejné
    měření, které už doplnila historie Solar Guardianu (do 90 s), se nezapíše podruhé, jen doplní."""
    run_ts = int(now.timestamp())
    now = datetime.fromtimestamp(run_ts - int((v.get("age_min") or 0) * 60), TZ)    # čas měření
    ts = int(now.timestamp())
    p = {"t": ts}
    for k in ("bat_v", "bat_a", "bat_soc", "pv_w", "bat_t", "status"):
        if v.get(k) is not None:
            p[k] = round(v[k], 2)
    pts = data["points"]
    same = min((q for q in pts[-20:] if q.get("bat_v") is not None and abs(q["t"] - ts) <= 90),
               key=lambda q: abs(q["t"] - ts), default=None)
    if same is not None:
        same.update({k: x for k, x in p.items() if k != "t"})
    else:
        import bisect
        pts.insert(bisect.bisect_right([q["t"] for q in pts], ts), p)
    cutoff = run_ts - KEEP_DETAIL_DAYS * 86400
    data["points"] = [x for x in data["points"] if x["t"] >= cutoff]
    day = data["days"].setdefault(now.strftime("%Y-%m-%d"), {})
    # Výroba: počítadlo regulátoru se nenuluje o půlnoci (ráno ukazuje ještě včerejšek) → viz day_yield:
    # před východem 0, pak hodnota − základ (poslední hodnota před východem; po vynulování 0). dkr = poslední hodnota, dkb = základ
    if v.get("day_kwh") is not None:
        raw = v["day_kwh"]
        rise = sun_times(cfg["sirka"], cfg["delka"], now.date())[0] if cfg else None
        if rise is not None and now < rise:
            day["solar_kwh"] = 0.0
            day.pop("dkb", None)
        else:
            if "dkb" not in day:
                prev = data["days"].get((now.date() - timedelta(days=1)).isoformat()) or {}
                day["dkb"] = day.get("dkr", prev.get("dkr", 0.0))
                day["solar_kwh"] = 0.0
            if raw < day["dkb"] - 0.01:
                day["dkb"] = 0.0
            day["solar_kwh"] = round(max(day.get("solar_kwh", 0), raw - day["dkb"]), 2)
        day["dkr"] = raw
    # min / max dne jen z naměřených bodů (po ~10 min) – stejná data jako graf napětí.
    # Vlastní min/max regulátoru chytá i okamžité propady (rozběh lednice…) a nuluje se až po setmění → jen pro informaci
    if v.get("min_v"):
        day["min_vr"] = round(min(v["min_v"], day.get("min_vr", 99)), 2)
    lows = [x for x in (v.get("bat_v"),) if x]
    if lows and lows[0] < day.get("min_v", 99):
        day["min_t"] = ts
    highs = [x for x in (v.get("bat_v"),) if x]
    if lows:
        day["min_v"] = round(min(lows + ([day["min_v"]] if "min_v" in day else [])), 2)
    if highs:
        day["max_v"] = round(max(highs + ([day["max_v"]] if "max_v" in day else [])), 2)
    # ať upozornění i souhrn pracují s denními hodnotami, ne s vynulovaným počítadlem
    v["day_kwh"], v["min_v"], v["max_v"] = day.get("solar_kwh"), day.get("min_v"), day.get("max_v")
    if v.get("bat_soc") is not None:
        day["soc_min"] = min(day.get("soc_min", 999), v["bat_soc"])
        day["soc_max"] = max(day.get("soc_max", -1), v["bat_soc"])
    # kdy poprvé přešla do Float (0 = dnes ještě ne) – pro učení předpovědi (plná baterie = přiškrcená výroba)
    if v.get("status") is not None and int(v["status"]) == 1 and not day.get("fl"):
        day["fl"] = ts                                   # (ts = čas měření)
    day.setdefault("fl", 0)
    if v.get("bat_a") is not None and (v.get("status") is None or int(v["status"]) != 1):
        day["pa"] = round(max(day.get("pa", 0), v["bat_a"]), 1)
    if v.get("bat_v") and v["bat_v"] > 5:
        day["mp"] = round(min(day.get("mp", 99), v["bat_v"]), 2)
    data["updated"] = ts


def load_config(path=CONFIG_FILE):
    """Načte nastaveni.txt (klíč = hodnota); chybné řádky ignoruje."""
    cfg = dict(DEFAULTS)
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return cfg
    for ln in lines:
        ln = ln.split("#", 1)[0].strip()
        if "=" not in ln:
            continue
        k, val = (x.strip() for x in ln.split("=", 1))
        if k not in DEFAULTS:
            continue
        low = val.lower()
        if isinstance(DEFAULTS[k], bool):
            cfg[k] = low in ("zapnuto", "ano", "on", "true", "1")
        elif isinstance(DEFAULTS[k], str):
            cfg[k] = val
        elif low in ("vypnuto", "ne", "off"):
            cfg[k] = None
        else:
            try:
                cfg[k] = float(val.replace(",", "."))
            except ValueError:
                print("Nastavení: neplatná hodnota", k, "=", val)
    return cfg


def sun_times(lat, lon, day):
    """Východ a západ slunce (NOAA) v místním čase; (None, None) při polárním dni/noci."""
    import math
    rad = math.radians
    n = day.timetuple().tm_yday
    out = []
    for rising in (True, False):
        t = n + ((6 if rising else 18) - lon / 15) / 24
        M = 0.9856 * t - 3.289
        L = (M + 1.916 * math.sin(rad(M)) + 0.020 * math.sin(rad(2 * M)) + 282.634) % 360
        RA = math.degrees(math.atan(0.91764 * math.tan(rad(L)))) % 360
        RA = (RA + (L // 90) * 90 - (RA // 90) * 90) / 15
        sd = 0.39782 * math.sin(rad(L))
        cd = math.cos(math.asin(sd))
        ch = (math.cos(rad(90.833)) - sd * math.sin(rad(lat))) / (cd * math.cos(rad(lat)))
        if abs(ch) > 1:
            return None, None
        H = (360 - math.degrees(math.acos(ch)) if rising else math.degrees(math.acos(ch))) / 15
        UT = (H + RA - 0.06571 * t - 6.622 - lon / 15) % 24
        base = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
        out.append((base + timedelta(hours=UT)).astimezone(TZ))
    return out[0], out[1]


# Klidové napětí AGM 12 V -> stav nabití % (přibližně)
AGM_SOC = [(11.80, 0), (11.95, 10), (12.05, 20), (12.15, 30), (12.25, 40), (12.35, 50),
           (12.45, 60), (12.55, 70), (12.65, 80), (12.75, 90), (12.85, 100)]


# Kalibrace na Petrovu baterii: „plná“ = klidové napětí večer po dni, kdy byla ve Float (stará baterie má nižší než 12,85 V)
VCAL = {"full": 12.85, "empty": 11.80}


def _map_in(v):                                 # skutečné napětí → napětí v obecné tabulce
    f, e = VCAL["full"], VCAL["empty"]
    return 11.80 + (v - e) * (12.85 - 11.80) / max(f - e, 0.2)


def soc_from_v(v):
    v = _map_in(v)
    if v <= AGM_SOC[0][0]:
        return 0.0
    for (v1, s1), (v2, s2) in zip(AGM_SOC, AGM_SOC[1:]):
        if v <= v2:
            return s1 + (s2 - s1) * (v - v1) / (v2 - v1)
    return 100.0


def v_from_soc(soc):
    """Opačný převod: stav nabití % → klidové napětí tvé baterie."""
    soc = max(0.0, min(100.0, soc))
    g = AGM_SOC[-1][0]
    for (v1, s1), (v2, s2) in zip(AGM_SOC, AGM_SOC[1:]):
        if soc <= s2:
            g = v1 + (v2 - v1) * (soc - s1) / (s2 - s1)
            break
    f, e = VCAL["full"], VCAL["empty"]
    return e + (g - 11.80) * (f - e) / (12.85 - 11.80)


def calibrate(data, st=None):
    """Klidové napětí „plné“ baterie (100 % převodu napětí → %).
    5.101: učení z večerního napětí pod nočním odběrem vypnuto (dávalo 12,40 V = 77 % místo ~55 %).
    6.338 (Petr: „když víme bezpečně, že je plná, je to objektivně 100 # – měření musí ukazovat totéž“): učí se z ranních
    kontrol po Float – baterie předtím potvrzeně plná (Float do 30 h a # podle Ah ≥ 97), v noci aspoň 6 h v klidu
    (bez proudu, bez slunce). Body sbírá hash_soc do st["vcal_pts"]; platí medián posledních 10 (aspoň 3), 12,50–12,95 V.
    Prázdná zůstává 11,80 V, tabulka mezi nimi se poměrně posune. Když nová rána nejsou (např. v létě chata stále
    na solaru), platí poslední naučená hodnota – body se nemažou."""
    pts = [p for p in ((st or {}).get("vcal_pts") or []) if isinstance(p, (list, tuple)) and len(p) == 2][-10:]
    VCAL["full"], VCAL["empty"] = 12.85, 11.80
    if len(pts) >= 3:
        vals = sorted(p[1] for p in pts)
        VCAL["full"] = max(12.50, min(12.95, vals[len(vals) // 2]))
    data["vcal"] = {"full": round(VCAL["full"], 2), "empty": VCAL["empty"], "n": len(pts),
                    "t": int(pts[-1][0]) if pts else None, "pts": [[int(t), v] for t, v in pts]}
    print(f"Převod napětí → %: plná {VCAL['full']:.2f} V ({len(pts)} rán po Float" + (", platí výchozí 12,85 V – potřeba aspoň 3" if len(pts) < 3 else "") + ")")


def battery_health(data, now, cfg):
    """Ukazatel zdraví baterie za noci: pokles napětí (mV) na 10 Ah odebraných z baterie.

    Noční napětí: z živých bodů (nebo z importu Solar Guardianu), odběr: ze zásuvky za měničem
    (živé body po 10 min, nebo hodinová historie ze zásuvky). Čím vyšší číslo, tím menší kapacita.
    """
    idle = cfg["menic_vlastni_W"] or 0
    pts = data.get("points", [])
    st = data.setdefault("state", {})
    if not st.get("h_v3"):                     # 5.112: přepočítat jen z ověřené hodinové historie (dřív i z nul)
        for d in data["days"].values():
            d.pop("h", None)
        st["h_v2"] = st["h_v3"] = True
    t_first = pts[0]["t"] if pts else now.timestamp()
    for dk, day in data["days"].items():
        date = datetime.strptime(dk, "%Y-%m-%d").date()
        ts, te = night_window(date, cfg)
        if "h" in day and (not ts or ts.timestamp() < t_first):
            continue                                # 5.115: noci v okně bodů znovu (opravená data), starší zůstávají
        day.pop("h", None)
        if not ts or te > now:
            continue
        a, b = ts.timestamp(), te.timestamp()
        nv = day.get("nv")
        if not nv:
            nv = night_voltages([(p["t"], p["bat_v"]) for p in pts if p.get("bat_v")], date, cfg)
            if nv:
                day["nv"] = nv
        if not nv:
            continue
        # odběr ve W za měničem během noci
        ah, covered, src = 0.0, 0.0, None
        live = [p for p in pts if a <= p["t"] < b and p.get("mw", p.get("ac_w")) is not None]
        if len(live) * 600 >= 0.8 * (b - a):
            for p in live:
                ah += (p.get("mw", p.get("ac_w")) / 0.88 + idle) * (600 / 3600) / 12.3
            covered, src = len(live) * 600, "live"
        else:
            for t0 in range(int(a // 3600) * 3600, int(b), 3600):
                hk = datetime.fromtimestamp(t0, TZ)
                arr_ = inv_hourly(data, cfg, hk.strftime("%Y-%m-%d"))     # 5.112: jen ověřená data
                wh = arr_[hk.hour] if arr_ and hk.hour < len(arr_) else None
                if wh is None:
                    continue
                part = (min(t0 + 3600, b) - max(t0, a)) / 3600
                if part <= 0:
                    continue
                ah += (wh * part / 0.88 + idle * part) / 12.3
                covered += part * 3600
            src = "tapo"
        if covered < 0.8 * (b - a) or ah < 5:
            continue
        if nv["ve"] < 12.10:                   # hluboko vybitá: napětí pod zátěží už neodpovídá stavu nabití
            continue
        drop = (nv["vs"] - nv["ve"]) * 1000
        mv10 = drop / ah * 10
        day["h"] = {"mv10": round(mv10, 1), "ah": round(ah, 1), "vs": nv["vs"], "ve": nv["ve"], "src": src,
                    "cap": round(min(260, 10400 / mv10)) if mv10 > 5 else None}   # ~52 mV/10 Ah = 200 Ah (nezávisle na nastavení)


def charge_metric(ser, date, cfg, load_w):
    """Kapacita z nabíjení: kolik Ah se vešlo od rána (stav z napětí) do přechodu do Float.

    ser = [{"t", "v", "a", "s"}] seřazené (napětí, proud z regulátoru, stav), load_w(t) = W za měničem nebo None.
    Vrací dict nebo None, když den nevyhovuje (málo vybitá, nedošlo do Float, chybí data).
    """
    rise, set_ = sun_times(cfg["sirka"], cfg["delka"], date)
    if not rise:
        return None
    r, z = rise.timestamp(), set_.timestamp()
    idle = cfg["menic_vlastni_W"] or 0
    pre = sorted(p["v"] for p in ser if r - 2400 <= p["t"] <= r and p.get("v") and p["v"] > 5)
    if not pre:
        return None
    lw = load_w(r - 1200)
    lw = lw if lw is not None else (cfg["noc_spotreba_W"] or 0)
    v0 = pre[len(pre) // 2] + (lw / 0.88 + idle) / 12.2 * 0.015     # pokles napětí odběrem (~15 mΩ)
    soc0 = soc_from_v(v0)
    if soc0 > 85:
        return None
    day_pts = [p for p in ser if r <= p["t"] <= z and p.get("s") is not None]
    tf = None
    for p, q in zip(day_pts, day_pts[1:]):
        if p.get("s") == 1 and q.get("s") == 1:
            tf = p["t"]
            break
    if not tf or tf - r < 3600:
        return None
    ah, cov, src = 0.0, 0.0, "live"
    win = [p for p in ser if r - 600 <= p["t"] <= tf and p.get("a") is not None]
    for p, q in zip(win, win[1:]):
        dt = min(q["t"] - p["t"], 1200)
        w = load_w(p["t"])
        if w is None:
            w, src = (cfg["noc_spotreba_W"] or 0), "odhad"
        ah += (p["a"] - (w / 0.88 + idle) / max(p.get("v") or 12.8, 11)) * dt / 3600
        cov += dt
    if cov < 0.8 * (tf - r) or ah < 8:
        return None
    cap = ah / 1.08 / ((100 - soc0) / 100)
    if not 40 <= cap <= 320:
        return None
    return {"ah": round(ah, 1), "soc": round(soc0), "cap": round(cap), "tf": int(tf), "src": src}


def load_lookup(data, cfg):
    """Funkce t → W za měničem: živé body (po 10 min), jinak hodinová historie zásuvky."""
    pts = {p["t"] // 600: p.get("mw", p.get("ac_w")) for p in data.get("points", []) if p.get("mw", p.get("ac_w")) is not None}

    def f(t):
        for k in (t // 600, t // 600 - 1, t // 600 + 1):
            if k in pts:
                return pts[k]
        d = datetime.fromtimestamp(t, TZ)
        arr = inv_hourly(data, cfg, d.strftime("%Y-%m-%d"))          # 5.112: jen ověřená data
        return arr[d.hour] if arr and d.hour < len(arr) and arr[d.hour] is not None else None
    return f


def charge_capacity(data, now, cfg):
    """Doplní day["c"] z živých bodů (posledních 14 dní)."""
    lf = load_lookup(data, cfg)
    ser = [{"t": p["t"], "v": p.get("bat_v"), "a": p.get("bat_a"), "s": p.get("status")} for p in data.get("points", [])]
    today = now.strftime("%Y-%m-%d")
    for dk, day in data["days"].items():
        if dk == today and now.hour < 21:
            continue
        date = datetime.strptime(dk, "%Y-%m-%d").date()
        if (now.date() - date).days > 13:          # 5.115: v okně bodů (14 dní) vždy znovu z aktuálních dat
            continue
        r = charge_metric(ser, date, cfg, lf)
        day["c"] = r or False             # False = spočítáno, den nevyhovuje


def eff_cap(data, cfg):
    """Kapacita pro výpočty (#, předpovědi): 5.101 medián testů z klidu (v2 = 2, aspoň 2), jinak kapacita_odhad_Ah
    (štítek snížený na stáří baterie). Staré testy z ranního napětí (dávaly ~58 Ah) se nepoužívají."""
    # 6.179 (Petr: zjednodušit): jedno pevné číslo z nastavení – testy kapacity jsou jen informace ve Zdraví baterie
    return float(cfg.get("kapacita_odhad_Ah") or cfg.get("kapacita_Ah") or 150)


def health_baseline(data):
    vals = [d["h"]["mv10"] for k, d in sorted(data["days"].items()) if "h" in d]
    if len(vals) < 7:
        return None, vals
    first = sorted(vals[:14])
    return first[len(first) // 2], vals


def night_corr(data):
    """Medián chyby (skutečnost − předpověď) za posledních 10 vyhodnocených nocí; oprava max ±0,4 V."""
    errs = [v["a"] - v["raw"] for k, v in sorted((data.get("nlog") or {}).items())
            if v.get("a") is not None and v.get("raw") is not None and not v.get("riv")][-10:]   # 4.75: bez nocí na River
    if len(errs) < 3:
        return 0.0, len(errs)
    errs.sort()
    return round(max(-0.4, min(0.4, errs[len(errs) // 2])), 2), len(errs)


def night_log(data, now, cfg, set_):
    """Deník nocí: večerní předpověď (1 h po západu) a ranní skutečnost – z toho se předpověď učí."""
    nl = data.setdefault("nlog", {})
    if not data.get("nlog_bf"):                  # jednorázově zpětně: předpovědi za posledních ~12 nocí z uložených bodů
        data["nlog_bf"] = 1
        for i in range(12, 0, -1):
            dd = now.date() - timedelta(days=i)
            r_, s_ = sun_times(cfg["sirka"], cfg["delka"], dd)
            if not s_:
                continue
            fake = s_ + timedelta(hours=1)
            fb = forecast(data, fake, cfg)
            if fb:
                nl.setdefault(dd.isoformat(), {"p": fb["v_until"], "raw": fb.get("v_raw", fb["v_until"]), "corr": fb.get("corr", 0),
                                               "until": fb["until"], "t": int(fake.timestamp()), "v0": fb.get("v_now"),
                                               "w": fb.get("draw_w"), "cap": fb.get("cap"), "bf": 1})
    f = data.get("forecast")
    t = now.timestamp()
    if f and set_ and t >= set_.timestamp() + 3600:
        key = now.strftime("%Y-%m-%d")
        if key not in nl:
            nl[key] = {"p": f["v_until"], "raw": f.get("v_raw", f["v_until"]), "corr": f.get("corr", 0), "until": f["until"],
                       "t": int(t), "v0": f.get("v_now"), "w": f.get("draw_w"), "cap": f.get("cap")}
    pts = data.get("points", [])
    # 4.75: noc, kdy chata (aspoň zčásti) jela z River, není měřítko – solární baterie neměla odběr, předpověď
    # s odběrem počítala. Takové noci se označí a z učení (oprava předpovědi) vynechají.
    t_first = pts[0]["t"] if pts else t
    for k, e in nl.items():
        if t < e["until"] or e["t"] < t_first:     # 5.115: znovu, dokud jsou body noci v historii (opravená data)
            continue
        night = [c for c in (pt_src(p, cfg) for p in pts if e["t"] <= p["t"] <= e["until"]) if c in ("s", "r", "0")]
        if len(night) >= 6:                        # 5.113: jeden výpočet; body „nevíme“ se nepočítají
            e["riv"] = sum(1 for c in night if c == "s") < 0.8 * len(night)
    for k, e in nl.items():
        if e.get("a") is not None or e.get("skip") or t < e["until"] + 900:
            continue
        # skutečnost = ranní minimum (hodinu před koncem noci až 15 min po něm – než začne nabíjet)
        near = [p["bat_v"] for p in pts if e["until"] - 3600 <= p["t"] <= e["until"] + 900 and p.get("bat_v")]
        night = [p["bat_v"] for p in pts if e["t"] <= p["t"] <= e["until"] + 600 and p.get("bat_v")]
        if near:
            e["a"] = round(min(near), 2)
            e["min"] = round(min(night), 2) if night else None
            if not e.get("bf"):
                log("ev", f"Noc z {datetime.strptime(k, '%Y-%m-%d').strftime('%-d. %-m.')}: předpověď {fmt(e['p'], 2)} V, ráno potom skutečně {fmt(e['a'], 2)} V"
                    + (" (chata jela z River – do učení se nepočítá)" if e.get("riv") else ""))
        elif t > e["until"] + 6 * 3600:
            e["a"] = None
            e["skip"] = True
    for k in sorted(nl)[:-40]:
        nl.pop(k)




def klid_fn(cfg, now, zpet=14, dopr=8):
    """6.548 (Petr 28. 12.: „když nejsem doma nebo spím, je spotřeba nižší – hlavní spotřebič je lednice; spím a jsem pryč je z hlediska
    spotřeby totéž“): klid(t) = v čase t spím nebo jsem pryč (sleep_ivs + away_list, stejně jako plán), minulé i příští dny."""
    import bisect
    iv = set()
    for o_ in range(-zpet, dopr + 1, 3):
        iv |= {(a, b) for a, b in sleep_ivs(cfg, now + timedelta(days=o_))}
    try:
        iv |= {(a.timestamp(), b.timestamp()) for a, b, f in away_list(cfg, PLAN, now - timedelta(days=zpet), days=zpet + dopr + 1)}
    except Exception as e_:
        print("Klid – plán nepřítomnosti:", e_)
    ZAC, KON = [], []                                      # sloučené úseky
    for a, b in sorted(iv):
        if KON and a <= KON[-1]:
            KON[-1] = max(KON[-1], b)
        else:
            ZAC.append(a)
            KON.append(b)

    def klid(t):
        i = bisect.bisect_right(ZAC, t) - 1
        return i >= 0 and t < KON[i]
    return klid


def odber_bodu(p, cfg, rids=None):
    """7.24: kolik chata v bodě historie brala (W na 230 V), ať jela z čehokoli; None = nezměřeno. Jediné místo (spotreba_stavu, navic_mereni)."""
    cs_ = pt_src(p, cfg)
    if cs_ == "s":
        return p.get("mw") if p.get("mw") is not None else (p.get("tp") or {}).get(str(cfg.get("zasuvka_menic") or "1"))
    return river_w(p.get("tp") or {}, rids if rids is not None else ips(cfg.get("zasuvky_river"))) if cs_ == "r" else None


def navic_mereni(data, cfg, now):
    """7.24: o kolik W teď chata bere víc než obvykle, když jsem doma vzhůru – bez lednice (ta má vlastní zásuvku a běhá sama).
    Obvykle = medián za 14 dní. → (kdy změřeno, W navíc) nebo None (staré / nezměřené, nebo běží neměřená zásuvka nabíjení ze soláru)."""
    ts, rids, fr = now.timestamp(), ips(cfg.get("zasuvky_river")), str(cfg.get("zasuvka_lednice") or "").strip()
    rip = str(cfg.get("river_auto_ip") or "").strip()
    if rip and any(str(p.get("ip")) == rip and p.get("on") == 1 and not p.get("off") for p in (data.get("inverter") or {}).get("tp") or []):
        return None
    klid, L = klid_fn(cfg, now), []
    for p in data.get("points", []):
        if not ts - 14 * 86400 <= p["t"] <= ts:
            continue
        w_, f_ = odber_bodu(p, cfg, rids), (p.get("tp") or {}).get(fr) if fr else 0
        if w_ is not None and f_ is not None and not klid(p["t"]):
            L.append((p["t"], max(0.0, w_ - f_)))
    if len(L) < 20 or ts - L[-1][0] > 1200:
        return None
    s_ = sorted(w for t, w in L)
    return int(L[-1][0]), L[-1][1] - s_[len(s_) // 2]


def navic_odpoved(topic, od):
    """7.24: tlačítko pod otázkou „Jak dlouho to poběží?“ (ntfy <téma>-ack, „60:navic“ / „180:navic“ / „spani:navic“) → (volba, kdy)"""
    try:
        got = urllib.request.urlopen(f"https://ntfy.sh/{topic}-ack/json?poll=1&since={int(od)}", timeout=15).read().decode()
    except Exception as e:
        print("Něco navíc (odpověď):", e)
        return None
    out = None
    for ln in got.splitlines():
        try:
            m = json.loads(ln)
        except ValueError:
            continue
        c_, _, k_ = str(m.get("message") or "").strip().partition(":")
        if m.get("event") == "message" and k_ == "navic":
            out = (c_, int(m.get("time") or 0))
    return out


def navic_krok(data, st, now, topic, cfg):
    """7.24 (Petr 31. 12.: „jdu si pustit TV a do 24 hod se budu dívat – plán to neví… elegantní, jednoduchá možnost, jak to plánu sdělit;
    když se spotřeba zvýší, ať se app zeptá“; „ano“): JEDINÉ místo „Něco navíc“ → data["navic"] = {od, do, w}; spotřebu z něj přičítá jen
    energy_model.load_w, takže s ní počítá celý plán. Watty se měří samy (do prvního změření platí z minula). Končí v čas, nebo když odběr
    ve 2 měřeních klesne zpět. Otázka přijde jednou, když je odběr ve 2 měřeních o odber_navic_W vyšší; bez odpovědi platí hodinu."""
    ts, N = int(now.timestamp()), dict(st.get("navic") or {})
    lim, vol = float(cfg.get("odber_navic_W") or 40), None
    c_, _, t_ = str(cfg.get("navic") or "").strip().partition(":")
    if t_.isdigit() and int(t_) > (st.get("navic_ct") or 0):
        st["navic_ct"], vol = int(t_), (c_, int(t_), "app")
    if not vol and N.get("ptam") and ts - N["ptam"] < 6 * 3600:
        o_ = navic_odpoved(topic, N["ptam"] - 5)
        if o_:
            vol = (o_[0], o_[1], "odpověď")
            N.pop("ptam")
    if vol:
        spi = min((a for a, b in sleep_ivs(cfg, now) if a > ts), default=ts + 3 * 3600)
        do_ = vol[1] if vol[0] == "0" else spi if vol[0] == "spani" else vol[1] + int(vol[0]) * 60 if vol[0].isdigit() else None
        if do_ is not None:
            if vol[0] == "0" or (N.get("do") or 0) <= ts:        # konec, nebo nové
                N = {"od": vol[1], "tm": N.get("tm"), "w": N.get("w") if (N.get("hi") or 0) else None, "L": []}
            N.update(do=int(do_), ticho=1, src=vol[2])
            N.pop("ptam", None)
            log("ev", "Něco navíc: konec" if vol[0] == "0" else f"Něco navíc do {hmd(do_, now)}")
    m_ = navic_mereni(data, cfg, now)
    if m_ and m_[0] >= (N.get("tm") or 0) + 300:
        N["tm"], x_ = m_[0], m_[1]
        if (N.get("do") or 0) > ts:
            if x_ >= lim / 2:
                N["L"] = ((N.get("L") or []) + [round(x_)])[-3:]
                w_ = round(sum(N["L"]) / len(N["L"]), -1)
                if N.get("w") is None or not N.get("vid") or abs(w_ - N["w"]) > 15:    # drobné kolísání plán nemění
                    N["w"] = w_
                N["vid"], N["lo"] = 1, 0
                st["navic_w"] = N["w"]
            elif N.get("vid"):
                N["lo"] = (N.get("lo") or 0) + 1
                if N["lo"] >= 2:
                    N["do"] = ts
                    log("ev", "Něco navíc: spotřeba klesla zpět – konec")
        N["hi"] = (N.get("hi") or 0) + 1 if x_ >= lim else 0
        if x_ < lim / 2 and (N.get("do") or 0) <= ts:
            N["ticho"] = 0                                 # zase obvyklá spotřeba → příště se smí zeptat
        if N["hi"] >= 2 and not N.get("ticho") and not klid_fn(cfg, now)(ts):
            N = {"od": ts, "do": ts + 3600, "w": round(x_, -1), "L": [round(x_)], "vid": 1, "tm": N["tm"], "hi": N["hi"], "ticho": 1, "ptam": ts, "src": "dotaz"}
            st["navic_w"] = N["w"]
            act = lambda lb, b: {"action": "http", "label": lb, "url": f"https://ntfy.sh/{topic}-ack", "method": "POST", "body": f"{b}:navic", "clear": True}
            ntfy(topic, f"📺 Řekni, do kdy to poběží – chata bere o {N['w']:.0f} W víc",
                 f"Zmáčkni dole, jak dlouho to poběží, ať s tím plán počítá. Když neodpovíš, počítám s tím do {hmd(N['do'], now)}.", 4, "",       # 7.25: priorita 4 (Petr 31. 12.: „dej“)
                 actions=[act("1 h", "60"), act("3 h", "180"), act("Do spaní", "spani")], view=False)
        print(f"Něco navíc: teď {x_:+.0f} W proti obvyklé spotřebě (bez lednice), "
              + (f"plán počítá s {N.get('w') or st.get('navic_w') or 0:.0f} W do {hmd(N['do'], now)}" if (N.get("do") or 0) > ts else "nic neběží"))
    st["navic"] = N
    data["navic"] = {"od": N.get("od"), "do": N.get("do"), "w": N.get("w") if N.get("w") is not None else st.get("navic_w") or 0,
                     "zm": int(bool(N.get("vid"))), "ct": st.get("navic_ct") or 0} if (N.get("do") or 0) > ts else {"ct": st.get("navic_ct") or 0}


def spotreba_stavu(data, cfg, now):
    """6.550 (Petr 29. 12.: „na spotřebu je jedno, z čeho jela chata … vypočítat to ze spotřeby ve Wh“): JEDINÉ místo, kolik chata obvykle
    bere (W na 230 V ze zásuvek, ať jede z čehokoli) – zvlášť v klidu (spím / jsem pryč) a doma vzhůru, ze skutečnosti za 14 dní.
    Na % River se převádí jen kapacitou „kolik Wh River do chaty dodá“ (rv_use_wh). Málo dat (< 6 h) → poslední naměřené, jinak None."""
    ts, rids, klid = now.timestamp(), ips(cfg.get("zasuvky_river")), klid_fn(cfg, now)
    W, pw = {True: [0.0, 0.0], False: [0.0, 0.0]}, None
    for p in data.get("points", []):
        if not ts - 14 * 86400 <= p["t"] <= ts:
            continue
        w_ = odber_bodu(p, cfg, rids)
        if w_ is None:
            continue
        if pw and p["t"] - pw[0] <= 3600:
            e = W[klid((p["t"] + pw[0]) / 2)]
            e[0] += (p["t"] - pw[0]) / 3600
            e[1] += (w_ + pw[1]) / 2 * (p["t"] - pw[0]) / 3600
        pw = (p["t"], w_)
    mem, w = data.get("spotr") or {}, {k: e[1] / e[0] if e[0] >= 6 else None for k, e in W.items()}
    out = {"w_klid": w[True] or mem.get("w_klid"), "w_doma": w[False] or mem.get("w_doma")}
    data["spotr"] = dict(out, h=[round(W[True][0]), round(W[False][0])])
    return dict(out, klid=klid)




def forecast(data, now, cfg):
    """Vydrží solární baterie do rána? 5.101: jeden model se stejnými vstupy jako výhled dne – nabití # (počítané
    ampérhodiny), kapacita eff_cap (× chlad), odběr ze skutečnosti (spotreba_stavu). Bez naučeného převodu napětí
    a bez opravy „±V z minulých nocí“ (učí se jen noční odběr – night_learn)."""
    rise, set_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
    if not rise:
        return None
    if now >= rise and now < set_:          # přes den se nepočítá (výhled dne)
        return None
    t_now = now.timestamp()
    pts = [p for p in data.get("points", []) if p["t"] >= t_now - 1800 and p.get("bat_v") is not None]
    if not pts:
        return None
    v = sum(p["bat_v"] for p in pts) / len(pts)
    hq = data.get("hq") or {}
    soc_now = float(hq["pct"]) if hq.get("pct") is not None else soc_from_v(v + 0.05)
    # 6.547: stejný model i krok jako plán (dřív vlastní výpočet). 5.124: chata z River → baterie dává jen desulfátor
    M = energy_model(dict(data, hq=dict(hq, pct=soc_now)), cfg, now)
    riv, cap, al_ = cabin_on_river(data, cfg, now, data.get("state")), M["cap"], M["alarm_soc"]
    src_ = "r" if riv else "s"
    until, L0 = rano_t(cfg, now), (soc_now - al_) / 100 * M["cap"]
    P = prubeh(lambda x, t, dt: krok_sol(M, x, t, dt, src_), L0, t_now, until)
    hours = (until - t_now) / 3600
    ah = sum((M["load_a"](t) if src_ == "s" else M["idle_a"]) for t in range(int(t_now), int(until), 600)) / 6
    a, soc_until = ah / max(0.1, hours), al_ + P[-1][1] / cap * 100
    f = {"until": int(until), "soc_now": round(soc_now), "soc_until": round(soc_until),
         "v_now": round(v, 2), "v_until": round(v_from_soc(max(soc_until, 0)) - a * 0.015, 2),
         "draw_w": round(a * 12.4), "ah_night": round(ah), "n": len(pts), "cap": round(cap),
         "measured": True, "src": "#" if hq.get("pct") is not None else "V", "nf": (data.get("dfl") or {}).get("f") or 1.0, "corr": 0, "corr_n": 0, "riv": bool(riv)}
    f["v_raw"] = f["v_until"]
    for key, lim in (("t_crit", cfg["baterie_kriticka_V"]), ("t_off", cfg["odpojeni_V"])):
        if lim is not None:
            t_ = kdy_dojde(P, L0, t_now, (ocv_soc(lim + 0.05) - al_) / 100 * cap)       # pod malým odběrem ≈ klid +0,05 V
            if t_ is not None:
                f[key] = int(t_)
    # skutečný noční trend napětí (jen pro kontrolu, z doby po západu)
    night = [p for p in data.get("points", []) if p["t"] >= max(t_now - 3 * 3600, set_.timestamp() if now >= set_ else 0)
             and p.get("bat_v") is not None and (p.get("pv_w") or 0) < 5]
    if len(night) >= 6 and night[-1]["t"] - night[0]["t"] >= 3600:
        xs = [(p["t"] - t_now) / 3600 for p in night]
        ys = [p["bat_v"] for p in night]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx:
            f["slope"] = round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx, 4)
    return f


REL_DAY = {-2: "předevčírem", -1: "včera", 0: "dnes", 1: "zítra", 2: "pozítří"}
REL_GEN = {-2: "předvčerejšího", -1: "včerejšího", 0: "dnešního", 1: "zítřejšího", 2: "pozítřejšího"}


def rel_day(t, now=None):
    """Ráno / noc / večer vždy s dnes / zítra / včera (t = unix s nebo date)."""
    d = t if hasattr(t, "isoformat") and not isinstance(t, (int, float)) else datetime.fromtimestamp(t, TZ).date()
    n = (d - (now or datetime.now(TZ)).date()).days
    return REL_DAY.get(n) or d.strftime("%-d. %-m.")


def rivers_charging(data):
    """6.422 (Petr 16. 12.: „vycházej z reality vždy a všude“): JEDINÉ místo, které říká, které velké River se TEĎ nabíjejí
    (online, ne generátor, vstup > 20 W). Plán, rady a odhady berou „nabíjí se“ jen odsud."""
    return [r for r in data.get("rivers") or [] if r.get("online") and not r.get("gen")
            and ((r.get("ac_in_w") if r.get("ac_in_w") is not None else r.get("in_w")) or 0) > 20]


def cur_source(data, cfg, ts):
    """6.421 (Petr 16. 12.: „vycházej z reality“): JEDINÉ místo, kde se bere, z čeho chata TEĎ opravdu jede – „s“ (měnič ze soláru),
    klíč River, která ji napájí, nebo None (nevíme). Plán, rady i karta Plán berou skutečnost odsud, nikdy z toho, co plán chce."""
    inv_ = data.get("inverter") or {}
    if inv_ and ts - inv_.get("t", 0) < 1800 and inv_src(inv_, cfg) == "s":
        return "s"
    return (data.get("river_sup") or {}).get("sn") or None


def bal_why(W, fr, to, i_sw, cfg, nm):
    """6.451 (Petr 20. 12.: „když se bude přepínat kvůli vyrovnání kapacity pro nabíjení, ať je to zmíněno v radě – jinak by se mi to
    mohlo zdát divné“): přepnutí River → River, když plán později nabíjí z generátoru a River, ze které se přepíná, ještě není u
    rezervy (tedy nejde o vybití, ale o vyrovnání). Text z téhož průběhu plánu (wtl). Jinak None."""
    try:
        if not fr or not to or "s" in (fr, to) or fr == to:
            return None
        G_, T_, RV_ = W.get("g") or [], W.get("t") or [], W.get("rv") or {}
        j = next((k for k in range(i_sw, len(G_)) if G_[k]), None)
        if j is not None and j > i_sw:
            j -= 1                           # stav těsně před nabíjením (v kroku nabíjení už je přičtené)
        a_, b_ = RV_.get(fr) or [], RV_.get(to) or []
        if j is None or i_sw >= len(a_) or j >= len(a_) or j >= len(b_) or a_[i_sw] is None:
            return None
        if a_[i_sw] <= float(cfg.get("river_rezerva_noc_pct") or 15) + 2 or abs(a_[j] - b_[j]) > 15:
            return None                      # River u rezervy (přepíná se kvůli vybití) / při nabíjení nejsou podobně
        return (f"vyrovnání River před nabíjením v {datetime.fromtimestamp(T_[j] + 600, TZ):%H:%M} "
                f"(pak {nm(fr)} ~{a_[j]:.0f} %, {nm(to)} ~{b_[j]:.0f} % – generátor nabíjí obě najednou)")
    except Exception:
        return None


def vmd(t, now=None):
    """6.447 (Petr 19. 12.: „co znamená ‚do zítra 9:50‘? nejpozději? od teď do 9:50?“): přepnutí, které plán chce v určitý čas
    (ne dřív) – „v 16:00“, „zítra v 09:50“. „do …“ jen u termínu, do kdy to musí být (před spaním / odjezdem)."""
    n = now or datetime.now(TZ)
    d = datetime.fromtimestamp(t, TZ)
    return f"v {d:%H:%M}" if d.date() == n.date() else f"{rel_day(t, n)} v {d:%H:%M}"


def hmd(t, now=None):
    """6.410 (Petr: „nejpozději v 17:03“ – bylo to zítra, v 17:58 četl jako dnes): čas v textu rady; jiný den než dnes se vždy
    napíše („zítra 17:03“). Všechny rady s časem, který může být za půlnocí, berou čas odsud."""
    n = now or datetime.now(TZ)
    d = datetime.fromtimestamp(t, TZ)
    h_ = d.strftime("%H:%M")
    return h_ if d.date() == n.date() else f"{rel_day(t, n)} {h_}"


def hmv(t, now=None):
    """6.410: „v 17:03“ dnes, „zítra v 17:03“ jindy (předložka patří k času)."""
    n = now or datetime.now(TZ)
    d = datetime.fromtimestamp(t, TZ)
    return f"v {d:%H:%M}" if d.date() == n.date() else f"{rel_day(t, n)} v {d:%H:%M}"


def do_rana(t, now=None):
    """„do zítřejšího rána“ / „do dnešního rána“."""
    d = datetime.fromtimestamp(t, TZ).date()
    n = (d - (now or datetime.now(TZ)).date()).days
    return f"do {REL_GEN[n]} rána" if n in REL_GEN else f"do rána {d.strftime('%-d. %-m.')}"


def forecast_text(f):
    if not f:
        return None
    hm = lambda t: f"{rel_day(t)} ~" + datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    dr = do_rana(f["until"])
    tail = f" ({dr} ~{f['ah_night']} Ah při ~{f['draw_w']} W)"
    if f.get("t_off"):
        return f"{dr[0].upper() + dr[1:]} nevydrží: pod alarm {hm(f.get('t_crit', f['t_off']))}, měnič se vypne {hm(f['t_off'])}" + tail
    if f.get("t_crit"):
        return f"{dr[0].upper() + dr[1:]} nevydrží: pod alarm {hm(f['t_crit'])}" + tail   # 5.110: dřív „těsně“
    return (f"{dr[0].upper() + dr[1:]} vydrží: teď ~{fmt(f.get('v_now'), 2)} V, "
            f"{rel_day(f['until'])} v {datetime.fromtimestamp(f['until'], TZ).strftime('%H:%M')} ~{fmt(f.get('v_until'), 2)} V") + tail


def fmt(x, d=0):
    return "?" if x is None else f"{x:.{d}f}".replace(".", ",")


def main():
    acc, pw, topic = os.environ["SG_ACCOUNT"], os.environ["SG_PASSWORD"], os.environ["NTFY_TOPIC"]
    key = os.environ["DATA_KEY"].strip()
    data = load_data(key)
    global _DATA
    _DATA = data
    st = data.setdefault("state", {})
    data["nt"] = topic.strip()         # 6.123: téma ntfy pro web (světla živě a jejich ovládání) – jen v zašifrovaných datech
    rl_ = relay_cfg(st)                 # 6.156: prostředník Flip ⇄ web (Cloudflare) – adresa a klíč jen v zašifrovaných datech
    if rl_:
        data["rl"] = rl_
        relay_probe(data)
    else:
        data.pop("rl", None)
    now = datetime.now(TZ)
    cfg = load_config()
    global PLAN, QUIET_CFG
    QUIET_CFG = cfg                                        # 6.552: ticho = spaní z plánu
    PLAN = load_plan()                                     # 5.118: plán nepřítomnosti (web)
    global GEO
    GEO = st.setdefault("geo", {})                         # 6.345: poloha telefonu má přednost před kalendářem (away_list)
    if GEO.get("t"):
        print(f"Poloha telefonu – poslední: {GEO.get('ev')} {datetime.fromtimestamp(GEO['t'], TZ):%d.%m. %H:%M}")
    if not st.get("mig_kuch"):                             # 5.242 (Petr): teploměr Kuchyne je teď venku (OUTDOOR) – stará data pryč
        n_ = 0
        for p_ in data.get("points", []):
            for k_ in [k_ for k_ in (p_.get("th") or {}) if str(k_).strip(" ,;:.").lower().startswith("kuchyn")]:
                p_["th"].pop(k_, None)
                n_ += 1
        for d_ in (st.get("th_watch") or {}, st.get("th_bat") or {}):
            for k_ in [k_ for k_ in d_ if str(k_).lower().startswith("kuchyn")]:
                d_.pop(k_, None)
        st["mig_kuch"] = 1
        print(f"Teploměr Kuchyne: smazáno {n_} starých hodnot")
    # 5.245 (Petr): teploměr venku ještě chodí z Flipu jako „Kuchyne“ (přejmenovat ve Flipu na OUTDOOR) – dokud Kuchyne
    # není mezi hlídanými teploměry, jeho hodnoty se ukládají jako OUTDOOR; jednou: starší než hodina pryč
    if not any(str(x).strip().lower().startswith("kuchyn") for x in str(cfg.get("teplomery") or "").split(",")):
        out_ = str(cfg.get("chladnuti_venku_teplomer") or "OUTDOOR").strip()
        lim_ = now.timestamp() - 3600 if not st.get("mig_kuch2") else 0
        for p_ in data.get("points", []):
            th_ = p_.get("th") or {}
            for k_ in [k_ for k_ in th_ if str(k_).strip(" ,;:.").lower().startswith("kuchyn")]:
                v_ = th_.pop(k_)
                if p_["t"] >= lim_ and out_ and out_ not in th_:
                    th_[out_] = v_
        st["mig_kuch2"] = 1
    try:
        load_calendars(now, st)                            # 5.240: pracovní kalendáře (Google, tajné adresy iCal)
    except Exception as e:
        print(f"Kalendáře: chyba ({type(e).__name__})")
    alarm_acks(st, topic)                                  # 5.95: tlačítka Řeším / Za 30 min / Za 1 h
    rise, set_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
    rt_names_guard(cfg, st)                                # 6.305: jména Wi‑Fi zařízení se nesmí ztratit
    data["cfg"] = cfg
    data["sun"] = [int(rise.timestamp()), int(set_.timestamp())] if rise else None
    data["checked"] = int(now.timestamp())
    try:
        calibrate(data, st)
    except Exception as e:
        print("Kalibrace napětí:", e)
    try:
        data["ver"] = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "VERSION")).read().strip()
        # 6.439 (Petr 19. 12.: „mám na telefonu 6.424 a nejde nahrát novou“ – WEB_VER se od 6.424 neměnil): kontrola, že web nese stejnou verzi
        wv_ = re.search(r'const WEB_VER = "([\d.]+)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web", "index.html")).read())
        if not wv_ or wv_.group(1) != data["ver"]:
            print(f"CHYBA VERZE: web/index.html má WEB_VER {wv_.group(1) if wv_ else '?'}, hlídač {data['ver']} – aplikace se neaktualizuje")
    except OSError:
        data["ver"] = None
    rivers = read_ecoflow(data, st, now, topic, cfg)
    if os.environ.get("WAKE") == "1":
        # Flip 1.4+ posílá data přes GitHub (sám spustí další běh) → nečekat na ntfy, jen ho probudit
        if pi_source(cfg):
            # 6.264 (Petr: „tlačítko Načíst má teď stejnou funkci?“): Raspberry (0.30) pošle po -wake balík dat hned →
            # počkat, až dorazí do prostředníka, a načíst ho znovu (nejvýš ~60 s)
            t_w = time.time()
            wake_flip(topic, 0)
            last_ts = max([P.get("ts", 0) for P in data.get("pi_pkts") or []] or [0])
            while time.time() - t_w < 60:
                time.sleep(8)
                try:
                    relay_probe(data)
                except Exception as e_:
                    print("Načíst – prostředník:", e_)
                    break
                if max([P.get("ts", 0) for P in data.get("pi_pkts") or []] or [0]) > last_ts:
                    print(f"Raspberry poslalo balík za {int(time.time() - t_w)} s")
                    break
            else:
                print("Raspberry balík do 60 s neposlalo – beru poslední")
        else:
            wake_flip(topic, 0 if now.timestamp() - (st.get("flip_gh") or 0) < 3600 else 110)
    try:
        dev_alias_fix(data)                              # 5.198: stejné jméno = stejné zařízení (žárovky po změně adresy)
    except Exception as e:
        print("Sloučení zařízení:", e)
    inv = read_inverter(data, topic, now, cfg)
    read_plug_history(data, topic)
    try:
        read_tp_history(data, topic, cfg)
    except Exception as e:
        print("Historie zásuvek:", e)
    check_gateway(inv, st, now, topic, cfg)
    flip_al = tuple(int(x) for x in re.findall(r"\d+", str((inv or {}).get("av") or "0"))[:3]) >= (1, 9, 22)
    print("Brána na Flipu: verze", (inv or {}).get("av") or "?")   # 6.155: ať je v záznamu běhu vidět, která verze běží
    if inv and now.timestamp() - inv["t"] < 1200 and not flip_al:   # alarm měniče; 6.127: Brána 1.9.22+ ho hlásí sama hned
        al = inv.get("al") if inv.get("al") not in ("0", "NONE", "No alarm") else None
        alarm(st, topic, "inv_al", bool(al), f"⚠️ {rada_menic(str(al or ''))[0]}",
              f"{rada_menic(str(al or ''))[1]} Victron: {al} (stav {inv.get('st', '?')}), baterie {fmt(inv.get('v'), 2)} V.", 4, "warning",
              ok_title="✓ Měnič už alarm nehlásí")
        st["inv_al"] = al
    try:
        token = login(acc, pw)
        v = read_values(token)
    except (Exception, SystemExit) as e:  # výpadek cloudu
        # 6.94 (26. 11. od 5:30 cloud Solar Guardian nejde – hlídač pak skončil a nepočítal nic: plán, River, upozornění):
        # pokračovat s posledními údaji regulátoru jako „regulátor bez dat“ (stáří od posledního měření) – stejná cesta
        # jako když regulátor nevysílá: body se nezapisují, napětí bere web/upozornění z Victronu, plán a River běží dál
        print("Chyba čtení cloudu:", e, "– pokračuju bez regulátoru")
        if not st.get("err_n"):
            log("err", f"Solar Guardian nejde přečíst: {str(e)[:100]}")
        note_run(data, now, sg=False, inv=inv)
        st["err_n"] = st.get("err_n", 0) + 1
        token = None
        v = dict(data.get("last") or {})
        lt_ = data.get("updated")
        v["age_min"] = (now.timestamp() - lt_) / 60 if lt_ else None
    else:
        st["err_n"] = 0
        st["sg_ok"] = True
    data["last"] = {k: (round(x, 2) if isinstance(x, float) else x) for k, x in v.items()}
    if token and v.get("age_min") is not None and v["age_min"] <= cfg["regulator_offline_min"]:
        try:
            backfill_points(token, data, now, 6 if st.get("bf14") else KEEP_DETAIL_DAYS * 24)   # poprvé celých 14 dní
            st["bf14"] = True
        except Exception as e:
            print("Doplnění bodů:", e)
        record(data, v, now, cfg)
        clean_soc(data)
    # 5.114: data z Flipu (zásuvky, odběr, Victron…) k bodu ze stejné chvíle a denní energie zásuvek – nezávisle na
    # tom, jestli regulátor zrovna posílá (dřív se při jeho výpadku nic nezapsalo a přírůstek spadl do dalšího dne)
    if inv and now.timestamp() - inv["t"] < 1200:
        try:
            attach_flip(data, st, inv, now, cfg, topic)
        except Exception as e:
            print("Zápis dat z Flipu:", e)
            log("err", f"Zápis dat z Flipu: {type(e).__name__} {str(e)[:90]}")
    if rivers:
        attach_rivers(data, rivers, now)
    try:
        backfill_flip(data, now, cfg)
    except Exception as e:
        print("Doplnění z Flipu:", e)
    try:                                       # 5.198: jednorázově zprávy Flipu z výpadku Wi‑Fi (flip_import.json)
        if os.path.exists("flip_import.json"):
            raw_ = open("flip_import.json", encoding="utf-8").read()
            key_ = str(len(raw_)) + ":" + raw_[:40]
            if st.get("flip_imp") != key_:
                im_ = [{"event": "message", "message": m_} for m_ in json.loads(raw_)]
                data["_inv_msgs"] = im_ + [{"event": "message", "message": "{}"}]   # poslední se v backfill přeskakuje
                backfill_flip(data, now, cfg)
                st["flip_imp"] = key_
                log("ev", f"Doplněno {len(im_)} zpráv Flipu z výpadku Wi‑Fi (teploty, zásuvky)")
    except Exception as e:
        print("Import zpráv Flipu:", e)
    data.pop("_inv_msgs", None)
    try:
        if token:                                      # 6.94: bez cloudu nic
            import_history(token, data, st, now, cfg)
    except Exception as e:
        print("Import historie selhal:", e)
        log("err", f"Import historie Solar Guardian: {str(e)[:100]}")
    try:
        wiring_check(data, st, now, topic, cfg)
    except Exception as e:
        print("Kabely:", e)
    try:
        migrate_plug_ids(data, st, cfg)
    except Exception as e:
        print("Přejmenování zásuvek:", e)
    try:
        night_modes(data, now, cfg)
    except Exception as e:
        print("Druh nocí:", e)
    try:
        if token:
            import_soc_history(token, data, st, now)
    except Exception as e:
        print("Import historie nabití selhal:", e)
    try:
        if token:
            night_history(token, data, st, now, cfg)
    except Exception as e:
        print("Rozbor nocí selhal:", e)
    try:
        charge_capacity(data, now, cfg)
    except Exception as e:
        print("Kapacita z nabíjení:", e)
        log("err", f"Kapacita z nabíjení: {str(e)[:100]}")
    try:
        battery_health(data, now, cfg)
        base, vals = health_baseline(data)
        data["health_base"] = base
        if base and len(vals) >= 30:
            recent = sorted(vals[-14:])
            med = recent[len(recent) // 2]
            month = now.strftime("%Y-%m")
            if med > base * 1.2 and st.get("health_warned") != month:
                digest(st, "🔋 Solární baterie možná ztrácí kapacitu",
                       f"V noci teď napětí klesá o {fmt(med, 0)} mV na 10 Ah, na začátku sledování {fmt(base, 0)} mV (+{fmt((med / base - 1) * 100, 0)} %).")
                st["health_warned"] = month
    except Exception as e:
        print("Zdraví baterie:", e)
        log("err", f"Výpočet zdraví baterie: {str(e)[:100]}")
    data["forecast"] = forecast(data, now, cfg)
    st["_forecast"] = data["forecast"]
    try:
        night_log(data, now, cfg, set_)
    except Exception as e:
        print("Deník nocí:", e)
    st["_rivers"] = [{"name": r["name"], "soc": r.get("soc")} for r in (rivers or [])]
    note_run(data, now, sg=True, inv=inv)
    mode = "leto"
    try:
        mode = detect_mode(data, st, cfg, now, inv)
        track_soc(data, st, v, now, cfg, inv, mode)
        fuse_check(v, st, now, topic, cfg)
        overload_check(v, st, now, topic, cfg, data, rise, set_)
    except Exception as e:
        print("Režim / SOC:", e)
        log("err", f"Odhad nabití: {type(e).__name__} {str(e)[:90]}")
    try:
        data.pop("todo_x", None)                           # 6.390: rady se sbírají od začátku běhu (topení, hrnec, plán…)
        for name, fn in (("Něco navíc", lambda: navic_krok(data, st, now, topic, cfg)),          # 7.24: před vším, co počítá se spotřebou
                         ("Počasí a výhled", lambda: weather_and_outlook(data, st, cfg, now, topic, mode)),
                         ("Jaká baterie", lambda: battery_sim(data, st, now, cfg)),
                         ("Ostatní odběr", lambda: other_load_check(data, st, cfg, now, topic)),
                         ("Kontrola upozornění", lambda: check(v, st, now, topic, cfg, rise, set_, data)),
                         ("Automatika River", lambda: river_auto(v, st, now, topic, cfg, rise, set_, data, inv)),
                         ("Kapacita River", lambda: river_capacity_safe(data, st, now, cfg)),                 # 6.548: před výdrží – všechno v běhu počítá se stejnou
                         ("River napájí chatu", lambda: river_supply(data, st, now, topic, cfg, rise, set_)),
                         ("Výdrž River", lambda: river_runtimes(data, now, cfg)),
                         ("Nabití #", lambda: hash_soc(data, st, now, cfg)),
                         ("Test kapacity", lambda: capacity_check(data, st, now, cfg)),
                         ("Lednice", lambda: fridge_check(data, st, now, topic, cfg)),
                         ("Lednice po dnech", lambda: fridge_days(data, now, cfg)),
                         ("Spotřeba proti obvyklé", lambda: cons_compare(data, st, now, topic, cfg)),
                         ("River po dnech", lambda: river_days(data, now, cfg)),
                         # 6.354: poloha před plány (dřív až za nimi – plán bral polohu z minulého běhu: odjezd 5:57 viděl až v 6:13)
                         ("Poloha telefonu", lambda: geo_poll(data, st, now, topic, cfg)),
                         ("Přítomnost", lambda: presence_now(data, st, now, cfg)),           # 6.480: jediné místo
                         ("Mráz", lambda: frost_check(data, st, now, topic, cfg)),
                         ("Teploměry", lambda: thermo_check(data, st, now, topic, cfg)),
                         ("Data internetu", lambda: net_usage(data, st, now, cfg)),
                         ("Verze Raspberry", lambda: pi_nova_verze(data)),
                         ("Data za období", lambda: data_quota(data, st, now, cfg, topic)),
                         ("Teplota baterie", lambda: print("Teplota baterie: regulátor (bat_t) " + ", ".join(
                             f"{datetime.fromtimestamp(p_['t'], TZ).strftime('%d.%m. %H:%M')} {p_['bat_t']}" for p_ in [q_ for q_ in data.get("points", []) if q_.get("bat_t") is not None][-200::25])
                             + " | teploměr " + str(cfg.get("teplomer_baterie") or "?") + ": " + ", ".join(
                             f"{datetime.fromtimestamp(p_['t'], TZ).strftime('%d.%m. %H:%M')} {(p_.get('th') or {}).get(str(cfg.get('teplomer_baterie') or ''))}" for p_ in [q_ for q_ in data.get("points", []) if (q_.get("th") or {}).get(str(cfg.get("teplomer_baterie") or ""))][-200::25]))),   # diagnostika: měří regulátor teplotu baterie?
                         ("Chladnutí pokoje", lambda: (chladnuti.update(data, st, now, cfg), print("Chladnutí: pokoj {T_now} °C, venku {out_now} °C, za hodinu {trend} °C, k {k}".format(**{q: (data.get("cool") or {}).get(q) for q in ("T_now", "out_now", "trend", "k")})))),   # 6.146: kouř z komína – ověřit z běhu
                         ("Kdy zatopit", lambda: heat_plan(data, st, now, topic, cfg)),
                         ("Suchý vzduch", lambda: dry_check(data, st, now, topic, cfg)),
                         ("Plné nabití", lambda: full_charge_check(data, st, now, topic, cfg)),
                         ("Plán dobití do plna", lambda: full_charge_plan(data, st, now, topic, cfg)),
                         ("Flip – výdrž", lambda: flip_check(data, st, now, topic, cfg)),
                         ("Flip – nabíjení", lambda: flip_charge_cmd(data, st, now, topic, cfg)),
                         ("Učení výhledu", lambda: night_learn(data, st, now, cfg)),
                         ("Plán podle okna generátoru", lambda: window_plan(data, st, now, topic, cfg)),
                         ("Výhled dne", lambda: day_outlook(data, st, now, topic, cfg, rise, set_)),
                         ("Plán nepřítomnosti", lambda: away_days(data, now, cfg)),
                         ("Plán na 7 dní", lambda: away7(data, st, now, topic, cfg)),
                         ("Měnič při River", lambda: inv_on_river(data, st, now, topic, cfg)),
                         ("Wi‑Fi při nabíjení", lambda: wifi_room(data, st, now, topic, cfg)),
                         ("Přebytek při odjezdu", lambda: away_surplus(data, st, now, topic, cfg)),
                         ("Připomínka plánu", lambda: plan_reminder(data, st, now, topic, cfg)),
                         ("Plán na zítřek", lambda: plan_today(data, st, now, topic, cfg)),
                         ("Běh generátoru", lambda: gen_sessions(data, st, now, topic, cfg)),
                         ("Nabíjení z generátoru", lambda: gen_charge_ctl(data, st, now, topic, cfg)),
                         ("Palivo a cena", lambda: fuel_stats(data, st, now, cfg)),
                         ("Lahev PB u generátoru", lambda: lpg_bottle(data, st, now, topic, cfg)),
                         ("Zásoba paliva", lambda: fuel_reserve(data, st, now, cfg)),
                         ("Plyn a voda v chatě", lambda: util_entries(data)),
                         ("Jednorázové výdaje", lambda: vydaje_entries(data)),
                         ("Večerní kontrola", lambda: kontrola_entries(data)),
                         ("Voda – připomínky", lambda: water_remind(data, st, now, topic)),
                         ("Světlo na příchod", lambda: welcome_light(data, st, now, topic, cfg)),
                         ("Zdání přítomnosti", lambda: presence_sim(data, st, now, topic, cfg)),
                         ("Raspberry – rozvrh světel", lambda: pi_sched(data, st, now, topic, cfg)),
                         ("Nabíjení ze soláru", lambda: rsol_rules(data, st, now, topic, cfg)),
                         ("Venku po dnech", lambda: tout_days(data, st, now, cfg)),
                         ("Zásuvky vidět", lambda: plug_watch(data, st, now, topic, cfg)),
                         ("Večerní souhrn", lambda: daily_summary(data, v, st, now, topic, cfg, rise, set_)),
                         ("Plán – karta a řetěz kroků", lambda: plan_card(data, st, now, cfg, topic)),
                         ("Co teď udělat", lambda: build_todo(data, st, now, cfg, topic)),
                         ("Solární baterie plná", lambda: float_zprava(data, st, now, topic, cfg)),       # 7.26
                         ("Výhled soláru pro aplikaci", lambda: (data.__setitem__("sol_out", sol_outlook(data, now.timestamp(), cfg)),   # 6.477
                                                                 bat_advice(data))),                                                   # 6.481
                         ("Z čeho chata jede", lambda: data.__setitem__("cabin", cabin_state(data, st, cfg, now))),
                         ("Dlaždice pro aplikaci", lambda: view_tiles(data, now, cfg)),                                      # 6.501
                         ("Verdikty pro aplikaci", lambda: levels(data, now, cfg)),                                          # 6.514
                         ("Problémy – jeden seznam", lambda: problemy(data, st, now, cfg)),                                  # 7.02
                         ("Hodinky", lambda: watch_publish(data, v, st, now, topic, cfg))):
            try:
                fn()
            except Exception as e:          # chyba jedné části nesmí shodit ostatní
                print(name, "selhalo:", e)
                log("err", f"{name}: {type(e).__name__} {str(e)[:100]}")
    finally:
        save_data(key, data)
        if data.get("gen_cont"):                    # 4.87: nabíjení z generátoru běží → další běh hned (smyčka po 30 s)
            try:
                tok = os.environ.get("GH_TOKEN", "")
                rep = os.environ.get("GITHUB_REPOSITORY", "KptDundee/chata-hlidac")
                # 4.98: když už čeká jiný běh (typicky s daty z Flipu), nespouštět – čekající běh by nahradil a data
                # z Flipu by se ztratila (proto „Flip se neozval 1 h“); ten čekající běh smyčku stejně převezme
                waiting = 0
                if tok:
                    for stt in ("pending", "queued", "waiting"):
                        try:
                            jr = json.loads(urllib.request.urlopen(urllib.request.Request(
                                f"https://api.github.com/repos/{rep}/actions/workflows/hlidac.yml/runs?status={stt}&per_page=5",
                                headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}), timeout=15).read())
                            waiting += int(jr.get("total_count") or 0)
                        except Exception as e:
                            print("Čekající běhy – nejde zjistit:", e)
                if tok and not waiting:
                    urllib.request.urlopen(urllib.request.Request(
                        f"https://api.github.com/repos/{rep}/actions/workflows/hlidac.yml/dispatches",
                        data=json.dumps({"ref": "main"}).encode(), method="POST",
                        headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}), timeout=20).read()
            except Exception as e:
                print("Další běh (generátor) nejde spustit:", e)


def send_cmd(topic, ip, on, reason):
    """Povel pro Flip (brána na chatě): zapnout / vypnout zásuvku Tapo."""
    body = json.dumps({"ip": str(ip), "on": bool(on), "id": int(time.time()), "why": reason})
    req = urllib.request.Request(f"https://ntfy.sh/{topic}-cmd", data=body.encode(),
                                 headers={"Title": "cmd", "Priority": "1"}, method="POST")
    try:
        urllib.request.urlopen(req, timeout=20).read()
        return True
    except Exception as e:
        log("err", f"Povel pro zásuvku .{ip} neodešel: {str(e)[:80]}")
        return False


def away_bounds(now):
    """Úsek „pryč“, ve kterém teď jsem: (odchod, příchod) – podle plánu / kalendáře (cesta tam i zpět je v úseku), jinak (None, None)."""
    # 6.480: i s polohou z telefonu (jediné pravidlo – away_list)
    for a, b, f in away_list(None, PLAN, now, days=2):
        if a <= now < b:
            return a, b
    return None, None


def lights_by(data, names):
    inv = data.get("inverter") or {}
    names = [x.strip().lower() for x in names if x.strip()]
    return [p for p in inv.get("tp", []) if p.get("lt") and p.get("ip") and not p.get("off")
            and any(n in str(p.get("n") or "").lower() for n in names)]


def lt_seen(data, inv):
    """6.103: stav světel Tapo z každé zprávy Flipu (čas měření, ip, svítí) – na ověření zdání přítomnosti (Flip po probuzení
    posílá data přes GitHub, ne přes ntfy, takže potvrzení se dá zjistit až v dalším běhu)."""
    t = int(inv.get("t") or 0)
    if not t:
        return
    L = data.setdefault("lt_seen", [])
    for p in inv.get("tp", []):
        if p.get("lt") and p.get("ip") and p.get("on") is not None and not p.get("off"):
            L.append([t, str(p["ip"]), 1 if p.get("on") == 1 else 0])
    data["lt_seen"] = sorted({(a, b): [a, b, c] for a, b, c in L if a > time.time() - 2 * 86400}.values())[-600:]


def psim_verify(data):
    """6.103: rozsvícení bez potvrzení (?) → podle stavu světla ve zprávách Flipu z doby svícení: svítí → ✓, nesvítí → ✗."""
    S = data.get("lt_seen") or []
    for g in data.get("psim_log") or []:
        if len(g) < 5 or g[2] is not None or time.time() - g[0] > 6 * 3600:
            continue
        w_ = [c for a, b, c in S if b == g[4] and g[0] - 5 <= a <= g[0] + g[3] + 20]
        if w_:
            g[2] = bool(max(w_))


def relay_probe(data):
    """6.185 (Petr: „proč zase nesvítí automatická světla“ – povely nepotvrzené): je Flip připojený k prostředníkovi a kdy od
    něj naposledy přišel stav? Výpis do běhu + data["rl_st"] = {flip, last}."""
    try:
        import websocket
        rl = data.get("rl") or {}
        ws = websocket.create_connection(re.sub(r"^http", "ws", rl["u"]) + "/ws?role=web&k=" + urllib.parse.quote(rl["k"]), timeout=10)
    except Exception as e:
        print("Prostředník – kontrola spojení:", e)
        return
    flip, last, pi_ = None, None, None
    try:
        end = time.time() + 4
        while time.time() < end and flip is None:
            ws.settimeout(max(0.5, end - time.time()))
            try:
                m = json.loads(ws.recv())
            except Exception:
                break
            if isinstance(m, dict) and m.get("pihb"):          # 6.206: hlášení Raspberry přes prostředníka
                pi_hb_apply(data, m["pihb"], m.get("t"))
            elif isinstance(m, dict) and isinstance(m.get("pig"), dict):
                data["pig"] = m["pig"]                         # 6.224: Raspberry řídí výkon River
            elif isinstance(m, dict) and isinstance(m.get("pkts"), list):
                data["pi_pkts"] = [x for x in m["pkts"] if isinstance(x, dict)][-20:]   # 6.235: balíky dat z Raspberry
                for x_ in data["pi_pkts"]:                      # 6.287 (Pi 0.35): černá skříňka z minulého běhu Raspberry
                    if x_.get("prev") and (data.get("pi_prev") or {}).get("ts") != x_.get("ts"):
                        data["pi_prev"] = {"ts": x_.get("ts"), "x": str(x_["prev"])[-6000:], "new": 1}
                    x_.pop("prev", None)
                    if isinstance(x_.get("rcfg"), dict) and (data.get("rt_cfg") or {}).get("t") != x_["rcfg"].get("t"):
                        data["rt_cfg"] = dict(x_["rcfg"], new=1)      # 6.360 (Pi 0.48): nastavení routeru pro přechod na nový
                    x_.pop("rcfg", None)
                pi_pkt_cmp(data)
            elif isinstance(m, dict) and isinstance(m.get("pib"), dict):
                data["pi_ble"] = m["pib"]                      # 6.227: Raspberry – Bluetooth (krok 4)
                pi_ble_cmp(data)
            elif isinstance(m, dict) and isinstance(m.get("pie"), list):
                n_ = pie_apply(data, m["pie"])
                if n_:
                    print(f"Raspberry – světla: {n_} nových záznamů (prostředník)")
            elif isinstance(m, dict) and m.get("relay"):
                flip = bool(m.get("flip"))
                pi_ = m.get("pi")
            elif isinstance(m, dict) and m.get("t"):
                last = int(m["t"])
    finally:
        try:
            ws.close()
        except Exception:
            pass
    data["rl_st"] = {"flip": flip, "pi": pi_, "last": last, "t": int(time.time())}
    print(f"Prostředník: Raspberry {'PŘIPOJENO' if pi_ else 'ne' if pi_ is False else '?'}, "
          f"brána {'PŘIPOJENA' if flip else 'NENÍ připojená' if flip is False else '?'}, poslední stav světel "
          + (datetime.fromtimestamp(last, TZ).strftime('%d. %m. %H:%M') if last else "?"))


def relay_light(data, name, on, timeout=25):
    """6.165: světlo přes prostředníka (Cloudflare) – povel jde hned do Brány a Brána hned pošle skutečný stav světla.
    Vrací True (stav potvrzen), False (Flip ohlásil jiný stav / nepotvrdil), None (prostředník není → použít ntfy)."""
    rl = data.get("rl") or {}
    if not rl.get("u"):
        return None
    try:
        import websocket                      # balíček websocket-client
    except ImportError:
        return None
    key = lambda x: str(x or "").replace(" (TP)", "").strip().lower()
    try:
        ws = websocket.create_connection(re.sub(r"^http", "ws", rl["u"]) + "/ws?role=web&k=" + urllib.parse.quote(rl["k"]), timeout=15)
    except Exception as e:
        print("Prostředník – spojení:", e)
        return None
    t0 = int(time.time())
    try:
        ws.send(json.dumps({"n": name, "on": bool(on), "t": t0}))
        end = time.time() + timeout
        while time.time() < end:
            ws.settimeout(max(1, end - time.time()))
            try:
                m = json.loads(ws.recv())
            except Exception:
                break
            if not isinstance(m, dict) or not m.get("lt") or int(m.get("t") or 0) < t0 - 2:
                continue
            for x in m["lt"]:
                if key(x.get("n")) == key(name) and bool(x.get("on")) == bool(on):
                    return True                # (starší uložený stav s jiným stavem se přeskočí – čeká se na potvrzení)
        return False
    finally:
        try:
            ws.close()
        except Exception:
            pass


def light_cmd(data, topic, raw, ip, on, why):
    """6.166 (Petr: terasa na příjezd se nerozsvítila): světlo přes prostředníka s potvrzením; když prostředník nepotvrdí,
    i postaru přes ntfy (+ probuzení Flipu). Vrací True = Flip potvrdil, jinak None (nevíme)."""
    ok = relay_light(data, raw, on) if raw else None
    if ok:
        return True
    send_cmd(topic, raw or ip, on, why)                    # 7.05: světlo podle jména, ne podle zapamatované adresy
    wake_flip(topic, 0)
    return None


def psim_log(data, nm, ok, dur, t0=None, ip=None):
    L = data.setdefault("psim_log", [])
    L.append([int(t0 or time.time()), nm, ok, int(dur), ip])
    data["psim_log"] = L[-60:]


def welcome_light(data, st, now, topic, cfg):
    """6.101 (Petr: „10 min před příchodem (večer) se rozsvítí terasa a zůstane svítit, já ji ručně vypnu; když to neudělám
    do 20 min, sama se vypne – abych viděl na cestu“): příchod = konec úseku pryč (obsahuje cestu). Za tmy první běh
    hlídače od ~15 min před příchodem rozsvítí světlo (svetla_vitani_svetlo); 20 min po příchodu ho zhasne (jednou –
    když ho Petr zhasl sám, nic se nestane)."""
    if str(cfg.get("svetla_vitani") or "").strip().lower() not in ("zapnuto", "ano", "1", "on"):
        return
    vs = st.setdefault("vitani", {})
    # 6.205 (Petr: „světla se mají rozsvítit podle příjezdu, ne podle času“): rozsvícení jen podle polohy telefonu
    # (příjezd = vjezd do okruhu v Chata poloha, viz geo_poll / Raspberry); tady už jen zhasnutí po příjezdu
    if vs.get("off_at") and time.time() >= vs["off_at"] and not pi_active(data):
        light_cmd(data, topic, vs.get("raw"), vs["ip"], False, "vítání – zhasnout")
        print(f"Vítání: {vs.get('nm')} zhasnuto (po příjezdu {int(cfg.get('svetla_vitani_po_min') or 20)} min)")
    vs.pop("off_at", None) if vs.get("off_at") and time.time() >= vs["off_at"] else None
    return
    ts = now.timestamp()
    if vs.get("off_at") and ts >= vs["off_at"]:
        light_cmd(data, topic, vs.get("raw"), vs["ip"], False, "vítání – zhasnout")
        print(f"Vítání: {vs.get('nm')} zhasnuto (po příchodu {int(cfg.get('svetla_vitani_po_min') or 20)} min)")
        vs.pop("off_at", None)
        return
    a_, b_ = away_bounds(now)
    if b_ is None or vs.get("b") == int(b_.timestamp()):
        return
    g_ = st.get("geo") or {}
    if g_.get("ev") == "prijezd" and a_ is not None and g_.get("t", 0) > a_.timestamp():
        return                                  # 6.102: už jsi podle polohy přijel – světlo dal příjezd
    pred = float(cfg.get("svetla_vitani_pred_min") or 10)
    if ts < b_.timestamp() - (pred + 5) * 60:
        return
    r_, z_ = sun_times(cfg["sirka"], cfg["delka"], b_.date())
    if not (z_ and b_ >= z_ or r_ and b_ < r_):                 # příchod za světla – netřeba
        vs["b"] = int(b_.timestamp())
        return
    L = lights_by(data, str(cfg.get("svetla_vitani_svetlo") or "terasa").split(","))
    if not L:
        print(f"Vítání: světlo pro příchod v datech {gw_name(cfg, True)} není")
        return
    p = L[0]
    ip, nm = str(p["ip"]), str(p.get("n") or p["ip"]).replace(" (TP)", "")
    ok_ = light_cmd(data, topic, str(p.get("n") or ""), ip, True, "vítání – příchod")
    po = float(cfg.get("svetla_vitani_po_min") or 20)
    vs.update(b=int(b_.timestamp()), ip=ip, nm=nm, raw=str(p.get("n") or ""), off_at=int(b_.timestamp() + po * 60))
    psim_log(data, nm, ok_, b_.timestamp() + po * 60 - ts, None, ip)
    print(f"Vítání: {nm} rozsvíceno, příchod {b_.strftime('%H:%M')}, zhasne {datetime.fromtimestamp(vs['off_at'], TZ).strftime('%H:%M')}")


_PI_SEEN = False


def pi_active(data, now_ts=None):
    """6.204: Raspberry na chatě obstarává světla podle rozvrhu (verze ≥ 0.2, vidí zásuvky Tapo, hlásilo se do 40 min)."""
    P = data.get("pi") or {}
    try:
        v_ok = tuple(int(x) for x in str(P.get("ver") or "0").split(".")[:2]) >= (0, 2)
    except ValueError:
        v_ok = False
    return bool(v_ok and (P.get("ntapo") or 0) > 0 and not (set(str(P.get("miss") or "")) & set("cwt"))
                and (now_ts or time.time()) - (P.get("t") or 0) < 40 * 60)


def pi_nova_verze(data):
    """7.17 (Petr 30. 12.: „je tam číslo verze, ale nevím, jestli je aktuální“): nejnovější verze programu Raspberry (pi/VERSION) → data["pi"]["nver"];
    aplikace jen ukáže, jestli Raspberry běží na ní."""
    try:
        v = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pi", "VERSION"), encoding="utf-8").read().strip()
    except OSError:
        return
    if v and data.get("pi"):
        data["pi"]["nver"] = v


def pi_hb_apply(data, msg, t_):
    """Hlášení Raspberry („zije|…“) z ntfy nebo z prostředníka (6.206) → data["pi"], když je novější."""
    f = str(msg or "").split("|")
    P = dict(data.get("pi") or {})
    if f[0] != "zije" or len(f) < 11 or int(t_ or 0) < int(P.get("t") or 0):
        return False
    num = lambda x: float(x) if x.replace(".", "", 1).lstrip("-").isdigit() else None
    t_ = int(t_)
    P.update(t=t_, ver=f[1], up=num(f[2]), rx=num(f[3]), tx=num(f[4]), prx=num(f[5]), ptx=num(f[6]), pk=f[7],
             temp=num(f[8]), ok=num(f[9]), fail=num(f[10]),
             ntapo=num(f[11]) if len(f) > 11 else None, rl=num(f[12]) if len(f) > 12 else None,
             sched=num(f[13]) if len(f) > 13 else None, miss=f[14] if len(f) > 14 else "")
    days = dict(P.get("days") or {})
    days[datetime.fromtimestamp(t_, TZ).strftime("%Y-%m-%d")] = round(((P["rx"] or 0) + (P["tx"] or 0)) / 1e6, 2)
    P["days"] = {k: days[k] for k in sorted(days)[-40:]}
    data["pi"] = P
    if P.get("temp") is not None:                       # 6.234 (Petr: „hlídáme teplotu Raspberry? dal jsem ho do krabičky“)
        TT = [x for x in data.get("pi_temp") or [] if x[0] >= t_ - 7 * 86400 and x[0] != t_]
        TT.append([t_, round(P["temp"], 1)])
        data["pi_temp"] = sorted(TT)[-1000:]
    return True


def pie_apply(data, msgs):
    """Záznamy činností Raspberry („druh|t|jméno|ok|s“) → data["pi_ev"] (graf na webu, 7 dní); světla (sim, vit) navíc do
    psim_log (web: ✓ / ✗). Vrací počet nových záznamů světel."""
    E = data.get("pi_ev") or []
    for e in E:                                            # 6.296: staré zkrácené „camsca“ → „camscan“
        if e[1] == "camsca":
            e[1] = "camscan"
    he = {(e[0], e[1], str(e[3])[:40]) for e in E}      # 6.498: shoda podle prvních 40 znaků (starší záznamy jsou zkrácené)
    for msg in msgs:                                       # 6.210 (Petr: „graficky pro každou činnost – udělal / neudělal“)
        f = str(msg or "").split("|")
        if len(f) < 5 or not f[1].isdigit():
            continue
        k_ = (int(f[1]), f[0][:10], f[2][:300])         # 6.296: dřív [:6]; 6.498: dřív [:40] – důvod „zásuvka 7 nenaskočila“ se uřízl
        if (k_[0], k_[1], k_[2][:40]) in he:
            continue
        he.add((k_[0], k_[1], k_[2][:40]))
        E.append([k_[0], k_[1], None if f[3] == "" else (1 if f[3] == "1" else 0), k_[2]])
    lim_ = time.time() - 7 * 86400
    data["pi_ev"] = sorted((e for e in E if e[0] >= lim_), key=lambda e: e[0])[-3000:]
    oe_ = [e for e in data["pi_ev"] if str(e[1]) in ("ble", "blekey", "upd", "cam", "camscan", "camw", "alert", "scan") and not str(e[3]).isdigit() and e[0] >= time.time() - 6 * 3600]
    if oe_:                                                # 6.234: ostatní činnosti Raspberry (kontrola)
        print("Raspberry – činnosti (6 h): " + ", ".join(f"{datetime.fromtimestamp(e[0], TZ).strftime('%H:%M')} {e[1]} {e[3]} "
                                                       f"{'✓' if e[2] == 1 else '✗' if e[2] == 0 else '·'}" for e in oe_[-25:]))
    ge_ = [e for e in data["pi_ev"] if str(e[1]).startswith("gen") and e[0] >= time.time() - 6 * 3600]
    if ge_:                                                # 6.222: ať je v záznamu běhu vidět, co Raspberry s generátorem udělalo
        print("Raspberry – generátor (6 h): " + ", ".join(f"{datetime.fromtimestamp(e[0], TZ).strftime('%H:%M:%S')} {e[1]} {e[3]} "
                                                          f"{'✓' if e[2] == 1 else '✗' if e[2] == 0 else '·'}" for e in ge_[-12:]))
    L = data.setdefault("psim_log", [])
    have = {(int(g[0]), str(g[1])) for g in L if len(g) >= 2}
    n = 0
    for msg in msgs:
        f = str(msg or "").split("|")
        if len(f) < 5 or f[0] not in ("sim", "vit") or not f[1].isdigit():
            continue
        nm = f[2].replace(" (TP)", "")
        if (int(f[1]), nm) in have:
            continue
        have.add((int(f[1]), nm))
        L.append([int(f[1]), nm, None if f[3] == "" else f[3] == "1", int(f[4]) if f[4].isdigit() else 0, "pi"])
        n += 1
    if n:
        data["psim_log"] = sorted(L)[-60:]
    return n


def pie_poll(data, topic):
    """6.204: co Raspberry se světly udělalo („sim|t|jméno|ok|s“, „vit|…“) → psim_log (web: ✓ / ✗)."""
    try:
        ls_ = urllib.request.urlopen(f"https://ntfy.sh/{topic}-pie/json?poll=1&since=24h", timeout=15).read().decode().splitlines()
    except Exception as e:
        print("Raspberry – světla (ntfy):", e)
        return
    msgs = []
    for ln in ls_:
        try:
            m = json.loads(ln)
        except ValueError:
            continue
        if m.get("event") == "message":
            msgs.append(m.get("message"))
    n = pie_apply(data, msgs)
    if n:
        print(f"Raspberry – světla: {n} nových záznamů")
    lg_ = [g for g in data.get("psim_log") or [] if g[0] >= time.time() - 3 * 3600]    # 6.414: co přesně Raspberry se světly udělalo
    if lg_:
        print("Raspberry – světla (3 h): " + ", ".join(f"{datetime.fromtimestamp(g[0], TZ).strftime('%H:%M')} {g[1]} "
              f"{'✓' if g[2] is True else '✗' if g[2] is False else '?'} {g[3]} s" for g in lg_[-8:]))


def pi_gen_ctl(data, st, cfg):
    """6.224 (Raspberry krok 3B): podklady, podle kterých Raspberry samo řídí výkon River při nabíjení z generátoru
    (stejná pravidla jako gen_charge_ctl): rozpočet podle paliva (max − rezerva − ubrání pro jiný spotřebič, nebo výkon
    zadaný z webu), River [sn, jméno, malá, min, max, klidový, Wh na 1 % po pásmech 0–20–…, Wh na 100 %], River bez
    spojení s ručně zadaným výkonem, ruční režim (Raspberry nenastavuje). Vypnuto v nastavení → nic (řídí hlídač)."""
    if not cfg.get("gen_rizeni") or not cfg.get("gen_rizeni_pi", True):
        return None
    gs = st.get("gen_ctl") or {}
    rez = float(cfg.get("gen_rezerva_W") or 0)
    jine = float(gs.get("jine") or 0)
    bud = {f_: (float(gs["man_w"]) if gs.get("man_w") else float(cfg.get(k_) or d_) - rez) - jine
           for f_, k_, d_ in (("benzin", "gen_max_benzin_W", 1800), ("lpg", "gen_max_lpg_W", 1600))}
    safe_pro = max(PRO_CHG_W[0], min(PRO_CHG_W[1], int(cfg.get("gen_po_behu_W") or 200)))
    safe_small = max(SMALL_CHG_W[0], min(SMALL_CHG_W[1], int(cfg.get("gen_mala_po_behu_W") or 100)))
    rvc = data.get("rv_cap") or {}
    rv = []
    for r in data.get("rivers") or []:
        sn = str(r.get("sn") or "")
        if not sn or r.get("gen"):
            continue
        small = (r.get("wh") or 768) < 500
        ch = (rvc.get(sn[-6:]) or {}).get("chg") or {}
        b = ch.get("bins") or {}
        rng_ = SMALL_CHG_W if small else PRO_CHG_W
        rv.append([sn, pn_(r.get("name")) or sn[-4:], 1 if small else 0, rng_[0], rng_[1], safe_small if small else safe_pro,
                   [round(float(b[str(k)]), 2) if b.get(str(k)) else None for k in range(0, 100, 20)],
                   round(float(ch.get("per100") or r.get("wh") or 768))])
    off = {}
    go_ = str(cfg.get("gen_off") or "").split(":")
    if len(go_) == 3 and go_[2].isdigit() and time.time() - int(go_[2]) < 6 * 3600:
        for x in rv:
            if x[0][-6:] == go_[0]:
                try:
                    off[x[0]] = float(go_[1])
                except ValueError:
                    pass
    fuel = "lpg" if str(cfg.get("gen_palivo") or "").lower().startswith(("lpg", "plyn")) else "benzin"
    return {"bud": {k: round(v) for k, v in bud.items()}, "fuel": fuel, "man": 1 if gs.get("manual") else 0, "rv": rv, "off": off}


def pi_end(data, now_ts=None):
    """6.532: Raspberry nabíjení podle plánu ukončilo (vypnulo zásuvku 7)? → hlídač ji znovu nezapíná a relaci hned ukončí."""
    pg = data.get("pig") or {}
    return bool(pg.get("end")) and (now_ts or time.time()) - float(pg.get("t") or 0) < 180


def p7_duvod(data, st, now_ts=None):
    """7.21 (Petr 31. 12.: „vypnula se zásuvka 7 – proč? Když se to stane, chci mít o tom info a důvod vypnutí“): jediné místo, které
    říká, proč je zásuvka generátoru vypnutá. Nic nerozhoduje, jen čte, kdo ji vypnul. → (vypnutá povelem?, důvod)"""
    gs, now_ts = st.get("gen_ctl") or {}, now_ts or time.time()
    if gs.get("fuel_stop") and not gs.get("fuel_on"):
        return True, "dochází benzín, motor by dojel na sucho"
    if gs.get("stop") or now_ts - (st.get("gen_stop_t") or 0) < 600:
        return True, "zmáčkl jsi v aplikaci Stop"
    if pi_end(data, now_ts):
        t0_ = gs.get("t_on") or now_ts - 4 * 3600
        for e in sorted(data.get("pi_ev") or [], key=lambda e: -e[0]):
            if e[0] >= t0_ and e[1] == "gen7" and e[2] == 1 and " vyp – " in str(e[3]):
                return True, str(e[3]).split(" vyp – ", 1)[1]
        return True, "nabíjení podle plánu je hotové"
    if gs.get("stop_t"):                                   # 7.22: zásuvka zapnutá, zastavil se generátor (31. 12. dojel do prázdna)
        return False, "generátor se zastavil" + (", došel benzín" if gs.get("fuel_on") else "")
    return False, "River přestaly nabíjet (jsou plné, odpojené, nebo přestala jít elektřina z generátoru)"


def p7_konec_txt(data, st, p7, now_ts=None):
    """7.21: první věta každé zprávy o konci nabíjení"""
    vyp_, why_ = p7_duvod(data, st, now_ts)
    gs = st.get("gen_ctl") or {}
    k_ = gs.get("stop_t") or gs.get("idle")
    kdy = f"Nabíjení skončilo v {datetime.fromtimestamp(k_, TZ).strftime('%H:%M')}. " if k_ else ""
    return kdy + (f"Zásuvka {p7} je vypnutá. Důvod: {why_}." if vyp_ else f"Důvod: {why_}.")


def pi_keep(data, now_ts=None):
    """6.532: Petr zvolil „Nabíjet dál až do plna“ (platí pro toto nabíjení)?"""
    pg = data.get("pig") or {}
    return bool(pg.get("keep")) and (now_ts or time.time()) - float(pg.get("t") or 0) < 180


def pi_ctl(data, now_ts=None):
    """6.224: řídí teď výkon River Raspberry? (stav „pig“ přes prostředníka, nejvýš 75 s starý)."""
    pg = data.get("pig") or {}
    return bool(pg.get("c")) and (now_ts or time.time()) - float(pg.get("t") or 0) < 75


def wd_merge(data, L):
    """6.251 (Petr: „nástroj, který bude kontrolovat obě Wi‑Fi“): diagnostika z Raspberry (0.26) do historie za 7 dní.
    data["wdav"] = {"e": poslední 15min úsek, "lt": poslední zpracovaná kontrola, "d": {klíč: {n, ip, mac, h}}} – h = znaky
    po 15 min (1 odpovídalo, 0 neodpovídalo, 5 napůl, . nevím), poslední znak = úsek e; data["wdrs"] = {jméno: [[t, dBm]]}
    (signál zásuvek a světel Tapo, po 30 min); data["wdq"] = [kvalita sítí po 30 min]; data["wdnets"] = okolní sítě."""
    A = data.setdefault("wdav", {"e": 0, "lt": 0, "d": {}})
    RS = data.setdefault("wdrs", {})
    Q = data.setdefault("wdq", [])
    N = 672
    for P in L:
        W = P.get("wd") or {}
        for k, v in (W.get("nm") or {}).items():
            e = A["d"].setdefault(k, {"h": ""})
            e.update({kk: v.get(kk) for kk in ("n", "ip", "mac") if v.get(kk)})
            e["rep"] = 1 if v.get("rep") else 0
            if v.get("net"):                                   # 6.270 (Pi 0.33): síť podle MAC v ARP – m hlavní, x opakovač
                e["net"] = v["net"]
            if v.get("tmac"):                                  # 6.282 (Pi 0.34): skutečná MAC od Tapa
                e["tmac"] = v["tmac"]
            if k.startswith("a:IP:") and v.get("mac"):         # 6.269: starý záznam podle sdílené MAC opakovače pryč
                A["d"].pop("a:" + str(v["mac"]), None)
        for t, res in W.get("av") or []:
            if t <= A["lt"]:
                continue
            A["lt"] = t
            sl = int(t // 900)
            if sl > A["e"]:
                sh = min(N, sl - A["e"]) if A["e"] else 0
                for e in A["d"].values():
                    e["h"] = (e.get("h", "") + "." * sh)[-N:]
                    if "nh" in e:
                        e["nh"] = (e["nh"] + "." * sh)[-N:]
                A["e"] = sl
            for k, ok in res.items():
                e = A["d"].setdefault(k, {"h": ""})
                h = e.get("h", "")
                if len(h) < 1:
                    h = "."
                pos = len(h) - 1 - (A["e"] - sl)
                if pos < 0:
                    continue
                c = h[pos]
                nc = ("1" if ok else "0") if c == "." else c if c == ("1" if ok else "0") else "5"
                e["h"] = h[:pos] + nc + h[pos + 1:]
        for k, v in (W.get("nm") or {}).items():              # 6.270: síť po 15 min (nh vedle h, poslední znak = úsek e)
            e = A["d"].get(k)
            if e is not None and v.get("net") in ("m", "x") and W.get("av"):
                nh = e.get("nh", "").rjust(len(e.get("h", "")), ".")[-N:]
                if nh:
                    e["nh"] = nh[:-1] + v["net"]
        for x in P.get("tp") or []:
            if x.get("rs") is None:
                continue
            nm = str(x.get("n") or x.get("ip"))
            r_ = RS.setdefault(nm, [])
            if not r_ or P.get("ts", 0) - r_[-1][0] >= 1800:
                r_.append([P.get("ts"), x["rs"]])
        q = W.get("q")
        if q and (not Q or q["t"] > Q[-1]["t"]):
            data["wdnets"] = {"t": q["t"], "l": q.get("nets") or []}
            Q.append({k: v for k, v in q.items() if k != "nets"})
    t7 = time.time() - 7 * 86400
    for nm in list(RS):
        RS[nm] = [z for z in RS[nm] if z[0] >= t7]
        if not RS[nm]:
            del RS[nm]
    data["wdq"] = [z for z in Q if z["t"] >= t7]
    for k in list(A["d"]):
        if not A["d"][k].get("h", "").strip("."):
            del A["d"][k]
    wd_dedupe(A)


def wd_mac(e):
    """skutečná MAC zařízení: od Tapa, jinak vlastní (ne ta, za kterou ho schoval opakovač)"""
    return str(e.get("tmac") or (e.get("mac") if not e.get("rep") else "") or "").upper()


def wd_sit(data, ts):
    """7.04 (Petr 29. 12.: zásuvky 5, 9 a světla přepnuté na hlavní Wi‑Fi; tabulka v Raspberry mezi hlavní a opakovačem přeskakovala): koho
    má router ve svém seznamu pod jeho vlastní MAC, ten je na hlavní síti – za opakovačem router vidí jen MAC opakovače."""
    D = data.get("rt_devs") or {}
    if ts - (D.get("t") or 0) > 3600:
        return
    rm = {str(x.get("mac") or "").upper() for x in D.get("l") or [] if x.get("mac")}
    for e in ((data.get("wdav") or {}).get("d") or {}).values():
        if wd_mac(e) and wd_mac(e) in rm and e.get("net") != "m":
            e["net"] = "m"
            if e.get("nh"):
                e["nh"] = e["nh"][:-1] + "m"


def wd_dedupe(A):
    """6.485 (Petr 22. 12.: „v připojených zařízeních je spousta duplicit – některé způsobuje opakovač; připrav to na to, že se
    spotřebiče budou přesouvat z opakovače na hlavní, ať se načtou správně“): jedno zařízení = jeden záznam.
    1. Stejná skutečná MAC (od Tapa tmac, jinak vlastní MAC mimo opakovač) pod víc klíči (jiná adresa po výměně routeru,
       přesun z opakovače na hlavní) → sloučit do záznamu, který odpovídal naposledy; historie po 15 min se spojí.
    2. Záznam jen podle adresy přes opakovač (bez jména a bez skutečné MAC) na adrese, kterou má i zařízení se známou MAC /
       jménem → je to totéž zařízení viděné přes opakovač → sloučit do něj."""
    D = A.get("d") or {}

    def last_ok(e):
        h = e.get("h") or ""
        i = max(h.rfind("1"), h.rfind("5"))
        return (i - len(h)) if i >= 0 else -10 ** 6

    def join(a, b):
        n = max(len(a), len(b))
        a, b = a.rjust(n, "."), b.rjust(n, ".")
        return "".join(x if y == "." else y if x == "." else x if x == y else "5" for x, y in zip(a, b))

    def merge(keep, drop):
        K, X = D[keep], D.pop(drop)
        K["h"] = join(K.get("h") or "", X.get("h") or "")
        if "nh" in X or "nh" in K:
            K["nh"] = join(X.get("nh") or "", K.get("nh") or "")    # síť: novější (keep) přepíše
        for f_ in ("n", "tmac", "ip"):
            if not K.get(f_) and X.get(f_):
                K[f_] = X[f_]

    ident = wd_mac
    groups = {}
    for k, e in D.items():
        if ident(e):
            groups.setdefault(ident(e), []).append(k)
    n_ = 0
    for ks in groups.values():
        if len(ks) < 2:
            continue
        ks.sort(key=lambda k: (last_ok(D[k]), bool(D[k].get("n"))), reverse=True)
        for k in ks[1:]:
            merge(ks[0], k)
            n_ += 1
    by_ip = {}
    for k, e in D.items():
        if e.get("ip") and (ident(e) or e.get("n")):
            by_ip.setdefault(e["ip"], []).append(k)
    for k in [k for k, e in D.items() if e.get("rep") and not e.get("n") and not e.get("tmac")]:
        o_ = sorted(by_ip.get(D[k].get("ip")) or [], key=lambda x: last_ok(D[x]), reverse=True)
        if o_ and o_[0] != k and o_[0] in D:
            merge(o_[0], k)
            n_ += 1
    if n_:
        print(f"Wi‑Fi zařízení: sloučeno {n_} duplicit (stejná MAC / adresa přes opakovač)")


def pi_pkt_cmp(data):
    """6.235 (krok 7a): balík dat z Raspberry vedle posledního balíku z Flipu – zásuvky (W, Wh), teploty, Victron, router.
    Souběžný provoz: jen výpis do běhu a data["pi_cmp"] pro web; hlídač dál počítá z Flipu."""
    L = data.get("pi_pkts") or []
    if not L:
        return
    P = L[-1]
    # 6.249 (Petr: „nejen počet, ale konkrétní zařízení“): seznam zařízení na routeru (Raspberry ho čte 1× za 30 min)
    # → data["rt_devs"] (teď) a data["rt_seen"] {MAC: {n, ip, s: [[od, do], …]}} za 7 dní
    seen = data.setdefault("rt_seen", {})
    for Q in L:
        R_ = Q.get("rt") or {}
        if not R_.get("devs") or not R_.get("dt") or R_["dt"] <= (data.get("rt_devs") or {}).get("t", 0):
            continue
        t_ = int(R_["dt"])
        data["rt_devs"] = {"t": t_, "l": R_["devs"], "dh": R_.get("dh") or []}
        for x in R_["devs"]:
            m_ = x.get("mac") or x.get("ip") or x.get("n")
            if not m_:
                continue
            e_ = seen.setdefault(m_, {"s": []})
            e_["n"], e_["ip"] = x.get("n") or e_.get("n") or "", x.get("ip") or e_.get("ip") or ""
            if e_["s"] and t_ - e_["s"][-1][1] <= 2700:
                e_["s"][-1][1] = t_
            else:
                e_["s"].append([t_, t_])
    for m_ in list(seen):
        seen[m_]["s"] = [z for z in seen[m_]["s"] if z[1] >= time.time() - 7 * 86400]
        if not seen[m_]["s"]:
            del seen[m_]
    try:
        wd_merge(data, L)
    except Exception as e_:
        print("Diagnostika Wi‑Fi:", type(e_).__name__, e_)
    rdv_ = ((P.get("rt") or {}).get("net") or {}).get("dev")
    if rdv_ is not None:                                # 6.248: počet zařízení na routeru i z Raspberry (až odejde Flip)
        data["pi_rdev"] = [P.get("ts"), rdv_]
    F = data.get("inverter") or {}
    if F.get("src_pi"):
        return                                          # 6.258: data jsou z Raspberry – s Flipem se už neporovnává
    if not F.get("t"):
        print("Raspberry – balík dat: z Flipu nic k porovnání")
        return
    fp = {str(x.get("ip")): x for x in F.get("tp") or []}
    rows, ok_n, bad = [], 0, []
    for x in P.get("tp") or []:
        f = fp.get(str(x.get("ip")))
        if not f:
            rows.append(f"{x.get('ip')} {str(x.get('n') or '')[:24]} .{x.get('a')}" + (" nedostupná" if x.get("off") else f" chyba {x['err'][:40]}" if x.get("err") else ""))
            continue
        dw = None if x.get("w") is None or f.get("w") is None else abs(x["w"] - f["w"])
        same_on = x.get("on") == f.get("on") or x.get("off") or f.get("off")
        if (dw is None or dw <= max(5, 0.15 * max(abs(f["w"]), 1))) and same_on:
            ok_n += 1
        else:
            bad.append(f"({x.get('ip')}) Pi {x.get('w')} W / Flip {f.get('w')} W" + ("" if same_on else f", zap Pi {x.get('on')} / Flip {f.get('on')}"))
    # jen Flip: počítat jen zásuvky, které Flip opravdu přečetl (ne nedostupné adresy, které jen zkouší)
    miss = [f"{k} {str(f.get('n') or '')[:24]}".strip() for k, f in fp.items() if k not in {str(x.get("ip")) for x in P.get("tp") or []} and not f.get("off") and not f.get("err")]
    tP = {str(x.get("n")).lower(): x.get("t") for x in P.get("th") or [] if x.get("t") is not None}
    tF = {str(x.get("n")).lower(): x.get("t") for x in F.get("th") or [] if x.get("t") is not None}
    dT = [abs(tP[k] - tF[k]) for k in tP if k in tF]
    rt = P.get("rt") or {}
    data["pi_cmp"] = {"t": P.get("ts"), "plugs": len(P.get("tp") or []), "ok": ok_n, "bad": bad[:8], "miss": miss[:8],
                      "dT": round(max(dT), 1) if dT else None, "nT": len(dT), "vic": [P.get("w"), P.get("v"), F.get("w"), F.get("v")],
                      "rt": [rt.get("b"), rt.get("err"), (F.get("rt") or {}).get("b")]}
    print(f"Raspberry – balík dat ({datetime.fromtimestamp(P.get('ts', 0), TZ).strftime('%H:%M')}, Flip {datetime.fromtimestamp(F['t'], TZ).strftime('%H:%M')}): "
          f"zásuvky {ok_n}/{len(P.get('tp') or [])} sedí" + (f"; liší se: {'; '.join(bad[:6])}" if bad else "")
          + (f"; jen Flip: {', '.join(miss[:6])}" if miss else "") + (f"; jen Raspberry: {', '.join(rows[:6])}" if rows else "")
          + (f"; teploty {len(dT)}× rozdíl nejvýš {max(dT):.1f} °C" if dT else "")
          + f"; Victron Pi {P.get('w')} VA (max {P.get('max')}) {P.get('v')} V / Flip {F.get('w')} VA (max {F.get('max')}) {F.get('v')} V"
          + (f"; router Pi {rt.get('b')} % / Flip {(F.get('rt') or {}).get('b')} %" if rt.get("b") is not None else f"; router {rt.get('err')}" if rt.get("err") else ""))


def pi_ble_cmp(data):
    """6.227 (krok 4): výpis do běhu – co Raspberry slyší přes Bluetooth, vedle hodnot z Flipu (souběžný provoz)."""
    B = data.get("pi_ble") or {}
    if not B.get("t"):
        return
    now = time.time()
    if not B.get("keys"):
        print("Raspberry – Bluetooth: čeká na klíče (Brána → Předat klíče Raspberry)" + (f"; {B['err']}" if B.get("err") else ""))
        return
    key = lambda x: re.sub(r"[^a-z0-9]", "", str(x or "").lower())
    if (data.get("inverter") or {}).get("src_pi"):
        print("Raspberry – Bluetooth: " + ", ".join(f"{x.get('n')} {fmt(x.get('t'), 1)} °C" for x in B.get("th") or []))
        return                                          # 6.268: Flip je pryč – není s čím porovnávat
    fl = {key(x.get("n")): x for x in (data.get("inverter") or {}).get("th") or []}
    parts = []
    for x in B.get("th") or []:
        f = fl.get(key(x.get("n"))) or {}
        ok = x.get("tm") and now - x["tm"] < 1800
        parts.append(f"{x.get('n')} " + (f"{x.get('t')} °C / Flip {f.get('t')}" if ok else f"– (slyší {x.get('sn', 0)}×, přečteno {x.get('ok', 0)}×"
                                          + (f", ukázka {x['raw']}" if x.get("raw") else "") + ")") + (f" [{x['rssi']} dBm]" if x.get("rssi") is not None else ""))
    V = B.get("vic") or {}
    if V:
        inv = data.get("inverter") or {}
        parts.append(f"Victron {V.get('w')} VA, {V.get('v')} V / Flip {inv.get('w')} VA, {inv.get('v')} V" if V.get("tm") and now - V["tm"] < 1800
                     else f"Victron – (vysílání {V.get('ads', 0)}, zpráv od MAC {V.get('seen')}, {V.get('rssi')} dBm, výrobci {V.get('mids')}, {V.get('err') or 'neslyší'})")
    if B.get("cams") or B.get("cam_err") or B.get("cam_ok") is False:
        print("Raspberry – kamery: " + (", ".join(f"{c.get('n')} ({c.get('m')}, .{c.get('ip')}) {'soukromí' if c.get('priv') else 'ZAPNUTÁ' if c.get('priv') is False else '?'}"
                                                for c in B.get("cams") or []) or "nenalezeny")
              + ("" if B.get("cam_ok", True) else " · chybí balíček pytapo") + (f" · chyba {B['cam_err']}" if B.get("cam_err") else ""))
    print(f"Raspberry – Bluetooth ({datetime.fromtimestamp(B['t'], TZ).strftime('%H:%M')}): " + "; ".join(parts)
          + (f" · chyba {B['err']}" if B.get("err") else ""))


def pig_poll(data):
    """6.224: rychle přečíst stav řízení výkonu od Raspberry (prostředník pošle po připojení poslední „pig“)."""
    rl = data.get("rl") or {}
    if not rl.get("u"):
        return
    try:
        import websocket
        ws = websocket.create_connection(re.sub(r"^http", "ws", rl["u"]) + "/ws?role=web&k=" + urllib.parse.quote(rl["k"]), timeout=8)
    except Exception as e:
        print("Prostředník (výkon River):", e)
        return
    try:
        end = time.time() + 3
        while time.time() < end:
            ws.settimeout(max(0.5, end - time.time()))
            try:
                m = json.loads(ws.recv())
            except Exception:
                break
            if isinstance(m, dict) and isinstance(m.get("pig"), dict):
                data["pig"] = m["pig"]
            elif isinstance(m, dict) and isinstance(m.get("pie"), list):
                pie_apply(data, m["pie"])                 # 7.21: důvod vypnutí zásuvky 7 hned, ne až v dalším běhu
            elif isinstance(m, dict) and m.get("relay"):
                break                                     # stav prostředníka chodí po „pig“ – víc nepřijde
    finally:
        try:
            ws.close()
        except Exception:
            pass


def gen_warm_s(cfg):
    """6.466 (Petr 20. 12.: „studený motor houpe, někdy zhasne – připojit zátěž se zpožděním, ať se zahřeje, třeba 30 s;
    čas měnit na stránce nabíjení“): jediné místo – kolik s po naskočení motoru (zásuvka 7 na Wi‑Fi) zapnout zátěž."""
    try:
        return max(0, int(float(str(cfg.get("gen_zahrati_s") if cfg.get("gen_zahrati_s") is not None else 30).replace(",", "."))))
    except (TypeError, ValueError):
        return 30


def p7_warm_ok(el_s, cfg):
    """6.466: záloha hlídače (motor běží bez zátěže) zapne zásuvku 7 až po zahřátí – stejná hodnota jako Raspberry."""
    return el_s >= gen_warm_s(cfg)


def pi_sched(data, st, now, topic, cfg, quiet=False):
    """6.204 (Raspberry krok 2): rozvrh světel na 24 h pro Raspberry (ntfy <topic>-pis) – Raspberry je zapíná přesně na čas.
    sim.win = okna zdání přítomnosti (pryč, po západu do půlnoci, od od_h po odjezdu, ne posledních ~15 min před příchodem,
    ne když poloha hlásí příjezd); vit = vítání (světlo před příchodem za tmy, zhasnout po příchodu)."""
    on_ = lambda k: str(cfg.get(k) or "").strip().lower() in ("zapnuto", "ano", "1", "on")
    ts = now.timestamp()
    P_ = data.get("pi") or {}
    if P_.get("t"):                                    # 6.207: Raspberry se přes hodinu neozvalo
        rs_ = data.get("rl_st") or {}
        # 6.287: poslední známka života = novější z hlášení (1× za hodinu) a balíku dat (1× za 10 min) – dřív se bralo jen
        # hlášení, takže upozornění 6. 12. v 17:01 přišlo, hned zmizelo a v 17:05 přišlo znovu
        pk_ = [x.get("ts") or 0 for x in data.get("pi_pkts") or [] if isinstance(x, dict)]
        last_ = max([P_["t"]] + pk_)
        alive_ = ts - last_ <= 1500 or (rs_.get("pi") and ts - (rs_.get("t") or 0) < 600)   # připojené k prostředníkovi = žije
        alarm(st, topic, "pi_down", not alive_, "🍓 Vytáhni a znovu zapoj napájení Raspberry",
              f"Neozývá se od {datetime.fromtimestamp(last_, TZ).strftime('%d. %m. %H:%M')}. Bez něj nejdou data ze soláru, teploměrů ani zásuvek. "
              "Když to nepomůže, zkontroluj, jestli svítí zásuvka 5 a běží router.", prio=4, tags="strawberry", cat=1,   # 6.277: Raspberry je jediný zdroj dat → i v nočním klidu
              ok_title="✓ Raspberry se zase ozývá")
    # 6.287 (Pi 0.35): podpětí = slabé napájení (baterie dochází, slabý kabel) – Raspberry pak může zamrznout
    pk_last = next((x for x in reversed(data.get("pi_pkts") or []) if isinstance(x, dict) and x.get("thr") is not None), None)
    if pk_last and ts - (pk_last.get("ts") or 0) < 1800:
        alarm(st, topic, "pi_volt", bool(pk_last["thr"] & 0x1), "⚡ Zkontroluj kabel a nabíječku Raspberry",
              "Raspberry má slabé napájení (podpětí) a může zamrznout, pak by z chaty nechodila data. Jestli jede z baterie, dobij ji nebo vyměň.", prio=4, tags="zap", cat=2, opak=True, ok_title="✓ Napájení Raspberry je zase v pořádku")
    # 6.234 (Petr: Raspberry v krabičce): procesor přes 75 °C → upozornění, konec pod 65 °C (Zero 2 W zpomaluje při 80 °C)
    if P_.get("temp") is not None and ts - P_.get("t", 0) < 3600:
        hot_ = P_["temp"] >= float(cfg.get("pi_teplota_max") or 75) or ("pi_hot" in (st.get("al") or {}) and P_["temp"] > float(cfg.get("pi_teplota_max") or 75) - 10)
        alarm(st, topic, "pi_hot", hot_, f"🍓 Uvolni větrání Raspberry – procesor má {P_['temp']:.0f} °C",
              "Na krabičce nesmí nic ležet ani na ni svítit slunce a otvory musí být volné. Při 80 °C začne Raspberry samo zpomalovat.",
              prio=4, tags="strawberry,fire", cat=2, ok_title="✓ Raspberry už se nepřehřívá")
    sim_on, vit_on = on_("svetla_simulace"), on_("svetla_vitani")      # 6.241: omylem smazáno v 6.234
    names = [x.strip().lower() for x in str(cfg.get("svetla_simulace_svetla") or "pokoj").split(",") if x.strip()]
    lts = [str(p.get("n") or "") for p in lights_by(data, names)]
    od_ = float(cfg.get("svetla_simulace_od_h") or 1)
    po = float(cfg.get("svetla_vitani_po_min") or 20)
    vit_ = 0                                           # 6.205: vítání podle příjezdu (poloha), ne podle času
    g_ = st.get("geo") or {}
    win, vit = [], []
    AL_ = away_list(cfg, PLAN, now, days=2)               # 6.480: poloha, jinak kalendář (jediné pravidlo)
    for a, b, f in AL_:
        if b <= now or a > now + timedelta(hours=24):
            continue
        a2, od2 = a, od_
        cur_ = a <= now < b
        if cur_ and g_.get("ev") == "odjezd" and a.timestamp() - 6 * 3600 < (g_.get("t") or 0) < ts:
            a2, od2 = datetime.fromtimestamp(g_["t"], TZ), float(cfg.get("svetla_simulace_po_odjezdu_min") or 15) / 60
        d_ = a2.date()
        while d_ <= b.date():
            r_, z_ = sun_times(cfg["sirka"], cfg["delka"], d_)
            mid = datetime(d_.year, d_.month, d_.day, tzinfo=TZ) + timedelta(days=1)
            if z_:
                s0 = max(a2 + timedelta(hours=od2), z_)     # 6.213: bez „teď“ – rozvrh se jinak měnil každý běh
                s1 = min(b - timedelta(minutes=vit_), mid)
                if s1 - s0 >= timedelta(minutes=5) and s1 > now:
                    win.append([int(s0.timestamp()), int(s1.timestamp())])
            d_ += timedelta(days=1)
    # 6.205 (Petr: „světla se mají rozsvítit podle příjezdu, ne podle času“): Raspberry poslouchá polohu telefonu (ntfy -geo)
    # a při „prijezd“ za tmy hned rozsvítí; potřebuje jen světlo, dobu a kdy je tma (západ → východ)
    dark = []
    for i_ in (-1, 0, 1):
        d0_ = now.date() + timedelta(days=i_)
        _, z_ = sun_times(cfg["sirka"], cfg["delka"], d0_)
        r1_, _ = sun_times(cfg["sirka"], cfg["delka"], d0_ + timedelta(days=1))
        if z_ and r1_:
            dark.append([int(z_.timestamp()), int(r1_.timestamp())])
    L = lights_by(data, str(cfg.get("svetla_vitani_svetlo") or "terasa").split(",")) if vit_on else []
    if L:
        # 6.213 (Petr 3. 12.: „jsem doma, ale terasa nic“ – telefon ohlásil příjezd 21:28, terasa svítila do 21:48, Petr dorazil
        # ~21:54): zhasnout až 20 min po pozdějším z (příjezd podle telefonu, plánovaný příchod), nejdéle 60 min po příjezdu
        arr_ = [int(b.timestamp()) for a, b, f in away_list(cfg, PLAN, now, days=1) if a <= now + timedelta(hours=12) and b > now - timedelta(hours=2)]
        vit = {"light": str(L[0].get("n") or ""), "po": int(po), "po_cam": 5, "dark": dark, "arr": arr_[:3],
               "cam": str(cfg.get("svetla_vitani_kamera") or "VCHOD")}      # 6.529: kamera, která příjezd zachytí (Raspberry 0.65)
    S = {"sim": {"win": win if sim_on else [], "lights": lts, "dur": int(cfg.get("svetla_simulace_s") or 90)}, "vit": vit or None}
    # 6.233 (Raspberry krok 6 – rychlá upozornění): zásuvky River → chata (bez 230 V) a zásuvka generátoru
    S["al"] = {"rv": [str(x) for x in ips(cfg.get("zasuvky_river"))], "gp": str(cfg.get("zasuvka_generator") or "7")}
    S["mp"] = str(cfg.get("zasuvka_menic") or "1")     # 6.268: zásuvka měniče (Bluetooth: Victron jen když měnič běží)
    # 6.300 (Petr 9. 12.: „nabíjení River ze soláru zásuvkou 8 – jen tím, co solár dává navíc; baterie má vždy přednost“):
    # Raspberry zapíná zásuvku podle napětí baterie (Victron), hlídač říká, kdy smí: den, panely vyrábějí, baterie plná,
    # chata ze soláru, nešetří se solár na dlouhý odjezd
    p8_ = str(cfg.get("zasuvka_rv_solar") or "").strip()
    if p8_:
        inv_ = data.get("inverter") or {}
        cs8_ = inv_src(inv_, cfg) if ts - inv_.get("t", 0) < 1800 else None
        pvs8_ = [p["pv_w"] for p in data.get("points", []) if p.get("pv_w") is not None and p["t"] >= ts - 1800]
        pv8_ = sum(pvs8_) / len(pvs8_) if pvs8_ else 0
        hq8_ = (data.get("hq") or {}).get("pct")
        sv8_ = st.get("sol_save") or {}
        why8_ = ("šetříme solár na odjezd" if sv8_ and ts < sol_cut(st, cfg, now) else
                 "chata nejede ze soláru" if cs8_ != "s" else
                 f"baterie {hq8_} # (potřeba {int(cfg.get('rsol_plna_pct') or 98)} #)" if hq8_ is None or hq8_ < float(cfg.get("rsol_plna_pct") or 98) else
                 f"panely {pv8_:.0f} W" if pv8_ < 30 else "")
        S["rs"] = {"p": p8_, "ok": not why8_, "why": why8_ or "přebytek", "t": int(ts),
                   "von": float(cfg.get("rsol_v_zap") or 13.4), "voff": float(cfg.get("rsol_v_vyp") or 13.1)}
        print(f"Nabíjení ze soláru (zásuvka {p8_}): {'smí' if not why8_ else 'ne – ' + why8_}")
    S["wd"] = {"rem": str(cfg.get("opakovac_mac") or "").strip().upper().replace(":", "-"),
               "rip": str(cfg.get("opakovac_ip") or "").strip()}   # 6.270: adresa opakovače (Pi 0.33)   # 6.252: MAC opakovače (diagnostika)
    # 6.258 (krok 7c): nabíjení routeru na Raspberry – zásuvka (prázdná = neřídit), „slunce navíc“, act = Raspberry opravdu
    # přepíná (jen když je zdrojem dat; dokud jede Flip, řídí Flip a Raspberry jen zkusmo)
    rc_ = data.get("router_chg") or {}
    # 6.456 (Petr 20. 12.: zásuvka 5 byla vypnutá a Raspberry se restartovalo): router TL‑MR100 nemá baterii a na zásuvce 5 je
    # i Raspberry – řízení „nabíjení routeru“ se už neposílá vůbec (Raspberry po restartu nemusí hned poznat druhý router a mohlo
    # by zásuvku vypnout – samo sebe i Wi‑Fi). Zásuvka 5 zůstává trvale zapnutá.
    S["dmb"] = float(cfg.get("data_zarizeni_MB") or 50)      # 7.16: MB za hodinu na jedno zařízení (Raspberry 0.80 pak hned spustí hlídače)
    S["rc"] = {"ip": "",
               "free": bool(rc_.get("rfree")), "act": 1 if pi_source(cfg) else 0}
    # 6.232 (Raspberry krok 5, Petr: „doma vypnout, od půlnoci do vstávání zapnout jen VCHOD a IN CAMERA, OKO nechat vypnuté“):
    # kamery Tapo – okna „pryč“ (plán + poloha jako u zdání) a „spaní“ (spaní → vstávání podle Nastavení); Raspberry
    # podle nich přepíná režim soukromí, příjezd / odjezd z polohy hned samo
    cams_ = [x.strip() for x in str(cfg.get("kamery") or "").split(",") if x.strip()]
    if cams_:
        aw_ = []
        for a, b, f in away_list(cfg, PLAN, now, days=2):
            if b <= now or a > now + timedelta(hours=36):
                continue
            if a <= now < b and g_.get("ev") == "prijezd" and (g_.get("t") or 0) > a.timestamp() and ts - (g_.get("t") or 0) < 12 * 3600:
                continue                                   # poloha: už jsi přijel
            aw_.append([int(a.timestamp()), int(b.timestamp())])
        # 6.513 (Petr 25. 12.: kamery měly spaní 26. 12. do 09:00, plán a topení do 07:15 – odjezd v 07:45 spaní ukončí): spaní
        # z jednoho místa (sleep_ivs – stejně jako plán), ne vlastní výpočet
        sl_ = [[int(a2), int(b2)] for a2, b2 in sleep_ivs(cfg, now) if b2 > ts and a2 < ts + 2 * 86400]
        S["cam"] = {"all": cams_, "night": [x.strip() for x in str(cfg.get("kamery_noc") or "").split(",") if x.strip()],
                    "away": aw_, "sleep": sl_}
    # 6.217 (Raspberry krok 3A – zásuvka 7 podle motoru): sériové číslo generátoru, číslo zásuvky, začátek relace (Start)
    gsn_ = next((str(r.get("sn")) for r in data.get("ef_gens") or [] if r.get("sn")), None) or \
        next((str(r.get("sn")) for r in data.get("rivers") or [] if str(r.get("sn") or "").upper().startswith("DG")), None)
    gs_ = st.get("gen_ctl") or {}
    if gsn_:
        S["gen"] = {"sn": gsn_, "p7": str(cfg.get("zasuvka_generator") or "7"), "warm": gen_warm_s(cfg),   # 6.466: zahřátí motoru
                    "on": int(gs_.get("btn") or gs_.get("t_on") or 0) if gs_.get("active") else 0}   # 6.224: i relace bez tlačítka
        C_ = pi_gen_ctl(data, st, cfg)
        if C_:
            S["gen"]["c"] = C_
        if st.get("chg_tgt"):                            # 6.532: nabíjí se jen jedna velká → na kolik % (Raspberry 0.67)
            S["gen"]["tgt"] = st["chg_tgt"]
        if (st.get("chg_first") or 0) > ts - 6 * 3600:   # 6.508: nabíjet obě, dokud se nabíjejí obě – Raspberry při první plné vypne zásuvku
            S["gen"]["first"] = 1
    S["rules"] = lv_rules(cfg)                            # 6.514: tabulka pravidel pro verdikty Raspberry (pi_levels)
    h_ = hashlib.sha1(json.dumps(S, sort_keys=True).encode()).hexdigest()[:12]
    ps = st.setdefault("pis", {})
    if h_ != ps.get("h") or ts - (ps.get("t") or 0) > 2 * 3600:
        S["t"] = int(ts)
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://ntfy.sh/{topic}-pis", data=json.dumps(S).encode(),
                                                          headers={"Title": "pis", "Priority": "1"}, method="POST"), timeout=20).read()
            ps.update(h=h_, t=int(ts))
        except Exception as e:
            print("Raspberry – rozvrh světel neodešel:", e)
            return
    if quiet:
        return
    hm_ = lambda x: datetime.fromtimestamp(x, TZ).strftime("%d. %m. %H:%M")
    if S.get("cam"):
        print("Raspberry – kamery: " + ", ".join(S["cam"]["all"]) + f"; v noci zapnuté {', '.join(S['cam']['night']) or 'žádná'}; pryč "
              + (", ".join(f"{hm_(a)}–{hm_(b)}" for a, b in S["cam"]["away"]) or "–") + "; spaní "
              + ", ".join(f"{hm_(a)}–{hm_(b)}" for a, b in S["cam"]["sleep"]))
    print("Raspberry – rozvrh světel: zdání " + (", ".join(f"{hm_(a)}–{datetime.fromtimestamp(b, TZ).strftime('%H:%M')}" for a, b in win) or "nic")
          + f" ({', '.join(x.replace(' (TP)', '') for x in lts) or 'žádné světlo'}); vítání "
          + (f"{vit['light'].replace(' (TP)', '')} při příjezdu za tmy (kamera {vit['cam']} – svítí {vit['po_cam']} min, telefon – {vit['po']} min)" if vit else "vypnuto")
          + ("" if pi_active(data) else " · Raspberry světla zatím neobstarává – dělá to hlídač"))


def pi_poll(data, topic):
    """6.199 (Raspberry na chatě, krok 1): hlášení „zije|verze|uptime s|dnes rx|dnes tx|období rx|období tx|období od|
    teplota CPU|spuštění ok|spuštění chyba“ v ntfy <topic>-pihb (jednou za hodinu) → data["pi"] (+ data po dnech)."""
    try:
        ls_ = urllib.request.urlopen(f"https://ntfy.sh/{topic}-pihb/json?poll=1&since=48h", timeout=15).read().decode().splitlines()
    except Exception as e:
        print("Raspberry (ntfy):", e)
        return
    for ln in ls_:
        try:
            m = json.loads(ln)
        except ValueError:
            continue
        if m.get("event") == "message":
            pi_hb_apply(data, m.get("message"), m.get("time"))
    P = data.get("pi") or {}
    if not P.get("t"):
        return
    global _PI_SEEN
    if _PI_SEEN:                                    # 6.204: v jednom běhu (smyčka generátoru) vypsat jen jednou
        return
    _PI_SEEN = True
    mb = lambda x: f"{(x or 0) / 1e6:.1f} MB"
    pie_poll(data, topic)
    RC_ = data.get("rt_cfg") or {}
    if RC_.pop("new", None):                           # 6.360: nastavení routeru (bez hesel; název sítě a veřejná IP skryté – log je veřejný)
        def _pub(o):
            if isinstance(o, dict):
                return {k: ("(skryto)" if re.search(r"ssid|name$|number|imei|imsi|iccid|phone|msisdn|serial", str(k), re.I) and isinstance(v, str) and str(k) != "number" else _pub(v)) for k, v in o.items()}
            if isinstance(o, list):
                return [_pub(x) for x in o]
            if isinstance(o, str) and re.fullmatch(r"\+?\d[\d ]{7,}", o.strip()):
                return "(číslo skryto)"                  # 6.363: telefonní číslo SIM apod. – nikdy do veřejného logu
            if isinstance(o, str) and ":" in o and re.fullmatch(r"[0-9a-fA-F:]+", o) and not re.match(r"(fe80|fc|fd|::1$)", o, re.I) and o.count(":") >= 2 and not re.fullmatch(r"([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}", o):
                return "(veřejná IPv6 skryta)"
            if isinstance(o, str) and re.fullmatch(r"\d+\.\d+\.\d+\.\d+", o) and not re.match(r"(10|127|192\.168|172\.(1[6-9]|2\d|3[01]))\.|0\.|255\.", o):
                return "(veřejná IP skryta)"
            return o
        print(f"Router – nastavení (přečteno {datetime.fromtimestamp(RC_.get('t', 0), TZ).strftime('%d. %m. %H:%M')}"
              f"{', chyba: ' + RC_['err'] if RC_.get('err') else ''}; router nezná: {', '.join(RC_.get('bad') or [])}"
              f"{'; vynecháno (moc velké): ' + ', '.join(RC_['big']) if RC_.get('big') else ''}):")
        for k_, v_ in sorted((RC_.get("m") or {}).items()):
            print(f"  [{k_}] " + json.dumps(_pub(v_), ensure_ascii=False)[:3000])
    PV_ = data.get("pi_prev") or {}
    if PV_.get("new"):                                 # 6.287: černá skříňka – co bylo před restartem Raspberry (jednou)
        print("Raspberry – černá skříňka (před posledním restartem):\n  " + "\n  ".join(PV_.get("x", "").splitlines()[-80:]))
        PV_.pop("new", None)
    print(f"Raspberry: hlášení {datetime.fromtimestamp(P['t'], TZ).strftime('%d. %m. %H:%M')}, verze {P.get('ver')}, "
          f"Tapo {int(P.get('ntapo') or 0)}, prostředník {'ano' if P.get('rl') else 'ne'}, "
          f"{'světla obstarává ✓' if pi_active(data) else 'světla zatím ne'}{', chybí ' + P['miss'] if P.get('miss') else ''}, "
          f"běží {int((P.get('up') or 0) // 3600)} h, data dnes {mb((P.get('rx') or 0) + (P.get('tx') or 0))}, "
          f"od {P.get('pk')} {mb((P.get('prx') or 0) + (P.get('ptx') or 0))}, CPU {P.get('temp')} °C, "
          f"spuštění hlídače {int(P.get('ok') or 0)}× ok / {int(P.get('fail') or 0)}× chyba")


def geo_poll(data, st, now, topic, cfg):
    """6.102 (Petr: poloha telefonu – „můžeme ji využít na potvrzení reálné nepřítomnosti; plán z ní dělat nemůžeme (když
    už budu pryč, je pozdě), ale při příjezdu můžu dostat okamžitý pokyn; stará pravidla nerušit, kdyby lokace chybovala“).
    Telefon (aplikace Automate, okruh kolem chaty) pošle do ntfy <topic>-geo „prijezd“ / „odjezd“ (a spustí hlídač).
    Příjezd: za tmy hned světlo na příchod (zhasne po svetla_vitani_po_min + 5 min), zpráva „🏠 Přijíždíš“ s tím, co
    udělat, zdání přítomnosti stop. Odjezd: zapíše se (potvrzení nepřítomnosti). Kalendář dál platí jako záloha."""
    try:
        lines = urllib.request.urlopen(f"https://ntfy.sh/{topic}-geo/json?poll=1&since=12h", timeout=15).read().decode().splitlines()
    except Exception as e:
        print("Poloha telefonu (ntfy):", e)
        return
    g = st.setdefault("geo", {})
    # 6.192 (Chata poloha 1.2): hlášení „zije|stáří polohy min|hlídání|cesta“ (jednou za hodinu) a „cesta“ (režim cesty)
    # v tématu -geohb (Flip ho neodebírá) → data["geo_hb"] pro značku 📍 v obrázku
    try:
        hb_ = urllib.request.urlopen(f"https://ntfy.sh/{topic}-geohb/json?poll=1&since=24h", timeout=15).read().decode().splitlines()
        gh_ = dict(data.get("geo_hb") or {})
        for ln in hb_:
            try:
                m = json.loads(ln)
            except ValueError:
                continue
            if m.get("event") != "message":
                continue
            txt_, t_ = str(m.get("message") or ""), int(m.get("time") or 0)
            if txt_.startswith("zije") and t_ >= int(gh_.get("t") or 0):
                f_ = (txt_.split("|") + ["", "", "", "", ""])[1:5]
                gh_.update(t=t_, age=int(f_[0]) if f_[0].lstrip("-").isdigit() else None, on=f_[1] == "1", trip=f_[2] == "1")
                # 6.480 (Chata poloha 1.4): „v okruhu 1/0“ z polohy zjištěné při hlášení → st["geo"]["pos"] (geo_known)
                if f_[3] in ("0", "1") and gh_.get("age") is not None and gh_["age"] >= 0:
                    st.setdefault("geo", {})["pos"] = {"in": int(f_[3]), "t": t_ - gh_["age"] * 60}
                    gh_["in"] = int(f_[3])
            elif txt_.startswith("cesta") and t_ >= int(gh_.get("cesta") or 0):
                gh_["cesta"] = t_
        if gh_:
            data["geo_hb"] = gh_
            print(f"Chata poloha: hlášení {datetime.fromtimestamp(gh_['t'], TZ).strftime('%d. %m. %H:%M') if gh_.get('t') else '–'}, poloha stará {gh_.get('age')} min, hlídání {'ano' if gh_.get('on') else 'ne'}"
                  + (f", režim cesty od {datetime.fromtimestamp(gh_['cesta'], TZ).strftime('%H:%M')}" if gh_.get("cesta") else ""))
    except Exception as e:
        print("Chata poloha – hlášení (ntfy):", e)
    pi_poll(data, topic)
    for ln in lines:
        try:
            m = json.loads(ln)
        except ValueError:
            continue
        if m.get("event") != "message" or int(m.get("time") or 0) <= int(g.get("t") or 0):
            continue
        ev = "prijezd" if "prij" in str(m.get("message") or "").lower() else "odjezd" if "odj" in str(m.get("message") or "").lower() else None
        if not ev:
            if "test" in str(m.get("message") or "").lower():     # 6.161: zkouška z aplikace Chata poloha – jen ověření spojení
                print(f"Poloha telefonu: TEST v {datetime.fromtimestamp(int(m['time']), TZ).strftime('%H:%M')} (doma / pryč se nemění)")
            continue
        t = int(m["time"])
        g.update(ev=ev, t=t)
        L = data.setdefault("geo_log", [])
        L.append([t, ev])
        data["geo_log"] = L[-60:]
        print(f"Poloha telefonu: {ev} v {datetime.fromtimestamp(t, TZ).strftime('%H:%M')}")
        if ev != "prijezd" or time.time() - t > 30 * 60:
            continue
        # příjezd: světlo hned (za tmy) – 6.205: když běží Raspberry, rozsvítí ho samo hned po zprávě z telefonu
        if pi_active(data):
            print("Poloha telefonu: příjezd → světlo rozsvítí Raspberry")
        elif str(cfg.get("svetla_vitani") or "").strip().lower() in ("zapnuto", "ano", "1", "on"):
            r_, z_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
            if z_ and now >= z_ or r_ and now < r_:
                Lt = lights_by(data, str(cfg.get("svetla_vitani_svetlo") or "terasa").split(","))
                if Lt:
                    ip, nm = str(Lt[0]["ip"]), str(Lt[0].get("n") or Lt[0]["ip"]).replace(" (TP)", "")
                    ok_ = light_cmd(data, topic, str(Lt[0].get("n") or ""), ip, True, "vítání – příjezd (poloha)")
                    vs = st.setdefault("vitani", {})
                    _, b_ = away_bounds(now)
                    po = float(cfg.get("svetla_vitani_po_min") or 20) + 5
                    off_ = min(time.time() + 3600, max(time.time() + po * 60, (b_.timestamp() if b_ else 0) + po * 60))   # 6.213
                    vs.update(ip=ip, nm=nm, raw=str(Lt[0].get("n") or ""), off_at=int(off_), b=int(b_.timestamp()) if b_ else vs.get("b"))
                    psim_log(data, nm, ok_, po * 60, None, ip)
                    print(f"Poloha telefonu: příjezd → {nm} rozsvíceno" + (f" – {gw_name(cfg)} potvrdil ✓" if ok_ else " (bez potvrzení – i přes ntfy)"))
        st["geo_msg"] = t                                  # 7.09: zprávu „Přijíždíš“ pošle build_todo – až z přepočítaných rad


def presence_sim(data, st, now, topic, cfg):
    """6.97 (Petr: „když jsem podle plánu pryč a je po západu, rozsvítí se 4× za hodinu na 90 s – hodina rozdělená na čtvrtiny,
    v každé čtvrtině v náhodnou dobu; dojem, že je někdo doma“): zdání přítomnosti se světly Tapo (L900). V každé čtvrthodině
    se vylosuje okamžik; první běh hlídače po něm rozsvítí náhodně jedno ze světel ze seznamu, probudí Flip, za 90 s zhasne.
    Světla se hledají podle názvu (svetla_simulace_svetla), IP bere z posledních dat Flipu."""
    import random
    psim_verify(data)
    if str(cfg.get("svetla_simulace") or "").strip().lower() not in ("zapnuto", "ano", "1", "on"):
        return
    ps = st.setdefault("psim", {})
    names = [x.strip().lower() for x in str(cfg.get("svetla_simulace_svetla") or "pokoj").split(",") if x.strip()]
    lts = lights_by(data, names)
    rise_, set_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
    # 6.101 (Petr: „platí mezi západem a východem, ale jen večer – ráno zloděje nepředpokládám“): od západu do půlnoci
    after_set = set_ is not None and now >= set_
    # 6.99 (Petr: „když odcházím, tu dobu simulovat nemusíme – byl jsem tam; až hodinu po odchodu“; cesta = jsem pryč –
    # úseky pryč z kalendáře už hodinu cesty tam i zpět obsahují): první hodinu úseku pryč (od odchodu) nic
    a_, b_ = away_bounds(now)                  # 6.480: pryč podle polohy, jinak kalendáře (away_list)
    od_ = float(cfg.get("svetla_simulace_od_h") or 1)
    # 6.101: posledních ~15 min před příchodem nic – svítí vítání (terasa)
    vit_ = 0                                   # 6.205: vítání už není podle času (podle příjezdu) → bez mezery před příchodem
    # 6.102: poloha telefonu potvrzuje nepřítomnost – po „příjezdu“ (do 12 h, dokud nepřijde „odjezd“) nic; odjezd podle
    # polohy (později než podle plánu) posune začátek
    g_ = st.get("geo") or {}
    geo_odj = a_ is not None and g_.get("ev") == "odjezd" and a_.timestamp() - 6 * 3600 < (g_.get("t") or 0) < now.timestamp()
    if geo_odj:
        # 6.165 (Petr: „když odjedu – teď to víme reálně – prvních 15 min nic a pak spustit“): skutečný odjezd z telefonu
        # (i o něco dřív, než říká plán) → simulace začne svetla_simulace_po_odjezdu_min po něm (bez polohy dál od_h po plánu)
        a_ = datetime.fromtimestamp(g_["t"], TZ)
        od_ = float(cfg.get("svetla_simulace_po_odjezdu_min") or 15) / 60
    active = (a_ is not None and after_set and (now - a_).total_seconds() >= od_ * 3600
              and (now - b_).total_seconds() < -vit_ * 60)
    if ps.get("on_ip"):                       # pojistka: zhasnout, co jsme rozsvítili (kdyby předchozí běh nedoběhl)
        light_cmd(data, topic, ps.get("on_raw"), ps["on_ip"], False, "zdání přítomnosti – zhasnout")
        ps.pop("on_ip", None)
    data["psim_st"] = {"t": int(now.timestamp()), "active": bool(active), "away": a_ is not None, "geo": g_ or None,
                       "from": int((a_ + timedelta(hours=od_)).timestamp()) if a_ is not None else None,
                       "a": int(a_.timestamp()) if a_ is not None else None,
                       "lights": [str(p.get("n") or "").replace(" (TP)", "") for p in lts]}
    if False and vit_ and b_ is not None:      # 6.205: vítání podle příjezdu (poloha), ne podle času
        r2_, z2_ = sun_times(cfg["sirka"], cfg["delka"], b_.date())
        if z2_ and b_ >= z2_ or r2_ and b_ < r2_:
            data["psim_st"]["vit"] = int(b_.timestamp() - (vit_ - 5) * 60)
    if pi_active(data):
        # 6.204: světla zapíná Raspberry přesně na čas podle rozvrhu (pi_sched); tady jen stav pro web
        if active:
            print("Zdání přítomnosti: obstará Raspberry na chatě")
        return
    if not active or not lts:
        if is_away(cfg, PLAN, now) and after_set and not lts:
            print(f"Zdání přítomnosti: žádné světlo z „{', '.join(names)}“ v datech Flipu")
        return
    q = now.replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
    qk = int(q.timestamp())
    if ps.get("q") != qk:
        # 6.103 (Petr: „18:31 chodba, 18:33 terasa – v jedné čtvrthodině?“ – byly to dvě čtvrthodiny, ale 2 min po sobě):
        # od předchozího rozsvícení aspoň 5 min
        lo_ = max(qk, int(ps.get("last") or 0) + 5 * 60)
        ps.update(q=qk, at=random.randint(lo_, max(lo_, qk + 15 * 60 - 150)), done=0)
    data["psim_st"]["at"] = ps["at"] if not ps.get("done") else None
    if ps.get("done") or now.timestamp() < ps["at"]:
        print(f"Zdání přítomnosti: tahle čtvrthodina {'hotová' if ps.get('done') else 'rozsvítí ~' + datetime.fromtimestamp(ps['at'], TZ).strftime('%H:%M')}")
        return
    p = random.choice(lts)
    ip, nm, raw = str(p["ip"]), str(p.get("n") or p["ip"]).replace(" (TP)", ""), str(p.get("n") or "")
    ps.update(done=1, on_ip=ip, on_raw=raw)
    t0 = time.time()
    dur_ = int(cfg.get("svetla_simulace_s") or 90)
    # 6.165 (Petr: „červené křížky – nevím, co je pravda“): přes prostředníka povel hned a Brána hned potvrdí skutečný stav;
    # bez prostředníka postaru (ntfy + probuzení Flipu, ověří se z dat dalšího běhu)
    ok_on = relay_light(data, raw, True)
    if ok_on is None:
        send_cmd(topic, raw or ip, True, "zdání přítomnosti")
        wake_flip(topic, 0)
    time.sleep(max(0, dur_ - (time.time() - t0)))
    ok_off = relay_light(data, raw, False) if ok_on is not None else None
    if ok_on is None or ok_off is False:
        send_cmd(topic, raw or ip, False, "zdání přítomnosti – zhasnout")
        wake_flip(topic, 0)
    ps.pop("on_ip", None); ps.pop("on_raw", None)
    ps["last"] = int(t0)
    psim_log(data, nm, ok_on, dur_, t0, ip)
    print(f"Zdání přítomnosti: {nm} rozsvíceno v {datetime.fromtimestamp(t0, TZ).strftime('%H:%M:%S')} na {dur_} s"
          + ("" if ok_on is None else f" – {gw_name(cfg)} potvrdil ✓" if ok_on else f" – {gw_name(cfg)} NEPOTVRDIL ✗") + ("" if ok_off is not False else " (zhasnutí nepotvrzeno – posláno i přes ntfy)"))


def dur(sec):
    m = int(sec // 60)
    return f"{m // 60}:{m % 60:02d} h" if m >= 60 else f"{m} min"     # 5.151: hod:min


def river_auto(v, st, now, topic, cfg, rise, set_, data, inv=None):
    """Automatické nabíjení River přebytkem ze slunce přes zásuvku za měničem."""
    ip = str(cfg.get("river_auto_ip") or "").strip()
    if not cfg.get("river_auto") or not ip:
        if st.get("ra_on"):              # automatika vypnutá v nastavení → zásuvku vypnout
            send_cmd(topic, ip or "157", False, "automatika vypnuta")
            st["ra_on"] = False
        data["river_auto"] = None
        return
    # 4.86: zásuvka vypnutá vypínačem (zima – nic k nabíjení) → automatika čeká a nic neposílá; jakmile se zásuvka
    # zase objeví (vypínač zapnutý), automatika běží sama dál – nic se nemusí přepínat v nastavení
    inv_ = data.get("inverter") or {}
    if inv_ and now.timestamp() - inv_.get("t", 0) < 1800:
        pp = next((p for p in inv_.get("tp") or [] if str(p.get("ip")) == ip), None)
        seen = pp is not None and not pp.get("off") and not pp.get("gone") and pp.get("err") is None
        if not seen:
            st["ra_gone_n"] = st.get("ra_gone_n", 0) + 1
            if st["ra_gone_n"] >= 3:
                st["ra_paused"], st["ra_on"] = True, False
        else:
            st["ra_gone_n"] = 0
            if st.get("ra_paused"):
                st["ra_paused"] = False
                log("ev", f"Zásuvka ({ip}) zase zapnutá – nabíjení River ze soláru znovu automaticky")
                pass                                              # 5.95: jen do Deníku
        if st.get("ra_paused"):
            data["river_auto"] = {"on": False, "paused": True, "reason": f"zásuvka ({ip}) vypnutá vypínačem – zapne se sama, až bude vidět"}
            return
    bv, pv = v.get("bat_v"), v.get("pv_w")
    status = int(v["status"]) if v.get("status") is not None else None
    stale = v.get("age_min") is None or v["age_min"] > cfg["regulator_offline_min"]
    on = bool(st.get("ra_on"))
    reason = None
    day = rise and set_ and rise <= now <= set_ - timedelta(minutes=30)
    # zapínat jen do 2 h před západem (ať to nevypne hned kvůli slábnoucímu slunci) a ne hned po vypnutí
    early = rise and set_ and rise + timedelta(minutes=60) <= now <= set_ - timedelta(minutes=120)
    # pauza po vypnutí: 20 min, po každém neúspěšném pokusu (baterie se vybíjela) dvojnásobek, max 120 min
    pause = min(120, 20 * 2 ** st.get("ra_fail", 0)) * 60
    cooldown = now.timestamp() - st.get("ra_off_ts", 0) < pause - 30
    # nabíjecí napětí Boostu s teplotní kompenzací (−18 mV/°C pro 12V baterii, vztaženo k 25 °C)
    bt = v.get("bat_t")
    boost_v = (cfg.get("boost_V") or 14.4) + (max(-0.3, min(0.3, (25 - bt) * 0.018)) if bt is not None else 0)
    if stale or bv is None or pv is None:
        if on:
            on, reason = False, "regulátor neposílá data"
    elif not on:
        # Ve Float regulátor škrtí panely na aktuální potřebu → výkon panelů tu nic neříká;
        # skutečný přebytek se ukáže až po zapnutí (a když nestačí, vypne se níž kvůli „panely jen … W“).
        st["ra_fl"] = st.get("ra_fl", 0) + 1 if status == 1 else 0
        # Boost – fáze stálého napětí: dokud regulátor drží nabíjecí napětí, baterie dostává plnou dávku
        # a River jede jen z toho, co by jinak propadlo.
        st["ra_bh"] = st.get("ra_bh", 0) + 1 if (cfg.get("river_auto_boost") and status == 2 and bv >= boost_v - 0.08) else 0
        if early and not cooldown and st["ra_fl"] >= 1 and bv >= (cfg["river_auto_v_off"] or 0) + 0.3:
            on, reason = True, f"baterie plná (Float), panely {fmt(pv)} W (přiškrcené)"
        elif early and not cooldown and st["ra_bh"] >= 1:
            on, reason = True, f"regulátor drží nabíjecí napětí {fmt(bv, 2)} V (Boost), panely {fmt(pv)} W"
    else:
        # Priorita je solární baterie: jakmile napětí spadne z Float (~13,6 V) pod hranici, baterie
        # se vybíjí → vypnout hned. Výkon panelů se posuzuje až z měření pořízeného po přepnutí zásuvky
        # (Flip povel provede do 10 min) – jedno slabé měření stačí.
        reading_ts = now.timestamp() - (v.get("age_min") or 0) * 60
        fresh_after = reading_ts > st.get("ra_since", 0) + 600
        hold = cfg.get("river_auto_v_drzet") or 13.0
        float_v = cfg.get("float_V") or 13.7
        # čistý proud do baterie = proud z regulátoru − odběr měniče (River je za měničem)
        net = None
        if inv and now.timestamp() - inv.get("t", 0) < 1200 and inv.get("mw") is not None and v.get("bat_a") is not None:
            net = v["bat_a"] - (inv["mw"] / 0.88 + (cfg["menic_vlastni_W"] or 0)) / bv
        if status == 2 and not cfg.get("river_auto_boost"):
            # nabíjení River jen ve Float: v Boostu baterie ještě není plná → přednost má ona, i za cenu přebytku
            on, reason = False, "regulátor je v Boostu – baterie ještě není plně nabitá (River jen ve Float)"
        elif net is not None and net < -(cfg.get("odber_z_baterie_A") or 2.0):
            on, reason = False, f"baterie se vybíjí ({fmt(net, 1)} A) – panely na River nestačí"
        elif status == 1 and bv < float_v - 0.4:
            on, reason = False, f"napětí ve Float kleslo na {fmt(bv, 2)} V – baterie se vybíjí"
        elif status == 2 and bv < boost_v - 0.15:
            # V Boostu musí regulátor DRŽET nabíjecí napětí – jen pak baterie bere, kolik potřebuje, a River jede
            # z přebytku, který by regulátor jinak škrtil. Jakmile napětí klesne, panely nestačí na obojí → River pryč,
            # baterie (ještě ne plně nabitá, i když regulátor ukazuje 100 %) má přednost. (Konec Boostu = stav Float.)
            on, reason = False, f"regulátor už nedrží nabíjecí napětí ({fmt(bv, 2)} V) – baterie má přednost"
        elif bv < hold:
            on, reason = False, f"baterie se vybíjí ({fmt(bv, 2)} V)"
        elif bv < (cfg["river_auto_v_off"] or 0):
            on, reason = False, f"napětí kleslo na {fmt(bv, 2)} V"
        elif fresh_after and pv < (cfg["river_auto_pv_off"] or 0):
            on, reason = False, f"panely jen {fmt(pv)} W"
        elif not day:
            on, reason = False, "blíží se západ slunce"
    if on:                          # počítat dobu nabíjení za den
        day_ = data["days"].setdefault(now.strftime("%Y-%m-%d"), {})
        day_["ra_min"] = day_.get("ra_min", 0) + 10
    if reason:
        send_cmd(topic, ip, on, reason)
        ran = f" (běželo {dur(now.timestamp() - st['ra_since'])})" if not on and st.get("ra_since") else ""
        note = f"🔌 River {'ZAP' if on else 'VYP'} – {reason}{ran} · {fmt(bv, 2)} V, {fmt(pv)} W"
        if True:                                          # 5.95: bez notifikací (river_auto_notifikace zrušeno)
            log("auto", note)                   # potichu – jen do Deníku a večerního souhrnu
        st["ra_chk"] = False
        st["ra_since_prev"] = st.get("ra_since", now.timestamp())
        st["ra_on"], st["ra_since"], st["ra_low"] = on, int(now.timestamp()), 0
        if not on:
            st["ra_off_ts"] = int(now.timestamp())
            ran_s = now.timestamp() - st.get("ra_since_prev", now.timestamp())
            if "vybíjí" in reason or "neudrží" in reason or "panely jen" in reason:
                st["ra_fail"] = min(st.get("ra_fail", 0) + 1, 3) if ran_s < 40 * 60 else 0
            else:
                st["ra_fail"] = 0
    elif on and now.timestamp() - st.get("ra_sent", 0) > 3600:
        send_cmd(topic, ip, True, "trvá")       # jednou za hodinu připomenout (kdyby se povel ztratil)
        st["ra_sent"] = int(now.timestamp())
    if reason:
        st["ra_sent"] = int(now.timestamp())
    # ověřit, že zásuvka povel opravdu provedla (brána hlásí stav P100 "on")
    if inv and not reason and st.get("ra_since") and now.timestamp() - st["ra_since"] > 25 * 60 and now.timestamp() - inv["t"] < 1200:
        p = next((x for x in inv.get("tp", []) if x.get("ip") == ip), None)
        real = None if not p else (None if p.get("off") else (bool(p["on"]) if p.get("on") is not None else None))
        if real is not None and real != on and not st.get("ra_chk"):
            log("err", f"Zásuvka .{ip} je {'vypnutá' if on else 'zapnutá'}, ale automatika chce {'ZAP' if on else 'VYP'} – brána povel neprovedla?")
            st["ra_chk"] = True
        elif p and p.get("off") and on and not st.get("ra_chk"):
            log("err", f"Zásuvka .{ip} je nedostupná (bez napájení?) – River se nenabíjí")
            st["ra_chk"] = True
    data["river_auto"] = {"on": on, "since": st.get("ra_since"), "ip": ip, "why": reason or st.get("ra_why"),
                          "off_ts": st.get("ra_off_ts"), "wait": int(st.get("ra_off_ts", 0) + pause) if not on else None}
    if reason:
        st["ra_why"] = reason
        data["river_auto"]["why"] = reason


def note_run(data, now, sg, inv):
    """Záznam o běhu hlídače: [čas, regulátor OK, brána čerstvá, napětí z Victronu]."""
    fresh = bool(inv) and now.timestamp() - inv["t"] < 1800
    runs = data.setdefault("runs", [])
    runs.append([int(now.timestamp()), int(sg), int(fresh), int(bool(fresh and inv.get("v")))])
    cut = now.timestamp() - 3 * 86400
    data["runs"] = [r for r in runs if r[0] >= cut]


def daily_summary(data, v, st, now, topic, cfg, rise, set_):
    """Večerní souhrn: čísla za den + deník (automatika, upozornění, chyby) + jak spolehlivě vše běželo."""
    h = cfg["vecerni_souhrn_hodina"]
    today = now.strftime("%Y-%m-%d")
    if h is None or now.hour < h or st.get("summary_day") == today:
        return
    flush_log(data)
    since = st.get("summary_ts") or int(now.timestamp()) - 86400
    since = max(since, int(now.timestamp()) - 36 * 3600)
    hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    day = data["days"].get(today, {})
    v = v or data.get("last") or {}
    L = []
    # --- čísla ---
    dg = [x for x in st.get("digest") or [] if x["t"] >= since]                 # 5.95: kategorie 3
    full = next((e for e in dg if "(Float)" in e["x"]), None) or \
        next((e for e in data.get("log", []) if e["t"] >= since and e["x"].startswith("🔋 Baterie nabitá")), None)
    L.append(f"☀️ Výroba {fmt(day.get('solar_kwh'), 2)} kWh" + (f" · nabitá (Float) v {hm(full['t'])}" if full else " · do Float nedošla"))
    pts = [p for p in data["points"] if p["t"] >= since and p.get("bat_v")]
    if pts:
        lo = min(pts, key=lambda p: p["bat_v"])
        hi = max(pts, key=lambda p: p["bat_v"])
        hq_ = (data.get("hq") or {}).get("pct")
        L.append(f"🔋 Teď {fmt(v.get('bat_v'), 2)} V ({fmt(v.get('bat_soc'))} %{f', {hq_} #' if hq_ is not None else ''}) · min {fmt(lo['bat_v'], 2)} V v {hm(lo['t'])} · max {fmt(hi['bat_v'], 2)} V")
    elif v.get("bat_v") is not None:
        L.append(f"🔋 Teď {fmt(v.get('bat_v'), 2)} V ({fmt(v.get('bat_soc'))} %)")
    inv = data.get("inverter") or {}
    names = data.get("plug_names", {})
    tp = day.get("tp", {})
    mip = inv.get("mip")
    if mip and tp.get(mip) is not None:
        extra = [f"{names.get(ip, '.' + ip)} {fmt(tp[ip] / 1000, 2)}" for ip in sorted(tp, key=lambda i: -tp[i])
                 if ip != mip and ip not in ips(cfg.get("zasuvky_river")) and ip != str(cfg.get("zasuvka_generator")) and tp[ip] > 20][:3]
        # 6.91 (večerní kontrola 25. 11.: „ze solární baterie 0,05 kWh · z toho Lednice 0,20“ – lednice část dne jela
        # z River): celkem chata = měnič + River, spotřebiče zvlášť (měří se bez ohledu na zdroj)
        rv_ = sum(tp[i] for i in ips(cfg.get("zasuvky_river")) if tp.get(i))
        L.append(f"🏠 Chata {fmt((tp[mip] + rv_) / 1000, 2)} kWh – ze soláru {fmt(tp[mip] / 1000, 2)} · z River {fmt(rv_ / 1000, 2)}")
        if extra:
            L.append(f"   spotřebiče (ze soláru i z River): {', '.join(extra)}")
    else:
        rv = [tp[i] for i in ips(cfg.get("zasuvky_river")) if tp.get(i)]
        if rv and sum(rv) > 20:
            L.append(f"🔌 Z River {fmt(sum(rv) / 1000, 2)} kWh")
    g = tp.get(str(cfg.get("zasuvka_generator") or ""))
    if g and g > 20:
        L.append(f"⛽ Generátor dodal {fmt(g / 1000, 2)} kWh")
    if day.get("ra_min"):
        L.append(f"🔌 Nabíjení River ze slunce celkem {dur(day['ra_min'] * 60)}")
    if day.get("pdn"):                                 # 5.104: výpadky, které Brána obnovila prohledáním sítě
        L.append("🔌 Neodpovídaly (Brána obnovila): " + ", ".join(f"{k} {v}×" for k, v in sorted(day["pdn"].items(), key=lambda x: -x[1])))
    for r in st.get("_rivers") or []:
        L.append(f"🔋 {r['name']}: {fmt(r.get('soc'))} %")
    ft = forecast_text(st.get("_forecast"))
    if ft:
        L.append(f"🌙 {ft}")
    cc = data.get("cons_cmp") or {}                    # 5.22: spotřeba chaty proti obvyklé
    if cc.get("now_wh") is not None:
        pc = lambda a, b: f" ({'+' if a >= b else '−'}{fmt(abs(a / b - 1) * 100, 0)} %)" if b else ""
        L.append(f"🏠 Chata dnes {fmt(cc['now_wh'] / 1000, 2)} kWh" + (f", obvykle do teď {fmt(cc['typ_wh'] / 1000, 2)}{pc(cc['now_wh'], cc['typ_wh'])}" if cc.get("typ_wh") else "")
                 + (f" · minulá noc {fmt(cc['night_wh'] / 1000, 2)} kWh, obvykle {fmt(cc['night_typ_wh'] / 1000, 2)}{pc(cc['night_wh'], cc['night_typ_wh'])}"
                    if cc.get("night_wh") is not None and cc.get("night_typ_wh") else ""))
    if day.get("on") is not None:
        L.append(f"💡 Světla, kamery, wifi dnes mezi 0 a 5 h ~{fmt(day['on'])} W")
    wxo = data.get("wxo") or {}
    ol = wxo.get("ol") or {}
    od = ol.get("days") or []
    if len(od) > 1:
        t = od[1]
        line = f"🌤 Zítra {t['txt'] or ''} ~{fmt(t['kwh'], 1)} kWh"
        if ol.get("mode") == "zima":
            line += f" · solární baterie zítra ráno ~{fmt(t.get('mvm'), 2)} V"
        else:
            if od[0].get("mv") is not None:
                line += f" · zítra ráno ~{fmt(od[0]['mv'], 2)} V"
            if t.get("mv") is not None:
                line += f" · pozítří ráno ~{fmt(t['mv'], 2)} V"
        L.append(line)
    if wxo.get("acc_med") is not None:
        L.append(f"🎯 Předpověď výroby: odchylka obvykle ±{wxo['acc_med']} % (posledních {len(wxo.get('acc') or [])} dní)")
    # --- 5.95: k pozornosti (kategorie 3) a co právě trvá (kategorie 1 a 2) ---
    al_ = st.get("al") or {}
    if al_:
        L.append("")
        L.append("🚨 Trvá:")
        for k_, e_ in al_.items():
            L.append(f"• {e_.get('title', k_)} (od {hm(e_['t0'])}{', řešíš' if e_.get('ack') else ''})")
    dgx = [x for x in dg if "(Float)" not in x["x"]]
    if dgx:
        L.append("")
        L.append("👀 K pozornosti:")
        for x in dgx[-12:]:
            L.append(f"• {x['x']}" + (f" – {x['m']}" if x.get("m") else ""))
    # --- deník ---
    ev = [e for e in data.get("log", []) if e.get("t2", e["t"]) >= since and not e["x"].startswith("(do souhrnu)")]
    errs = [e for e in ev if e["k"] == "err"]
    rest = [e for e in ev if e["k"] != "err"]
    L.append("")
    if rest:
        L.append("Deník:")
        for e in rest[-20:]:
            L.append(f"{hm(e['t'])} {e['x']}")
        if len(rest) > 20:
            L.insert(len(L) - 20, f"(+ {len(rest) - 20} starších)")
    else:
        L.append("Deník: klid, nic se nedělo.")
    if errs:
        L.append("")
        L.append("⚠️ Chyby:")
        for e in errs[-10:]:
            n = e.get("n", 1)
            when = f"{hm(e['t'])}–{hm(e['t2'])}, {n}×" if n > 1 else hm(e["t"])
            L.append(f"{when}: {e['x']}")
    # --- spolehlivost ---
    runs = [r for r in data.get("runs", []) if r[0] >= since]
    if runs:
        exp = max(1, round((now.timestamp() - since) / 600))
        gap = max([b[0] - a[0] for a, b in zip(runs, runs[1:])] + [0]) / 60
        sg = sum(r[1] for r in runs) * 100 // len(runs)
        gw = sum(r[2] for r in runs) * 100 // len(runs)
        vi = sum(r[3] for r in runs) * 100 // len(runs)
        L.append("")
        L.append(f"Provoz: hlídač {len(runs)}/{exp} běhů" + (f" (nejdelší pauza {gap:.0f} min)" if gap > 30 else "")
                 + f" · regulátor {sg} % · brána {gw} % · Victron {vi} %")
    if rise:
        L.append(f"Slunce zítra cca {rise.strftime('%H:%M')}–{set_.strftime('%H:%M')}")
    ne = len(errs)
    title = "📊 Chata – souhrn dne" + (f" · ⚠️ {ne} {'chyba' if ne == 1 else 'chyby' if ne < 5 else 'chyb'}" if errs else " · bez chyb")
    msg = "\n".join(L)
    if len(msg.encode()) > 3900:
        msg = msg.encode()[:3900].decode(errors="ignore") + "…"
    ntfy(topic, title, msg, 3 if errs else 2, "bar_chart")
    st["summary_day"] = today
    st["summary_ts"] = int(now.timestamp())
    st["digest"] = [x for x in st.get("digest") or [] if x["t"] > now.timestamp()]


def watch_publish(data, v, st, now, topic, cfg):
    """Krátké shrnutí pro hodinky (Wear OS dlaždice + komplikace) do ntfy <topic>-hodinky."""
    bv = v.get("bat_v")
    if bv is None:
        return
    # 6.475: stav podle napětí z jednoho místa (bat_state – jako upozornění a aplikace, i s „drží do“)
    lvl = {"off": 2, "crit": 2, "warn": 1}.get((data.get("bat") or {}).get("lvl")
                                                or bat_state(bv, dict(st), cfg, cabin_on_river(data, cfg, now, st))["lvl"], 0)
    inv = data.get("inverter") or {}
    fresh = inv and now.timestamp() - inv.get("t", 0) < 1800
    stc = int(v["status"]) if v.get("status") is not None else -1
    # Boost pod ~14,1 V = nabíjí plným proudem; nad = dobíjí (napětí drží, proud klesá – „100 %“ podle regulátoru, ale ještě ne plná)
    st_txt = {1: "nabito", 2: "dobíjí" if bv >= 14.1 else "nabíjí", 3: "vyrovnává", 0: "nenabíjí"}.get(stc, "")
    st_txt = f"solár · {st_txt}" if st_txt else "solár"   # 6.34: v aplikaci hodinek je pak jasné, že první řádky jsou solární baterie
    f = data.get("forecast")
    fc = ""
    if f and f.get("until"):
        if f.get("t_off"):
            fc, lvl = f"🌙 {do_rana(f['until'], now)} NEVYDRŽÍ", max(lvl, 2)
        elif f.get("t_crit"):
            fc, lvl = f"🌙 {do_rana(f['until'], now)} nevydrží (pod 12 V ~{datetime.fromtimestamp(f['t_crit'], TZ).strftime('%H:%M')})", max(lvl, 2)
        else:
            fc = f"🌙 {rel_day(f['until'], now)} ráno ~{fmt(f.get('v_until'), 1)} V ✓"
    else:
        preds = ((data.get("wxo") or {}).get("preds") or [])
        t = next((p for p in preds if p["d"] == (now.date() + timedelta(days=1)).isoformat()), None)
        if t:
            fc = f"zítra {t.get('txt') or ''} ~{fmt(t['kwh'], 1)} kWh".replace("  ", " ")
    rs = data.get("river_sup")
    if rs and rs.get("plug"):          # bez EcoFlow: jen ze zásuvky na výstupu River (% a výdrž neznáme)
        t0 = datetime.fromtimestamp(rs["t0"], TZ)
        od = t0.strftime("%H:%M") if t0.date() == now.date() else f"{rel_day(rs['t0'], now)} {t0.strftime('%H:%M')}"
        fc = f"🔋 {rs['name']} · {rs['now']} W\nod {od} · {fmt(rs['wh'] / 1000, 2)} kWh"
    rv_ok = rs.get("ok_m") if rs else None                # 6.547: „do rána“ stejně jako v aplikaci (rv_lvl) – dřív vlastní ráno
    if rs and not rs.get("plug"):
        # 6.34 (Petr: aplikace hodinek po ťuknutí „není uspořádaná, aby dávala smysl“): River jako jeden blok stejnými slovy
        # jako web a okno hodinek – výdrž slovy, do kdy, odběr chaty (samostatný řádek „🏠 odběr“ se pak neposílá)
        m_ = max(0, round(rs["h"] * 60))
        dur_ = f"{m_ // 60} h {m_ % 60} min" if m_ >= 60 and m_ % 60 else f"{m_ // 60} h" if m_ >= 60 else f"{m_} min"
        u_ = datetime.fromtimestamp(rs["until"], TZ)
        fc = (f"🔋 {rv_short(rs['name'])} {rs['soc']} % · vydrží {dur_}\n"
              f"do {rel_day(rs['until'], now)} {u_.strftime('%H:%M')}{'' if rv_ok is None else ' ✓' if rv_ok else ' ✗'}")
        if rs.get("now") is not None:
            t0_ = datetime.fromtimestamp(rs["t0"], TZ) if rs.get("t0") else None
            od_ = "" if not t0_ else f" · od {t0_.strftime('%H:%M') if t0_.date() == now.date() else rel_day(rs['t0'], now) + ' ' + t0_.strftime('%H:%M')}"
            fc += f"\n🏠 {rs['now']} W{od_}" + (f" · {fmt(rs['wh'] / 1000, 2)} kWh" if rs.get("wh") is not None else "")
        if rs["soc"] <= (cfg["river_vymenit_pod"] or 15):
            lvl = max(lvl, 1)
    hq = data.get("hq") or {}               # nabití # (z Ah): hodinky 1.7+ ho ukazují jako samostatný výrazný řádek
    body = {"t": int(now.timestamp()), "v": round(bv, 2), "soc": None if hq.get("pct") is not None else v.get("bat_soc"),
            "pv": round(v["pv_w"]) if v.get("pv_w") is not None else None,
            "w": (None if rs and not rs.get("plug") else   # 6.34: na River je odběr v bloku River (fc)
                  round((inv.get("mw") or 0) + (inv.get("rw") or 0)) if fresh and (inv.get("mw") is not None or inv.get("rw") is not None) else None),   # celá chata: solár + River
            "st": st_txt, "fc": fc, "lvl": lvl, "day": v.get("day_kwh"), "hq": hq.get("pct"),
            "ra": bool((data.get("river_auto") or {}).get("on")), "vmin": cfg["odpojeni_V"] or 11.6,
            "lat": cfg["sirka"], "lon": cfg["delka"],
            "pk": (data.get("cool") or {}).get("T_now"),        # 6.15: teplota v pokoji (jen čerstvá, do 30 min) – komplikace teploty ji ukáže menší
            "ven": (data.get("cool") or {}).get("out_meas"),    # 6.16: venku u chaty z teploměru OUTDOOR (jen čerstvé, do 30 min)
            "rl": ({"u": (data.get("rl") or {})["u"], "k": hmac.new(str((data.get("rl") or {})["k"]).encode(), b"watch", hashlib.sha256).hexdigest()[:40]}
                   if (data.get("rl") or {}).get("u") and (data.get("rl") or {}).get("k") else None),    # 6.413: povely světel z hodinek přes prostředníka (klíč jen pro /cmd)
            "rv": ({"s": rs.get("soc"), "h": rs.get("h"), "w": rs["w"], "u": rs.get("until"), "n": rs["name"],
                    "now": rs.get("now"), "t0": rs.get("t0"), "wh": rs.get("wh"), "ok": rv_ok} if rs else None)}           # poloha chaty – hodinky z ní počítají východ / západ slunce
    print(f"Hodinky: venku (OUTDOOR) {body['ven']}, pokoj {body['pk']}; stav „{body['st']}“, blok: {body['fc']!r}")   # 6.17: kontrola, co jde do komplikace teploty
    try:
        req = urllib.request.Request(f"https://ntfy.sh/{topic}-hodinky", data=json.dumps(body).encode(),
                                     headers={"Title": "chata", "Priority": "1"}, method="POST")
        urllib.request.urlopen(req, timeout=15).read()
    except Exception as e:
        print("Hodinky (ntfy):", e)


def overload_check(v, st, now, topic, cfg, data, rise, set_):
    """Přes den: odběr za měničem je větší, než panely dají → čistý proud do baterie je záporný."""
    if not cfg.get("odber_hlidat") or not rise or not (rise + timedelta(minutes=30) <= now <= set_):
        return
    inv = data.get("inverter") or {}
    bv, ba = v.get("bat_v"), v.get("bat_a")
    if not inv or now.timestamp() - inv.get("t", 0) > 1200 or inv.get("mw") is None or not bv or ba is None:
        return
    load_a = (inv["mw"] / 0.88 + (cfg["menic_vlastni_W"] or 0)) / bv
    net = ba - load_a
    data["net_a"] = round(net, 1)
    # běžný odběr teď = lednice (měřená) + obvyklé světla/kamery/wifi (noční medián) → „navíc“ je to ostatní
    fr = next((p for p in inv.get("tp", []) if p.get("ip") == str(cfg.get("zasuvka_lednice") or "").strip()), None)
    ons = sorted(d["on"] for k, d in sorted(data.get("days", {}).items())[-8:] if d.get("on") is not None)
    # 3.22: když zásuvka lednice nepošle hodnotu, počítat s lednicí naplno (běžící kompresor) – ne s 0 W.
    # Dřív se chybějící lednice brala jako 0 W a kompresor (~55 W) se hlásil jako odběr navíc.
    fr_ok = fr and fr.get("w") is not None and not fr.get("err") and not fr.get("off")
    fr_w = fr["w"] if fr_ok else (cfg.get("lednice_max_W") or 80)
    base = ons[len(ons) // 2] if ons else 10
    normal = fr_w + base
    extra = inv["mw"] - normal
    data["extra_w"] = round(extra)
    lim = cfg.get("odber_z_baterie_A") or 2.0
    navic_min = cfg.get("odber_navic_W") or 40
    # nabíjení River ze soláru (zásuvka 8 za měničem, NEMĚŘÍ) – když je zapnutá nebo ji automatika právě vypnula
    # (Flip povel provede až při dalším měření), je „navíc“ nejspíš ona → automatika to řeší sama, nepoplašit
    rip = str(cfg.get("river_auto_ip") or "").strip()
    rp = next((p for p in inv.get("tp", []) if str(p.get("ip")) == rip), None)
    river_on = bool(st.get("ra_on")) or bool(rp and rp.get("on") == 1 and not rp.get("off"))
    just_off = now.timestamp() - st.get("ra_off_ts", 0) < 20 * 60
    # potvrzení průměrem za ~10 min (z počítadel zásuvek): krátká špička v jednom měření sama nestačí;
    # velký odběr (≥ 300 W) se hlásí hned
    avg = inv.get("avg") or {}
    m_avg = avg.get(str(cfg.get("zasuvka_menic") or inv.get("mip") or ""))
    f_avg = avg.get(str(cfg.get("zasuvka_lednice") or "").strip())
    extra_avg = (m_avg - (f_avg if f_avg is not None else fr_w) - base) if m_avg is not None else None
    data["extra_avg_w"] = round(extra_avg) if extra_avg is not None else None
    sustained = extra_avg is None or extra_avg >= navic_min
    hit = net < -lim and extra >= navic_min and (extra >= 300 or sustained) \
        and not ((river_on or just_off) and cfg.get("river_auto"))
    if net < -lim and extra >= navic_min and not hit and extra_avg is not None:
        log("ev", f"Krátká špička za měničem {fmt(inv['mw'])} W (průměr za {inv.get('avg_dt', 0) // 60} min jen {fmt(m_avg)} W) – bez upozornění")
    fr_txt = f"lednice {fmt(fr_w)} W" if fr_ok else f"lednice neměřená – počítám ~{fmt(fr_w)} W"
    mip = str(cfg.get("zasuvka_menic") or inv.get("mip") or "")
    skip = {mip, rip, str(cfg.get("zasuvka_lednice") or "")} | set(ips(cfg.get("zasuvky_river")))
    import re as _re
    others = [f"{_re.sub(r'^\s*(\([^)]*\)\s*)+', '', str(p.get('n') or p.get('ip')))} {fmt(p['w'])} W"
              for p in inv.get("tp", []) if str(p.get("ip")) not in skip and (p.get("w") or 0) >= 3]
    mp_ = next((p for p in inv.get("tp", []) if str(p.get("ip")) == mip), {})
    src = (f"\nZásuvka 220 V: „{mp_.get('n')}“ (IP .{mp_.get('a') or mp_.get('ip')}"
           + (f", zařízení …{mp_['d']}" if mp_.get("d") else "") + f") hlásila {fmt(mp_.get('w'))} W.") if mp_ else ""
    hint = src
    if river_on and not cfg.get("river_auto"):
        hint += "\nZásuvka nabíjení River je zapnutá (neměří) – nejspíš je to ona."
    elif rp and rp.get("on") == 1:
        hint += "\nZásuvka nabíjení River je zapnutá (neměří)."
    if hit:
        log("ev", f"Odběr navíc: měnič {fmt(inv['mw'])} W = {fr_txt} + běžně {fmt(base)} W + navíc {fmt(extra)} W (baterie {fmt(net, 1)} A)")
    if hit and st.get("ovl_day") != now.strftime("%Y-%m-%d"):      # 5.95: jen do souhrnu, 1× za den
        st["ovl_day"] = now.strftime("%Y-%m-%d")
        digest(st, f"⚡ Odběr navíc ~{fmt(extra)} W ({now.strftime('%H:%M')})",
             f"Za měničem teď {fmt(inv['mw'])} W = {fr_txt} + světla/kamery/wifi běžně ~{fmt(base)} W + navíc ~{fmt(extra)} W "
             f"(nabíjení zařízení?). Panely dají {fmt(v.get('pv_w'))} W, baterie se vybíjí ~{fmt(-net, 1)} A ({fmt(bv, 2)} V).\n"
             f"Měřené zásuvky teď: {', '.join(others) if others else 'nic dalšího nebere'} (měřeno {datetime.fromtimestamp(inv['t'], TZ).strftime('%H:%M')})."
             + (f"\nPrůměr za posledních {inv.get('avg_dt', 0) // 60} min: za měničem {fmt(m_avg)} W, navíc ~{fmt(extra_avg)} W." if extra_avg is not None else "")
             + hint)
        st["ovl_ts"] = int(now.timestamp())


def fuse_check(v, st, now, topic, cfg):
    """Nabíjecí proud blízko pojistky mezi regulátorem a baterií."""
    a = v.get("bat_a")
    fuse = cfg.get("pojistka_A") or 30
    lim = fuse * 1.1                       # okamžité varování nad 110 % (pojistka snese 100 % trvale, pálí až ~135 %)
    if a is None:
        return
    day = now.strftime("%Y-%m-%d")
    on_ = "fuse" in (st.get("al") or {})
    alarm(st, topic, "fuse", a >= lim or (on_ and a >= fuse), f"⚡ Odpoj hned jeden panel – nabíjecí proud je {fmt(a, 1)} A",
          f"Pojistka má {fmt(fuse)} A a mohla by se spálit. Panely teď dávají {fmt(v.get('pv_w'))} W. Platí, když jsou zapojené dva panely.", 5, "warning,zap",
          ok_title="✓ Nabíjecí proud zase pod pojistkou")
    st["fuse_day"] = day


def track_soc(data, st, v, now, cfg, inv, mode):
    """Vlastní odhad stavu nabití: počítání Ah (nabíjení − odběr), v noci zpřesnění podle napětí, Float = 100 %."""
    cap = eff_cap(data, cfg)
    bv, ba, status = v.get("bat_v"), v.get("bat_a"), v.get("status")
    if not bv:
        return
    s, t0 = st.get("soc"), st.get("soc_t")
    ts = now.timestamp()
    fresh = inv and ts - inv["t"] < 1800
    on_riv = (data.get("cabin") or {}).get("cs") == "r" if data.get("cabin") else mode == "zima"   # 5.148
    load_w = inv.get("mw") if fresh and inv.get("mw") is not None else (0 if on_riv else cfg["noc_spotreba_W"] or 0)
    idle = 0 if on_riv else (cfg["menic_vlastni_W"] or 0)
    load_a = (load_w / 0.88 + idle) / bv if load_w or idle else 0.0
    rise, set_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
    night = rise and (now < rise - timedelta(minutes=10) or now > set_ + timedelta(hours=2))
    if status is not None and int(status) == 1:
        st["soc_fl"] = st.get("soc_fl", 0) + 1
    else:
        st["soc_fl"] = 0
    hq_ = data.get("hq") or {}
    if hq_.get("pct") is not None:                          # 5.101: jedno nabití všude – #
        s = float(hq_["pct"])
    elif st["soc_fl"] >= 2:
        s = 100.0
    elif s is None or t0 is None or ts - t0 > 6 * 3600:
        s = soc_from_v(bv + load_a * 0.015) if (v.get("pv_w") or 0) < 5 else (v.get("bat_soc") or 50)
    else:
        dt = min(ts - t0, 1800)
        s += ((ba or 0) * 0.92 - load_a) * dt / 3600 / cap * 100
        if night and load_a < 6:                # v klidu napětí ≈ stav nabití → pomalu dorovnat
            s += (soc_from_v(bv + load_a * 0.015) - s) * 0.15
    s = max(0.0, min(100.0, s))
    st["soc"], st["soc_t"] = s, ts
    data["soc_est"] = round(s)


def detect_mode(data, st, cfg, now, inv):
    """Letní / zimní provoz = počet zapojených panelů (panely_pocet: 1 = léto, 2 = zima)."""
    want = str(cfg.get("rezim") or "auto").strip().lower()
    if want in ("leto", "léto", "zima"):
        mode = "zima" if want == "zima" else "leto"
        data["mode"] = {"m": mode, "auto": False}
        st["mode"] = mode
        return mode
    # 5.147 (Petr): letní / zimní provoz = počet zapojených panelů (léto 1, zima 2), nic jiného.
    guess = "zima" if int(cfg.get("panely_pocet") or 1) >= 2 else "leto"
    mode = st.get("mode") or "leto"
    if guess != mode:
        log("ev", "Zimní provoz (2 panely)" if guess == "zima" else "Letní provoz (1 panel)")
        mode, st["mode_since"] = guess, int(now.timestamp())
    st["mode_n"] = 0
    st["mode"] = mode
    data["mode"] = {"m": mode, "auto": True, "since": st.get("mode_since")}
    return mode




def outlook(data, st, cfg, now, mode, preds):
    """Simulace solární baterie na 7 dní podle předpovědi výroby a spotřeby chaty.

    5.148 (Petr) – pro každý den dvě hranice, stejně v létě i v zimě (se zůstatkem z předchozího dne):
      2 = solár utáhne chatu celý den i noc (do dalšího rána nad alarmem),
      1 = utáhne ji od rána do večera (pak River),
      0 = ani to.
    5.150: vše v # (naše nabití: 100 = plná, 0 = prázdná podle kapacity), alarm 12,0 V převedený do # (ocv_soc), kapacita
    jako jinde (# × chlad). Orientační čáry need_full / need_day = kolik musí panely vyrobit na 24 h / východ–západ.
    Ráno = východ slunce; když se ten den odjíždí před východem, hodina odjezdu. Večer = západ slunce; když je
    chata v tu dobu sama (odjezd), hodina příjezdu. Ráno dalšího dne: po 2 se počítá s nocí na solár, jinak baterie
    v noci jen odpočívá (chata na River).
    """
    if not preds:
        return None
    # 6.547: stejný model i krok jako plán (dřív vlastní odběr, výroba bez rezervy a vlastní průběh)
    Mo = energy_model(dict(data, wxo=dict(data.get("wxo") or {}, preds=preds)), cfg, now)
    if Mo["ah_now"] is None:
        return None
    cap, alarm, L = Mo["cap"], Mo["alarm_soc"], Mo["ah_now"]
    pc = lambda x: max(0.0, min(100.0, alarm + x / cap * 100))
    jede = lambda src, x, a, b: (prubeh(lambda v, t, dt: krok_sol(Mo, v, t, dt, src), x, a, b) or [(a, x)])[-1][1]
    suma = lambda f, a, b: sum(f(a + 600 * i_) for i_ in range(int(max(0, b - a) // 600))) / cap * 100
    today = now.date().isoformat()
    try:
        ivs = away_list(cfg, PLAN, now, days=8)
    except Exception:
        ivs = []
    # 5.150: orientační čáry – kolik musí panely vyrobit na celý den (24 h) a na provoz od východu do západu (medián týdne)
    import statistics as _stt
    lh = []
    for p in preds[:7]:
        r_, z_ = sun_times(cfg["sirka"], cfg["delka"], Date_from(p["d"]))
        if r_:
            lh.append((z_ - r_).total_seconds() / 3600)
    den_h = _stt.median(lh) if lh else 10
    ac_day = sum(Mo["load_w"](now.timestamp() + 600 * i_) for i_ in range(144)) / 6                      # Wh AC za 24 h
    dc_day = ac_day / 0.88 + ((cfg.get("menic_vlastni_W") or 6) + (cfg.get("desulfator_W") or 0)) * 24    # Wh z baterie za 24 h
    need_full = dc_day / 1000 / 0.9
    need_day = need_full * den_h / 24
    rows = []
    for p in preds[:7]:
        dd = Date_from(p["d"])
        rise, set_ = sun_times(cfg["sirka"], cfg["delka"], dd)
        if not rise:
            continue
        M = next((a for a, b, _ in ivs if a.date() == dd and a < rise), rise)          # odjezd před východem
        E = next((b for a, b, _ in ivs if a < set_ < b), set_)                         # pryč při západu → příjezd
        start = max(M, now) if p["d"] == today else M
        morning = pc(L)
        next_m = start + timedelta(hours=24) if p["d"] != today else datetime.combine(dd + timedelta(days=1), rise.timetz())
        s_, v_, n_ = start.timestamp(), max(E, start).timestamp(), next_m.timestamp()
        Lv = jede("s", L, s_, v_)                                      # večer s chatou na soláru
        Lr = jede("s", Lv, v_, n_)                                     # a ráno, když na něm jede i v noci
        gain, du, nu = suma(lambda t: Mo["prod_ah"](t, 600), s_, n_), suma(lambda t: Mo["load_a"](t) / 6, s_, v_), suma(lambda t: Mo["load_a"](t) / 6, v_, n_)
        lvl = 2 if Lr >= 0 and Lv >= 0 else 1 if Lv >= 0 and E > start else 0
        e = pc(Lv)
        r = {"d": p["d"], "kwh": p["kwh"], "txt": p["txt"], "m": round(morning), "lvl": lvl,
             "g": round(gain), "du": round(du), "nu": round(nu), "full": round(pc(Lr)), "al": round(alarm),
             "M": int(M.timestamp()), "E": int(E.timestamp()), "dep": M != rise, "arr": E != set_,
             "mvm": round(v_from_soc(morning), 2), "e": round(e), "av": round(v_from_soc(e) - 0.04, 2)}
        r["ok"] = lvl >= 1 and p["d"] != today
        # po dni „celý den i noc“ jede na soláru dál; po dni „do večera“ v noci River; jinak celý den River (baterie se jen nabíjí)
        L = Lr if lvl == 2 else jede("r", Lv, v_, n_) if lvl == 1 else jede("r", L, s_, n_)
        soc = pc(L)
        r["waste"] = round(max(0.0, morning + gain - du - 100) / 100 * cap * 12.8 / 1000, 2) if lvl else 0
        r["nm"] = round(soc)                                         # ráno dalšího dne
        r["mv"] = round(v_from_soc(soc) - 0.04, 2)
        r["ev"] = round(v_from_soc(soc), 2)
        rows.append(r)
    return {"mode": mode, "days": rows, "ac_day": round(ac_day), "dc_day": round(dc_day), "alarm": round(alarm),
            "need_full": round(need_full, 2), "need_day": round(need_day, 2)}


def Date_from(k):
    return datetime.strptime(k, "%Y-%m-%d").date()


def weather_and_outlook(data, st, cfg, now, topic, mode):
    if not cfg.get("pocasi"):
        data["wxo"] = None
        return
    import pocasi
    import panely
    n_now = int(cfg.get("panely_pocet") or 1)
    nh = data.setdefault("np_hist", [])
    if not nh:                                  # 2 panely zapojené zhruba od začátku září 2026 (podle Petra)
        nh.append(["2026-09-01", 2] if n_now == 2 else [now.date().isoformat(), n_now])
    if nh[-1][1] != n_now:                      # změna v nastavení = přepojení panelů
        nh.append([now.date().isoformat(), n_now])
        log("ev", f"Zapojené panely: {n_now}")
    lab, _ = panely.label_panels(data, cfg, now.date())
    pocasi.update_weather(data, cfg, now, log=lambda m: (print(m), "selhal" in m and log("err", m)))
    pocasi.evaluate(data, cfg, sun_times, now.date())
    preds, bf, bn = pocasi.predict_days(data, cfg, sun_times, now, lab, n_now)
    pocasi.remember_forecast(data, preds, now)
    acc, med = pocasi.accuracy(data, now.date())
    ol = outlook(data, st, cfg, now, mode, preds)
    typ = pocasi.typical_kwh(data, cfg, sun_times, now.date(), now.date())
    need = ol["dc_day"] / 1000 / 0.9 if ol else None
    pp = panely.plan(data, st, cfg, now, [(p["d"], p["k1"]) for p in preds], need, mode)
    data["wxo"] = {"preds": preds, "bias": round(bf, 2), "bias_n": bn, "acc": acc, "acc_med": med,
                   "ol": ol, "typ": typ, "t": int(now.timestamp()), "pan": pp}
    if cfg.get("panely_doporucit") and pp.get("rec") and now.hour >= 18 and \
            (st.get("pan_rec") != pp["rec"] or now.timestamp() - st.get("pan_sent", 0) > 7 * 86400):
        title = {"add": "🔆 Zapoj druhý panel", "wait": "⏳ Jeden panel nestačí – druhý ještě ne",
                 "remove": "⚠️ Odpoj druhý panel"}[pp["rec"]]
        digest(st, title, pp["msg"])
        st["pan_rec"], st["pan_sent"] = pp["rec"], int(now.timestamp())
    if not ol:
        return
    days = ol["days"]
    # přechody sezón (nejvýš jednou za 14 dní)
    if cfg.get("sezona_upozornit") and len(days) >= 5 and now.hour >= 18 and now.timestamp() - st.get("season_sent", 0) > 14 * 86400:
        avg = sum(d["kwh"] for d in days[1:6]) / 5
        need = ol["dc_day"] / 1000 / 0.9
        mon = now.month
        if mode == "leto" and mon in (9, 10, 11, 12, 1) and avg < need * 0.9 and min(d["nm"] for d in days[1:6]) < 40:
            digest(st, "🍂 Blíží se zimní provoz",
                 f"Příštích 5 dní vyrobí panely ~{fmt(avg, 2)} kWh/den. {need_txt(ol, need)}\n"
                 f"Baterie by v některém z příštích rán klesla až na ~{fmt(min(d['mv'] for d in days[1:6]), 2)} V.")
            st["season_sent"] = int(now.timestamp())
        elif mode == "zima" and mon in (2, 3, 4, 5) and avg > need * 1.3:
            digest(st, "🌱 Můžeš přejít na letní provoz",
                   f"Příštích 5 dní vyrobí panely ~{fmt(avg, 2)} kWh/den. {need_txt(ol, need)}")
            st["season_sent"] = int(now.timestamp())


def need_txt(ol, need):
    """Srozumitelně: kolik chata opravdu spotřebuje a kolik k tomu musí panely vyrobit navíc kvůli ztrátám."""
    ac = (ol.get("ac_day") or 0) / 1000
    dc = (ol.get("dc_day") or 0) / 1000
    return (f"Panely musí vyrobit ~{fmt(need, 2)} kWh/den = chata {fmt(ac, 2)} (lednice, světla, kamery, wifi)"
            f" + měnič {fmt(dc - ac, 2)} (účinnost a jeho vlastní spotřeba) + nabíjení baterie {fmt(need - dc, 2)}.")


def other_load(data, st, cfg, now, topic, inv, ra_on):
    """Ostatní odběr za měničem (světla, kamery, wifi) = zásuvka měniče − lednice (bez doby nabíjení River)."""
    if not inv or now.timestamp() - inv["t"] > 1200 or inv.get("mw") is None or ra_on:
        return None
    if (inv.get("mw") or 0) <= 3:
        return None                              # 5.43: měnič nedodává (chata na River) – ostatní odběr za měničem nejde spočítat
    fr = next((p for p in inv.get("tp", []) if p.get("ip") == str(cfg.get("zasuvka_lednice") or "").strip()), None)
    if not fr or fr.get("w") is None:
        return None
    ow = round(max(0.0, inv["mw"] - fr["w"]), 1)
    return ow


def other_load_check(data, st, cfg, now, topic):
    """Noční medián ostatního odběru (0–5 h) po dnech; upozornit na výraznou změnu."""
    pts = data.get("points", [])
    today = now.strftime("%Y-%m-%d")
    if not st.get("on_fix1"):                    # 5.43: noci na River dávaly 0 W – přepočítat dny, pro které máme body
        cut = (now - timedelta(days=14)).strftime("%Y-%m-%d")
        for k, d_ in data["days"].items():
            if k >= cut:
                d_.pop("on", None)
        st["on_fix1"] = 1
    for k in sorted(data["days"])[-8:]:
        day = data["days"][k]
        if "on" in day:
            continue
        a0 = datetime.strptime(k, "%Y-%m-%d").replace(tzinfo=TZ).timestamp()
        if k == today and now.hour < 5:
            continue
        vals = sorted(p["ow"] for p in pts if a0 <= p["t"] < a0 + 5 * 3600 and p.get("ow") is not None
                      and (p.get("mw") or 0) > 3)        # 5.43: jen body, kdy měnič dodával (ne chata na River)
        if len(vals) >= 12:
            day["on"] = vals[len(vals) // 2]
    if not cfg.get("ostatni_hlidat"):
        return
    k = today
    cur = (data["days"].get(k) or {}).get("on")
    hist = sorted(d["on"] for kk, d in data["days"].items() if kk < k and d.get("on") is not None)[-14:]
    if cur is None or len(hist) < 5 or st.get("on_sent") == k:
        return
    med = sorted(hist)[len(hist) // 2]
    if abs(cur - med) > max(5, med * 0.5):
        what = "víc" if cur > med else "míň"
        digest(st, f"💡 Dnes v noci (0–5 h) šlo {what} proudu na světla/kamery/wifi",
             f"Ostatní odběr za měničem dnes mezi 0 a 5 h ~{fmt(cur)} W, obvykle ~{fmt(med)} W."
             + (" Nezůstalo něco zapnuté?" if cur > med else " Nevypadla kamera nebo wifi?"))
        st["on_sent"] = k


def cabin_on_river(data, cfg, now, st=None):
    """5.43: chata teď jede z River (měnič nedodává, některá zásuvka River ano, nebo EcoFlow hlásí River napájí chatu).
    S pamětí 30 min (st["onriv_t"]), ať krátký výkyv odběru nespustí upozornění určená pro chatu na soláru."""
    inv = data.get("inverter") or {}
    ts = now.timestamp()
    fresh = inv and ts - inv.get("t", 0) < 1800
    cs_ = inv_src(inv, cfg) if fresh else None     # 5.113: jeden výpočet
    # EcoFlow („River dodává“) rozhoduje jen bez dat z Flipu; při „nevíme“ (zásuvka 1 neodpovídá) nic netvrdit
    on = cs_ == "r" or (cs_ is None and bool((data.get("river_sup") or {}).get("w")))
    if st is not None:
        if on:
            st["onriv_t"] = int(ts)
        elif cs_ == "s":
            st.pop("onriv_t", None)                   # měnič dodává = chata na soláru – hned
        on = on or ts - st.get("onriv_t", 0) < 1800
    return on


def inv_on_river(data, st, now, topic, cfg):
    """6.243 (Petr: „když jede chata z River, měnič má být vypnutý – zapomněl jsem ho vypnout; stačí jednou za hodinu,
    je to výjimečné“): chata jede z River a Victron hlásí, že měnič běží (stav ≠ OFF) → po hodině upozornění
    (kategorie 2). Měnič naprázdno bere ze solární baterie ~6 W (~12 Ah za den) a ranní kontrola # pak není v klidu."""
    inv = data.get("inverter") or {}
    ts = now.timestamp()
    vs = vic_state(inv) if inv and ts - inv.get("t", 0) < 1800 else None
    bad = bool(vs) and vs != "OFF" and cabin_on_river(data, cfg, now)
    if bad:
        st.setdefault("inv_riv_t", int(ts))
    else:
        st.pop("inv_riv_t", None)
    since = st.get("inv_riv_t")
    alarm(st, topic, "inv_riv", bool(since) and ts - since >= 3600,
          "🔌 Vypni měnič – chata teď jede z River",
          f"Od {datetime.fromtimestamp(since or ts, TZ):%H:%M} běží naprázdno (stav {vs}) a bere ze solární baterie asi 6 W, to je asi 12 Ah za den. "
          "Ranní kontrola nabití by pak taky nebyla přesná.",
          3, "electric_plug", ok_title="✓ Měnič vypnutý", cat=2)


def wifi_room(data, st, now, topic, cfg):
    """6.257 (Petr: „při nabíjení přibude zásuvka 7, generátor, River a jejich zásuvky a už jsme přes – potřebuju to vědět
    předem“): vejde se to při nabíjení na Wi‑Fi? Teď v hlavní síti (router, max router_limit – 35, 6.483) a na opakovači (EXT, limit
    opakovac_limit – TP-Link pro TL-WA850RE V6 uvádí 8, u V7 neověřeno) + co při nabíjení přibude (nabijeni_wifi:
    „7:ext, generator:ext, river:hlavni“ – jen to, co teď v síti není). Když se nevejde a nabíjení se blíží (plán radí
    nabít, nebo Start a generátor ještě není na Wi‑Fi) → upozornění s tím, co jde odpojit. data["wroom"] pro web."""
    ts = now.timestamp()
    data.pop("wroom", None)
    wd_sit(data, ts)
    A = data.get("wdav") or {}
    D = data.get("rt_devs") or {}
    if not A.get("d") or ts - D.get("t", 0) > 3600:
        return
    if ts - A.get("lt", 0) > 1500:                     # 6.272: stará kontrola → nevím (dřív vyšlo „opakovač 0“)
        print(f"Wi‑Fi při nabíjení: poslední kontrola před {int((ts - A.get('lt', 0)) / 60)} min – nepočítám")
        return
    rl = D.get("l") or []
    rm = {str(x.get("mac") or "").upper() for x in rl if x.get("mac")}
    ri = {x.get("ip") for x in rl if x.get("ip")}
    # 6.269: zařízení za opakovačem mají jeho MAC – u nich jen podle IP
    # 6.270 (Pi 0.33): když Raspberry zná síť podle MAC v ARP (net), platí ta
    on_r = lambda e: e["net"] == "m" if e.get("net") in ("m", "x") else e.get("ip") in ri if e.get("rep") else ((e.get("mac") and str(e["mac"]).upper() in rm) or e.get("ip") in ri)
    now_ok = lambda e: str(e.get("h") or "")[-1:] in ("1", "5")
    own = {}
    for part in str(cfg.get("rt_jmena") or "").split(";"):
        k_, _, v_ = part.partition("=")
        if v_.strip():
            own[k_.strip().upper()] = v_.strip()
    # 7.04 (Petr 29. 12.: přepojení na hlavní Wi‑Fi změnilo adresy – .110 byl S1, teď S3): jméno podle adresy jen tam, kde není známá MAC
    nm = lambda e: own.get(wd_mac(e)) or ("" if wd_mac(e) else own.get(str(e.get("ip") or ""))) or str(e.get("n") or "").replace(" (TP)", "") or f"neznámé .{str(e.get('ip') or '').rsplit('.', 1)[-1]}"
    ext = [(k, e) for k, e in A["d"].items() if now_ok(e) and not on_r(e) and not str(e.get("ip") or "").endswith(".1")]
    r_now = (data.get("net") or {}).get("dev")
    if r_now is None:
        r_now = len([x for x in rl if not str(x.get("ip") or "").endswith(".1")])   # 6.284: router sám (.1) není klient
    # 6.261 (Petr: „ano, ať se to učí samo“): při každém nabíjení zapsat, co se připojilo navíc a kam – zařízení, která před
    # Startem v síti nebyla a během nabíjení se objevila. Počítá se, v kolika nabíjeních se objevilo (náhodný telefon ne).
    gs = st.get("gen_ctl") or {}
    CJ = data.setdefault("chg_join", {"n": 0, "d": {}})
    if gs.get("active") and gs.get("t_on"):
        sess = st.setdefault("wjoin", {})
        if sess.get("t") != gs["t_on"]:
            sl0 = int(gs["t_on"] // 900)
            base = {k for k, e in A["d"].items() if "1" in str(e.get("h") or "")[max(0, len(e.get("h") or "") - 1 - (A["e"] - sl0) - 2):len(e.get("h") or "") - (A["e"] - sl0)]}
            sess.clear()
            sess.update(t=gs["t_on"], base=sorted(base), seen=[])
            CJ["n"] = CJ.get("n", 0) + 1
            CJ["ss"] = (CJ.get("ss") or [])[-5:] + [int(gs["t_on"])]   # 6.291: posledních 6 nabíjení
        for k, e in A["d"].items():
            if k not in sess["base"] and k not in sess["seen"] and now_ok(e):
                sess["seen"].append(k)
                j = CJ["d"].setdefault(k, {"c": 0})
                j.update(n=nm(e), net="m" if on_r(e) else "x", t=int(ts), c=j.get("c", 0) + 1,
                         s=(j.get("s") or [])[-5:] + [int(gs["t_on"])])
                print(f"Wi‑Fi: při nabíjení se připojilo {nm(e)} ({'hlavní síť' if on_r(e) else 'opakovač'})")
    # 6.291 (Petr 9. 12.: radilo uvolnit místo kvůli „neznámé .116“ = Flip, který už je odpojený): naučené platí podle
    # posledních nabíjení – zařízení, které se připojilo aspoň v polovině z posledních 4; bez záznamu po nabíjeních
    # (staré údaje) jen když se připojilo v posledních 7 dnech
    ss_ = (CJ.get("ss") or [])[-4:]
    def _learn(j):
        if ss_ and j.get("s"):
            return len(set(j["s"]) & set(ss_)) / len(ss_) >= 0.5
        return CJ.get("n") and j.get("c", 0) / CJ["n"] >= 0.5 and ts - (j.get("t") or 0) < 7 * 86400
    learned = [(k, j) for k, j in CJ["d"].items() if _learn(j)]
    # co při nabíjení přibude (jen to, co teď v síti není)
    pk = (data.get("pi_pkts") or [{}])[-1]
    tp_on = {str(x.get("ip")) for x in pk.get("tp") or [] if not x.get("off") and not x.get("err")}
    gen_on = any(g.get("online") for g in data.get("ef_gens") or [])
    add_r, add_x = [], []
    # 6.485 (Petr 22. 12.: „přibude (7) Nabíjení, Generátor, (7) Nabíjení, Generátor“): totéž zařízení pod víc klíči jen jednou,
    # a ne vůbec, když už je v síti (pod jiným klíčem – jiná adresa / přesun z opakovače)
    alive_n = {nm(e) for e in A["d"].values() if now_ok(e)}
    if learned:                                       # 6.261: naučené z nabíjení má přednost před nastavením
        for k, j in learned:
            e = A["d"].get(k) or {}
            n_j = j.get("n") or k
            if not now_ok(e) and n_j not in alive_n and n_j not in add_r + add_x:
                (add_r if j.get("net") == "m" else add_x).append(n_j)
    for part in ([] if learned else str(cfg.get("nabijeni_wifi") or "7:ext, generator:ext, river:hlavni").split(",")):
        what, _, net = part.strip().partition(":")
        what, tgt = what.strip().lower(), (add_x if net.strip().lower().startswith("e") else add_r)
        if what == "generator":
            if not gen_on:
                tgt.append("generátor")
        elif what == "river":
            tgt += [f"zásuvka ({i})" for i in ips(cfg.get("zasuvky_river")) if str(i) not in tp_on]
        elif what and what not in tp_on:
            tgt.append(f"zásuvka ({what})")
    try:
        x_lim = int(float(str(cfg.get("opakovac_limit") or "8").strip()))   # 6.271: číslo z nastavení je 11.0 – int("11.0") padal na 8
    except ValueError:
        x_lim = 8
    # 6.291 (Petr: „pořád mi to radí udělat místo na Wi‑Fi, ale nabíjení funguje – potřeba to není, vyzkoušeno“): 7. 12.
    # při nabíjení bylo na opakovači 12 zařízení najednou a všechno fungovalo. Limit = víc z nastavení a z toho, kolik
    # zařízení na opakovači skutečně najednou bylo (historie 7 dní po 15 min) – co už jednou fungovalo, se nevejde nehlásí.
    N_ = 672
    hx = [(str(e.get("h") or "").rjust(N_, ".")) for k, e in A["d"].items() if not on_r(e) and not str(e.get("ip") or "").endswith(".1")]
    x_seen, x_seen_i = 0, None
    for i in range(N_):
        c_ = sum(1 for h in hx if h[i] in "15")
        if c_ >= x_seen:
            x_seen, x_seen_i = c_, i
    x_seen_t = (A.get("e", 0) - (N_ - 1 - x_seen_i)) * 900 if x_seen_i is not None else 0
    x_cfg = x_lim
    x_lim = max(x_lim, x_seen)
    r_after, x_after = r_now + len(add_r), len(ext) + len(add_x)
    try:                                              # 6.483 (Petr 22. 12.: „limit hlavního routeru je dle výrobce 35 – nastav“)
        r_lim = int(float(str(cfg.get("router_limit") or "35").strip()))
    except ValueError:
        r_lim = 35
    ok_r, ok_x = r_after <= r_lim, x_after <= x_lim
    essential = lambda k, e: k.startswith("t:") or re.search(r"chata-pi|raspberry|opakova|flip|router", nm(e) + " " + str(e.get("n") or ""), re.I)
    cand_x = [nm(e) for k, e in ext if not essential(k, e)]
    cand_r = []
    for x in rl:
        e_ = next((e for k, e in A["d"].items() if (e.get("mac") and str(e["mac"]).upper() == str(x.get("mac") or "").upper()) or e.get("ip") == x.get("ip")), {"n": x.get("n"), "ip": x.get("ip"), "mac": x.get("mac")})
        k_ = next((k for k, e in A["d"].items() if e is e_), "")
        if not essential(k_, e_):
            cand_r.append(nm(e_))
    data["wroom"] = {"t": int(ts), "r": [r_now, len(add_r), r_lim], "x": [len(ext), len(add_x), x_lim], "ok": ok_r and ok_x,
                     "xs": [x_seen, int(x_seen_t)], "xc": x_cfg,
                     "src": f"naučeno z {CJ['n']} nabíjení" if learned else "podle nastavení (nabijeni_wifi)",
                     "add_r": add_r, "add_x": add_x, "cand_r": cand_r[:5], "cand_x": cand_x[:5]}
    wp = data.get("wplan") or {}
    gp_ = str(cfg.get("gen_povel") or "").split(":")
    started = len(gp_) >= 2 and gp_[0] == "start" and gp_[-1].isdigit() and ts - int(gp_[-1]) < 1800
    soon = bool(wp.get("need")) and wp.get("win") or started
    _alive = sum(1 for e in A["d"].values() if str(e.get("h") or "")[-1:] in ("1", "5"))
    # 6.285: výpis pro kontrolu databáze zařízení (IP, MAC, síť) – zjistit, proč chybí opakovač AA-42-…
    print("Wi‑Fi zařízení (Raspberry):", "; ".join(f"{e.get('ip')} {e.get('mac') or '-'} {e.get('tmac') or ''} net={e.get('net') or '?'} rep={e.get('rep') or 0} „{e.get('n') or ''}“ {str(e.get('h') or '')[-1:]}" for e in sorted(A["d"].values(), key=lambda x: str(x.get("ip")))))
    print("Wi‑Fi seznam routeru:", "; ".join(f"{x.get('ip')} {x.get('mac')} „{x.get('n') or ''}“" for x in (D.get("l") or [])))
    print(f"Wi‑Fi diagnostika: poslední kontrola před {int((ts - A.get('lt', 0)) / 60)} min, odpovídá {_alive}/{len(A['d'])}, "
          f"síť z Raspberry u {sum(1 for e in A['d'].values() if e.get('net'))}, MAC od Tapa u {sum(1 for e in A['d'].values() if e.get('tmac'))}")
    print(f"Wi‑Fi při nabíjení: router {r_now} + {len(add_r)} / {r_lim}, opakovač {len(ext)} + {len(add_x)} / {x_lim}"
          + f" (nastavení {x_cfg}, najednou už bylo {x_seen})"
          + (" ✓" if ok_r and ok_x else " ✗ nevejde se") + (" (nabíjení se blíží)" if soon else "")
          + f" · přibude router: {', '.join(add_r) or '–'} · opakovač: {', '.join(add_x) or '–'} · {data['wroom']['src']}")
    parts = []
    if not ok_r:
        parts.append(f"router {r_now} z {r_lim} + přibude {len(add_r)} ({', '.join(add_r)})" + (f" – můžeš odpojit: {', '.join(cand_r[:4])}" if cand_r else ""))
    if not ok_x:
        parts.append(f"opakovač {len(ext)} z {x_lim} + přibude {len(add_x)} ({', '.join(add_x)})" + (f" – můžeš odpojit: {', '.join(cand_x[:4])}" if cand_x else ""))
    # 6.510 (Petr 25. 12.: „říkali jsme si, že tohle nemáš řešit – zruš“): žádná rada ani upozornění „uvolni místo na Wi‑Fi“ –
    # nabíjení se při 12 zařízeních na opakovači vešlo; zůstávají jen počty v diagnostice Wi‑Fi
    alarm(st, topic, "wroom", False, ok_title=False)


def cabin_state(data, st, cfg, now):
    """5.113: pro web – z čeho chata jede teď (cs) a jestli je „na River“ i s pamětí 30 min (jako upozornění)."""
    inv = data.get("inverter") or {}
    fresh = bool(inv) and now.timestamp() - inv.get("t", 0) < 1800
    cs_ = inv_src(inv, cfg) if fresh else None
    riv = cabin_on_river(data, cfg, now) or now.timestamp() - (st.get("onriv_t") or 0) < 1800
    return {"cs": cs_, "riv": bool(riv), "vst": vic_state(inv) if fresh else None, "t": int(now.timestamp())}


def net_usage(data, st, now, cfg):
    """5.44: kolik dat přenesl router M7000 (mobilní internet chaty) a kolik z toho Flip (celý telefon přes Wi‑Fi,
    z toho aplikace Brána). Router: čítač wan.totalStatistics (bajty), Flip: TrafficStats od zapnutí telefonu.
    Přírůstky po dnech → days[k]["net"] = {rt, ph, app} (bajty); při restartu / vynulování čítače se bere nová hodnota.
    data["net"] = {dnes…, info: klíče, které router posílá}."""
    # 6.366/6.370 (Petr: „rozepiš data po zařízeních“, „v aplikaci to nevidím“): seznam zařízení ze statistik routeru
    # (data["rt_devs"] z balíků Raspberry – dřív se bral z inverter.rt, kde seznam není) → přírůstky po dnech, každý seznam 1×
    RD_ = data.get("rt_devs") or {}
    dv_ = [x for x in (RD_.get("l") or []) if isinstance(x, dict) and x.get("mac") and (x.get("u") is not None or x.get("pk"))]
    if dv_ and RD_.get("t") and RD_["t"] != st.get("devu_t"):
        st["devu_t"] = RD_["t"]
        nm_ = {}
        for v_ in ((data.get("wdav") or {}).get("d") or {}).values():
            if isinstance(v_, dict) and v_.get("mac") and v_.get("n"):
                nm_[str(v_["mac"]).upper().replace(":", "-")] = v_["n"]
        du_ = st.setdefault("devu", {})
        dd_ = data["days"].setdefault(now.strftime("%Y-%m-%d"), {}).setdefault("netd", {})
        dn_ = data.setdefault("netd_n", {})
        for x in dv_:
            m_ = x["mac"]
            dn_[m_] = nm_.get(m_) or x.get("n") or dn_.get(m_) or ""
            if x.get("u") is None:
                continue
            u_ = int(x["u"])
            l_ = du_.get(m_)
            d_ = 0 if l_ is None else (u_ - l_ if u_ >= l_ else (u_ if u_ < l_ * 0.5 else 0))
            du_[m_] = u_
            data.setdefault("netd_since", int(RD_["t"]))
            if d_ > 0:
                dd_[m_] = dd_.get(m_, 0) + d_
        print("Router – data po zařízeních: " + ", ".join(
            f"{dn_.get(x['mac']) or '?'} [{x['mac']}] {x['u'] / 1e6:.1f} MB" if x.get("u") is not None
            else f"{dn_.get(x['mac']) or '?'} [{x['mac']}] {x['pk']} paketů"
            for x in sorted(dv_, key=lambda x: -(x.get("u") or 0) - (x.get("pk") or 0) / 1e9)))
    inv = data.get("inverter") or {}
    ts = now.timestamp()
    if not inv or ts - inv.get("t", 0) > 1800 or inv.get("t") == st.get("net_t"):
        print(f"Data routeru: router hlásí {((inv or {}).get('rt') or {}).get('net') or 'nic'}, zdroj {'Raspberry' if (inv or {}).get('src_pi') else 'Flip'}; nic nového (balík {'chybí' if not inv else f'starý {int((ts - inv.get(chr(116), 0)) / 60)} min' if ts - inv.get('t', 0) > 1800 else 'už započítaný'})")
        return
    st["net_t"] = inv.get("t")
    c = st.setdefault("netc", {})
    day = data["days"].setdefault(now.strftime("%Y-%m-%d"), {}).setdefault("net", {})
    pd = {}                                         # 5.52: přírůstky do posledního bodu (graf po hodinách)

    def add(name, cur, reset=False):
        if cur is None:
            return
        last = c.get(name)
        lt_ = c.get(name + "_t")
        if last is None:
            d = 0                                   # první hodnota – jen zapamatovat
        elif not reset and cur < last and cur >= last * 0.5:
            d = 0                                   # 6.367: čítač po výpadku proudu klesl o neuložený kus (TL‑MR100 13. 12.
                                                    # 20:01: 622 → 578 MB) – to není vynulování, nic nepřičítat
        elif reset or cur < last:
            d = cur                                 # restart / vynulování čítače
        else:
            d = cur - last
        c[name] = cur
        c[name + "_t"] = int(ts)
        # 6.319 (Petr: „skoro 1 GB za den je s jistotou blbost“ – router 4 dny nehlásil a celý přírůstek spadl do jedné
        # hodiny 9. 12. 22:00): přírůstek po mezeře delší než 2 h se rozdělí rovnoměrně na celou mezeru (po dnech);
        # od konce mezery se počítá tempo (since)
        if lt_ and ts - lt_ > 2 * 3600 and d > 0:
            c[name + "_since"] = int(ts)
            t_, span = float(lt_), ts - lt_
            while t_ < ts:
                dt_ = datetime.fromtimestamp(t_, TZ)
                nxt = min(ts, (dt_.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)).timestamp())
                dd = data["days"].setdefault(dt_.strftime("%Y-%m-%d"), {}).setdefault("net", {})
                dd[name] = round(dd.get(name, 0) + d * (nxt - t_) / span)
                dd[name + "_gap"] = 1               # den s doplněným (rozpočítaným) přírůstkem
                t_ = nxt
            print(f"Data routeru: {name} po mezeře {(ts - lt_) / 3600:.1f} h – přírůstek {d / 1e6:.0f} MB rozpočítán na celou mezeru")
            return
        if last is None or lt_ is None:
            c.setdefault(name + "_since", int(ts))
        if d > 0:
            day[name] = round(day.get(name, 0) + d)
            pd[name] = d

    net = (inv.get("rt") or {}).get("net") or {}
    print(f"Data routeru: zdroj {'Raspberry' if inv.get('src_pi') else 'Flip'}, router hlásí {sorted(net) or 'nic'}"
          + (f", chyba {(inv.get('rt') or {}).get('err')}" if (inv.get('rt') or {}).get('err') else ""))
    tot = next((net[k] for k in net if k.lower() == "totalstatistics"), None)
    if tot is None:
        tot = next((net[k] for k in net if "total" in k.lower() and isinstance(net[k], (int, float))), None)
    # 6.367: jednorázová oprava – 13. 12. po výpadku proudu routeru (20:01) se jeho čítač vzal jako vynulovaný a 578 MB se
    # započítalo podruhé
    if not st.get("fix_rt1213"):
        st["fix_rt1213"] = 1
        dd_ = (data["days"].get("2026-12-13") or {}).get("net") or {}
        if (dd_.get("rt") or 0) > 578047067:
            dd_["rt"] -= 578047067
            for p_ in data.get("points") or []:
                if p_.get("nr") == 578047067:
                    p_["nr"] = 0
            print("Data routeru: oprava 13. 12. – odečteno 578 MB započítaných podruhé")
    # 6.365 (13. 12.: místo M7000 nový router TL‑MR100 – jiný čítač): při výměně routeru se čítač bere od nuly (celý přírůstek)
    kind_ = (inv.get("rt") or {}).get("kind")
    sw_ = bool(kind_) and c.get("rt_kind", "m7000") != kind_
    if kind_:
        if sw_:
            print(f"Data routeru: vyměněný router ({c.get('rt_kind', 'm7000')} → {kind_}) – čítač od nuly")
        c["rt_kind"] = kind_
    add("rt", tot, sw_)
    nb = inv.get("nb") or {}
    reboot = nb.get("up") is not None and c.get("up") is not None and nb["up"] < c["up"]
    if nb.get("up") is not None:
        c["up"] = nb["up"]
    if nb.get("ph") is not None:
        add("ph", nb["ph"] - (nb.get("mob") or 0), reboot)      # jen Wi‑Fi (bez mobilních dat Flipu)
    add("app", nb.get("app"), reboot)
    pts = data.get("points") or []
    if pts and ts - pts[-1]["t"] < 900:
        if pd.get("rt"):
            pts[-1]["nr"] = round(pd["rt"])
        if pd.get("ph"):
            pts[-1]["np"] = round(pd["ph"])
    data["net"] = {"day": dict(day), "dev": net.get("dev"),
                   "rt_day": next((net[k] for k in net if k.lower() == "dailystatistics"), None),
                   "info": {"wk": net.get("_wk"), "k": net.get("_k"),
                            "vals": {k: v for k, v in net.items() if not k.startswith("_")}} if net else None}



def data_period(now):
    """6.309 (Petr: „data se počítají do 12. každého měsíce, od 13. se vynulují“): období 13. 0:00 – 13. 0:00."""
    y, m = now.year, now.month
    if now.day < 13:
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    a = datetime(y, m, 13, tzinfo=TZ)
    b = datetime(y + (m == 12), m % 12 + 1, 13, tzinfo=TZ)
    return a, b


def data_quota(data, st, now, cfg, topic):
    """6.309: měsíční počítadlo dat chaty z čítače routeru (vše, co jde přes router: Raspberry, kamery, Flip…).
    Limit data_limit_MB (5000). Výchozí stav data_zbyva = „RRRR-MM-DD HH:MM | MB“ (kolik zbývalo podle operátora) – platí
    jen pro období, do kterého spadá; spotřeba do té chvíle = limit − zbývá, dál se přičítá router. Upozornění po každých
    data_upozornit_MB (500)."""
    a, b = data_period(now)
    lim = float(cfg.get("data_limit_MB") or 5000)
    step_mb = float(cfg.get("data_upozornit_MB") or 500)
    days = data.get("days") or {}
    P = (data.get("pi") or {}).get("days") or {}
    rows, k_ = [], a
    while k_ < b and k_ <= now:
        k = k_.strftime("%Y-%m-%d")
        n = (days.get(k) or {}).get("net") or {}
        rows.append([k, round((n.get("rt") or 0) / 1e6, 1), round(float(P.get(k) or 0), 1), round((n.get("ph") or 0) / 1e6, 1), 1 if n.get("rt_gap") else 0])
        k_ += timedelta(days=1)
    q = st.setdefault("dq", {})
    # 6.319: jednorázová oprava – 9. 12. 22:00 spadl do jedné hodiny přírůstek routeru za 6.–9. 12. (Raspberry čítače
    # 4 dny neposílalo); to období pokrývá výchozí stav od operátora, takže se z 9. 12. odečte a posun se o něj zvýší
    if not st.get("fix_rt1209"):
        st["fix_rt1209"] = 1
        n9 = ((days.get("2026-12-09") or {}).get("net") or {})
        jump = 0
        for p_ in data.get("points") or []:
            if p_.get("nr") and datetime.fromtimestamp(p_["t"], TZ).strftime("%Y-%m-%d %H") == "2026-12-09 22" and p_["nr"] > 5e8:
                jump, p_["nr"] = p_["nr"], 0
                st.setdefault("netc", {})["rt_since"] = int(p_["t"])     # odtud měří router zase nepřetržitě
        if jump and n9.get("rt", 0) >= jump:
            n9["rt"] = round(n9["rt"] - jump)
            for k_ in ("2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09"):
                days.setdefault(k_, {}).setdefault("net", {})["rt_gap"] = 1
            if q.get("pk") == "2026-11-13" and q.get("off") is not None:
                q["off"] = round(q["off"] + jump / 1e6, 1)
            print(f"Data: oprava 9. 12. – přírůstek za 6.–9. 12. ({jump / 1e6:.0f} MB) odečten, pokrývá ho výchozí stav")
        for r in rows:
            if r[0] == "2026-12-09":
                r[1] = round((n9.get("rt") or 0) / 1e6, 1)
    rt_sum = sum(r[1] for r in rows)
    pk = a.strftime("%Y-%m-%d")
    if q.get("pk") != pk:
        q.clear()
        q["pk"] = pk
    anc = str(cfg.get("data_zbyva") or "").strip()
    if anc and anc != q.get("anc"):
        try:
            ts_, mb_ = [x.strip() for x in anc.split("|")]
            ta = datetime.strptime(ts_, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
            if a <= ta < b:
                q["off"] = round(lim - float(mb_.replace(",", ".")) - rt_sum, 1)
                q["anc"], q["anc_t"] = anc, int(ta.timestamp())
                for k_ in ("n", "lo", "m", "dv"):        # po novém stavu upozorňovat od něj
                    q.pop(k_, None)
                print(f"Data: výchozí stav {mb_} MB zbývá ({ts_}) → posun {q['off']} MB")
        except Exception as e:
            print(f"Data: výchozí stav „{anc}“ nejde přečíst ({e})")
    used = max(0.0, rt_sum + (q.get("off") or 0))
    rem = lim - used
    left_d = max(0.0, (b - now).total_seconds() / 86400)
    # 6.319: tempo z nepřetržitého měření (od konce poslední mezery, nejvýš 3 dny) – aspoň 6 h; jinak z celých dní bez mezer
    c_ = st.get("netc") or {}
    since = max(c_.get("rt_since") or 0, now.timestamp() - 3 * 86400)
    hrs = (now.timestamp() - since) / 3600
    got = sum(p_.get("nr") or 0 for p_ in data.get("points") or [] if p_["t"] > since) / 1e6
    if hrs >= 6:
        avg = got / hrs * 24
    else:
        full = [r[1] for r in rows[:-1] if r[1] > 0 and not ((days.get(r[0]) or {}).get("net") or {}).get("rt_gap")][-7:]
        avg = sum(full) / len(full) if full else None
    # 6.368: data po zařízeních za období a dnes (MB) – [jméno, MAC, období, dnes], od největšího
    dev_ = {}
    for k, v in days.items():
        if a.strftime("%Y-%m-%d") <= k <= now.strftime("%Y-%m-%d"):
            for m_, b_ in ((v or {}).get("netd") or {}).items():
                dev_.setdefault(m_, [0, 0])[0] += b_
                if k == now.strftime("%Y-%m-%d"):
                    dev_[m_][1] += b_
    # 7.16 (Petr 30. 12.: „vyčerpal jsem asi 2 GB… nedostal jsem žádnou hlášku“): zpráva po každých data_upozornit_MB je naléhavá, opakuje se do
    # „Řeším“ a říká, kdo data spotřeboval; „jakmile zbývá 300 MB, po každých 100 MB naléhavě, že je třeba dokoupit“ (data_dokoupit_MB)
    nm_d = lambda m_: (data.get("netd_n") or {}).get(m_) or m_
    do_ = f"{(b - timedelta(days=1)).day}. {(b - timedelta(days=1)).month}."
    tot_ = {m_: v_[0] for m_, v_ in dev_.items()}
    stp = int(used // step_mb)
    low_ = float(cfg.get("data_dokoupit_MB") or 300)
    lo_ = max(0, -int(-rem // 100)) if rem <= low_ else 99
    if "n" not in q:
        q["n"] = stp
    q.setdefault("dv", tot_)
    if lo_ < q.get("lo", 99):
        q["m"] = [f"📶 Dokup data pro Wi‑Fi chaty – zbývá {max(0, rem):.0f} MB",
                  f"Musí vydržet do {do_}, pak se počítají znovu. Bez dat přestane fungovat hlídač i ovládání na dálku. "
                  "Po dokoupení zapiš nový stav v Nastavení, položka „Výchozí stav dat“."]
    elif stp > q["n"]:
        w_ = max(((v_ - q["dv"].get(m_, 0), m_) for m_, v_ in tot_.items()), default=(0, ""))
        q["m"] = [f"📶 Zkontroluj, kdo stahuje data – vyčerpáno {used / 1000:.1f} GB z {lim / 1000:.0f} GB".replace(".", ","),
                  (f"Od minulé zprávy nejvíc spotřebovalo zařízení {nm_d(w_[1])}: {w_[0] / 1e6:.0f} MB. " if w_[0] >= 1e6 else "")
                  + f"Zbývá {max(0, rem):.0f} MB do {do_}"]
    if lo_ < q.get("lo", 99) or stp > q["n"]:
        q["i"] = q.get("i", 0) + 1                      # nový krok = nová zpráva, i když je minulá potvrzená nebo odložená
        q["dv"] = tot_
    q["lo"], q["n"] = min(lo_, q.get("lo", 99)), max(stp, q["n"])
    e_ = (st.get("al") or {}).get("data")
    if e_ and e_.get("ack") and e_.get("lvl") == q.get("i"):
        q.pop("m", None)
    m_ = q.get("m") or ["", ""]
    alarm(st, topic, "data", bool(q.get("m")), m_[0], m_[1], 5, "warning", ok_title=False, lvl=q.get("i", 0))
    # jedno zařízení stahuje moc – počítá Raspberry každé 2 min (rt.dh: jméno, MAC, MB za hodinu, MB za 10 min)
    RD = data.get("rt_devs") or {}
    x_ = next((r for r in RD.get("dh") or [] if r[2] >= float(cfg.get("data_zarizeni_MB") or 50) and r[3] >= 1), None) \
        if now.timestamp() - (RD.get("t") or 0) < 900 else None
    alarm(st, topic, "data_dev", bool(x_), f"📶 Odpoj {nm_d(x_[1]) if x_ else ''} od Wi‑Fi chaty",
          f"Za poslední hodinu stáhlo {x_[2]:.0f} MB, zbývá {max(0, rem):.0f} MB do {do_}" if x_ else "", 5, "warning",
          ok_title="✓ Zařízení už data nestahuje")
    data["dqdev"] = {"since": data.get("netd_since"), "rows": sorted(
        [[(data.get("netd_n") or {}).get(m_, ""), m_, round(p_ / 1e6, 1), round(t_ / 1e6, 1)] for m_, (p_, t_) in dev_.items()],
        key=lambda r: -r[2])[:20]}
    data["dq"] = {"t0": int(a.timestamp()), "t1": int(b.timestamp()), "lim": lim, "used": round(used, 1), "rem": round(rem, 1),
                  "avg": round(avg, 1) if avg else None, "fc": round(rem - avg * left_d, 0) if avg else None,
                  "off": q.get("off"), "anc_t": q.get("anc_t"), "rows": rows}
    print(f"Data za období od {a:%d. %m.}: {used:.0f} / {lim:.0f} MB, zbývá {rem:.0f} MB"
          + (f", tempo {avg:.0f} MB/den" if avg else ""))
    # rozpad po dnech (router / z toho Raspberry, Flip, zbytek = kamery a ostatní) a po hodinách za 48 h – pro rozbor
    print("Data po dnech (MB, router | Raspberry | Flip | ostatní): " + "; ".join(
        f"{r[0][8:]}.{r[0][5:7]}. {r[1]:.0f}|{min(r[2], r[1]):.0f}|{r[3]:.0f}|{max(0, r[1] - min(r[2], r[1]) - r[3]):.0f}" for r in rows[-10:]))
    # 6.441 (rozbor spotřeby po dnech, jen do záznamu): Wh za den po zásuvkách (z přírůstků počítadel Tapo) + body se špičkou měniče
    try:
        nm_ = data.get("plug_names") or {}
        dk_ = sorted(data.get("days") or {})[-6:]
        print("Zásuvky po dnech (Wh): " + " ‖ ".join(f"{k_[8:]}.{k_[5:7]}. " + ", ".join(
            f"{(nm_.get(i_) or i_)[:10]} {v_:.0f}" for i_, v_ in sorted(((data['days'][k_].get('tp') or {}).items()), key=lambda x: -x[1]) if v_ >= 5)
            for k_ in dk_))
        sp_ = [p_ for p_ in data.get("points") or [] if (p_.get("mw") or 0) > 400 and p_["t"] >= now.timestamp() - 5 * 86400]
        print("Body se špičkou měniče > 400 W (5 dní): " + (", ".join(f"{datetime.fromtimestamp(p_['t'], TZ):%d.%m. %H:%M} {p_['mw']:.0f} W" for p_ in sp_[:30]) or "žádné"))
    except Exception as e_:
        print("Zásuvky po dnech:", e_)
    hb = {}
    for p_ in data.get("points") or []:
        if p_.get("nr") and p_["t"] >= now.timestamp() - 48 * 3600:
            hh = datetime.fromtimestamp(p_["t"], TZ).strftime("%d. %H")
            hb[hh] = hb.get(hh, 0) + p_["nr"] / 1e6
    if hb:
        print("Data po hodinách 48 h (MB): " + ", ".join(f"{k}h {v:.0f}" for k, v in hb.items()))

def ips(txt):
    import re
    return [x for x in re.split(r"[,;\s]+", str(txt or "")) if x]


# ---- 5.113: z čeho chata jede – jeden výpočet ze změřených údajů, nic se nedomýšlí ----
#   "s" = ze solární baterie (zásuvka za měničem > 3 W)
#   "r" = z River (měnič nedodává – zásuvka za ním ≤ 3 W, nebo Victron hlásí OFF – a zásuvka River > 3 W)
#   "0" = nic neodebírá (měnič nedodává a River také ne)
#   "?" = nevíme: zásuvka za měničem neodpověděla, i když Victron hlásí, že měnič běží (= výpadek spojení se zásuvkou),
#         nebo nevíme nic o River
# 5.119: zásuvka za měničem neodpoví i tehdy, když je měnič vypnutý (nemá proud) – a vypnutý měnič se často vůbec neozve
# ani přes Bluetooth. Victron mlčí + River dodává = chata na River (28. 10. 22:00 přišlo „přepni na River“, i když
# chata hodinu jela z River – 5.113 to bralo jako „nevíme“). „Nevíme“ jen když Victron hlásí, že měnič běží.
def cabin_src(mw, rw, vst=None):
    """mw = W zásuvky za měničem (None = neodpověděla), rw = součet W zásuvek River (None = žádná neodpověděla),
    vst = stav Victronu z čerstvého měření (do 20 min) nebo None (Victron se neozval)."""
    if mw is not None and mw > 3:
        return "s"
    if mw is None and vst is None:                    # zásuvka i Victron mlčí: River dodává = River, jinak nevíme
        return "r" if rw is not None and rw > 3 else "?"
    if mw is None and str(vst).upper() != "OFF":
        return "?"                                    # měnič běží, jen jeho zásuvka neodpověděla
    if rw is None:
        return "?"
    return "r" if rw > 3 else "0"


def river_w(tp, rids):
    """Součet W zásuvek River v bodě; None, když žádná neodpověděla."""
    vals = [tp[i] for i in rids if (tp or {}).get(i) is not None]
    return round(sum(vals), 1) if vals else None


def vic_state(inv):
    """Stav Victronu, jen když je čerstvý (Brána posílá „st“ jen z měření mladšího 30 min; „age“ = stáří)."""
    if not inv or not inv.get("st"):
        return None
    return str(inv["st"]).upper() if (inv.get("age") or 0) <= 1200 else None


_DATA = None                     # 6.91: data běhu (River z EcoFlow pro inv_src)


def ef_plug_w(pid, cfg):
    """6.91 (večerní kontrola 25. 11.: Tapo (2) na výstupu ŽLUT neodpovídalo, EcoFlow hlásilo výstup 70 W – hlídač psal
    „zdroj ?“; Petr: „když je River vypnutá, zásuvka v ní odpovídat nemůže – logické“): výstup River z EcoFlow pro zásuvku
    na jejím výstupu. River online → její výstup (W); River offline (vypnutá) → 0; nevíme, která River → None."""
    try:
        rv = [r for r in ((_DATA or {}).get("rivers") or []) if not r.get("gen") and r.get("sn")]
        r = river_for_plug(pid, ((_DATA or {}).get("plug_names") or {}).get(pid), rv, cfg)
        if not r:
            return None
        return max(0.0, float(r.get("out_w") or 0) - float(r.get("car_w") or 0)) if r.get("online") else 0.0   # bez 12 V výstupu
    except Exception:
        return None


def inv_src(inv, cfg):
    """Z čeho chata jede podle jedné zprávy Flipu (aktuální stav i doplněné body)."""
    if not inv:
        return None
    by = {str(p.get("ip")): p for p in inv.get("tp", []) if p.get("ip")}
    mip = str(cfg.get("zasuvka_menic") or inv.get("mip") or "1")
    mw = inv.get("mw")
    if mw is None and (by.get(mip) or {}).get("w") is not None:
        mw = by[mip]["w"]
    tw_ = {k: v.get("w") for k, v in by.items()}
    for pid in ips(cfg.get("zasuvky_river")):          # 6.91: mlčící zásuvka River → výstup té River z EcoFlow
        if tw_.get(pid) is None:
            e_ = ef_plug_w(pid, cfg)
            if e_ is not None:
                tw_[pid] = e_
    rw_ = river_w(tw_, ips(cfg.get("zasuvky_river")))
    # 5.201: zásuvka měniče zmizela ze sítě (Flip hlásí „gone“ = bez proudu – přepínač ji odpojil) a River dodává → chata na River
    # 5.259: i když ji Flip v seznamu vůbec nemá (po restartu ji ještě nenašel) – dřív „nevíme“ a River výdrž chyběla
    if mw is None and ((by.get(mip) or {}).get("gone") or mip not in by) and rw_ is not None and rw_ > 3:
        return "r"
    return cabin_src(mw, rw_, vic_state(inv))


def pt_src(p, cfg):
    """Z čeho chata jela v bodě historie. Body od 5.113 mají „cs“ zapsané při měření (i se stavem Victronu).
    Starší body: stejné pravidlo, ale bez Victronu; tam se jako dřív bere „zásuvka za měničem neodpověděla a
    River dodává“ = River (jinak by celá starší historie nocí na River byla „nevíme“). None = bod bez dat z Flipu."""
    if p.get("cs") and not (p["cs"] == "?" and "vs" not in p):
        return p["cs"]                                # 5.119: „?“ z 5.113–5.118 (bez stavu Victronu) se přepočítá
    tp = p.get("tp")
    if tp is None and p.get("mw") is None:
        return None
    mip = str(cfg.get("zasuvka_menic") or "1")
    mw = p.get("mw") if p.get("mw") is not None else (tp or {}).get(mip)
    return cabin_src(mw, river_w(tp or {}, ips(cfg.get("zasuvky_river"))))    # starší body: stav Victronu neznáme


def inv_from_msg(last, now, cfg=None):
    """Jedna zpráva Flipu (ntfy) → slovník měniče a zásuvek (bez zápisu do data)."""
    try:
        body = json.loads(last.get("message") or "{}")
    except ValueError:
        return None
    t_msg = int(last.get("time") or now.timestamp())
    try:                                   # Flip 1.3.4+: čas měření (zpráva mohla odejít později z fronty)
        t_meas = int(body.get("ts") or 0)
    except (TypeError, ValueError):
        t_meas = 0
    inv = {"t": t_meas if 0 < t_meas <= t_msg + 60 and t_msg - t_meas < 2 * 86400 else t_msg}
    try:
        if float(body.get("lw", -1)) >= 0 and ok_val("inv_w", body["lw"]) is not None:
            inv["lw"] = round(float(body["lw"]), 1)
    except (TypeError, ValueError):
        pass
    if isinstance(body.get("age"), (int, float)):
        inv["age"] = int(body["age"])
    for k in ("w", "max", "v"):
        try:
            x = float(body[k])
            if x >= 0 and (k != "v" or x > 5):   # -1 / 0 = měnič zatím nic nevyslal
                if ok_val("inv_v" if k == "v" else "inv_w", x) is not None:     # 5.115: rozsah
                    inv[k] = round(x, 2)
        except (KeyError, TypeError, ValueError):
            pass
    ph = body.get("ph")
    if isinstance(ph, dict) and ph.get("b") is not None and ph["b"] >= 0 and ok_val("pct", ph["b"]) is not None:
        inv["ph"] = {"b": ph.get("b"), "c": ph.get("c"), "t": ph.get("t")}
    if isinstance(body.get("fc"), dict):                 # 1.6: řízení nabíjení Flipu (stav zásuvky a proč)
        inv["fc"] = body["fc"]
    if isinstance(body.get("rst"), dict):                # 1.9.11: první měření po plánovaném restartu Brány
        inv["rst"] = body["rst"]
    else:
        inv.pop("rst", None)
    if isinstance(body.get("rc"), dict):                 # 1.9: řízení nabíjení routeru (stav zásuvky a proč)
        inv["rc"] = body["rc"]
    else:
        inv.pop("rc", None)
    if body.get("tpne"):                                 # 7.10: kdo je na Wi‑Fi a odmítá přihlášení [[adresa, MAC, proč]]
        inv["tpne"] = body["tpne"]
    else:
        inv.pop("tpne", None)
    if isinstance(body.get("rt"), dict):                 # 1.7: baterie routeru M7000 (jen čtení)
        inv["rt"] = {k: body["rt"].get(k) for k in ("b", "c", "err", "net") if body["rt"].get(k) is not None}
    if isinstance(body.get("nb"), dict):                 # 1.9.3: data přenesená Flipem (aplikace Brána / celý telefon)
        inv["nb"] = {k: body["nb"].get(k) for k in ("up", "app", "ph", "mob") if body["nb"].get(k) is not None}
    else:
        inv.pop("nb", None)
    th = body.get("th")                                   # 1.5: teploměry Xiaomi [{n, t, h, b, age}]
    if isinstance(th, list):
        import re as _re                                  # 5.10: jméno bez čárek / středníků na krajích („, ,Lednice“)
        inv["th"] = [{"n": _re.sub(r"^[\s,;:.]+|[\s,;:.]+$", "", str(x.get("n")))[:30], "t": ok_val("temp", x.get("t")), "h": ok_val("hum", x.get("h")), "b": ok_val("pct", x.get("b")),
                      "tm": int(inv.get("t") or 0) - int(x.get("age") or 0), "sn": x.get("sn"), "ok": x.get("ok")}
                     for x in th if isinstance(x, dict) and x.get("n")]   # 1.7.7: sn/ok = zachyceno/přečteno
    if isinstance(body.get("pdown"), list):            # 5.104 / Brána 1.9.16: výpadky obnovené prohledáním sítě
        inv["pdown"] = [{k: str(x.get(k))[:60] for k in ("ip", "n", "ow")} | {"back": bool(x.get("back"))}
                        for x in body["pdown"] if isinstance(x, dict)][:10]
    tp = body.get("tp")
    if isinstance(tp, list):
        inv["tp"] = [{k: p.get(k) for k in ("n", "w", "wh", "on", "err", "ip", "off", "nm", "a", "since", "gone", "d", "lt", "ow", "mac") if p.get(k) is not None}
                     for p in tp if isinstance(p, dict)][:48]   # 5.195: dřív [:16] – 17. zásuvka (9 Flip) se ztrácela
        for p in inv["tp"]:                               # 5.115: W a počítadlo zásuvky mimo rozsah = nevíme
            for k, rk in (("w", "plug_w"), ("wh", "plug_wh")):
                if k in p and ok_val(rk, p[k]) is None:
                    p.pop(k)
        # zásuvka se pozná podle čísla v první závorce jména („(3) (R) River…“), ne podle IP – i se starším Flipem
        import re as _re
        for p in inv["tp"]:
            m = _re.match(r"\s*\((\d{1,3})\)", str(p.get("n") or ""))
            if m and str(p.get("ip")) != str(int(m.group(1))):
                p["a"] = p.get("a") or p.get("ip")
                p["ip"] = str(int(m.group(1)))
            elif not m and p.get("n"):                    # 5.198: bez čísla (žárovky) – stejné jméno = stejné zařízení
                c_ = DEV_ALIAS.setdefault(_dev_norm(p["n"]), str(p.get("ip")))
                if c_ != str(p.get("ip")):
                    p["a"] = p.get("a") or p.get("ip")
                    p["ip"] = c_
        named_ = {str(p.get("ip")) for p in inv["tp"] if p.get("n")}
        inv["tp"] = [p for p in inv["tp"] if p.get("n") or str(p.get("ip")) not in named_]   # stará nedostupná adresa téhož
    if body.get("wifi") is not None:
        inv["wifi"] = int(body["wifi"])
    if body.get("av"):
        inv["av"] = str(body["av"])[:12]       # verze aplikace na Flipu
    for k in ("st", "al"):
        if body.get(k) not in (None, ""):
            inv[k] = str(body[k])[:40]
    # Spotřeba ze zásuvek Tapo (skutečné W): za měničem (solární baterie) + na River (zimní provoz).
    # Victron měří VA (u malých zátěží víc) – necháme ho pro informaci.
    cfg = cfg or DEFAULTS
    by_ip = {p.get("ip"): p for p in inv.get("tp", []) if p.get("ip")}
    menic = by_ip.get(str(cfg.get("zasuvka_menic") or "").strip())
    # 5.173: záloha podle názvu jen když zásuvka měniče není nastavená. Když je nastavená (1) a chybí (měnič vypnutý →
    # zásuvka bez proudu), dřív se podle „220“ v názvu vzala zásuvka River „(2) ZLUTA ECFLW 220V“ → „chata jede ze soláru“.
    if not menic and not str(cfg.get("zasuvka_menic") or "").strip():
        import re
        skip_ = set(ips(cfg.get("zasuvky_river"))) | {str(cfg.get("zasuvka_generator") or "")}
        menic = next((p for p in inv.get("tp", []) if str(p.get("ip")) not in skip_
                      and re.search(r"m[eě]ni[cč]|inverter|220|230", str(p.get("n", "")), re.I)), None)
    rivers = [by_ip[i] for i in ips(cfg.get("zasuvky_river")) if i in by_ip]
    gen = by_ip.get(str(cfg.get("zasuvka_generator") or "").strip())
    if menic:
        inv["mip"] = menic.get("ip")     # i když je vypnutá (zimní provoz: měnič vypnutý)
    if menic and menic.get("w") is not None:
        if "w" in inv:
            inv["va"] = inv["w"]
        inv["mw"] = menic["w"]           # odběr ze solární baterie (přes měnič)
        inv["w"], inv["src"] = menic["w"], "tapo"
    rw = [p["w"] for p in rivers if p.get("w") is not None]
    if rw:
        inv["rw"] = round(sum(rw), 1)    # odběr z River (zimní provoz)
        inv["w"] = round((inv.get("mw") or 0) + inv["rw"], 1)
        inv["src"] = "tapo"
    if gen and (gen.get("w") is not None or gen.get("wh") is not None):
        inv["gen"] = {"w": gen.get("w"), "wh": gen.get("wh"), "off": gen.get("off"), "since": gen.get("since"), "gone": gen.get("gone")}
    if "w" not in inv and not inv.get("tp") and "ph" not in inv:
        return None
    return inv


def wake_flip(topic, wait_s=110):
    """Nouzové „změř hned“ (tlačítko ⚡ Načíst na webu): pošle zprávu na <topic>-wake, Flip (1.3.5+) drží
    spojení a hned změří a odešle. Počká, až nová data z Flipu dorazí (nejvýš wait_s)."""
    t0 = int(time.time())
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://ntfy.sh/{topic}-wake", data=b"mer", method="POST",
                                                      headers={"Priority": "1"}), timeout=15).read()
    except Exception as e:
        print("Probuzení Flipu:", e)
        return
    while time.time() - t0 < wait_s:
        time.sleep(10)
        try:
            lines = urllib.request.urlopen(f"https://ntfy.sh/{topic}-menic/json?poll=1&since={t0}", timeout=15).read().decode().splitlines()
            if any('"event":"message"' in ln for ln in lines):
                print(f"Flip odpověděl za {int(time.time() - t0)} s")
                return
        except Exception:
            pass
    if wait_s:
        print("Flip na probuzení neodpověděl (starší verze, spí nebo bez internetu)")


def gw_name(cfg, gen=False):
    """6.432 (Petr 18. 12.: v upozornění „Flip data posílá“, přitom data chodí z Raspberry): jméno zařízení, které na chatě posílá data –
    jedno místo pro všechny texty (Raspberry, dokud zdroj_dat = raspberry; jinak Flip / Flipu)."""
    return "Raspberry" if pi_source(cfg) else ("Flipu" if gen else "Flip")


def pi_source(cfg):
    """6.258: hlídač bere data z Raspberry (nastavení zdroj_dat = raspberry), jinak z Flipu."""
    return str((cfg or {}).get("zdroj_dat") or "flip").strip().lower().startswith("r")


def read_inverter(data, topic, now, cfg=None):
    """Poslední zpráva z ESP32 u měniče (posílá do ntfy tématu <NTFY_TOPIC>-menic každých 10 min).

    Formát zprávy: JSON {"w": průměr VA, "max": max VA, "v": napětí baterie, "st": stav, "al": alarm}.
    """
    # 6.258 (krok 7c, Petr: „dokončíme migraci z Flipu, ať se ho zbavíme“): zdroj_dat = raspberry → stejné zprávy z balíků
    # dat Raspberry (prostředník, posledních 20) místo Flipu; Flip se pak vůbec nečte
    if pi_source(cfg):
        st = data.setdefault("state", {})
        pk = [P for P in data.get("pi_pkts") or [] if isinstance(P, dict) and P.get("ts")]
        msgs = [{"event": "message", "time": int(P["ts"]), "message": json.dumps(P)} for P in pk]
        seen = {}
        for m in msgs + (st.get("flip_last") or []):
            seen.setdefault(m.get("message"), m)
        msgs = sorted((m for m in seen.values() if now.timestamp() - int(m.get("time") or 0) < 12 * 3600), key=lambda m: int(m.get("time") or 0))
        if not msgs:
            print("Data z Raspberry: žádný balík (prostředník)")
            return None
        st["flip_last"] = [{"event": "message", "time": m.get("time"), "message": m.get("message")} for m in msgs[-2:]]
        inv = inv_from_msg(msgs[-1], now, cfg)
        if inv is None:
            return None
        inv["src_pi"] = 1
        data["_inv_msgs"] = msgs
        for m in reversed(msgs):
            try:
                b_ = json.loads(m.get("message") or "{}")
                if float(b_.get("v") or 0) > 5:
                    data["vic_t"] = int(b_.get("ts") or m.get("time")) - int(b_.get("age") or 0)
                    break
            except (ValueError, TypeError):
                pass
        if len(msgs) >= 2:
            try:
                prev = inv_from_msg(msgs[-2], now, cfg)
                dt = inv["t"] - prev["t"] if prev else 0
                if prev and 100 <= dt <= 1800:
                    pw = {p.get("ip"): p.get("wh") for p in prev.get("tp", []) if p.get("wh") is not None}
                    avg = {p["ip"]: round((p["wh"] - pw[p["ip"]]) * 3600 / dt, 1) for p in inv.get("tp", [])
                           if p.get("wh") is not None and pw.get(p.get("ip")) is not None and p["wh"] >= pw[p["ip"]]}
                    if avg:
                        inv["avg"], inv["avg_dt"] = avg, int(dt)
            except Exception as e:
                print("Průměr zásuvek:", e)
        data["inverter"] = inv
        print(f"Měnič (Raspberry): {fmt(inv.get('w'))} W (max {fmt(inv.get('max'))}), {fmt(inv.get('v'), 2)} V, {inv.get('st', '')}")
        return inv
    url = f"https://ntfy.sh/{topic}-menic/json?poll=1&since=12h"
    lines = []
    try:
        lines = urllib.request.urlopen(url, timeout=20).read().decode().strip().splitlines()
    except Exception as e:
        print("Měnič (ntfy):", e)
    msgs = []
    for ln in lines:
        try:
            m = json.loads(ln)
            if m.get("event") == "message":
                msgs.append(m)
        except ValueError:
            pass
    # Flip 1.4+: data přímo ve spuštění z GitHubu (parametr „flip“ = pole zpráv); ntfy jen záloha.
    # Poslední dvě zprávy si hlídač pamatuje (běhy bez dat z Flipu – plán, cron-job.org – pak mají z čeho brát).
    st = data.setdefault("state", {})
    gh = []
    raw = os.environ.get("FLIP_DATA", "").strip()
    if raw.startswith("gz:"):                              # 6.114 (Brána 1.9.19): zprávy zkomprimované (gzip + base64)
        try:
            import gzip
            raw = gzip.decompress(base64.b64decode(raw[3:])).decode("utf-8")
        except Exception as e:
            print("Data z Flipu (gz):", e)
            raw = ""
    if raw:
        try:
            for s_ in json.loads(raw):
                b_ = json.loads(s_)
                gh.append({"event": "message", "time": int(b_.get("ts") or time.time()), "message": s_})
            st["flip_gh"] = int(now.timestamp())
            print(f"Flip přes GitHub: {len(gh)} zpráv")
            # 6.114: potvrzení přijatých zpráv (čas měření) – Brána 1.9.19 pak pošle každou zprávu jen jednou (znovu jen nepotvrzenou)
            ack_ = set(st.get("flip_ack") or []) | {int(m["time"]) for m in gh}
            st["flip_ack"] = sorted(t_ for t_ in ack_ if now.timestamp() - t_ < 3 * 3600)[-40:]
        except (ValueError, TypeError) as e:
            print("Data z Flipu (GitHub):", e)
    seen = {}
    for m in msgs + (st.get("flip_last") or []) + gh:
        seen.setdefault(m.get("message"), m)            # stejná zpráva z více cest jen jednou
    msgs = [m for m in seen.values() if now.timestamp() - int(m.get("time") or 0) < 12 * 3600]
    if not msgs:
        return None

    def _mt(m):
        try:
            return int(json.loads(m.get("message") or "{}").get("ts") or m.get("time") or 0)
        except (ValueError, AttributeError, TypeError):
            return int(m.get("time") or 0)
    msgs.sort(key=_mt)                     # podle času měření (zprávy z fronty Flipu chodí opožděně)
    st["flip_last"] = [{"event": "message", "time": m.get("time"), "message": m.get("message")} for m in msgs[-2:]]
    last = msgs[-1]
    inv = inv_from_msg(last, now, cfg)
    if inv is None:
        return None
    data["_inv_msgs"] = msgs               # všechny zprávy za 12 h – doplnění mezer mezi běhy hlídače
    # kdy naposledy přišla data z Victronu (Bluetooth) – web ukáže, když dlouho nechodí
    for m in reversed(msgs):
        try:
            b_ = json.loads(m.get("message") or "{}")
            if float(b_.get("v") or 0) > 5:
                data["vic_t"] = int(b_.get("ts") or m.get("time")) - int(b_.get("age") or 0)
                break
        except (ValueError, TypeError):
            pass
    # průměrný příkon každé zásuvky za posledních ~10 min z jejího počítadla energie (dvě poslední zprávy):
    # okamžitá hodnota může být krátká špička, průměr ukáže, co opravdu odtéká z baterie
    if len(msgs) >= 2:
        try:
            prev = inv_from_msg(msgs[-2], now, cfg)
            dt = inv["t"] - prev["t"] if prev else 0
            if prev and 300 <= dt <= 1800:
                pw = {p.get("ip"): p.get("wh") for p in prev.get("tp", []) if p.get("wh") is not None}
                avg = {}
                for p in inv.get("tp", []):
                    a, b = pw.get(p.get("ip")), p.get("wh")
                    if a is not None and b is not None and b >= a:
                        avg[p["ip"]] = round((b - a) * 3600 / dt, 1)
                if avg:
                    inv["avg"], inv["avg_dt"] = avg, int(dt)
        except Exception as e:
            print("Průměr zásuvek:", e)
    data["inverter"] = inv
    print(f"Měnič: {fmt(inv.get('w'))} W (max {fmt(inv.get('max'))}), {fmt(inv.get('v'), 2)} V, {inv.get('st', '')}")
    return inv


def read_plug_history(data, topic):
    """Hodinová spotřeba zásuvky za měničem, kterou jednou denně pošle Flip: {"d": {"YYYY-MM-DD": [24× Wh]}}."""
    try:
        lines = urllib.request.urlopen(f"https://ntfy.sh/{topic}-menic-hist/json?poll=1&since=12h", timeout=20).read().decode().splitlines()
    except Exception as e:
        print("Historie zásuvky (ntfy):", e)
        return
    hourly = data.setdefault("plug_hourly", {})
    n = 0
    for ln in lines:
        try:
            m = json.loads(ln)
            if m.get("event") != "message":
                continue
            body = json.loads(m.get("message") or "{}")
        except ValueError:
            continue
        for dk, arr in (body.get("d") or {}).items():
            if isinstance(arr, list) and len(arr) == 24:
                if hourly_merge(hourly, dk, arr, datetime.now(TZ).strftime("%Y-%m-%d")):
                    n += 1
    for dk in sorted(hourly)[:-400]:
        hourly.pop(dk)
    if n:
        print(f"Historie zásuvky: {n} dní")


def read_tp_history(data, topic, cfg):
    """Hodinová energie, kterou si pamatují samy zásuvky (Flip ji posílá do <topic>-tp-hist).
    Opraví denní součty zásuvek a zpětně doplní / opraví běhy generátoru, které Flip nezachytil."""
    try:
        lines = urllib.request.urlopen(f"https://ntfy.sh/{topic}-tp-hist/json?poll=1&since=24h", timeout=20).read().decode().splitlines()
    except Exception as e:
        print("Historie zásuvek (ntfy):", e)
        return
    th = data.setdefault("tp_hist", {})
    changed = set()
    for ln in lines:
        try:
            m = json.loads(ln)
            if m.get("event") != "message":
                continue
            body = json.loads(m.get("message") or "{}")
        except ValueError:
            continue
        pid = str(body.get("id") or "")
        for dk, arr in (body.get("h") or {}).items():
            if pid and isinstance(arr, list) and 23 <= len(arr) <= 25:          # 5.19: den změny času má 23 / 25 h
                if hourly_merge(th.setdefault(pid, {}), dk, arr, datetime.now(TZ).strftime("%Y-%m-%d")):
                    changed.add((pid, dk))
    for pid in th:
        for dk in sorted(th[pid])[:-HIST_KEEP_DAYS]:     # 5.112: dlouhodobý zdroj (dřív 14 dní)
            th[pid].pop(dk)
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    for pid, dk in changed:
        arr = th[pid][dk]
        tot = sum(x for x in arr if x)
        day = data["days"].setdefault(dk, {})
        tp = day.setdefault("tp", {})
        cur = tp.get(pid)
        new = max(cur or 0, tot) if dk == today else tot          # minulé dny: zásuvka má pravdu…
        if dk != today and cur and cur >= 100 and tot < 0.6 * cur:
            continue                                               # …ale ne, když z historie zmizela energie (nuly)
        if cur is None or abs(new - cur) > 5:
            tp[pid] = round(new, 1)
            if cur is not None and dk != today:
                log("ev", f"Zásuvka ({pid}) {dk}: opraveno {fmt(cur / 1000, 2)} → {fmt(new / 1000, 2)} kWh podle historie zásuvky")
    try:                                                   # 5.206: kontrola – odkud je denní energie zásuvek River
        tpd_ = (data["days"].get(today) or {}).get("tp") or {}
        print("Zásuvky teď: " + ", ".join(f"({p_.get('ip')}) {str(p_.get('n') or '')[:22]} {fmt(p_.get('w'))} W{'' if p_.get('on') != 0 else ' vyp'}"
                                          for p_ in (data.get("inverter") or {}).get("tp") or [] if not p_.get("lt")))
        nej_ = [f"{str(p_.get('n') or p_.get('ip'))[:24]} .{p_.get('a')} – {p_.get('ow') or p_.get('err') or 'bez důvodu'}"
                for p_ in (data.get("inverter") or {}).get("tp") or [] if p_.get("off") or p_.get("err")]
        if nej_:                                           # 7.04: proč se zásuvka / světlo nepřečetlo
            print("Tapo – nejde přečíst: " + " | ".join(nej_))
        print("Zásuvky River dnes: " + ", ".join(f"({i}) {fmt((tpd_.get(i) or 0) / 1000, 2)} kWh, historie zásuvky "
              f"{fmt(sum(x for x in ((th.get(i) or {}).get(today) or []) if x) / 1000, 2)} kWh" for i in ips(cfg.get("zasuvky_river"))))
    except Exception as e:
        print("Zásuvky River dnes:", e)
    gip = str(cfg.get("zasuvka_generator") or "").strip()
    if gip and gip in th:
        gen_from_history(data, th[gip])
    prace_stats(data, cfg)


def prace_stats(data, cfg):
    """6.263 (Petr: „zásuvku 9 využiju – PC a nabíjení, jmenuje se Práce; statistiky se musí počítat zvlášť“): energie po
    dnech od prace_od – dřív na zásuvce nabíjel Flip. Den začátku jen hodiny od začátku (hodinová historie zásuvky),
    další dny denní součet zásuvky. data["prace"] = {id, od, days: {den: Wh}}."""
    pid = str(cfg.get("zasuvka_prace") or "").strip()
    od = str(cfg.get("prace_od") or "").strip()
    if not pid or not od:
        data.pop("prace", None)
        return
    try:
        t0 = datetime.strptime(od, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    except ValueError:
        return
    d0 = t0.strftime("%Y-%m-%d")
    hist = (data.get("tp_hist") or {}).get(pid) or {}
    days = {}
    for dk, day in sorted((data.get("days") or {}).items()):
        if dk < d0:
            continue
        v = ((day.get("tp") or {}).get(pid))
        if dk == d0:
            arr = hist.get(dk)
            v = sum(x for x in arr[t0.hour + (1 if t0.minute >= 30 else 0):] if x and x > 0) if arr else None
        if v is not None:
            days[dk] = round(v, 1)
    data["prace"] = {"id": pid, "od": od, "days": days}


def gen_from_history(data, hist):
    """Běhy generátoru z hodinové historie jeho zásuvky: doplní chybějící, opraví energii u zaznamenaných."""
    log_ = data.setdefault("gen_log", [])
    now = datetime.now(TZ)
    for dk in sorted(hist):
        arr = hist[dk]
        base = datetime.strptime(dk, "%Y-%m-%d").replace(tzinfo=TZ)
        blocks, cur = [], None
        for hh, wh in enumerate(arr):
            if wh and wh > 3:
                if cur and cur[1] == hh:
                    cur[1], cur[2] = hh + 1, cur[2] + wh
                else:
                    cur = [hh, hh + 1, wh]
                    blocks.append(cur)
            else:
                cur = None
        for h0, h1, wh in blocks:
            # 5.19: hodiny od půlnoci skutečně uplynulé (ne „na ciferníku“) – v den změny času se jinak posune o hodinu
            t0 = base.timestamp() + h0 * 3600
            t1 = base.timestamp() + h1 * 3600
            if t1 > now.timestamp() - 600:
                continue                                         # hodina ještě běží – vyhodnotit později
            ov = [r for r in log_ if r["t0"] < t1 + 600 and r["t1"] > t0 - 600]
            if ov:
                r = ov[0]
                r["wh_h"] = round(wh, 1)
                if not r.get("wh") or abs(r["wh"] - wh) > max(20, wh * 0.1):
                    r["wh_old"], r["wh"], r["kor"] = r.get("wh"), round(wh, 1), True
            else:
                log_.append({"t0": int(t0), "t1": int(t1), "wh": round(wh, 1), "rv": {}, "src": "hist", "kor": True})
                log("ev", f"Generátor: doplněn běh {dk} {datetime.fromtimestamp(t0, TZ).strftime('%H:%M')}–{datetime.fromtimestamp(t1, TZ).strftime('%H:%M')} ({fmt(wh / 1000, 2)} kWh) z historie zásuvky")
    log_.sort(key=lambda r: r["t0"])
    del log_[:-60]


def check_gateway(inv, st, now, topic, cfg):
    """Brána na chatě (telefon / ESP32): mlčí? má telefon vybitou baterii?"""
    if inv:
        st["gw_seen"] = True
    fresh = bool(inv) and now.timestamp() - inv["t"] < 1800
    if st.get("gw_fresh") is not None and fresh != st["gw_fresh"]:
        if not cfg["brana_hlidat"]:
            log("ev", "Brána (Flip) zase posílá data" if fresh else "Brána (Flip) přestala posílat data")
    st["gw_fresh"] = fresh
    if pi_source(cfg):                                  # 6.258: data z Raspberry – jeho ticho hlídá „Raspberry se neozývá“
        alarm(st, topic, "gw", False, ok_title=False)
        return
    if not cfg["brana_hlidat"] or not st.get("gw_seen"):
        return
    age = (now.timestamp() - inv["t"]) / 60 if inv else 99999
    lim = cfg["brana_ticho_min"] or 60
    # 5.95: kategorie 1 – Brána neposílá data (pokrývá i „po restartu se neozvala“)
    pl = st.get("ph_last") or {}
    bt = f" Naposledy měl baterii {pl['b']:.0f} %{' (nabíjel se)' if pl.get('c') else ' a nenabíjel se'}." if pl.get("b") is not None else ""
    alarm(st, topic, "gw", age > lim, "📵 Brána na chatě neposílá data",
          f"Flip se neozval {'přes 12 h' if age > 700 else f'{age:.0f} min'}.{bt} Vybitý, vypnutá Wi-Fi, nebo ho Android uspal?", 4, "warning",
          ok_title="✓ Brána na chatě zase posílá", ok_msg="Data z Flipu znovu chodí.")
    st["gw_silent"] = age > lim
    # 5.77: plánovaný restart Brány – v pořádku jen do souhrnu, problém zprávou
    rs = (inv or {}).get("rst") if inv else None
    if rs and rs.get("t") and st.get("rst_rep") != rs["t"]:
        st["rst_rep"] = rs["t"]
        bad = []
        # 5.230 (Petr: „Bluetooth nejde, nevidí zásuvku (1)“ – vždyť chata jede na River): měnič vypnutý → nevysílá
        # Bluetooth a zásuvka za ním nemá proud; to je v pořádku
        on_river = inv_src(inv, cfg) == "r"
        if not rs.get("ble_ok") and not on_river:
            bad.append(f"Bluetooth (měnič Victron) nejde – {rs.get('ble_err') or 'žádná data'}")
        need = ips(cfg.get("zasuvky_stale"))
        mip = str(cfg.get("zasuvka_menic") or "1")
        by = {str(p.get("ip")): p for p in inv.get("tp", [])}
        inv_off = on_river or str(inv.get("st") or "").upper() not in ("", "INVERTING")
        miss = [f"({i})" for i in need if not (i == mip and inv_off)
                and (i not in by or by[i].get("off") or by[i].get("err") is not None)]
        if miss:
            bad.append(f"nevidí zásuvky {', '.join(miss)}")
        hm_ = datetime.fromtimestamp(rs["t"], TZ).strftime("%H:%M")
        if bad:
            ntfy(topic, "⚠️ Brána po restartu nefunguje celá", f"Restart {hm_}. " + "; ".join(bad), 4, "warning")
        else:
            digest(st, f"✓ Brána restartována {hm_} – vše v pořádku")
    # 5.67 / 5.95: Flip posílá jen záložní cestou (ne přes GitHub) → do souhrnu
    gh_age = (now.timestamp() - (st.get("flip_gh") or 0)) / 60
    if inv and age <= lim and st.get("flip_gh") and gh_age > 90 and not st.get("gw_nogh"):
        digest(st, "🐢 Flip neposílá data přes GitHub",
               f"Naposledy před {fmt_h(gh_age / 60)} – nejspíš prošlý GitHub token v Bráně.")
        st["gw_nogh"] = True
    elif gh_age <= 30:
        st["gw_nogh"] = False
    # Flip mimo Wi‑Fi (na mobilních datech) → nevidí zásuvky (kategorie 1; zásuvky se pak zvlášť nehlásí)
    wifi_off = bool(inv and age <= lim and inv.get("wifi") == 0)
    alarm(st, topic, "wifi", wifi_off, "📶 Flip není na Wi‑Fi chaty",
          "Posílá přes mobilní data, takže nevidí zásuvky Tapo (spotřeba, River, generátor, automatika).\n"
          "Připoj ho na Flipu zpět k Wi‑Fi; v nastavení Wi‑Fi vypni „přepínání na mobilní data“.", 4, "warning",
          ok_title="✓ Flip je zase na Wi‑Fi chaty")
    st["gw_nowifi"] = wifi_off
    ph = (inv or {}).get("ph")
    if ph and ph.get("b") is not None:
        st["ph_last"] = {"b": ph["b"], "c": bool(ph.get("c")), "t": inv["t"]}
    # 5.95: Flip pod 20 % a nenabíjí se – jedno upozornění (nabíjení nad 30 % řídí hlídač schválně)
    if ph and ph.get("b") is not None and age <= lim:
        b, chg = ph["b"], bool(ph.get("c"))
        on_ = "flip_low" in (st.get("al") or {})
        alarm(st, topic, "flip_low", not chg and (b <= 20 or (on_ and b <= 25)),
              f"🪫 Flip na chatě má {b:.0f} % a nenabíjí se",
              "Bez Flipu nechodí data z Victronu ani zásuvek a nefunguje automatika River.\nZkontroluj nabíječku / zásuvku (9) u Flipu.",
              5 if b <= 10 else 4, "battery,warning", ok_title=f"✓ Flip se nabíjí ({b:.0f} %)")


GEN_KEYS = {"fuel": ("pd.oilVal",), "w": ("pd.acPower", "pd.totalPower", "pd.outputWatts"), "max_w": ("pd.oilMaxOutPower",),
            "type": ("pd.type",), "motor": ("pd.motorState",), "mode": ("pd.sysMode",), "eco": ("pd.ecoMode",),
            "err": ("pd.errCode",), "hours": ("pd.motorUseTime",), "remain": ("pd.remainTime",), "temp": ("pd.temp",),
            "gph": ("pd.remainTime",)}      # 5.164: na plyn = spotřeba g/h (Petr ověřil na telefonu)


def read_ecoflow_app(rivers, data, st, now, force=False):
    """7.22: každé čtení EcoFlow končí tady → jediné místo opravy zaseklého příjmu ze zásuvky (ef_ac_in z kódu Raspberry)"""
    try:
        _read_ecoflow_app(rivers, data, st, now, force)
    finally:
        for r in rivers or []:
            if r.get("ac_in_w"):
                r["ac_in_w"] = ef_ac_in(r.get("in_w"), r["ac_in_w"])


def _read_ecoflow_app(rivers, data, st, now, force=False):
    """4.76: zařízení, která vývojářské rozhraní nepouští (1006), přečíst přes přihlášení aplikace EcoFlow
    (ECOFLOW_EMAIL / ECOFLOW_PASSWORD). Doplní stejná pole jako vývojářské rozhraní (soc, in_w, …), generátoru
    r["gd"] = {fuel %, w, max_w, type, motor, …}. Stav do data["eco_app"]."""
    em = os.environ.get("ECOFLOW_EMAIL", "").strip()
    pw = os.environ.get("ECOFLOW_PASSWORD", "")
    # 4.83: přes aplikaci všechna zařízení – vývojářské rozhraní u červené vracelo starou hodnotu (inv.inputWatts 150 W,
    # když už nenabíjela; jen 20 údajů), aplikace posílá živá data (175 údajů). Vývojářské rozhraní zůstává jako záloha.
    bad = list(rivers)
    if not (em and pw) or not bad:
        return
    import ecoflow_app
    ts = int(now.timestamp())
    sess = st.get("efp")
    out = {"t": ts}
    try:
        if not sess or ts - sess.get("t", 0) > 7 * 86400:
            if ts - (st.get("efp_fail") or 0) < 3600:      # přihlášení selhalo – zkusit až za hodinu (ať účet nezablokuje)
                data["eco_app"] = data.get("eco_app") or {"t": ts, "err": "přihlášení selhalo, další pokus za hodinu"}
                return
            sess = ecoflow_app.login(em, pw)
            st["efp"] = sess
            log("ev", "EcoFlow (aplikace): přihlášeno")
        res = ecoflow_app.read(sess, [r["sn"] for r in bad])
        if res.get("_auth"):                                # token / MQTT údaje přestaly platit → jednou znovu
            sess = ecoflow_app.login(em, pw)
            st["efp"] = sess
            res = ecoflow_app.read(sess, [r["sn"] for r in bad])
        st["efp_fail"] = 0
        out["ok"] = True
    except Exception as e:
        msg = str(e).replace(em, "…")[:180]
        print("EcoFlow aplikace:", msg)
        if "přihlášení" in msg:
            st["efp_fail"], st["efp"] = ts, None
        data["eco_app"] = {"t": ts, "err": msg}
        return
    for r in bad:
        a = res.get(r["sn"]) or {}
        q = a.get("q") or {}
        r["ak"] = {"n": a.get("n"), "on": a.get("online"), "nq": len(q), "bin": a.get("bin")}
        if a.get("online") == 1:
            r["online"] = True
        elif a.get("online") == 0:
            r["online"] = False
        if not q:
            continue
        r["src"], r["qerr"], r["nq"] = "app", None, len(q)
        for k in ("soc", "in_w", "out_w", "ac_in_w", "ac_out_w", "dsg_min", "chg_min", "temp"):
            r.pop(k, None)                              # hodnoty z vývojářského rozhraní nahradí živé z aplikace
        for key, names in KEYS_EF().items():
            for n in names:
                if q.get(n) is not None:
                    try:
                        r[key] = float(q[n])
                    except (TypeError, ValueError):
                        pass
                    break
        r["socs"] = {k: q[k] for k in KEYS_EF()["soc"] if q.get(k) is not None}
        for n_ in ("pd.carWatts", "mppt.carOutWatts", "pd.dcOutWatts"):        # 5.142: 12 V výstup (autozásuvka / DC)
            if isinstance(q.get(n_), (int, float)):
                r["car_w"] = float(q[n_])
                break
        if q.get("mppt.cfgChgWatts") is not None:           # 4.88: nastavený nabíjecí výkon (skutečný, z River)
            try:
                r["cfg_w"] = int(q["mppt.cfgChgWatts"])
            except (TypeError, ValueError):
                pass
        import ecoflow as _ef
        r["pw"] = _ef.power_keys(q)
        # 5.73: počítadla baterie (celkem nabito / vybito, stav, cykly) – co EcoFlow posílá, i pod jakým jménem
        import re as _re
        bk = {k: q[k] for k in q if _re.search(r"accu|soh|cycle", k, _re.I) and isinstance(q[k], (int, float))}
        if bk:
            r["bat"] = bk
            de = next((bk[k] for k in bk if _re.search(r"accu.*dsg.*energy|dsg.*accu.*energy", k, _re.I)), None)
            if de is not None:
                r["de"] = de                          # celkem vybito (jednotka podle EcoFlow – ukáže se v detailu)
        if not r.get("online"):
            for k in ("in_w", "out_w", "ac_in_w", "ac_out_w"):
                if r.get(k):
                    r[k] = 0.0
        if r.get("gen"):
            gd = {}
            for key, names in GEN_KEYS.items():
                v = next((q[n] for n in names if q.get(n) is not None), None)
                if v is not None:
                    gd[key] = v
            r["gd"] = gd
            # všechny číselné údaje generátoru (zatím neznáme význam všech – na web k dohledání benzín/plyn)
            r["q"] = {k: v for k, v in sorted(q.items()) if isinstance(v, (int, float)) and not isinstance(v, bool)}   # 5.163: všechny
    out["devs"] = {str(r["sn"])[-4:]: r.get("ak") for r in bad}
    data["eco_app"] = out


def KEYS_EF():
    import ecoflow
    return ecoflow.KEYS


def gen_gap(data, st, now, cfg, gens):
    """6.292 (Petr: „generátor se občas nepřipojí k Wi‑Fi – až se znovu objeví, dopočítej zpětně stav paliva, kolik vyrobil,
    jaká byla spotřeba, ať údaje nechybí“): energie z generátoru se počítá i bez jeho Wi‑Fi (zásuvka 7 / příjem River,
    st["fuel_e"]). Když se generátor znovu objeví a mezitím vyrobil energii (běžel bez Wi‑Fi), zapíše se mezera:
    vyrobeno kWh, spotřeba podle naučené l/kWh, motohodiny (pd.motorUseTime) a jeho stav nádrže × náš odhad.
    data["gen_gaps"] = [{t0, t1, kwh, lit, h, f0, f1, est}]."""
    ts = now.timestamp()
    L = st.setdefault("gen_seen", {})
    fe_ = st.get("fuel_e") or {}
    e_now = float(fe_.get("benzin", 0.0)) + float(fe_.get("lpg", 0.0))
    G = next((g for g in gens if g.get("online") and g.get("gd")), None)
    if G is None:
        if L.get("t"):
            L["off"] = L.get("off") or int(ts)
        return
    gd = G.get("gd") or {}
    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    f_, h_ = num(gd.get("fuel")), num(gd.get("hours"))
    if L.get("t") and L.get("off") and L.get("e") is not None:
        kwh = (e_now - float(L["e"])) / 1000
        if kwh >= 0.05:                               # mezitím běžel bez Wi‑Fi
            lpk = ((data.get("fuel") or {}).get("benzin") or {}).get("lpk")
            eb = (float(fe_.get("benzin", 0.0)) - float(L.get("eb", fe_.get("benzin", 0.0)))) / 1000
            gp = {"t0": int(L["off"]), "t1": int(ts), "kwh": round(kwh, 2), "lit": round(eb * lpk, 2) if lpk and eb > 0 else None,
                  "h": round(h_ - L["h"], 2) if h_ is not None and L.get("h") is not None and h_ >= L["h"] else None,
                  "f0": L.get("f"), "f1": f_, "est": (data.get("gen_tank_est") or {}).get("pct")}
            G_ = data.setdefault("gen_gaps", [])
            G_.append(gp)
            del G_[:-30]
            print(f"Generátor: nebyl na Wi‑Fi {datetime.fromtimestamp(gp['t0'], TZ).strftime('%d. %m. %H:%M')}–{now.strftime('%d. %m. %H:%M')} "
                  f"a mezitím vyrobil ~{kwh:.2f} kWh (zásuvka 7 / River)" + (f", spálil ~{gp['lit']} l (naučená spotřeba)" if gp["lit"] else "")
                  + (f", motor běžel {gp['h']} h" if gp["h"] is not None else "")
                  + (f"; nádrž podle generátoru {gp['f0']} → {f_} %, náš odhad {gp['est']} %" if f_ is not None else ""))
    L.update(t=int(ts), e=e_now, eb=float(fe_.get("benzin", 0.0)), h=h_, f=f_)
    L.pop("off", None)


def read_ecoflow(data, st, now, topic, cfg):
    """Načte River 2 Pro z EcoFlow API (jen když jsou nastavené klíče) a pohlídá je."""
    ak = os.environ.get("ECOFLOW_ACCESS_KEY", "").strip()
    sk = os.environ.get("ECOFLOW_SECRET_KEY", "").strip()
    if not (ak and sk):
        return None
    try:
        import ecoflow
        host, rivers = ecoflow.read_rivers(ak, sk, st.get("eco_host"))
    except Exception as e:
        print("Chyba EcoFlow:", e)
        log("err", f"EcoFlow nejde přečíst: {str(e)[:100]}")
        data["eco_err"] = {"t": int(now.timestamp()), "msg": str(e)[:200]}     # 4.59: na web (diagnostika)
        st["eco_err"] = st.get("eco_err", 0) + 1
        if st["eco_err"] == 12:
            digest(st, "📡 Hlídač nemůže číst EcoFlow", f"Už ~2 hodiny selhává čtení: {str(e)[:150]}")
        return None
    st["eco_err"] = 0
    st["eco_host"] = host
    # 4.66: zkušební nastavení nabíjecího výkonu (workflow vstup efset „konec SN:W“, např. 1167:300)
    efs = os.environ.get("EF_SET", "").strip()
    if efs and ":" in efs:
        tail, w = (x.strip() for x in efs.split(":", 1))
        tgt = next((r for r in rivers if str(r.get("sn", "")).upper().endswith(tail.upper())), None)
        try:
            res = ecoflow.set_ac_charge(host, ak, sk, tgt["sn"], int(w)) if tgt else {"code": "?", "message": "SN nenalezeno"}
        except Exception as e:
            res = {"code": "chyba", "message": str(e)[:150]}
        print("EcoFlow nastavení", efs, res)
        data["eco_set"] = {"t": int(now.timestamp()), "cmd": efs, "code": str(res.get("code")), "msg": str(res.get("message"))[:150]}
    read_ecoflow_app(rivers, data, st, now)        # 4.76: generátor a malá River přes přihlášení aplikace
    # 4.67: zařízení s 1006 (generátor, malá River) – zkusit jiné cesty (vybrané údaje přes HTTP, poslech MQTT).
    bad = [r for r in rivers if r.get("qerr")]
    lastp = (st.get("eco_probe") or {}).get("t", 0)
    gen_on = any(r.get("gen") and r.get("online") for r in bad)
    # 4.70: jen když je generátor online, nejvýš 1× za den (ruční spuštění = i každé odeslání Flipu, to by zdržovalo)
    if bad and gen_on and now.timestamp() - lastp > 86400:
        try:
            ecoflow.probe(host, ak, sk, rivers)
            st["eco_probe"] = {"t": int(now.timestamp()),
                               "devs": {str(r.get("sn", ""))[-4:]: dict(r["probe"], on=r.get("online"))
                                        for r in rivers if r.get("probe")}}
            print("EcoFlow zkouška", json.dumps(st["eco_probe"], ensure_ascii=False)[:3000])
        except Exception as e:
            print("EcoFlow zkouška selhala", e)
            st["eco_probe"] = {"t": int(now.timestamp()), "err": str(e)[:150]}
    data["eco_probe"] = st.get("eco_probe")
    data["eco_err"] = None
    data["eco_seen"] = {"t": int(now.timestamp()), "host": host.replace("https://", ""),
                        "devs": [{"n": r.get("name"), "sn": str(r.get("sn", ""))[-4:], "on": r.get("online"),
                                  "soc": r.get("soc"), "gen": bool(r.get("gen")), "model": r.get("model"), "wh": r.get("wh"),
                                  "qk": r.get("qk"), "nq": r.get("nq"), "socs": r.get("socs"), "qerr": r.get("qerr"),
                                  "chgk": r.get("chgk"), "src": r.get("src"), "gd": r.get("gd"), "ak": r.get("ak"), "pw": r.get("pw")} for r in rivers]}
    for r in rivers:                                  # 5.115: vstupní kontrola EcoFlow
        for k, rk in (("soc", "pct"), ("in_w", "rv_w"), ("out_w", "rv_w")):
            if r.get(k) is not None and ok_val(rk, r[k]) is None:
                r[k] = None
    gens = [r for r in rivers if r.get("gen")]
    rivers = [r for r in rivers if not r.get("gen")]
    data["ef_gens"] = gens
    data["rivers"] = rivers
    # 6.449 (Petr 19. 12.: „generátor říká, co a kdy servisovat – dokážeme to z něj získat?“): jen do záznamu – údaje z posledního
    # běhu generátoru, které by mohly být servis (olej, motohodiny, údržba)
    try:
        gq_l = ((data.get("gen_q_run") or {}).get("q")) or {}
        hit_ = {k_: v_ for k_, v_ in gq_l.items() if re.search(r"oil|maint|serv|hour|runtime|run_?time|total|engine|filter|spark|clean|care|life|count", k_, re.I)}
        print(f"Generátor – údaje k servisu (z běhu {datetime.fromtimestamp((data.get('gen_q_run') or {}).get('t') or 0, TZ):%d.%m. %H:%M}, "
              f"{len(gq_l)} údajů): " + (json.dumps(hit_, ensure_ascii=False)[:1500] if hit_ else "nic") + " | všechny klíče: " + ", ".join(sorted(gq_l))[:2500])
    except Exception as e_:
        print("Generátor – údaje k servisu:", e_)
    gen_gap(data, st, now, cfg, gens)                 # 6.292: generátor nebyl na Wi‑Fi → dopočítat, co mezitím vyrobil
    for g_ in gens:                                   # 5.196: do záznamu běhu – přišla data z generátoru? (není citlivé)
        gd_ = g_.get("gd") or {}
        print(f"EcoFlow generátor {g_.get('name') or ''} (model {g_.get('model') or '?'}): {'online' if g_.get('online') else 'offline'}, zdroj {g_.get('src') or '?'}"
              + (f", výkon {fmt(gd_.get('w'))} W (max {fmt(gd_.get('max_w'))} W), palivo {fmt(gd_.get('fuel'))} %, g/h {fmt(gd_.get('gph'))}, motor {gd_.get('motor')}" if gd_ else ", bez údajů"))
    rl = data.setdefault("rv_last", {})                   # 5.85: poslední známé % (web ho ukáže šedě, když River teď nevidíme)
    for r in rivers:
        if r.get("online") and r.get("soc") is not None:
            rl[str(r.get("sn", ""))[-6:]] = {"soc": r["soc"], "t": int(now.timestamp())}
    # 6.349 (Petr 12. 12.: „žlutá má 99 %!“ – hlídač počítal s 58 %): River bez spojení (offline) si nabití drží (6.5), ale
    # když od jejího posledního údaje běžel generátor (nabíjení), mohla se nabít – poslední % je nejisté
    uns_ = {}
    gp_u = data.get("gen_pts") or []
    for r in rivers:
        k6_ = str(r.get("sn", ""))[-6:]
        L_u = rl.get(k6_) or {}
        # 6.436 (Petr 18. 12.: „proč si systém nepamatuje poslední údaj, 100 %?“): River, která měla naposledy ≥ 95 %, se už nabít víc nemůže –
        # není co být nejisté (a nejistota by zbytečně potlačila rady, 9126)
        if (r.get("wh") or 768) >= 500 and not r.get("online") and L_u.get("t") and (L_u.get("soc") or 0) < 95 \
                and any(x[0] > L_u["t"] and (x[1] or 0) > 100 for x in gp_u):
            uns_[k6_] = int(L_u["t"])
            print(f"River {r.get('name')}: bez spojení od {datetime.fromtimestamp(L_u['t'], TZ):%d.%m. %H:%M}, mezitím běžel generátor "
                  f"→ posledních {L_u.get('soc'):.0f} % je nejisté (mohla se nabít)")
    data["rv_unsure"] = uns_
    # energie každé River za den (Wh): nabito (vstup) a dodáno (výstup) – lichoběžník mezi dvěma čteními (max 1 h mezera)
    tnow = now.timestamp()
    day = data["days"].setdefault(now.strftime("%Y-%m-%d"), {})
    rvd = day.setdefault("rv", {})
    prev, pt = st.get("rv_e_prev") or {}, st.get("rv_e_t")
    nxt = {}
    for r in rivers:
        k = str(r.get("sn", ""))[-6:]
        iw, ow = r.get("in_w") or 0, r.get("out_w") or 0
        e = rvd.setdefault(k, {"n": r.get("name"), "i": 0.0, "o": 0.0})
        if r.get("soc") is not None:
            e.setdefault("s0", r["soc"])
            e["s"] = r["soc"]
        if r.get("online") and pt and 0 < tnow - pt <= 3600 and k in prev:
            dt = (tnow - pt) / 3600
            e["i"] = round(e["i"] + (prev[k][0] + iw) / 2 * dt, 1)
            e["o"] = round(e["o"] + (prev[k][1] + ow) / 2 * dt, 1)
            e["c"] = round(e.get("c", 0) + dt, 2)      # 5.115: kolik hodin dne je opravdu změřeno (mezery nad 1 h chybí)
        if r.get("online"):
            nxt[k] = [iw, ow]
    st["rv_e_prev"], st["rv_e_t"] = nxt, tnow
    data["rivers_t"] = int(now.timestamp())
    # 6.456 (Petr 20. 12.: „chata je bez proudu“, přitom jela hodiny ze soláru): „River, ze které chata naposledy jela“ (6.440)
    # zůstala ČERV ze včerejška. Jedno místo: když chata jede ze soláru nebo z jiné River, zapomene se.
    inv_s = data.get("inverter") or {}
    sup_forget(st, data, cfg)
    for r in rivers:
        print(f"EcoFlow {r['name']}: {fmt(r.get('soc'))} %, vstup {fmt(r.get('in_w'))} W, výstup {fmt(r.get('out_w'))} W"
              + ("" if r["online"] else " (offline)"))
        check_river(r, st, topic, cfg, data, rivers)
    # 6.456 (Petr 20. 12.: zásuvka 5 – router + Raspberry – byla vypnutá; „nechci se to dozvědět až za 35 min“): z chaty nechodí
    # data přes 20 min (Raspberry hlásí každých 5–15 min) → hned upozornění s tím, co zkontrolovat
    pi_silence(st, data, cfg, topic)
    # 6.401 (Petr 16. 12.: „při výměně River vždy vypadne spojení – ať appka hlídá a řekne to“): velká River bez spojení s EcoFlow
    # → hlídač nezná její % ani ze které chata jede, nemůže radit přepnutí. Po 20 min (výměna / restart River) rada „zkontroluj“,
    # upozornění jednou za výpadek; po obnovení spojení rada sama zmizí
    try:
        ro_ = st.setdefault("rv_off", {})
        for r in rivers:
            k6_ = str(r.get("sn", ""))[-6:]
            if (r.get("wh") or 768) < 500:
                continue
            if r.get("online"):
                ro_.pop(k6_, None)
                continue
            o_ = ro_.setdefault(k6_, {"t": int(now.timestamp()), "sent": 0})
            if now.timestamp() - o_["t"] < 1200 or k6_ in (data.get("rv_unsure") or {}):
                continue
            others_ = [x for x in rivers if x is not r and (x.get("wh") or 768) >= 500]
            all_off_ = bool(others_) and not any(x.get("online") for x in others_)
            if not all_off_:
                continue          # 6.403: River, která chatu zrovna nenapájí, se po výměně normálně odpojí – známe její poslední stav (rv_last), nic se neradí
            from_ = datetime.fromtimestamp(o_["t"], TZ).strftime("%H:%M")
            lp_ = (data.get("rv_last") or {}).get(k6_) or {}
            txt_ = (f"zkontroluj, že {rv_short(r.get('name', ''))} svítí a je na Wi‑Fi – od {from_} nemá spojení s EcoFlow"
                    + (f" (poslední známé {lp_['soc']:.0f} %)" if lp_.get("soc") is not None else "")
                    + ", hlídač nezná její % a nemůže podle ní radit"
                    + (" ani poznat, ze které River chata jede" if all_off_ else ""))
            todo_add(data, 7, txt_, "crit" if all_off_ else "warn", "rv",
                     nt={"ico": "📡", "prio": 3, "tags": "satellite",
                         "done": lambda o__=o_: o__.__setitem__("sent", 1)} if not o_.get("sent") and not in_quiet() else None)
    except Exception as e_:
        print("River bez spojení:", type(e_).__name__, e_)
    return rivers


def hash_soc(data, st, now, cfg):
    """Nabití „#“ počítáním ampérhodin (ne z napětí). Pokaždé se přepočítá z bodů (14 dní):
    qr = souvislý součet Ah do (×0,9) / z baterie. Plné nabití = přechod regulátoru do Float.
    Každý bod se vztahuje k nejbližšímu plnému nabití: po něm = od posledního plného (max. 3 dny),
    před ním = kolik chybělo do následujícího plného (max. 3 dny), jinak nejlepší stav za 2 dny.
    Body: q / hq = Ah od plné (≤ 0). data["hq"] = shrnutí pro web."""
    if not st.get("mw_spike_6429"):             # 6.429: jednorázově zrušit špičku z 17. 12. 09:43 (rozběh kompresoru, 799 W) – odběr z bodu pryč
        st["mw_spike_6429"] = 1
        t0_, t1_ = datetime(2026, 12, 17, 9, 38, tzinfo=TZ).timestamp(), datetime(2026, 12, 17, 9, 48, tzinfo=TZ).timestamp()
        for p in data.get("points", []):
            if t0_ <= p["t"] <= t1_ and (p.get("mw") or 0) > 500:
                p.pop("mw", None)
                p.pop("ac_w", None)
                print(f"Jednorázová oprava: špička {datetime.fromtimestamp(p['t'], TZ).strftime('%H:%M')} zrušena (odběr z bodu odstraněn)")
    pts = [p for p in data.get("points", []) if p.get("bat_v") and p.get("bat_a") is not None]
    if len(pts) < 2:
        return
    idle = (cfg.get("menic_vlastni_W") or 6) + (cfg.get("desulfator_W") or 0)
    rids = ips(cfg.get("zasuvky_river"))
    mip = str(cfg.get("zasuvka_menic") or (data.get("inverter") or {}).get("mip") or "1")
    eff = 0.9                                   # nabíjecí účinnost AGM
    fts = fix_ts(cfg)
    qr, fl_since, fulls, mw_last, mw_t = 0.0, 0, [], None, 0
    pts[0]["qr"] = 0.0
    # 5.114: data z Flipu můžou být ve vlastním bodě (jiná chvíle než regulátor) – vzít nejbližší do 5 min
    import bisect as _bs
    fpts = [q for q in data.get("points", []) if q.get("mw") is not None or q.get("cs")]
    ftim = [q["t"] for q in fpts]

    def _flip(a):
        if a.get("mw") is not None or a.get("cs"):
            return a
        j = _bs.bisect_left(ftim, a["t"])
        c = [fpts[k] for k in (j - 1, j) if 0 <= k < len(fpts) and abs(fpts[k]["t"] - a["t"]) <= 300]
        return min(c, key=lambda q: abs(q["t"] - a["t"])) if c else a
    cs_last, cs_t = None, 0
    for a, b in zip(pts, pts[1:]):
        fa = _flip(a)
        if fa.get("mw") is not None:
            mw_last, mw_t = fa["mw"], fa["t"]
        dt = b["t"] - a["t"]
        if 0 < dt <= 2400:
            cs_ = pt_src(fa, cfg)
            # 6.73 (Petr: „v noci jsem jel z River, solár nejel“): bod bez dat z Flipu (Victron spí) dřív počítal „běžnou chatu
            # 30 W ze solární baterie“ – v noci na River to přerušovalo klid (žádný test kapacity) a ubíralo #. Nově se vezme
            # zdroj z posledního bodu, kde byl známý (nejvýš 30 min starý).
            # 6.177 (kontrola přesnosti 30. 11.: 27. 11. ráno 16 bodů bez údajů z Flipu, chata přitom jela z River → počítáno
            # 36 W z baterie, ~7 Ah navíc): zdroj z posledního známého bodu platí až 3 h (dřív 30 min)
            if cs_ in (None, "?") and cs_last in ("r", "0") and a["t"] - cs_t <= 3 * 3600:   # „?“ = zdroj nevíme – stejně jako bez údaje
                cs_ = cs_last
            elif cs_ not in (None, "?"):
                cs_last, cs_t = cs_, a["t"]
            if mw_last is not None and a["t"] - mw_t <= 1800 and not (fa.get("mw") is None and cs_ in ("r", "0")):
                load = mw_last / 0.88 + idle
            elif fa.get("mw") is None and cs_ in ("r", "0"):
                load = cfg.get("desulfator_W") or 0     # 5.113: měnič vypnutý (Victron OFF / starší body: River dodává)
            else:
                load = idle + 30                # bez dat o odběru: běžná chata
                a["lu"] = 1                     # 5.101: odběr neznámý (test kapacity takový úsek nepoužije)
            i_net = a["bat_a"] - load / a["bat_v"]
            a["_in"] = i_net
            a["_dg"] = (dt, a["bat_a"], load / a["bat_v"], cs_, 1 if a.get("lu") else 0, fa.get("mw"))   # diagnostika bilance
            qr += i_net * dt / 3600 * (eff if i_net > 0 else 1.0)
        b["qr"] = round(qr, 2)
        # plná = regulátor přešel do Float (jeho vlastní kritérium konce nabíjení) – i když ve Float vydrží jen chvíli
        if b.get("status") == 1:
            if not fl_since:
                fl_since = b["t"]
                if b["t"] >= fts:               # Float před opravou spojů nebyl spolehlivě „plná“
                    fulls.append((fl_since, b["t"]))
        else:
            fl_since = 0
    # 5.62: kotva z klidového napětí – když dlouho nebylo plné nabití (v zimě běžné), „nejlepší stav za 2 dny“ jako
    # 100 # dával nesmysl (43 # při 11,75 V). Klid = aspoň 60 min bez slunce a s proudem baterie do ±0,8 A (typicky
    # chata na River nebo noc bez odběru) → nabití z klidového napětí (soc_from_v) = Ah od plné v tu chvíli.
    cap0 = eff_cap(data, cfg)
    rests = []                                   # (t, qr, Ah od plné)
    _nq = []
    run0 = None
    last_chg = 0                                 # 5.105: kdy se baterie naposledy nabíjela (proud > 0,5 A)
    for a, b in zip(pts, pts[1:]):
        if a.get("_in") is not None and a["_in"] > 0.5:
            last_chg = a["t"]
        quiet = a.get("_in") is not None and abs(a["_in"]) < 0.8 and (a.get("pv_w") or 0) < 5 and 0 < b["t"] - a["t"] <= 2400
        if not quiet and a["t"] >= now.timestamp() - 9 * 3600 and (a.get("pv_w") or 0) < 5:   # 6.72: diagnostika – proč noc není klid
            _nq.append(f"{datetime.fromtimestamp(a['t'], TZ).strftime('%H:%M')} " + (f"mezera {(b['t'] - a['t']) // 60} min" if not 0 < b["t"] - a["t"] <= 2400
                       else "proud ?" if a.get("_in") is None else f"proud {a['_in']:+.2f} A"))
        if quiet:
            run0 = run0 or a["t"]
            # 5.63: aspoň 2 h klidu – po nabíjení drží baterie ještě hodiny vyšší („povrchové“) napětí a nabití by
            # vycházelo moc vysoko
            if b["t"] - run0 >= 2 * 3600 and (b.get("pv_w") or 0) < 5:
                # 5.64: skutečný klid (≥ 2 h bez proudu) = klidové napětí → obecná tabulka AGM (ocv_soc). Naučený převod
                # (soc_from_v, „plná“ = napětí na začátku noci pod odběrem) dával moc vysoko: 12,40 V = 77 % místo ~55 %
                soc_r = ocv_soc(b["bat_v"] + (0.02 if abs(a["_in"]) > 0.3 else 0.0))
                item = (b["t"], b["qr"], -(100 - soc_r) / 100 * cap0, b["bat_v"], round(soc_r), round((b["t"] - run0) / 3600, 1),
                        round((b["t"] - last_chg) / 3600, 1) if last_chg else 99)
                if not rests or b["t"] - rests[-1][0] >= 1800:
                    rests.append(item)
                else:
                    rests[-1] = item                 # konec klidu = nejpřesnější
        else:
            run0 = None
    # diagnostika (Petr 30. 11.: ověřit, kde ampérhodiny nesedí s klidovým napětím): po 2 h za 4 dny – Ah z regulátoru,
    # Ah do měniče, kolik bodů bez údaje o odběru (počítáno 30 W + vlastní), zdroj chaty
    try:
        agg = {}
        for p in pts:
            g = p.get("_dg")
            if not g or p["t"] < now.timestamp() - 4 * 86400:
                continue
            k_ = datetime.fromtimestamp(p["t"], TZ).strftime("%d.%m. %H")
            k_ = k_[:-2] + f"{int(k_[-2:]) // 2 * 2:02d}"
            x = agg.setdefault(k_, [0.0, 0.0, 0, 0, set(), []])
            x[0] += g[1] * g[0] / 3600; x[1] += g[2] * g[0] / 3600; x[2] += g[4]; x[3] += 1; x[4].add(g[3] or "-")
            if g[5] is not None:
                x[5].append(g[5])
        print("Bilance Ah po 2 h (regulátor + / měnič − / bez odběru / zdroj / měnič W): " + " | ".join(
            f"{k} +{v[0]:.1f} −{v[1]:.1f} ?{v[2]}/{v[3]} {''.join(sorted(v[4]))} {round(sum(v[5]) / len(v[5])) if v[5] else '-'}W" for k, v in agg.items()))
    except Exception as e_:
        print("Bilance Ah: chyba", e_)
    for p in pts:
        p.pop("_dg", None)
    print("Klid – body bez slunce za 9 h, které klid přerušily: " + (", ".join(_nq[-40:]) or "žádné"))
    # 6.179 (Petr: „spirála podmínek – zjednodušit, jedno měření a nejvýš dvě kontroly“):
    #   # = počítání ampérhodin (qr výše) s pevnou kapacitou (kapacita_odhad_Ah).
    #   Kontrola 1: regulátor přejde do Float → 100 #.
    #   Kontrola 2: ráno těsně před východem slunce, když baterie byla aspoň 6 h v klidu (chata na River) – klidové
    #   napětí → % (tabulka AGM); oprava podle 6.220 níž (dvě rána stejným směrem, o průměr).
    data["rests"] = [{"t": r[0], "qr": r[1], "v": r[3], "soc": r[4], "h": r[5], "sc": r[6]} for r in rests]   # 5.101: jen pro test kapacity (Zdraví baterie)
    data["fulls"] = [f[1] for f in fulls]
    tol = float(cfg.get("ranni_kontrola_pct") or 10)
    # 6.220 (Petr): oprava až když dvě rána po sobě ukážou odchylku stejným směrem – jedna aspoň ranni_kontrola_pct (10 %),
    # druhá aspoň ranni_kontrola2_pct (7 %); # se opraví o průměr obou odchylek. Float opravuje vždy hned.
    tol2 = float(cfg.get("ranni_kontrola2_pct") or 7)
    lat, lon = cfg.get("sirka"), cfg.get("delka")
    quiet0 = {}                                   # bod → začátek klidu, který v něm trvá
    run0 = None
    for a, b in zip(pts, pts[1:]):
        q_ = a.get("_in") is not None and abs(a["_in"]) < 0.8 and (a.get("pv_w") or 0) < 5 and 0 < b["t"] - a["t"] <= 2400
        run0 = (run0 or a["t"]) if q_ else None
        if run0:
            quiet0[b["t"]] = run0
    mchk = []                                     # ranní kontroly: (t, qr, % z napětí, V)
    if lat is not None and lon is not None:
        d0 = datetime.fromtimestamp(pts[0]["t"], TZ).date()
        for k in range((datetime.fromtimestamp(pts[-1]["t"], TZ).date() - d0).days + 1):
            day = d0 + timedelta(days=k)
            rise, _ = sun_times(lat, lon, day)
            if not rise:
                continue
            rt = rise.timestamp()
            c = [p for p in pts if rt - 3600 <= p["t"] <= rt and p["t"] in quiet0 and p["t"] - quiet0[p["t"]] >= 6 * 3600]
            if c:
                b = c[-1]
                mchk.append((b["t"], b["qr"], ocv_soc(b["bat_v"]), b["bat_v"]))
    for p in pts:
        p.pop("_in", None)
    import bisect
    ftimes = [f[1] for f in fulls]
    qr_at = {p["t"]: p["qr"] for p in pts}
    ev = sorted([(t, "F", 100.0, None) for t in ftimes] + [(t, "M", sv, v) for t, _, sv, v in mchk])
    base = None                                   # (qr, Ah od plné) v okamžiku poslední kontroly
    if ev:                                        # body před první kontrolou se dopočítají zpětně od ní
        e0 = ev[0]
        base = (qr_at[e0[0]], -(100 - e0[2]) / 100 * cap0)
    else:
        base = (max(p["qr"] for p in pts), 0.0)   # žádná kontrola v datech: nejvyšší stav = plná (jen záloha)
    checks, ei, kind_t, kind, pdev = [], 0, None, "best", None
    for p in pts:
        while ei < len(ev) and ev[ei][0] <= p["t"]:
            t_, typ, sv, v = ev[ei]
            hq_ = base[1] + (qr_at[t_] - base[0])
            pred = 100 + min(0.0, hq_) / cap0 * 100
            if typ == "F":
                base, kind_t, kind, pdev = (qr_at[t_], 0.0), t_, "full", None
                checks.append({"t": t_, "k": "F", "p": round(pred)})
            else:
                dev = sv - pred
                fix = pdev is not None and dev * pdev > 0 and max(abs(dev), abs(pdev)) >= tol and min(abs(dev), abs(pdev)) >= tol2
                nv = None
                if fix:
                    nv = max(0.0, min(100.0, pred + (dev + pdev) / 2))
                    base = (qr_at[t_], -(100 - nv) / 100 * cap0)
                pdev = None if fix else dev
                kind_t, kind = t_, "rest"
                checks.append({"t": t_, "k": "M", "v": v, "soc": round(sv), "p": round(pred), "fix": 1 if fix else 0, "n": round(nv) if fix else None})
            ei += 1
        h = base[1] + (p["qr"] - base[0])
        if h > 0:                                 # víc než plná být nemůže – plná zůstává plná
            base, h = (p["qr"], 0.0), 0.0
        p["q"] = p["hq"] = round(h, 2)
    data["mchk"] = checks[-30:]
    # 6.338: ranní kontroly po potvrzeně plné baterii → body pro kalibraci převodu napětí → % (calibrate, příští běh)
    vp = [p for p in (st.get("vcal_pts") or []) if isinstance(p, (list, tuple)) and len(p) == 2]
    have = {int(p[0]) for p in vp}
    for c in checks:
        if c["k"] == "M" and not c["fix"] and (c.get("p") or 0) >= 97 and int(c["t"]) not in have \
                and any(0 < c["t"] - ft <= 30 * 3600 for ft in ftimes):
            vp.append([int(c["t"]), round(float(c["v"]), 2)])
            have.add(int(c["t"]))
    st["vcal_pts"] = sorted(vp)[-30:]
    print("Kontroly #: " + (", ".join(f"{datetime.fromtimestamp(c['t'], TZ).strftime('%d.%m. %H:%M')} "
          + (f"Float (# bylo {c['p']})" if c["k"] == "F" else f"ráno {c['v']} V = {c['soc']} % / # {c['p']}{f" → opraveno na {c['n']}" if c['fix'] else ' ✓'}")
          for c in checks[-8:]) or "žádná"))
    full_t = ftimes[-1] if ftimes else 0
    st["hq_full_t"] = full_t
    cap = eff_cap(data, cfg)
    # nejnižší / nejvyšší # každého dne (přepočet z bodů; body se drží 14 dní)
    mins, maxs = {}, {}
    for p in pts:
        k_ = datetime.fromtimestamp(p["t"], TZ).strftime("%Y-%m-%d")
        v_ = round(max(0, 100 + p["hq"] / cap * 100))
        mins[k_] = min(mins.get(k_, 999), v_)
        maxs[k_] = max(maxs.get(k_, -1), v_)
    for k_, v_ in mins.items():
        data["days"].setdefault(k_, {})["hq_min"] = v_
        data["days"][k_]["hq_max"] = maxs[k_]
    last = pts[-1]
    ts = now.timestamp()
    rk = kind_t if kind == "rest" else None
    rka = None
    nqc = sum(1 for d in data.get("days", {}).values() if (d.get("qc") or {}).get("ok") and d["qc"].get("v2") == 3)
    capsrc = "nastavení"                          # 6.179: pevná kapacita z nastavení (testy jen informace ve Zdraví baterie)
    data["hq"] = {"capsrc": capsrc, "nqc": nqc, "ah": round(last["hq"], 1), "cap": round(cap), "kind": kind,
                  "ref_t": int(full_t if kind == "full" else rk if kind == "rest" else last["t"]), "pct": round(max(0, 100 + last["hq"] / cap * 100)),
                  "full_t": int(full_t) if full_t else None, "fl_since": int(fl_since) if fl_since else None,
                  "rest": (lambda c_: {"v": c_["v"], "soc": c_["soc"], "h": 6, "ah": round(last["qr"] - qr_at[c_["t"]], 1)} if c_ else None)(next((c_ for c_ in reversed(checks) if c_["k"] == "M"), None)) if kind == "rest" else None,
                  "vfull": round(VCAL["full"], 2), "vempty": VCAL["empty"]}
    print(f"Nabití #: {data['hq']['pct']} #, kapacita pro výpočet {cap:.0f} Ah ({capsrc}), kotva {kind}")
    for k_ in ("hq_t", "hq_q", "hq_fl"):
        st.pop(k_, None)


# klidové napětí AGM 12 V → nabití (přibližně, 25 °C)
AGM_OCV = [(11.95, 10), (12.05, 20), (12.15, 30), (12.25, 40), (12.35, 50), (12.45, 60), (12.55, 70), (12.65, 80), (12.75, 90), (12.85, 100)]


def ocv_soc(v):
    """6.338: stejný (kalibrovaný) převod jako soc_from_v – dřív samostatná obecná tabulka bez kalibrace."""
    return soc_from_v(v)


WD = ["po", "út", "st", "čt", "pá", "so", "ne"]


def river_days(data, now, cfg):
    """5.07: kolik hodin která River napájela chatu (zásuvka na jejím výstupu > 3 W a měnič nic nedává) a kolik
    hodin napájela jen spotřebič – po dnech, z uložených bodů (váha = čas do dalšího bodu, ≤ 15 min).
    days[k]["rh"] = {číslo zásuvky: hodiny chaty}, days[k]["rhs"] = {…: hodiny spotřebiče}. Přepisuje se jen víc daty."""
    rids = ips(cfg.get("zasuvky_river"))
    mip = str(cfg.get("zasuvka_menic") or (data.get("inverter") or {}).get("mip") or "1")
    pts = [p for p in data.get("points", []) if p.get("tp")]
    import re as _re
    small_ = {rid for rid in rids if _re.search(r"mal[áa]|small|mini", str((data.get("plug_names") or {}).get(rid) or ""), _re.I)}
    agg = {}
    for p, q in zip(pts, pts[1:] + [{"t": now.timestamp()}]):
        dt = q["t"] - p["t"]
        if dt <= 0 or dt > 900:
            continue
        k = datetime.fromtimestamp(p["t"], TZ).strftime("%Y-%m-%d")
        a = agg.setdefault(k, {"c": {}, "s": {}, "tot": 0.0, "sol": 0.0, "dc": {}})
        a["tot"] += dt
        for e_ in p.get("rv") or []:                # 5.142: 12 V výstup River – čas zapnutý (> 1 W) a Wh
            if e_.get("c") is not None and e_.get("k"):
                b_ = a["dc"].setdefault(e_["k"], [0.0, 0.0, 0.0])
                b_[0] += dt
                if e_["c"] > 1:
                    b_[1] += dt
                    b_[2] += e_["c"] * dt / 3600
        cs_ = pt_src(p, cfg)                       # 5.113: jeden výpočet
        if cs_ not in ("s", "r"):
            continue
        sol = cs_ == "s"
        if sol:
            a["sol"] += dt
        # 5.205 (Petr): chatu napájí jen jedna velká River – ta, jejíž zásuvka bere nejvíc; malá (12 V světla, případně
        # spotřebič na 230 V) chatu nikdy – její zásuvka i další velké se počítají jako „jen spotřebič“
        on_ = [rid for rid in rids if (p["tp"].get(rid) or 0) > 3]
        big_ = [rid for rid in on_ if rid not in small_]
        cab_ = max(big_, key=lambda r_: p["tp"].get(r_) or 0) if big_ and not sol else None
        for rid in on_:
            b = a["c" if rid == cab_ else "s"]
            b[rid] = b.get(rid, 0.0) + dt
    days = data.setdefault("days", {})
    for k, a in agg.items():
        if k not in days and k != now.strftime("%Y-%m-%d"):
            continue
        d = days.setdefault(k, {})
        if a["tot"] / 3600 + 0.05 < (d.get("rhh") or 0):
            continue
        d["rh"] = {i: round(v / 3600, 2) for i, v in a["c"].items()}
        d["rhs"] = {i: round(v / 3600, 2) for i, v in a["s"].items()}
        d["rhh"] = round(a["tot"] / 3600, 1)
        d["sh"] = round(a["sol"] / 3600, 2)                          # 5.142: hodiny, kdy chata jela ze soláru
        d["dc"] = {k6: {"h": round(v[0] / 3600, 2), "on": round(v[1] / 3600, 2), "wh": round(v[2])} for k6, v in a["dc"].items()}


def cons_compare(data, st, now, topic, cfg):
    """5.22: spotřeba chaty proti obvyklé. Odběr chaty = zásuvka měniče (220 V ze solární baterie) + zásuvky na výstupu
    River (W, jak je měří zásuvky), integrováno mezi body (mezery nad 30 min se nepočítají).
    • dnes do teď vs medián posledních 7 dní do stejné denní doby (medián = velké výkyvy se neprojeví)
    • noc (18–6 h) vs medián předchozích 7 nocí
    • upozornění 1× za den, když je dnes do teď o 50 % a aspoň o 0,15 kWh víc než obvykle (po 10:00)
    data["cons_cmp"] = {now_wh, typ_wh, day_typ_wh, night_wh, night_typ_wh, n}"""
    import statistics as _stt
    rids = ips(cfg.get("zasuvky_river"))
    mip = str(cfg.get("zasuvka_menic") or (data.get("inverter") or {}).get("mip") or "1")
    pts = [p for p in data.get("points", []) if p.get("tp")]
    if len(pts) < 10:
        return
    def w_of(p):
        tp = p["tp"]
        a = tp.get(mip) if tp.get(mip) is not None else p.get("mw")
        return (a or 0) + sum(tp.get(i) or 0 for i in rids)
    def energy(t0, t1):
        """Wh mezi t0 a t1 + pokryté hodiny."""
        wh = cov = 0.0
        for a, b in zip(pts, pts[1:]):
            if b["t"] <= t0 or a["t"] >= t1:
                continue
            dt = b["t"] - a["t"]
            if dt <= 0 or dt > 1800:
                continue
            lo, hi = max(a["t"], t0), min(b["t"], t1)
            if hi > lo:
                wh += w_of(a) * (hi - lo) / 3600
                cov += (hi - lo) / 3600
        return wh, cov
    ts = now.timestamp()
    mid = now.replace(hour=0, minute=0, second=0, microsecond=0)
    sec = (now - mid).total_seconds()
    # 6.33 (Petr: „1,03 kWh, ale +51 % proti 0,42“ – web a hlídač počítaly dnešek jinak): dnes do teď i obvykle do teď ze
    # stejného zdroje jako dlaždice – energie, kterou si pamatují samy zásuvky (dnes: days[den].tp, minulé dny: hodinová
    # historie tp_hist do stejné denní doby, poslední hodina poměrně). Po zásuvkách → rozpad „proč víc“ (ostatní = odběr − zásuvky).
    import re
    names = data.get("plug_names") or {}
    skip_ = {mip, *rids, str(cfg.get("zasuvka_generator") or "7"), str(cfg.get("river_auto_ip") or "8")}
    devs_ = sorted({k for k, v in names.items() if re.match(r"^\s*\(\d{1,3}\)", v or "") and re.match(r"^\d{1,3}$", k)} - skip_, key=int)
    hist = data.get("tp_hist") or {}
    hh_, fr_ = now.hour, now.minute / 60
    def day_parts(dk, past):
        """{id: Wh} do stejné denní doby; None, když chybí odběr chaty (měnič i River)."""
        out = {}
        for pid in [mip, *rids, *devs_]:
            if not past:
                v = ((data.get("days") or {}).get(dk) or {}).get("tp", {}).get(pid)
            else:
                arr = (hist.get(pid) or {}).get(dk)
                v = None if not arr or len(arr) <= hh_ else sum(x or 0 for x in arr[:hh_]) + (arr[hh_] or 0) * fr_
            if v is not None:
                out[pid] = v
        if mip not in out and not any(r in out for r in rids):
            return None
        tot = out.get(mip, 0) + sum(out.get(r, 0) for r in rids)
        dv = {k: out[k] for k in devs_ if k in out}
        return {"tot": tot, "dev": dv, "o": max(0.0, tot - sum(dv.values()))}
    today_ = day_parts(mid.strftime("%Y-%m-%d"), False)
    past_ = [x for x in (day_parts((mid - timedelta(days=i)).strftime("%Y-%m-%d"), True) for i in range(1, 8)) if x]
    now_wh, cov = (today_["tot"], sec / 3600) if today_ else energy(mid.timestamp(), ts)
    typ, typ_day = [x["tot"] for x in past_], []
    why = []
    if today_ and len(past_) >= 3:
        cands_ = [("_o", "ostatní (TV, telefon…)", today_["o"], _stt.median([x["o"] for x in past_]))]
        for k in devs_:
            vs = [x["dev"][k] for x in past_ if k in x["dev"]]
            if k in today_["dev"] and len(vs) >= 3:
                cands_.append((k, pn_(names.get(k)) or f"zásuvka {k}", today_["dev"][k], _stt.median(vs)))
        why = sorted([{"id": k, "n": n, "wh": round(v), "typ": round(t), "d": round(v - t)} for k, n, v, t in cands_ if v - t >= 50],
                     key=lambda x: -x["d"])[:3]
    for i in range(1, 8):
        m_i = mid - timedelta(days=i)
        e2, c2 = energy(m_i.timestamp(), (m_i + timedelta(days=1)).timestamp())
        if c2 >= 20:
            typ_day.append(e2)
    n0 = now.replace(hour=6, minute=0, second=0, microsecond=0)
    if now < n0:
        n0 -= timedelta(days=1)
    night_wh, ncov = energy((n0 - timedelta(hours=12)).timestamp(), n0.timestamp())
    nights = []
    for i in range(1, 8):
        e, c = energy((n0 - timedelta(days=i, hours=12)).timestamp(), (n0 - timedelta(days=i)).timestamp())
        if c >= 10:
            nights.append(e)
    med = lambda x: _stt.median(x) if len(x) >= 3 else None
    cc = {"t": int(ts), "now_wh": round(now_wh), "cov": round(cov, 1), "typ_wh": round(med(typ)) if med(typ) is not None else None,
          "day_typ_wh": round(med(typ_day)) if med(typ_day) is not None else None,
          "night_wh": round(night_wh) if ncov >= 10 else None, "night_typ_wh": round(med(nights)) if med(nights) is not None else None,
          "n": len(typ_day), "why": why, "fr": str(cfg.get("zasuvka_lednice") or "4")}
    data["cons_cmp"] = cc
    if why:
        print("Spotřeba proti obvyklé – proč víc: " + ", ".join(f"{w['n']} +{w['d']} Wh" for w in why))
    # velká odchylka → jedno upozornění za den
    day = now.strftime("%Y-%m-%d")
    t_ = cc["typ_wh"]
    if t_ and now.hour >= 10 and cov >= 0.8 * sec / 3600 and now_wh > t_ * 1.5 and now_wh - t_ > 150 \
            and st.get("cons_warn") != day:
        digest(st, "🏠 Chata dnes bere víc než obvykle",
             f"Dnes do teď {fmt(now_wh / 1000, 2)} kWh, obvykle touhle dobou {fmt(t_ / 1000, 2)} kWh (+{fmt((now_wh / t_ - 1) * 100, 0)} %). "
             + (("Víc než obvykle: " + ", ".join(f"{w['n']} +{fmt(w['d'] / 1000, 2)} kWh" for w in why) + ". ") if why else "")
             + "Nezůstalo něco zapnuté?")
        st["cons_warn"] = day


FUEL_FILE = "palivo.txt"


UTIL_FILE = "spotreba.txt"
VYD_FILE = "vydaje.txt"


def tout_days(data, st, now, cfg):
    """6.67: průměrná venkovní teplota po dnech (Open-Meteo, u chaty; 92 dní zpět) → data["tout_day"] {den: °C}.
    Web podle ní rozpočítává lahev primotopu – chladnější den dostane víc (denostupně pod 18 °C)."""
    T = data.setdefault("tout_day", {})
    day = now.strftime("%Y-%m-%d")
    if st.get("tout_d") == day and T:
        return
    q = urllib.parse.urlencode({"latitude": cfg["sirka"], "longitude": cfg["delka"], "daily": "temperature_2m_mean",
                                "past_days": 92, "forecast_days": 1, "timezone": "Europe/Prague"})
    with urllib.request.urlopen(f"https://api.open-meteo.com/v1/forecast?{q}", timeout=25) as r:
        js = json.loads(r.read().decode())
    dd = js.get("daily") or {}
    n = 0
    for k, v in zip(dd.get("time", []), dd.get("temperature_2m_mean", [])):
        if v is not None and k < day:
            T[k] = round(float(v), 1)
            n += 1
    for k in [k for k in T if k < (now - timedelta(days=800)).strftime("%Y-%m-%d")]:
        del T[k]
    st["tout_d"] = day
    print(f"Venku po dnech: {n} dní z Open-Meteo, celkem {len(T)}")


def water_remind(data, st, now, topic):
    """6.66 (Petr): voda v chatě teče od jara (pustí se podle počasí, obvykle v březnu, v sobotu) do podzimu (listopad).
    • voda zavřená (poslední záznam voda_vyp): od 1. 3. každou sobotu v 9:00 „Je voda puštěná?“, dokud nepotvrdím
    • voda puštěná: každý měsíc od 1. dne denně v 9:00 „Zadej stav vodoměru“, dokud v tom měsíci odečet není"""
    U = data.get("util") or []
    E = [e for e in U if e[1] in ("voda_zap", "voda_vyp")]
    on = not E or E[-1][1] == "voda_zap"
    day = now.strftime("%Y-%m-%d")
    ws = st.setdefault("water", {})
    if not on and 3 <= now.month <= 10 and now.weekday() == 5:
        todo_add(data, 2, "potvrď, jestli je puštěná voda – tlačítko „💧 Voda puštěná“ je v části Plyn a voda", "ok")
    if now.hour < 9 or ws.get("d") == day:
        return
    if not on:
        if 3 <= now.month <= 10 and now.weekday() == 5:
            ws["d"] = day
            ntfy(topic, "💧 Potvrď, až pustíš vodu v chatě",
                 "V části Plyn a voda zmáčkni „💧 Voda puštěná“ a zadej stav vodoměru, ať se dá počítat spotřeba. Připomínám každou sobotu, dokud to nepotvrdíš.",
                 3, "droplet")
    else:
        m0 = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).timestamp()
        if not any(e[1] == "voda" and e[0] >= m0 for e in U) and not (E and E[-1][0] >= m0):
            ws["d"] = day
            ntfy(topic, "💧 Zadej stav vodoměru",
                 "Tento měsíc ještě není odečet vody. Plyn a voda → „💧 Odečet vody“. Připomínám denně, dokud ho nezadáš. "
                 "Na zimu vodu zavřeš tlačítkem „🚱 Voda zavřená“ (s posledním odečtem).", 3, "droplet")


def kontrola_entries(data):
    """6.68 (Petr: večerní kontrola na webu, s historií): kontrola.txt – zapisuje ji naplánovaná úloha „Chata – večerní
    kontrola“ (Claude) blokem „=== YYYY-MM-DD HH:MM ===“ a textem. Web ukáže posledních 30."""
    try:
        txt = open("kontrola.txt", encoding="utf-8").read()
    except OSError:
        txt = ""
    out = []
    for blk in re.split(r"^=== ", txt, flags=re.M)[1:]:
        head, _, body = blk.partition("\n")
        try:
            t = int(datetime.strptime(head.strip(" =")[:16], "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp())
        except ValueError:
            continue
        out.append([t, body.strip()[:3000]])
    data["kontrola"] = sorted(out)[-30:]


def vydaje_entries(data):
    """6.62 (Petr: statistika výdajů – komponenty, opravy, náhradní díly): vydaje.txt „datum | kategorie | popis | Kč“
    (zapisuje web). Hlídač jen předá záznamy, součty a grafy počítá web (karta 💰 Náklady)."""
    try:
        lines = open(VYD_FILE, encoding="utf-8").read().splitlines()
    except OSError:
        lines = []
    out = []
    for ln in lines:
        if ln.lstrip().startswith("#"):
            continue
        b = [x.strip() for x in ln.split("|")]
        if len(b) < 4:
            continue
        try:
            t = int(datetime.strptime(b[0][:10], "%Y-%m-%d").replace(hour=12, tzinfo=TZ).timestamp())
            kc = float(b[3].replace(",", ".").replace(" ", "").replace("Kč", ""))
        except ValueError:
            continue
        out.append([t, b[1].lower(), b[2][:80], kc])
    out.sort(key=lambda x: x[0])
    data["vydaje"] = out

UTIL_KINDS = ("varic", "primotop", "sprcha", "voda", "cena_vody", "voda_zap", "voda_vyp")


def util_entries(data):
    """5.186 (Petr): lahve PB v chatě (vaření, primotop, sprcha), odečty vodoměru a cena vody – ručně z webu
    (spotreba.txt: „čas | druh | číslo“; lahev = cena Kč, voda = stav m³, cena_vody = Kč/m³ pro rok podle času).
    Hlídač jen předá záznamy, přehled po měsících a letech počítá web."""
    try:
        lines = open(UTIL_FILE, encoding="utf-8").read().splitlines()
    except OSError:
        lines = []
    out = []
    for ln in lines:
        b = [x.strip() for x in ln.split("#", 1)[0].split("|")]
        if len(b) < 3 or b[1].lower() not in UTIL_KINDS:
            continue
        try:
            t = int(datetime.strptime(b[0], "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp())
            v = float(b[2].replace(",", ".").replace(" ", ""))
        except ValueError:
            continue
        out.append([t, b[1].lower(), v])
    out.sort(key=lambda x: x[0])
    data["util"] = out


def lpg_bottle(data, st, now, topic, cfg):
    """5.239 (Petr): kolik plynu je ještě v lahvi u generátoru, na kolik nabití vystačí a kdy asi měnit.
    Zbývá = kg lahve − vyrobené kWh × g/kWh (nebo podle obvyklé výdrže lahve). Na nabití = průměr plynu na jedno nabití
    z plynu za 60 dní. Výměna = podle spotřeby plynu za posledních 30 dní (kg/den). Zpráva (ne alarm) jednou na lahev,
    když zbývá na 1 nabití nebo méně."""
    F = (data.get("fuel") or {}).get("lpg") or {}
    c = F.get("cur")
    data.pop("lpg_bottle", None)
    if not c or not c.get("kg"):
        return
    gpk = F.get("gpk")
    if c.get("used_kg") is not None:
        left = max(0.0, c["kg"] - c["used_kg"])
    elif c.get("left_pct") is not None:
        left = c["kg"] * c["left_pct"] / 100
    else:
        return
    ts = now.timestamp()
    runs = [r for r in data.get("fuel_runs") or [] if (r.get("wh_f") or {}).get("lpg", 0) > 100]
    kg_of = lambda r: r["wh_f"]["lpg"] / 1000 * gpk / 1000 if gpk else None
    r60 = [kg_of(r) for r in runs if r.get("t1", 0) >= ts - 60 * 86400 and kg_of(r)]
    per_run = sum(r60) / len(r60) if r60 else None
    k30 = sum(kg_of(r) or 0 for r in runs if r.get("t1", 0) >= ts - 30 * 86400)
    span = min(30.0, max(7.0, (ts - min((r.get("t0") or r.get("t1") for r in runs), default=ts)) / 86400)) if runs else None
    per_day = k30 / span if span and k30 > 0 else None
    n_left = left / per_run if per_run else None
    t_end = ts + left / per_day * 86400 if per_day else None
    B = {"left_kg": round(left, 1), "kg": c["kg"], "pct": round(left / c["kg"] * 100), "t": int(c["t"]),
         "per_run": round(per_run, 2) if per_run else None, "n_left": round(n_left, 1) if n_left is not None else None,
         "per_day": round(per_day, 3) if per_day else None, "t_end": int(t_end) if t_end else None, "gpk": gpk}
    data["lpg_bottle"] = B
    print(f"Lahev PB: zbývá ~{left:.1f} kg z {c['kg']:.0f} kg, na nabití ~{per_run or 0:.2f} kg → ~{n_left or 0:.1f} nabití, "
          f"výměna ~{datetime.fromtimestamp(t_end, TZ).strftime('%-d. %-m.') if t_end else '?'}")
    if n_left is not None and n_left <= 1.0 and st.get("lpg_low") != int(c["t"]) and not in_quiet():
        todo_add(data, 4, f"připrav novou lahev PB k generátoru – zbývá asi {fmt(left, 1)} kg, to vystačí asi na 1 nabití", "warn", "gen", cat=4,
                 nt={"ico": "🔥", "prio": 3, "tags": "fire", "done": lambda: st.__setitem__("lpg_low", int(c["t"]))})


def _gen_tank_pct(data):
    ge_ = data.get("gen_tank_est") or {}            # 6.175: generátoru se nevěří – platí odhad z tankování a spotřeby
    if ge_.get("pct") is not None:
        return float(ge_["pct"])
    for g in data.get("ef_gens") or []:
        f_ = (g.get("gd") or {}).get("fuel")
        if f_ is not None:
            return float(f_)
    ge = data.get("gen_tank_est") or {}             # 6.174: generátor offline → odhad (poslední stav − spálený benzín)
    if ge.get("pct") is not None:
        return float(ge["pct"])
    gt = data.get("gen_tank") or {}                 # 6.115: vypnutý generátor nehlásí nic → poslední známý stav nádrže
    if gt.get("pct") is not None:
        return float(gt["pct"])
    runs_ = [r for r in data.get("fuel_runs") or [] if (r.get("tk") or [None, None])[1] is not None]   # 6.116: konec posledního nabíjení
    return float(max(runs_, key=lambda r: r.get("t0") or 0)["tk"][1]) if runs_ else None


def gen_tank_est(data, st, now, cfg):
    """6.175 (Petr: „generátor píše stavy nádrže divně, nevěřím mu – řídit se naučenou spotřebou a po každém dolití
    kalibrovat“): benzín v nádrži = od posledního tankování do plna (plná nádrž = gen_nadrz_l) − spálený benzín
    (energie z generátoru na benzín × naučená spotřeba l/kWh z tankování do plna); částečné dolití s litry se přičte,
    bez litrů je stav do příštího tankování do plna neznámý. Při tankování do plna se změřenými litry se porovná odhad
    se skutečností (data["gen_tank_cal"]). Bez jediného tankování do plna záloha: poslední stav z generátoru − spálené.
    data["gen_tank_est"] = {pct, src, bt, base, used_l, kwh}."""
    data.pop("gen_tank_est", None)
    if not st.get("fix_gen1213"):                           # 6.371: 13. 12. 17:13 generátor hlásil 0–1 % (po falešném skoku
        st["fix_gen1213"] = 1                               # nahoru v 16:52) – nádrž prázdná, Petr to potvrdil
        data.setdefault("gen_empty", []).append(int(datetime(2026, 12, 13, 17, 13, tzinfo=TZ).timestamp()))
    lpk = ((data.get("fuel") or {}).get("benzin") or {}).get("lpk")
    if not lpk:
        return
    V = float(cfg.get("gen_nadrz_l") or 4.0)
    fl = st.get("fuel_log") or []
    e_now = float((st.get("fuel_e") or {}).get("benzin", 0.0))
    def e_at(t):                                            # počítadlo energie na benzín v čase t (poslední bod průběhu před t)
        v = None
        for x in fl:
            if x[0] <= t:
                v = x[2]
            else:
                break
        if v is None and fl:                                # před začátkem průběhu (60 dní) – první známý stav
            v = fl[0][2]
        return float(v) if v is not None else None
    FB_ = (data.get("fuel") or {}).get("benzin") or {}
    hist = sorted([e for e in FB_.get("hist") or [] if e.get("t")] + [{"t": t, "empty": True} for t in FB_.get("ends") or []]
                  + [{"t": t, "empty": True, "auto": 1} for t in data.get("gen_empty") or []],   # 6.371: generátor hlásil ≤ 2 %
                  key=lambda e: e["t"])      # 6.198: „nádrž vyjela do prázdna“ = známý stav 0 l
    # 6.293 (Petr 9. 12.: „generátor ukazuje 0 %, ale v nádrži je ~25 %“ – po vyjetí nádrže 6. 12. 16:11 dolil do plna, ale
    # tankování nezadal, takže odhad počítal od prázdné nádrže): dolití, které pozná generátor (skok o 10 % a víc nahoru,
    # data["gen_refills"]), se použije samo, když v té době (± 2 h) není tankování zadané ručně – na 95 % a víc = do plna,
    # jinak se přičtou litry podle skoku
    man_t = [e["t"] for e in hist if e.get("full") or e.get("l")]
    for rf in data.get("gen_refills") or []:
        try:
            t_, f0_, f1_, l_ = int(rf[0]), float(rf[1]), float(rf[2]), float(rf[3])
        except (TypeError, ValueError, IndexError):
            continue
        if any(abs(t_ - m) < 7200 for m in man_t):
            continue
        hist.append({"t": t_, "full": True, "auto": 1} if f1_ >= 95 else {"t": t_, "l": l_, "auto": 1})
    hist.sort(key=lambda e: e["t"])
    lvl, e_last, base, used, kwh, cal = None, None, None, 0.0, 0.0, []
    for e in hist:
        ee = e_at(e["t"])
        if lvl is not None and e_last is not None and ee is not None and ee > e_last:
            d_ = (ee - e_last) / 1000
            lvl -= d_ * lpk; used += d_ * lpk; kwh += d_
        if e.get("empty"):
            if lvl is not None:
                cal.append({"t": e["t"], "pred": round(max(0.0, lvl), 2), "real": 0.0, "l": None, "kwh": round(kwh, 2), "empty": True})
            lvl, base, used, kwh = 0.0, e, 0.0, 0.0
        elif e.get("full"):
            if lvl is not None and e.get("l"):              # kalibrace: odhad těsně před tankováním × skutečnost (plná − dolito)
                cal.append({"t": e["t"], "pred": round(max(0.0, lvl), 2), "real": round(max(0.0, V - float(e["l"])), 2), "l": float(e["l"]), "kwh": round(kwh, 2)})
            lvl, base, used, kwh = V, e, 0.0, 0.0
        elif lvl is not None:
            lvl = min(V, max(0.0, lvl) + float(e["l"])) if e.get("l") else None
            if lvl is None:
                base = e
        e_last = ee if ee is not None else e_last
    data["gen_tank_cal"] = cal[-10:]
    # 6.372 (Petr 14. 12.: „když máme údaj z generátoru, má přednost před výpočtem“ → varianta C: platí NOVĚJŠÍ údaj):
    # nové hlášení generátoru (změna stavu) po posledním tankování / vyjetí → od něj (− spálené od té doby); ruční tankování
    # zadané později přepíše starší údaj generátoru, dokud generátor nenahlásí nový
    gt = data.get("gen_tank") or {}
    last_ev = max((e["t"] for e in hist), default=0)
    if gt.get("pct") is not None and gt.get("tc") and gt["tc"] >= last_ev:
        d_ = max(0.0, e_now - float(gt.get("ec") if gt.get("ec") is not None else e_now)) / 1000
        pct = max(0.0, min(100.0, float(gt["pct"]) - d_ * lpk / V * 100))
        data["gen_tank_est"] = {"pct": round(pct), "src": "gen", "bt": gt["tc"], "base": gt["pct"], "used_l": round(d_ * lpk, 2), "kwh": round(d_, 2)}
        print(f"Nádrž generátoru: {pct:.0f} % – podle generátoru (nahlásil {gt['pct']} % "
              f"{datetime.fromtimestamp(gt['tc'], TZ).strftime('%d. %m. %H:%M')}, novější než poslední tankování; od té doby spáleno {d_ * lpk:.2f} l)")
        return
    if base is not None:
        if lvl is not None and e_last is not None and e_now > e_last:
            d_ = (e_now - e_last) / 1000
            lvl -= d_ * lpk; used += d_ * lpk; kwh += d_
        pct = None if lvl is None else max(0.0, min(100.0, lvl / V * 100))
        data["gen_tank_est"] = {"pct": None if pct is None else round(pct), "src": "plna" if base.get("full") else "prazdna" if base.get("empty") else "nevim",
                                "bt": base["t"], "base": 100 if base.get("full") else 0 if base.get("empty") else None, "used_l": round(used, 2), "kwh": round(kwh, 2)}
        print(f"Nádrž generátoru: odhad {'?' if pct is None else f'{pct:.0f} %'} (od {'tankování do plna' + (' – poznal generátor' if base.get('auto') else '') if base.get('full') else ('nádrž prázdná podle generátoru' if base.get('auto') else 'vyjetí nádrže') if base.get('empty') else 'tankování bez litrů'} "
              f"{datetime.fromtimestamp(base['t'], TZ).strftime('%d. %m. %H:%M')}: {kwh:.2f} kWh na benzín × {lpk} l/kWh = {used:.2f} l)"
              + (f"; kalibrace: " + ", ".join(f"{datetime.fromtimestamp(c['t'], TZ).strftime('%d. %m.')} odhad {c['pred']} l / skutečně {c['real']} l" for c in cal[-3:]) if cal else ""))
        return
    gt = data.get("gen_tank") or {}                         # záloha: zatím žádné tankování do plna
    if gt.get("pct") is None or not gt.get("t"):
        return
    e0 = gt.get("e") if gt.get("e") is not None else e_at(gt["t"])
    if e0 is None:
        return
    d_ = max(0.0, e_now - float(e0)) / 1000
    pct = max(0.0, min(100.0, float(gt["pct"]) - d_ * lpk / V * 100))
    data["gen_tank_est"] = {"pct": round(pct), "src": "gen", "bt": gt["t"], "base": gt["pct"], "used_l": round(d_ * lpk, 2), "kwh": round(d_, 2)}
    print(f"Nádrž generátoru: odhad {pct:.0f} % (zatím bez tankování do plna – z generátoru {gt['pct']} % − {d_ * lpk:.2f} l)")


def fuel_reserve(data, st, now, cfg):
    """5.292 (Petr): zásoba paliva. kanystry = „šedý 5:1, černý 5:0, velký 10:10“ (jméno objem:teď litrů), lahve_pb =
    „10:0, 10:?“ (lahve mimo generátor: objem:kg, ? = nevím). Benzín: od zadání ubývá to, co generátor spálil
    (litry z ubylých % nádrže při nabíjení); celkem = kanystry + nádrž při zadání − spáleno, v kanystrech = celkem − nádrž
    teď. Plyn: lahve mimo generátor + odhad zbytku připojené lahve. data["fuel_res"]."""
    V = float(cfg.get("gen_nadrz_l") or 4.0)
    gen_tank_est(data, st, now, cfg)
    tank = _gen_tank_pct(data)
    tank_l = round(tank / 100 * V, 2) if tank is not None else None
    kan, sig = [], str(cfg.get("kanystry") or "").strip()
    for part in sig.split(","):
        part = part.strip()
        if not part:
            continue
        nm_, _, val = part.rpartition(" ")
        cap_, _, cur_ = val.partition(":")
        try:
            kan.append({"n": nm_ or "kanystr", "cap": float(cap_.replace(",", ".")), "l": float(cur_.replace(",", ".")) if cur_ else None})
        except ValueError:
            continue
    rb = st.setdefault("fuel_resb", {})
    if sig and rb.get("sig") != sig:                         # nové zadání → od teď se odečítá
        rb.clear()
        rb.update({"sig": sig, "t": int(now.timestamp()), "tank_l": tank_l})
    # 6.8: z kanystrů ubývá to, co se dolije do generátoru (záznamy tankování po zadání zásoby; litry zadané, jinak
    # odhad z posledního stavu nádrže před tankováním × objem). Celkem = kanystry + nádrž teď.
    runs_ = sorted(data.get("fuel_runs") or [], key=lambda r: r.get("t0") or 0)
    poured = 0.0
    for e in ((data.get("fuel") or {}).get("benzin") or {}).get("hist") or []:
        if not rb.get("t") or e["t"] < rb["t"]:
            continue
        if e.get("l"):
            poured += float(e["l"])
        elif e.get("full"):
            last = [r for r in runs_ if (r.get("t0") or 0) < e["t"] and (r.get("tk") or [None, None])[1] is not None]
            poured += (100 - last[-1]["tk"][1]) / 100 * V if last else 0.0
    # 6.297: i dolití, které poznal generátor a nebylo zadané ručně (bylo z kanystru) – litry podle skoku nádrže
    mt_ = [e["t"] for e in ((data.get("fuel") or {}).get("benzin") or {}).get("hist") or []]
    for rf in data.get("gen_refills") or []:
        try:
            t_, l_ = int(rf[0]), float(rf[3])
        except (TypeError, ValueError, IndexError):
            continue
        if rb.get("t") and t_ >= rb["t"] and not any(abs(t_ - m) < 7200 for m in mt_):
            poured += l_
    kan_now = round(max(0.0, sum(k["l"] or 0 for k in kan) - poured), 1) if kan else None
    tot = round(kan_now + (tank_l or 0), 1) if kan_now is not None else None
    burned = poured
    ben = {"kan": kan, "tank_l": tank_l, "tot": tot, "kan_now": kan_now, "burned": round(poured, 2), "t": rb.get("t")}
    bot = []
    for part in str(cfg.get("lahve_pb") or "").split(","):
        cap_, _, kg_ = part.strip().partition(":")
        try:
            bot.append({"cap": float(cap_.replace(",", ".")), "kg": None if kg_.strip() in ("", "?") else float(kg_.replace(",", "."))})
        except ValueError:
            continue
    cur = ((data.get("fuel") or {}).get("lpg") or {}).get("cur")
    conn = round(max(0.0, cur["kg"] - (cur.get("used_kg") or 0)), 1) if cur and cur.get("kg") else None
    lpg = {"bot": bot, "spare_kg": round(sum(b["kg"] or 0 for b in bot), 1), "unknown": sum(1 for b in bot if b["kg"] is None), "conn_kg": conn}
    data["fuel_res"] = {"benzin": ben, "lpg": lpg}
    print(f"Zásoba paliva: benzín v kanystrech {kan_now if kan_now is not None else '?'} l, nádrž {tank_l if tank_l is not None else '?'} l (dolito od zadání {poured:.2f} l), "
          f"PB mimo generátor {lpg['spare_kg']} kg + {lpg['unknown']}× nevím, připojená ~{conn if conn is not None else '?'} kg")


def fuel_choice(data, st, cfg, t):
    """5.292 (Petr): jaké palivo na nabíjení – plyn v mrazu špatně odpařuje → pod gen_plyn_min_C (0 °C) venku benzín,
    jinak plyn (když je); když zvolené palivo chybí, to druhé. → (palivo, důvod)"""
    thr = float(cfg.get("gen_plyn_min_C") if cfg.get("gen_plyn_min_C") is not None else 0)
    T = None
    try:
        import chladnuti
        O = sorted((int(a), v) for a, v in ((st.get("wo") or {}).get("h") or {}).items())
        fn = chladnuti._tout_fn(O, chladnuti._meas(data, cfg.get("chladnuti_venku_teplomer", "OUTDOOR")), float(st.get("wo_bias") or 0.0))
        T = fn(t)
    except Exception:
        T = None
    R = data.get("fuel_res") or {}
    b_tot = (R.get("benzin") or {}).get("tot")
    L = R.get("lpg") or {}
    lpg_has = (L.get("conn_kg") or 0) > 0.3 or (L.get("spare_kg") or 0) > 0 or (L.get("unknown") or 0) > 0 or not L.get("bot")
    ben_has = b_tot is None or b_tot > 0.5
    if T is not None and T < thr:
        f, why = "benzin", f"venku ~{fmt(T, 0)} °C – plyn v mrazu nejede dobře"
        if not ben_has:
            f, why = "lpg", f"venku ~{fmt(T, 0)} °C, ale benzín došel – plyn v mrazu nemusí dát výkon"
    else:
        f, why = "lpg", (f"venku ~{fmt(T, 0)} °C" if T is not None else "")
        if not lpg_has:
            f, why = "benzin", "plyn došel"
    return f, why


def fuel_stats(data, st, now, cfg):
    """5.26: lahve PB a tankování benzínu (palivo.txt, zapisuje web: „čas | lpg/benzin | cena Kč | plna/castecna | litry“).
    Energie generátoru podle paliva (st.fuel_e – roste během nabíjení). Každý záznam = od té chvíle se pálí tohle palivo
    → kWh na lahev / tankování = počítadlo u dalšího záznamu stejného paliva − počítadlo při tomto záznamu.
    5.135: cena za kWh zvlášť pro každou lahev (její cena / její kWh); nabíjení se ocení lahví, ze které se tehdy pálilo.
    data["fuel"] = {lpg|benzin: {cur, avg_kwh, czk_kwh, n, hist}}, ceny nabíjení do data["fuel_runs"]."""
    try:
        lines = open(FUEL_FILE, encoding="utf-8").read().splitlines()
    except OSError:
        lines = []
    ent = []
    for ln in lines:
        ln = ln.split("#", 1)[0].strip()
        bits = [b.strip() for b in ln.split("|")]
        if len(bits) < 3:
            continue
        try:
            t = int(datetime.strptime(bits[0], "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp())
            f = "lpg" if bits[1].lower().startswith(("lpg", "plyn", "pb")) else "benzin"
            price = float(bits[2].lower().replace("kč", "").replace(",", ".").strip() or 0)
        except ValueError:
            continue
        full = not (len(bits) > 3 and bits[3].lower().startswith(("cast", "část", "ne")))
        end = len(bits) > 3 and bits[3].lower().startswith(("prazd", "prázd"))     # 5.254: lahev došla (bez nové)
        lit = None
        if len(bits) > 4:
            try:
                lit = float(bits[4].lower().replace("l", "").replace(",", ".").strip())
            except ValueError:
                pass
        kg = (lit if f == "lpg" and lit else None) or (10.0 if f == "lpg" and full else None)   # 5.164: u plynu 5. sloupec = kg (plná 10)
        ent.append({"t": t, "f": f, "price": price, "full": full, "l": lit if f == "benzin" else None, "kg": kg if not end else None, "end": end})
    ent.sort(key=lambda e: e["t"])
    fe = st.setdefault("fuel_e", {})
    snap = st.setdefault("fuel_snap", {})
    if not st.get("fuel_e_t0"):
        # jednorázově: plyn se pálí od 23. 10. ~21:00 (Petr: všechno nabíjení z plynu je z nové lahve) – energie z doby
        # před počítadlem: hodinová historie zásuvky generátoru 23. 10. od 21 h + dnešní součet z EcoFlow
        gip = str(cfg.get("zasuvka_generator") or "7")
        h23 = ((data.get("tp_hist") or {}).get(gip) or {}).get("2026-10-23") or []
        seed = sum(x for x in h23[21:] if x) + (((data.get("days") or {}).get(now.strftime("%Y-%m-%d")) or {}).get("gq") or 0)
        fe["lpg"] = round(fe.get("lpg", 0.0) + seed, 1)
        st["fuel_e_t0"] = int(now.timestamp())
        log("ev", f"Palivo: počítadlo plynu založeno s {fmt(seed / 1000, 2)} kWh (od 23. 10. 21 h)")
    fl = st.get("fuel_log") or []
    def c_at(f, t):                                         # 5.136: stav počítadla paliva v čase t (z průběhu)
        i_ = 1 if f == "lpg" else 2
        if not fl or t < fl[0][0]:
            return None
        if t >= fl[-1][0]:
            return fe.get(f, 0.0)
        for a, b in zip(fl, fl[1:]):
            if a[0] <= t <= b[0]:
                return a[i_] + (b[i_] - a[i_]) * ((t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0)
        return fe.get(f, 0.0)
    for e in ent:                                           # počítadlo energie v okamžiku záznamu
        k = f"{e['f']}:{e['t']}"
        if k not in snap:
            c_ = c_at(e["f"], e["t"])
            if e["t"] < st["fuel_e_t0"]:
                snap[k] = 0.0                               # záznam z doby před počítadlem → od začátku
            else:
                snap[k] = round(c_ if c_ is not None else fe.get(e["f"], 0.0), 1)
    out, fuel_hist_all = {}, {}
    for f in ("lpg", "benzin"):
        es = [e for e in ent if e["f"] == f]
        hist = []
        for i, e in enumerate(es):
            if e.get("end"):
                continue                                     # 5.254: „lahev došla“ jen uzavře předchozí
            a = snap.get(f"{f}:{e['t']}", 0.0)
            closed = i + 1 < len(es)
            b = snap.get(f"{f}:{es[i + 1]['t']}", fe.get(f, 0.0)) if closed else fe.get(f, 0.0)
            hist.append({"t": e["t"], "t1": es[i + 1]["t"] if closed else None, "price": e["price"], "full": e["full"], "l": e["l"],
                         "kg": e.get("kg"), "wh": round(max(0.0, b - a)), "closed": closed, "c0": a, "c1": b if closed else None,
                         "to_empty": bool(closed and es[i + 1].get("end"))})      # 6.198: benzín – nádrž pak vyjela do prázdna
        ok = [x for x in hist if x["closed"] and x["full"] and x["wh"] > 100]
        avg_kwh = sum(x["wh"] for x in ok) / len(ok) / 1000 if ok else None    # jen energie – ceny do průměru nevstupují
        # 5.135: každá lahev má vlastní cenu za kWh (Petr: cena plynu se mění, změna jedné lahve nesmí změnit ostatní).
        # Spotřebovaná plná: její cena / její kWh. Rozpálená nebo částečná: její cena / obvyklé kWh na lahev (odhad).
        # 5.164: předběžně podle spotřeby generátoru – kolik g plynu stojí 1 kWh (měřeno g/h při nabíjení na plyn)
        fg = (st.get("fuel_gr") or {}).get(f)
        # 5.165 (Petr): nabíjení před měřením g/h – odhad 660 g/h při plném výkonu (~1524 W, změřeno) = ~433 g/kWh,
        # přičte se jednou: energie aktuální lahve od jejího zápisu do začátku měření
        if f == "lpg" and fg is not None and st.get("fuel_gr0") is not None and not st.get("fuel_gr_seed") and es:
            pre = max(0.0, st["fuel_gr0"] - snap.get(f"lpg:{es[-1]['t']}", 0.0))
            fg[0], fg[1] = round(fg[0] + pre * 660 / 1524, 1), round(fg[1] + pre, 1)
            st["fuel_gr_seed"] = round(pre)
            log("ev", f"Plyn: nabíjení před měřením g/h ({fmt(pre / 1000, 2)} kWh) dopočteno odhadem 660 g/h při ~1,5 kW")
        gpk = fg[0] / (fg[1] / 1000) if f == "lpg" and fg and fg[1] >= 300 else None
        # 5.254 (Petr): jakmile je nějaká lahev skutečně spotřebovaná, platí její skutečná spotřeba (kg ÷ kWh), ne odhad z g/h
        real_ = [x["kg"] * 1e6 / x["wh"] for x in ok if f == "lpg" and x.get("kg") and x["wh"] > 1000]
        gpk_src = "g/h"
        if real_:
            gpk, gpk_src = sum(real_) / len(real_), "lahve"
        # 5.181 (Petr): benzín – generátor hlásí stav nádrže v %; spotřeba = ubylé % × objem nádrže (gen_nadrz_l).
        # Litr stojí cena tankování ÷ litry; 1 kWh = Kč/l × l/kWh (l/kWh ze všech nabíjení na benzín s měřením nádrže).
        lpk, lpk_fill = None, False
        if f == "benzin":
            rl_ = [(r_["lit"], (r_.get("wh_f") or {}).get("benzin", 0)) for r_ in data.get("fuel_runs") or []
                   if r_.get("lit") is not None and (r_.get("wh_f") or {}).get("benzin", 0) > 50 and not (r_.get("wh_f") or {}).get("lpg")]
            sl_, sw_ = sum(a for a, _ in rl_), sum(b for _, b in rl_)
            lpk = sl_ / (sw_ / 1000) if sw_ >= 300 and sl_ > 0 else None
            # 6.8 (Petr: „do generátoru se opravdu vešlo 4 l“; ukazatel % po startu jednou skočil o 22 %): spolehlivější je
            # tankování do plna – litry dolité do plna ÷ kWh od předchozího tankování do plna. Jakmile je, platí to.
            hs_ = sorted(hist, key=lambda x: x["t"])
            # 6.198 (Petr: „včerejší nabíjení vyčerpalo nádrž na 0 – přesný údaj, kalibruj tím spotřebu“): od tankování do plna
            # do vyjetí do prázdna se spálila celá nádrž (gen_nadrz_l) – stejně dobrý údaj jako litry dolité do plna
            V_ = float(cfg.get("gen_nadrz_l") or 4.0)
            fl_ = [(V_, x["wh"]) if x.get("to_empty") else (y["l"], x["wh"]) for x, y in zip(hs_, hs_[1:] + [{}])
                   if x.get("full") and x.get("wh", 0) > 500 and (x.get("to_empty") or (y.get("full") and y.get("l")))]
            if fl_:
                lpk_fill = True
                lpk = sum(a for a, _ in fl_) / (sum(b for _, b in fl_) / 1000)
                print(f"Benzín: spotřeba z tankování do plna {lpk:.3f} l/kWh ({sum(a for a, _ in fl_)} l / {sum(b for _, b in fl_) / 1000:.2f} kWh)")
        for x in hist:
            if f == "benzin":
                # 5.292 (Petr): u benzínu se zadává cena za litr (jak ukazuje stojan); litry jsou nepovinné
                x["czk_l"] = round(x["price"], 2) if x.get("price") else None
                x["czk_kwh"], x["est"] = (round(x["czk_l"] * lpk, 1), True) if x["czk_l"] and lpk else (None, True)
                continue
            if not x["full"] and gpk:
                # 6.55 (Petr: „cenu zadávám vždy za celou lahev, množství jen odhaduju – jako kalibrační data k ničemu“):
                # částečná lahev – Kč za kg z ceny celé lahve (10 kg), spotřeba g/kWh ze spotřebovaných plných lahví;
                # odhad kg se do ceny ani do kalibrace nepočítá
                x["czk_kwh"], x["est"] = round(x["price"] / 10.0 * gpk / 1000, 1), True
            elif x["closed"] and x["full"] and x["wh"] > 100:
                x["czk_kwh"], x["est"] = round(x["price"] / (x["wh"] / 1000), 1), False
            elif avg_kwh and x["full"]:
                x["czk_kwh"], x["est"] = round(x["price"] / avg_kwh, 1), True
            elif gpk and x.get("kg") and not x["closed"]:
                x["czk_kwh"], x["est"] = round(x["price"] / (x["kg"] * 1000 / gpk), 1), True   # 5.164: z kg lahve a g/kWh
            elif x["closed"] and x["wh"] > 100 and not x["full"]:
                x["czk_kwh"], x["est"] = round(x["price"] / (x["wh"] / 1000), 1), False   # částečná: zaplacená cena / co z ní bylo
            else:
                x["czk_kwh"], x["est"] = None, True
        cur = hist[-1] if hist else None
        if cur and not cur["closed"]:
            cur = dict(cur)
            cur["left_pct"] = round(max(0.0, 100 - cur["wh"] / 1000 / avg_kwh * 100)) if avg_kwh and cur["full"] else None
            if gpk and cur.get("kg"):                        # 5.164: spotřebováno kg = vyrobené kWh × g/kWh
                cur["used_kg"] = round(cur["wh"] / 1000 * gpk / 1000, 2)
                if cur["left_pct"] is None:
                    cur["left_pct"] = round(max(0.0, 100 - cur["used_kg"] / cur["kg"] * 100))
                cur["kwh_est"] = round(cur["kg"] * 1000 / gpk, 1)
        now_c = next((x["czk_kwh"] for x in reversed(hist) if x["czk_kwh"]), None)    # dnešní cena = poslední lahev s cenou
        out[f] = {"cur": cur if cur and not cur["closed"] else None, "avg_kwh": round(avg_kwh, 2) if avg_kwh else None,
                  "gpk": round(gpk) if gpk else None, "gpk_src": gpk_src if f == "lpg" and gpk else None,
                  "g_kwh_n": round(fg[1] / 1000, 2) if gpk and fg else None,
                  "lpk": round(lpk, 3) if lpk else None, "lpk_src": ("plna" if lpk_fill else "nadrz") if lpk else None, "nadrz_l": float(cfg.get("gen_nadrz_l") or 4.0) if f == "benzin" else None,
                  "czk_kwh": now_c, "n": len(ok), "hist": hist[-12:], "e": round(fe.get(f, 0.0)),
                  "last_t": max((e["t"] for e in es), default=None),      # 5.256: poslední záznam (i „lahev došla“)
                  "ends": [e["t"] for e in es if e.get("end")][-12:]}     # 6.198: nádrž / lahev došla
        fuel_hist_all[f] = hist
    data["fuel"] = out
    for r_ in [r_ for r_ in data.get("fuel_runs") or [] if (r_.get("wh_f") or {}).get("benzin", 0) > 50][-5:]:   # 5.292: kontrola benzínu
        print(f"Benzín – nabíjení {datetime.fromtimestamp(r_.get('t0') or 0, TZ).strftime('%-d. %-m. %H:%M')}: {r_['wh_f']['benzin']} Wh, "
              f"nádrž {r_.get('tk')}, {r_.get('lit')} l, l/kWh {(out.get('benzin') or {}).get('lpk')}, Kč {((r_.get('czk_f') or {}).get('benzin'))}")
    # 5.254 (Petr): přehled lahví – od kdy do kdy, nabíjení, kWh z generátoru / do River / v chatě, skutečná spotřeba a cena
    bots = []
    days_ = data.get("days") or {}
    for x in fuel_hist_all.get("lpg") or []:
        t0_, t1_ = x["t"], x["t1"] or int(now.timestamp())
        rs_ = [r for r in data.get("fuel_runs") or [] if t0_ <= (r.get("t0") or r.get("t1") or 0) < t1_ and (r.get("wh_f") or {}).get("lpg", 0) > 50]
        d0_, d1_ = datetime.fromtimestamp(t0_, TZ).strftime("%Y-%m-%d"), datetime.fromtimestamp(t1_, TZ).strftime("%Y-%m-%d")
        ch_ = sum((e.get("o") or 0) for k_, dd_ in days_.items() if d0_ <= k_ <= d1_ for e in (dd_.get("rv") or {}).values())
        rv_ = sum(sum((r.get("rv") or {}).values()) for r in rs_)
        nb_ = {"t0": t0_, "t1": x["t1"], "price": x["price"], "kg": x.get("kg"), "full": x["full"], "closed": x["closed"],
               "wh": x["wh"], "runs": len(rs_), "rivers": sum(len([v for v in (r.get("rv") or {}).values() if v > 50]) for r in rs_),
               "rv_wh": round(rv_), "ch_wh": round(ch_), "czk_kwh": x.get("czk_kwh"), "est": x.get("est")}
        if x["closed"] and x["full"] and x.get("kg") and x["wh"] > 1000:          # 6.55: jen plná lahev (kg známe)
            nb_["g_kwh"] = round(x["kg"] * 1e6 / x["wh"])
        elif not x["full"] and (out.get("lpg") or {}).get("gpk"):
            nb_["kg_est"] = round(x["wh"] / 1000 * out["lpg"]["gpk"] / 1000, 1)   # 6.55: kolik v ní asi bylo (z výroby)
        if x["price"] and ch_ > 100:
            nb_["czk_ch"] = round(x["price"] / (ch_ / 1000), 1) if x["closed"] and x["full"] else None
        bots.append(nb_)
    out.setdefault("lpg", {})["bottles"] = bots
    # 6.297 (Petr: „u plynu máme, kolik na lahev atd. – chybí analogie pro benzín, záložka vedle Lahve“): úseky benzínu od
    # jednoho tankování do dalšího (ručně zadaná tankování + dolití, které poznal generátor; konec i „nádrž vyjela“) –
    # kWh z generátoru / do River / v chatě, spálené litry (kWh × l/kWh), cena 1 kWh, počet nabíjení
    bz_ = out.get("benzin") or {}
    lpk_ = bz_.get("lpk")
    hb_ = fuel_hist_all.get("benzin") or []
    pts_ = [{"t": x["t"], "src": "ručně", "full": x["full"], "l": x.get("l"), "czk_l": x.get("czk_l")} for x in hb_]
    mt_ = [p["t"] for p in pts_]
    for rf in data.get("gen_refills") or []:
        try:
            t_, f1_, l_ = int(rf[0]), float(rf[2]), float(rf[3])
        except (TypeError, ValueError, IndexError):
            continue
        if not any(abs(t_ - m) < 7200 for m in mt_):
            pts_.append({"t": t_, "src": "poznal generátor", "full": f1_ >= 95, "l": l_, "czk_l": None})
    ends_ = [t for t in bz_.get("ends") or []]
    pts_.sort(key=lambda p: p["t"])
    last_cz = None
    for p in pts_:                                           # cena: auto-dolití bere poslední zadanou cenu za litr
        if p["czk_l"]:
            last_cz = p["czk_l"]
        elif last_cz:
            p["czk_l"], p["cz_est"] = last_cz, True
    tanks = []
    nowt = int(now.timestamp())
    for i, p in enumerate(pts_):
        t0_ = p["t"]
        t1_ = pts_[i + 1]["t"] if i + 1 < len(pts_) else None
        e0_, e1_ = c_at("benzin", t0_), c_at("benzin", t1_ or nowt)
        wh_ = max(0.0, (e1_ or 0) - (e0_ or 0)) if e0_ is not None and e1_ is not None else 0.0
        te_ = t1_ or nowt
        # nabíjení patří k tankování podle konce (dolití pozná generátor až po startu – nabíjení začalo o chvíli dřív)
        rs_ = [r for r in data.get("fuel_runs") or [] if t0_ <= (r.get("t1") or r.get("t0") or 0) < te_ and (r.get("wh_f") or {}).get("benzin", 0) > 50]
        if rs_:
            wh_ = float(sum((r.get("wh_f") or {}).get("benzin", 0) for r in rs_))
        d0_, d1_ = datetime.fromtimestamp(t0_, TZ).strftime("%Y-%m-%d"), datetime.fromtimestamp(te_, TZ).strftime("%Y-%m-%d")
        ch_ = sum((e.get("o") or 0) for k_, dd_ in days_.items() if d0_ <= k_ <= d1_ for e in (dd_.get("rv") or {}).values()) if rs_ else 0
        rv_ = sum(sum((r.get("rv") or {}).values()) for r in rs_)
        tk_ = {"t0": t0_, "t1": t1_, "src": p["src"], "full": p["full"], "l_in": p.get("l"), "czk_l": p.get("czk_l"),
               "cz_est": bool(p.get("cz_est")), "closed": t1_ is not None, "wh": round(wh_), "runs": len(rs_),
               "rivers": sum(len([v for v in (r.get("rv") or {}).values() if v > 50]) for r in rs_), "rv_wh": round(rv_),
               "ch_wh": round(ch_), "empty": any(t0_ < e_ <= te_ for e_ in ends_)}
        if lpk_ and wh_ > 20:
            tk_["lit"] = round(wh_ / 1000 * lpk_, 2)
        if lpk_ and p.get("czk_l"):
            tk_["czk_kwh"] = round(p["czk_l"] * lpk_, 1)
        if p.get("czk_l") and lpk_ and wh_ > 100 and ch_ > 100:
            tk_["czk_ch"] = round(p["czk_l"] * wh_ / 1000 * lpk_ / (ch_ / 1000), 1)
        tanks.append(tk_)
    out.setdefault("benzin", {})["tanks"] = tanks[-30:]
    for t_ in tanks[-2:]:
        print(f"Benzín – tankování {datetime.fromtimestamp(t_['t0'], TZ).strftime('%-d. %-m. %H:%M')} ({t_['src']}): {t_['runs']}× nabíjení, "
              f"z generátoru {t_['wh'] / 1000:.2f} kWh, do River {t_['rv_wh'] / 1000:.2f} kWh, v chatě {t_['ch_wh'] / 1000:.2f} kWh, "
              f"spáleno ~{t_.get('lit', '?')} l, {t_.get('czk_kwh', '?')} Kč/kWh")
    for b_ in bots[-2:]:
        print(f"Lahev {datetime.fromtimestamp(b_['t0'], TZ).strftime('%-d. %-m.')}–{datetime.fromtimestamp(b_['t1'], TZ).strftime('%-d. %-m.') if b_['t1'] else 'teď'}: "
              f"{b_['runs']}× nabíjení, {b_['rivers']}× River, z generátoru {b_['wh'] / 1000:.2f} kWh, do River {b_['rv_wh'] / 1000:.2f} kWh, "
              f"v chatě {b_['ch_wh'] / 1000:.2f} kWh, {b_.get('g_kwh') or '?'} g/kWh, {b_.get('czk_kwh') or '?'} Kč/kWh gen, {b_.get('czk_ch') or '?'} Kč/kWh chata"
              + (f", částečná – bylo v ní asi {b_['kg_est']} kg" if b_.get("kg_est") else ""))
    for r in data.get("fuel_runs") or []:
        if r.get("c0") and r.get("c1"):
            # 5.136: každé palivo zvlášť a v rámci něj po lahvích – část nabíjení ze staré lahve a část z nové
            tot, miss, czf = 0.0, False, {}
            for f, c1 in r["c1"].items():
                c0 = r["c0"].get(f, c1)
                if c1 - c0 <= 5:
                    continue
                hs = fuel_hist_all.get(f) or []
                bz_ = out.get("benzin") or {}
                if f == "benzin" and bz_.get("lpk_src") == "plna":
                    # 6.13 (Petr: velký sloupec 14. 11.): ukazatel nádrže jednou skočil o 22 % → když je spotřeba změřená
                    # z tankování do plna, cena = kWh × l/kWh × Kč/l (stejně pro každé nabíjení)
                    tk_ = [x for x in hs if x["t"] <= (r.get("t0") or 0) and x.get("czk_l")] or [x for x in hs if x.get("czk_l")]
                    czf["benzin"] = (c1 - c0) / 1000 * bz_["lpk"] * tk_[-1]["czk_l"] if tk_ else None
                    tot += czf["benzin"] or 0
                    miss = miss or not tk_
                    continue
                if f == "benzin" and r.get("lit") is not None:
                    # 5.181: benzín = litry z nádrže × cena litru z posledního tankování před nabíjením
                    # (nabíjení bez měření nádrže → postaru podle kWh níž, cena 1 kWh = Kč/l × l/kWh)
                    tk_ = [x for x in hs if x["t"] <= (r.get("t0") or 0) and x.get("czk_l")] or [x for x in hs if x.get("czk_l")]
                    czf["benzin"] = r["lit"] * tk_[-1]["czk_l"] if tk_ else None
                    tot += czf["benzin"] or 0
                    miss = miss or not tk_
                    continue
                t_before, m_before, miss = tot, miss, False
                bnd = [(x.get("c0", snap.get(f"{f}:{x['t']}", 0.0)), x) for x in hs]
                for j, (a, x) in enumerate(bnd):
                    b = x["c1"] if x.get("c1") is not None else (bnd[j + 1][0] if j + 1 < len(bnd) else float("inf"))
                    ov = min(c1, b) - max(c0, a)
                    if ov > 0:
                        if x.get("czk_kwh"):
                            tot += ov / 1000 * x["czk_kwh"]
                        else:
                            miss = True
                if bnd and c0 < bnd[0][0]:
                    miss = True
                if not bnd:
                    miss = True
                czf[f] = None if miss else tot - t_before
                miss = miss or m_before
            # 5.182: jiný spotřebič na generátoru – jeho podíl paliva zvlášť (czk_x), nabíjení jen zbytek
            kx = min(1.0, (r.get("x") or 0) / r["wh"]) if r.get("wh") else 0.0
            r["czk_x"] = round(tot * kx) if kx and not miss else None
            r["czk"] = None if miss else round(tot * (1 - kx))
            r["czk_f"] = {f_: (round(v_ * (1 - kx), 1) if v_ is not None else None) for f_, v_ in czf.items()}
            continue
        # starší záznamy (bez počítadel): podle lahve, ze které se pálilo na začátku (5.135)
        hs = [x for x in fuel_hist_all.get(r.get("fuel")) or [] if x["t"] <= (r.get("t0") or 0)]
        c = hs[-1]["czk_kwh"] if hs else None
        r["czk"] = round(r["wh"] / 1000 * c) if c else None
        r["czk_f"] = {r.get("fuel") or "lpg": r["czk"]} if r["czk"] is not None else {}


def fridge_days(data, now, cfg):
    """4.73: kolik % dne běžel kompresor lednice – z uložených bodů (zásuvka lednice), každý bod váží čas do
    dalšího (nejvýš 15 min, při mezeře v datech se nepočítá). days[k]["fd"] = % času, "fh" = pokryté hodiny,
    "fn" = rozběhů, "fw" = průměrný příkon za běhu (W). Přepisuje se jen lepším pokrytím (body se po 14 dnech mažou)."""
    fid = str(cfg.get("zasuvka_lednice") or "4")
    pts = [(p["t"], p["tp"][fid]) for p in data.get("points", []) if (p.get("tp") or {}).get(fid) is not None]
    agg = {}
    for (t, w), (t2, _) in zip(pts, pts[1:] + [(now.timestamp(), None)]):
        dt = t2 - t
        if dt <= 0 or dt > 900:
            continue
        k = datetime.fromtimestamp(t, TZ).strftime("%Y-%m-%d")
        a = agg.setdefault(k, {"tot": 0.0, "on": 0.0, "wh": 0.0, "n": 0, "prev": None})
        a["tot"] += dt
        if w > 20:
            a["on"] += dt
            a["wh"] += w * dt
            if a["prev"] is not None and a["prev"] <= 20:
                a["n"] += 1
        a["prev"] = w
    days = data.setdefault("days", {})
    for k, a in agg.items():
        h = a["tot"] / 3600
        if h < 1 or k not in days and k != now.strftime("%Y-%m-%d"):
            continue
        d = days.setdefault(k, {})
        if h + 0.05 < (d.get("fh") or 0):
            continue
        d["fd"], d["fh"], d["fn"] = round(a["on"] / a["tot"] * 100, 1), round(h, 1), a["n"]
        d["fw"] = round(a["wh"] / a["on"]) if a["on"] else None


def fridge_check(data, st, now, topic, cfg):
    """4.48: hlídání lednice (zásuvka zasuvka_lednice, Flip po ~10 min). Kompresor normálně cykluje běží / stojí.
    • stojí déle než max(lednice_ticho_h, 1,5× nejdelší stání za 7 dní) → porucha / bez proudu → jídlo se kazí
      (přizpůsobí se zimě: ve studené chatě stojí kompresor déle)
    • běží déle než max(lednice_bezi_h, 1,5× nejdelší běh za 7 dní) → otevřené dveře / námraza / porucha
    • 7.13: zásuvka vypnutá ve dvou měřeních po sobě → naléhavé, opakuje se, dokud ji nezapne (Petr 30. 12. ji vypnul omylem, hlídač mlčel)
    • zásuvku, která nejde přečíst, hlásí jen plug_watch (7.02; dřív tu bylo druhé pravidlo „≥ 1 h“)
    Každý stav jednou, při návratu do normálu zpráva „zase v pořádku“."""
    if not cfg.get("lednice_hlidat", True):
        return
    # 6.65: teplo v chatě (náhrada za kuchyň: teplota v pokoji z chladnutí, jen čerstvá)
    room_ = (data.get("cool") or {}).get("T_now")
    warm_ = room_ is not None and room_ >= (cfg.get("lednice_teplo_C") or 25)
    # 1.5: teploměr v lednici – teplota nad lednice_max_C déle než 30 min
    nm = str(cfg.get("teplomer_lednice") or "").strip()
    if nm:
        fz = st.setdefault("fridge_t", {})
        # 5.106: nad lednice_max_C (8 °C) déle než 2 h a za poslední hodinu neklesá (po nákupu teplota klesá → nic)
        ts_ = now.timestamp()
        tp_ = [(p["t"], p["th"][nm]) for p in data.get("points", []) if p["t"] >= ts_ - 3 * 3600 and nm in (p.get("th") or {})]
        lim_c = cfg.get("lednice_max_C") or 8
        # 6.65 (Petr: „když je v chatě teplo, lednice to neutáhne – není to porucha, nic s tím neudělám“): v pokoji
        # ≥ lednice_teplo_C (25 °C) → teplá lednice se hlásí až nad lednice_kriticka_C (11 °C) déle než 1 h (jídlo)
        if warm_:
            w1 = [x for x in tp_ if x[0] >= ts_ - 3600]
            cov1 = len(w1) >= 3 and w1[0][0] <= ts_ - 3600 + 1200
            crit_c = cfg.get("lednice_kriticka_C") or 11
            if tp_ and ts_ - tp_[-1][0] < 1800 and cov1 and all(v > crit_c for _, v in w1):
                fz["hot"], fz["c"], fz["crit"] = True, tp_[-1][1], 1
            elif fz.get("hot") and tp_ and tp_[-1][1] <= crit_c - 1:
                fz["hot"] = False
            elif fz.get("hot") and not fz.get("crit"):
                fz["hot"] = False                                   # obyčejné „teplá“ v teple neplatí
        elif tp_ and ts_ - tp_[-1][0] < 1800:
            fz.pop("crit", None)
            w2 = [x for x in tp_ if x[0] >= ts_ - 2 * 3600]
            covered_2h = len(w2) >= 4 and w2[0][0] <= ts_ - 2 * 3600 + 1800
            last_h = [v for t, v in tp_ if t >= ts_ - 3600]
            falling = len(last_h) >= 2 and last_h[-1] <= max(last_h) - 0.5
            if covered_2h and all(v > lim_c for _, v in w2) and not falling:
                fz["hot"], fz["c"] = True, tp_[-1][1]
            elif fz.get("hot") and (tp_[-1][1] <= lim_c - 1 or falling):
                fz["hot"] = False
    t_hot = bool(nm and (st.get("fridge_t") or {}).get("hot"))
    t_msg = ((f"Teplota v lednici {fmt((st.get('fridge_t') or {}).get('c'), 1)} °C – přes {fmt(cfg.get('lednice_kriticka_C') or 11, 0)} °C už přes hodinu. "
              f"V pokoji je {fmt(room_, 1)} °C, ale tohle už je moc – jídlo se může kazit.") if (st.get("fridge_t") or {}).get("crit") else
             (f"Teplota v lednici {fmt((st.get('fridge_t') or {}).get('c'), 1)} °C – přes {fmt(cfg.get('lednice_max_C') or 8, 0)} °C už přes 2 h a neklesá. "
              "")) if t_hot else ""
    fid = str(cfg.get("zasuvka_lednice") or "").strip()
    LED_CO = "Podívej se, jestli jsou zavřené dveře, svítí zásuvka" + (f" {fid}" if fid else "") + " a není v ní námraza. Jinak se jídlo může zkazit."
    if not fid:
        alarm(st, topic, "fridge", t_hot, "🧊 Zkontroluj hned lednici – nechladí", LED_CO + "\n" + t_msg, 4, "warning", ok_title="✓ Lednice zase chladí")
        return
    ts = now.timestamp()
    on_w = 20                                                   # kompresor běží (~55–80 W), v klidu ~0–2 W
    pts = [p for p in data.get("points", []) if p["t"] >= ts - 7 * 86400 and p.get("tp")]
    smp = [(p["t"], p["tp"][fid]) for p in pts if p["tp"].get(fid) is not None]
    # epizody stání / běhu (mezera v datech > 40 min epizodu ukončí – nevíme, co se dělo)
    eps, cur = [], None
    for t, w in smp:
        on = w > on_w
        if cur and (on != cur[0] or t - cur[2] > 2400):
            eps.append(cur); cur = None
        cur = [on, cur[1], t] if cur else [on, t, t]
    if cur:
        eps.append(cur)
    hist = [e for e in eps[:-1]]                                # hotové epizody (bez právě probíhající)
    max_off = max((e[2] - e[1] for e in hist if not e[0]), default=0)
    max_on = max((e[2] - e[1] for e in hist if e[0]), default=0)
    lim_off = max((cfg.get("lednice_ticho_h") or 3) * 3600, 1.5 * max_off)
    lim_on = max((cfg.get("lednice_bezi_h") or 2) * 3600, 1.5 * max_on)
    fs = st.setdefault("fridge", {})
    inv_ = data.get("inverter") or {}
    p_ = next((p for p in inv_.get("tp") or [] if str(p.get("ip")) == fid and not p.get("off") and p.get("err") is None and p.get("on") is not None), None)
    if p_ and p_["on"]:
        fs.pop("vyp", None)
    elif p_:                                                    # nepřečtená zásuvka stav nemění – tu hlásí plug_watch
        v_ = fs.setdefault("vyp", {"n": 0, "od": inv_.get("t") or int(ts)})
        if v_.get("t") != inv_.get("t"):
            v_["n"], v_["t"] = v_["n"] + 1, inv_.get("t")
    vyp_ = (fs.get("vyp") or {}).get("n", 0) >= 2
    alarm(st, topic, "fridge_vyp", vyp_, f"🧊 Zapni zásuvku lednice ({fid})", "Je vypnutá, lednice nechladí a jídlo se může zkazit.", 5, "warning",
          ok_title="✓ Zásuvka lednice je zase zapnutá")
    state, info = "ok", {}
    if state == "ok" and cur and ts - cur[2] < 1800 and len(smp) >= 6:
        dur = cur[2] - cur[1]
        if not cur[0] and dur >= lim_off:
            state, info = "off", {"od": cur[1], "h": round(dur / 3600, 1), "lim": round(lim_off / 3600, 1)}
        elif cur[0] and dur >= lim_on:
            # 6.65: v teple (pokoj ≥ 25 °C) kompresor běží bez přestávky, protože nestíhá – není to porucha → bez upozornění
            state, info = ("warm" if warm_ else "on"), {"od": cur[1], "h": round(dur / 3600, 1), "lim": round(lim_on / 3600, 1)}
    # 5.95: jedno upozornění „Lednice nechladí“ – teplota nebo kompresor (bez proudu hlásí „(4) není vidět“)
    hm = lambda t: f"{rel_day(t, now)} {datetime.fromtimestamp(t, TZ).strftime('%H:%M')}"
    if state == "off":
        c_msg = (f"Kompresor neběžel od {hm(info['od'])} (už {fmt_h(info['h'])}, obvykle nejdéle ~{fmt_h(max_off / 3600)}). "
                 "Může to být i tím, že je v chatě hodně zima.")
    elif state == "on":
        c_msg = (f"Kompresor běží od {hm(info['od'])} (už {fmt_h(info['h'])}, obvykle nejdéle ~{fmt_h(max_on / 3600)}). "
                 "Takhle dlouho bez přestávky běžet nemá.")
    else:
        c_msg = ""
    alarm(st, topic, "fridge", t_hot or state in ("off", "on"),
          "🧊 Zkontroluj hned lednici – nechladí" if t_hot or state == "off" else "🧊 Zkontroluj lednici – běží bez přestávky",
          "\n".join(x for x in (LED_CO, t_msg, c_msg) if x), 4, "warning", ok_title="✓ Lednice zase normálně chladí")
    fs["state"] = state
    if vyp_:
        state, info = "vyp", {"od": fs["vyp"]["od"]}
    data["fridge"] = {"state": state, **info, "room": round(room_, 1) if room_ is not None else None, "warm": bool(warm_), "max_off_h": round(max_off / 3600, 1), "max_on_h": round(max_on / 3600, 1),
                      "now_on": bool(cur and cur[0]) if cur else None, "since": cur[1] if cur else None}


def relay_cfg(st):
    """6.156 (Petr: „obejít ntfy“): prostředník Flip ⇄ web na Cloudflare (Worker chata-relay, nasazuje ho relay.yml).
    Klíč = odvozený z DATA_KEY (stejně jako v relay.yml), adresa = podle subdomény workers.dev účtu (zjistí se jednou
    přes Cloudflare API a pamatuje se). Bez tajemství Cloudflare → None (vše jede dál přes ntfy)."""
    tok, acc = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip(), os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    if not tok or not acc:
        return None
    key = hmac.new(os.environ["DATA_KEY"].strip().encode(), b"chata-relay", hashlib.sha256).hexdigest()[:40]
    url = st.get("relay_url")
    if not url:
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(
                f"https://api.cloudflare.com/client/v4/accounts/{acc}/workers/subdomain",
                headers={"Authorization": f"Bearer {tok}"}), timeout=15).read())
            sub = (r.get("result") or {}).get("subdomain")
            if sub:
                url = st["relay_url"] = f"https://chata-relay.{sub}.workers.dev"
                print("Prostředník Flip ⇄ web:", url)
        except Exception as e:
            print("Prostředník (Cloudflare):", e)
    return {"u": url, "k": key} if url else None


def flip_charge_cmd(data, st, now, topic, cfg):
    """4.53: povolení nabíjení Flipu (zásuvka zasuvka_flip) – posílá se do ntfy <téma>-fc, Flip ho čte a zásuvku
    přepne sám (bezpečnost podle teploty a spodní hranici řeší Flip místně, i bez internetu).
    5.91: do 80 %, když svítí (panely pokryjí chatu i nabíječku; přestane, když nepokryjí ani chatu), jinak jen pod
    spodní hranicí (flip_min_pct) a jen do slunce.
    Posílá se při změně a nejméně jednou za hodinu. Taky upozornění, když je baterie Flipu horká."""
    ts = now.timestamp()
    pid = str(cfg.get("zasuvka_flip") or "").strip()
    if not cfg.get("flip_nabijeni_rizeni", True):
        pid = ""                                          # řízení vypnuté → Flip nic nepřepíná
    inv = data.get("inverter") or {}
    fresh = inv and ts - inv.get("t", 0) < 1800
    rids = ips(cfg.get("zasuvky_river"))
    cs_ = inv_src(inv, cfg) if fresh else None        # 5.113: jeden výpočet
    on_solar, on_river = cs_ == "s", cs_ == "r"
    last = next((p for p in reversed(data.get("points") or []) if p.get("bat_v") is not None), {})   # 5.114: poslední bod regulátoru
    pv = last.get("pv_w") or 0
    # 5.91: jedno pravidlo – nabíjet, když svítí. Energie z panelů jde rovnou do měniče; večer by se stejné Wh braly
    # ze solární baterie i se ztrátou nabití a vybití. Začít: panely pokryjí chatu i nabíječku. Přestat: 80 % (hlídá
    # Flip), nebo panely nepokryjí ani chatu (rozdíl začít / přestat = žádné cvakání při mracích). Jinak jen pod 30 %.
    load = inv.get("mw") or 0                          # odběr za měničem (když se Flip nabíjí, je v něm i nabíječka)
    net_w = pv * 0.95 - (load / 0.88 + (cfg.get("menic_vlastni_W") or 6))      # W do solární baterie (záporné = vybíjí)
    reg_fresh = ts - last.get("t", 0) < 1800
    fc_on = (inv.get("fc") or {}).get("on") == 1
    FLIP_W = 15                                        # odhad příkonu nabíječky i se ztrátou měniče
    fmin = int(cfg.get("flip_min_pct") or 30)
    sun_ok = bool(on_solar and reg_fresh and pv >= 20 and (net_w >= -FLIP_W if fc_on else net_w >= FLIP_W))
    # 5.92: solární baterie plná (Float) – regulátor škrtí panely, energie by se zahodila → Flip doplna (Brána ≥ 1.9.12)
    full = bool(on_solar and reg_fresh and last.get("status") == 1 and (last.get("bat_v") or 0) >= (cfg.get("float_V") or 13.7) - 0.3)
    if on_solar and full:
        allow, why = True, "solární baterie plná (Float) – slunce by se zahodilo → nabíjí doplna"
    elif on_solar:
        allow = sun_ok
        why = (f"svítí – panely {pv:.0f} W pokryjí chatu i nabíjení → nabíjí do 80 %" if allow and not fc_on
               else f"svítí – panely {pv:.0f} W pokryjí chatu ({load:.0f} W i s nabíječkou) → nabíjí do 80 %" if allow
               else f"panely {pv:.0f} W nepokryjí chatu {load:.0f} W i nabíječku → nabíjí jen pod {fmin} %")
    elif on_river:
        allow, why = False, f"chata jede z River → nabíjí jen pod {fmin} %"
    else:
        allow, why = False, f"není jasné, z čeho chata jede → nabíjí jen pod {fmin} %"
    # 5.34: zásuvka routeru M7000 – Flip 1.9 ji řídí sám podle baterie routeru (40 / 80 %), povolení „allow“ =
    # proud zadarmo (River / přebytek) → nabíjet. Prázdné = neřídit (zásuvka zůstane, jak je).
    rip = str(cfg.get("zasuvka_router") or "").strip() if cfg.get("router_nabijeni_rizeni", True) else ""
    fs = st.setdefault("flip_chg", {})
    # 5.41: noční dobití Flipu (na soláru bez přebytku): při poklesu pod 20 % dobít jen na „ftgt“ – tolik, aby
    # vydržel do doby, kdy panely obvykle začnou mít přebytek (východ + 3 h), s rezervou 5 %. Rychlost vybíjení
    # = typická z posledních 24 h (flip_check), jinak 2 %/h.
    ff = data.get("flip_fc") or {}
    if ff.get("rate"):
        st["flip_rate"] = ff["rate"]
    rate = st.get("flip_rate") or 2.0
    ftgt, f_until = None, None
    if not (on_solar and allow):
        r0, _ = sun_times(cfg["sirka"], cfg["delka"], now.date())
        light = r0 + timedelta(hours=3) if r0 else None
        if light and now >= light:
            r1, _ = sun_times(cfg["sirka"], cfg["delka"], now.date() + timedelta(days=1))
            light = r1 + timedelta(hours=3) if r1 else None
        if light:
            hrs = (light - now).total_seconds() / 3600
            fmin = int(cfg.get("flip_min_pct") or 30)
            ftgt = int(max(fmin + 5, min(80, round(fmin + rate * hrs + 5))))
            f_until = int(light.timestamp())
    # 5.40: router nabíjet „zadarmo“ jen z přebytku slunce – proud z River zadarmo není (River musí vydržet noc)
    # 5.58: router stejně jako Flip – když regulátor škrtí panely; 5.59: odpoledne z panelů, když stačí i na Flip
    rfree = allow                                      # 5.91: router stejně (jeho řízení je teď vypnuté)
    # 5.97: zásuvky, které mají být vidět (Brána 1.9.14 při jejich výpadku prohledá síť znovu); měnič jen když dodává
    mip_ = str(cfg.get("zasuvka_menic") or "1")
    stl = [i for i in ips(cfg.get("zasuvky_stale")) if i != mip_ or (str(inv.get("st") or "").upper() == "INVERTING" and not on_river)]
    ack = st.get("flip_ack") or []
    rvs = [str(x) for x in ips(cfg.get("zasuvky_river"))]          # 6.127: River → chata (Brána hlídá 230 V v chatě)
    rl = (data.get("rl") or {})
    rls = f'{rl.get("u")}|{rl.get("k")}' if rl.get("u") else ""          # 6.156: prostředník pro Bránu
    if fs.get("rl", "") != rls or fs.get("rv") != rvs or fs.get("ack") != ack or fs.get("stale") != stl or fs.get("allow") != allow or fs.get("full") != full or fs.get("ip") != pid or fs.get("rip") != rip or fs.get("rfree") != rfree \
            or fs.get("fmin") != int(cfg.get("flip_min_pct") or 30) or fs.get("rst") != str(cfg.get("brana_restart") or "") or abs((fs.get("ftgt") or 0) - (ftgt or 0)) >= 5 \
            or ts - fs.get("t", 0) >= 3600:
        body = json.dumps({"allow": allow, "full": full, "stale": stl, "ip": pid, "rip": rip, "rfree": rfree, "ftgt": ftgt or 0,
                           "fmin": int(cfg.get("flip_min_pct") or 30), "rst": str(cfg.get("brana_restart") or ""),
                           "why": why, "id": int(ts), "ack": ack, "rv": rvs, "gp": str(cfg.get("zasuvka_generator") or "7"), "rl": rls})
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://ntfy.sh/{topic}-fc", data=body.encode(),
                                                          headers={"Title": "fc", "Priority": "1"}, method="POST"), timeout=20).read()
            fs.update(rl=rls, rv=rvs, ack=ack, stale=stl, allow=allow, full=full, ip=pid, rip=rip, rfree=rfree, ftgt=ftgt, fmin=int(cfg.get("flip_min_pct") or 30), rst=str(cfg.get("brana_restart") or ""), t=int(ts), why=why)
        except Exception as e:
            print("Povolení nabíjení Flipu:", e)
    data["flip_chg"] = {"allow": allow, "why": why, "ip": pid, "fc": inv.get("fc"), "ftgt": fs.get("ftgt"), "f_until": f_until, "rate": rate}
    # 5.60: pro web – kdy Flip při téhle rychlosti klesne na spodní hranici a na kolik se pak dobije (ftgt se počítá
    # „kdyby klesl teď“; Flipu se posílá průběžně, takže v okamžiku poklesu platí ten správný)
    pb = (inv.get("ph") or {}).get("b")
    fmin_ = int(cfg.get("flip_min_pct") or 30)
    if pb is not None and f_until and rate and not (inv.get("ph") or {}).get("c") and pb > fmin_:
        t_hit = ts + (pb - fmin_) / rate * 3600
        if t_hit < f_until:
            data["flip_chg"].update(t_hit=int(t_hit), tgt_hit=int(max(fmin_ + 5, min(80, round(fmin_ + rate * (f_until - t_hit) / 3600 + 5)))))
        else:
            data["flip_chg"].update(t_hit=None, ok_until=True)
    data["router_chg"] = {"ip": rip, "rc": inv.get("rc"), "rfree": rfree, "pv": round(pv), "load": round(inv.get("mw") or 0)}
    data.pop("sun_free", None)
    data["flip_sun"] = {"on": allow, "full": full, "solar": bool(on_solar), "river": bool(on_river), "pv": round(pv), "load": round(load),
                        "net_w": round(net_w), "need": FLIP_W, "chg": fc_on, "fmin": fmin}
    # 5.34: baterie routeru pod 25 % – vybitý router = chata bez Wi‑Fi a Flip už nic nezapne
    rb = (inv.get("rt") or {}).get("b")
    if fresh and rb is not None:
        fs["rlow"] = rb < 25 or (bool(fs.get("rlow")) and rb < 35)
        alarm(st, topic, "router", fs["rlow"], f"📶 Router na chatě má jen {rb:.0f} %",
              f"Baterie routeru M7000 {rb:.0f} % ({'nabíjí se' if (inv.get('rt') or {}).get('c') else 'nenabíjí se'}). "
              f"Až se vybije, chata je bez Wi‑Fi a bez dat. Zkontroluj zásuvku (5) v aplikaci Tapo.", 4, "warning",
              ok_title=f"✓ Router zase nabitý ({rb:.0f} %)")
    # horká baterie Flipu
    ph = inv.get("ph") or {}
    lim = cfg.get("flip_teplota_max_C") or 40
    if fresh and ph.get("t") is not None:
        fs["hot"] = ph["t"] >= lim or (bool(fs.get("hot")) and ph["t"] > lim - 4)
        alarm(st, topic, "flip_hot", fs["hot"], f"🔥 Flip je horký – {fmt(ph['t'], 1)} °C",
              f"Baterie Flipu má {fmt(ph['t'], 1)} °C ({'nabíjí se' if ph.get('c') else 'nenabíjí se'}). Nad 42 °C Flip nabíjení sám vypne. "
              "Nemá na slunci / u topení?", 4, "fire,warning", ok_title="✓ Flip už není horký")


def flip_check(data, st, now, topic, cfg):
    """4.51: jak rychle se Flip (brána na chatě) vybíjí a kdy dojde – s předstihem, ne až při 20 %.
    Historie baterie Flipu ve state.ph_hist (24 h). Z posledního úseku bez nabíjení (≥ 45 min, pokles ≥ 2 %) rychlost %/h.
    • nenabíjí se a pod 15 % klesne do 12 h → jednou za vybíjení „Flip vydrží jen do ~HH:MM“ (Vysoká)
    • při odjezdu podle plánu a dojde do 48 h → „Než odjedeš: Flip se nenabíjí…“ (Vysoká)"""
    inv = data.get("inverter") or {}
    ph = inv.get("ph") or {}
    ts = now.timestamp()
    h = st.setdefault("ph_hist", [])
    if ph.get("b") is not None and inv.get("t") and (not h or inv["t"] > h[-1][0]):
        h.append([int(inv["t"]), float(ph["b"]), 1 if ph.get("c") else 0])
    h[:] = [x for x in h if x[0] >= ts - 86400]
    data.pop("flip_fc", None)
    if not h or ts - h[-1][0] > 3600:
        return
    seg = []
    for x in reversed(h):                                  # poslední úsek bez nabíjení
        if x[2]:
            break
        seg.append(x)
    seg.reverse()
    fp = st.setdefault("flip_fc", {})
    if h[-1][2]:                                           # nabíjí se → vše znovu
        fp.clear()
        return
    if len(seg) < 3 or seg[-1][0] - seg[0][0] < 2700 or seg[0][1] - seg[-1][1] < 2:
        return
    rate_now = (seg[0][1] - seg[-1][1]) / ((seg[-1][0] - seg[0][0]) / 3600)      # %/h teď (poslední úsek)
    # 5.16: odhad podle typického vybíjení za 24 h (všechny úseky bez nabíjení), ne jen podle posledního úseku –
    # krátké intenzivní používání (např. vzdálená plocha) jinak dalo „vydrží jen do 21:40“ při 48 %
    drop = dur = 0.0
    for a, b_ in zip(h, h[1:]):
        if not a[2] and not b_[2] and 0 < b_[0] - a[0] <= 3600 and b_[1] <= a[1]:
            drop += a[1] - b_[1]
            dur += b_[0] - a[0]
    rate = drop / (dur / 3600) if dur >= 3 * 3600 and drop > 0 else rate_now
    b = seg[-1][1]
    t_empty = seg[-1][0] + b / rate * 3600
    t15 = seg[-1][0] + max(0.0, b - 15) / rate * 3600
    data["flip_fc"] = {"b": b, "rate": round(rate, 1), "rate_now": round(rate_now, 1), "t_empty": int(t_empty), "t15": int(t15)}
    hm = lambda t: f"{rel_day(t, now)} ~{datetime.fromtimestamp(t, TZ).strftime('%H:%M')}"
    # 5.02: když nabíjení Flipu řídí hlídač zásuvkou (9) a zásuvka je vidět, Flip se nenabíjí schválně (drží 40–80 %)
    # a dobije se sám → neupozorňovat. Jen když řízení nejde (zásuvka nevidět / vypnuté), nebo Flip i tak klesl pod 18 %.
    fid = str(cfg.get("zasuvka_flip") or "9")
    pp = next((p for p in inv.get("tp") or [] if str(p.get("ip")) == fid), None)
    ctl_ok = bool(cfg.get("flip_nabijeni_rizeni")) and pp is not None and not pp.get("off") and pp.get("err") is None
    data["flip_fc"]["ctl"] = ctl_ok
    if ctl_ok and b >= int(cfg.get("flip_min_pct") or 30) - 5:   # 5.78: řízení dobije pod spodní hranicí (30 %)
        return
    # 5.95: upozornění „Flip se nenabíjí“ sloučená do check_gateway (Flip pod 20 % a nenabíjí se)



def full_charge_check(data, st, now, topic, cfg):
    """4.49: AGM nemá dlouho stát nedobitá (sulfatace). Když regulátor plne_nabiti_dni dní nepřešel do Float
    (= plně nabito), jedna klidná zpráva (Výchozí), pak nejvýš jednou za týden. Jen pro jistotu – v zimě normální."""
    lim = cfg.get("plne_nabiti_dni") or 14
    fl = [d_.get("fl") for d_ in data.get("days", {}).values() if d_.get("fl")]
    last = max(fl) if fl else None
    data["last_full"] = last
    if not last or not lim:
        return
    days_ = (now.timestamp() - last) / 86400
    fc = st.setdefault("fullchg", {})
    if days_ < lim:
        fc.clear()
        return
    if now.timestamp() - fc.get("t", 0) >= 7 * 86400 and 9 <= now.hour < 20:
        digest(st, f"🔋 Solární baterie {int(days_)} dní bez plného nabití",
             f"Naposledy plně nabitá (Float) {rel_day(last, now)} {datetime.fromtimestamp(last, TZ).strftime('%-d. %-m.')}. "
             "AGM baterii dlouhé stání nedobité škodí (sulfatace). Až bude slunečno, nech ji nabít – chata klidně na River. "
             "Jen připomínka, další nejdřív za týden.")
        fc["t"] = now.timestamp()


def full_charge_plan(data, st, now, topic, cfg):
    """5.149 (Petr): od plne_nabiti_od_dni (7) dní bez plného nabití (Float) vybrat v předpovědi na týden, kdy začít
    dobíjet solární baterii do plna a kolik dní za sebou to potrvá (chata ty dny na River, solár jen nabíjí).
    Dní = dokud součet výroby nepokryje, co chybí do plna (+20 % na dobíjení u plné). Vybere se začátek s nejmenším
    počtem dní, který ZAČNE nejpozději plne_nabiti_dni (14). den od posledního plného nabití (Petr: konec v 14 dnech
    zaručit nejde – počasí se změní); když se v předpovědi nedobije nikdy, začne se nejpozději 14. den a délka je
    „víc než předpověď“. Přepočítá se každý běh podle aktuální předpovědi. Zpráva do souhrnu, když plán vznikne nebo se
    změní začátek; večer před začátkem upozornění. Konec = regulátor přejde do Float.
    data["fullplan"] = {start, n, end, days_since, lim, deadline, need, cur (den dobíjení), t}"""
    last = data.get("last_full")
    od, lim = cfg.get("plne_nabiti_od_dni") or 7, cfg.get("plne_nabiti_dni") or 14
    fp = st.setdefault("fullplan", {})
    if fp.get("v") != 2:                                # 6.437: nové pravidlo (nejpozdější začátek) – starý vybraný den neplatí
        fp.clear()
        fp["v"] = 2
    if not last or (now.timestamp() - last) / 86400 < od:
        if fp.get("start"):
            log("ev", "Solární baterie plně nabitá – plán dobití skončil")
        st["fullplan"] = {"v": 2}
        data["fullplan"] = None
        return
    ds = (now.timestamp() - last) / 86400
    deadline = (datetime.fromtimestamp(last, TZ) + timedelta(days=lim)).date()
    ol = ((data.get("wxo") or {}).get("ol") or {})
    rows = ol.get("days") or []
    if not rows:
        return
    cap = eff_cap(data, cfg)
    today = now.date()
    done_today = ((data.get("days") or {}).get(today.isoformat()) or {}).get("solar_kwh") or 0

    def gain(r):                                        # % do baterie z výroby dne (dnes jen zbytek)
        k = r["kwh"] if Date_from(r["d"]) != today else max(0.0, r["kwh"] - done_today)
        return k * 1000 * 0.9 / 12.8 / cap * 100

    def days_needed(i, soc0):                           # kolik dní od řádku i, než výroba pokryje, co chybí
        need, acc = (100 - soc0) * 1.2, 0.0
        for n, r2 in enumerate(rows[i:], 1):
            acc += gain(r2)
            if acc >= need:
                return n, round(need)
        return None, round(need)

    run_ = fp.get("start") and fp["start"] <= today.isoformat()
    if run_:                                            # dobíjení už běží – trvá do Float (6.437: i bez odhadu stavu, v 9:00 nezmizí)
        soc_r = data.get("soc_est") if data.get("soc_est") is not None else (data.get("hq") or {}).get("pct")
        i0 = next((i for i, r in enumerate(rows) if r["d"] == today.isoformat()), None)
        n_left, need = days_needed(i0, soc_r if soc_r is not None else 50) if i0 is not None else (None, None)
        d = Date_from(fp["start"])
        end = today + timedelta(days=(n_left or 1) - 1)
        best = (False, (end - d).days + 1 if n_left else None, d, end, need)
    else:
        best = None
        for i, r in enumerate(rows):
            d = Date_from(r["d"])
            if d == today and now.hour >= 9:
                continue                                # dnes začít jde jen ráno
            if d > deadline:
                break
            n, need = days_needed(i, r.get("m") if r.get("m") is not None else 50)
            end = d + timedelta(days=(n or len(rows) - i) - 1)
            # 6.437 (Petr 19. 12.: „má se to jen týden dopředu hlídat, aby se to stihlo dobít – jinak baterii prakticky nebudeme
            # používat“): NEJPOZDĚJŠÍ začátek, při kterém se podle předpovědi dobije do termínu (14. den); do té doby solár normálně
            cand = (n is None or end > deadline, d, n or 99, end, need)
            if best is None or (not cand[0] and (best[0] or d > best[1])):
                best = cand
        if best:
            best = (best[0], best[2], best[1], best[3], best[4])
        if best and best[0]:                            # v předpovědi se nedobije – začít co nejpozději, ale do 14. dne
            d_ = min(deadline, Date_from(rows[-1]["d"]))
            best = (True, None, d_, d_ + timedelta(days=6), best[4])
    if best is None:
        data["fullplan"] = {"start": None, "days_since": int(ds), "lim": lim, "deadline": deadline.isoformat(), "t": int(now.timestamp())}
        return
    late, n, d, end, need = best
    n = None if n == 99 else n
    cur = (today - d).days + 1 if d <= today else None
    print(f"Dobití do plna: {int(ds)} dní bez Float, dobít do {deadline:%d.%m.}, začátek {d:%d.%m.}" + (f", ~{n} d" if n else ", předpověď nestačí")
          + (f" – běží, den {cur}" if cur else "") + (" (nejpozději)" if late else ""))
    data["fullplan"] = {"start": d.isoformat(), "n": n, "end": end.isoformat(), "days_since": int(ds), "lim": lim,
                        "deadline": deadline.isoformat(), "late": late, "need": need, "cur": cur, "t": int(now.timestamp())}
    dm = lambda x: f"{WD[x.weekday()]} {x.day}. {x.month}."
    if fp.get("start") != d.isoformat() and not run_:
        digest(st, ("🔋 Dobití solární baterie do plna: " if not fp.get("start") else "🔋 Dobití do plna – nový termín: ")
               + f"od {dm(d)}, " + (f"asi {n} {'den' if n == 1 else 'dny' if n < 5 else 'dní'}" if n else "víc dní (předpověď na to nestačí)"),
               f"{int(ds)} dní bez plného nabití. Ty dny chata na River, solár jen nabíjí.")
        fp["start"] = d.isoformat()
    if d == today + timedelta(days=1) and 19 <= now.hour < 22 and fp.get("eve") != d.isoformat():
        rise_f_ = sun_times(cfg["sirka"], cfg["delka"], d)[0]
        fakt(data, "plna_zitra", at=int(rise_f_.timestamp()) if rise_f_ else None, done=lambda: fp.__setitem__("eve", d.isoformat()))


def topi_se(c):
    """6.465 (Petr 20. 12. „1b“ – rada „zatop“ a zároveň kouř z komína): jediné pravidlo „topí se“ pro hlídač i aplikaci
    (kouř v animaci, rada „zatop“, hrnec). Pravidlo z 6.190 (Petr: „kouř nesignalizuje oheň v kamnech, ale že se teplota
    drží nebo stoupá – nebo klesá výrazně pomaleji, než by měla“): pokoj aspoň o 4 °C tepleji než venku, venku pod 15 °C
    a teplota za hodinu neklesla, nebo klesla méně než o čtvrtinu toho, co by bez topení podle modelu chladnutí (k × rozdíl)."""
    T, To, tr, k = c.get("T_now"), c.get("out_now"), c.get("trend"), c.get("k")
    if T is None or To is None or tr is None or T - To < 4 or To >= 15:
        return False
    return bool(tr >= 0 or (k and tr > -0.25 * k * (T - To)))


def heat_plan(data, st, now, topic, cfg):
    """5.153 / 5.154 (Petr): kdy zatopit přes den.
    Křivka (graf) vždy, když je naučené chladnutí: od teď 10 h dopředu, „kdyby se od teď netopilo“, podle předpovědi
    venkovní teploty (ochlazení / oteplení se v ní projeví). Venkovní předpověď po hodinách do data["heat"]["out"].
    Upozornění jen podle pravidel: jsem na chatě (ne pryč), 6:00–22:00, teplota za hodinu klesá (jinak se topí),
    nad hranicí chladnuti_min_C a hranice padne do 22:00; chladnuti_predstih_min předem, jednou za chladnutí.
    data["heat"] = {state: away / night / nomodel / heat / lit / below / ok / cool, lim, lead, T, hit, warn, curve, out}"""
    c = data.get("cool") or {}
    lim, lead = float(cfg.get("chladnuti_min_C") or 19), int(cfg.get("chladnuti_predstih_min") or 60)
    ts = now.timestamp()
    h = {"lim": lim, "lead": lead, "t": int(ts), "T": c.get("T_now"), "trend": c.get("trend"), "topi": topi_se(c)}   # 6.465: aplikace jen převezme
    data["heat"] = h
    hs = st.setdefault("heat", {})
    O = sorted((int(t), v) for t, v in ((st.get("wo") or {}).get("h") or {}).items())
    import chladnuti
    to_ = chladnuti._tout_fn(O, chladnuti._meas(data, cfg.get("chladnuti_venku_teplomer", "OUTDOOR")), float(st.get("wo_bias") or 0.0))   # 5.242
    h["out"] = [[t, round(to_(t), 1)] for t, v in O if ts - 7 * 3600 <= t <= ts + 11 * 3600 and to_(t) is not None]
    if c.get("T_now") is not None and c.get("k"):
        import chladnuti
        t_end = max(ts + 10 * 3600, (c.get("bed_mor") or 0) + 1800, (h.get("wake") or 0) + 1800 if (h.get("wake") or 0) > ts else 0)   # 6.4: až do vstávání
        cv = chladnuti.curve(st, c["k"], c["T_now"], ts, min(t_end, ts + 16 * 3600))
        # 6.4 (Petr: graficky „na kolik vytopit“): křivka od spaní (při spaní mít aspoň) do rána – stejný model, posunutá
        # o korekci tak, aby začínala na need_bed a končila na cíli
        if c.get("bed") and c.get("bed_mor") and c.get("need_bed_raw") is not None and c["bed"] > ts - 3600:
            bc = chladnuti.curve(st, c["k"], c["need_bed_raw"], c["bed"], c["bed_mor"])
            if bc:
                corr, span = (c.get("need_bed") or c["need_bed_raw"]) - c["need_bed_raw"], max(1, c["bed_mor"] - c["bed"])
                h["bed_curve"] = [[t, round(T + corr * (1 - (t - c["bed"]) / span), 2)] for t, T in bc]
        if cv:
            h["curve"] = cv
            hit = next((t for t, T in cv if T <= lim), None)
            if hit:
                h["hit"], h["warn"] = int(hit), int(hit - lead * 60)
    if h["topi"]:
        hs.pop("sent", None)                                 # topí se → další chladnutí smí upozornit znovu
    # 5.289 (Petr: „Noc – upozornění se teď neposílá. Proč ne?“): noc = když spíš (spaní → vstávání podle dne), ne pevně
    # 22:00–6:00 – večer před spaním upozornění chodí. Hranice „do kdy“ = spaní.
    ev_d = (now if now.hour >= 12 else now - timedelta(days=1)).date()
    bh_, bm_ = bed_time(cfg, ev_d)
    bed_dt = datetime(ev_d.year, ev_d.month, ev_d.day, bh_, bm_, tzinfo=TZ) + (timedelta(days=1) if bh_ < 12 else timedelta(0))
    wd_ = bed_dt.date() if bh_ < 12 else bed_dt.date() + timedelta(days=1)
    wh_, wm_ = wake_time(cfg, wd_)
    wake_dt = datetime(wd_.year, wd_.month, wd_.day, wh_, wm_, tzinfo=TZ)
    # 6.197: dopoledne (po vstávání) je „spaní“ to dnešní večerní – dřív zůstalo včerejší (už minulé) a stav vyšel „ok“
    # (rada zatopit dopoledne nepřišla)
    nbed = bed_dt
    if now >= wake_dt:
        e2_ = ev_d + timedelta(days=1)
        b2h_, b2m_ = bed_time(cfg, e2_)
        nbed = datetime(e2_.year, e2_.month, e2_.day, b2h_, b2m_, tzinfo=TZ) + (timedelta(days=1) if b2h_ < 12 else timedelta(0))
    # 6.513 (Petr 25. 12.: „ano“ – spaní z jednoho místa): spaní a vstávání ze sleep_ivs (jako plán, kamery, asleep) – odjezd
    # během spaní spaní ukončí 30 min předem (6.340); dřív tady vlastní výpočet jen z nastavení
    try:
        S_ = sorted(sleep_ivs(cfg, now - timedelta(days=1)))
        cur_ = next(((a2, b2) for a2, b2 in S_ if b2 > ts), None)
        prv_ = max(((a2, b2) for a2, b2 in S_ if b2 <= ts), default=None)
        if cur_:
            nbed = datetime.fromtimestamp(cur_[0], TZ)
            wake_dt = datetime.fromtimestamp(cur_[1] if cur_[0] <= ts or not prv_ else prv_[1], TZ)
    except Exception as e_:
        print("Topení – spaní ze sleep_ivs:", e_)
    h["bed"], h["wake"] = int(nbed.timestamp()), int(wake_dt.timestamp())
    # 6.219 (Petr: tlačítko „Zatopeno“): po zmáčknutí 2 h žádné „zatop“ (kamna se rozjíždějí, teplota ještě klesá);
    # jakmile teplota začne stoupat, platí běžný stav „topí se“
    zt_ = int(float(str(cfg.get("zatopeno") or "0").strip() or 0))
    lit_ = 0 <= ts - zt_ < 7200
    if lit_:
        h["lit"] = zt_
    # 6.304 (Petr: „radí mi zatop do 16:16, ale už jsem zadal, že odjíždím“): když odjíždím dřív, než by v pokoji bylo pod
    # hranicí, a vrátím se až potom – zatápět teď nemá smysl; po příjezdu platí „po příjezdu zatop“ (web)
    if h.get("hit") and not is_away(cfg, PLAN, now):
        for i_ in (0, 1):
            dd_ = (now + timedelta(days=i_)).date()
            iv_ = next(((a, b) for a, b, f in plan_day(PLAN, dd_)[0] if now < a <= datetime.fromtimestamp(h["hit"], TZ) < b), None)
            if iv_:
                h["leave"], h["back"] = int(iv_[0].timestamp()), int(iv_[1].timestamp())
                break
    if is_away(cfg, PLAN, now):
        h["state"] = "away"
    elif asleep(cfg, now):                                # 6.513: noc ze sleep_ivs (jako plán), ne vlastní výpočet
        h["state"] = "night"
    elif c.get("T_now") is None or not c.get("k") or not h.get("curve"):
        h["state"] = "nomodel"
    elif c.get("trend") is None or h["topi"]:              # 6.465: „topí se“ jen z topi_se (dřív trend ≥ 0)
        h["state"] = "heat"
    elif lit_:
        h["state"] = "lit"                                   # 6.219: Petr zmáčkl „Zatopeno“ – teplota ještě nestoupá
    elif h.get("leave"):
        h["state"] = "leave"                                 # 6.304: odjíždím dřív, než bude pod hranicí
    elif c["T_now"] <= lim:
        h["state"] = "below"
    elif not h.get("hit") or h["hit"] > h["bed"]:
        h["state"] = "ok"
    else:
        h["state"] = "cool"
    hm_ = lambda x: datetime.fromtimestamp(x, TZ).strftime("%H:%M") if x else "–"
    print(f"Topení: stav {h['state']}, topí se {'ano' if h['topi'] else 'ne'}, pokoj {c.get('T_now')} °C, trend {c.get('trend')} °C/h, {fmt(lim, 0)} °C by bylo v {hm_(h.get('hit'))} "
          f"(kdyby se od teď netopilo), zatopit do {hm_(h.get('warn'))}, spaní {hm_(h['bed'])}"
          + (f", odjezd {hm_(h['leave'])}–{hm_(h['back'])} → nezatápět" if h.get("leave") else ""))
    # 6.390 (Petr 16. 12., sjednocení rad): rady o topení a teplotě na noc dává jen hlídač (aplikace je jen ukáže); „sh“ = od kdy
    # ji ukázat v obrázku (hodinu před „zatop do“, 4 h před spaním)
    if h["state"] == "below":
        todo_add(data, 7, f"zatop teď – v pokoji {fmt(c['T_now'], 1)} °C (hranice {fmt(lim, 0)} °C)", "crit", "heat", act="heat", cat=4)
    elif h["state"] == "cool" and h.get("warn"):
        nt_h = None
        if not hs.get("sent"):                              # 6.392: upozornění pošle build_todo (30 min před termínem)
            nt_h = {"ico": "🔥", "prio": 2, "tags": "fire",
                    "kw": {"actions": [{"action": "view", "label": "🔥 Zatopeno", "url": DASHBOARD + "#zatopeno", "clear": True}]},
                    "done": lambda: hs.__setitem__("sent", int(ts))}
        todo_add(data, 5, f"zatop do {hm_(h['warn'])} – podle křivky chladnutí bude v {hm_(h.get('hit'))} v pokoji jen {fmt(lim, 0)} °C", "warn", "heat", at=h["warn"], act="heat", cat=4, sh=h["warn"] - 3600, nt=nt_h)
    # 6.393: rady pro 24h plán v obrázku (kdy ukázat) – počítá hlídač, aplikace jen ukáže
    h["adv"] = ({"sh": int(h["warn"] - 3600), "txt": f"zatop do {hm_(h['warn'])}"}
                if h["state"] in ("cool", "heat") and not h.get("leave") and not lit_ and h.get("warn") and h.get("hit") and (not h.get("bed") or h["hit"] <= h["bed"]) else None)
    h["bed_adv"] = ({"sh": int(c["bed"] - 5400), "txt": f"ve {hm_(c['bed'])} mít {fmt(c['need_bed'], 0)} °C"} if c.get("need_bed") is not None and c.get("bed") else None)
    # 6.493 (Petr 23. 12.: „v plánu není, kdy je předpoklad zatopení“; „ano – a do plánu dej předpoklad, kdy se bude muset zatopit,
    # podle křivky chladnutí“): kroky zatopení pro plán (karta Plán, animace, hodinky) počítá jen hlídač – aplikace už nic
    # nedopočítává z křivky (dřív 6.197 / 6.209 ve webu). t = kdy krok platí, sh = od kdy ho ukázat v obrázku.
    steps_ = []
    try:
        if h["state"] == "below" and not lit_:
            steps_.append({"t": int(ts), "sh": int(ts), "txt": f"zatop teď – v pokoji {fmt(c['T_now'], 1)} °C (hranice {fmt(lim, 0)} °C)"})
        elif h.get("adv"):
            steps_.append({"t": int(h["warn"]), "sh": int(h["adv"]["sh"]),
                           "txt": f"zatop do {hm_(h['warn'])} – podle křivky chladnutí bude v {hm_(h['hit'])} v pokoji {fmt(lim, 0)} °C"})
        cv_ = h.get("curve") or []

        def at_(t):
            if not cv_ or t < cv_[0][0] or t > cv_[-1][0]:
                return None
            for (a_, va_), (b_, vb_) in zip(cv_, cv_[1:]):
                if a_ <= t <= b_:
                    return va_ + (vb_ - va_) * (t - a_) / max(1, b_ - a_)
            return None
        for a_, b_, f_ in away_list(cfg, PLAN, now - timedelta(hours=1), days=2):
            tb_ = b_.timestamp()
            if tb_ <= ts or not (b_.hour >= 12 or b_.hour < 4):   # ráno se netopí (6.209)
                continue
            T_b = at_(tb_)
            if T_b is not None and T_b < lim:
                steps_.append({"t": int(tb_), "sh": int(tb_),
                               "txt": f"po příjezdu zatop – podle křivky chladnutí bude v pokoji ~{fmt(T_b, 0)} °C (hranice {fmt(lim, 0)} °C)"})
    except Exception as e_:
        print("Topení – kroky do plánu:", type(e_).__name__, e_)
    h["steps"] = steps_
    if steps_:
        print("Topení – do plánu: " + "; ".join(f"{hm_(x['t'])} {x['txt']}" for x in steps_))
    if c.get("need_bed") is not None and c.get("bed") and ts < c["bed"] and c["bed"] - ts < 4 * 3600 and h["state"] not in ("away",):
        todo_add(data, 4, f"do {hm_(c['bed'])} vytop pokoj na {fmt(c['need_bed'], 0)} °C – podle křivky chladnutí pak bude ráno v pokoji teplo",
                 "warn", "heat", at=c["bed"], act="temp", cat=4)



def cold_factor(data, cfg):
    """4.48: AGM má v chladu menší kapacitu – zhruba −0,6 % na °C pod 15 °C (při ~15 °C se kapacita měřila, v říjnu).
    Teplota z regulátoru (bat_t), medián poslední hodiny. 0 °C → ×0,91, −10 °C → ×0,85 (nejvýš ×0,6)."""
    pts = data.get("points", [])
    if not pts:
        return 1.0, None
    t1 = pts[-1]["t"]
    nm = str(cfg.get("teplomer_baterie") or "").strip()      # 1.5: teploměr u baterie (Xiaomi) má přednost před regulátorem
    T = sorted(p["th"][nm] for p in pts if nm and p["t"] >= t1 - 3600 and nm in (p.get("th") or {}))
    if not T:
        T = sorted(p["bat_t"] for p in pts if p["t"] >= t1 - 3600 and p.get("bat_t") is not None and -40 < p["bat_t"] < 80)
    if not T:
        return 1.0, None
    tm = T[len(T) // 2]
    return (max(0.6, 1 - 0.006 * (15 - tm)) if tm < 15 else 1.0), tm


def thermo_check(data, st, now, topic, cfg):
    """5.13: hlídání teploměrů Xiaomi. Seznam „teplomery“ (jména jako ve Flipu): když některý nepošle hodnotu
    teplomery_ticho_min minut (a Flip jinak posílá) → upozornění s důvodem (Flip ho neslyší / slyší, ale nejde
    přečíst); po návratu zpráva. Baterie teploměru: upozornění při teplomery_baterie (10 %, 5 %), znovu až po výměně.
    data["th_watch"] = [{n, last, why, b}]"""
    import re as _re, unicodedata as _ud
    key = lambda x: _ud.normalize("NFD", _re.sub(r"^[\s,;:.]+|[\s,;:.]+$", "", str(x or ""))).encode("ascii", "ignore").decode().lower()
    want = [w.strip() for w in str(cfg.get("teplomery") or "").split(",") if w.strip()]
    inv = data.get("inverter") or {}
    ts = int(now.timestamp())
    if not inv or ts - inv.get("t", 0) > 1800:
        return                                         # Flip mlčí – to hlídá jiná kontrola
    tw = st.setdefault("th_watch", {})
    # 5.38: baterie teploměru se mění pomalu a Xiaomi ji vysílá jen občas → pamatovat poslední známou (bt = kdy změřena)
    tb = st.setdefault("th_bat", {})
    for x in inv.get("th") or []:
        kb = key(x.get("n"))
        if x.get("b") is not None:
            tb[kb] = [x["b"], int(x.get("tm") or ts)]
            x["bt"] = tb[kb][1]
        elif kb in tb:
            x["b"], x["bt"] = tb[kb][0], tb[kb][1]
    th = {key(x.get("n")): x for x in inv.get("th") or []}
    lim_min = cfg.get("teplomery_ticho_min") or 60
    levels = sorted((int(float(x)) for x in str(cfg.get("teplomery_baterie") or "").replace(";", ",").split(",") if x.strip()), reverse=True)
    out = []
    names = want or [x.get("n") for x in inv.get("th") or []]
    for n in names:
        k = key(n)
        x = th.get(k) or {}
        e = tw.setdefault(k, {"first": ts})
        has = x.get("t") is not None or x.get("h") is not None
        if has:
            e["last"] = max(e.get("last") or 0, int(x.get("tm") or ts))
        last = e.get("last") or e["first"]
        why = None
        if not has:
            gw_ = gw_name(cfg)
            why = f"{gw_} ho neslyší – mimo dosah Bluetooth nebo vybitý" if x.get("sn") == 0 else \
                  f"{gw_} ho slyší, ale nejde přečíst – zkontroluj klíč a MAC" if x.get("sn") and not x.get("ok") else \
                  f"{gw_} ho nemá v nastavení" if want and not x else f"{gw_} od něj nemá hodnotu"
        quiet = ts - last >= lim_min * 60
        if quiet and not e.get("warned"):
            digest(st, f"🌡️ Teploměr {n} nehlásí", f"Poslední hodnota {rel_day(last, now)} {datetime.fromtimestamp(last, TZ).strftime('%H:%M')}. {why or ''}".strip())
            log("ev", f"Teploměr {n} nehlásí – {why}")
            e["warned"] = True
        if has and e.get("warned"):
            log("ev", f"Teploměr {n} zase hlásí")
            e["warned"] = False
        b = x.get("b")
        if b is not None:
            if b >= 30:
                e["bw"] = []                            # nová baterie → upozornit znovu
            for lv in levels:
                if b <= lv and lv not in (e.get("bw") or []):
                    digest(st, f"🪫 Teploměr {n}: baterie {b} %", "Vyměň baterii (CR2032)." if lv <= 5 else "Baterie teploměru dochází – připrav novou (CR2032).")
                    e.setdefault("bw", []).extend([l2 for l2 in levels if l2 >= lv])
                    break
            e["b"] = b
        out.append({"n": n, "last": last if e.get("last") else None, "why": why if quiet or not has else None, "b": e.get("b"), "quiet": quiet})
    data["th_watch"] = out
    # 5.54: teploměr, který Flip zrovna neslyší (časté), ukázat s poslední známou hodnotou (šedě, „old“) – ne prázdný.
    # Body grafů a hlídání (lednice, mráz) berou jen čerstvé hodnoty (tm), takže se tím nic nezkreslí.
    tl = st.setdefault("th_last", {})
    for x in inv.get("th") or []:
        kx = key(x.get("n"))
        if x.get("t") is not None or x.get("h") is not None:
            tl[kx] = {"t": x.get("t"), "h": x.get("h"), "tm": int(x.get("tm") or ts)}
        elif kx in tl and ts - tl[kx]["tm"] < 7 * 86400:
            x.update(t=tl[kx]["t"], h=tl[kx]["h"], tm=tl[kx]["tm"], old=1)
    # 5.20: suchý vzduch v obytných místnostech (topení v kamnech na dřevo) – pod vlhkost_min dvě měření po sobě
    rooms = {key(w) for w in str(cfg.get("vlhkost_hlidat") or "").split(",") if w.strip()}
    hmin = cfg.get("vlhkost_min") or 35
    hs = st.setdefault("dry", {})
    for k, x in th.items():
        if k not in rooms or x.get("h") is None or ts - int(x.get("tm") or 0) > 1800:
            continue
        e = hs.setdefault(k, {})
        if x["h"] < hmin:
            e["n"] = e.get("n", 0) + (1 if e.get("t") != x.get("tm") else 0)
            e["t"] = x.get("tm")
            # 6.230: upozornění a rada řeší dry_check (po heat_plan – jen když se topí)
        elif x["h"] >= hmin + 5:
            e.clear()


def dry_check(data, st, now, topic, cfg):
    """6.230 (Petr: „rada suchý vzduch – dej na kamna hrnec – není v upozorněních ani v animaci; podle vývoje vlhkosti se to
    dá předvídat“; „když se netopí, hrnec na kamnech nedává smysl“): jen když se topí (stav „topí se“ / „zatopeno“ – doma,
    vzhůru) v hlídaných místnostech:
      • suchý vzduch teď = pod vlhkost_min dvě měření po sobě;
      • předpověď = vlhkost poslední 2 h klesá (přímka přes body, aspoň 4 za ≥ 1 h) → kdy bude pod vlhkost_min (do 3 h);
      • upozornění (Výchozí) když je sucho teď nebo do 30 min, nejvýš 1× za 6 h; tlačítko „💧 Hrnec je na kamnech“ →
        6 h klid (nastavení „hrnec“ = čas). data["dry"] pro web: obrázek (postava nese hrnec do dveří) a plán."""
    key = lambda x: str(x or "").strip(" ,;:.").lower()
    rooms = {key(w) for w in str(cfg.get("vlhkost_hlidat") or "").split(",") if w.strip()}
    if not rooms:
        data.pop("dry", None)
        return
    hmin = float(cfg.get("vlhkost_min") or 35)
    ts = int(now.timestamp())
    H = data.get("heat") or {}
    heating = H.get("state") in ("heat", "lit")
    try:
        pot = int(float(str(cfg.get("hrnec") or "0").strip() or 0))
    except ValueError:
        pot = 0
    pot_ok = 0 <= ts - pot < 6 * 3600
    hs = st.get("dry") or {}
    th = {key(x.get("n")): x for x in (data.get("inverter") or {}).get("th") or []}
    dry_now = [x["n"] for k, x in th.items() if k in rooms and x.get("h") is not None and x["h"] < hmin
               and (hs.get(k) or {}).get("n", 0) >= 2 and ts - int(x.get("tm") or 0) <= 1800]
    hit, room, hcur = None, None, None
    for k in rooms:
        P = []
        for p in data.get("points", []):
            if p["t"] < ts - 7200:
                continue
            v = next((vv for nn, vv in (p.get("hh") or {}).items() if key(nn) == k), None)
            if v is not None:
                P.append((p["t"], float(v)))
        if len(P) < 4 or P[-1][0] - P[0][0] < 3600 or ts - P[-1][0] > 1800:
            continue
        mt = sum(t for t, _ in P) / len(P)
        mv = sum(v for _, v in P) / len(P)
        den = sum((t - mt) ** 2 for t, _ in P)
        slope = sum((t - mt) * (v - mv) for t, v in P) / den if den else 0.0
        cur = mv + slope * (P[-1][0] - mt)
        if slope >= -0.5 / 3600 or cur < hmin:               # neklesá (aspoň 0,5 %/h), nebo už je pod hranicí
            continue
        th_ = P[-1][0] + (cur - hmin) / -slope
        if th_ - ts <= 3 * 3600 and (hit is None or th_ < hit):
            hit, room, hcur = int(th_), next((x["n"] for kk, x in th.items() if kk == k), k), round(cur, 1)
    adv_d = None
    if heating and not pot_ok:
        adv_d = {"sh": int(ts)} if dry_now else {"sh": int(hit - 1800)} if hit else None
    data["dry"] = {"min": hmin, "now": dry_now, "hit": hit, "room": room, "h": hcur, "heat": 1 if heating else 0,
                   "pot": pot if pot_ok else 0, "adv": adv_d}
    print(f"Suchý vzduch: {'teď ' + ', '.join(dry_now) if dry_now else 'teď ne'}"
          + (f"; {room} {hcur} % → pod {hmin:.0f} % asi v {datetime.fromtimestamp(hit, TZ).strftime('%H:%M')}" if hit else "")
          + f"; topí se {'ano' if heating else 'ne'}" + ("; hrnec na kamnech" if pot_ok else ""))
    if not heating or pot_ok or not (dry_now or hit):
        return
    x = next((th[key(n)] for n in dry_now), None)
    nt_d = None
    due_d = bool(dry_now) or bool(hit and hit - ts <= 1800)
    if due_d and ts - int(st.get("dry_note") or 0) >= 6 * 3600:      # 6.393: upozornění pošle build_todo, až rada v seznamu zůstane
        nt_d = {"ico": "💧", "prio": 3, "tags": "droplet",
                "kw": {"actions": [{"action": "view", "label": "💧 Hrnec je na kamnech", "url": DASHBOARD + "#hrnec", "clear": True}]},
                "done": lambda: st.__setitem__("dry_note", ts)}
    todo_add(data, 4, "dej na kamna hrnec s vodou – vzduch v chatě je suchý", "warn", "heat", act="dry", cat=4, nt=nt_d,
             at=None if due_d else int(hit - 1800))     # 6.390 (6.393: i předpověď – „Později“, ukáže se půl hodiny předem)


def frost_check(data, st, now, topic, cfg):
    """4.48: mráz a solární baterie. Vybitá AGM v mrazu může zamrznout (elektrolyt) a prasknout, plná vydrží mnohem víc.
    • teplota ≤ mraz_C a nabití # < mraz_hash → upozornění (Vysoká), znovu až po oteplení / nabití
    • první mráz u baterie v sezóně → informace (Výchozí)"""
    if not cfg.get("mraz_hlidat", True):
        return
    f, T = cold_factor(data, cfg)
    data["cold"] = {"T": T, "f": round(f, 2)} if T is not None else None
    if T is None:
        return
    lim_t = cfg.get("mraz_C") if cfg.get("mraz_C") is not None else 0
    lim_h = cfg.get("mraz_hash") or 40
    pct = (data.get("hq") or {}).get("pct")
    fz = st.setdefault("frost", {})
    season = now.strftime("%Y") if now.month >= 7 else str(now.year - 1)
    if T <= lim_t and fz.get("first") != season:
        digest(st, "❄️ Mráz u solární baterie", f"Teplota u baterie {fmt(T, 1)} °C. Nabitá AGM mráz vydrží, vybitá může zamrznout.")
        fz["first"] = season
    risk = T <= lim_t and pct is not None and pct < lim_h
    if risk:
        fz["risk"] = True
    elif fz.get("risk") and (T > lim_t + 2 or (pct is not None and pct >= lim_h + 10)):
        fz["risk"] = False
    # 6.6 (Petr: „na kolik ji mám nabít?“): cíl = kdy upozornění končí (mraz_hash + 10 #); i do karty (data.frost)
    tgt = lim_h + 10
    data["frost"] = {"risk": bool(fz.get("risk")), "T": T, "pct": pct, "min": lim_h, "tgt": tgt}
    alarm(st, topic, "frost", bool(fz.get("risk")), f"❄️ Dobij solární baterii aspoň na {tgt} # – mrzne", f"Nech chatu na River a panely ať baterii dobijí. Má {pct} # při {fmt(T, 1)} °C a vybitá může "
          f"v mrazu zamrznout a prasknout (riziko je pod {lim_h} #).", 4, "snowflake,warning", ok_title="✓ Baterie v mrazu už není vybitá",
          cat=2, opak=True)                                  # 7.34: ve spánku ne (v noci se stejně nedobije)


def night_learn(data, st, now, cfg):
    """4.42: učení výhledu do rána. Při západu slunce si zapíše, kolik Ah chata do rána spotřebuje (noční odběr ×
    dosavadní oprava), ráno při východu porovná se skutečností z # (body „hq“ = Ah od plné). Oprava = medián poměru
    skutečnost / předpověď z posledních až 7 nocí (0,6–1,6). Poměr, ne rozdíl – sedí i při delší noci (podzim)."""
    ts = now.timestamp()
    pend = st.get("dfl_pend")
    if pend and ts >= pend["t1"]:
        st["dfl_pend"] = None
        pts = [p for p in data.get("points", []) if pend["t0"] - 900 <= p["t"] <= pend["t1"] + 900]
        a_ = min((p for p in pts if p.get("hq") is not None), key=lambda p: abs(p["t"] - pend["t0"]), default=None)
        b_ = min((p for p in pts if p.get("hq") is not None), key=lambda p: abs(p["t"] - pend["t1"]), default=None)
        night = [p for p in pts if pend["t0"] <= p["t"] <= pend["t1"]]
        kn = [c for c in (pt_src(p, cfg) for p in night) if c in ("s", "r", "0")]     # 5.113: body „nevíme“ / bez Flipu se nepočítají
        solar = len(kn) >= 6 and sum(1 for c in kn if c == "s") >= 0.8 * len(kn)   # celou noc na soláru
        if a_ and b_ and solar and abs(a_["t"] - pend["t0"]) < 1200 and abs(b_["t"] - pend["t1"]) < 1200 and pend["pred"] > 3:
            act = round(a_["hq"] - b_["hq"], 1)
            if act > 1:
                lg = st.setdefault("dfl_log", [])
                lg.append({"d": datetime.fromtimestamp(pend["t0"], TZ).strftime("%Y-%m-%d"), "pred": pend["pred"], "predc": pend.get("predc"),
                           "act": act, "r": round(act / pend["pred"], 2)})
                del lg[:-10]
    # jen noci z posledních 45 dní – po zimě na River (bez nocí na soláru) se stará oprava nepoužije
    cut = (now - timedelta(days=45)).strftime("%Y-%m-%d")
    lg = [x for x in (st.get("dfl_log") or []) if x["d"] >= cut]
    rs = sorted(x["r"] for x in lg[-7:])
    med = (rs[len(rs) // 2] + rs[(len(rs) - 1) // 2]) / 2 if rs else 1.0
    f = max(0.6, min(1.6, med)) if len(rs) >= 2 else 1.0                # aspoň 2 noci, jinak bez opravy
    data["dfl"] = {"f": round(f, 2), "n": len(rs), "log": lg[-7:]}
    return f


def day_outlook(data, st, now, topic, cfg, rise, set_):
    """Výhled dne (přání 18. 10. 2026): když chata jede ze solární baterie – vydrží do den_do (22:00)?
    6.547: průběh stejným modelem a krokem jako plán (energy_model, krok_sol).
    data["day_fc"] = {ok, t_empty, t} pro web. Upozornění (Vysoká): při odjezdu podle plánu
    a kdykoli během dne, když se výhled zhorší (ráno vydrželo, teď ne). Noc řeší jiná upozornění."""
    ts = now.timestamp()
    # 5.118: nejbližší nepřítomnost dnes (plán / obvyklý rozvrh) → vydržet do návratu; jinak den_do
    AW = next_away(cfg, PLAN, now, within_h=24)
    if AW and AW[0].date() > now.date():
        AW = None
    if AW:
        end = AW[1]
    else:
        try:
            hh, mm = (int(x) for x in str(cfg.get("den_do") or "22:00").split(":")[:2])
        except ValueError:
            hh, mm = 22, 0
        end = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    hh, mm = end.hour, end.minute
    inv = data.get("inverter") or {}
    fresh = inv and ts - inv.get("t", 0) < 1800
    rids = ips(cfg.get("zasuvky_river"))
    cs_ = inv_src(inv, cfg) if fresh else None        # 5.113: jeden výpočet
    on_solar, on_river = cs_ == "s", cs_ == "r"
    hq = data.get("hq") or {}
    if not (on_solar or on_river) or now >= end or hq.get("pct") is None or (rise and now < rise - timedelta(hours=3)):
        print(f"Výhled dne: nepočítá se (zdroj {cs_}, # {hq.get('pct')}, Flip {'čerstvý' if fresh else 'starý'})")
        data.pop("day_fc", None)
        return
    # 6.547: stejný model i krok jako plán (energy_model, krok_sol) – dřív tu byl vlastní výpočet odběru, výroby i průběhu
    M = energy_model(data, cfg, now)
    cap, alarm_soc, ah = M["cap"], M["alarm_soc"], M["ah_now"]
    pc_ = lambda pct: (pct - alarm_soc) / 100 * cap
    end2, set_ts = rano_t(cfg, now), set_.timestamp() if set_ else end.timestamp()
    P = prubeh(lambda v, t, dt: krok_sol(M, v, t, dt), ah, ts, max(end2, end.timestamp()))
    t_dno = kdy_dojde(P, ah, ts, 0.0)
    t_empty = t_dno if t_dno is not None and t_dno < end.timestamp() else None
    t_empty_n = t_dno if t_dno is not None and t_dno < end2 else None
    lvl = next(v for t, v in P if t >= end2)
    # učení nočního odběru (night_learn): při západu zapsat, kolik se do rána čeká
    rise2 = sun_times(cfg["sirka"], cfg["delka"], now.date() + timedelta(days=1))[0]
    if on_solar and set_ and ts >= set_ts and not st.get("dfl_pend") and st.get("dfl_day") != now.strftime("%Y-%m-%d") and rise2:
        st["dfl_day"] = now.strftime("%Y-%m-%d")
        st["dfl_pend"] = {"t0": int(ts), "t1": int(rise2.timestamp()), "pred": round(sum(M["load_z"](t) for t in range(int(ts), int(rise2.timestamp()), 600)) / 6, 1),
                           "predc": round(sum(M["load_z"](t) for t in range(int(ts), int(rise2.timestamp()), 600)) / 6 * M["nf"], 1)}   # pred = bez opravy (z něj se učí)
    # 6.63: kdy klesne na spodní hranici; 6.476: hranice v tu chvíli (sol_floor_pct); 6.92 / 6.482: pryč solar_pryc_pct jen při výrobě
    fl_pct = round(sol_floor_pct(cfg, False, (((data.get("last") or {}).get("pv_w")) or 0) > 3))
    fa_pct = round(cfg.get("solar_pryc_pct") or 25)
    t50, taw = (int(ts) if hq["pct"] <= x else None for x in (fl_pct, fa_pct))
    t50_pod, t_, v_ = False, ts, ah
    for t1_, v1_ in P:
        vyr_ = M["prod_ah"](t_, t1_ - t_) > 0
        fl_t, fa_t = sol_floor_pct(cfg, False, vyr_), sol_floor_pct(cfg, True, vyr_)
        if t50 is None and t1_ <= end2 + 1 and v1_ <= pc_(fl_t):
            t50, fl_pct = int(kdy_dojde([(t1_, v1_)], v_, t_, pc_(fl_t))), round(fl_t)
            t50_pod = v_ <= pc_(fl_t)                   # 6.478: hranice se zvedla po skončení výroby a baterie už pod ní je
        if taw is None and v1_ <= pc_(fa_t):
            taw, fa_pct = int(kdy_dojde([(t1_, v1_)], v_, t_, pc_(fa_t))), round(fa_t)
        if v1_ <= 0:
            break
        t_, v_ = t1_, v1_
    kr_ = [ts + 600 * i_ for i_ in range(int((max(end2, end.timestamp()) - ts) // 600) + 1)]
    ah_ = lambda f_, a_, b_: sum(f_(t) for t in kr_ if a_ <= t < b_)
    hrs = max(0.1, (end.timestamp() - ts) / 3600)
    prod_ = ah_(lambda t: M["prod_ah"](t, 600), ts, end.timestamp())
    cons_ = ah_(lambda t: M["load_a"](t) / 6, ts, end.timestamp())
    noc_ = ah_(lambda t: M["load_a"](t) / 6, max(ts, set_ts), end2)
    res = {"ok": t_empty is None, "t_empty": int(t_empty) if t_empty is not None else None, "t": int(ts), "end": int(end.timestamp()),
           "load_w": round(cons_ / hrs * 12.4), "rem_kwh": round(prod_ * 13.0 / 0.9 / 1000, 2), "pct": hq["pct"], "ratio": round(M["ratio"], 2),
           "ah": round(ah, 1), "alarm": round(alarm_soc), "cap": round(cap), "prod_ah": round(prod_, 1), "cons_ah": round(cons_, 1),
           "hrs": round(hrs, 1), "src": "solar" if on_solar else "river",
           "night_ok": t_empty_n is None, "t_empty_n": int(t_empty_n) if t_empty_n is not None else None,
           "load_n_w": round(noc_ / max(0.1, (end2 - max(ts, set_ts)) / 3600) * 12.4), "night_ah": round(noc_, 1),
           "lvl_end": round(lvl, 1) if t_empty_n is None else None, "nf": M["nf"], "cf": round(cold_factor(data, cfg)[0], 2),
           # 5.271 (Petr: „proč do 18:30, odjíždím v 16“): konec výhledu = návrat z nepřítomnosti → web píše „do návratu“
           "dep": int(AW[0].timestamp()) if AW else None, "ret": 1 if AW else 0,
           "t50": t50, "t50_pod": bool(t50_pod and t50 and t50 > ts + 60), "fl": fl_pct, "end2": int(end2), "ret_t": int(AW[1].timestamp()) if AW else None,
           "taw": taw, "fl_aw": fa_pct}
    data["day_fc"] = res
    # 5.201 (Petr): chata jede ze soláru a solární baterie je už pod alarmem (v #) → akutně, kdykoli (i doma, i když
    # napětí při nabíjení vypadá dobře). Konec, až chata jede z River nebo # stoupne aspoň 5 # nad alarm.
    print(f"Výhled dne: zdroj {cs_}, {hq['pct']} # (alarm {round(alarm_soc)} #), do {hh}:{mm:02d} {'vydrží' if res['ok'] else 'nevydrží'}"
          f", {'pod' if res['t50_pod'] else 'na'} {fl_pct} # {('od ' if res['t50_pod'] else '') + datetime.fromtimestamp(t50, TZ).strftime('%d.%m. %H:%M') if t50 else 'do rána ne'}")
    # 5.209 (Petr): šetrná hranice (baterie_setrna_pct, 50 #) a využití výroby přes den – jen když jsem doma
    home_ = not is_away(cfg, PLAN, now)
    pvs_ = [p["pv_w"] for p in data.get("points", []) if p.get("pv_w") is not None and p["t"] >= ts - 1800]
    pv_ = sum(pvs_) / len(pvs_) if len(pvs_) >= 2 else None
    # 6.20 (Petr: „moc podmínek = zmatek“): jedna sada hranic solární baterie pro plán, dlaždice, rady i upozornění:
    #   solar_start_pct (90 #) = plná → přes den můžeš z River na solár (nabídka jednou za den; výroba by se jinak nevyužila),
    #   baterie_setrna_pct (50 #) = spodní hranice → přepni na River, o 5 # níž důrazně (River prázdné → nabij generátorem),
    #   alarm (~20 #) = poslední záchrana, kdykoli. Ve dny dobíjení do plna (fullplan) se na solár nenabízí.
    # 6.489 (Petr 22. 12.: „hranice soláru sjednotit i v záložních radách – záloha by při výpadku plánovače neměla
    # doporučovat něco, co hlavní plán zakazuje“; „ano“): místo 90 # / 70 # / 50 # stejná tabulka jako plán (sol_floor_pct)
    back_pct = round(sol_floor_pct(cfg, not home_, (pv_ or 0) > 0))
    full_pct = back_pct
    back2_pct = back_pct - 5
    sf = st.setdefault("sol_full", {})
    sf.pop("on", None)
    day_ok_ = bool(rise and set_ and rise <= now < set_ - timedelta(hours=2))
    fp_ = data.get("fullplan") or {}
    fullchg_ = bool(fp_.get("cur")) and (data.get("last_full") or 0) < ts - 12 * 3600   # dnes se dobíjí do plna (ještě nebyl Float)
    # 6.240 (Petr): šetření soláru na dlouhý odjezd – jako den dobíjení do plna: solár se nenabízí, na soláru → zpátky na River
    sv_ = st.get("sol_save") or {}
    save_ = bool(sv_) and ts < sol_cut(st, cfg, now)          # 6.339: do začátku úseku pryč + spaní
    if save_:                                             # jen informace, proč se solár nepoužívá
        fakt(data, "setrime", dep=sv_["dep"])
    # 6.75 (Petr: plán počítal s přepnutím, rada zněla „můžeš“): když plán s solárem TEĎ počítá, je to rada, ne nabídka
    plan_s_ = ((wp_now(data, now) or {}).get("cur") == "s") and on_river and home_
    # 6.77 (Petr: „doma přes den na solár i pod 90 # – panely krmí chatu přímo, při 50 # přepnu“): rada podle plánu
    # kdykoli přes den; nepovinná nabídka při plné baterii (90 #) zůstává, když s ní plán nepočítá
    # 6.131 (Petr): přes den doma ze soláru, kdykoli panely vyrábějí – výroba jde rovnou do chaty (bez ztrát v baterii)
    # a šetří River (benzín). Od solar_den_od_pct (70 #, ať se za chvíli nepřepíná zpátky) do baterie_setrna_pct (50 #).
    # Místo „2 h před západem“: panely teď vyrábějí (≥ 10 W). Ve dny dobíjení do plna nic, pryč nic.
    den_pct = back_pct + 1                                        # 6.489: nad hranicí z tabulky (dřív solar_den_od_pct 70 #)
    sun_ = bool(rise and set_ and rise <= now < set_) and (pv_ or 0) >= 10
    full_offer = on_river and home_ and ((day_ok_ and plan_s_) or (sun_ and hq["pct"] >= den_pct)) and not fullchg_ and not save_
    if on_river and home_ and fullchg_:
        fakt(data, "plna_dnes")
    data["sol_full"] = {"offer": 1 if full_offer else 0, "back": back_pct, "back2": back2_pct, "chg": 1 if fullchg_ else 0, "t": int(ts)}


# ---- 5.118: plán nepřítomnosti (plan.txt, zapisuje web) ----
PLAN_FILE = "plan.txt"
PLAN = {}                                             # načte main() – {datum: [(od, do, tlačítko)]}
GEO = {}                                              # 6.345: poslední událost polohy telefonu {ev: prijezd / odjezd, t}
CAL_EV = []                                           # 5.241: [(od, do, index kalendáře)] – události bez cesty, pro přehled
CAL = None                                            # 5.240: {datum: [(od, do, False)]} z kalendářů, None = kalendáře nejsou / nešly načíst
CAL_N = 0


def load_calendars(now, st=None):
    """5.240 (Petr): tři Google kalendáře (tajné adresy iCal v GitHub Secrets TRENINK, TRSLEV, PRIVAT → env CAL_*).
    Každá událost = pryč, ±1 h na cestu; volno mezi událostmi ≤ 2 h = pořád pryč (s hodinou cesty tam i zpět se úseky
    dotknou a sloučí). Celodenní, zrušené a „volno“ (TRANSP:TRANSPARENT) se nepočítají; opakované ano. Do logu jen počty
    (repozitář je veřejný – žádné časy ani názvy).
    6.68 (23. 11. 23:20: jeden kalendář na jeden běh nešel načíst → plán na chvíli bez odjezdu, rada přeskočila ŽLUT → ČERV
    → ŽLUT): každý kalendář se pamatuje (st["cal_c"], šifrovaně v data.enc); když nejde načíst, použije se poslední
    načtená verze, je-li mladší než 12 h."""
    global CAL, CAL_N, CAL_EV
    cc_ = st.setdefault("cal_c", {}) if st is not None else {}
    urls_ = [(i, os.environ.get(k, "").strip()) for i, k in enumerate(("CAL_TRENINK", "CAL_TRSLEV", "CAL_PRIVAT"))]
    idx = {u: i for i, u in urls_ if u}
    urls = [u for i, u in urls_ if u]
    if not urls:
        return
    try:
        import icalendar
        import recurring_ical_events
    except ImportError:
        print("Kalendáře: chybí knihovna icalendar")
        return
    t0 = datetime(now.year, now.month, now.day, tzinfo=TZ) - timedelta(days=36)
    t1 = t0 + timedelta(days=36 + 10)
    ivs, ok, nev = [], 0, 0
    for u in urls:
        try:
            req = urllib.request.Request(u.replace("webcal://", "https://"), headers={"User-Agent": "chata-hlidac"})
            raw = urllib.request.urlopen(req, timeout=20).read()
            cal = icalendar.Calendar.from_ical(raw)
            evs_ = []
            for ev in recurring_ical_events.of(cal).between(t0, t1):
                if str(ev.get("STATUS", "")).upper() == "CANCELLED" or str(ev.get("TRANSP", "")).upper() == "TRANSPARENT":
                    continue
                a, b = ev.get("DTSTART"), ev.get("DTEND")
                if a is None or not isinstance(a.dt, datetime):
                    continue                                     # celodenní
                a = a.dt if a.dt.tzinfo else a.dt.replace(tzinfo=TZ)
                b = (b.dt if b is not None and isinstance(b.dt, datetime) else a + timedelta(hours=1))
                b = b if b.tzinfo else b.replace(tzinfo=TZ)
                evs_.append((int(a.timestamp()), int(b.timestamp())))
            cc_[str(idx[u])] = {"t": int(now.timestamp()), "ev": evs_}
        except Exception as e:
            c_ = cc_.get(str(idx[u])) or {}
            if not c_.get("ev") or now.timestamp() - c_.get("t", 0) > 12 * 3600:
                print(f"Kalendář {urls.index(u) + 1}: nejde načíst ({type(e).__name__})")
                continue
            evs_ = c_["ev"]
            print(f"Kalendář {urls.index(u) + 1}: nejde načíst ({type(e).__name__}) – použita poslední verze "
                  f"(stáří {int((now.timestamp() - c_['t']) // 60)} min)")
        for a_, b_ in evs_:
            if b_ <= a_:
                continue          # 6.409 (Petr): událost s délkou 0 min se chová, jako by v kalendáři nebyla (platí i pro uložené verze kalendáře)
            a, b = datetime.fromtimestamp(a_, TZ), datetime.fromtimestamp(b_, TZ)
            ivs.append((a - timedelta(hours=1), b + timedelta(hours=1)))
            CAL_EV.append((a, b, idx[u]))
            nev += 1
        ok += 1
    if not ok:
        return
    ivs.sort()
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    CAL = {}
    for a, b in out:
        CAL.setdefault(a.date(), []).append((a, b, False))
    CAL_N = ok
    print(f"Kalendáře: načteno {ok} z {len(urls)}, událostí {nev}, úseků pryč {len(out)}")


def load_plan(path=PLAN_FILE):
    """plan.txt: řádky „YYYY-MM-DD: HH:MM-HH:MM, HH:MM-HH:MM“ (kdy jsem pryč; „do“ menší než „od“ = do druhého dne),
    „YYYY-MM-DD: doma“. Hvězdička za úsekem = zadáno tlačítkem „Odjíždím“ (hlídač pošle potvrzení).
    Vrací {datum: [(od, do, tlačítko)]} – den v souboru = platí přesně tak (prázdný seznam = doma)."""
    out = {}
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return out
    import re as _re
    for ln in lines:
        ln = ln.split("#", 1)[0].strip()
        m = _re.match(r"^(\d{4}-\d{2}-\d{2})\s*:\s*(.*)$", ln)
        if not m:
            continue
        try:
            d = datetime.strptime(m.group(1), "%Y-%m-%d").date()
        except ValueError:
            continue
        ivs = []
        for part in m.group(2).split(","):
            mm = _re.match(r"^\s*(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*(\*?)\s*$", part)
            if not mm:
                continue
            h1, m1, h2, m2 = (int(x) for x in mm.groups()[:4])
            if h1 > 23 or m1 > 59 or h2 > 24 or m2 > 59:
                continue
            a = datetime(d.year, d.month, d.day, tzinfo=TZ) + timedelta(hours=h1, minutes=m1)
            b = datetime(d.year, d.month, d.day, tzinfo=TZ) + timedelta(hours=h2, minutes=m2)
            if b <= a:
                b += timedelta(days=1)                   # přes půlnoc
            ivs.append((a, b, bool(mm.group(5))))
        out[d] = sorted(ivs)
    return out


def plan_day(plan, d):
    """5.235 (Petr: jen jeden rozvrh): úseky dne d – z plan.txt přesně; den, který v plánu není, jako stejný den minulého
    týdne (až 4 týdny zpět, bez úseků z tlačítka 🚗); nic = doma. Vrací ([(od, do, tlačítko)], zkopírováno_z | None).
    5.240: jsou-li načtené kalendáře, den mimo plan.txt = z kalendáře (bez událostí = doma), zdroj „cal“."""
    if d in plan:
        return plan[d], None
    if CAL is not None:
        return list(CAL.get(d, [])), "cal"
    for k in range(1, 5):
        d0 = d - timedelta(days=7 * k)
        if d0 in plan:
            return [(a + timedelta(days=7 * k), b + timedelta(days=7 * k), False) for a, b, f in plan[d0] if not f], d0
    return [], None


def sleep_ivs(cfg, now):
    """5.261/5.283: spaní po dnech [(od, do)] v sekundách (od včerejška na 4 dny) – od spaní do vstávání nejde nic dělat."""
    ts, SL = now.timestamp(), []
    try:
        for i_ in range(-1, 4):
            d_ = now.date() + timedelta(days=i_)
            hs_, ms_ = bed_time(cfg, d_)
            a_ = datetime(d_.year, d_.month, d_.day, hs_, ms_, tzinfo=TZ) + (timedelta(days=1) if hs_ < 12 else timedelta())
            d1_ = d_ + timedelta(days=1)
            hr_, mr_ = wake_time(cfg, d1_)
            b_ = datetime(d1_.year, d1_.month, d1_.day, hr_, mr_, tzinfo=TZ)
            if b_ > a_ and b_.timestamp() > ts:
                SL.append((a_.timestamp(), b_.timestamp()))
    except ValueError:
        pass
    # 6.340 (Petr: „když ve 3:00 odjíždím, logicky jsem vzhůru – kalendář přepisuje spaní; přepnu co nejpozději, ve 3:00“):
    # odjezd, který začne během spaní, spaní ukončí – posledních 30 min před odjezdem jsem vzhůru a můžu přepnout
    # (generátor ne – noční klid hlídá gen_ok 6–22 h zvlášť)
    try:
        deps = [a.timestamp() for a, b, f in away_list(cfg, PLAN, now, days=3)]
    except Exception:
        deps = []
    out = []
    for a, b in SL:
        d_in = [d for d in deps if a < d < b]
        if d_in:
            b = min(d_in) - 1800
        if b > a:
            out.append((a, b))
    return out


def unavail_blocks(cfg, now):
    """6.339: souvislé úseky, kdy nejde nic udělat (pryč + spaní, sloučené, mezera do 10 min) [(od, do)]."""
    ivs = sorted([(a.timestamp(), b.timestamp()) for a, b, f in away_list(cfg, PLAN, now, days=3)] + sleep_ivs(cfg, now))
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1] + 600:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def sol_cut(st, cfg, now):
    """6.339 (Petr 11. 12.: „zase mi to neřeklo, že mám přepnout na solár, a nechalo vycucat ŽLUTOU na 0“ – odjezd v 3:00
    spadl do spaní od 0:00): šetření soláru na dlouhý odjezd platí jen do chvíle, kdy jde naposled něco udělat = začátek
    souvislého úseku pryč + spaní, ve kterém odjezd je. Od té chvíle má chata jet ze soláru (proto se šetřil)."""
    sv = st.get("sol_save") or {}
    dep = sv.get("dep") or 0
    if not dep:
        return 0
    try:
        return next((a for a, b in unavail_blocks(cfg, now) if a <= dep < b), dep)
    except Exception as e:
        print("Šetření soláru – začátek úseku:", e)
        return dep


GEO_FRESH = 25 * 60        # 6.480: poloha z telefonu (hlášení každých 15 min, Chata poloha 1.4) je známá 25 min


def presence_now(data, st, now, cfg):
    """6.480: přítomnost teď pro aplikaci, animaci a hodinky – jediné pravidlo (poloha, jinak kalendář). data["presence"]."""
    k_ = geo_known(st.get("geo") or {}, now.timestamp())
    home = not any(a <= now < b for a, b, f in away_list(cfg, PLAN, now, days=1))
    data["presence"] = {"t": int(now.timestamp()), "home": home, "src": "kalendář" if k_ is None else "poloha"}
    print(f"Přítomnost: {'doma' if home else 'pryč'} (podle {data['presence']['src']})")


def geo_known(g, ts):
    """6.480 (Petr 21. 12.: „chci, aby byla poloha určená – pokud není, platí kalendář“): je teď poloha z telefonu známá?
    Nejnovější zpráva – událost (příjezd / odjezd) nebo hlášení „v okruhu ano/ne“ (každých 15 min) – mladší než GEO_FRESH:
    True = doma (v okruhu), False = pryč (mimo okruh). None = poloha neznámá → platí kalendář."""
    c_ = []
    if g.get("ev") in ("prijezd", "odjezd") and g.get("t"):
        c_.append((int(g["t"]), g["ev"] == "prijezd"))
    p_ = g.get("pos") or {}
    if p_.get("in") in (0, 1) and p_.get("t"):
        c_.append((int(p_["t"]), p_["in"] == 1))
    if not c_:
        return None
    t_, home_ = max(c_)
    return home_ if ts - t_ <= GEO_FRESH else None


def geo_apply(out, known, now):
    """6.480: úseky pryč z kalendáře + známá poloha. Doma → úsek pryč, který teď podle kalendáře běží, neplatí (jsem doma).
    Pryč a kalendář pryč nic → pryč teď (do platnosti polohy; další běh to s novou polohou prodlouží). Neznámá → kalendář."""
    if known is None:
        return out
    if known:
        return [(a, b, f) for a, b, f in out if not (a <= now < b)]
    if any(a <= now < b for a, b, f in out):
        return out
    out = sorted(out + [(now, now + timedelta(seconds=GEO_FRESH), "geo")])
    m_ = []
    for a, b, f in out:
        if m_ and a <= m_[-1][1]:
            m_[-1] = (m_[-1][0], max(m_[-1][1], b), m_[-1][2] or f)
        else:
            m_.append((a, b, f))
    return m_


def away_list(cfg, plan, t0, days=3, geo=True):
    """Úseky nepřítomnosti [(od, do, tlačítko)] od dne t0 na `days` dní – z plánu (plan_day: den v plan.txt přesně,
    jinak jako minulý týden). Seřazené, překryvy sloučené."""
    ivs = []
    d0 = t0.date() - timedelta(days=1)                 # i včerejší úsek přes půlnoc
    for i in range(days + 1):
        ivs += plan_day(plan, d0 + timedelta(days=i))[0]
    ivs.sort()
    out = []
    for a, b, f in ivs:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b), out[-1][2] or f)
        else:
            out.append((a, b, f))
    # 6.480 (Petr 21. 12.: „chci, aby byla poloha určená – pokud není, platí kalendář“): jediné pravidlo (geo_known / geo_apply);
    # dřívější 6.345 / 6.353 (posouvání odjezdu o 10 min až 12 h, příjezd platí 7 dní) zrušeny
    if geo:
        out = geo_apply(out, geo_known(GEO or {}, datetime.now(TZ).timestamp()), datetime.now(TZ))
    return out


def next_away(cfg, plan, now, within_h=20):
    """Úsek nepřítomnosti, který právě běží, nebo nejbližší, který začne do within_h."""
    for a, b, f in away_list(cfg, plan, now):
        if b > now:
            return (a, b, f) if a - now <= timedelta(hours=within_h) else None
    return None


def next_departure(cfg, plan, now, within_h=20):
    """Nejbližší budoucí odjezd (začátek úseku nepřítomnosti) do within_h: (od, do, tlačítko) nebo None."""
    for a, b, f in away_list(cfg, plan, now):
        if a > now:
            return (a, b, f) if a - now <= timedelta(hours=within_h) else None
    return None



def rt_names_guard(cfg, st):
    """6.305 (Petr: „zajisti, ať nic nepřepíše moje pojmenování zařízení na Wi‑Fi“ – jména se už 2× ztratila):
    hlídač si pamatuje každé jméno, které kdy v rt_jmena bylo (st["rt_names"]). Když v souboru jméno zmizí celé (třeba
    ho přepsala stará verze aplikace v jiném telefonu), platí dál zapamatované – a web ho při příští úpravě jména do souboru
    vrátí. Smazat jméno jde jen záměrně: web zapíše „MAC=“ (prázdné), to si hlídač zapamatuje jako smazané."""
    mem = st.setdefault("rt_names", {})
    fil = {}
    for part in str(cfg.get("rt_jmena") or "").split(";"):
        k_, eq_, v_ = part.partition("=")
        k_ = k_.strip().upper()
        if k_ and eq_:
            fil[k_] = v_.strip()
    lost = [k for k, v in mem.items() if v and k not in fil]
    mem.update(fil)
    if lost:
        print(f"Jména Wi‑Fi: v souboru chybí {len(lost)} – platí zapamatovaná: " + ", ".join(f"{k}={mem[k]}" for k in lost))
    cfg["rt_jmena"] = "; ".join(f"{k}={v}" for k, v in mem.items() if v)
    cfg["rt_lost"] = len(lost)

def is_away(cfg, plan, now):
    """Jsem teď pryč? 6.422 (Petr: „vycházej z reality vždy a všude“): stejná odpověď jako plán – z away_list (plán / kalendář
    + poloha telefonu, která má větší váhu, 6.345). Dřív se tu poloha neviděla a rady jely podle plánu, i když jsem už byl na chatě."""
    return any(a <= now < b for a, b, f in away_list(cfg, plan, now, days=1))


def day_end(cfg, d):
    """Do kdy musí chata na soláru vydržet v den d: den_do (22:00). (5.235: obvyklý rozvrh zrušen.)"""
    try:
        hh, mm = (int(x) for x in str(cfg.get("den_do") or "22:00").split(":")[:2])
    except ValueError:
        hh, mm = 22, 0
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=TZ)


def vyroba_pomer(data, now, rise, set_):
    """6.547 (dřív uvnitř výhledu dne): kolikrát víc / míň dnes panely opravdu vyrábějí, než říkala předpověď (0,3–3)."""
    import math
    ts, today = now.timestamp(), now.strftime("%Y-%m-%d")
    if not rise or not set_:
        return 1.0
    x = min(1.0, max(0.0, (ts - rise.timestamp()) / (set_.timestamp() - rise.timestamp())))
    done = (1 - math.cos(math.pi * x)) / 2
    fc_ = next((p.get("kwh") for p in ((data.get("wxo") or {}).get("preds") or []) if p.get("d") == today), None) or 0
    made = ((data.get("days") or {}).get(today) or {}).get("solar_kwh") or 0
    ratio = max(0.3, min(3.0, made / (fc_ * done))) if fc_ > 0 and done > 0.15 else 1.0
    # 4.39: ve Floatu regulátor výrobu přiškrtí (baterie plná) – nízká dnešní výroba pak není počasím → nesnižovat
    d0 = now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    if any(p.get("status") == 1 and p["t"] >= d0 for p in data.get("points", [])):
        ratio = max(ratio, 1.0)
    return ratio




def energy_model(data, cfg, now):
    """5.116: model dne a noci – stejné vstupy a vzorce jako výhled dne (day_outlook): kapacita × chlad, alarm 12,0 V
    v #, odběr ze skutečnosti ve dvou stavech (spotreba_stavu, 6.548), výroba = předpověď dne × tvar slunce × 0,8
    (dnes navíc × poměr podle dnešní skutečnosti). Vrací slovník s funkcemi load_a(t) a prod_ah(t, dt) (Ah do baterie)."""
    import math
    hq = data.get("hq") or {}
    cf, _ = cold_factor(data, cfg)
    cap = (hq.get("cap") or eff_cap(data, cfg)) * cf
    alarm_soc = ocv_soc((cfg.get("baterie_kriticka_V") or 12.0) + 0.05)
    idle = (cfg.get("menic_vlastni_W") or 6) + (cfg.get("desulfator_W") or 0)
    # 6.548: odběr podle skutečnosti ve dvou stavech – klid (spím / pryč) a doma vzhůru; bez dat obvyklý denní / nastavený
    S_ = spotreba_stavu(data, cfg, now)
    klid, typ_w = S_["klid"], ((data.get("cons_cmp") or {}).get("day_typ_wh") or 0) / 24
    w_k = S_["w_klid"] or cfg.get("noc_spotreba_W") or 30
    w_d = S_["w_doma"] or (typ_w if typ_w > 3 else w_k)
    nf_ = (data.get("dfl") or {}).get("f") or 1.0
    preds = {p.get("d"): p.get("kwh") for p in ((data.get("wxo") or {}).get("preds") or [])}
    today = now.strftime("%Y-%m-%d")
    ratio = vyroba_pomer(data, now, *sun_times(cfg["sirka"], cfg["delka"], now.date()))
    # 5.216: první hodinu výroba aspoň taková, jaká teď opravdu je (proud z regulátoru za 30 min) – předpověď bývá opatrnější
    ts = now.timestamp()
    ba_ = [p["bat_a"] for p in data.get("points", []) if ts - 1800 <= p["t"] <= ts and p.get("bat_a") is not None]
    ba_now = max(0.0, sum(ba_) / len(ba_)) if len(ba_) >= 2 else 0.0
    sun = {}

    def sun_of(t):
        d = datetime.fromtimestamp(t, TZ).date()
        if d not in sun:
            sun[d] = sun_times(cfg["sirka"], cfg["delka"], d)
        return d, sun[d]

    def frac(t):
        d, (r, z) = sun_of(t)
        if not r or not z:
            return 0.0
        x = min(1.0, max(0.0, (t - r.timestamp()) / (z.timestamp() - r.timestamp())))
        return (1 - math.cos(math.pi * x)) / 2

    def prod_ah(t, dt):
        d, _ = sun_of(t)
        kwh = preds.get(d.isoformat()) or 0
        if d.isoformat() == today:
            kwh *= ratio or 1.0
        x = kwh * 0.8 * 1000 * max(0.0, frac(t + dt) - frac(t)) / 13.0 * 0.9
        return max(x, ba_now * dt / 3600) if ts <= t < ts + 3600 else x

    nv_ = data.get("navic") or {}                                     # 7.24: „Něco navíc“ (navic_krok) – TV apod. od–do
    load_w = lambda t: (w_k if klid(t) else w_d) + (float(nv_.get("w") or 0) if (nv_.get("od") or 0) <= t < (nv_.get("do") or 0) else 0.0)     # odběr chaty na 230 V (W), ať jede z čehokoli
    load_z = lambda t: (load_w(t) / 0.88 + idle) / 12.4              # ze solární baterie (A) bez oprav – z toho se učí night_learn
    load_a = lambda t: load_z(t) * nf_ * (1.0 if klid(t) else 1.15)   # s opravou z minulých nocí a rezervou, když jsem doma vzhůru

    # idle_a = co bere solární baterie, když chata jede z River. 6.239 (Petr: „měnič je při chatě na River vždy vypnutý“):
    # jen desulfátor (jako noční předpověď od 5.124), dřív i měnič naprázdno (6 W ≈ 150 Wh denně navíc)
    return {"cap": cap, "alarm_soc": alarm_soc, "idle_a": (cfg.get("desulfator_W") or 0) / 12.4, "prod_ah": prod_ah, "load_a": load_a, "load_w": load_w,
            "load_z": load_z, "nf": nf_, "ratio": ratio, "day_w": w_d, "night_w": w_k,
            "ah_now": ((hq.get("pct") - alarm_soc) / 100 * cap) if hq.get("pct") is not None else None,
            "room": ((100 - hq["pct"]) / 100 * cap) if hq.get("pct") is not None else None}


def wp_merge(segs, P, home, nm, why=None):
    """6.36: po sobě jdoucí úseky se stejným zdrojem sloučit – konec (b) = konec posledního z nich. Dřív zůstal konec
    prvního úseku (05:50–06:00 solár), web po 06:00 neviděl žádný aktuální úsek a psal „ne – plán jede z River“,
    i když plán říkal solár až do 10:00."""
    out = []
    for i, (a, b) in enumerate(segs):
        if out and P[i] == out[-1]["src"]:
            out[-1]["b"] = int(b)
        else:
            out.append({"a": int(a), "b": int(b), "home": home(a), "src": P[i], "name": nm(P[i])})
            if why and why.get(i):
                out[-1]["why"] = why[i]                       # 6.466: proč plán v tomhle úseku přepíná (z výpočtu plánu)
    return out


def strict_floor(M, cfg, now, floor_s):
    """5.219: kam nejníž solární baterii vybíjet (Ah nad alarmem): plná − zítřejší přebytek (co panely zítra vyrobí navíc
    nad spotřebu chaty přes den), aspoň šetrná hranice floor_s. Vrací (hranice, přebytek Ah)."""
    ts = now.timestamp()
    r0_, _z0 = sun_times(cfg["sirka"], cfg["delka"], now.date())
    dn_ = now.date() if r0_ and ts < r0_.timestamp() else now.date() + timedelta(days=1)
    rn_, zn_ = sun_times(cfg["sirka"], cfg["delka"], dn_)
    sur_ = 0.0
    if rn_ and zn_:
        t_ = rn_.timestamp()
        while t_ < zn_.timestamp():
            sur_ += max(0.0, M["prod_ah"](t_, 600) - M["load_a"](t_) * 600 / 3600)
            t_ += 600
    # 6.28 (Petr: „v zimě se solár za den skoro nikdy nedobije – nezapojil by se nikdy; platí 50 #“): přes den jen floor_s.
    # 6.75 (Petr: „hlavní kritérium je úspora peněz při bezpečném vybití; doma je v noci lepší River – výjimka, když by zítra
    # výroba propadla, protože baterie už bude plná“): BEZ SLUNCE (večer, noc) smí baterie klesnout jen o tolik, kolik zítra
    # doplní přebytek (plná − přebytek), nejníž floor_s. Přes den (panely vyrábějí, krmí chatu přímo) dál až na floor_s –
    # to rozlišuje hledání plánu (dis jen v krocích bez výroby), proto v zimě solár přes den jede dál.
    full_ = max(0.0, (100 - M["alarm_soc"]) / 100 * M["cap"])
    return max(floor_s, full_ - sur_), sur_


def krok_sol(M, L, t, dt, src="s", pf=1.0):
    """6.547 (Petr 28. 12.: „vše má jít z jednoho místa“): JEDINÝ krok solární baterie (Ah nad alarmem) – výroba přibude (nejvýš plná), odběr ubude.
    src "s" = chata jede ze soláru, jinak z River (baterie dává jen desulfátor, měnič je vypnutý, 6.239). pf = díl předpovězené výroby."""
    return min(L + M["prod_ah"](t, dt) * pf, M["ah_now"] + M["room"]) - (M["load_a"](t) if src == "s" else M["idle_a"]) * dt / 3600


def krok_rv(M, soc, cap, t, dt):
    """6.547: JEDINÝ krok River, ze které jede chata (%). cap = Wh do chaty na 100 %."""
    return soc - (M["load_w"](t) or 0) * dt / 3600 / max(1.0, cap) * 100


def prubeh(krok, v0, t0, t1, step=600):
    """6.547: stav po krocích od t0 do t1 → [(konec kroku, stav)]."""
    out, v, t = [], v0, t0
    while t < t1:
        dt = min(step - t % step or step, t1 - t)              # 6.548: kroky po celých 10 minutách hodin – odběr se mění v celý čas (spaní, odjezd)
        v = krok(v, t, dt)
        t += dt
        out.append((t, v))
    return out


def kdy_dojde(P, v0, t0, lim):
    """6.547: kdy stav klesne na hranici lim (mezi kroky poměrně); None = v průběhu P neklesne."""
    if v0 is not None and v0 <= lim:
        return t0
    for t, v in P:
        if v is not None and v <= lim:
            return t if v0 is None or v0 <= v else t0 + (t - t0) * (v0 - lim) / (v0 - v)
        t0, v0 = t, v
    return None


def rano_t(cfg, now):
    """6.547: JEDINÉ „ráno“ pro „vydrží do rána“ = hodina po příštím východu slunce."""
    r_ = sun_times(cfg["sirka"], cfg["delka"], now.date())[0]
    if not r_ or now >= r_:
        r_ = sun_times(cfg["sirka"], cfg["delka"], now.date() + timedelta(days=1))[0]
    return r_.timestamp() + 3600 if r_ else None


def vydrz_river(M, cfg, now, soc, cap, t0=None):
    """6.547: JEDINÝ výpočet, do kdy velká River utáhne chatu: obvyklý odběr chaty (den / noc / pryč), Wh do chaty na 100 %, do rezervy
    river_rezerva_pct. → (do kdy, % ráno)."""
    t0, lim = t0 or now.timestamp(), cfg.get("river_rezerva_pct") or 5
    P = prubeh(lambda v, t, dt: krok_rv(M, v, cap, t, dt), soc, t0, t0 + 7 * 86400)
    mor = rano_t(cfg, now)
    return int(kdy_dojde(P, soc, t0, lim) or P[-1][0]), next((round(v, 1) for t, v in P if mor and t >= mor), None), mor


def vydrz_mala(data, cfg, now, sm=None):
    """6.547: JEDINÝ výpočet, do kdy malá River utáhne světla: stejný průběh jako v plánu (small_plan), světla svítí, když je tma a jsem
    doma vzhůru (z posledního plánu, další dny stejně), do rezervy river_rezerva_pct. None = déle než 14 dní / nejde spočítat."""
    ts = now.timestamp()
    W = data.get("wtl") or {}
    st_ = [(t, x) for t, x in zip(W.get("t") or [], W.get("st") or [])]
    T_ = [ts + 600 * i for i in range(14 * 144)]
    if st_:
        t0_, n_ = st_[0][0], max(1, min(144, len(st_)))
        ST_ = [st_[int((t - t0_) // 600) % n_][1] for t in T_]
    else:
        ST_ = ["h"] * len(T_)
    S = small_plan(data, cfg, now, T_, ST_, [""] * len(T_), sm=sm, tise=True)
    if not S:
        return None
    t_ = kdy_dojde([(t + 600, v) for t, v in zip(T_, S["soc"])], S["soc0"], ts, cfg.get("river_rezerva_pct") or 5)
    return int(t_) if t_ else None


def sim_level(M, t0, t1, lvl, top, solar_until=None, step=600):
    """Ah nad alarmem od t0 do t1. Do solar_until chata bere ze solární baterie, potom jede z River. Vrací (nejnižší úroveň, na konci)."""
    P = prubeh(lambda v, t, dt: krok_sol(M, v, t, dt, "s" if solar_until is None or t < solar_until else "r"), lvl, t0, t1, step)
    return min([lvl] + [v for _, v in P]), P[-1][1] if P else lvl


def wd_cz(t):
    """6.298: „so 12. 12. 03:00“"""
    d_ = datetime.fromtimestamp(t, TZ)
    return f"{('po', 'út', 'st', 'čt', 'pá', 'so', 'ne')[d_.weekday()]} {d_.day}. {d_.month}. {d_:%H:%M}"


def pn_(n):
    """Jméno bez úvodních závorek „(3) (R) “ (jako web)."""
    import re as _re
    return _re.sub(r"^\s*\(\d{1,3}\)\s*(\([^)]*\)\s*)?", "", str(n or "")).strip()


def rv_use_wh(rc_, nom):
    """6.550: kolik Wh River do chaty dodá na 100 % – měřeno zásuvkou na jejím výstupu při vybíjení (river_capacity), jinak štítek × 0,9."""
    if rc_.get("cap") and (rc_.get("n") or 0) >= 2:
        return float(rc_["cap"])
    return nom * 0.9


def rv_per100(data, r):
    """Wh nabíjení na 100 % River (naměřené, jinak ze štítku)."""
    c = (data.get("rv_cap") or {}).get(str(r.get("sn", ""))[-6:]) or {}
    return (c.get("chg") or {}).get("per100") or (r.get("wh") or 768) / 0.9


def chg_end(data, st, cfg, ts):
    """6.546 (Petr 28. 12.: „vše z jednoho místa“; na jednom obrázku „za 5 min vypni“ a „do 21:39“): JEDINÉ místo, které říká, kdy skončí
    nabíjení z generátoru, které běží. Bere z něj plán, rada, zpráva, animace, dlaždice i karta Plán.
    Pravidlo je totéž, podle kterého Raspberry vypíná zásuvku 7 (Pwr.end_why): počítají se velké River, které měly na začátku pod 95 %;
    „Nabíjet dál až do plna“ → poslední plná; jen jedna → její cíl (nebo plná); „dokud nebude první plná“ → první; jinak poslední.
    Malá rozhoduje, jen když se nabíjí sama. Čas = co chybí (naměřené Wh na 1 %) ÷ kolik River opravdu bere; první minutu výpočet plánu.
    → {t, k, name, goal, first, soc: {konec SN: % na konci}, at: {konec SN: kdy plná}, w: {konec SN: W}} nebo None."""
    gs = (st or {}).get("gen_ctl") or {}
    s0_ = lambda k: ((gs.get("rs") or {}).get(k) or {}).get("s0") or 0
    lst_ = data.get("rv_last") or {}
    con = {}
    for r_ in rivers_charging(data):
        k = str(r_.get("sn") or "")[-6:]
        v_ = r_.get("soc") if r_.get("soc") is not None else (lst_.get(k) or {}).get("soc")
        if v_ is not None:
            con[k] = dict(r_, soc=float(v_))
    big = {k: r_ for k, r_ in con.items() if (r_.get("wh") or 768) >= 500}
    con = {k: r_ for k, r_ in big.items() if s0_(k) < 95} or big or con
    if not con:
        return None
    gt_ = st.get("chg_tgt") or []
    keep = pi_keep(data, ts)
    goal = float(gt_[1]) if not keep and len(con) == 1 and gt_ and gt_[0] in con and con[gt_[0]]["soc"] < gt_[1] else 100.0
    first = not keep and len(con) >= 2 and (st.get("chg_first") or 0) > ts - 6 * 3600
    miss = {k: max(0.0, min(goal, 99.0) - r_["soc"]) / 100 * rv_per100(data, r_) for k, r_ in con.items()}       # plná = 99 % (6.244)
    calc = gen_rates(cfg, st, data, miss) if big and gs.get("first") and ts - gs["first"] < 60 else {}
    w = {k: float(calc.get(k) or (r_.get("ac_in_w") if r_.get("ac_in_w") is not None else r_.get("in_w")) or 0) for k, r_ in con.items()}
    at = {k: ts + miss[k] / max(20.0, w[k]) * 3600 for k in con}
    k_ = (min if first else max)(at, key=at.get)
    soc = {k: min(100.0, r_["soc"] + w[k] * max(0.0, at[k_] - ts) / 3600 / max(1.0, rv_per100(data, r_)) * 100) for k, r_ in con.items()}
    soc[k_] = goal
    return {"t": int(at[k_]), "k": k_, "name": rv_short(con[k_].get("name") or k_), "goal": goal, "first": first, "soc": soc,
            "at": {k: int(v) for k, v in at.items()}, "w": w}


def chg_end_txt(E):
    """6.546: jediný text o konci nabíjení (rada i zpráva) → (co udělat a kdy, proč). Vždy hodina, ne „za 5 min“ – ta by na stránce zestárla."""
    hm_ = datetime.fromtimestamp(E["t"], TZ).strftime("%H:%M")
    why = f"{E['name']} bude mít {E['goal']:.0f} %, to stačí do přepnutí na druhou" if E["goal"] < 100 else \
        f"{E['name']} bude plná, dál by se nabíjela jen jedna velká" if E["first"] else "River budou plné" if len(E["soc"]) > 1 else f"{E['name']} bude plná"
    return f"asi v {hm_} vypni generátor", why


def river_models(data, cfg, now):
    """5.118: velké River (malá chatu nenapájí) pro plán: {konec SN: {name, soc, cap (Wh do chaty na 100 %), per100
    (Wh nabíjení na 100 %), chg_w (W při nabíjení), est (kapacita jen ze štítku)}}. % vypnuté River = poslední známé."""
    out, rl, rc = {}, data.get("rv_last") or {}, data.get("rv_cap") or {}
    sup = data.get("river_sup") or {}
    for r in data.get("rivers") or []:
        nom = r.get("wh") or cfg.get("river_Wh") or 768
        if nom < 500:
            continue
        k6 = str(r.get("sn", ""))[-6:]
        soc = r.get("soc") if r.get("online") and r.get("soc") is not None else (rl.get(k6) or {}).get("soc")
        if soc is None:
            continue
        c = rc.get(k6) or {}
        cap, est = rv_use_wh(c, nom), not (c.get("cap") and (c.get("n") or 0) >= 2)
        ses = [x for x in (c.get("chg") or {}).get("ses") or [] if x.get("t1", 0) > x.get("t0", 0)]
        ws = sorted(x["wh"] / ((x["t1"] - x["t0"]) / 3600) for x in ses if x.get("wh"))
        TODO_RV[rv_short(r.get("name") or k6).lower()] = k6       # 6.381: rada „přepni na ŽLUT“ → komu patří
        TODO_RVN[k6] = rv_short(r.get("name") or k6)               # 6.500: konec SN → krátké jméno (bublina)
        out[k6] = {"name": r.get("name") or k6, "soc": float(soc), "cap": cap, "est": est,
                   "per100": rv_per100(data, r),
                   "chg_w": ws[len(ws) // 2] if ws else 600}
    return out


def _load_pi(jm):
    """6.479 (Petr 21. 12.: „ano“ – rozdělení výkonu z jednoho místa): výpočet rozdělení výkonu generátoru je napsaný jednou,
    v kódu Raspberry (pi/chata_pi.py, funkce rozdel_vykon – bez importů a bez stavu). Hlídač si ji odtamtud načte (jen tu
    jednu funkci, zbytek souboru se nespouští) – záloha řízení i model nabíjení v plánu tak počítají totéž co Raspberry."""
    import ast
    p_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pi", "chata_pi.py")
    tree = ast.parse(open(p_, encoding="utf-8").read())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == jm)
    ns = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), p_, "exec"), ns)
    return ns[jm]


rozdel_vykon = _load_pi("rozdel_vykon")
rada_menic = _load_pi("rada_menic")                   # 7.30
ef_ac_in = _load_pi("ef_ac_in")                       # 7.22
nadpis_prio = _load_pi("nadpis_prio")                 # 7.27


def gen_rates(cfg, st, data, rems, small_on=True):
    """6.464 (Petr 20. 12.: „když plán počítá, že to přesně vyjde do 22 h, a já uberu výkon nebo zapojím malou River, nevyjde to“):
    JEDINÉ místo, kolik W plán počítá pro nabíjení každé velké River z generátoru. Rozpočet = strop generátoru podle paliva
    − rezerva − jiný spotřebič („Ubrat pro jiný spotřebič“ z aplikace) − malá River (když není plná); dělí se podle toho,
    kolik které chybí (ať skončí spolu, jako řízení na Raspberry), každá nejvýš 870 W. rems = {klíč: chybějící Wh}."""
    fuel = str(cfg.get("gen_palivo") or "benzin")
    gmax = float(cfg.get("gen_max_lpg_W" if fuel == "lpg" else "gen_max_benzin_W") or (1600 if fuel == "lpg" else 1800))
    bud = gmax - float(cfg.get("gen_rezerva_W") or 0)
    gs_ = (st or {}).get("gen_ctl") or {}
    jine = gs_.get("jine") or 0
    if not jine:
        jv_ = str(cfg.get("gen_jine") or "").strip().split(":")
        try:
            if len(jv_) >= 2 and jv_[1].isdigit() and time.time() - int(jv_[1]) < 6 * 3600:
                jine = max(0, min(1500, int(float(jv_[0] or 0))))
        except ValueError:
            jine = 0
    bud -= jine
    sm = gen_small(data, cfg) if small_on else None
    if sm:
        bud -= sm["w"]
    left = {k: max(0.0, v) for k, v in rems.items() if v > 0}
    if not left or bud <= 1:
        return {}
    # 6.479: stejný výpočet jako Raspberry (rozdel_vykon) – podle toho, kolik které chybí, v mezích River
    return rozdel_vykon(bud, left, {}, {k: PRO_CHG_W for k in left})


def gen_small(data, cfg):
    """6.464: malá River při nabíjení z generátoru – nabíjí se s velkými, když není plná (pravidlo „vždy všechny“, 6.244).
    {k, name, soc, w (naměřený příkon, jinak 200 W)} nebo None."""
    sm = next((r for r in (data or {}).get("rivers") or [] if (r.get("wh") or 768) < 500), None)
    if not sm:
        return None
    k6 = str(sm.get("sn", ""))[-6:]
    soc = sm.get("soc") if sm.get("online") and sm.get("soc") is not None else (((data or {}).get("rv_last") or {}).get(k6) or {}).get("soc")
    if soc is None or soc >= 95:
        return None
    # 6.481 (Petr 21. 12.: „rada byla nabij malou River, ale ta má cca 77 % a vydrží ještě cca 2 dny – proč nabíjet teď?“; „ano“):
    # pravidlo „vždy všechny“ (6.244) zrušeno – s generátorem jen když ji plán potřebuje (bez nabíjení by v průběhu plánu klesla
    # pod 10 %, small_plan → data.sm_need, počítá poslední běh plánu)
    if not ((data or {}).get("sm_need") or {}).get("need"):
        return None
    c = ((data or {}).get("rv_cap") or {}).get(k6) or {}
    ses = [x for x in (c.get("chg") or {}).get("ses") or [] if x.get("t1", 0) > x.get("t0", 0) and x.get("wh")]
    ws = sorted(x["wh"] / ((x["t1"] - x["t0"]) / 3600) for x in ses)
    w = ws[len(ws) // 2] if ws else 200.0
    return {"k": k6, "name": sm.get("name") or "malá", "soc": soc, "w": max(SMALL_CHG_W[0], min(SMALL_CHG_W[1], w))}


def small_plan(data, cfg, now, T_, ST_, G_, sm=None, tise=False):
    """6.245: malá River (12V světla) v průběhu plánu – {k, name, soc: [%], w: [W]} po krocích T_ (10 min).
    Odběr = medián denního výstupu za 14 dní (days[*].rv[k].o, Wh), rozložený rovnoměrně na kroky, kdy je tma
    a jsem doma vzhůru (ST_ == "h"); nabíjení (~200 W, jinak naměřené) v krocích, kdy plán nabíjí z generátoru."""
    sm = sm or next((r for r in data.get("rivers") or [] if (r.get("wh") or 768) < 500), None)
    if not sm or not T_:
        return None
    k6 = str(sm.get("sn", ""))[-6:]
    soc = sm.get("soc") if sm.get("online") and sm.get("soc") is not None else ((data.get("rv_last") or {}).get(k6) or {}).get("soc")
    if soc is None:
        return None
    d0 = (now - timedelta(days=14)).strftime("%Y-%m-%d")
    wh100 = (sm.get("wh") or 256) * 0.9
    # 6.486 (Petr 22. 12.: „pokles malého River je divný… nabíjím ho každé ~4 dny“; „ano, přepni“): odběr = medián denního poklesu %
    # (s0 − s) ve dnech bez nabíjení (příjem < 5 Wh) za 14 dní. Naměřený výstup (o) většinu odběru nevidí (~6 % místo ~20 % za den).
    drops = sorted(e["s0"] - e["s"] for k, day in (data.get("days") or {}).items() if d0 <= k < now.strftime("%Y-%m-%d")
                   for kk, e in (day.get("rv") or {}).items()
                   if kk == k6 and e.get("s0") is not None and e.get("s") is not None and (e.get("i") or 0) < 5 and e["s0"] >= e["s"])
    outs = sorted(e["o"] for k, day in (data.get("days") or {}).items() if k >= d0 and k < now.strftime("%Y-%m-%d")
                  for kk, e in (day.get("rv") or {}).items() if kk == k6 and e.get("o") is not None)
    if len(drops) >= 3:
        day_wh, src_ = drops[len(drops) // 2] / 100 * wh100, f"z poklesu % ({len(drops)} dní: {', '.join(f'{x:.0f}' for x in drops)} %)"
    else:
        day_wh, src_ = (outs[len(outs) // 2] if outs else 0.0), f"z výstupu ({len(outs)} dní) – málo dní bez nabíjení"
    c = (data.get("rv_cap") or {}).get(k6) or {}
    ses = [x for x in (c.get("chg") or {}).get("ses") or [] if x.get("t1", 0) > x.get("t0", 0) and x.get("wh")]
    ws = sorted(x["wh"] / ((x["t1"] - x["t0"]) / 3600) for x in ses)
    chg_w = ws[len(ws) // 2] if ws else 200.0
    per100 = (c.get("chg") or {}).get("per100") or wh100 / 0.9

    sun_, soc0_ = {}, soc

    def dark(t):
        d = datetime.fromtimestamp(t, TZ).date()
        if d not in sun_:
            sun_[d] = sun_times(cfg["sirka"], cfg["delka"], d)
        r_, z_ = sun_[d]
        return not (r_ and z_ and r_.timestamp() <= t < z_.timestamp())
    lit = [ST_[i] == "h" and dark(T_[i]) for i in range(len(T_))]
    # na kolik kroků za den se odběr rozloží: tma, kdy nespím (aspoň 6 = 1 h). 7.14 (Petr 30. 12.: „když jsem pryč, malá nebere nic“):
    # i čas pryč se počítá do dělení – dřív se celý denní odběr nacpal do zbylých hodin doma (16 W místo ~10 W)
    days_ = max(1.0, (T_[-1] - T_[0]) / 86400)
    per_step = day_wh / max(6.0, sum(1 for i in range(len(T_)) if ST_[i] != "s" and dark(T_[i])) / days_) if day_wh else 0.0
    S, W = [], []
    for i in range(len(T_)):
        w = per_step * 6 if lit[i] else 0.0
        soc -= w / 6 / wh100 * 100
        if G_[i] and soc < 99:
            soc = min(100.0, soc + chg_w / 6 / max(1.0, per100) * 100)
        soc = max(0.0, soc)
        S.append(round(soc, 1))
        W.append(round(w))
    if not tise:
        print(f"Malá River v plánu: {sm.get('name')} teď {sm.get('soc')} %, obvykle ~{day_wh:.0f} Wh za den {src_}, "
              f"svítí ~{sum(lit) / days_ / 6:.1f} h za den po ~{per_step * 6:.0f} W, za 24 h ~{S[-1]:.0f} %")
    return {"k": k6, "name": sm.get("name") or "malá", "soc": S, "w": W, "soc0": soc0_}


def gen_windows(t0, t1):
    """Úseky [od, do] v intervalu t0–t1, kdy smí běžet generátor (6:00–22:00, noční klid)."""
    out, d = [], t0.date()
    while True:
        a = max(t0, datetime(d.year, d.month, d.day, 6, 0, tzinfo=TZ))
        b = min(t1, datetime(d.year, d.month, d.day, 22, 0, tzinfo=TZ))
        if a < b:
            out.append((a, b))
        d += timedelta(days=1)
        if datetime(d.year, d.month, d.day, tzinfo=TZ) >= t1:
            return out


def river_usage(data, now, days=30):
    """5.203 (Petr): kolik která velká River za posledních `days` dní dodala (Wh výstupu podle EcoFlow) – méně používaná
    má přednost, ať se opotřebovávají rovnoměrně."""
    out = {}
    d0 = (now - timedelta(days=days)).strftime("%Y-%m-%d")
    for k, day in (data.get("days") or {}).items():
        if k < d0:
            continue
        for k6, e in (day.get("rv") or {}).items():
            out[k6] = out.get(k6, 0.0) + (e.get("o") or 0)
    return out


def pick_river(RV, use, min_soc=50):
    """Kterou River doporučit: 5.217 (Petr) načatou – mezi těmi s aspoň min_soc % tu prázdnější (plnější zůstane na noc /
    odjezd); jinak tu nejplnější. Když plán podle okna generátoru River vybral, platí ta z plánu."""
    ok = [k for k, v in RV.items() if v["soc"] >= min_soc]
    if ok:
        return min(ok, key=lambda k: (round(RV[k]["soc"] / 5), use.get(k, 0.0)))   # 5.218: při rovnosti méně používaná
    return max(RV, key=lambda k: RV[k]["soc"]) if RV else None


def wp_now(data, now):
    """5.215: co teď říká plán podle okna generátoru (jen když vyšel a je čerstvý): zdroj teď a příští přepnutí."""
    W = data.get("wplan")
    if not W or not W.get("ok") or now.timestamp() - W.get("t", 0) > 900 or not W.get("segs"):
        return None
    sg = W["segs"]
    nxt = next((g for g in sg[1:] if g["src"] != sg[0]["src"]), None)
    return {"cur": sg[0]["src"], "cur_name": sg[0]["name"], "nxt": nxt}


def rv_short(n):
    """„ŽLUT. VELKÁ ECFLW new“ → „ŽLUT“ (jako web)."""
    x = pn_(n)
    return (x.split() or [x])[0].rstrip(".") if x else ""


TODO_RV = {}                                          # 6.381: jména River → konec SN (pro „to“ u rad; plní window_plan)
TODO_RVN = {}                                         # 6.500: konec SN → krátké jméno („ČERV“)


NO_WHY_ = ("podle plánu", "odhad podle plánu", "plán s tím počítá", "podle odhadu plánu na další dny")   # 6.514: nejsou důvod


def plain_cz(t):
    """6.506 (Petr 24. 12.: „zkratky, šipky, vlnovky – co znamená co? má to být návod“): text rady bez značek – „~“ = asi,
    „→“ = potom, „×“ = krát, „·“ = nová věta"""
    import re as _re
    t = str(t or "")
    t = _re.sub(r"~\s*", "asi ", t)
    t = t.replace(" → ", ", potom ").replace("→", ", potom ").replace(" · ", ". ").replace("≈", "asi ")
    t = _re.sub(r"(\d)\s*×", r"\1krát", t)
    t = t.replace(" / ", " nebo ").replace("do asi ", "asi do ").replace("v asi ", "asi v ")
    return _re.sub(r"\s{2,}", " ", t).strip()


EST_HOLD_PCT = 5          # 6.528 (Petr 26. 12.: „ano, nasaď“): rada „nabij“ z odhadu zmizí, až když vychází o tolik % nad rezervou (15 → 20 %)


def sol_now(L, ts):
    """6.526: radí se přepnout na solár teď (ne až později)? Pak neplatí „nech chatu na River – dobití do plna“."""
    return any(x.get("act") == "switch" and x.get("to") == "s" and (x.get("at") or 0) <= ts + 300 for x in L)


def adv_split(t):
    """6.506 (Petr 24. 12.: „vždy: 1. co udělat v tu dobu, 2. důvod nebo důsledky – vždy tahle struktura“): rada = „co – proč“
    (první „ – “ v textu rady). Vrací (co, proč) jako věty bez značek."""
    t = plain_cz(t)
    i = t.find(" – ")
    co, pr = (t[:i], t[i + 3:]) if i >= 0 else (t, "")
    fix = lambda x: (x[:1].upper() + x[1:]).rstrip(" .") + ("" if x.rstrip().endswith(("?", "!")) else ".") if x.strip() else ""
    return fix(co), fix(pr)


def todo_sup_tx(t):
    """6.500 (dřív supTx v aplikaci): text rady pro superstránku – bez „– podle plánu“, „(do 05:30)“ → „do 05:30“, ostatní závorky pryč."""
    import re as _re
    t = _re.sub(r"<br\s*/?>", " · ", str(t or ""))
    t = _re.sub(r"<[^>]+>", "", t)
    t = _re.sub(r"\s*[–-]\s*(odhad\s+)?podle plánu", "", t)
    t = _re.sub(r"\(\s*(do\s[^)]*)\)", r"\1", t)
    t = _re.sub(r"\s*\([^)]*\)", "", t)
    t = _re.sub(r"\s{2,}", " ", t).strip()
    return t[:1].upper() + t[1:]


def lv_rules(cfg):
    """6.514 (Petr 25. 12.: „udělej B a C, hned a najednou“; „kde je to potřeba, může být jedno rozhodovací místo
    v Raspberry“): JEDINÉ místo hranic „pozor / problém“ pro aplikaci. Hodnoty beze změny proti dřívějšímu stavu
    v aplikaci (audit 23. 12., body B10–B22). Hlídač podle nich rozhoduje v levels(); Raspberry dostane tutéž
    tabulku v rozvrhu (sched.rules) pro živá data. Dvojí hranice (Flip, router, data, spotřeba) zatím obě – rozhodne Petr."""
    g = lambda k, dv: float(cfg.get(k) if cfg.get(k) not in (None, "") else dv)
    return {"th_old_s": 1800, "room_cold_C": 3.0, "bat_frost_C": 0.0, "fridge_C": g("lednice_max_C", 8),
            "fridge_crit_C": g("lednice_kriticka_C", 11), "fridge_duty_x": 1.4, "fridge_duty_min": 40, "fridge_on_W": 20,
            "flip_crit": 20, "flip_warn": 50, "flip_min": g("flip_min_pct", 30), "flip_hot_C": 42, "flip_warm_C": g("flip_teplota_max_C", 40),
            "router_crit": 25, "router_warn": 40, "router_tile_warn": 30,
            "data_crit_MB": 500, "data_warn_MB": 1000, "data_sup_crit_MB": 200,
            "rv_crit": 15, "sol_crit": 30, "sol_warn": 50,
            "fuel_warn": 20, "fuel_show": 30, "fuel_show_h": 12,
            "use_x_tile": 1.5, "use_x_sup": 1.3, "use_dwh": 150,
            "reg_old_s": 1800, "pi_old_s": 1500, "pi_old_long_s": 3600, "pi_old_hdr_s": 2400, "plug_old_s": 480,
            "pi_mem_crit": 60, "pi_mem_warn": 120, "pi_hot_C": 80, "pi_warm_C": g("pi_teplota_max", 75), "pi_sig_warn": -70, "pi_sig_good": -60,
            "full_days": g("plne_nabiti_dni", 14), "pv_day_W": 20, "rv_in_W": 20, "rv_idle_W": 2, "gen_run_W": 5, "flow_W": 3, "cool_err_C": 0.4}


PROB_KAM = {  # upozornění → karta aplikace (a záložka), kde je k němu víc
    "bat_low": "bat|bt_tab:now", "inv_al": "bat|bt_tab:now", "inv_riv": "bat|bt_tab:now", "frost": "bat|bt_tab:now", "gen_off": "gen|gn_tab:start",
    "wp_none": "river|rv_tab:now", "wp_fail": "river|rv_tab:now", "rsol_idle": "river|rv_tab:now", "pi_ticho": "sys", "reg": "sys", "gw": "sys", "wifi": "sys",
    "plugs": "sys", "lights": "sys", "cloud": "sys", "victron": "sys", "flip_low": "flip", "flip_hot": "flip", "router": "flip", "data_sup": "flip|df_tab:wifi", "data": "flip|df_tab:wifi", "data_dev": "flip|df_tab:wifi",
    "fridge": "fridge", "fridge_vyp": "fridge", "wire": "wire", "pv": "pan", "fuse": "pan", "room_cold": "temps", "th_deaf": "temps"}
PROB_ON = ("reg", "gw", "wifi", "plugs", "lights", "cloud", "victron", "router")   # + pi_*: patří do dlaždice „Chata online“


def problemy(data, st, now, cfg):
    """7.02 (Petr 29. 12.: „lednice není vidět není na superstránce – jak to?“; „všechno z jednoho zdroje – nikde si samo nic nevypočítává,
    nerozhoduje“): JEDINÝ seznam toho, co není v pořádku – data["prob"]. Superstránka, pruh „K řešení“, dlaždice Systém, Chata online,
    Chata i Raspberry ho jen ukážou. Je v něm každé běžící upozornění (st["al"], stejný text jako ve zprávě) a verdikty, ke kterým se
    zpráva neposílá (levels, hlášení Raspberry). Pole:
      lvl crit / warn · txt, proc = nadpis a text zprávy · tile, tab = karta · t0 od kdy · ack = „Řeším“
      rada = už je na superstránce jako rada (neopakovat) · on = patří do „Chata online“ · m = drobnost jen do dlaždice."""
    ts, P, L = now.timestamp(), [], data.get("lv") or {}

    def add(k, lvl, txt, proc="", **kw):
        kam, _, tab = (PROB_KAM.get(k) or ("flip|df_tab:pi" if k.startswith("pi_") else "gen|gn_tab:start" if k.startswith("todo_c")
                                           else "river|rv_tab:now" if k.startswith(("rv_", "todo_")) else "alerts")).partition("|")
        x = {"k": k, "lvl": lvl, "txt": txt, "proc": proc, "tile": kam, **{a: b for a, b in kw.items() if b}}
        if tab:
            x["tab"] = tab
        if k in PROB_ON or (k.startswith("pi_") and k != "pi_ticho"):
            x["on"] = 1
        P.append(x)

    al = st.get("al") or {}
    for k, e in al.items():
        add(k, "warn" if e.get("ack") else "crit", str(e.get("title") or k), str(e.get("msg") or ""), t0=e.get("t0"), ack=bool(e.get("ack")),
            rada=k.startswith(("todo_", "rv_")) or k in ("pi_ticho", "wp_none"))
    lv = lambda k: (L.get(k) or ["ok", ""])
    if lv("room_cold")[0] == "crit" and away_bounds(now)[0]:
        add("room_cold", "crit", lv("room_cold")[1])
    if lv("data_sup")[0] == "crit" and "data" not in al:
        add("data_sup", "crit", lv("data_sup")[1])
    if lv("th_deaf")[0] == "warn":
        n = int(lv("th_deaf")[1] or 0)
        add("th_deaf", "warn", f"{n} {'teploměr neslyší' if n == 1 else 'teploměry neslyší' if n < 5 else 'teploměrů neslyší'}")
    if lv("router_b")[0] == "crit" and "router" not in al:
        add("router", "crit", f"Router {(((data.get('inverter') or {}).get('rt') or {}).get('b') or 0):.0f} %")
    # Raspberry – co samo hlásí (podpětí, přehřátí a ticho mají vlastní upozornění výš)
    pi = data.get("pi") or {}
    if pi and "pi_down" not in al:
        if lv("pi_temp")[0] in ("warn", "crit") and "pi_hot" not in al:
            add("pi_temp", lv("pi_temp")[0], "Raspberry se přehřívá" if lv("pi_temp")[0] == "crit" else "Raspberry je moc teplé", m=int(lv("pi_temp")[0] == "warn"))
        if lv("pi_sig")[0] == "warn":
            add("pi_sig", "warn", "Raspberry má slabý signál Wi‑Fi", m=1)
        if pi.get("miss"):
            add("pi_miss", "warn", "Raspberry něco chybí (viz Technické údaje)", m=1)
        b_ = next((x for x in reversed(data.get("pi_ev") or []) if str(x[1]) == "ble" and x[2] is not None), None)
        if b_ and b_[2] == 0:
            add("pi_ble", "warn", "Bluetooth Raspberry něco neslyší", m=1)
        thr = next((x["thr"] for x in reversed(data.get("pi_pkts") or []) if isinstance(x, dict) and x.get("thr") is not None), 0)
        if thr & 0x10000 and not thr & 1:
            add("pi_volt0", "warn", "Raspberry mělo od startu podpětí", m=1)
    if (st.get("err_n") or 0) >= 3:
        add("cloud", "crit", "Údaje regulátoru z internetu nejdou přečíst", m=1)
    inv = data.get("inverter") or {}
    if inv.get("t") and ts - inv["t"] < 1800 and inv.get("v") is None and (data.get("cabin") or {}).get("cs") == "s":
        add("victron", "warn", "Měnič (Victron) neposílá údaje", m=1)
    P.sort(key=lambda x: (x["lvl"] != "crit", -(x.get("t0") or 0)))
    data["prob"] = P
    data.pop("alarms", None)
    sup = (data.get("todo") or {}).get("sup")
    if sup is not None:                                    # superstránka: rady + všechno ostatní, co platí
        sup["rows"] = [y for y in sup.get("rows") or [] if not y.get("k")] + \
            [{"k": x["k"], "lvl": x["lvl"], "txt": x["txt"], "proc": x["proc"], "tile": x["tile"], "act": None} for x in P if not x.get("rada") and not x.get("m")]
    print("Problémy (jeden seznam): " + (" | ".join(f"{x['txt']}{' (rada)' if x.get('rada') else ' (jen dlaždice)' if x.get('m') else ''}" for x in P) or "nic"))


def levels(data, now, cfg):
    """6.514: verdikty „ok / warn / crit / none“ pro aplikaci – data["lv"] = {klíč: [úroveň, text]}. Aplikace je jen zobrazí."""
    R = lv_rules(cfg)
    ts = now.timestamp()
    L = {}
    inv = data.get("inverter") or {}
    th = inv.get("th") or []
    frN, btN = cfg.get("teplomer_lednice"), cfg.get("teplomer_baterie")
    outN = cfg.get("chladnuti_venku_teplomer") or "OUTDOOR"
    deaf = 0
    for x in th:
        nodata = x.get("t") is None and x.get("h") is None
        old = bool(x.get("tm") and ts - x["tm"] > R["th_old_s"])
        if nodata or old or x.get("t") is None:
            deaf += 1
            L["th:" + x["n"]] = ["none", "teď neslyší" if old else "bez dat"]
        elif x["n"] == frN:
            L["th:" + x["n"]] = ["crit", f"v lednici {fmt(x['t'], 1)} °C"] if x["t"] > R["fridge_C"] else ["ok", ""]
            L["fridge_crit"] = ["crit" if x["t"] > R["fridge_crit_C"] else "ok", ""]
        elif x["n"] == btN:
            L["th:" + x["n"]] = ["warn", f"mráz u baterie ({fmt(x['t'], 1)} °C)"] if x["t"] <= R["bat_frost_C"] else ["ok", ""]
        else:
            L["th:" + x["n"]] = ["ok", ""]
    L["th_deaf"] = ["warn" if deaf else "ok", f"{deaf}"]
    room = (data.get("cool") or {}).get("room")
    rx = next((x for x in th if x["n"] == room), None) or next((x for x in th if x["n"] not in (outN, frN, btN)), None)
    if rx and rx.get("t") is not None and not (rx.get("tm") and ts - rx["tm"] > R["th_old_s"]):
        L["room_cold"] = ["crit", f"V chatě jen {fmt(rx['t'], 1)} °C – hrozí mráz"] if rx["t"] < R["room_cold_C"] else ["ok", ""]
    # lednice – kompresor za 24 h proti 7 dnům
    fid = str(cfg.get("zasuvka_lednice") or "4")
    def duty_(h_):
        s_ = [p["tp"][fid] for p in data.get("points") or [] if p["t"] >= ts - h_ * 3600 and (p.get("tp") or {}).get(fid) is not None]
        return round(sum(1 for w in s_ if w > R["fridge_on_W"]) / len(s_) * 100) if s_ else None
    d1_, d7_ = duty_(24), duty_(168)
    if d1_ is not None:
        L["fridge_duty"] = ["warn", f"kompresor běžel {d1_} % času (obvykle {d7_} %)"] \
            if d7_ and d1_ > d7_ * R["fridge_duty_x"] and d1_ > R["fridge_duty_min"] else ["ok", f"{d1_}"]
    # Flip
    ph = inv.get("ph") or {}
    if ph.get("b") is not None:
        L["flip_b"] = ["crit", f"Flip {ph['b']:.0f} %"] if ph["b"] <= R["flip_crit"] else \
            ["warn", f"Flip {ph['b']:.0f} %"] if ph["b"] <= R["flip_warn"] and not ph.get("c") else ["ok", ""]
    if ph.get("t") is not None:
        L["flip_t"] = ["crit", f"Flip {ph['t']:.0f} °C"] if ph["t"] >= R["flip_hot_C"] else \
            ["warn", f"Flip {ph['t']:.0f} °C"] if ph["t"] >= R["flip_warm_C"] else ["ok", ""]
    # Flip – přehled (pod 15 % problém, pod flip_min pozor), dlaždice (≤ 20 % nebo horký nebo router < 25 % = problém)
    if ph.get("b") is not None:
        L["flip_ov_b"] = ["crit", f"Flip skoro vybitý ({ph['b']:.0f} %)"] if ph["b"] < 15 else \
            ["warn", f"Flip pod {R['flip_min']:.0f} %"] if ph["b"] < R["flip_min"] and not ph.get("c") else ["ok", ""]
        L["flip_ov_tile"] = ["crit" if ph["b"] < 15 else "warn" if ph["b"] < R["flip_min"] else "ok", ""]
    age_ = ts - (inv.get("t") or 0)
    rt0_ = inv.get("rt") or {}
    ff_ = data.get("flip_fc") or {}
    fc_ = inv.get("fc") if inv.get("fc") and not inv["fc"].get("miss") else None
    hot_ = ph.get("t") is not None and ph["t"] >= R["flip_warm_C"]
    rlow_ = rt0_.get("b") is not None and rt0_["b"] < R["router_tile_warn"]
    L["flip_tile"] = ["warn" if age_ > R["th_old_s"] else "crit" if hot_ or (ph.get("b") is not None and ph["b"] <= R["flip_crit"])
                      or (rt0_.get("b") is not None and rt0_["b"] < R["router_crit"]) else
                      "warn" if (not ph.get("c") and not fc_ and ff_.get("t15") and ff_["t15"] - ts < 12 * 3600) or rlow_ else "ok", ""]
    # router
    rt = inv.get("rt") or {}
    if rt.get("b") is not None:
        L["router"] = ["crit", f"Router skoro vybitý ({rt['b']:.0f} %)"] if rt["b"] < R["router_crit"] else \
            ["warn", f"Router má jen {rt['b']:.0f} %"] if rt["b"] < R["router_warn"] and not rt.get("c") else ["ok", ""]
        L["router_tile"] = ["warn", ""] if rt["b"] < R["router_tile_warn"] else ["ok", ""]
        L["router_b"] = ["crit" if rt["b"] < R["router_crit"] else "warn" if rt["b"] < R["router_warn"] else "ok", ""]
    # data
    Q = data.get("dq")
    if Q and Q.get("rem") is not None:
        L["data"] = ["crit", ""] if Q["rem"] < R["data_crit_MB"] else ["warn", ""] if Q["rem"] < R["data_warn_MB"] else ["ok", ""]
        L["data_sup"] = ["crit", f"Dat zbývá jen {max(0, Q['rem']):.0f} MB"] if Q["rem"] < R["data_sup_crit_MB"] else ["ok", ""]
    # River
    for r in data.get("rivers") or []:
        if r.get("soc") is not None and r.get("sn"):
            L["rv:" + str(r["sn"])[-6:]] = ["crit", ""] if r["soc"] <= R["rv_crit"] else ["ok", ""]
    # solární baterie (#)
    hq = data.get("hq") or {}
    if hq.get("pct") is not None:
        L["sol"] = ["crit", ""] if hq["pct"] < R["sol_crit"] else ["warn", ""] if hq["pct"] < R["sol_warn"] else ["ok", ""]
        L["sol_setrna"] = ["crit", ""] if hq["pct"] < R["sol_crit"] else \
            ["warn", ""] if hq["pct"] < float(cfg.get("baterie_setrna_pct") or 50) else ["ok", ""]
    # generátor – palivo
    gt = data.get("gen_tank_est") or {}
    if gt.get("pct") is not None:
        L["fuel"] = ["warn", f"benzín {gt['pct']:.0f} %"] if gt["pct"] < R["fuel_warn"] else ["ok", ""]

    lt_ = ((data.get("wplan") or {}).get("need") or {}).get("latest")
    L["fuel_show"] = ["show", ""] if (gt.get("pct") is not None and gt["pct"] < R["fuel_show"]) or \
        (lt_ and lt_ - ts < R["fuel_show_h"] * 3600) else ["hide", ""]
    # spotřeba dnes proti obvyklé (dvě hranice: dlaždice 1,5×, přehled 1,3×)
    cc = data.get("cons_cmp") or {}
    if cc.get("typ_wh") and cc.get("now_wh") is not None:
        dw_ = cc["now_wh"] - cc["typ_wh"]
        L["use_tile"] = ["warn", ""] if cc["now_wh"] > cc["typ_wh"] * R["use_x_tile"] and dw_ > R["use_dwh"] else ["ok", ""]
        L["use_sup"] = ["warn", ""] if cc["now_wh"] > cc["typ_wh"] * R["use_x_sup"] and dw_ >= R["use_dwh"] else ["ok", ""]
        L["use_hi"] = ["warn" if cc["now_wh"] > cc["typ_wh"] * R["use_x_sup"] else "ok", ""]
    # dny bez plného nabití
    lf = data.get("last_full")
    if lf:
        dd_ = (ts - lf) / 86400
        L["full"] = ["warn", f"baterie {int(dd_)} dní bez plného nabití"] if dd_ >= R["full_days"] else ["ok", f"{int(dd_)}"]
    # B19 „mlčí“ (Raspberry, regulátor, zásuvka) počítá aplikace proti času teď (hlídač to nevidí, když sám neběží) – hranice
    # ale jen z této tabulky (data["rules"])
    # Raspberry – teplota a signál z posledního hlášení (živě rozhoduje Raspberry samo podle týchž pravidel – pi_levels)
    P_ = data.get("pi") or {}
    sg_ = next((z.get("sig") for z in reversed(data.get("wdq") or []) if z.get("sig") is not None and z.get("t", 0) >= ts - 7200), None)
    if P_.get("temp") is not None:
        L["pi_temp"] = ["crit" if P_["temp"] >= R["pi_hot_C"] else "warn" if P_["temp"] >= R["pi_warm_C"] else "ok", ""]
    if sg_ is not None:
        L["pi_sig"] = ["warn" if sg_ < R["pi_sig_warn"] else "ok", "dobrý" if sg_ >= R["pi_sig_good"] else "slušný" if sg_ >= R["pi_sig_warn"] else "slabý"]
    # je den? (C23) – podle slunce z hlídače
    sun_ = data.get("sun")
    L["day"] = ["day" if sun_ and sun_[0] <= ts < sun_[1] else "night", ""]
    data["lv"] = L
    data["rules"] = R
    print("Verdikty pro aplikaci: " + ", ".join(f"{k} {v[0]}" for k, v in L.items() if v[0] not in ("ok", "day", "night", "hide")) or "vše ok")


def view_tiles(data, now, cfg):
    """6.501 (Petr 23. 12., audit skupina A: „hlídač dá hotové, aplikace jen ukáže“): dlaždice superstránky, které dřív skládala
    aplikace sama. data["view"][klíč] = {v, lvl, txt} (lvl: ok / warn / crit / "" = bez barvy).
    na_noc (A3, dřív superHtml): večer – 3 h před spaním, když nejsi pryč – na kterou River jít spát a jestli to do rána vydrží.
      Pravidla stejná jako v aplikaci: rada přepnout na River (z „Co teď“ / „Později“, do spaní + 10 min) → „→ ŽLUT“ (pozor);
      chata na River → vydrží do rána podle výdrže River (ok_m); chata na soláru → výhled do rána (sol_out.night), a když
      by nevydržel, ale plán včas přepne (covered) → „Plán přepne“ bez barvy. Jindy None (aplikace ukáže „Dnes“)."""
    ts = now.timestamp()
    V = {}
    H_ = data.get("heat") or {}
    bed = H_.get("bed")
    away_ = any(a[0] <= ts < a[1] for a in (data.get("away") or []))
    if bed and bed > ts and bed - ts <= 3 * 3600 and not away_:
        hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
        rs = data.get("river_sup") if ts - (data.get("rivers_t") or 0) < 3600 else None
        M = rs if rs and rs.get("soc") is not None and rs.get("soc_m") is not None and rs.get("t_m") else None
        T_ = data.get("todo") or {}
        swx = next((y for y in (T_.get("list") or []) + (T_.get("later") or [])
                    if y.get("act") == "switch" and y.get("to") and y["to"] != "s"), None)
        sw = None
        if swx and (not swx.get("at") or swx["at"] <= bed + 600):
            # 6.509 (Petr 24. 12.: dlaždice „na ČERV“, plán přitom chtěl ve 22:00 ČERV a o půlnoci ŽLUT; „jak se cokoli může lišit,
            # když všechno bere informace z centrálního rozhodnutí – musí to poslouchat hlavní plán“): River na spaní z průběhu
            # plánu (wtl) v okamžiku spaní, ne první rada na přepnutí
            W_ = data.get("wtl") or {}
            k_ = next((i for i, t_ in enumerate(W_.get("t") or []) if t_ >= bed), None)
            sb_ = (W_.get("src") or [])[k_] if k_ is not None and k_ < len(W_.get("src") or []) else None
            sw = (TODO_RVN.get(str(sb_)) or str(sb_)) if sb_ and sb_ != "s" else None
        SO = data.get("sol_out") if not rs else None
        SO = SO if SO and ts - (SO.get("t") or 0) <= 1800 else None
        sn = SO.get("night") if SO else None
        nm = lambda n: pn_(n)
        mor_ok = M and M.get("ok_m") is not False
        if sw:
            V["na_noc"] = {"v": f"na {sw}", "lvl": "warn", "txt": f"před spaním ({hm(bed)}) přepni chatu na tuhle River"}
        elif M:
            V["na_noc"] = {"v": "Vydrží" if mor_ok else "Nevydrží", "lvl": "ok" if mor_ok else "crit",
                           "txt": f"{nm(rs['name'])} – ráno zbude ~{max(0, round(M['soc_m']))} %" if mor_ok else "do rána nevydrží"}
        elif rs:
            V["na_noc"] = {"v": nm(rs.get("name")), "lvl": "", "txt": f"spaní {hm(bed)}"}
        elif sn is True:
            V["na_noc"] = {"v": "Vydrží", "lvl": "ok", "txt": "solár do rána vydrží"}
        elif sn is False:
            cov = bool(SO.get("covered"))
            V["na_noc"] = {"v": "Plán přepne" if cov else "Nevydrží", "lvl": "" if cov else "crit",
                           "txt": "solár by nevydržel – plán včas přepne na River" if cov else "solár do rána nevydrží"}
        else:
            V["na_noc"] = {"v": "ze soláru", "lvl": "", "txt": f"spaní {hm(bed)}"}
    # noc (A4, dřív tileNight v aplikaci): vydrží solár do rána – který odhad platí a barva; rada jen z plánu (aplikace ukáže radu
    # z „Co teď“, sama žádnou nevymýšlí). k: off / crit (noc běží, vypne / pod kritickým napětím) · ok_v (noc běží, vydrží) ·
    # river (chata na River) · nok_day / ok_day (přes den z výhledu dne) · vf (předpověď počasí na víc dní) · na
    try:
        f = data.get("forecast") or {}
        riv_ = bool((data.get("cabin") or {}).get("riv"))
        r_, z_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
        pre_ = bool(r_ and ts < r_.timestamp())
        mor = f["until"] if f.get("until") and ts < f["until"] else (ts if pre_ else ts + 86400)
        N = {"mor": int(mor)}
        if f.get("until") and ts < f["until"] and not (f.get("riv") or riv_):
            if f.get("t_off"):
                N.update(k="off", cls="bad", t=f["t_off"])
            elif f.get("t_crit"):
                N.update(k="crit", cls="bad", t=f["t_crit"])
            else:
                N.update(k="ok_v", cls="ok", mv=f.get("v_until"), corr=f.get("corr"))
        elif data.get("river_sup"):
            N.update(k="river", cls="ok")
        else:
            F = data.get("day_fc") or {}
            dk = datetime.fromtimestamp(mor - 86400, TZ).strftime("%Y-%m-%d")
            ol = ((data.get("wxo") or {}).get("ol") or {}).get("days") or []
            r0 = next((x for x in ol if x.get("d") == dk), None)
            if F and ts - (F.get("t") or 0) <= 1800 and F.get("src") != "river" and F.get("night_ok") is not None:
                if not F["night_ok"]:
                    N.update(k="nok_day", cls="bad", t=F.get("t_empty_n"))
                else:
                    pc = round(F["alarm"] + F["lvl_end"] / F["cap"] * 100) if F.get("cap") and F.get("lvl_end") is not None and F.get("alarm") is not None else None
                    N.update(k="ok_day", cls="ok", mv=(r0 or {}).get("mv"), pct=pc)
            elif r0 and r0.get("mv") is not None:
                mv = r0["mv"]
                N.update(k="vf", mv=mv, cls="bad" if mv < float(cfg.get("baterie_kriticka_V") or 12.0)
                         else "warn" if mv < float(cfg.get("baterie_slabne_V") or 12.2) else "ok")
            else:
                N.update(k="na", cls="na")
        V["noc"] = N
    except Exception as e_:
        print("Dlaždice noc – chyba:", e_)
    # plan (A6, dřív tilePlan v aplikaci): dlaždice „Jsem pryč a spím“ – barva a jeden řádek. Pořadí stejné jako dřív v aplikaci:
    # rada „před odjezdem zapoj nabíjení River ze soláru“ (z „Co teď“) → plán okna nevychází (nabij / omez) → šetříme solár na
    # dlouhý odjezd → za 2–7 dní úsek, kterému žádná River nestačí → pořadí zdrojů z plánu → čím pojede odjezd
    try:
        hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
        WDN_ = ["po", "út", "st", "čt", "pá", "so", "ne"]
        wd = lambda t: (lambda x: f"{WDN_[x.weekday()]} {x.day}. {x.month}.")(datetime.fromtimestamp(t, TZ))
        nxt = next((x for x in (data.get("away") or []) if x[1] > ts), None)
        if not nxt:
            V["plan"] = {"cls": "na", "a": "Doplň plán na týden"}
        else:
            WP = data.get("wplan") if data.get("wplan") and ts - (data["wplan"].get("t") or 0) < 3600 else None
            A7_ = data.get("away7") or {}
            A7 = next((e for e in (A7_.get("blk") or []) if e.get("nic") and e.get("b", 0) > ts), None) if ts - (A7_.get("t") or 0) < 6 * 3600 else None
            SV = data.get("sol_save") if (data.get("sol_save") or {}).get("dep", 0) > ts else None
            away_ = nxt[0] <= ts
            SU = data.get("away_sur") if not away_ and data.get("away_sur") and ts - (data["away_sur"].get("t") or 0) < 3600 \
                and data["away_sur"].get("dep") == nxt[0] else None
            adv_ = ((data.get("todo") or {}).get("list") or []) + ((data.get("todo") or {}).get("later") or [])
            su_t = next((y["txt"] for y in adv_
                         if y.get("k") == "prebytek"), None) if SU else None
            seq = lambda W: ", ".join(f"{'teď' if i == 0 and g['a'] <= W['t'] + 600 else 'od ' + hm(g['a'])} {rv_short(g.get('name')) or g.get('name')}"
                                      for i, g in enumerate(W.get("segs") or []))
            if su_t:
                a_ = todo_sup_tx(su_t)
            elif WP and not WP.get("ok"):                 # 6.546: text jen z rady (dřív si dlaždice skládala vlastní)
                ch_ = next((y for y in adv_ if y.get("act") == "charge"), None)
                a_ = todo_sup_tx(ch_["txt"]) if ch_ else "nevydrží – omez spotřebu"
                act_p = "charge" if ch_ else None
            elif SV:
                a_ = todo_sup_tx(next((y["txt"] for y in adv_ if "šetříme solár" in str(y.get("txt"))), ""))     # 6.547: text jen z rady
            elif A7:
                a_ = f"⚠ {wd(A7['a'])} {hm(A7['a'])}–{hm(A7['b'])}: plně nabitá River nevydrží"
            elif WP:
                a_ = seq(WP)
            else:
                a_ = ""
            cls = ("warn" if A7 else "ok") if WP and WP.get("ok") else "warn" if WP and WP.get("need") else "bad" if WP else "warn" if A7 else "ok"
            V["plan"] = {"cls": cls, "a": a_}
            if WP and not WP.get("ok") and not su_t and act_p:
                V["plan"]["act"] = act_p
    except Exception as e_:
        print("Dlaždice plán – chyba:", e_)
    # acts (A9, dřív planFrames v aplikaci): rady v přehrávání plánu – v kterém kroku průběhu se ukážou. Pravidla stejná jako dřív:
    # kroky přepnutí z řetězu (plan chain) – když padnou mimo domov (spaní / pryč), poslední chvíle doma; plán nevychází →
    # upozornění v prvním kroku; nabíjení z generátoru v prvním kroku nabíjení (jinak „nabij na N %“ nejpozději); zatopení,
    # „ve 0:00 mít X °C“ a hrnec v nejbližším kroku doma. Aplikace jen skryje to, co zrušilo tlačítko (Zatopeno, Hrnec).
    try:
        W_ = data.get("wtl") or {}
        T_, ST_ = W_.get("t") or [], W_.get("st") or []
        acts = []
        if len(T_) >= 2:
            hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
            G_ = [[k for k in (x if isinstance(x, list) else str(x or "").split(",")) if k] for x in (W_.get("g") or [""] * len(T_))]
            est = W_.get("est")
            est_i = lambda i: est is not None and i >= est
            nm = lambda k: "solár" if k == "s" else next((w for w in __import__("re").split(r"[\s.]+", str((W_.get("nm") or {}).get(k) or "River")) if w and w.lower() != "river"), "River")
            first = lambda t: next((i for i, x in enumerate(T_) if x >= t), None)
            add = lambda j, a: acts.append([j, a])
            WP_ = data.get("wplan") or {}
            for c in WP_.get("chain") or []:
                if not c.get("txt"):
                    continue
                j = first((c.get("d") or c.get("a") or 0) - 300)
                if j is None:
                    continue
                while j > 0 and ST_[j] != "h":
                    j -= 1
                if ST_[j] == "h":
                    add(j, {"src": c.get("to"), "txt": "⇄ " + c["txt"]})
            if W_.get("nok"):
                add(0, {"src": None, "kind": "warn", "txt": "⚠ plán nevychází – ukazuju, co se stane"})
            advA_ = ((data.get("todo") or {}).get("list") or []) + ((data.get("todo") or {}).get("later") or [])
            if any(G_):
                for i in range(len(T_)):
                    if not G_[i] or (i > 0 and G_[i - 1]) or ST_[i] != "h":
                        continue
                    # 6.546: text z rady (dřív si přehrávání skládalo vlastní „nabij … do plna“); běžící nabíjení = konec z chg_end
                    ch_ = min((y for y in advA_ if y.get("act") == "charge" and abs((y.get("at") or ts) - T_[i]) <= 1800),
                              key=lambda y: abs((y.get("at") or ts) - T_[i]), default=None)
                    run_ = (data.get("gen_plan") or {}).get("fin") if i == 0 and not (data.get("gen_plan") or {}).get("end") else None
                    add(i, {"src": None, "gen": True, "txt": "⛽ " + (ch_["txt"].split(" – ")[0] if ch_ else
                            f"nabíjí se {' + '.join(nm(k) for k in G_[i])}" + (f" do {hm(run_)}" if run_ else ""))})

            def put(t, a):
                j = first(t)
                if j is None:
                    return
                while j < len(T_) and ST_[j] != "h":
                    j += 1
                if j < len(T_):
                    add(j, a)
            Hh = data.get("heat") or {}
            for x in Hh.get("steps") or []:
                put(max(T_[0], x.get("sh") or x.get("t") or 0), {"kind": "heat", "txt": "🔥 " + __import__("re").sub(r" – podle křivky chladnutí.*$", "", str(x.get("txt") or ""))})
            if Hh.get("bed_adv"):
                put(Hh["bed_adv"].get("sh") or 0, {"kind": "temp", "txt": "🛏️ " + str(Hh["bed_adv"].get("txt") or "")})
            Dr = data.get("dry") or {}
            if Dr.get("adv"):
                if Dr.get("now"):
                    put(max(T_[0], Dr["adv"].get("sh") or 0), {"kind": "dry", "txt": "💧 hrnec na kamna"})
                elif Dr.get("hit"):
                    put(max(T_[0], Dr["adv"].get("sh") or 0), {"kind": "dry", "txt": f"💧 hrnec na kamna ({Dr.get('room') or ''} bude pod {round(Dr.get('min') or 0)} %)"})
            W_["acts"] = acts
    except Exception as e_:
        print("Přehrávání plánu – rady – chyba:", e_)
    for x_ in V.values():                                 # 6.506: bez značek (~ → asi …)
        for f_ in ("txt", "a", "v"):
            if isinstance(x_.get(f_), str):
                x_[f_] = plain_cz(x_[f_])
    data["view"] = V
    for k_, x_ in V.items():
        if "v" not in x_:
            print(f"Dlaždice {k_}: {x_.get('k') or x_.get('a')} ({x_.get('cls')})")
            continue
        print(f"Dlaždice {k_}: {x_['v']} ({x_['lvl'] or '–'}) – {x_['txt']}")


def todo_view(data, now, cfg, now_, later_):
    """6.500 (Petr 23. 12., audit skupina A: „hlídač dá hotové, aplikace jen ukáže“): co z rad ukáže animace (bublina) a superstránka.
    Dřív to aplikace skládala sama (sceneTask / heatTask / superHtml) – bublinu hádala i z textu rady. Pravidla jsou stejná jako
    tam, jen na jednom místě:
    bub – rady k obrázku seřazené (naléhavé, elektřina před topením, teď před „⏰ do“, podle času); elektřina jen jedna –
      první ze „Co teď“ (warn / crit), a když tam žádná není, první „Později“; „dojde“ jen naléhavé a pak jediná;
      topení / hrnec / teplota ze „Co teď“ (teplota jen v noci). Aplikace jen skryje to, co zruší tlačítko (Zatopeno, Hrnec),
      a co má ukázat až později (sh).
    sup – superstránka: naléhavé všechny + jedna nejbližší „pozor“ (bez času = teď); „Později“ jen když teď žádná rada;
      dobíjení do plna jako stálý řádek (fc) – rada „dnes dobití…“ se pak neopakuje."""
    ts = now.timestamp()
    hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    nm = lambda k: TODO_RVN.get(str(k)) or next((v for k_, v in TODO_RVN.items() if str(k_).upper().endswith(str(k).upper())), None)
    elec, bub = None, []
    act_ = [y for y in now_ if y.get("lvl") in ("warn", "crit")]
    for x in act_ + ([] if act_ else later_[:1]):
        a, to = x.get("act"), x.get("to")
        if a in (None, "heat", "dry", "temp", "info", "full"):
            continue
        rn = nm(to) if to and to not in ("s", "all") else None
        it = None
        if a == "dojde":
            if x.get("lvl") != "crit":
                continue
            elec = {"kind": "rv" if rn else "sol", "to": to if rn else None, "lvl": "crit", "act": a,
                    "short": f"⚠ {rn or 'solár'} dojde{' ' + hm(x['ev']) if x.get('ev') else ''}", "_w": 0}
            break
        if a == "switch" and to == "s":
            it = {"kind": "sol", "short": "⇄ zapoj solár"}
        elif a == "switch" and rn:
            it = {"kind": "rv", "short": f"⇄ zapoj {rn}"}
        elif a == "charge":
            it = {"kind": "rv", "short": f"🔋 nabij {rn}"} if rn else {"kind": "gen", "short": "⛽ pusť generátor"}
        elif a == "refuel":
            it = {"kind": "gen", "short": "⛽ dolij benzín"}
        elif a == "limit":
            it = {"kind": "sol", "short": "⚠ omez spotřebu"}
        elif a == "decide":                                   # 6.505: plán sám nerozhodl – volba je na superstránce
            it = {"kind": "sol", "short": "🤔 rozhodni"}
        if not it:
            continue
        it.update({"to": to if it["kind"] == "rv" else None, "lvl": x.get("lvl"), "act": a, "at": x.get("at"), "_w": 0})
        if x.get("run"):
            it["run"] = x["run"]                                # 6.519: další nabíjení – nezmizí, když generátor běží
        if x.get("at") and x["at"] > ts + 300:
            it["short"] = f"⏰ do {hm(x['at'])} " + it["short"].split(" ", 1)[-1]
            it["_w"], it["soon"] = 1, True
        elec = it
        break
    if elec:
        bub.append(elec)
    try:
        r_, z_ = sun_times(cfg["sirka"], cfg["delka"], now.date())
        day_ = bool(r_ and z_ and r_.timestamp() <= ts < z_.timestamp())
    except Exception:
        day_ = False
    for x in now_:
        a = x.get("act")
        if a == "heat":
            it = {"kind": "heat", "lvl": "crit", "short": "🔥 zatop teď"} if x.get("lvl") == "crit" else \
                 {"kind": "heat", "lvl": "warn", "short": f"🔥 zatop do {hm(x['at']) if x.get('at') else '?'}"}
        elif a == "dry":
            it = {"kind": "dry", "lvl": "warn", "short": "💧 hrnec na kamna"}
        elif a == "temp" and not day_:
            it = {"kind": "temp", "lvl": "warn", "short": f"🛏️ {(x.get('co') or adv_split(x.get('txt'))[0]).rstrip('.')}"}   # 6.506: jen co udělat
        else:
            continue
        it.update({"act": a, "at": x.get("at"), "_w": 2})
        if x.get("sh"):
            it["sh"] = x["sh"]
        bub.append(it)
    bub.sort(key=lambda y: (0 if y["lvl"] == "crit" else 1, 0 if y["kind"] in ("sol", "rv", "gen") else 1, y["_w"], y.get("at") or 0))
    for y in bub:
        y.pop("_w", None)
    fp_ = data.get("fullplan") or {}
    fc_ = None
    if fp_.get("cur") and not sol_now(now_, ts):                # 6.526
        n_ = fp_.get("n")
        fc_ = {"co": "🔋 Nech chatu na River.",                # 6.506: co udělat / proč
               "proc": f"Solární baterie se dobíjí do plna – {fp_['cur']}. den{(' z asi ' + str(n_)) if n_ else ''}, trvá do nabití."}
    crit_ = [y for y in now_ if y.get("lvl") == "crit"]
    warn_ = sorted([y for y in now_ if y.get("lvl") == "warn" and not (y.get("act") == "full" and fc_)], key=lambda y: y.get("at") or 0)[:1]
    # 6.506 (Petr 24. 12.: „vždy: co udělat v tu dobu, důvod nebo důsledky“): řádek = co + proč (+ možnosti u „Rozhodni“)
    sx_ = lambda y: (y.get("co"), y.get("proc")) if y.get("co") else adv_split(y["txt"])
    rows = [dict({"lvl": y["lvl"], "txt": sx_(y)[0], "proc": sx_(y)[1],
                  "tile": "river" if y.get("tile") == "rv" else "gen" if y.get("tile") == "gen" else "bat",
                  "act": y.get("act")}, **({"opts": y["opts"]} if y.get("opts") else {}), **({"run": y["run"]} if y.get("run") else {}))   # 6.504: act – „nabij“ zmizí, když generátor běží
            for y in crit_ + warn_]
    # 6.503 (Petr 24. 12.: „ŽLUT je pod 5 % – tohle info má být na superstránce“; „2 ano“): velká River pod tvrdou mezí
    # (river_rezerva_pct, 5 %), která se nenabíjí → stálý řádek
    mez_ = float(cfg.get("river_rezerva_pct") or 5)
    for r in data.get("rivers") or []:
        if r.get("soc") is not None and r["soc"] < mez_ and (r.get("wh") or 768) >= 500 and (r.get("in_w") or 0) < 20 and r.get("online") is not False:
            rows.append({"lvl": "crit", "txt": f"🔋 {rv_short(r.get('name'))} je vybitá – má {r['soc']:.0f} %.",
                         "proc": f"Je pod tvrdou mezí {mez_:.0f} % a nenabíjí se.", "tile": "river"})
    later_t = ("Později: " + sx_(later_[0])[0]) if later_ and not any(y.get("lvl") in ("crit", "warn") for y in now_) else ""
    # 7.20 (Petr 30. a 31. 12.): „Vypnout Raspberry před přepnutím“ na superstránce, když je mezi radami „teď“ přepnutí zdroje
    return bub, {"rows": rows, "later": later_t, "fc": fc_, "vyp": int(any(y.get("act") in ("switch", "decide") for y in now_))}


def todo_act(txt):
    """6.381 (sjednocení rad, PRAVIDLA.md): CO rada chce – jediné místo, kde se to z textu pozná (aplikace, animace
    i hodinky už nic z textu nevyčítají). → (act, to): act = switch / charge / refuel / heat / dry / limit / info,
    to = "s" (solár) / konec SN River / None."""
    import re as _re
    lo = str(txt or "").lower()
    to = None
    m_ = _re.search(r"(?:přepni|přepoj|zapoj|nabij|na)\s+(?:chatu\s+)?(?:na\s+)?(?:river\s+)?([a-zčřžšěýáíéůú]{3,})", lo)
    for nm_, k_ in TODO_RV.items():
        if m_ and m_.group(1)[:4] == nm_[:4]:
            to = k_
    if "solár" in lo and _re.search(r"přepni na solár|zapoj solár|na solár", lo):
        return "switch", "s"
    if _re.search(r"benzín|dolij|natankuj", lo):
        return "refuel", None
    if _re.search(r"\bnabij|nabíjej|pusť generátor|nastartuj", lo):
        return "charge", to or ("all" if "obě" in lo else None)
    if _re.search(r"přepni|přepoj|zapoj|zpátky na", lo):
        return "switch", to
    if _re.search(r"zatop", lo):
        return "heat", None
    if _re.search(r"\bmít \d+(?:[.,]\d+)? ?°c", lo):
        return "temp", None
    if _re.search(r"hrnec", lo):
        return "dry", None
    if _re.search(r"omez", lo):
        return "limit", None
    return "info", None


RULE_CAT = [   # 6.382 (Petr 16. 12., PRAVIDLA.md): kategorie pravidla – 1 bezpečnost, 2 zdraví solární baterie, 3 úspora, 4 pohodlí
    # (funkce, kus textu rady, kategorie) – první shoda platí; při rozporu vyhraje nižší číslo
    ("window_plan", "", 1),             # plán: přepnutí kvůli úspoře volá s cat=3 výslovně
    ("wifi_room", "", 4), ("water_remind", "", 4),
]


def todo_add(data, prio, txt, lvl="warn", tile="sol", at=None, act=None, to=None, cat=None, sh=None, nt=None, ev=None):
    """tile (5.273): která dlaždice radu ukáže – „sol“ = Solární baterie (přepnout zdroj chaty), „rv“ = EcoFlow (nabít River).
    at (6.231, Petr: „rada ZAPOJ ŽLUTÁ teď, ale plán říká až před spaním – protichůdné“): kdy se má rada udělat (epoch);
    web podle toho ukáže „teď“ nebo „⏰ v kolik“ – nemusí čas hledat v textu.
    act / to (6.381): co a na co – když je volající nezná, pozná se jednou tady (todo_act)."""
    x = {"p": prio, "txt": txt, "lvl": lvl, "tile": tile}
    if at:
        x["at"] = int(at)
    if nt:                                              # 6.392: upozornění k radě – pošle ho až build_todo, a jen když rada v seznamu zůstane
        x["_nt"] = nt
    if sh:                                              # 6.390: od kdy radu ukázat v obrázku (bublina); seznamy ji ukazují vždy
        x["sh"] = int(sh)
    if ev:                                              # 6.492: kdy nastane, před čím varování varuje (např. „dojde“) – aplikace
        x["ev"] = int(ev)                               # čas ani zdroj nečte z textu
    a_, t_ = todo_act(txt)
    x["act"], x["to"] = act or a_, to if to is not None else t_
    if not at and x["act"] in ("switch", "charge"):     # 6.383: termín z textu („do 17:00“, „nejpozději v 14:00“, „do půlnoci“)
        import re as _re
        m_ = _re.search(r"(?:do|nejpozději v|začni v|v)\s+(\d{1,2}):(\d{2})", txt)
        hm_ = (int(m_.group(1)), int(m_.group(2))) if m_ else (24, 0) if "do půlnoci" in txt else None
        if hm_:
            n_ = datetime.now(TZ)
            t_ = n_.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(hours=hm_[0], minutes=hm_[1])
            if "zítra" in txt or t_.timestamp() < n_.timestamp() - 3600:
                t_ += timedelta(days=1)
            x["at"] = int(t_.timestamp())
    import sys as _sys
    fn_ = _sys._getframe(1).f_code.co_name
    if cat is None:                                     # 6.382: kategorie z tabulky RULE_CAT podle toho, kdo radí
        cat = next((c for f_, k_, c in RULE_CAT if f_ == fn_ and (not k_ or k_ in txt)), 3)
    x["cat"], x["by"] = cat, fn_
    data.setdefault("todo_x", []).append(x)


def adv_topic(x):
    """6.394 (Petr 16. 12.): rady o stejné věci se navzájem nahrazují – téma rady (zdroj chaty, nabíjení, topení, hrnec, palivo…)."""
    return {"switch": "zdroj", "charge": "nabíjení", "refuel": "palivo", "heat": "topení", "dry": "hrnec", "temp": "teplota", "limit": "odběr", "dojde": "varování"}.get(x.get("act"), "jiné")


def krok_ted(st, topic, k, x, co, proc, ts, doma=True):
    """7.29 (Petr 1. 1. 2027: „takže přesně v 16:10 by mi měla přijít zpráva?“; „ano“): krok z plánu (přepnutí zdroje, start generátoru) se
    oznámí 30 min předem a podruhé v jeho čas – jen když rada pořád platí (= ještě to neudělal). Termín si pamatuje upozornění; když ho
    plán posune o víc než krok (10 min), čeká se na nový. Ne: potvrzené („Řeším“), odložené, ve spánku, pryč, naléhavé (to se opakuje samo)."""
    e, at = (st.get("al") or {}).get(k), x.get("at")
    if not e:
        return False
    if at and at > ts + 600:
        e["at"] = int(at)
        return False
    if not e.get("at"):
        if at and at > ts:
            e["at"] = int(at)
        return False                                       # první zpráva už řekla „teď“
    if e.get("pri") or ts < e["at"] - 30 or e.get("ack") or ts < (e.get("snz") or 0) or not doma or in_quiet(ts):
        return False
    m = re.search(r"\b(přepni|pusť|nabij|nabíjej)\b.*", co.rstrip("."))
    t = "Teď " + re.sub(r"\s+teď$", "", m.group(0)) if m else co.rstrip(".")
    ntfy(topic, f"{'🔋' if x.get('act') == 'charge' else '🔄'} {t}", f"{t}.\n{proc}", 4)
    e["pri"] = int(ts)
    return True


def adv_supersede(st, x, now_ts):
    """Nová rada k téže věci jako dřív poslaná, ale jiná → věta „dřívější rada … už neplatí“ (a zapamatovat novou). Jinak ''.
    6.465 (Petr 20. 12.: „přepni na ŽLUT teď“ + „přepni na ŽLUT už neplatí“ = blbost): rada se porovnává podle toho, CO udělat
    (akce + na co), ne podle textu. Jiná akce → „už neplatí“; stejná akce, jiný čas → „Změnil se čas“ (ohlásí se změna času,
    ne akce); stejná akce i čas, jen jiný text → nic. Čas „teď“ = termín do 5 min (jako v řetězu kroků)."""
    top_, key_ = adv_topic(x), f"{x.get('act')}:{x.get('to')}"
    at_ = x.get("at")
    at_ = None if not at_ or at_ <= now_ts + 300 else int(at_)          # None = teď
    last = st.setdefault("adv_last", {})
    old, note = last.get(top_), ""
    if top_ != "jiné":
        if old and now_ts - old.get("t", 0) < 12 * 3600:
            if ":".join(str(old.get("k")).split(":")[:2]) != key_:      # starší záznam měl v klíči i text
                note = f"\n⟲ Dřívější rada „{old['txt']}“ už neplatí."
            elif old.get("at") != at_:
                was_ = "teď" if not old.get("at") else vmd(old["at"], datetime.fromtimestamp(now_ts, TZ))
                note = f"\n⟲ Změnil se čas (dřív {was_})."
        last[top_] = {"k": key_, "at": at_, "txt": x["txt"][:90], "t": int(now_ts)}
    return note


def fakt(data, k, **v):
    """6.546 (Petr 28. 12.: „vše z jednoho místa, až na dohodnuté výjimky“): výpočet mimo centrum zdroje a nabíjení neradí – jen ohlásí, co
    zjistil; radu z toho udělá rady_centra."""
    data.setdefault("fakta_x", []).append(dict(v, k=k))


def rady_centra(data, st, now, cfg):
    """6.546: JEDINÉ místo rad o zdroji chaty a nabíjení mimo kroky plánu (ty dává plan_card / window_plan / nouze): z ohlášených faktů
    (fakt) a z konce běžícího nabíjení (chg_end)."""
    ts, F = now.timestamp(), data.pop("fakta_x", None) or []
    nt_ = lambda f, ico, tags: {"ico": ico, "prio": 3, "tags": tags, "done": f["done"]} if f.get("done") else None
    od_ = {f["k"] for f in F}
    for f in F:
        k = f["k"]
        if k == "plna_zitra":
            todo_add(data, 3, "zítra nech chatu na River – zítra je dobití solární baterie do plna", "warn", "sol", at=f["at"], cat=2, nt=nt_(f, "🔋", "battery"))
        elif k == "plna_dnes":                              # 6.437; 6.497: act – superstránka ji má jako stálý řádek
            todo_add(data, 2, "nech chatu na River – dnes je dobití solární baterie do plna", "warn", "sol", act="full", cat=2)
        elif k in ("setrime", "setrime_od") and not (k == "setrime" and "setrime_od" in od_):
            d_ = datetime.fromtimestamp(f["dep"], TZ)
            todo_add(data, 2, f"nezapojuj solár – šetříme solár na dlouhý odjezd ({('po', 'út', 'st', 'čt', 'pá', 'so', 'ne')[d_.weekday()]} "
                     f"{d_.day}. {d_.month}. {d_:%H:%M})", "warn" if k == "setrime_od" else "ok", "sol", cat=1,
                     nt={"ico": "☀️", "prio": 3, "tags": "sunny,battery"} if k == "setrime_od" else None)
        elif k == "rv_solar":
            todo_add(data, 3, f"zítra zapoj River na zásuvku {f['p8']} – ze soláru půjde nabít ~{f['wh'] / 1000:.1f} kWh navíc", "warn", "rv", at=f["at"], cat=3,
                     nt=nt_(f, "☀️", "sunny,battery"))
        elif k == "prebytek":
            todo_add(data, 4, f"před odjezdem zapoj nabíjení River ze soláru – jinak propadne asi {fmt(f['kwh'], 1)} kWh výroby", "warn", "rv", cat=3,
                     nt=nt_(f, "☀️", "sunny"))
            data["todo_x"][-1]["k"] = k
        elif k == "dlouhy":
            a_, b_ = (datetime.fromtimestamp(f[x], TZ).strftime("%H:%M") for x in ("a", "b"))
            todo_add(data, 3, f"uprav plán na {rel_day(f['a'], now)} od {a_} do {'' if f['b'] - f['a'] < 86400 and b_ > a_ else rel_day(f['b'], now) + ' '}{b_} – chata bude potřebovat asi {f['wh']} Wh a plně nabitá River dá jen asi {f['use']} Wh",
                     "warn", "rv", at=f["a"], act="info", cat=1, nt=nt_(f, "📅", "calendar,warning"))
    E = chg_end(data, st, cfg, ts) if (data.get("gen_plan") or {}).get("t", 0) > ts - 900 and not (data.get("gen_plan") or {}).get("end") else None
    if E and 0 < E["t"] - ts <= 330:
        co_, why_ = chg_end_txt(E)
        todo_add(data, 7, f"{co_} – {why_}", "warn", "gen", at=E["t"], act="info", cat=1)


def next_block(cfg, now):
    """6.381 (Petr 16. 12.: „Co teď“ = jen co udělat před příštím odjezdem nebo spaním): začátek příštího úseku, kdy jsem
    pryč nebo spím (epoch); když teď jsem pryč / spím, je to teď."""
    ts = now.timestamp()
    iv = [(a.timestamp(), b.timestamp()) for a, b, f in away_list(cfg, PLAN, now - timedelta(hours=1), days=3)]
    iv += list(sleep_ivs(cfg, now))
    if any(a <= ts < b for a, b in iv):
        return int(ts)
    nx = [a for a, b in iv if a > ts]
    return int(min(nx)) if nx else int(ts + 86400)


def plan_card(data, st, now, cfg, topic):
    """6.416 (Petr 16. 12.: „rady vyplývají z pravidel, nemůžou být dvě; plán na 24 h bod po bodu, jak ho ukazuje animace“):
    JEDEN zdroj kroků – průběh plánu `wtl` (z něj kreslí animace). Z něj:
      1) řetěz přepnutí zdroje na 24 h: každá změna zdroje = jedna rada „do HH:MM přepni na …“ (termín = čas změny, a když
         spadá do spaní / odjezdu, začátek úseku). Rady na přepnutí s termínem, které se s řetězem neshodují (jiný zdroj /
         jiný čas), se nahradí – nesmí vzniknout rada, kterou plán nechce;
      2) data["plan_card"] = {t, h24, week, d14} pro kartu Plán v aplikaci (24 h bod po bodu, týden, 14 dní).
    Rady „přepni teď“ (bez termínu) se nemění."""
    ts = now.timestamp()
    rady_centra(data, st, now, cfg)                        # 6.546
    W = data.get("wtl") or {}
    T_, C_ = W.get("t") or [], W.get("src") or []
    nm = W.get("nm") or {}
    card = {"t": int(ts), "h24": [], "week": [], "d14": []}
    nmf = lambda k: "solár" if k == "s" else "River " + rv_short(nm.get(k, k))
    hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    try:
        AWl = [(a.timestamp(), b.timestamp()) for a, b, f in away_list(cfg, PLAN, now - timedelta(hours=1), days=3) if b.timestamp() > ts]
        SLl = [(a, b) for a, b in sleep_ivs(cfg, now) if b > ts]
        BLK_ = []
        for a, b in sorted(AWl + SLl):
            if BLK_ and a <= BLK_[-1][1] + 600:
                BLK_[-1] = (BLK_[-1][0], max(BLK_[-1][1], b))
            else:
                BLK_.append((a, b))
        end_ = ts + 24 * 3600
        ev, chain = [], []
        if T_ and C_ and len(T_) == len(C_):
            est_ = W.get("est") or 0
            i0 = max(0, next((i for i, t in enumerate(T_) if t >= ts - 300), 0))
            # skutečný zdroj (jako povel stroji: plán se porovnává se skutečností, ne s tím, co „už mělo být“)
            real_ = cur_source(data, cfg, ts)
            if real_ is not None and real_ != "s" and real_ not in nm:
                real_ = None
            # 6.442 (Petr 19. 12.: „při přepnutí známe počáteční stav a máme odhad, jaký bude – chci ta čísla v plánu (jen v textu)“):
            # stav zdroje v daném kroku průběhu plánu (River %, solár #) – z téhož průběhu, z jakého je plán
            RVL_, SOL_ = W.get("rv") or {}, W.get("sol") or []
            def lv_(k, i):
                if i is None or i < 0:
                    return None
                if k == "s":
                    return f"{SOL_[i]:.0f} #" if i < len(SOL_) and SOL_[i] is not None else None
                v_ = RVL_.get(k) or []
                return f"{v_[i]:.0f} %" if i < len(v_) and v_[i] is not None else None
            ix_ = lambda t: max((k for k, tt in enumerate(T_) if tt <= t), default=0)
            # 6.443 (Petr: „i konečné hodnoty – kolik co má, když se odpojuje; názorněji“): úsek zdroje = od kdy do kdy a stav na začátku
            # a na konci (při odpojení); web ho ukáže pod řádkem jako „ŽLUT 73 % → 40 % · do 22:00“
            def run_(k, i_s, i_a):
                je_ = next((j for j in range(i_a + 1, len(C_)) if C_[j] != C_[i_a]), len(C_) - 1)
                a_, b_ = lv_(k, i_s), lv_(k, je_)
                if not (a_ and b_):
                    return None
                vv_ = SOL_ if k == "s" else (RVL_.get(k) or [])
                seg_ = [(vv_[j], j) for j in range(i_s, min(je_ + 1, len(vv_))) if vv_[j] is not None]
                lo_ = min(seg_) if seg_ else None
                low_ = lo_ and lo_[0] < min(vv_[i_s], vv_[je_]) - 0.5
                G__ = W.get("g") or []
                chg__ = k != "s" and any(k in str(G__[j] or "").split(",") for j in range(i_s, min(je_ + 1, len(G__))))
                return {"n": nmf(k), "a": a_, "b": b_, "t1": int(T_[je_]), "chg": chg__,
                        "hi": f"{max(v_ for v_, j in seg_):.0f} %" if chg__ else None,         # 6.536: na kolik ji generátor nabije
                        "lo": (f"{lo_[0]:.0f} {'#' if k == 's' else '%'}") if low_ else None, "lot": int(T_[lo_[1]]) if low_ else None}
            k0_ = real_ if real_ else C_[i0]
            ev.append({"t": int(ts), "k": "now", "txt": "Teď jede chata " + ("ze soláru" if k0_ == "s" else f"z {nmf(k0_)}"),
                       "lv": run_(k0_, i0, i0) if k0_ == C_[i0] else ({"n": nmf(k0_), "a": lv_(k0_, i0), "b": None, "t1": None} if lv_(k0_, i0) else None)})
            if real_ and real_ != C_[i0]:                       # plán teď chce jiný zdroj, než ze kterého chata jede
                blk0 = next((b for b in BLK_ if b[0] <= ts < b[1]), None)
                chain.append({"a": int(ts), "d": None if blk0 else int(ts), "to": C_[i0], "fr": real_, "est": False, "sol": None, "lv": run_(C_[i0], i0, i0)})
            for i in range(i0 + 1, len(T_)):
                if T_[i] > end_:
                    break
                if C_[i] != C_[i - 1]:
                    a = T_[i]
                    blk = next((b for b in BLK_ if b[0] <= a < b[1]), None)
                    d = blk[0] if blk and blk[0] > ts else a
                    if blk and blk[0] <= ts:
                        d = None                              # právě teď spím / jsem pryč – přepnout nejde
                    sol_ = None
                    SO_ = W.get("sol") or []
                    if C_[i] == "s" and len(SO_) == len(T_):          # solár: kolik # má při přepnutí, nejníž a na konci úseku
                        je = next((k for k in range(i + 1, len(T_)) if C_[k] != "s"), len(T_) - 1)
                        sol_ = {"s0": round(SO_[i]), "mn": round(min(SO_[i:je + 1])), "s1": round(SO_[je]), "t1": int(T_[je])}
                    chain.append({"a": int(a), "d": int(d) if d else None, "to": C_[i], "fr": C_[i - 1], "est": i >= est_, "sol": sol_,
                                  "lv": run_(C_[i], ix_(d) if d else i, i)})
            # 6.468 (přeneseno z window_plan, 6.274 – Petr: „je mi jedno, jestli přepnu teď nebo za 3 h“): plán chce teď jinou
            # River, ale ta, ze které chata jede (a nenabíjí se), vydrží do příštího spaní / odjezdu → „kdykoli do HH:MM“
            sup0_ = data.get("river_sup") or {}
            U0_ = sup0_.get("until")
            chg0_ = {str(r_.get("sn") or "")[-6:] for r_ in rivers_charging(data)}
            if chain and chain[0]["a"] == int(ts) and chain[0]["d"] and real_ and real_ != "s" and chain[0]["to"] != "s" \
                    and U0_ and real_ not in chg0_:
                cut0_ = next((b for b in BLK_ if b[0] > ts and b[0] <= U0_ < b[1]), None)
                # 6.505 (Petr 24. 12.: „kdykoli do 00:00 přepni na ČERV“ a zároveň „ve 22:00 přepni na ŽLUT“ – „ano“): „kdykoli do“
                # nikdy nepřesáhne čas dalšího kroku – když je další krok dřív, zůstane krok obyčejný
                if cut0_ and len(chain) > 1 and chain[1]["a"] <= cut0_[0]:
                    cut0_ = None
                if cut0_:
                    chain[0].update(d=int(cut0_[0]), kd=int(U0_))
                    data.setdefault("wplan", {})["sw_at"] = int(cut0_[0])
            # 6.468 (přeneseno z window_plan, 6.194 – Petr: „nejdu spát vždy v 0:00 – když mám přepnout River a jdu spát později,
            # ať rada platí dál“): plán chce na začátku spaní jiný zdroj, než ze kterého chata jede → po čase spaní rada
            # „přepni na X – mělo být před spaním“, dokud nepřepnu nebo nevstanu
            nb0_ = None if any(b[0] <= ts < b[1] for b in BLK_) else next((b for b in BLK_ if b[0] > ts), None)
            if nb0_ and any(abs(nb0_[0] - a2) < 60 for a2, b2 in SLl) and real_:
                srb_ = C_[ix_(nb0_[0])]
                if srb_ != real_:
                    st["sleep_adv"] = {"to": srb_, "name": nmf(srb_), "a": int(nb0_[0]), "b": int(nb0_[1])}
                elif (st.get("sleep_adv") or {}).get("a", 0) > ts:
                    st.pop("sleep_adv", None)
            sa0_ = st.get("sleep_adv") or {}
            if sa0_ and (ts >= sa0_.get("b", 0) or real_ == sa0_.get("to")):
                print(f"Rada před spaním: {'přepnuto na ' + sa0_['name'] + ' – hotovo' if real_ == sa0_.get('to') else 'vstávání – končí'}")
                st.pop("sleep_adv", None)
                sa0_ = {}
            if sa0_ and ts >= sa0_["a"]:
                chain = [c for c in chain if c["to"] != sa0_["to"]]       # totéž přepnutí – jen jako „mělo být před spaním“
            G_ = W.get("g") or []
            j = None
            for i in range(i0, min(len(T_), len(G_))):
                if T_[i] > end_:
                    break
                on = bool(G_[i])
                if on and j is None:
                    j = i
                if (not on or i == len(T_) - 1) and j is not None:
                    rvs_ = sorted({k for x in G_[j:i] if x for k in str(x).split(",")})
                    Eg_ = chg_end(data, st, cfg, ts) if j == i0 else None      # 6.546: běžící nabíjení končí všude ve stejný čas
                    ev.append({"t": int(T_[j]), "t1": Eg_["t"] if Eg_ else int(T_[i]), "k": "gen", "run": 1 if Eg_ else 0,
                               "txt": "Nabíjení z generátoru: " + ", ".join("River " + rv_short(nm.get(k, k)) for k in rvs_)})
                    j = None
        fl_ = (data.get("wplan") or {}).get("fl")
        for x in chain:
            ev.append({"t": x["d"] or x["a"], "k": "sw", "to": x["to"], "txt": f"Kdykoli do {hm(x['d'])} přepni na {nmf(x['to'])} ({nmf(x['fr'])} vydrží do ~{hm(x['kd'])})" if x.get("kd") else f"{'Teď přepni' if x['d'] and x['d'] <= ts + 300 else ('Do ' + hm(x['d']) if x['d'] != x['a'] else 'V ' + hm(x['d'])) + ' přepni' if x['d'] else 'Plán přepíná'} na {nmf(x['to'])}"
                       + (f" (plán chce {hm(x['a'])}, ale {'spíš' if any(abs(x['d'] - a) < 60 for a, b in SLl) else 'budeš pryč'})" if x["d"] and x["d"] != x["a"] else "")
                       + (" – odhad podle plánu" if x["est"] else "")
                       + ((lambda b_: f" – {b_}" if b_ else "")(bal_why(W, x["fr"], x["to"], max((k for k, tt in enumerate(T_) if tt <= (x["d"] or x["a"])), default=0), cfg, nmf))),
                       "lv": x.get("lv"), "_c": x,
                       "hr": (f"{fl_['aw'] if any(b[0] <= x['a'] < b[1] for b in AWl) else fl_['s']} #" if x.get("sol") and fl_ else None)})
        for a, b in AWl:
            if a < end_:
                ev.append({"t": int(max(a, ts)), "t1": int(b), "k": "aw", "txt": f"Pryč do {hm(b)}" if a <= ts else f"Odjezd – pryč do {hm(b)}"})
        for a, b in SLl:
            if a < end_:
                ev.append({"t": int(max(a, ts)), "t1": int(b), "k": "sl", "txt": f"Spím do {hm(b)}" if a <= ts else f"Spaní do {hm(b)}"})
        for x in ((data.get("heat") or {}).get("steps") or []):     # 6.493: zatopení podle křivky chladnutí (heat_plan)
            if x["t"] < end_:
                ev.append({"t": int(max(x["t"], ts)), "k": "heat", "txt": x["txt"][:1].upper() + x["txt"][1:]})
        ev.sort(key=lambda e: (e["t"], {"now": 0, "sw": 1}.get(e["k"], 2)))
        card["h24"] = ev
        rvl = W.get("rv") or {}
        if T_ and rvl:
            ie = max(i for i, t in enumerate(T_) if t <= end_)
            card["end"] = {nm.get(k, k): round(v[ie]) for k, v in rvl.items() if len(v) > ie}
        # řetěz → rady (jedno místo; ostatní generátory rad na přepnutí s termínem se s ním musí shodovat)
        L = data.get("todo_x") or []
        keep, dropped = [], []
        for x in L:
            if x.get("act") == "switch" and x.get("at") and x.get("to") is not None and x["at"] > ts + 120:
                if any(c["d"] and c["to"] == x["to"] and abs(x["at"] - c["d"]) <= 1800 for c in chain):   # 6.468: termín jen podle plánu (rada při 15 % zrušena, Petr 20. 12.)
                    keep.append(x)
                    continue
                if T_ and x["at"] <= min(end_, T_[-1]):          # jen v dosahu průběhu plánu; dál se nic neposuzuje
                    dropped.append(x)
                    continue
            keep.append(x)
        for x in dropped:
            print(f"Rada nahrazena řetězem plánu: „{x['txt']}“ (neodpovídá plánu zdrojů na 24 h)")
        data["todo_x"] = keep
        nouze(data, cfg, now, chain, BLK_, W)
        sa1_ = st.get("sleep_adv") or {}
        if sa1_ and ts >= sa1_.get("a", 0):
            print(f"Rada před spaním: měl jsi přepnout na {sa1_['name']} do {hm(sa1_['a'])} – platí dál do {hm(sa1_['b'])}")
            data.setdefault("wplan", {})["sw_to"] = sa1_["to"]
            todo_add(data, 8, f"přepni na {sa1_['name']} – mělo být před spaním ({hm(sa1_['a'])})", "warn",
                     "sol" if "s" in (sa1_["to"], cur_source(data, cfg, ts)) else "rv", to=sa1_["to"], cat=3)
        DEC5_ = (data.get("wplan") or {}).get("decide")
        if DEC5_:
            # 6.505 (Petr 24. 12.: „ať mi dá na výběr – co navrhuje a jaké to má riziko“): místo rad řetězu jedna rada „Rozhodni“;
            # upozornění jednou na situaci (klíč = možnosti)
            def _dn5():
                st["decide_nt"] = DEC5_["key"]
            o5_ = DEC5_["opts"]
            todo_add(data, 7, f"{DEC5_['co'].rstrip('.').lower()} – {DEC5_['why']} Možnost a) {o5_[0]['co']} {o5_[0]['proc']} "
                     f"Možnost b) {o5_[1]['co']} {o5_[1]['proc']}", "warn", "rv", act="decide", cat=3,
                     nt=None if st.get("decide_nt") == DEC5_["key"] else
                     {"ico": "🤔", "prio": 3, "tags": "thinking", "done": _dn5})
            data["todo_x"][-1].update(co=DEC5_["co"], proc=DEC5_["why"], opts=[{"co": o_["co"], "proc": o_["proc"]} for o_ in o5_])
        for c in chain:
            if not c["d"] or c["d"] > end_ or DEC5_:
                continue
            # 6.453: stejná rada už je jen v okně ±30 min (dřív 6 h před → „v 14:18 přepni na ŽLUT“ zmizela kvůli „v 20:50 na ŽLUT“)
            dup_ = next((x for x in keep if x.get("act") == "switch" and x.get("to") == c["to"] and x.get("at") and abs(x["at"] - c["d"]) <= 1800), None)
            if dup_:
                c["txt"] = dup_["txt"].split(" – ")[0]          # 6.469: animace ▶ ukáže tutéž radu
                c["adv"] = dup_["txt"]                          # 6.514: karta Plán = text rady
                continue
            to_ = nmf(c["to"])
            now_u = c["d"] <= ts + 300
            if c.get("kd"):                                   # 6.274: kdykoli do spaní / odjezdu – napájecí River do té doby vydrží
                c["txt"] = f"kdykoli do {hmd(c['d'], now)} přepni na {to_}"       # 6.469: animace ▶ převezme text kroku
                c["adv"] = f"kdykoli do {hmd(c['d'], now)} přepni na {to_} – {nmf(c['fr'])} vydrží do ~{hm(c['kd'])}"   # 6.514
                todo_add(data, 6, c["adv"], "warn", "rv",
                         at=int(c["d"]), to=c["to"], cat=3)
                data.setdefault("wplan", {})["sw_to"] = c["to"]
                continue
            # 6.466: důvod z výpočtu plánu (úsek plánu, kde změna začíná); vyrovnání podrobněji z bal_why; odhad důvod nemá
            pw_ = None if c["est"] else next((g_.get("why") for g_ in ((data.get("wplan") or {}).get("segs") or [])
                                              if g_["src"] == c["to"] and g_["a"] - 600 <= c["a"] < g_["b"]), None)
            why = (pw_ if pw_ and not pw_.startswith("vyrovnání") else None) \
                or bal_why(W, c["fr"], c["to"], max((k for k, tt in enumerate(T_) if tt <= c["d"]), default=0), cfg, nmf) \
                or pw_ or (next((w2_ for t2_, w2_ in ((data.get("wplan") or {}).get("est_why") or []) if abs(t2_ - c["a"]) <= 600), None)
                           if c["est"] else None) \
                or ("odhad podle plánu" if c["est"] else "podle plánu")
            aft_ = next((b for b in BLK_ if 0 <= c["d"] - b[1] <= 600), None)           # změna hned po návratu / probuzení
            # 6.489 (Petr 22. 12.: „v 14:00 přepni“ = přesně v čas odjezdu – „v poslední minutě nemám čas přepojovat“; „ano“):
            # přepnutí na odjezd / spaní = „kdykoli do HH:MM (před odjezdem / spaním)“; upozornění 30 min předem (at = d)
            # 6.490 (Petr 22. 12.: „v 23:57 přepni na ŽLUT – vyrovnání River“ 3 min před spaním; „ano“): krok méně než 30 min před
            # odjezdem / spaním patří k němu → „kdykoli do 00:00 (před spaním)“, upozornění 30 min předem
            if not aft_ and c["d"] == c["a"]:
                nb_ = next((a2 for a2, b2 in sorted(AWl + SLl) if 0 < a2 - c["a"] <= 1800), None)
                if nb_:
                    c["d"] = nb_
            dep_ = any(abs(c["d"] - a2) < 60 for a2, b2 in AWl)
            slp_ = any(abs(c["d"] - a2) < 60 for a2, b2 in SLl)
            lead_ = f"po {'probuzení' if aft_ and any(abs(aft_[1] - b2) < 60 for a2, b2 in SLl) else 'návratu'} ({hmd(c['d'], now)}) přepni" if aft_ else (
                f"kdykoli do {hmd(c['d'], now)} (před {'odjezdem' if dep_ else 'spaním'}) přepni" if dep_ or slp_
                else f"do {hmd(c['d'], now)} přepni" if c["d"] != c["a"] else f"{vmd(c['d'], now)} přepni")
            c["txt"] = f"přepni na {to_} teď" if now_u else f"{lead_} na {to_}"      # 6.469: animace ▶ převezme text kroku
            c["adv"] = c["txt"] + f" – {why}"                  # 6.514: karta Plán = text rady
            todo_add(data, 6, c["adv"], "warn",
                     "sol" if "s" in (c["to"], c["fr"]) else "rv", at=int(max(c["d"], ts)), to=c["to"], cat=3)
        # 6.514 (Petr 25. 12.: karta „V 07:40 přepni na ČERV – odhad podle plánu“, rada „kdykoli do 07:45 … – ŽLUT by klesla …“ –
        # „jak si může cokoli v aplikaci odporovat, když se vše má brát z jednoho zdroje?“): řádek kroku na kartě Plán = text rady
        for e_ in ev:
            c_ = e_.get("_c")
            if c_ is not None and c_.get("adv"):
                t_ = plain_cz(c_["adv"])
                e_["txt"], e_["t"] = t_[:1].upper() + t_[1:], int(c_["d"] or c_["a"])
        # 6.469 (Petr 21. 12.: „animaci udělej“): krok řetězu i s textem rady – přehrávání plánu ▶ v aplikaci ho jen převezme
        data.setdefault("wplan", {})["chain"] = [dict({"a": c["a"], "d": c["d"], "to": c["to"]}, **({"txt": c["txt"]} if c.get("txt") else {}))
                                                 for c in chain]
        print("Řetěz kroků (24 h): " + (" → ".join(f"{hm(c['d'] or c['a'])} {nmf(c['to'])}" for c in chain) or "bez změny zdroje"))
    except Exception as e_:
        print("Plán – řetěz kroků:", type(e_).__name__, e_)
        nouze(data, cfg, now, [], [], {})                      # bez plánu hlídá aspoň to, že zdroj za chvíli dojde
    for e_ in card["h24"]:
        e_.pop("_c", None)
    # týden: dlouhé odjezdy, šetření soláru; 14 dní: nabití do plna
    try:
        A7 = data.get("away7") or {}
        for e in A7.get("blk") or []:
            card["week"].append({"k": "away", "a": e["a"], "b": e["b"], "ok": not e.get("nic"), "sol": e.get("sol"),
                                 "rv": [{"n": rv_short(v["name"]), "ok": v["ok"], "h": v["h"]} for v in (e.get("rv") or {}).values()]})
        sv = data.get("sol_save")
        if sv:
            card["week"].append({"k": "save", "a": sv.get("dep"), "b": sv.get("ret"), "from": sv.get("from")})
        fp = data.get("fullplan")
        if fp:
            card["d14"] = fp
            if fp.get("start") and (Date_from(fp["start"]) - now.date()).days <= 7:
                card["week"].append({"k": "full", "start": fp["start"], "n": fp.get("n"), "late": bool(fp.get("late")), "cur": fp.get("cur")})
    except Exception as e_:
        print("Plán – týden / 14 dní:", type(e_).__name__, e_)
    data["plan_card"] = card


STARE_UP = ("sol_low", "sol_soft", "sol_back", "sol_back2", "day", "eve", "night", "pred_empty", "wp_sw", "wp_sw2", "wp_rezerva",
            "wp_chg", "wp_chg1", "wp_pre", "chg", "short", "dep", "rvchg", "rvchg20")


def nouze_kam(data, cfg, src, soc=None):
    """6.541: kam přepnout, když zdroj src dochází – JEDINÉ místo: druhá velká River (aspoň o 20 % víc, 5.251; vypnutá podle posledního
    známého %, 6.5), jinak solár nad hranicí, která platí teď (sol_floor_pct), jinak nic (nabít). Vrací (klíč, jméno)."""
    if soc is None and src != "s":
        soc = next((r.get("soc") for r in data.get("rivers") or [] if str(r.get("sn", ""))[-6:] == src), 0) or 0
    lim = 20 if src == "s" else soc + 20
    o = max((r for r in data.get("rivers") or [] if str(r.get("sn", ""))[-6:] != src and (r.get("wh") or 768) >= 500 and (r.get("soc") or 0) >= lim),
            key=lambda r: r["soc"], default=None)
    if o:
        return str(o.get("sn", ""))[-6:], f"River {rv_short(o['name'])}"
    if src != "s" and ((data.get("hq") or {}).get("pct") or 0) >= sol_floor_pct(cfg, False, ((data.get("last") or {}).get("pv_w") or 0) > 3):
        return "s", "solár"
    return None, None


def nouze(data, cfg, now, chain, BLK_, W):
    """6.541 (Petr 28. 12.: „jedno rozhodovací centrum a to řídilo všechno“): NOUZE – zdroj, ze kterého chata jede, dojde dřív, než ho plán
    vystřídá (nebo plán vůbec není). Dřív to hlídalo 7 kontrol, každá s vlastním výpočtem i zprávou. Dojde za ≤ 30 min → teď;
    bez plánu i: dojde ve spaní / pryč → před ním (5.280). Nabíjená River neubývá (6.433).
    6.543 (Petr 28. 12.: „neznamená to, že rozhoduje i jiné místo?“; „ano“): když plán je, čas dojití je z jeho průběhu; odhad výdrže se
    použije, jen když plán není. Solární baterie už teď pod alarmem = skutečný stav, platí vždy."""
    ts = now.timestamp()
    srcN_ = cur_source(data, cfg, ts)
    alN_ = ocv_soc((cfg.get("baterie_kriticka_V") or 12.0) + 0.05)              # 5.201
    pcN_ = (data.get("hq") or {}).get("pct")
    T_, C_ = W.get("t") or [], W.get("src") or []
    if not srcN_ or srcN_ in {str(r_.get('sn') or '')[-6:] for r_ in rivers_charging(data)}:
        uN_ = None
    elif srcN_ == "s" and pcN_ is not None and pcN_ < alN_:
        uN_ = ts
    elif T_:
        lv_, lim_ = (W.get("sol") or [], alN_) if srcN_ == "s" else ((W.get("rv") or {}).get(srcN_) or [], cfg.get("river_rezerva_pct") or 5)
        P_ = []
        for i_, (t_, c_, v_) in enumerate(zip(T_, C_, lv_)):
            if t_ < ts - 600:
                continue
            if c_ != srcN_:                                                    # plán ji vystřídá
                break
            P_.append((T_[i_ + 1] if i_ + 1 < len(T_) else t_ + 600, v_))
        v0_ = pcN_ if srcN_ == "s" else next((r_.get("soc") for r_ in data.get("rivers") or [] if str(r_.get("sn", ""))[-6:] == srcN_), None)
        uN_ = kdy_dojde(P_, v0_, ts, lim_)                                     # 6.547: stejný okamžik jako všude
        uN_ = max(ts, uN_) if uN_ is not None else None
    elif srcN_ == "s":
        uN_ = (data.get("day_fc") or {}).get("t_empty") or (data.get("day_fc") or {}).get("t_empty_n")
    else:
        uN_ = (data.get("rv_run") or {}).get(srcN_) or ((data.get("river_sup") or {}).get("until") if (data.get("river_sup") or {}).get("sn") == srcN_ else None)
    # spaní a odjezd hlídá plán sám; tady jen když plán není
    blN_ = next((b for b in BLK_ if b[0] > ts and uN_ and b[0] <= uN_ < b[1]), None) if not T_ and not any(b[0] <= ts < b[1] for b in BLK_) else None
    dN_ = None if not uN_ else ts if uN_ <= ts + 1800 else blN_[0] if blN_ else None
    if dN_ is not None and not any(c["to"] != srcN_ and (c["d"] or c["a"]) <= max(uN_, ts) + 600 for c in chain):
        toN_, nmN_ = nouze_kam(data, cfg, srcN_)
        rN_ = (W.get("nm") or {}).get(srcN_) or next((r.get("name") for r in data.get("rivers") or [] if str(r.get("sn", ""))[-6:] == srcN_), "?")
        zN_ = "solární baterie" if srcN_ == "s" else f"River {rv_short(rN_)}"
        wN_ = f"{zN_} je {'pod hranicí alarmu' if srcN_ == 's' else 'skoro vybitá'}" if uN_ <= ts else f"{zN_} dojde asi v {hmd(uN_, now)}"
        nN_ = dN_ <= ts + 300
        if toN_:
            todo_add(data, 9, (f"přepni na {nmN_} teď" if nN_ else f"kdykoli do {hmd(dN_, now)} přepni na {nmN_}") + f" – {wN_}", "crit" if nN_ else "warn",
                     "sol" if srcN_ == "s" else "rv", at=None if nN_ else int(dN_), act="switch", to=toN_, cat=1)
        else:
            todo_add(data, 9, ("pusť generátor teď a nabij obě River" if nN_ else f"do {hmd(dN_, now)} pusť generátor a nabij obě River") + f" – {wN_} a není na co přepnout",
                     "crit" if nN_ else "warn", "rv", at=None if nN_ else int(dN_), act="charge", to="all", cat=1)
        print(f"Nouze: {wN_}, plán to do té doby neřeší → {nmN_ or 'nabít'}")


def float_zprava(data, st, now, topic, cfg):
    """7.26 (Petr 1. 1. 2027: „bylo by dobré mě informovat, kdy solár přešel do Float – vymysli jak a účel“; „udělej, ale ověřovat to 2× je
    zbytečné“): baterie plná → co slunce dá navíc, propadne → jedna zpráva denně s tím, co s ním udělat. Nic nerozhoduje: přepnutí
    bere z hotového seznamu rad (data["todo"]), dost slunce pro River z sun_for_river. Když spí nebo je pryč, čeká; souhrn zůstává."""
    ts, v, dk = now.timestamp(), data.get("last") or {}, now.date().isoformat()
    if not cfg.get("nabito") or v.get("status") != 1 or ts - (data.get("updated") or 0) > 1800 or st.get("float_zpr") == dk \
            or is_away(cfg, PLAN, now) or asleep(cfg, now):
        return
    T_ = data.get("todo") or {}
    rady, src = [x for x in (T_.get("list") or []) + (T_.get("later") or []) if x.get("act") == "switch"], cur_source(data, cfg, ts)
    fl_ = (data.get("days", {}).get(dk) or {}).get("fl")
    if src != "s" and sol_now(T_.get("list") or [], ts):
        m = "Přepni teď na solár. Panely by jinak vyráběly naprázdno a River se zbytečně vybíjí."
    else:
        if src == "s" and sun_for_river(energy_model(data, cfg, now), ts):
            m = "Zapoj River na zásuvku 8, nabije se zadarmo ze slunce, které by jinak propadlo."
        else:
            m = "Nic přepínat nemusíš. Jestli chceš něco nabít (telefon, počítač), teď je to zadarmo – slunce by jinak propadlo." if src == "s" \
                else "Teď nic přepínat nemusíš, podle plánu zůstaň na River."
        if rady:
            co_ = str(rady[0].get("co") or rady[0]["txt"]).strip().rstrip(".")
            m += f" Další krok: {co_}."
    ntfy(topic, "☀️ Solární baterie je plná", m + (f" (Float od {hmd(fl_, now)})" if fl_ else ""), 3, "")
    st["float_zpr"] = dk


def build_todo(data, st, now, cfg, topic):
    """5.215 (Petr: upozornění a dlaždice musí sedět): jedno místo, kde je „co teď udělat“ – z aktivních upozornění
    a rad. Dlaždice ukazuje to nejdůležitější, stejně jako přišlo upozornění."""
    import re as _re
    L = list(data.pop("todo_x", None) or [])
    for k in STARE_UP:                                   # 6.541: zprávy starých kontrol (radí jen centrum) – tiše ukončit, co po nich zbylo
        alarm(st, topic, k, False, ok_title=False)
    for k, e in (st.get("al") or {}).items():
        if k == "wp_none":
            L.append({"p": 8, "txt": "omez spotřebu – nevydrží ani s nabitím", "lvl": "crit", "tile": "rv"})
        elif k.startswith("rv_") or k == "pi_ticho":   # 6.460: i v aplikaci
            t_ = _re.sub(r"^[^\wÁ-ž]+", "", str(e.get("title") or "")).strip()
            L.append({"p": 7 if k.startswith("rv_") else 6, "txt": t_[:1].lower() + t_[1:], "lvl": "crit",
                      "tile": "sys" if k == "pi_ticho" else "rv"})    # 5.273: nabíjení River a stav River → dlaždice EcoFlow
    L.sort(key=lambda x: -x["p"])
    seen_, L2_ = set(), []                               # 5.217: stejná rada jen jednou (ta důležitější)
    for x in L:
        k_ = x["txt"].lower()                            # 6.533: jen úplně stejný text (dřív první 3 slova – „kdykoli do zítra …“ mazalo další krok)
        if k_ not in seen_:
            seen_.add(k_)
            L2_.append(x)
    L = L2_
    # 6.391: stejné nabití dvakrát („nabij obě do plna“ z plánu před pauzou + „nabij obě“ z potřeby okna) → jednou (důležitější / dřívější)
    seen_c, L3_ = {}, []
    for x in L:
        a_, t_ = todo_act(x["txt"]) if "act" not in x else (x["act"], x.get("to"))
        # 6.438 (Petr 19. 12.: „ČERV má jen 10 % – přepoj na ŽLUT“ + „přepni na River ŽLUT – plán s tím počítá“): stejné
        # přepnutí na stejný zdroj (obě teď, nebo obě na stejný čas) taky jednou – zůstane ta důležitější
        if a_ in ("charge", "switch") and t_:
            kk_ = (a_, t_, x.get("run")) if a_ == "charge" else (a_, t_, x.get("at"))   # 6.517: jiné nabíjení = jiná rada
            if kk_ in seen_c:
                print(f"Rada sloučena: „{x['txt']}“ = „{seen_c[kk_]['txt']}“ (stejné {'nabití' if a_ == 'charge' else 'přepnutí'})")
                continue
            seen_c[kk_] = x
        L3_.append(x)
    L = L3_
    for x in L:                                           # 6.381: i rady z upozornění mají co / na co
        if "act" not in x:
            x["act"], x["to"] = todo_act(x["txt"])
        x.setdefault("cat", 1 if x["lvl"] == "crit" else 3)    # rady z upozornění: naléhavé = bezpečnost
    # 6.382 (Petr 16. 12., PRAVIDLA.md – jedno místo rozhoduje): rozpor mezi radami k přepnutí zdroje → platí pravidlo
    # s vyšší prioritou (1 bezpečnost > 2 zdraví baterie > 3 úspora > 4 pohodlí); úsporu (3, 4) navíc řídí plán – rada
    # „přepni teď na X“, když plán teď jede z jiného zdroje, se nedává
    try:
        nb0 = next_block(cfg, now)
    except Exception:
        nb0 = int(now.timestamp()) + 86400
    W_ = data.get("wplan") or {}
    ts0 = now.timestamp()
    cur_plan = next((g_["src"] for g_ in (W_.get("segs") or []) if g_["a"] <= ts0 < g_["b"]), None) \
        if W_.get("ok") and ts0 - (W_.get("t") or 0) < 1800 else None
    sw_now = [x for x in L if x["act"] == "switch" and x.get("to") and not (x.get("at") and x["at"] > nb0 + 120)]
    if sw_now:
        # 6.454 (Petr 20. 12.: „v 14:23 přepni na ŽLUT“ zmizela jako „rozpor“ s „před odjezdem (do 17:00) přepni na solár“ – to je ale
        # sled kroků, ne rozpor): v rozporu jsou jen přepnutí na jiný zdroj ve stejnou dobu (do 30 min od sebe; bez času = teď)
        eff_ = lambda y: y.get("at") or ts0
        for x in list(sw_now):
            grp_ = [y for y in sw_now if abs(eff_(y) - eff_(x)) < 1800]
            best = min(grp_, key=lambda y: (y["cat"], -y["p"]))
            why_ = None
            if x is not best and x["to"] != best["to"]:
                why_ = f"rozpor – platí „{best['txt']}“ (pravidlo {best['cat']})"
            elif x["cat"] >= 3 and cur_plan and x["to"] != cur_plan and not x.get("at"):
                why_ = f"plán teď jede z {'soláru' if cur_plan == 's' else cur_plan}"
            if why_:
                L.remove(x)
                print(f"Rada potlačena: „{x['txt']}“ ({x.get('by')}, pravidlo {x['cat']}) – {why_}")
    NT_ = [(x, x.pop("_nt")) for x in L if x.get("_nt")]      # 6.392: upozornění navázaná na rady (odesílají se níž, až se ví, co v seznamu zůstalo)
    # 6.381 (Petr 16. 12.): „Co teď udělat“ = jen co udělat před příštím odjezdem nebo spaním; pozdější rady zvlášť
    # („Později: do 17:00 …“) – pro superstránku, animaci, hodinky, dlaždice i upozornění stejně
    try:
        nb = next_block(cfg, now)
    except Exception as e_:
        print("Co teď udělat – příští odjezd / spaní:", e_)
        nb = int(now.timestamp()) + 86400
    now_, later_ = [], []
    for x in L:
        if not x.get("co"):                               # 6.506: každá rada jako „co udělat / proč“ (jedno místo)
            x["co"], x["proc"] = adv_split(x["txt"])
        (later_ if x.get("at") and x["at"] > nb + 120 else now_).append(x)
    # 6.526 (Petr 26. 12.: „souhlasím“ – rady si odporovaly „přepni na solár teď“ × „nech chatu na River – dobití do plna“): zdroj určuje
    # plán; když teď radí solár, řádek o dobíjení do plna se nedává
    if sol_now(now_, ts0):
        now_ = [x for x in now_ if x.get("act") != "full"]
    # 6.536: i „Co teď udělat“ podle času (naléhavé první, bez času = teď) – dřív generátor v 16:15 před přepnutím v 16:05
    now_ = sorted(now_[:6], key=lambda x: (x.get("lvl") != "crit", max(ts0, x.get("at") or 0)))
    later_.sort(key=lambda x: x["at"])                    # 6.533 (Petr 26. 12. „ano“): „Později“ podle času a celé (neřezat – chyběly kroky plánu)
    data["todo"] = {"t": int(now.timestamp()), "list": now_, "later": later_, "nb": nb}
    try:                                                  # 6.500: bublina a superstránka – hotové od hlídače
        data["todo"]["bub"], data["todo"]["sup"] = todo_view(data, now, cfg, now_, later_)
        print("Bublina:", " | ".join(y["short"] for y in data["todo"]["bub"]) or "nic",
              "· Superstránka:", " | ".join([y["txt"] + " " + (y.get("proc") or "") for y in data["todo"]["sup"]["rows"]]
                                            + [data["todo"]["sup"]["later"], ((data["todo"]["sup"]["fc"] or {}).get("co") or "")]).strip(" |") or "nic")
    except Exception as e_:
        print("Bublina / superstránka – chyba:", e_)
    # 6.405 (Petr 16. 12.: „už se nesmí opakovat, že rada vznikne mimo pravidla / plán“): kontrola výsledného seznamu – jen se zapíše
    # do logu a do data["todo_chk"] (nic se nemění): každé přepnutí zdroje musí být v plánu zdrojů a dvě přepnutí na různé zdroje
    # nesmí být blízko sebe. Když se něco najde, je to chyba v pravidlech k opravě (ne k obejití)
    try:
        chk_ = []
        src_ = {sg["src"] for sg in (data.get("wplan") or {}).get("segs", [])}
        end_ = max([sg["b"] for sg in (data.get("wplan") or {}).get("segs", [])] or [0])     # rady za koncem plánu (odhad) se s plánem nesrovnávají
        sw_ = [x for x in now_ + later_ if x.get("act") == "switch" and x.get("to") is not None]
        for x in sw_:
            if src_ and x["to"] not in src_ and (x.get("at") or 0) < end_:      # 6.538: přesně na konci plánu už je první krok odhadu
                chk_.append(f"rada „{x['txt']}“ vede na zdroj, který plán nepoužívá")
        for i_, x in enumerate(sw_):
            for y in sw_[i_ + 1:]:
                if x["to"] != y["to"] and abs((x.get("at") or 0) - (y.get("at") or 0)) < 7200:
                    chk_.append(f"dvě přepnutí na různé zdroje do 2 h: „{x['txt']}“ × „{y['txt']}“")
        # 6.514 (Petr 25. 12.: „jak je možné, že vždy má být důvod a on tam není? jak si může cokoli v aplikaci odporovat?“):
        # pojistka 1 – každá rada má co udělat a skutečný důvod; pojistka 2 – řádek kroku na kartě Plán = text rady
        for x in now_ + later_:
            pr_ = str(x.get("proc") or "").strip().rstrip(".").lower()
            if not pr_ or pr_ in NO_WHY_:
                chk_.append(f"rada bez důvodu: „{x['txt']}“")
        txs_ = {plain_cz(x["txt"]).lower() for x in L}
        for e_ in ([] if (data.get("wplan") or {}).get("decide") else (data.get("plan_card") or {}).get("h24") or []):   # „Rozhodni“ = rady jsou až po volbě (6.524)
            if e_.get("k") == "sw" and e_["txt"].lower() not in txs_:
                chk_.append(f"karta Plán „{e_['txt']}“ se liší od rad")
        data["todo_chk"] = chk_
        print("Kontrola rad: " + ("OK" if not chk_ else "ROZPOR – " + " | ".join(chk_)))
    except Exception as e_:
        print("Kontrola rad:", type(e_).__name__, e_)
    # 6.383 (Petr 16. 12.): upozornění z výsledné rady – jedno pravidlo: 30 min před termínem, naléhavé (bez termínu) hned
    tsn, want_ = now.timestamp(), {}
    # 7.09 (Petr 29. 12.: „Přijíždíš – nic naléhavého“ × „teď pusť generátor“ ve stejnou chvíli): zpráva při příjezdu ze stejného,
    # právě přepočítaného seznamu; co je v ní, už v tomhle běhu nepřijde podruhé
    prij_, prij_ids = st.pop("geo_msg", None), set()
    if prij_ and tsn - prij_ < 1800:
        ted_ = [x for x in now_ if x["lvl"] in ("warn", "crit")][:3] or now_[:2]
        prij_ids = {id(x) for x in ted_}
        ntfy(topic, "🏠 Přijíždíš na chatu", "\n\n".join(f"{x.get('co') or x['txt']}\n{x.get('proc') or ''}".strip() for x in ted_) or "Nic naléhavého.", 4, "house")
    nt_ids = {id(x) for x, _ in NT_}
    # 6.471 (Petr 21. 12.: „já tohle nechci dopředu!“ – „⛽ Vypni generátor“ s termínem 21:40 chodilo od 11:00 každých 10 min):
    # i rada s vlastním textem upozornění má stejné pravidlo – 30 min před termínem (bez termínu hned) a jen jednou, dokud rada
    # trvá. Vlastní text mění jen znění, ne čas. Klíč = text rady bez čísel (procenta a časy se mezi běhy mění)
    sent_ = st.setdefault("nt_sent", {})
    nt_keys_ = set()
    for x, nt in NT_:                                     # 6.392 (Petr 16. 12.: „přišla notifikace přepnout na solár, v aplikaci rada není“)
        if any(x is y for y in now_ + later_) and x["lvl"] in ("warn", "crit"):
            k_n = re.sub(r"[\d~%:,.]+", "", x["txt"])[:60]
            # 6.541 (Petr 28. 12.): zpráva má vždy stejný text jako rada v aplikaci
            t_ = f"{nt['ico']} {x['co'].rstrip('.')}"
            m_ = "\n\n".join([x["proc"]] + [f"{'ab'[i_]}) {o_['co']} {o_['proc']}" for i_, o_ in enumerate(x.get("opts") or [])])
            nt_keys_.add(k_n)
            if x.get("at") and tsn < x["at"] - 1800:
                print(f"Upozornění později ({datetime.fromtimestamp(x['at'] - 1800, TZ):%H:%M}): {t_}")
                continue
            if k_n in sent_:
                continue
            if x["lvl"] != "crit" and in_quiet(tsn):                       # 6.552: spím → až po probuzení
                print(f"Upozornění až po probuzení: {t_}")
                continue
            if id(x) not in prij_ids:
                ntfy(topic, t_, m_ + adv_supersede(st, x, now.timestamp()), nt.get("prio", 3), nt.get("tags", ""), **nt.get("kw", {}))
            sent_[k_n] = int(tsn)
            if nt.get("done"):
                nt["done"]()
            print(f"Upozornění z rady: {t_}")
        else:
            print(f"Upozornění potlačeno (rada není v seznamu): {x['txt']}")
    for k_n in [k for k in sent_ if k not in nt_keys_]:   # rada zmizela → příště se může poslat znovu
        sent_.pop(k_n, None)
    for x in now_ + later_:
        if id(x) in nt_ids:
            continue
        if x["act"] not in ("switch", "charge") or not x.get("to") or x["lvl"] not in ("warn", "crit"):
            continue
        due_ = tsn >= x["at"] - 1800 if x.get("at") else x["lvl"] == "crit"
        if due_:
            want_.setdefault(f"todo_{'c' if x['act'] == 'charge' else ''}{x['to']}", x)
    for k_, x in want_.items():
        co_, pr_ = (x.get("co"), x.get("proc")) if x.get("co") else adv_split(x["txt"])
        t_ = co_.rstrip(".")
        ch_ = x["act"] == "charge"
        # 6.552: vzbudit smí jen naléhavá rada, kterou je třeba udělat, než se probudím; ostatní alarm (kategorie 2) během spaní neposílá
        vzb_ = next((b for a, b in sleep_ivs(cfg, now) if a <= tsn < b), None) if in_quiet(tsn) else None
        hned_ = x["lvl"] == "crit" and not (vzb_ and x.get("at") and x["at"] >= vzb_ - 60)
        # 6.506: zpráva = co udělat + proč (stejně jako v aplikaci)
        alarm(st, topic, k_, True, f"{'🔋' if ch_ else '🔄'} {t_}", f"{co_}\n{pr_}" + adv_supersede(st, x, tsn),
              5 if x["lvl"] == "crit" else 4, "battery" if ch_ else "arrows_counterclockwise", ok_title=False, cat=1 if hned_ else 2, lvl=1 if hned_ else 0,
              tise=id(x) in prij_ids)
        if not hned_ and x["lvl"] != "crit" and not (ch_ and (st.get("gen_ctl") or {}).get("active")) \
                and krok_ted(st, topic, k_, x, co_, pr_, tsn, not is_away(cfg, PLAN, now)):      # 7.29: v čas kroku podruhé
            print(f"Připomínka v čas kroku: {t_}")
        print(f"Upozornění z rady: {t_}" if hned_ or not in_quiet(tsn) else f"Upozornění až po probuzení: {t_}")
    for k_ in [k_ for k_ in (st.get("al") or {}) if k_.startswith("todo_") and k_ not in want_]:
        alarm(st, topic, k_, False, ok_title=False)
    print("Co teď udělat: " + (" | ".join(x["txt"] for x in now_[:3]) or "nic")
          + (" · Později: " + " | ".join(x["txt"] for x in later_[:3]) if later_ else "")
          + f" (příští odjezd / spaní {datetime.fromtimestamp(nb, TZ):%d. %m. %H:%M})")


WDAYS = ("po", "út", "st", "čt", "pá", "so", "ne")


def bed_time(cfg, d):
    """5.283 (Petr): kdy jdu spát – po dnech (spani = „po 0:00, út 22:30, …“; den = večer, kdy jdu spát, čas před 12:00
    = po půlnoci), jinak chladnuti_spat. (hodina, minuta)"""
    for part in str(cfg.get("spani") or "").split(","):
        b = part.strip().split()
        if len(b) == 2 and b[0].lower()[:2] == WDAYS[d.weekday()]:
            try:
                h, m = (int(x) for x in b[1].split(":")[:2])
                return h, m
            except ValueError:
                pass
    try:
        h, m = (int(x) for x in str(cfg.get("chladnuti_spat") or "0:00").split(":")[:2])
        return h, m
    except ValueError:
        return 0, 0


def asleep(cfg, now):
    """6.18: spím teď? Od bed_time (večer dne d, před 12:00 = po půlnoci) do wake_time následujícího rána.
    6.340: stejně jako plán (sleep_ivs) – odjezd během spaní spaní ukončí 30 min před odjezdem."""
    try:
        ts = now.timestamp()
        return any(a <= ts < b for a, b in sleep_ivs(cfg, now - timedelta(days=1)))
    except Exception:
        pass
    for d in (now.date() - timedelta(days=1), now.date()):
        bh, bm = bed_time(cfg, d)
        b = datetime(d.year, d.month, d.day, bh, bm, tzinfo=TZ) + (timedelta(days=1) if bh < 12 else timedelta())
        wd = b.date() if bh < 12 else b.date() + timedelta(days=1)
        wh, wm = wake_time(cfg, wd)
        if b <= now < datetime(wd.year, wd.month, wd.day, wh, wm, tzinfo=TZ):
            return True
    return False


def wake_set(cfg, d):
    """Vstávání z nastavení pro den d (vstavani = „po 9:00, út 5:30, …“), jinak chladnuti_rano. (hodina, minuta)"""
    for part in str(cfg.get("vstavani") or "").split(","):
        b = part.strip().split()
        if len(b) == 2 and b[0].lower()[:2] == WDAYS[d.weekday()]:
            try:
                h, m = (int(x) for x in b[1].split(":")[:2])
                return h, m
            except ValueError:
                pass
    try:
        h, m = (int(x) for x in str(cfg.get("chladnuti_rano") or "7:00").split(":")[:2])
        return h, m
    except ValueError:
        return 7, 0


def wake_time(cfg, d):
    """5.262 (Petr): kdy ráno vstávám. (hodina, minuta)
    6.539 (Petr 28. 12.: „v kalendáři nemám ranní vstávání, jako to v úterý obvykle bývá – mělo by se brát, že vstávám v 9“): dřívější
    vstávání (út, čt 5:30) platí, jen když ten den v kalendáři začíná odjezd před obvyklým vstáváním; jinak obvyklý čas = ten,
    který je v nastavení nejčastěji. Bez načteného kalendáře platí nastavení."""
    w = wake_set(cfg, d)
    all_ = [wake_set(cfg, d + timedelta(days=i)) for i in range(7)]
    us_ = max(set(all_), key=lambda x: (all_.count(x), x))
    if w < us_ and (CAL is not None or d in PLAN):
        lim = datetime(d.year, d.month, d.day, us_[0], us_[1], tzinfo=TZ)
        if not any(a.date() == d and a < lim for a, b, f in plan_day(PLAN, d)[0]):
            return us_
    return w


def window_plan(data, st, now, topic, cfg):
    """5.203 (Petr): jedno pravidlo pro nabíjení River podle okna generátoru.
    Okno = jsem doma a je 6:00–22:00. Hlídač vezme dobu do začátku příštího okna (přes noc, odjezd, návrat) a zkusí,
    jestli ji utáhne to, co je teď v solární baterii a v River – se střídáním zdrojů tam, kde jsem doma (teď, odjezd,
    návrat, západ / východ slunce). Když nějaké rozdělení vyjde → žádný poplach (rozpis pro web). Když ne → kterou River
    a na kolik % nabít a do kdy nejpozději začít, aby nabíjení skončilo v okně: zpráva 2 h předem, v nejpozdější čas
    (nejpozději ve 20:00) akutně. Mimo okno a při nabíjení nic. data["wplan"] pro web."""
    data.pop("wplan", None)                              # 6.543: plán i průběh vždy jen z tohoto běhu (když výpočet spadne, starý neplatí)
    data.pop("wtl", None)
    import math
    ts = now.timestamp()
    data.setdefault("todo_x", [])                        # 5.215: rady pro dlaždici (sbírá se během běhu; 6.390: od začátku běhu)
    M = energy_model(data, cfg, now)
    RV = river_models(data, cfg, now)
    keys = ("wp_none",)
    if M["ah_now"] is None:
        for k in keys:
            alarm(st, topic, k, False, ok_title=False)
        return
    res = cfg.get("river_rezerva_pct") or 5
    AW = [(a.timestamp(), b.timestamp()) for a, b, f in away_list(cfg, PLAN, now, days=3) if b > now]
    # 5.261 (Petr: „ráno chci spát“ – plán počítal, že v 6:00 můžu přepnout / nabíjet): od spaní (chladnuti_spat) do
    # vstávání (chladnuti_rano) nejde nic dělat – jako bych byl pryč (přepnout ani pustit generátor)
    SL = sleep_ivs(cfg, now)
    AWS = AW + SL
    BLK = []                                       # 6.339: pryč + spaní sloučené do souvislých úseků
    for a, b in sorted(AWS):
        if BLK and a <= BLK[-1][1] + 600:
            BLK[-1] = (BLK[-1][0], max(BLK[-1][1], b))
        else:
            BLK.append((a, b))
    _sv = st.get("sol_save") or {}
    print("Pryč podle kalendáře / plánu: " + (", ".join(f"{datetime.fromtimestamp(a, TZ):%d.%m. %H:%M}–{datetime.fromtimestamp(b, TZ):%d.%m. %H:%M}" for a, b in AW[:6]) or "nic")
          + " · spaní: " + ", ".join(f"{datetime.fromtimestamp(a, TZ):%d.%m. %H:%M}–{datetime.fromtimestamp(b, TZ):%H:%M}" for a, b in SL[:4])
          + (f" · šetření soláru na odjezd {datetime.fromtimestamp(_sv['dep'], TZ):%d.%m. %H:%M}–{datetime.fromtimestamp(_sv['ret'], TZ):%d.%m. %H:%M}" if _sv.get("dep") else ""))
    home = lambda t: not any(a <= t < b for a, b in AWS)
    gen_ok = lambda t: 6 <= datetime.fromtimestamp(t, TZ).hour < 22
    in_win = home(ts) and gen_ok(ts)
    t22 = now.replace(hour=22, minute=0, second=0, microsecond=0).timestamp()
    w0_end = min([t22] + [a for a, b in AWS if a > ts]) if in_win else ts
    # začátek příštího okna (aspoň hodinu doma a 6–22)
    # 6.203 (Petr 3. 12.: „proč nenabízí v poledne oba nabít?“ – doma přesně 13:00–14:00): stačí být doma celou hodinu;
    # zkouší se i přesné časy návratů (krok po 10 min od teď by návrat ve 13:00 minul)
    w1 = None
    cand_ = sorted({w0_end + k * 600 for k in range(int(72 * 3600 / 600))} |
                   {b for a, b in AWS if w0_end <= b < ts + 72 * 3600})
    for t in cand_:
        if home(t) and gen_ok(t) and all(home(t + x) and gen_ok(t + x) for x in (1800, 3540)):
            w1 = t
            break
    if w1 is None:
        w1 = ts + 72 * 3600
    # 6.524 (Petr 26. 12.: „ráno před odjezdem se nabije a je to“ – „ano“): teď nabíjet nejde, ale do příštího celého okna je ještě kratší
    # chvíle doma mezi 6 a 22 h (7:15–7:45) → nabíjet jde i tam; jestli to stačí, spočítá nabíjení samo
    s0_ = None if in_win else next((t for t in cand_ if ts < t < w1 and home(t) and gen_ok(t)), None)
    s1_ = min([a for a, b in AWS if a > s0_] + [datetime.fromtimestamp(s0_, TZ).replace(hour=22, minute=0, second=0, microsecond=0).timestamp()]) if s0_ else 0
    # body, kdy jde zdroj přepnout (jen doma): teď, odjezdy, návraty, západ a východ slunce
    pts_ = {ts}
    for a, b in AWS:
        if ts < a < w1:
            pts_.add(a)
        if ts < b < w1:
            pts_.add(b)
    d_ = now.date()
    bed_ts = set()                                       # 5.221: od spaní do rána přepnout nejde
    while datetime(d_.year, d_.month, d_.day, tzinfo=TZ).timestamp() < w1:
        r_, z_ = sun_times(cfg["sirka"], cfg["delka"], d_)
        ev_ = []                                         # 5.203: i večer a před spaním (doma jde přepnout)
        for key_, dflt in (("den_do", "22:00"), ("chladnuti_spat", "0:00")):
            try:
                h_, m_ = bed_time(cfg, d_) if key_ == "chladnuti_spat" else (int(x) for x in str(cfg.get(key_) or dflt).split(":")[:2])
                ev_.append(datetime(d_.year, d_.month, d_.day, h_, m_, tzinfo=TZ) + (timedelta(days=1) if h_ < 6 else timedelta()))
                if key_ == "chladnuti_spat":
                    bed_ts.add(ev_[-1].timestamp())
            except ValueError:
                pass
        for x in (r_, z_, *ev_):
            if x and ts < x.timestamp() < w1 and home(x.timestamp()):
                pts_.add(x.timestamp())
        d_ += timedelta(days=1)
    # 5.217 (Petr: doma jde přepnout kdykoli): i chvíle, kdy solár přestane stačit (výroba podle předpovědi klesne pod
    # spotřebu chaty) – „jeď na solár, dokud nabíjí, pak na River“
    sun0 = False                                         # teď solár stačí (do bodu, kdy přestane)
    if home(ts):
        t_ = ts
        while t_ < min(w1, ts + 16 * 3600):
            pr_ = M["prod_ah"](t_, 600)
            if pr_ < 0.5 * M["load_a"](t_) * 600 / 3600:     # 5.220: panely kryjí míň než polovinu průměrné spotřeby (i s lednicí)
                if t_ >= ts + 600 and home(t_):
                    pts_.add(t_)
                    sun0 = True
                break
            t_ += 600
    # 6.464 (Petr 20. 12.: „chtěl jsem, aby se malá River zahrnula do plánu a řekl sám, kdy ji nabít“): když není plná,
    # nabíjí se s velkými (rozpočet generátoru ji odečte, gen_rates) a rada to řekne
    sm_g_ = gen_small(data, cfg)
    sm_and_ = f" a malou ({sm_g_['soc']:.0f} %)" if sm_g_ else ""
    # 6.545 (Petr 28. 12.: „ano“): konec při první plné (6.508) – jediné místo textu pro všechny rady; dřív „dokud se nabíjejí obě“
    first_txt_ = f", dokud nebude první {'velká' if sm_g_ else 'z nich'} plná"
    # 6.450 (Petr 19. 12.: „když jsem doma, ať se přepojuje z jedné River na druhou tak, aby při nabíjení měly cca stejně“):
    # plán přepíná jen na hranicích úseků – přidá se okamžik, kdy plnější River (kdyby jela sama) klesne na úroveň té druhé,
    # počítáno od teď a od chvíle, kdy přestane stačit solár (západ). Je to jen MOŽNOST přepnutí navíc; zda ji plán využije,
    # rozhodne výpočet (bezpečnost, solár, vyrovnání při začátku nabíjení).
    try:
        big_ = sorted((k for k in RV if (RV[k].get("cap") or 0) >= 500 and RV[k].get("soc") is not None), key=lambda k: -RV[k]["soc"])
        if home(ts) and len(big_) >= 2:
            kf_, ke_, add_b = big_[0], big_[-1], []
            dwh_ = (RV[kf_]["soc"] - RV[ke_]["soc"]) / 100 * RV[kf_]["cap"]
            z0_ = sun_times(cfg["sirka"], cfg["delka"], now.date())[1]
            for st_b in {ts, *([z0_.timestamp()] if z0_ and z0_.timestamp() > ts else [])}:
                acc_, t_b = 0.0, st_b
                while acc_ < dwh_ and t_b < w1:
                    acc_ += (M["load_w"](t_b) or 0) / 6
                    t_b += 600
                # bod vyrovnání i hodiny po něm (druhá River pak taky ubývá – přesný okamžik závisí na začátku nabíjení,
                # který plán teprve hledá); nejvýš 4 body, ať výpočet zůstane rychlý
                for h_b in range(4):
                    t_bb = t_b + h_b * 3600
                    if dwh_ >= 50 and ts + 3600 <= t_bb < w1 and home(t_bb) and not any(abs(t_bb - x) < 1800 for x in pts_):
                        pts_.add(t_bb)
                        add_b.append(t_bb)
            print(f"Plán – vyrovnání River: {pn_(RV[kf_]['name'])} {RV[kf_]['soc']:.0f} %, {pn_(RV[ke_]['name'])} {RV[ke_]['soc']:.0f} % → přepnutí navíc možné v "
                  + (", ".join(datetime.fromtimestamp(x, TZ).strftime("%H:%M") for x in sorted(add_b)) or "–"))
    except Exception as e_:
        print("Plán – vyrovnání River:", e_)
    # 6.452 (Petr 20. 12.: „proč dnes nepřepojuju na solár?“): přes den smí solár až na šetrnou hranici (6.28), ale plán přepíná jen
    # na hranicích úseků – úsek 09:23–16:01 byl na solár celý moc dlouhý (hranici by podlezl ve 14:13), tak plán vzal River celý
    # den. Přidá se okamžik, kdy solár (kdyby jel od teď) dojde na šetrnou hranici – solár pak může jet do té doby a pak River.
    try:
        if home(ts):
            fs_pct_ = lambda t: sol_floor_pct(cfg, False, M["prod_ah"](t, 600) > 0)     # 6.476: doma při výrobě 35 #, jinak 50 #
            fs_ = max(0.0, (fs_pct_(ts) - M["alarm_soc"]) / 100 * M["cap"])
            top_ = M["ah_now"] + M["room"]
            L_, t_f = M["ah_now"], ts
            while L_ > fs_ and t_f < w1:
                L_ = min(L_ + M["prod_ah"](t_f, 600), top_) - M["load_a"](t_f) * 600 / 3600
                t_f += 600
                fs_ = max(0.0, (fs_pct_(t_f) - M["alarm_soc"]) / 100 * M["cap"])
            t_f -= 600                               # poslední krok ještě nad hranicí
            if M["ah_now"] > fs_ and ts + 3600 <= t_f < w1 and home(t_f) and not any(abs(t_f - x) < 1200 for x in pts_):
                pts_.add(t_f)
                print(f"Plán – solár na šetrnou hranici: možné přepnutí v {datetime.fromtimestamp(t_f, TZ):%H:%M}")
    except Exception as e_:
        print("Plán – solár na šetrnou hranici:", e_)
    # 6.487: okamžiky přepnutí z drženého plánu (minulý běh) zůstanou možnými hranicemi úseků – jinak by držený plán nešel zopakovat
    for a_, _c in ((st.get("plan_hold") or {}).get("tl") or [])[1:]:
        if ts + 600 < a_ < w1 and not any(abs(a_ - x) < 300 for x in pts_):
            pts_.add(a_)
    bounds = sorted(pts_) + [w1]
    segs = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1) if bounds[i + 1] - bounds[i] >= 300]
    segs = segs or [(bounds[0], bounds[-1])]       # 6.528: méně než 5 min do konce okna (těsně před návratem) – jeden krátký úsek, dřív výpočet plánu spadl
    # 6.439 (Petr 19. 12.: „řekli jsme si, že dnes solár – když to jde, tak solár, šetří to peníze“; pravidlo 6.28: v zimě přes den
    # solár až na šetrnou hranici, noční hranice „plná − zítřejší přebytek“ jen BEZ SLUNCE = večer a noc): den = slunce nad obzorem,
    # ne „panely něco vyrábějí“ (při zatažené obloze v prosinci vyrábějí ~0 → celý den se bral jako noc a solár plán nepoužil).
    # Jedno místo pro výpočet (hranice) i odhad (volba soláru).
    _sun_c = {}

    def sun_up(t_):
        d_ = datetime.fromtimestamp(t_, TZ).date()
        if d_ not in _sun_c:
            r_, z_ = sun_times(cfg["sirka"], cfg["delka"], d_)
            _sun_c[d_] = (r_.timestamp(), z_.timestamp()) if r_ and z_ else (0, 0)
        return _sun_c[d_][0] <= t_ < _sun_c[d_][1]

    # průběh po 10 min (stejný pro všechny varianty)
    steps, dayf = [], []
    for a, b in segs:
        t, row = a, []
        while t < b:
            dt = min(600, b - t)
            pr_ = M["prod_ah"](t, dt)
            row.append((pr_, M["load_a"](t) * dt / 3600, M["idle_a"] * dt / 3600, M["load_w"](t) * dt / 3600))
            t += dt
        steps.append(row)
        dayf.append([sun_up(a + j * 600) for j in range(len(row))])
    top = M["ah_now"] + M["room"]
    use = river_usage(data, now)
    srcs = ["s"] + list(RV)
    inv = data.get("inverter") or {}
    cs_ = inv_src(inv, cfg) if inv and ts - inv.get("t", 0) < 1800 else None
    conn = (data.get("river_sup") or {}).get("sn")
    cur = "s" if cs_ == "s" else conn if cs_ == "r" and conn in RV else None

    # 5.209: solár přednostně jen do šetrné hranice (baterie_setrna_pct, 50 #); když to jinak nejde, až k alarmu
    floor_s = max(0.0, ((cfg.get("baterie_setrna_pct") or 50) - M["alarm_soc"]) / 100 * M["cap"])
    # 5.219 (Petr): baterii vybíjet (výroba < spotřeba – odpoledne, večer, v noci) jen tolik, kolik zítra panely doplní
    # navíc nad spotřebu chaty. Jinak je lepší jet z River a výrobu brát rovnou (bez ztrát nabíjení a vybíjení baterie).
    floor_x, sur_ = strict_floor(M, cfg, now, floor_s)

    # 5.221 (Petr): úseky, kdy přepnout nejde (noc od spaní, pryč) – River na ně ať má co největší rezervu
    fixed = [(not home(a)) or a in bed_ts for a, b in segs]

    # 6.7 (Petr: „není lepší nechat chatu na River, ať je solární baterie plnější? každý třetí den se pak může zapnout“):
    # z River na solár až když je baterie skoro plná (solar_start_pct, 90 #) – do té doby jde celá výroba do baterie.
    # Když už chata na soláru jede, jede dál (do šetrné hranice). Jen když to jinak nejde, solár i dřív.
    # 6.77 (Petr: „úspora peněz při zachování zdraví baterie“ – doma přes den na solár i pod 90 #, panely krmí chatu přímo):
    # hranice 90 # pro přepnutí z River na solár zrušena; zdraví baterie hlídá dobíjení do plna (fullplan) – v takový den
    # plán doma přes den solár nenabízí, dokud baterie nedojde do Float
    start_L = 0.0
    fullchg_w = bool((data.get("fullplan") or {}).get("cur")) and (data.get("last_full") or 0) < ts - 12 * 3600
    # 6.497 (Petr 23. 12.: „dobíjí se, dokud se dobíjí – trvá do nabití“; „v noci nezapojujeme solár“): dobíjení do plna zakáže
    # solár doma až do Float – i večer, v noci a další dny (dřív jen do dnešního západu slunce → „zítra v 08:00 přepni na solár“
    # uprostřed třídenního dobíjení). Konec = Float (fullplan skončí); plán ani odhad ho dopředu neznají → zákaz na celý průběh
    fc_end = ts + 14 * 86400 if fullchg_w else 0
    # 6.437: kdy plán (výpočet i odhad) solár pro chatu nebere – jedno místo: šetření soláru na odjezd (6.240/6.295) a den dobití
    # do plna, když jsem doma (6.77; dřív ho odhad neznal → „do 10:53 přepni na solár“ v den dobití)
    # 6.505 (Petr 24. 12.: „první zákon je, že energie nedojde; šetřit solár až pod tím – ale plán nemůže znát, co budu dělat,
    # ať mi dá na výběr“): SOLX_ = výjimka ze šetření soláru – jen pro výpočet možnosti „vzít solár“ a když ji Petr zvolil
    SOLX_ = [False]
    sol_blk = lambda t_, away_: (not SOLX_[0]) and bool((sv_end and t_ < sv_end) or (fc_end and not away_ and t_ < fc_end))
    if (st.get("decide_sol") or 0) > ts and cur == "s":
        SOLX_[0] = True                                                  # Petr zvolil „vzít solár“ (přepnul na něj) – plán ho nevrací
        print("Rozhodni: zvolen solár – šetření soláru do " + datetime.fromtimestamp(st["decide_sol"], TZ).strftime("%H:%M") + " neplatí")
    elif (st.get("decide_sol") or 0) and (st["decide_sol"] <= ts or cur != "s"):
        st.pop("decide_sol", None)
    sv_dep = (st.get("sol_save") or {}).get("dep") or 0                    # 6.240: šetření soláru do odjezdu
    sv_end = sol_cut(st, cfg, now) if sv_dep else 0                       # 6.339: … jen do začátku úseku pryč + spaní
    if sv_end and sv_end != sv_dep:
        print(f"Šetření soláru: odjezd {datetime.fromtimestamp(sv_dep, TZ):%d.%m. %H:%M} je ve spaní / pryč od "
              f"{datetime.fromtimestamp(sv_end, TZ):%d.%m. %H:%M} → solár je pro chatu od {datetime.fromtimestamp(sv_end, TZ):%H:%M}")
    # 6.75 (Petr: „ráno odjedu na solár, přijedu pozdě a baterie bude třeba na 49 # – to je v pořádku, jinak by výroba
    # propadla; pod ~20 # se ale dostat nesmí“): když jsem pryč, smí solár až na solar_pryc_pct (25 # = alarm + rezerva),
    # bez noční hranice – přepnout stejně nejde a každá Wh ze soláru je Wh, kterou neplatí River
    away_seg = [any(a <= s0 < b for a, b in AW) for s0, s1 in segs]
    floor_aw = max(0.0, (sol_floor_pct(cfg, True, True) - M["alarm_soc"]) / 100 * M["cap"])     # 6.482: pryč jen při výrobě
    floor_dv = max(0.0, (sol_floor_pct(cfg, False, True) - M["alarm_soc"]) / 100 * M["cap"])     # 6.476: doma při výrobě
    # 6.426: do odjezdu zbývá míň než hodina → na River se kvůli tomu přepínat nemá smysl (pravidlo 1 h), solár smí dojet
    aw_after = [any(away_seg[k] and segs[k][0] - segs[i_][0] < 3600 for k in range(i_ + 1, len(segs))) for i_ in range(len(segs))]
    # 6.75 (Petr: „když plán počítal s tím, že přepnu, a já to neudělal, musí se změnit podle aktuální situace – vždycky“):
    # rada „přepni teď na X“ nesplněná přes hodinu → do přepnutí (nebo do konce dne) plán s X v úsecích, kdy jsem doma
    # a vzhůru, nepočítá (počítá s tím, na čem chata jede); pokud pak River nevystačí, poradí nabít
    ign_ = st.get("wp_ign") or {}
    if ign_ and (ign_.get("cur") != cur or ign_.get("d") != now.strftime("%Y-%m-%d")):
        st.pop("wp_ign", None)
        ign_ = {}
    excl_ = ign_.get("to")
    if excl_:
        print(f"Plán: rada přepnout na {'solár' if excl_ == 's' else pn_((RV.get(excl_) or {}).get('name', excl_))} se nesplnila – počítá se bez ní")

    nxb_ = min((a for a, b in AWS if a > ts), default=float("inf"))     # 6.191: příští spaní / odjezd
    # 6.194 (Petr: „nejdu spát vždy v 0:00 – když mám přepnout River a jdu spát později, ať rada platí dál“): rada „před
    # spaním přepni na X“ platí, dokud nepřepnu nebo nevstanu; plán v tu dobu bere přepnutí na X jako možné hned
    sa_ = st.get("sleep_adv") or {}
    late_to = sa_.get("to") if (sa_ and sa_.get("a", 0) <= ts < sa_.get("b", 0) and cur in srcs
                                and sa_.get("to") in srcs and sa_.get("to") != cur) else None

    pre_force = None       # 6.344: (River, do kdy) – před nabíjením obou do plna na dlouhou pauzu jede chata z plnější River

    WHYD_ = {}          # 6.509: v čem se plán liší od nejlepší varianty bez přepnutí (do logu – důvod jde ověřit)
    WHY_ = {}           # 6.466: proč plán v úseku j přepíná – z porovnání s nejlepší variantou bez toho přepnutí (tuple(plán) → {j: text})

    # 6.487 (Petr 22. 12.: „jak je možné, že dostanu v jednu chvíli dvě různé rady? Každý den řeším x nesmyslných rad“; „ano,
    # udělej vše“): RADA DRŽÍ – plán z minulého běhu (zdroj po čase) platí dál, dokud se nezmění něco skutečného: kalendář /
    # poloha / spaní (začátky úseků a kde jsem), nabíjení (které River se nabíjejí), zdroj chaty jinak, než plán čekal – nebo
    # dokud by držený plán nevyšel či byl méně bezpečný (rezervy na spaní / odjezd). Jinak se nepřepočítává od nuly.
    chg_k_ = sorted(str(r_.get("sn") or "")[-6:] for r_ in rivers_charging(data))
    # klíč = kde jsem kdy (změny doma / pryč / spím z kalendáře, polohy a spaní) + začátek příštího okna generátoru; pomocné hranice
    # (šetrná hranice soláru, vyrovnání River) se mění každý běh, proto se do klíče nepočítají
    key_ = []
    for i_ in range(1, len(segs)):
        k_ = [int(segs[i_][0] // 600), int(bool(away_seg[i_])), int(bool(home(segs[i_][0])))]
        if k_[1:] != [int(bool(away_seg[i_ - 1])), int(bool(home(segs[i_ - 1][0])))]:
            key_.append(k_)
    key_.append([int(w1 // 600), -1, -1])
    nv_ = data.get("navic") or {}
    if (nv_.get("do") or 0) > ts and nv_.get("w"):         # 7.24: „Něco navíc“ začalo / změnilo se → plán znovu
        key_.append([int(nv_["do"] // 600), -2, int(nv_["w"])])
    H0_ = st.get("plan_hold") or {}
    HOLD_P, hold_why_ = None, ""
    if H0_.get("tl"):
        src_at_ = lambda t: next((c_ for a_, c_ in reversed(H0_["tl"]) if a_ <= t + 1), H0_["tl"][0][1])
        hk_ = [k_ for k_ in (H0_.get("key") or []) if k_[0] * 600 > ts]
        if hk_ != [k_ for k_ in key_ if k_[0] * 600 > ts]:
            hold_why_ = "změnil se kalendář / poloha / spaní / něco navíc"
        elif (H0_.get("chg") or []) != chg_k_:
            hold_why_ = "začalo nebo skončilo nabíjení"
        elif cur and cur != H0_.get("cur") and cur != src_at_(ts):
            # 6.489 (Petr 22. 12.: „dřívější přepnutí před odjezdem uznat jako splněnou radu, ale ověřit, že neohrozí další
            # průběh – pokud ano, plán přepočítat“): přepnuto dřív na zdroj DALŠÍHO kroku drženého plánu → držený plán s tím
            # přepnutím posunutým na teď; ověří ho hledání níž (vychází a je stejně bezpečný), jinak se počítá znovu
            nx_ = next(((a_, c_) for a_, c_ in H0_["tl"] if a_ > ts), None)
            if nx_ and nx_[1] == cur:
                H0_ = dict(H0_, tl=[[int(ts), cur]] + [[a_, c_] for a_, c_ in H0_["tl"] if a_ > nx_[0]], early=1)
                src_at_ = lambda t: next((c_ for a_, c_ in reversed(H0_["tl"]) if a_ <= t + 1), H0_["tl"][0][1])
                HOLD_P = [src_at_(sg_[0]) for sg_ in segs]
            else:
                hold_why_ = "chata jede z jiného zdroje, než plán čekal"
        elif src_at_(ts) not in srcs + ["s"]:
            hold_why_ = "zdroj z plánu není k dispozici"
        else:
            HOLD_P = [src_at_(sg_[0]) for sg_ in segs]
    DEC_ = {}           # 6.505: plán (tuple) → stejně (ne)bezpečný plán s méně přepnutími (plán, nejníž %, přepnutí)
    MG_ = {}            # 6.505: plán (tuple) → (nejníž % River na spaní / odjezd, přepnutí)
    HOLD_BY = {}        # 6.487: plán (tuple) → jak dopadl držený plán v hledání, které ho vybralo ("used" / "fail" = (úsek, zdroj, čas, proč))

    # 6.518 (Petr 25. 12.: „pokud existuje místo, které něco počítá jinak, musíme ho opravit“): JEDINÝ výpočet nabíjení velkých River
    # z generátoru po krocích 10 min – hledání plánu, průběh plánu i odhad volají totéž. Dřív dvě kopie: hledání nabíjelo i zítra
    # ráno (průběh jen do konce tohoto okna generátoru), od jiného začátku než rada a jen vybranou River (průběh obě).
    chg_win_ = lambda t: ((in_win and t < w0_end) or (s0_ is not None and s0_ <= t < s1_)) and home(t) and gen_ok(t)   # okno generátoru, ve kterém právě jsem (6.524: nebo nejbližší kratší)

    # 6.532 (Petr 26. 12.: „teď stačí nabít tak, aby červená vydržela do půlnoci a pak se přepne na žlutou; ráno se nabijí obě, až budou mít
    # zhruba stejně“; „za plně nabité pro vynechání z nabíjení považujme 95 % a více“): nabíjí se jen jedna velká River (druhá má ≥ 95 %)
    # → cíl = rezerva + spotřeba chaty do nejbližšího spaní / odjezdu, po 5 %. Jediné místo; platí s příznakem first („neplýtvat“):
    # dvě → konec při první plné (6.508), jedna → konec na cíli. Když by to nebylo stejně bezpečné, nabíjí se do plna (jako u 6.508)
    def chg_goal(k, t):
        b_ = min((a for a, b in BLK if a > t), default=None)
        if b_ is None:
            return 100.0
        wh_ = sum(M["load_w"](x) for x in range(int(t), int(b_), 600)) / 6
        return float(min(100, math.ceil((float(cfg.get("river_rezerva_noc_pct") or 15) + wh_ / max(1.0, RV[k]["cap"]) * 100) / 5) * 5))

    def goal_txt_(k, t):
        """text cíle: „ asi na 45 %, ať vydrží do 00:00“"""
        g_, b_ = chg_goal(k, t), min((a for a, b in BLK if a > t), default=None)
        return f" asi na {g_:.0f} %, ať vydrží do {hmd(b_, now)}" if b_ and g_ < 100 else " do plna"

    def chg_step(t, soc, act, start, ok, first=False, tgt=100.0, goal=None, real=None):
        """Jeden krok: soc = stav River (změní se), act = které se nabíjejí, start = od kdy, ok(t) = smí běžet generátor.
        Plná = 99 % (6.244); first = konec, jakmile je první plná (6.508) – přírůstek v posledním kroku dostanou obě (6.512).
        Vrací, které se nabíjejí dál."""
        if not act or t < start:
            return act
        if not ok(t):
            return frozenset()
        if first and len(act) == 1 and len(RV) > 1:         # 6.532: sama → jen na cíl (dvě skončí už při první plné)
            tgt = min(tgt, goal if goal is not None else chg_goal(next(iter(act)), start))
        full = min(tgt, 99.0)
        act = frozenset(k for k in act if soc[k] < full)
        rt = gen_rates(cfg, st, data, {k: (full - soc[k]) / 100 * RV[k]["per100"] for k in sorted(act)})   # 6.464
        if real and act <= set(real):                      # 6.546: nabíjení, které běží – kolik River opravdu berou (chg_end)
            rt = real
        for k in act:
            soc[k] = min(tgt, soc[k] + rt.get(k, 0) / 6 / max(1.0, RV[k]["per100"]) * 100)
        left = frozenset(k for k in act if soc[k] < full)
        return frozenset() if first and left != act else left

    # 6.519 (Petr 25. 12.: „takže tohle zapracuješ také“): nabíjení po sobě – to, které už běží, a další, které plán potřebuje potom
    def chg_run(t, soc, state, runs, ok):
        """state = (které se teď nabíjejí, kolik nabíjení už začalo), runs = [(River, od kdy, na kolik %, jen dokud obě)]."""
        act, q = state
        if not act and q < len(runs) and t >= runs[q][1] and ok(t):
            # 6.532: při úsporném nabíjení (first) se River od 95 % bere jako nabitá; do plna se dobíjejí obě (dlouhý odjezd – každé %)
            # a běžící nabíjení (5. údaj) se už nemění
            act, q = frozenset(k for k in runs[q][0] if soc[k] < 95 or len(runs[q]) != 4 or not runs[q][3]), q + 1
        if act:
            c = runs[q - 1]
            act = chg_step(t, soc, act, c[1], ok, len(c) > 3 and bool(c[3]), c[2], c[4] if len(c) > 4 else None,
                           c[5] if len(c) > 5 else None)
        return act, q

    def _search(soc0, floor=0.0, sun=False, minrun=True, dis=None, st0=True, chg=None, res_=None):
        rs_ = res if res_ is None else res_
        runs_ = list(chg) if isinstance(chg, list) else [chg] if chg else []      # 6.519: jedno nebo víc nabíjení po sobě
        hold_ = {}      # 6.487: držený plán v tomto hledání
        amin_ = {}      # 6.466: (úsek, zdroj) → nejméně Wh z River ze všech bezpečných plánů s tímhle zdrojem v úseku
        # 6.242 (Petr: „animovaný plán vůbec nesimuluje realitu“ – rada „nabij obě, začni nejpozději ve 20:00“, ale ŽLUT
        # 13 % došla ve 12:57): chg = (River, od kdy, na kolik %) – nabíjení se počítá v čase (doma, 6–22, chg_w), do té
        # doby chata River vybíjí. Dřív se River „nabila“ hned na začátku plánu a nejpozdější začátek byl jen konec okna − doba.
        cands, cmin = [], [float("inf")]

        def rec(i, L, soc, plan, used_wh, mg=100.0, dr=0.0, lv=False, pc=None, act=(frozenset(), 0)):
            if i == len(segs):
                if lv:
                    if HOLD_P and list(plan) == HOLD_P:
                        hold_.setdefault("fail", (len(plan) - 1, "s", segs[-1][0], "solár pod hranicí nedojel do odjezdu"))
                    return                       # 6.426: solár pod hranicí doma a nedojel do odjezdu
                sw = sum(1 for j in range(1, len(plan)) if plan[j] != plan[j - 1]) + (1 if cur and plan and plan[0] != cur else 0)
                # 5.217 (Petr): jedna River ať zůstane co nejplnější (na noc / odjezd, kdy přepnout nejde) – nejdřív se bere ta načatá
                # 5.218 (Petr): přepínat na méně než hodinu nemá smysl – každý úsek se stejným zdrojem aspoň 1 h (kromě posledního)
                if minrun:
                    a0_ = segs[0][0]
                    for j in range(1, len(plan) + 1):
                        if j == len(plan) or plan[j] != plan[j - 1]:
                            # 6.487 (Petr 22. 12.: „v jednu chvíli dvě různé rady“ – ve 12:53 „ve 14:00 přepni na ČERV“, ve 13:03
                            # „přepni teď“): zůstat na tom, z čeho chata jede, není přepnutí – první úsek na současném zdroji
                            # smí být kratší než hodina (dřív 57 min do odjezdu = „méně než hodina“ → přepnout hned)
                            if j < len(plan) and segs[j][0] - a0_ < 3600 and not (a0_ == segs[0][0] and plan[0] == cur):
                                return
                            if j < len(plan):
                                a0_ = segs[j][0]
                keep = -round(max(soc.values()) / 5) if soc else 0
                bal = sum(use.get(k, 0.0) * u for k, u in used_wh.items())
                # 5.218 (Petr): nejdřív co nejméně z River (plyn), pak ať jedna River zůstane co nejplnější (vydrží noc / odjezd),
                # pak co nejméně přepnutí, při rovnosti víc z méně používané
                # 5.221 (Petr): River na noc / odjezd (kdy přepnout nejde) ať má co největší rezervu – načatá jede, dokud jde přepínat
                # 5.291 (Petr: „jedna River vybitá, druhá plná – generátor pak nabíjí jen jednu, na půl výkonu, to je
                # nehospodárné“): bezpečnost je podmínka, ne cíl – River na úsek, kdy nejde nic udělat (spaní / pryč), musí
                # mít na konci aspoň rezervu (river_rezerva_noc_pct, 15 %); mezi bezpečnými plány ať jsou k oknu generátoru
                # obě River co nejvíc vybité (nabíjí se obě najednou), hrubě nad počtem přepnutí, jemně pod ním
                mg_min = float(cfg.get("river_rezerva_noc_pct") or 15)
                short = max(0, round((mg_min - mg) / 5 + 0.49)) if mg < mg_min else 0
                # 6.450 (Petr 19. 12.: „když jsem doma, ať se přepojuje z jedné River na druhou tak, aby v okamžiku nabíjení
                # měly cca stejně“; max. příkon 870 W → když je jedna plná, druhá se nabíjí sama a generátor jede na půl): River
                # se porovnávají v okamžiku ZAČÁTKU nabíjení (pc), ne na konci plánu – po nabití mají obě ~100 % a vyrovnání
                # tak dřív při plánovaném nabíjení nepůsobilo. Bezpečnost (rezervy) zůstává podmínkou, solár se kvůli tomu nebere.
                hi_ = max((pc or soc).values()) if (pc or soc) else 0
                # 6.31 (Petr: „nebylo by lepší solár ráno a přes den? i to málo, co vyrobí, jde rovnou do spotřebičů“): když
                # dvě varianty berou z River skoro stejně (po 100 Wh), vyhraje ta, kde solár jede, když panely vyrábějí (dr = Ah
                # výroby spotřebované rovnou, bez ztrát nabíjení a vybíjení baterie); solár do noci jen když to jinak nejde
                wh_ = sum(used_wh.values())
                # 6.452 (Petr 20. 12.: „proč dnes nepřepojuju na solár? když to jde, tak solár – šetří to peníze“): méně Wh z River
                # (po 50 Wh) má přednost před vyrovnáním River (hi_ = nejvyšší stav River – nižší znamená víc vybité River, takže
                # vyrovnání dřív vybíralo River místo soláru, až o 100 Wh). Vyrovnání mezi River (stejně Wh) platí dál.
                # 6.470 (Petr 21. 12.: „když jsou varianty rovnocenné, je lepší jet ze soláru – omezíme ztráty ukládáním“; v 9:43 se
                # plán kvůli ~3 Wh otočil ze soláru na ŽLUT): výroba rovnou do spotřeby a Wh z River se neporovnávají zaokrouhlené
                # (i malý rozdíl přeskočil hranici zaokrouhlení), ale s tolerancí 50 Wh v _pick_; rest = bezpečnost + zbytek pořadí
                # 6.494 (Petr 23. 12.: „ČERV teď, za hodinu zpátky na ŽLUT“ – „souhlasím“): méně přepnutí má přednost před
                # vyrovnáním River k nabíjení – vyrovnání dělá začátek nabíjení (obě kolem 20 %), ne přepínání tam a zpátky
                rest = (short, -round(mg / 5) if short else 0, sw, round(hi_ / 20), round(hi_ / 5), bal, wh_)
                for j_a, c_a in enumerate(plan):
                    if wh_ < amin_.get((j_a, c_a), float("inf")):
                        amin_[(j_a, c_a)] = wh_
                if HOLD_P and list(plan) == HOLD_P:      # 6.487: držený plán vychází
                    hold_["hit"] = (wh_, rest, list(plan), L, dict(soc), mg, dr * 12.8)
                if wh_ <= cmin[0] + 100:                 # tolerance 100 Wh (ne zaokrouhlení – to dělilo skoro stejné varianty)
                    cands.append((wh_, rest, list(plan), L, dict(soc), mg, dr * 12.8))   # mg = nejníž River na spaní / odjezd; dr ve Wh
                    if wh_ < cmin[0]:
                        cmin[0] = wh_
                        cands[:] = [c_ for c_ in cands if c_[0] <= wh_ + 100]
                return
            # 6.37: „teď“ (i == 0) přepnout jde, jen když jsem doma a vzhůru – pryč / ve spánku jede chata dál z toho, z čeho jede
            choices = srcs if home(segs[i][0]) or home(segs[i][0] - 60) or (i == 0 and cur not in srcs) else \
                [plan[-1]] if plan else [cur]   # při odjezdu ještě přepnout jde
            if i == 0 and late_to and not home(segs[0][0]):
                choices = [cur, late_to]                                         # 6.194: přepnutí po čase spaní
            on_s = (plan[-1] == "s") if plan else (cur == "s")
            if sol_blk(segs[i][0], away_seg[i]):
                choices = [c_ for c_ in choices if c_ != "s"] or choices            # 6.77 / 6.240: sol_blk
            # 6.240: šetření soláru na dlouhý odjezd; 6.295 (Petr: „radí to solár, což jsme kvůli sobotě zakázali“ – plán
            # dával solár na krátké „pryč“ zítra 6–12 před dlouhým odjezdem): platí i pro krátké odjezdy před ním
            # (6.437: obojí v sol_blk výš)
            # 6.191 (Petr 0:48: „solár je na polovině a mám přepínat na solár?“ – rada „přepni na ŽLUT“ se hodinu neplnila,
            # plán ji pak nesměl použít ani před spaním a zbyl jen solár): nesplněná rada neplatí poslední hodinu před
            # spaním / odjezdem – tehdy plán zase smí radit kteroukoli River
            if excl_ and not fixed[i] and segs[i][0] < nxb_ - 3600:
                choices = [c_ for c_ in choices if c_ != excl_] or choices            # 6.75: nesplněná rada
            if pre_force and segs[i][0] < pre_force[1] and pre_force[0] in choices:
                choices = [pre_force[0]]                                         # 6.344: do nabíjení z plnější River
            # 6.76 (Petr: „důležitější je úspora peněz při zachování zdraví baterie“): při odjezdu (úsek, kdy jsem pryč) 90 #
            # neplatí – na solár, kdykoli to vyjde levněji a baterie nespadne pod solar_pryc_pct
            if st0 and not on_s and L < start_L and not away_seg[i]:
                choices = [c_ for c_ in choices if c_ != "s"] or choices      # 6.7: z River na solár až od solar_start_pct
            if sun and i == 0 and (on_s or not st0 or L >= start_L) and not sol_blk(segs[i][0], away_seg[i]):
                choices = ["s"]                          # 5.217: dokud solár stačí, jede solár (6.455: ne přes zákaz sol_blk – den dobití / šetření)
            if HOLD_P and plan == HOLD_P[:i] and HOLD_P[i] not in choices:
                hold_.setdefault("fail", (i, HOLD_P[i], segs[i][0], "pravidlo plánu ho v tom úseku nepovoluje"))
            for c in choices:
                if lv and c != "s":
                    continue                         # 6.426: běh soláru pod hranicí musí pokračovat do odjezdu
                L2, s2, ok, wh, dr2, lv2, pc2, act2 = L, dict(soc), True, 0.0, dr, lv, pc, act
                hf_ = ""
                for j_s, (pr, la, ia, lw) in enumerate(steps[i]):
                    if runs_:
                        t_c = segs[i][0] + j_s * 600
                        if pc2 is None and t_c >= runs_[0][1] and chg_win_(t_c):
                            pc2 = {k_c: s2[k_c] for k_c in runs_[0][0]}            # 6.450: stav River při začátku nabíjení
                        act2 = chg_run(t_c, s2, act2, runs_, chg_win_)
                    if c == "s":
                        dr2 += min(pr, la)
                        Lp_ = L2
                        L2 = min(L2 + pr, top) - la
                        # 5.216/5.219/5.220: pod hranicí jen když se nabíjí; „zítřejší přebytek“ (dis) jen když panely kryjí míň
                        # než polovinu spotřeby – jinak jde většina výroby rovnou do chaty a baterie doplácí málo (šetrná hranice)
                        # 6.75: pryč → až k solar_pryc_pct (bez noční hranice); doma bez slunce → plná − zítřejší přebytek
                        # 6.476: doma, když panely vyrábějí → hranice sol_floor_pct (35 #); bez výroby jako dřív
                        # 6.482: hranice pryč jen když panely vyrábějí – bez výroby i pryč jako doma (šetrná / bez slunce)
                        fl_ = (min(floor, floor_aw) if away_seg[i] else min(floor, floor_dv)) if pr > 0 else \
                            dis if dis is not None and not dayf[i][j_s] else floor   # 6.439
                        if L2 < 0:
                            ok = False
                            hf_ = "solární baterie by došla"
                            break
                        if L2 < fl_ and L2 < Lp_:
                            # 6.426 (Petr 17. 12.): doma pod hranicí smí solár jet poslední hodinu před odjezdem, když běží dál až do
                            # odjezdu (tam platí hranice „pryč“) – hodnotí se celý běh, ne úsek (River na <1 h nemá smysl)
                            if aw_after[i] and pr > 0 and L2 >= floor_aw:      # 6.482: jen při výrobě
                                lv2 = True
                            else:
                                ok = False
                                hf_ = f"solár pod hranici {M['alarm_soc'] + fl_ / max(1.0, M['cap']) * 100:.0f} #"
                                break
                    else:
                        L2 = max(-1e9, min(L2 + pr, top) - ia)
                        s2[c] -= lw / max(1.0, RV[c]["cap"]) * 100
                        wh += lw
                        if s2[c] < rs_:
                            ok = False
                            hf_ = f"{rv_short(RV[c]['name'])} pod {rs_:.0f} %"
                            break
                if not ok and HOLD_P and plan == HOLD_P[:i] and c == HOLD_P[i]:
                    hold_.setdefault("fail", (i, c, segs[i][0] + j_s * 600, hf_))
                if ok:
                    uw = dict(used_wh)
                    if c != "s":
                        uw[c] = uw.get(c, 0.0) + wh
                    rec(i + 1, L2, s2, plan + [c], uw, min(mg, s2[c]) if c != "s" and fixed[i] else mg, dr2,
                        lv2 if (c == "s" and not away_seg[i]) else False, pc2, act2)
        rec(0, M["ah_now"], dict(soc0), [], {})
        if not cands:
            return None
        cc_ = [c_ for c_ in cands if c_[0] <= cmin[0] + 100]

        def _pick_(cc):
            """6.470 (Petr 21. 12.): výběr plánu po stupních – 1. bezpečnost (rezervy na spaní / odjezd), 2. víc výroby panelů
            rovnou do spotřeby, 3. méně Wh z River – u 2. a 3. je rozdíl pod 50 Wh rovnocenný; 4. při rovnosti chata teď ze
            soláru, když panely teď vyrábějí (bez ztrát ukládáním, i když bere o něco víc, než vyrábějí); 5. pak vyrovnání
            River, méně přepínání …
            Vrací (vybraný, stupeň → hranice) – hranice potřebuje i důvod rady."""
            b0_ = min(c_[1][:2] for c_ in cc)
            s1_ = [c_ for c_ in cc if c_[1][:2] == b0_]
            dmax_ = max(c_[6] for c_ in s1_)
            s2_ = [c_ for c_ in s1_ if c_[6] >= dmax_ - 50]
            wmin_ = min(c_[0] for c_ in s2_)
            s3_ = [c_ for c_ in s2_ if c_[0] <= wmin_ + 50]
            # přednost soláru jen když panely teď vyrábějí (Petr 21. 12.: „pokud ne, mizí důvod“) – stejný model výroby jako plán
            s4_ = ([c_ for c_ in s3_ if c_[2] and c_[2][0] == "s"] if pv_now_ else []) or s3_
            # 6.535 (Petr 27. 12. „udělej“): úplně stejné možnosti → pozdější přepnutí (před spaním / odjezdem); dřív první nalezená –
            # „ve 22:00 přepni“ místo „kdykoli do 00:00“ (Wh se srovnávají po 1 Wh – zbytek je jen chyba sčítání)
            late_ = lambda c_: -sum(segs[j][0] - ts for j in range(1, len(c_[2])) if c_[2][j] != c_[2][j - 1])
            return min(s4_, key=lambda c_: (*c_[1][2:5], round(c_[1][5], 3), round(c_[1][6]), late_(c_))), {"b0": b0_, "dmax": dmax_, "wmin": wmin_, "sol": s4_ is not s3_}

        pv_now_ = M["prod_ah"](ts, 600) > 0
        best_, lim_ = _pick_(cc_)
        hres_ = {k_: v_ for k_, v_ in hold_.items() if k_ == "fail"}
        if hold_.get("hit"):
            # 6.491 (rozbor 23. 12., Petr „D schvaluji“): držet jen plán, který je mezi rovnocennými variantami (kandidáti do
            # 100 Wh od nejlepšího – tolerance, kterou plán už používá); jinak by rada držela i výrazně horší plán
            in_tol_ = any(c_[2] == hold_["hit"][2] for c_ in cc_)
            if hold_["hit"][1][:2] <= lim_["b0"] and in_tol_:
                best_ = hold_["hit"]             # 6.487: držený plán vychází a je stejně bezpečný → rada drží
                hres_ = {"used": True}
            elif hold_["hit"][1][:2] > lim_["b0"]:
                hres_ = {"fail": (0, HOLD_P[0], ts, "méně bezpečný (rezerva na spaní / odjezd)")}
            else:
                hres_ = {"fail": (0, HOLD_P[0], ts, "o víc než 100 Wh z River horší než nejlepší plán")}
        w_, r_, p_, l_, s_, mgb_, dr_b = best_
        # 6.505 (Petr 24. 12.: „ať mi dá na výběr“): rezerva na spaní / odjezd nevyjde (short > 0) a stejně (ne)bezpečný plán má
        # méně přepnutí → plán sám nevybere, nabídne obě (plán s méně přepnutími = možnost a)
        MG_[tuple(p_)] = (mgb_, r_[2])
        if r_[0] > 0:
            # i horší rezerva – nad tvrdou mezí jsou všichni kandidáti; jednoduchá volba: možnost a) nejvýš jedno přepnutí
            alts_ = [c_ for c_ in cands if c_[1][2] < r_[2] and c_[1][2] <= 1]
            if alts_:
                a5_ = min(alts_, key=lambda c_: (c_[1][2], -c_[5]))
                DEC_[tuple(p_)] = (list(a5_[2]), a5_[5], a5_[1][2])
        # 6.466 (Petr 20. 12.: „přepoj na ČERV – proč se to radí?“; rada říkala jen „plán s tím počítá“): důvod každé změny
        # zdroje = v čem je vybraný plán lepší než nejlepší plán, který v tom úseku zůstane na předchozím zdroji (pořadí
        # stejné jako při výběru plánu – rest). Rozhodnutí plánu se tím nemění, jen se zapíše, proč.
        try:
            wy_, wyd_ = {}, {}
            nm_ = lambda c: "solár" if c == "s" else rv_short(RV[c]["name"])

            def sol_end_(j):
                """6.536 (Petr 27. 12.: „solár má teď 95 #, tak pod jakou hranici?“): proč plán dál nejede ze soláru – skutečná hranice"""
                if dis is not None and dis > floor + 0.5 and steps[j] and steps[j][0][0] <= 0:
                    return "panely už nevyrábějí a zítra by solární baterii nedoplnily – solár se šetří, chata jede z River"
                fl_ = (min(floor, floor_aw) if away_seg[j] else min(floor, floor_dv)) if steps[j] and steps[j][0][0] > 0 else floor
                return f"solární baterie by klesla pod {M['alarm_soc'] + fl_ / max(1.0, M['cap']) * 100:.0f} # – dál ji plán nevybíjí"

            def kdyz_ne_(j, prev_):
                """6.548 (Petr 28. 12.: „když přepnu na ČERV, do rána neklesne na 19, natož na 8 %“): co se stane s River, ze které chata jede,
                když nepřepneš, a kolik zbude v té, na kterou přepneš (dřív číslo z jiného, nezvoleného plánu). None = nejde říct takhle."""
                fx_ = sorted({p_[i] for i in range(len(p_)) if fixed[i] and p_[i] != "s"})
                e_i = next((i for i in range(j, len(p_)) if fixed[i]), None)
                if e_i is not None and not fx_:
                    return "ať na spaní / odjezd jede chata ze soláru a River zůstanou na později"
                if prev_ not in RV or runs_ or e_i is None or fx_ != [p_[j]] or mgb_ >= 100:
                    return None
                while e_i + 1 < len(p_) and fixed[e_i + 1]:
                    e_i += 1
                s_j = soc0[prev_] - sum(x[3] for i in range(j) if p_[i] == prev_ for x in steps[i]) / max(1.0, RV[prev_]["cap"]) * 100
                P_j = prubeh(lambda v, t, dt: krok_rv(M, v, RV[prev_]["cap"], t, dt), s_j, segs[j][0], segs[e_i][1])
                t_j = kdy_dojde(P_j, s_j, segs[j][0], float(res))
                return (f"{nm_(prev_)} by " + (f"došla asi {vmd(t_j, now)}" if t_j else f"do {hmd(segs[e_i][1], now)} klesla asi na {P_j[-1][1]:.0f} %")
                        + f", {nm_(p_[j])} vydrží a zbude v ní asi {mgb_:.0f} %")
            for j in range(len(p_)):
                prev_ = p_[j - 1] if j else cur
                if not prev_ or p_[j] == prev_:
                    continue
                alt_ = [c_ for c_ in cc_ if c_[2][j] == prev_]
                if not alt_:
                    # 6.468: solár plán v úseku vůbec nesměl (šetření na odjezd / den dobití) – důvod je to pravidlo, ne „nevyšel by“
                    if prev_ == "s" and sol_blk(segs[j][0], away_seg[j]):
                        wy_[j] = (f"šetříme solár na {wd_cz(sv_end)}" if sv_end and segs[j][0] < sv_end
                                  else "dnes dobití solární baterie do plna")
                    elif pre_force and segs[j][0] < pre_force[1] and p_[j] == pre_force[0]:
                        wy_[j] = "před nabíjením obou do plna jede chata z plnější River"
                    elif j == 0 and p_[j] == "s" and sun and (cur == "s" or not st0 or M["ah_now"] >= start_L) \
                            and not sol_blk(segs[0][0], away_seg[0]):
                        # 6.483 (Petr 22. 12.: „na ŽLUT by plán nevyšel (něco by došlo / solár pod hranicí)“ – nesrozumitelné, a
                        # nepravdivé): úsek teď plán vůbec nezkoušel jinak – pravidlo 5.217 „dokud solár stačí, jede solár“
                        wy_[j] = "panely vyrábějí a solár vydrží – výroba jde rovnou do spotřeby, River zůstanou na později"
                    else:
                        wy_[j] = (f"méně energie z River (jinak o ~{amin_[(j, prev_)] - w_:.0f} Wh víc)" if (j, prev_) in amin_
                                  # 6.483 (Petr 22. 12.: „nesrozumitelné“): konkrétně, co by nevyšlo
                                  else sol_end_(j) if prev_ == "s"
                                  else kdyz_ne_(j, prev_) or f"{nm_(prev_)} by nevydržela (došla by nebo klesla pod rezervu)")
                    continue
                a_, _l = _pick_(alt_)                          # nejlepší plán bez toho přepnutí (stejné stupně)
                k_ = None if a_[1][:2] != lim_["b0"] else ("dr" if a_[6] < lim_["dmax"] - 50 else "wh" if a_[0] > lim_["wmin"] + 50
                     else "sol" if lim_["sol"] and a_[2][0] != "s" else
                     next((i + 2 for i, (x, y) in enumerate(zip(r_[2:], a_[1][2:])) if x != y), None))
                if k_ is None and a_[1][:2] != lim_["b0"]:
                    k_ = 0
                RN_ = ("rezerva", "nejnižší stav", "počet přepnutí", "vyrovnání River (hrubě)", "vyrovnání River (jemně)",
                       "rovnoměrnost", "Wh z River")
                wyd_[j] = (f"{datetime.fromtimestamp(segs[j][0], TZ):%H:%M} {p_[j]}: rozhoduje "
                           + (RN_[k_] if isinstance(k_, int) and k_ < len(RN_) else str(k_))
                           + f" | zvolený {tuple(r_[:6])} {round(w_)} Wh, bez přepnutí {tuple(a_[1][:6])} {round(a_[0])} Wh")
                if k_ in (0, 1):
                    wy_[j] = kdyz_ne_(j, prev_) or f"na spaní / odjezd pak v River zbude aspoň asi {mgb_:.0f} %"
                elif k_ == "dr":
                    wy_[j] = f"víc výroby panelů jde rovnou do spotřeby, bez ztrát v baterii (o ~{dr_b - a_[6]:.0f} Wh)"
                elif k_ == "wh":
                    wy_[j] = f"méně energie z River (o ~{a_[0] - w_:.0f} Wh)"
                elif k_ == "sol":
                    wy_[j] = ("varianty jsou rovnocenné – solár jede teď, výroba panelů jde rovnou do spotřeby" if j == 0 else
                              f"varianty jsou rovnocenné – přednost má solár hned teď (do {datetime.fromtimestamp(segs[j][0], TZ):%H:%M})")
                elif k_ in (3, 4):                             # 6.509: pořadí od 6.494 (short, mg, sw, hi/20, hi/5, bal, wh)
                    wy_[j] = "vyrovnání River před nabíjením"
                elif k_ == 2:
                    wy_[j] = f"celkem méně přepínání ({r_[2]} místo {a_[1][2]})"
                elif k_ == 5:
                    wy_[j] = "rovnoměrnější využití obou River"
                elif k_ == 6:
                    wy_[j] = "varianty jsou rovnocenné – nepatrně méně z River"
                elif k_ is None:
                    # 6.514: zvolený plán a nejlepší plán bez přepnutí vycházejí ve všem stejně – říct to po pravdě
                    wy_[j] = "obě možnosti vycházejí stejně (rezerva na spaní / odjezd, přepínání i odběr z River)"
            WHY_[tuple(p_)] = wy_
            WHYD_[tuple(p_)] = wyd_
        except Exception as e_:
            print("Plán – důvod přepnutí:", type(e_).__name__, e_)
        HOLD_BY[tuple(p_)] = hres_
        return ((round(w_), ) + r_[:-1], p_, l_, s_)

    # 6.399 (Petr 16. 12.: „přepnout na druhou River, ať se kapacity dorovnají, nabíjet ideálně při 15–10 %“): PREF_ = plánovací
    # rezerva (river_rezerva_noc_pct, 15 %) – podle ní se časuje rada na přepnutí (nic víc; „hrozící vybití“ je už varování)
    PREF_ = max(float(res), float(cfg.get("river_rezerva_noc_pct") or 15))

    def search(*a_, **k_):
        # 6.402: plánovač počítá dál s minimem 5 % (zkoušení rezervy 15 % uvnitř hledání otevřelo cestu na solár proti pravidlům
        # a řadu „nevyjde“ přeřadilo); 15 % se používá jen k časování rady na přepnutí (PREF_ níž)
        return _search(*a_, **k_)

    soc0 = {k: v["soc"] for k, v in RV.items()}
    # 6.435 (Petr 18. 12.: „červená nemá spojení, protože ji po nabití vždy vypnu – proč mi radíš ji zapnout?“): rada „… nemá spojení – zapni ji / připoj
    # k Wi‑Fi“ zrušena. Vypnutá River po nabití je běžný stav; plán počítá s posledním známým % a nejistota zůstává vidět na kartě River („mezitím se nabíjelo“).
    print("Plán – River pro nabíjení: " + "; ".join(f"{v['name']} {v['soc']:.0f} %, nabíjení ~{v['chg_w']:.0f} W, na 100 % ~{v['per100']:.0f} Wh"
                                                  f" → 0–100 % ~{v['per100'] / max(100.0, v['chg_w']):.1f} h" for v in RV.values()))

    def find_need(strict):
        """Kterou River nabít a na kolik, aby plán vyšel (strict = jen se zítřejším přebytkem, bez hlubšího vybíjení).
        6.242: nabíjení v čase – nejdřív nejmenší cíl, který vyjde se začátkem hned, pak nejpozdější začátek (po 10 min),
        se kterým plán pořád vyjde (do té doby chata River vybíjí)."""
        srch0 = (lambda so, ch: search(so, floor_s, dis=floor_x, chg=ch)) if strict else \
            (lambda so, ch: search(so, floor_s, dis=floor_x, chg=ch) or search(so, floor_s, chg=ch) or search(so, chg=ch))
        srch = lambda so, ch: srch0(so, [run_chg, ch] if run_chg else ch)          # 6.519: nejdřív doběhne nabíjení, které už běží

        # 6.518: začátek, který ukáže rada i průběh (nejpozdější možný, večer nejpozději 20:00 – 6.296)
        show_ = lambda x: min(x, now.replace(hour=20, minute=0, second=0, microsecond=0).timestamp()) if in_win and w0_end >= t22 else x

        # 6.519: generátor už běží → další nabíjení se zkouší až na konci okna (hned po tom běžícím jsou River plné, nepomohlo by)
        b0_ = s0_ or ts                                # 6.524: teď nejde → od začátku nejbližšího kratšího okna
        if run_chg:
            rt0_ = gen_rates(cfg, st, data, {k: RV[k]["per100"] for k in RV})
            d0_ = max(RV[k]["per100"] / max(100.0, rt0_.get(k, 0)) * 3600 for k in RV)
            b0_ = ts + max(0, int((show_(w0_end - d0_) - ts) // 600)) * 600

        def latest(ks, tgt, f_now):
            lo, hi, best = int((b0_ - ts) // 600), max(0, int((w0_end - ts) // 600)), (int(b0_), f_now)
            while lo < hi:                             # největší posun začátku (po 10 min), se kterým plán vyjde
                mid = (lo + hi + 1) // 2
                f_ = srch(soc0, (ks, ts + mid * 600, tgt))
                if f_:
                    lo, best = mid, (int(ts + mid * 600), f_)
                else:
                    hi = mid - 1
            return best

        # 6.294 (Petr 9. 12.: „píše nabij teď, poslední chvíle – vždyť je celý den čas a lepší je nabít večer obě River“):
        # dřív se vzal nejmenší cíl, který vyjde se začátkem HNED, a pro něj nejpozdější začátek – malý cíl (10 %) ale
        # vychází jen hned. Teď se porovná víc možností (nejmenší cíl, 50 %, 80 %, do plna, obě River do plna) a vybere
        # se ta s NEJPOZDĚJŠÍM začátkem; při stejném začátku menší nabíjení. Nabít se tak dá večer, když to vyjde.
        cands = []
        one_ = len(RV) >= 2 and sum(1 for k in RV if soc0[k] < 95) == 1       # 6.532: nabíjet jde jen jedna → rozhodne jen cíl / do plna
        for k in () if one_ else sorted(RV, key=lambda k: (use.get(k, 0.0), -RV[k]["soc"])):
            tg_ = [t for t in range(int(math.ceil(RV[k]["soc"] / 5.0) * 5), 101, 5) if t > RV[k]["soc"]]
            mn = next((t for t in tg_ if srch(soc0, ({k}, b0_, t))), None)
            if mn is None:
                continue
            for tgt in sorted({mn} | {t for t in (50, 80, 100) if t > mn and t > RV[k]["soc"]}):
                f2 = srch(soc0, ({k}, b0_, tgt))
                if not f2:
                    continue
                t0_, f2 = latest({k}, tgt, f2)
                dur = (tgt - RV[k]["soc"]) / 100 * RV[k]["per100"] / max(100.0, gen_rates(cfg, st, data, {k: (tgt - RV[k]["soc"]) / 100 * RV[k]["per100"]}).get(k, 0)) * 3600
                cands.append({"k": k, "name": RV[k]["name"], "target": tgt, "dur": int(dur), "latest": t0_, "plan": f2,
                              "_e": (tgt - RV[k]["soc"]) * RV[k]["per100"]})
        if len(RV) >= 2:
            f2 = srch(soc0, (set(RV), b0_, 100.0))
            if f2:
                t0_, f2 = latest(set(RV), 100.0, f2)
                # 6.494 (Petr 23. 12.: „ideální stav je, aby se nabíjení spustilo na cca 21 % obou River – stačí nechat ŽLUTOU dojet
                # na těch 21 %, pak zapojit generátor“; „až budou obě stejně, ale ne třeba 79 % – 20 % ± 5 %“; „ano“): nabíjení obou
                # začne, když jsou obě kolem river_nabit_od_pct (20 %, ± 5 %) – do té doby chata z River (plnější, pak druhá). Čas =
                # kdy spotřeba chaty sebere energii River nad 20 %; obě ≤ 25 % → hned. Jen když s tím začátkem plán vyjde a není
                # později než nejpozdější možný (6.294) – jinak platí nejpozdější (na spaní / odjezd / do 22:00 to musí vyjít).
                od_ = float(cfg.get("river_nabit_od_pct") or 20)
                st20_ = None
                # kdy budou obě ≤ hranice + 5 % podle průběhu plánu před nabíjením (zdroje z plánu s nejpozdějším začátkem)
                t20_, sv_, S20_ = None, dict(soc0), (frozenset(), 0)
                try:
                    for i_, (a_, b_) in enumerate(segs):
                        c_ = f2[1][i_]
                        for j_, (pr_, la_, ia_, lw_) in enumerate(steps[i_]):
                            tt_ = a_ + j_ * 600
                            S20_ = chg_run(tt_, sv_, S20_, [run_chg] if run_chg else [], chg_win_)   # 6.519
                            if not S20_[0] and all(sv_[k] <= od_ + 5 for k in RV):
                                t20_ = tt_
                                break
                            if tt_ >= t0_:
                                break
                            if c_ in RV:
                                sv_[c_] -= lw_ / max(1.0, RV[c_]["cap"]) * 100
                        if t20_ is not None or a_ >= t0_:
                            break
                except Exception as e2_:
                    print("Nabíjení – obě kolem 20 %:", type(e2_).__name__, e2_)
                t20_ = int(max(ts, t20_)) if t20_ is not None else int(t0_)
                # nejzazší začátek jako v radě: do 20:00, ať se do 22:00 nabije (6.296)
                t0c_ = show_(t0_)
                if t20_ < t0c_ and not s0_:
                    f20_ = srch(soc0, (set(RV), t20_, 100.0))
                    if f20_:
                        print(f"Nabíjení – obě kolem {od_:.0f} %: začít ~{datetime.fromtimestamp(t20_, TZ).strftime('%H:%M')} "
                              f"(nejpozději by šlo {datetime.fromtimestamp(t0_, TZ).strftime('%H:%M')})")
                        st20_, f2 = t20_, f20_
                rt_a = gen_rates(cfg, st, data, {k: (100 - RV[k]["soc"]) / 100 * RV[k]["per100"] for k in RV})   # 6.464
                dur = max((100 - RV[k]["soc"]) / 100 * RV[k]["per100"] / max(100.0, rt_a.get(k, 0)) * 3600 for k in RV)
                c_all = {"k": "all", "name": "obě River", "target": 100, "dur": int(dur), "latest": t0_, "plan": f2, "start": st20_,
                         "_e": sum((100 - RV[k]["soc"]) * RV[k]["per100"] for k in RV)}
                # 6.508 (Petr 24. 12.: „nabíjet obě, dokud se nabíjejí obě; když to nebude vadit v další době, proč ne – někdy ale
                # bude nutné dobít obě, i když na konci jen jedna“): stejný začátek, ale konec při první plné River – když je
                # plán stejně bezpečný (rezervy) jako s nabitím obou do plna
                s0f_ = st20_ if st20_ is not None else show_(t0_)
                ff_, fa_ = srch(soc0, (set(RV), s0f_, 100.0, True)), srch(soc0, (set(RV), s0f_, 100.0)) or f2
                if ff_ and ff_[0][1:3] <= fa_[0][1:3]:
                    c_all.update(first=True, plan=ff_)
                    print(f"Nabíjení – dokud se nabíjejí obě: stejně bezpečné jako obě do plna → konec při první plné")
                cands.append(c_all)
        if not cands:
            return None
        # nejpozdější začátek (po 30 min se považuje za stejný); pak obě River (levnější – jedno nabíjení), pak menší nabíjení
        nd = next((c for c in cands if c.get("start") is not None), None) or \
            max(cands, key=lambda c: (c["latest"] // 1800, c["k"] == "all", -c["_e"]))      # 6.494: obě kolem 20 % má přednost
        print("Nabíjení – možnosti: " + "; ".join(f"{pn_(c['name'])} na {c['target']} % od {datetime.fromtimestamp(c['latest'], TZ).strftime('%H:%M')}" for c in cands)
              + f" → {pn_(nd['name'])} na {nd['target']} % nejpozději v {datetime.fromtimestamp(nd['latest'], TZ).strftime('%H:%M')}")
        nd.pop("_e", None)
        # 6.518: výsledný plán se spočítá přesně s tím nabíjením, které ukáže rada a průběh (stejný začátek, obě River – 6.244, do plna)
        nd["ks"] = sorted({k for k in RV if soc0[k] < 95 or run_chg} | (set(RV) if nd["k"] == "all" else {nd["k"]}))
        for c0_n in dict.fromkeys((nd["start"] if nd.get("start") is not None else show_(nd["latest"]), nd["latest"])):
            f_n = srch(soc0, (set(nd["ks"]), c0_n, 100.0, bool(nd.get("first"))))
            nd["c0"] = c0_n
            if f_n:
                nd["plan"] = f_n
                break
        if s0_:
            nd["s0"] = int(s0_)
        return nd

    # 5.249 (Petr: River skoro prázdné a plán „vyšel“ jen díky vybití solární baterie v noci – v zimě nesmysl):
    # 1) bez hlubšího vybíjení (jen zítřejší přebytek); 2) jsem doma v okně generátoru → radši nabít River (tak, aby to
    #    vyšlo bez hlubšího vybíjení); 3) teprve když nabíjet nejde (mimo okno, pryč, nestihne se), šetrná hranice a alarm
    # 6.467 (Petr 20. 12.: „přepoj na ČERV – chata bere ze ŽLUT, obě se nabíjejí – proč se to radí?“): hledání plánu nepočítalo
    # s nabíjením z generátoru, které už běží (průběh na 24 h ano – 6.430) → dva modely. Teď stejné pravidlo jako průběh:
    # když se aspoň jedna velká River nabíjí, nabíjejí se od teď všechny velké River pod 95 % do plna (doma, 6–22 h).
    rc_ = {str(r_.get("sn") or "")[-6:] for r_ in rivers_charging(data)} & set(RV)
    run_chg = (rc_ | {k for k in RV if soc0[k] < 95}, ts, 100.0) if rc_ else None
    # 6.546: jak a kdy běžící nabíjení skončí, říká jediné místo chg_end – plán počítá se stejným pravidlem a s tím, kolik River opravdu berou
    if rc_:
        E_ = chg_end(data, st, cfg, ts) or {"first": False, "goal": 100.0, "soc": {}, "w": {}}
        one_ = len(run_chg[0]) == 1
        run_chg = run_chg + (one_ or E_["first"] or (len(E_["soc"]) == 1 and not pi_keep(data, ts) and (st.get("chg_first") or 0) > ts - 6 * 3600),
                             E_["goal"] if one_ else None, {k: w_ for k, w_ in E_["w"].items() if k in RV and w_ >= PRO_CHG_W[0]})
    if not rc_ and (st.get("chg_first") or 0) and (st.get("chg_first") or 0) < ts - 1800:
        st.pop("chg_first", None)
    if run_chg:
        print(f"Plán – nabíjení už běží: počítá se s nabíjením {', '.join(rv_short(RV[k]['name']) for k in sorted(run_chg[0]))} "
              + (f"na {run_chg[4]:.0f} %" if run_chg[4] and run_chg[4] < 100 else "do plna"))
    found = (sun0 and search(soc0, floor_s, True, dis=floor_x, chg=run_chg)) or search(soc0, floor_s, dis=floor_x, chg=run_chg)
    # 6.491 (rozbor 23. 12., Petr „E schvaluji“): nesplněná rada (6.75) nesmí vyřadit zdroj, bez kterého nic nevychází –
    # pak se počítá znovu bez vyřazení a rada ho dá znovu (s důvodem)
    if not found and excl_:
        ex0_, excl_ = excl_, None
        found = (sun0 and search(soc0, floor_s, True, dis=floor_x, chg=run_chg)) or search(soc0, floor_s, dis=floor_x, chg=run_chg)
        if found:
            print(f"Plán: bez {'soláru' if ex0_ == 's' else pn_((RV.get(ex0_) or {}).get('name', ex0_))} nic nevychází → nesplněná rada se nevyřazuje")
        else:
            excl_ = ex0_
    need = None
    if not found and in_win and RV:
        need = find_need(True)
        if need and need["latest"] < ts:
            need = None
    if not found and not need:
        found = search(soc0, floor_s, chg=run_chg) or search(soc0, chg=run_chg) or search(soc0, minrun=False, chg=run_chg) \
            or search(soc0, minrun=False, st0=False, chg=run_chg)
        if not found and RV:
            need = find_need(False)
    # 6.508 (Petr 24. 12.: „rozumná a bezpečná strategie: teď nabít obě River, ale jen dokud se nabíjejí obě; pak přepojit, před
    # spaním zpět – ráno bude větší rezerva; nebude se nabíjet nehospodárně jen jedna“; „udělej to“): plán vychází, ale rezerva
    # na spaní / odjezd ne, jsem doma v okně generátoru a nic se nenabíjí → nabít teď obě; konec při první plné River, když
    # je to stejně bezpečné jako obě do plna (jinak obě do plna). Jen když tím rezerva vyjde líp.
    try:
        # jen poslední šance před odjezdem – odjíždím do 2 h (jinak platí nabíjení obou kolem 20 %, 6.494)
        # 7.24 (Petr 31. 12.: „zapínat generátor na 10 min nic neřeší“; „ano“): před 22:00 už ne – když energie do dalšího možného nabíjení
        # vydrží, kvůli samotné rezervě se generátor nepouští; když nevydrží, plán nevyjde a nabíjení poradí find_need
        now5_ = in_win and home(ts) and all(soc0[k] < 95 for k in RV) and w0_end < t22 and w0_end - ts <= 2 * 3600
        if found and not need and (now5_ or s0_) and len(RV) >= 2 and not rc_ and found[0][1] > 0:
            mg0_ = (MG_.get(tuple(found[1])) or (None,))[0]     # 6.524: nejnižší stav River bez nabíjení – do rady
            t5s_ = int(ts if now5_ else s0_)                      # 6.524: teď, nebo v nejbližším kratším okně (ráno před odjezdem)
            chF_, chA_ = (set(RV), t5s_, 100.0, True), (set(RV), t5s_, 100.0)
            fF_ = search(soc0, floor_s, dis=floor_x, chg=chF_) or search(soc0, floor_s, chg=chF_)
            fA_ = search(soc0, floor_s, dis=floor_x, chg=chA_) or search(soc0, floor_s, chg=chA_)
            best5_ = None
            if fF_ and fF_[0][1:3] < found[0][1:3]:
                best5_ = (fF_, True) if not (fA_ and fA_[0][1:3] < fF_[0][1:3]) else (fA_, False)
            elif fA_ and fA_[0][1:3] < found[0][1:3]:
                best5_ = (fA_, False)
            if best5_:
                rt5_ = gen_rates(cfg, st, data, {k: (99 - soc0[k]) / 100 * RV[k]["per100"] for k in RV})
                dur5_ = {k: (99 - soc0[k]) / 100 * RV[k]["per100"] / max(100.0, rt5_.get(k, 0)) * 3600 for k in RV}
                need = {"k": "all", "name": "obě River", "target": 100, "latest": t5s_, "start": t5s_, "plan": best5_[0],
                        "first": best5_[1], "c0": t5s_, "ks": sorted(RV), "dur": int(min(dur5_.values()) if best5_[1] else max(dur5_.values())), "now5": bool(now5_), "s0": None if now5_ else int(s0_), "mg0": mg0_, "mg": (MG_.get(tuple(best5_[0][1])) or (None,))[0]}
                found = None
                print(f"Nabíjení {'teď' if now5_ else hmd(s0_, now)} (rezerva na spaní / odjezd nevychází): obě River {'dokud se nabíjejí obě' if best5_[1] else 'do plna'}"
                      f" – rezerva {'vyjde' if best5_[0][0][1] == 0 else 'vyjde líp'}")
    except Exception as e5_:
        print("Nabíjení teď – chyba:", type(e5_).__name__, e5_)
    # 6.344 (Petr 11. 12.: „zítra jsem celý den pryč, nabíjet nepůjde – až přijedu, ať jsou River co nejplnější: dnes co
    # nejpozději nabít obě do plna; do té doby ale ne z ŽLUTÉ – pak bych nabíjel jen jednu, to není výhodné; lepší je přepnout
    # na ČERVENOU, ať se vybijí obě a nabíjí se obě“): když po konci dnešního okna generátoru dlouho (≥ 18 h) nepůjde
    # nabíjet a solár River nedobije (přebytek < 200 Wh), nabijí se obě River do plna co nejpozději (konec do konce okna)
    # a do té doby jede chata z plnější River – generátor pak nabíjí obě najednou (5.291, 6.244)
    pre_ = None
    try:
        gap_ = (w1 - w0_end) if in_win else 0
        exs_ = river_surplus(M, ts, (now + timedelta(days=1)).replace(hour=23, minute=0, second=0, microsecond=0).timestamp()) if M.get("room") is not None else 0   # 6.526
        # 6.355 (kontrola): River bez spojení, která se mezitím mohla nabít (rv_unsure), má nejisté % – podle ní neradit
        # (11. 12. by to radilo nabít ŽLUTOU s „58 %“, a ona měla 99 %)
        unk_ = [k for k in RV if k in (data.get("rv_unsure") or {})]
        if in_win and found and not need and not rc_ and len(RV) >= 2 and gap_ >= 18 * 3600 and exs_ < 200 and any(soc0[k] < 90 for k in RV):
            if unk_:
                raise ValueError("% River bez spojení je nejisté (" + ", ".join(RV[k]["name"] for k in unk_) + ") – neradím")
            kf_ = max(RV, key=lambda k: soc0[k])
            st_ = w0_end
            for _ in range(3):
                lw_ = sum(M["load_w"](x) or 0 for x in range(int(ts), int(max(ts, st_)), 600)) / 6
                sc_ = dict(soc0)
                sc_[kf_] -= lw_ / max(1.0, RV[kf_]["cap"]) * 100
                rt_p = gen_rates(cfg, st, data, {k: (99 - sc_[k]) / 100 * RV[k]["per100"] for k in RV})   # 6.464
                dur_ = max((99 - sc_[k]) / 100 * RV[k]["per100"] / max(100.0, rt_p.get(k, 0)) * 3600 for k in RV)
                st_ = w0_end - dur_ - 1500                     # rezerva 25 min (chata mezitím bere z nabíjené River)
            if st_ < ts - 300:
                # 6.354 (Petr 12. 12. 6:04: „nabíjení obou trvá ~0:40 h a musí skončit do 06:13“ – nesmysl): do konce okna
                # se nabíjení nestihne → žádná rada
                raise ValueError(f"nestihne se – do {datetime.fromtimestamp(w0_end, TZ):%H:%M} zbývá {(w0_end - ts) / 60:.0f} min, nabíjení ~{dur_ / 60:.0f} min")
            st_ = int(max(ts, st_ // 600 * 600))
            pre_force = (kf_, st_)
            ch_ = (set(RV), st_, 99.0)                     # stejné stupně hranic jako hlavní plán (found) výš
            f_ = search(soc0, floor_s, dis=floor_x, chg=ch_) or search(soc0, floor_s, chg=ch_) or search(soc0, chg=ch_) \
                or search(soc0, minrun=False, chg=ch_)
            if f_:
                found = f_
                pre_ = {"run": kf_, "start": st_, "end": int(w0_end), "gap_h": round(gap_ / 3600), "dur": int(dur_)}
                print(f"Plné na dlouhou pauzu: {gap_ / 3600:.0f} h bez generátoru → obě River do plna od "
                      f"{datetime.fromtimestamp(st_, TZ):%H:%M} (~{dur_ / 3600:.1f} h, konec do {datetime.fromtimestamp(w0_end, TZ):%H:%M}), "
                      f"do té doby chata z {RV[kf_]['name']}")
            else:
                pre_force = None
                print("Plné na dlouhou pauzu: plán s tím nevychází – beze změny")
    except Exception as e_:
        pre_force, pre_ = None, None
        print("Plné na dlouhou pauzu:", e_)
    hm = lambda x: datetime.fromtimestamp(x, TZ).strftime("%H:%M")
    rd = lambda x: rel_day(x, now)
    nm = lambda c: "solár" if c == "s" else pn_(RV[c]["name"])
    pl = (found or (need or {}).get("plan"))
    # 6.505 (Petr 24. 12.: „první zákon je, že energie nedojde; šetřit solár až pod tím; plán nemůže znát, co budu dělat – ať mi
    # dá na výběr: jaká je situace, co navrhuje a jaké to má riziko“; „ano, udělej to všechno“): kdy plán sám nerozhodne
    #  t1 – rezerva na spaní / odjezd (river_rezerva_noc_pct) nevyjde a stejně (ne)bezpečný plán má méně přepnutí → obě možnosti
    #  t2 – plán nevychází nebo rezerva nevyjde, a se solárem (bez šetření / dobíjení do plna, hranice bez výroby) by vyšlo líp
    DECIDE_ = None
    try:
        nm5 = lambda c: "solár" if c == "s" else rv_short(RV[c]["name"]) if c in RV else str(c)
        hm5 = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")

        def steps5(p):
            out, prev = [], cur
            for j, c in enumerate(p):
                if c != prev:
                    out.append((segs[j][0], ("teď" if segs[j][0] <= ts + 300 else "v " + hm5(segs[j][0])) + " přepni na " + nm5(c)))
                    prev = c
            return out
        mgr_ = float(cfg.get("river_rezerva_noc_pct") or 15)
        cap1_ = lambda x: x[:1].upper() + x[1:]

        # 6.506 (Petr 24. 12.: „vždy: 1. co udělat v tu dobu, 2. důvod nebo důsledky“): každá možnost = {co, proc}
        def out5():
            """možnost „nech to být“: kdy River, ze které chata jede, klesne na tvrdou mez (stejný odběr jako plán)"""
            if cur not in RV:
                return {"co": "Nech to být.", "proc": "Energie může dojít."}
            sc_, t_ = float(RV[cur]["soc"]), ts
            while t_ < ts + 24 * 3600 and sc_ > float(res):
                sc_ -= (M["load_w"](t_) or 0) / 6 / max(1.0, RV[cur]["cap"]) * 100
                t_ += 600
            return {"co": f"Nech chatu na {nm5(cur)}.",
                    "proc": f"{nm5(cur)} asi v {hm5(t_)} klesne na {float(res):.0f} %." if sc_ <= float(res) else f"{nm5(cur)} vydrží."}

        def opt5(p, mg, sw, extra=""):
            st_ = steps5(p)
            co_ = cap1_(", potom ".join(x[1] for x in st_)) + "." if st_ else (f"Nech chatu na {nm5(cur)}." if cur else "Nic neměň.")
            pr_ = ([f"River klesne nejníž asi na {mg:.0f} %"] if mg is not None and mg < 100 else []) + \
                ["nebudeš přepínat" if not sw else f"přepneš {sw}krát"] + ([extra] if extra else [])
            return {"co": co_, "proc": cap1_(", ".join(pr_)) + ".", "t": st_[0][0] if st_ else None}
        # když plán radí nabít z generátoru (need), dilema nevzniká – řešením je nabíjení
        if pl and pl[1] and not need and DEC_.get(tuple(pl[1])):
            ap_, amg_, asw_ = DEC_[tuple(pl[1])]
            pmg_, psw_ = MG_.get(tuple(pl[1]), (None, pl[0][3]))
            DECIDE_ = {"k": "t1", "why": f"Na spaní nebo odjezd nevyjde rezerva {mgr_:.0f} % – plán neví, co je pro tebe lepší.",
                       "opts": [opt5(ap_, amg_, asw_), opt5(pl[1], pmg_, psw_)]}
        if (fullchg_w or sv_end) and not SOLX_[0] and not need and (not pl or pl[0][1] > 0):
            floor_dn = max(0.0, (sol_floor_pct(cfg, False, False) - M["alarm_soc"]) / 100 * M["cap"])
            SOLX_[0] = True
            try:
                alt2_ = search(soc0, floor_dn, chg=run_chg) or search(soc0, chg=run_chg)
            finally:
                SOLX_[0] = False
            if alt2_ and "s" in alt2_[1] and (not pl or alt2_[0][1] < pl[0][1]):
                pmg_, psw_ = MG_.get(tuple(pl[1]), (None, pl[0][3])) if pl else (None, 0)
                amg_, asw_ = MG_.get(tuple(alt2_[1]), (None, alt2_[0][3]))
                rule_ = "dobíjení solární baterie do plna se protáhne" if fullchg_w else "šetření soláru na odjezd nevyjde"
                DECIDE_ = {"k": "t2", "why": ("Plán bez soláru nevychází" if not pl else f"Na spaní nebo odjezd nevyjde rezerva {mgr_:.0f} %")
                           + " – se solárem by to vyšlo líp, ale porušilo by to šetření soláru.",
                           "opts": [opt5(pl[1], pmg_, psw_, "solár se šetří") if pl else out5(),
                                    opt5(alt2_[1], amg_, asw_, rule_)]}
                st["decide_sol"] = int(segs[-1][1] if segs else ts + 12 * 3600)
        if DECIDE_:
            t5_ = min([o_["t"] for o_ in DECIDE_["opts"] if o_.get("t")] or [ts])
            DECIDE_["co"] = "Rozhodni teď, co uděláš." if t5_ <= ts + 300 else f"Rozhodni do {hm5(t5_)}, co uděláš."
            DECIDE_["key"] = DECIDE_["k"] + "|" + "|".join(o_["co"] + o_["proc"] for o_ in DECIDE_["opts"])
            print(f"Rozhodni ({DECIDE_['k']}): {DECIDE_['co']} {DECIDE_['why']} a) {DECIDE_['opts'][0]['co']} {DECIDE_['opts'][0]['proc']} "
                  f"b) {DECIDE_['opts'][1]['co']} {DECIDE_['opts'][1]['proc']}")
    except Exception as e_:
        DECIDE_ = None
        print("Rozhodni – chyba:", type(e_).__name__, e_)
    # 6.487: rada drží – výpis a uložení plánu pro příští běh (zdroj po čase + co musí zůstat stejné)
    try:
        hn_ = lambda x: datetime.fromtimestamp(x, TZ).strftime("%H:%M")
        hr_ = HOLD_BY.get(tuple(pl[1])) if pl else None
        if not H0_.get("tl"):
            print("Rada drží: – (není předchozí plán)")
        elif HOLD_P is None:
            print(f"Rada drží: ne – {hold_why_} → plán znovu od začátku")
        elif hr_ and hr_.get("used"):
            print(f"Rada drží: ano – plán z {hn_(H0_.get('t', ts))} platí dál" + (" (přepnuto dřív – ověřeno, plán vychází)" if H0_.get("early") else ""))
        else:
            f_ = (hr_ or {}).get("fail")
            print("Rada drží: ne – " + (f"držený plán nevychází: {'solár' if f_[1] == 's' else rv_short(RV[f_[1]]['name']) if f_[1] in RV else f_[1]} "
                                        f"{rd(f_[2])} {hn_(f_[2])} – {f_[3]}" if f_ else "držený plán nevychází")
                  + f" (držený: {' · '.join(hn_(a_) + ' ' + ('solár' if c_ == 's' else rv_short(RV[c_]['name']) if c_ in RV else c_) for a_, c_ in H0_['tl'] if a_ + 600 > ts or a_ == H0_['tl'][0][0])})")
        if pl and pl[1] and len(pl[1]) == len(segs):
            tl_ = []
            for (a_, _b), c_ in zip(segs, pl[1]):
                if not tl_ or tl_[-1][1] != c_:
                    tl_.append([int(a_), c_])
            st["plan_hold"] = {"t": int(H0_["t"]) if hr_ and hr_.get("used") and H0_.get("t") else int(ts), "tl": tl_, "key": key_,
                               "chg": chg_k_, "cur": cur}
    except Exception as e_:
        print("Rada drží:", type(e_).__name__, e_)
    # 6.30 (diagnostika, Petr: „proč ráno ČERV, když by solár vydržel?“): když plán přejde ze soláru na River, zkusit solár dál
    # do konce plánu – kam by baterie klesla, kdy a jestli by plán vyšel (klíč hledání: méně Wh z River = lepší)
    if found:
        P_ = found[1]
        for j_ in range(1, len(P_)):
            if P_[j_ - 1] == "s" and P_[j_] != "s":
                L_, lo_, lo_t, why_ = None, None, None, ""
                L_ = M["ah_now"]
                for i_ in range(len(segs)):
                    for k_, (pr, la, ia, lw) in enumerate(steps[i_]):
                        c_ = "s" if (P_[i_] == "s" or i_ >= j_) else P_[i_]
                        L_ = min(L_ + pr, top) - (la if c_ == "s" else ia)
                        if lo_ is None or L_ < lo_:
                            lo_, lo_t = L_, segs[i_][0] + k_ * 600
                pc_ = lambda x: M["alarm_soc"] + x / max(1.0, M["cap"]) * 100
                print(f"Plán – solár dál místo {nm(P_[j_])} od {hm(segs[j_][0])}: nejníž ~{pc_(lo_):.0f} # ({rd(lo_t)} {hm(lo_t)}), "
                      f"spodní hranice {pc_(floor_s):.0f} #, konec plánu {rd(w1)} {hm(w1)}; klíč plánu {found[0]}")
                break
    try:                                                      # 6.423: proč plán (ne)bere solár – celý plán ze soláru, kde je nejníž a proti jaké hranici
        L_, lo_, lo_t, lo_fl, bad_ = M["ah_now"], None, None, None, None
        for i_ in range(len(segs)):
            for k_, (pr_, la_, ia_, lw_) in enumerate(steps[i_]):
                Lp_ = L_
                L_ = min(L_ + pr_, top) - la_
                fl_x = (min(floor_s, floor_aw) if away_seg[i_] else min(floor_s, floor_dv)) if pr_ > 0 else floor_s   # 6.476, 6.482
                if lo_ is None or L_ < lo_:
                    lo_, lo_t, lo_fl = L_, segs[i_][0] + k_ * 600, fl_x
                if bad_ is None and (L_ < 0 or (L_ < fl_x and L_ < Lp_)):
                    bad_ = (segs[i_][0] + k_ * 600, L_, fl_x)
        pc2_ = lambda x: M["alarm_soc"] + x / max(1.0, M["cap"]) * 100
        if lo_ is not None:
            print(f"Plán – celý plán ze soláru: start {pc2_(M['ah_now']):.0f} #, nejníž ~{pc2_(lo_):.0f} # ({rd(lo_t)} {hm(lo_t)}, hranice tam {pc2_(lo_fl):.0f} #), "
                  + (f"NEVYCHÁZÍ od {rd(bad_[0])} {hm(bad_[0])} (~{pc2_(bad_[1]):.0f} # pod hranicí {pc2_(bad_[2]):.0f} #)" if bad_ else "vychází")
                  + f"; vybráno: {'solár' if any(c_ == 's' for c_ in (pl[1] if pl else [])) else 'River'}")
    except Exception as e_:
        print("Plán – celý plán ze soláru:", type(e_).__name__, e_)
    data["wplan"] = {"t": int(ts), "win": bool(in_win), "w0_end": int(w0_end), "w1": int(w1), "ok": bool(found),
                     "segs": wp_merge(segs, pl[1], home, nm, WHY_.get(tuple(pl[1]))) if pl else [],
                     "need": {k_: v_ for k_, v_ in (need or {}).items() if k_ != "plan"} or None,
                     "sur": round(sur_, 1)}   # 6.27: zítřejší přebytek Ah – web z něj říká, proč plán solár nebere
    if pl and WHYD_.get(tuple(pl[1])):
        print("Plán – důvody přepnutí: " + " · ".join(WHYD_[tuple(pl[1])].values()))   # 6.509
    if DECIDE_:
        data["wplan"]["decide"] = DECIDE_                 # 6.505: plán sám nerozhodne – karta „Rozhodni“ (plan_card)
    # 6.186 (Petr: „přehraj plán do zítřka“): průběh plánu po 10 min do dalšího okna generátoru – zdroj, # solární baterie,
    # % každé River, kde jsem (h doma / s spím / a pryč), výroba panelů W. Stejný výpočet jako hledání plánu (steps).
    # 6.194 (Petr: „ukazuj příštích 24 h; co závisí na mně, ber jako udělané“): plán do okna generátoru, pak odhad stejnými
    # pravidly (doma a vzhůru: přes den solár od solar_den_od_pct, jinak River s nejvíc %, před spaním / odjezdem River,
    # která vydrží; v okně generátoru se River pod 50 % nabijí do plna). Nabíjení, které plán radí (need) nebo které už
    # běží, se počítá jako rozběhnuté hned. "est" = od kterého kroku je to odhad, "g" = které River se nabíjejí.
    try:
        # 6.202 (Petr: „proč z obrázku zmizel plán?“ – plán nevycházel ani s nabitím): průběh se ukáže vždy; když plán
        # nevychází, je celý odhadem stejnými pravidly (est = 0, nok) – je vidět, kde to dojde
        ok_ = bool(pl and pl[1] and len(pl[1]) == len(segs))
        if segs and steps:
            L_, s_ = M["ah_now"], dict(soc0)
            T_, C_, SOL_, ST_, PV_, G_ = [], [], [], [], [], []
            RVS_ = {k: [] for k in RV}
            chg_ = {str(r_.get("sn") or "")[-6:] for r_ in rivers_charging(data)} & set(RV)
            charging_now_ = bool(chg_)
            if chg_:
                # 6.430 (Petr 17. 12.: karta ukázala „nabíjení: River ŽLUT“): generátor dělí výkon mezi všechny velké River pod 95 %,
                # Raspberry je jen rozjíždí postupně → když nabíjí aspoň jeden, plán počítá s nabíjením všech (6.244 „vždy obě“)
                chg_ |= {k for k in RV if soc0[k] < 95}
            # 6.519: nabíjení po sobě přesně jako v hledání plánu – běžící, pak to, které radí plán (6.242, 6.244, 6.344)
            runs_ = [run_chg] if run_chg else []
            if need and not found and (in_win or need.get("s0")):
                runs_.append((set(need["ks"]), need["c0"], 100.0, bool(need.get("first"))))
            elif pre_:
                runs_.append((set(RV), pre_["start"], 99.0))
            q_ = 0
            if not ok_ and run_chg:                   # plán nevychází – celé je odhad, běžící nabíjení pokračuje
                chg_, q_ = set(run_chg[0]), 1
            else:
                chg_ = set()
            stv = lambda t: "s" if any(x <= t < y for x, y in SL) else "h" if home(t) else "a"

            g1_ = set()

            def charge(t, ok, fm=None):
                """fm None = nabíjení z plánu (runs_), jinak nabíjení, které pustil odhad – oboje stejný výpočet jako hledání (6.518)"""
                nonlocal chg_, q_, g1_
                b_ = dict(s_)
                if fm is None:
                    a_c, q_ = chg_run(t, s_, (frozenset(chg_), q_), runs_, ok)
                    chg_ = set(a_c)
                else:
                    chg_ = set(chg_step(t, s_, chg_, est_runs_[-1]["t"] if est_runs_ else 0, ok, fm))
                g1_ = {k for k in RV if s_[k] > b_[k] + 0.01} if not chg_ and not (G_ and G_[-1]) else set()   # 6.532: celé v jednom kroku

            def put(t_, c_, pr, la, ia, lw, dt=600):
                nonlocal L_
                if c_ == "s":
                    L_ = min(L_ + pr, top) - la
                else:
                    L_ = min(L_ + pr, top) - ia
                    s_[c_] -= lw / max(1.0, RV[c_]["cap"]) * 100
                    s_[c_] = max(0.0, s_[c_])
                # 6.523 (Petr 25. 12.: „ano“ – záporná procenta): prázdný zdroj je prázdný – průběh nejde pod 0 % ani 0 #. Dřív rada psala
                # „ČERV klesne asi na −25 %“ a další nabíjení se počítalo od záporného stavu (vyšlo delší)
                L_ = max(-M["alarm_soc"] / 100 * M["cap"], L_)
                # 6.296 (Petr: „v animaci se River nabíjel, ale % mu nepřibývala“): před začátkem nabíjení (c0_) se nenabíjí
                T_.append(int(t_)); C_.append(c_); G_.append(",".join(sorted(chg_ or g1_)))
                SOL_.append(round(max(0.0, min(100.0, M["alarm_soc"] + L_ / M["cap"] * 100)), 1))
                ST_.append(stv(t_))
                PV_.append(round(pr / (max(60, dt) / 3600) * 12.4))
                for k_ in RV:
                    RVS_[k_].append(round(max(0.0, min(100.0, s_[k_])), 1))
            for i, (a_, b_) in enumerate(segs if ok_ else []):
                c_ = pl[1][i]
                for j, (pr, la, ia, lw) in enumerate(steps[i]):
                    t_ = a_ + j * 600
                    charge(t_, chg_win_)
                    put(t_, c_, pr, la, ia, lw, min(600, b_ - t_))
            est_ = len(T_)
            # odhad dál až do 24 h od teď
            # 6.489 (Petr 22. 12.: tabulka hranic jediný zdroj – 70 # z rozhodování pryč): odhad bere solár stejně jako plán
            set_ = float(cfg.get("baterie_setrna_pct") or 50)
            c_ = C_[-1] if C_ else (cur if cur == "s" or cur in RV else "s")
            lsw_ = T_[-1] if T_ else ts
            # 6.538 (Petr 28. 12.: „nejpozději v 9:13 pusť generátor“, přitom stačilo přejít na solár): konec plánu není přepnutí – na solár
            # se čeká 1 h od skutečného posledního přepnutí (jede-li se celý plán z téhož zdroje, hned po něm)
            lsr_ = next((T_[i] for i in range(len(C_) - 1, -1, -1) if C_[i] != (C_[i - 1] if i else cur)), ts - 3600) if T_ else ts
            est_runs_ = []                                       # 6.517: nabíjení v odhadu [{t, ks, lv0, tf, done}] – každé má svou radu
            n0_ = len(T_)
            snap_ = (L_, dict(s_), c_, lsw_, set(chg_), lsr_)

            nor_ = []

            def run_est_(starts_, verb_):
                """starts_ = [(nejdřív od, dokud se nabíjejí obě)] – která nabíjení odhad smí pustit (6.517: jen vyjmenovaná; kolik jich
                je potřeba, určí hledání níž – žádné „jednou za den“)."""
                nonlocal L_, c_, lsw_, lsr_, chg_
                nor_.clear()
                est_runs_.clear()
                left_, fm_ = list(starts_), False
                t_ = segs[-1][1] if ok_ and T_ else ts        # 6.547: odhad navazuje přesně na konec plánu (dřív poslední kratší krok počítal jako 10 min – vypadla spotřeba)
                while t_ < ts + 24 * 3600:
                    pr = M["prod_ah"](t_, 600)
                    la, ia, lw = M["load_a"](t_) / 6, M["idle_a"] / 6, M["load_w"](t_) / 6
                    sv_ = stv(t_)
                    if sv_ == "h":
                        # 6.517 (Petr 25. 12.: „není pravidlo nabíjet jen jednou za den, to je nesmysl, všude zruš“): nabíjí se jen
                        # vyjmenovaná nabíjení (starts_) – tolikrát, kolikrát je potřeba, ne automaticky jednou za každý den
                        if RV and left_ and gen_ok(t_) and t_ >= left_[0][0] and not chg_ and any(s_[k] < 95 for k in RV):
                            fm_ = left_.pop(0)[1]
                            chg_ = {k for k in RV if s_[k] < 95}
                            est_runs_.append({"t": int(t_), "ks": sorted(chg_), "lv0": {k: s_[k] for k in RV}, "tf": None, "done": False})
                        solp = M["alarm_soc"] + L_ / M["cap"] * 100
                        day_ = sun_up(t_)                               # 6.439: den = slunce nahoře (dřív výroba ≥ ½ spotřeby)
                        rvb = max(RV, key=lambda k: s_[k]) if RV else None
                        sv_on = sol_blk(t_, any(a <= t_ < b for a, b in AW))   # 6.295 / 6.437: šetření na odjezd, den dobití – odhad solár nebere
                        # 6.476: chata na soláru doma – hranice sol_floor_pct (při výrobě 35 #, bez výroby 50 #)
                        if day_ and not sv_on and solp > sol_floor_pct(cfg, False, M["prod_ah"](t_, 600) > 0) and (
                                c_ == "s" or sol_run_ok(M, cfg, now, L_, t_, t_ + 7200, lambda x: False)):   # 6.534 (Petr 27. 12. „ano“): na solár jen na ≥ 2 h (dřív 1 h – přeskakoval u hranice 35 #)
                            want = "s"
                        elif c_ != "s" and s_.get(c_, 0) > 15:
                            want = c_
                        else:
                            want = rvb if rvb and (s_[rvb] > res + 3 or sv_on) else "s"
                        ew0_ = (f"{rv_short(RV[c_]['name'])} klesne asi na {s_.get(c_, 0):.0f} %, {rv_short(RV[want]['name'])} má víc "
                                f"(asi {s_[want]:.0f} %)") if c_ in RV and want in RV and want != c_ else None   # 6.513: důvod z odhadu
                        # 6.317: nejbližší spaní / odjezd – AWS není seřazené (nejdřív odjezdy, pak spaní), next() bral třeba zítřejší
                        # odjezd místo dnešního spaní, a přepnutí před spaním se proto nikdy nezvažovalo
                        # 6.339 (Petr 11. 12.: „zase nechalo vycucat ŽLUTOU na 0“ – spaní 0:00–9:00 a odjezd 3:00 se nesloučily,
                        # zvažovala se jen noc): úseky pryč + spaní jdou za sebou → jeden úsek (BLK), potřeba na celý
                        nx2 = min(((a, b) for a, b in BLK if a > t_), default=None)
                        last_ = nx2 and nx2[0] - t_ <= 600               # poslední chvíle před spaním / odjezdem
                        ew_ = ew0_
                        if last_ and RV:
                            nd_ = sum(M["load_w"](x) for x in range(int(nx2[0]), int(nx2[1]), 1800)) / 2
                            # 6.317 (Petr 10. 12.: „plán nechá na noc ČERV, ráno je na 0 a ŽLUT na 100 – správně je před spaním dát
                            # ŽLUT“): na noc / odjezd musí River skončit aspoň s noční rezervou (river_rezerva_noc_pct, 15 % – stejně
                            # jako hlavní plán), ne jen s minimem 5 %; když to žádná nesplní, aspoň minimum
                            mgn_ = float(cfg.get("river_rezerva_noc_pct") or 15)
                            end_ = lambda k: s_[k] - nd_ / max(1.0, RV[k]["cap"]) * 100
                            okr = [k for k in RV if end_(k) >= mgn_] or [k for k in RV if end_(k) >= res]
                            if not [k for k in RV if end_(k) >= mgn_]:
                                # 6.516 (Petr 25. 12.: „místo toho, aby se River večer nabily, rada přepnout v noci na solár – nesmysl“):
                                # na spaní / odjezd nevydrží s rezervou žádná River → potřeba nabít (solár jako náhrada se nepočítá)
                                kb_ = max(RV, key=end_)
                                nor_.append((int(nx2[1]), kb_, end_(kb_)))
                            # 6.340: když jsem v tom úseku pryč, smí solár až na solar_pryc_pct (25 #) – stejně jako hlavní plán (6.75)
                            # 6.482: stejné pravidlo jako hlavní plán (hranice pryč jen při výrobě) – sol_run_ok
                            sol_ok = sol_run_ok(M, cfg, now, L_, nx2[0], nx2[1], lambda x: any(a <= x < b for a, b in AW))
                            if verb_: print(f"Odhad před {datetime.fromtimestamp(nx2[0], TZ):%d. %H:%M}: jede {c_ if c_ == 's' else RV[c_]['name'][:4]}, chce "
                                  f"{want if want == 's' else RV[want]['name'][:4]}, potřeba ~{nd_:.0f} Wh, konec: "
                                  + ", ".join(f"{RV[k]['name'][:4]} {end_(k):.0f} %" for k in RV) + f" → vydrží {[RV[k]['name'][:4] for k in okr]}, solár {'ano' if sol_ok else 'ne'}")
                            if sv_dep and nx2[0] <= sv_dep < nx2[1]:
                                want = "s"                    # 6.339: solár se šetřil právě na tenhle odjezd
                            elif want == "s" and (not sol_ok or sv_on):
                                want = c_ if c_ in okr else (max(okr, key=lambda k: s_[k]) if okr else rvb)
                            elif want != "s" and want not in okr and okr:
                                want = max(okr, key=lambda k: s_[k])
                            if want != "s" and not okr and sol_ok:
                                want = "s"                    # 6.340: žádná River úsek nevydrží, solár ano → solár
                            elif not okr and not sol_ok:
                                # 6.348 (Petr 12. 12. 3:50: River nenabité, nevydrží nic – rada nebyla žádná): nevydrží nic →
                                # to, co vydrží nejdéle (podíl potřeby úseku, který zdroj pokryje: River nad rezervou, solár
                                # nad alarmem 12,0 V)
                                sa_ = sum(M["load_a"](x) for x in range(int(nx2[0]), int(nx2[1]), 1800)) / 2 \
                                    - sum(M["prod_ah"](x, 1800) for x in range(int(nx2[0]), int(nx2[1]), 1800))
                                fr_ = {k: max(0.0, s_[k] - res) / 100 * RV[k]["cap"] / max(1.0, nd_) for k in RV}
                                fr_["s"] = max(0.0, L_) / max(0.1, sa_)
                                want = max(fr_, key=fr_.get)
                                if verb_: print("Odhad – nevydrží nic, nejdéle: " + ", ".join(f"{'solár' if k == 's' else RV[k]['name'][:4]} {v * 100:.0f} %" for k, v in fr_.items()) + f" → {'solár' if want == 's' else RV[want]['name']}")
                            # 6.522: až po celém rozhodnutí – dřív stál uprostřed a přeskočil záchranu „nevydrží nic → co vydrží nejdéle“ (6.340, 6.348)
                            # 6.513 (Petr 25. 12.: rada „přepni na ČERV – odhad podle plánu“ neříkala proč): důvod přepnutí z odhadu –
                            # stav River na konci úseku spaní / odjezdu, z téhož výpočtu, podle kterého odhad rozhodl
                            if want != c_ and want in RV and c_ in RV:
                                ew_ = (f"{rv_short(RV[c_]['name'])} by do {hmd(nx2[1], now)} klesla asi na {max(0.0, end_(c_)):.0f} %, "
                                       f"{rv_short(RV[want]['name'])} vydrží (skončí asi na {end_(want):.0f} %)") if end_(want) >= res else \
                                    f"do {hmd(nx2[1], now)} nevydrží žádný zdroj, {rv_short(RV[want]['name'])} vydrží nejdéle"
                        # 6.522 (Petr 25. 12.: „vstanu v 5:30, odjíždím v 6:20 … tohle musíme ošetřit“): každý zdroj aspoň 1 h (5.218) platí i
                        # dopředu – do rozhodnutí před spaním / odjezdem (last_) zbývá míň → nepřepínat dvakrát, jen jednou před odjezdem.
                        # Zdroj na minimu (River 5 %, solár pod alarmem) se přepne vždy
                        soon_ = nx2 and nx2[0] - 600 - t_ < 3600
                        low_ = L_ <= 0 if c_ == "s" else s_.get(c_, 0) <= res
                        if want != c_ and (last_ or low_ or (t_ - (lsr_ if want == "s" else lsw_) >= 3600 and not soon_)):
                            # 6.514 (Petr 25. 12.: „jak to, že vždy má být důvod a on tam není?“): každé přepnutí v odhadu má důvod
                            if not ew_ and want == "s":
                                ew_ = (f"panely vyrábějí a solární baterie má asi {solp:.0f} # (hranice "
                                       f"{sol_floor_pct(cfg, False, M['prod_ah'](t_, 600) > 0):.0f} #) – výroba jde rovnou do spotřeby, "
                                       f"River zůstanou na později") if day_ else "solár na spaní / odjezd vydrží – River zůstanou na později"
                            elif not ew_ and c_ == "s" and want in RV:
                                ew_ = (f"solární baterie klesne asi na {solp:.0f} # – dál ji odhad nevybíjí, chata pojede z River "
                                       f"{rv_short(RV[want]['name'])} (asi {s_[want]:.0f} %)")
                            c_, lsw_, lsr_ = want, t_, t_
                            if ew_ and verb_:
                                data.setdefault("wplan", {}).setdefault("est_why", []).append([int(t_), ew_])   # 6.513
                    charge(t_, lambda t: stv(t) == "h" and gen_ok(t), fm_)
                    if est_runs_ and est_runs_[-1]["tf"] is None and not chg_:    # konec nabíjení: done = doběhlo samo, ne konec okna (6.520)
                        est_runs_[-1].update(tf=t_, done=sv_ == "h" and gen_ok(t_))
                    put(t_, c_, pr, la, ia, lw)
                    t_ += 600

            def risk_est_(n, od=0):
                for i_r in range(n, len(T_)):
                    if ST_[i_r] == "h" or T_[i_r] < od:
                        continue
                    c_r = C_[i_r]
                    # 6.526 (Petr 26. 12.: „souhlasím“): River nevydrží, když klesne pod stejné minimum, se kterým počítá plán
                    # (river_rezerva_pct, 5 %) – dřív až na 1 %: 26. 12. v 07:48 měla mít při návratu 2 % a rada zněla „nic“
                    if (c_r in RV and RVS_[c_r][i_r] < res) or (c_r == "s" and SOL_[i_r] < M["alarm_soc"] - 0.5):
                        return T_[i_r], c_r, ST_[i_r]
                return None

            def undo_est_():
                nonlocal L_, c_, lsw_, lsr_, chg_
                for a_ in (T_, C_, SOL_, ST_, PV_, G_):
                    del a_[n0_:]
                for k_ in RVS_:
                    del RVS_[k_][n0_:]
                L_, c_, lsw_, chg_, lsr_ = snap_[0], snap_[2], snap_[3], set(snap_[4]), snap_[5]
                s_.clear(); s_.update(snap_[1])

            # 6.385 (Petr 16. 12.: „proč zrovna 9:08? vydrží déle“): nejdřív odhad s nabíjením hned, jak to jde; když vychází,
            # začátek se posouvá co nejpozději (po 10 min), s nímž pořád vyjde (nikde nedojde River ani solár, když spím / jsem pryč)
            def lowR_():
                m_ = None
                for k_ in RV:
                    for i_ in range(min(len(T_), len(RVS_[k_]))):
                        if RVS_[k_][i_] is not None and (m_ is None or RVS_[k_][i_] < m_[0]):
                            m_ = (RVS_[k_][i_], k_, T_[i_])
                return m_

            # 6.514 (Petr 25. 12.: rada „nejpozději ve 20:40 pusť generátor – podle odhadu plánu“ podle hranice 50 %, ČERV 80 %
            # nabitá za pár minut a ŽLUT pak hodinu sama; „ano“): nabíjení v odhadu jen když bez něj nevydrží rezerva na spaní /
            # odjezd (river_rezerva_noc_pct jako plán) – a „dokud se nabíjejí obě“, když je to stejně bezpečné (pravidlo 6.508)
            # 6.528 (Petr 26. 12.: „hraniční stavy … vede to ke zmatku“, „ano, nasaď“): počítá se vždy s rezervou 15 %; jen když by rada nabít
            # měla úplně zmizet a minulý běh ji dal, zmizí až při EST_HOLD_PCT nad rezervou (jinak na hranici přeskakuje)
            hold_c_ = ts - float(st.get("est_chg") or 0) < 3600 and not charging_now_
            mgn_e_ = float(cfg.get("river_rezerva_noc_pct") or 15)

            def short_est_(n, od=0):
                """od (6.517): nízký stav doma se počítá až od téhle chvíle (po posledním nabíjení) – čekání doma na nejpozdější začátek
                nabíjení není nedostatek (stejně jako dřív), spaní / odjezd se počítají vždy"""
                nr_ = next((x_ for x_ in nor_ if x_[0] > vid_), None)
                if nr_:                                          # 6.516: na spaní / odjezd nevydrží žádná River
                    return nr_
                lo2_ = None
                for i_r in range(n, len(T_)):
                    if T_[i_r] < vid_:                           # 6.536: jen nedostatek od vid_
                        continue
                    c_r = C_[i_r]
                    # Petr 25. 12. („a“): rezerva 15 % – během spaní / odjezdu u River, ze které chata jede (přepnout nejde); doma
                    # jen když pod rezervou jsou všechny River (není na co přepnout)
                    low_ = c_r in RV and RVS_[c_r][i_r] < mgn_e_ and (ST_[i_r] != "h" or (T_[i_r] >= od and all(RVS_[k][i_r] < mgn_e_ for k in RV)))
                    if low_ and (lo2_ is None or RVS_[c_r][i_r] < lo2_[2]):
                        lo2_ = (T_[i_r], c_r, RVS_[c_r][i_r])
                if lo2_ is None and risk_est_(n, vid_) is not None:
                    i_r = next(i for i in range(n, len(T_)) if T_[i] == risk_est_(n, vid_)[0])
                    lo2_ = (T_[i_r], C_[i_r], RVS_[C_[i_r]][i_r] if C_[i_r] in RV else None)
                return lo2_

            # 6.517 (Petr 25. 12.: „není pravidlo nabíjet jen jednou za den … všude zruš“): odhad se spočítá bez nabíjení; dokud někde
            # nevydrží rezerva, přidá se jedno nabíjení (co nejpozději) a spočítá se znovu. Dřív se po prvním potřebném nabíjení
            # nabíjelo samo i každý další den – bez posouzení, bez rady a bez kontroly, a večerní se podle toho zkrátilo.
            # 6.536: pozdější začátek nesmí nechat větší nebo dřívější nedostatek než ten nejdřívější (dřív se pak smělo odložit kamkoli)
            nehorsi_ = lambda a_, b_: a_ is None or (b_ is not None and a_[0] >= b_[0] - 600 and (a_[2] or 0) >= (b_[2] or 0) - 1)
            nsw_ = lambda: sum(1 for i_ in range(max(n0_, 1), len(C_)) if C_[i_] != C_[i_ - 1])
            end_e_ = lambda: (est_runs_[-1]["tf"] or est_runs_[-1]["t"]) if est_runs_ else 0   # konec posledního nabíjení v odhadu
            held_ = False
            starts_, info_ = [], []                              # přijatá nabíjení · ke každému (proč, je začátek odložený)
            ec0_ = low0_ = None                                  # první nabíjení při nejdřívějším začátku (plán B)
            aft_ = 0                                             # další nabíjení smí začít až po konci předchozího
            vid_ = 0                                             # 6.536: odkdy se nedostatek posuzuje
            while True:
                run_est_(starts_, False)
                why_e_ = short_est_(n0_, end_e_())               # kde by rezerva nevydržela
                if est_runs_ and est_runs_[-1]["tf"]:
                    aft_ = est_runs_[-1]["tf"] + 600
                undo_est_()
                if why_e_ is None:
                    if hold_c_ and not starts_:
                        hold_c_, mgn_e_ = False, mgn_e_ + EST_HOLD_PCT      # 6.528: rada by zmizela → ověřit s vyšší hranicí (jen jednou)
                        held_ = True
                        continue
                    break
                n_ = len(starts_)
                run_est_(starts_ + [(aft_, True)], False)
                fm_e_ = len(est_runs_) > n_ and short_est_(n0_, end_e_()) is None   # dokud se nabíjejí obě – stejně bezpečné?
                undo_est_()
                run_est_(starts_ + [(aft_, fm_e_)], False)
                ok_n_ = len(est_runs_) > n_                      # je ještě okno, kdy jde nabíjet?
                left_e_ = short_est_(n0_, end_e_())                        # co by nevydrželo ani s tímhle nabíjením
                rk0_, sw0_ = risk_est_(n0_), nsw_()              # 6.515: přepnutí při nejdřívějším začátku
                r0_ = dict(est_runs_[-1]) if ok_n_ else None
                if ok_n_ and not n_:
                    ec0_, low0_ = r0_, lowR_()                   # 6.407: nejnižší bod průběhu, když se nabíjí hned (plán B)
                undo_est_()
                # další nabíjení jen když pomůže – tenhle nedostatek zmizí (jinak by generátor běžel zbytečně)
                if not ok_n_ or (n_ and left_e_ is not None and left_e_[0] <= why_e_[0]):
                    break
                # 6.459 (Petr 20. 12.: „do 22 h se nestihne dobít; River se mají pokud možno nabíjet na 100 %“): pozdější začátek jen tak,
                # aby nabíjení doběhlo samo (plná první / obě), ne že ho utne konec okna generátoru.
                # 6.520: dřív porovnání s výsledkem nejdřívějšího začátku – ten sám kolísal a čas „nejpozději“ skákal
                gate_best_ = aft_
                if rk0_ is None:
                    lo_, hi_ = int(r0_["t"]), int(ts + 24 * 3600)
                    while lo_ < hi_:
                        mid_ = (lo_ + hi_ + 1) // 2 // 600 * 600
                        if mid_ <= lo_:
                            break
                        run_est_(starts_ + [(mid_, fm_e_)], False)
                        # nabíjení se musí stihnout: doběhne samo a mezitím nikdy pod minimum River
                        okm_ = len(est_runs_) > n_ and risk_est_(n0_) is None and \
                            all(min(RVS_[k][n0_:] or [100]) >= res for k in RV) and est_runs_[-1]["done"] and \
                            nehorsi_(short_est_(n0_, end_e_()), left_e_) and \
                            nsw_() <= sw0_                       # 6.520 (Petr 25. 12.: „udělejme to jednodušší“): odložit, jen dokud to nepřidá přepnutí
                        undo_est_()
                        if okm_:
                            lo_ = mid_
                        else:
                            hi_ = mid_ - 1
                    gate_best_ = lo_
                # 6.536 (Petr 27. 12.: „nejpozději zítra v 12:20 nabij … bez nabíjení by ČERV do zítra 08:50 klesla asi na 18 %“): nabíjení
                # změní jen to, co přijde po jeho začátku → když je nedostatek dřív, rozhoduje (a v radě stojí) až ten po začátku;
                # když žádný není, nabíjení by nepomohlo → neradí se
                gs_ = max(gate_best_, r0_["t"])
                if why_e_[0] <= gs_:
                    run_est_(starts_, False)
                    vid_ = gs_
                    why_e_ = short_est_(n0_, end_e_())
                    vid_ = 0
                    undo_est_()
                    if why_e_ is None:
                        break
                if held_:                                        # 6.528: držená rada jen když nabíjení v čase, který se radí, nic nezhorší
                    run_est_(starts_ + [(gate_best_, fm_e_)], False)
                    lh_ = short_est_(n0_, end_e_())
                    undo_est_()
                    if lh_ is not None and (lh_[2] or 0) < (why_e_[2] or 0):
                        break
                starts_.append((gate_best_, fm_e_))
                info_.append((why_e_, gate_best_ > r0_["t"]))
                if held_:
                    held_, mgn_e_ = False, mgn_e_ - EST_HOLD_PCT            # další nabíjení zase podle rezervy 15 %
            # 6.472 (Petr 21. 12.: „co se vyrovnává? … ještě se nabíjet může, tak proč ne do plna?“ – „dobře“): výjimka 6.464
            # „večer část, příště obě“ zrušena – „příště“ existovalo jen kvůli nenabití do plna (generátor dvakrát místo jednou),
            # rozdíl River řeší plán přepínáním; když generátor běží, nabíjí se do plna v jednom běhu
            run_est_(starts_, True)
            if est_runs_:
                st["est_chg"] = int(ts)
            else:
                st.pop("est_chg", None)
            # 6.384 (Petr 16. 12.: „radí přepnout na ŽLUTOU, ale neradí nabít“): nabíjení, se kterým odhad počítá, musí být vidět jako
            # rada. 6.517: každé (i když se teď nabíjí nebo když plán sám radí nabít dnes – odhad přidává jen to, co je potřeba navíc)
            for i_e, r_e in enumerate(est_runs_):
                (why_e_, est_late_), fm_e_ = info_[i_e], starts_[i_e][1]
                t0e_, ks_ = r_e["t"], r_e["ks"]
                nm_e = " a ".join(rv_short(RV[k]['name']) for k in ks_ if k in RV) + sm_and_
                # 6.514: důvod z výpočtu odhadu bez tohoto nabíjení; „dokud se nabíjejí obě“ podle pravidla 6.508
                we_ = (f"bez nabíjení by {rv_short(RV[why_e_[1]]['name'])} do {hmd(why_e_[0], now)} klesla asi na {max(0.0, why_e_[2]):.0f} %"
                       if why_e_[1] in RV else f"bez nabíjení by solární baterie do {hmd(why_e_[0], now)} klesla pod alarm")
                if nm_e:
                    todo_add(data, 6, f"{'teď' if t0e_ <= ts + 300 else ('nejpozději ' if est_late_ else '') + hmv(t0e_, now)} pusť generátor a nabij {nm_e}"
                             f"{('' if not fm_e_ else first_txt_ if len(ks_) > 1 else goal_txt_(ks_[0], t0e_))} – {we_}", "warn", "rv",
                             at=t0e_, act="charge", to="all" if len(ks_) > 1 else ks_[0], cat=2)
                    if i_e or charging_now_ or pre_ or (need and not found and (in_win or need.get("s0"))):
                        data["todo_x"][-1]["run"] = t0e_          # 6.517: další nabíjení – neslučovat s předchozím (build_todo)
                    print(f"Odhad: nabíjení z generátoru {nm_e} od {rd(t0e_)} {hm(t0e_)}")
            # 6.521 (Petr 25. 12.: „ano“ – o konci nabíjení se rozhodne na jednom místě, Raspberry dostane totéž, co je v radě): nejbližší
            # nabíjení, které plán radí (z plánu, jinak z odhadu) – končí při první plné, nebo obě do plna. Dřív to předala jen rada
            # hlavního plánu. Když generátor běží, způsob se už nemění.
            next_ = [len(r_n) > 3 and bool(r_n[3]) for r_n in runs_] or [bool(s_n[1]) for s_n, e_n in zip(starts_, est_runs_)]
            # 6.532: cíl pro Raspberry, když by se teď nabíjela jen jedna velká (druhá ≥ 95 %) – i když generátor pustí Petr bez rady; plán,
            # který chce nejbližší nabíjení do plna, cíl neposílá. Když generátor běží, nemění se
            if not charging_now_ and not (st.get("gen_ctl") or {}).get("active"):
                lw_ = [k for k in RV if soc0[k] < 95]
                if len(RV) >= 2 and len(lw_) == 1 and home(ts) and (not next_ or next_[0]) and chg_goal(lw_[0], ts) < 100:
                    st["chg_tgt"] = [lw_[0], int(chg_goal(lw_[0], ts))]
                    print(f"Kdyby se nabíjelo teď: jen {pn_(RV[lw_[0]]['name'])}, konec na {st['chg_tgt'][1]} %")
                else:
                    st.pop("chg_tgt", None)
            if next_ and not charging_now_ and not (st.get("gen_ctl") or {}).get("active"):
                if next_[0]:
                    st["chg_first"] = int(ts)
                else:
                    st.pop("chg_first", None)
                print(f"Konec nejbližšího nabíjení (pro Raspberry): {'při první plné River' if next_[0] else 'obě do plna'}")
            # 6.339 (Petr: „jak to, že tam není pojistka, aby se tohle nestalo?“): pojistka nad celým průběhem – když chata
            # podle průběhu dojede River na 0 % (nebo solár pod alarm) ve chvíli, kdy spím / jsem pryč a přepnout nejde,
            # je to chyba plánu → rada „zkontroluj“ (s časem) a výpis do logu, ať je vidět hned, ne až ráno
            risk_ = risk_est_(0)                          # 6.526: stejný výpočet jako při hledání nabíjení (solár = alarm 12,0 V, 6.355)
            if risk_:                                     # 6.547: čas stejnou funkcí jako „vydrží do“ v aplikaci (kdy_dojde), ne začátek kroku
                i_r = T_.index(risk_[0])
                if risk_[1] == "s":
                    v0_r = SOL_[i_r - 1] if i_r else M["alarm_soc"] + M["ah_now"] / M["cap"] * 100
                    t_r = kdy_dojde([(risk_[0] + 600, SOL_[i_r])], v0_r, risk_[0], M["alarm_soc"]) or risk_[0]
                else:                                     # od začátku úseku, kdy z ní chata jede bez nabíjení
                    k_r, a_r = risk_[1], i_r
                    while a_r > 0 and C_[a_r - 1] == k_r and k_r not in G_[a_r - 1].split(","):
                        a_r -= 1
                    t_r = vydrz_river(M, cfg, now, RVS_[k_r][a_r - 1] if a_r else soc0[k_r], RV[k_r]["cap"], T_[a_r])[0]
                risk_ = (int(t_r),) + tuple(risk_[1:])
                nm_r = "solár" if risk_[1] == "s" else f"River {rv_short(RV[risk_[1]]['name'])}"
                print(f"⚠ POJISTKA průběhu: {nm_r} dojde {rd(risk_[0])} {hm(risk_[0])}, kdy {'spíš' if risk_[2] == 's' else 'jsi pryč'} – plán to neřeší")
                # 6.492 (jedno místo, Petr 23. 12. „souhlas“): co a kdy dojde dává hlídač (act / to / ev) – animace to nečte z textu
                todo_add(data, 7, f"⚠ počítej s tím, že {nm_r} {'dojde' if risk_[1] == 's' else 'klesne'} {rd(risk_[0])} {hm(risk_[0])}{'' if risk_[1] == 's' else f' pod {float(res):.0f} %'} – ani podle plánu to nevydrží ({'budeš spát' if risk_[2] == 's' else 'budeš pryč'})",
                         "crit", "sol" if risk_[1] == "s" else "rv", act="dojde", to=risk_[1], ev=risk_[0])
            # 6.407 (Petr 16. 12.: „když hrozí, že River klesne pod 15 %, ať je i plán B“): nejnižší bod celého průběhu pod
            # plánovací rezervou (15 %) → jedna rada s třemi kroky, všechno z téhož průběhu: nabít dřív, kdy přepnout na druhou
            # River, nouzově solár (a s jakým stavem soláru). Bod 15 % je rezerva – další rezerva se nepřidává
            try:
                lw_ = lowR_()
                if lw_ and lw_[0] < PREF_ - 0.5 and lw_[2] >= ts - 60:
                    parts_ = []
                    st_e = ec0_["t"] if ec0_ else (int(ts) if home(ts) and gen_ok(ts) else None)
                    if st_e is not None and low0_:
                        parts_.append(f"nabít dřív – od {hm(max(st_e, int(ts)))} (nejnižší pak {low0_[0]:.0f} %)")
                    ck_ = next((C_[i_] for i_ in range(len(T_)) if C_[i_] in RV and T_[i_] >= ts - 60), None)
                    if ck_ and len(RV) > 1:
                        hit_ = next((i_ for i_ in range(len(T_)) if T_[i_] >= ts - 60 and RVS_[ck_][i_] <= PREF_), None)
                        ok_k = [k_ for k_ in RV if k_ != ck_]
                        if hit_ is not None and ok_k:
                            k2_ = max(ok_k, key=lambda k_: RVS_[k_][hit_])
                            parts_.append(f"přepnout na {rv_short(RV[k2_]['name'])} do {hm(max(T_[hit_], int(ts)))} (ta bude mít {RVS_[k2_][hit_]:.0f} %)")
                    i_low = next((i_ for i_ in range(len(T_)) if T_[i_] == lw_[2]), None)
                    if i_low is not None:
                        parts_.append(f"nouzově solár od {hm(lw_[2])} (bude mít {SOL_[i_low]:.0f} #)")
                    if parts_:
                        # 6.408: rada plánu B je ZATÍM jen v logu – první verze radila nesmysly (přepnout na horší River, „nabít dřív“ bez
                        # zlepšení); do appky půjde, až bude každý krok spočítaný vlastním průběhem
                        print(f"Plán B (jen log): {rv_short(RV[lw_[1]]['name'])} nejníž {lw_[0]:.0f} % v {hm(lw_[2])} → " + " · ".join(parts_))
            except Exception as e_pb:
                print("Plán B:", type(e_pb).__name__, e_pb)
            data["wtl"] = {"t": T_, "src": C_, "sol": SOL_, "st": ST_, "pv": PV_, "rv": RVS_, "g": G_, "est": est_, "fc": int(fc_end or 0),   # 6.496: do kdy dobíjení do plna (sol_blk)
                           "nok": not ok_, "nm": {k_: RV[k_]["name"] for k_ in RV}, "w1": int(w1)}
            # 6.245 (Petr: „malá River napájí světla 12 V a v animaci není vidět; v plánu nějaký průměr“): obvyklý odběr malé
            # River za den (medián 14 dní) rozložený na tmu, kdy jsem doma a vzhůru; nabíjí se, když běží generátor
            try:
                # 6.481: potřebuje plán malou? = bez nabíjení by v průběhu plánu klesla pod 10 % → jen pak se nabíjí s velkými
                sm0_ = small_plan(data, cfg, now, T_, ST_, [""] * len(T_))
                need_sm_ = bool(sm0_ and any(x < 10 for x in sm0_["soc"]))
                data["sm_need"] = {"need": need_sm_, "t": int(ts)}
                sm_ = small_plan(data, cfg, now, T_, ST_, G_) if need_sm_ else sm0_
                if sm_:
                    data["wtl"]["sm"] = sm_
                    # 6.464 (Petr: „plán ať sám řekne, kdy malou River nabít“): světla dojdou v průběhu plánu a žádné nabíjení
                    # z generátoru ji předtím nenabije → rada, kdy nejpozději začít. 7.14 (Petr 30. 12.: „vždyť v 16 h odjíždím“): kdy světla
                    # dojdou, říká jen vydrz_mala (do rezervy, jako všude) a celé nabíjení se musí vejít do času, kdy jsem doma vzhůru
                    t_lo = vydrz_mala(data, cfg, now)
                    i_lo = max(i for i, t in enumerate(T_) if t <= max(t_lo, T_[0])) if t_lo and t_lo <= T_[-1] else None
                    if i_lo is not None and not any(G_[:i_lo + 1]):
                        smr_ = next((r for r in data.get("rivers") or [] if (r.get("wh") or 768) < 500), {})
                        dur_s = max(0.0, 100 - sm_["soc"][0]) / 100 * (smr_.get("wh") or 256) / max(100.0, (sm_g_ or {}).get("w") or 200) * 3600
                        jde_ = [gen_ok(t) and ST_[k_t] == "h" for k_t, t in enumerate(T_)]
                        kr_ = max(1, -int(-dur_s // 600))
                        win_ = max((t for k_t, t in enumerate(T_[:i_lo + 1]) if t + dur_s <= t_lo and all(jde_[k_t:k_t + kr_])), default=None)
                        todo_add(data, 6, f"nabij malou River" + (f" (začni nejpozději v {hm(win_)})" if win_ and win_ > ts else "") + f" – jinak světla dojdou kolem {hm(t_lo)}",
                                 "warn", "rv", at=win_ if win_ and win_ > ts else None, act="charge", cat=2)
                        print(f"Malá River: dojde ~{hm(t_lo)}, nabíjení do té doby není v plánu → rada")
            except Exception as e2_:
                print("Malá River v průběhu plánu:", e2_)
            print(f"Průběh plánu: {len(T_)} kroků do {datetime.fromtimestamp(T_[-1], TZ).strftime('%d. %m. %H:%M')} (plán do "
                  f"{datetime.fromtimestamp(T_[max(0, est_ - 1)], TZ).strftime('%H:%M') if ok_ else 'nevychází – celé odhad'}, dál odhad), zdroje "
                  f"{''.join('s' if c == 's' else 'R' for c in C_[::6])}, nabíjení {sum(1 for g in G_ if g)} kroků")
            print("Průběh po hodinách: " + " | ".join(f"{datetime.fromtimestamp(T_[i], TZ):%H:%M} {'s' if C_[i] == 's' else RV[C_[i]]['name'][:4]}"
                  f" g={G_[i] and '+'.join(RV[x]['name'][:4] for x in G_[i].split(','))} "
                  + "/".join(f"{RVS_[k][i]:.0f}" for k in RV) for i in range(0, len(T_), 6)))
        else:
            data.pop("wtl", None)
    except Exception as e_:
        data.pop("wtl", None)
        print("Průběh plánu (wtl):", e_)
    # 6.75: rada „přepni teď“ (doma, vzhůru) – od kdy platí; přes hodinu nesplněná → plán s ní dál nepočítá (wp_ign)
    adv_ = pl[1][0] if (pl and found and cur and home(ts) and pl[1] and pl[1][0] != cur) else None
    wa_ = st.get("wp_adv") or {}
    if adv_:
        if wa_.get("to") != adv_ or wa_.get("cur") != cur:
            st["wp_adv"] = wa_ = {"to": adv_, "cur": cur, "t": int(ts)}
        elif ts - wa_["t"] >= 3600:
            st["wp_ign"] = {"to": adv_, "cur": cur, "d": now.strftime("%Y-%m-%d")}
            st.pop("wp_adv", None)
            print(f"Plán: rada přepnout na {nm(adv_)} platí přes hodinu a nesplnila se – příští výpočet bez ní")
    else:
        st.pop("wp_adv", None)
    data["wplan"]["adv_t"] = wa_.get("t") if adv_ else None

    def one_need_():
        """6.532: nabíjení z plánu je jen pro jednu River → (která, na kolik %) z průběhu plánu; jinak None"""
        W_ = data.get("wtl") or {}
        T1_, G1_ = W_.get("t") or [], W_.get("g") or []
        i_ = next((i for i in range(min(len(T1_), len(G1_))) if T1_[i] >= need["c0"] - 600 and G1_[i]), None)
        ks_ = str(G1_[i_]).split(",") if i_ is not None else []
        return (ks_[0], chg_goal(ks_[0], need["c0"])) if need.get("first") and len(ks_) == 1 and ks_[0] in RV else None
    charging = bool(rivers_charging(data))
    act = in_win and not found and not charging
    why = f"Do {rd(w1)} {hm(w1)} (další možnost pustit generátor) to s tím, co je teď v solární baterii a River, nevydrží."
    if act and need:
        late = need["latest"]
        fz_, fzw_ = fuel_choice(data, st, cfg, late)      # 5.292: jaké palivo
        fzw_ = "na benzín" if fz_ == "benzin" else "na plyn"          # 6.506: palivo v radě slovy (dřív značka „· 🔥 plyn“)
        data["wplan"]["fuel"] = {"f": fz_, "why": fzw_}
        late_u = min(late, now.replace(hour=20, minute=0, second=0, microsecond=0).timestamp()) if w0_end >= t22 else late
        if need.get("start") is None and need.get("c0") is not None:
            late_u = need["c0"]                       # 6.518: stejný začátek jako plán a průběh
        if (data["wplan"].get("need") or {}).get("latest") is not None:     # 6.294: web ukáže stejný čas jako rada
            data["wplan"]["need"]["latest"] = int(late_u)
        # 6.388: rada i upozornění z jednoho místa (build_todo): „nabij“ s termínem; po termínu naléhavě (6.393: i tichá zpráva předem)
        if need.get("first"):
            # 6.508: nabíjet obě, dokud se nabíjejí obě – kdy bude první plná a kolik bude mít druhá
            sF_ = need["start"] if need.get("start") is not None else late_u
            # 6.509 (Petr 24. 12.: rada „ČERV bude mít asi 76 %“, průběh plánu přitom 71 % – „musí to poslouchat hlavní plán“): čas první
            # plné River a stav druhé z průběhu plánu (wtl – stejné nabíjení, které plán počítá), ne z vlastního výpočtu
            W_ = data.get("wtl") or {}
            T9_, R9_, G9_ = W_.get("t") or [], W_.get("rv") or {}, W_.get("g") or []
            # 6.511 (Petr 25. 12.: rada „asi ve 20:20 bude ČERV plná“ – průběh přitom nabíjel 11:17–12:40): stav na KONCI tohoto
            # nabíjení v průběhu plánu (první krok bez nabíjení po jeho začátku), ne první plná River kdykoli později
            i9_ = next((i for i in range(min(len(T9_), len(G9_))) if T9_[i] >= sF_ - 600 and G9_[i]), None)
            j9_ = next((i for i in range(i9_ + 1, min(len(T9_), len(G9_))) if not G9_[i]), None) if i9_ is not None else None
            fin_ = ""
            if j9_ is not None:
                v9_ = {k: R9_[k][j9_] for k in RV if (R9_.get(k) or [None] * len(T9_))[j9_] is not None}
                k1_ = max(v9_, key=v9_.get) if v9_ else None
                if k1_ is not None and v9_[k1_] >= 98.5:
                    oth_ = [f"{rv_short(RV[k]['name'])} bude mít asi {v9_[k]:.0f} %" for k in v9_ if k != k1_]
                    fin_ = f" – asi v {hm(T9_[j9_])} bude {rv_short(RV[k1_]['name'])} plná{', ' + ', '.join(oth_) if oth_ else ''}; pak"
                elif v9_:
                    fin_ = (f" – asi v {hm(T9_[j9_])} nabíjení skončí, " + ", ".join(f"{rv_short(RV[k]['name'])} bude mít asi {v9_[k]:.0f} %"
                                                                                for k in v9_) + "; pak")
            s0w_ = "teď" if sF_ <= ts + 300 else ("" if need.get("start") is not None else "nejpozději ") + hmv(sF_, now)
            o1_ = one_need_()
            # 6.511 (Petr 25. 12.: „rada nabít River, ale bez malé – proč?“): malá s velkými jako v ostatních radách (6.464)
            if o1_:
                todo_add(data, 6, f"{s0w_} pusť generátor {fzw_} a nabij {rv_short(RV[o1_[0]]['name'])}{sm_and_}{goal_txt_(o1_[0], need['c0'])} – "
                         f"nabíjení skončí samo (zásuvku vypne Raspberry) a generátor pak vypni", "warn", "rv", at=max(int(ts), int(sF_)),
                         act="charge", to=o1_[0], cat=2)
            else:
              todo_add(data, 6, f"{s0w_} pusť generátor {fzw_} a nabíjej obě velké River{sm_and_}{first_txt_}"
                     f"{fin_ or ' –'} nabíjení skončí (zásuvku vypne Raspberry) a generátor vypni, dál by se nabíjela jen jedna velká", "warn", "rv", at=max(int(ts), int(sF_)), act="charge",
                     to="all", cat=2)
        elif need.get("start") is not None and ts < late_u:
            # 6.494: obě kolem 20 % – rada „pusť generátor ~HH:MM, obě budou na ~20 %“, nejzazší čas jen v závorce
            s20_ = need["start"]
            # 6.503 (Petr 24. 12.: text „obě budou na ~20 %“, když byly na 5 a 3 % – „oprava textu ano“): když už teď jsou obě
            # pod hranicí (od + 5 %), skutečný stav; jinak jako dřív „obě budou na ~20 %“
            od_t = float(cfg.get('river_nabit_od_pct') or 20)
            soc_now = [(rv_short(m_.get("name")), m_.get("soc")) for m_ in RV.values() if m_.get("soc") is not None]
            stav_ = ", ".join(f"{n_} {s_:.0f} %" for n_, s_ in soc_now) if soc_now and all(s_ <= od_t + 5 for _, s_ in soc_now) \
                else f"obě budou mít asi {od_t:.0f} %, nabijí se najednou"
            stav_ = ("teď mají " + stav_) if not stav_.startswith("obě") else stav_
            todo_add(data, 6, f"{'teď' if s20_ <= ts + 300 else hmv(s20_, now)} pusť generátor {fzw_} a nabij {rv_short(need['name'])}{sm_and_} do plna "
                     f"(nejpozději {hmv(late_u, now)}) – {stav_}",
                     "warn", "rv", at=max(int(ts), int(s20_)), act="charge", to=need["k"], cat=2)
        else:
            todo_add(data, 8 if ts >= late_u else 6, f"nejpozději {hmv(late_u, now)} pusť generátor {fzw_} a nabij {rv_short(need['name'])}{sm_and_} aspoň na {need['target']} % – jinak energie v River do {hmd(w1, now)} nevydrží",
                     "crit" if ts >= late_u else "warn", "rv", at=late_u, act="charge", to=need["k"], cat=1 if ts >= late_u else 2)
        alarm(st, topic, "wp_none", False, ok_title=False)
    if need and need.get("s0") and not found and not charging:
        # 6.524 (Petr 26. 12.): nabít v nejbližší kratší chvíli doma (ráno před odjezdem) – místo „Rozhodni“
        o1_ = one_need_()
        todo_add(data, 6, f"{hmv(need['c0'], now)} pusť generátor a nabij {rv_short(RV[o1_[0]]['name']) if o1_ else ' a '.join(rv_short(RV[k]['name']) for k in need['ks'])}{sm_and_}"
                 f"{goal_txt_(*[o1_[0], need['c0']]) if o1_ else first_txt_ if need.get('first') else ''} – "
                 + (f"bez nabíjení by River do {hmd(w1, now)} klesla nejníž asi na {need['mg0']:.0f} %, s nabíjením asi na {need['mg']:.0f} %"
                    if need.get("mg0") is not None and need.get("mg") is not None and need["mg"] > need["mg0"]
                    else f"bez nabíjení energie do {hmd(w1, now)} nevydrží"),
                 "warn", "rv", at=int(need["c0"]), act="charge", to="all", cat=2)
    if charging and in_win and need and not found:
        # 6.519 (Petr 25. 12.: „takže tohle zapracuješ také“): generátor běží, ale plán potřebuje ještě jedno nabíjení → rada hned
        ks2_ = " a ".join(rv_short(RV[k]["name"]) for k in need["ks"])
        todo_add(data, 6, f"{'nejpozději ' if need.get('start') is None else ''}{hmv(need['c0'], now)} pusť generátor znovu a nabij {ks2_}{sm_and_}"
                 f"{first_txt_ if need.get('first') else ''} – bez dalšího nabíjení energie v River do {rd(w1)} {hm(w1)} nevydrží",
                 "warn", "rv", at=int(need["c0"]), act="charge", to="all" if len(need["ks"]) > 1 else need["ks"][0], cat=2)
        data["todo_x"][-1]["run"] = int(need["c0"])
        print(f"Další nabíjení po tom, které běží: {ks2_} od {hm(need['c0'])}")
    if pre_ and not charging and home(ts):
        txt_ = f"v {hm(pre_['start'])} pusť generátor a nabij obě River{sm_and_} do plna – potom asi {pre_['gap_h']} h nepůjde generátor"
        todo_add(data, 6, txt_, "warn", "rv", at=pre_["start"], act="charge", to="all", cat=2)
        data["wplan"]["pre"] = pre_
    if not (act and need):
        late_n = min(w0_end - 2 * 3600, now.replace(hour=20, minute=0, second=0, microsecond=0).timestamp())
        alarm(st, topic, "wp_none", act and not need and ts >= late_n, f"⚠️ Omez hned spotřebu – do {hmd(w1, now)} energie nevydrží",
              why + " Nestačí na to ani River nabité do plna. Pomůže i to, když se vrátíš dřív – pak uprav plán.", 5, "warning", ok_title=False, cat=1)
    # 6.78 (večerní kontrola 24. 11.: plán chtěl nabíjení, „Co teď udělat“ ukazovalo „nic“; Petr: „rada nabij aspoň na X %,
    # když to jde, nabíjím do plna; když dojde benzín a už je nad potřebnou hranicí, generátor hned nepouštím – pak jen info,
    # ne hlavní rada“): hlavní rada jen dokud River není na minimu; nabíjí se / minimum splněno → informace
    st.pop("wp_need", None)                               # 6.546: řádek „nabíjí se – minimum … splněno“ zrušen (druhá rada vedle hlavní)
    if in_win and need and not found and not charging and not (act and need.get("start") is not None and ts < late_u) \
            and not (act and need.get("first")):   # 6.494 / 6.508: rada výš
        todo_add(data, 7, f"nejpozději {hmv(late_u, now)} pusť generátor a " + (f"nabij {rv_short(need['name'])}{sm_and_} do plna" if need["target"] >= 100 else
                           f"nabij {rv_short(need['name'])}{sm_and_} aspoň na {need['target']} % (když to jde, do plna)") + f" – jinak energie v River do {hmd(w1, now)} nevydrží",
                 "warn", "rv")
    # 6.489 (Petr 22. 12.: „15 % a více – standardní plán; 5–15 % jen když neexistuje lepší – výrazně upozornit na nedostatečnou
    # rezervu; pod 5 % plán nepovolit – když bezpečný plán neexistuje, jasně oznámit problém a potřebu zásahu“)
    try:
        sh_ = bool(found and found[0][1] > 0)
        mg_r = float(cfg.get("river_rezerva_noc_pct") or 15)
        mg_x = max(0, -found[0][2] * 5) if sh_ else None
        # 6.537 (Petr 28. 12.: „vůbec tomu nerozumím, tohle nepotřebuju“): zpráva „Rezerva River nestačí“ zrušena – co dělat, je v radách;
        # naléhavá „Plán nevychází“ (pod 5 %) zůstává
        alarm(st, topic, "wp_rezerva", False)
        alarm(st, topic, "wp_fail", bool(not found and not need and RV),
              "🚨 Omez hned spotřebu a nabij River – energie nevydrží" if not found and not need else "",
              (f"Ani s nabíjením z generátoru to do {hmd(w1, now)} nevychází: River by klesla pod 5 % nebo solární baterie pod alarm a chata by zůstala bez proudu. "
               "Pomůže i změna odjezdu." if not found and not need else ""), 5, cat=1)
        if sh_:
            print(f"Plán – rezerva: nejlepší plán nechá na spaní / odjezd jen ~{mg_x:.0f} % (méně než {mg_r:.0f} %)")
    except Exception as e_:
        print("Plán – rezerva:", type(e_).__name__, e_)
    alarm(st, topic, "wp_sw", False)                   # 6.383: upozornění posílá build_todo z výsledné rady (klíč jen uklidit)
    alarm(st, topic, "wp_sw2", False)                  # 6.468: rada „před spaním / odjezdem“ je v řetězu kroků
    try:                                                      # 6.417: hranice soláru (#) pro kartu Plán – doma přes den / pryč
        data["wplan"]["fl"] = {"s": round(M['alarm_soc'] + floor_s / max(1.0, M['cap']) * 100), "aw": round(M['alarm_soc'] + floor_aw / max(1.0, M['cap']) * 100)}
    except Exception:
        pass
    print(f"Plán okna: okno {'ano' if in_win else 'ne'} do {hm(w0_end)}, další {rd(w1)} {hm(w1)}, zítra přebytek ~{sur_:.0f} Ah → bez slunce nejníž "
          f"na ~{M['alarm_soc'] + floor_x / max(1.0, M['cap']) * 100:.0f} #, přes den {M['alarm_soc'] + floor_s / max(1.0, M['cap']) * 100:.0f} #, "
          f"pryč {M['alarm_soc'] + floor_aw / max(1.0, M['cap']) * 100:.0f} #, "
          + ("vyjde: " + " · ".join(f"{hm(sg['a'])} {sg['name']}" for sg in data['wplan']['segs']) if found
             else f"nevyjde – nabít {need['name']} (minimum {need['target']} %) do {hm(need['latest'])}" if need else "nevyjde ani s nabitím"))


def rsol_rules(data, st, now, topic, cfg):
    """6.300 (Petr: „když se blíží den, kdy se dá nabíjet ze soláru, zapojit / zkontrolovat River na zásuvce 8“):
    večer (18–21 h) jednou za den připomínka, když zítra podle předpovědi bude přebytek nad dobití baterie; a upozornění,
    když je zásuvka zapnutá, ale 10 min nic nebere (není zapojená River, nebo je plná)."""
    p8_ = str(cfg.get("zasuvka_rv_solar") or "").strip()
    if not p8_:
        return
    ts = now.timestamp()
    try:
        M = energy_model(data, cfg, now)
        if M.get("ah_now") is not None and M.get("room") is not None:
            wh_ = river_surplus(M, ts, (now + timedelta(days=1)).replace(hour=23, minute=0, second=0, microsecond=0).timestamp())   # 6.526
            sv_ = st.get("sol_save") or {}
            tom_ = (now + timedelta(days=1)).strftime("%Y-%m-%d")
            if 18 <= now.hour < 21 and wh_ >= 200 and not (sv_ and ts + 86400 < sv_.get("dep", 0)) \
                    and st.get("rsol_rem") != tom_ and not in_quiet():
                rise_t_ = sun_times(cfg["sirka"], cfg["delka"], now.date() + timedelta(days=1))[0]
                fakt(data, "rv_solar", at=int(rise_t_.timestamp()) if rise_t_ else None, p8=p8_, wh=wh_, done=lambda: st.__setitem__("rsol_rem", tom_))
            print(f"Nabíjení ze soláru: zítra po dobití baterie navíc ~{max(0.0, wh_):.0f} Wh")
    except Exception as e:
        print("Nabíjení ze soláru – předpověď:", e)
    pk = (data.get("pi_pkts") or [{}])[-1]
    x = next((x for x in pk.get("tp") or [] if str(x.get("ip")) == p8_), None)
    idle = bool(x) and ts - (pk.get("ts") or 0) < 1200 and x.get("on") == 1 and x.get("w") is not None and x["w"] < 15   # 7.12: zásuvka bez měření → nevíme, nehlásit
    if idle:
        st["rsol_idle"] = st.get("rsol_idle") or int(ts)
    else:
        st.pop("rsol_idle", None)
    alarm(st, topic, "rsol_idle", bool(st.get("rsol_idle")) and ts - st["rsol_idle"] >= 600,
          f"🔌 Zapoj River na zásuvku {p8_}, nebo zásuvku vypni",
          f"Zásuvka {p8_} (nabíjení ze soláru) je zapnutá, ale nic nebere: River na ní není zapojená, nebo je už plná.", 3, "electric_plug", ok_title=False, cat=2)


def sun_for_river(M, t):
    """6.526 (Petr 26. 12.: „min. výkon pro nabíjení River je 200 W; smysl by to mělo, kdyby panely dávaly alespoň těch 200 W, nikoli
    200 Wh“): dají panely v čase t podle předpovědi aspoň nejmenší nabíjecí výkon velké River (PRO_CHG_W[0])? Jinak by River
    brala ze solární baterie."""
    return M["prod_ah"](t, 600) * 6 * 12.4 >= PRO_CHG_W[0]


def river_surplus(M, t0, t1, away=None):
    """6.526: JEDINÝ výpočet přebytku soláru pro River (Wh): baterie se nejdřív dobije do plna, pak se počítá jen výroba, kterou panely dají
    s výkonem aspoň 200 W (sun_for_river). away = (od, do) – pryč jede chata z River (5.229) a počítá se jen tahle doba."""
    top, L, wh, t = M["ah_now"] + M["room"], M["ah_now"], 0.0, t0
    while t < t1:
        gone = away and away[0] <= t < away[1]
        L += M["prod_ah"](t, 600) - (M["idle_a"] if gone else M["load_a"](t)) / 6
        if L > top:
            if (gone or not away) and sun_for_river(M, t):
                wh += (L - top) * 12.4
            L = top
        L = max(L, 0.0)
        t += 600
    return wh


def away_surplus(data, st, now, topic, cfg):
    """5.228 (Petr: baterie byla plná, nabíjení River ze soláru nebylo zapojené a já pryč): odjezd do 24 h → spočítat,
    kolik výroby by během nepřítomnosti propadlo (baterie plná). Aspoň ~0,2 kWh → poznámka (dlaždice, co teď udělat)
    a jedna zpráva (ne alarm) večer před odjezdem, nebo hned, když je odjezd blíž než 12 h. Zapojení nejde poznat
    (zásuvka je vidět, i když je River fyzicky na generátoru) → hlásí se vždy. 5.229: radši upozornit – během
    nepřítomnosti počítá s chatou na River (z baterie jen měnič), hranice ~0,1 kWh."""
    data.pop("away_sur", None)
    ts = now.timestamp()
    # 6.299 (Petr 9. 12.: „dobíjení River by nikdy nemělo oslabovat baterii – ta má vždy přednost, River jsou jen
    # doplněk“): když se šetří solár na dlouhý odjezd, rada „zapoj nabíjení River ze soláru“ se neposílá
    sv_ = st.get("sol_save") or {}
    if sv_ and ts < sol_cut(st, cfg, now):
        print("Přebytek při odjezdu: šetříme solár na dlouhý odjezd → nabíjení River ze soláru neradím")
        return
    ivs = [(a.timestamp(), b.timestamp()) for a, b, f in away_list(cfg, PLAN, now, days=3)
           if a.timestamp() > ts and a.timestamp() - ts <= 24 * 3600]
    M = energy_model(data, cfg, now)
    if not ivs or M["ah_now"] is None or M["room"] is None:
        return
    a, b = ivs[0]
    kwh = river_surplus(M, ts, min(b, ts + 72 * 3600), (a, b)) / 1000
    hm = lambda x: datetime.fromtimestamp(x, TZ).strftime("%H:%M")
    print(f"Přebytek při odjezdu {rel_day(a, now)} {hm(a)}–{rel_day(b, now)} {hm(b)}: propadne ~{kwh:.2f} kWh (podle předpovědi)")
    if kwh < 0.1:
        return
    data["away_sur"] = {"t": int(ts), "dep": int(a), "ret": int(b), "kwh": round(kwh, 2)}
    hr = now.hour + now.minute / 60
    fakt(data, "prebytek", kwh=kwh, done=(lambda: st.__setitem__("sur_dep", int(a)))
         if st.get("sur_dep") != int(a) and (hr >= 18 or a - ts <= 12 * 3600) and not in_quiet() else None)


def away_days(data, now, cfg):
    """Nepřítomnost na 8 dní a události z kalendářů pro aplikaci. 6.541: čím chata pojede, říká jen plán (dřív tu byl druhý výpočet
    se zprávami „nabij“, „než odjedeš přepoj“, „můžeš jet“)."""
    data.pop("away_plan", None)
    data["away"] = [[int(a.timestamp()), int(b.timestamp()), 1 if f else 0]
                    for a, b, f in away_list(cfg, PLAN, now, days=8) if b > now]
    data["away_src"] = {}                              # 5.240: odkud den je – „cal“ kalendář, „copy“ minulý týden (plán = nic)
    for i in range(9):
        d_ = now.date() + timedelta(days=i)
        s_ = plan_day(PLAN, d_)[1]
        if s_:
            data["away_src"][d_.isoformat()] = "cal" if s_ == "cal" else "copy"
    # 5.241 (Petr: přehled pro kontrolu, že se kalendáře načetly dobře): události po kalendářích na 8 dní
    if CAL is not None:
        d0_ = datetime(now.year, now.month, now.day, tzinfo=TZ).timestamp()
        data["cal_ev"] = [[int(a.timestamp()), int(b.timestamp()), i] for a, b, i in sorted(CAL_EV)
                          if b.timestamp() > d0_ and a.timestamp() < d0_ + 8 * 86400]
        data["cal_n"] = CAL_N
    else:
        data.pop("cal_ev", None)


def away7(data, st, now, topic, cfg):
    """6.237 (Petr: „plán na 7 dní dopředu pro dlouhé odjezdy, kdy žádná River nevydrží“): úseky nepřítomnosti za 30 h
    až 7 dní, dlouhé aspoň 4 h. Potřeba = obvyklý odběr chaty v tom úseku (load_w – když jsem pryč, vlastní spotřeba
    away_w). Každá velká River plně nabitá před odjezdem dá cap × (100 − rezerva − 5) %. Vydrží aspoň jedna → ✓,
    jinak ⚠ a jednou za úsek upozornění (ať je čas to vyřešit). data["away7"] pro web.
    6.238 (Petr: „dlouhý plán je hlavně proto, aby byl solár v tu chvíli úplně na max – na to je třeba několik dní ho
    nezapojovat + rezerva; jestli vydrží, je jen info“): solár – když ho od teď do odjezdu nezapojíš (chata doma na River,
    baterie se jen nabíjí), kdy bude podle předpovědi plný (≥ 98 #), kolik # bude mít při odjezdu a jestli pak úsek
    utáhne nad alarmem. Bez předpovědi na ty dny → „předpověď ještě není“."""
    data.pop("away7", None)
    M = energy_model(data, cfg, now)
    RV = river_models(data, cfg, now)
    if not RV:
        return
    res_pct = cfg.get("river_rezerva_pct") or 5           # 6.546: stejná hranice jako plán (dřív vlastní o 5 % vyšší)
    t30, t7 = now + timedelta(hours=30), now + timedelta(days=7)
    blocks = [(a, b) for a, b, f in away_list(cfg, PLAN, now, days=8)
              if t30 <= a < t7 and (b - a).total_seconds() >= 4 * 3600]
    out, sent = [], st.setdefault("away7_sent", [])
    hm = lambda x: x.strftime("%H:%M")
    preds = {p.get("d") for p in ((data.get("wxo") or {}).get("preds") or []) if p.get("kwh") is not None}
    sol_ok_in = M.get("ah_now") is not None and M.get("room") is not None and M.get("cap")
    for a, b in blocks:
        sol = None
        if sol_ok_in:
            top = M["ah_now"] + M["room"]
            pct = lambda L: round(M["alarm_soc"] + L / M["cap"] * 100)
            have = True                                # předpověď musí být na dny, kdy do konce úseku svítí slunce
            for i in range((b.date() - now.date()).days + 1):
                d_ = now.date() + timedelta(days=i)
                r_, _z = sun_times(cfg["sirka"], cfg["delka"], d_)
                if r_ and r_ < b and d_.isoformat() not in preds:
                    have = False
            L, t, full_t = M["ah_now"], now.timestamp(), None
            while t < a.timestamp():                   # doma chata na River, solár se jen nabíjí (měnič vypnutý)
                dt = min(600, a.timestamp() - t)
                L = max(0.0, krok_sol(M, L, t, dt, "r"))
                t += dt
                if full_t is None and L >= top - 0.02 * M["cap"]:
                    full_t = int(t)
            lo, _ = sim_level(M, a.timestamp(), b.timestamp(), L, top)
            sol = {"dep": pct(L), "full": full_t, "ok": lo > 0, "lo": pct(max(0.0, lo)), "fc": have}
        wh, t, curve = 0.0, a.timestamp(), []
        while t < b.timestamp():
            dt = min(600, b.timestamp() - t)
            wh -= krok_rv(M, 0.0, 100.0, t, dt)          # 6.547: stejný krok jako všude (100 Wh = 100 %)
            t += dt
            curve.append([int(t), round(wh)])
        rv = {}
        for k, v in RV.items():
            use = v["cap"] * (100 - res_pct) / 100
            h_ = (use / wh * (b - a).total_seconds() / 3600) if wh > 0 else 99
            rv[k] = {"name": v["name"], "use": round(use), "ok": use >= wh, "h": round(h_, 1), "est": v["est"]}
        ok = any(x["ok"] for x in rv.values())
        e = {"a": int(a.timestamp()), "b": int(b.timestamp()), "wh": round(wh), "ok": ok, "rv": rv, "sol": sol,
             "c": curve[::3] + ([curve[-1]] if curve and len(curve) % 3 != 1 else [])}
        out.append(e)
        if not ok:
            nic_ = e["nic"] = not (sol and sol["ok"] and sol["fc"])        # 6.546: utáhne to solár → řeší šetření soláru, ne další rada
            if nic_:
                fakt(data, "dlouhy", a=e["a"], b=e["b"], wh=e["wh"], use=max(x["use"] for x in rv.values()),
                     done=(lambda a_=e["a"]: st.setdefault("away7_sent", []).append(a_)) if e["a"] not in sent else None)
    st["away7_sent"] = [x for x in sent if x > now.timestamp() - 86400][-20:]
    # 6.240 (Petr: „základní funkce – nezapojovat solár, když bude potřeba na dlouhý odjezd, aby se stihl doplnit; rezerva
    # i na změnu počasí, ale ne neadekvátně dlouhá“): dlouhý odjezd, kterému žádná River nestačí → šetření soláru.
    # Začne nejpozději, jak to jde: kdyby chata jela ze soláru ještě dalších 6 h a pak už ne, stihne se do odjezdu
    # nabít do plna i při výrobě o solar_setrit_rezerva_pct (40 %) nižší než předpověď? Když ne → šetří se od teď do
    # odjezdu (chata doma jen na River, plán a rady solár nenabízejí). Jednou zapnuté platí do odjezdu (dokud úsek trvá).
    sv = st.get("sol_save") or {}
    bad = next((e for e in out if not e["ok"]), None)
    deps_ = {int(a.timestamp()) for a, b, f in away_list(cfg, PLAN, now, days=8)}
    if sv and not (sv.get("dep", 0) > now.timestamp() and sv.get("dep") in deps_
                   and (sv["dep"] - now.timestamp() < 30 * 3600 or any(e["a"] == sv["dep"] and not e["ok"] for e in out))):
        print(f"Šetření soláru na {datetime.fromtimestamp(sv['dep'], TZ):%d.%m. %H:%M} končí (odjezd proběhl nebo úsek už není)")
        st.pop("sol_save", None)
        sv = {}
    if bad and sol_ok_in and not sv:
        top = M["ah_now"] + M["room"]
        pf = 1 - (cfg.get("solar_setrit_rezerva_pct") if cfg.get("solar_setrit_rezerva_pct") is not None else 40) / 100
        L, t, t6 = M["ah_now"], now.timestamp(), now.timestamp() + 6 * 3600
        while t < bad["a"]:
            dt = min(600, bad["a"] - t)
            L = max(0.0, krok_sol(M, L, t, dt, "s" if t < t6 else "r", pf))
            t += dt
        # 6.300 (Petr: „šetření má smysl, jen když solár neutáhne den a noc – na jaře s delšími dny to ztratí smysl“):
        # když se solár do odjezdu nabije do plna (s rezervou počasí) i při běžném používání (chata pořád ze soláru),
        # nešetří se
        L2, t = M["ah_now"], now.timestamp()
        while t < bad["a"]:
            dt = min(600, bad["a"] - t)
            L2 = max(0.0, krok_sol(M, L2, t, dt, "s", pf))
            t += dt
        if L2 >= top - 0.02 * M["cap"]:
            print(f"Šetření soláru: není potřeba – solár se do odjezdu {datetime.fromtimestamp(bad['a'], TZ):%d.%m. %H:%M} nabije "
                  f"do plna i při běžném používání (utáhne den i noc)")
        elif L < top - 0.02 * M["cap"]:
            sv = {"dep": bad["a"], "ret": bad["b"], "from": int(now.timestamp())}
            st["sol_save"] = sv
            print(f"Šetření soláru začíná – odjezd {datetime.fromtimestamp(bad['a'], TZ):%d.%m. %H:%M} (s rezervou by se jinak "
                  f"nestihl nabít, jen ~{round(M['alarm_soc'] + L / M['cap'] * 100)} #)")
            if not in_quiet():
                fakt(data, "setrime_od", dep=bad["a"])
    data["sol_save"] = {"dep": sv["dep"], "ret": sv["ret"], "from": sv["from"]} if sv else None
    data["away7"] = {"t": int(now.timestamp()), "res": res_pct, "aw": round(M["night_w"]) if M.get("night_w") else None, "blk": out}
    for e in out:
        print(f"  7 dní: {datetime.fromtimestamp(e['a'], TZ):%d.%m. %H:%M}–{datetime.fromtimestamp(e['b'], TZ):%H:%M} "
              f"potřeba ~{e['wh']} Wh – " + ("✓ " if e["ok"] else "⚠ nic nevydrží: ")
              + ", ".join(f"{x['name']} {x['use']} Wh" for x in e["rv"].values())
              + (f"; solár (nezapojený do odjezdu): plný {datetime.fromtimestamp(e['sol']['full'], TZ):%d.%m. %H:%M}" if e["sol"] and e["sol"]["full"]
                 else f"; solár při odjezdu ~{e['sol']['dep']} #" if e["sol"] else "")
              + (f", úsek {'utáhne' if e['sol']['ok'] else 'neutáhne'}" + ("" if e["sol"]["fc"] else " (bez předpovědi)") if e["sol"] else ""))


def battery_sim(data, st, now, cfg):
    """5.125: karta „Jaká baterie“ – přehrání historie pro různé baterie (baterie.py), jednou denně."""
    import baterie
    import pocasi
    import panely
    typ_w = ((data.get("cons_cmp") or {}).get("day_typ_wh") or 0) / 24
    day_w = typ_w if typ_w > 3 else (cfg.get("noc_spotreba_W") or 30)
    q = [d["qc"]["cap"] for d in data.get("days", {}).values() if (d.get("qc") or {}).get("ok") and d["qc"].get("v2") == 3]
    baterie.update(data, st, now, cfg, sun_times, pocasi.model_for, panely.label_panels, energy_model(data, cfg, now)["night_w"], day_w,
                   cur_ah=eff_cap(data, cfg) if len(q) >= 2 else None)
    # 5.130: cena 1 kWh, kterou River dodá do chaty = cena kWh z generátoru × (kolik Wh se do River nabije na 100 %
    # ÷ kolik Wh River na 100 % dodá do chaty) – tj. i se ztrátami nabíjení a měniče River. Jen ze změřených hodnot.
    fu = data.get("fuel") or {}
    f_ = cfg.get("gen_palivo") if (fu.get(cfg.get("gen_palivo")) or {}).get("czk_kwh") else next((k for k, v in fu.items() if (v or {}).get("czk_kwh")), None)
    gen = (fu.get(f_) or {}).get("czk_kwh") if f_ else None
    rs = sorted(c["chg"]["per100"] / c["cap"] for c in (data.get("rv_cap") or {}).values()
                if c.get("cap") and (c.get("n") or 0) >= 2 and (c.get("chg") or {}).get("per100"))
    ratio = rs[len(rs) // 2] if rs else None
    if data.get("bsim"):
        data["bsim"]["price"] = {"czk_kwh": round(gen * ratio, 1) if gen and ratio else None, "gen": gen, "fuel": f_,
                                 "ratio": round(ratio, 2) if ratio else None}


def plan_today(data, st, now, topic, cfg):
    """5.235 (Petr): jednou za den tichá zpráva, jaký je plán (a odkud) – 5.248: večer ve 20:00 na zítřek, ať jde
    ještě opravit (ráno po odjezdu nemělo smysl; k odjezdu je zpráva 70 min předem)."""
    day = now.strftime("%Y-%m-%d")
    if not (20 <= now.hour < 23) or st.get("plan_day") == day:
        return
    st["plan_day"] = day
    d1 = now.date() + timedelta(days=1)
    ivs, src = plan_day(PLAN, d1)
    hm = lambda x: x.strftime("%H:%M")
    txt = "pryč " + ", ".join(f"{hm(a)}–{hm(b)}" for a, b, f in ivs) if ivs else "doma"
    ntfy(topic, f"📅 Zítra {txt}", ("Podle kalendáře – " if src == "cal" else f"Podle minulého týdne ({src.day}. {src.month}.) – " if src else "")
         + "když to nesedí, uprav plán, ať hlídač počítá správně.", 2, "calendar",
         actions=[{"action": "view", "label": "Otevřít plán", "url": DASHBOARD + "#plan", "clear": True}], view=False)


def plan_reminder(data, st, now, topic, cfg):
    """5.118: v neděli od 20:00 jednou: „📅 Doplň plán na příští týden“ – rovnou otevře tabulku na webu."""
    if now.weekday() != 6 or now.hour < 20 or st.get("plan_rem") == now.strftime("%Y-%m-%d"):
        return
    st["plan_rem"] = now.strftime("%Y-%m-%d")
    days = [(now + timedelta(days=i)).date() for i in range(1, 8)]
    if all(d in PLAN for d in days):
        return
    ntfy(topic, "📅 Doplň plán na příští týden", "Kdy budeš pryč – podle toho hlídač hlídá solár, River a nabíjení.",
         3, "calendar", actions=[{"action": "view", "label": "Otevřít plán", "url": DASHBOARD + "#plan", "clear": True}], view=False)


def capacity_check(data, st, now, cfg):
    """5.101: test kapacity solární baterie jen ze skutečného klidu (≥ 2 h bez proudu a bez slunce – kotvy #).
    Dřív se bralo ranní napětí během odběru jako klidové → nabití vyšlo nízko → kapacita ~58 Ah (štítek 200).
    • „klid → klid“: dvě kotvy do 48 h, nabití se mezi nimi změnilo aspoň o 15 %: kapacita = Ah mezi nimi ÷ změna nabití
    • „plná → klid“: Float a do 30 h kotva klidu (aspoň o 15 % níž): kapacita = Ah od Float ÷ (100 % − nabití v klidu)
    Ah = počítadlo # (nabíjení × 0,9 − odběr), odběr musí být známý aspoň v 80 % bodů. Výsledek days[k]["qc"]
    (v = 2, m = "rest" / "full"); eff_cap bere medián testů v = 2 (aspoň 2), jinak kapacita_odhad_Ah."""
    pts = [p for p in data.get("points", []) if p.get("qr") is not None]
    rests = data.get("rests") or []
    if not pts or not rests:
        return
    fts = fix_ts(cfg)
    qr_at = {p["t"]: p["qr"] for p in pts}

    def known(a, b):
        w = [p for p in pts if a <= p["t"] <= b]
        return len(w) >= 6 and sum(1 for p in w if p.get("lu")) <= 0.2 * len(w)

    # 5.105: klid až 6 h po posledním nabíjení – 24. 10. kleslo napětí po nabíjení z 12,56 na 12,40 V při odběru jen 1,9 Ah
    # (povrchové napětí po nabíjení drží mnohem déle než 2 h) → testy dávaly ~55 Ah
    # 6.71 (diagnostika, Petr: „co použít pro výpočet včerejšek?“): klidové kotvy za poslední 3 dny a proč z nich není test
    _tz = lambda x: datetime.fromtimestamp(x, TZ).strftime("%d.%m. %H:%M")
    _r3 = [r for r in rests if r["t"] >= now.timestamp() - 3 * 86400]
    print("Klidové kotvy (3 dny): " + (" | ".join(f"{_tz(r['t'])} {r['v']:.2f} V {r['soc']} % klid {r.get('h')} h, po nabíjení {r.get('sc')} h"
                                                 + ("" if (r.get("sc") or 0) >= 6 else " (moc brzy po nabíjení)") for r in _r3) or "žádné"))
    _ok = [r for r in _r3 if (r.get("sc") or 0) >= 6]
    for i_, B_ in enumerate(_ok[1:], 1):
        A_ = _ok[i_ - 1]
        w_ = [p for p in pts if A_["t"] <= p["t"] <= B_["t"]]
        lu_ = sum(1 for p in w_ if p.get("lu"))
        print(f"Test kapacity – dvojice {_tz(A_['t'])} → {_tz(B_['t'])}: změna nabití {abs(B_['soc'] - A_['soc'])} % (potřeba 15), "
              f"{(B_['t'] - A_['t']) / 3600:.0f} h (max 48), Ah {abs(B_['qr'] - A_['qr']):.1f}, odběr neznámý v {lu_}/{len(w_)} bodech (max 20 %)")
    rests = [r for r in rests if (r.get("sc") or 0) >= 6]
    tests = []
    for i, B in enumerate(rests):
        if B["t"] < fts:
            continue
        best = None
        for A in rests[:i]:                                  # klid → klid
            if B["t"] - A["t"] > 48 * 3600 or abs(B["soc"] - A["soc"]) < 15 or A["t"] < fts:
                continue
            if not known(A["t"], B["t"]):
                continue
            ah = abs(B["qr"] - A["qr"])
            cap = ah / (abs(B["soc"] - A["soc"]) / 100)
            best = {"m": "rest", "ah": round(ah, 1), "ve": A["v"], "soce": A["soc"], "te": int(A["t"]),
                    "v": B["v"], "soc": B["soc"], "t": int(B["t"]), "cap": round(cap)}
        ft = max((f for f in data.get("fulls") or [] if fts <= f < B["t"] and B["t"] - f <= 30 * 3600), default=None)
        if not best and ft and 100 - B["soc"] >= 15 and ft in qr_at and known(ft, B["t"]):   # plná → klid
            ah = qr_at[ft] - B["qr"]
            if ah > 0:
                best = {"m": "full", "ah": round(ah, 1), "tf": int(ft), "v": B["v"], "soc": B["soc"], "t": int(B["t"]),
                        "cap": round(ah / ((100 - B["soc"]) / 100))}
        if best:
            best["ok"] = 40 <= best["cap"] <= 300
            best["v2"] = 3
            if not best["ok"]:
                best["why"] = "nesmyslný výsledek"
            tests.append(best)
    seen_k = set()
    # 6.91 (večerní kontrola 25. 11.: dva testy končí stejný den – 24. 11. 112 Ah a 100 Ah – a přepisovaly se pod jedním
    # klíčem, každý běh oba znovu; jeden se ztrácel): za den se drží test z největšího odběru (nejpřesnější), ostatní
    # v days[k]["qcs"] (pro přehled); zápis a výpis jen při skutečné změně
    byd = {}
    for tst in tests:
        byd.setdefault(datetime.fromtimestamp(tst["t"], TZ).strftime("%Y-%m-%d"), []).append(tst)
    for k, L in byd.items():
        tst = max(L, key=lambda q: (q.get("ok", False), q["ah"]))
        seen_k.add(k)
        day = data["days"].setdefault(k, {})
        old = day.get("qc") or {}
        if old.get("v2") != 3 or old.get("t") != tst["t"] or old.get("cap") != tst["cap"] or old.get("ah") != tst["ah"]:
            day["qc"] = tst                        # 5.115: i když se po opravě dat změnil výsledek
            print("Test kapacity", k, tst)
        day["qcs"] = [{"t": q["t"], "ah": q["ah"], "cap": q["cap"], "ok": q.get("ok")} for q in sorted(L, key=lambda q: q["t"])]
    # 5.115: test, který z opravených dat už nevychází, smazat – jen dokud jsou jeho body v historii (aspoň 2 dny před ním)
    t_first = pts[0]["t"]
    for k, day in data["days"].items():
        q = day.get("qc") or {}
        if q.get("v2") == 3 and k not in seen_k and q.get("t") and q["t"] - 2 * 86400 >= t_first:
            day.pop("qc")
            log("ev", f"Test kapacity {k} zrušen – po opravě dat už nevychází")


def river_for_plug(pid, pname, rivers, cfg):
    """5.04: EcoFlow River k zásuvce na jejím výstupu – podle nastavení river_sn („2:1167, 3:0035“), jinak podle
    prvních 3 písmen jména bez diakritiky (ZLUTA ECFLW (2) ↔ ŽLUT. VELKÁ ECFLW)."""
    import re as _re, unicodedata as _ud
    norm = lambda x: _re.sub(r"[^a-z0-9 ]", " ", _ud.normalize("NFD", str(x or "")).encode("ascii", "ignore").decode().lower())
    for part in str(cfg.get("river_sn") or "").split(","):
        if ":" in part:
            a, b = (x.strip() for x in part.split(":", 1))
            if a == str(pid) and b:
                m = next((r for r in rivers if str(r.get("sn", "")).upper().endswith(b.upper())), None)
                if m:
                    return m
    w = [x for x in norm(_re.sub(r"\([^)]*\)", " ", str(pname or ""))).split() if x]
    if not w:
        return None
    hits = [r for r in rivers if norm(r.get("name")).split()[:1] and norm(r.get("name")).split()[0][:3] == w[0][:3]]
    return hits[0] if len(hits) == 1 else None


def river_capacity_safe(data, st, now, cfg):
    """5.71: chybu výpočtu kapacity ukázat přímo v kartě na webu (ne jen v Deníku)."""
    data.pop("rv_cap_err", None)
    try:
        river_capacity(data, st, now, cfg)
    except Exception as e:
        import traceback
        tb = traceback.extract_tb(e.__traceback__)[-1]
        data["rv_cap_err"] = f"{type(e).__name__}: {str(e)[:120]} (řádek {tb.lineno})"
        raise


def river_capacity(data, st, now, cfg):
    """5.69/5.72: skutečná kapacita každé River z vybíjení: úsek, kdy % jen klesá (nenabíjí se, i ≤ 20 W), aspoň o 20 %.
    Energie = co River dala do chaty: hodinová historie zásuvky Tapo na jejím výstupu (počítadlo zásuvky – přesné
    i přes díry v datech), jinak měření po 10 min, jinak výstup z EcoFlow. Kapacita = Wh ÷ (pokles % / 100).
    st["rv_ses"][SN] = poslední úseky, data["rv_cap"] pro web."""
    rivers = [r for r in (data.get("rivers") or []) if not r.get("gen") and r.get("sn")]
    data["rv_cap"] = {}
    if not rivers:
        return
    if st.get("rv_ses_v") != 3:                       # 5.72: díry do 3 h, historie zásuvky; 5.89: dělení po stání → přepočítat
        st["rv_ses"], st["rv_ses_v"] = {}, 3
    names = data.get("plug_names") or {}
    hist = data.get("tp_hist") or {}
    plug_of = {}
    for pid in ips(cfg.get("zasuvky_river")):
        r = river_for_plug(pid, names.get(pid), rivers, cfg)
        if r:
            plug_of[str(r["sn"])[-6:]] = pid

    def hist_wh(pid, a, b):
        """Energie zásuvky mezi a a b z hodinové historie (poměrná část krajních hodin); None, když hodina chybí."""
        h = hist.get(pid) or {}
        tot, t = 0.0, a
        while t < b:
            lt = datetime.fromtimestamp(t, TZ)
            dk = lt.strftime("%Y-%m-%d")
            arr = h.get(dk)
            if not arr:
                return None
            mid = datetime(lt.year, lt.month, lt.day, tzinfo=TZ).timestamp()
            i = int((t - mid) // 3600)
            if i >= len(arr) or arr[i] is None:
                return None
            h0 = mid + i * 3600
            seg = min(b, h0 + 3600) - t
            tot += arr[i] * seg / 3600
            t = h0 + 3600
        return tot

    pts = data.get("points") or []
    ses_all = st.setdefault("rv_ses", {})
    out = {}
    for r in rivers:
        k6 = str(r["sn"])[-6:]
        pid = plug_of.get(k6)
        ser = []
        for p in pts:
            e = next((x for x in p.get("rv") or [] if x.get("k") == k6), None)
            if not e or e.get("s") is None:
                continue
            w = (p.get("tp") or {}).get(pid) if pid else None
            ser.append((p["t"], float(e["s"]), e.get("i") or 0, w if w is not None else e.get("o"), w is not None, e.get("de")))
        sess, cur = [], None
        for i, (t, s_, iw, w, isplug, de) in enumerate(ser):
            prev = ser[i - 1] if i else None
            # 5.89: River aspoň 1 h stála (výstup ≤ 3 W) → nové vybíjení (dřív se slepila vybíjení přes celé dny)
            stood = cur is not None and cur.get("idle0") is not None and t - cur["idle0"] >= 3600
            brk = cur is None or prev is None or t - prev[0] > 3 * 3600 or iw > 20 or s_ > cur["min"] + 1 or stood
            if brk:
                if cur and cur["s0"] - cur["s1"] >= 20:
                    sess.append(cur)
                cur = None if iw > 20 else {"t0": t, "s0": s_, "min": s_, "t1": t, "s1": s_, "wh": 0.0, "wh_d": 0.0,
                                            "plug": True, "gap": 0, "de0": de, "de1": de}
                continue
            cur["wh"] += ((prev[3] or 0) + (w or 0)) / 2 * (t - prev[0]) / 3600
            cur["plug"] = cur["plug"] and isplug
            cur["gap"] = max(cur["gap"], t - prev[0])
            if s_ < cur["s1"]:
                cur["t1"], cur["s1"], cur["wh_d"] = t, s_, cur["wh"]
                if de is not None:
                    cur["de1"] = de
            if cur.get("de0") is None and de is not None:
                cur["de0"] = de
            cur["min"] = min(cur["min"], s_)
            if w is not None and w <= 3:
                cur["idle0"] = cur.get("idle0") or t
            elif w is not None:
                cur["idle0"] = None
        live = None
        if cur and cur["s0"] - cur["s1"] >= 5:
            live = cur
            if cur["s0"] - cur["s1"] >= 20 and (now.timestamp() - cur["t1"] > 3 * 3600 or cur["s1"] <= 2):
                sess.append(cur)
                live = None

        def energy(x):
            hw = hist_wh(pid, x["t0"], x["t1"]) if pid else None
            if hw is not None and hw > 0:
                return hw, "zásuvka – počítadlo"
            return x["wh_d"], ("zásuvka – měření" if x["plug"] else "EcoFlow") + (" s dírami" if x["gap"] > 2400 else "")
        keep = {str(x["t0"]): x for x in ses_all.get(k6, [])}
        for x in sess:
            drop = x["s0"] - x["s1"]
            wh, src = energy(x)
            if drop < 20 or wh <= 0:
                continue
            for kk in [kk for kk, y in keep.items() if y["t0"] < x["t1"] and y["t1"] > x["t0"]]:
                keep.pop(kk)                           # starší kratší úsek ze stejného vybíjení
            keep[str(int(x["t0"]))] = {"t0": int(x["t0"]), "t1": int(x["t1"]), "s0": round(x["s0"]), "s1": round(x["s1"]),
                                       "wh": round(wh), "cap": round(wh / (drop / 100)), "src": src}
            if x.get("de0") is not None and x.get("de1") is not None and x["de1"] > x["de0"]:
                keep[str(int(x["t0"]))]["bde"] = round(x["de1"] - x["de0"], 3)   # 5.73: dle počítadla EcoFlow (baterie)
        lst = sorted(keep.values(), key=lambda x: x["t0"])[-20:]
        ses_all[k6] = lst
        last8 = lst[-8:]
        caps = sorted(x["cap"] for x in last8)
        nom = r.get("wh") or 768
        lv = None
        if live:
            wh, src = energy(live)
            lv = {"t0": int(live["t0"]), "s0": round(live["s0"]), "s1": round(live["s1"]), "wh": round(wh)}
            if live.get("de0") is not None and live.get("de1") is not None and live["de1"] > live["de0"]:
                lv["bde"] = round(live["de1"] - live["de0"], 3)
        # 5.74: nabíjení (generátor / síť) – kolik Wh vzala River (vstup podle EcoFlow) při nárůstu aspoň o 20 %
        chg, cc = [], None
        for i, (t, s_, iw, w, isplug, de) in enumerate(ser):
            prev = ser[i - 1] if i else None
            if iw > 20 and prev is not None and t - prev[0] <= 2400 and cc is not None:
                cc["wh"] += ((prev[2] or 0) + iw) / 2 * (t - prev[0]) / 3600
                if s_ > cc["s1"]:
                    cc["t1"], cc["s1"], cc["wh_u"] = t, s_, cc["wh"]
                continue
            if cc and cc["s1"] - cc["s0"] >= 20:
                chg.append(cc)
            cc = {"t0": t, "s0": s_, "t1": t, "s1": s_, "wh": 0.0, "wh_u": 0.0} if iw > 20 else None
        if cc and cc["s1"] - cc["s0"] >= 20 and now.timestamp() - cc["t1"] > 1800:
            chg.append(cc)
        kc = {str(x["t0"]): x for x in st.setdefault("rv_chg", {}).get(k6, [])}
        for x in chg:
            rise = x["s1"] - x["s0"]
            if x["wh_u"] <= 0:
                continue
            for kk in [kk for kk, y in kc.items() if y["t0"] < x["t1"] and y["t1"] > x["t0"]]:
                kc.pop(kk)
            kc[str(int(x["t0"]))] = {"t0": int(x["t0"]), "t1": int(x["t1"]), "s0": round(x["s0"]), "s1": round(x["s1"]),
                                     "wh": round(x["wh_u"]), "per100": round(x["wh_u"] / (rise / 100))}
        lc = sorted(kc.values(), key=lambda x: x["t0"])[-20:]
        st["rv_chg"][k6] = lc
        pc = sorted(x["per100"] for x in lc[-8:])
        out_chg = {"per100": pc[len(pc) // 2] if pc else None, "n": len(pc), "ses": lc[-6:]}
        # 5.134: kolik Wh stojí 1 % nabití v různých pásmech (0–20 … 80–100 %) – je nabíjení u plné dražší?
        # Z bodů během nabíjení (generátor po 30 s), mezi sousedními body do 20 min, kde % vzrostla.
        bins = st.setdefault("rv_bins", {}).setdefault(k6, {})
        seen_t = st.setdefault("rv_bins_t", {}).get(k6, 0)
        for (t1, s1, i1, *_), (t2, s2, i2, *_) in zip(ser, ser[1:]):
            if t2 <= seen_t or i1 <= 20 or i2 <= 20 or not 0 < t2 - t1 <= 1200 or s2 <= s1:
                continue
            bk = str(min(80, int(s1 // 20) * 20))
            bb = bins.setdefault(bk, [0.0, 0.0])
            bb[0] += (i1 + i2) / 2 * (t2 - t1) / 3600
            bb[1] += s2 - s1
        if ser:
            st["rv_bins_t"][k6] = max(seen_t, ser[-1][0])
        out_chg["bins"] = {b_: round(v_[0] / v_[1], 1) for b_, v_ in bins.items() if v_[1] >= 5}
        out[k6] = {"name": r.get("name"), "nom": nom, "ses": last8, "bat": r.get("bat"), "chg": out_chg,
                   "cap": caps[len(caps) // 2] if caps else None, "n": len(caps),
                   "drop_sum": sum(x["s0"] - x["s1"] for x in last8), "live": lv}
    data["rv_cap"] = out

def rv_lvl(rs, st, cfg):
    """6.474 (Petr 21. 12.: „všechna rozhodování mají jít z jednoho místa“; barvy „sedí“): stav napájecí River pro aplikaci –
    (barva, vydrží do rána). 🔴 bad = dojde do 30 min / bez proudu, 🟠 warn = ≤ 15 % nebo do rána
    nevydrží, 🟢 ok = jinak. Do rána: True / False / None (hlídač ráno nespočítal – aplikace nic nedopočítává)."""
    lim = cfg.get("river_vymenit_pod") if cfg.get("river_vymenit_pod") is not None else 15
    ok_m = (rs["until"] >= rs["t_m"]) if rs.get("t_m") and rs.get("until") else None
    al_ = ((st or {}).get("al") or {}).get("rv_" + str(rs.get("sn") or ""))
    if (al_ and (al_.get("lvl") or 0) >= 2) or (rs.get("until") and rs["until"] - time.time() <= 1800):      # 6.541: dojde do 30 min
        return "bad", ok_m
    return ("warn" if (rs.get("soc") is not None and rs["soc"] <= lim) or ok_m is False else "ok"), ok_m


def river_supply(data, st, now, topic, cfg, rise, set_):
    """Která River teď napájí chatu, kolik má a na jak dlouho vydrží při průměrném odběru (poslední 3 h).
    data["river_sup"] = {name, soc, w, h, until}; Upozorňuje jen centrum (plan_card)."""
    rv = data.get("rivers") or []
    act = []
    if now.timestamp() - (data.get("rivers_t") or 0) <= 3600:
        # 4.82: chatu napájí jen velká River (malá nikdy – ta jen spotřebiče); a jen když chata nejede ze soláru
        inv_ = data.get("inverter") or {}
        # 5.120: chatu napájí River jen podle jednoho výpočtu (cabin_src): solár i „nevíme“ = River chatu nenapájí
        # 5.259 (Petr: na kartě River chyběla výdrž): „nevíme“ už neznamená solár – když velká River dává do chaty proud,
        # chata jede z ní
        on_solar = now.timestamp() - inv_.get("t", 0) < 1800 and inv_src(inv_, cfg) == "s"
        act = [(i, r) for i, r in enumerate(rv) if r.get("online") and r.get("soc") is not None and not on_solar
               and (r.get("wh") or 768) >= 500 and (r.get("out_w") or 0) - (r.get("in_w") or 0) > 3]
    plug_extra = {}
    if not act:
        river_supply_plugs(data, now, cfg)      # bez EcoFlow: pozná se ze zásuvek na výstupu River
        # 5.04: zásuvka ukáže, která River napájí; % a výdrž doplnit z EcoFlow podle spárování (jinak hodinky
        # i web psaly „% až z EcoFlow“, i když EcoFlow % posílá)
        ps = data.get("river_sup")
        r = river_for_plug(ps.get("id"), ps.get("name"), rv, cfg) if ps and ps.get("plug") else None
        if not r or r.get("soc") is None or not r.get("online"):
            return
        avg = ps.get("w") or 0
        plug_extra = {k: ps.get(k) for k in ("now", "t0", "wh", "id")}
    else:
        i, r = max(act, key=lambda x: x[1].get("out_w") or 0)
        cur = (r.get("out_w") or 0) - (r.get("in_w") or 0)
        # 6.551: od skutečného přepnutí (dřív nejvýš 3 h zpátky – „od“ se pořád posouvalo); průměr W jen z posledních 3 h (5.39)
        k6 = str(r.get("sn", ""))[-6:]
        big_ = {str(x.get("sn", ""))[-6:] for x in rv if (x.get("wh") or 768) >= 500}

        def vystup(p):
            o_ = {x.get("k"): x.get("o") for x in p.get("rv") or []}
            return o_.get(k6), max([o_.get(k) or 0 for k in big_ if k != k6] or [0])
        t0, wh, vals = od_prepnuti(data.get("points", []), now.timestamp(), cur, vystup)
        avg = sum(vals) / len(vals) if len(vals) >= 3 else cur
        plug_extra = {"now": round(cur), "t0": int(t0), "wh": round(wh)}
    if avg < 3:
        data.pop("river_sup", None)
        return
    cap = r.get("wh") or cfg.get("river_Wh") or 768                 # 4.62: kapacita podle modelu z EcoFlow
    res = cfg.get("river_rezerva_pct") or 5
    # 5.121 (V7): bez změřeného úbytku % podle změřené kapacity River (kolik Wh skutečně dodala do chaty na 100 %,
    # karta Skutečná kapacita), štítek × 0,9 jen když ještě není změřená
    rc_ = (data.get("rv_cap") or {}).get(str(r.get("sn", ""))[-6:]) or {}
    use_wh = rv_use_wh(rc_, cap)
    k6 = str(r.get("sn", ""))[-6:]
    M_ = energy_model(data, cfg, now)                                # 6.547: výdrž i stav ráno jen z vydrz_river
    until, soc_m, mor = vydrz_river(M_, cfg, now, r["soc"], use_wh)
    h = (until - now.timestamp()) / 3600
    pph = (M_["load_w"](now.timestamp()) or 0) / use_wh * 100    # 5.123: %/h teď podle obvyklého odběru (web stejně)
    data["river_sup"] = {"name": r["name"], "soc": round(r["soc"]), "w": round(avg), "h": round(h, 1), "until": until, "pph": round(pph, 2),
                         "typ_w": round(M_["load_w"](now.timestamp()) or 0), "cap_est": not (rc_.get("cap") and (rc_.get("n") or 0) >= 2),
                         "soc_m": soc_m, "t_m": int(mor) if mor else None,
                         "cap": cap, "res": res, "sn": str(r.get("sn", ""))[-6:], **plug_extra}
    data["river_sup"]["lvl"], data["river_sup"]["ok_m"] = rv_lvl(data["river_sup"], st, cfg)   # 6.474: aplikace jen převezme
    print(f"River – stav pro aplikaci: {data['river_sup']['lvl']}, do rána {'?' if data['river_sup']['ok_m'] is None else 'vydrží' if data['river_sup']['ok_m'] else 'nevydrží'}")
    for r_l in data.get("rivers") or []:                 # 6.474: barva v seznamu River – napájecí podle stavu, ostatní ≤ 15 % 🟠
        if r_l.get("soc") is not None:
            r_l["lvl"] = data["river_sup"]["lvl"] if str(r_l.get("sn", ""))[-6:] == data["river_sup"]["sn"] else \
                rv_lvl({"sn": str(r_l.get("sn", ""))[-6:], "soc": r_l["soc"]}, {}, cfg)[0]
    print(f"River napájí chatu: {r['name']} {round(r['soc'])} %, ~{round(avg)} W, vydrží do {rel_day(until, now)} "
          f"{datetime.fromtimestamp(until, TZ).strftime('%H:%M')}")


def river_runtimes(data, now, cfg):
    """5.267 (Petr: „žlutá utáhne chatu 28 h???“ – web počítal s pevnými 25 W): výdrž každé velké River, kdyby od teď
    napájela chatu – stejný výpočet jako „vydrží do“ u River, která chatu napájí (obvyklý odběr chaty den / noc,
    změřená kapacita, rezerva). data["rv_run"] = {k6: until}; vypnutá River podle posledního známého %."""
    M_ = energy_model(data, cfg, now)
    rl, rc, ts_ = data.get("rv_last") or {}, data.get("rv_cap") or {}, now.timestamp()
    out, plan_out = {}, {}
    for r in data.get("rivers") or []:
        cap = r.get("wh") or cfg.get("river_Wh") or 768
        if cap < 500:
            continue                                          # malá River chatu nenapájí
        k6 = str(r.get("sn", ""))[-6:]
        soc = r.get("soc") if r.get("online") and r.get("soc") is not None else (rl.get(k6) or {}).get("soc")
        if soc is None:
            continue
        rc_ = rc.get(k6) or {}
        use_wh = rv_use_wh(rc_, cap)
        run_from = lambda t0: vydrz_river(M_, cfg, now, soc, use_wh, t0)[0]     # 6.547: jediný výpočet
        out[k6] = run_from(ts_)
        # 6.11 (Petr: „o půlnoci přepnu na žlutou – do kdy vydrží?“): když ji plán chystá na později, výdrž od toho času
        nx = next((g for g in ((data.get("wplan") or {}).get("segs") or []) if g.get("src") == r.get("sn") and g["a"] > ts_ + 300), None)
        if nx:
            plan_out[k6] = [int(nx["a"]), run_from(nx["a"])]
        print(f"Výdrž River {r.get('name')}: {round(soc)} % (počítá s {use_wh:.0f} Wh do chaty na 100 %, z {rc_.get('n')} vybíjení) → do {rel_day(out[k6], now)} {datetime.fromtimestamp(out[k6], TZ).strftime('%H:%M')}"
              + (f", podle plánu od {datetime.fromtimestamp(nx['a'], TZ).strftime('%H:%M')} do {rel_day(plan_out[k6][1], now)} {datetime.fromtimestamp(plan_out[k6][1], TZ).strftime('%H:%M')}" if nx else ""))
    data["rv_run"], data["rv_run_plan"] = out, plan_out
    data["sm_run"] = vydrz_mala(data, cfg, now)          # 6.547: malá River – světla (aplikace jen ukáže)
    print("Výdrž malé River:", datetime.fromtimestamp(data["sm_run"], TZ).strftime("do %d.%m. %H:%M") if data["sm_run"] else "déle než 14 dní / neznámo")
    try:   # 6.12: obvyklý odběr chaty po hodinách (pro kontrolu výdrže)
        d0 = now.replace(minute=30, second=0, microsecond=0)
        print("Obvyklý odběr chaty po hodinách:", ", ".join(f"{(d0 + timedelta(hours=i)).strftime('%H')}h {M_['load_w']((d0 + timedelta(hours=i)).timestamp()):.0f} W" for i in range(0, 18)))
        print(f"Spotřeba ze skutečnosti: spím / pryč {M_['night_w']:.0f} W, doma vzhůru {M_['day_w']:.0f} W (hodin měření {(data.get('spotr') or {}).get('h')})")
    except Exception as e_:
        print("Odběr po hodinách:", e_)


def od_prepnuti(points, ts, cur, vystup):
    """6.551 (Petr 29. 12.: „2“ – počítat od skutečného přepnutí): od kdy chata jede z téhle River bez přerušení a kolik Wh z ní za tu
    dobu vzala. vystup(bod) = (W z téhle River | None, W z ostatních velkých). Konec zpátky v čase: dodává jiná River, nebo tahle aspoň 20 min nic
    (chvilka bez odběru přepnutí není). Dodávají-li obě (starý údaj odpojené River), bod nerozhoduje.
    → (od kdy, Wh, [W za poslední 3 h])"""
    t0, wh, w0, vals, nic = ts, 0.0, cur, [], None
    for p in reversed(points):
        w, jina = vystup(p)
        if w is None or p["t"] > ts or (w > 3 and jina > 3):
            continue
        if w <= 3:
            nic = nic or p["t"]
            if jina > 3 or nic - p["t"] >= 1200:
                break
            continue
        nic = None
        wh += (w0 + w) / 2 * min(t0 - p["t"], 1800) / 3600
        t0, w0 = p["t"], w
        if p["t"] >= ts - 3 * 3600:
            vals.append(w)
    return t0, wh, vals


def river_supply_plugs(data, now, cfg):
    """Záloha, když z EcoFlow nic nepřichází: kterou River chata právě tahne, se pozná ze zásuvky Tapo
    na jejím výstupu (zasuvky_river). data["river_sup"] = {name, w, t0, wh, plug: True} – bez % a výdrže."""
    data.pop("river_sup", None)
    inv = data.get("inverter") or {}
    ts = now.timestamp()
    if not inv or ts - inv.get("t", 0) > 1800:
        return
    ids = ips(cfg.get("zasuvky_river"))
    act = [p for p in inv.get("tp", []) if str(p.get("ip")) in ids and (p.get("w") or 0) > 3 and not p.get("gone")]
    if not act or inv_src(inv, cfg) in ("s", "?"):     # solár / nevíme (5.120) – River jen napájí nějaký spotřebič
        return
    p = max(act, key=lambda x: x.get("w") or 0)
    pid = str(p["ip"])
    import re as _re
    name = _re.sub(r"^\s*(\([^)]*\)\s*)+", "", str(p.get("n") or "")).strip() or f"River ({pid})"
    def vystup(q):
        tp_ = q.get("tp") or {}
        return tp_.get(pid), max([tp_.get(i) or 0 for i in ids if i != pid] or [0])
    t0, wh, vals = od_prepnuti(data.get("points", []), ts, p.get("w") or 0, vystup)
    avg = sum(vals) / len(vals) if len(vals) >= 3 else (p.get("w") or 0)
    data["river_sup"] = {"name": name, "w": round(avg), "now": round(p.get("w") or 0), "t0": int(t0),
                         "wh": round(wh), "id": pid, "plug": True}


def gen_sessions(data, st, now, topic, cfg):
    """Záznam běhů generátoru: od kdy do kdy, kolik dodal (zásuvka Tapo generátoru) a o kolik se nabily River.
    data["gen_log"] = [{t0, t1, wh, rv: {sn: {name, s0, s1}}, src}], poslední běh zůstane vidět i po vypnutí."""
    ts = int(now.timestamp())
    inv = data.get("inverter") or {}
    fresh = inv and ts - inv.get("t", 0) < 1800
    gip = str(cfg.get("zasuvka_generator") or "").strip()
    g = (inv.get("gen") or {}) if fresh else {}
    gen_on = (g.get("w") or 0) > 5
    rv_fresh = ts - (data.get("rivers_t") or 0) < 3600
    rivers = [r for r in (data.get("rivers") or []) if r.get("online")] if rv_fresh else []
    auto_on = bool((data.get("river_auto") or {}).get("on"))
    chg = [r for r in rivers if (r.get("in_w") or 0) > 20]
    # 4.77: běh generátoru jen podle jeho zásuvky. Dřív stačilo, že se nějaká River nabíjí – jenže River se
    # nabíjí i z jiné River (červená z malé) a web pak všude psal „nabíjí se z generátoru“ / „generátor běží“.
    # Podle River jen když zásuvka generátoru není nastavená.
    active = gen_on or (not gip and bool(chg) and not auto_on)
    go = st.get("gen_off")
    if go and fresh:                                       # 5.95: „vypni generátor“ trvá, dokud generátor běží (max 6 h)
        still = gen_on and ts - go.get("t", ts) < 6 * 3600
        alarm(st, topic, "gen_off", still, "⛽ Vypni generátor – nabíjení skončilo", go.get("msg", ""), 4, "fuelpump",
              ok_title="✓ Generátor vypnutý")
        if not still:
            st.pop("gen_off", None)
    log_ = data.setdefault("gen_log", [])
    if not st.get("gen_bf"):                          # jednorázově: dohledat dřívější běhy z uložených bodů (14 dní)
        st["gen_bf"] = True
        try:
            pts = data.get("points", [])
            on = [p for p in pts if ((p.get("tp") or {}).get(gip) or 0) > 5]
            runs, run = [], []
            for p_ in on:
                if run and p_["t"] - run[-1]["t"] > 2400:
                    runs.append(run); run = []
                run.append(p_)
            if run:
                runs.append(run)
            names = [r.get("name") for r in (data.get("rivers") or [])]
            for run in runs:
                t0, t1 = run[0]["t"], run[-1]["t"]
                if t1 - t0 < 600 or (cur := st.get("gen_cur")) and cur.get("t0", 0) <= t1:
                    continue
                wh = 0.0
                for a_, b_ in zip(run, run[1:]):
                    wh += a_["tp"][gip] * min(b_["t"] - a_["t"], 1800) / 3600
                before = next((p_ for p_ in reversed(pts) if p_["t"] <= t0 and p_.get("rv")), None)
                after = next((p_ for p_ in pts if p_["t"] >= t1 and p_.get("rv")), None)
                rv = {}
                if before and after:
                    for i, (x, y) in enumerate(zip(before["rv"], after["rv"])):
                        if x.get("s") is not None and y.get("s") is not None and y["s"] > x["s"]:
                            rv[str(i)] = {"name": names[i] if i < len(names) else "River", "s0": x["s"], "s1": y["s"], "chg": True}
                log_.append({"t0": t0, "t1": t1, "wh": round(wh, 1), "rv": rv, "src": "body"})
            log_.sort(key=lambda r: r["t0"])
        except Exception as e:
            print("Generátor – zpětně:", e)
    cur = st.get("gen_cur")
    day_wh = lambda: ((data.get("days", {}).get(now.strftime("%Y-%m-%d")) or {}).get("tp") or {}).get(gip)
    # 4.34: výchozí stav počítadla = co dnes dodaly už UKONČENÉ běhy. Dřív se brala hodnota počítadla v chvíli, kdy
    # hlídač běh poprvé uviděl – když běh začal v mezeře (Flip nemohl posílat), energie z té doby se ztratila
    # (19. 10.: web 0,29 kWh, zásuvka 1,3 kWh). Zásuvka generátoru měří jen generátor, takže zbytek patří tomuto běhu.
    d0 = now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    prev_today = lambda: sum(r.get("wh") or 0 for r in log_ if (r.get("t0") or 0) >= d0)
    if cur and not cur.get("w0fix") and cur.get("d") == now.strftime("%Y-%m-%d") and cur.get("src") == "tapo":
        cur["w0"] = min(cur.get("w0") or 0.0, prev_today())
        cur["w0fix"] = True
    if active:
        if not cur:
            t0 = int(g.get("since") or ts) if gen_on else ts       # Flip ví, kdy se zásuvka objevila
            dw0 = day_wh()
            cur = {"t0": min(t0, ts), "src": "tapo" if gen_on else "river", "rv": {}, "wh": 0.0, "w0fix": True,
                   "d": now.strftime("%Y-%m-%d"), "w0": min(dw0, prev_today()) if dw0 is not None else None}
            log("ev", "Generátor: začátek nabíjení" + (f" ({fmt(g.get('w'))} W)" if gen_on else ""))
        # energie z generátoru: přírůstek denního počítadla zásuvky (přes půlnoc se počítá znovu od nuly)
        dw = day_wh()
        if dw is not None:
            if cur.get("d") != now.strftime("%Y-%m-%d"):
                cur["wh_prev"] = cur.get("wh", 0.0)
                cur["d"], cur["w0"] = now.strftime("%Y-%m-%d"), 0.0
            cur["wh"] = round(cur.get("wh_prev", 0.0) + max(0.0, dw - (cur.get("w0") or 0.0)), 1)
        for r in rivers:
            k = str(r.get("sn", ""))[-6:]
            e = cur["rv"].setdefault(k, {"name": r.get("name"), "s0": r.get("soc"), "wh": r.get("wh")})
            e["s1"] = r.get("soc")
            if (r.get("in_w") or 0) > 20:
                e["chg"] = True
        cur["t1"] = ts
        cur["w"] = g.get("w") if gen_on else None
        st["gen_cur"] = cur
        data["gen_cur"] = {k: v for k, v in cur.items() if k not in ("w0", "wh_prev", "d", "w0fix")}
        return
    if cur and not fresh and ts - cur.get("t1", ts) < 3600:
        return                                         # Flip chvíli mlčí – běh ještě neukončovat
    if cur:                                            # konečné % River (nabíjení právě skončilo)
        for r in rivers:
            e = cur["rv"].get(str(r.get("sn", ""))[-6:])
            if e is not None and r.get("soc") is not None:
                e["s1"] = r["soc"]
    if cur and g.get("gone"):                          # Flip ví, kdy zásuvka zmizela (generátor se vypnul)
        cur["t1"] = max(cur.get("t0", 0), min(int(g["gone"]), ts))
        dw = day_wh()
        if dw is not None and cur.get("d") == now.strftime("%Y-%m-%d"):
            cur["wh"] = round(cur.get("wh_prev", 0.0) + max(0.0, dw - (cur.get("w0") or 0.0)), 1)
    if cur and cur.get("src") == "river" and gip:      # 4.77: „běh“ vzniklý jen z nabíjení River – nebyl to generátor
        st["gen_cur"] = None
        data.pop("gen_cur", None)
        return
    if cur:                                            # běh skončil → uložit a poslat souhrn
        cur["rv"] = {k: v for k, v in cur["rv"].items() if v.get("chg")}
        rec = {k: v for k, v in cur.items() if k not in ("w0", "wh_prev", "d", "w", "w0fix")}
        log_.append(rec)
        del log_[:-60]
        st["gen_cur"] = None
        data.pop("gen_cur", None)
        cap = cfg.get("river_Wh") or 768
        rv_txt, got = [], 0.0
        for v in rec["rv"].values():
            if v.get("s0") is not None and v.get("s1") is not None:
                d_ = (v["s1"] - v["s0"]) / 100 * (v.get("wh") or cap)
                got += max(0.0, d_)
                rv_txt.append(f"{v.get('name') or 'River'} {fmt(v['s0'])} → {fmt(v['s1'])} % (+{fmt(d_ / 1000, 2)} kWh)")
        dur = (rec["t1"] - rec["t0"]) / 3600
        eff = f" · účinnost ~{fmt(got / rec['wh'] * 100)} %" if rec.get("wh") and got > 0 else ""
        msg = (f"Běžel ~{fmt_h(dur)}, dodal {fmt((rec.get('wh') or 0) / 1000, 2)} kWh." if rec.get("wh") else f"Běžel ~{fmt_h(dur)}.") + \
              ("\n" + "\n".join(rv_txt) if rv_txt else "") + eff
        log("ev", "Generátor: konec – " + msg.replace("\n", " · "))
        if ts - (st.get("gen_sum_t") or 0) > 7200:       # 5.95: bez řízení nabíjení – jen do souhrnu
            digest(st, "⛽ Generátor doběhl", msg)


def plug_watch(data, st, now, topic, cfg):
    """4.72: zásuvky, které mají být vidět pořád (zasuvky_stale, např. 1 měnič, 4 lednice, 5 router, 9 Flip).
    Když ji Flip nepřečte ve 2 měřeních po sobě a aspoň zasuvky_stale_min minut → upozornění podle jména.
    Zásuvka měniče jen když Victron hlásí, že měnič běží (vypnutý měnič = zásuvka bez proudu, to je v pořádku).
    7.10 (Petr 30. 12.: „Ano“): stejná kontrola i pro světla (S1–S4 – každé, které se za posledních 7 dní přečetlo); kdo je na Wi‑Fi a odmítá
    přihlášení (tpne z Raspberry, podle MAC), má v textu, co s ním: v Tapu odebrat a znovu přidat. Obyčejná zpráva, jednou; lednice dál opakovaně.
    data["plug_miss"] = [{id, n, since, why, odm}]"""
    ids_ = ips(cfg.get("zasuvky_stale"))
    inv = data.get("inverter") or {}
    ts = int(now.timestamp())
    if not ids_ or not inv or ts - inv.get("t", 0) > 1800:
        return                                         # Flip mlčí – to hlídá jiná kontrola
    pw = st.setdefault("plug_watch", {})
    names = pw.setdefault("names", {})
    by = {str(p.get("ip")): p for p in inv.get("tp") or [] if not p.get("lt")}
    for p in inv.get("tp") or []:
        s_ = re.match(r"\s*\((S\d+)\)", str(p.get("n") or ""))
        if s_:
            by[s_.group(1)] = p
    macs, videna = pw.setdefault("macs", {}), pw.setdefault("svetla", {})
    for i, p in by.items():
        if p.get("n") and not p.get("off") and p.get("err") is None:
            names[i] = str(p["n"])[:40]
            if p.get("mac"):
                macs[i] = p["mac"]
            if i[0] == "S":
                videna[i] = inv.get("t") or ts
    for i in [i for i, t in videna.items() if ts - t > 7 * 86400]:
        videna.pop(i)
    ids_ = list(ids_) + sorted(videna)
    odm = {str(x[1]): str(x[2]) for x in inv.get("tpne") or [] if len(x) > 2 and x[1]}
    new_msg = inv.get("t") != pw.get("t")
    pw["t"] = inv.get("t")
    if new_msg and inv.get("pdown"):                   # 5.104: do Deníku a počet za den (souhrn ve 22:00)
        dd_ = data.setdefault("days", {}).setdefault(now.strftime("%Y-%m-%d"), {}).setdefault("pdn", {})
        for x in inv["pdown"]:
            nm_ = names.get(x["ip"]) or x.get("n") or f"zásuvka {x['ip']}"
            log("ev", f"🔌 {nm_} neodpovídala ({x.get('ow')}) – Brána prohledala síť → {'zase dostupná' if x.get('back') else 'pořád nedostupná'}")
            dd_[nm_] = dd_.get(nm_, 0) + 1
    mip = str(cfg.get("zasuvka_menic") or inv.get("mip") or "1")
    inv_on = str(inv.get("st") or "").upper() == "INVERTING"
    # 5.03: chata jede z River (zásuvka na výstupu River bere) → zásuvka měniče je odpojená přepínačem, to je v pořádku
    rids = ips(cfg.get("zasuvky_river"))
    on_river = any(str(p.get("ip")) in rids and (p.get("w") or 0) > 3 for p in inv.get("tp") or [])
    if on_river:
        inv_on = False
    miss = []
    for i in ids_:
        p = by.get(i)
        bad = p is None or p.get("off") or p.get("gone") or p.get("err") is not None
        if i == mip and not inv_on:
            bad = False                                # měnič vypnutý / chata na River → zásuvka měniče bez proudu
            if pw.get(i, {}).get("warned"):            # 5.03: rozběhnuté upozornění tiše zrušit (bez „je zase vidět“)
                pw[i] = {}
        e = pw.setdefault(i, {})
        if not bad:
            pw[i] = {}
            continue
        why = f"{gw_name(cfg)} ji v síti nenašel" if p is None else (f"nedostupná – {p['ow']}" if p.get("ow") else "nedostupná (bez proudu nebo mimo Wi-Fi)") if p.get("off") or p.get("gone") \
            else f"chyba: {str(p.get('err'))[:60]}"
        if "401" in why:
            why = "odmítá přihlášení (aktualizace softwaru zásuvky / Kompatibilita s třetími stranami v Tapo)"
        if i == mip and inv_on and p is not None and (p.get("off") or p.get("gone")):
            why = why.replace(" (bez proudu nebo mimo Wi-Fi)", "") + " – měnič podle Victronu běží, zásuvka tedy proud má, jen neodpovídá po Wi‑Fi"
        o_ = macs.get(i) in odm or "přihlášení: " in why
        if o_:
            why = "je na Wi‑Fi, ale odmítá přihlášení"
        e.setdefault("since", inv.get("t") or ts)
        if new_msg:
            e["n"] = e.get("n", 0) + 1
        e["why"] = why
        if new_msg:                                    # 5.99: do Deníku jen zásuvky, které mají být vidět, 1× za měření Flipu
            log("err", f"{'Světlo' if i[0] == 'S' else 'Zásuvka'} ({i}) nejde: {why[:110]}")
        nm = names.get(i, f"Zásuvka ({i})")
        miss.append({"id": i, "n": re.sub(r"\s*\((R|TP)\)$", "", nm) if i[0] == "S" else nm, "since": e["since"], "why": why, "odm": int(o_),
                     "ready": e.get("n", 0) >= 2 and ts - e["since"] >= (cfg.get("zasuvky_stale_min") or 8) * 60})
    # 5.95: jedno upozornění pro všechny nevidět zásuvky; když Flip není na Wi‑Fi, hlásí to „Flip není na Wi‑Fi“
    vse_ = [x for x in miss if x["ready"]]
    ready, sv_ = [x for x in vse_ if x["id"][0] != "S"], [x for x in vse_ if x["id"][0] == "S"]
    rada_ = lambda L: "\n".join(x for x in (
        "V aplikaci Tapo " + ("ho" if len(L) == 1 and L[0]["id"][0] == "S" else "ji" if len(L) == 1 else "každé z nich")
        + " odeber a znovu přidej – je na Wi‑Fi, ale nesedí údaje účtu, takže nejde číst ani ovládat z chaty." if any(x["odm"] for x in L) else "",
        ("Zkontroluj, jestli má proud a jestli je v aplikaci Tapo online." if len(L) == 1 else "Zkontroluj, jestli mají proud a jestli jsou v aplikaci Tapo online.") if any(not x["odm"] for x in L) else "") if x)
    led_ = str(cfg.get("zasuvka_lednice") or "")
    hm_ = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    alarm(st, topic, "plugs", bool(ready) and not st.get("gw_nowifi"),
          (f"🔌 Odeber a znovu přidej v Tapo: {ready[0]['n']}" if ready[0]["odm"] else f"🔌 Zkontroluj {'hned ' if ready[0]['id'] == led_ else ''}zásuvku {ready[0]['n']} – není vidět")
          if len(ready) == 1 else f"🔌 Zkontroluj {len(ready)} zásuvky – nejsou vidět",
          rada_(ready) + "\n" + "\n".join(f"{x['n']}: od {hm_(x['since'])} – {x['why']}." + (" Bez ní hlídač nezná odběr chaty ze solární baterie." if x["id"] == mip else
                    " Bez ní nepoznám, jestli lednice jede." if x["id"] == led_ else "") for x in ready),
          4, "electric_plug,warning", ok_title="✓ Zásuvky jsou zase vidět", opak=any(x["id"] == led_ or not x["odm"] for x in ready),
          cat=1 if any(x["id"] == led_ for x in ready) else 2)     # 7.34: ve spánku jen lednice
    alarm(st, topic, "lights", bool(sv_) and not st.get("gw_nowifi"),
          f"💡 {'Odeber a znovu přidej v Tapo' if all(x['odm'] for x in sv_) else 'Zkontroluj'} "
          + (f"světlo {sv_[0]['n']}" if len(sv_) == 1 else f"{len(sv_)} světla – nejdou ovládat"),
          rada_(sv_) + "\n" + "\n".join(f"{x['n']}: od {hm_(x['since'])} – {x['why']}." for x in sv_), 3, "bulb",
          ok_title="✓ Světla zase jdou ovládat", cat=2)
    data["plug_miss"] = miss
    if data.get("fridge") and any(x["id"] == str(cfg.get("zasuvka_lednice") or "") for x in ready):
        data["fridge"]["state"] = "na"                     # 7.02: dlaždice lednice podle téhož upozornění

PRO_CHG_W = (200, 870)     # River 2 Pro: rozsah nabíjecího výkonu ze sítě (AC) – 6.226 (Petr): strop 870 W jako v aplikaci EcoFlow (EU verze; 940 W je US)
SMALL_CHG_W = (100, 360)   # River 2 (malá): rozsah nabíjecího výkonu ze sítě (AC) – ovládá se přes aplikaci


def gen_sum_msg(gs, tnow, topic):
    """5.85: po skončení nabíjení z generátoru – kolik dodal generátor a kolik dostala která River (% i kWh)."""
    gwh, rwh, rs = gs.get("fwh") or 0.0, gs.get("rwh") or {}, gs.get("rs") or {}
    t_on = gs.get("t_on") or tnow
    fu = {"lpg": "plyn", "benzin": "benzín"}.get(gs.get("fuel"), gs.get("fuel") or "")
    lines = [f"Generátor dodal {fmt(gwh / 1000, 2)} kWh · běželo {fmt_h((tnow - t_on) / 3600)}{(' · ' + fu) if fu else ''}."]
    xwh = gs.get("xwh") or 0.0                         # 5.182: jiný spotřebič přímo na generátoru – do nabíjení se nepočítá
    if xwh >= 10:
        lines.append(f"Z toho jiný spotřebič na generátoru {fmt(xwh / 1000, 2)} kWh (do nabíjení se nepočítá).")
        gwh = max(0.0, gwh - xwh)
    tot = 0.0
    for k6, e in rs.items():
        if not e.get("c") and not rwh.get(k6):
            continue
        wh = rwh.get(k6, 0.0)
        tot += wh
        lines.append(f"{e.get('n') or 'River'}: {fmt(e.get('s0'))} → {fmt(e.get('s1'))} % · +{fmt(wh / 1000, 2)} kWh")
    if tot > 0:
        lines.append(f"Do River celkem {fmt(tot / 1000, 2)} kWh" + (f" = {fmt(tot / gwh * 100)} % z toho, co dal generátor." if gwh > 50 else "."))
    log("ev", "Nabíjení z generátoru – souhrn: " + " · ".join(lines))
    return "\n".join(lines)


def gen_charge_ctl(data, st, now, topic, cfg):
    """4.68 / 4.87: nabíjení River z generátoru.
    • Tlačítko na webu „Spustit nabíjení z generátoru“ (GEN_CMD=start) zahájí relaci: hlídač pak běží ve smyčce
      a každých 30 s čte EcoFlow (přes aplikaci – živě) a přenastavuje výkony; na konci běhu spustí další běh sám.
      Bez tlačítka se relace zahájí sama, když se River začnou nabíjet (pomaleji – po měřeních Flipu).
    • Klid: velké River na gen_po_behu_W (200 W), ať start generátoru nic nepřetíží. Nabíjení běží 30 s → vypočítané
      výkony (všechny skončí zároveň, generátor naplno: max podle paliva − rezerva − malá River).
    • Jakmile se River přestane nabíjet (plná / odpojená), hned zpět na 200 W. Konec relace: 10 min nic nenabíjí,
      nebo tlačítko „Ukončit“ → všem 200 W; „Generátor běží naprázdno“, když generátor dál dodává.
    • Počet River je libovolný (1–3, malá se ovládat nedá – odečte se, kolik bere)."""
    gs = st.setdefault("gen_ctl", {})
    sets = gs.setdefault("w", {})                       # co hlídač naposledy nastavil (SN → W)
    cmd = os.environ.get("GEN_CMD", "").strip().lower()
    # 5.25: povel z tlačítka i přes nastavení („gen_povel = start:lpg:čas“) – ruční spuštění hlídače GitHub zahodí, když
    # mezitím přijde běh z Flipu (čekat smí jen jeden); nastavení si přečte každý další běh
    pv_ = str(cfg.get("gen_povel") or "").strip().lower().split(":")
    if len(pv_) == 3 and pv_[2].isdigit():
        pt_ = int(pv_[2])
        if pt_ > (gs.get("cmd_t") or 0) and now.timestamp() - pt_ < 2 * 3600:
            gs["cmd_t"] = pt_
            if not cmd:
                cmd = pv_[0] + (":" + pv_[1] if pv_[1] else "")
            log("ev", f"Nabíjení z generátoru: povel z webu „{pv_[0]}{(' ' + pv_[1]) if pv_[1] else ''}“")
        elif cmd and cmd.startswith(pv_[0]) and now.timestamp() - pt_ < 600:
            cmd = ""                                       # stejné zmáčknutí už převzal dřívější běh – nespouštět znovu
    def jine_cmd():
        """5.182 (Petr): „Ubrat pro jiný spotřebič“ – gen_jine = „W:čas“ z webu. River dohromady dostanou o W méně,
        jen do konce tohoto nabíjení (0 = zrušit). Co spotřebič vzal z generátoru, se do ceny nabíjení nepočítá."""
        jv_ = str(cfg.get("gen_jine") or "").strip().split(":")
        if len(jv_) >= 2 and jv_[1].isdigit() and int(jv_[1]) > (gs.get("jine_t") or 0) and now.timestamp() - int(jv_[1]) < 6 * 3600:
            gs["jine_t"] = int(jv_[1])
            try:
                w_ = max(0, min(1500, int(float(jv_[0] or 0))))
            except ValueError:
                w_ = 0
            if w_:
                gs["jine"] = w_
                nm_ = ":".join(jv_[2:]).strip()            # 5.232: název spotřebiče ze seznamu
                log("ev", f"Nabíjení z generátoru: ubráno {w_} W pro {nm_ or 'jiný spotřebič'} (do konce nabíjení)")
            elif gs.pop("jine", None):
                log("ev", "Nabíjení z generátoru: ubrání pro jiný spotřebič zrušeno – River zase plný výkon")
    jine_cmd()

    def rucne_cmd():
        """5.197 (Petr): „✋ Ruční výkon“ – gen_rucne = „1:čas“ / „0:čas“. Hlídač River nenastavuje výkon (Petr ho
        nastaví v aplikaci EcoFlow, třeba když dochází lahev a generátor nedá plný výkon), měření běží dál. Jen do konce
        tohoto nabíjení; na konci klidový výkon jako vždy."""
        # 6.42 (Petr: „rovnou zadat ten výkon“): „W:čas“ s W ≥ 300 = výkon generátoru zadaný z webu – hlídač ho rozdělí
        # mezi River sám (místo gen_max_*), do konce nabíjení; „1:čas“ = hlídač výkon nenastavuje (staré), „0:čas“ = automatika
        rv_ = str(cfg.get("gen_rucne") or "").strip().split(":")
        if len(rv_) == 2 and rv_[1].isdigit() and int(rv_[1]) > (gs.get("man_t") or 0) and now.timestamp() - int(rv_[1]) < 6 * 3600:
            gs["man_t"] = int(rv_[1])
            try:
                v_ = int(float(rv_[0] or 0))
            except ValueError:
                v_ = 0
            if v_ >= 300:
                gs["man_w"] = min(2500, v_)
                gs.pop("manual", None)
                if gs.pop("jine", None):                # 6.43: zadaný výkon = kolik River dostanou celkem → ubrání pro jiný spotřebič pryč
                    log("ev", "Nabíjení z generátoru: ubrání pro jiný spotřebič zrušeno (zadaný výkon)")
                gs.pop("sig", None)                     # hned přepočítat
                log("ev", f"Nabíjení z generátoru: ruční výkon {gs['man_w']} W (do konce nabíjení)")
            elif v_ == 1:
                gs["manual"] = True
                gs.pop("man_w", None)
                log("ev", "Nabíjení z generátoru: ruční výkon – automatika vypnutá do konce nabíjení")
            elif gs.pop("manual", None) is not None or gs.pop("man_w", None) is not None:
                gs.pop("sig", None)                     # zpět na automatiku → hned přepočítat
                log("ev", "Nabíjení z generátoru: zpět na automatiku")
    rucne_cmd()
    if ":" in cmd:                                       # 4.91: „start:lpg“ – palivo rovnou z tlačítka
        cmd, f_ = cmd.split(":", 1)
        if f_ in ("lpg", "plyn", "benzin"):
            cfg["gen_palivo"] = f_
    ts0 = int(now.timestamp())
    if cmd == "start":                                   # i během nabíjení = nový start (např. po přepnutí na plyn)
        if (gs.get("manual") or gs.get("man_w")) and ts0 - (gs.get("man_t") or 0) > 6 * 3600:
            gs.pop("manual", None)
            gs.pop("man_w", None)
        if gs.get("jine") and ts0 - (gs.get("jine_t") or 0) > 6 * 3600:
            gs.pop("jine", None)                          # 5.185: staré ubrání (bez nabíjení) se nepřenáší
        gs.update({"btn": ts0, "first": None, "nodraw": {}, "off_note": None, "soon": None, "idle": None, "t_on": ts0, "active": True, "idle_warned": False, "ever": False,
                   "restart": True})
        gs.pop("stop", None)
        st.pop("gen_stop_t", None)
        st.pop("pi_end_t", None)
        for k_ in ("con", "low", "chg_t", "sig", "wh", "e_t", "e_w"):
            gs.pop(k_, None)
        log("ev", f"Nabíjení z generátoru: spuštěno tlačítkem ({'plyn' if str(cfg.get('gen_palivo')).startswith(('lpg', 'plyn')) else 'benzín'})")
        # 6.216: 6.215 („zásuvku 7 zapnout hned po Startu“) vráceno – Petr: zásuvka 7 je při startu motoru záměrně vypnutá,
        # motor má naskočit bez zátěže a 20–30 s se ustálit; zapíná se až podle běžícího motoru (níže)
    elif cmd == "stop" and gs.get("active"):
        gs["stop"] = True
        # 6.223 (Petr: „dal jsem Stop, ale nabíjelo se dál, až když jsem vypnul motor“): po Stopu vypnout zásuvku 7
        # (Raspberry to udělá hned přes prostředníka; tohle je záloha přes Flip) a nezapínat ji „bez zátěže“ až do Startu
        st["gen_stop_t"] = ts0
        send_cmd(topic, str(cfg.get("zasuvka_generator") or "7"), False, "Stop – konec nabíjení")
        log("ev", "Nabíjení z generátoru: ukončeno tlačítkem")
    if not cfg.get("gen_rizeni"):
        data.pop("gen_plan", None)
        return
    ak = os.environ.get("ECOFLOW_ACCESS_KEY", "").strip()
    sk = os.environ.get("ECOFLOW_SECRET_KEY", "").strip()
    host = st.get("eco_host")
    fuel = "lpg" if str(cfg.get("gen_palivo") or "").lower().startswith(("lpg", "plyn")) else "benzin"
    gmax = cfg.get("gen_max_lpg_W" if fuel == "lpg" else "gen_max_benzin_W") or (1600 if fuel == "lpg" else 1800)
    budget = gmax - (cfg.get("gen_rezerva_W") or 0)
    safe_pro = max(PRO_CHG_W[0], min(PRO_CHG_W[1], int(cfg.get("gen_po_behu_W") or 200)))
    safe_small = max(SMALL_CHG_W[0], min(SMALL_CHG_W[1], int(cfg.get("gen_mala_po_behu_W") or 100)))
    acw = lambda r: r.get("ac_in_w") if r.get("ac_in_w") is not None else (r.get("in_w") or 0)
    is_pro = lambda r: "pro" in str(r.get("model") or "").lower() and not r.get("qerr")
    is_small = lambda r: (r.get("wh") or 768) < 500 and not r.get("gen")
    # 4.88: ovládat jde i malá – přes aplikaci (src app); velké přes vývojářské rozhraní
    ctl_ok = lambda r: is_pro(r) or (is_small(r) and r.get("src") == "app")
    rng = lambda r: SMALL_CHG_W if is_small(r) else PRO_CHG_W
    safe_of = lambda r: safe_small if is_small(r) else safe_pro
    byid = lambda sn: next((r for r in data.get("rivers") or [] if r.get("sn") == sn), {})
    for r in data.get("rivers") or []:                   # skutečně nastavený výkon (když ho River hlásí)
        if r.get("cfg_w") is not None:
            sets[r["sn"]] = r["cfg_w"]

    def apply(plan_w):
        """Nastavit výkony – nejdřív snížení, pak zvýšení (ať generátor ani na chvíli nepřetíží)."""
        done = []
        # 6.224 (krok 3B): výkon River řídí Raspberry na chatě (hlásí se přes prostředníka) → hlídač nenastavuje, jen
        # vypíše, co by nastavil (kontrola). Když Raspberry přestane hlásit (75 s), řídí zase hlídač.
        if pi_ctl(data) and plan_w:
            pg_ = data.get("pig") or {}
            print("Nabíjení z generátoru: výkon řídí Raspberry (" + ", ".join(f"{pn_(byid(sn).get('name'))} {pg_.get('w', {}).get(str(sn)[-6:])} W"
                                                                     for sn in plan_w) + ") – hlídač by nastavil: "
                  + ", ".join(f"{pn_(byid(sn).get('name'))} {w} W" for sn, w in plan_w.items()))
            return []
        if not (ak and sk and host) and not st.get("efp"):
            return ["EcoFlow klíče chybí"]
        import ecoflow
        for sn, w in sorted(plan_w.items(), key=lambda x: x[1] - (sets.get(x[0]) or 9999)):
            if sets.get(sn) is not None and abs(sets[sn] - w) < 20:
                continue
            try:
                if is_small(byid(sn)):
                    import ecoflow_app
                    res = ecoflow_app.set_ac_charge(st.get("efp") or {}, sn, w) if st.get("efp") else {"code": "?", "message": "bez přihlášení aplikace"}
                else:
                    res = ecoflow.set_ac_charge(host, ak, sk, sn, w) if (ak and sk and host) else {"code": "?"}
                    # 6.49: vývojářské rozhraní od 20. 11. vrací 1008 → stejná cesta jako u malé (přihlášení aplikace)
                    if str(res.get("code")) != "0" and st.get("efp"):
                        import ecoflow_app
                        res2 = ecoflow_app.set_ac_charge(st["efp"], sn, w)
                        print(f"EcoFlow nastavení výkonu {sn[-4:]} {w} W přes aplikaci: {res2.get('code')} {str(res2.get('message') or '')[:60]}")
                        if str(res2.get("code")) == "0":
                            res = res2
                ok = str(res.get("code")) == "0"
            except Exception as e:
                ok, res = False, {"message": str(e)[:80]}
            nm = next((r.get("name") for r in data.get("rivers") or [] if r.get("sn") == sn), sn[-4:])
            if ok:
                sets[sn] = w
                done.append(f"{nm} {w} W")
            else:
                done.append(f"{nm} {w} W: chyba {str(res.get('message'))[:60]}")
        if done:
            log("ev", "Nabíjení z generátoru: " + ", ".join(done))
            print("Nabíjení z generátoru – nastaveno: " + ", ".join(done))     # 5.274: ať je to vidět v záznamu běhu
        return done

    def step(tnow):
        """Jedno vyhodnocení. Vrací True, když relace pokračuje."""
        rivers = data.get("rivers") or []
        gens = data.get("ef_gens") or []
        inv = data.get("inverter") or {}
        g = (inv.get("gen") or {}) if inv and tnow - inv.get("t", 0) < 600 else {}
        # 5.138: kontrola věrohodnosti % – přibude ani ubude nejvýš ~2 % za minutu (+3). Chybějící
        # nebo nesmyslný údaj (50 % → za 5 min 0 % nebo 100 %) se nepoužije, platí poslední dobrý. Po delší mezeře
        # (> 20 min bez dobrého údaje) se nový údaj bere.
        sok = gs.setdefault("soc_ok", {})
        sv = {}
        for r in rivers:
            sn_, v_ = r.get("sn"), r.get("soc")
            last = sok.get(sn_)
            # 6.79 (24. 11.: malá 256 Wh na 361 W roste ~2,4 %/min – hlídač to bral jako nevěrohodné, držel 55 % a pojistka
            # 200 W hlásila „malá bere 248 W“, i když byla plná): věrohodná rychlost podle příjmu a velikosti River (× 1,5)
            rate_ = max(2.0, 1.5 * (acw(r) or 0) / max(100.0, float(r.get("wh") or 768)) * 100 / 60)
            if v_ is not None and (not last or tnow - last[1] > 1200
                                   or abs(v_ - last[0]) <= 3 + rate_ * (tnow - last[1]) / 60):
                sok[sn_] = [v_, tnow]
                sv[sn_] = v_
            elif last and tnow - last[1] <= 1200:
                sv[sn_] = last[0]
                if v_ is not None and not gs.get("soc_bad_t", {}).get(sn_):
                    gs.setdefault("soc_bad_t", {})[sn_] = tnow
                    log("ev", f"Nabíjení z generátoru: {r.get('name')} hlásí {v_:.0f} %, před chvílí {last[0]:.0f} % – nevěrohodné, počítám s {last[0]:.0f} %")
            if sn_ in sv and v_ is not None and sv[sn_] == v_:
                gs.get("soc_bad_t", {}).pop(sn_, None)
        soc_ = lambda r: sv.get(r.get("sn"))
        ctl = [r for r in rivers if r.get("online") and soc_(r) is not None and ctl_ok(r)]
        small = next((r for r in rivers if is_small(r) and r.get("online") and r.get("in_w") is not None), None)
        # 4.94: kdo se nabíjí – stabilně. Po změně výkonu River chvíli „náběh“ (příjem na chvíli ~0) → dřív vypadla
        # z výpočtu, druhá dostala všechno, pak zase naopak (kolísání; jedna naplno, druhá 150 W). Teď River vypadne
        # až když je plná (≥ 99 %), nebo nebere nic aspoň 2 min.
        low = gs.setdefault("low", {})
        insess = gs.setdefault("con", [])
        for r in ctl:
            if acw(r) > 20:
                low.pop(r["sn"], None)
                if r["sn"] not in insess:
                    insess.append(r["sn"])
            else:
                low.setdefault(r["sn"], tnow)
        for sn in list(insess):
            rr = byid(sn)
            # 5.27: plná až když přestane brát (dřív při 99 % → 200 W a poslední procento se zdrželo)
            # 5.28: na 99–100 % a nebere → hned plná (bez čekání); jinak 2 min (krátký „náběh“ po změně výkonu)
            full_ = (soc_(rr) or 0) >= 99 and sn in low
            if not rr or full_ or (sn in low and tnow - low[sn] >= 120) or not rr.get("online"):
                insess.remove(sn)
                low.pop(sn, None)
        # 5.137: jednoduše – nabíjí se každá připojená River, která není plná (Petr: žádné složitosti). Dřív jen ty, které
        # „viditelně braly“ – jedna z výpočtu vypadla a druhá dostala všechno (940 W vs. 200 W, generátor na 1150 W).
        con = [r for r in ctl if soc_(r) < 100 or acw(r) > 20]
        # 6.60 (Petr: „co nejdřív vypnout generátor“): River na ≥ 99 %, která už dobírá jen málo (< 100 W – vyrovnává články),
        # se počítá jako plná → když jsou takové všechny, hned „vypni generátor“ (dřív se čekalo, až přestanou brát úplně)
        con = [r for r in con if not ((soc_(r) or 0) >= 99 and acw(r) < 100)]
        # 6.46 (Petr: „nastavil jsem 600, jede na 400“ – malá dostala 200 W a brala 0 W): River, která přes 2 min nic nebere,
        # i když má nastavený výkon, do generátoru zapojená není → její podíl dostanou ostatní. Jakmile začne brát, zase se počítá.
        nd_ = gs.setdefault("nodraw", {})
        if gs.get("first") and tnow - gs["first"] >= 120:
            for r in con:
                if acw(r) > 20:
                    nd_.pop(r["sn"], None)
                else:
                    nd_.setdefault(r["sn"], tnow)
            out_ = [r for r in con if tnow - nd_.get(r["sn"], tnow) >= 120]
            # 6.481 (Petr 22. 12.: „River byly plné“ – zbyla jen malá, nezapojená, a hlídač 8 min hlásil „nabíjejí jen na ~200 W“,
            # generátor jel dál): nezapojená se nepočítá, ani když zbyla sama → žádný poplach, nabíjení skončilo
            if out_:
                print(f"Nabíjení z generátoru: nebere přes 2 min (nezapojená?) → bez podílu: {[byid(r['sn']).get('name') for r in out_]}")
                con = [r for r in con if r not in out_]
        con_in = sum(acw(r) for r in con)
        gd = next((x.get("gd") for x in gens if x.get("gd")), None) or {}
        # 6.221 (Petr 4. 12.: „po připojení Žluté nabíjí malým proudem – hlídač si asi myslí, že musí 870 W rezervovat“):
        # výkon generátoru ze zásuvky přes Flip se během běhu neobnovuje (1747,9 W stálo 15 min), River z EcoFlow ano →
        # rozdíl vyšel jako „neznámý odběr“ ~870 W a River dostaly jen zbytek. Teď: přednost má generátor z EcoFlow
        # (čte se každých 30 s spolu s River); údaj Flipu jen když je čerstvý (do 2 min) – jinak se nic neodečítá.
        g_fresh = bool(inv) and tnow - inv.get("t", 0) <= 120
        gdw = gd.get("w") if any(x.get("online") and x.get("gd") for x in gens) else None   # jen online generátor
        gw = gdw if gdw is not None else g.get("w")
        gw_ok = gdw is not None or (g.get("w") is not None and g_fresh)
        # malá, kterou ovládat nejde (bez aplikace): odečíst, kolik bere
        small_w = 0.0 if small and ctl_ok(small) else (small.get("in_w") or 0) if small else (max(0.0, (gw or 0) - con_in) if gw_ok else 0.0)
        if small_w < 20:
            small_w = 0.0
        # 5.144: nabíjí = některá River opravdu bere (> 20 W) nebo generátor dodává. 5.137 tu omylem bralo „některá
        # River není plná“ → relace se sama spustila a nikdy neskončila (proužek „Generátor · hotovo“ bez generátoru).
        # 5.145 (Petr): nabíjí se = generátor dává proud a některá River bere. Bez údaje o generátoru (zásuvka (7)
        # i EcoFlow mlčí) stačí, že River bere. Nabíjení ze soláru (zásuvka River automatiky) sem nepatří – generátor 0 W.
        rv_take = any(acw(r) > 20 for r in ctl) or small_w > 0
        # 5.278 (11. 11. 14:43: generátor dával 1466 W, ale údaje River z EcoFlow ukázaly 0 W → hlídač usoudil „přestaly
        # se nabíjet“ a stáhl všechny na 200 W): když generátor hlásí výkon, rozhoduje generátor – > 100 W = nabíjí se.
        # Údaje River rozhodují jen bez údaje o generátoru.
        # 6.60 (Petr: „zase obě River jen na 200 W – časté a neakceptovatelné“, 22. 11.): generátor hlásil 0 W, i když River
        # braly 847 + 608 W → hlídač usoudil „nenabíjí se“ a po 90 s stáhl všechny na 200 W. Nabíjí se, když generátor
        # dává > 100 W NEBO River berou dohromady > 150 W – chybný údaj jedné strany už nabíjení nezastaví.
        rv_sum = sum(acw(r) for r in ctl) + small_w
        charging = (gw is not None and gw > 100) or rv_sum > 150
        if gw is not None and gw <= 100 and rv_sum > 150:
            print(f"Nabíjení z generátoru: generátor hlásí {gw} W, ale River berou {rv_sum:.0f} W → nabíjí se (údaj generátoru neplatí)")
        if not charging or not rv_take:
            print(f"Nabíjení z generátoru: kontrola – generátor {gw} W, motor {gd.get('motor')}, River {[(byid(r['sn']).get('name'), round(acw(r))) for r in ctl]} W, aktivní {gs.get('active')}, první {gs.get('first')}")
        # 5.277 (Petr): krátký výpadek nabíjení, když generátor dál běží (zakuckání, krátké přetížení – generátor na chvíli
        # vypne výstup) → výkony NEsnižovat; River po obnovení hned pokračují s původními. Klidový výkon až když se
        # nenabíjí déle než 90 s nebo motor stojí / generátor je offline. Skutečný start (motor nově naskočil) beze změny:
        # nejdřív klidový výkon, výpočet po 30 s nabíjení.
        motor_on = str(gd.get("motor")) in ("1", "True") and gd.get("w") is not None
        # 6.59 (Petr: „pustil jsem generátor, zapomněl zapnout zásuvku 7 – nenabíjelo se“): generátor běží (motor), nic nedává
        # a River nic neberou → po 1 min (zahřátí bez zátěže) zapnout zásuvku generátoru přes Flip; když se do 4 min nic
        # nezmění, naléhavě každou minutu
        p7 = str(cfg.get("zasuvka_generator") or "7")
        # 6.105 (Petr: „nechci vyprázdnit nádrž generátoru na 0 – pro motor to není dobré; naléhavé upozornění vždy, když je
        # benzín na 5 %, abych dolil; na 2 % generátor zastavit“): jen benzín (u LPG generátor nádrž nehlásí)
        try:
            fv_ = float(gd.get("fuel")) if gd.get("fuel") is not None else None
        except (TypeError, ValueError):
            fv_ = None
        benz_ = not str(cfg.get("gen_palivo") or "").lower().startswith(("lpg", "plyn"))
        # 6.105 (Petr: „pak se dá spočítat, kolik to do plna bylo“): dolití = skok nahoru (i mezi nabíjeními) × objem nádrže
        if fv_ is not None and 0 <= fv_ <= 100:
            fl_ = st.get("fuel_last")
            if fl_ is not None and fv_ >= fl_ + 10:
                lit_ = round((fv_ - fl_) / 100 * float(cfg.get("gen_nadrz_l") or 4.0), 2)
                R_ = data.setdefault("gen_refills", [])
                R_.append([int(tnow), round(fl_), round(fv_), lit_])
                data["gen_refills"] = R_[-40:]
                log("ev", f"Dolit benzín do generátoru: z {fl_:.0f} % na {fv_:.0f} % ≈ {fmt(lit_, 2)} l")
                print(f"Generátor: dolito z {fl_:.0f} % na {fv_:.0f} % ≈ {lit_} l")
            # 6.371 (Petr 14. 12.: „generátor hlásil 0–1 %, nádrž je prázdná – proč je v animaci 16 %, když to víme?“):
            # když stav nádrže z generátoru klesne na 2 % a míň, je nádrž prázdná – odhad se od té chvíle počítá od 0 l
            # (jen přechod shora, ne trvale stejný stav – ten bývá po dolití zaseklý, viz 6.293)
            if fl_ is not None and fl_ > 2 and fv_ <= 2:
                E_ = data.setdefault("gen_empty", [])
                E_.append(int(tnow))
                data["gen_empty"] = E_[-20:]
                print(f"Generátor: nádrž hlásí {fv_:.0f} % → prázdná (odhad od 0 l)")
            # 6.372 (Petr: varianta C – platí novější údaj): kdy generátor naposledy nahlásil JINÝ stav (tc, ec = počítadlo
            # energie tehdy) – stejný (i zaseknutý) údaj není nové hlášení
            gt0_ = data.get("gen_tank") or {}
            chg_ = fl_ is None or round(fv_) != round(fl_) or not gt0_.get("tc")
            st["fuel_last"] = fv_
            e_now_ = round((st.get("fuel_e") or {}).get("benzin", 0.0), 1)
            data["gen_tank"] = {"pct": round(fv_), "t": int(tnow),     # 6.115: poslední známý stav nádrže (web, zásoba)
                                "e": e_now_,                           # 6.174: počítadlo energie na benzín v tu chvíli
                                "tc": int(tnow) if chg_ else gt0_["tc"], "ec": e_now_ if chg_ else gt0_.get("ec", e_now_)}
        lo_, stp_ = float(cfg.get("gen_benzin_dolit_pct") or 5), float(cfg.get("gen_benzin_stop_pct") or 2)
        if benz_ and motor_on and fv_ is not None and 0 <= fv_ <= lo_:
            if fv_ <= stp_ and not gs.get("fuel_stop"):
                gs["fuel_stop"] = tnow                  # odebrat zátěž (zásuvka 7) – motor zastavit musí Petr / generátor
                send_cmd(topic, p7, False, f"benzín {fv_:.0f} % – zastavit nabíjení")
                wake_flip(topic, 0)
                log("ev", f"Benzín v nádrži {fv_:.0f} % – vypnuta zásuvka {p7} (nabíjení)")
            if fv_ <= stp_:                                  # 6.393: pokyn je i v seznamu rad (upozornění níž se opakuje každou minutu – bezpečnost)
                todo_add(data, 9, f"vypni generátor – benzín {fv_:.0f} %, nabíjení zastaveno (nebo dolij a zásuvku {p7} zase zapnu)", "crit", "gen", act="refuel", cat=1)
            else:
                todo_add(data, 8, f"dolij benzín do generátoru – {fv_:.0f} % (při {stp_:.0f} % nabíjení zastavím)", "crit", "gen", act="refuel", cat=1)
            if tnow - (gs.get("fuel_al") or 0) >= 60:
                gs["fuel_al"] = tnow
                if fv_ <= stp_:
                    ntfy(topic, f"🛑 Zásuvka {p7} vypnutá, benzín {fv_:.0f} % – VYPNI GENERÁTOR",
                         f"Vypni generátor, nebo hned dolij benzín (pak zásuvku {p7} zase zapnu). {p7_konec_txt(data, st, p7, tnow)} "
                         f"Motor ale běží dál. Opakuju každou minutu.", 5, "rotating_light")
                else:
                    ntfy(topic, f"⛽ Dolij hned benzín – v nádrži jsou {fv_:.0f} %",
                         f"Ať generátor nedojede na sucho (vadí motoru). Po dolití spočítám, kolik se vešlo. Při {stp_:.0f} % "
                         f"nabíjení zastavím. Opakuju každou minutu.", 5, "fuelpump")
        elif fv_ is not None and fv_ > lo_ + 3 and (gs.get("fuel_al") or gs.get("fuel_stop")):
            if gs.pop("fuel_stop", None):
                send_cmd(topic, p7, True, "dolito – nabíjení dál")
                wake_flip(topic, 0)
            gs.pop("fuel_al", None)
            ntfy(topic, f"✓ Dolito – nádrž {fv_:.0f} %", "Nabíjení pokračuje.", 2, "white_check_mark")
        # 6.80 (Petr: „zapnutí zásuvky 7 po spuštění generátoru nefunguje nebo s velkým zpožděním – může se zapnout do 30 s“):
        # 1) nezávisle na tom, jestli běží „relace“ nabíjení (od 6.68 vzniká až když River berou – bez zásuvky nikdy);
        # 2) povel hned, jak hlídač vidí motor bez zátěže (motor běží už nějakou dobu, než to EcoFlow nahlásí);
        # 3) Flip povely čte jen při svém měření (bez zátěže co 10 min) → hned po povelu ho probudit (téma -wake)
        # 6.168 (Petr 29. 11. 20:04: „zásuvka 7 se nezapnula – zase; ostatní River byly zapnuté, ale nenabíjely se a nic to
        # nepoznalo“): generátor byl v EcoFlow offline → hlídač nevěděl, že motor běží, a zásuvku nezapnul. Teď i když
        # generátor v EcoFlow nic nehlásí a nabíjení je zapnuté (tlačítko Start / relace), River ale nic neberou
        gen_unk = gd.get("w") is None
        # 6.532: Raspberry nabíjení podle plánu ukončilo → motor bez zátěže je v pořádku, zásuvku znovu nezapínat (jako po Stopu)
        if pi_end(data, tnow):
            st["pi_end_t"] = tnow
        elif rv_take or rv_sum >= 150:
            st.pop("pi_end_t", None)
        # (jen na začátku relace, dokud se ještě nenabíjelo – po zastavení generátoru je offline normálně)
        if (motor_on or (gen_unk and gs.get("active") and not gs.get("ever") and tnow - (gs.get("t_on") or tnow) < 30 * 60)) and (gw or 0) < 20 and not rv_take and rv_sum < 50 and not gs.get("fuel_stop") \
                and tnow - (st.get("gen_stop_t") or 0) >= 4 * 3600 and tnow - (st.get("pi_end_t") or 0) >= 4 * 3600 \
                and any((soc_(r) if soc_(r) is not None else 0) < 99 for r in ctl):
            gs["p7_t"] = gs.get("p7_t") or tnow
            el_ = tnow - gs["p7_t"]
            print(f"Nabíjení z generátoru: generátor běží {el_} s bez zátěže – zásuvka {p7} vypnutá?"
                  + ("" if p7_warm_ok(el_, cfg) else f" (zahřátí motoru {gen_warm_s(cfg)} s – zatím nezapínám)"))
            # 6.466 (Petr 20. 12.): zátěž až po zahřátí motoru (gen_warm_s) – dřív záloha zapínala hned při prvním zjištění
            if p7_warm_ok(el_, cfg) and tnow - (gs.get("p7_cmd") or 0) >= 60:
                gs["p7_cmd"] = tnow
                send_cmd(topic, p7, True, "generátor běží bez zátěže")
                wake_flip(topic, 0)
                if not gs.get("p7_sent"):
                    gs["p7_sent"] = 1
                    ntfy(topic, f"🔌 Zapínám zásuvku {p7} – River nic neberou",
                         (f"Generátor běží a River nic neberou – zásuvka {p7} je asi vypnutá. Zapínám ji ({'Raspberry' if pi_active(data) else 'Flip'})."
                          + (" Hlídač ani Raspberry ji nevypnuly – vypnul ji někdo rukou, nebo na chvíli vypadla." if gs.get("ever") else "") if not gen_unk else
                          f"Nabíjení z generátoru je zapnuté, ale River nic neberou a generátor v EcoFlow nic nehlásí. Zapínám zásuvku {p7} ({'Raspberry' if pi_active(data) else 'Flip'})."),
                         4, "electric_plug")
            if el_ >= 180 and tnow - (gs.get("p7_al") or 0) >= 60:
                gs["p7_al"] = tnow
                todo_add(data, 9, f"zkontroluj generátor, zásuvku {p7}, zapnuté River a kabely – nabíjení z generátoru neběží, River nic neberou", "crit", "gen", act="info", cat=1)
                ntfy(topic, f"🚨 Zkontroluj hned generátor a zásuvku {p7} – nenabíjí se",
                     f"River už {el_ // 60} min nic neberou, i když je nabíjení zapnuté. Postup: 1) běží generátor? 2) svítí zásuvka {p7}? (zapni ji ručně) "
                     f"3) jsou River zapnuté? (vypnutá River se sama nezapne) 4) kabely. Opakuju každou minutu.", 5, "rotating_light")
        elif gs.get("p7_t"):
            if gs.get("p7_al") or gs.get("p7_sent"):
                ntfy(topic, "✓ Nabíjení z generátoru běží", f"Zásuvka {p7} je zapnutá, River se nabíjejí.", 2, "white_check_mark")
            for k_ in ("p7_t", "p7_cmd", "p7_sent", "p7_al"):
                gs.pop(k_, None)
        if not charging and gs.get("active") and gs.get("first") and motor_on and tnow - (gs.get("dip") or tnow) < 90:
            if not gs.get("dip"):
                gs["dip"] = tnow
                log("ev", "Nabíjení z generátoru: krátký výpadek (generátor běží) – výkony ponechány")
            print(f"Nabíjení z generátoru: krátký výpadek {tnow - gs['dip']} s (generátor běží, {gw} W) → výkony ponechány")
            return True
        if not charging:
            con = []
        out = []
        # River, která se přestala nabíjet (plná / odpojená) → hned zpět na bezpečný výkon
        idle_pros = {r["sn"]: safe_of(r) for r in ctl if r not in con and sets.get(r["sn"]) not in (None, safe_of(r))}
        if idle_pros and not gs.get("manual"):
            print(f"Nabíjení z generátoru: přestala se nabíjet {[byid(sn).get('name') for sn in idle_pros]} → klidový výkon")
            out += apply(idle_pros)
        # 6.68 (23. 11. 12:39: 2 min po „Nabíjení skončilo“ nový „začátek“ se souhrnem 0,01 kWh – údaj generátoru 1443 W
        # byl starý, EcoFlow hlásil 126 W a River braly 0 W): sama se relace zahájí, jen když některá River opravdu bere
        if not gs.get("active") and charging and rv_take:  # relace sama (bez tlačítka) – River se nabíjejí
            gs.update({"active": True, "first": None, "nodraw": {}, "off_note": None, "soon": None, "idle": None, "t_on": tnow, "idle_warned": False})
            log("ev", "Nabíjení z generátoru: začátek (River se nabíjejí)")
        if not gs.get("active"):
            return False
        if charging and gs.pop("dip", None):
            print("Nabíjení z generátoru: po krátkém výpadku zase nabíjí – původní výkony")
        if charging:
            gs["idle"] = None
            gs["first"] = gs.get("first") or tnow
        else:
            gs.pop("dip", None)
            gs["idle"] = gs.get("idle") or tnow
            gs["first"] = None                         # 4.89: po výpadku (došlo palivo) zase 30 s na klidových výkonech
            # 4.97: generátor vypadl / došlo palivo → hned všem klidový výkon, ať je nový start nepřetíží
            back = {r["sn"]: safe_of(r) for r in ctl if sets.get(r["sn"]) not in (None, safe_of(r))}
            if back:
                print(f"Nabíjení z generátoru: nenabíjí se (generátor {gw} W, River {[round(acw(r)) for r in ctl]} W) → klidový výkon")
                out += apply(back)
            gs.pop("sig", None)
            insess.clear()
        plan = {}
        # 4.90: generátor sám hlásí max. výkon (pd.oilMaxOutPower – nejspíš podle zvoleného paliva: benzín / plyn).
        # Bere se menší z obou (nastavení × generátor) – bezpečné, i kdyby údaj znamenal něco jiného.
        gm = gd.get("max_w")
        try:
            gm = float(gm) if gm is not None else None
        except (TypeError, ValueError):
            gm = None
        # 5.276 (Petr): „max“ generátoru je nastavení pro jiný provoz (DC / nadmořská výška), pro nabíjení River nic neříká
        # (11. 11. hlásil 1100 W a dával 1581 W) → nepoužívá se; strop = gen_max_benzin_W / gen_max_lpg_W
        gmax_eff = gs.get("man_w") or gmax                 # 6.42: výkon zadaný z webu
        # 6.45 (Petr: „nastavil jsem 600, jede na 400“): zadaný výkon = kolik dostanou River dohromady – bez rezervy
        budget_eff = (gs["man_w"] if gs.get("man_w") else gmax_eff - (cfg.get("gen_rezerva_W") or 0)) - (gs.get("jine") or 0)   # 5.182: ubráno pro jiný spotřebič
        # 6.56 (Petr: „žlutá 200 W, červená 850 W – proč?“): velká River bez spojení s EcoFlow (offline) se ovládat nedá –
        # jede dál na posledním nastavení (po nabíjení 200 W). Když generátor dává víc, než berou ovládané River, počítat
        # s ní jako s pevným odběrem.
        # 6.57 (Petr: „příště hned důrazné varování, opakovat klidně po minutě – musím to hned napravit“): během nabíjení
        # River nebo generátor bez spojení s EcoFlow → naléhavé upozornění každou minutu, dokud se nepřipojí.
        # 6.195 (večerní kontrola 30. 11.: 9× „🚨 malá – bez spojení“, i když malá byla plná a nic nebrala – pak se uspala):
        # do poplachu jen River, která se má nabíjet – ne ta, co byla při posledním spojení (během nabíjení) plná nebo
        # aspoň 2 min nic nebrala. River, kterou hlídač během nabíjení ještě online neviděl, se počítá (má se probudit).
        lo_ = gs.setdefault("last_on", {})
        for r in rivers:
            if r.get("online"):
                e_ = lo_.get(r["sn"]) or {}
                sc_ = soc_(r) if soc_(r) is not None else r.get("soc")
                lo_[r["sn"]] = {"soc": sc_, "t": tnow, "in_t": tnow if acw(r) > 20 else e_.get("in_t")}

        def should_chg(r):
            e_ = lo_.get(r["sn"])
            t_on_ = gs.get("t_on") or tnow
            # 6.200 (Petr 2. 12.: „řve, že malá není připojená – jasně že není“): malá stojí v kuchyni a k generátoru se
            # připojuje jen někdy → do poplachu jen tehdy, když se během tohoto nabíjení opravdu nabíjela
            if is_small(r):
                return bool(e_ and (e_.get("in_t") or 0) >= t_on_ and should_chg_seen(e_, t_on_))
            if not e_ or e_["t"] < t_on_:
                return True
            return should_chg_seen(e_, t_on_)

        def should_chg_seen(e_, t_on_):
            if e_.get("soc") is not None and e_["soc"] >= 99:
                return False
            return e_["t"] - max(e_.get("in_t") or 0, t_on_) < 120
        off_rv = [r for r in rivers if not r.get("online") and (soc_(r) is None or soc_(r) < 99) and should_chg(r)]
        # 6.58: generátor má víc záznamů (jeden přes vývojářské rozhraní hlásí „nepovoleno“ → offline) – bez spojení jen,
        # když není online žádný záznam generátoru a jeho výkon neznáme
        off_g = [] if any(x.get("online") for x in gens) or gw is not None else [x for x in gens if x.get("online") is False][:1]
        # 6.61 (Petr: „zastavil jsem generátor, došel benzín – a přišlo ‚generátor není online‘“): vypnutý generátor se v EcoFlow
        # tváří jako offline (a zásuvka 7 bez proudu taky). Když River nic neberou, generátor stojí → žádné upozornění na spojení
        # (konec nabíjení řeší „Nabíjení skončilo“). Bez spojení jen když River dál berou (generátor jede, jen o něm nevíme).
        if off_g and rv_sum <= 150:
            off_g = []
        # 6.59 (Petr): offline River jede na posledním nastavení – hlídač ho zná (sets) a počítá s ním jako s pevným
        # odběrem; když jí Petr výkon nastaví ručně přes Bluetooth a zadá ho na webu (gen_off = „sn:W:čas“), platí ten
        go_ = str(cfg.get("gen_off") or "").split(":")
        off_map, off_ok = {}, set()
        for r in off_rv:
            if is_small(r):
                continue
            w_ = sets.get(r["sn"]) or float(cfg.get("gen_po_behu_W") or 200)
            if len(go_) == 3 and go_[0] == r["sn"][-6:] and go_[2].isdigit() and tnow - int(go_[2]) < 6 * 3600:
                try:
                    w_ = float(go_[1])
                    off_ok.add(r["sn"])
                except ValueError:
                    pass
            off_map[r["sn"]] = w_
        off_w = sum(off_map.values())
        gs["off_map"] = off_map
        if off_map:
            print(f"Nabíjení z generátoru: offline {[byid(k).get('name') for k in off_map]} – počítám s posledním nastavením {off_map}")
        off_all = [pn_(r.get("name")) for r in off_rv] + ["generátor" for _ in off_g]
        # 6.91 (večerní kontrola 25. 11.: hned po startu generátoru 2× „🚨 ČERV, ŽLUT – bez spojení“ a do minuty „zase
        # spojení“ – River se teprve probouzely): poplach až po 2 min bez spojení během nabíjení
        # 6.168: „bez spojení“ jen když se opravdu nabíjí – když nic neteče, vypnutá River offline je normální
        # (sama se vypnula, nic ji nenabíjelo) a skutečný problém hlásí „Nabíjení z generátoru neběží“
        if off_all and gs.get("active") and charging:
            gs["off_since"] = gs.get("off_since") or tnow
        else:
            gs.pop("off_since", None)
        if off_all and gs.get("active") and charging and tnow - gs["off_since"] < 120:
            print(f"Nabíjení z generátoru: bez spojení {off_all} {tnow - gs['off_since']} s – poplach až po 2 min")
        elif off_all and gs.get("active") and charging:
            # 6.221 (Petr: „udělal jsem, co SMS chtěla, ale chodí pořád a otravuje“): když jsou všechny offline River
            # potvrzené výkonem zadaným na webu (Nastavil jsem), Petr o tom ví a hlídač s tím počítá – připomenout jen
            # jednou za 30 min, klidněji
            known_ = not off_g and off_rv and all(r["sn"] in off_ok for r in off_rv)
            if known_ and tnow - (gs.get("off_note") or 0) >= 1800:
                gs["off_note"] = tnow
                gs["off_names"] = off_all
                ntfy(topic, f"📶 Zkontroluj Wi‑Fi: {', '.join(off_all)} nemá spojení s EcoFlow",
                     "Počítám s výkonem, který jsi zadal (" + "; ".join(f"{pn_(byid(k).get('name'))} {w_:.0f} W" for k, w_ in off_map.items() if k in off_ok)
                     + "). Nabíjení běží. Připomenu za 30 min, dokud se nepřipojí.", 3, "information_source")
            elif not known_ and tnow - (gs.get("off_note") or 0) >= 60:
                gs["off_note"] = tnow
                gs["off_names"] = off_all
                nm_ = ", ".join(off_all)
                det_ = "; ".join(f"{pn_(byid(k).get('name'))} jede na {w_:.0f} W (naposledy nastaveno)" for k, w_ in off_map.items())
                todo_add(data, 9, f"oprav hned spojení {nm_} s EcoFlow (Wi‑Fi, vypnout a zapnout) – je bez spojení", "crit", "gen", act="info", cat=1)
                ntfy(topic, f"🚨 Vypni a zapni {nm_} – nemá spojení s EcoFlow",
                     "Když to nepomůže, zkontroluj její Wi‑Fi. Nabíjí se z generátoru a výkon jí teď nejde nastavit. " + (f"{det_} – ostatním dávám jen zbytek. " if det_ else "")
                     + ("Když River výkon nastavíš jinak přes Bluetooth, zadej ho v kartě ⚡ Výkon generátoru. " if off_map else
                        "Nabíjení běží dál – výkon River řídím podle toho, kolik berou. ")
                     + "Opakuju každou minutu, dokud se nepřipojí.", 5, "rotating_light")
        elif gs.get("off_names"):
            ntfy(topic, f"✓ {', '.join(gs['off_names'])} – zase spojení s EcoFlow", "Výkon zase nastavuje hlídač.", 3, "white_check_mark")
            gs.pop("off_names", None)
            gs.pop("off_note", None)
        # 6.483 (Petr 22. 12.: „výkon generátoru – ano, a to má řídit Raspberry, ne hlídač“; 21. 12. Raspberry ČERV 730 W, hlídač
        # by dal 830 W): jiný odběr = generátor − co berou nabíjené River, stejně jako Raspberry (Pi 0.57+). Dřív hlídač rozdíl
        # neodečítal, když byla malá online (věřil jejím 0 W) – generátor by jel na ~1790 W. Hlídač výkon nastavuje jen jako
        # záloha, když Raspberry neřídí (pi_ctl); jinak jen vypisuje a kontroluje.
        con_in_ = sum(acw(r) for r in con)
        unk_ = max(0.0, gw - con_in_) if gw_ok and gw is not None and gw >= 20 else 0.0
        avail = max(0.0, budget_eff - max(off_w, unk_))
        print(f"Nabíjení z generátoru: generátor {gw} W, hlásí max {gm} W → rozpočet {round(budget_eff)} W, nabíjí {[byid(r['sn']).get('name') for r in con]}, ručně {bool(gs.get('manual'))}, zadaný výkon {gs.get('man_w')}")
        # 5.169 (Petr): co chybí do plna podle naměřených Wh na 1 % v pásmech (rv_cap.chg.bins; poslední procenta stojí víc)
        # a nikdy méně než 3 % – skoro plná River jinak spadla na 200 W a dobíjela se o 10 min déle než ostatní
        rvc_ = data.get("rv_cap") or {}

        def need_wh(r):
            ch_ = ((rvc_.get(str(r.get("sn", ""))[-6:]) or {}).get("chg") or {})
            bins_, dflt = ch_.get("bins") or {}, (ch_.get("per100") or (r.get("wh") or 768)) / 100
            start_ = 100 - max(100 - soc_(r), 3)
            return sum(max(0.0, min(b_ + 20, 100) - max(b_, start_)) * float(bins_.get(str(b_)) or dflt) for b_ in range(0, 100, 20))
        need = {r["sn"]: need_wh(r) for r in con}
        # 5.188 (Petr): River, která během nabíjení něco dodává (chatu), dostane navíc tolik W, kolik dodává –
        # do baterie jí jde jen zbytek, jinak doběhne později než ostatní
        outw = {r["sn"]: max(0.0, float(r.get("out_w") or 0)) for r in con}
        if con and tnow - gs["first"] >= 30:               # 30 s po začátku nabíjení → vypočítané výkony
            # 6.479: stejný výpočet jako Raspberry (rozdel_vykon z pi/chata_pi.py) – jediné místo
            plan.update(rozdel_vykon(avail, need, outw, {sn: tuple(rng(byid(sn))) for sn in need}))
            # 4.97: nastavit a nechat. Přepočítá se jen při změně: start (30 s po začátku nabíjení), River přibyla,
            # River odešla (plná / odpojená – její výkon dostanou ostatní), změna paliva / rezervy. Žádné průběžné
            # dorovnávání – River bere přesně nastavený výkon, korekce jen zbytečně cukaly a generátor jednou vypadl.
            sig = [sorted(plan), round(budget_eff)]
            # 5.138: průběžná kontrola, ať všechny doběhnou zároveň: pod 75 % po 10 min, 75–90 % po 5 min, nad 90 % po 2 min
            # (podle nejplnější). Mění se jen River, kde je rozdíl ≥ 30 W. Změna sestavy / rezervy → hned.
            top_ = max((soc_(r) for r in con), default=0)
            every_ = 600 if top_ < 75 else 300 if top_ < 90 else 120
            due_ = tnow - (gs.get("plan_t") or 0) >= every_
            if gs.get("sig") != sig:
                plan_go = plan
            elif due_:
                plan_go = {sn: w for sn, w in plan.items() if abs((sets.get(sn) or 0) - w) >= 30}
                gs["plan_t"] = tnow
            else:
                plan_go = {}
            if gs.get("manual"):
                plan_go = {}                            # 5.197: ruční výkon – hlídač River nenastavuje
            res_ = apply(plan_go)
            if any("chyba" in x for x in res_):
                gs["last_err"] = "; ".join(x for x in res_ if "chyba" in x)[:160]
            if plan_go and all(sets.get(sn) == w for sn, w in plan_go.items()):
                if gs.get("sig") != sig:
                    gs["plan_t"] = tnow
                gs["sig"] = sig
            out += res_
        # 6.61 (Petr: „příště se nezasekne na 200 W?“): pojistka na výsledek, ne na příčinu – nabíjí se, River není plná,
        # hlídač pro ni chce ≥ 350 W, a ona přes 2 min bere jen ~200 W → naléhavě každou minutu (s posledním důvodem)
        # 6.79 (24. 11. 20:30 „malá bere 248 W (chci 360 W)“ – byla na ~94 % a sama ubírala, jak se plní): River nad 90 %
        # nabíjí pomaleji sama od sebe (konec nabíjení) – pojistka jen pod 90 %
        # 6.334 (Petr 11. 12.: „malá bere 104 W (chci 360 W)“ – Raspberry ji ale samo nastavilo na 110 W, ať doběhne se
        # velkými zároveň): když výkon řídí Raspberry, porovnává se s tím, co nastavilo ono, ne s plánem hlídače
        pgw_ = (data.get("pig") or {}).get("w") or {} if pi_ctl(data) else {}
        want_ = lambda r: float((pgw_.get(str(r["sn"])[-6:]) if pgw_.get(str(r["sn"])[-6:]) is not None else plan.get(r["sn"])) or 0)
        lw_ = [r for r in con if r.get("online") and (soc_(r) or 0) < 90 and acw(r) < 260 and want_(r) >= 350] \
            if gs.get("active") and charging and gs.get("first") and tnow - gs["first"] >= 120 and not gs.get("manual") else []
        if lw_:
            gs["w200_t"] = gs.get("w200_t") or tnow
            # 6.137 (Petr 28. 11.: ručně stáhl Červenou na 259 W, když za běhu připojil malou – „mělo by se to vzápětí
            # opravit“): hlídač si pamatoval, že ji nastavil na 690 W, a znovu ji neposlal. Po 1 min nízkého odběru pošle
            # svůj výkon znovu (nejvýš 1× za minutu); poplach jen, když to ani pak nepomůže (beze změny po 2 min).
            if tnow - gs["w200_t"] >= 60 and tnow - (gs.get("w200_rs") or 0) >= 60:
                gs["w200_rs"] = tnow
                for r in lw_:
                    sets.pop(r["sn"], None)
                print("Nabíjení z generátoru: nízký odběr – posílám výkon znovu: "
                      + ", ".join(f"{pn_(byid(r['sn']).get('name'))} {plan[r['sn']]:.0f} W" for r in lw_))
                res_ = apply({r["sn"]: plan[r["sn"]] for r in lw_})
                out += res_
            if tnow - gs["w200_t"] >= 120 and tnow - (gs.get("w200_al") or 0) >= 60:
                gs["w200_al"] = tnow
                nm_ = ", ".join(f"{pn_(byid(r['sn']).get('name'))} bere {acw(r):.0f} W (chci {float(want_(r)):.0f} W)" for r in lw_)
                todo_add(data, 9, f"nastav výkon nabíjení v aplikaci EcoFlow ({nm_}) – River nabíjejí jen asi 200 W", "crit", "gen", act="info", cat=1)
                ntfy(topic, "🚨 Nastav hned v aplikaci EcoFlow výkon nabíjení River",
                     f"{nm_}. " + (f"Poslední chyba: {gs['last_err']}. " if gs.get("last_err") else "")
                     + "Hlídač ho nastavit nedokázal a generátor by běžel zbytečně dlouho. Jde to i v kartě ⚡ Výkon generátoru. Opakuju každou minutu.",
                     5, "rotating_light")
                print(f"Nabíjení z generátoru: POJISTKA 200 W – {nm_}")
        elif gs.get("w200_t"):
            if gs.get("w200_al"):
                ntfy(topic, "✓ River zase nabíjejí plným výkonem", "Nastavení výkonu zase funguje.", 2, "white_check_mark")
            for k_ in ("w200_t", "w200_al", "w200_rs"):
                gs.pop(k_, None)
        E = chg_end(data, st, cfg, tnow)                    # 6.546: jediné místo – kdy a proč nabíjení skončí
        rv = []
        for r in con:
            w = sets.get(r["sn"]) or plan.get(r["sn"])
            if gs.get("manual") and acw(r) > 20:
                w = round(acw(r))                       # 5.197: ruční výkon – čas podle toho, co River opravdu bere
            k6_ = str(r["sn"])[-6:]
            rv.append({"n": r.get("name"), "sn": r["sn"][-4:], "soc": round(soc_(r)), "need": round(need[r["sn"]]),
                       "w": w, "in": round(acw(r)), "fin": E["at"].get(k6_) if E else None, "end": round(E["soc"][k6_]) if E and k6_ in E["soc"] else None})
        # 4.101: kolik dodal do River za toto nabíjení (součet příjmů River × čas, z EcoFlow – nezávisle na Flipu)
        tot_in = round(sum(acw(r) for r in con) + small_w)
        # 5.85: kolik dostala každá River za toto nabíjení (příjem z EcoFlow à ~30 s) a % na začátku / konci
        rp, rwh, rs = gs.setdefault("rp", {}), gs.setdefault("rwh", {}), gs.setdefault("rs", {})
        rpo, ro = gs.setdefault("rpo", {}), gs.setdefault("ro", {})
        # 5.181 (Petr): benzín – kolik ubylo z nádrže (generátor hlásí %); doplnění (skok nahoru o 10 % a víc) se přeskočí
        tv_ = gd.get("fuel")
        try:
            tv_ = float(tv_) if tv_ is not None else None
        except (TypeError, ValueError):
            tv_ = None
        if tv_ is not None and 0 <= tv_ <= 100:
            tk_ = gs.get("tk")
            if not tk_:
                gs["tk"] = [tv_, tv_]
            elif tv_ >= tk_[1] + 10:
                gs["tk_u"] = round(gs.get("tk_u", 0.0) + max(0.0, tk_[0] - tk_[1]), 1)
                gs["tk"] = [tv_, tv_]
            else:
                tk_[1] = tv_
        dk_ = datetime.fromtimestamp(tnow, TZ).strftime("%Y-%m-%d")
        for r in rivers:
            if r.get("gen") or not r.get("online"):
                continue
            k6, w_ = str(r.get("sn", ""))[-6:], acw(r) or 0
            if soc_(r) is not None:
                e_ = rs.setdefault(k6, {"n": r.get("name"), "s0": soc_(r)})
                e_["s1"] = soc_(r)
                if w_ > 20:
                    e_["c"] = True
            if gs.get("e_t") and 0 < tnow - gs["e_t"] <= 300 and k6 in rp:
                de_ = (rp[k6] + w_) / 2 * (tnow - gs["e_t"]) / 3600
                if de_ > 0:
                    rwh[k6] = round(rwh.get(k6, 0.0) + de_, 1)
                    rvd_ = data.setdefault("days", {}).setdefault(dk_, {}).setdefault("rv", {}).setdefault(k6, {"n": r.get("name"), "i": 0.0, "o": 0.0})
                    rvd_["gi"] = round(rvd_.get("gi", 0.0) + de_, 1)
            # 5.181: výstup River během nabíjení (chata jela z River) – patří k využitelné energii z generátoru
            ow_ = max(0.0, float(r.get("out_w") or 0))
            if gs.get("e_t") and 0 < tnow - gs["e_t"] <= 300 and k6 in rpo:
                ro[k6] = round(ro.get(k6, 0.0) + (rpo[k6] + ow_) / 2 * (tnow - gs["e_t"]) / 3600, 1)
            rpo[k6] = ow_
            rp[k6] = w_
        if gs.get("e_t") and 0 < tnow - gs["e_t"] <= 300:
            de = (gs.get("e_w", 0) + tot_in) / 2 * (tnow - gs["e_t"]) / 3600
            gs["wh"] = gs.get("wh", 0.0) + de
            dk = datetime.fromtimestamp(tnow, TZ).strftime("%Y-%m-%d")      # 5.06: denní součet i bez zásuvky (7)
            dd_ = data.setdefault("days", {}).setdefault(dk, {})
            dd_["gq"] = round(dd_.get("gq", 0.0) + de, 1)
        # 5.26: energie generátoru podle paliva (výkon generátoru – zásuvka (7) / generátor; jinak součet příjmů River)
        gwe = gw if gw is not None and gw > 0 else tot_in
        if gs.get("f_t") and 0 < tnow - gs["f_t"] <= 300:
            fe_ = st.setdefault("fuel_e", {})
            de2 = (gs.get("f_w", 0) + gwe) / 2 * (tnow - gs["f_t"]) / 3600
            fe_[fuel] = round(fe_.get(fuel, 0.0) + de2, 1)
            gs["fwh"] = gs.get("fwh", 0.0) + de2
            # 5.164 (Petr): na plyn generátor hlásí spotřebu v g/h (pd.remainTime, ověřeno na telefonu) → kolik g stojí 1 kWh
            gph = gd.get("gph") if fuel == "lpg" else None
            if gph is not None and 50 <= float(gph) <= 2000 and (gw or 0) > 100:
                if "fuel_gr0" not in st:
                    st["fuel_gr0"] = round(fe_.get("lpg", 0.0) - de2, 1)      # počítadlo plynu, když měření g/h začalo
                fg_ = st.setdefault("fuel_gr", {}).setdefault("lpg", [0.0, 0.0])
                fg_[0] = round(fg_[0] + float(gph) * (tnow - gs["f_t"]) / 3600, 1)
                fg_[1] = round(fg_[1] + de2, 1)
        # 5.182: jiný spotřebič přímo na generátoru (jen když je ubráno) = výkon generátoru − co berou River; palivo se dál
        # počítá z celé výroby (opravdu ho spálil), cena nabíjení / účinnost jen z toho, co šlo do River
        xw_ = max(0.0, (gw or 0) - tot_in) if gs.get("jine") and gw is not None else 0.0
        if gs.get("f_t") and 0 < tnow - gs["f_t"] <= 300:
            gs["xwh"] = round(gs.get("xwh", 0.0) + (gs.get("x_w", 0.0) + xw_) / 2 * (tnow - gs["f_t"]) / 3600, 1)
        gs["x_w"] = xw_
        gs["f_t"], gs["f_w"] = tnow, gwe
        gs["fuel"] = fuel
        # 5.136: průběh počítadel paliva (≥ 2 min od sebe) – výměna lahve se pak přiřadí přesně k času, kdy se stala,
        # i když ji hlídač uvidí až později nebo ji Petr zapíše zpětně
        fe_ = st.setdefault("fuel_e", {})
        fl_ = st.setdefault("fuel_log", [])
        pt_ = [tnow, round(fe_.get("lpg", 0.0), 1), round(fe_.get("benzin", 0.0), 1)]
        if len(fl_) >= 2 and tnow - fl_[-2][0] < 120 and fl_[-1][0] > fl_[-2][0]:
            fl_[-1] = pt_
        else:
            fl_.append(pt_)
        fl_[:] = [x for x in fl_ if x[0] >= tnow - 60 * 86400][-15000:]
        gs.setdefault("c0", {"lpg": fe_.get("lpg", 0.0), "benzin": fe_.get("benzin", 0.0)})
        if not charging and gs.get("ever") and (gw is None or gw <= 5) and not gs.get("stop_t"):
            gs["stop_t"] = tnow                        # 5.136: generátor se zastavil (došlo palivo / vypnut)
            # 5.197 (Petr): všechny River ≥ 99 % = běžný konec (vypnul jsem, nabito) – bez „Došla lahev?“
            socs_ = [soc_(r) for r in rivers if r.get("online") and not r.get("gen") and soc_(r) is not None]
            if not (socs_ and all(x >= 99 for x in socs_)):
                data["gen_stop"] = {"t": tnow, "fuel": fuel}
            log("ev", f"Nabíjení z generátoru: generátor se zastavil ({'plyn' if fuel == 'lpg' else 'benzín'})")
        if charging:
            if gs.get("fuel_stop") and tnow - gs["fuel_stop"] >= 60:
                gs["fuel_on"] = 1                      # 7.22: po vypnutí kvůli benzínu se nabíjí dál (zásuvku zapnul Petr)
            if gs.pop("stop_t", None) and data.get("gen_stop"):
                data["gen_stop"]["res"] = tnow         # 5.140: zase nabíjí – pruh na webu zmizí, čas zastavení zůstane pro formulář
        gs["e_t"], gs["e_w"] = tnow, tot_in
        gq_ = next((x.get("q") for x in gens if x.get("q")), None)   # 5.163: všechny údaje generátoru při běhu (hledání g/h)
        if gq_ and (gw or 0) > 20:
            data["gen_q_run"] = {"t": tnow, "w": round(gw), "fuel": fuel, "q": gq_}
        gp_ = data.setdefault("gen_pts", [])                # 5.06: výkon generátoru po 30 s (graf i bez Flipu)
        gp_.append([tnow, round(gw) if gw is not None else None, tot_in])
        gp_[:] = [x for x in gp_ if x[0] >= tnow - 7 * 86400][-3000:]
        # 6.60: ~5 min předem „za chvíli hotovo“ – okamžitá zpráva ze smyčky; čas i text z chg_end, radu do seznamu dává centrum (rady_centra)
        if E and gs.get("first") and tnow - gs["first"] > 300 and not gs.get("soon") and 0 < E["t"] - tnow <= 330:
            gs["soon"] = tnow
            co_, why_ = chg_end_txt(E)
            ntfy(topic, f"⛽ {co_[:1].upper()}{co_[1:]}", f"{why_[:1].upper()}{why_[1:]}. Nabíjení skončí samo (zásuvku vypne Raspberry), pak vypni generátor.", 3, "fuelpump")
        data["gen_plan"] = {"t": tnow, "fuel": fuel, "tot_in": tot_in, "wh": round(gs.get("wh", 0.0)), "gmax": gmax_eff, "gmax_set": gmax, "gmax_gen": gm if gm and 1400 <= gm <= 2500 else None, "budget": budget_eff, "gw": round(gw) if gw is not None else None,
                            "jine": gs.get("jine") or 0, "manual": bool(gs.get("manual")), "man_w": gs.get("man_w"),
                            "off": [{"sn": k[-6:], "n": pn_(byid(k).get("name")), "w": round(v)} for k, v in (gs.get("off_map") or {}).items()], "xwh": round(gs.get("xwh") or 0), "x_w": round(gs.get("x_w") or 0),
                            "small": round(small_w), "small_soc": round(small["soc"]) if small and small.get("soc") is not None else None,
                            "avail": round(avail), "rv": rv, "fin": E["t"] if E else None, "t_on": gs.get("t_on"),
                            "btn": bool(gs.get("btn")), "wait": bool(con) and tnow - gs["first"] < 30,
                            "set": out or (data.get("gen_plan") or {}).get("set"), "gd": gd or None, "fwh": round(gs.get("fwh") or 0)}
        # konec relace: tlačítko, nebo 10 min nic nenabíjí (po tlačítku bez nabíjení až po 30 min)
        idle_lim = 1800 if gs.get("btn") and not gs.get("ever") else 600
        # 5.28: všechny River plné (≥ 99 %) a nic nenabíjí → konec hned („vypni generátor“), ne až za 10 min
        # 6.481: plná, nebo nezapojená (přes 2 min nic nebere při běžícím generátoru)
        nd2_ = gs.get("nodraw") or {}
        if gs.get("ever") and not con and ctl and all((soc_(r) or 0) >= 99 or tnow - nd2_.get(r["sn"], tnow) >= 120 for r in ctl) \
                and sum(acw(r) for r in ctl) < 150:
            idle_lim = 0
            gs["idle"] = gs.get("idle") or tnow
        if gs.get("ever") and not charging and pi_end(data, tnow):     # 6.532: skončilo podle plánu → hned „vypni generátor“
            idle_lim = 0
            gs["idle"] = gs.get("idle") or tnow
        if charging:
            gs["ever"] = True
        if gs.get("stop") or (gs.get("idle") and tnow - gs["idle"] >= idle_lim):
            out2 = apply({r["sn"]: safe_of(r) for r in rivers if ctl_ok(r) and r.get("online")})
            gs["reset"] = [r["sn"] for r in rivers if ctl_ok(r) and sets.get(r["sn"]) != safe_of(r)]
            log("ev", "Nabíjení z generátoru: konec" + (f" – {', '.join(out2)}" if out2 else ""))
            fr_ = data.setdefault("fuel_runs", [])          # 5.26: záznam nabíjení s palivem a energií (cena se dopočítá)
            if (gs.get("fwh") or 0) > 20:
                fe_ = st.get("fuel_e") or {}
                c0_ = gs.get("c0") or {}
                c1_ = {f_: round(fe_.get(f_, 0.0), 1) for f_ in ("lpg", "benzin")}
                whf_ = {f_: round(c1_[f_] - c0_.get(f_, c1_[f_])) for f_ in c1_ if c1_[f_] - c0_.get(f_, c1_[f_]) > 5}
                main_ = max(whf_, key=whf_.get) if whf_ else (gs.get("fuel") or fuel)
                run_ = {"t0": gs.get("t_on"), "t1": tnow, "fuel": main_, "wh": round(gs["fwh"]), "wh_f": whf_,
                        "rv": {k6_: round(v_) for k6_, v_ in (gs.get("rwh") or {}).items() if v_ > 5},   # 5.166: Wh do každé River
                        "c0": {f_: round(c0_.get(f_, c1_[f_]), 1) for f_ in c1_}, "c1": c1_}
                # 5.181: % každé River na začátku/konci a co z ní během nabíjení odešlo do chaty (Wh) → využitelná energie
                run_["s"] = {k6_: [round(v_["s0"], 1), round(v_["s1"], 1)] for k6_, v_ in (gs.get("rs") or {}).items()
                             if v_.get("s0") is not None and v_.get("s1") is not None}
                run_["o"] = {k6_: round(v_) for k6_, v_ in (gs.get("ro") or {}).items() if v_ >= 1}
                if (gs.get("xwh") or 0) >= 10:
                    run_["x"] = round(min(gs["xwh"], gs["fwh"]))   # 5.182: Wh pro jiný spotřebič (z wh) – do nabíjení se nepočítá
                if gs.get("tk"):                            # 5.181: benzín – litry podle ubylých % nádrže
                    used_ = gs.get("tk_u", 0.0) + max(0.0, gs["tk"][0] - gs["tk"][1])
                    run_["tk"] = gs["tk"]
                    run_["lit"] = round(used_ / 100 * float(cfg.get("gen_nadrz_l") or 4.0), 2)
                fr_.append(run_)
                del fr_[:-3000]                             # 5.181: všechna nabíjení (přehled po měsících a letech)
            try:                                            # 5.85: souhrn po skončení nabíjení
                if (gs.get("fwh") or 0) <= 20 and (gw or 0) <= 20:
                    raise StopIteration                     # 5.144: nic se nenabilo → žádná zpráva
                txt_ = p7_konec_txt(data, st, p7, tnow) + "\n" + gen_sum_msg(gs, tnow, topic)
                st["gen_sum_t"] = tnow
                if (gw or 0) > 20:                          # 5.95: generátor ještě běží → „vypni“ (opakuje se, gen_sessions)
                    st["gen_off"] = {"t": int(tnow), "msg": txt_}
                    alarm(st, topic, "gen_off", True, "⛽ Vypni generátor – nabíjení skončilo", txt_, 4, "fuelpump",
                          ok_title="✓ Generátor vypnutý")
                else:
                    ntfy(topic, "⛽ Souhrn nabíjení z generátoru", txt_, 3, "fuelpump,white_check_mark")
            except StopIteration:
                pass
            except Exception as e:
                print("Souhrn generátoru:", e)
            gs.pop("fwh", None)
            data["gen_plan"]["end"] = tnow
            for k in ("active", "btn", "first", "idle", "stop", "ever", "con", "low", "chg_t", "sig", "f_t", "f_w", "rp", "rwh", "rs", "c0", "stop_t", "fuel_on", "plan_t", "soc_ok", "soc_bad_t", "rpo", "ro", "tk", "tk_u", "jine", "xwh", "x_w", "manual", "man_w", "nodraw", "off_note", "off_names", "off_map", "p7_t", "p7_cmd", "p7_sent", "p7_al", "soon", "w200_t", "w200_al", "w200_rs", "last_err"):
                gs.pop(k, None)
            return False
        return True

    # nastavit bezpečný výkon River, kterým se to minule nepovedlo (byly offline)
    if gs.get("reset") and not gs.get("active"):
        onl = {r["sn"]: r for r in data.get("rivers") or [] if r.get("online")}
        apply({sn: safe_of(onl[sn]) for sn in gs["reset"] if sn in onl})
        gs["reset"] = [sn for sn in gs["reset"] if sets.get(sn) != safe_of(byid(sn))]
    # klid: River drží bezpečný výkon (první nastavení po zavedení / změně hodnoty, nebo když ho někdo změnil v aplikaci)
    if not gs.get("active"):
        idle_set = {r["sn"]: safe_of(r) for r in data.get("rivers") or [] if ctl_ok(r) and r.get("online")
                    and (gs.get("safe") != [safe_pro, safe_small] or (r.get("cfg_w") is not None and r["cfg_w"] != safe_of(r)))}
        if idle_set:
            apply(idle_set)
        if all(sets.get(r["sn"]) == safe_of(r) for r in data.get("rivers") or [] if ctl_ok(r) and r.get("online")):
            gs["safe"] = [safe_pro, safe_small]
    if gs.pop("restart", None):                          # nový start → všem hned klidový výkon, výpočet až 30 s po nabíjení
        apply({r["sn"]: safe_of(r) for r in data.get("rivers") or [] if ctl_ok(r) and r.get("online")})
    t_start = time.time()
    pig_poll(data)                                     # 6.224: řídí výkon Raspberry?
    go = step(int(t_start))
    if gs.get("active"):
        live_push(data)
    # smyčka po 30 s (jen během relace) – v jednom běhu hlídače nejvýš ~3 min, pak další běh spustí hlídač sám
    while go and time.time() - t_start < 150:
        time.sleep(30)
        try:                                           # 4.89: nastavení (palivo!) změněné na webu během běhu
            import subprocess
            subprocess.run(["git", "fetch", "-q", "origin", "main", "--depth", "1"], timeout=20, check=True)
            txt = subprocess.run(["git", "show", "origin/main:" + CONFIG_FILE], capture_output=True, text=True, timeout=10).stdout
            if txt:
                import tempfile
                tmp = os.path.join(tempfile.gettempdir(), "nastaveni_nove.txt")
                open(tmp, "w", encoding="utf-8").write(txt)
                c2 = load_config(tmp)
                for k in ("gen_palivo", "gen_max_benzin_W", "gen_max_lpg_W", "gen_rezerva_W", "gen_rizeni", "gen_jine", "gen_rucne"):
                    if c2.get(k) != cfg.get(k):
                        log("ev", f"Nastavení během nabíjení: {k} = {c2.get(k)}")
                        cfg[k] = c2.get(k)
                jine_cmd()
                rucne_cmd()
                fuel = "lpg" if str(cfg.get("gen_palivo") or "").lower().startswith(("lpg", "plyn")) else "benzin"
                gmax = cfg.get("gen_max_lpg_W" if fuel == "lpg" else "gen_max_benzin_W") or (1600 if fuel == "lpg" else 1800)
                budget = gmax - (cfg.get("gen_rezerva_W") or 0)
        except Exception as e:
            print("Nastavení – načtení během smyčky:", e)
        try:
            read_ecoflow_app((data.get("rivers") or []) + (data.get("ef_gens") or []), data, st, datetime.now(TZ), force=True)
        except Exception as e:
            print("Generátor – čtení EcoFlow:", e)
        try:                                           # 6.102: příjezd podle polohy i během dlouhého běhu
            geo_poll(data, st, datetime.now(TZ), topic, cfg)
        except Exception as e:
            print("Poloha telefonu:", e)
        pig_poll(data)
        go = step(int(time.time()))
        live_push(data)
        try:                                           # 6.224: podklady pro Raspberry (výkon River) hned, ne až na konci běhu
            pi_sched(data, st, datetime.now(TZ), topic, cfg, quiet=True)
        except Exception as e:
            print("Raspberry – rozvrh:", e)
    data["gen_cont"] = bool(gs.get("active"))

def pi_silence(st, data, cfg, topic):
    """6.456/6.457: z chaty nechodí data přes 20 min → upozornění; jela ze soláru a baterie u alarmu → „chata je bez proudu“."""
    inv_s = (data or {}).get("inverter") or {}
    if pi_source(cfg):
        # 6.460 (Petr 20. 12. 16:03: „tady funguje všechno normálně – je to dnes po několikáté“): čas měniče se neaktualizuje
        # s každým hlášením (16:00 hlášení, měnič 15:42) → plané poplachy. Spojení s chatou = nejnovější z: měnič, hlášení
        # Raspberry, měření regulátoru (cloud přes Wi‑Fi chaty); a Raspberry připojené k prostředníkovi právě teď = žije.
        rl_ = (data or {}).get("rl_st") or {}
        t_pi = max(inv_s.get("t") or 0, ((data or {}).get("pi") or {}).get("t") or 0, (data or {}).get("updated") or 0)
        rl_live_ = bool(rl_.get("pi")) and time.time() - (rl_.get("t") or 0) < 900
        fresh_ = bool(inv_s.get("t")) and time.time() - inv_s["t"] < 600
        if fresh_:                                     # 6.457: z čeho chata naposledy jela (dokud data chodila)
            st["src_last"] = "s" if inv_src(inv_s, cfg) == "s" else (st.get("rv_sup_last") or "r")
        # 6.461 (Petr 20. 12.: „prostě pokud není připojen k prostředníkovi a hotovo! Nic víc“): z chaty nechodí data = Raspberry
        # není připojené k prostředníkovi (stav z tohoto běhu). Žádná jiná podmínka.
        sil_ = rl_.get("pi") is False and time.time() - (rl_.get("t") or 0) < 900
        # 6.457 (Petr 20. 12.: „bez proudu, když chatu nenapájí nic“): jela ze soláru a solární baterie byla naposledy u alarmu
        # (měnič se vypíná) → chata je bez proudu; jinak „nechodí data“. Vybitou River hlásí check_river („bez proudu“ stupeň 3).
        a_soc_ = ocv_soc((cfg.get("baterie_kriticka_V") or 12.0) + 0.05)
        pct_ = (data.get("hq") or {}).get("pct")
        sol_dead_ = st.get("src_last") == "s" and pct_ is not None and pct_ <= a_soc_ + 2
        rv_dead_ = any(k_.startswith("rv_") and (e_.get("lvl") or 0) >= 3 for k_, e_ in (st.get("al") or {}).items())
        alarm(st, topic, "pi_ticho", sil_ and not rv_dead_,
              ("🔴 Přepni hned chatu na River – je bez proudu"
               if sol_dead_ else
               f"📡 Zkontroluj zásuvku 5 a proud – z chaty nechodí data od {datetime.fromtimestamp(t_pi, TZ):%H:%M}"),
              (f"Solární baterie je vybitá ({pct_} #) a měnič se nejspíš vypnul, takže nejede lednice ani Wi‑Fi. Z chaty nechodí data od {datetime.fromtimestamp(t_pi, TZ):%H:%M}." if sol_dead_ else
               "Ze zásuvky 5 jede router a Raspberry. Raspberry není připojené, takže nevím, co se v chatě děje. Bývá to vypnutá zásuvka, výpadek proudu nebo zaseklý router."), 5,
              "rotating_light,satellite", ok_title="✓ Data z chaty zase chodí", cat=1, lvl=3 if sol_dead_ else 1)


def sup_forget(st, data, cfg):
    """6.456: „River, ze které chata naposledy jela“ se zapomene, když chata jede ze soláru (jiná River ji přepíše v check_river)."""
    inv_s = (data or {}).get("inverter") or {}
    if st.get("rv_sup_last") and time.time() - (inv_s.get("t") or 0) < 1800 and inv_src(inv_s, cfg) == "s":
        print(f"River, ze které chata jela ({st['rv_sup_last']}): chata teď jede ze soláru → zapomenuto")
        st.pop("rv_sup_last", None)


def check_river(r, st, topic, cfg, data=None, rivers=None):
    """5.95: jedno upozornění na River (kategorie 1): River, ze které něco jede (velká = chata, malá = 12V světla),
    má river_vymenit_pod (15 %) a míň a nenabíjí se → „vyměň / přepoj“, opakuje se do přepojení / nabití / „Řeším“.
    Když přestane dodávat při ≤ 5 %, text se změní na „vypnula se“. Nabitá na 100 % → jen do souhrnu."""
    soc, k = r.get("soc"), "rv_" + str(r["sn"])[-6:]
    if soc is None or not r["online"]:
        # 5.180: River se vypne / přestane posílat data (offline) → dřív upozornění „přepoj chatu“ viselo navždy.
        # Zruší se, jen když je jisté, že chata jede odjinud: jiná velká River online dodává, nebo chata jede ze soláru.
        if k in (st.get("al") or {}) and (r.get("wh") or 768) >= 500:
            other = next((o for o in rivers or [] if o is not r and o.get("online") and (o.get("wh") or 768) >= 500
                          and (o.get("out_w") or 0) > 20 and (o.get("in_w") or 0) <= 20), None)
            inv_ = (data or {}).get("inverter") or {}
            solar = time.time() - inv_.get("t", 0) < 1800 and inv_src(inv_, cfg) == "s"
            if other or solar:
                alarm(st, topic, k, False, ok_title=f"✓ {r['name']}: chata už jede z {'River ' + other['name'] if other else 'soláru'}")
                return
        # 6.440 (Petr 19. 12.: ČERV se vybila na 5 %, chata bez proudu, vypadla Wi‑Fi – nepřišlo nic): River, ze které chata jela,
        # je offline s ≤ 5 % (poslední známé) a z chaty nic nechodí (Raspberry mlčí přes 10 min) → chata je bez proudu. Hlídač běží
        # v cloudu a EcoFlow čte z cloudu – zpráva odejde i bez Wi‑Fi na chatě.
        k6_ = str(r["sn"])[-6:]
        soc_l = soc if soc is not None else ((data or {}).get("rv_last") or {}).get(k6_, {}).get("soc")
        inv_ = (data or {}).get("inverter") or {}
        if (r.get("wh") or 768) >= 500 and (k in (st.get("al") or {}) or st.get("rv_sup_last") == k6_) \
                and soc_l is not None and soc_l <= 5 and ((data or {}).get("rl_st") or {}).get("pi") is False:
            # 6.463 (Petr 20. 12.: „když jede chata z River, měnič mlčí vždy“): z chaty nic nechodí = Raspberry není připojené
            # k prostředníkovi (jako pi_ticho, 6.461) – ne podle měniče
            to_, tn_ = nouze_kam(data or {}, cfg, k6_, soc_l)                    # 6.547: kam přepnout, říká jen nouze_kam (dřív vlastní výběr)
            alarm(st, topic, k, True, (f"🔴 Přepni hned chatu na {tn_} – je bez proudu" if to_ else "🔴 Pusť hned generátor a nabij River – chata je bez proudu"),
                  f"River {r['name']} se vybila: je offline s {fmt(soc_l)} % a z chaty nechodí žádná data (Raspberry mlčí od "
                  f"{datetime.fromtimestamp(inv_.get('t') or 0, TZ):%H:%M}) – chata je nejspíš bez 230 V (lednice, Wi‑Fi).",
                  5, "rotating_light,battery", lvl=3)
        return
    name = r["name"]
    io = f"{name}: {fmt(soc)} %, nabíjení {fmt(r.get('in_w'))} W, odběr {fmt(r.get('out_w'))} W"
    small = (r.get("wh") or 768) < 500
    lim = cfg["river_vymenit_pod"] if cfg["river_vymenit_pod"] is not None else 15
    out_w, in_w = r.get("out_w") or 0, r.get("in_w") or 0
    was = k in (st.get("al") or {})
    supplying = out_w > (2 if small else 20) and in_w <= 20
    # 6.440: „vybila se“ i bez předchozího upozornění, když chata naposledy jela právě z ní (st["rv_sup_last"])
    if supplying and not small:
        st["rv_sup_last"] = str(r["sn"])[-6:]       # jede z ní teď (6.456: jiná River / solár → přepíše / zapomene)
    died = (was or (not small and st.get("rv_sup_last") == str(r["sn"])[-6:])) and soc <= 5 and out_w <= 3 and in_w <= 20
    active = bool(cfg["river_vymenit"]) and in_w <= 20 and soc <= (lim + 5 if was else lim) and (supplying or died)
    if small:
        uM_ = vydrz_mala(data or {}, cfg, datetime.now(TZ), sm=r) if active else None      # 6.547: stejně jako plán a aplikace (dřív vlastní, do 2 %)
        until = datetime.fromtimestamp(uM_, TZ) if uM_ else None
        ut = f"{rel_day(until.timestamp(), datetime.now(TZ))} ~{until.strftime('%H:%M')}" if until else ""
        title = "🔴 Nabij nebo vyměň malou River – světla jsou bez proudu" if died else f"💡 Nabij nebo vyměň malou River – světla zhasnou {ut}"
        msg = f"Jede z ní 12V osvětlení. {io}."
    else:
        # 6.541: co dělat, když River dochází, radí jen centrum (plan_card – nouze); tady zůstává jen porucha „chata je bez proudu“
        to_, tn_ = nouze_kam(data or {}, cfg, str(r["sn"])[-6:], soc)
        title = f"🔴 Přepni hned chatu na {tn_} – je bez proudu" if to_ else "🔴 Pusť hned generátor a nabij River – chata je bez proudu"
        msg = f"River {name} se vybila. Pokud z ní jela chata, je teď bez 230 V a nejede lednice ani Wi‑Fi.\n{io}."
        active = died
        # 5.251: generátor právě startuje na nabíjení (povel do 15 min) → nehlásit, nabíjení se řeší
        # 6.35 (Petr: „píše, že se River vypnula, a já to už vyřešil“): vypnutá River, ale chata už jede z jiné River
        # nebo ze soláru → vyřešeno, upozornění se zruší (nabití hlídá plán nabíjení)
        if died:
            other_ = next((o for o in rivers or [] if o is not r and o.get("online") and (o.get("wh") or 768) >= 500
                           and (o.get("out_w") or 0) > 20 and (o.get("in_w") or 0) <= 20), None)
            inv_ = (data or {}).get("inverter") or {}
            if other_ or (time.time() - inv_.get("t", 0) < 1800 and inv_src(inv_, cfg) == "s"):
                alarm(st, topic, k, False, ok_title=f"✓ {name} vypnutá ({fmt(soc)} %), chata už jede z "
                      f"{'River ' + other_['name'] if other_ else 'soláru'} – {name} se nabije podle plánu")
                return
    # 7.33 (Petr 2. 1. 2027 v 5:39: „tohle když spím? světla zhasnou za 12 hod a priorita nejvyšší?“): malá jsou jen světla – ve spánku nic,
    # varování je obyčejný pokyn (priorita 3, jednou); teprve když světla opravdu nejedou a nespí, opakuje se
    alarm(st, topic, k, active, title, msg, 3 if small and not died else 5, "rotating_light,battery", lvl=(3 if died else 2) if not small else 0,   # 6.473: varování = stupeň 2
          cat=2 if small else 1, opak=died if small else None,
          ok_title=f"✓ {name}: {'nabíjí se' if in_w > 20 else 'už nedodává'} ({fmt(soc)} %)")
    # Nabitá při nabíjení → jen do souhrnu (konec nabíjení z generátoru hlásí řízení generátoru)
    charging = in_w > 20
    if cfg["river_nabita"]:
        if soc >= 100 and (charging or st.get(k + "_chg")) and not st.get(k + "_full"):
            digest(st, f"⛽ {name} nabitá na 100 %", io)
            st[k + "_full"] = True
        if soc < 95:
            st[k + "_full"] = False
    st[k + "_chg"] = charging


def sol_outlook(data, ts, cfg):
    """6.477 (Petr 21. 12.: „ano – ať dál radí, včetně řádku na superstránce“): výhled solární baterie pro aplikaci – jediné místo.
    q / c = odpověď na „přepnout na solár?“ (chata jede z River) z rad hlídače (stejná jako „Co teď udělat“); bez plánu záloha
    podle výhledu dne. covered = plán přepne na River dřív, než solár dojde (pak výhled není červený). lvl = barva výhledu, když
    chata jede ze soláru (ok / warn / bad, None = není co hlásit). night = do rána ze soláru vydrží (True / False / None)."""
    now = datetime.fromtimestamp(ts, TZ)
    hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    f = data.get("day_fc") or {}
    if not f or ts - (f.get("t") or 0) > 1800:
        return {}
    W = data.get("wplan") or {}
    wok = bool(W.get("ok")) and ts - (W.get("t") or 0) <= 1800
    out = {"t": int(ts)}
    on_river = f.get("src") == "river"
    if on_river:
        SV, SF = data.get("sol_save") or {}, data.get("sol_full") or {}
        SFf = SF and ts - (SF.get("t") or 0) <= 1800
        T_ = data.get("todo") or {}
        adv = [(x, i_ == 0) for i_, L_ in enumerate((T_.get("list") or [], T_.get("later") or [])) for x in L_
               if x.get("act") == "switch" and x.get("to") == "s"]
        if f.get("dep") and f["dep"] <= ts and f.get("ret_t") and f["ret_t"] > ts:
            out.update(q=f"jsi pryč – chata jede z River do návratu {hm(f['ret_t'])}, nic nepřepínáš", c="text2", k="jsi pryč")
        elif SV.get("dep") and SV["dep"] > ts and (not SV.get("from") or SV["from"] <= ts):
            out.update(q=f"ne – šetříme solár na {wd_cz(SV['dep'])} {hm(SV['dep'])}", c="text2")
        elif SFf and SF.get("chg"):
            out.update(q="nepřepínej – dnes dobíjení do plna (zdraví baterie)", c="accent", k="ℹ dnes dobíjení do plna")
        elif SFf and SF.get("offer"):
            out.update(q=f"ano · zpět při {SF.get('back')} #", c="good")
        elif wok:
            if adv:
                x, nw_ = adv[0]
                at_ = x.get("at")
                out.update(q=("ano – teď" if nw_ and (not at_ or at_ <= ts + 300) else
                              f"kdykoli do {hmd(at_, now)}" if str(x.get("txt", "")).startswith("kdykoli") and at_ else
                              f"v {hmd(at_, now)}" if at_ else "ano"), c="good")
            else:
                out.update(q="ne – plán jede z River", c="text2")
        else:                                            # bez plánu – záloha (dřív v aplikaci)
            out.update(q="ano" if f.get("ok") and f.get("night_ok") else f"do {hm(f['end'])}" if f.get("ok") else "ne",
                       c="good" if f.get("ok") else "text2")
        return out
    # chata jede ze soláru
    te_ = f.get("t_empty")
    g_ = next((x for x in (W.get("segs") or []) if x.get("src") != "s" and x.get("b", 0) > ts), None) if wok else None
    out["covered"] = bool(wok and f.get("ok") is False and te_ and g_ and g_["a"] <= te_)
    out["night"] = f.get("night_ok")
    lvl = None
    nfc = data.get("forecast") or {}
    if not out["covered"]:
        if nfc.get("until") and ts < nfc["until"]:
            lvl = ("bad" if f.get("end") and nfc["t_off"] < f["end"] else "warn") if nfc.get("t_off") else "warn" if nfc.get("t_crit") else "ok"
        else:
            lvl = "bad" if f.get("ok") is False else "warn" if f.get("night_ok") is False else "ok"
    out["lvl"] = lvl
    return out


def bat_advice(data):
    """6.481 (Petr 22. 12.: přepnul na solár podle rady „a hned mi na dlaždici bliká, ať omezím spotřebu – tak to je bordel“):
    „omez spotřebu“ u slábnoucí baterie (lvl warn) jen když podle plánu solár nevydrží (výhled soláru warn / bad). Když plán
    počítá se solárem (nebo přepne na River dřív, než dojde), rada se nedává – stav „Baterie slábne“ zůstává. Kritické stavy beze změny."""
    B, O = data.get("bat") or {}, data.get("sol_out") or {}
    if B.get("lvl") == "warn" and B.get("a") and O.get("lvl") not in ("warn", "bad"):
        B["a"] = ""
        print("Solární baterie: slábne, ale podle plánu solár vydrží → bez rady „omez spotřebu“")


def sol_floor_pct(cfg, away, producing):
    """6.476 (Petr 21. 12.: „kdykoli to jde, máme solár využívat (při výrobě – žádné nabíjení a vybíjení)“; „co kdybychom doma
    dali limit třeba 35 % – takový kompromis“): jediné místo pro spodní hranici soláru v plánu – pryč solar_pryc_pct (25 #, 6.75),
    doma když panely vyrábějí solar_doma_vyroba_pct (35 #), doma bez výroby baterie_setrna_pct (50 #, 5.209)."""
    # 6.482 (Petr 22. 12.: „v 6 h až do 9 h solár nemá žádné slunce – nepřepojil se solární panel, ale čistá baterie, a to je proti
    # pravidlům, nebo aspoň zdravému rozumu“; „souhlasím“): hranice pryč (25 #) jen když panely vyrábějí – bez výroby i pryč jako doma
    if not producing:
        return float(cfg.get("baterie_setrna_pct") or 50)
    if away:
        return float(cfg.get("solar_pryc_pct") or 25)
    return float(cfg.get("solar_doma_vyroba_pct") or 35)


def sol_run_ok(M, cfg, now, L0, t0, t1, away_fn):
    """6.482: vydrží chata ze soláru t0–t1 (Ah nad alarmem L0)? Po 10 min stejně jako hledání plánu: hranice podle sol_floor_pct
    (výroba: pryč 25 # / doma 35 #), bez výroby přes den šetrná (50 #), bez slunce plná − zítřejší přebytek (strict_floor).
    Pod hranicí se jen nesmí dál klesat. Pro odhad za plánem a plán nepřítomnosti – jedno pravidlo s hlavním plánem."""
    pc_ = lambda pct: max(0.0, (pct - M["alarm_soc"]) / 100 * M["cap"])
    floor_s = pc_(cfg.get("baterie_setrna_pct") or 50)
    dis = strict_floor(M, cfg, now, floor_s)[0]
    L, t, sc_ = L0, t0, {}
    while t < t1:
        pr = M["prod_ah"](t, 600)
        Lp, L = L, krok_sol(M, L, t, 600)
        if pr > 0:
            fl = pc_(sol_floor_pct(cfg, away_fn(t), True))
        else:
            d_ = datetime.fromtimestamp(t, TZ).date()
            if d_ not in sc_:
                sc_[d_] = sun_times(cfg["sirka"], cfg["delka"], d_)
            r_, z_ = sc_[d_]
            fl = floor_s if (r_ and z_ and r_.timestamp() <= t < z_.timestamp()) else dis
        if L < 0 or (L < fl and L < Lp):
            return False
        t += 600
    return True


def bat_state(bv, st, cfg, riv):
    """6.475 (Petr 21. 12.: „ano“ – rozhodování z jednoho místa): stav solární baterie podle napětí – jediné místo pro upozornění,
    aplikaci i hodinky. off = pod odpojeni_V (měnič vypíná), crit = pod baterie_kriticka_V (drží do …_reset_V), warn = pod
    baterie_slabne_V (drží do …_reset_V), ok. riv = chata jede z River → rada „přepni na River“ nedává.
    → {lvl, t (nadpis), m (vysvětlení), a (rada, může být prázdná), v}"""
    lim, reset = cfg.get("baterie_kriticka_V"), cfg.get("baterie_kriticka_reset_V")
    wv, wr, off_v = cfg.get("baterie_slabne_V"), cfg.get("baterie_slabne_reset_V"), cfg.get("odpojeni_V")
    prev = st.get("bat_lvl")
    crit = lim is not None and (bv < lim or (prev in ("crit", "off") and bv <= (reset or lim)))
    warn = bool(wv) and (bv < wv or (prev in ("warn", "crit", "off") and bv <= (wr or wv)))
    lvl = "off" if off_v and bv < off_v else "crit" if crit else "warn" if warn else "ok"
    st["bat_lvl"] = lvl
    v_ = fmt(bv, 2)
    if lvl in ("crit", "off") and riv:
        t_, m_, a_ = (f"⚠️ Zkontroluj, co vybíjí solární baterii – má {v_} V",
                      "Chata jede z River, a přesto je baterie slabá. Nejčastěji ji vybíjí měnič zapnutý naprázdno, nebo je poškozená.",
                      "zkontroluj, co ji vybíjí (měnič zapnutý naprázdno?)")
    elif lvl == "off":
        t_, m_, a_ = (f"🔌 Přepni hned chatu na River – solární baterie má jen {v_} V",
                      f"Pod {fmt(off_v, 2)} V měnič kvůli ochraně baterie vypíná 230 V a chata zůstane bez proudu.", "přepni chatu na River – měnič se vypíná")
    elif lvl == "crit":
        t_, m_, a_ = (f"🛑 Přepni hned chatu na River – solární baterie má jen {v_} V",
                      f"Pod {fmt(lim, 2)} V se baterie poškozuje. Když to hned nejde, odpoj aspoň, co nepotřebuješ.",
                      "přepni chatu na River (nebo odpoj, co nejde nutně)")
    elif lvl == "warn":
        t_, m_, a_ = (f"Solární baterie slábne ({v_} V)", f"Pod {fmt(wv, 2)} V.", "" if riv else "omez spotřebu – večer to může dojít")
    else:
        t_, m_, a_ = "", "", ""
    return {"lvl": lvl, "t": t_, "m": m_, "a": a_, "v": round(bv, 2)}


def check(v, st, now, topic, cfg, rise, set_, data_ref=None):
    data_ref = data_ref or {}
    bv, status = v["bat_v"], int(v["status"]) if v["status"] is not None else None
    pv = v["pv_w"]
    line = (f"Baterie {fmt(bv, 2)} V, {fmt(v['bat_soc'])} %, panely {fmt(pv)} W, "
            f"{STATUS.get(status, status)}, dnes {fmt(v['day_kwh'], 2)} kWh")
    print(now.isoformat(), line, f"(stáří dat {v['age_min']:.0f} min)" if v["age_min"] is not None else "")
    hm = lambda d: d.strftime("%H:%M")

    if os.environ.get("TEST") == "1":
        ntfy(topic, "🔔 Hlídač chaty – test", line, 3, "white_check_mark")

    # Regulátor offline – 5.95: kategorie 1 (alarm „reg“, stejný klíč používá i chyba čtení cloudu v main)
    stale = v["age_min"] is None or v["age_min"] > cfg["regulator_offline_min"]
    why = vv = since = ""
    if stale:
        inv = data_ref.get("inverter") or {}
        flip_ok = inv and now.timestamp() - inv.get("t", 0) < 1800
        last_t = data_ref.get("updated")
        since = f"od {rel_day(last_t, now)} {datetime.fromtimestamp(last_t, TZ).strftime('%H:%M')}" if last_t else ""
        why = (f"{gw_name(cfg)} data posílá." if flip_ok else f"Nechodí ani data z {gw_name(cfg, True)}.")
        vv = f"\nNapětí teď podle Victronu: {fmt(inv.get('v'), 2)} V." if flip_ok and inv.get("v") is not None else ""
    alarm(st, topic, "reg", stale, "📡 Vypni a zapni Wi‑Fi modul regulátoru, až budeš u něj",
          f"Regulátor mlčí {since} ({v['age_min'] or 0:.0f} min). Do té doby nevím, kolik solár vyrábí, a plán to jen odhaduje. {why}{vv}", 4, "warning",
          ok_title="✓ Regulátor zase posílá data", ok_msg=line, cat=2)      # 7.00: jednou (11× za sebou 29. 12.); 7.34: ve spánku ne
    st["stale"] = stale
    if stale or bv is None:
        if data_ref is not None:
            data_ref.pop("bat", None)                   # 6.475: stav baterie jen z čerstvých dat
        return

    # Float – 5.95: jen do souhrnu
    if cfg["nabito"] and status == 1 and not st.get("full_sent"):             # 7.26: bez ověřování druhým měřením (Petr 1. 1.)
        digest(st, "🔋 Solární baterie plně nabitá (Float)", line)
        st["full_sent"] = True
    if status != 1 and bv < 13.2:
        st["full_sent"] = False

    # Panely nevyrábí za denního světla – 5.95: kategorie 1. 5.107: jen když podle předpovědi počasí má svítit
    # (očekávaný výkon ≥ 150 W) a panely dávají pod 5 % z toho (nejméně 5 W) aspoň hodinu – při zatažení nic.
    if cfg["panely_nevyrabi"] and rise and pv is not None:
        m = timedelta(minutes=cfg["panely_rezerva_min"] or 0)
        daylight = rise + m <= now <= set_ - m
        full = status == 1 or bv >= 13.5  # plná baterie => regulátor sám omezí výkon
        g_ = ((data_ref or {}).get("wxh") or {}).get(now.strftime("%Y-%m-%dT%H:00"))
        exp_w = g_ * (cfg.get("panely_pocet") or 1) * (cfg.get("panel_Wp") or 400) / 1000 * 0.7 if g_ is not None else None
        low = daylight and not full and exp_w is not None and exp_w >= 150 and pv < max(5, exp_w * 0.05)
        if low:
            st.setdefault("pv_low_since", int(now.timestamp()))
        else:
            st.pop("pv_low_since", None)
        low_min = (now.timestamp() - st["pv_low_since"]) / 60 if st.get("pv_low_since") else 0
        alarm(st, topic, "pv", bool(st.get("pv_low_since")) and low_min >= 59,
              "🌥 Zkontroluj panely – sníh, stín a kabel",
              f"Už {low_min:.0f} min dávají jen {fmt(pv)} W, i když podle předpovědi má svítit a čekal bych asi {fmt(exp_w)} W. "
              f"Solární baterie se bez nich nedobije.\n{line}", 4, "warning",
              ok_title="✓ Panely zase vyrábí", ok_msg=line)

    # Solární baterie – 5.95: jedno upozornění podle napětí (baterie_kriticka_V, 12,0 V), drží do baterie_kriticka_reset_V
    riv = cabin_on_river(data_ref, cfg, now, st) if data_ref else False      # 5.43
    lim, reset = cfg["baterie_kriticka_V"], cfg["baterie_kriticka_reset_V"]
    bs_ = bat_state(bv, st, cfg, riv)                    # 6.475: jediné místo (upozornění, aplikace, hodinky)
    low = bs_["lvl"] in ("crit", "off")
    t_, m_ = bs_["t"], bs_["m"]
    if data_ref is not None:
        data_ref["bat"] = {k: bs_[k] for k in ("lvl", "t", "a", "v")}
    print(f"Solární baterie – stav pro aplikaci a hodinky: {bs_['lvl']}" + (f" ({bs_['a']})" if bs_["a"] else ""))
    alarm(st, topic, "bat_low", low, t_, m_ + "\n" + line, 5, "rotating_light,warning",
          ok_title=f"✓ Solární baterie zase nad {fmt(reset or lim, 2)} V", ok_msg=line)
    # 12,2 V (baterie_slabne_V) jen do souhrnu
    wv = cfg.get("baterie_slabne_V")
    if bs_["lvl"] == "warn" and not riv and not st.get("warn_sent"):
        digest(st, f"Solární baterie klesla pod {fmt(wv, 2)} V", line)
        st["warn_sent"] = True
    if bs_["lvl"] == "ok":
        st["warn_sent"] = False



if __name__ == "__main__":
    if os.environ.get("LIVE") == "1":          # 6.126: živý běh (workflow live.yml, spouští ho otevřený web)
        live_main()
    else:
        main()
