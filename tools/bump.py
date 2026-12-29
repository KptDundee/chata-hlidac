#!/usr/bin/env python3
"""6.439: jedno místo pro novou verzi – VERSION a WEB_VER ve web/index.html vždy spolu (dřív se WEB_VER tiše nezměnil
a aplikace zůstala na 6.424). 6.455: nová verze jen když projdou testy pravidel (tests/test_pravidla.py); jinak se vše vrátí.
7.00 (Petr 29. 12.: „číslování vždy max .99, jinak se mění to před tím“): po X.99 je (X+1).00; bez čísla se vezme další samo. K verzi
patří datum vydání (WEB_DEN).
Použití: python3 tools/bump.py [7.05]"""
import os
import re
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dalsi(v):
    """další verze: X.00 … X.99, potom (X+1).00"""
    a, b = (int(x) for x in v.strip().split("."))
    return f"{a}.{b + 1:02d}" if b < 99 else f"{a + 1}.00"


v = sys.argv[1] if len(sys.argv) > 1 else dalsi(open(os.path.join(root, "VERSION")).read())
if not re.fullmatch(r"\d+\.\d\d", v):
    sys.exit("CHYBA: verze má tvar X.YY (nejvýš X.99, pak další celé číslo)")
pv, pw = os.path.join(root, "VERSION"), os.path.join(root, "web", "index.html")
old_v, old_w = open(pv).read(), open(pw).read()
new_w, n = re.subn(r'const WEB_VER = "[\d.]+"', f'const WEB_VER = "{v}"', old_w, count=1)
dnes = datetime.now(ZoneInfo("Europe/Prague"))
new_w, n2 = re.subn(r'WEB_DEN = "[^"]*"', f'WEB_DEN = "{dnes.day}. {dnes.month}."', new_w, count=1)
if n != 1 or n2 != 1:
    sys.exit("CHYBA: WEB_VER ve web/index.html nenalezen")
open(pv, "w").write(v + "\n")
open(pw, "w").write(new_w)
r = subprocess.run([sys.executable, os.path.join(root, "tests", "test_pravidla.py")], capture_output=True, text=True)
print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("✗", "    →", "Pravidla:"))))
if r.returncode != 0:
    open(pv, "w").write(old_v)
    open(pw, "w").write(old_w)
    sys.exit("CHYBA: testy pravidel neprošly – verze se nevydává (oprav kód; když se pravidlo změnilo, nejdřív test)")
print("verze", v)
