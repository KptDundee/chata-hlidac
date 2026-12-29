# PŘEDÁNÍ – chata-hlidac (stav 28. 12. 2026, hlídač 6.544, Raspberry 0.69)

Tento soubor je pro **novou konverzaci s Claude**. Přečti ho celý, než cokoli uděláš. Pak `PRAVIDLA.md` (pravidla, katalog rad, testy).
Historie změn je v `CHANGELOG.md` (nejnovější nahoře) – když si nejsi jistý, jestli něco existuje, **hledej tam a v kódu**, netvrď z hlavy.

## Kdo a jak pracujeme (Petr – závazné)

- Česky. Petr je na telefonu – krátké, přehledné odpovědi. Návody do aplikací krok za krokem s přesným textem.
- **ZÁKAZ jakýchkoli neschválených změn.** Změnit smíš jen přesně to, co Petr schválil („ano“). Žádné vlastní podmínky, prahy, čekání,
  pravidla, „vylepšení navíc“. Když něco není jasné → zeptej se. (Petr 20. 12.: „Zakazuju ti dělat jakékoli neschválené změny.“)
- **Nejdřív zjisti, co se stalo (log, kód), pak navrhni, pak čekej na „ano“, pak měň.** Žádné hypotézy vydávané za fakta.
- **Než řekneš, že něco existuje / neexistuje – dohledej v kódu, PRAVIDLA.md, CHANGELOG.md a řekni kde.**
- Systémově na jednom místě, nikdy záplaty. Projdi všechna místa a větve (i zálohy).
- Rady vycházejí z **plánu** a ze **skutečnosti** (naměřený stav), ne z toho, co plán „chce“. Žádné dvě protichůdné rady.
- Než řekneš „hotovo“: ověř každý požadavek (test + běh hlídače + log). Co neověříš, řekni, že neověřeno.
- **Nic nenasazuj bez Petrova „ano“ – ani opravu.** Postup: zjisti fakta (log, kód) → napiš, co je špatně a jak to bude po opravě
  (u pravidel i výsledek mřížky) → čekej na „ano“ → test → nasazení → ověření v logu. (Petr 25. 12.: „to klidné“ – žádné nové
  funkce, jen opravy chyb, jedna po druhé.)
- **Každá rada = návod: 1. co udělat a kdy, 2. důvod nebo důsledek** – bez zkratek, šipek a vlnovek (Petr 24. 12.). „podle plánu“
  není důvod.
- **Otázky Petrovi vysvětli srozumitelně**: co přesně vidí v aplikaci, kde, a co která volba v praxi změní. Žádné holé seznamy
  možností ani interní názvy (Petr 25. 12.: „naprosto nejasné a nevysvětlené“).
- **Upozorni na cokoli divného, co cestou uvidíš** (podivná hodnota v radě apod.), i mimo úkol – ale nic neměň bez „ano“.
- **Opravy zjednodušují, nepřidávají další pravidla. Vše se řídí z jednoho místa, žádné vlastní výpočty jinde.** Výjimka: co potřebuje
  okamžitou reakci nebo bezpečnost – to je na jednom místě v Raspberry (Petr 25. 12.).
- Před změnou pravidla porovnej mřížku (všechny situace doma i pryč) starého a nového kódu a Petrovi řekni, co se změní.
- Bezpečnost: nikdy hesla/klíče, nikdy nevypisuj ntfy téma (repo a logy jsou veřejné), přesné souřadnice chaty nejsou v repu,
  data jsou šifrovaná (AES‑GCM) – heslo nemáš a nesmíš je dešifrovat (text karet v aplikaci vidí jen Petr).

## Projekt

- Repo **KptDundee/chata-hlidac** (veřejné). Klon: `gh repo clone KptDundee/chata-hlidac /home/claude/chata-hlidac -- -q`
- `hlidac.py` – hlídač (GitHub Actions, každých ~10 min). **Všechna rozhodnutí** (plán, rady, upozornění, animace) jen tady. ~12 500 řádků.
- `web/index.html` – aplikace (PWA). Jen zobrazuje, co spočítal hlídač, a posílá povely.
- `pi/chata_pi.py` – Raspberry Pi (0.64, aktualizuje se samo podle `pi/VERSION`): jen vykonává (řízení nabíjení, Tapo zásuvky/světla, měření). Zásuvku 5 (router + Raspberry) nikdy neřídí.
- `hodinky/` – Wear OS aplikace 1.17. `poloha/` – telefon „Chata poloha“ 1.4 (poloha každých 15 min, zip pro Android Studio). `relay/` – Cloudflare Worker (prostředník). `tests/test_pravidla.py` – testy pravidel.
- **Petr už NEMÁ Flip (telefon „brána“) a nový router je BEZ baterie** – části kódu pro Flip a baterii routeru jsou mrtvé
  (Petr 25. 12.; jejich odstranění zatím neschváleno – zeptat se).
- **Místo na Wi‑Fi (opakovač, „nevejde se“) se neřeší** – rada i upozornění zrušeny (6.510, Petr 25. 12.).
- Off‑grid chata: solární baterie (AGM, „#“ = stav), velké River ČERV a ŽLUT (EcoFlow River 2 Pro, nabíjení max 870 W), malá River
  (12 V světla), generátor (benzín 1800 W / plyn 1600 W, jen 6–22 h, vypíná ho Petr), Raspberry na zásuvce 5.

## Pracovní postup (vždy)

1. Nová verze **jen** přes `python3 tools/bump.py` (další číslo si vezme sám: nejvýš X.99, pak (X+1).00; doplní datum) – nastaví VERSION i WEB_VER a spustí testy; když neprojdou, verze se nevydá.
2. `CHANGELOG.md` – nahoru `## X.YYY – D. M. 2026` + co a proč (s citací Petra).
3. Nové / změněné pravidlo: **nejdřív test** v `tests/test_pravidla.py` (musí na starém kódu selhat), zápis do `PRAVIDLA.md`, pak kód.
4. Commit: `git -c user.name=Claude -c user.email=noreply@anthropic.com commit` (zpráva končí řádky Co-Authored-By / Claude-Session).
5. Nasazení: `git pull -q --rebase && git push -q && gh api -X POST repos/KptDundee/chata-hlidac/actions/workflows/hlidac.yml/dispatches -f ref=main -F 'inputs[test]=false' -F 'inputs[wake]=false'`
6. Počkej ~2 min (`python3 -c "import time; time.sleep(110)"`), najdi běh s novým headSha a přečti log:
   `gh run view <id> --log </dev/null | sed 's/.*Z //'` – zkontroluj `Traceback` (0), `Kontrola rad: OK`, a řádky, kterých se změna týká.
   `gh` spouštěj v adresáři repa a s `</dev/null`. Časy v logu jsou UTC (místní = +1 h).
7. JS kontrola webu: vytáhni největší `<script>` a `node --check`.

## Klíčová místa v kódu (hledej podle jména)

- Plán: `window_plan` (hledání `_search`/`rec`, odhad `run_est_`, `wtl` = průběh 24 h), `plan_card` (karta Plán, řetěz kroků, rady přepnutí),
  `bal_why` (důvod vyrovnání), `sol_blk` (kdy plán solár nebere), `sun_up` (den = slunce nahoře), `gen_rates` (výkon generátoru pro River), `chg_step` / `chg_run` (nabíjení po krocích),
  `gen_small` / `small_plan` (malá River), `full_charge_plan` (dobití solární baterie do plna, co nejpozději do 14. dne).
- Skutečnost: `cur_source` (z čeho chata teď jede), `rivers_charging`, `is_away`, `sup_forget`.
- Rady: `todo_add`, `build_todo` (sloučení, rozpory jen ve stejnou dobu, upozornění k radám). Katalog rad v PRAVIDLA.md.
- Upozornění: `alarm` (stupně `lvl` – zhoršení = nová zpráva), `check_river` (jen chata bez proudu, malá River), `pi_silence`
  („z chaty nechodí data“ = Raspberry není připojené k prostředníkovi – nic víc).
- Zdroj dochází: jen `nouze` v `plan_card` (6.541); čas z průběhu plánu, odhad jen bez plánu (6.543).

## Jedno místo pro rozhodování (Petr 21. 12., závazné)

Všechna rozhodnutí jen v hlídači; aplikace, animace, hodinky a Raspberry jen zobrazují / vykonávají. Výjimky (schválené):
okamžitá reakce na stisk tlačítka, záloha při výpadku se stejnými parametry, rychlé řízení v Raspberry s pravidly a parametry
od hlídače. Hotovo: topí se (`topi_se`), stav River (`rv_lvl`), stav baterie (`bat_state` + `bat_advice`), výhled soláru
(`sol_outlook`), hranice soláru (`sol_floor_pct`, `sol_run_ok`), přítomnost (`geo_known` / `geo_apply` → `data.presence`),
rozdělení výkonu generátoru (`rozdel_vykon` v pi/chata_pi.py, hlídač ho načítá), rady přepnutí jen z řetězu kroků (`plan_card`).

## Co platí od 22.–25. 12. (podrobně PRAVIDLA.md a CHANGELOG.md)

- **6.529 / Pi 0.65**: terasa podle kamery VCHOD (`CamWatch`) – na skutečné kameře ještě neověřeno, sledovat „camw“ v logu.
- **6.528**: rada „nabij“ z odhadu drží (15 → 20 %); plán nepadá těsně před návratem.
- **6.527**: animace plánu od teď 24 h (`superDraw`, `planFrames`); kanystry se zapisují v Generátor → ⛽ Benzín.
- **6.526**: River ze soláru se radí jen při předpovědi aspoň 200 W (`river_surplus` = jediný výpočet přebytku); varování „nevydrží“ pod 5 %
  jako plán; „přepni na solár teď“ ruší „nech chatu na River“. Zásuvka 8 na Raspberry beze změny (povolení od 30 W); doporučeno nechat a na jaře ověřit úbytek baterie na datech.
- **Jedna výdrž (6.547):** do kdy co vydrží, jen přes `krok_sol` / `krok_rv` / `kdy_dojde` / `rano_t`. Než řekneš „je to z jednoho místa“, pusť `VSE=1 python3 tests/test_pravidla.py` (756 situací, všechna místa proti sobě) a řekni výsledek; topení, voda a palivo takhle prověřené NEJSOU.
- **Jedno centrum (6.546):** radu o zdroji a nabíjení smí dát jen `window_plan`, `plan_card`, `nouze`, `rady_centra`; konec běžícího nabíjení jen `chg_end`. Nová věc = `fakt(...)` + větev v `rady_centra`, nikdy vlastní `todo_add` / zpráva / výpočet v aplikaci (hlídá test).
- **Nabíjet obě River, dokud se nabíjejí obě** (24. 12.; v radách od 6.545 „dokud nebude první z nich plná“): konec při první plné River, když je to stejně bezpečné; jinak obě do plna.
  Raspberry pak zásuvku 7 vypne (sched.gen.first). Generátor vypíná Petr.
- **Zásuvka 7** (generátor → River): po zapojení VYPNUTÁ; zapíná ji Raspberry po Startu v aplikaci a 30 s zahřátí. 24. 12. se k ní
  Raspberry nepřihlásilo (jiné přihlašovací údaje) – Petr ji znovu přidal do Tapo, od 22:58 OK. Raspberry 0.63 testuje adresy
  z routeru (P110 bez čísla) každých 5 min a zapisuje výsledek do událostí. 25. 12. ji Petr zapnul ručně – Start v aplikaci přišel
  až potom; proč se nezapnula, nedořešeno (zeptat se, jak a kdy Petr generátor spustil).
- **Odhad za koncem plánu nabíjí jen když je to potřeba** (6.515–6.516): když by bez nabíjení nevydržela rezerva 15 % (spaní /
  odjezd; doma když jsou nízko všechny River) nebo na spaní / odjezd nevydrží žádná River. Neschválená hranice „pod 50 %“ zrušena.
  Začátek se odloží, dokud nabíjení doběhne samo do konce okna generátoru, vydrží rezerva a nepřibude přepnutí (6.520).
- **Nabíjí se tolikrát, kolikrát je potřeba** – „jednou za den“ zrušeno; každé nabíjení, se kterým plán počítá, má svou radu (6.517), i když
  generátor právě běží (6.519, pole `run` u rady – aplikace ji neskryje).
- **Nabíjení velkých River počítá jediné místo**: `chg_step` / `chg_run` ve `window_plan` – hledání plánu, průběh i odhad (6.518, 6.519).
- **Raspberry dostane konec nabíjení podle nejbližší rady** (`st["chg_first"]`, jedno místo ve `window_plan`, 6.521).
- **Před odjezdem / spaním jen jedno přepnutí** – v poslední hodině se v odhadu rozhodne jednou (6.522).
- **Jedno místo pro „pozor / problém“** (6.514): tabulka `lv_rules` v hlídači; `levels` → data.lv (i živý balíček); Raspberry
  `pi_levels` podle sched.rules; aplikace jen `LV()` / `RU()`. Karta Plán = text rady. Spaní z jednoho místa (`sleep_ivs`).
- **Pojistka** v „Kontrola rad“: rada bez důvodu a rozdíl karty Plán od rad = ROZPOR v logu. Při každém běhu ji zkontroluj.

## Otevřené body (nic z toho bez Petrova „ano“)

- Dvojí hranice v aplikaci (čeká na Petra – vysvětlit srozumitelně): zbývající data 500 vs 200 MB, spotřeba dnes 1,3× vs 1,5×.
- Odstranit kód pro Flip a baterii routeru? (zeptat se)
- Audit 23. 12. (Claude Doc „Chata – kde aplikace rozhoduje sama“): A a B hotové, z C nepřevedeno C24 (součet spotřeby), C25 (ikony
  počasí), B21 (napětí z Nastavení); mimo audit zbyly hranice v diagnostice Wi‑Fi a u vlhkosti.
- Všechna pravidla (591) jsou v Claude Sheet „Chata – všechna pravidla k projití“ a v PDF – Petr je chce projít po oblastech.
- 28. 12. nákup mimo kalendář: telefon odjezd nenahlásil (starší Chata poloha), kamera vypnutá → terasa nic. Petr instaluje 1.4; zkusit, jestli
  odjezd zapne kamery. Když ne: návrh „kamera VCHOD zapnutá vždy za tmy“ (zatím nechce).
- Terasa podle kamery VCHOD: ověřit na skutečných příjezdech (camw / vit v činnostech Raspberry); když kamera pohyb nehlásí, zbývá
  Bluetooth přívěsek. Po osvědčení zrušit rozsvícení podle telefonu.
- **JEDNO ROZHODOVACÍ CENTRUM** (Petr 28. 12. „ano, udělej, co navrhuješ“): centrum = `plan_card` nad `wtl`. Po částech, každou porovnat na 1 680
  situacích a starý výpočet hned smazat: 1. přepínání ✅ 6.541 · 2. nabíjení, 3. topení, 4. odjezd ✅ 6.542. Zprávy = text a krok z aplikace.
  Zůstávají poruchy: bez proudu, plán nevychází, benzín, průběh nabíjení, výpadek dat, mráz, lednice, kamery, souhrn. Raspberry: zásuvka 7, konec
  nabíjení, světla.
- Hodinky: jas světel (L900) – Petr odložil.
- Rada drží (6.487–6.491), kdykoli do odjezdu / spaní (6.489–6.490), rezerva 15/5 % (6.489), dva kroky rozhodování – viz PRAVIDLA.
