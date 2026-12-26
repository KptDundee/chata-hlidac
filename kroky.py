"""Jeden seznam kroků (6.531, Petr 26. 12. 2026: „konečný cíl je mít takové rady, které já budu jen vykonávat a nebudu u nich muset
přemýšlet“; „ano, začni“). KROK 1 – JEN NA POZADÍ: spočítá se vedle dnešních rad a rozdíly se zapíšou do záznamu běhu. V aplikaci,
v upozorněních ani v Raspberry se nic nemění.

Zásada: krok = místo v průběhu plánu (wtl – totéž, co kreslí animace), kde se mění zdroj chaty. Nic se tu nerozhoduje znovu
a žádné místo si nesmí přidat vlastní krok. Zatím jen přepínání zdrojů; nabíjení přijde potom.
Dohodnutá pravidla o ČASE kroku (ne o tom, co udělat):
  • ve spaní a pryč nejde přepnout → krok patří před ně (6.468);
  • méně než 30 min před spaním / odjezdem → „kdykoli do“ jejich začátku (6.490);
  • přepnout z River na jinou River není spěch, když ta současná vydrží do spaní / odjezdu (6.274);
  • co se mělo přepnout před spaním a nepřepnulo se, platí dál (6.194)."""

TED = 300          # do 5 min = „teď“ (stejně jako rady)


def kroky(T, C, ts, real, away, sleep, vydrzi=None, duvod=None, konec=24 * 3600):
    """T, C = průběh plánu (čas, zdroj), real = z čeho chata jede teď, away / sleep = [(od, do)], vydrzi = do kdy vydrží současná
    River (None = neví se / nabíjí se), duvod(čas, z, na) → text. Vrací [{t, d, kdy: teď|do|v, fr, to, proc}] v pořadí."""
    bl = []
    for a, b in sorted(list(away) + list(sleep)):
        if bl and a <= bl[-1][1] + 600:
            bl[-1] = (bl[-1][0], max(bl[-1][1], b))
        else:
            bl.append((a, b))
    if not T or len(T) != len(C):
        return []
    i0 = next((i for i, t in enumerate(T) if t >= ts - 300), None)
    if i0 is None:
        return []
    out, cur = [], real if real is not None else C[i0]
    for i in range(i0, len(T)):
        if T[i] > ts + konec:
            break
        if C[i] == cur:
            continue
        a = ts if i == i0 else T[i]
        b = next((x for x in bl if x[0] <= a < x[1]), None)
        if b and b[0] <= ts:                               # právě spím / jsem pryč
            if any(x[0] <= ts < x[1] for x in away):
                cur = C[i]                                  # pryč přepnout nejde – krok není
                continue
            k = {"d": int(ts), "kdy": "teď"}               # mělo být před spaním – platí dál
        else:
            n = b or next((x for x in bl if 0 < x[0] - a <= 1800), None)
            if not n and a <= ts + TED and cur != "s" and C[i] != "s" and vydrzi:
                n = next((x for x in bl if x[0] > ts and x[0] <= vydrzi), None)
            k = {"d": int(n[0]), "kdy": "do"} if n else {"d": int(a), "kdy": "teď" if a <= ts + TED else "v"}
        k.update(t=int(a), fr=cur, to=C[i], proc=duvod(a, cur, C[i]) if duvod else None)
        while out and out[-1]["d"] >= k["d"]:              # dřívější krok by se dělal ve stejnou chvíli nebo později → nahrazen
            k["fr"] = out.pop()["fr"]
        cur = C[i]
        if k["fr"] != k["to"]:
            out.append(k)
    return out


def porovnej(nove, stare, ts):
    """stare = [(na co, kdy, text)] z dnešních rad. Vrací seznam rozdílů větou; stejný zdroj do 30 min = shoda."""
    zb, r = list(stare), []
    for k in nove:
        m = min((x for x in zb if x[0] == k["to"]), key=lambda x: abs((x[1] or ts) - k["d"]), default=None)
        if m is None:
            r.append(("chybí v radách", k, None))
            continue
        zb.remove(m)
        if abs((m[1] or ts) - k["d"]) > 1800:
            r.append(("jiný čas", k, m))
    return r + [("navíc v radách", None, x) for x in zb]
