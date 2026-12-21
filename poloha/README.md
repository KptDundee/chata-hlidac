# Chata poloha

Malá aplikace do telefonu: hlídá okruh kolem chaty (systémové hlídání polohy Androidu) a při vjezdu pošle do ntfy
`<topic>-geo` zprávu „prijezd“, při výjezdu „odjezd“. Brána na Flipu ji hned zachytí a spustí hlídače.

- Oprávnění: jen internet a poloha („Povolit vždy“). Žádný přístup k souborům.
- Topic a poloha chaty se zadávají v aplikaci a jsou jen v telefonu (repozitář je veřejný).
- Wi‑Fi a hotspot na chatě přepíná rutina Samsungu (běžná aplikace to na novém Androidu nesmí).
- Sestavení: otevřít složku `poloha` v Android Studiu a dát ▶ Run.

## 1.2
- **Hlášení „žiju“** jednou za hodinu do `<topic>-geohb` (Flip ho neodebírá): jak stará je poslední poloha, kterou telefon zná. Novou polohu nezjišťuje, baterii skoro nestojí. Hlídač to ukáže v obrázku chaty vlevo nahoře: 📍 poloha ✓ (zeleně) nebo 📍 poloha 3 h (oranžově, když ji Android uspal).
- **🚗 Jedu na chatu**: režim cesty – poloha každou minutu (úsporně, bez GPS), nejdéle 2 h; v okruhu pošle „prijezd“ a sám skončí. Během cesty je v liště oznámení s tlačítkem Zastavit. V obrázku chaty „🚗 jedeš na chatu“.
- Příjezd se pošle jen jednou, i když ho pozná režim cesty i hlídání okruhu.

## 1.3
- Režim cesty jde zapnout a vypnout přímo z webu hlídače (tlačítko 🚗 v obrázku chaty): web otevře odkaz `chatapoloha://trip` / `chatapoloha://stop`, aplikace se na okamžik ukáže, režim zapne / vypne a vrátí tě zpátky.

## 1.4
- **Poloha každých 15 minut** (Petr 21. 12.: Android neohlásil odjezd, hlídač si myslel, že jsem na chatě – „chci, aby byla poloha určená; pokud není, platí kalendář“). Hlášení do `<topic>-geohb` má navíc „v okruhu 1/0/-1“: aplikace každých 15 min zjistí aktuální polohu (úsporně – Wi‑Fi a vysílače, GPS jen když to jinak nejde; když se nepodaří, poslední známou) a řekne, jestli je telefon v okruhu kolem chaty. Hlídač bere polohu mladší 25 min jako známou – pak rozhoduje ona, jinak kalendář. Oprávnění stejná jako dosud.
