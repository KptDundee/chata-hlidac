#!/usr/bin/env python3
"""6.439: jedno místo pro novou verzi – VERSION a WEB_VER ve web/index.html vždy spolu (dřív se WEB_VER tiše nezměnil
a aplikace zůstala na 6.424). Použití: python3 tools/bump.py 6.439"""
import re, sys, os
v = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
open(os.path.join(root, "VERSION"), "w").write(v + "\n")
p = os.path.join(root, "web", "index.html")
s = open(p).read()
s2, n = re.subn(r'const WEB_VER = "[\d.]+"', f'const WEB_VER = "{v}"', s, count=1)
if n != 1:
    sys.exit("CHYBA: WEB_VER ve web/index.html nenalezen")
open(p, "w").write(s2)
print("verze", v)
