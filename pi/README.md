# Chata Raspberry (Raspberry Pi Zero 2 W na chatě)

Brána hlídače na chatě. Postupně přebírá práci Flipu; počítání a web zůstávají na GitHubu (datový limit M7000).

| krok | co dělá | stav |
|---|---|---|
| 1 | hodiny (hlídač přesně každých 10 min), měření dat, hlášení stavu, samoaktualizace | 0.1 |
| 2 | Tapo zásuvky a světla (simulace přítomnosti, terasa při příjezdu) | – |
| 3 | Bluetooth: Victron, teploměry Xiaomi | – |
| 4 | rychlé poplachy přímo z chaty (230 V, generátor) | – |
| 5 | Flip už není brána | – |

Instalace: `curl -sL https://raw.githubusercontent.com/KptDundee/chata-hlidac/main/pi/install.sh | sudo bash`
Klíče znovu: `... | sudo bash -s klice`. Log: `journalctl -u chata-pi -f`.

- Nastavení `/etc/chata-pi/conf` (600): `GH_TOKEN` (jemný klíč GitHubu jen na Actions tohoto repozitáře), `NTFY_TOPIC`.
- Hlášení jednou za hodinu do ntfy `<téma>-pihb`: `zije|verze|uptime|dnes rx|dnes tx|období rx|období tx|období od|CPU °C|spuštění ok|chyby`.
- Plánovaný běh na GitHubu se přeskočí, když hlídač někdo spustil před méně než 15 min (Raspberry / web).
- Aktualizace: každých 6 h porovná `pi/VERSION` a stáhne `pi/chata_pi.py`.
- Šetření: vypnuté automatické `apt update` (data), log jen v paměti (SD karta).
