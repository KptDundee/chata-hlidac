# Pravidla chaty – katalog (inventura 16. 12. 2026)

Cíl: každé pravidlo a každé rozhodnutí se počítá **na jediném místě** (hlídač → `data["rozhodnuti"]`), všechny ostatní
části (aplikace, animace, hodinky, upozornění, Raspberry) ho jen převezmou. Změna pravidla = změna na jednom místě.

Značky: ✅ jedno místo · ⚠ víc míst (duplicita) · ❌ rozpor (různé výsledky)

---

## Výjimky z „rozhoduje jen hlídač“ (Petr 20. 12.)
Mimo hlídač smí rozhodovat jen:
1. **okamžitá reakce na tlačítko** (Zatopeno, hrnec…) – než hlídač znovu proběhne;
2. **záloha při výpadku** – data hlídače jsou stará / hlídač neběží; musí používat stejné parametry (nastavení) jako hlídač a být označená jako záloha;
3. **rychlé řízení v Raspberry** (výkon River každých 10 s, světla, zásuvky) – pravidla a parametry dostává od hlídače.
Všechno ostatní počítá hlídač na jednom místě, ostatní jen převezmou.

Výhled solární baterie – odpověď „přepnout na solár?“ (z rad hlídače, stejná jako „Co teď udělat“; bez plánu záloha podle výhledu dne), „plán přepne na River včas“ (výhled pak není červený), barva výhledu a „do rána ze soláru“ počítá hlídač (`sol_outlook` → `data.sol_out`); aplikace ukáže na dlaždici, ve výhledu, v řádku „do rána“ i na superstránce („Na noc“) (Petr 21. 12.).

Solární baterie – stav podle napětí (slábne pod 12,2 V do 12,5 V, kritická pod 12,0 V do 12,2 V, měnič odpojuje pod odpojeni_V; chata na River → bez rady „přepni na River“) počítá jen hlídač (`bat_state` → `data.bat`) pro upozornění, aplikaci (stav baterie, hlavní stránka, dlaždice, přehled) i hodinky (Petr 21. 12.). Barvení starých hodnot a předpovědí v grafech a tabulkách jsou jen orientační hranice z nastavení. Rada „omez spotřebu“ u slábnoucí baterie jen když podle plánu solár nevydrží (výhled soláru warn / bad); když plán se solárem počítá, zůstane jen stav „Baterie slábne“ (6.481, Petr 22. 12.).

Napájecí River – barva a „vydrží do rána“ počítá hlídač (`rv_lvl` → `river_sup.lvl`, `ok_m`; seznam River `rivers[].lvl`): 🔴 dojde do 30 min / bez proudu, 🟠 ≤ 15 % nebo do rána nevydrží, 🟢 jinak (Petr 21. 12.). Aplikace nic nedopočítává; rada na dlaždici jen z rad hlídače.

## A. Přítomnost – doma / pryč / spím
| Pravidlo | Zdroj |
|---|---|
| Pryč = kalendář (plán týdne), cesta se počítá k „pryč“ | Petr |
| **Přítomnost – jediné pravidlo (6.480):** poloha z telefonu mladší 25 min rozhoduje (příjezd / v okruhu = doma, odjezd / mimo okruh = pryč), jinak kalendář. Žádné posouvání odjezdu. Telefon (Chata poloha 1.4) hlásí „v okruhu ano/ne“ každých 15 min. Plán, rady, zdání přítomnosti, rozvrh světel, kamery i aplikace (`data.presence`) berou totéž (`geo_known` / `geo_apply` v `away_list`) | Petr 21. 12. |
| Odjezd přepisuje spaní (při odjezdu jsem vzhůru, spaní končí 30 min před odjezdem) | Petr 12. 12. |
| Když spím (stejné spaní jako plán, `sleep_ivs`), chodí jen opravdu nutná upozornění; rada „po probuzení …“ se předem neposílá, přijde po probuzení. Po návratu beze změny – 30 min předem i když jsem pryč (6.552) | Petr 29. 12. |

Kde se počítá: hlídač `away_list`, `sleep_ivs`, `asleep`, `home()`, `BLK` (✅ jedno místo). Raspberry dostává hotový rozvrh
(`pi_sched`) ✅. Aplikace jen zobrazuje / edituje kalendář ✅.

## B. Výdrž zdrojů
### B1. River – kolik vydrží
| Pravidlo | Zdroj |
|---|---|
| Výdrž River jen ze skutečného úbytku %, ne ze zásuvky (River sama něco spotřebuje) | Petr |
| Jedna River nevydrží celý den, celý den = obě | Petr |

Kde se počítá – **❌ dva různé modely**:
1. `river_runtimes` / `river_supply` (hlídač) – z úbytku % → „ČERV vydrží do 19:06“ (správně podle pravidla)
2. `window_plan` → odhad průběhu `wtl` / `river_models` (hlídač) – z odběru chaty ve Wh a kapacity → „ČERV 17:00 ještě 43 %“
3. aplikace `riverMorning` / `rvNight` – přebírá 1., ale má vlastní logiku „druhá River vystačí“

→ 15. 12. ráno: 1. říkal „dojde v 19:06 (pryč)“, 2. „vydrží, přepni až před spaním“.

### B2. Solární baterie – #
| Pravidlo | Zdroj |
|---|---|
| # = počítání Ah s pevnou kapacitou; 100 # jen při Float; ráno po noci na River kontrola klidovým napětím | Petr |
| Dobrá nad 50 #; alarm ~20 # (12,0 V); odpojení 11,6 V | Petr |

Kde se počítá: `hash_soc` ✅. Průběh dopředu: ⚠ `day_outlook` (`day_fc`), `forecast` (noc), `battery_sim`, `window_plan` (sim) –
čtyři simulace téhož.

## Jak plán rozhoduje – dva kroky (Petr 23. 12., rozbor pravidel)

1. **Tvrdé podmínky** – co je nesplní, plán vůbec nezvažuje: River nikdy pod 5 %; solár nikdy pod hranici z tabulky
   (`sol_floor_pct`, bez slunce plná − zítřejší přebytek); den dobití do Float = solár doma zakázán; pryč a spaní = přepnout
   nejde (zdroj se nastaví předem, „kdykoli do“); generátor jen 6–22 h a doma.
2. **Pořadí mezi tím, co projde:** rezerva River 15 % na spaní / odjezd → víc výroby panelů rovnou do spotřeby (rozdíl pod
   50 Wh rovnocenný) → méně energie z River = benzín (pod 50 Wh rovnocenné) → když panely teď vyrábějí, chata teď ze soláru →
   vyrovnání River, méně přepínání. Porovnává se vždy proti nejlepší hodnotě, ne postupně.

Bezpečnost generátoru a napětí baterie hlídají samostatná upozornění mimo plán. Všechny části (rady, animace, hodinky,
notifikace, záloha, odhad) berou výsledek plánu, resp. stejné podmínky.

## C. Volba zdroje a přepínání (solár ↔ River, River ↔ River)
| Pravidlo | Zdroj |
|---|---|
| Hlavní kritérium: ušetřit (nejméně energie z River / benzínu) při bezpečném vybíjení solární baterie | Petr |
| Doma: noc z River; výjimka – solár v noci, když by zítřejší výroba jinak propadla | Petr |
| Doma přes den: solár, když panely vyrábějí – hranice jen z tabulky (`sol_floor_pct`: 35 # při výrobě, 50 # bez výroby); dřívější start ~70 # zrušen i v záloze a odhadu (6.489) | Petr, 22. 12. |
| ~~Solár ≥ 90 # → rada přepni na solár~~ – zrušeno (v plánu od 6.77, v záloze 6.489); záloha bere stejnou tabulku hranic jako plán | Petr 22. 12. |
| Dny dobití do plna (zdraví baterie) platí. Od 7. dne bez Float se vybere **nejpozdější** začátek, při kterém se podle předpovědi baterie dobije do 14. dne; do té doby solár normálně. Den dobití, který začal, trvá do Float. V den dobití plán (výpočet i odhad) solár doma nebere a hlavní rada je „nech chatu na River“ | Petr 19. 12. |
| Zima: nevybíjet solár, když ho zítra nebude čím dobít | Petr |
| Pryč: solár smí pod 50 #, nikdy pod ~20 #; na odjezd neplatí „solár až od 90 #“ – **jen když panely vyrábějí**; bez výroby i pryč jako doma (šetrná 50 #, bez slunce plná − zítřejší přebytek) | Petr, 22. 12. (6.482) |
| Poslední hodinu před odjezdem smí solár doma i pod hranicí, když běží dál do odjezdu (River na méně než hodinu nemá smysl) – **jen když panely vyrábějí** | Petr 17. 12., 22. 12. (6.482) |
| Dlouhé nepřítomnosti: plán dopředu ušetří / nabije solár do plna | Petr |
| River dojde, když jsem pryč / spím → přepnout před tím úsekem: rada **„kdykoli do HH:MM (před odjezdem / spaním)“** – i krok méně než 30 min před nimi (6.490), upozornění 30 min předem; přepnutí dřív = splněno, když držený plán s ním dál vychází (jinak se přepočítá) (6.489) | Petr, 22. 12. |
| Když River do rána nevydrží a druhá je nabitá → klidná rada „před spaním přepni na …“, červeně jen když nic nestačí | Petr 13. 12. |
| Obě River vybíjet rovnoměrně k dalšímu oknu generátoru (spaní / pryč pokryté) | Petr |
| Když jsem přepnutí neudělal, plán vždy přepočítat ze skutečnosti | Petr |
| Každá rada říká, CO udělat (ne jen čas) | Petr |
| Každá rada na přepnutí říká skutečný důvod z výpočtu plánu (v čem je plán lepší než nejlepší plán bez toho přepnutí – např. „ŽLUT by došla asi v 08:00, ČERV vydrží a zbude v ní asi 31 %“ – nejnižší stav během spaní / odjezdu, 6.468), ne „plán s tím počítá“ (`_search` → `WHY_`, `wp_merge` „why“) | Petr 20. 12. |

Kde se rozhoduje – **6.541 (Petr 28. 12.: „jedno rozhodovací centrum a to řídilo všechno“): o přepínání jen `plan_card`** (řetěz kroků + `nouze`).
Staré výpočty `eve_plan`, `urgent_river`, `predict_empty`, rady z `day_outlook`, `window_plan` a varování v `check_river` jsou smazané i se zprávami
(`STARE_UP`). `check_river` hlásí jen poruchu „chata je bez proudu“. 6.542: totéž nabíjení (`window_plan`), topení (`heat_plan`) a odjezd – druhé
výpočty `away_plan`, `river_charge_hint`, `dep_confirm` smazané, zpráva k radě nemá vlastní text (nt = jen ikona a naléhavost).
- aplikace: superstránka (`superHtml`), animace (`sceneTask` – vyčítá radu **z textu** regulárními výrazy), dlaždice River
  (`tileRiver`), stránka River (`riverOverview`, `detRiver`, `rvNight`), výhled dne (`dayFcRow`, `t50Row`, `planCovers`)

## D. Nabíjení z generátoru
| Pravidlo | Zdroj |
|---|---|
| Generátor jen 6:00–22:00 (běh motoru) | Petr |
| Mít nabitou záložní River | Petr |
| Před dlouhou pauzou bez generátoru nabít obě do plna (když to stihne) | Petr 12. 12. |
| Plán počítá výkon generátoru pro River: strop podle paliva − rezerva − jiný spotřebič („Ubrat pro jiný spotřebič“ v aplikaci) − malá River; River ≤ 870 W, dělí se tak, ať skončí spolu | Petr 20. 12. |
| Malou River řídí plán: nabíjí se s velkými (rada „… a malou“) **jen když ji plán potřebuje** – bez nabíjení by v průběhu plánu klesla pod 10 % (odběr = medián denního poklesu % ve dnech bez nabíjení za 14 dní, 6.486; naměřený výstup většinu nevidí); když by došla (čas jen z `vydrz_mala`) a nabíjení není v plánu dřív, rada s časem, od kterého se celé nabíjení vejde do doby doma (7.14), „nabij malou River – světla dojdou ~…“. „Vždy všechny“ pro malou zrušeno (6.481) | Petr 20. 12., 22. 12. |
| **Rezerva River:** aspoň 15 % na spaní / odjezd = standardní plán; 5–15 % jen když lepší plán neexistuje → bez zprávy (od 6.537, Petr 28. 12.: „tohle nepotřebuju“); pod 5 % plán nikdy – když nic nevychází, upozornění „Plán nevychází – hrozí vybití, je potřeba zásah“ (6.489) | Petr 22. 12. |
| **Nabíjet obě, dokud se nabíjejí obě** – generátor nenabíjí jen jednu River: nabíjení obou končí, jakmile je první plná, když je plán stejně bezpečný jako s nabitím obou do plna (jinak obě do plna). Poslední 2 h před odjezdem, když rezerva nevychází a nic se nenabíjí → nabít obě hned; před 22:00 od 7.24 ne – kvůli samotné rezervě se generátor nepouští, jen když energie do dalšího možného nabíjení nevydrží (Petr 31. 12.). Raspberry v tom případě při první plné vypne zásuvku 7, generátor vypneš ty (6.508, Pi 0.62). V průběhu plánu dostanou v posledním kroku přírůstek obě River a teprve pak nabíjení skončí – výsledek nezávisí na pořadí výpočtu (6.512) | Petr 24. 12. |
| **Něco navíc (televize apod.)** – jen do kdy; watty se měří samy (bez lednice, proti mediánu 14 dní), do změření platí z minula. Otázka jednou po 2 měřeních ≥ `odber_navic_W`, bez odpovědi hodina. Konec v čas, nebo když odběr klesne. Rozhoduje jen `navic_krok`, přičítá jen `energy_model.load_w` (7.24) | Petr 31. 12. |
| **Solární baterie plná (Float)** – hned jedna zpráva denně, co s přebytkem slunce; přepnutí jen z hotových rad; když spí / je pryč, čeká (7.26, `float_zprava`) | Petr 1. 1. |
| **Důležitost v nadpisu oznámení** – priorita 5 `!!!`, 4 `!!`, 3 `!`, nižší nic; hlídač i Raspberry (7.27, `nadpis_prio`) | Petr 1. 1. |
| **Připomínka v čas kroku** – přepnutí zdroje / start generátoru: 30 min předem a podruhé v daný čas, jen když rada pořád platí; ne po „Řeším“, ve spánku, pryč (7.29, `krok_ted`) | Petr 1. 1. |
| **Každé upozornění = co udělat, kdy a proč** – nadpis začíná pokynem, text říká důvod a následek; hlídá zkouška `a_upozorneni_zacina_pokynem` (7.30) | Petr 1. 1. |
| **Malá River (světla) nebudí** – dochází: ve spánku nic, jinak jednou s prioritou 3; opakuje se, až když světla nejedou (7.33) | Petr 2. 1. |
| **Ve spánku jen ohrožení chodu chaty** – seznam `BUDI` ve zkouškách; regulátor bez dat, mráz, slabé napájení Raspberry a zásuvky kromě lednice počkají do probuzení (7.34) | Petr 2. 1. |
| **Jedna River už nabitá (≥ 95 %)** → generátor nabíjí druhou samotnou, ale jen na 15 % + spotřeba chaty do nejbližšího spaní / odjezdu (nahoru na 5 %, `chg_goal`); Raspberry skončí samo. Když to plánu nestačí (delší pobyt pryč), obě do plna a hranice 95 % se nepoužije. Konec nabíjení rozhoduje jediné místo `Pwr.end_why` v Raspberry. Tlačítko „Nabíjet dál až do plna“ ho vypne jen pro toto nabíjení, dochází-li benzín, vypíná se vždy (6.532, Pi 0.67) | Petr 26. 12. („ano“) |
| **Rady = všechny kroky plánu** – stejná rada je jen ta s úplně stejným textem (nebo stejné přepnutí na stejný čas); „Později“ je celé, podle času (6.533) | Petr 26. 12. („ano“) |
| **Zásuvka 7 až po zahřátí motoru** – i když naskočí zapnutá, Raspberry ji vypne a zapne po 30 s; vypnutou povelem samo nezapne (Pi 0.67) | Petr 26. 12. („ano“) |
| **Dlaždice a rady berou údaje z průběhu plánu** – dlaždice „Na noc“ ukazuje River, ze které podle průběhu plánu chata jede v okamžiku spaní; rada „nabíjej obě velké River, dokud nebude první z nich plná“ (text od 6.545, Petr 28. 12.: „ano“) bere čas a stav River z konce tohoto nabíjení v průběhu plánu („plná“ jen když opravdu je) a jmenuje i malou, když ji plán nabíjí (6.511). Žádný vlastní výpočet vedle plánu (6.509) | Petr 24. 12. |
| **Místo na Wi‑Fi se neřeší** – žádná rada ani upozornění „před nabíjením uvolni místo na Wi‑Fi“ a nikde v aplikaci „nevejde se“; v diagnostice Wi‑Fi zůstávají jen počty zařízení (6.510) | Petr 25. 12. („říkali jsme si, že tohle nemáš řešit – zruš“) |
| **Spaní z jednoho místa** (`sleep_ivs`: nastavení spaní / vstávání + odjezd během spaní spaní ukončí 30 min předem) – plán, kamery v Raspberry i topení (noc, „spaní“, „vstávání“) stejně (6.513) | Petr 25. 12. |
| **Rada z odhadu za plánem říká důvod z výpočtu odhadu** – „X by do HH:MM klesla asi na N %, Y vydrží (skončí asi na M %)“ nebo „X klesne asi na N %, Y má víc (asi M %)“; „odhad podle plánu“ jen když důvod není (6.513) | Petr 25. 12. |
| **Karta Plán = text rady.** Řádek kroku na kartě Plán je přesně text rady z plánu; aplikace ho nijak neupravuje (6.514) | Petr 25. 12. |
| **Každá rada má skutečný důvod.** „podle plánu“ / „odhad podle plánu“ není důvod; pojistka v Kontrole rad hlásí radu bez důvodu i rozdíl karty Plán od rad (6.514) | Petr 25. 12. |
| **„Pozor / problém“ z jednoho místa** – tabulka pravidel `lv_rules` v hlídači (hodnoty beze změny proti dřívějším hranicím aplikace). Hlídač rozhoduje (`levels` → data.lv, i v živém balíčku); živé hodnoty Raspberry (paměť, teplota, signál) rozhoduje Raspberry podle téže tabulky (sched.rules, Pi 0.64). Aplikace nemá vlastní hranice; stáří dat („mlčí“) počítá proti času teď, ale s hranicemi z tabulky (6.514) | Petr 25. 12. |
| **Nabíjení v odhadu za plánem jen když je potřeba** – odhad naplánuje generátor jen tehdy, když by bez nabíjení nevydržela rezerva 15 % (během spaní / odjezdu u River, ze které chata jede; doma když jsou pod rezervou všechny River). Dřívější neschválená hranice „River pod 50 %“ zrušena. Když na spaní / odjezd nevydrží s rezervou žádná River, je to potřeba nabít – solár jako náhrada na noc se nepočítá (6.516, Petr 25. 12.: „místo nabití rada přepnout v noci na solár – nesmysl“). Nabíjí se „obě, dokud se nabíjejí obě“, když je to stejně bezpečné. Nejpozdější začátek = dokud nabíjení doběhne samo do konce okna generátoru, vydrží rezerva a nepřibude přepnutí (6.520, Petr 25. 12.: „udělejme to jednodušší“; dřív nejvýš jedno přepnutí navíc). Rada říká důvod z výpočtu („bez nabíjení by ŽLUT do … klesla asi na … %“) (6.515) | Petr 25. 12. („a“; „tři přepnutí je moc … jedno přepnutí?“) |
| **Nabíjet tolikrát, kolikrát je potřeba – žádné „jednou za den“.** Odhad za plánem se spočítá bez nabíjení; dokud někde nevydrží rezerva 15 %, přidá jedno nabíjení (co nejpozději, ale tak, aby rezerva vydržela) a spočítá se znovu. Další nabíjení jen když pomůže. Každé nabíjení, se kterým průběh počítá, má vlastní radu s důvodem a nesloučí se s jiným – i když se zrovna nabíjí nebo má začít hned. Dřív po prvním nabíjení počítal odhad potichu s nabíjením i další den (6.517) | Petr 25. 12. („není pravidlo nabíjet jen jednou za den, to je nesmysl, to všude zruš“) |
| **Nabíjení velkých River počítá jediné místo** (`chg_step`) – hledání plánu, průběh plánu (karta Plán, animace) i odhad. Stejný konec (okno generátoru, ve kterém jsem teď), stejný začátek jako rada a stejné River (obě, které nejsou plné, 6.244). Hledání plánu nepočítá s nabíjením, na které není rada (6.518) | Petr 25. 12. („pokud existuje místo, které něco počítá jinak, musíme ho opravit“) |
| **River ze soláru se radí jen při předpovědi panelů aspoň 200 W** (nejmenší nabíjecí výkon River) a až po dobití baterie do plna; přebytek počítá jediné místo `river_surplus` (6.526) | Petr 26. 12. („alespoň těch 200 W, nikoli 200 Wh“) |
| **Varování, že River během spaní / nepřítomnosti nevydrží = pod stejným minimem jako plán** (`river_rezerva_pct`, 5 %) (6.526) | Petr 26. 12. („ano“) |
| **Když se radí přepnout na solár teď, neukazuje se „nech chatu na River – dobití do plna“** – zdroj určuje plán (6.526) | Petr 26. 12. („ano“) |
| **Přehrávání plánu (animace) jede vždy od teď 24 h**, obnovení dat ho neutne (6.527) | Petr 26. 12. („od každého okamžiku 24 hod“) |
| **Rada „nabij“ z odhadu na 24 h drží:** objeví se pod rezervou 15 %, zmizí až od 20 % nebo když se začne nabíjet (6.528) | Petr 26. 12. („ano, nasaď“) |
| **Světlo na příjezd podle kamery VCHOD:** pryč a tma → pohyb hned rozsvítí terasu na 20 min; po plánovaném návratu kamera čeká na první pohyb, nejdéle do spaní (Raspberry 0.65, 6.529) | Petr 26. 12. („jakmile kamera zachytí, rozsvítit“) |
| **Superstránka: dlaždice jsou vždy vidět celé** – rady nahoře mají jen zbylé místo; nejdřív se sbalí důvody, pak spodní řádky, první rada zůstane; ▾ rozbalí celý text přes animaci (6.525) | Petr 26. 12. („aby nezmizely dlaždice dole“) |
| **Nabít jde i v krátké chvíli doma** – když teď nabíjet nejde (noc, pryč), plán použije nejbližší chvíli doma mezi 6 a 22 h, i kratší než hodina (7:15–7:45), podle stejného pravidla jako večer (rezerva nevychází → nabij obě, 6.508); „Rozhodni“ se pak neukáže. Rada říká nejnižší stav River bez nabíjení a s ním (6.524) | Petr 26. 12. („ráno před odjezdem se nabije a je to“) |
| **Prázdný zdroj je prázdný** – průběh plánu nejde pod 0 % (River) ani 0 # (solár); rady nikdy neukazují záporná čísla a nabíjení se počítá od skutečného dna (6.523) | Petr 25. 12. („ano“) |
| **Před odjezdem / spaním jen jedno přepnutí** – „každý zdroj aspoň 1 h“ (5.218) platí v odhadu i dopředu: když do odjezdu / spaní zbývá míň než hodina (třeba vstávání 5:30, odjezd 6:20), rozhodne se jednou, těsně předem; rada „kdykoli do 06:20“. Zdroj na minimu (River 5 %, solár na alarmu) se přepne hned (6.522) | Petr 25. 12. („tohle musíme ošetřit“) |
| **Spotřeba ve dvou stavech** (6.548): klid = spím nebo jsem pryč (totéž, běží hlavně lednice), doma vzhůru = průměr skutečnosti; obojí z posledních 14 dní, jen `spotreba_stavu` – ve W ze zásuvek, ať chata jede z čehokoli; na % River jen přes Wh, které River do chaty dodá (6.550). Nikdy z celodenního průměru | Petr 28. 12. („noc / jsem pryč počítat z průměru je pitomost“) |
| **Do kdy co vydrží, počítá jedno místo** (6.547): velká River `vydrz_river`, malá `vydrz_mala` (průběh z plánu), solár `krok_sol`; vše do rezervy (River 5 %, solár alarm). „Ráno“ = hodina po východu slunce (`rano_t`). Aplikace, hodinky, dlaždice a zprávy jen ukážou výsledek. Hlídá `a_vydrz_vsude_stejna` a `a_vydrz_pocita_jen_jedno_misto` | Petr 28. 12. („vše má jít z jednoho místa“) |
| **Vše o zdroji chaty a nabíjení z jednoho místa** (6.546): kroky plánu dává `window_plan` / `plan_card` / `nouze`, ostatní rady jen `rady_centra`; výpočet mimo ně jen ohlásí `fakt`. Kdy skončí běžící nabíjení, říká jen `chg_end` (stejné pravidlo jako Raspberry `Pwr.end_why`, malá ho neurčuje) – plán, rada, zpráva i aplikace. Aplikace nic nepočítá ani neformuluje. Výjimky: okamžitá reakce a bezpečnost v Raspberry, porucha při běžícím nabíjení a palivo. Hlídá test `a_zdroj_a_nabijeni_radi_jen_centrum` | Petr 28. 12. („vše z jednoho místa, pokud neplatí výjimka“) |
| **Konec nabíjení pro Raspberry = nejbližší rada** – z plánu i z odhadu: „dokud nebude první z nich plná“ → zásuvku 7 vypne při první plné, jinak obě do plna. Určuje se na jednom místě (`st["chg_first"]` ve `window_plan`); když generátor běží, nemění se (6.521) | Petr 25. 12. („ano“) |
| **Zásuvka 7 vypnutá = vždy zpráva s důvodem** – posílá ji Raspberry hned při vypnutí (`p7_vyp`), při docházejícím benzínu hlídač ve chvíli povelu; důvod v souhrnu z `p7_duvod` | Petr 31. 12. |
| **Vypnutí zásuvky 7 podle plánu / kvůli benzínu = konec nabíjení** – „sám se zastavil“ jen během opravdového nabíjení; další nabíjení až novým Startem (Raspberry 0.87, `Pwr.konec`) | Petr 1. 1. |
| **Další nabíjení se radí hned, i když generátor běží** – plán počítá nejdřív s nabíjením, které běží, pak s dalším, které potřebuje; rada „pusť generátor znovu …“ je vidět hned a aplikace ji neskryje (skrývá jen radu na nabíjení, které už běží – 6.504) (6.519) | Petr 25. 12. („dobře… takže tohle zapracuješ také?“) |
| **Každá rada je návod: 1. co udělat a kdy, 2. proč (důvod nebo důsledek)** – bez zkratek a značek (~ → × ·); rozklad „co / proč“ na jednom místě (hlídač), aplikace i zprávy ho jen ukážou; „Rozhodni“ má u každé možnosti co udělat a co to způsobí (6.506) | Petr 24. 12. |
| **Pořadí: 1. energie nedojde, šetření soláru až pod tím. Kde plán nemůže vědět, co uděláš, nerozhodne sám – „🤔 Rozhodni“** (superstránka, bublina, jedna zpráva): t1 – rezerva na spaní / odjezd nevyjde a jde to i s nejvýš jedním přepnutím → a) méně přepínání, b) plán s vyšší rezervou, u obou nejnižší % River; t2 – plán nevychází nebo rezerva nevyjde a se solárem (přes šetření / dobíjení do plna) by vyšlo líp → a) šetřit solár (kdy River klesne na 5 %), b) solár (co se tím poruší). Když jde nabíjet z generátoru, dilema není. Rady řetězu se pak nedávají; zvolený solár plán nevrací (6.505) | Petr 24. 12. |
| „Kdykoli do HH:MM“ nikdy nepřesáhne čas dalšího kroku plánu (6.505) | Petr 24. 12. |
| Rada nabít z generátoru zmizí všude (superstránka, animace, dlaždice, „Co teď“), jakmile živá data ukazují, že generátor nabíjí – rady aplikace čte jen přes jedno místo (todoGet) (6.504) | Petr 24. 12. |
| Velká River pod tvrdou mezí (river_rezerva_pct, 5 %), která se nenabíjí → na superstránce řádek „🔋 ŽLUT 3 % – vybitá“; rada „nabij obě“ píše skutečný stav River, když už jsou pod hranicí (6.503) | Petr 24. 12. |
| Dlaždice „Jsem pryč a spím“ (barva, řádek) a rady v přehrávání plánu (v kterém kroku) dává hlídač; dlaždice „Zítra“ jen informuje – rady „chata na River / šetři, přepni“ zrušeny (6.502) | Petr 23. 12. |
| Dlaždice „Na noc“ a „Noc“ (solár do rána): verdikt a barvu dává hlídač (data.view); rada jen z plánu – vlastní rady dlaždic („přepni / připrav River / omez odběr“) a večerní řádek „přepni na River“ zrušeny (6.501) | Petr 23. 12. |
| Bublinu v animaci a rady na superstránce skládá jen hlídač (text, druh, River, pořadí, které rady); aplikace jen ukáže – skryje jen to, co zrušilo tlačítko (Zatopeno, Hrnec) (6.500) | Petr 23. 12. |
| Animace: šipka panely → baterie, když panely vyrábějí aspoň 1 W (s W); v přehrávání plánu krok „teď“ naměřené W, další kroky předpověď (6.499) | Petr 23. 12. |
| Den dobíjení do plna je vidět: na superstránce stálý řádek „🔋 Dobíjení solární baterie do plna – den X z ~N, do nabití“, v animaci místo „☀ solár“ nápis „🔋 do plna“ (do kdy – hlídač, stejná hranice jako plán) (6.496) | Petr 23. 12. |
| Dobíjení do plna: solár doma zakázán až do plného nabití (Float) – i večer, v noci a další dny; dobíjí se, dokud se nedobije (odhad dní se zpřesňuje) (6.497) | Petr 19. 12., 23. 12. |
| Bez slunce: hranice = plná − zítřejší přebytek (co panely zítra mezi východem a západem vyrobí navíc nad spotřebu chaty, Ah podle předpovědi, převedeno na #), aspoň 50 #; přebytek ~0 → 100 # = v noci solár nevybíjet | Petr 22. 12. |
| **Rada drží (6.487):** plán z minulého běhu (zdroj po čase) platí dál, dokud se nezmění kalendář / poloha / spaní, nabíjení (které River se nabíjejí) nebo zdroj chaty jinak, než plán čekal – nebo dokud by držený plán nevyšel či byl méně bezpečný (rezervy na spaní / odjezd). Log: „Rada drží: ano / ne – proč“ | Petr 22. 12. |
| Varování „… dojde HH:MM“ nese co a kdy (act „dojde“, to, ev) – aplikace ho nečte z textu (6.492) | Petr 23. 12. |
| Hledání plánu počítá nabíjení z generátoru stejně jako průběh: jeden běh generátoru = do plna (nejvýš 99 %), nabitá River se v témže běhu znovu nedobíjí (6.495); počet nabíjení za den to neomezuje (6.517) | Petr 23. 12. |
| **Nabíjení obou River začne, když jsou obě kolem 20 %** (`river_nabit_od_pct`, ± 5 %) – do té doby chata z plnější, pak z druhé (nejvýš jedno přepnutí). Když by to nevyšlo na spaní / odjezd / do 22:00, platí nejpozdější možný začátek (6.294). Méně přepnutí má přednost před vyrovnáním River (6.494) | Petr 23. 12. |
| Rada drží jen plán, který je mezi rovnocennými variantami (do 100 Wh z River od nejlepšího) a stejně bezpečný; nesplněná rada (6.75) nevyřadí zdroj, bez kterého žádný plán nevychází (6.491, rozbor 23. 12.) | Petr 23. 12. |
| **Výjimka z „aspoň 1 h“:** odhad dalších hodin přejde na **solár jen na ≥ 2 h**; River a hlavní plán zůstávají na 1 h (2 h všude vyzkoušeno a zamítnuto – River by klesla na 5 %) (6.534) | Petr 27. 12. („ano“) |
| **Nabíjení v odhadu se radí jen kvůli nedostatku po svém začátku** (dřívějšímu nezabrání); „Co teď udělat“ i „Později“ podle času, naléhavé první (6.536) | Petr 27. 12. („můžeš nasadit“) |
| **Úplně stejné možnosti → pozdější přepnutí** (před spaním / odjezdem) – až poslední kritérium výběru plánu v `_pick_` (6.535) | Petr 27. 12. („udělej“) |
| **Přechod na solár v odhadu:** hodina se počítá od skutečného posledního přepnutí, ne od konce plánu; River → River beze změny (6.538) | Petr 28. 12. („ano“) |
| **Vstávání:** čas dřívější než obvyklý (nejčastější v nastavení) platí jen v den, kdy v kalendáři začíná odjezd před obvyklým vstáváním (`wake_time`, 6.539) | Petr 28. 12. |
| Pravidlo „každý zdroj aspoň 1 h“ (5.218) platí pro přepnutí, ne pro zůstání na tom, z čeho chata jede – první úsek na současném zdroji smí být kratší (6.487) | Petr 22. 12. |
| River, která při běžícím generátoru přes 2 min nic nebere, je nezapojená – nepočítá se (podíl výkonu, poplach „jen na ~200 W“), **i když zbyla sama**; plné + nezapojené = nabíjení skončilo („vypni generátor“). Hlídač 6.481 i Raspberry 0.58 | Petr 22. 12. |
| Výkon River při nabíjení řídí Raspberry (hlídač jen jako záloha, když Raspberry neřídí). Jiný odběr z generátoru = generátor − co berou nabíjené River – hlídač i Raspberry stejně (6.483) | Petr 22. 12. |
| Limit hlavního routeru = nastavení `router_limit` (35 podle výrobce) – kontrola „vejde se na Wi‑Fi“ i aplikace (6.483) | Petr 22. 12. |
| Wi‑Fi zařízení: jedno zařízení = jeden záznam – stejná skutečná MAC pod víc klíči (jiná adresa, přesun z opakovače na hlavní) i záznam „jen adresa přes opakovač“ na adrese známého zařízení se sloučí (`wd_dedupe`); „přibude při nabíjení“ bez duplicit a bez zařízení, které už v síti je (6.485) | Petr 22. 12. |
| Zásuvka 7 se hledá podle čísla ve jménu: když na známé adrese neodpovídá, Raspberry se přihlásí na adresy, kde ji vidí kontrola Wi‑Fi, i na každou adresu, kterou router hlásí jako Tapo bez čísla (P110 …), a přečte číslo; když do 2 min po startu nenaskočí, zpráva s adresami (Pi 0.59, 0.60) | Petr 22. 12. |
| ~~Výjimka „večer jen část, příště obě“~~ – **zrušena** (Petr 21. 12.: „co se vyrovnává? … proč ne do plna?“ – „příště“ vznikalo jen kvůli nenabití do plna, generátor dvakrát místo jednou). Když generátor běží, nabíjí se do plna v jednom běhu (od 6.532 platí pro společné nabíjení obou) | Petr 21. 12. |
| Nabíjet River pokud možno do plna v jednom běhu generátoru; „začni nejpozději v …“ jen tak pozdě, aby se do 22:00 stihlo totéž, co při začátku hned (žádné dobíjení zbytku zítra); samotná River jen na cíl (6.532) | Petr 20. 12. |
| Výkon dělit podle toho, kolik které River chybí (ať skončí spolu, generátor běží co nejkratší dobu) | Petr |
| Spodní hranice soláru – jedno místo (`sol_floor_pct`): pryč 25 #, doma když panely vyrábějí 35 # (`solar_doma_vyroba_pct`), doma bez výroby 50 # (šetrná). Platí v plánu, odhadu, výhledu dne („na 35 / 50 #“) i v upozornění River (solár jako náhrada) – posouvá se hranice, aby se víc využila výroba a šetřil benzín | Petr 21. 12. |
| 6.482 (Petr 22. 12.: „v 6–9 h solár nemá slunce – nepřepojil se panel, ale čistá baterie“): hranice pryč 25 # jen při výrobě; bez výroby `sol_floor_pct` vrací šetrnou 50 # i pryč. Hlavní plán, odhad za plánem a plán nepřítomnosti (`sol_run_ok`) i výhled dne („do návratu“) počítají stejně | Petr 22. 12. |
| Výběr plánu po stupních: 1. bezpečnost (rezervy na spaní / odjezd, šetrná hranice soláru), 2. víc výroby panelů rovnou do spotřeby, 3. méně Wh z River – u 2. a 3. je rozdíl pod 50 Wh rovnocenný; 4. při rovnosti chata teď ze soláru, když panely teď vyrábějí (bez ztrát ukládáním, i když bere o něco víc, než vyrábějí); 5. vyrovnání River, méně přepínání (`_pick_`) | Petr 21. 12. |
| Rozdělení výkonu generátoru mezi River – jediný výpočet `rozdel_vykon` (pi/chata_pi.py): rozpočet (strop − rezerva − jiný spotřebič − malá River) podle toho, kolik které chybí (skončí spolu → generátor běží nejkratší dobu), + co River dodává chatě, v mezích River (velká 200–870 W, malá 100–360 W), po 10 W. Používá ho Raspberry, záloha v hlídači i model nabíjení v plánu | Petr 21. 12. |
| Nabíjení, které už běží, počítá plán všude stejně (hledání plánu i průběh na 24 h): od teď se nabíjejí všechny velké River pod 95 % do plna (6.430) | Petr 20. 12. |
| Start bez zátěže, zásuvka (7) až když je na Wi‑Fi | Petr |
| **Start generátoru → hned povel všem River na nejmenší výkon** (velké 200 W, malá 100 W), vždy, i když ho River hlásí; River bez spojení hned, jak se ozve (Raspberry 0.76) | Petr 29. 12. („tím eliminujeme, že tam zůstala hodnota z minulého nabíjení“) |
| Zátěž (zásuvka 7) až po zahřátí motoru: „Zahřátí motoru před zátěží“ (`gen_zahrati_s`, výchozí 30 s, mění se na stránce nabíjení) od naskočení motoru; pak klidový výkon a po 30 s plný. Stejná hodnota pro Raspberry i zálohu hlídače (`gen_warm_s`) | Petr 20. 12. |
| Rychlý návrat výkonu po zakašlání motoru, opravdový start s rozehřátím | Petr |

Kde se rozhoduje: jen `window_plan` (6.542); zpráva = rada. Samostatně zůstává `wp_none` / `wp_fail` (plán nevychází) a porucha nabíjení.
Řízení výkonu: Raspberry (`pi_gen_ctl`) ✅.

## E. Ochrana solární baterie (napětí)
| Pravidlo | Zdroj |
|---|---|
| Raději občas planý poplach než pozdní upozornění | Petr |
| Upozornění při odběru navíc za měničem | Petr |

Kde: hlídač `check` (`bat_low`), aplikace `batAcute` (prahy z nastavení ✅, ale vlastní text rady ⚠).

## F. Palivo
Platí novější údaj (generátor / ruční tankování), ≤ 2 % = prázdná, upozornění na dolití podle generátoru. `gen_tank_est` ✅.

## G. Teplo, mráz, vlhkost, lednice
| Pravidlo | Zdroj |
|---|---|
| „Topí se“ = pokoj aspoň o 4 °C tepleji než venku, venku pod 15 °C a teplota za hodinu neklesla, nebo klesla méně než o čtvrtinu toho, co by bez topení podle modelu chladnutí. Jedno pravidlo pro kouř v animaci, radu „zatop“ i hrnec – počítá jen hlídač (`topi_se` → `data.heat.topi`) | Petr 6.190, 20. 12. |

Hlídač `heat_plan`, `frost_check`, `thermo_check`, `dry_check`, `fridge_check` ✅; kdy radu ukázat dává taky hlídač
(„zatop do“ od `sh` = hodinu předem, hrnec od `at` = 30 min předem); aplikace jen ukáže a hned zohlední tlačítko „Zatopeno“ /
„Hrnec je na kamnech“ (schválená výjimka – okamžitá reakce na stisk; hlídač totéž ví z nastavení) ✅ (ověřeno 23. 12.).
Kroky zatopení do plánu (karta Plán, animace, hodinky) počítá jen hlídač podle křivky chladnutí (`heat.steps`): „zatop teď“,
„zatop do HH:MM – podle křivky chladnutí bude v HH:MM v pokoji X °C“ a „po příjezdu zatop – bude ~X °C“ (příjezd odpoledne / večer) – 6.493, Petr 23. 12.

## H. Světla, kamery, zdání přítomnosti
Zdání přítomnosti jen večer (západ – půlnoc), první hodinu po odjezdu ne, terasa + chodba náhodně; terasa při příjezdu podle
polohy, sama zhasne po 20 min (příjezd podle telefonu) nebo po 5 min (zachytila kamera – to už tam jsem; Petr 28. 12.); kamery podle přítomnosti. Hlídač spočítá rozvrh, Raspberry provádí ✅.

## I. Síť, router, Raspberry
Přihlášení k Tapo (0.73): nejdřív dosavadní (KLAP), při odmítnutí nové (TPAP) – jen v `Klap._handshake`. ✅
Co není v pořádku (7.02): JEDINÝ seznam `problemy` (data.prob) = všechna běžící upozornění + verdikty hlídače. Aplikace ho jen ukazuje všude stejně; výjimka: „Data nepřišla“ (hlídač neběží), stará aplikace, živé hodnoty z Raspberry (paměť, internet). ✅
Přepnutí zdroje vypne router i Raspberry (zásuvka 5): před ním „Vypnout Raspberry“ – jen obyčejné vypnutí systému, nikdy nezamykat kartu (7.19, 7.20); zelená 15 s (naměřeno 13 s) po potvrzení. ✅
Data (7.16, jen `data_quota`): naléhavě po každých 500 MB s tím, kdo je spotřeboval; od zbytku 300 MB po každých 100 MB „Dokup data“; zařízení nad 50 MB za hodinu „Odpoj…“ (počítá Raspberry každé 2 min). ✅
Světlo nebo zásuvka, která nejde číst (7.10): jedno místo `plug_watch`; světla a odmítnuté přihlášení jednou, lednice opakovaně. Při stěhování na jinou Wi‑Fi: v Tapu odebrat a znovu přidat, po jednom, hned ověřit. ✅
Vypnutá zásuvka lednice (dvě měření po sobě) je naléhavá a opakuje se, dokud ji nezapne (7.13, `fridge_check`). ✅
„(4) Lednice není vidět“ je naléhavé a opakuje se (Petr 29. 12.: „hrozí zkažení jídla“) – neměnit na jednorázové. ✅
Zařízení Tapo, které je v síti, ale odmítá spojení (0.70): Raspberry ho osloví a po otevření spojení hned přečte – jedno místo `tapo_probud`. ✅
Raspberry: znovupřipojení Wi‑Fi, restart routeru, vlastní restart – pravidla jen v Raspberry ✅. Upozornění „Raspberry se
neozývá“: hlídač i aplikace (sjednoceno 6.361) ✅.

## J. Data internetu
`data_quota` ✅.

---

## Rozhodnuto 16. 12. 2026 (Petr)
1. **Pořadí pravidel pro volbu zdroje**, když si odporují:
   1. bezpečnost – nic nedojde, když jsem pryč / spím; solár nikdy pod ~20 #
   2. zdraví solární baterie – den dobití do plna; v zimě nevybíjet, když zítra nebude čím dobít
   3. úspora – solár přes den doma od ~70 #, zpět na River při 50 #, od 90 # výrazná rada; noc z River, pokud by zítřejší
      výroba nepropadla
   4. pohodlí – co nejméně přepínání, obě River rovnoměrně k oknu generátoru
2. **„Co teď udělat“** (superstránka, animace, hodinky) = jen co udělat před příštím odjezdem nebo spaním; pozdější rady
   pod tím jako „Později: …“ s časem.
3. **Upozornění**: jedno pravidlo pro všechny rady s termínem – 30 min před termínem, naléhavé hned. Rada i upozornění
   vznikají ze stejného rozhodnutí.
4. **Výdrž River** všude (i v plánu) jen z modelu skutečného úbytku %.

### Doplněno 16. 12. 2026 odpoledne (Petr)
- Nikde „doma → nic“: rada o přepnutí zdroje se hlídá vždy. Doma i při spaní / odjezdu stejné pravidlo, jen termín je buď okamžik v plánu, nebo začátek úseku (spaní / odjezd) – s předstihem, ne na poslední chvíli.
- Vyrovnání River před nabíjením (Petr 19. 12.): když jsem doma, plán přepíná chatu mezi River tak, aby při začátku nabíjení z generátoru měly obě podobně (max. příkon 870 W – jinak se nakonec nabíjí jedna sama a generátor jede na půl). Jen mezi bezpečnými plány: rezervy na noc / odjezd mají přednost a solár se kvůli vyrovnání nebere. Žádné přelévání energie mezi River (velké ztráty).
- River, ze které chata jede, dochází (6.541): jen rada centra – 30 min předem, naléhavá se opakuje; žádná samostatná informace při 15 %. Vybitá / offline a z chaty nic nechodí (Raspberry mlčí > 10 min) → hned „Chata je bez proudu“.
- Upozornění na rady – jedno pravidlo pro všechny (přepnutí, nabíjení, topení, ostatní): text = rada z aplikace, 30 min před termínem, naléhavé (bez termínu) hned a opakovaně po 10 min, obyčejný pokyn, kdy nehrozí průšvih, jen jednou (7.00, Petr 29. 12.); žádné výjimky „dopředu“ (Petr 21. 12. a 28. 12.). Zpráva 70 min před odjezdem a „můžeš jet“ zrušeny.
- Změna rady v upozornění (Petr 20. 12.): „Dřívější rada … už neplatí“ jen když se změní, CO udělat (jiný zdroj / jiná River / jiná akce). Když se změní jen čas, zpráva ohlásí „Změnil se čas (dřív …)“. Jiný text téže rady se nehlásí. (`adv_supersede`)
- Plánovací rezerva River = 15 % (`river_rezerva_noc_pct`): plán se nejdřív snaží držet obě River nad ní; když to nejde, platí minimum 5 % (`river_rezerva_pct`). Přepnutí na druhou River je v čase podle plánu (River se využije do 5 %), upozornění 30 min předem jako u všech rad – rada „při 15 %“ zrušena (Petr 20. 12.: „při 5 % stačí, aby naběhla lednice a River se vypne – info s předstihem; 30 min, nebudeme dávat víc pravidel“). „Hrozící vybití“ je už varování.
- Nabíjení z generátoru zůstává co nejpozději před odjezdem (6.344 platí, s hranicí 15 %).
- Rady se počítají vždy ze skutečného stavu (jako povel stroji): když se nic nestalo, vznikla nová situace a rada se přepočítá. Nepočítá se s tím, že se něco „mělo stát“.

### Řetěz kroků (Petr 16. 12. večer, 6.416)
- Zdroj pravdy je jeden: **průběh plánu na 24 h** (`wtl`, z něj kreslí i animace). Rady nemůžou být dvě.
- Rada na přepnutí zdroje je vždy **celý řetěz kroků na 24 h** – každá změna zdroje je jedna rada „do HH:MM přepni na …“
  (termín = čas změny; spadá-li do spaní / odjezdu, začátek úseku; hned po návratu / probuzení „po návratu (HH:MM) přepni …“).
- Rada na přepnutí s termínem, která se s řetězem neshoduje (jiný zdroj / čas), se **nahradí** (log „Rada nahrazena řetězem plánu“).
  Upozornění 30 min před každým krokem platí beze změny.
- Animace ▶: víc rad ve stejné chvíli → všechny v jednom okně, čas stojí tolikrát déle, kolik je rad; nic se neposouvá (Petr 21. 12.).
- **Jediné místo pro rady na přepnutí z plánu = řetěz kroků (`plan_card`)** (Petr 20. 12., 6.468): teď / v HH:MM / do (před spaním,
  před odjezdem) / po návratu, probuzení; navíc „kdykoli do HH:MM“ (6.274 – plán chce teď jinou River, ale ta současná vydrží do
  spaní / odjezdu) a „přepni na X – mělo být před spaním“ (6.194 – plán na začátku spaní chce jiný zdroj; platí do přepnutí / vstávání).
  Nic jiného rady na přepnutí nedává (6.541). Pojistka `nouze` v témže místě: zdroj podle průběhu plánu klesne do 30 min pod
  hranici (River 5 %, solár alarm) a plán ho nevystřídá → „přepni na X teď – …“. Odhad výdrže se použije, jen když plán není; solární baterie
  už pod alarmem platí vždy (6.543, Petr 28. 12.). Pravidlo 6.68 („nepřepínat River → River, když vydrží“) zrušeno – platí plán
  (vyrovnání jen mezi bezpečnými plány; plán počítá do další skutečné možnosti nabít).
- Aplikace (karta Plán, dlaždice, superstránka) jen zobrazují `data.plan_card`; nic nepočítají.
- Karta Plán: **24 h** (bod po bodu) · **Týden** (dlouhý odjezd, šetření soláru, dobití do plna, když začíná do 7 dní) ·
  **14 dní** (dobití solární baterie do plna kvůli zdraví; když to v zimě nemusí stačit, je poznámka i v týdnu).

### Reality vždy a všude (Petr 16. 12. večer, 6.421–6.422)
- Plán, rady, upozornění i karty vycházejí vždy od **skutečného stavu**, ne od toho, co „už mělo nastat“. Povel stroji, který nezabral, vytvoří novou situaci, na kterou se reaguje.
- Skutečnost se zjišťuje **na jednom místě**, ostatní jen čtou: `cur_source` (z čeho chata jede), `rivers_charging` (které River se nabíjejí), `is_away` = `away_list` (doma / pryč včetně polohy telefonu), `rv_last` (poslední známé % vypnuté River).
- Nové místo, které potřebuje takový údaj, použije tyto funkce; vlastní výpočet se nepíše.

## Katalog rad – co která řeší (Petr 20. 12., 6.458)

Odkud rada je: **plán** = z výpočtu plánu (řetěz kroků, nabíjení); **záloha** = jen když plán chybí nebo je starší než 15 min (chyba výpočtu) – jinak mlčí; **info** = upozornění, které plán nemění; **technická** = něco se pokazilo / je potřeba ruka.

| Rada | Odkud | Co řeší |
|---|---|---|
| „v 16:00 přepni na …“, „před spaním (00:00) přepni na …“, „do 17:00 (před odjezdem) přepni …“, „přepni na … teď – podle plánu“ | plán | kdy a na co přepnout chatu, aby vyšla úspora (solár), bezpečnost (nic nedojde) a vyrovnání River |
| „… – vyrovnání River před nabíjením v … (pak … %)“ | plán | přepnutí mezi River, aby se při nabíjení nabíjely obě najednou (generátor naplno) |
| „nabij … z generátoru – začni nejpozději v …“, „nabij obě do plna“, „minimum … % splněno“ | plán | kdy pustit generátor, aby River vydržely přes noc / odjezd; generátor jen 6–22 h |
| „⚠ ani tak to nevydrží: dojde …“ | plán | varování, že ani s nabitím plán nevychází (krizovka) |
| „kdykoli do … přepni na X – Y vydrží do ~…“ | plán (řetěz) | plán chce jinou River, stačí do spaní / odjezdu |
| „přepni na X teď – Y dojde asi v …“, „pusť generátor teď a nabij obě River – … není na co přepnout“ | bezpečnost (centrum, `nouze`) | zdroj dojde do 30 min a plán ho nevystřídá, nebo plán není |
| „přepni na X – mělo být před spaním“ | plán (řetěz) | nesplněná rada před spaním – ještě jde napravit |
| „dnes dobití solární baterie do plna – nech chatu na River“ | info (z plánu dobití) | den dobití (zdraví baterie) – solár jen nabíjí, chata na River |
| „zítra nech chatu na River – dobití do plna“ (večer 19–22 h) | info | předem upozorní na zítřejší den dobití |
| „šetříme solár na dlouhý odjezd – nezapojuj ho“ | info | solár se šetří na delší nepřítomnost (plán ho do té doby nebere) |
| „žádná River nevydrží – nabij je, nebo uprav plán“ (víkend / týden dopředu) | info – krizovka | plán na dny dopředu nevychází ani s nabitím; plán by měl řídit tak, aby to nenastalo |
| „zítra zapoj River na zásuvku 8 – ze soláru půjde nabít …“, „před odjezdem zapoj nabíjení River ze soláru“ | info | přebytek soláru, jen když panely dají aspoň 200 W (jaro / podzim) – nabít River zadarmo |
| „vypni generátor – benzín …“, „dolij benzín“, „připrav novou lahev PB“ | technická | palivo |
| „nabíjení z generátoru neběží“, „River nabíjejí jen na ~200 W“, „za ~5 min vypni generátor“ | technická | generátor / nabíjení |
| „… bez spojení s EcoFlow – oprav hned“ | technická | River nekomunikuje |
| „zatop teď / zatop do …“, „ve … mít … °C“, „dej na kamna hrnec“ | info (teplo) | teplota v chatě, suchý vzduch |
| „je voda puštěná?“ | info | mráz a voda |
| Upozornění „chata je bez proudu“, „Z chaty nechodí data“ | technická – bezpečnost | výpadek proudu nebo dat, každé zhoršení nová zpráva |

## Testy pravidel (Petr 20. 12., 6.455)
- Každé pravidlo, které jde ověřit výpočtem, má test v `tests/test_pravidla.py` (smyšlená situace s pevnými čísly a očekávaný výsledek podle pravidla).
- Testy běží před každou novou verzí (`tools/bump.py` – když neprojdou, verze se nevydá) a na GitHubu po každém nahrání (workflow „Testy pravidel“).
- Nové nebo změněné pravidlo: nejdřív test (musí na starém kódu selhat), pak kód.

## Navržené řešení
1. **Jeden model výdrže** (B1, B2): River z úbytku %, solár z Ah – plán, odhad, výhled dne i aplikace z něj.
2. **Jeden rozhodovač** (C, D, E): projde pravidla v pevném pořadí a vydá seznam rozhodnutí. Každé rozhodnutí má strukturu
   (co, čeho se týká, do kdy, proč, priorita, kdy upozornit) – ne volný text.
3. Z toho seznamu: hlavní rada („Co teď udělat“), bublina v animaci, dlaždice, stránky, hodinky i upozornění. Aplikace nic
   nepočítá ani nevyčítá z textu.
4. Raspberry dál provádí rychlé věci (světla, zásuvky, výkon generátoru) – parametry dostává od hlídače.

## Stav (16. 12. 2026)
| Krok | Stav |
|---|---|
| Rady mají strukturu (co / na co / do kdy) a dělí se na „Co teď“ a „Později“ – `todo_add`, `build_todo` | ✅ 6.381 |
| Aplikace, animace, hodinky, dlaždice, stránka River jen přebírají `data.todo` | ✅ 6.381 |
| Výdrž River – jeden model (`energy_model` + `rv_use_wh`) pro plán, odhad i „vydrží do“ | ✅ ověřeno 6.382 |
| Kategorie pravidel (`RULE_CAT`) a rozhodnutí rozporů u přepnutí zdroje (`build_todo`) | ✅ 6.382 |
| Upozornění na přepnutí, nabíjení, topení a odjezd jen z výsledné rady, stejný text (6.541, 6.542) | ✅ |
| Upozornění k radám jen z výsledného seznamu rad (přepni teď, nabídka soláru, zatop, zapoj nabíjení ze soláru) – 6.392 | ✅ |
| Úplný průchod všemi `ntfy()` / `alarm()` v hlídači (6.393): rada ⇒ upozornění jen z výsledného seznamu; bezpečnostní hlášení generátoru okamžitě, ale rada je i v seznamu | ✅ |
| Web: texty stavu z dat hlídače (`batAcute`, dlaždice „eve“ při neaktuálním plánu, nápověda dlaždice předpovědi) zatím skládá aplikace – časy ale nerozhoduje | ⏳ (jen text) |
| Solární # dopředu: výhled dne a plán sdílejí odběr (6.389, ✅); noční předpověď (napětí) a battery_sim (přehrání historie) jsou jiný účel, neslučují se | ✅ |
| Teplo / hrnec / teplota na noc – rady z hlídače (6.390), aplikace jen ukáže | ✅ |
| Napětí baterie – text rady v aplikaci (`batAcute`) | ⏳ |

**Kde se mění pravidla:** kategorie a priority → `RULE_CAT`; co a na co → `todo_act`; „Co teď / Později“ a upozornění →
`build_todo`; výdrž → `energy_model`, `rv_use_wh`.
