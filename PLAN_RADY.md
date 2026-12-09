# Plán: jedna rada „přepni / nabij“ (dohodnuto 5. 12. 2026, provedeno 9. 12. 2026 ve verzi 6.298)

Problém (5. 12.): obrázek „přepoj na ČERV“, dlaždice „před spaním“ – rady vyrábí víc pravidel, každé počítá po svém.

## Návrh
Jediný, kdo rozhoduje, co a kdy přepnout / nabít = **plán okna** (`window_plan`). Zapíše jednu akci
(co, na co, od kdy, do kdy, proč). Dlaždice, obrázek (`sceneTask`), animace (`planFrames`) i upozornění ukazují tuto akci.

| Místo | Co s ním |
|---|---|
| A plán okna (kdykoli do / před spaním / mělo být před spaním / nabij do) | zůstává – jediný zdroj |
| B Výhled dne: „přepni na River X (N %)“ (~ř. 6869, příčina rozporu), „přepni na solár…“ (5, 7, 9) | pryč – rada z plánu |
| B spodní hranice baterie (`sol_back`, `sol_back2`) | pojistka, cílovou River říká plán |
| B dobíjení do plna, šetření soláru | jen informace, bez vlastní rady |
| C `eve_plan` (druhý výpočet solár → River, alarm `eve`, zpráva 🔌) | pryč |
| D `urgent_river` | jen pojistka „solár do rána nevydrží“, text z plánu |
| E `check_river` (River dochází / vypnula) | pojistka, cíl z plánu |
| F `dep_confirm` | zůstává (bere plán) |
| G `away_plan` 7 dní | zůstává, nesmí radit nic jiného než plán okna |
| H `away_surplus` | zůstává |
| I `river_charge_hint` (`rvchg`, vypnuté) | smazat |
| web obrázek | stejná akce jako dlaždice |
| web dlaždice soláru (`eveRow`) | pryč |
| web animace | „přepni“ z akce plánu |

Pojistka, která hlásí něco, s čím plán nepočítal → zápis do logu (chyba v plánu).
Postup po částech, po každé kontrola běhu hlídače.

## Stav 9. 12. 2026 (6.298)
- Hotovo: rada „přepni teď“ jen z plánu (window_plan, s důvodem); Výhled dne a večerní „Kdy na River“ radí jen jako
  záloha bez plánu; obrázek = dlaždice (nejdůležitější rada); dlaždice soláru bez večerního výpočtu, když je plán.
- Dřív (6.274–6.297): přepnutí s časem jediné (sw_to), šetření soláru platí ve Výhledu, v plánu i na krátká „pryč“,
  nabíjení s nejpozdějším začátkem z více cílů, animace podle stejného času.
- Vyřešeno 6.299: „před odjezdem zapoj nabíjení River ze soláru“ se při šetření soláru neposílá (baterie má vždy přednost).
