#!/usr/bin/env python3
"""6.439: jedno místo pro novou verzi – VERSION a WEB_VER ve web/index.html vždy spolu (dřív se WEB_VER tiše nezměnil
a aplikace zůstala na 6.424). 6.455: nová verze jen když projdou testy pravidel (tests/test_pravidla.py); jinak se vše vrátí.
Použití: python3 tools/bump.py 6.455"""
import os
import re
import subprocess
import sys

v = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pv, pw = os.path.join(root, "VERSION"), os.path.join(root, "web", "index.html")
old_v, old_w = open(pv).read(), open(pw).read()
new_w, n = re.subn(r'const WEB_VER = "[\d.]+"', f'const WEB_VER = "{v}"', old_w, count=1)
if n != 1:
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
