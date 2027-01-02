#!/usr/bin/env python3
"""Testy pravidel (6.455, Petr 20. 12.: „udělej to pro všechna pravidla, která máme, a každé otestuj“).

Každý test = jedno pravidlo z PRAVIDLA.md (text a zdroj v docstringu) na smyšlené situaci s pevnými čísly.
Spouští se před každou novou verzí (tools/bump.py) a na GitHubu při každém nahrání (workflow „Testy pravidel“).
Když některé pravidlo neprojde, nová verze se nevydá.

Spuštění: python3 tests/test_pravidla.py        (konec s chybou, když něco neprojde)
"""
import contextlib
import io
import os
import re
import sys
import time
import traceback
import types
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import hlidac as H  # noqa: E402

TZ = H.TZ
_ORIG = {k: getattr(H, k) for k in ("energy_model", "river_models", "away_list", "sleep_ivs", "asleep", "inv_src",
                                     "rivers_charging", "cur_source", "ntfy", "in_quiet", "digest", "eff_cap")}
TESTY = []


def _reset():
    for k, v in _ORIG.items():
        setattr(H, k, v)
    H.ntfy = lambda *a, **k: None          # testy nikdy nic neposílají
    H.digest = lambda *a, **k: None


def pravidlo(f):
    TESTY.append(f)
    return f


def d(h, m=0, den=17):
    return datetime(2026, 12, den, h, m, tzinfo=TZ)


# ---------------------------------------------------------------- simulace plánu
def plan(cas=d(11), sol=60, rv=(50, 50), cur="r", zdroj="AAA111", slunce=0.0, zatez_w=40.0, pryc=(), spani=None,
         nabiji=(), data_navic=None, cfg_navic=None, stav=None, karta=False, zatez_fn=None):
    """Spustí window_plan na smyšlených datech. slunce = výroba v A mezi 9–15 h. Vrací (data, výpis, kroky)."""
    _reset()
    ts = cas.timestamp()
    cap, alarm = 76.0, 23.0

    def prod(t, dt):
        h = datetime.fromtimestamp(t, TZ).hour
        return (slunce if 9 <= h < 15 else 0.0) * dt / 3600

    M = {"cap": cap, "alarm_soc": alarm, "idle_a": 0.15, "prod_ah": prod, "load_a": lambda t: (zatez_fn(t) if zatez_fn else zatez_w) / 12.2,
         "load_w": lambda t: zatez_fn(t) if zatez_fn else zatez_w, "ah_now": (sol - alarm) / 100 * cap, "room": (100 - sol) / 100 * cap}
    RVm = {"AAA111": {"name": "ČERV. VELKÁ ECFLW old", "soc": float(rv[0]), "cap": 900, "est": False, "per100": 863, "chg_w": 730},
           "BBB222": {"name": "ŽLUT VELKÁ  ECFLW new", "soc": float(rv[1]), "cap": 900, "est": False, "per100": 952, "chg_w": 817}}
    H.energy_model = lambda dd, c, n: M
    H.river_models = lambda dd, c, n: RVm
    H.away_list = lambda c, p, n, days=3: [(a, b, {}) for a, b in pryc]
    sp = spani if spani is not None else [(d(0, 0, cas.day + 1), d(9, 0, cas.day + 1))]
    H.sleep_ivs = lambda c, n: [(a.timestamp(), b.timestamp()) for a, b in sp]
    H.asleep = lambda c, n: any(a <= n < b for a, b in sp)
    H.inv_src = lambda inv, c: "s" if cur == "s" else "r"
    H.rivers_charging = lambda dd: [{"sn": k, "name": RVm[k]["name"], "soc": RVm[k]["soc"], "wh": 768, "in_w": RVm[k]["chg_w"]} for k in nabiji]
    H.cur_source = lambda dd, c, t: "s" if cur == "s" else zdroj
    cfg = {"sirka": 50.0, "delka": 14.4, "baterie_setrna_pct": 50, "solar_pryc_pct": 25, "river_rezerva_noc_pct": 15,
           "river_rezerva_pct": 5, "desulfator_W": 0, "den_do": "22:00"}
    cfg.update(cfg_navic or {})
    data = {"inverter": {"t": ts}, "river_sup": {"sn": zdroj}, "points": [], "rivers": [], "todo_x": [], "last_full": ts - 2 * 86400}
    data.update(data_navic or {})
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        st_ = stav if stav is not None else {}
        H.window_plan(data, st_, cas, "t", cfg)
        if karta:                                   # 6.468: i řetěz kroků (rady na přepnutí z plánu – jediné místo)
            H.plan_card(data, st_, cas, cfg, "t")
    return data, buf.getvalue(), data.get("wtl") or {}


def kroky(w):
    out, prev = [], None
    for t, c in zip(w.get("t") or [], w.get("src") or []):
        if c != prev:
            out.append((t, c))
            prev = c
    return out


def kroky_txt(w):
    return " → ".join(f"{datetime.fromtimestamp(t, TZ):%H:%M} {c}" for t, c in kroky(w))


def zdroj_v(w, t):
    T = w.get("t") or []
    i = max((k for k, tt in enumerate(T) if tt <= t.timestamp()), default=0)
    return w["src"][i]


def sol_v(w, t):
    T = w.get("t") or []
    i = max((k for k, tt in enumerate(T) if tt <= t.timestamp()), default=0)
    return w["sol"][i]


# ================================================================ C. volba zdroje
@pravidlo
def c_uspora_solar_pres_den():
    """C / pořadí 3 – úspora: doma přes den solár, dokud je nad šetrnou hranicí (50 #), i když je zataženo (Petr 19.–20. 12.)."""
    _, _, w = plan(cas=d(9, 23), sol=69, rv=(17, 65), slunce=0.0, pryc=[(d(17), d(20))])
    assert zdroj_v(w, d(9, 30)) == "s", f"v 9:30 má jet solár, plán: {kroky_txt(w)}"
    assert zdroj_v(w, d(12)) == "s", f"v 12:00 má jet solár, plán: {kroky_txt(w)}"


@pravidlo
def c_setrna_hranice_doma():
    """C / pořadí 3 – doma přes den solár jen do 50 #, pak River (Petr)."""
    _, _, w = plan(cas=d(9, 23), sol=69, rv=(60, 65), slunce=0.0)
    for t, c, s in zip(w["t"], w["src"], w["sol"]):
        tt = datetime.fromtimestamp(t, TZ)
        if c == "s" and tt.date() == d(9).date() and 9 <= tt.hour < 16:
            assert s >= 48.5, f"{tt:%H:%M} solár {s:.0f} # pod 50 #, plán: {kroky_txt(w)}"


@pravidlo
def c_uspora_pred_vyrovnanim():
    """Pořadí 3 před 4 (Petr 19. 12.): solár se kvůli vyrovnání River nevynechá."""
    _, _, w = plan(cas=d(9, 23), sol=69, rv=(17, 65), slunce=0.0, pryc=[(d(17), d(20))])
    assert w["src"][0] == "s", f"teď má jet solár (úspora), plán: {kroky_txt(w)}"


@pravidlo
def c_noc_z_river():
    """C: doma noc z River, když zítra nebude čím solár dobít (zima) (Petr)."""
    _, _, w = plan(cas=d(18), sol=60, rv=(70, 70), slunce=0.0)
    assert zdroj_v(w, d(23)) != "s", f"ve 23:00 nemá jet solár, plán: {kroky_txt(w)}"
    assert zdroj_v(w, d(3, 0, 18)) != "s", f"ve 3:00 nemá jet solár, plán: {kroky_txt(w)}"


@pravidlo
def c_pryc_solar_az_25():
    """C: pryč smí solár pod 50 #, nikdy pod 25 # (`solar_pryc_pct`) (Petr)."""
    _, _, w = plan(cas=d(9), sol=60, rv=(20, 20), slunce=0.0, pryc=[(d(9, 30), d(20))])
    assert min(w["sol"]) >= 23.5, f"solár klesl na {min(w['sol']):.0f} #, plán: {kroky_txt(w)}"


@pravidlo
def c_den_dobiti_bez_solaru():
    """C: v den dobití do plna plán doma přes den solár nebere (Petr 19. 12.)."""
    _, _, w = plan(cas=d(9, 0), sol=80, rv=(70, 70), slunce=4.0, data_navic={"fullplan": {"cur": 1}, "last_full": d(9).timestamp() - 8 * 86400})
    for t, c in zip(w["t"], w["src"]):
        tt = datetime.fromtimestamp(t, TZ)
        if tt.date() == d(9).date() and 9 <= tt.hour < 15:
            assert c != "s", f"v {tt:%H:%M} jede solár v den dobití, plán: {kroky_txt(w)}"


@pravidlo
def c_posledni_hodina_pred_odjezdem():
    """C: poslední hodinu před odjezdem smí solár doma i pod hranicí, když běží dál do odjezdu (Petr 17. 12.) – jen při výrobě (6.482)."""
    # 6.482 (Petr 22. 12.): bez výroby (dřív test v 6:13 bez slunce) to neplatí – proto v poledne, doma při výrobě hranice 35 #
    _, _, w = plan(cas=d(12, 13), sol=33, rv=(34, 51), cur="s", slunce=1.0, pryc=[(d(12, 24), d(14))], spani=[])
    assert w["src"][0] == "s", f"ve 12:13 před odjezdem 12:24 má zůstat solár, plán: {kroky_txt(w)}"
    _, _, w = plan(cas=d(12, 13), sol=33, rv=(34, 51), cur="s", slunce=1.0, spani=[])
    assert w["src"][0] != "s", f"bez odjezdu pod 35 # solár nemá jet, plán: {kroky_txt(w)}"


@pravidlo
def c_vyrovnani_river():
    """Pořadí 4 (Petr 19. 12.): doma obě River k začátku nabíjení podobně (do 15 %), když to nejde na úkor soláru."""
    _, _, w = plan(cas=d(11), sol=40, rv=(60, 32), slunce=0.0, zatez_w=60.0)
    g, rv = w.get("g") or [], w.get("rv") or {}
    i = next((k for k, x in enumerate(g) if x), None)
    assert i, f"plán nenabíjí, plán: {kroky_txt(w)}"
    a, b = rv["AAA111"][i - 1], rv["BBB222"][i - 1]
    assert abs(a - b) <= 15, f"při nabíjení ČERV {a:.0f} %, ŽLUT {b:.0f} %, plán: {kroky_txt(w)}"


@pravidlo
def c_nic_nedojde_pres_noc():
    """Pořadí 1 – bezpečnost: přes spaní nedojde žádná River pod 5 % a solár pod alarm (Petr)."""
    _, _, w = plan(cas=d(20), sol=55, rv=(30, 60), slunce=0.0)
    T = w["t"]
    for k, t in enumerate(T):
        tt = datetime.fromtimestamp(t, TZ)
        if tt.hour < 9 and tt.date() == d(0, 0, 18).date():
            src = w["src"][k]
            if src != "s":
                assert w["rv"][src][k] >= 4.5, f"{tt:%H:%M} River {src} {w['rv'][src][k]:.0f} %, plán: {kroky_txt(w)}"
            assert w["sol"][k] >= 22, f"{tt:%H:%M} solár {w['sol'][k]:.0f} #"


# ================================================================ D. nabíjení z generátoru
@pravidlo
def d_generator_jen_6_22():
    """D: generátor jen 6:00–22:00 (Petr)."""
    _, _, w = plan(cas=d(15), sol=30, rv=(10, 12), slunce=0.0, zatez_w=60.0)
    for t, g in zip(w["t"], w.get("g") or []):
        if g:
            h = datetime.fromtimestamp(t, TZ).hour
            assert 6 <= h < 22, f"nabíjení v {datetime.fromtimestamp(t, TZ):%H:%M}"


@pravidlo
def d_generator_nabiji_obe():
    """D / 6.244, 6.430: generátor nabíjí obě River (pod 95 %), i když zrovna jen jedna nabíjí (Petr 18. 12.)."""
    _, _, w = plan(cas=d(18), sol=30, rv=(34, 29), slunce=0.0, zatez_w=60.0, nabiji=("BBB222",))
    g = [x for x in (w.get("g") or []) if x]
    assert g and all("AAA111" in x and "BBB222" in x for x in g[:3]), f"nabíjení: {g[:3]}"


@pravidlo
def d_nabit_do_plna_v_jednom_behu():
    """D (Petr 20. 12.): River se nabíjí pokud možno do plna v jednom běhu – „nejpozději v …“ musí stihnout totéž co začátek hned
    (dřív „nejpozději 21:40“ při ČERV 7 % → do 22:00 jen 35 %, zbytek až zítra)."""
    data, _, w = plan(cas=d(15, 33), sol=66, rv=(7, 62), slunce=0.0, zatez_w=55.0, pryc=[(d(17), d(20))])
    rad = [x["txt"] for x in data["todo_x"] if x.get("act") == "charge"]   # 6.506: „nejpozději v … pusť generátor a nabij …“
    assert rad, "žádná rada nabij"
    m = re.search(r"(\d{1,2}):(\d{2})", rad[0])
    # 6.482: pryč 17–20 bez výroby jede z River (dřív ze soláru) → nabíjí se víc; začátek ve 21:00 do 22:00 ještě stihne do plna
    g, T = w.get("g") or [], w["t"]
    i = [k for k, x in enumerate(g) if x and datetime.fromtimestamp(T[k], TZ).day == 17]
    if "dokud nebude první" in rad[0]:
        # 6.515 (pravidlo 24. 12. „nabíjet obě, dokud se nabíjejí obě“, když je to stejně bezpečné): konec při první plné River,
        # začátek tak, aby se do 22:00 stihlo totéž
        assert m and int(m.group(1)) * 60 + int(m.group(2)) <= 21 * 60 + 30, rad[0]
        j = i[-1] + 1
        assert i and max(w["rv"]["AAA111"][j], w["rv"]["BBB222"][j]) >= 98.5, (w["rv"]["AAA111"][j], w["rv"]["BBB222"][j])
    else:
        assert m and int(m.group(1)) * 60 + int(m.group(2)) <= 21 * 60, rad[0]
        assert i and w["rv"]["AAA111"][i[-1]] >= 90, f"ČERV po nabíjení {w['rv']['AAA111'][i[-1]] if i else None} %"


@pravidlo
def d_rozpocet_generatoru():
    """D (Petr 20. 12.): plán počítá výkon pro River z generátoru: strop − rezerva − jiný spotřebič (z aplikace) − malá River; každá ≤ 870 W."""
    r = H.gen_rates({"gen_palivo": "benzin", "gen_max_benzin_W": 1800}, {}, {}, {"A": 800, "B": 800})
    assert abs(r["A"] - 870) < 1 and abs(r["B"] - 870) < 1, r
    st = {"gen_ctl": {"jine": 50}}
    data = {"rivers": [{"sn": "SMALL1", "wh": 256, "soc": 40, "online": True}], "sm_need": {"need": True}}   # 6.481: jen když ji plán potřebuje
    r = H.gen_rates({"gen_palivo": "benzin", "gen_max_benzin_W": 1800}, st, data, {"A": 800, "B": 800})
    assert abs(r["A"] + r["B"] - (1800 - 50 - 200)) <= 10, r          # 6.479: po 10 W jako Raspberry (rozdel_vykon)


@pravidlo
def d_do_plna_v_jednom_behu():
    """D (Petr 21. 12.: „co se vyrovnává? … ještě se nabíjet může, tak proč ne do plna?“ – „dobře“): výjimka „večer část, příště obě“
    zrušena – když generátor běží, nabíjí se do plna v jednom běhu; žádná rada „vypni generátor“ dřív kvůli vyrovnání."""
    for z in (40.0, 55.0):
        data, out, w = plan(cas=d(15, 33), sol=66, rv=(7, 62), slunce=0.0, zatez_w=z, pryc=[(d(17), d(20))])
        assert not [x for x in data["todo_x"] if "vypni generátor" in x["txt"]], [x["txt"] for x in data["todo_x"]]
        assert "večer část" not in out, out[-300:]


# ================================================================ dobití do plna (zdraví baterie)
def _fcp(now, last, kwh, st=None, soc=80):
    _reset()
    H.eff_cap = lambda dd, c: 76
    H.digest = lambda *a, **k: None
    rows = [{"d": (now.date() + timedelta(days=i)).isoformat(), "kwh": k, "m": 80} for i, k in enumerate(kwh)]
    data = {"last_full": last.timestamp(), "wxo": {"ol": {"days": rows}}, "days": {}, "soc_est": soc}
    st = st if st is not None else {}
    with contextlib.redirect_stdout(io.StringIO()):
        H.full_charge_plan(data, st, now, "t", {"sirka": 50, "delka": 14})
    return data["fullplan"], st


@pravidlo
def z_dobiti_az_od_7_dne():
    """C: dobití do plna se plánuje od 7. dne bez Float (Petr 19. 12.)."""
    fp, _ = _fcp(d(10), d(10) - timedelta(days=5), [0.5] * 8)
    assert fp is None, f"po 5 dnech už plán dobití: {fp}"


@pravidlo
def z_dobiti_co_nejpozdeji():
    """C: nejpozdější začátek, při kterém se podle předpovědi dobije do 14. dne (Petr 19. 12.)."""
    last = d(10, 55, 11)
    fp, _ = _fcp(d(10, 5, 19), last, [0.3, 0.4, 0.5, 0.6, 0.5, 0.4, 0.6, 0.5])
    dl = datetime.fromisoformat(fp["deadline"]).date()
    st = datetime.fromisoformat(fp["start"]).date()
    assert dl == (last + timedelta(days=14)).date(), fp
    assert st > d(10, 0, 19).date() and fp["cur"] is None, f"dnes nemá být den dobití: {fp}"


@pravidlo
def z_dobiti_nezmizi_v_9():
    """C: den dobití, který začal, trvá do Float – v 9:00 nezmizí (Petr 19. 12.)."""
    last = d(10, 55, 11)
    _, st = _fcp(d(20, 0, 24), last, [0.5] * 8)
    fp, _ = _fcp(d(10, 0, 25), last, [0.5] * 8, st=st, soc=None)
    assert fp and fp.get("cur") == 1, f"den dobití po 9:00 zmizel: {fp}"


# ================================================================ upozornění
def _river_alarmy(seq, pi_mlci=False, prio=None):
    _reset()
    sent = []
    H.ntfy = lambda topic, title, msg="", pr=3, *a, **k: (sent.append(title), prio is not None and prio.append(pr))
    H.in_quiet = lambda *a, **k: False
    H.digest = lambda *a, **k: None
    cfg = {"river_vymenit_pod": 15, "river_vymenit": True, "river_nabita": False}
    st = {}
    oth = {"sn": "BBB222", "name": "ŽLUT", "wh": 1024, "soc": 75, "online": True, "out_w": 0, "in_w": 0}
    for it in seq:
        soc, out, on = it[:3]
        u_min = it[3] if len(it) > 3 else None                  # za kolik min River dojde (výdrž z hlídače)
        ch = it[4] if len(it) > 4 else []                        # řetěz kroků plánu (min od teď, na co)
        r = {"sn": "AAA111", "name": "ČERV", "wh": 1024, "soc": soc, "online": on, "out_w": out, "in_w": 0}
        dd = {"inverter": {"t": time.time() - 3600}, "rl_st": {"pi": not pi_mlci, "t": time.time()}}   # měnič při River mlčí vždy
        if u_min is not None:
            dd["river_sup"] = {"sn": "AAA111", "name": "ČERV", "until": time.time() + u_min * 60}
        if ch:
            dd["wplan"] = {"chain": [{"a": time.time() + m * 60, "d": time.time() + m * 60, "to": to} for m, to in ch]}
        with contextlib.redirect_stdout(io.StringIO()):
            H.check_river(r, st, "t", cfg, dd, [r, oth])
    return sent


@pravidlo
def u_river_stupne():
    """Upozornění (Petr 21. 12.: „na 15 % info a 30 min už varování“; „ano“ – varování ne, když plán už radí přepnout): vybitá
    River → „chata je bez proudu“; že dochází, hlásí jen centrum (6.541)."""
    pr = []
    s = _river_alarmy([(12, 40, True, 180), (11, 40, True, 150), (6, 40, True, 25), (5, 0, False)], pi_mlci=True, prio=pr)
    assert len(s) == 1 and "bez proudu" in s[0], s            # 6.541: docházení hlásí centrum (nouze), tady jen porucha
    assert not _river_alarmy([(5, 40, True, 120)])


@pravidlo
def a_vyhled_solaru_z_hlidace():
    """Aplikace (Petr 21. 12.: „ano – ale ať dál radí, včetně řádku na superstránce“): odpověď „přepnout na solár?“ a barvu výhledu
    solární baterie (i „plán přepne na River včas“) počítá hlídač (sol_outlook) z jeho rad a plánu; aplikace jen ukáže."""
    t0 = d(12).timestamp()
    fc = {"t": t0, "src": "river", "ok": True, "night_ok": True, "end": t0 + 9 * 3600, "t_empty": None}
    def q(**k):
        data = {"day_fc": dict(fc, **k.pop("fc", {})), "todo": {"t": t0, "list": k.pop("now_", []), "later": k.pop("later", [])}}
        data.update(k)
        return H.sol_outlook(data, t0, {})
    r = q(wplan={"ok": True, "t": t0, "segs": [{"a": t0, "b": t0 + 3600, "src": "BBB222"}]},
          later=[{"act": "switch", "to": "s", "at": int(d(15).timestamp()), "txt": "v 15:00 přepni na solár – …"}])
    assert "15:00" in r["q"], r
    r = q(wplan={"ok": True, "t": t0, "segs": []}, later=[{"act": "switch", "to": "s", "at": int(d(0, 0, 22).timestamp()), "txt": "kdykoli do 00:00 přepni na solár – …"}])
    assert r["q"].startswith("kdykoli do") and "00:00" in r["q"], r
    r = q(wplan={"ok": True, "t": t0, "segs": [{"a": t0, "b": t0 + 3600, "src": "BBB222"}]})
    assert r["q"].startswith("ne"), r
    r = q(sol_save={"dep": t0 + 86400, "from": t0 - 60})
    assert "šetříme" in r["q"], r
    assert q()["q"].startswith("ano"), q()                         # bez plánu – záloha v hlídači (dřív v aplikaci)
    r = q(fc={"src": "solar", "ok": False, "t_empty": t0 + 5 * 3600},
          wplan={"ok": True, "t": t0, "segs": [{"a": t0 + 3600, "b": t0 + 9 * 3600, "src": "BBB222"}]})
    assert r["covered"] and r["lvl"] != "bad", r
    r = q(fc={"src": "solar", "ok": False, "t_empty": t0 + 5 * 3600}, wplan={"ok": True, "t": t0, "segs": []})
    assert not r["covered"] and r["lvl"] == "bad", r
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    df = web[web.index("function dayFcRow"):web.index("const fcEmptyT")]
    assert "f.ok && f.night_ok" not in df and "WPl.segs" not in df, "aplikace si „přepnout na solár?“ skládá sama"
    assert "function planCovers" not in web and "function batOutlook" not in web, "aplikace si výhled vyhodnocuje sama"
    assert "F.t50_pod" in web and "po skončení výroby" in web, "„pod 50 # od … (po skončení výroby)“ (Petr 21. 12.: ať to odpovídá realitě)"


@pravidlo
def a_stav_baterie_z_hlidace():
    """Aplikace (Petr 21. 12.: „ano“ – rozhodování z jednoho místa): stav solární baterie podle napětí počítá jen hlídač
    (bat_state) – kritická pod 12,0 V a drží do 12,2 V, slábne pod 12,2 V a drží do 12,5 V, měnič odpojuje pod odpojeni_V;
    když chata jede z River, rada „přepni na River“ nedává. Aplikace (stav baterie, hlavní stránka) a hodinky jen převezmou."""
    cfg = {"baterie_kriticka_V": 12.0, "baterie_kriticka_reset_V": 12.2, "baterie_slabne_V": 12.2, "baterie_slabne_reset_V": 12.5, "odpojeni_V": 11.6}
    st = {}
    assert H.bat_state(12.6, st, cfg, False)["lvl"] == "ok"
    assert H.bat_state(12.1, st, cfg, False)["lvl"] == "warn"
    assert H.bat_state(12.3, st, cfg, False)["lvl"] == "warn"          # drží do 12,5 V
    assert H.bat_state(12.6, st, cfg, False)["lvl"] == "ok"
    x = H.bat_state(11.9, st, cfg, False)
    assert x["lvl"] == "crit" and "River" in x["a"], x
    assert H.bat_state(12.1, st, cfg, False)["lvl"] == "crit"          # drží do 12,2 V
    assert H.bat_state(11.5, st, cfg, False)["lvl"] == "off"
    y = H.bat_state(11.9, {}, cfg, True)
    assert "přepni" not in y["a"].lower(), y                             # chata už jede z River
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    for fn in ("function batState", "function batAcute"):
        b_ = web[web.index(fn):web.index("\n}", web.index(fn))]
        assert "CRIT_V)" not in b_ and "WARN_V)" not in b_ and "OFF_V)" not in b_, f"{fn} si napětí vyhodnocuje sama"
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    wp = src[src.index("def watch_publish"):src.index("def watch_publish") + 1500]
    assert "bat_state(" in wp, "hodinky si napětí vyhodnocují samy"


@pravidlo
def a_dlazdice_river_z_hlidace():
    """Aplikace (Petr 21. 12.: „všechna rozhodování mají jít z jednoho místa“; barvy „sedí“): barvu napájecí River a „vydrží do rána“
    počítá hlídač – 🔴 dojde do 30 min / bez proudu, 🟠 ≤ 15 % nebo do rána nevydrží, 🟢 jinak. Aplikace nic nedopočítává
    a vlastní rady („Přepoj chatu na druhou River…“, „Vyměň / nabij River“) nemá."""
    cfg, n_ = {"river_vymenit_pod": 15}, datetime.now(TZ).timestamp()
    rs = {"sn": "AAA111", "soc": 40, "until": n_ + 20000, "t_m": n_ + 10000}
    assert H.rv_lvl(rs, {}, cfg) == ("ok", True)
    assert H.rv_lvl(dict(rs, soc=14), {}, cfg) == ("warn", True)
    assert H.rv_lvl(dict(rs, until=n_ + 9000), {}, cfg) == ("warn", False)
    assert H.rv_lvl(dict(rs, until=n_ + 1200), {}, cfg)[0] == "bad"
    assert H.rv_lvl(dict(rs, t_m=None), {}, cfg) == ("ok", None)
    assert H.rv_lvl(rs, {"al": {"rv_AAA111": {"lvl": 2}}}, cfg)[0] == "bad"
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    rm = web[web.index("function riverMorning"):web.index("function rvNight")]
    assert "pph" not in rm and "86400" not in rm, "aplikace si „do rána“ dopočítává sama"
    tr = web[web.index("function tileRiver"):web.index("function genSummary")]
    assert "Přepoj chatu na druhou River" not in tr and "Vyměň / nabij River" not in tr and "river_vymenit_pod" not in tr, "vlastní rada / práh v dlaždici"


@pravidlo
def u_bez_proudu_jen_kdyz_chata_mlci():
    """Upozornění (Petr 20. 12.): „chata je bez proudu“ u River jen když Raspberry není připojené k prostředníkovi – ne podle měniče
    (při jízdě z River mlčí vždy)."""
    s = _river_alarmy([(12, 40, True), (5, 0, False)], pi_mlci=False)
    assert not any("bez proudu" in x for x in s), s


@pravidlo
def u_bez_proudu_ne_kdyz_chata_na_solaru():
    """Upozornění (Petr 20. 12.): „chata je bez proudu“ ne, když chata jede ze soláru – vybitá River, ze které jela včera, nevadí."""
    _reset()
    sent = []
    H.ntfy = lambda topic, title, *a, **k: sent.append(title)
    H.in_quiet = lambda *a, **k: False
    H.inv_src = lambda inv, c: "s"
    st = {"rv_sup_last": "AAA111"}
    data = {"inverter": {"t": time.time() - 13 * 60}, "rl_st": {"pi": False, "t": time.time()}}
    r = {"sn": "AAA111", "name": "ČERV", "wh": 1024, "soc": 4, "online": False, "out_w": 0, "in_w": 0}
    with contextlib.redirect_stdout(io.StringIO()):
        H.sup_forget(st, data, {})
        H.check_river(r, st, "t", {"river_vymenit_pod": 15, "river_vymenit": True}, data, [r])
    assert not any("bez proudu" in x for x in sent), sent


@pravidlo
def x_zasuvka_5_se_neridi():
    """6.456 (Petr 20. 12.): zásuvku 5 (router + Raspberry) hlídač Raspberry nikdy neposílá k vypínání."""
    src = open(os.path.join(ROOT, "hlidac.py")).read()
    m = re.search(r'S\["rc"\] = \{"ip": ([^,]+),', src)
    assert m and m.group(1).strip() == '""', m and m.group(1)


def _ticho(src_last_s, pct, pripojeno):
    _reset()
    sent = []
    H.ntfy = lambda topic, title, *a, **k: sent.append(title)
    H.in_quiet = lambda *a, **k: False
    H.pi_source = lambda c: True
    H.inv_src = lambda inv, c: "s" if src_last_s else "r"
    st = {}
    with contextlib.redirect_stdout(io.StringIO()):
        H.pi_silence(st, {"inverter": {"t": time.time() - 60}, "hq": {"pct": pct}, "rl_st": {"pi": True, "t": time.time()}}, {}, "t")
        H.pi_silence(st, {"inverter": {"t": time.time() - 60}, "hq": {"pct": pct}, "rl_st": {"pi": pripojeno, "t": time.time()}}, {}, "t")
    H.pi_source = _PI_SRC
    return sent


_PI_SRC = H.pi_source


@pravidlo
def u_bez_proudu_solar_vybity():
    """Upozornění (Petr 20. 12.): „bez proudu“ = chatu nenapájí nic – i když jela ze soláru a solární baterie je u alarmu."""
    s = _ticho(True, 21, False)
    assert s and "bez proudu" in s[-1], s


@pravidlo
def u_ticho_z_chaty():
    """Upozornění (Petr 20. 12.): „z chaty nechodí data“ = Raspberry není připojené k prostředníkovi – nic víc."""
    assert _ticho(True, 70, False) and "nechodí data" in _ticho(True, 70, False)[-1]
    assert not _ticho(True, 70, True)


@pravidlo
def u_ticho_jen_kdyz_opravdu_nic():
    """Upozornění (Petr 20. 12. 16:16): stará data měniče, hlášení ani regulátor nerozhodují – když je Raspberry připojené, žádné upozornění."""
    _reset()
    sent = []
    H.ntfy = lambda topic, title, *a, **k: sent.append(title)
    H.in_quiet = lambda *a, **k: False
    H.pi_source = lambda c: True
    H.inv_src = lambda inv, c: "s"
    now = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        H.pi_silence({}, {"inverter": {"t": now - 90 * 60}, "pi": {"t": now - 90 * 60}, "rl_st": {"pi": True, "t": now - 60}, "hq": {"pct": 31}}, {}, "t")
        H.pi_silence({}, {"inverter": {"t": now - 25 * 60}, "pi": {"t": now - 25 * 60}, "rl_st": {"pi": True, "t": now - 60}, "hq": {"pct": 31}}, {}, "t")
    H.pi_source = _PI_SRC
    assert not sent, sent


@pravidlo
def u_upozorneni_30_min_a_jednou():
    """Upozornění (Petr 16. 12. a 21. 12.: „já tohle nechci dopředu!“): i rada s vlastním textem upozornění – přijde 30 min před
    termínem (bez termínu hned) a jen jednou, ne při každém běhu. 21. 12. „⛽ Vypni generátor“ (termín 21:40) chodilo od 11:00 každých 10 min."""
    _reset()
    sent = []
    H.ntfy = lambda topic, title, *a, **k: sent.append(title)
    H.in_quiet = lambda *a, **k: False
    st = {}

    def beh(cas):
        data = {"wplan": {}, "todo_x": []}
        H.todo_add(data, 7, "v 21:40 vypni generátor – ČERV ~80 %, ŽLUT ~77 %", "warn", "gen", at=int(d(21, 40).timestamp()), cat=1,
                   nt={"ico": "⛽", "prio": 4})
        with contextlib.redirect_stdout(io.StringIO()):
            H.build_todo(data, st, cas, {}, "t")
    beh(d(11, 24))
    beh(d(11, 34))
    assert not sent, f"poslané dopředu: {sent}"
    beh(d(21, 10))
    beh(d(21, 20))
    assert len(sent) == 1, f"čekám 1 upozornění ve 21:10, poslané: {sent}"
    assert "21:40 vypni generátor" in sent[0], sent            # 6.542: text zprávy = rada


@pravidlo
def u_zprava_je_rada():
    """6.542 (Petr 28. 12.: „jedno rozhodovací centrum“): zpráva k radě nemá vlastní text ani vlastní výpočet – je to rada z aplikace. Druhý
    výpočet „čím pojede, až budu pryč“ (away_plan), „můžeš jet“ a zpráva 70 min před odjezdem neexistují."""
    import re as _r
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    for f in ("def away_plan", "def dep_confirm", "def river_charge_hint", "Můžeš jet", "ADVICE_ALARMS"):
        assert f not in src, f
    assert not _r.findall(r'nt(?:_?\w*)?\s*=\s*\{"title"', src), "rada s vlastním textem zprávy"
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "away_plan" not in web


@pravidlo
def u_ticho_je_v_aplikaci():
    """Aplikace (Petr 20. 12.: „tohle info vůbec není v app“): upozornění „z chaty nechodí data / bez proudu“ je i v radách aplikace."""
    _reset()
    data = {"todo_x": [], "wplan": {}}
    st = {"al": {"pi_ticho": {"t0": time.time(), "title": "📡 Z chaty nechodí data od 15:42 – zkontroluj zásuvku 5", "lvl": 1}}}
    with contextlib.redirect_stdout(io.StringIO()):
        H.build_todo(data, st, d(16), {}, "t")
    txt = [x["txt"] if isinstance(x, dict) else str(x) for x in (data.get("todo") or {}).get("list") or []]
    assert any("nechodí data" in x for x in txt), txt


@pravidlo
def x_animace_spotreba_a_z_baterie():
    """6.457 (Petr 20. 12.: animace 80 W, spotřeba 65 W): šipka baterie → chata ukazuje spotřebu chaty i odběr z baterie."""
    w = open(os.path.join(ROOT, "web", "index.html")).read()
    assert "chata ${nf(f.ac)} W · z baterie ${nf(f.w)} W" in w


def _nouze(src, minut, nabiji=(), rv=(8, 60), sol=60, chain=(), plan_min=None, spi=()):
    _reset()
    H.cur_source = lambda dd, c, t: src
    H.rivers_charging = lambda dd: [{"sn": k} for k in nabiji]
    now = d(15); ts = now.timestamp(); te = int(ts + minut * 60)
    data = {"rv_run": {"AAA111": te}, "day_fc": {"t_empty": te}, "hq": {"pct": sol}, "todo_x": [],
            "rivers": [{"sn": "AAA111", "name": "ČERV. VELKÁ ECFLW old", "soc": rv[0]}, {"sn": "BBB222", "name": "ŽLUT VELKÁ  ECFLW new", "soc": rv[1]}]}
    W = {}                                                    # plan_min = kdy zdroj dojde podle plánu (None = plán není, "ne" = nedojde)
    if plan_min is not None:
        T_ = [ts + 600 * i for i in range(144)]
        lv = [3 if plan_min != "ne" and x >= ts + plan_min * 60 else 60 for x in T_]
        W = {"t": T_, "src": [src] * 144, "sol": lv, "rv": {"AAA111": lv}, "g": [None] * 144}
    with contextlib.redirect_stdout(io.StringIO()):
        H.nouze(data, dict(H.DEFAULTS), now, [dict(d=ts + m * 60, a=ts + m * 60, to=k) for m, k in chain],
                [(ts + a * 60, ts + b * 60) for a, b in spi], W)
    return [(x["txt"], x["lvl"], x["to"]) for x in data["todo_x"]]


@pravidlo
def r_nouze_v_centru():
    """6.541 (Petr 28. 12.: „jedno rozhodovací centrum a to řídilo všechno“): že zdroj za ≤ 30 min dojde a plán ho nevystřídá, řekne centrum
    jednou naléhavou radou; nabíjená River, plánované přepnutí ani dostatek času nic nehlásí. Staré kontroly přepnutí neexistují."""
    r = _nouze("AAA111", 20)
    assert len(r) == 1 and "ŽLUT teď" in r[0][0] and "dojde asi v" in r[0][0] and r[0][1:] == ("crit", "BBB222"), r
    assert not _nouze("AAA111", 45)
    assert not _nouze("AAA111", 20, nabiji=["AAA111"])
    assert not _nouze("AAA111", 20, chain=[(10, "BBB222")])
    assert _nouze("AAA111", 20, rv=(8, 10))[0][2] == "s", _nouze("AAA111", 20, rv=(8, 10))
    assert "generátor" in _nouze("AAA111", 20, rv=(8, 10), sol=30)[0][0]
    assert "River ŽLUT" in _nouze("s", 20)[0][0] and "solární baterie dojde" in _nouze("s", 20)[0][0]
    assert "pod hranicí alarmu" in _nouze("s", 300, sol=5)[0][0]
    r = _nouze("AAA111", 200, spi=[(120, 600)])                # bez plánu: dojde ve spaní → přepnout před ním
    assert len(r) == 1 and r[0][0].startswith("kdykoli do 17:00") and r[0][1] == "warn", r
    for z in ("AAA111", "s"):                                  # 6.543: když plán je, rozhoduje jeho průběh, ne odhad výdrže
        assert not _nouze(z, 20, plan_min="ne"), z
        assert not _nouze(z, 20, plan_min=200, spi=[(120, 600)]), z
        assert len(_nouze(z, 300, plan_min=20)) == 1, z
    assert "pod hranicí alarmu" in _nouze("s", 300, sol=5, plan_min="ne")[0][0]
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    for f in ("def eve_plan", "def urgent_river", "def predict_empty", "def kroky_pozadi", "plan_ok_ and on_river"):
        assert f not in src, f


# ================================================================ rady
def _todo(rady, now=d(10)):
    _reset()
    data = {"todo_x": [], "wplan": {}}
    for r in rady:
        H.todo_add(data, r.get("p", 5), r["txt"], r.get("lvl", "warn"), r.get("tile", "rv"), at=r.get("at"), to=r.get("to"),
                   cat=r.get("cat", 3))
    with contextlib.redirect_stdout(io.StringIO()):
        H.build_todo(data, {}, now, {}, "t")
    td = data.get("todo") or {}
    return [x["txt"] if isinstance(x, dict) else str(x) for x in (td.get("list") or []) + (td.get("later") or [])]


@pravidlo
def r_sled_kroku_neni_rozpor():
    """Rady (Petr 20. 12.): „v 14:23 přepni na ŽLUT“ a „před odjezdem (do 17:00) přepni na solár“ jsou sled kroků, obě zůstanou."""
    r = _todo([{"txt": "v 14:23 přepni na River ŽLUT – podle plánu", "at": int(d(14, 23).timestamp()), "to": "BBB222"},
               {"txt": "před odjezdem (do 17:00) přepni na solár", "at": int(d(17).timestamp()), "to": "s"}])
    assert len(r) == 2, r


@pravidlo
def r_stejne_prepnuti_jednou():
    """Rady (Petr 19. 12.): stejná rada na přepnutí na stejný zdroj jen jednou."""
    r = _todo([{"txt": "přepni na River ŽLUT teď – podle plánu", "to": "BBB222"},
               {"txt": "ČERV má jen 10 % – přepoj chatu na River ŽLUT", "to": "BBB222", "lvl": "crit", "cat": 1, "p": 7}])
    assert len(r) == 1, r


@pravidlo
def r_rozpor_ve_stejnou_dobu():
    """Pořadí pravidel: dvě rady „teď“ na jiný zdroj → platí vyšší priorita (1 bezpečnost > 3 úspora)."""
    r = _todo([{"txt": "přepni na solár teď – podle plánu", "to": "s", "cat": 3},
               {"txt": "přepni na River ŽLUT teď – ČERV dochází", "to": "BBB222", "cat": 1, "lvl": "crit", "p": 7}])
    assert len(r) == 1 and "ŽLUT" in r[0], r


@pravidlo
def d_plan_pocita_s_bezicim_nabijenim():
    """D (Petr 20. 12., B): když nabíjení z generátoru už běží, hledání plánu s ním počítá stejně jako průběh na 24 h
    (6.430: všechny velké River pod 95 % do plna). Obě River 20 / 25 %, ve 20:10 se nabíjejí → plán vyjde, žádné „nevyjde – nabij“."""
    data, out, w = plan(cas=d(20, 10, den=20), sol=55, rv=(20, 25), cur="r", zdroj="BBB222", nabiji=("AAA111", "BBB222"),
                        spani=[(d(0, 0, 21), d(9, 0, 21))])
    po = next((l for l in out.splitlines() if l.startswith("Plán okna")), "")
    assert data["wplan"]["ok"] and "nevyjde" not in po, po


@pravidlo
def c_solar_doma_pri_vyrobe_35():
    """C (Petr 21. 12.: „kdykoli to jde, máme solár využívat (při výrobě)“; „co kdybychom doma dali limit třeba 35 %“): hranice
    soláru – pryč 25 #, doma když panely vyrábějí 35 # (solar_doma_vyroba_pct), doma bez výroby 50 # (šetrná). 21. 12. 13:53:
    52 #, panely ~30 W, odjezd za 67 min → plán radil ŽLUT na hodinu kvůli 50 # a v 15:00 zpět solár."""
    assert H.sol_floor_pct({}, True, True) == 25 and H.sol_floor_pct({}, False, True) == 35 and H.sol_floor_pct({}, False, False) == 50
    assert H.sol_floor_pct({"solar_doma_vyroba_pct": 40}, False, True) == 40
    data, out, w = plan(karta=True, cas=d(13, 53, den=21), sol=52, rv=(29, 49), cur="s", zdroj="BBB222", slunce=0.8, zatez_w=60,
                        pryc=[(d(15, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 22), d(5, 30, 22))])
    sw = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch" and x.get("to") != "s" and "teď" in x["txt"]]
    assert w["src"][0] == "s" and not sw, f"{kroky_txt(w)} {sw}"


@pravidlo
def c_rovnocenne_varianty_solar():
    """C (Petr 21. 12.: „když jsou varianty rovnocenné, je lepší jet ze soláru – omezíme ztráty ukládáním; i když spotřeba je
    o něco větší než výroba, pokud není důvod baterii šetřit“): varianty, které se liší o méně než ~50 Wh (z River i výroba rovnou
    do spotřeby), jsou rovnocenné → vyhraje ta, kde chata jede teď ze soláru. 21. 12. 9:43 se plán kvůli ~3 Wh otočil ze soláru na ŽLUT."""
    data, out, w = plan(karta=True, cas=d(9, 43, den=21), sol=55, rv=(30, 50), cur="s", zdroj="BBB222", slunce=0.5, zatez_w=40,
                        spani=[(d(0, 0, 22), d(9, 0, 22))])
    teď = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch" and "teď" in x["txt"]]
    assert w["src"][0] == "s" and not teď, f"{kroky_txt(w)} {teď}"
    for sl, z in ((0.5, 40), (2.0, 60), (5.0, 60), (1.0, 40)):
        data, out, w = plan(karta=True, cas=d(9, 43, den=21), sol=55, rv=(30, 50), cur="s", zdroj="BBB222", slunce=sl, zatez_w=z,
                            spani=[(d(0, 0, 22), d(9, 0, 22))])
        for x in data["todo_x"]:
            assert "solár jede, když panely vyrábějí" not in x["txt"], x["txt"]        # důvod musí říct, o kolik / kdy
            m = re.search(r"o ~(\d+) Wh", x["txt"])
            assert not m or int(m.group(1)) >= 50, f"malicherný důvod: {x['txt']}"
    # přednost soláru jen když panely teď vyrábějí (Petr 21. 12.: „pokud ne, mizí důvod“) – v 15:00 už v testu nevyrábějí
    for cur, zd in (("r", "AAA111"), ("s", "BBB222")):
        data, out, w = plan(karta=True, cas=d(15, 0, den=21), sol=60, rv=(60, 60), cur=cur, zdroj=zd, slunce=1.0,
                            spani=[(d(0, 0, 22), d(9, 0, 22))])
        assert not any("rovnocenné" in x["txt"] and "solár" in x["txt"] for x in data["todo_x"]), [x["txt"] for x in data["todo_x"]]


@pravidlo
def r_rada_rika_duvod_z_vypoctu():
    """Rady (Petr 20. 12., A): rada na přepnutí říká skutečný důvod z výpočtu plánu, ne „plán s tím počítá“.
    Večer bez nabíjení (ČERV 30 %, ŽLUT 51 %, chata na ŽLUT, noc na ŽLUT): plán chce ČERV – aby ŽLUT šla do noci co nejplnější."""
    # důvod přepnutí se zkouší po konci okna (22:10)
    data, out, w = plan(karta=True, cas=d(20, 23, den=20), sol=55, rv=(30, 51), cur="r", zdroj="BBB222", nabiji=(),
                        pryc=[(d(15, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 21), d(9, 0, 21))])
    assert any(x.get("act") == "charge" and "dokud nebude první" in x["txt"] for x in data["todo_x"]) or \
        any(x.get("act") == "charge" for x in data["todo_x"]), [x["txt"] for x in data["todo_x"]]
    data, out, w = plan(karta=True, cas=d(22, 10, den=20), sol=55, rv=(30, 51), cur="r", zdroj="BBB222", nabiji=(),
                        pryc=[(d(15, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 21), d(9, 0, 21))])
    rr = [x["txt"] for x in data.get("todo_x", []) if x.get("act") == "switch" and x.get("to") == "AAA111"]
    assert rr, f"čekám radu na ČERV, plán: {kroky_txt(w)}"
    assert all("plán s tím počítá" not in t for t in rr) and any("zbude aspoň asi" in t or "vydrží a zbude v ní" in t or "ŽLUT by nevydržela" in t for t in rr), rr


SITUACE_PREPNUTI = {
    "večer bez nabíjení": dict(cas=d(20, 23, den=20), sol=55, rv=(30, 51), cur="r", zdroj="BBB222",
                               pryc=[(d(15, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 21), d(9, 0, 21))]),
    "den doma, ČERV dochází": dict(cas=d(10, 0, den=20), sol=40, rv=(30, 90), cur="r", zdroj="AAA111", spani=[(d(0, 0, 21), d(9, 0, 21))]),
    "den, ČERV dochází, odjezd": dict(cas=d(10, 0, den=20), sol=40, rv=(22, 90), cur="r", zdroj="AAA111",
                                      pryc=[(d(13, 0, 20), d(23, 0, 20))], spani=[(d(0, 0, 21), d(9, 0, 21))]),
    "před spaním, ŽLUT nevydrží noc": dict(cas=d(21, 0, den=20), sol=40, rv=(90, 25), cur="r", zdroj="BBB222",
                                           spani=[(d(0, 0, 21), d(9, 0, 21))]),
}


@pravidlo
def r_rady_prepnuti_jedno_misto():
    """Rady (Petr 20. 12.): rady na přepnutí z plánu vznikají na jediném místě – řetěz kroků (plan_card). Každý krok řetězu
    (do 24 h, kdy jde jednat) = právě jedna rada se stejným zdrojem a termínem; žádná jiná rada na přepnutí z plánu.
    River → River v čase podle plánu (ne při 15 %), upozornění 30 min předem."""
    for jm, k in SITUACE_PREPNUTI.items():
        data, out, w = plan(karta=True, **k)
        sw = [x for x in data.get("todo_x", []) if x.get("act") == "switch"]
        ch = [c for c in (data.get("wplan") or {}).get("chain", []) if c.get("d")]
        cizi = [f"{x['by']}: {x['txt']}" for x in sw if x["by"] != "plan_card"]
        assert not cizi, f"{jm}: rady mimo řetěz {cizi}"
        for c in ch:
            n = [x for x in sw if x.get("to") == c["to"] and x.get("at") and abs(x["at"] - max(c["d"], k["cas"].timestamp())) <= 120]
            assert len(n) == 1, f"{jm}: krok {datetime.fromtimestamp(c['d'], TZ):%H:%M} → {c['to']}: rady {[x['txt'] for x in sw]}"
        assert len(sw) == len(ch), f"{jm}: {len(sw)} rad na {len(ch)} kroků: {[x['txt'] for x in sw]}"
        for c in ch:                                    # 6.469: animace ▶ převezme text kroku – stejný jako rada
            assert c.get("txt") and any(x["txt"].startswith(c["txt"]) for x in sw), f"{jm}: krok bez textu rady {c}"
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    # 6.503: kroky do přehrávání dává hlídač (wtl.acts z řetězu kroků); aplikace si nic neskládá ani neodsouvá
    pf = web[web.index("function planFrames"):web.index("function frameState")]
    assert "W_.acts" in pf and ".chain" not in pf and "přepni na ${nm(" not in pf, "animace ▶ si kroky „přepni“ skládá sama"
    src_ = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert 'for c in WP_.get("chain") or []' in src_ and "if(!F[j].act) F[j].act = x; else (F[j].more" in web


@pravidlo
def r_duvod_rezervy_cisla():
    """Rady (Petr 20. 12., A): důvod „rezerva na spaní / odjezd“ porovnává nejnižší stav River během spaní / odjezdu –
    vybraný plán musí mít vyšší číslo než varianta bez přepnutí."""
    for jm, k in SITUACE_PREPNUTI.items():
        data, out, w = plan(karta=True, **k)
        for x in data.get("todo_x", []):
            m = re.search(r"nejníž ~(\d+) % místo ~(\d+) %", x["txt"])
            if m:
                assert int(m.group(1)) > int(m.group(2)), f"{jm}: {x['txt']}"
            assert "na konci plánu" not in x["txt"], f"{jm}: {x['txt']}"


@pravidlo
def r_kdykoli_do_spani():
    """Rady (Petr 6.274: „je mi jedno, jestli přepnu teď nebo za 3 h“): plán chce teď jinou River, ale ta, ze které chata jede,
    vydrží do spaní → jedna rada „kdykoli do 00:00 přepni na …“ s termínem začátku spaní."""
    data, out, w = plan(karta=True, cas=d(18, 0, den=20), sol=40, rv=(95, 40), cur="r", zdroj="BBB222",
                        spani=[(d(0, 0, 21), d(9, 0, 21))], data_navic={"river_sup": {"sn": "BBB222", "until": d(3, 0, 21).timestamp()}})
    r = [x for x in data["todo_x"] if x.get("act") == "switch"]
    assert len(r) == 1 and r[0]["txt"].startswith("kdykoli do") and r[0]["at"] == int(d(0, 0, 21).timestamp()), [x["txt"] for x in r]


@pravidlo
def r_melo_byt_pred_spanim():
    """Rady (Petr 6.194): když plán na začátku spaní chce jiný zdroj, rada platí po čase spaní dál, dokud nepřepnu nebo nevstanu –
    „přepni na X – mělo být před spaním (00:00)“."""
    st = {}
    k = dict(SITUACE_PREPNUTI["večer bez nabíjení"])
    k.update(cas=d(23, 40, den=20), zdroj="AAA111")
    data, out, w = plan(karta=True, stav=st, **k)
    assert any(x.get("act") == "switch" and x.get("to") == "BBB222" for x in data["todo_x"]), [x["txt"] for x in data["todo_x"]]
    k.update(cas=d(0, 20, den=21))
    data, out, w = plan(karta=True, stav=st, **k)
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert len(r) == 1 and "mělo být před spaním" in r[0] and "ŽLUT" in r[0], r


@pravidlo
def r_formulace_casu():
    """Rady (Petr 19. 12.): přesný čas „v 16:00“ / „zítra v 09:50“, „do …“ jen u termínu nejpozději."""
    now = d(10)
    assert H.vmd(d(16).timestamp(), now) == "v 16:00"
    assert H.vmd(d(9, 50, 18).timestamp(), now).endswith("v 09:50") and "zítra" in H.vmd(d(9, 50, 18).timestamp(), now)


@pravidlo
def r_duvod_vyrovnani():
    """Rady (Petr 20. 12.): přepnutí kvůli vyrovnání River má v radě důvod „vyrovnání River před nabíjením“."""
    W = {"t": [d(17).timestamp() + k * 600 for k in range(20)], "g": [""] * 10 + ["AAA111,BBB222"] * 10,
         "rv": {"AAA111": [40 - k for k in range(20)], "BBB222": [30 - k * 0.5 for k in range(20)]}}
    txt = H.bal_why(W, "AAA111", "BBB222", 0, {"river_rezerva_noc_pct": 15}, lambda k: k)
    assert txt and "vyrovnání River před nabíjením" in txt, txt
    assert H.bal_why(W, "AAA111", "s", 0, {}, lambda k: k) is None


@pravidlo
def r_uz_neplati_jen_pri_zmene_akce():
    """Upozornění (Petr 20. 12.): „dřívější rada už neplatí“ jen když se změní, CO udělat (jiný zdroj / River); jiný text téže rady nic."""
    _reset()
    st, t = {}, d(18).timestamp()
    H.adv_supersede(st, {"act": "switch", "to": "BBB222", "txt": "přepni na River ŽLUT – plán s tím počítá"}, t)
    n = H.adv_supersede(st, {"act": "switch", "to": "BBB222", "txt": "přepni na River ŽLUT teď – podle plánu", "at": int(t + 600)}, t + 600)
    assert n == "", n
    n = H.adv_supersede(st, {"act": "switch", "to": "AAA111", "txt": "přepni na River ČERV teď – podle plánu"}, t + 1200)
    assert "už neplatí" in n, n


@pravidlo
def r_zmena_casu_se_ohlasi():
    """Upozornění (Petr 20. 12.): změní se jen čas téže rady → zpráva ohlásí změnu času (ne „už neplatí“)."""
    _reset()
    st, t = {}, d(17).timestamp()
    H.adv_supersede(st, {"act": "switch", "to": "BBB222", "txt": "v 20:00 přepni na River ŽLUT", "at": int(d(20).timestamp())}, t)
    n = H.adv_supersede(st, {"act": "switch", "to": "BBB222", "txt": "přepni na River ŽLUT teď", "at": int(t + 600)}, t + 600)
    assert "Změnil se čas" in n and "už neplatí" not in n and "v 20:00" in n, n


# ================================================================ D. generátor
@pravidlo
def d_rozdeleni_vykonu_jedno_misto():
    """D (Petr 21. 12.: „má se to rozdělovat tak, aby bylo nabíjení co nejhospodárnější – platí i pro malou River“; „ano“):
    rozdělení výkonu generátoru mezi River je napsané jednou (rozdel_vykon v kódu Raspberry) – Raspberry, záloha v hlídači
    i model nabíjení v plánu počítají totéž. Podle toho, kolik které chybí (skončí spolu), + co dodává chatě, v mezích River."""
    rv = H.rozdel_vykon(1500, {"A": 600, "B": 300}, {"A": 60, "B": 0}, {"A": (200, 870), "B": (200, 870)})
    assert sum(rv.values()) == 1500 and rv["A"] > rv["B"] and all(v % 10 == 0 for v in rv.values()), rv
    assert H.rozdel_vykon(2000, {"A": 600, "B": 600}, {}, {"A": (200, 870), "B": (200, 870)}) == {"A": 870, "B": 870}
    assert H.rozdel_vykon(300, {"A": 600, "B": 100}, {}, {"A": (200, 870), "B": (200, 870)}) == {"A": 200, "B": 200}
    src_pi = open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()
    src_h = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert "def rozdel_vykon(" in src_pi and "def rozdel_vykon(" not in src_h, "výpočet má být jednou – v kódu Raspberry"
    assert src_h.count("cand = {sn: (le_ * n / tot") == 0 and src_pi.count("cand = {") == 1, "kopie výpočtu rozdělení"
    st = {}
    r = H.gen_rates({"gen_palivo": "benzin", "gen_max_benzin_W": 1800, "gen_rezerva_W": 100}, st, {}, {"A": 600, "B": 300})
    assert r == H.rozdel_vykon(1700, {"A": 600, "B": 300}, {}, {"A": H.PRO_CHG_W, "B": H.PRO_CHG_W}), r


@pravidlo
def d_zahrati_motoru():
    """D (Petr 20. 12.): zásuvka 7 (zátěž) se zapne až po zahřátí motoru – nastavení „gen_zahrati_s“ (výchozí 30 s),
    stejná hodnota pro Raspberry i zálohu v hlídači; teprve potom klidový výkon a po 30 s plný výkon."""
    assert H.gen_warm_s({}) == 30
    assert H.gen_warm_s({"gen_zahrati_s": 45}) == 45
    assert not H.p7_warm_ok(0, {}) and not H.p7_warm_ok(29, {}) and H.p7_warm_ok(30, {})
    src = open(os.path.join(ROOT, "pi", "chata_pi.py")).read()
    assert "P7_WARM = 15" not in src and '"warm"' in src, "Raspberry má brát zahřátí od hlídače (rozvrh gen.warm)"


# ================================================================ G. teplo
@pravidlo
def g_topi_se_jedno_pravidlo():
    """G (Petr 6.190, 20. 12. „1b“): topí se = pokoj ≥ 4 °C tepleji než venku, venku pod 15 °C a teplota za hodinu
    neklesla nebo klesla méně než o čtvrtinu toho, co by bez topení podle modelu chladnutí. Platí všude (kouř, zatop, hrnec)."""
    c = {"T_now": 22.0, "out_now": 3.8, "trend": -0.2, "k": 0.0531}        # 20. 12. 18:33 – kouř šel, hlídač radil „zatop“
    assert H.topi_se(c) is True
    assert H.topi_se(dict(c, trend=-0.4)) is False
    assert H.topi_se(dict(c, trend=0.1)) is True
    assert H.topi_se(dict(c, out_now=16.0, trend=0.1)) is False
    assert H.topi_se(dict(c, out_now=19.0, trend=0.1)) is False
    assert H.topi_se(dict(c, trend=None)) is False


# ================================================================ A. přítomnost
@pravidlo
def a_poloha_jinak_kalendar():
    """A (Petr 21. 12.: „chci, aby byla poloha určená – pokud není, platí kalendář“; telefon „b“ = každých 15 min): poloha z telefonu
    mladší 25 min rozhoduje (příjezd / v okruhu = doma, odjezd / mimo okruh = pryč), jinak kalendář. Žádné posouvání odjezdu.
    21. 12. telefon neohlásil odjezd → hlídač posouval odjezd o 10 min a radil „přepni teď“, i když jsem byl pryč."""
    t = d(16).timestamp()
    assert H.geo_known({"ev": "prijezd", "t": t - 600}, t) is True
    assert H.geo_known({"ev": "prijezd", "t": t - 600, "pos": {"in": 0, "t": t - 120}}, t) is False
    assert H.geo_known({"ev": "odjezd", "t": t - 600}, t) is False
    assert H.geo_known({"ev": "prijezd", "t": t - 30 * 60}, t) is None
    assert H.geo_known({"ev": "prijezd", "t": t - 86400, "pos": {"in": 1, "t": t - 300}}, t) is True
    now = d(16)
    kal = [(d(15), d(21), False)]
    assert H.geo_apply(kal, None, now) == kal                                       # poloha neznámá → kalendář
    assert not any(a <= now < b for a, b, f in H.geo_apply(kal, True, now))          # poloha doma → doma
    assert H.geo_apply(kal, False, now) == kal                                       # pryč podle obou
    g = H.geo_apply([(d(22), d(23), False)], False, now)                              # kalendář doma, poloha pryč → pryč
    assert any(a <= now < b for a, b, f in g), g
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert "def geo_away" not in src and "12 * 3600" not in src[src.index("def presence_sim"):src.index("def presence_sim") + 6000], "vlastní pravidla polohy"
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "d.presence" in web and "h.now - g.t < 12*3600" not in web, "aplikace si přítomnost určuje sama"



@pravidlo
def g_mala_jen_kdyz_ji_plan_potrebuje():
    """Generátor (Petr 21.–22. 12.: „malá má 77 % a vydrží ještě 2 dny – proč nabíjet teď?“; „River byly plné“ – zbyla nezapojená malá,
    hlídač 8 min hlásil „jen na ~200 W“ a generátor jel): malá s generátorem jen když ji plán potřebuje; nezapojená se nepočítá ani sama."""
    sm = {"sn": "SMALL1", "name": "malá", "wh": 256, "soc": 77, "online": True}
    assert H.gen_small({"rivers": [sm]}, {}) is None, "malá 77 % bez potřeby plánu"
    assert H.gen_small({"rivers": [sm], "sm_need": {"need": True}}, {}) is not None, "plán ji potřebuje"
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert "if out_ and len(out_) < len(con)" not in src, "hlídač: nezapojená zůstala, když zbyla sama"
    pi = open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()
    assert "if out_ and len(out_) < len(con)" not in pi, "Raspberry: nezapojená zůstala, když zbyla sama"


@pravidlo
def b_omez_spotrebu_jen_kdyz_solar_nevydrzi():
    """Solární baterie (Petr 22. 12.: přepnul na solár podle rady a dlaždice hned „omez spotřebu“): rada jen když podle plánu solár nevydrží."""
    a = "omez spotřebu – večer to může dojít"
    d1 = {"bat": {"lvl": "warn", "a": a}, "sol_out": {"covered": True, "lvl": None}}
    H.bat_advice(d1)
    assert d1["bat"]["a"] == "" and d1["bat"]["lvl"] == "warn", d1
    d2 = {"bat": {"lvl": "warn", "a": a}, "sol_out": {"lvl": "bad"}}
    H.bat_advice(d2)
    assert d2["bat"]["a"] == a, d2
    d3 = {"bat": {"lvl": "crit", "a": "přepni chatu na River"}, "sol_out": {"lvl": "ok"}}
    H.bat_advice(d3)
    assert d3["bat"]["a"], "kritický stav beze změny"


@pravidlo
def c_pryc_bez_vyroby_jako_doma():
    """C (Petr 22. 12.: „v 6 až 9 h solár nemá žádné slunce – nepřepojil se solární panel, ale čistá baterie; proti zdravému rozumu“;
    „souhlasím“): hranice pryč (25 #) i „poslední hodina před odjezdem“ jen když panely vyrábějí; bez výroby i pryč jako doma."""
    assert H.sol_floor_pct({}, True, True) == 25 and H.sol_floor_pct({}, True, False) == 50
    assert H.sol_floor_pct({}, False, True) == 35 and H.sol_floor_pct({}, False, False) == 50
    # 22. 12. ráno: doma do 6:00, pryč 6:00–11:00, solár 47 #, bez slunce → chata z River, ne „přepni na solár teď“
    data, out, w = plan(cas=d(5, 33, den=22), sol=47, rv=(57, 75), cur="r", zdroj="AAA111", slunce=0.0, pryc=[(d(6, 0, 22), d(11, 0, 22))])
    sw = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch" and "solár" in x["txt"]]
    assert not sw, sw


@pravidlo
def d_jiny_odber_jako_raspberry():
    """Generátor (Petr 22. 12.: „výkon generátoru – ano, řídit to má Raspberry“; 21. 12. Raspberry ČERV 730 W, hlídač by dal 830 W):
    hlídač počítá jiný odběr z generátoru stejně jako Raspberry (generátor − co berou River), i když je malá online; router 35."""
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert "unk_ = small_w if not small else 0.0" not in src, "hlídač nevěří 0 W malé – jako Raspberry"
    assert "unk_ = max(0.0, gw - con_in_)" in src
    assert "r_after <= 10" not in src and '"router_limit": 35' in src


@pravidlo
def f_wifi_bez_duplicit():
    """Wi‑Fi (Petr 22. 12.: „spousta duplicit – některé způsobuje opakovač; připrav to na přesun z opakovače na hlavní“):
    stejná MAC pod víc klíči a duch přes opakovač na stejné adrese se sloučí do jednoho zařízení."""
    A = {"d": {
        "t:old": {"n": "(S1) pokoj svetlo (TP)", "ip": "192.168.0.108", "mac": "AA-42", "rep": 0, "tmac": "20-23", "h": "11...."},
        "t:new": {"n": "(S1) pokoj svetlo (TP)", "ip": "192.168.0.130", "mac": "20-23", "rep": 0, "h": "....11"},
        "a:IP:192.168.0.130": {"ip": "192.168.0.130", "mac": "AA-42", "rep": 1, "h": "...111"},
        "a:IP:192.168.0.140": {"ip": "192.168.0.140", "mac": "AA-42", "rep": 1, "h": "....1."}}}
    H.wd_dedupe(A)
    assert set(A["d"]) == {"t:new", "a:IP:192.168.0.140"}, sorted(A["d"])
    assert A["d"]["t:new"]["h"] == "11.111", A["d"]["t:new"]["h"]


@pravidlo
def g_mala_odber_z_poklesu():
    """Malá River (Petr 22. 12.: „pokles je divný – nabíjím ji každé ~4 dny“; „ano, přepni“): odběr z poklesu % za den, ne z výstupu."""
    from datetime import timedelta
    now = d(12, 0, den=22)
    days = {}
    for i in range(1, 6):
        k = (now - timedelta(days=i)).strftime("%Y-%m-%d")
        days[k] = {"rv": {"SMALL1": {"s0": 80, "s": 60, "i": 0, "o": 14}}}
    data = {"rivers": [{"sn": "SMALL1", "name": "malá", "wh": 256, "soc": 60, "online": True}], "days": days}
    T_ = [now.timestamp() + i * 600 for i in range(144)]
    sm = H.small_plan(data, {"sirka": 49.9, "delka": 14.5}, now, T_, ["h"] * 144, [""] * 144)
    assert sm and 38 <= sm["soc"][-1] <= 42, sm and sm["soc"][-1]     # 20 % za den, ne ~6 %


@pravidlo
def a_rada_drzi():
    """Rada drží (Petr 22. 12.: „jak je možné, že dostanu v jednu chvíli dvě různé rady?“; „ano, udělej vše“): ve 12:53 „ve 14:00
    přepni na ČERV“, ve 13:03 „přepni teď“ – beze změny stavu. Zůstat na současném zdroji není přepnutí (pravidlo „aspoň 1 h“) a plán
    z minulého běhu platí, dokud se nezmění kalendář / nabíjení / zdroj nebo by nevyšel."""
    st = {}
    a = []
    for h_, m_, sol in ((12, 53, 54), (13, 3, 54), (13, 13, 53)):
        _, out, w = plan(cas=d(h_, m_, den=22), sol=sol, rv=(72, 56), cur="s", slunce=0.3, pryc=[(d(14, 0, 22), d(23, 0, 22))], spani=[], stav=st)
        a.append((w["src"][0], [l for l in out.splitlines() if l.startswith("Rada drží")]))
    assert all(x[0] == "s" for x in a), a
    assert "ano" in a[1][1][0] and "ano" in a[2][1][0], a
    # držený plán, který už nevychází, neplatí
    _, out, w = plan(cas=d(13, 23, den=22), sol=36, rv=(72, 56), cur="s", slunce=0.0, pryc=[(d(14, 0, 22), d(23, 0, 22))], spani=[], stav=st)
    assert any(l.startswith("Rada drží: ne – držený plán nevychází") for l in out.splitlines()), out[-800:]


@pravidlo
def a_kdykoli_do_odjezdu_a_drive():
    """Odjezd (Petr 22. 12.: „v 14:00 přepni“ = v čas odjezdu, „v poslední minutě nemám čas přepojovat“; „ano“): přepnutí na odjezd =
    „kdykoli do 14:00 (před odjezdem)“; přepnutí dřív se uzná jako splněné, když držený plán s ním dál vychází."""
    st = {}
    data, out, w = plan(cas=d(12, 53, den=22), sol=54, rv=(72, 56), cur="s", slunce=0.3, pryc=[(d(14, 0, 22), d(23, 0, 22))], spani=[], stav=st, karta=True)
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert r and r[0].startswith("kdykoli do 14:00 (před odjezdem) přepni na River ČERV"), r
    data, out, w = plan(cas=d(13, 23, den=22), sol=53, rv=(72, 56), cur="r", zdroj="AAA111", slunce=0.3, pryc=[(d(14, 0, 22), d(23, 0, 22))], spani=[], stav=st, karta=True)
    assert any("přepnuto dřív – ověřeno" in l for l in out.splitlines()), [l for l in out.splitlines() if l.startswith("Rada drží")]


@pravidlo
def c_zaloha_podle_tabulky():
    """Záloha (Petr 22. 12.: „záloha by při výpadku plánovače neměla doporučovat něco, co hlavní plán zakazuje“; „ano“): záložní rady
    i odhad za plánem berou hranice z tabulky (sol_floor_pct), 70 # / 90 # z rozhodování pryč; rezerva River 15 % / tvrdá mez 5 %."""
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert 'cfg.get("solar_den_od_pct")' not in src and 'cfg.get("solar_start_pct")' not in src
    assert 'back_pct = round(sol_floor_pct(cfg, not home_, (pv_ or 0) > 0))' in src
    assert '"wp_rezerva"' in src and '"wp_fail"' in src


@pravidlo
def a_krok_tesne_pred_odjezdem():
    """Odjezd / spaní (Petr 22. 12.: „v 23:57 přepni na ŽLUT“ 3 min před spaním; „ano“): krok méně než 30 min před odjezdem / spaním
    → „kdykoli do HH:MM (před odjezdem / spaním)“."""
    data, out, w = plan(cas=d(12, 0, den=22), sol=45, rv=(72, 56), cur="s", slunce=0.5, pryc=[(d(15, 0, 22), d(23, 0, 22))], spani=[], karta=True)
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert r and r[0].startswith("kdykoli do 15:00 (před odjezdem)"), r


@pravidlo
def a_drzet_jen_rovnocenny_a_nevyradit_jediny():
    """Rozbor 23. 12. (Petr: „D, E schvaluji“): D – rada drží jen plán mezi rovnocennými variantami (do 100 Wh od nejlepšího);
    E – nesplněná rada (6.75) nevyřadí zdroj, bez kterého nic nevychází (počítá se znovu bez vyřazení)."""
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert "in_tol_ = any(c_[2] == hold_[\"hit\"][2] for c_ in cc_)" in src
    assert "if not found and excl_:" in src and "nesplněná rada se nevyřazuje" in src


@pravidlo
def a_zadny_plan_a_vypadek_wifi():
    """Rozbor 23. 12. (Petr „souhlas“): žádný plán nevychází ani s nabitím → upozornění „Plán nevychází – hrozí vybití, je potřeba
    zásah“; výpadek Wi‑Fi (River offline, Raspberry posílá) není „chata bez proudu“ – to až když mlčí i Raspberry."""
    st = {}
    plan(cas=d(22, 30, den=22), sol=12, rv=(4, 4), cur="r", zdroj="AAA111", slunce=0.0, pryc=[(d(23, 0, 22), d(23, 0, 24))], spani=[], stav=st)
    assert ((st.get("al") or {}).get("wp_fail") or {}).get("title", "").startswith("🚨 Omez hned spotřebu a nabij River"), st.get("al")
    q_, n_ = H.in_quiet, H.ntfy
    try:
        a = _river_alarmy([(30, 200, True), (30, 0, False)], pi_mlci=False)
        b = _river_alarmy([(5, 200, True), (4, 0, False)], pi_mlci=True)
        c = _river_alarmy([(5, 200, True), (4, 0, False)], pi_mlci=False)
    finally:
        H.in_quiet, H.ntfy = q_, n_
    assert not any("bez proudu" in t for t in a), a
    assert any("bez proudu" in t for t in b), b
    assert not any("bez proudu" in t for t in c), c


@pravidlo
def a_dojde_z_hlidace():
    """Jedno místo (Petr 23. 12. „souhlas“): varování „… dojde HH:MM“ nese co a kdy (act „dojde“, to, ev) – aplikace nečte text."""
    # 6.500: bublinu skládá hlídač (todo_view) – aplikace text rad vůbec nečte
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "function sceneTask" not in web and "T.bub" in web
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert 'act="dojde", to=risk_[1], ev=risk_[0]' in src


@pravidlo
def g_zatopeni_v_planu():
    """Topení (Petr 23. 12.: „v plánu není, kdy je předpoklad zatopení“; „ano – a do plánu dej předpoklad, kdy se bude muset zatopit,
    podle křivky chladnutí“): hlídač dává kroky „zatop do“ i „po příjezdu zatop“ (heat.steps) – aplikace je nedopočítává."""
    import chladnuti
    now = d(13, 0, den=22)
    ts = int(now.timestamp())
    st = {"wo": {"h": {str(ts + i * 3600 - 7200): -5.0 for i in range(30)}}}
    cfg = {"chladnuti_min_C": 19, "chladnuti_predstih_min": 60}
    data = {"cool": {"T_now": 22.0, "k": 0.08, "trend": -0.5}}
    with contextlib.redirect_stdout(io.StringIO()):
        H.heat_plan(data, st, now, "t", cfg)
    s1 = data["heat"].get("steps") or []
    assert s1 and s1[0]["txt"].startswith("zatop do 13:30 – podle křivky chladnutí"), s1
    al_ = H.away_list
    try:
        H.away_list = lambda *a, **k: [(d(13, 10, den=22), d(18, 0, den=22), False)]
        data = {"cool": {"T_now": 22.0, "k": 0.08, "trend": -0.5}}
        with contextlib.redirect_stdout(io.StringIO()):
            H.heat_plan(data, st, now, "t", cfg)
    finally:
        H.away_list = al_
    s2 = [x for x in data["heat"].get("steps") or [] if x["txt"].startswith("po příjezdu zatop")]
    assert s2 and s2[0]["t"] == int(d(18, 0, den=22).timestamp()), data["heat"].get("steps")
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    src_ = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert 'Hh.get("steps")' in src_ and "pAt_" not in web and "H.steps" not in web   # 6.503: kroky zatopení do přehrávání dává hlídač


@pravidlo
def d_nabijet_obe_kolem_20():
    """Generátor (Petr 23. 12.: „ideální je spustit nabíjení na cca 21 % obou – stačí nechat ŽLUTOU dojet na 21 %, pak generátor“;
    „až budou obě stejně, 20 % ± 5 %“; „ano“): chata zůstane na plnější River, žádné tam a zpátky, generátor až budou obě ~20 %."""
    data, out, w = plan(cas=d(10, 0, den=23), sol=40, rv=(21, 33), cur="r", zdroj="BBB222", slunce=0.0, karta=True)
    r = [x["txt"] for x in data["todo_x"]]
    # 6.508: když je to stejně bezpečné, nabíjí se obě, dokud se nabíjejí obě (začátek pořád při ~20 %)
    assert r and (r[0].startswith("v 11:50 pusť generátor na plyn a nabij obě do plna") and "obě budou mít asi 20 %" in r[0]
                  or r[0].startswith("v 11:50 pusť generátor na plyn a nabíjej obě velké River, dokud nebude první z nich plná")), r
    # žádné tam a zpátky: před nabíjením se nepřepíná (rada přepnout až po nabití, nejvýš jedna)
    sw_ = [x for x in data["todo_x"] if x.get("act") == "switch"]
    assert len(sw_) <= 1 and all((x.get("at") or 0) > d(11, 50, den=23).timestamp() for x in sw_), r
    assert "POJISTKA" not in out, r
    # 6.503 (Petr 24. 12.: „obě budou na ~20 %“, když byly na 5 a 3 % – oprava textu): už pod hranicí → skutečný stav
    data, out, w = plan(cas=d(8, 50, den=24), sol=80, rv=(5, 3), cur="r", zdroj="AAA111", slunce=0.0, karta=True)
    r2 = [x["txt"] for x in data["todo_x"] if x.get("act") == "charge"]
    assert r2 and "obě budou" not in r2[0] and (" 5 %" in r2[0] and " 3 %" in r2[0] or "dokud nebude první" in r2[0]), r2


@pravidlo
def d_nabijeni_jednou_jako_prubeh():
    """6.495 (kontrola 23. 12. po 6.494 – „⚠ ani tak to nevydrží: dojde ČERV 03:20“): hledání plánu počítá nabíjení jako průběh –
    nabitá River se znovu nedobíjí. Plán, který vybere, pak podle průběhu nedojde."""
    data, out, w = plan(cas=d(10, 30, den=23), sol=65, rv=(21, 30), cur="r", zdroj="BBB222", slunce=0.0, karta=True)
    assert "POJISTKA" not in out, [l for l in out.splitlines() if "POJISTKA" in l]
    data, out, w = plan(cas=d(9, 0, den=23), sol=40, rv=(22, 24), cur="r", zdroj="BBB222", slunce=0.0, karta=True)
    assert "POJISTKA" not in out, [l for l in out.splitlines() if "POJISTKA" in l]


@pravidlo
def f_den_dobiti_v_animaci():
    """6.496 (Petr 23. 12.: „2, 3 ano“): v den dobíjení do plna dá hlídač animaci, do kdy dobíjení běží (wtl.fc – stejná hranice
    jako zákaz soláru v plánu); jindy 0."""
    data, out, w = plan(cas=d(9, 0), sol=80, rv=(70, 70), slunce=4.0, data_navic={"fullplan": {"cur": 1}, "last_full": d(9).timestamp() - 8 * 86400})
    assert (data.get("wtl") or {}).get("fc", 0) > d(9).timestamp(), (data.get("wtl") or {}).get("fc")
    data, out, w = plan(cas=d(9, 0), sol=80, rv=(70, 70), slunce=4.0)
    assert (data.get("wtl") or {}).get("fc") == 0, (data.get("wtl") or {}).get("fc")


@pravidlo
def f_dobiti_do_plna_i_v_noci():
    """6.497 (Petr 23. 12.: „dobíjí se, dokud se dobíjí – trvá do nabití“; „v noci nezapojujeme solár“): v den dobíjení do plna
    plán solár doma nevezme ani večer, v noci a další den (dřív jen do západu slunce)."""
    data, out, w = plan(cas=d(15, 0), sol=95, rv=(60, 60), slunce=0.0, data_navic={"fullplan": {"cur": 1}, "last_full": d(9).timestamp() - 8 * 86400})
    assert not any(x.split()[-1] == "s" for x in kroky_txt(w).split("→")), kroky_txt(w)
    assert not any(x.get("act") == "switch" and x.get("to") == "s" for x in data["todo_x"]), [x["txt"] for x in data["todo_x"]]


@pravidlo
def a_bublina_a_superstranka_z_hlidace():
    """6.500 (Petr 23. 12., audit A1/A2: „hlídač dá hotové, aplikace jen ukáže“): bublinu v animaci a rady na superstránce
    skládá hlídač (todo_view) – stejná pravidla, jaká dřív měla aplikace."""
    H.TODO_RVN.clear(); H.TODO_RVN.update({"AAA111": "ČERV", "BBB222": "ŽLUT"})
    n = d(10, 0, den=23); ts = n.timestamp()
    cfg = dict(H.DEFAULTS)
    x = lambda txt, act, to=None, lvl="warn", at=None, **k: dict({"txt": txt, "act": act, "to": to, "lvl": lvl, "at": at, "tile": "rv"}, **k)
    # nabití obou → generátor; s časem → „⏰ do“
    b_, s_ = H.todo_view({}, n, cfg, [x("nabij obě do plna – pusť generátor v 11:50", "charge", "all", at=int(ts + 6600))], [])
    assert b_[0]["short"] == "⏰ do 11:50 pusť generátor" and b_[0].get("soon") and b_[0]["kind"] == "gen", b_
    # přepnutí na River → jméno; jen jedna rada elektřiny (první)
    b_, s_ = H.todo_view({}, n, cfg, [x("přepni na ČERV teď", "switch", "AAA111"), x("nabij ŽLUT", "charge", "BBB222")], [])
    assert [y["short"] for y in b_] == ["⇄ zapoj ČERV"] and b_[0]["to"] == "AAA111", b_
    # „dojde“ naléhavé = jediná rada elektřiny; zatop teď (crit) se řadí k naléhavým, elektřina první
    b_, s_ = H.todo_view({}, n, cfg, [x("⚠ ČERV dojde", "dojde", "AAA111", lvl="crit", ev=int(ts + 3600)), x("zatop teď", "heat", lvl="crit")], [])
    assert [y["short"] for y in b_] == ["⚠ ČERV dojde 11:00", "🔥 zatop teď"], b_
    # superstránka: naléhavé všechny + jedna nejbližší „pozor“; „Později“ jen bez rady teď; závorky pryč
    _, s_ = H.todo_view({}, n, cfg, [x("a (x)", "info", lvl="crit"), x("b2", "info", at=int(ts + 600)), x("b1 (do 05:30)", "info")], [x("c", "info")])
    assert [r["txt"] for r in s_["rows"]] == ["A (x).", "B1 (do 05:30)."] and s_["later"] == "", s_   # 6.506: co / proč
    _, s_ = H.todo_view({}, n, cfg, [], [x("v 22:00 přepni – podle plánu", "switch", "AAA111", at=int(ts + 43200))])
    assert s_["later"] == "Později: V 22:00 přepni.", s_
    # dobíjení do plna: stálý řádek, rada „dnes dobití…“ se neopakuje
    _, s_ = H.todo_view({"fullplan": {"cur": 1, "n": 3}}, n, cfg, [x("dnes dobití solární baterie do plna – nech chatu na River", "full")], [])
    assert s_["rows"] == [] and s_["fc"]["co"] == "🔋 Nech chatu na River." and s_["fc"]["proc"].startswith("Solární baterie se dobíjí do plna – 1. den z asi 3"), s_
    # 6.503 (Petr 24. 12.: „ŽLUT pod 5 % – info má být na superstránce“): vybitá velká River, která se nenabíjí → řádek
    _, s_ = H.todo_view({"rivers": [{"name": "ŽLUT VELKÁ ECFLW new", "soc": 3, "in_w": 0, "wh": 768},
                                    {"name": "ČERV. VELKÁ", "soc": 4, "in_w": 700, "wh": 768}, {"name": "malá", "soc": 2, "wh": 256}]}, n, cfg, [], [])
    assert [(r["txt"], r["proc"]) for r in s_["rows"]] == [("🔋 ŽLUT je vybitá – má 3 %.", "Je pod tvrdou mezí 5 % a nenabíjí se.")], s_


@pravidlo
def a_na_noc_z_hlidace():
    """6.501 (audit A3): dlaždici „Na noc“ skládá hlídač – 3 h před spaním: rada přepnout na River / výdrž River / solár do rána."""
    H.TODO_RVN.clear(); H.TODO_RVN.update({"AAA111": "ČERV", "BBB222": "ŽLUT"})
    n = d(21, 30, den=23); ts = n.timestamp(); cfg = dict(H.DEFAULTS)
    base = lambda **k: dict({"heat": {"bed": int(d(0, 0, den=24).timestamp())}, "away": []}, **k)
    t_ = lambda h, m=0, den=23: int(d(h, m, den=den).timestamp())
    D = base(todo={"list": [{"act": "switch", "to": "AAA111", "at": t_(22)}], "later": []},
             wtl={"t": [t_(21, 30), t_(22), t_(0, 0, 24), t_(1, 0, 24)], "src": ["BBB222", "AAA111", "AAA111", "AAA111"]})
    H.view_tiles(D, n, cfg); assert D["view"]["na_noc"]["v"] == "na ČERV" and D["view"]["na_noc"]["lvl"] == "warn", D["view"]
    # 6.509 (Petr 24. 12.: dlaždice „na ČERV“, plán přitom chtěl ve 22:00 ČERV a o půlnoci ŽLUT – „musí to poslouchat hlavní plán“):
    # River na spaní z průběhu plánu v okamžiku spaní, ne první rada na přepnutí
    D = base(todo={"list": [{"act": "switch", "to": "AAA111", "at": t_(22)}], "later": [{"act": "switch", "to": "BBB222", "at": t_(0, 0, 24)}]},
             wtl={"t": [t_(21, 30), t_(22), t_(0, 0, 24), t_(1, 0, 24)], "src": ["BBB222", "AAA111", "BBB222", "BBB222"]})
    H.view_tiles(D, n, cfg); assert D["view"]["na_noc"]["v"] == "na ŽLUT", D["view"]
    D = base(rivers_t=int(ts), river_sup={"name": "(2) ŽLUT. VELKÁ", "soc": 60, "soc_m": 22, "t_m": int(ts + 36000), "ok_m": True})
    H.view_tiles(D, n, cfg); assert D["view"]["na_noc"] == {"v": "Vydrží", "lvl": "ok", "txt": "ŽLUT. VELKÁ – ráno zbude asi 22 %"}, D["view"]
    D = base(sol_out={"t": int(ts), "night": False, "covered": True})
    H.view_tiles(D, n, cfg); assert D["view"]["na_noc"]["v"] == "Plán přepne" and D["view"]["na_noc"]["lvl"] == "", D["view"]
    D = base(); D["heat"]["bed"] = int(ts + 4 * 3600)          # víc než 3 h před spaním → dlaždice není
    H.view_tiles(D, n, cfg); assert "na_noc" not in D["view"], D["view"]
    # 6.501 (audit A4): noc – který odhad platí a barva od hlídače
    D = base(forecast={"until": int(ts + 36000), "t_off": int(ts + 20000)})
    H.view_tiles(D, n, cfg); assert D["view"]["noc"]["k"] == "off" and D["view"]["noc"]["cls"] == "bad", D["view"]
    D = base(forecast={"until": int(ts + 36000), "t_off": int(ts + 20000)}, cabin={"riv": True}, river_sup={"name": "x"})
    H.view_tiles(D, n, cfg); assert D["view"]["noc"]["k"] == "river", D["view"]
    dk = (n + H.timedelta(hours=-24 + 24)).strftime("%Y-%m-%d")
    D = base(wxo={"ol": {"days": [{"d": dk, "mv": 12.1}]}})
    H.view_tiles(D, n, cfg); assert D["view"]["noc"]["k"] == "vf" and D["view"]["noc"]["cls"] == "warn", D["view"]


@pravidlo
def a_plan_dlazdice_a_prehravani_z_hlidace():
    """6.502 / 6.503 (audit A6, A9): dlaždici „Jsem pryč a spím“ (barva a řádek) a rady v přehrávání plánu (v kterém kroku)
    dává hlídač – pravidla stejná jako dřív v aplikaci."""
    n = d(10, 0, den=23); ts = int(n.timestamp()); cfg = dict(H.DEFAULTS)
    T = [ts + i * 600 for i in range(12)]
    st = ["h"] * 6 + ["p"] * 6                      # od 11:00 pryč
    D = {"away": [[ts + 3600, ts + 7200]], "wplan": {"t": ts, "ok": True, "segs": [{"a": ts, "name": "(2) ŽLUT. VELKÁ"}, {"a": ts + 3000, "name": "(3) ČERV. VELKÁ"}],
         "chain": [{"txt": "v 11:10 přepni na ČERV", "to": "AAA111", "a": ts + 4200}]},
         "wtl": {"t": T, "st": st, "g": ["", "AAA111", "AAA111"] + [""] * 9, "nm": {"AAA111": "ČERV. VELKÁ"}},
         "heat": {"steps": [{"t": ts + 1300, "txt": "zatop do 10:25 – podle křivky chladnutí bude…"}]}}
    D["todo"] = {"list": [], "later": [{"act": "charge", "at": ts + 600, "txt": "nejpozději v 10:10 pusť generátor na benzín a nabij ČERV do plna – jinak plán nevyjde"}]}
    H.view_tiles(D, n, cfg)
    assert D["view"]["plan"] == {"cls": "ok", "a": "teď ŽLUT, od 10:50 ČERV"}, D["view"]["plan"]
    A = D["wtl"]["acts"]
    # přepnutí v 11:10 je mimo domov → poslední krok doma (5); nabíjení v prvním kroku nabíjení (1); zatopení v kroku 3 (10:30)
    assert [5, {"src": "AAA111", "txt": "⇄ v 11:10 přepni na ČERV"}] in A, A
    assert any(j == 1 and a.get("gen") and a["txt"] == "⛽ nejpozději v 10:10 pusť generátor na benzín a nabij ČERV do plna" for j, a in A), A
    assert [3, {"kind": "heat", "txt": "🔥 zatop do 10:25"}] in A, A
    D["wplan"] = {"t": ts, "ok": False, "need": {"name": "ČERV. VELKÁ", "target": 60, "latest": ts + 5400}, "segs": []}
    H.view_tiles(D, n, cfg)
    assert D["view"]["plan"] ["act"] == "charge" and "pusť generátor" in D["view"]["plan"]["a"].lower(), D["view"]["plan"]      # 6.546: text jen z rady


@pravidlo
def a_konec_nabijeni_z_jednoho_mista():
    """6.546 (Petr 28. 12.: na jednom obrázku „za 5 min vypni generátor“ a „do 21:39“; „vše z jednoho místa“): konec běžícího nabíjení
    počítá jen chg_end – malá River ho neurčuje, „dokud nebude první plná“ = první velká, jinak poslední; rada i stránka mají stejný čas;
    pravidlo je stejné jako v Raspberry (Pwr.end_why)."""
    _reset()
    t = d(21, 1, den=28); ts = t.timestamp(); cfg = dict(H.DEFAULTS)
    rv = [{"sn": "XSMALL1", "name": "malá", "wh": 256, "soc": 98, "in_w": 100, "online": True},
          {"sn": "XAAA111", "name": "ČERV. VELKÁ", "wh": 768, "soc": 62, "in_w": 776, "online": True},
          {"sn": "XBBB222", "name": "ŽLUT VELKÁ", "wh": 768, "soc": 45, "in_w": 852, "online": True}]
    D = {"rivers": rv, "rv_cap": {"AAA111": {"chg": {"per100": 958}}, "BBB222": {"chg": {"per100": 906}}}}
    st = {"chg_first": ts - 60, "gen_ctl": {"first": ts - 1200}}
    H.rivers_charging = lambda dd: [r for r in rv if r["in_w"] > 20]
    E = H.chg_end(D, st, cfg, ts)
    assert E["k"] == "AAA111" and 25 * 60 < E["t"] - ts < 30 * 60, E
    assert "ČERV bude plná" in H.chg_end_txt(E)[1] and "min" not in H.chg_end_txt(E)[0], H.chg_end_txt(E)
    E2 = H.chg_end(D, {"gen_ctl": {"first": ts - 1200}}, cfg, ts)
    assert E2["k"] == "BBB222" and E2["t"] > E["t"], E2                         # obě do plna → poslední
    E3 = H.chg_end(dict(D, pig={"keep": 1, "t": ts}), st, cfg, ts)
    assert E3["k"] == "BBB222", E3                                              # „Nabíjet dál až do plna“
    rv[2]["in_w"] = 0
    E4 = H.chg_end(D, dict(st, chg_tgt=["AAA111", 80]), cfg, ts)
    assert E4["k"] == "AAA111" and E4["goal"] == 80, E4                         # jedna River → cíl
    rv[2]["in_w"], rv[1]["soc"] = 852, 96
    D["gen_plan"], D["todo_x"] = {"t": ts}, []
    H.rady_centra(D, st, t, cfg)
    x = [y for y in D["todo_x"] if y["tile"] == "gen"]
    assert len(x) == 1 and x[0]["at"] == H.chg_end(D, st, cfg, ts)["t"], D["todo_x"]
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert src.count('"fin": E["t"] if E else None') == 1 and "max(fins)" not in src and "min(fins)" not in src
    assert "asi 5 min vypni" not in src + web


@pravidlo
def a_zprava_o_konci_nabijeni_dnesni_vecer():
    """6.546 (Petr 28. 12. 21:03: „teď má plnější River 64 %!“ – zpráva „za 5 min vypni“ kvůli malé s 98 %): celý večer krok po kroku –
    zpráva přijde jednou, až zbývá asi 5 minut do plné velké River, a její čas je týž, jaký ukazuje stránka (gen_plan.fin)."""
    import types
    _reset()
    t0 = d(20, 42, den=28).timestamp(); clk = [t0]; msgs = []
    real_t = H.time
    fake = types.SimpleNamespace(**{k: getattr(real_t, k) for k in dir(real_t) if not k.startswith("_")})
    fake.time = lambda: clk[0]
    class Konec(Exception):
        pass

    def sl(s_):                                                             # jen první krok smyčky, další krok pustí test sám
        raise Konec
    fake.sleep = sl
    H.ntfy = lambda tp, title, msg, *a, **k: msgs.append((clk[0], title, msg))
    puv = {f: getattr(H, f) for f in ("pig_poll", "live_push", "pi_sched", "geo_poll", "read_ecoflow_app")}
    for f in puv:
        setattr(H, f, lambda *a, **k: None)
    cfg = dict(H.DEFAULTS, gen_rizeni=True, gen_palivo="benzin", gen_max_benzin_W=1800, gen_rezerva_W=100)
    st = {"chg_first": t0 - 60}; cap = {"AAA111": {"chg": {"per100": 958}}, "BBB222": {"chg": {"per100": 906}}}
    D = {"rv_cap": cap, "ef_gens": [{"gen": True, "online": True, "sn": "GEN", "gd": {"w": 1720, "motor": 1}}], "inverter": {"t": t0}}
    H.time = fake
    try:
        c, z, fins = 34.0, 12.0, []
        for i in range(60):
            now = datetime.fromtimestamp(clk[0], TZ); t1 = clk[0]
            m_on = (i // 3) % 2                                             # malá kolísá 98/99 % a chvílemi bere 100 W jako ve skutečnosti
            D["rivers"] = [{"sn": "RXSMALL1", "name": "malá", "wh": 256, "soc": 98 + m_on, "in_w": 100 if m_on else 0, "out_w": 4, "online": True, "src": "app"},
                           {"sn": "RXAAA111", "name": "ČERV. VELKÁ", "model": "River 2 Pro", "wh": 768, "soc": round(c), "in_w": 780, "out_w": 40, "online": True},
                           {"sn": "RXBBB222", "name": "ŽLUT VELKÁ", "model": "River 2 Pro", "wh": 768, "soc": round(z), "in_w": 856, "out_w": 0, "online": True}]
            D["inverter"]["t"] = t1
            try:
                H.gen_charge_ctl(D, st, now, "t", cfg)
            except Konec:
                pass
            fins.append((t1, D["gen_plan"].get("fin")))
            clk[0] = t1 + 60
            c, z = c + 780 / 958 * 100 / 60, z + 856 / 906 * 100 / 60
            if c >= 99:
                break
        konec = clk[0]
        m = [x for x in msgs if "vypni generátor" in x[1] and "skončilo" not in x[1]]
        assert len(m) == 1, msgs
        assert 180 <= konec - m[0][0] <= 420, (konec - m[0][0], m)
        f = next(v for t, v in fins if t == m[0][0])
        assert datetime.fromtimestamp(f, TZ).strftime("%H:%M") in m[0][1] and "ČERV" in m[0][2], (m, f)
        assert all(abs(v - konec) <= 240 for t, v in fins[3:]), [(round((t - t0) / 60), round((v - konec) / 60)) for t, v in fins]   # odhad celou dobu sedí
    finally:
        H.time = real_t
        for f, v in puv.items():
            setattr(H, f, v)


@pravidlo
def a_vydrz_vsude_stejna():
    """6.547 (Petr 28. 12.: „po padesáté ti říkám, že vše má jít z jednoho místa“): plán, rada, aplikace, dlaždice, předpovědi, hodinky
    i malá River říkají v každé situaci totéž (28. 12.: aplikace „do rána nevydrží“, hodinky „vydrží ✓“ pro stejnou River)."""
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    import vsechna_mista as V
    _reset()
    spatne = []
    with V.nahrad():
        for sit in V.SITUACE[::9 if not os.environ.get("VSE") else 1]:
            x = V.run(*sit)
            r = V.rozdily(x)
            if r:
                spatne.append((sit, r))
    assert not spatne, (len(spatne), spatne[:3])


@pravidlo
def a_spotreba_klid_a_doma():
    """6.548 / 6.550 (Petr 28.–29. 12.: „noc/jsem pryč počítat z průměru je pitomost“; „na spotřebu je jedno, z čeho jela chata … vypočítat
    to ze spotřeby ve Wh“): odběr ze zásuvek zvlášť v klidu a doma vzhůru, stejně ze soláru i z River; na % jen přes Wh, které River dodá."""
    now = d(22, 0, den=28); ts = now.timestamp()
    _reset()
    H.sleep_ivs = lambda c, n: [((d(0, 0, 1) + timedelta(days=x)).timestamp(), (d(9, 0, 1) + timedelta(days=x)).timestamp()) for x in range(0, 40)]
    H.away_list = lambda c, p, n, days=3, **k: [(d(17, 0, x), d(20, 0, x), 0) for x in range(10, 31)]
    cfg = dict(H.DEFAULTS, sirka=50.1, delka=14.5, zasuvky_river="2, 3, 6", zasuvka_menic="1")
    vys = []
    for zdroj in ("s", "r", "střídavě"):
        P, t = [], ts - 10 * 86400
        while t <= ts:
            x = datetime.fromtimestamp(t, TZ)
            w = 32 if x.hour < 9 or 17 <= x.hour < 20 else 60
            c = zdroj if zdroj != "střídavě" else ("s" if x.day % 2 else "r")
            P.append({"t": t, "cs": c, "tp": {"1": w} if c == "s" else {"2": w}})
            P.append({"t": t + 120, "rv": [{"k": "AAA111", "s": 50, "o": w}]})          # zápis jen z River (bez zásuvek) nic nepokazí
            t += 600
        D = {"points": P, "rivers": [], "days": {}}
        S = H.spotreba_stavu(D, cfg, now)
        vys.append((round(S["w_klid"]), round(S["w_doma"])))
    assert set(vys) == {(32, 60)}, vys
    M = H.energy_model(D, cfg, now)
    noc, vecer, pryc = d(3, 0, 29).timestamp(), d(22, 30, 28).timestamp(), d(18, 0, 29).timestamp()
    assert M["load_w"](noc) == M["load_w"](pryc) < M["load_w"](vecer)
    cap = H.rv_use_wh({"cap": 420, "n": 8}, 768)                    # 99 % o půlnoci, 9 h × 32 W z 420 Wh → v 9:00 asi 30 %
    assert 29 <= H.prubeh(lambda v, t_, dt: H.krok_rv(M, v, cap, t_, dt), 99, d(0, 0, 29).timestamp(), d(9, 0, 29).timestamp())[-1][1] <= 32
    D["points"] = []
    assert H.spotreba_stavu(D, cfg, now)["w_klid"] == S["w_klid"]


@pravidlo
def a_od_kdy_jede_z_river():
    """6.551 (Petr 29. 12.: hodinky „od 04:43 · 0,07 kWh“, přitom přepnul o půlnoci): „od“ i kWh od skutečného přepnutí, průměr W z 3 h."""
    now = d(7, 43, den=29).timestamp(); od = d(0, 3, den=29).timestamp()
    P, t = [], d(20, 3, den=28).timestamp()
    while t <= now:
        i = round((t - od) / 600)
        P.append({"t": t, "a": 0 if t < od else 2 if i == 20 else 24, "b": 30 if t < od else 34 if i < 2 else 0})   # první 2 body starý údaj ŽLUT, jednou lednice nebere
        P.append({"t": t + 60})
        t += 600
    f = lambda p: (p.get("a"), p.get("b") or 0)
    t0, wh, vals = H.od_prepnuti(P, now, 24, f)
    assert abs(t0 - od) <= 1200 and abs(wh - 24 * (now - t0) / 3600) < 3 and 17 <= len(vals) <= 19, (t0 - od, wh, len(vals))
    P += [{"t": now - 60 * m, "a": 0, "b": 0} for m in range(30, -1, -5)]
    assert H.od_prepnuti(sorted(P, key=lambda p: p["t"]), now + 60, 24, lambda p: (p.get("a") if p["t"] < now - 1800 or p.get("a") == 0 else None, 0))[0] > now - 1800


@pravidlo
def a_vydrz_pocita_jen_jedno_misto():
    """6.547: do kdy něco vydrží, smí počítat jen krok_sol / krok_rv (a plán, jehož průběh s nimi porovnává a_vydrz_vsude_stejna).
    Odběr chaty a výrobu z energy_model proto nesmí číst žádná jiná funkce; aplikace nepočítá výdrž vůbec."""
    import ast
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    smi = {"energy_model", "krok_sol", "krok_rv", "window_plan",
           "strict_floor", "river_surplus", "sun_for_river", "sol_run_ok",           # přebytek výroby a hranice (ne výdrž)
           "forecast", "day_outlook", "outlook", "river_supply", "river_runtimes"}   # jen součty a W k zobrazení
    jine = set()
    for f in ast.parse(src).body:
        if isinstance(f, ast.FunctionDef) and f.name not in smi:
            for n in ast.walk(f):
                if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value in ("load_w", "load_a", "load_z", "prod_ah", "idle_a"):
                    jine.add((f.name, n.lineno))
    assert not jine, sorted(jine)
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "dsg_min" not in web and "chg_min" not in web, "aplikace zase používá odhad River místo hlídače"
    f12 = web[web.index("function small12("):]
    assert "e.wh||256" not in f12[:f12.index("\n}")], "aplikace zase sama počítá výdrž malé River"


@pravidlo
def a_zdroj_a_nabijeni_radi_jen_centrum():
    """6.546 (Petr 28. 12.: „vše z jednoho místa, pokud neplatí výjimka“): radu, z čeho má chata jet a kdy nabíjet, smí dát jen centrum
    (plán, kroky plánu, nouze, rady_centra). Výjimky: porucha při běžícím nabíjení a palivo (okamžitá reakce), River bez spojení."""
    import ast
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read(); tree = ast.parse(src)
    smi = {"window_plan", "plan_card", "nouze", "rady_centra", "gen_charge_ctl", "read_ecoflow", "lpg_bottle", "water_remind", "todo_add"}
    spatne = []
    for f in tree.body:
        if not isinstance(f, ast.FunctionDef) or f.name in smi:
            continue
        for n in ast.walk(f):
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "todo_add":
                a = [ast.get_source_segment(src, x) or "" for x in n.args[3:]] + [ast.get_source_segment(src, k.value) or "" for k in n.keywords]
                if any(t in a for t in ('"rv"', '"sol"', '"gen"', '"charge"', '"switch"')) or len(n.args) < 5:
                    spatne.append((f.name, n.lineno))
    assert not spatne, spatne


@pravidlo
def a_rada_nabij_zmizi_kdyz_generator_bezi():
    """6.504 (Petr 24. 12.: „rada pusť generátor a zároveň ukazuje, že už je zapnutý – má vědět, že je neaktuální“): aplikace čte
    rady jen přes todoGet, které „nabij“ (act charge) skryje, když živá data ukazují běžící generátor; superstránka má u řádků act."""
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    i = web.index("function todoGet(d)"); tg = web[i:i + 700]
    assert "genLive(d)" in tg and 'x.act === "charge"' in tg, tg
    assert web.count("d.todo") == 1, "rady se čtou i mimo todoGet"
    H.TODO_RVN.clear(); n = d(10, 0, den=23); cfg = dict(H.DEFAULTS)
    _, s_ = H.todo_view({}, n, cfg, [{"txt": "nabij obě – pusť generátor teď", "act": "charge", "to": "all", "lvl": "warn", "tile": "rv"}], [])
    assert s_["rows"] and s_["rows"][0]["act"] == "charge", s_


@pravidlo
def d_rozhodni_sam():
    """6.505 (Petr 24. 12.: „první zákon je, že energie nedojde; šetřit solár až pod tím; plán nemůže znát, co budu dělat – ať mi
    dá na výběr: co navrhuje a jaké to má riziko“; „ano, udělej to všechno“): plán sám nerozhodne, když (t1) rezerva na spaní
    nevyjde a jde to s méně přepnutími, nebo (t2) vyjde jen se solárem přes šetření / dobíjení do plna. Jedna rada „rozhodni“
    s možnostmi a riziky; rady řetězu (přepni) se pak nedávají. Když jde nabíjet z generátoru, dilema není (radí nabít)."""
    data, out, w = plan(cas=d(22, 10, den=24), sol=52, rv=(46, 50), cur="r", zdroj="BBB222", slunce=0.0, karta=True)   # po okně generátoru
    r = [x for x in data["todo_x"] if x.get("act") == "decide"]
    o_ = r[0].get("opts") if r else None
    assert o_ and o_[0]["co"] == "V 00:00 přepni na ČERV." and o_[1]["co"] == "Teď přepni na ČERV, potom v 00:00 přepni na ŽLUT." \
        and "nejníž" in o_[0]["proc"] and r[0]["co"].startswith("Rozhodni"), [x["txt"] for x in data["todo_x"]]
    assert not any(x.get("act") == "switch" for x in data["todo_x"]), [x["txt"] for x in data["todo_x"]]
    data, out, w = plan(cas=d(22, 0, den=24), sol=95, rv=(10, 32), cur="r", zdroj="BBB222", slunce=0.0, karta=True,
                        data_navic={"fullplan": {"cur": 1}, "last_full": d(9).timestamp() - 8 * 86400})
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "decide"]
    assert r and "klesne na 5 %" in r[0] and "přepni na solár" in r[0] and "dobíjení solární baterie do plna se protáhne" in r[0], r


@pravidlo
def d_kdykoli_nepresahne_dalsi_krok():
    """6.505 (Petr 24. 12.: „kdykoli do 00:00 přepni na ČERV“ a zároveň „ve 22:00 přepni na ŽLUT“ – „ano“): „kdykoli do“ nikdy
    nepřesáhne čas dalšího kroku."""
    data, out, w = plan(cas=d(19, 23, den=24), sol=52, rv=(34, 38), cur="r", zdroj="BBB222", slunce=0.0, karta=True,
                        spani=[(d(0, 0, 25), d(9, 0, 25))], data_navic={"river_sup": {"sn": "BBB222", "until": d(8, 13, 25).timestamp()}})
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert not any(t.startswith("kdykoli do zítra 00:00 přepni na River ČERV") for t in r), r


@pravidlo
def a_rady_co_a_proc():
    """6.506 (Petr 24. 12.: „rady mají být návod – vždy 1. co udělat v tu dobu, 2. důvod nebo důsledky; zkratky, šipky, vlnovky
    – co znamená co?“): každá rada se rozloží na „co“ a „proč“, bez značek ~ → × ·; aplikace text rady skládá jen z co / proc."""
    T_ = []
    for kw in (dict(cas=d(10, 0, den=23), sol=40, rv=(21, 33), cur="r", zdroj="BBB222", slunce=0.0),
               dict(cas=d(22, 10, den=24), sol=52, rv=(46, 50), cur="r", zdroj="BBB222", slunce=0.0),
               dict(cas=d(8, 50, den=24), sol=80, rv=(5, 3), cur="r", zdroj="AAA111", slunce=0.0),
               dict(cas=d(12, 0, den=23), sol=70, rv=(60, 60), cur="s", zdroj="BBB222", slunce=4.0)):
        data, out, w = plan(karta=True, **kw)
        T_ += [x["txt"] for x in data["todo_x"]]
    assert T_
    for t in T_:
        co, pr = H.adv_split(t)
        assert co and co[-1] in ".?!" and not any(z in co + pr for z in ("~", "→", "×", " · ")), (t, co, pr)
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "function advHtml(co, proc, opts" in web and "advHtml(x.co || x.txt, x.proc, x.opts)" in web


@pravidlo
def d_nabijet_dokud_se_nabiji_obe():
    """6.508 (Petr 24. 12.: „teď nabít obě River, ale jen dokud se nabíjejí obě; pak přepojit, před spaním zpět – ráno větší
    rezerva; nebude se nabíjet nehospodárně jen jedna“; „vždy ne… když to nebude vadit v další době, proč ne; někdy ale bude
    nutné dobít obě i za cenu, že na konci jen jedna“): (7.24: energie přes noc nevydrží) → nabít teď
    obě; konec při první plné, když je to stejně bezpečné. Průběh nabíjení končí, jakmile je první River plná."""
    data, out, w = plan(karta=True, cas=d(20, 23, den=20), sol=55, rv=(8, 35), cur="r", zdroj="BBB222", nabiji=(),
                        pryc=[(d(15, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 21), d(9, 0, 21))])
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "charge"]
    assert len(r) == 1 and r[0].startswith("teď pusť generátor") and "dokud nebude první" in r[0], [x["txt"] for x in data["todo_x"]]
    g, rv = w.get("g") or [], w["rv"]
    ch = [k for k, x in enumerate(g) if x]
    # 6.509 (Petr 24. 12.: rada 76 %, průběh 71 % – „musí to poslouchat hlavní plán“): čas a stav druhé River v radě = průběh plánu
    # 6.511 (Petr 25. 12.: rada „ve 20:20 bude ČERV plná“, nabíjení přitom končilo ve 12:40): stav na konci TOHOTO nabíjení
    T9 = w["t"]; j9 = next(i for i in range(ch[0] + 1, len(g)) if not g[i])
    k2 = "AAA111" if rv["AAA111"][j9] < rv["BBB222"][j9] else "BBB222"
    exp_ = f"asi v {datetime.fromtimestamp(T9[j9], H.TZ):%H:%M} bude {'ŽLUT' if k2 == 'AAA111' else 'ČERV'} plná, " \
           f"{'ČERV' if k2 == 'AAA111' else 'ŽLUT'} bude mít asi {rv[k2][j9]:.0f} %"
    assert exp_ in r[0], (exp_, r[0])
    # 6.511 (Petr 25. 12.: „rada nabít River, ale bez malé – proč?“): malá, kterou plán potřebuje, je v radě jako jinde (6.464)
    dm, _, _ = plan(karta=True, cas=d(20, 23, den=20), sol=55, rv=(8, 35), cur="r", zdroj="BBB222", nabiji=(),
                    pryc=[(d(15, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 21), d(9, 0, 21))],
                    data_navic={"rivers": [{"sn": "SMALL1", "name": "malá", "wh": 256, "soc": 20, "online": True}], "sm_need": {"need": True}})
    rm = [x["txt"] for x in dm["todo_x"] if x.get("act") == "charge"]
    assert rm and "nabíjej obě velké River a malou (20 %), dokud nebude první velká plná" in rm[0], rm
    j = j9                                                    # krok, ve kterém je první plná a nabíjení skončilo
    assert ch and max(rv["AAA111"][j], rv["BBB222"][j]) >= 98.5 and min(rv["AAA111"][j], rv["BBB222"][j]) < 98.5, \
        (rv["AAA111"][j], rv["BBB222"][j])


@pravidlo
def d_konec_nabijeni_nezavisi_na_poradi():
    """6.512 (Petr 25. 12.: „ano“ – pravidlo „nabíjet obě, dokud se nabíjejí obě“): v posledním kroku nabíjení dostanou přírůstek
    obě River a teprve pak nabíjení skončí. Dřív podle náhodného pořadí (PYTHONHASHSEED) ŽLUT jednou 70 %, jednou 85 %."""
    import subprocess
    kod = ("import sys; sys.path.insert(0, 'tests'); sys.path.insert(0, '.'); import test_pravidla as T; d = T.d\n"
           "data, out, w = T.plan(cas=d(11, 30, den=20), sol=50, rv=(29, 17), cur='r', zdroj='BBB222', slunce=0.0, "
           "spani=[(d(0, 0, 21), d(9, 0, 21))])\n"
           "print([x['txt'] for x in data['todo_x'] if x.get('act') == 'charge'])")
    vys = set()
    for seed in ("1", "2", "3", "4", "5", "6"):
        r = subprocess.run([sys.executable, "-c", kod], cwd=ROOT, capture_output=True, text=True,
                           env=dict(os.environ, PYTHONHASHSEED=seed))
        vys.add(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
    assert len(vys) == 1, vys


@pravidlo
def a_kamery_spani_z_planu():
    """6.513 (Petr 25. 12.: kamery měly spaní 26. 12. do 09:00, plán a topení do 07:15 – odjezd v 07:45 spaní ukončí): kamery
    berou spaní z jednoho místa (sleep_ivs – stejně jako plán), ne vlastní výpočet."""
    import json as _j
    import urllib.request as _u
    sp = [(d(0, 0, den=21), d(7, 15, den=21))]
    data, _, _ = plan(cas=d(14, 0, den=20), spani=sp, pryc=[(d(7, 45, den=21), d(19, 45, den=21))])
    sent = []

    class _R:
        def read(self):
            return b""
    orig = _u.urlopen
    _u.urlopen = lambda req, timeout=None: (sent.append(req.data), _R())[1]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            H.pi_sched(data, {}, d(14, 0, den=20), "t", {"kamery": "VCHOD", "kamery_noc": "VCHOD", "sirka": 50.0, "delka": 14.4},
                       quiet=True)
    finally:
        _u.urlopen = orig
    S = _j.loads(sent[-1].decode())
    assert S["cam"]["sleep"] == [[int(a.timestamp()), int(b.timestamp())] for a, b in sp], S["cam"]["sleep"]


def _behy(w):
    g, t = w.get("g") or [], w.get("t") or []
    return [t[j] for j in range(len(g)) if g[j] and (j == 0 or not g[j - 1])]


@pravidlo
def d_nabijeni_jen_s_radou():
    """6.517 (Petr 25. 12.: „není pravidlo nabíjet jen jednou za den, to je nesmysl, to všude zruš“): odhad nabíjí jen když je to
    potřeba – jednou i víckrát – a každé nabíjení, se kterým počítá, má vlastní radu. Dřív po večerním nabíjení počítal potichu
    i s ranním: rada „ŽLUT vydrží, skončí asi na 40 %“ platila jen s generátorem v 07:15, který nikde neradil."""
    # dnešek 25. 12.: ČERV 79 %, ŽLUT 21 %, pryč 17–20 a zítra 7:45–19:45 → jedno večerní nabíjení obou do plna, ráno žádné
    P = [(d(17, 0, 20), d(20, 0, 20)), (d(7, 45, 21), d(19, 45, 21))]
    data, _, w = plan(karta=True, cas=d(17, 43, den=20), sol=99, rv=(79, 21), cur="r", zdroj="AAA111", pryc=P,
                      spani=[(d(0, 0, 21), d(7, 15, 21))], zatez_w=56.0)
    r = [x for x in data["todo_x"] if x.get("act") == "charge"]
    b = _behy(w)
    assert len(b) == 1 and len(r) == 1 and abs(b[0] - r[0]["at"]) <= 600, (b, [x["txt"] for x in r])
    assert datetime.fromtimestamp(b[0], TZ).day == 20 and "dokud nebude první" not in r[0]["txt"], r[0]["txt"]
    i = max(k for k, t in enumerate(w["t"]) if t <= d(22, 0, 20).timestamp())
    assert min(w["rv"]["AAA111"][i], w["rv"]["BBB222"][i]) >= 90, (w["rv"]["AAA111"][i], w["rv"]["BBB222"][i])
    lo = min(w["rv"][c][k] for k, c in enumerate(w["src"]) if c != "s" and w["st"][k] != "h")
    assert lo >= 15, lo
    # dvě potřebná nabíjení (večer a zítra ráno) → dvě rady a obě zůstanou i po sloučení rad
    data, _, w = plan(karta=True, cas=d(17, 23, den=20), sol=60, rv=(65, 12), cur="r", zdroj="AAA111", slunce=2.0,
                      pryc=[(d(9, 0, 21), d(21, 0, 21))], spani=[(d(0, 0, 21), d(8, 0, 21))])
    b = _behy(w)
    assert len(b) == 2, b
    with contextlib.redirect_stdout(io.StringIO()):
        H.build_todo(data, {}, d(17, 23, den=20), {"sirka": 50.0, "delka": 14.4}, "t")
    r = [x["at"] for x in data["todo"]["list"] + data["todo"]["later"] if x.get("act") == "charge"]
    assert len(r) == 2 and all(abs(x - y) <= 900 for x, y in zip(sorted(r), b)), (r, b)


@pravidlo
def d_nabijeni_jeden_vypocet():
    """6.518 (Petr 25. 12.: „pokud existuje místo, které něco počítá jinak, musíme ho opravit“): hledání plánu a průběh plánu počítají
    nabíjení stejně – když plán vychází, v průběhu žádná River, ze které chata jede, neklesne pod 5 %. Dřív hledání nabíjelo potichu
    i zítra ráno a průběh pak ukázal „ČERV dojde zítra 16:45“."""
    P = [(d(7, 45, 21), d(19, 45, 21))]
    lw = lambda t: 41.5 if P[0][0].timestamp() <= t < P[0][1].timestamp() else 66.0
    for cas, rv in ((d(20, 5, 20), (55, 21)), (d(21, 0, 20), (50, 21)), (d(17, 23, 20), (80, 21)), (d(11, 0, 20), (50, 50))):
        data, _, w = plan(karta=True, cas=cas, sol=99, rv=rv, cur="r", zdroj="AAA111", pryc=P, spani=[(d(0, 0, 21), d(7, 15, 21))], zatez_fn=lw)
        assert not w["nok"], (cas, rv)
        lo = min(w["rv"][c][k] for k, c in enumerate(w["src"]) if c != "s" and k < w["est"])
        assert lo >= 4.5, (cas, rv, lo, kroky_txt(w))
        assert not [x["txt"] for x in data["todo_x"] if x.get("act") == "dojde"], [x["txt"] for x in data["todo_x"]]


@pravidlo
def d_dalsi_nabijeni_ma_radu_hned():
    """6.519 (Petr 25. 12.: „takže tohle zapracuješ také?“): generátor běží dopoledne a plán potřebuje ještě večerní nabíjení → rada na
    něj hned, průběh plánu s ním počítá a aplikace ji neskryje (skrývá jen radu na nabíjení, které už běží – 6.504)."""
    data, _, w = plan(karta=True, cas=d(11, 0, 20), sol=60, rv=(80, 21), cur="r", zdroj="AAA111", slunce=2.0, zatez_w=60.0,
                      nabiji=("AAA111", "BBB222"), pryc=[(d(7, 45, 21), d(19, 45, 21))], spani=[(d(0, 0, 21), d(7, 15, 21))])
    r = [x for x in data["todo_x"] if x.get("act") == "charge"]
    assert len(r) == 1 and "pusť generátor znovu" in r[0]["txt"] and r[0].get("run"), [x["txt"] for x in data["todo_x"]]
    assert len(_behy(w)) == 2 and abs(_behy(w)[1] - r[0]["at"]) <= 600, _behy(w)
    assert min(w["rv"][c][k] for k, c in enumerate(w["src"]) if c != "s" and k < w["est"]) >= 4.5
    H.TODO_RVN.clear()
    bub, sup = H.todo_view({}, d(11, 0, 20), dict(H.DEFAULTS), [dict(r[0])], [])
    assert sup["rows"][0].get("run") and bub[0].get("run"), (bub, sup)
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert 'x.act === "charge" && !x.run' in web


@pravidlo
def d_nejpozdejsi_zacatek_neskace():
    """6.520 (Petr 25. 12.: „udělejme to jednodušší“): čas „nejpozději pusť generátor“ mezi běhy neskáče (dřív 21:23 → 20:01 → 21:15) –
    pozdější začátek platí, dokud nabíjení doběhne samo do konce okna, vydrží rezerva a nepřibude přepnutí."""
    lw = lambda t: 42.8 if d(7, 45, 21).timestamp() <= t < d(19, 45, 21).timestamp() else 67.9
    casy = []
    for i in range(18, 30):
        data, _, _ = plan(karta=True, cas=d(17, 0, 20) + timedelta(minutes=6 * i), sol=99, rv=(64 - i * 0.45, 21), cur="r", zdroj="AAA111",
                          pryc=[(d(16, 50, 20), d(20, 0, 20)), (d(7, 45, 21), d(19, 45, 21))], spani=[(d(0, 0, 21), d(7, 15, 21))], zatez_fn=lw)
        r = [x for x in data["todo_x"] if x.get("act") == "charge"]
        assert len(r) == 1, [x["txt"] for x in data["todo_x"]]
        casy.append(r[0]["at"])
    assert max(casy) - min(casy) <= 900, [datetime.fromtimestamp(x, TZ).strftime("%H:%M") for x in casy]


@pravidlo
def d_konec_nabijeni_raspberry_jako_rada():
    """6.521 (Petr 25. 12.: „ano“): Raspberry dostane konec nabíjení (při první plné / obě do plna) přesně podle nejbližší rady – z plánu
    i z odhadu. Dřív rada z odhadu „dokud se nabíjejí obě“ k Raspberry nedošla a zásuvka 7 se při první plné nevypnula."""
    lw = lambda t: 42.8 if d(7, 45, 21).timestamp() <= t < d(19, 45, 21).timestamp() else 67.9
    P = [(d(17, 0, 20), d(20, 0, 20)), (d(7, 45, 21), d(19, 45, 21))]
    sp = [(d(0, 0, 21), d(7, 15, 21))]
    odhad = dict(cas=d(19, 15, 20), sol=99, rv=(51, 21), cur="r", zdroj="AAA111", pryc=P, spani=sp, zatez_fn=lw)          # první plná
    hlavni = dict(odhad, cas=d(20, 2, 20), rv=(47, 21))
    vysl = set()
    for k in (odhad, hlavni, dict(odhad, cas=d(17, 43, 20), rv=(79, 21), zatez_fn=None, zatez_w=56.0)):
        for pred in ({}, {"chg_first": int(k["cas"].timestamp()) - 60}):
            st = dict(pred)
            data, _, _ = plan(karta=True, stav=st, **k)
            r = sorted((x for x in data["todo_x"] if x.get("act") == "charge"), key=lambda x: x["at"])
            prvni = "dokud nebude první" in r[0]["txt"]
            assert bool(st.get("chg_first")) == prvni, (r[0]["txt"], st.get("chg_first"))
            vysl.add(prvni)
    assert vysl == {True, False}
    # generátor běží → způsob, se kterým začal, se nemění
    st = {"gen_ctl": {"active": True}}
    plan(karta=True, stav=st, **odhad)
    assert not st.get("chg_first")


@pravidlo
def d_pred_odjezdem_jen_jedno_prepnuti():
    """6.522 (Petr 25. 12.: „vstanu v 5:30, odjíždím v 6:20 … tohle musíme ošetřit“): mezi probuzením a odjezdem kratším než hodina
    odhad přepne nejvýš jednou; rada nikdy netvrdí „vydrží“ u River, která skončí pod minimem."""
    def kratke(w):
        t, c = w["t"], w["src"]
        j = [i for i in range(1, len(c)) if c[i] != c[i - 1]]
        return [round((t[b] - t[a]) / 60) for a, b in zip(j, j[1:]) if t[b] - t[a] < 3600]
    # 5:30–6:20: dřív „05:30 ČERV, 06:10 solár“
    for sp, od, rv, w_ in (((5, 30), (6, 20), (30, 60), 60.0), ((7, 15), (7, 45), (10, 15), 40.0)):
        data, _, w = plan(karta=True, cas=d(22, 30, 20), sol=60, rv=rv, cur="r", zdroj="BBB222", slunce=1.0, zatez_w=w_,
                          pryc=[(d(*od, 21), d(19, 45, 21))], spani=[(d(0, 0, 21), d(*sp, 21))])
        assert not kratke(w), kroky_txt(w)
    data, _, _ = plan(karta=True, cas=d(14, 0, 20), sol=60, rv=(80, 21), cur="r", zdroj="AAA111", slunce=2.0, zatez_w=60.0,
                      pryc=[(d(4, 0, 21), d(23, 59, 21))], spani=[(d(0, 0, 21), d(3, 30, 21))])
    tx = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert any("nevydrží žádný zdroj" in x for x in tx) and not any("asi na -" in x or "odhad podle plánu" in x for x in tx), tx


@pravidlo
def d_superstranka_rady_nevytlaci_dlazdice():
    """6.525 (Petr 26. 12.: „jen tak dlouhý text v tom horním okně, aby nezmizely dlaždice dole; klidně rozbalovací“): rady mají jen zbylé
    místo, přebytek se sbalí a rozbalí tlačítkem přes animaci."""
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "#super>*{flex:none}#super>.supslot{position:relative;flex:0 1 auto" in web
    assert "function superFit(){}" not in web and re.search(r"function superDraw\(d, h\)\{[^}]*superHtml\(d, h\);[\s\S]{0,140}?superFit\(\);\n\}", web) and 'class="supbtn"' in web


@pravidlo
def d_nabit_i_v_kratke_chvili_doma():
    """6.524 (Petr 26. 12.: „ráno před odjezdem se nabije a je to“): v noci, kdy rezerva do návratu nevychází a doma jsem ráno jen
    půl hodiny (7:15–7:45), plán poradí ranní nabití obou – ne „Rozhodni“ – a rada řekne čísla bez nabíjení a s ním."""
    P = [(d(7, 45, 21), d(19, 45, 21))]
    lw = lambda t: 43.8 if P[0][0].timestamp() <= t < P[0][1].timestamp() else 67.0
    st = {}
    data, _, w = plan(karta=True, cas=d(23, 26, 20), sol=99, rv=(71, 89), cur="r", zdroj="AAA111", pryc=P, zatez_fn=lw, stav=st,
                      spani=[(d(0, 0, 21), d(7, 15, 21)), (d(0, 0, 22), d(9, 0, 22))])
    r = [x for x in data["todo_x"] if x.get("act") == "charge"]
    b = _behy(w)
    assert len(r) == 1 and "s nabíjením asi na" in r[0]["txt"], [x["txt"] for x in data["todo_x"]]
    assert len(b) == 1 and d(7, 15, 21).timestamp() <= b[0] < d(7, 45, 21).timestamp() and abs(b[0] - r[0]["at"]) <= 600, b
    assert not (data.get("wplan") or {}).get("decide")
    lo = min(w["rv"][c][k] for k, c in enumerate(w["src"]) if c != "s" and w["st"][k] != "h")
    assert lo >= 15, lo


@pravidlo
def r_zadna_zaporna_procenta():
    """6.523 (Petr 25. 12.: „ano“): prázdný zdroj je prázdný – při velké spotřebě rada nepíše záporná procenta ani # („ČERV klesne asi na −25 %“)."""
    import re as re_
    for cas, sol, cur, w_ in ((d(8, 0, 20), 99, "s", 110.0), (d(8, 0, 20), 99, "r", 160.0), (d(8, 0, 20), 99, "s", 160.0)):
        data, _, _ = plan(karta=True, cas=cas, sol=sol, rv=(79, 21), cur=cur, zdroj="AAA111", slunce=1.0, zatez_w=w_,
                          pryc=[(d(6, 20, 21), d(19, 45, 21))], spani=[(d(0, 0, 21), d(5, 30, 21))])
        z = [x["txt"] for x in data["todo_x"] if re_.search(r"asi (na )?[-−]\d", x["txt"])]
        assert not z, z


@pravidlo
def r_odhad_rika_duvod():
    """6.513 (Petr 25. 12.: rada „přepni na ČERV – odhad podle plánu“ neříkala proč; rada = co udělat + důvod): přepnutí z odhadu
    za plánem má důvod z téhož výpočtu, podle kterého odhad rozhodl."""
    P = [(d(17, 0, 20), d(20, 0, 20)), (d(7, 45, 21), d(19, 45, 21))]
    # 6.547: 20:20 (dřív 20:23) – odhad navazuje přesně na konec plánu
    # 6.516: večer se nabíjí (dřív noc na solár) – přepnutí z odhadu před zítřejším odjezdem s důvodem z výpočtu
    data, _, _ = plan(karta=True, cas=d(17, 23, den=20), sol=100, rv=(80, 25), cur="r", zdroj="BBB222", pryc=P, spani=[(d(0, 0, 21), d(7, 15, 21))],
                      zatez_w=60.0)
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert r == ["kdykoli do zítra 07:45 (před odjezdem) přepni na River ČERV – ŽLUT by do zítra 19:45 klesla asi na 0 %, "
                 "ČERV vydrží (skončí asi na 20 %)"], r
    c = [x["txt"] for x in data["todo_x"] if x.get("act") == "charge"]
    assert c and c[0].startswith("nejpozději v 20:20 pusť generátor a nabij ČERV a ŽLUT – bez nabíjení by ČERV do zítra 07:15 klesla"), c
    return
    # 6.515 (Petr 25. 12. „a“ – odhad nabíjí jen když by bez nabíjení nevydržela rezerva): bez nabíjení na noc ČERV, důvod z odhadu
    assert r == ["kdykoli do zítra 00:00 (před spaním) přepni na River ČERV – ŽLUT by do zítra 07:15 klesla asi na 0 %, "
                 "ČERV vydrží (skončí asi na 62 %)"], r
    data, _, _ = plan(karta=True, cas=d(14, 0, den=20), sol=50, rv=(95, 45), cur="r", zdroj="BBB222", pryc=P, spani=[(d(0, 0, 21), d(7, 15, 21))])
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "switch"]
    assert r == ["v 20:50 přepni na River ČERV – ŽLUT klesne asi na 15 %, ČERV má víc (asi 95 %)"], r


@pravidlo
def g_topeni_spani_z_planu():
    """6.513 (Petr 25. 12.: „ano“ – spaní z jednoho místa): topení bere spaní a vstávání ze sleep_ivs (jako plán) – odjezd během
    spaní spaní ukončí; dřív vlastní výpočet jen z nastavení."""
    now = d(14, 0, den=20)
    sp = [(d(0, 0, den=21).timestamp(), d(7, 15, den=21).timestamp())]
    o_ = (H.sleep_ivs, H.asleep)
    H.sleep_ivs = lambda c, n: sp
    H.asleep = lambda c, n: any(a <= n.timestamp() < b for a, b in sp)
    try:
        data = {"cool": {"T_now": 22.0, "k": 0.08, "trend": -0.5}}
        with contextlib.redirect_stdout(io.StringIO()):
            H.heat_plan(data, {}, now, "t", {"chladnuti_min_C": 19})
        h = data["heat"]
        assert (h["bed"], h["wake"]) == (int(sp[0][0]), int(sp[0][1])), (h["bed"], h["wake"])
        data = {"cool": {"T_now": 22.0, "k": 0.08, "trend": -0.5}}
        with contextlib.redirect_stdout(io.StringIO()):
            H.heat_plan(data, {}, d(7, 30, den=21), "t", {"chladnuti_min_C": 19})
        assert data["heat"]["state"] != "night", data["heat"]["state"]
    finally:
        H.sleep_ivs, H.asleep = o_


@pravidlo
def r_karta_planu_je_rada():
    """6.514 (Petr 25. 12.: karta „V 07:40 přepni na ČERV – odhad podle plánu“, rada „kdykoli do 07:45 … – ŽLUT by klesla …“; „jak si
    může cokoli v aplikaci odporovat? jak je možné, že vždy má být důvod a on tam není?“): řádek kroku na kartě Plán = text rady,
    každá rada má skutečný důvod a pojistka v Kontrole rad hlásí rozpor."""
    P = [(d(17, 0, 20), d(20, 0, 20)), (d(7, 45, 21), d(19, 45, 21))]
    data, _, _ = plan(karta=True, cas=d(17, 23, den=20), sol=100, rv=(80, 25), cur="r", zdroj="BBB222", pryc=P, spani=[(d(0, 0, 21), d(7, 15, 21))],
                      zatez_w=60.0)
    rad = {H.plain_cz(x["txt"]).lower() for x in data["todo_x"]}
    rows = [e["txt"] for e in data["plan_card"]["h24"] if e["k"] == "sw"]
    assert rows and all(r.lower() in rad for r in rows), (rows, rad)
    assert all("odhad podle plánu" not in r for r in rows), rows
    st = {}
    with contextlib.redirect_stdout(io.StringIO()) as b_:
        H.build_todo(data, st, d(14, 0, den=20), {"sirka": 50.0, "delka": 14.4}, "t")
    assert "Kontrola rad: OK" in b_.getvalue(), [l for l in b_.getvalue().splitlines() if "Kontrola" in l]
    data, _, _ = plan(karta=True, cas=d(17, 23, den=20), sol=100, rv=(80, 25), cur="r", zdroj="BBB222", pryc=P, spani=[(d(0, 0, 21), d(7, 15, 21))],
                      zatez_w=60.0)
    H.todo_add(data, 6, "zavři okno v pokoji – podle plánu", "warn", "heat")
    with contextlib.redirect_stdout(io.StringIO()) as b_:
        H.build_todo(data, {}, d(14, 0, den=20), {"sirka": 50.0, "delka": 14.4}, "t")
    assert "rada bez důvodu" in b_.getvalue(), [l for l in b_.getvalue().splitlines() if "Kontrola" in l]


@pravidlo
def b_verdikty_z_hlidace():
    """6.514 (Petr 25. 12.: audit B a C – „vše z jednoho rozhodovacího zdroje“): „pozor / problém“ rozhoduje hlídač (data.lv) podle
    jediné tabulky pravidel (lv_rules), živé hodnoty Raspberry podle téže tabulky (sched.rules); aplikace nemá vlastní hranice."""
    now = d(14, 0, den=20)
    ts = now.timestamp()
    cfg = {"teplomer_lednice": "LED", "teplomer_baterie": "BAT", "lednice_max_C": 8}
    data = {"inverter": {"t": ts, "th": [{"n": "LED", "t": 9.0, "tm": ts}, {"n": "BAT", "t": -1.0, "tm": ts}, {"n": "Pokoj", "t": 2.0, "tm": ts},
                                         {"n": "Stary", "t": 20.0, "tm": ts - 4000}],
                         "ph": {"b": 18, "t": 43, "c": False}, "rt": {"b": 24, "c": False}},
            "dq": {"rem": 150}, "rivers": [{"sn": "XXAAA111", "soc": 12}], "hq": {"pct": 28}, "gen_tank_est": {"pct": 15},
            "cons_cmp": {"now_wh": 2000, "typ_wh": 1000}, "last_full": ts - 15 * 86400, "pi": {"t": ts, "temp": 82}}
    with contextlib.redirect_stdout(io.StringIO()):
        H.levels(data, now, cfg)
    L = data["lv"]
    exp = {"th:LED": "crit", "th:BAT": "warn", "th:Stary": "none", "room_cold": "crit", "flip_b": "crit", "flip_t": "crit",
           "router": "crit", "data": "crit", "data_sup": "crit", "rv:AAA111": "crit", "sol": "crit", "fuel": "warn",
           "fuel_show": "show", "use_tile": "warn", "use_sup": "warn", "full": "warn", "pi_temp": "crit"}
    bad = {k: (L.get(k) or [None])[0] for k, v in exp.items() if (L.get(k) or [None])[0] != v}
    assert not bad, bad
    assert data["rules"]["fridge_C"] == 8 and data["rules"]["router_crit"] == 25
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    for pat in ("rt.b < 25", "Q.rem < 500", "soc <= 15", "M.av < 60", "v < -70 ? \"warn\"", "pct < 20 ?", "typ_wh*1.3", "typ_wh*1.5",
                "x.t <= 0 ? \"warn\"", "room.t < 3,", "S.temp >= 80", "S1.duty > S7.duty*1.4", "ph.b <= 20 ?", "d.hq.pct < 30",
                "plne_nabiti_dni ?? 14", "inw > 20", "mw > 3", "rw > 3"):
        assert pat not in web, f"aplikace má dál vlastní hranici: {pat}"
    pi = open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()
    assert "def pi_levels(rules" in pi and '"lv": lv_' in pi
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    assert 'S["rules"] = lv_rules(cfg)' in src and 'snap["lv"] = data["lv"]' in src


@pravidlo
def a_nocni_klid():
    """6.552 (Petr 29. 12.: „posílat mi upozornění, že až se probudím, je pekná pitomost“): ticho = spaní z plánu (dřív pevně 0:00–5:45)."""
    _reset()
    H.asleep, H.in_quiet, H.sleep_ivs = _ORIG["asleep"], _ORIG["in_quiet"], _ORIG["sleep_ivs"]
    H.away_list = lambda c, p, n, days=3, **k: []
    puv, wk = H.QUIET_CFG, H.wake_time
    try:
        H.QUIET_CFG = dict(H.DEFAULTS, spani="", chladnuti_spat="0:00")
        H.wake_time = lambda c, x: (9, 0) if x.day != 30 else (5, 30)
        for h, m, den, spim in ((3, 0, 29, 1), (8, 33, 29, 1), (8, 53, 29, 1), (9, 3, 29, 0), (23, 59, 29, 0), (5, 20, 30, 1), (5, 40, 30, 0)):
            assert H.in_quiet(d(h, m, den=den).timestamp()) == bool(spim), (h, m, den)
        # rada „po probuzení (09:00)“: v 8:33 nic (ani naléhavá), v 9:03 přijde; po návratu (jsem vzhůru) 30 min předem
        for cas, at, lvl, prijde in (((8, 33), (9, 0), "warn", 0), ((8, 33), (9, 0), "crit", 0), ((9, 3), None, "crit", 1), ((3, 0), None, "crit", 1), ((3, 0), None, "warn", 0), ((19, 40), (20, 0), "warn", 1)):
            now, ven = d(*cas, den=29), []
            H.ntfy = lambda t_, ti, m_="", *a, **k: ven.append(ti)
            H.time = types.SimpleNamespace(**{**{k: getattr(time, k) for k in dir(time) if not k.startswith("_")}, "time": lambda t_=now.timestamp(): t_})
            data = {"todo_x": [{"p": 5, "txt": "přepni na solár – důvod", "lvl": lvl, "tile": "sol", "act": "switch", "to": "s", "cat": 3,
                                **({"at": d(*at, den=29).timestamp()} if at else {})}]}
            H.build_todo(data, {}, now, H.QUIET_CFG, "t")
            assert bool(ven) == bool(prijde), (cas, at, lvl, ven)
    finally:
        H.QUIET_CFG, H.wake_time, H.time = puv, wk, time
        _reset()


@pravidlo
def d_varovani_pod_minimem():
    """6.526 (Petr 26. 12.): River, ze které jede chata během nepřítomnosti, klesne pod minimum plánu (5 %) → vždy varování (dřív až pod 1 %)."""
    for r in (76, 77, 78, 85):
        data, _, w = plan(karta=True, cas=d(7, 48, den=21), sol=99, rv=(r, 10), cur="r", zdroj="AAA111", zatez_w=55,
                          pryc=[(d(6, 30, den=21), d(19, 45, den=21))], spani=[(d(0, den=22), d(9, den=22))])
        lo = min(w["rv"][c][j] for j, (c, z) in enumerate(zip(w["src"], w["st"])) if c in w["rv"] and z != "h")
        dj = [x["txt"] for x in data["todo_x"] if x.get("act") == "dojde"]
        assert bool(dj) == (lo < 5) and (not dj or "pod 5 %" in dj[0]), (r, lo, dj)


@pravidlo
def z_dobiti_neodporuje_prepnuti():
    """6.526 (Petr 26. 12.): když se radí přepnout na solár teď, neříká se zároveň „nech chatu na River – dobití do plna“."""
    n = d(10, 0, den=23); ts = n.timestamp()
    sw = lambda at: {"txt": "přepni na solár", "act": "switch", "to": "s", "lvl": "warn", "at": at}
    for at, kde in ((None, False), (int(ts + 4 * 3600), True)):
        _, s_ = H.todo_view({"fullplan": {"cur": 1, "n": 3}}, n, dict(H.DEFAULTS), [sw(at)], [])
        assert bool(s_["fc"]) == kde, (at, s_)


@pravidlo
def s_river_ze_solaru_az_od_200_w():
    """6.526 (Petr 26. 12.): River ze soláru se radí jen když panely dají aspoň 200 W (nejmenší nabíjecí výkon), ne podle Wh."""
    ts = d(8, 0, den=21).timestamp()
    for w, je in ((150, False), (199, False), (201, True), (400, True)):
        M = {"ah_now": 50.0, "room": 0.0, "idle_a": 0.5, "load_a": lambda t: 2.0, "prod_ah": lambda t, dt, w=w: w / 12.4 * dt / 3600}
        assert (H.river_surplus(M, ts, ts + 6 * 3600) > 0) == je, w
        assert (H.river_surplus(M, ts, ts + 6 * 3600, (ts + 3600, ts + 6 * 3600)) > 0) == je, w
    M = {"ah_now": 0.0, "room": 500.0, "idle_a": 0.5, "load_a": lambda t: 2.0, "prod_ah": lambda t, dt: 400 / 12.4 * dt / 3600}
    assert H.river_surplus(M, ts, ts + 6 * 3600) == 0        # baterie se nejdřív dobije do plna


@pravidlo
def x_animace_24_h_od_ted():
    """6.527 (Petr 26. 12.): přehrávání plánu jede od teď 24 h a obnovení dat ho neutne; zápis kanystrů je v záložce ⛽ Benzín."""
    src = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert "if(c){ const n = el.querySelector(\".scard\"); if(n) n.replaceWith(c); }" in src
    assert src.count('superHtml(d, h)') - src.count('function superHtml(d, h)') == 1, "superstránku kreslí jen superDraw"
    assert "f.t <= now + 86400" in src
    i = src.index("function tanksHtml(d){"); j = src.index("if(!L.length) return st +", i)
    assert 'resHtml(d, "benzin")' in src[i:j]


@pravidlo
def n_rada_nabit_drzi():
    """6.528 (Petr 26. 12.: „hraniční stavy … vede to ke zmatku“): rada nabít z odhadu se objeví pod rezervou 15 %, ale zmizí až o 5 % nad ní."""
    def rada(w_, pamet):
        t = d(15, 3, den=20)
        st = {"est_chg": int(t.timestamp()) - 600} if pamet else {}
        data, _, _ = plan(karta=True, cas=t, sol=99, rv=(50, 100), cur="r", zdroj="AAA111", pryc=[(d(7, 45, den=20), d(19, 45, den=20))],
                          spani=[(d(0, den=21), d(9, den=21))], zatez_w=w_, slunce=2.0, stav=st)
        return any(x.get("act") == "charge" for x in data["todo_x"])
    W = range(57, 65)
    bez, s_ = [rada(w_, False) for w_ in W], [rada(w_, True) for w_ in W]
    assert all(b or not a for a, b in zip(bez, s_)), "držení nesmí radu nabít ubrat"
    assert sum(s_) > sum(bez), "na hranici rada drží"
    assert not s_[0], "když vychází s větší rezervou, rada zmizí"


@pravidlo
def n_plan_tesne_pred_navratem():
    """6.528: méně než 5 min do návratu / konce okna výpočet plánu nespadne (dřív IndexError a plán chyběl)."""
    for m_ in (41, 42, 43, 44):
        _, _, w = plan(karta=True, cas=d(19, m_, den=20), sol=99, rv=(24, 100), cur="r", zdroj="AAA111",
                       pryc=[(d(7, 45, den=20), d(19, 45, den=20))], spani=[(d(0, den=21), d(9, den=21))], zatez_w=52)
        assert w and w.get("t"), m_


@pravidlo
def r_zasuvka_odmita_spojeni_oslovit():
    """Raspberry 0.70 (Petr 29. 12.: „zásuvku se Raspberry musí naučit číst, je na Wi‑Fi“): zařízení Tapo, které odmítá port 80, se osloví
    (UDP 20002) a po otevření se v tomtéž čtení přečte; jedno místo; když se neotevře, důvod řekne, že spojení odmítá."""
    import importlib.util, json, zlib, urllib.error
    f = os.path.join(ROOT, "pi", "chata_pi.py")
    sp = importlib.util.spec_from_file_location("pi_w", f)
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    P.log = P.ev = lambda *a, **k: None
    q = bytearray(P.tdp_paket()); crc = bytes(q[12:16]); q[12:16] = bytes.fromhex("5A6B7C8D")
    assert crc == zlib.crc32(q).to_bytes(4, "big") and q[:4] == bytes([2, 0, 0, 1]) and int.from_bytes(q[4:6], "big") == len(q) - 16
    assert "BEGIN PUBLIC KEY" in json.loads(q[16:])["params"]["rsa_key"]
    kl, n = P.Klap("192.0.2.1", "a", "b"), []
    def post(path, body, cookie=None, timeout=8):
        n.append(path)
        if len(n) == 1:
            raise urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
        raise IOError("došlo k zásuvce")
    kl._post = post
    P.tapo_probud = lambda ip: (True, "")
    try: kl._handshake()
    except IOError as e: assert "došlo" in str(e) and len(n) == 2, (e, n)
    n.clear(); P.tapo_probud = lambda ip: (False, "na oslovení neodpověděla")
    try: kl._handshake(); assert False
    except ConnectionRefusedError as e: assert "odmítá spojení" in str(e)
    osl = []; P.tapo_oslov = lambda ip, s=None: osl.append(ip)            # 0.71: mlčí → oslovit bez čekání
    def mlci(*a, **k): raise urllib.error.URLError(TimeoutError("timed out"))
    kl._post = mlci
    try: kl._handshake(); assert False
    except urllib.error.URLError: assert osl == ["192.0.2.1"], osl
    src = open(f, encoding="utf-8").read()
    assert len(re.findall(r"create_connection\(\(\w+, 80\)", src)) == 2, "port 80 se zkouší jen přes tapo_port"


@pravidlo
def a_mala_nabit_kdyz_jsem_doma():
    """7.14 (Petr 30. 12.: „vždyť v 16 h odjíždím“; „plán by měl říct, kdy malou nabít – dnes večer“; „když jsem pryč, malá nebere nic“):
    čas startu tak, aby se celé nabíjení vešlo do doby doma; konec světel jako všude (vydrz_mala); stihne-li ji plánované nabíjení, žádná rada."""
    import re as _re
    dny = {(d(12) - timedelta(days=i)).strftime("%Y-%m-%d"): {"rv": {"SMALL1": {"s0": 80, "s": 46, "i": 0, "o": 5}}} for i in range(1, 9)}
    def beh(rv, sm, pryc):
        dt = {"rivers": [{"sn": "SMALL1", "name": "malá", "wh": 256, "soc": sm, "online": True}], "days": dny}
        dt, out, w = plan(cas=d(15), sol=60, rv=rv, cur="s", pryc=pryc, data_navic=dt, cfg_navic={"sirka": 49.9, "delka": 14.5})
        return dt, w, [x for x in (dt.get("todo_x") or []) if "malou River –" in str(x) or "malou River (" in str(x)]
    pr = [(d(16), d(19))]
    dt, w, r = beh((95, 95), 14, pr)                            # velké nabíjet netřeba → rada zvlášť, až po návratu
    assert not any(w["g"][:24]) and len(r) == 1, (r, w["g"][:40])
    m = _re.search(r"nejpozději v (\d\d):(\d\d).*kolem (\d\d):(\d\d)", str(r[0]))
    assert m, r
    od, do = int(m[1]) * 60 + int(m[2]), int(m[3]) * 60 + int(m[4])
    assert od >= 19 * 60 and od + 60 <= do, r
    t_lo = datetime.fromtimestamp(H.vydrz_mala(dt, {"sirka": 49.9, "delka": 14.5}, d(15)), TZ)
    assert f"{t_lo:%H:%M}" == f"{m[3]}:{m[4]}", "stejný konec světel jako v aplikaci"
    dt, w, r = beh((25, 25), 14, pr)                            # plán nabíjí velké po návratu → malá s nimi, bez zvláštní rady
    i = next(i for i, g in enumerate(w["g"]) if g)
    assert w["t"][i] < t_lo.timestamp() and not r, (r, datetime.fromtimestamp(w["t"][i], TZ))
    # pryč: nic nebere a zbylé hodiny kvůli tomu neberou víc
    T_ = [d(15).timestamp() + 600 * i for i in range(144)]
    ST = lambda p: ["s" if 0 <= datetime.fromtimestamp(t, TZ).hour < 9 else "a" if p and 16 <= datetime.fromtimestamp(t, TZ).hour < 19 else "h" for t in T_]
    dt = {"rivers": [{"sn": "SMALL1", "name": "malá", "wh": 256, "soc": 90, "online": True}], "days": dny}
    A, B = (H.small_plan(dt, {"sirka": 49.9, "delka": 14.5}, d(15), T_, ST(p), [""] * 144, tise=True) for p in (0, 1))
    assert max(A["w"]) == max(B["w"]) and not any(B["w"][6:24]) and B["soc"][-1] > A["soc"][-1] + 5, (max(A["w"]), max(B["w"]))


@pravidlo
def a_verze_raspberry_aktualni():
    """7.17 (Petr 30. 12.: „je tam číslo verze, ale nevím, jestli je aktuální“): nejnovější verzi říká hlídač, aplikace ji jen porovná."""
    dt = {"pi": {"ver": "0.79"}}
    H.pi_nova_verze(dt)
    nv = open(os.path.join(ROOT, "pi", "VERSION")).read().strip()
    assert dt["pi"]["nver"] == nv and f'VER = "{nv}"' in open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()
    H.pi_nova_verze({})


@pravidlo
def a_ochrana_dat():
    """7.16 / Raspberry 0.80 (Petr 30. 12.: „vyčerpal jsem 2 GB… nedostal jsem žádnou hlášku“; „Ano“; „když zbývá 300 MB, po každých 100 MB
    naléhavě, že je třeba dokoupit“): zpráva po 500 MB naléhavá a s viníkem, dokoupení od 300 MB, jedno zařízení přes 50 MB za hodinu."""
    import importlib.util
    zpr, puv, pq, pt = [], H.ntfy, H.in_quiet, H.time.time
    H.ntfy, H.in_quiet = (lambda t_, ti, m="", prio=3, *a, **k: zpr.append((ti, m, prio))), (lambda ts=None: True)
    cfg = {"data_limit_MB": 5000, "data_upozornit_MB": 500, "data_zbyva": "2026-12-30 21:14 | 1100"}
    t0, st = datetime(2026, 12, 30, 21, 30, tzinfo=TZ), {"fix_rt1209": 1}
    D = {"net": {"rt": 3e9}, "netd": {"T": 0, "K": 0}}
    dt = {"days": {"2026-12-30": D}, "netd_n": {"T": "telefon", "K": "kamera"}, "points": []}
    def beh(mi, dal, tel=0, **k):
        D["net"]["rt"] += dal * 1e6; D["netd"]["T"] += tel * 1e6; D["netd"]["K"] += (dal - tel) * 1e6
        n = t0 + timedelta(minutes=mi); H.time.time = lambda: n.timestamp()
        zpr.clear()
        if "dh" in k:
            dt["rt_devs"] = {"t": n.timestamp() - k.get("st", 60), "dh": k["dh"]}
        with contextlib.redirect_stdout(io.StringIO()):
            H.data_quota(dt, st, n, cfg, "t")
        return [z[0] for z in zpr]
    try:
        assert beh(0, 0) == [] and dt["dq"]["rem"] == 1100, "nový stav od operátora platí a nic nehlásí"
        r = beh(10, 150, 120); assert r == ["📶 Zkontroluj, kdo stahuje data – vyčerpáno 4,0 GB z 5 GB"] or r == ["📶 Zkontroluj, kdo stahuje data – vyčerpáno 4,1 GB z 5 GB"], r
        assert "zařízení telefon: 120 MB" in zpr[0][1] and zpr[0][2] == 5
        assert len(beh(21, 1)) == 1, "opakuje se"
        st["al"]["data"]["ack"] = True; assert beh(32, 1) == [] and beh(43, 1) == [] and "data" not in st["al"], "po Řeším ticho"
        assert beh(50, 640) == ["📶 Zkontroluj, kdo stahuje data – vyčerpáno 4,7 GB z 5 GB"] or zpr[0][0].startswith("📶 Dokup"), zpr
        beh(55, 0); zb = dt["dq"]["rem"]
        for cil in (290, 190, 90, 0):                       # po každých 100 MB, i když je předchozí potvrzená
            if st["al"].get("data"): st["al"]["data"]["ack"] = True
            r = beh(56 + (300 - cil) / 10, dt["dq"]["rem"] - cil); assert r == [f"📶 Dokup data pro Wi‑Fi chaty – zbývá {cil} MB"], (cil, r, zb)
        cfg["data_zbyva"] = "2026-12-30 23:00 | 2000"
        assert beh(100, 0) == [] and "data" not in st["al"], "po dokoupení a zápisu stavu konec"
        assert beh(110, 0, dh=[["x", "T", 60.0, 20.0]]) == ["📶 Odpoj telefon od Wi‑Fi chaty"] and "60 MB, zbývá 2000 MB do 12. 1." in zpr[0][1]
        assert len(beh(121, 0, dh=[["x", "T", 90.0, 30.0]])) == 1, "opakuje se, dokud stahuje"
        beh(130, 0, dh=[["x", "T", 90.0, 0.0]]); assert "data_dev" not in st["al"]
        assert beh(140, 0, dh=[["x", "K", 49.0, 9.0]]) == [] and beh(150, 0, dh=[["x", "T", 90.0, 9.0]], st=2000) == []
    finally:
        H.ntfy, H.in_quiet, H.time.time = puv, pq, pt
    sp = importlib.util.spec_from_file_location("pi_da", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    L, u = [], [1051e6]
    P.log = P.ev = lambda *a, **k: None
    P.conf, P.dispatch = (lambda: {"ROUTER_PASSWORD": "x"}), (lambda *a, **k: L.append("hlídač"))
    P.router_read = lambda h, pw: {"dt": 1, "devs": [{"n": "tel", "mac": "T", "u": u[0]}, {"n": "k", "mac": "K", "u": 5e6}]}
    pk = types.SimpleNamespace(send=lambda: L.append("balík"), last=0, rt=None, rt_t=0)
    W = P.DataW({"sched": {"dmb": 50}}, pk, types.SimpleNamespace(subnet=lambda: "192.0.2."))
    W.step(10000); assert pk.rt["dh"] == [] and not L, "staré počítadlo není stahování"
    u[0] += 30e6; W.step(10120); assert pk.rt["dh"] == [["tel", "T", 30.0, 30.0]] and not L
    u[0] += 30e6; W.step(10240); assert L == ["balík", "hlídač"]
    W.step(10360); assert len(L) == 2, "hlídače spouštět nejvýš 1× za 10 min"
    u[0] = 1e6; W.step(10480); assert pk.rt["dh"][0][2] == 61.0, "vynulované počítadlo"
    W.step(15000); assert pk.rt["dh"] == []


@pravidlo
def a_vypnuta_zasuvka_lednice():
    """7.13 (Petr 30. 12.: „Vypnul jsem ji já omylem“ + „Ano“): vypnutá zásuvka lednice ve dvou měřeních po sobě = naléhavá zpráva, která
    se opakuje i ve spaní, dokud ji nezapne; je i v jediném seznamu problémů a na dlaždici. Nepřečtená zásuvka nic nemění."""
    zpr, puv, pq, pt = [], H.ntfy, H.in_quiet, H.time.time
    H.ntfy, H.in_quiet = (lambda t_, ti, m="", *a, **k: zpr.append((ti, m))), (lambda ts=None: True)
    st, dt, t0 = {}, {}, d(12, 0)
    def beh(mi, mer, **p):
        n = t0 + timedelta(minutes=mi); H.time.time = lambda: n.timestamp()
        dt["inverter"] = {"t": mer, "tp": [{"ip": "4", "n": "(4) Lednice (R)", **p}]}
        with contextlib.redirect_stdout(io.StringIO()):
            H.fridge_check(dt, st, n, "t", {"zasuvka_lednice": "4"})
        return dt["fridge"]["state"]
    try:
        assert beh(0, 1, on=1, w=45) == "ok" and beh(10, 2, on=0, w=0) == "ok" and beh(12, 2, on=0, w=0) == "ok" and not zpr, "jedno měření nestačí"
        assert beh(20, 3, on=0, w=0) == "vyp" and zpr == [("🧊 Zapni zásuvku lednice (4)", "Je vypnutá, lednice nechladí a jídlo se může zkazit.")], zpr
        with contextlib.redirect_stdout(io.StringIO()):
            H.problemy(dt, st, t0, {})
        assert any(x["k"] == "fridge_vyp" and x["lvl"] == "crit" and x["tile"] == "fridge" for x in dt["prob"])
        beh(31, 4, on=0, w=0); beh(42, 5, off=1); assert len(zpr) == 3 and dt["fridge"]["state"] == "vyp", "opakuje se"
        zpr.clear(); assert beh(50, 6, on=1, w=60) == "ok" and "fridge_vyp" not in st["al"]
        beh(60, 7, on=0); assert beh(70, 8, on=1, w=0) == "ok" and beh(80, 9, on=0) == "ok" and not zpr, "počítá se znovu od nuly"
    finally:
        H.ntfy, H.in_quiet, H.time.time = puv, pq, pt


@pravidlo
def a_zasuvka_bez_mereni_neni_nula():
    """7.12 (Petr 30. 12.: „Zásuvka 8 neměří, neumí to – uprav to“): „je zapnutá, ale nic nebere“ jen u zásuvky, která spotřebu měří."""
    puv, H.alarm, ma = H.alarm, lambda st, t, k, on, *a, **kw: ma.append(on), []
    try:
        for w, cek in ((None, False), (0, True), (3, True), (150, False)):
            st, x = {}, {"ip": "8", "on": 1, **({} if w is None else {"w": w})}
            for mi in (0, 12):
                n = d(12, 0) + timedelta(minutes=mi); ma.clear()
                with contextlib.redirect_stdout(io.StringIO()):
                    H.rsol_rules({"pi_pkts": [{"ts": n.timestamp(), "tp": [x]}]}, st, n, "t", {"zasuvka_rv_solar": 8})
            assert ma == [cek], (w, ma)
    finally:
        H.alarm = puv


@pravidlo
def a_obycejne_vypnuti_raspberry():
    """7.19 / Raspberry 0.82 (Petr 31. 12.: „co může být těžkého na normálním korektním vypnutí?“; „Ano“): jen obyčejné vypnutí systému, žádné
    zamykání karty; stejná cesta jako restart."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("pi_vy", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    L = []
    P.log = P.ev = lambda *a, **k: None
    P.time, P._sh = types.SimpleNamespace(time=time.time, sleep=lambda s: None), (lambda c, *a: L.append(c))
    r = P.Relay.__new__(P.Relay); r.send = lambda o: L.append(o["pid"]["ctl"])
    r.ctl("vypni"); assert L == ["vypni", ["systemctl", "poweroff"]], L
    L.clear(); r.ctl("reboot"); assert L == ["reboot", ["systemctl", "reboot"]], L
    V = lambda n, l=(): H.todo_view({"rivers": []}, d(12, 0), {"sirka": 50, "delka": 14}, n, list(l))[1]["vyp"]
    R = lambda a: [{"lvl": "warn", "txt": "Přepni na solár.", "act": a, "tile": "sol"}]
    assert V(R("switch")) == 1 and V(R("decide")) == 1 and not V(R("charge")) and not V([], [dict(R("switch")[0], at=d(20, 0).timestamp())])
    assert "sysrq" not in open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()


@pravidlo
def a_svetla_ve_stejne_kontrole():
    """7.10 / Raspberry 0.77 (Petr 30. 12.: „Ano“ – S1 a S2 nešly 8 h ovládat a hlídač mlčel): světlo, které zmizí nebo odmítá přihlášení, je
    jednou ohlášené, i s tím, co udělat; odmítající zásuvka má stejnou radu a přijde jednou, lednice se opakuje."""
    import importlib.util, time as _t
    cfg, zpr = {"zasuvky_stale": "4, 5", "zasuvky_stale_min": 8, "zasuvka_lednice": 4}, []
    puv, H.ntfy, pa = H.ntfy, lambda t_, ti, m="", *a, **k: zpr.append((ti, m)), H.in_quiet
    H.in_quiet, puv_t = (lambda ts=None: False), H.time.time
    D = lambda n, i, **k: {"n": n, "ip": i, "mac": f"M{i}", "on": 0, **k}
    vse = [D("(4) Lednice", "4"), D("(5) router", "5"), D("(S1) pokoj (R)", "100", lt=1), D("(S2) loznice svetlo (R)", "101", lt=1)]
    t0 = d(12, 0)
    def beh(st, mi, tp, ne=None):
        n = t0 + timedelta(minutes=mi)
        H.time.time = lambda: n.timestamp()
        dt = {"inverter": {"t": int(n.timestamp()), "tp": tp, "tpne": ne or []}}
        with contextlib.redirect_stdout(io.StringIO()):
            H.plug_watch(dt, st, n, "t", cfg)
        return dt["plug_miss"]
    try:
        st = {}
        assert beh(st, 0, vse) == [] and not zpr
        for mi in (10, 20, 30, 40, 60, 90):                # S2 odmítá pod jinou adresou, pozná se podle MAC
            beh(st, mi, vse[:3], [["192.168.0.77", "M101", "nesedí"]])
        assert len(zpr) == 1 and zpr[0][0] == "💡 Odeber a znovu přidej v Tapo světlo (S2) loznice svetlo" and "ho odeber a znovu přidej" in zpr[0][1], zpr
        assert "má proud" not in zpr[0][1]
        zpr.clear(); assert beh(st, 100, vse) == [] and len(zpr) == 1 and "zase" in zpr[0][0]
        for i, kolik in ((1, 1), (0, 5)):                  # router odmítá → jednou; lednice → opakovaně
            st, _ = {}, zpr.clear(); beh(st, 0, vse)
            for mi in (10, 20, 31, 42, 53, 64):
                beh(st, mi, [x for x in vse if x is not vse[i]] + [dict(vse[i], err="OSError dosavadní přihlášení: HTTP 403, nové: x")])
            assert len(zpr) == kolik and "ji odeber a znovu přidej" in zpr[0][1], (i, zpr)
        st, _ = {}, zpr.clear(); beh(st, 0, vse)
        for mi in (10, 20): beh(st, mi, vse[:2])
        assert len(zpr) == 1 and zpr[0][0] == "💡 Zkontroluj 2 světla – nejdou ovládat" and "mají proud" in zpr[0][1] and "odeber" not in zpr[0][1], zpr
    finally:
        H.ntfy, H.in_quiet, H.time.time = puv, pa, puv_t
    sp = importlib.util.spec_from_file_location("pi_ne", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    P.log = P.ev = lambda *a, **k: None
    st = {"tapo": {"s1": {"ip": "1", "name": "(S1) x", "lt": 1}, "7": {"ip": "2", "name": "(7) y"}}}
    T, hl = P.Tapo(st), []
    T.find_new = lambda why="": hl.append(why)
    T.hledat_chybejici(); assert not hl
    del T.dev["7"]; T.hledat_chybejici(); assert not hl, "zásuvky se kvůli tomu nehledají"
    del T.dev["s1"]; T.hledat_chybejici(); T.hledat_chybejici(); assert len(hl) == 1, "1× za 10 min"
    kl = P.Klap("192.0.2.9", "a", "b")
    kl._post = lambda *a, **k: (403, b"", None)
    def nejde(*a): raise IOError("ne")
    P.Tpap = type("X", (), {"__init__": lambda s, *a: None, "login": nejde})
    try: kl._handshake(); assert False
    except IOError as e: assert "přihlášení: HTTP 403" in str(e), e
    assert T.odmita()[0][0] == "192.0.2.9" and "403" in T.odmita()[0][2]


@pravidlo
def r_svetlo_na_prijezd_podle_kamery():
    """Raspberry 0.65 (Petr 26. 12.: „jakmile kamera zachytí, rozsvítit“): za tmy a pryč pohyb u vchodu → terasa; po plánovaném návratu
    kamera čeká na první pohyb; ve dne, doma, ve spaní a hned po přepnutí světla nic."""
    import importlib.util, threading
    sp = importlib.util.spec_from_file_location("pi_t", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    P.log = P.ev = lambda *a, **k: None
    t = lambda h, m=0, den=27: d(h, m, den=den).timestamp()
    S = {"t": t(8), "vit": {"light": "(S4) terasa", "po": 20, "cam": "VCHOD", "dark": [[t(16), t(8, 0, 28)]]},
         "cam": {"all": ["IN CAMERA", "VCHOD", "OKO"], "night": ["IN CAMERA", "VCHOD"], "away": [[t(9), t(20)]], "sleep": [[t(0, 0, 28), t(9, 0, 28)]]}}
    class Tp: light_t = 0
    class Li: vit_off = None
    st, tp, li = {"sched": S}, Tp(), Li()
    cams = P.Cams(st, tp); w = P.CamWatch(st, tp, cams, li); P.CAMW = w
    soukr = lambda x: cams.want(x)[0]["vchod"]
    assert not w.hit("pohyb", t(12)), "ve dne nic"
    assert not soukr(t(17)) and w.hit("pohyb", t(17)), "pryč za tmy → světlo"
    # 0.69 (Petr 28. 12.): kamera → 5 min, telefon → 20 min
    import time as _t
    class Ta:
        def set(self, *a): return 1
    class Re:
        def send_lights(self): pass
    for tel, mi in ((False, 5), (True, 20)):
        L_ = P.Lights({"sched": {"vit": {"light": "x", "po": 20, "po_cam": 5, "dark": [[0, 9e9]]}}}, Ta(), Re())
        L_.welcome("t", phone=tel)
        assert abs(L_.vit_off[0] - _t.time() - mi * 60) < 5, (tel, L_.vit_off)
    assert not soukr(t(20, 30)), "pozdní příjezd: kamera čeká i po plánovaném návratu"
    assert cams.want(t(20, 30))[0]["oko"], "ostatní kamery po návratu vypnuté"
    tp.light_t = t(20, 40); assert not w.hit("pohyb", t(20, 40) + 5), "přepnutí světla není pohyb"
    assert not soukr(t(20, 41)) and w.hit("pohyb", t(20, 45)), "příjezd → světlo"
    assert soukr(t(20, 46)) and not w.hit("pohyb", t(21)), "doma: kamera vypnutá, nic nerozsvěcí"
    assert not soukr(t(1, 0, 28)) and not w.hit("pohyb", t(1, 0, 28)), "spaní: kamera zapnutá, jen zápis"
    w.test_to = t(21, 5); assert not soukr(t(21, 1)) and w.hit("pohyb", t(21, 2)) and soukr(t(21, 6)), "zkouška z aplikace: 5 min jako příjezd"
    li.vit_off = (t(23), "x"); st["arr"] = 0; assert not w.hit("pohyb", t(18)), "už svítí"


@pravidlo
def d_nabita_river_ceka_druha_na_cil():
    """6.532 (Petr 26. 12.: „stačí nabít tak, aby červená vydržela do půlnoci“, „za plně nabitý považujme i 95 %“): jedna River ≥ 95 % →
    druhá jen na 15 % + spotřeba chaty do nejbližšího spaní / odjezdu; obě pod 95 % → bez cíle, obě spolu."""
    k = dict(karta=True, sol=50, cur="r", zdroj="AAA111", spani=[(d(0, 0, 21), d(9, 0, 21))], zatez_w=66, slunce=2.0)
    st = {}
    data, _, _ = plan(cas=d(19, 17, 20), rv=(15, 100), stav=st, **k)                    # v radě: cíl od rady (20:00), pro Raspberry: při startu teď
    r = min((x for x in data["todo_x"] if x.get("act") == "charge"), key=lambda x: x["at"])
    assert "nabij ČERV asi na 45 %, ať vydrží do" in r["txt"] and "skončí samo" in r["txt"], r["txt"]
    assert st.get("chg_tgt") == ["AAA111", 55], st.get("chg_tgt")
    k["cas"] = d(20, 17, 20)
    st = {}
    plan(rv=(20, 100), stav=st, **dict(k, sol=100))                                     # Petrův večer: stačí 45 %
    assert st.get("chg_tgt") == ["AAA111", 45], st.get("chg_tgt")
    st = {}
    plan(rv=(20, 94), stav=st, **k)
    assert not st.get("chg_tgt"), st.get("chg_tgt")
    # Raspberry nabíjení ukončilo → hlídač to ví; tlačítko „Nabíjet dál až do plna“ → žádný konec podle plánu
    n = 1_000_000
    assert H.pi_end({"pig": {"t": n - 30, "end": 1}}, n) and not H.pi_end({"pig": {"t": n - 600, "end": 1}}, n)
    assert H.pi_keep({"pig": {"t": n - 30, "keep": 1}}, n) and not H.pi_keep({"pig": {"t": n - 30}}, n)


@pravidlo
def d_konec_nabijeni_v_raspberry():
    """Raspberry 0.67: jediné místo konce nabíjení – dvě pod 95 % → první plná (jen když to plán chce), jedna → cíl z plánu."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("pi_e", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    def konec(zac, ted, first, tgt=None):
        w = P.Pwr.__new__(P.Pwr)
        w.soc0, w.socs, w.seen = dict(zac), dict(ted), {k: 1 for k in zac}
        return bool(w.end_why(first, tgt))
    assert konec({"xC": 60, "xZ": 80}, {"xC": 80, "xZ": 99}, True)
    assert not konec({"xC": 60, "xZ": 80}, {"xC": 80, "xZ": 99}, False)
    assert not konec({"xC": 40, "xZ": 100}, {"xC": 44, "xZ": 100}, True, ["C", 45]), "nabitá River nesmí ukončit nabíjení hned"
    assert konec({"xC": 40, "xZ": 100}, {"xC": 45, "xZ": 100}, True, ["C", 45])
    assert not konec({"xC": 40, "xZ": 100}, {"xC": 90, "xZ": 100}, True, None)


@pravidlo
def r_pozdejsi_kroky_vsechny_a_podle_casu():
    """6.533 (Petr 26. 12.: „odstraníme bod 5“, „ano“): dvě přepnutí na tutéž River v jinou dobu jsou dvě rady (dřív se druhá smazala –
    stejná první tři slova „kdykoli do zítra“); „Později“ je celé a podle času."""
    t = d(20, 0, 20)
    at = lambda h, den: int(d(h, 0, den).timestamp())
    X = [("kdykoli do zítra 00:00 (před spaním) přepni na River ŽLUT – ČERV by nevydržela", "switch", "BBB222", at(0, 21)),
         ("kdykoli do zítra 17:00 (před odjezdem) přepni na River ŽLUT – solár by klesl", "switch", "BBB222", at(17, 21)),
         ("nejpozději zítra v 16:00 pusť generátor a nabij ČERV a ŽLUT – vydrží", "charge", "all", at(16, 21)),
         ("zítra v 09:50 přepni na solár – panely vyrábějí", "switch", "s", at(9, 21)),
         ("zítra v 12:00 přepni na River ČERV – solár by klesl", "switch", "AAA111", at(12, 21)),
         ("zítra v 14:00 přepni na solár – panely zase vyrábějí", "switch", "s", at(14, 21))]
    data = {"todo_x": [{"p": 7 if a == "charge" else 6, "txt": x, "lvl": "warn", "tile": "rv", "act": a, "to": to, "at": c, "cat": 3} for x, a, to, c in X]}
    data["todo_x"].append(dict(data["todo_x"][0]))                                      # skutečná kopie → jednou
    nb = H.next_block
    H.next_block = lambda c, n: at(0, 21)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            H.build_todo(data, {}, t, {**H.DEFAULTS, "sirka": 50.0, "delka": 14.4}, "t")
    finally:
        H.next_block = nb
    assert [x["at"] for x in data["todo"]["list"]] == [at(0, 21)]
    assert [x["at"] for x in data["todo"]["later"]] == [at(9, 21), at(12, 21), at(14, 21), at(16, 21), at(17, 21)], [x["txt"][:40] for x in data["todo"]["later"]]


@pravidlo
def d_odhad_na_solar_aspon_na_2_h():
    """6.534 (Petr 27. 12.: „ano“): slabý solár u hranice 35 # – odhad na něj přejde, jen když na něm chata vydrží aspoň 2 h
    (dřív 1 h: 11:10 solár → 12:30 ŽLUT → 13:30 solár → 15:00 ČERV kvůli dvěma #)."""
    _, _, w = plan(karta=True, cas=d(16, 45, 20), sol=35, rv=(80, 21), cur="s", zdroj="AAA111", pryc=[],
                   spani=[(d(0, 0, 20), d(9, 0, 20)), (d(0, 0, 21), d(9, 0, 21))], zatez_w=40, slunce=2.0)
    k = kroky(w)
    useky = [(b[0] - a[0]) / 3600 for a, b in zip(k, k[1:]) if a[1] == "s" and a[0] > d(9, 0, 21).timestamp()]
    assert all(h >= 1.9 for h in useky), kroky_txt(w)
    assert sum(t > d(9, 0, 21).timestamp() for t, c in k) <= 2, kroky_txt(w)


@pravidlo
def d_stejne_moznosti_prepnout_az_pred_spanim():
    """6.535 (Petr 27. 12.: „udělej“): přepnout ve 22:00 nebo až před spaním vychází úplně stejně → až před spaním, ne dvakrát za 2 h."""
    _, _, w = plan(karta=True, cas=d(20, 23, 20), sol=60, rv=(80, 21), cur="s", zdroj="AAA111", pryc=[],
                   spani=[(d(0, 0, 20), d(9, 0, 20)), (d(0, 0, 21), d(9, 0, 21))], zatez_w=64, slunce=2.0)
    k = [(t, c) for t, c in kroky(w) if t <= d(1, 0, 21).timestamp()]
    assert [c for _, c in k] == ["BBB222", "AAA111"] and k[1][0] >= d(23, 50, 20).timestamp(), kroky_txt(w)


@pravidlo
def d_nabijeni_jen_kvuli_tomu_co_prijde_po_nem():
    """6.536 (Petr 27. 12.: „nejpozději zítra v 12:20 nabij – bez nabíjení by ČERV do zítra 08:50 klesla“): nabíjení, které přijde až po
    nedostatku a dál už není potřeba, se neradí."""
    k = dict(karta=True, sol=60, cur="r", zdroj="AAA111", pryc=[], spani=[(d(0, 0, 20), d(9, 0, 20)), (d(0, 0, 21), d(9, 0, 21))], zatez_w=40, slunce=2.0)
    data, _, _ = plan(cas=d(12, 0, 20), rv=(50, 50), **k)
    r = [x["txt"] for x in data["todo_x"] if x.get("act") == "charge"]
    assert not r, r


@pravidlo
def d_duvod_konce_solaru_a_nabiti_na_karte():
    """6.536 (Petr 27. 12.: „solár má 95 #, tak pod jakou hranici?“, „jak se z 6 % stane 39 %?“): důvod bez „pod hranici“ a u úseku
    s nabíjením, na kolik generátor River nabije."""
    data, _, _ = plan(karta=True, cas=d(16, 3, 20), sol=95, rv=(26, 7), cur="s", zdroj="AAA111", pryc=[(d(17, 0, 20), d(20, 0, 20))],
                      spani=[(d(0, 0, 20), d(9, 0, 20)), (d(0, 0, 21), d(9, 0, 21))], zatez_w=66, slunce=2.0)
    r = next(x["txt"] for x in data["todo_x"] if x.get("act") == "switch" and "teď" in x["txt"])
    assert "solár se šetří" in r and "pod hranici" not in r, r
    lv = [e["lv"] for e in data["plan_card"]["h24"] if (e.get("lv") or {}).get("chg")]
    assert lv and all(int(x["hi"].split()[0]) >= int(x["b"].split()[0]) for x in lv), lv


@pravidlo
def r_co_ted_podle_casu():
    """6.536 (Petr 27. 12.): „Co teď udělat“ podle času – naléhavé první; dřív generátor v 16:15 před přepnutím v 16:05."""
    t = d(15, 0, 20)
    at = lambda h, m: int(d(h, m, 20).timestamp())
    data = {"todo_x": [{"p": p, "txt": x, "lvl": l, "tile": "rv", "act": a, "to": to, "at": c, "cat": 3} for p, x, l, a, to, c in (
        (7, "v 16:15 pusť generátor a nabij ČERV a ŽLUT – vydrží", "warn", "charge", "all", at(16, 15)),
        (6, "v 16:05 přepni na River ŽLUT – solár se šetří", "warn", "switch", "BBB222", at(16, 5)),
        (5, "do 15:30 zatop – v pokoji bude chladno", "warn", "heat", None, at(15, 30)))]}
    nb = H.next_block
    H.next_block = lambda c, n: at(17, 0)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            H.build_todo(data, {}, t, {**H.DEFAULTS, "sirka": 50.0, "delka": 14.4}, "t")
    finally:
        H.next_block = nb
    assert [x["at"] for x in data["todo"]["list"]] == [at(15, 30), at(16, 5), at(16, 15)], [x["txt"][:30] for x in data["todo"]["list"]]


@pravidlo
def d_zasuvka7_hlaska_od_rozbehu_motoru():
    """Raspberry 0.68 (Petr 28. 12.: „udělej“): „nenaskočila do 2 min“ od rozběhu motoru; motor stojí / už naskočila → nic."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("pi_m", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    g = P.Gen.__new__(P.Gen)
    g.start_t, g.motor, g.motor_t = 1000, 0, 900
    assert g.p7_t0() is None, "motor stojí (dolévá se benzín)"
    g.motor, g.motor_t = 1, 1250
    assert g.p7_t0() == 1250
    g.motor, g.motor_t = 1, 700
    assert g.p7_t0() == 1000, "motor běžel už před Startem → od Startu"
    g.motor = None
    assert g.p7_t0() == 1000, "stav motoru neznámý → jako dřív od Startu"


@pravidlo
def d_rano_na_solar_misto_generatoru():
    """6.538 (Petr 28. 12.: „ano“): konec hlavního plánu není přepnutí – ráno po probuzení na solár hned, ne až za hodinu; generátor až večer
    (dřív „nejpozději v 09:13 pusť generátor“ a solár v 09:53)."""
    data, _, w = plan(karta=True, cas=d(6, 3, 20), sol=90, rv=(83, 29), cur="r", zdroj="BBB222", pryc=[],
                      spani=[(d(0, 0, 20), d(9, 0, 20)), (d(0, 0, 21), d(5, 30, 21))], zatez_w=66, slunce=2.0)
    k = kroky(w)
    assert k[1][1] == "s" and k[1][0] <= d(9, 10, 20).timestamp(), kroky_txt(w)
    c = [x["at"] for x in data["todo_x"] if x.get("act") == "charge"]
    assert c and min(c) >= d(18, 0, 20).timestamp(), [x["txt"] for x in data["todo_x"]]


@pravidlo
def d_brzke_vstavani_jen_s_rannim_odjezdem():
    """6.539 (Petr 28. 12.: „v kalendáři nemám ranní vstávání, jako to v úterý obvykle bývá – brát, že vstávám v 9“)."""
    from datetime import date
    cfg = {**H.DEFAULTS, "vstavani": "po 9:00, út 5:30, st 9:00, čt 5:30, pá 9:00, so 9:00, ne 9:00"}
    ut, st = date(2026, 12, 29), date(2026, 12, 30)
    x = lambda h, m, h2: (H.datetime(2026, 12, 29, h, m, tzinfo=H.TZ), H.datetime(2026, 12, 29, h2, 0, tzinfo=H.TZ), False)
    c0, p0 = H.CAL, H.PLAN
    try:
        H.PLAN = {}
        H.CAL = {ut: [x(17, 0, 20)]}
        assert H.wake_time(cfg, ut) == (9, 0), "odjezd až odpoledne → 9:00"
        assert H.wake_time(cfg, st) == (9, 0)
        H.CAL = {ut: [x(6, 20, 16)]}
        assert H.wake_time(cfg, ut) == (5, 30), "ranní odjezd → podle nastavení"
        H.CAL = None
        assert H.wake_time(cfg, ut) == (5, 30), "kalendář nenačtený → nastavení"
    finally:
        H.CAL, H.PLAN = c0, p0


# ================================================================ ostatní
@pravidlo
def r_start_vsem_minimum():
    """Raspberry 0.76 (Petr 29. 12.: „jakmile naběhne generátor, dát povel všem River (3 ks) na minimum“): po startu dostane povel každá River,
    i když minimum už hlásí; která se ozve později, hned potom; plný výkon až 30 s po začátku nabíjení; ručně zadaný výkon se nemění."""
    import importlib.util, time as T
    sp = importlib.util.spec_from_file_location("pi_m", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    P.log = P.ev = lambda *a, **k: None
    class Re:
        def send(s, *a, **k): pass
    def novy(man=0):
        rv = [[sn, sn, m, 100, 870, w, None, 420] for sn, m, w in (("CERV", 0, 200), ("ZLUT", 0, 200), ("MALA", 1, 100))]
        st = {"sched": {"t": T.time(), "gen": {"on": 0, "sn": "GEN", "c": {"rv": rv, "bud": {"benzin": 1700, "lpg": 1500}, "fuel": "benzin", "man": man}}}}
        w = P.Pwr(st, Re()); w.ven = []
        w.connect = lambda sns: False
        w.put = lambda sn, x: (w.ven.append((sn, x)), w.sets.__setitem__(sn, x), True)[-1]
        w.cmd("start"); w.cl, w.ask = object(), lambda *a: None
        return w
    def data(w, sn, ac=0, cfg=200, soc=40):
        w.q[sn] = {"q": {"inv.inputWatts": ac, "mppt.cfgChgWatts": cfg, "pd.soc": soc, "bmsMaster.soc": soc}, "t": T.time(), "on": 1}
    w = novy(); data(w, "ZLUT"); data(w, "MALA", cfg=100)
    w.step(); w.step()
    assert sorted(w.ven) == [("MALA", 100), ("ZLUT", 200)], w.ven
    assert w.rych, "ČERV se ještě neozvala → rychlá smyčka"
    data(w, "CERV", ac=600, cfg=760); w.step()
    assert w.ven[-1] == ("CERV", 200) and len(w.ven) == 3 and not w.rych, w.ven
    w.first = T.time() - 31
    for sn in ("CERV", "ZLUT"): data(w, sn, ac=200, cfg=200)
    w.step()
    assert any(x > 500 for sn, x in w.ven[3:]), "po 30 s plný výkon"
    w = novy(man=1); data(w, "ZLUT"); w.step()
    assert not w.ven, "ručně zadaný výkon"


@pravidlo
def a_prijezd_z_cerstvych_rad():
    """7.09 (Petr 29. 12.: ve stejnou chvíli „Přijíždíš – nic naléhavého“ i „Teď pusť generátor“): zprávu při příjezdu posílá build_todo z právě
    přepočítaných rad; totéž nepřijde podruhé, naléhavé se po 10 min dál opakuje; Raspberry při příjezdu spustí hlídače hned."""
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    geo = src[src.index("def geo_poll("):src.index("def presence_sim(")]
    assert "ntfy(topic" not in geo and 'st["geo_msg"] = t' in geo
    assert src.count("🏠 Přijíždíš na chatu") == 1 and src.index("🏠 Přijíždíš na chatu") > src.index("def build_todo(")
    puv, ven, st = H.ntfy, [], {}
    H.ntfy = lambda t_, ti, m="", *a, **k: ven.append(ti)
    try:
        H.alarm(st, "t", "todo_cx", True, "nabij", "d", cat=1, lvl=1, tise=True)
        assert not ven and "todo_cx" in st["al"]
        st["al"]["todo_cx"]["last"] -= 700
        H.alarm(st, "t", "todo_cx", True, "nabij", "d", cat=1, lvl=1)
        assert ven == ["nabij"], ven
    finally:
        H.ntfy = puv
    pi = open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()
    assert "target=dispatch, args=(conf(), self.st, True)" in pi


@pravidlo
def i_nove_prihlaseni_tapo():
    """Raspberry 0.73 (Petr 29. 12.: světla S1 a S2 odmítají dosavadní přihlášení): při odmítnutí (403) se zkusí nové (TPAP); vypršelá relace se
    obnoví; špatné heslo se zkusí jen jednou (zařízení se zamyká); kdo funguje postaru, k novému se vůbec nedostane."""
    import importlib.util, json, hashlib, hmac, base64
    from cryptography.hazmat.primitives.ciphers.aead import AESCCM
    sp = importlib.util.spec_from_file_location("pi_t2", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    ZAZ = []
    P.log, P.ev = (lambda *a, **k: None), (lambda *a, **k: ZAZ.append(a))
    b64, un = lambda x: base64.b64encode(x).decode(), base64.b64decode
    # vektor: heslo zapsané jako v unixu (crypt)
    assert P.crypt_sha256("Hello world!", "$5$saltstring") == "$5$saltstring$5B8vYYiY.CVt1RlTTf8KbXBH3hsxY/GNooZaBBGWEc5"

    class Zar:                                                       # napodobené zařízení (druhá strana výměny)
        def __init__(s, heslo, ec): s.h, s.ec, s.n, s.vyprsi = heslo, ec, {"share": 0, "ds": 0, "disc": 0}, False
        def post(s, url, body, typ, timeout=10):
            if "/stok=" in url:
                s.n["ds"] += 1
                if s.vyprsi:
                    s.vyprsi = False
                    return 200, json.dumps({"error_code": -2402}).encode()
                o = json.loads(s.c.decrypt(s.iv + body[:4], body[4:], None))
                od = {"error_code": 0, "result": {"model": "L900", "nickname": b64("(S1) pokoj".encode()), "device_on": True, "m": o["method"]}}
                return 200, body[:4] + s.c.encrypt(s.iv + body[:4], json.dumps(od).encode(), None)
            q = json.loads(body)["params"]
            k = q["sub_method"]
            if k == "discover":
                s.n["disc"] += 1
                return 200, json.dumps({"error_code": 0, "result": {"mac": "20-23-51-45-4C-09", "tpap": {"tls": 0, "dac": 1, "pake": [2], "port": 80}}}).encode()
            if k == "pake_register":
                salt, s.dr, s.y = b"s" * 16, b"d" * 32, 987654321987654321
                s.w0, s.w1 = P.spake_w(P.tpap_heslo(s.ec, "a@b", s.h, "20:23:51:45:4c:09").encode(), salt, 1000)
                s.ctx = hashlib.sha256(b"PAKE V1" + un(q["user_random"]) + s.dr).digest()
                s.Y = P.ec_b(P.ec_add(P.ec_mul(s.y, P._EC_G), P.ec_mul(s.w0, P.ec_bod(bytes.fromhex(P._SP_N)))))
                return 200, json.dumps({"error_code": 0, "result": {"dev_random": b64(s.dr), "dev_salt": b64(salt), "dev_share": b64(s.Y), "iterations": 1000,
                                                                     "cipher_suites": 1, "encryption": "aes_128_ccm", "extra_crypt": s.ec}}).encode()
            s.n["share"] += 1
            Xb = un(q["user_share"]); X = P.ec_bod(Xb); wm = P.ec_mul(s.w0, P.ec_bod(bytes.fromhex(P._SP_M)))
            T = P.ec_add(X, (wm[0], P._EC_P - wm[1]))
            k1, k2, ks = P.spake_klice(s.ctx, Xb, s.Y, P.ec_b(P.ec_mul(s.y, T)), P.ec_b(P.ec_mul(s.y, P.ec_mul(s.w1, P._EC_G))), s.w0)
            if hmac.new(k1, s.Y, hashlib.sha256).digest() != un(q["user_confirm"]):
                return 200, json.dumps({"error_code": -2203, "error_info": {"remainAttempts": 9}}).encode()
            s.c = AESCCM(P._hkdf(ks, 16, b"tp-kdf-info-aes128-key", b"tp-kdf-salt-aes128-key"), tag_length=16)
            s.iv = P._hkdf(ks, 12, b"tp-kdf-info-aes128-iv", b"tp-kdf-salt-aes128-iv")[:8]
            return 200, json.dumps({"error_code": 0, "result": {"dev_confirm": b64(hmac.new(k2, Xb, hashlib.sha256).digest()), "stok": "abc", "start_seq": 41}}).encode()

    def klap(z, ip, pw="tajne", kod=403):
        k = P.Klap(ip, "a@b", pw)
        k._post = lambda *a, **kw: (kod, b"", None)
        P.Tpap._post = lambda s, *a, **kw: z.post(*a, **kw)
        return k
    for i, ec in enumerate((None, {"type": "password_shadow", "params": {"passwd_id": 2}}, {"type": "password_shadow", "params": {"passwd_id": 3}},
                            {"type": "password_shadow", "params": {"passwd_id": 5, "passwd_prefix": "$5$abc"}}, {"type": "password_sha_with_salt", "params": {"sha_name": 1, "sha_salt": b64(b"xy")}})):
        z = Zar("tajne", ec); k = klap(z, f"10.0.0.{i}")
        assert k.call("get_device_info")["result"]["m"] == "get_device_info"
        z.vyprsi = True
        assert k.call("set_device_info", {"device_on": False})["error_code"] == 0 and z.n["share"] == 2, "vypršelá relace → nové přihlášení"
    z = Zar("jine", None)
    for _ in range(4):
        try: klap(z, "10.0.1.1").call("get_device_info"); assert False
        except IOError as e: assert "403" in str(e), e
    assert z.n["share"] == 1, "špatné heslo jen jednou"
    assert [a[1] for a in ZAZ if "10.0.1" or a].count(False) >= 1
    k = klap(Zar("tajne", None), "10.0.2.1"); k._post = lambda *a, **kw: (200, b"x" * 48, None)
    assert k.call("get_device_info")["error_code"] == 0, "nesedí heslo postaru → nové přihlášení"
    z = Zar("tajne", None)
    try: klap(z, "10.0.2.3", kod=401).call("get_device_info"); assert False
    except IOError as e: assert "není to Tapo" in str(e) and z.n["disc"] == 0
    z = Zar("tajne", None); k = klap(z, "10.0.2.2")
    def mlci(*a, **kw): raise P.urllib.error.URLError(TimeoutError("timed out"))
    k._post, P.tapo_oslov = mlci, (lambda *a: None)
    try: k.call("get_device_info"); assert False
    except P.urllib.error.URLError: assert z.n["disc"] == 0, "zařízení neodpovídá → nové přihlášení se nezkouší"


@pravidlo
def i_povel_nikdy_podle_adresy():
    """7.05 / Raspberry 0.72 (29. 12.: adresu .112 mělo světlo S1, po přepojení lednice): povel zařízení najde jen podle čísla nebo jména."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("pi_n", os.path.join(ROOT, "pi", "chata_pi.py"))
    P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    T = P.Tapo({"tapo": {"4": {"ip": "192.168.0.112", "name": "(4) Lednice"}, "s4": {"ip": "192.168.0.111", "name": "(S4) terasa svetlo (R)"}}})
    assert T.find("112") is None and T.find("4")["name"] == "(4) Lednice" and T.find("(S4) terasa svetlo (TP)")["ip"].endswith(".111")
    puv, ven = (H.send_cmd, H.relay_light, H.wake_flip), []
    H.send_cmd, H.relay_light, H.wake_flip = (lambda t, ip, on, w: ven.append(ip)), (lambda *a: None), (lambda *a: None)
    try: H.light_cmd({}, "t", "(S1) pokoj svetlo", "112", False, "x")
    finally: H.send_cmd, H.relay_light, H.wake_flip = puv
    assert ven == ["(S1) pokoj svetlo"], ven


@pravidlo
def i_prepnuti_na_hlavni_wifi():
    """7.04 (Petr 29. 12.: zásuvky a světla přepnuté z opakovače na hlavní Wi‑Fi): síť říká seznam routeru (vlastní MAC = hlavní), za opakovačem
    zůstane opakovač; staré jméno podle adresy se nepřenese na jiné zařízení, které tu adresu dostalo."""
    D = {"a": {"ip": "192.168.0.110", "mac": "24-2F-D0-ED-97-FD", "tmac": "24-2F-D0-ED-97-FD", "net": "x", "n": "(S3) chodba (R)", "nh": "xx"},
         "b": {"ip": "192.168.0.112", "mac": "AA-42-A1-05-73-3B", "tmac": "3C-52-A1-D8-FA-9B", "net": "x", "n": "(4) Lednice"},
         "c": {"ip": "192.168.0.108", "mac": "AA-42-A1-05-73-3B", "rep": 1, "net": "x"}}
    data = {"rt_devs": {"t": 1000, "l": [{"mac": "24-2F-D0-ED-97-FD"}, {"mac": "AA-42-A1-05-73-3B"}]}, "wdav": {"d": D}}
    H.wd_sit(data, 1100)
    assert [D[k]["net"] for k in "abc"] == ["m", "x", "x"] and D["a"]["nh"] == "xm"
    D["a"]["net"] = "x"; H.wd_sit(data, 9999)
    assert D["a"]["net"] == "x", "starý seznam routeru nerozhoduje"
    assert H.wd_mac(D["c"]) == "" and H.wd_mac(D["b"]) == "3C-52-A1-D8-FA-9B"


@pravidlo
def a_jeden_seznam_problemu():
    """7.02 (Petr 29. 12.: „lednice není vidět není na superstránce – jak to?“, „všechno z jednoho zdroje – nikde si samo nic nevypočítává,
    nerozhoduje“): každé běžící upozornění je v data.prob a na superstránce (rady tam jsou jako rady) se stejným textem jako ve zprávě;
    aplikace žádný problém sama neposuzuje (jen „nepřišla data“ a vlastní verzi)."""
    _reset()
    src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
    web = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    KL = sorted(set(re.findall(r'alarm\(st, topic, "(\w+)"', src)) - set(H.STARE_UP) - {"wroom", "wp_rezerva"})
    assert len(KL) >= 20 and "plugs" in KL, KL
    now, H.away_bounds = d(12, 0), (lambda n: (None, None))
    puv, st = H.ntfy, {}
    zpr = {}
    H.ntfy = lambda t_, ti, m="", *a, **k: zpr.__setitem__(ti, m)
    try:
        for k in KL + ["rv_AAA111", "todo_s"]:
            H.alarm(st, "t", k, True, f"nadpis {k}", f"důvod {k}", cat=1)
        data = {"todo": {"sup": {"rows": [{"txt": "rada", "lvl": "crit"}]}}, "lv": {"th_deaf": ["warn", "2"], "pi_sig": ["warn", ""]}, "pi": {"t": 1}}
        for _ in (1, 2):                                   # druhý běh nic nezdvojí
            with contextlib.redirect_stdout(io.StringIO()):
                H.problemy(data, st, now, {})
        S = {x["txt"]: x["proc"] for x in data["todo"]["sup"]["rows"] if x.get("k")}
        rady = {"rv_AAA111", "todo_s", "pi_ticho", "wp_none"}
        for k in KL + sorted(rady - set(KL)):
            x = next(x for x in data["prob"] if x["k"] == k)
            assert zpr[x["txt"]] == x["proc"], k
            assert x["tile"] != "alerts", f"{k}: chybí karta v PROB_KAM"
            assert bool(x.get("rada")) == (k in rady) and (x["txt"] in S) == (k not in rady), k
        assert len(data["todo"]["sup"]["rows"]) == 1 + len(KL) - len(rady & set(KL)) + 1, "rada + upozornění + teploměry, nic dvakrát"
        assert "2 teploměry neslyší" in S and not any("signál" in x for x in S), S
        H.alarm(st, "t", "plugs", True, "nadpis plugs", "nový důvod", cat=1)
        assert st["al"]["plugs"]["msg"] == "nový důvod"
        H.alarm(st, "t", "plugs", False)
        with contextlib.redirect_stdout(io.StringIO()):
            H.problemy(data, st, now, {})
        assert not any(x["k"] == "plugs" for x in data["prob"])
    finally:
        H.ntfy = puv
        _reset()
    sup = web[web.index("function superHtml("):web.index("function superOrder(")]
    for zak in ("piProblems", "tileFridge(", "plug_miss", '"router_b"', '"data_sup"', 'LVT(d, "room_cold")'):
        assert zak not in sup, f"superstránka si {zak} posuzuje sama"
    assert "d.alarms" not in web and "plug_miss" not in web, "druhý seznam v aplikaci"
    assert set(re.findall(r"pb\.(?:push|unshift)\(\[([^,]+),", sup)) == {"x.lvl", "L[0][0]", '"warn"'}, "nový vlastní problém na superstránce"
    assert "prob" not in getattr(H, "START_DROP", ()), "superstránka se načítá z malého balíčku"


@pravidlo
def a_opakuje_se_jen_nalehave():
    """7.00 (Petr 29. 12.): naléhavé se opakuje po 10 min, obyčejný pokyn jen jednou; po „Za 30 min“ ještě jednou; zhoršení na naléhavé hned."""
    _reset()
    H.in_quiet, ven, cas = (lambda *a, **k: False), [], [1000000]
    H.ntfy = lambda t_, ti, *a, **k: ven.append(cas[0] - 1000000)
    H.time = types.SimpleNamespace(**{**{k: getattr(time, k) for k in dir(time) if not k.startswith("_")}, "time": lambda: cas[0]})
    try:
        def beh(kroky, **k):
            ven.clear()
            st = {}
            for m in range(0, 61, 10):
                cas[0] = 1000000 + m * 60
                kw = dict(k, **(kroky.get(m) or {}))
                if kw.pop("odloz", None):
                    st["al"]["x"]["snz"] = cas[0] + 1800
                H.alarm(st, "t", "x", True, "rada", "text", **kw)
            return [v // 60 for v in ven]
        assert beh({}, cat=2) == [0] and beh({}, cat=1) == [0, 10, 20, 30, 40, 50, 60] and beh({}, cat=1, opak=False) == [0]
        assert beh({10: {"odloz": 1}}, cat=2) == [0, 40]
        assert beh({40: {"cat": 1, "lvl": 1}, 50: {"cat": 1, "lvl": 1}, 60: {"cat": 1, "lvl": 1}}, cat=2) == [0, 40, 50, 60]
    finally:
        H.time = time
        _reset()


@pravidlo
def x_verze_web_a_hlidac():
    """6.439: aplikace a hlídač mají stejnou verzi (jinak se aplikace v telefonu neaktualizuje)."""
    v = open(os.path.join(ROOT, "VERSION")).read().strip()
    w = re.search(r'const WEB_VER = "([\d.]+)"', open(os.path.join(ROOT, "web", "index.html")).read())
    assert w and w.group(1) == v, f"VERSION {v}, WEB_VER {w and w.group(1)}"
    assert re.fullmatch(r"\d+\.\d\d", v), f"verze {v}: nejvýš X.99, pak další celé číslo (Petr 29. 12.)"


@pravidlo
def x_jmeno_zarizeni():
    """6.432: texty jmenují zařízení, které posílá data (Raspberry, když zdroj_dat = raspberry)."""
    assert H.gw_name({"zdroj_dat": "raspberry"}) == "Raspberry"


@pravidlo
def x_spicka_mereni_prumer():
    """6.429 (Petr 17. 12.: 800 W je jen rozběh na sekundy): do # se počítá průměr ze zásuvky, ne okamžitá špička."""
    inv = {"t": 1000, "mw": 799, "mip": "7", "avg": {"7": 30.0}}
    assert H.mw_avg(inv) == 30.0


@pravidlo
def x_zasuvka7_duvod():
    """7.21 (Petr 31. 12.): zpráva o konci nabíjení vždy řekne, proč je zásuvka 7 vypnutá."""
    t = 1_000_000
    f = lambda st, data=None: H.p7_konec_txt(data or {}, st, "7", t)
    assert "benzín" in f({"gen_ctl": {"fuel_stop": t - 60}})
    assert "Stop" in f({"gen_ctl": {"stop": True}})
    d = {"pig": {"end": 1, "t": t - 10}, "pi_ev": [[t - 20, "gen7", 1, "(7) vyp – první River plná, dál by se nabíjela jen jedna"]]}
    assert f({"gen_ctl": {"t_on": t - 999}}, d) == "Zásuvka 7 je vypnutá. Důvod: první River plná, dál by se nabíjela jen jedna."
    assert "podle plánu" in f({"gen_ctl": {"t_on": t - 999}}, {"pig": d["pig"]})
    assert "přestaly nabíjet" in f({"gen_ctl": {}})
    s = f({"gen_ctl": {"fuel_stop": t - 600, "fuel_on": 1, "stop_t": t - 60}})
    assert "generátor se zastavil, došel benzín" in s and "vypnutá" not in s and "skončilo v " in s, s


@pravidlo
def x_zasekly_prijem():
    """7.22 (Petr 31. 12.: malá se nenabíjela, a hlásila 108 W ze zásuvky): celkový příjem 0 W = 0 W i ze zásuvky; jedno místo pro obě."""
    assert H.ef_ac_in(0.0, 108.0) == 0.0 and H.ef_ac_in(850.0, 840.0) == 840.0 and H.ef_ac_in(None, 108.0) == 108.0
    rv = [{"sn": "A", "in_w": 0.0, "ac_in_w": 108.0}, {"sn": "B", "in_w": 852.0, "ac_in_w": 850.0}]
    puv, H._read_ecoflow_app = H._read_ecoflow_app, lambda *a, **k: None
    try:
        H.read_ecoflow_app(rv, {}, {}, None)
    finally:
        H._read_ecoflow_app = puv
    assert [r["ac_in_w"] for r in rv] == [0.0, 850.0]


@pravidlo
def x_zasuvka7_zprava_hned():
    """7.22 (Petr 31. 12.: „ta zpráva musí přijít okamžitě“): zásuvku 7 při nabíjení nevypne Raspberry nikde bez zprávy (p7_vyp)."""
    src = open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read()
    L = src.split("\n")
    for i, l in enumerate(L):
        if "tapo.set(p7, False" in l and "zahřát motor" not in l:      # zahřátí = zapne se sama za 30 s
            assert "p7_vyp(" in "\n".join(L[i:i + 6]), l


@pravidlo
def d_rezerva_sama_generator_nepousti():
    """7.24 (Petr 31. 12. 21:56 a 22:04: „nabíjení 21:53–22:00… to nic neřeší“; „ano“): když energie přes noc vydrží, kvůli samotné rezervě
    15 % se před 22:00 generátor nepouští; když nevydrží, nabití poradí dál."""
    lw = lambda t: 71.0 if datetime.fromtimestamp(t, TZ).hour < 9 else 80.0
    S_ = [(d(0, 0, 21), d(9, 0, 21))]
    for hm, rv in (((21, 31), (75, 86)), ((21, 53), (75, 83))):
        data, _, _ = plan(karta=True, cas=d(*hm, 20), sol=67, rv=rv, cur="r", zdroj="BBB222", nabiji=(), spani=S_, zatez_fn=lw)
        r = [x["txt"] for x in data["todo_x"] if x.get("act") == "charge" and x["txt"].startswith("teď")]
        assert not r, (hm, r)
    data, _, _ = plan(karta=True, cas=d(20, 23, 20), sol=40, rv=(20, 25), cur="r", zdroj="BBB222", nabiji=(), spani=S_, zatez_fn=lw)
    assert any(x.get("act") == "charge" and x["txt"].startswith("teď") for x in data["todo_x"]), [x["txt"] for x in data["todo_x"]]


@pravidlo
def a_neco_navic():
    """7.24 (Petr 31. 12.: „zapínám TV od teď do …; ať se app zeptá“; „ano“): Něco navíc – zeptá se jednou po 2 vyšších měřeních (lednice se
    nepočítá), bez odpovědi platí hodinu; volba z aplikace platí do zvoleného času; watty se měří samy; klesnutí = konec."""
    _reset()
    H.away_list = lambda c, p, n, days=3: []
    puv, zpr = (H.ntfy, H.navic_odpoved), []
    H.ntfy = lambda *a, **k: zpr.append((a[1], a[2], k))
    odp = [None]
    H.navic_odpoved = lambda t, o: odp[0]
    try:
        cfg = {"zasuvky_river": "2", "zasuvka_lednice": "4", "odber_navic_W": 40, "spani": "0:00", "vstavani": "9:00", "sirka": 50.0, "delka": 14.4}
        t0 = int(d(22, 0, 20).timestamp())
        zaklad = [{"t": t0 - 86400 * k - 600 * i, "cs": "r", "tp": {"2": 15 + (50 if i % 3 == 0 else 0), "4": 50 if i % 3 == 0 else 0}} for k in range(1, 5) for i in range(20)]
        st, data = {}, {"points": sorted(zaklad, key=lambda p: p["t"])}

        def krok(minut, w, led=0):
            t = t0 + minut * 60
            data["points"].append({"t": t, "cs": "r", "tp": {"2": w + led, "4": led}})
            H.navic_krok(data, st, datetime.fromtimestamp(t + 30, TZ), "t", cfg)
            return data["navic"]
        krok(0, 15, 50); krok(10, 15, 50)
        assert not zpr, "lednice se nepočítá"
        krok(20, 65); assert not zpr
        n = krok(30, 65)
        assert len(zpr) == 1 and "o 50 W víc" in zpr[0][0] and len(zpr[0][2]["actions"]) == 3, zpr
        assert n["w"] == 50 and n["do"] == t0 + 30 * 60 + 30 + 3600, n
        odp[0] = ("spani", t0 + 35 * 60)
        n = krok(40, 65, 50)
        assert datetime.fromtimestamp(n["do"], TZ).strftime("%H:%M") in ("00:00", "09:00") or n["do"] > t0 + 5400, n
        assert len(zpr) == 1
        krok(50, 15); n = krok(60, 15)
        assert "do" not in n and len(zpr) == 1, n
        cfg["navic"] = f"120:{t0 + 70 * 60}"                                   # z aplikace, ještě nezapnuto → watty z minula
        n = krok(71, 15); assert n["w"] == 50 and n["do"] == t0 + 190 * 60 and not n["zm"], n
        krok(81, 95); n = krok(91, 95); assert n["w"] == 80 and n["zm"], n
        cfg["navic"] = f"0:{t0 + 95 * 60}"
        n = krok(101, 95); assert "do" not in n and len(zpr) == 1, (n, zpr)      # Konec → neptá se znovu, dokud odběr neklesne
        # spotřebu navíc přičítá jen load_w
        src = open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read()
        assert src.count('nv_.get("w") or 0') == 1
    finally:
        H.ntfy, H.navic_odpoved = puv


@pravidlo
def a_solarni_baterie_plna():
    """7.26 (Petr 1. 1. 2027): Float → hned jedna zpráva denně s tím, co udělat; přepnutí jen z hotových rad; když spí / je pryč, čeká."""
    _reset()
    puv, zpr = (H.ntfy, H.cur_source, H.sun_for_river, H.energy_model, H.is_away, H.asleep), []
    H.ntfy = lambda *a, **k: zpr.append(a[2])
    H.energy_model = lambda *a: {}
    try:
        now = d(13, 43, 20)
        ts = int(now.timestamp())

        def zkus(src, L, slunce=False, pryc=False, st=None, status=1):
            zpr.clear()
            H.cur_source, H.sun_for_river, H.is_away, H.asleep = (lambda *a: src), (lambda *a: slunce), (lambda *a: pryc), (lambda *a: False)
            H.float_zprava({"last": {"status": status}, "updated": ts, "todo": {"list": L, "later": []}, "days": {}}, st if st is not None else {}, now, "t", {"nabito": True})
            return zpr[0] if zpr else None
        cerv = [{"act": "switch", "to": "AAA111", "at": ts + 9000, "co": "v 16:10 přepni na River ČERV", "txt": ""}]
        assert zkus("AAA111", [{"act": "switch", "to": "s", "txt": "přepni na solár teď"}]).startswith("Přepni teď na solár")
        assert zkus("s", cerv, slunce=True).startswith("Zapoj River na zásuvku 8")
        x = zkus("s", cerv)
        assert x.startswith("Nic přepínat nemusíš") and "v 16:10 přepni na River ČERV." in x, x
        assert "zůstaň na River" in zkus("AAA111", [])
        st = {}
        assert zkus("s", [], pryc=True, st=st) is None and zkus("s", [], st=st) and zkus("s", [], st=st) is None
        assert zkus("s", [], status=2) is None
    finally:
        H.ntfy, H.cur_source, H.sun_for_river, H.energy_model, H.is_away, H.asleep = puv


@pravidlo
def a_dulezitost_v_nadpisu():
    """7.27 (Petr 1. 1. 2027: „5. !!!, 4. !!, 3. !“): každé oznámení z hlídače i Raspberry má důležitost na začátku nadpisu."""
    assert [H.nadpis_prio("🛑 X", p) for p in (5, 4, 3, 2, 1)] == ["!!! 🛑 X", "!! 🛑 X", "! 🛑 X", "🛑 X", "🛑 X"]
    for f in ("hlidac.py", os.path.join("pi", "chata_pi.py")):
        src = open(os.path.join(ROOT, f), encoding="utf-8").read()
        assert src.count('"title": nadpis_prio(title, prio), "message": msg') == 1 and '"title": title, "message"' not in src, f


@pravidlo
def x_odmitnute_zarizeni_ma_mac():
    """0.85: zařízení, které odmítá přihlášení, se hlásí i s MAC adresou (Petr: MAC vždy vedle jména)."""
    import ast, re, subprocess, time as _t, types
    t = ast.parse(open(os.path.join(ROOT, "pi", "chata_pi.py"), encoding="utf-8").read())
    fn = next(n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == "odmita")
    fn.decorator_list = []
    ns = {"time": _t, "re": re, "TAPO_NE": {"192.168.1.107": ("odmítá heslo", _t.time())}}
    exec(compile(ast.Module([fn], []), "x", "exec"), ns)
    puv, subprocess.run = subprocess.run, lambda *a, **k: types.SimpleNamespace(stdout="192.168.1.107 dev wlan0 lladdr aa:bb:cc:dd:ee:ff REACHABLE\n")
    try:
        assert ns["odmita"]() == [["192.168.1.107", "AA-BB-CC-DD-EE-FF", "odmítá heslo"]]
    finally:
        subprocess.run = puv


@pravidlo
def a_pripominka_v_cas_kroku():
    """7.29 (Petr 1. 1. 2027: „ano“): krok z plánu se oznámí předem a podruhé v jeho čas, jen když ho ještě neudělal; pak už ne."""
    _reset()
    puv, zpr = (H.ntfy, H.in_quiet), []
    H.ntfy = lambda *a, **k: zpr.append(a[1])
    H.in_quiet = lambda ts: False
    try:
        at = int(d(16, 10, 20).timestamp())
        r = lambda a: {"act": "switch", "to": "AAA111", "at": a}
        k = lambda st, ts, a, co="v 16:10 přepni na River ČERV", **kw: H.krok_ted(st, "t", "k", r(a), co, "důvod", ts, **kw)
        st = {"al": {"k": {"t0": 1}}}
        assert not k(st, at - 1620, at) and not k(st, at - 420, at) and not zpr
        assert k(st, at + 180, None, "přepni na River ČERV teď") and zpr == ["🔄 Teď přepni na River ČERV"], zpr
        assert not k(st, at + 780, None) and len(zpr) == 1                                  # jen jednou
        st = {"al": {"k": {"t0": 1}}}; k(st, at - 1620, at); k(st, at - 420, at + 1800)            # plán posunul krok → čeká na nový čas
        assert not k(st, at + 180, at + 1800) and k(st, at + 1860, at + 1800)
        st = {"al": {"k": {"t0": 1}}}; k(st, at - 1620, at)
        assert k(st, at + 180, at + 600)                                                    # posun o krok mřížky = pořád teď
        for z in ({"ack": True}, {"snz": at + 3600}):
            st = {"al": {"k": {"t0": 1, **z}}}; k(st, at - 1620, at); assert not k(st, at + 180, None), z
        st = {"al": {"k": {"t0": 1}}}; k(st, at - 1620, at); assert not k(st, at + 180, None, doma=False)
        st = {"al": {"k": {"t0": 1}}}; assert not k(st, at, None) and not k(st, at + 600, None)    # první zpráva už byla „teď“
        assert not k({"al": {}}, at, None)
    finally:
        H.ntfy, H.in_quiet = puv


# 7.30: čím smí začínat nadpis upozornění (co udělat); „✓ …“ = vyřešeno, INFO = samy nic nechtějí, jen říkají, co se stalo
POKYNY = ("zapni", "vypni", "přepni", "pusť", "nabij", "dobij", "odpoj", "zapoj", "omez", "zkontroluj", "odeber", "vytáhni", "uvolni", "dolij",
          "nastav", "potvrď", "zadej", "doplň", "dokup", "řekni", "nech")
INFO = ("Připomínám", "📊 Chata – souhrn dne", "☀️ Solární baterie je plná", "⛽ Souhrn nabíjení", "🏠 Přijíždíš", "📅 Zítra", "🔔 Hlídač chaty – test", "🔌 Zapínám zásuvku",
        "🛑 Zásuvka", "📵 Brána", "📶 Flip", "🪫 Flip", "🔥 Flip", "📶 Router", "⚠️ Brána")          # Flip a M7000 už nejsou zapojené


@pravidlo
def a_upozorneni_zacina_pokynem():
    """7.30 (Petr 1. 1. 2027: „takovéhle rady se mi líbí: vím co, kdy a proč – takhle by měly vypadat všechny info“; „ano“): nadpis každého
    upozornění z hlídače i Raspberry začíná tím, co udělat, a zpráva k němu má text (důvod). Nové upozornění bez pokynu zkouška nepustí."""
    import ast, re

    def var(n):                                     # všechna možná znění výrazu
        if isinstance(n, ast.Constant):
            return [str(n.value)]
        if isinstance(n, ast.JoinedStr):
            out = [""]
            for v in n.values:
                out = [a + b for a in out for b in (var(v) if isinstance(v, ast.Constant) else var(v.value) if isinstance(v.value, (ast.IfExp, ast.Constant)) else ["§"])]
            return out
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            return [a + b for a in var(n.left) for b in var(n.right)]
        if isinstance(n, ast.IfExp):
            return var(n.body) + var(n.orelse)
        if isinstance(n, ast.BoolOp):
            return [x for v in n.values for x in var(v)]
        return ["§"]
    EMO = re.compile(r"^[^\w\s§✓]")
    spatne, n_ = [], 0
    for f in ("hlidac.py", os.path.join("pi", "chata_pi.py")):
        for n in ast.walk(ast.parse(open(os.path.join(ROOT, f), encoding="utf-8").read())):
            T = None
            if isinstance(n, ast.Call):
                nm = getattr(n.func, "id", getattr(n.func, "attr", ""))
                i = {"alarm": 4, "ntfy": 1, "ntfy_push": 0, "push": 1}.get(nm)
                if i is not None and len(n.args) > i + 1:
                    T = n.args[i]
            elif isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("title", "t_") for t in n.targets) :
                T = n.value
            elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple) and [getattr(t, "id", "") for t in n.targets[0].elts][:1] == ["t_"] and isinstance(n.value, ast.Tuple):
                T = n.value.elts[0]
            if T is None:
                continue
            for x in var(T):
                if not x or x.startswith(("✓", "§")) or not (isinstance(n, ast.Call) or EMO.match(x)) or x.startswith(INFO):
                    continue
                n_ += 1
                w = re.sub(r"^[^\wÁ-ž§]+", "", x)
                if w.startswith("§"):                # „🔄 {rada}“ – text rady hlídá Kontrola rad
                    continue
                if w.split()[0].lower().strip(",") not in POKYNY:
                    spatne.append(f"{f}:{n.lineno} {x}")
    assert n_ > 35 and not spatne, (n_, spatne)
    for al in ("LOW_VOLTAGE", "OVERLOAD", "HIGH_TEMPERATURE", "SHORT_CIRCUIT", "DC_RIPPLE", "FAULT", "LOW", "LOW_TEMPERATURE"):
        t, m = H.rada_menic(al)
        assert t.split()[0].lower() in POKYNY and m, (al, t)
    for v, riv in ((11.9, False), (11.0, False), (11.9, True)):
        b = H.bat_state(v, {}, H.DEFAULTS, riv)
        assert re.sub(r"^\W+", "", b["t"]).split()[0].lower().strip(",") in POKYNY and b["m"] and len(b["t"]) <= 80, b


@pravidlo
def a_obrazek_jedno_mereni():
    """7.31 (Petr 1. 1. 2027: „lednice bere proud, ale 16 W do chaty?“): odběr chaty z River v obou obrázcích jen přes rvDom (zásuvka River)."""
    src = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    assert src.count("const rvDom =") == 1 and src.count("rvDom(") == 2 and "r.outw || r.w" not in src and "w: x.outw" not in src


@pravidlo
def a_konec_podle_planu_neni_porucha():
    """0.87 (Petr 1. 1. 2027, „ano“: 19:40 Raspberry vypnulo zásuvku 7 podle plánu, 19:43 Petr vypnul motor → falešné „sám se zastavil“):
    vypnutí zásuvky 7 podle plánu / kvůli benzínu = konec nabíjení; další až novým Startem. „Nabíjet dál“ a dolitý benzín ho obnoví, Stop ne.
    Konec se hlásí hlídači dál, dokud motor běží."""
    import time as _t, types
    P = _pi() if "_pi" in globals() else None
    if P is None:
        import importlib.util
        sp = importlib.util.spec_from_file_location("chata_pi_t", os.path.join(ROOT, "pi", "chata_pi.py"))
        P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    ven, puv = [], (P.GEN, P.PWR)
    R = types.SimpleNamespace(send=lambda o: ven.append(o), send_lights=lambda: None)
    st = {"sched": {"t": 0, "gen": {"on": 0, "p7": "7"}}}
    try:
        w = P.Pwr(st, R)
        now = _t.time()
        w.cmd("start:benzin")
        assert w.active(now)
        st["sched"] = {"t": int(now), "gen": {"on": int(now) + 60, "p7": "7"}}
        w.konec()
        assert not w.active(now + 30) and not w.active(now + 400), "po konci podle plánu se nesmí brát jako běžící"
        P.GEN = types.SimpleNamespace(p7_first_off=True, p7_seen=now, p7_keep=False)
        w.pig_o = {"c": 1, "end": 0, "keep": 0, "t": 0}
        w.po_konci(now + 20)
        w.po_konci(now + 25)
        assert len(ven) == 1 and ven[0]["pig"]["end"] == 1 and ven[0]["pig"]["c"] == 0 and H.pi_end({"pig": ven[0]["pig"]}, now + 100)
        w.po_konci(now + 90)                                 # motor už nejede (zásuvka 7 zmizela) → nehlásí se
        assert len(ven) == 1
        w.pokracuj(); assert w.active(now + 60)               # „Nabíjet dál“ / dolitý benzín
        w.konec(); w.cmd("start:benzin"); assert w.active(_t.time())
        w.cmd("stop"); w.pokracuj(); assert not w.active(_t.time() + 1)   # po Stopu nic neobnoví
        # povel hlídače kvůli benzínu = konec, ruční vypnutí zásuvky ne
        w.cmd("start:benzin"); P.PWR = w
        g = P.Gen.__new__(P.Gen); g.st = st; g.p7_said = True
        g.tapo = types.SimpleNamespace(find=lambda n: {"ip": "x"})
        g.p7_ext("7", False); assert w.active(_t.time())
        g.p7_ext("7", False, "benzín 2 % – zastavit nabíjení"); assert not w.active(_t.time())
        g.p7_ext("7", True, "benzín dolitý"); assert w.active(_t.time())
    finally:
        P.GEN, P.PWR = puv


@pravidlo
def a_mala_river_nebudi():
    """7.33 (Petr 2. 1. 2027 v 5:39: „tohle když spím?? světla zhasnou za 12 hod a priorita nejvyšší?“): docházející malá River (jen světla)
    ve spánku nepřijde, jinak jednou s prioritou 3; velká bez proudu (lednice) budí dál."""
    _reset()
    import time as _t
    puv, zpr, spi = (H.ntfy, H.in_quiet, H.vydrz_mala, H.nouze_kam), [], [True]
    H.ntfy = lambda *a, **k: zpr.append((a[1], a[3]))
    H.in_quiet = lambda *a: spi[0]
    H.vydrz_mala = lambda *a, **k: _t.time() + 12 * 3600
    H.nouze_kam = lambda *a, **k: (None, None)
    try:
        cfg = {**H.DEFAULTS, "river_vymenit": True, "river_vymenit_pod": 15}
        mala = {"sn": "MALA01", "name": "malá", "online": 1, "soc": 12, "wh": 256, "in_w": 0, "out_w": 12}
        st = {}
        H.check_river(mala, st, "t", cfg, {})
        assert not zpr, zpr
        spi[0] = False
        H.check_river(mala, st, "t", cfg, {})
        assert len(zpr) == 1 and zpr[0][1] == 3, zpr
        next(iter(st["al"].values()))["last"] -= 7200
        H.check_river(mala, st, "t", cfg, {})
        assert len(zpr) == 1, "obyčejný pokyn jen jednou"
        spi[0] = True; zpr.clear()
        velka = {"sn": "VELKA1", "name": "ČERV", "online": 1, "soc": 2, "wh": 768, "in_w": 0, "out_w": 0}
        H.check_river(velka, {"rv_sup_last": "VELKA1"}, "t", cfg, {})
        assert len(zpr) == 1 and zpr[0][1] == 5, zpr
    finally:
        H.ntfy, H.in_quiet, H.vydrz_mala, H.nouze_kam = puv


# 7.34: co smí budit (kategorie 1) – jen ohrožení chodu chaty; cokoli nového se sem musí vědomě doplnit
BUDI = {"wire": "horké spoje", "fuse": "pojistka panelů (jen za slunce)", "pv": "jen za slunce", "data": "dochází data – stahuje se dál", "data_dev": "stahuje se dál",
        "fridge_vyp": "lednice", "fridge": "lednice", "plugs": "jen zásuvka lednice", "bat_low": "měnič se vypíná", "inv_al": "měnič se vypíná",
        "pi_down": "bez dat z chaty", "pi_ticho": "chata bez proudu", "wp_none": "energie nevydrží", "wp_fail": "energie nevydrží", "gen_off": "běží generátor",
        "k": "velká River bez proudu", "k_": "jen naléhavá rada", "gw": "Flip – nezapojený", "wifi": "Flip – nezapojený", "flip_low": "Flip – nezapojený",
        "flip_hot": "Flip – nezapojený", "router": "M7000 – nezapojený"}


@pravidlo
def a_ve_spanku_jen_ohrozeni_chaty():
    """7.34 (Petr 2. 1. 2027, „souhlasím“): ve spánku chodí jen upozornění ze seznamu BUDI; regulátor bez dat, mráz, slabé napájení Raspberry
    a zásuvky kromě lednice počkají do rána (přes den beze změny, i s opakováním)."""
    import ast
    nalez, kat = {}, {}
    for n in ast.walk(ast.parse(open(os.path.join(ROOT, "hlidac.py"), encoding="utf-8").read())):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "alarm" and len(n.args) > 4:
            kw = {k.arg: k.value for k in n.keywords}
            k = n.args[2].value if isinstance(n.args[2], ast.Constant) else ast.unparse(n.args[2])
            c = ast.unparse(kw["cat"]) if "cat" in kw else "1"
            kat[k] = (c, ast.unparse(kw["opak"]) if "opak" in kw else None)
            if c != "2":
                nalez[k] = n.lineno
    assert not set(nalez) - set(BUDI), f"budí, a není v seznamu: {set(nalez) - set(BUDI)}"
    assert kat["reg"] == ("2", None) and kat["frost"] == kat["pi_volt"] == ("2", "True"), kat
    assert "led_" in kat["plugs"][0]


def main():
    ok, bad = 0, []
    for f in TESTY:
        name = f.__name__
        doc = (f.__doc__ or "").strip().splitlines()[0]
        try:
            f()
            ok += 1
            print(f"✓ {doc}")
        except AssertionError as e:
            bad.append(name)
            print(f"✗ {doc}\n    → {e}")
        except Exception as e:
            bad.append(name)
            print(f"✗ {doc}\n    → CHYBA {type(e).__name__}: {e}")
            traceback.print_exc(limit=3)
    print(f"\nPravidla: {ok} ✓, {len(bad)} ✗" + (f" ({', '.join(bad)})" if bad else ""))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
