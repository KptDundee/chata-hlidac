# Chata Raspberry (Raspberry Pi Zero 2 W na chatě)

Brána hlídače na chatě. Postupně přebírá práci Flipu; počítání a web zůstávají na GitHubu (datový limit M7000).

| krok | co dělá | stav |
|---|---|---|
| 1 | hodiny (hlídač přesně každých 10 min), měření dat, hlášení stavu, samoaktualizace | hotovo (0.1) |
| 2 | Tapo zásuvky a světla, zdání přítomnosti, vítání podle příjezdu, záznam činností (graf na webu) | hotovo (0.2–0.6) |
| 3 | nabíjení z generátoru – A: zásuvka 7 podle motoru (0.8–0.10); B: celé řízení výkonu River (0.11) | A hotovo, B k vyzkoušení |
| 4 | Bluetooth: teploměry Xiaomi, Victron (0.13; klíče předá Brána 1.9.30) | k vyzkoušení (souběžně s Flipem) |
| 5 | kamery Tapo: režim soukromí podle přítomnosti (0.16; balíček pytapo) | k vyzkoušení |
| 6 | rychlá upozornění: bez 230 V, alarm měniče (záloha Flipu), generátor se zastavil (0.17) | k vyzkoušení |
| 7 | Flip pryč – 7a balík dat (0.19), 7b router M7000 (0.19, heslo „sudo bash -s router“), 7c přepnutí | 7a/7b k vyzkoušení (souběžně) |
| 8 | bez GitHubu: hlídač (Python, beze změny) počítá na Raspberry; místo celého souboru (2,4 MB) posílá jen malé přírůstky do Cloudflare, web si historii skládá z nich (datový limit M7000) | poslední |

Instalace: `curl -sL https://raw.githubusercontent.com/KptDundee/chata-hlidac/main/pi/install.sh | sudo bash`
Klíče znovu: `... | sudo bash -s klice`. Log: `journalctl -u chata-pi -f`.

- Nastavení `/etc/chata-pi/conf` (600): `GH_TOKEN` (jemný klíč GitHubu jen na Actions tohoto repozitáře), `NTFY_TOPIC`.
- Hlášení jednou za hodinu do ntfy `<téma>-pihb`: `zije|verze|uptime|dnes rx|dnes tx|období rx|období tx|období od|CPU °C|spuštění ok|chyby`.
- Plánovaný běh na GitHubu se přeskočí, když hlídač někdo spustil před méně než 15 min (Raspberry / web).
- Aktualizace: každých 6 h porovná `pi/VERSION` a stáhne `pi/chata_pi.py`.
- Šetření: vypnuté automatické `apt update` (data), log jen v paměti (SD karta).
