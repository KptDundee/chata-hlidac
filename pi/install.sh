#!/bin/bash
# Instalace „Chata Raspberry“ – spouštět na Raspberry:
#   curl -sL https://raw.githubusercontent.com/KptDundee/chata-hlidac/main/pi/install.sh | sudo bash
# Opakované spuštění je v pořádku (aktualizuje program, nastavení ponechá; „sudo bash -s klice“ = zadat všechny klíče
# znovu, „sudo bash -s tapo“ = jen účet Tapo).
set -e
RAW=https://raw.githubusercontent.com/KptDundee/chata-hlidac/main/pi
[ "$(id -u)" = 0 ] || { echo "Spusť to přes sudo."; exit 1; }

echo "== 1/5 Program a balíčky"
# krok 2 (zásuvky a světla Tapo): šifrování a spojení s prostředníkem – jednorázově, z balíčků systému (~20 MB dat)
if ! python3 -c "import cryptography, websocket, paho.mqtt.client" 2>/dev/null; then
  echo "Instaluji balíčky (jednorázově, chvíli to trvá)…"
  apt-get update -qq >/dev/null
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python3-cryptography python3-websocket python3-paho-mqtt python3-bleak bluez >/dev/null
  systemctl enable --now bluetooth 2>/dev/null || true      # 0.13: teploměry a Victron přes Bluetooth
  rfkill unblock bluetooth 2>/dev/null; bluetoothctl power on >/dev/null 2>&1 || true   # 0.14
  apt-get install -y -qq nftables >/dev/null || true          # 0.22: data jen přes internet
  apt-get install -y -qq python3-pip >/dev/null; { pip3 install -q --break-system-packages --ignore-installed typing_extensions && pip3 install -q --break-system-packages pytapo; } >/dev/null 2>&1 || echo "pytapo (kamery) se NEPOVEDLO nainstalovat"   # 0.16
  python3 -c "import cryptography, websocket, paho.mqtt.client" && echo "Balíčky: v pořádku ✓" || echo "Balíčky se NEPOVEDLY nainstalovat"
fi
mkdir -p /opt/chata-pi /etc/chata-pi /var/lib/chata-pi
curl -sfL "$RAW/chata_pi.py" -o /opt/chata-pi/chata_pi.py.new
python3 -m py_compile /opt/chata-pi/chata_pi.py.new
mv /opt/chata-pi/chata_pi.py.new /opt/chata-pi/chata_pi.py
chmod 700 /etc/chata-pi

echo "== 2/5 Klíče"
touch /etc/chata-pi/conf; chmod 600 /etc/chata-pi/conf
if ! grep -q '^GH_TOKEN=.' /etc/chata-pi/conf || [ "$1" = "klice" ]; then
  echo "Klíč z GitHubu (začíná github_pat_…). Při psaní/vkládání se nic nezobrazuje – to je v pořádku. Potvrď Enterem:"
  read -rs GHT < /dev/tty; echo
  echo "Téma ntfy (stejné jako v aplikaci Chata brána na Flipu). Potvrď Enterem:"
  read -rs NT < /dev/tty; echo
  umask 077
  grep -v -e '^GH_TOKEN=' -e '^NTFY_TOPIC=' /etc/chata-pi/conf > /etc/chata-pi/conf.new || true
  printf 'GH_TOKEN=%s\nNTFY_TOPIC=%s\n' "$GHT" "$NT" >> /etc/chata-pi/conf.new
  mv /etc/chata-pi/conf.new /etc/chata-pi/conf; chmod 600 /etc/chata-pi/conf
  unset GHT NT
fi
if ! grep -q '^TAPO_EMAIL=.' /etc/chata-pi/conf || [ "$1" = "klice" ] || [ "$1" = "tapo" ]; then
  echo "E-mail k účtu Tapo (stejný jako v aplikaci Tapo). Zobrazuje se. Potvrď Enterem:"
  read -r TE < /dev/tty
  echo "Heslo k účtu Tapo. Při psaní se nic nezobrazuje. Potvrď Enterem:"
  read -rs TP < /dev/tty; echo
  umask 077
  grep -v -e '^TAPO_EMAIL=' -e '^TAPO_PASSWORD=' /etc/chata-pi/conf > /etc/chata-pi/conf.new || true
  printf 'TAPO_EMAIL=%s\nTAPO_PASSWORD=%s\n' "$TE" "$TP" >> /etc/chata-pi/conf.new
  mv /etc/chata-pi/conf.new /etc/chata-pi/conf; chmod 600 /etc/chata-pi/conf
  unset TE TP
fi
# krok 3 (generátor): účet EcoFlow – stejný e-mail a heslo jako v aplikaci EcoFlow na telefonu
if ! grep -q '^ECOFLOW_EMAIL=.' /etc/chata-pi/conf || [ "$1" = "klice" ] || [ "$1" = "ecoflow" ]; then
  echo "E-mail k účtu EcoFlow (jako v aplikaci EcoFlow). Zobrazuje se. Potvrď Enterem (prázdné = přeskočit):"
  read -r EE < /dev/tty
  if [ -n "$EE" ]; then
    echo "Heslo k účtu EcoFlow. Při psaní se nic nezobrazuje. Potvrď Enterem:"
    read -rs EP < /dev/tty; echo
    umask 077
    grep -v -e '^ECOFLOW_EMAIL=' -e '^ECOFLOW_PASSWORD=' /etc/chata-pi/conf > /etc/chata-pi/conf.new || true
    printf 'ECOFLOW_EMAIL=%s\nECOFLOW_PASSWORD=%s\n' "$EE" "$EP" >> /etc/chata-pi/conf.new
    mv /etc/chata-pi/conf.new /etc/chata-pi/conf; chmod 600 /etc/chata-pi/conf
  fi
  unset EE EP
fi
# krok 7b (router M7000 – baterie, data): heslo správce routeru (jako v Bráně na Flipu) – jen „sudo bash -s router“
if [ "$1" = "klice" ] || [ "$1" = "router" ]; then
  echo "Heslo správce routeru M7000 (stejné jako v aplikaci Brána na Flipu). Při psaní se nic nezobrazuje. Potvrď Enterem (prázdné = přeskočit):"
  read -rs RP < /dev/tty; echo
  if [ -n "$RP" ]; then
    umask 077
    grep -v -e '^ROUTER_PASSWORD=' /etc/chata-pi/conf > /etc/chata-pi/conf.new || true
    printf 'ROUTER_PASSWORD=%s\n' "$RP" >> /etc/chata-pi/conf.new
    mv /etc/chata-pi/conf.new /etc/chata-pi/conf; chmod 600 /etc/chata-pi/conf
    echo "Heslo routeru: uložené ✓"
  fi
  unset RP
fi
cv() { grep "^$1=" /etc/chata-pi/conf | head -1 | cut -d= -f2-; }   # hodnoty se nečtou jako příkazy (heslo může mít $ apod.)
GH_TOKEN=$(cv GH_TOKEN); NTFY_TOPIC=$(cv NTFY_TOPIC); TAPO_EMAIL=$(cv TAPO_EMAIL); EF_EMAIL=$(cv ECOFLOW_EMAIL)
code=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $GH_TOKEN" \
  https://api.github.com/repos/KptDundee/chata-hlidac/actions/workflows/hlidac.yml)
if [ "$code" = 200 ]; then echo "Klíč GitHub: v pořádku ✓"; else echo "Klíč GitHub NEFUNGUJE (HTTP $code) – spusť znovu s: ... | sudo bash -s klice"; fi
[ -n "$NTFY_TOPIC" ] && echo "Téma ntfy: zadané ✓" || echo "Téma ntfy: CHYBÍ"
[ -n "$TAPO_EMAIL" ] && echo "Účet Tapo: zadaný ✓" || echo "Účet Tapo: CHYBÍ"
if [ -n "$EF_EMAIL" ]; then
  ok=$(EPW="$(cv ECOFLOW_PASSWORD)" python3 - "$EF_EMAIL" <<'PY' 2>/dev/null
import sys, json, base64, urllib.request, os
pw = os.environ.get("EPW", "")
for h in ("api-e.ecoflow.com", "api.ecoflow.com"):
    try:
        r = urllib.request.Request(f"https://{h}/auth/login", data=json.dumps({"email": sys.argv[1], "password": base64.b64encode(pw.encode()).decode(), "scene": "IOT_APP", "userType": "ECOFLOW"}).encode(), headers={"content-type": "application/json", "lang": "en_US"})
        d = json.loads(urllib.request.urlopen(r, timeout=20).read())
        if str(d.get("code")) == "0":
            print("ok"); break
    except Exception:
        pass
PY
)
  [ "$ok" = "ok" ] && echo "Účet EcoFlow: přihlášení v pořádku ✓" || echo "Účet EcoFlow: přihlášení NEJDE – spusť znovu s: ... | sudo bash -s ecoflow"
else
  echo "Účet EcoFlow: nezadaný (generátor zatím neřídí)"
fi

echo "== 3/5 Šetření dat a SD karty"
# automatické stahování seznamů balíčků by spotřebovalo desítky MB měsíčně z tarifu M7000
systemctl disable --now apt-daily.timer apt-daily-upgrade.timer man-db.timer 2>/dev/null || true
systemctl disable --now rpi-connect.service rpi-connect-wayvnc.service 2>/dev/null || true
# log jen v paměti (SD karta se neopotřebovává, výpadek proudu ho nepoškodí)
mkdir -p /etc/systemd/journald.conf.d
printf '[Journal]\nStorage=volatile\nRuntimeMaxUse=20M\n' > /etc/systemd/journald.conf.d/chata.conf
systemctl restart systemd-journald
# Wi‑Fi bez úsporného režimu (stabilnější spojení)
if [ -d /etc/NetworkManager/conf.d ]; then
  printf '[connection]\nwifi.powersave = 2\n' > /etc/NetworkManager/conf.d/chata-wifi.conf
fi

echo "== 4/5 Služba"
cat > /etc/systemd/system/chata-pi.service <<UNIT
[Unit]
Description=Chata Raspberry (brana hlidace)
After=network-online.target time-sync.target
Wants=network-online.target

[Service]
ExecStart=/usr/bin/python3 /opt/chata-pi/chata_pi.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable chata-pi.service >/dev/null
systemctl restart chata-pi.service

echo "== 5/5 Kontrola"
sleep 40
systemctl is-active --quiet chata-pi.service && echo "Služba běží ✓" || echo "Služba NEBĚŽÍ"
journalctl -u chata-pi -n 12 --no-pager -o cat
echo "Hotovo."
