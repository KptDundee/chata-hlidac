"""6.547 (Petr 28. 12.: „vše má jít z jednoho místa“): celý hlídač na smyšlených datech – všechna místa, která říkají, do kdy něco vydrží
(plán, rada, aplikace, dlaždice, noční předpověď, výhled dne, týden, hodinky, malá River), musí říkat totéž. Volá test_pravidla.py."""
import contextlib
import io
import itertools
import json
import types
import urllib.request
from datetime import datetime, timedelta

import hlidac as H

TZ = H.TZ
d = lambda h, m=0, den=28: datetime(2026, 12, den, h, m, tzinfo=TZ)
clk, BODY, cfg = [0], [], H.load_config(H.os.path.join(H.os.path.dirname(H.os.path.abspath(H.__file__)), "nastaveni.txt"))
SITUACE = [x for i, x in enumerate(itertools.product(((3, 0), (7, 30), (8, 25), (11, 0), (15, 0), (18, 0), (21, 30)), ("s", "AAA111", "BBB222"),
                                                     (35, 60, 90), ((90, 40), (50, 80), (25, 20)), (0.1, 0.6), (0, 1)))]


class _R:
    def read(self):
        return b"{}"


class _DT(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime.fromtimestamp(clk[0], tz)


@contextlib.contextmanager
def nahrad():
    """falešný čas, žádná síť ani zprávy; po testu vše zpátky"""
    rt = H.time
    fk = types.SimpleNamespace(**{k: getattr(rt, k) for k in dir(rt) if not k.startswith("_")})
    fk.time, fk.sleep = (lambda: clk[0]), (lambda s: None)
    uo = lambda req, timeout=0: (BODY.append((getattr(req, "full_url", ""), getattr(req, "data", None))), _R())[1]
    puv = {k: getattr(H, k) for k in ("time", "datetime", "ntfy", "digest", "away_list", "sleep_ivs")}
    puv_u = urllib.request.urlopen
    H.time, H.datetime, H.ntfy, H.digest = fk, _DT, (lambda *a, **k: None), (lambda *a, **k: None)
    urllib.request.urlopen = uo
    try:
        yield
    finally:
        for k, v in puv.items():
            setattr(H, k, v)
        urllib.request.urlopen = puv_u


def run(tm,src,sol,rv,kwh,away):
    now=d(*tm); ts=now.timestamp(); clk[0]=ts
    H.away_list=lambda c,p,n,days=3:[(a,b,{}) for a,b in ([(d(17,0,29),d(20,0,29))] if away else []) if b>n]
    H.sleep_ivs=lambda c,n:[((d(0,0,1)+timedelta(days=x)).timestamp(),(d(0,0,1)+timedelta(days=x,hours=9)).timestamp()) for x in range(0,45) if n < d(0,0,1)+timedelta(days=x,hours=9) <= n+timedelta(days=4)]
    H.PLAN={} if isinstance(H.PLAN,dict) else H.PLAN
    pts, so_ = [], 95.0                                   # 6.548: % ubývá jako ve skutečnosti (klid 7,7 %/h, doma vzhůru 9 %/h), pak nabito
    t=ts-9*86400
    while t<=ts+1:
        x=datetime.fromtimestamp(t,TZ); h=x.hour+x.minute/60; kl_ = h < 9 or 17 <= h < 20 and x.day == 29 and away; w = 32.0 if kl_ else 38.0
        pv=max(0,1-abs(h-12)/3.2)*kwh*300; c=("s" if src=="s" else "r")
        k=src if src!="s" else None
        p={"t":int(t),"cs":c,"bat_v":12.5,"pv_w":pv,"bat_a":pv/13.0 if c=="r" else pv/13.0-w/.88/12.4,"hq":70.0,"tp":{"1":w if c=="s" else 0,"2":w if k=="AAA111" else 0,"3":w if k=="BBB222" else 0},"rv":[{"k":q,"o":w if q==k else 0,"i":0,"s":round(so_) if q==k else 60} for q in ("AAA111","BBB222")]}
        so_ = so_ - (8.0 if kl_ else 9.4) / 4 if so_ > 12 else 95.0
        if c=="s": p["mw"]=w
        pts.append(p); t+=900
    w=pts[-1]["tp"]; W=max(w.values())
    days={(now-timedelta(days=i)).strftime("%Y-%m-%d"):{"solar_kwh":kwh,"rv":{"SMALL1":{"s0":90,"s":60,"o":20,"i":0}},"tp":{"1":700}} for i in range(1,12)}
    days[now.strftime("%Y-%m-%d")]={"solar_kwh":kwh*max(0,min(1,(now.hour-8)/8))}
    data={"points":pts,"days":days,"hq":{"pct":float(sol)},"soc_est":sol,"cons_cmp":{"day_typ_wh":36*24},"last_full":ts-3*86400,"rivers_t":int(ts),
      "rv_cap":{},"last":{"pv_w":pts[-1]["pv_w"],"bat_v":12.5},
      "wxo":{"preds":[{"d":(now+timedelta(days=i)).strftime("%Y-%m-%d"),"kwh":kwh,"k1":kwh,"txt":"","code":3} for i in range(8)]},
      "inverter":{"t":int(ts),"mw":w["1"] or None,"rw":None if src=="s" else W,"tp":[{"ip":k,"w":v,"on":1} for k,v in w.items()]},
      "rivers":[{"sn":"RXSMALL1","name":"malá","wh":256,"soc":70,"in_w":0,"out_w":16 if tm[0]>=17 else 0,"online":True},
        {"sn":"RXAAA111","name":"(1) ČERV. VELKÁ","wh":768,"soc":rv[0],"in_w":0,"out_w":W if src=="AAA111" else 0,"online":True},
        {"sn":"RXBBB222","name":"(2) ŽLUT VELKÁ","wh":768,"soc":rv[1],"in_w":0,"out_w":W if src=="BBB222" else 0,"online":True}]}
    st={"soc":sol}; o=io.StringIO(); rise,set_=H.sun_times(cfg["sirka"],cfg["delka"],now.date()); err=[]
    with contextlib.redirect_stdout(o):
        H.day_outlook(data,st,now,"t",cfg,rise,set_)                # pomer dneska z minuleho behu (jako naostro)
        data.pop("fakta_x",None); st.clear(); st["soc"]=sol
        data["forecast"]=H.forecast(data,now,cfg)
        H.river_capacity(data,st,now,cfg)
        for k_,v_ in (("AAA111",992),("BBB222",906)): data["rv_cap"][k_].update(cap=420, n=8, chg={"per100":v_})
        for n,f in (("vyhled",lambda:data["wxo"].__setitem__("ol",H.outlook(data,st,cfg,now,"zima",data["wxo"]["preds"]))),("sup",lambda:H.river_supply(data,st,now,"t",cfg,rise,set_)),("run",lambda:H.river_runtimes(data,now,cfg)),
          ("plan",lambda:H.window_plan(data,st,now,"t",cfg)),("den",lambda:H.day_outlook(data,st,now,"t",cfg,rise,set_)),("run2",lambda:H.river_runtimes(data,now,cfg)),("karta",lambda:H.plan_card(data,st,now,cfg,"t")),("todo",lambda:H.build_todo(data,st,now,cfg,"t")),
          ("sol",lambda:data.__setitem__("sol_out",H.sol_outlook(data,ts,cfg))),("tiles",lambda:H.view_tiles(data,now,cfg)),("hod",lambda:H.watch_publish(data,{"bat_v":12.5,"status":0,"pv_w":1},st,now,"t",cfg))):
            try: f()
            except TimeoutError: raise
            except Exception as e: err.append(f"{n}: {type(e).__name__} {e}")
    b=next((json.loads(x[1]) for x in BODY[::-1] if x[0].endswith("-hodinky")),None); BODY.clear()
    W_=data.get("wtl") or {}; M=H.energy_model(data,cfg,now)
    td=data.get("todo") or {}
    return {"data":data,"src":src,"err":err,"sup":{k:(data.get("river_sup") or {}).get(k) for k in ("sn","until","ok_m","soc_m","t_m","lvl","soc")},"run":data.get("rv_run"),"runp":data.get("rv_run_plan"),"sm":data.get("sm_run"),
      "fc":{k:(data.get("forecast") or {}).get(k) for k in ("until","t_crit","t_off","soc_until","riv","draw_w")},"den":{k:(data.get("day_fc") or {}).get(k) for k in ("ok","t_empty","night_ok","t_empty_n","t50","end2","lvl_end","load_w","rem_kwh")},
      "tile":data.get("view"),"hod":{"u":((b or {}).get("rv") or {}).get("u"),"ok":((b or {}).get("rv") or {}).get("ok"),"fc":(b or {}).get("fc")},"so":data.get("sol_out"),
      "ol":[(x["d"],x["lvl"],x["m"],x["e"],x["full"]) for x in ((data["wxo"].get("ol") or {}).get("days") or [])],
      "wtl":{k:W_.get(k) for k in ("t","src","sol","rv","g")},"M":[M["alarm_soc"],M["cap"]],"rady":[x["txt"] for x in (td.get("list") or [])+(td.get("later") or [])],"chk":data.get("todo_chk"),
      "krok":{"s":[(t_,round(M["alarm_soc"]+v/M["cap"]*100,2)) for t_,v in H.prubeh(lambda v,t,dt:H.krok_sol(M,v,t,dt),M["ah_now"],ts,ts+86400)],
          "AAA111":[(t_,v) for t_,v in H.prubeh(lambda v,t,dt:H.krok_rv(M,v,H.rv_use_wh(data["rv_cap"]["AAA111"],768),t,dt),rv[0],ts,ts+86400)],"BBB222":[(t_,v) for t_,v in H.prubeh(lambda v,t,dt:H.krok_rv(M,v,H.rv_use_wh(data["rv_cap"]["BBB222"],768),t,dt),rv[1],ts,ts+86400)]}}


def rozdily(x):
    """→ [co si odporuje] (prázdné = všechna místa říkají totéž)"""
    out, D, src = list(x["err"]), x["data"], x["src"]
    hm = lambda t: datetime.fromtimestamp(t, TZ).strftime("%H:%M")
    b = lambda ok, co: None if ok else out.append(co)
    s, h, F, V, W = x["sup"], x["hod"], x["fc"], x["den"], x["wtl"]
    if s["until"]:
        b(s["until"] == x["run"][s["sn"]], f"River do: karta {hm(s['until'])} × seznam {hm(x['run'][s['sn']])}")
        b(h["u"] == s["until"], f"River do: aplikace {hm(s['until'])} × hodinky {h['u']}")
        b(h["ok"] == s["ok_m"], f"do rána: aplikace {s['ok_m']} × hodinky {h['ok']}")
        b((s["soc_m"] is None) or (s["soc_m"] >= 5) == bool(s["ok_m"]), f"do rána {s['ok_m']} × ráno {s['soc_m']} %")
    R = [t for t in (F.get("until"), s["t_m"], V.get("end2")) if t]
    b(not R or max(R) - min(R) <= 1, f"ráno: {[hm(t) for t in R]}")
    if F.get("until") and V.get("end2") and not F["riv"]:
        b((F["t_crit"] is None) == bool(V["night_ok"]), f"solár do rána: noc {F['t_crit'] is None} × den {V['night_ok']}")
        b(not F["t_crit"] or F["t_crit"] == V["t_empty_n"], f"solár dojde: noc {F['t_crit']} × den {V['t_empty_n']}")
    if W["t"]:
        C, lim = (W["sol"], x["M"][0]) if src == "s" else (W["rv"][src], 5)
        for i, (t, c, v) in enumerate(zip(W["t"], W["src"], C)):       # dokud chata podle plánu jede z téhož zdroje a nenabíjí se
            if c != src or W["g"][i] or v <= 0 or i + 1 >= len(W["t"]):
                break
            te, K = W["t"][i + 1], x["krok"][src]                          # konec kroku plánu v řadě výdrže (poměrně mezi kroky)
            z = next((n_ for n_, (t_, _) in enumerate(K) if t_ >= te), None)
            if not z:
                continue
            k = K[z - 1][1] + (K[z][1] - K[z - 1][1]) * (te - K[z - 1][0]) / (K[z][0] - K[z - 1][0])
            if abs(v - k) > 0.2:
                b(False, f"{hm(t)} plán {v} × výdrž {k:.1f}")
                break
            if v <= lim:
                u = s["until"] if src != "s" else (V.get("t_empty_n") or V.get("t_empty") or F.get("t_crit"))
                b(u and t - 60 <= u <= t + 660, f"dojde: plán {hm(t)} × aplikace {u and hm(u)}")
                if src != "s":
                    for r in x["rady"]:
                        b("počítej s tím" not in r or "River" not in r or hm(u) in r, f"dojde: rada „{r[:60]}“ × aplikace {hm(u)}")
                break
    sm = next(r for r in D["rivers"] if r["wh"] < 500)
    b(x["sm"] == H.vydrz_mala(D, cfg, datetime.fromtimestamp(clk[0], TZ), sm=sm), "malá River: aplikace × upozornění")
    return out
