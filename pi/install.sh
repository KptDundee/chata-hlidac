#!/bin/bash
# Instalace „Chata Raspberry“ – spouštět na Raspberry:
#   curl -sL https://raw.githubusercontent.com/KptDundee/chata-hlidac/main/pi/install.sh | sudo bash
# Opakované spuštění je v pořádku (aktualizuje program, nastavení ponechá; „sudo bash -s klice“ = zadat klíče znovu).
set -e
RAW=https://raw.githubusercontent.com/KptDundee/chata-hlidac/main/pi
[ "$(id -u)" = 0 ] || { echo "Spusť to přes sudo."; exit 1; }

echo "== 1/5 Program"
mkdir -p /opt/chata-pi /etc/chata-pi /var/lib/chata-pi
curl -sfL "$RAW/chata_pi.py" -o /opt/chata-pi/chata_pi.py.new
python3 -m py_compile /opt/chata-pi/chata_pi.py.new
mv /opt/chata-pi/chata_pi.py.new /opt/chata-pi/chata_pi.py
chmod 700 /etc/chata-pi

echo "== 2/5 Klíče"
if [ ! -s /etc/chata-pi/conf ] || [ "$1" = "klice" ]; then
  echo "Klíč z GitHubu (začíná github_pat_…). Při psaní/vkládání se nic nezobrazuje – to je v pořádku. Potvrď Enterem:"
  read -rs GHT < /dev/tty; echo
  echo "Téma ntfy (stejné jako v aplikaci Chata brána na Flipu). Potvrď Enterem:"
  read -rs NT < /dev/tty; echo
  umask 077
  printf 'GH_TOKEN=%s\nNTFY_TOPIC=%s\n' "$GHT" "$NT" > /etc/chata-pi/conf
  chmod 600 /etc/chata-pi/conf
  unset GHT NT
fi
. /etc/chata-pi/conf
code=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $GH_TOKEN" \
  https://api.github.com/repos/KptDundee/chata-hlidac/actions/workflows/hlidac.yml)
if [ "$code" = 200 ]; then echo "Klíč GitHub: v pořádku ✓"; else echo "Klíč GitHub NEFUNGUJE (HTTP $code) – spusť znovu s: ... | sudo bash -s klice"; fi
[ -n "$NTFY_TOPIC" ] && echo "Téma ntfy: zadané ✓" || echo "Téma ntfy: CHYBÍ"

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
sleep 5
systemctl is-active --quiet chata-pi.service && echo "Služba běží ✓" || echo "Služba NEBĚŽÍ"
journalctl -u chata-pi -n 5 --no-pager -o cat
echo "Hotovo."
