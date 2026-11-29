# Chata poloha

Malá aplikace do telefonu: hlídá okruh kolem chaty (systémové hlídání polohy Androidu) a při vjezdu pošle do ntfy
`<topic>-geo` zprávu „prijezd“, při výjezdu „odjezd“. Brána na Flipu ji hned zachytí a spustí hlídače.

- Oprávnění: jen internet a poloha („Povolit vždy“). Žádný přístup k souborům.
- Topic a poloha chaty se zadávají v aplikaci a jsou jen v telefonu (repozitář je veřejný).
- Wi‑Fi a hotspot na chatě přepíná rutina Samsungu (běžná aplikace to na novém Androidu nesmí).
- Sestavení: otevřít složku `poloha` v Android Studiu a dát ▶ Run.
