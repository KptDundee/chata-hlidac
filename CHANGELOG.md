# Verze

Číslo verze: soubor `VERSION` (hlídač), `WEB_VER` / `FLIP_VER` ve `web/index.html`, `versionName` v `android/app/build.gradle`.
Každá změna = +0.1. Aplikace pro Flip dostane nové číslo jen, když se mění její kód (FLIP_VER pak ukazuje, co je nejnovější).


























## 7.34 – 2. 1. 2027
- **Ve spánku nebudí ani:** regulátor bez dat, solární baterie v mrazu, slabé napájení Raspberry a neviditelné zásuvky (kromě lednice). Přijdou
  po probuzení, když pořád platí; přes den beze změny. Zkouška drží seznam toho, co budit smí (`BUDI`).

## 7.33 – 2. 1. 2027
- **Docházející malá River nebudí:** 2. 1. v 5:33 přišlo s prioritou 5, že světla zhasnou za 12 hodin. Malá napájí jen světla → ve spánku nic,
  jinak jednou s prioritou 3. Opakuje se, až když světla opravdu nejedou (a nespí).

## 7.32 / Raspberry 0.87 – 1. 1. 2027
- **Falešné „Zkontroluj generátor – sám se zastavil“:** když se zásuvka 7 vypne podle plánu (`end_why`) nebo kvůli benzínu, je to konec nabíjení
  (`Pwr.konec`). Další nabíjení až novým Startem; „Nabíjet dál až do plna“ a dolitý benzín ho obnoví. Konec se hlídači hlásí, dokud motor běží.

## 7.31 – 1. 1. 2027
- **Obrázek chaty:** odběr chaty z River se bere z její zásuvky, tedy ze stejného měření jako lednice (dřív „chata 16 W, lednice 45 W“).
- **Hlavička:** text o regulátoru a Raspberry je pod tlačítky přes celou šířku (byl namačkaný do úzkého sloupce).

## 7.30 / Raspberry 0.86 – 1. 1. 2027
- **Všechna upozornění = co udělat, kdy a proč:** nadpis začíná pokynem, text říká důvod a následek. Mění se jen texty, ne kdy a s jakou
  prioritou zprávy chodí. Alarm měniče radí podle druhu (`rada_menic`). Zkouška `a_upozorneni_zacina_pokynem` nepustí upozornění bez pokynu.

## 7.29 – 1. 1. 2027
- **Připomínka v čas kroku:** přepnutí zdroje a start generátoru se oznámí 30 minut předem a podruhé v daný čas („Teď přepni na …“), jen když
  to ještě neudělal. Ne po „Řeším“, ve spánku a pryč.

## 7.28 / Raspberry 0.85 – 1. 1. 2027
- Oprava: u zařízení, které odmítá přihlášení, Raspberry neposílalo jeho MAC (chyběl import).

## 7.27 / Raspberry 0.84 – 1. 1. 2027
- **Důležitost v nadpisu oznámení:** `!!!` = 5 (naléhavé), `!!` = 4 (důležité), `!` = 3 (běžné), nižší bez značky. Jedno místo (`nadpis_prio`).

## 7.26 – 1. 1. 2027
- **☀️ Solární baterie je plná (Float):** jedna zpráva denně (priorita 3) s tím, co udělat se sluncem, které by propadlo. Přepnutí bere z plánu.
  Platí hned při prvním měření; když spíš nebo jsi pryč, čeká. Dlaždice solární baterie: „dnes plná od …“.

## 7.25 – 31. 12. 2026
- Otázka „Chata bere víc než obvykle“ přijde s vyšší prioritou (4 místo 3), pořád jen jednou.

## 7.24 – 31. 12. 2026
- **Generátor kvůli samotné rezervě ne:** pravidlo „poslední šance“ před 22:00 zrušeno. Nabít se radí, jen když by energie do dalšího možného
  nabíjení nevydržela. (Ranní nabití před odjezdem a nabití před dlouhou pauzou beze změny.)
- **📺 Něco navíc:** na hlavní stránce i jako otázka v upozornění, když chata bere o `odber_navic_W` (40 W) víc než obvykle. Volí se jen do kdy;
  watty se měří samy a přičítá je jediné místo (`energy_model.load_w`), takže s nimi počítá celý plán.

## 7.23 – 31. 12. 2026
- **Vypnutí Raspberry:** zelená „teď přepni zdroj“ až po 15 s (Petr naměřil 13 s, dřív odhad 5 s).

## 7.22 / Raspberry 0.83 – 31. 12. 2026
- **Malá „bere 108 W“, i když se nenabíjela:** zaseklý údaj EcoFlow (celkem 0 W) → platí 0 W, jedno místo (`ef_ac_in`) pro hlídače i Raspberry.
  Raspberry jí kvůli tomu drželo 100–360 W výkonu generátoru a chodil falešný poplach.
- **Zpráva hned:** Raspberry pošle „Zásuvka 7 vypnutá“ s důvodem ve chvíli, kdy ji vypne (plán, Stop, aplikace); při benzínu ji hned posílá hlídač.
  Zastavený generátor hlásí do ~35 s (dřív 60–80 s) a řekne, že došel benzín. Pozdější zpráva hlídače je „Souhrn nabíjení“ s časem a správným důvodem.

## 7.21 – 31. 12. 2026
- **Zásuvka 7 vypnutá → zpráva s důvodem.** 31. 12. ve 20:20 ji hlídač vypnul kvůli benzínu (pod 2 %), ale vypnutí bylo až v závorce zprávy.
  Důvod skládá jedno místo (`p7_duvod`): dochází benzín / Stop v aplikaci / plán (první River plná, cíl) / hlídač ji nevypnul.

## 7.20 – 31. 12. 2026
- „Vypnout Raspberry před přepnutím“ i na superstránce, když je mezi radami „teď“ přepnutí zdroje (Petr: „zase to vyšlo ok… takže to asi
  funguje“ – dvě úspěšná přepnutí 31. 12., Raspberry zpátky do 5 a do 3 min).
- Zelená „teď přepni zdroj“ 5 s po potvrzení povelu (`VYP_S`; Petrův odhad, změří se a upraví), do té doby „Ještě nepřepínej“.

## 7.19 / Raspberry 0.82 – 31. 12. 2026
- „Vypnout Raspberry“ na stránce Raspberry, část Ovládání (Petr: „co může být těžkého na normálním korektním vypnutí?“; „Ano“): jen obyčejné
  vypnutí systému. ZATÍM ZKOUŠKA: 1) vypnout, počkat na zhasnutí kontrolky, vytáhnout a vrátit jen napájení Raspberry; 2) pak skutečné
  přepnutí. Když nevyjde, tlačítko zrušit; na superstránku až po úspěšné zkoušce.
- Obě předchozí verze před tím násilně zamykaly kartu (sysrq) – společný krok všech tří nezdařených návratů, příčina ale není doložená.

## 7.18 / Raspberry 0.81 – 31. 12. 2026
- Tlačítko před přepnutím zdroje (7.11, 7.15; Raspberry 0.78, 0.79) úplně zrušeno. Petr: „Když ho jen vypojím, přihlásí se. Když zmáčknu tvoje
  tlačítko, tak ne.“ Po třech přepnutích 30. 12. se Raspberry nevrátilo do sítě. Příčina není zjištěná.

## 7.17 – 30. 12. 2026
- U verze Raspberry je vidět, jestli je aktuální (Petr: „je tam číslo verze, ale nevím, jestli je aktuální“): „0.80 aktuální“, nebo
  „0.79 čeká na 0.80“ – nahoře, dole u verzí i na stránce Raspberry. Nejnovější verzi říká hlídač (`pi.nver`).

## 7.16 / Raspberry 0.80 – 30. 12. 2026
- Ochrana dat (Petr: „vyčerpal jsem asi 2 GB… nedostal jsem žádnou hlášku“; zprávy 29. 12. 23:03 a 30. 12. 0:53 hlídač odeslal, ale jen jednou,
  s běžnou důležitostí a bez toho, že data bral telefon):
  - router čte Raspberry každé 2 min na jediném místě (`DataW`); zařízení přes 50 MB za hodinu, které dál stahuje = „Odpoj … od Wi‑Fi chaty“
    (naléhavé, opakuje se; `data_zarizeni_MB`),
  - zpráva po každých 500 MB je naléhavá, opakuje se do „Řeším“ a říká, kdo nejvíc spotřeboval,
  - od zbytku 300 MB po každých 100 MB „Dokup data“ (`data_dokoupit_MB`),
  - výchozí stav dat 30. 12. 21:14 = 1100 MB (operátor).
- Automatické odpojení zařízení: knihovna pro router TL‑MR100 to neumí, neuděláno.

## 7.15 / Raspberry 0.79 – 30. 12. 2026
- Tlačítko „Připravit Raspberry na přepnutí“ (Petr: „zelené bylo a Raspberry dál pracovalo… hned oprav“): Raspberry se už nevypíná. Uloží
  stav, zamkne kartu pro zápis, potvrdí a běží dál, dokud nezmizí proud. Zelená jen po potvrzení zámku. Bez přepnutí do 10 min restart.
- Hlídač 10 min po přípravě o tichu z chaty mlčí.
- Zjištění: 30. 12. odpoledne Raspberry po přepnutí běželo, ale do 16:24 nedostalo od routeru adresu (nepomohl ani restart routeru v 16:07).

## 7.14 – 30. 12. 2026
- Malá River (Petr: „vždyť v 16 h odjíždím“; „plán by měl říct, kdy malou nabít – dnes večer“; „když jsem pryč, malá nebere nic“):
  „začni nejpozději v“ je čas, od kterého se celé nabíjení vejde do doby doma (dřív stačilo být doma při startu); kdy světla dojdou, říká jen
  `vydrz_mala` (dřív tu byl druhý výpočet do 10 %); denní odběr se už nenacpe do kratšího večera, když jsem část večera pryč.

## 7.13 – 30. 12. 2026
- Vypnutá zásuvka lednice (4) ve dvou měřeních po sobě = naléhavá zpráva „Zapni zásuvku lednice“, opakuje se, dokud není zapnutá (Petr „Ano“;
  30. 12. ji vypnul omylem a hlídač by to poznal až podle teploty nebo dlouhého stání kompresoru). Stejně i na dlaždici Lednice.

## 7.12 – 30. 12. 2026
- „Zásuvka 8 je zapnutá, ale nic nebere“ jen u zásuvky, která spotřebu měří (Petr: „zásuvka 8 neměří… uprav to“). Osmička neměří a chybějící
  údaj se bral jako nula.

## 7.11 / Raspberry 0.78 – 30. 12. 2026
- Tlačítko „Vypnout Raspberry před přepnutím“ (Petr: „než přepnu, zmáčknu ho a ono korektně vypne Raspberry; po naběhnutí nového zdroje se
  samo zapne“). Na superstránce, když je mezi radami „teď“ přepnutí zdroje (rozhoduje hlídač, `todo.sup.vyp`), a pořád na stránce
  Raspberry. Raspberry uloží stav, zamkne kartu pro zápis, potvrdí to aplikaci a vypne se; aplikace až pak napíše „teď přepni zdroj“.
- Důvod: od 14. 12. je Raspberry na zásuvce 5 a každé přepnutí ho vypnulo natvrdo, což může poškodit kartu.

## 7.10 / Raspberry 0.77 – 30. 12. 2026
- Světla S1–S4 jsou ve stejné kontrole jako stálé zásuvky a v jediném seznamu problémů (Petr „Ano“; S1 a S2 nešly 29. 12. 8 h ovládat a
  nikde to nebylo vidět). Zpráva přijde jednou, ne ve spaní. Raspberry posílá, kdo je na Wi‑Fi a odmítá přihlášení (`tpne`, pozná se podle MAC);
  takové zařízení má radu „v Tapu odeber a znovu přidej“ – i zásuvka (jednou). Lednice se dál opakuje.
- Raspberry světlo, které zmizelo nebo odmítá, zkouší znovu každých 10 min (dřív jen při prohledání sítě z jiného důvodu).

## 7.09 / Raspberry 0.76 – 29. 12. 2026
- Start generátoru: Raspberry hned pošle všem třem River povel na nejmenší výkon (velké 200 W, malá 100 W) – vždy, i když ho River hlásí
  (Petr: ŽLUT začala na 700 W, motor sebou cukal). River bez spojení ho dostane, jakmile se ozve. Dál beze změny: po 30 s plný výkon.
- „Přijíždíš na chatu“ až z přepočítaných rad (dřív z minulého běhu: „Nic naléhavého“ × „Teď pusť generátor“); co je v ní, nepřijde ve
  stejném běhu podruhé. Raspberry při příjezdu hned spustí hlídače s čerstvými daty.

## 7.08 / Raspberry 0.75 – 29. 12. 2026
- Regulátor a opakovač (odpovídají HTTP 401, nejsou Tapo) se novým přihlášením neoslovují.
- Zjištěno: S1 a S2 po přepojení neznají správný účet („nesedí e-mail / heslo“) – pomůže odebrat a znovu přidat v aplikaci Tapo.

## 7.07 / Raspberry 0.74 – 29. 12. 2026
- Nové přihlášení Tapo se zkusí při každém odmítnutí dosavadního (nejen 403); důvod, proč se zařízení nepřihlásí, jde do záznamu hlídače.

## 7.06 / Raspberry 0.73 – 29. 12. 2026
- Nové přihlášení Tapo (TPAP: SPAKE2+ P-256, AES-128-CCM) – světla S1 a S2 po přepojení na hlavní Wi‑Fi odmítají dosavadní (HTTP 403), i když
  je v Tapu zapnutá „Kompatibilita s třetími stranami“ (Petr: „Ano“). Zkouší se jen, když zařízení dosavadní přihlášení odmítne. Odmítnuté heslo
  se 6 h nezkouší (zařízení se zamyká). Výsledek v „Raspberry – činnosti“ (scan). Bez dalších balíčků. Test `i_nove_prihlaseni_tapo`.

## 7.05 / Raspberry 0.72 – 29. 12. 2026
- Povel pro světlo / zásuvku jen podle čísla nebo jména, nikdy podle konce adresy: po přepojení na hlavní Wi‑Fi má lednice adresu, kterou
  dřív mělo světlo S1 – záložní povel hlídače by mohl přepnout jiné zařízení. Test `i_povel_nikdy_podle_adresy`.

## 7.04 – 29. 12. 2026
- Přepnutí zásuvek a světel na hlavní Wi‑Fi (Petr): síť zařízení určuje seznam routeru (`wd_sit`), dřív přeskakovala. Jméno podle staré adresy
  jen u zařízení bez známé MAC – jinak platí MAC, potom jméno z Tapa. Do záznamu důvod, proč se zásuvka / světlo nepřečetlo.

## 7.03 / Raspberry 0.71 – 29. 12. 2026
- Zásuvka 4 (lednice): po 0.70 místo odmítnutí mlčela („timed out“ 12:40) a oslovení se nespustilo → teď se osloví i mlčící zařízení (bez
  čekání). Od 12:54 zásuvka zase odpovídá. Verze softwaru zásuvek a její změna jde do záznamu (aktualizace = pravděpodobná příčina).

## 7.02 – 29. 12. 2026
- Jeden seznam toho, co není v pořádku (Petr: „lednice není vidět není na superstránce – jak to?“; „všechno z jednoho zdroje – nikde si samo
  nic nevypočítává, nerozhoduje“). Dřív: zprávy do telefonu × vlastní kontroly superstránky × dlaždice Systém × Chata × Raspberry. Teď
  `problemy` v hlídači (data.prob): každé běžící upozornění se stejným textem jako zpráva + verdikty, ke kterým se zpráva neposílá.
  Superstránka, „K řešení“, Systém, Chata online, Chata a Raspberry ho jen ukážou. „Řeším“ ho ze superstránky neodstraní, zmizí s příčinou.
- Zrušeno: vlastní kontroly aplikace (lednice, regulátor, ticho Raspberry, router, zásuvky, teploměry), druhé pravidlo „zásuvka lednice ≥ 1 h“.
- Aplikace sama pozná jen, že nepřišla nová data a že je stará. Test `a_jeden_seznam_problemu`.

## 7.01 / Raspberry 0.70 – 29. 12. 2026
- Zásuvka Tapo, která je na Wi‑Fi, ale odmítá místní spojení (29. 12. od 11:49 zásuvka 4 lednice, „Connection refused“; Petr: „Raspberry se
  ji musí naučit číst“): novější software P110 po startu port 80 sám neotevře a čeká na oslovení v síti. Raspberry ji osloví (UDP 20002, jako
  aplikace Tapo), počká až 24 s a hned přečte. Jedno místo (`tapo_port`, `tapo_oslov`, `tapo_probud`) pro všechna čtení, povely, prohledání
  sítě i hledání zásuvky 7. Výsledek je v záznamu běhu („Raspberry – činnosti“, scan). Test `r_zasuvka_odmita_spojeni_oslovit`.

## 7.00 – 29. 12. 2026
- Opakovaně (po 10 min) jen naléhavé; obyčejný pokyn jednou (Petr). Po „Za 30 min / Za 1 h“ přijde ještě jednou, a když se z něj stane naléhavý,
  hned a pak opakovaně. „Regulátor neposílá data“ taky jen jednou (29. 12. dopoledne chodil každých 10 min).
- Číslování verzí nejvýš X.99, potom (X+1).00 (Petr); u verze je i datum vydání.

## 6.552 – 29. 12. 2026
- Když spím, rady nechodí (Petr: „posílat mi upozornění, že až se probudím, je pekná pitomost“; 8:33, 8:43 a 8:53 „Po probuzení (09:00) přepni
  na solár“). Ticho se řídí stejným spaním jako plán, pevný klid 0:00–5:45 (nastavení `ticho`) zrušen. Rada přijde až po probuzení; vzbudí
  jen to, co do probuzení nepočká. Po návratu beze změny (30 min předem).

## 6.551 – 29. 12. 2026
- Hodinky „🏠 19 W · od … · … kWh“: čas i energie od skutečného přepnutí na River (Petr), dřív jen poslední 3 hodiny. Jedno místo `od_prepnuti`
  pro EcoFlow i zásuvky. Rady, plán ani výdrž se nemění.

## 6.550 – 29. 12. 2026
- Spotřeba jen ve Wh (Petr: „na spotřebu je jedno, z čeho jela chata … vypočítat to ze spotřeby ve Wh“): `spotreba_stavu` = W ze zásuvek zvlášť
  v klidu (spím / pryč) a doma vzhůru, bez ohledu na zdroj; na % River se převádí jen kapacitou „kolik Wh River do chaty dodá“ (`rv_use_wh`,
  měřeno zásuvkou při vybíjení, ~420 Wh). Zrušeno: měření % za hodinu, násobek pro čas doma (`pomer`), `capm`, výpis 6.549.
  - Příčina chyby 6.548: zápisy jen z River (bez zásuvek) neměly „z čeho chata jede“ a skoro polovina měření se zahodila (hlavně velký odběr doma).

## 6.549 – 29. 12. 2026
- Jen kontrolní výpis do záznamu běhu (`spotreba_kontrola`): které úseky vybíjení River se do spotřeby nepočítají a proč. Rady, plán ani čísla se nemění.

## 6.548 – 28. 12. 2026
- Spotřeba ze skutečnosti ve dvou stavech (Petr: „když přepnu na ČERV, do rána neklesne na 19 … když nejsem doma nebo spím, je spotřeba nižší …
  spím a jsem pryč je totéž, hlavní spotřebič je lednice … z průměru je to pitomost“). Jediné místo `spotreba_stavu`: klid (spím / pryč) a doma
  vzhůru, posledních 14 dní – kolik % za hodinu opravdu ubývalo z každé velké River a kolik W chata brala. Bere z toho plán, výdrž i solár.
  Zrušeno: denní průměr 24 h, medián 21–5 h (`night_w`), `away_w`, `night_load_a`, kapacita z průměru všech vybíjení.
  - Změřeno 16.–28. 12.: klid ČERV 7,7 a ŽLUT 7,5 %/h, doma vzhůru 1,2× víc. Zpětně na 18 skutečných vybíjeních: chyba odhadu 10,3 → 6,9 %.
- Důvod přepnutí před spaním / odjezdem: co se stane, když nepřepneš, a kolik zbude v druhé River (dřív číslo z jiného, nezvoleného plánu).
- Kapacita River se počítá před výdrží, ať celý běh používá stejnou.

## 6.547 – 28. 12. 2026
- Do kdy co vydrží, z jednoho místa (Petr: „po padesáté ti říkám, že vše má jít z jednoho místa“; aplikace „do rána nevydrží“ × hodinky
  „vydrží ✓“ pro stejnou River). Jediný krok `krok_sol` / `krok_rv`, jediný okamžik `kdy_dojde`, jediné ráno `rano_t` (hodina po východu).
  - Smazané vlastní výpočty: River, ze které chata jede · ostatní River · noční předpověď · výhled dne · výhled na týden (+ `cabin_consumption`)
    · „do rána“ na hodinkách · malá River v aplikaci a v upozornění · odhad River (`dsg_min`) v aplikaci · nastavení `nabijeni_od_vychodu_min`.
  - Smazané rady mimo centrum: „Zítra můžeš chatu připojit na solární baterii“, „Připojit chatu … jde nejdřív“, „Zvaž přechod na River“,
    řádek „šetrně na River v…“. „Chata je bez proudu“ bere, kam přepnout, z `nouze_kam`.
  - Poměr dnešní výroby a naměřený proud první hodinu počítá jen `energy_model` (`vyroba_pomer`).
  - Oprava plánu: odhad navazuje přesně na konec plánu (dřív vypadlo až 10 min spotřeby).
  - Testy: `tests/vsechna_mista.py` – celý hlídač v 756 situacích, všechna místa musí říkat totéž (při vydání každá devátá, `VSE=1` všechny);
    odběr a výrobu nesmí číst žádná nová funkce.

## 6.546 – 28. 12. 2026
- Všechno o zdroji chaty a nabíjení z jednoho místa (Petr: na jednom obrázku „za 5 min vypni generátor“ a „do 21:39“ – „vše z jednoho místa,
  pokud neplatí výjimka“):
  - **Konec běžícího nabíjení** počítá jen `chg_end` – stejné pravidlo, podle kterého Raspberry vypíná zásuvku 7. Bere z něj plán, rada, zpráva,
    animace, dlaždice, pruh nahoře i karta Plán. Malá River ho neurčuje (28. 12. 21:03: malá s 98 % → „za 5 min vypni“, velké měly 62 a 45 %).
    Čas = co chybí ÷ kolik River opravdu bere. V textu je hodina, ne „za 5 min“ (na stránce zestárla).
  - Řádky „nabíjí se – minimum … splněno“ zrušeny (druhá rada vedle hlavní).
  - Výpočty mimo centrum (šetření soláru, dobití do plna, přebytek, zásuvka 8, dlouhé odjezdy) už neradí, jen ohlásí fakt (`fakt`); radu dává
    `rady_centra`. Dlouhý odjezd: stejná hranice jako plán; když úsek utáhne solár, rada se nedává (dřív „nabij River“ i „šetříme solár“ zároveň).
  - Dlaždice „Jsem pryč a spím“, přehrávání plánu a „Jak plán počítá“ berou text rady, žádný vlastní.
  - Testy: celý dnešní večer krok po kroku; radu o zdroji a nabíjení nesmí dát žádná jiná funkce.

## 6.545 – 28. 12. 2026
- Rada na nabíjení obou River: „dokud nebude první z nich plná“ místo „dokud se nabíjejí obě“ (Petr: „ano“ – věta se pletla s „dokud se
  nenabijí obě“). S malou River „dokud nebude první velká plná“. Text je na jednom místě (`first_txt_`); chování nabíjení beze změny.

## 6.544 – 28. 12. 2026 (Raspberry 0.69)
- Terasa rozsvícená kamerou svítí 5 minut místo 20 (Petr: „kamera to zapíná přesně v tu chvíli“). Podle polohy telefonu dál 20 minut.

## 6.543 – 28. 12. 2026
- Pojistka „zdroj dochází“ bere čas z průběhu plánu, ne z vlastního odhadu (Petr: „neznamená to, že rozhoduje i jiné místo?“). Odhad výdrže se
  použije, jen když plán není; solární baterie už teď pod alarmem hlásí vždy.
- Když se plán nespočítá, starý průběh z minulého běhu se zahodí.

## 6.542 – 28. 12. 2026
- Jedno rozhodovací centrum, část 2–4 – nabíjení, topení, odjezd: smazán druhý výpočet „čím chata pojede, až budu pryč“ i s částí na stránce
  Plán, zprávy „nabij River“, „než odjedeš přepoj“, „můžeš jet“ a zpráva 70 min před odjezdem (asi 300 řádků).
- Zpráva má vždy stejný text jako rada v aplikaci a chodí 30 min předem – i zatopení (dřív až v termínu).
- Porovnáno na 1 680 situacích: plán i rady beze změny.

## 6.541 – 28. 12. 2026
- Jedno rozhodovací centrum, část 1 – přepínání zdrojů (Petr: „jedno rozhodovací centrum a to řídilo všechno“): kam a kdy přepnout, určuje jen
  řetěz kroků plánu. Smazány staré výpočty i jejich zprávy: večer na River, před spaním přepni, solární baterie dojde, zdroj dojde za 30 min,
  „River má jen X %“ a záložní rady o soláru (asi 470 řádků). Zůstává „chata je bez proudu“ a „plán nevychází“.
- Nouze přímo v centru: když zdroj dojde do 30 min a plán ho nevystřídá, jedna naléhavá rada, kam přepnout (nebo nabít).
- Porovnáno na 1 680 situacích: plán i rady beze změny.

## 6.540 – 28. 12. 2026
- **Rychlejší start aplikace podruhé** (Petr: „superstránka se rychleji nenačítá“): převod času na den se u každého bodu historie počítal
  znovu (97 % kreslení) – teď si ho aplikace pamatuje, celá stránka se kreslí asi 25× rychleji. Stránka se otevírá hned z paměti telefonu
  a nová verze se stáhne na pozadí (sw.js). V řádku Verze je, jak dlouho trval poslední start a kde čas zůstal.

## 6.539 – 28. 12. 2026
- **Dřívější vstávání (út, čt 5:30) jen s ranním odjezdem v kalendáři** (Petr: „nemám ranní vstávání, brát, že vstávám v 9“); jinak obvyklý
  (nejčastější) čas z nastavení. Jedno místo `wake_time` → plán, topení i kamery. Nenačtený kalendář = nastavení.
- **Aplikace po otevření neukazuje staré údaje** a super stránku ukáže jako první (Petr: „základní údaje co nejdřív, zbytek dočíst“): malý
  balíček `start.enc` bez historie do grafů se stahuje souběžně s celými daty. Data z paměti jen do 2 min stará, nebo když se nic nenačte
  do 5 s – pak s časem, ze kdy jsou. Každý běh ověří, že super stránka vyjde z malého balíčku stejně („Super stránka z malého balíčku: STEJNE“).

## 6.538 – 28. 12. 2026
- **Ráno na solár místo generátoru** (Petr „ano“): odhad čekal hodinu od konce hlavního plánu, jako by to bylo přepnutí → solár až v 9:53,
  ŽLUT mezitím došla a rada zněla „nejpozději v 9:13 pusť generátor“. Teď se na solár čeká hodina od skutečného posledního přepnutí.
  1 680 situací: startů 1 326 → 1 317 (nikde víc), rozpory 40 → 38, River pod 15 % beze změny, přepnutí 3 416 → 3 450.
  Totéž i pro River → River vyzkoušeno a zamítnuto (rozpory 72, o 10 startů víc).
- Kontrola rad: krok přesně na konci plánu je už odhad, nehlásí se jako rozpor.

## 6.537 – 28. 12. 2026 (Raspberry 0.68)
- **Zpráva „Rezerva River nestačí … zvaž nabití z generátoru“ zrušena** (Petr: „vůbec tomu nerozumím, tohle nepotřebuju“). Co dělat, je
  v radách; naléhavá „Plán nevychází – hrozí vybití“ (pod 5 %) zůstává.
- **Hláška „zásuvka 7 nenaskočila do 2 min“ od rozběhu motoru**, ne od Startu; nepřijde, když motor stojí nebo zásuvka už naskočila.

## 6.536 – 27. 12. 2026
- **Nabíjení v odhadu jen kvůli tomu, co přijde po jeho začátku** (Petr „můžeš nasadit“): dřív „nejpozději zítra v 12:20 nabij – bez nabíjení
  by ČERV do zítra 08:50 klesla asi na 18 %“. 1 679 situací: 72 zbytečných nabíjení pryč, žádná River nově pod 15 %. Vyzkoušeno a zamítnuto:
  vynechat nabíjení vždy, když nedostatek nezlepší – v 8 situacích zmizelo i potřebné.
- **„Co teď udělat“ podle času**, naléhavé první (217 → 0 situací mimo pořadí).
- **Důvod přepnutí ze soláru** bez „klesl pod hranici“: buď solár šetříme (panely ho zítra nedoplní), nebo konkrétní hranice v #.
- **Karta Plán**: u River, která se v úseku nabíjí, i na kolik ji generátor nabije („6 % → ⛽ nabití na 80 % → 39 %“).

## 6.535 – 27. 12. 2026
- **Přepnout až před spaním / odjezdem, když je to jedno** (Petr „udělej“): vycházejí-li plánu dvě možnosti úplně stejně, vybere pozdější
  přepnutí (dřív první nalezenou – „ve 21:30 přepni“). 1 679 situací: rozpory 52 → 40, startů 1 397 → 1 397, pod 15 % 329 → 329; ve 2 situacích
  o přepnutí víc, v 8 míň. Zbylé dvojice z hlavního plánu jsou nutné (14× načatá River do rána nestačí, 4× kvůli kratšímu nabíjení).

## 6.534 – 27. 12. 2026
- **Méně zbytečného přepínání u slabého soláru** (Petr „ano“): odhad dalších hodin přejde na solár, jen když na něm chata vydrží aspoň
  2 h (dřív 1 h). 1 680 situací: rozpory v radách 186 → 52, přepnutí 3 665 → 3 421, River pod 15 % beze změny (330). V 18 situacích se nabíjí
  dřív; na 2 dny dopředu je startů stejně (22 → 22). 2 h ve všech místech zamítnuto: v 8 situacích by River klesla na 5 % místo 17 %.

## 6.533 – 26. 12. 2026
- **Rady: žádný krok plánu nechybí** (Petr: „odstraníme další problémy, třeba bod 5“, „ano“). Rada se mazala jako kopie, když měla stejná
  první tři slova („kdykoli do zítra 00:00 …“ × „kdykoli do zítra 17:00 …“) – teď jen při úplně stejném textu. „Později“ se neřeže na 4
  a řadí se podle času. 1 677 situací: chybějící krok 110 → 0, „Později“ mimo pořadí 317 → 0, žádná rada nezmizela, „Co teď udělat“ beze změny.

## 6.532 – 26. 12. 2026 (Raspberry 0.67)
- **Zásuvka 7 po startu motoru** (Petr: „zásuvka 7 naběhla hned a proud kolísal“): když naskočí už zapnutá, Raspberry ji vypne a zapne
  až po zahřátí motoru (30 s). Vypnutou povelem (rukou, dochází benzín) samo znovu nezapne.
- **Konec nabíjení na jednom místě v Raspberry** (`Pwr.end_why`, Petr 26. 12. „ano“): nabitá = 95 % a víc na začátku. Obě pod 95 % →
  konec při první plné. Jedna nabitá → druhá jen na cíl z plánu = 15 % + spotřeba chaty do nejbližšího spaní / odjezdu (`chg_goal`),
  pak zásuvka 7 vypne a přijde „vypni generátor“. Když to na delší pobyt pryč nestačí, obě do plna jako dřív.
- Generátor: tlačítko **Nabíjet dál až do plna** – vypne ukončení podle plánu jen pro toto nabíjení, po ukončení znovu zapne zásuvku 7.
  Vypnutí kvůli benzínu platí vždy.
- Porovnání 3 657 situací: varování 182 → 182, žádná nově pod 15 %; nabíjení jedné River o 600 min méně, startů 1 140 → 1 179.

## 6.531 – 26. 12. 2026
- **Jeden seznam kroků – krok 1, jen na pozadí** (Petr: „konečný cíl je mít takové rady, které já budu jen vykonávat“, „ano, začni“):
  `kroky.py` spočítá přepínání zdrojů z průběhu plánu a porovná s dnešními radami; jen výpis do záznamu běhu („Seznam kroků“), v aplikaci
  se nic nemění. Zkušební situace: 1 548 z 1 670 shoda, ve zbylých radám krok chybí (seznam „Později“ se řeže na 4, „Rozhodni“,
  přepnutí před zítřejším odjezdem).

## 6.530 – 26. 12. 2026 (Raspberry 0.66)
- Raspberry → Ovládání: **Zkouška kamery a světla** (Petr: „udělej ty kamery, ať se k tomu nemusíme vracet“) – kamera VCHOD se na 5 min
  zapne a chová se jako při příjezdu, i když je Petr doma. Výsledek v „Co se dělo“ (Kamera u vchodu).

## 6.529 – 26. 12. 2026 (Raspberry 0.65)
- **Světlo na příjezd podle kamery u vchodu** (Petr: „je to chronické … spolehlivě, žádná záplata“, „jakmile kamera zachytí, rozsvítit“).
  Telefon naposledy ohlásil příjezd 20. 12. a na Wi‑Fi chaty není spolehlivě vidět. Raspberry za tmy, když je Petr pryč, čte po 2 s
  poslední pohyb z kamery VCHOD (v síti chaty, bez telefonu a internetu; `CamWatch`) a hned rozsvítí terasu, zhasne po 20 min.
  Po plánovaném návratu za tmy zůstává VCHOD zapnutá do prvního pohybu (nejdéle do spaní / rána). Pohyb hned po přepnutí světla se
  nepočítá; ve spaní se jen zapíše. Světlo na příjezd zapíná jediné místo (`Lights.welcome`). Telefon zatím zůstává jako druhý
  spouštěč, než se kamera osvědčí. Vyzkoušeno na napodobené kameře – na skutečné zatím ne (záznam „camw“ v činnostech Raspberry).

## 6.528 – 26. 12. 2026
- **Rada „nabij“ z odhadu nepřeskakuje na hranici** (Petr: „hraniční stavy … vede to ke zmatku“, „ano, nasaď“): objeví se jako dřív pod
  rezervou 15 %, zmizí až když vychází aspoň 20 % (`EST_HOLD_PCT` = 5; paměť `st["est_chg"]`, 1 h). Počítá se vždy s 15 %; vyšší hranice se
  zkusí jen když by rada úplně zmizela, a jen když nabíjení v čase, který se radí, nic nezhorší. 36 simulovaných dnů: rada přibyla / zmizela 49× → 21×.
  2151 situací s vynuceným držením: nikde nižší River ani nové varování.
- **Výpočet plánu nespadne méně než 5 min před návratem** (`segs` prázdné → IndexError, plán do dalšího běhu chyběl): 60 zkoušek 16 → 0.

## 6.527 – 26. 12. 2026
- **Animace plánu jede od teď celých 24 hodin** (Petr: „měla by jet od každého okamžiku 24 hod“). Na superstránce ji utnulo každé
  obnovení dat (živá data po pár sekundách, jinak po minutě) – teď se překreslí jen okolí (`superDraw`). Začíná aktuálním časem (dřív
  časem posledního výpočtu) a končí za 24 h (dřív až za 36 h podle odjezdu; o stáří výpočtu, asi 10 min, může být kratší). Vyzkoušeno
  v prohlížeči s obnovou dat po 10 s: dřív konec po 10 s v 21:05, teď celý den za asi 35 s.
- **Zásoba benzínu (kanystry) se zapisuje v Generátor → ⛽ Benzín** (Petr: „nevím, kam zapsat kanystry“, „souhlasím“), kam vede i dlaždice;
  dřív 💰 Cena → Benzín. Výpočty beze změny.

## 6.526 – 26. 12. 2026
- **River ze soláru se radí jen když panely dají aspoň 200 W** (Petr: „min. výkon pro nabíjení River je 200 W … smysl by to mělo, kdyby
  byl předpoklad, že panely budou produkovat alespoň těch 200 W, nikoli 200 Wh“). Přebytek počítá jediné místo (`river_surplus`,
  `sun_for_river`): baterie se nejdřív dobije do plna, pak se počítá jen výroba s výkonem aspoň `PRO_CHG_W[0]`. Nahradilo tři různé
  výpočty – „před odjezdem zapoj…“, „zítra zapoj River na zásuvku 8“ a dobití obou River před celodenním odjezdem.
- **Varování, že River nevydrží, už pod 5 %** (stejné minimum jako plán, `river_rezerva_pct`; dřív až pod 1 % – 26. 12. ráno 2 % při
  návratu a rada „nic“). Jeden výpočet `risk_est_` místo dvou. Text: „River ČERV klesne dnes 19:18 pod 5 %“.
- **„Přepni na solár teď“ a „nech chatu na River – dobití do plna“ už nejsou zároveň** (`sol_now`): platí plán.
- Zásuvka 8 (Raspberry) beze změny. Plány, přepínání a nabíjení beze změny ve všech asi 2 960 zkoušených situacích.

## 6.525 – 26. 12. 2026
- **Superstránka: rady nevytlačí dlaždice** (Petr: „jen tak dlouhý text v tom horním okně, aby nezmizely dlaždice dole … klidně
  rozbalovací“). Rady dostanou jen místo, které na obrazovce zbývá. Když se nevejdou, sbalí se nejdřív důvody, pak celé spodní řádky;
  první rada zůstane vždy. Šipka ▾ rozbalí celý text přes animaci, dlaždice zůstanou na místě. Jedno rozbalení místo dřívějšího
  „(+2 další ▾)“ jen pro „později“. Vyzkoušeno na 384×780, 384×730 a 360×640.

## 6.524 – 26. 12. 2026
- **Nabít jde i v krátké chvíli doma** (Petr: „ráno před odjezdem se nabije a je to“ – „ano“). Když teď nabíjet nejde a do příštího celého
  okna je ještě kratší chvíle doma mezi 6 a 22 h (7:15–7:45), plán s ní počítá podle stejného pravidla jako večer (rezerva nevychází →
  nabij obě, 6.508) – místo „Rozhodni“. Rada říká čísla: „bez nabíjení by River klesla nejníž asi na 13 %, s nabíjením asi na 35 %“.
- Kontrola rad: u „Rozhodni“ už nehlásí falešný rozpor s kartou Plán.
- Mřížka: krátké ráno (809 situací) něco dojde 288 → 275, nikde nově; běžné situace (2153) 3 drobné změny, nic horšího.
- Test `d_nabit_i_v_kratke_chvili_doma`.

## 6.523 – 25. 12. 2026
- **Prázdný zdroj je prázdný** (Petr: „ano“). Odhad nechával River a solární baterii vybíjet pod nulu – rada pak psala „ČERV klesne asi
  na −25 %“ a další nabíjení vyšlo delší, protože začínalo od záporného stavu. Průběh se teď zastaví na 0 % / 0 # (jedno místo, `put`).
- Mřížka: záporná čísla v radách při velké spotřebě 682 → 0; kroky v běžných situacích (2151) beze změny, s krátkým ránem 4× o přepnutí
  méně. Test `r_zadna_zaporna_procenta`.

## 6.522 – 25. 12. 2026
- **Před odjezdem / spaním jen jedno přepnutí** (Petr: „vstanu v 5:30, odjíždím v 6:20 … tohle musíme ošetřit“). Odhad po probuzení přepnul
  a za chvíli znovu (05:30 ČERV, 06:10 solár). Pravidlo „každý zdroj aspoň 1 h“ (5.218) teď platí i dopředu: v poslední hodině se
  rozhodne jednou, těsně předem. Zdroj na minimu (River 5 %, solár na alarmu) se přepne hned.
- Oprava: důvod rady (6.513) stál uprostřed rozhodování a přeskakoval záchranu „nevydrží nic → co vydrží nejdéle“ (6.340, 6.348).
- Rada pak říká „nevydrží žádný zdroj, ŽLUT vydrží nejdéle“ místo „odhad podle plánu“.
- Mřížka: 810 situací s krátkým ránem – krátká přepnutí 89 → 32, přepnutí 1591 → 1501; 4 situace s nižším stavem River (3 bez dostatku
  energie i dřív, v jedné nově solár dojde 5 min před probuzením). 2153 běžných situací: přepnutí i nabíjení stejně, nikde horší.
- Test `d_pred_odjezdem_jen_jedno_prepnuti`.

## 6.521 – 25. 12. 2026
- **Raspberry dostane konec nabíjení přesně podle rady** (Petr: „ano“). Radu „dokud se nabíjejí obě“ dává plán i odhad, ale k Raspberry
  se dostala jen z plánu – podle rady z odhadu by zásuvka 7 při první plné River nevypnula. Teď se to určuje na jednom místě z nejbližšího
  nabíjení, které plán radí; rada „obě do plna“ starší pokyn hned zruší. Plán, rady a časy se nemění.
- Test `d_konec_nabijeni_raspberry_jako_rada`.

## 6.520 – 25. 12. 2026
- **Čas „nejpozději pusť generátor“ neskáče** (Petr: „souhlasím … budeme zjednodušovat, ne přidávat další pravidla“; „udělejme to
  jednodušší“). 25. 12. rada skákala 21:23, 20:01, 21:15: pozdější začátek se porovnával s výsledkem nejdřívějšího začátku a ten sám
  kolísal (ŽLUT 82 / 97 % podle toho, kde skončil 10min krok). Obě porovnání pryč; zůstává: nabíjení doběhne samo do konce okna.
- Začátek se odloží, jen dokud to nepřidá přepnutí (dřív nejvýš jedno navíc, 6.515).
- Mřížka (2150 situací proti 6.519): 286 změn (doma 28, pryč 258), hlavně pozdější začátek; přepnutí nikde víc, v 15 o jedno méně;
  nejnižší stav River nikde horší. Test `d_nejpozdejsi_zacatek_neskace`.

## 6.519 – 25. 12. 2026
- **Rada na další nabíjení hned, i když generátor běží** (Petr: „takže tohle zapracuješ také?“). Když generátor běžel dopoledne a plán
  potřeboval ještě večerní nabíjení, rada i karta Plán ho ukázaly až po konci toho dopoledního. Teď plán i průběh počítají nabíjení po
  sobě (`chg_run`) a rada „nejpozději ve 20:00 pusť generátor znovu …“ je vidět hned. Aplikace skrývá jen radu na nabíjení, které běží.
- Mřížka (2145 situací proti 6.518): 19 změn při běžícím nabíjení, 18 drobných (stav River o ~1 %, stejné kroky); neshoda plánu a
  průběhu 9 → 0, „River dojde“ 63 → 54, nikde horší. Test `d_dalsi_nabijeni_ma_radu_hned`.

## 6.518 – 25. 12. 2026
- **Nabíjení z generátoru počítá jediné místo** (Petr: „pokud existuje místo, které něco počítá jinak, musíme ho opravit“). Byly dvě
  kopie: hledání plánu a průběh plánu. Hledání nabíjelo potichu i zítra ráno, od jiného začátku, než říkala rada, a jen vybranou
  River (průběh obě). Plán pak „vycházel“, ale průběh ukázal „River dojde“. Teď obě volají `chg_step` se stejnými vstupy.
- Mřížka (2138 situací proti 6.517): „River dojde“ 213 → 63, River pod 5 % při spaní / odjezdu 282 → 58, přepnutí celkem
  5073 → 4294; doma 95 změn, pryč 642; nejnižší stav horší v 1 situaci (20 → 13 %).
- Známé: když se nabíjí dopoledne a plán potřebuje ještě večerní nabíjení (9 situací), plán a průběh se po dobu nabíjení liší.
- Test `d_nabijeni_jeden_vypocet`.

## 6.517 – 25. 12. 2026
- **Nabíjení „jednou za den“ zrušeno** (Petr: „není pravidlo nabíjet jen jednou za den … to je nesmysl … to všude zruš“). Odhad za
  plánem po prvním potřebném nabíjení nabíjel sám i každý další den. 25. 12. 17:43: rada na večer 21:33 a „ŽLUT vydrží, skončí
  asi na 40 %“, jenže výpočet počítal ještě s generátorem zítra 07:15–07:45, na který žádná rada nebyla.
- Teď: odhad se spočítá bez nabíjení, dokud někde nevydrží rezerva 15 %, přidá jedno nabíjení a spočítá se znovu – tolikrát,
  kolikrát je potřeba. Každé má vlastní radu s důvodem (i při běžícím nabíjení a když má začít hned) a rady na různá nabíjení se
  neslučují. Večerní nabíjení se proto posoudí samo: když „dokud se nabíjejí obě“ na zítřek nestačí, nabijí se obě do plna.
- Mřížka (2136 situací): nabíjení bez rady 486 → 0; doma kroky beze změny (5× přibyla chybějící rada); pryč 520 změn, z toho 147×
  o nabíjení méně; nejnižší stav River na spaní / odjezd nikde horší. Test `d_nabijeni_jen_s_radou`.

## 6.516 – 25. 12. 2026
- **Místo večerního nabíjení rada „v noci přepni na solár“ – zrušeno** (Petr: „nesmysl, zjisti co to poradilo a zrušíme to“).
  Příčina: 6.515 – odhad nabíjel jen když by River klesla pod rezervu, ale když na noc nevydržela žádná River, odhad vzal solár
  (pravidlo 6.340 „žádná River nevydrží, solár ano → solár“), a tak nabíjení „nebylo potřeba“. Teď: na spaní / odjezd nevydrží
  s rezervou žádná River → odhad naplánuje večerní nabíjení. Dnes: „nejpozději ve 20:23 pusť generátor a nabij ČERV a ŽLUT – bez
  nabíjení by ČERV do zítra 07:15 klesla asi na 10 %“ (zkouška se stavem jako dnes), noc z ŽLUT.
- Mřížka: doma beze změny; pryč 12 situací – zmizelo „23:50 přepni na solár / na noc solár“. Testy.

## 6.515 – 25. 12. 2026
- **Odhad za plánem nabíjí jen když je to potřeba** (Petr: „a“). Dřív plánoval generátor, jakmile byla River doma pod 50 % – tu
  hranici Petr nikdy neschválil. Teď jen když by bez nabíjení nevydržela rezerva 15 % (spaní / odjezd; doma když jsou nízko
  všechny River), „dokud se nabíjejí obě“, když je to stejně bezpečné (pravidlo 24. 12.), a s důvodem z výpočtu.
- **Nejpozdější začátek nabíjení přidá nejvýš jedno přepnutí** (Petr: „tři přepnutí je moc … pokud bych teď přepnul, večer by se
  nabíjelo hospodárněji – takže jedno přepnutí?“). Dřív se kvůli co nejpozdějšímu začátku přepínalo i třikrát.
- Mřížka: doma 18 situací jiné kroky (zítřejší odhad – méně přepínání, kde se dřív nabíjelo kvůli 50 %; jinde jedno přepnutí před
  nabíjením), pryč 37 (zítřejší odhad: bez nabíjení kvůli 50 % – přepnutí před spaním). Rady bez důvodu: 0. Testy.

## 6.514 / Pi 0.64 – 25. 12. 2026
- **Karta Plán = text rady** (Petr: „jak si může cokoli v aplikaci odporovat, když se vše má brát z jednoho zdroje?“). Karta
  skládala vlastní text („V 07:40 přepni na ČERV – odhad podle plánu“), rada říkala „kdykoli do 07:45 … – ŽLUT by klesla …“. Teď
  řádek kroku = text rady; aplikace text neupravuje.
- **Každá rada má důvod** (Petr: „jak je možné, že vždy má být důvod a on tam není?“): mřížka měla 49 rad s „podle plánu“ /
  „odhad podle plánu“, teď 0 – odhad zapíše důvod (solár přes den nad hranicí, solár klesne na hranici, River klesne na rezervu),
  rovnocenné varianty říkají „obě možnosti vycházejí stejně“, nabíjení v odhadu říká stav River a pravidlo (pod 50 %).
- **Pojistka**: Kontrola rad v každém běhu hlásí radu bez důvodu a rozdíl karty Plán od rad.
- **Audit B a C** (Petr: „udělej B a C, hned a najednou“; „kde je to potřeba, může být rozhodovací místo v Raspberry“):
  jediná tabulka pravidel `lv_rules` v hlídači; verdikty `levels` (teploty, mráz, lednice, Flip, router, data, River, solární
  baterie, benzín, spotřeba, dny bez plného nabití, den) do data.lv i do živého balíčku; Raspberry 0.64 rozhoduje živě paměť,
  teplotu a signál podle téže tabulky; aplikace jen zobrazí. Hranice pro „běží / nabíjí / dodává“ (3 W, 20 W …) a stáří dat
  („mlčí“) z tabulky. Hodnoty beze změny; dvojí hranice zatím obě (Flip 15 / 20 %, router 25–40 / 30 %, data 500 / 200 MB,
  spotřeba 1,3× / 1,5×) – rozhodne Petr.
- Mřížka: kroky beze změny, 70 rad s důvodem místo „podle plánu“. Testy `r_karta_planu_je_rada`, `b_verdikty_z_hlidace`.

## 6.513 – 25. 12. 2026
- **Spaní z jednoho místa** (Petr: „ano“). Kamery v Raspberry měly spaní 26. 12. do 09:00, plán a topení do 07:15 (odjezd v 07:45
  spaní ukončí, 6.340) – kamery počítaly spaní samy jen z nastavení. Teď kamery i topení (noc, spaní, vstávání) ze `sleep_ivs`
  jako plán.
- **Rada z odhadu říká skutečný důvod** (Petr: rada „přepni na ČERV – odhad podle plánu“ neříkala proč). Odhad za koncem plánu
  zapíše, podle čeho rozhodl: „ŽLUT by do zítra 19:45 klesla asi na 6 %, ČERV vydrží (skončí asi na 43 %)“, nebo „ŽLUT klesne
  asi na 15 %, ČERV má víc (asi 20 %)“.
- Mřížka: kroky beze změny, 5 situací doma místo „odhad podle plánu“ skutečný důvod. Testy `a_kamery_spani_z_planu`,
  `r_odhad_rika_duvod`, `g_topeni_spani_z_planu`.

## 6.512 – 25. 12. 2026
- **Konec nabíjení „dokud se nabíjejí obě“ v průběhu plánu nezávisí na pořadí** (Petr: „ano“). Když se jedna River nabila, nabíjení
  se ukončilo uprostřed výpočtu kroku – druhá River dostala, nebo nedostala přírůstek podle náhodného pořadí (stejné vstupy:
  ŽLUT jednou 70 %, jednou 85 %; plán i rady mohly běh od běhu skákat). Teď v posledním kroku přírůstek obě a pak konec.
  Hledání plánu to tak dělalo už dřív.
- Mřížka: doma beze změny; pryč 6 situací (odjezd 9:00, ráno 8:00) – dřív podle pořadí jednou „→ 23:50 ŽLUT“, jednou bez
  přepnutí; teď vždy bez přepnutí (po nabití ČERV 99 %, ŽLUT 100 %, chata zůstává na ČERV). Test `d_konec_nabijeni_nezavisi_na_poradi`
  (6 různých pořadí → stejná rada).

## 6.511 – 25. 12. 2026
- Rada „nabíjej obě, dokud se nabíjejí obě“ (Petr: „ano“):
  - Čas a stav River z konce TOHOTO nabíjení v průběhu plánu. Dřív brala první plnou River kdykoli později („asi ve 20:20 bude
    ČERV plná“, nabíjení přitom končilo ve 12:40). „Plná“ jen když opravdu je, jinak obě procenta.
  - Malá River v radě jako v ostatních radách na nabíjení (6.464): „nabíjej obě velké River a malou (20 %), dokud se nabíjejí obě
    velké“ (Petr: „rada nabít River, ale bez malé – proč?“).
- Testy.

## 6.510 – 25. 12. 2026
- **Zrušeno upozornění a rada „před nabíjením uvolni místo na Wi‑Fi“** (Petr: „říkali jsme si, že tohle nemáš řešit“ – „ano, zruš“).
  25. 12. přišlo znovu, protože 7. 12. (12 zařízení na opakovači najednou, nabíjení fungovalo) vypadl ze 7denní historie a limit
  spadl na 11. Aplikace už nikde neukazuje „nevejde se“ (Wi‑Fi řádek, problémy Raspberry, karta generátoru, nabíjení, dlaždice
  „Vejde se nabíjení“ zrušena); v diagnostice Wi‑Fi zůstávají jen počty zařízení. Hlavní síť dál červeně, když je router plný (35).

## 6.509 – 24. 12. 2026
- **Všechno z hlavního plánu** (Petr: „jak je možné, že se cokoli liší, když všechno bere informace z centrálního rozhodnutí? –
  neposlouchá to hlavní plán, to je třeba změnit“; „ano, udělej“):
  - Dlaždice „Na noc“ brala první radu na přepnutí (22:00 ČERV), plán přitom na spaní chtěl ŽLUT (00:00). Teď River z průběhu
    plánu v okamžiku spaní.
  - Rada „nabíjej obě, dokud se nabíjejí obě“ počítala čas a procenta zvlášť (ČERV asi 76 %, průběh 71 %). Teď z průběhu plánu.
  - Důvod přepnutí: od 6.494 byly popisky prohozené („vyrovnání River před nabíjením“ tam, kde rozhodoval počet přepnutí, a naopak).
    Opraveno. Nový řádek v logu „Plán – důvody přepnutí“: v čem se plán liší od nejlepší varianty bez přepnutí.
- Mřížka: doma beze změny kroků, 26 situací jiný text důvodu (oprava popisků). Testy.

## Raspberry 0.63 – 24. 12. 2026
- **Zásuvka 7** (Petr: „u 7 je někde chyba, dřív se to nedělo“): 24. 12. byla zásuvka 7 v síti na .104 (MAC 40-AE-30-83-56-51,
  router ji hlásí jako „P110“), na ping odpovídala, ale rychlou kontrolou portu (0,6 s) při hledání neprošla a Raspberry se k ní
  vůbec nepřihlásilo. Do 21. 12. se zapínala sama (nastavení „po zapojení zapnuto“), Raspberry ji nezapínalo. Teď adresy, které
  router hlásí jako Tapo bez čísla, Raspberry zkouší přímo (port 80 až 3 s, přihlášení) – při hledání po Startu i každých 5 min
  mimo nabíjení; zásuvku 7 si tak zapamatuje dopředu. Test adresy (ping, port za 0,6 s a za 3 s, přihlášení a číslo) jde do
  událostí („Raspberry – generátor“), když se výsledek změní.

## 6.508 / Pi 0.62 – 24. 12. 2026
- **Nabíjet obě, dokud se nabíjejí obě** (Petr: „teď nabít obě River, ale jen dokud se nabíjejí obě; až se jedna nabije na
  100 %, přepojit, před spaním zpět – ráno bude větší rezerva; nebude se nabíjet nehospodárně jen jedna“; „vždy ne… když to
  nebude vadit v další době, proč ne; někdy ale bude nutné dobít obě i za cenu, že na konci jen jedna“; „udělej to“).
  Plán zná nový způsob nabíjení – konec při první plné River (hledání plánu i průběh); vybere ho, když je stejně bezpečný jako
  obě do plna. V posledních 2 h okna generátoru (nebo před odjezdem), když rezerva na spaní nevychází a nic se nenabíjí, radí
  nabít obě hned. Rada: „teď pusť generátor na plyn a nabíjej obě River, dokud se nabíjejí obě – asi v HH:MM bude X plná,
  Y bude mít asi N %; pak nabíjení skončí (zásuvku vypne Raspberry) a generátor vypni“. Upozornění „za 5 min vypni generátor“
  podle první plné. Raspberry 0.62: když plán tenhle způsob zvolil, při první plné River vypne zásuvku 7 (jednou za běh).
- Mřížka: doma beze změny; pryč 6 situací (odjezd v 9:00, ráno v 8:00) – teď „nabij obě hned, dokud se nabíjejí obě“, chata pak
  jede z ČERV do večera (dřív přepnutí na ŽLUT při odjezdu bez nabíjení). Testy.

## 6.507 – 24. 12. 2026
- Bublina v animaci u teploty na noc ukáže jen „co udělat“ (dřív celý text rady i s důvodem).

## 6.506 – 24. 12. 2026
- **Rady jako návod** (Petr: „zkratky, šipky, vlnovky – co znamená co? má to být návod: vždy 1. co udělat v tu dobu, 2. důvod
  nebo důsledky – vždy tahle struktura“). Hlídač každou radu rozloží na „co udělat“ a „proč“ (jedno místo, `adv_split`), bez
  značek: ~ = asi, → = potom, × = krát, · = nová věta, / = nebo. Superstránka, dlaždice, „Co teď“ a zprávy ukazují dva řádky:
  tučně co, pod tím proč. „Rozhodni“: kdy rozhodnout, situace a u každé možnosti co udělat a co to způsobí.
- Texty rad přepsané tak, aby začínaly tím, co udělat („přepni chatu na River – šetříme solár…“, „teď pusť generátor na plyn a
  nabij obě do plna – …“, „zkontroluj, že ŽLUT svítí… – od … nemá spojení“ …), palivo slovy místo „· 🔥 plyn“.
- Mřížka 252 situací – kroky beze změny. Testy.

## 6.505 – 24. 12. 2026
- **„🤔 Rozhodni“** (Petr: „první zákon je, že energie nedojde; šetřit solár až pod tím; plán nemůže znát, co budu dělat – ať mi
  dá na výběr: co navrhuje a jaké to má riziko“; „ano, udělej to všechno“). Plán sám nerozhodne, když (t1) rezerva na spaní /
  odjezd nevyjde a jde to i s nejvýš jedním přepnutím, nebo (t2) vyjde jen se solárem přes šetření / dobíjení do plna. Místo rad
  řetězu jedna rada „rozhodni: … – a) … · b) …“ s nejnižším % River / kdy River klesne na 5 % / co se poruší; superstránka,
  bublina „🤔 rozhodni“, jedna zpráva na situaci. Když jde nabíjet z generátoru, karta není. Zvolený solár (přepneš na něj)
  plán do konce plánu nevrací.
- **„Kdykoli do“ nepřesáhne další krok** (Petr: „kdykoli do 00:00 přepni na ČERV“ a zároveň „ve 22:00 na ŽLUT“): když je další
  krok dřív nebo ve stejný čas, zůstane krok obyčejný („přepni teď“).
- Mřížka 252 situací beze změny. Testy.

## 6.504 – 24. 12. 2026
- **Neaktuální „pusť generátor“** (Petr: „v animaci je rada pusť generátor a zároveň ukazuje, že už je zapnutý – má vědět, že ta
  rada už je neaktuální“): aplikace čte rady jen přes `todoGet` a ta skryje radu nabít z generátoru (act charge), jakmile živá
  data ukazují běžící generátor (stejný údaj, podle kterého animace kreslí tok do River). Platí pro superstránku, bublinu,
  přehrávání plánu (krok „teď“), dlaždice i „Co teď“. Test.

## 6.503 – 24. 12. 2026
- **Vybitá River na superstránce** (Petr: „ŽLUT je pod 5 % – tohle info má být na superstránce“; „2 ano“): velká River pod
  tvrdou mezí (5 %), která se nenabíjí → stálý řádek „🔋 ŽLUT 3 % – vybitá (pod 5 %)“.
- **Text rady „nabij obě“** (Petr: „oprava textu ano“): když už jsou obě pod hranicí (20 % + 5), píše skutečný stav
  („pusť generátor teď, ČERV 5 %, ŽLUT 3 %“) místo „obě budou na ~20 %“. Testy.

## 6.502 – 23. 12. 2026
- **Audit A6, A7, A9** (Petr: „ano“). Dlaždice „Jsem pryč a spím“: barvu a řádek dává hlídač (`view.plan`, stejné pořadí jako
  dřív v aplikaci). Dlaždice „Zítra“ jen informuje – rady „chata na River“, „šetři, případně přepni na River“, „nic nedělej“
  zrušeny (radí jen plán). Přehrávání plánu ▶: v kterém kroku se která rada ukáže (přepnutí z řetězu, nabíjení, zatopení,
  teplota na noc, hrnec) dává hlídač (`wtl.acts`); aplikace jen skryje, co zrušilo tlačítko. Testy.

## 6.501 – 23. 12. 2026
- **Audit A3, A4, A5** (Petr: „ano“). Dlaždici „Na noc“ (3 h před spaním) skládá hlídač (`view_tiles` → `view.na_noc`, stejná
  pravidla jako dřív v aplikaci). Dlaždice „Noc“: který odhad platí a barva od hlídače (`view.noc`); rada jen z plánu – vlastní
  rady dlaždice („přepni na River“, „večer připrav River“, „omez odběr“) zrušeny, ukáže se rada z „Co teď“. Zrušen večerní řádek
  „přepni na River teď / do HH:MM“, který aplikace skládala vedle plánu. Testy.

## 6.500 – 23. 12. 2026
- **Audit A1 + A2 – bublina a superstránka od hlídače** (Petr: „ano“ – skupina A auditu „kde aplikace rozhoduje sama“). Bublinu
  v animaci (co, jaký text, k jaké River, pořadí) i rady na superstránce (naléhavé + jedna nejbližší, „Později“, dobíjení do plna)
  skládá hlídač (`todo_view` → `todo.bub`, `todo.sup`). Aplikace už text rad nečte (zrušen `sceneTask` včetně hádání River
  z textu). Pravidla stejná jako dřív, jen na jednom místě; v logu řádek „Bublina … · Superstránka …“. Test.

## 6.499 – 23. 12. 2026
- **Dobíjení soláru v animaci** (Petr: „vždycky je dobíjení na animaci vidět, i když jsou to jen 3 W – teď ne“; „udělej“): šipka
  panely → baterie od 1 W (dřív nad 3 W – ve 14:53 panely 1 W, šipka nebyla), s W; v přehrávání plánu krok „teď“ z naměřených W
  (dřív i „teď“ z předpovědi), další kroky předpověď. Platí i pro text „panely X W“ pod animací.

## 6.498 / Pi 0.61 – 23. 12. 2026
- **Zásuvka 7 podle čísla** (Petr: „zásuvky jsou očíslované – Raspberry má hledat podle čísla“; zásuvka byla připojená a Raspberry ji
  hodinu nenašlo; „ano“). Pi 0.61: když zásuvka na známé adrese neodpovídá, přihlásí se ke všem zařízením v síti (nic nepřeskočí –
  dřív vynechalo adresy, které jeho tabulka přiřazovala jinému zařízení) a čte číslo; každých 5 s znovu, dokud ji nenajde a nezapne.
  Na známé adrese ověří číslo (může tam být jiné zařízení). Po 2 min bez zásuvky zpráva s důvodem (kolik adres, které nejdou přečíst
  a proč, jaká čísla našel). Raspberry se neaktualizuje, když běží nabíjení z generátoru.
- Hlídač ukládá celý text záznamů Raspberry (dřív 40 znaků – důvod „nenaskočila“ se vždy uřízl).

## 6.497 – 23. 12. 2026
- **Dobíjení do plna až do nabití** (Petr: „dobíjí se, dokud se dobíjí – trvá do nabití“; „v noci nezapojujeme solár“): plán (výpočet
  i odhad) solár doma nevezme až do Float – i večer, v noci a další dny. Dřív jen do dnešního západu → „zítra v 08:00 přepni na solár“
  uprostřed třídenního dobíjení. Test (na 6.496 selže). Situace bez dobíjení beze změny.
- Superstránka: dobíjení do plna jen jednou (Petr: „stačí mi to jednou“) – rada „dnes dobití … nech chatu na River“ se tam neukáže,
  když je stálý řádek s dnem a odhadem.

## 6.496 – 23. 12. 2026
- **Den dobíjení do plna je vidět** (Petr: „když bude zdravotní dobíjení baterie, bude to na superstránce napsané – a není“; „2, 3 ano“):
  superstránka má stálý řádek „🔋 Dobíjení solární baterie do plna – den X z ~N, do nabití · nech chatu na River“ (nesoutěží s radami);
  animace (teď i přehrávání plánu) ukáže u soláru „🔋 do plna“, dokud podle hlídače dobíjení běží (`wtl.fc` = stejná hranice jako
  zákaz soláru v plánu). Test.

## 6.495 – 23. 12. 2026
- **Plán a průběh počítají nabíjení stejně** (Petr: „udělej to“). Po 6.494 rada „pusť generátor v 11:18“ a zároveň
  „⚠ ani tak to nevydrží: dojde ČERV 03:20“ – hledání plánu nechalo generátor River dobíjet celé okno (do 22:00), průběh nabíjí jednou
  do plna. Teď i hledání: nabitá River (cíl, nejvýš 99 %) se znovu nedobíjí, výkon generátoru se dělí jen mezi nenabité.
  Mřížka 252 situací beze změny kroků. Test (na 6.494 selže).

## 6.494 – 23. 12. 2026
- **Nabíjení obou River kolem 20 %** (Petr: „ideální je spustit nabíjení na cca 21 % obou – nechat ŽLUTOU dojet na 21 %, pak generátor“;
  „až budou obě stejně, 20 % ± 5 %“; „ano“). Příčina dnešních rad „ČERV teď, za hodinu zpátky ŽLUT“: pravidlo 6.294 (nabíjet co
  nejpozději, 14:25) nutilo vybít obě k 5 % a vyrovnání River se hodnotilo dřív než počet přepnutí. Teď: nabíjení začne, až budou obě
  podle průběhu plánu ≤ 25 % (nastavení „Nabíjet obě od“ 20 %); rada „nabij obě do plna – pusť generátor v HH:MM, obě budou na ~20 %
  (nejpozději v HH:MM)“. Nejpozdější začátek (6.294) jen když to jinak nevyjde. Méně přepnutí má přednost před vyrovnáním.
- Mřížka: doma kroky beze změny (texty důvodů), pryč 1 změna (ČERV vydrží celou nepřítomnost, přepnutí až před spaním). Test.

## 6.493 – 23. 12. 2026
- **Zatopení v plánu podle křivky chladnutí** (Petr: „v plánu není, kdy je předpoklad zatopení“; „ano – a do plánu dej předpoklad,
  kdy se bude muset zatopit, podle křivky chladnutí“): hlídač dává kroky „zatop teď“, „zatop do HH:MM – podle křivky chladnutí bude
  v HH:MM v pokoji X °C“ a „po příjezdu zatop – bude ~X °C“ (`heat.steps`) do karty Plán (🔥) i animace. Animace už si „zatop“ a „po
  příjezdu zatop“ nepočítá sama z křivky (6.197 / 6.209 ve webu) – jedno místo. Test.

## 6.492 – 23. 12. 2026
- **Rozbor pravidel – zbytek** (Petr: „souhlas“): PRAVIDLA – „Jak plán rozhoduje – dva kroky“ (tvrdé podmínky, pak pořadí).
- **Varování „dojde“ z hlídače**: nese co a kdy (act „dojde“, to, ev); animace ho bere z toho, ne z textu (poslední bod
  „jedno místo“). Rady „zatop / hrnec“: ověřeno, že čas ukázání už dává hlídač (sh / at) – PRAVIDLA opraveno.
- Testy: žádný plán nevychází → „🚨 Plán nevychází – hrozí vybití“; výpadek Wi‑Fi (River offline, Raspberry posílá) ≠ „chata
  bez proudu“ (to až když mlčí i Raspberry).

## 6.491 – 23. 12. 2026
- **Rozbor pravidel – D a E** (Petr: „D, E schvaluji“): rada drží jen plán, který je mezi rovnocennými variantami (do 100 Wh
  z River od nejlepšího, tolerance, kterou plán už používá) – jinak „Rada drží: ne – o víc než 100 Wh horší“; nesplněná rada
  (6.75) nevyřadí zdroj, bez kterého žádný plán nevychází – plán se spočítá znovu bez vyřazení. Mřížka beze změny.

## 6.490 – 22. 12. 2026
- **Krok těsně před odjezdem / spaním patří k nim** (Petr: „v 23:57 přepni na ŽLUT – vyrovnání River“ 3 min před spaním; „ano“):
  krok méně než 30 min před odjezdem / spaním → „kdykoli do 00:00 (před spaním)“, upozornění 30 min předem. Test.

## 6.489 – 22. 12. 2026
- **„Kdykoli do odjezdu / spaní“** (Petr: „v 14:00 přepni“ přesně v čas odjezdu – „v poslední minutě nemám čas“; „ano“): každé
  přepnutí na začátek odjezdu / spaní = „kdykoli do 14:00 (před odjezdem) přepni na …“, upozornění 30 min předem.
- **Přepnutí dřív = splněno po ověření**: když chata jede ze zdroje dalšího kroku drženého plánu, zkusí se držený plán s přepnutím
  posunutým na teď – vyjde a je stejně bezpečný → „Rada drží: ano (přepnuto dřív – ověřeno)“, jinak se počítá znovu.
- **Rezerva River 15 % / 5 %**: plán s rezervou na spaní / odjezd pod 15 % (jen když lepší není) → upozornění „Rezerva River
  nestačí – jen ~X %“; nic nevychází (ani s nabitím) → „🚨 Plán nevychází – hrozí vybití, je potřeba zásah“.
- **Záloha a odhad podle tabulky hranic** (Petr: „záloha nesmí doporučit, co plán zakazuje“): 90 # a 70 # (`solar_start_pct`,
  `solar_den_od_pct`) z rozhodování pryč – záložní rady i odhad za plánem berou `sol_floor_pct` (odhad přepne na solár jen na ≥ 1 h).
  Nastavení „Přes den na solár od“ z aplikace odstraněno.
- PRAVIDLA: den dobití do Float, definice „bez slunce“, rezerva 15 / 5 %. Mřížka: doma jen texty a odhad dalšího rána (solár od
  hranice místo 70 #); pryč 43 změn v odhadu za plánem (solár od hranice místo 70 #).

## 6.488 – 22. 12. 2026 (Raspberry 0.60)
- **Zásuvka 7 podle čísla** (Petr: „zásuvky jsou očíslované, Raspberry má hledat podle čísla – vysvětlení neberu“): číslo je ve
  jménu zásuvky a Raspberry ho přečte až po přihlášení na adresu. 22. 12. byla zásuvka 7 na .116, router ji hlásil jen jako
  „P110“ a Raspberry se tam nepřihlásilo (0.59 by ji také nenašlo – hledalo jen jméno „(7)“). Teď se přihlásí i na adresy, které
  router hlásí jako Tapo bez čísla, a přečte číslo; adresu s jinou zásuvkou si v tom běhu zapamatuje a znovu nezkouší.

## 6.487 – 22. 12. 2026 (Raspberry 0.59)
- **Rada drží** (Petr: „jak je možné, že dostanu v jednu chvíli dvě různé rady? Každý den řeším x nesmyslných rad“; „ano,
  udělej vše“): plán z minulého běhu platí, dokud se nezmění kalendář / poloha / spaní, nabíjení nebo zdroj (jinak, než plán čekal),
  nebo dokud by nevyšel či byl méně bezpečný. Okamžiky přepnutí z drženého plánu zůstávají hranicemi úseků. Log „Rada drží: …“
  s důvodem (např. „držený plán nevychází: solár 12:13 – solár pod hranici 50 #“).
- **Příčina dnešních dvou rad**: ve 12:53 „ve 14:00 přepni na ČERV“, ve 13:03 „přepni teď“ – pravidlo „každý zdroj aspoň 1 h“
  (5.218) bralo 57 min solárem do odjezdu jako „přepnutí na méně než hodinu“. Zůstat na současném zdroji už přepnutí není.
  Reprodukováno v testu (`a_rada_drzi`).
- **Zásuvka 7 (Pi 0.59)** (Petr: „nesepnula po 30 s, musel jsem ručně“; Raspberry se nepokusilo, kontrola Wi‑Fi ji viděla):
  když na známé adrese neodpovídá, zkusí adresu z kontroly Wi‑Fi; po 2 min bez ní zpráva, kterou adresu zkoušelo.
- Mřížka 144 + 108 situací: beze změny.

## 6.486 – 22. 12. 2026
- **Odběr malé River z poklesu %** (Petr: „pokles malého River je divný… nabíjím ho každé ~4 dny“; „ano, přepni“): plán bere
  medián denního poklesu % ve dnech bez nabíjení (14 dní) místo naměřeného výstupu (~14 Wh ≈ 6 % za den, skutečnost ~20 %).
  Méně než 3 takové dny → zatím výstup. Výpis v logu „obvykle ~… Wh za den z poklesu % (… dní: …)“.

## 6.485 – 22. 12. 2026
- **Spotřeba / z River: grafy malé River** (Petr: „chybí graf malého – stačí % nabití; když ho zapojím na 220 V, změří to
  zásuvka 6 – druhý graf, teď v něm data nebudou“): „Malá River – kolik má v baterii“ (%) a „výstup 220 V (zásuvka 6)“
  (prázdný s vysvětlením, dokud není zapojená).
- **Wi‑Fi bez duplicit** (Petr: „spousta duplicit, některé způsobuje opakovač; připrav to na přesun z opakovače na hlavní“):
  `wd_dedupe` – stejná skutečná MAC pod víc klíči a záznam „jen adresa přes opakovač“ na adrese známého zařízení se sloučí;
  „přibude při nabíjení“ jen jednou a ne zařízení, které už v síti je (dřív „(7) Nabíjení, Generátor“ 2×).

## 6.484 – 22. 12. 2026
- Doplnění 6.483: limit routeru z nastavení i ve výpisu a v upozornění „router X z 35 + přibude …“ (zůstalo tam napevno 10).

## 6.483 – 22. 12. 2026
- **Limit hlavního routeru 35 jako nastavení** (Petr: „limit hlavního routeru je dle výrobce 35 – nastav“): `router_limit`
  (nastavení → Flip / síť). Kontrola „vejde se na Wi‑Fi při nabíjení“, karta Síť, graf a upozornění „router je plný“. Dřív napevno 10.
- **Jiný odběr z generátoru jako Raspberry** (Petr: „ano – a řídit to má Raspberry, ne hlídač“): výkon River řídí Raspberry,
  hlídač jen jako záloha. Hlídač teď počítá jiný odběr stejně (generátor − co berou River); dřív ho neodečítal, když byla malá
  online (21. 12.: Raspberry 730 W, hlídač by dal 830 W → generátor ~1790 W).
- **Důvod rady srozumitelně** (Petr: „na ŽLUT by plán nevyšel (něco by došlo / solár pod hranicí)“ – nesrozumitelné): úsek teď,
  kdy plán podle 5.217 jede ze soláru, protože panely vyrábějí → „panely vyrábějí a solár vydrží – výroba jde rovnou do spotřeby,
  River zůstanou na později“; jinak konkrétně „solár by klesl pod hranici“ / „ŽLUT by nevydržela“. Mřížka: kroky beze změny, jen texty.

## 6.482 – 22. 12. 2026
- **Solár pryč a před odjezdem jen když panely vyrábějí** (Petr: „v 6 až 9 h solár nemá žádné slunce – nepřepojil se solární
  panel, ale čistá baterie, a to je proti pravidlům, nebo aspoň zdravému rozumu“; „souhlasím“). 22. 12. v 05:30 plán radil
  „přepni na solár teď“ (pryč 06:00–11:00, baterie 47 #), protože hranice pryč 25 # a „poslední hodina před odjezdem“ platily i bez
  výroby. Teď bez výroby platí i pryč totéž co doma (šetrná 50 #, bez slunce plná − zítřejší přebytek). Hlavní plán, odhad za
  plánem, plán nepřítomnosti (`sol_run_ok`) i výhled dne „do návratu“. Solár jako záloha, když River nevydrží, zůstává.
- Mřížka 144 situací doma: beze změny; 108 situací pryč: 25 rozdílů – vždy River místo baterie bez výroby.

## 6.481 – 22. 12. 2026 (Raspberry 0.58)
- **Nezapojená River se nepočítá, ani když zbyla sama** (Petr: „River byly plné“ – 21. 12. 21:15–21:23 zbyla jen malá, k generátoru
  nezapojená, hlídač každou minutu „River nabíjejí jen na ~200 W“ a generátor jel dál na ~145 W). River, která při běžícím generátoru
  přes 2 min nic nebere, nemá podíl ani poplach; plné + nezapojené = nabíjení skončilo („vypni generátor“). Hlídač i Raspberry 0.58.
- **Malá River s generátorem jen když ji plán potřebuje** (Petr: „má 77 % a vydrží ještě 2 dny – proč nabíjet teď?“; „ano“): „vždy
  všechny“ pro malou zrušeno. Nabíjí se s velkými, jen když by bez nabíjení v průběhu plánu klesla pod 10 % (`data.sm_need`).
- **„Omez spotřebu“ u slábnoucí baterie jen když podle plánu solár nevydrží** (Petr: přepnul na solár podle rady a dlaždice hned
  blikala „omez spotřebu“). `bat_advice` podle výhledu soláru; stav „Baterie slábne“ a kritické stavy beze změny.
- Mřížka 144 situací: plán beze změny.

## 6.480 – 21. 12. 2026
- **Přítomnost: poloha, jinak kalendář – jedno pravidlo** (Petr: „přepni na solár teď – jsem pryč a systém to má vědět, už se
  nevyrábí“; „animace ale říká, že nejsem doma“; „chci, aby byla poloha určená – pokud není, platí kalendář; myslím, že to jde
  jednoduše“; „b“). Telefon neohlásil odjezd (Android geofence) → hlídač podle 6.353 posouval odjezd o 10 min (až 12 h) a radil
  „přepni teď“, zatímco animace (vlastní pravidlo 6.160 – příjezd platí 12 h) ukazovala pryč. Teď: poloha z telefonu mladší 25 min
  rozhoduje, jinak kalendář (`geo_known`, `geo_apply`). Zrušeno: posouvání odjezdu (6.353), příjezd platí 7 dní (6.355) / 12 h
  (6.102, 6.160, rozvrh světel), `geo_away` (6.346). Plán, zdání přítomnosti, rozvrh světel pro Raspberry, kamery i aplikace
  (`data.presence`) berou totéž. Test `a_poloha_jinak_kalendar`.
- **Chata poloha 1.4** (telefon): každých 15 min zjistí aktuální polohu (úsporně – Wi‑Fi a vysílače, GPS jen když to jinak nejde)
  a do hlášení přidá „v okruhu 1/0“. Sestavení v Android Studiu (zip). Do instalace nové verze platí poloha jen z událostí příjezd /
  odjezd (25 min), jinak kalendář.
- Důvod rady „nejníž ~100 % místo ~13 %“ opraven: když na spaní / odjezd River nejede → „ať na spaní / odjezd jede chata ze soláru –
  jinak by River klesla až na ~13 %“.

## 6.479 – 21. 12. 2026
- **Rozdělení výkonu generátoru z jednoho místa** (Petr: „má se to rozdělovat tak, aby bylo nabíjení co nejhospodárnější – platí
  i pro malou River“; „ano“). Byly tři výpočty: Raspberry, záloha v hlídači (řádek po řádku kopie) a zjednodušený model v plánu
  (`gen_rates`, bez minima a zaokrouhlení). Teď jediná funkce `rozdel_vykon` v kódu Raspberry (Raspberry 0.57); hlídač si ji
  načte z pi/chata_pi.py (jen tu funkci). Ověřeno: Raspberry počítá stejně jako dřív (0 rozdílů z 20 000 náhodných případů),
  plán se v 144 situacích nezměnil. 20. 12. rozdíl 800 vs. 830 W byl ze vstupů (Raspberry čerstvá data, hlídač až 10 min stará),
  ne z pravidla. Test `d_rozdeleni_vykonu_jedno_misto`.

## 6.478 – 21. 12. 2026
- **Výhled: „pod 50 # od 16:08 (po skončení výroby)“** (Petr: „jasně, ať to odpovídá realitě“). Baterie měla 49 # a výhled psal
  „na 50 # v 16:08“ – do konce výroby platí 35 #, pak hranice 50 # a baterie už pod ní je. Hlídač pozná, že se hranice zvedla
  (`day_fc.t50_pod`), aplikace napíše „pod 50 # od … (po skončení výroby)“.

## 6.477 – 21. 12. 2026
- **Výhled solární baterie z jednoho místa** (Petr: „ano – ať dál radí, včetně řádku na superstránce, pokud je to aktuální“).
  Aplikace si dřív sama skládala odpověď „přepnout na solár?“ (z úseků plánu – mohla se lišit od rady řetězu, a bez plánu podle
  vlastního pravidla), sama porovnávala plán s výhledem (červený rámeček – `planCovers`) a sama určovala barvu výhledu
  (`batOutlook`). Teď hlídač `sol_outlook` → `data.sol_out` {q, c, covered, lvl, night}: odpověď z jeho rad (teď / v HH:MM /
  kdykoli do / ne – šetříme / dobíjení do plna / ne – plán jede z River; bez plánu záloha v hlídači). Aplikace ukáže na dlaždici,
  ve výhledu, v řádku „do rána“ a nově i na superstránce v dlaždici „Na noc“, když chata jede ze soláru. Test `a_vyhled_solaru_z_hlidace`.

## 6.476 – 21. 12. 2026
- **Solár doma při výrobě až na 35 #** (Petr: „proč teď přepnout na ŽLUT? odjíždím za hodinu, máme 52 #, celé dopoledne jedeme
  zadarmo … kdykoli to jde, máme solár využívat (při výrobě)“; „co kdybychom doma dali limit třeba 35 % – kompromis“; „posouváme
  tu hranici, abychom šetřili výrobu, už benzínu – všechno nasaď“). Jedna funkce `sol_floor_pct`: pryč 25 #, doma když panely
  vyrábějí 35 # (nové nastavení „Hranice doma při výrobě“), doma bez výroby 50 #. Používá ji hledání plánu, výpis „celý plán ze
  soláru“, okamžik dojetí soláru na hranici, odhad za plánem, výhled dne („na 35 / 50 #“) a upozornění River (solár jako náhrada).
  21. 12. 13:53 (52 #, ~30 W, odjezd za 67 min) plán radil ŽLUT na hodinu a v 15:00 zpět solár; teď solár. Porovnání 144 situací:
  14 změn, vše dopoledne doma při slabé výrobě (solár déle) nebo jen delší konec plánu. Test `c_solar_doma_pri_vyrobe_35`.

## 6.475 – 21. 12. 2026
- **Stav solární baterie podle napětí z jednoho místa** (Petr: „ano“). Dřív čtyři místa – upozornění hlídače (s „drží do“
  a s ohledem na chatu na River), aplikace (stav baterie, hlavní stránka, dlaždice, přehled) a hodinky bez „drží do“ a s vlastními
  radami (např. „přepni na River“, i když chata už jela z River). Teď `bat_state` v hlídači → `data.bat` {lvl, t, a, v}:
  upozornění `bat_low`, souhrn „pod 12,2 V“, hodinky i aplikace berou totéž. Při starých datech regulátoru se stav nepošle.
  Barvy starých hodnot a předpovědí v grafech zůstávají podle hranic z nastavení. Test `a_stav_baterie_z_hlidace`.

## 6.474 – 21. 12. 2026
- **Dlaždice River – barva, „do rána“ a rada jen od hlídače** (Petr: „všechna rozhodování mají jít z jednoho místa, pokud to
  neohrožuje bezpečnost nebo možnost informaci předat“; barvy „sedí“). Hlídač počítá stav napájecí River (`rv_lvl`):
  🔴 běží varování „River dojde“ / bez proudu, 🟠 ≤ 15 % nebo do rána nevydrží, 🟢 jinak; „vydrží do rána“ (`ok_m`) a barvu
  každé River v seznamu. Aplikace zrušila: vlastní radu „Přepoj chatu na druhou River a tuhle nabij“ (≤ 15 %, červeně),
  vlastní dopočet „do rána“, když ho hlídač nespočítal, zimní radu „Vyměň / nabij River“ a vlastní práh 15 % v seznamu River.
  Šest míst (dlaždice, seznam River, přehled, animace, karta spaní, detail River) bere totéž. Test `a_dlazdice_river_z_hlidace`.

## 6.473 – 21. 12. 2026
- **Upozornění na River: 15 % jen informace, varování 30 min před vybitím** (Petr: „když to dochází, hrozí průšvih – na 15 % info
  a 30 min už varování“; „ano“ – varování ne, když plán už radí přepnout). ≤ 15 %: jedna tichá zpráva (prio 2) s výdrží. Varování
  (stupeň 2, opakuje se) až 30 min před tím, než River dojde podle výdrže hlídače (`river_sup`), a jen když řetěz kroků plánu do té
  doby nepřepíná jinam; bez výdrže záloha ≤ 5 %. Dřívější stupeň „≤ 5 % – za chvíli dojde proud“ zrušen. „Chata je bez proudu“ beze
  změny. Testy `u_river_stupne` (přepsán), `u_river_varovani_ne_kdyz_plan_radi`.

## 6.472 – 21. 12. 2026
- **Zrušena výjimka „večer část, příště obě“ (6.464)** (Petr: „co se vyrovnává? vždyť mají a) stejně, b) ještě se nabíjet může,
  tak proč ne do plna?“ – „dobře“). „Další nabíjení“, které vyrovnávala, existovalo jen kvůli tomu, že se večer nenabilo do plna
  (generátor dvakrát místo jednou); rozdíl River řeší plán přepínáním. Navíc se překlápěla (11:23 ano, 11:43 ne). Když generátor
  běží, nabíjí se do plna v jednom běhu. Test `d_vecer_cast_rano_dobiti` nahrazen `d_do_plna_v_jednom_behu`.

## 6.471 – 21. 12. 2026
- **Upozornění na rady s vlastním textem: 30 min před termínem a jen jednou** (Petr: „Co to je???? … já tohle nechci dopředu!“).
  „⛽ Vypni generátor“ (termín 21:40) chodilo od rána při každém běhu (každých 10 min). Rady s vlastním textem upozornění
  (10 míst) obcházely pravidlo 6.383 – posílaly se hned a pokaždé. Teď stejné pravidlo jako ostatní: 30 min před termínem,
  bez termínu hned, jednou, dokud rada trvá (`nt_sent`). Test `u_upozorneni_30_min_a_jednou`.

## 6.470 – 21. 12. 2026
- **Rovnocenné varianty → solár** (Petr: v 9:43 přišlo „přepni na ŽLUT teď“, 10 min po splněné radě „přepni na solár“; „když jsou
  varianty rovnocenné, je lepší jet ze soláru – omezíme ztráty ukládáním; i když spotřeba je o něco větší než výroba“; „jen když
  vyrábějí – pokud ne, mizí důvod“). Plán dřív porovnával výrobu rovnou do spotřeby po 0,5 Ah (~6 Wh) a Wh z River zaokrouhleně –
  i ~3 Wh rozdílu přeskočily hranici zaokrouhlení a plán se otočil. Teď výběr po stupních s tolerancí (`_pick_`): bezpečnost →
  výroba rovnou do spotřeby → Wh z River (rozdíl pod 50 Wh = rovnocenné) → při rovnosti solár teď, když panely vyrábějí →
  vyrovnání, přepínání. Porovnání 144 situací: rozhodnutí stejná, jinak jen důvody v textu; dnešní případ opraven.
  Test `c_rovnocenne_varianty_solar`.
- Důvod rady u výroby panelů říká, o kolik Wh / že jsou varianty rovnocenné (dřív „solár jede, když panely vyrábějí“ i pro
  přepnutí ze soláru).
- **Animace ▶: víc rad ve stejné chvíli** (Petr: „čas se zastaví na svůj násobek a ukážou se obě rady – nedojde k posunu“) – dřív
  se další rada odsunula na další volnou chvíli doma, i o hodiny (např. „⛽ 12:50 nabij“ až ve 23:10).

## 6.469 – 21. 12. 2026
- **Animace ▶ (přehrání plánu) převezme kroky „přepni“ z řetězu kroků hlídače** (Petr: „animaci udělej“). Dřív si je
  `planFrames` skládala sama z průběhu plánu (vlastní texty „před spaním / před odjezdem / kdykoli do“). Teď hlídač ke každému
  kroku řetězu uloží text rady (`wplan.chain[].txt`) a animace ho ukáže ve stejném čase. Hodinky: bublina ukazuje rady hlídače
  (už jen z řetězu) – přehrávání ▶ na hodinkách není. Test v `r_rady_prepnuti_jedno_misto`.

## 6.468 – 20. 12. 2026
- **Rady na přepnutí z plánu jen z jednoho místa – řetěz kroků** (Petr: „ano“; dřív 7 míst, stejná rada chodila dvakrát s jiným
  textem). Z `window_plan` zrušeny rady „přepni teď“, „před spaním / odjezdem přepni“, přepnutí z odhadu průběhu, „mělo být
  před spaním“ a „přepni při 15 %“. Do řetězu (`plan_card`) přeneseno: „kdykoli do HH:MM“ (6.274) a „mělo být před spaním“ (6.194).
  V `window_plan` zbylo jen bezpečnostní varování „kdykoli do … – Y dojde“, když River dojde během spaní / odjezdu a plán to neřeší.
- **River → River v čase podle plánu (do 5 %)**, upozornění 30 min předem (Petr: „při 5 % stačí, aby naběhla lednice … info
  s předstihem; 30 min, nebudeme dávat víc pravidel“). Rada „při 15 %“ zrušena (i výjimka „dřívější termín až 6 h“ v řetězu).
- **Pravidlo 6.68 („nepřepínat, když vydrží“) zrušeno** (Petr: vyrovnání ano; „když je reálná možnost nabít, nabije se“) –
  i ve zprávě 70 min před odjezdem (`dep_confirm`), která měla vlastní kopii.
- Důvod „rezerva“ (6.466) opraven: porovnává nejnižší stav River během spaní / odjezdu (dřív stav na konci plánu → „~12 % místo
  ~43 %“). Důvod u soláru blokovaného pravidlem: „šetříme solár na …“ / „dnes dobití do plna“ místo „nevyšel by“.
- Testy: `r_rady_prepnuti_jedno_misto` (4 situace: každý krok řetězu = právě jedna rada), `r_duvod_rezervy_cisla`,
  `r_kdykoli_do_spani`, `r_melo_byt_pred_spanim`; simulace v testech spouští i řetěz kroků.

## 6.467 – 20. 12. 2026
- **Plán počítá s nabíjením, které už běží** (Petr: „přepoj na ČERV – chata bere ze ŽLUT, obě se nabíjejí, rozdílné nabíjení
  ještě zdůrazním – proč se to radí?“; „B – ano“). Hledání plánu dřív s běžícím nabíjením z generátoru nepočítalo (průběh na 24 h
  ano – 6.430) → 20. 12. 20:23 plán „bez nabíjení“ radil přepnout na ČERV. Teď stejné pravidlo jako průběh: všechny velké River
  pod 95 % do plna od teď. Stejná situace teď: chata zůstává na ŽLUT, žádné přepnutí. Test `d_plan_pocita_s_bezicim_nabijenim`;
  test důvodu rady (6.466) přepsán na situaci bez nabíjení.

## 6.466 – 20. 12. 2026
- **Zahřátí motoru před zátěží** (Petr: „studený motor houpe, někdy zhasne – připojit zátěž se zpožděním, třeba 30 s; teprve pak
  odpočet do plné zátěže; čas měnit na stránce nabíjení“). Nové nastavení `gen_zahrati_s` (výchozí 30 s) – stránka Generátor
  (⚙ u karty i v textu postupu). Raspberry 0.56 bere hodnotu z rozvrhu od hlídače (dřív pevně 15 s). Záloha hlídače (motor běží
  bez zátěže) zapne zásuvku 7 až po stejné době – dřív zapínala hned při prvním zjištění. Jedno místo: `gen_warm_s`. Test `d_zahrati_motoru`.
- **Rada na přepnutí říká skutečný důvod z výpočtu plánu** (Petr: „přepoj na ČERV – proč se to radí?“, rada říkala jen „plán s tím
  počítá“). Plán u každé změny zdroje porovná vybraný plán s nejlepším plánem bez toho přepnutí a zapíše, v čem je lepší (rezerva
  na spaní / odjezd, solár z panelů, méně Wh z River, vyrovnání, méně přepínání). Rozhodnutí plánu se nemění. Test `r_rada_rika_duvod_z_vypoctu`.
- PRAVIDLA.md: výjimky z „rozhoduje jen hlídač“ (Petr 20. 12.: tlačítko, záloha při výpadku, rychlé řízení v Raspberry).
- Zjištěno (neopraveno, návrh Petrovi): hledání plánu nepočítá s nabíjením z generátoru, které už běží (20. 12. 20:23 obě River
  nabíjené, plán bez nabíjení → „přepni na ČERV“).

## 6.465 – 20. 12. 2026
- **„Topí se“ – jedno pravidlo na jednom místě** (Petr: rada „zatop“ a zároveň kouř z komína – „to nedává smysl“; zvolil „1b“).
  Dřív hlídač bral „topí se“ = teplota neklesá, aplikace pro kouř vlastní pravidlo 6.190 → 20. 12. v 18:33 (22,0 °C, venku 3,8 °C,
  −0,2 °C/h) kouř šel a zároveň rada „zatop do 18:43“. Teď počítá jen hlídač (`topi_se`, pravidlo 6.190) → `data.heat.topi`;
  z něj stav topení (rada „zatop“), hrnec, kouř v animaci i text na stránce teploty. Test `g_topi_se_jedno_pravidlo`.
- **„Dřívější rada už neplatí“ jen při změně akce** (Petr: „přepni na ŽLUT teď“ + „přepni na ŽLUT už neplatí“ = blbost; „pokud se změní
  čas, přijde nové info, že se změnil čas – ohlásí změnu času, nikoli akce“). `adv_supersede` porovnává akci a cíl, ne text:
  jiná akce → „už neplatí“, jen jiný čas → „Změnil se čas (dřív …)“, jen jiný text → nic. Testy `r_uz_neplati_jen_pri_zmene_akce`,
  `r_zmena_casu_se_ohlasi`.

## 6.424 – 17. 12. 2026

- Plán: pravidlo „zdroj aspoň 1 h“ se už nepočítá od začátku plánu pro první úsek, který jen pokračuje v tom, z čeho chata už jede. Ráno 17. 12. (06:03–06:23) zbývalo do odjezdu míň než hodina, varianta „ČERV → solár při odjezdu“ se proto vyřadila a plán zvolil ŽLUT; rada „před odjezdem přepni na ŽLUT“ pak po hlášení odjezdu zase přešla na solár. Příčina odvozena z kódu a z logu (solár celý plán vycházel: 47 # → nejníž 40 #), v provozu se ověří při příštím odjezdu.

## 6.464 – 20. 12. 2026

- **Výkon generátoru v plánu** (Petr 20. 12.: „když plán počítá, že to vyjde do 22 h, a já uberu výkon nebo zapojím malou River, nevyjde to“): jedno místo `gen_rates` – strop podle paliva − rezerva − jiný spotřebič (aplikace) − malá River, River ≤ 870 W, dělení podle toho, kolik chybí. Platí pro hledání plánu, odhad, časy „začni nejpozději“ i plán nepřítomnosti.
- **Malá River v plánu**: když není plná, nabíjí se s velkými a rada to řekne („nabij ČERV a ŽLUT a malou (40 %)“); když by v průběhu plánu klesla pod 10 % a nabíjení není v plánu, rada „nabij malou River – světla dojdou ~…“.
- **Večer část, příště obě najednou**: jen když se tím River vyrovnají a žádná neklesne pod 20 % (rezerva pro tuhle variantu); „příště“ podle kalendáře (doma a vzhůru v okně generátoru). Rada a upozornění „⛽ v HH:MM vypni generátor – … (důvod)“. Zatím v odhadu plánu (nabíjení mimo právě běžící okno), ne v nabíjení, které plán radí v okně.
- Testy: 38.

## 6.463 – 20. 12. 2026

- „Chata je bez proudu“ u vybité River (offline s ≤ 5 %): „z chaty nic nechodí“ = Raspberry není připojené k prostředníkovi (dřív podle měniče, který při jízdě z River mlčí vždy). Solár: jako poslední záloha (Raspberry odpojené a baterie byla u alarmu) – ochrana před vybitím (upozornění 30 min předem, pod alarmem ~20 # / 12,0 V) platí dál (Petr 20. 12.).

## 6.462 – 20. 12. 2026

- Předpověď vybití (Petr 20. 12., schváleno 30 min předem): podle úbytku PRÁVĚ zapojeného zdroje – River dojde na rezervu (výdrž), solár na alarm (Výhled dne) – za ≤ 30 min přijde upozornění „⏳ River … dojde ~HH:MM – přepoj / nabij“ (i v aplikaci). Nabíjená River ne. Test.

## 6.461 – 20. 12. 2026

- „Z chaty nechodí data“ = Raspberry není připojené k prostředníkovi (stav z běhu hlídače) – nic víc (Petr 20. 12.: „regulátor do toho vůbec necpi, často se odpojuje; prostě pokud není připojen k prostředníkovi a hotovo“). Zrušeno čekání 20 min i údaje měniče / hlášení / regulátoru.

## 6.460 – 20. 12. 2026

- Planá upozornění „Z chaty nechodí data“ (Petr 20. 12. 15:3x, 16:03 – na chatě vše fungovalo): hlídač bral čas posledního údaje měniče, který se neobnovuje s každým hlášením Raspberry (hlášení 16:00, měnič 15:42). Teď je spojení s chatou nejnovější z: hlášení Raspberry, měnič, měření regulátoru (cloud přes Wi‑Fi chaty); a když je Raspberry právě připojené k prostředníkovi, chata žije. Upozornění přijde 20 min po posledním z nich.
- Upozornění „z chaty nechodí data / bez proudu“ je i v radách aplikace (dřív jen zpráva v telefonu).
- Testy: 35.

## 6.459 – 20. 12. 2026

- Rada „nabij ČERV a ŽLUT – nejpozději ve 21:10“ při ČERV 7 % (Petr: do 22:00 se nestihne dobít, River se mají nabíjet do plna): nejpozdější začátek se hledal tak, aby River byly stejně nabité na konci dne – a zbytek „dobilo“ zítřejší ranní nabíjení. Teď se porovnává konec TOHO nabíjení (do konce okna generátoru): pozdější začátek jen když se stihne totéž co při začátku hned. Test: ČERV 7 %, ŽLUT 62 %, návrat 20:00 → dřív „nejpozději 21:40“ (ČERV do 22:00 jen 35 %), teď „20:10“ (ČERV ~92 %+). Pravidlo zapsáno do PRAVIDLA.md (D).

## 6.458 – 20. 12. 2026

- Prošel jsem rady mimo plán (Petr 20. 12.): skoro všechny staré rady o přepnutí už jsou jen záloha (mlčí, když plán běží – 6.298). Výjimka byla pojistka „dnes dobití – přepni chatu na River“ s upozorněním – radila totéž co plán (dvě rady, dvě zprávy). Teď jen jako záloha.
- PRAVIDLA.md: **Katalog rad** – u každé rady odkud je (plán / info / technická / záloha) a co řeší.
- Testy: 32 pravidel.

## 6.457 – 20. 12. 2026

- Hlavní animace: šipka baterie → chata ukazuje „chata 65 W · z baterie 80 W“ (Petr: animace 80 W a spotřeba 65 W ve stejnou chvíli – 80 W je odběr z baterie včetně ztrát a klidového odběru měniče, 65 W spotřeba chaty za měničem).
- Rada „zpátky na River … při 50 #“ a upozornění na 50 # zrušeny – odporovaly plánu (pryč smí solár až na 25 #). Přepnutí ze soláru zpátky na River řekne jen plán; pod alarmem dál hlídá bezpečnostní upozornění.
- „Chata je bez proudu“ = nenapájí ji nic: i když jela ze soláru a solární baterie byla naposledy u alarmu, a z chaty nechodí data přes 20 min (dřív jen vybitá River).
- Testy: 31 pravidel (na 6.456 čtyři nové selžou).

## 6.456 – 20. 12. 2026

- **Planý poplach „Chata je bez proudu“** (Petr 20. 12. 12:03 a 12:23, chata jela hodiny ze soláru): „River, ze které chata naposledy jela“ zůstala ČERV ze včerejška → vybitá offline ČERV + chvíle bez dat = „bez proudu“. Teď se zapomene, jakmile chata jede ze soláru (jiná River ji přepíše). Test z dnešní situace (na 6.455 selže).
- **Z chaty nechodí data přes 20 min** → hned upozornění „📡 Z chaty nechodí data od … – zkontroluj zásuvku 5 (router + Raspberry) a proud“ (dřív až regulátor po 60 min). „Bez proudu“ jen když chata jela z vybité River.
- **Zásuvka 5 (router + Raspberry) se už nikdy neřídí**: hlídač Raspberry řízení „nabíjení routeru“ neposílá. Router TL‑MR100 nemá baterii; po restartu Raspberry nemusí hned poznat, který router běží, a řízení pro starý router s baterií mohlo zásuvku vypnout (sebe i Wi‑Fi). Že se to dnes stalo právě takhle, záznamy neprokazují – Raspberry by o vypnutí nestihlo podat zprávu.

## 6.455 – 20. 12. 2026

- **Testy pravidel** (Petr: „udělej to pro všechna pravidla a každé otestuj“): `tests/test_pravidla.py` – 25 pravidel (volba zdroje, šetrná hranice, noc, pryč, den dobití, poslední hodina před odjezdem, vyrovnání River, bezpečnost přes noc, generátor 6–22 a obě River, dobití do plna, upozornění River a „bez proudu“, rady – sled / rozpor / sloučení / formulace / důvod vyrovnání, noční klid, verze, jméno zařízení, průměr místo špičky). Na kódu 6.449 jich 6 selže (chyby opravené v 6.450–6.454) – testy je chytí.
- Nová verze jen když testy projdou (`tools/bump.py`), na GitHubu workflow „Testy pravidel“ po každém nahrání.
- Test našel chybu: v den dobití do plna plán ráno přesto dal solár – pravidlo „dokud solár stačí, jede solár“ (5.217) přebilo zákaz. Opraveno: zákaz (`sol_blk`) má přednost.

## 6.454 – 20. 12. 2026

- Rozpor mezi radami k přepnutí jen u přepnutí na jiný zdroj ve stejnou dobu (do 30 min; bez času = teď). „v 14:23 přepni na ŽLUT“ a „před odjezdem (do 17:00) přepni na solár“ jsou sled kroků, ne rozpor (dřív se první potlačila).

## 6.453 – 20. 12. 2026

- Řetěz plánu: rada na přepnutí se nevynechá kvůli jiné radě na stejný zdroj o několik hodin později („v 14:18 přepni na ŽLUT“ chyběla kvůli „v 20:50 přepni na ŽLUT“) – shoda jen v okně ±30 min.

## 6.452 – 20. 12. 2026

- Proč dnes plán nedal solár (Petr 20. 12. 9:25): dvě chyby v hledání plánu:
  - plán přepíná jen na hranicích úseků a úsek 09:23–16:01 byl na solár celý moc dlouhý (šetrnou hranici 50 # by podlezl ve 14:13) → solár vůbec. Teď se přidá okamžik, kdy solár (od teď) dojde na šetrnou hranici – solár jede do té doby, pak River.
  - pořadí variant: „vyrovnání River“ (nejvyšší stav River co nejnižší) mělo přednost před tím, kolik se bere z River – v toleranci 100 Wh tak vybíralo River místo soláru. Teď má přednost méně Wh z River (po 50 Wh), vyrovnání jen mezi variantami se stejným odběrem z River.
  - Test dnešního rána (solár 69 #, ČERV 17 %, ŽLUT 65 %, pryč 17–20): dřív ŽLUT hned, teď solár do 13:43, pak ŽLUT. Slunečný den: solár i večer do 22:00 (méně z River). Zataženo / den dobití / vyrovnání beze změny.

## 6.451 – 20. 12. 2026

- Přepnutí River → River kvůli vyrovnání před nabíjením má v radě i v kartě Plán důvod: „v 17:20 přepni na River ŽLUT – vyrovnání River před nabíjením ve 20:00 (pak ČERV ~18 %, ŽLUT ~14 % – generátor nabíjí obě najednou)“. Jedno místo `bal_why` (z průběhu plánu): jen když River, ze které se přepíná, není u rezervy a při nabíjení mají obě podobně (do 15 %). Obecné „obě River vybité k nabíjení podobně“ u každého přepnutí zrušeno.

## 6.450 – 19. 12. 2026

- Vyrovnání River před nabíjením (Petr: „když jsem doma, ať se přepojuje z jedné River na druhou tak, aby v okamžiku nabíjení měly cca stejně“):
  - plán porovnává River v okamžiku **začátku nabíjení** (dřív na konci plánu – po nabití mají obě ~100 %, takže při plánovaném nabíjení vyrovnání nepůsobilo);
  - plán smí přepnout i uprostřed dlouhého úseku: přidají se možné okamžiky přepnutí – kdy plnější River klesne na úroveň druhé (od teď a od západu) a 3 hodiny po nich. Využije je, jen když vyjdou lépe (bezpečnost a solár mají přednost).
  - Test: ČERV 60 %, ŽLUT 32 %, nabíjení ve 20:00 → dřív při začátku nabíjení 41 / 18 %, teď 32 / 27 %. Ostatní scénáře (zataženo, slunečno, den dobití) beze změny.

## 6.449 – 19. 12. 2026

- Jen do záznamu: údaje generátoru z posledního běhu, které mohou být servis (olej, motohodiny, údržba) – zjištění, zda je EcoFlow posílá.

## 6.448 – 19. 12. 2026

- Přepnutí v čase začátku spaní: „před spaním (00:00) přepni …“ místo „zítra v 00:00 přepni …“.

## 6.447 – 19. 12. 2026

- Rady a karta Plán: přepnutí, které plán chce v určitý čas, se píše „v 16:00 přepni …“ / „zítra v 09:50 přepni …“ (dřív „do zítra 09:50“ – nesrozumitelné: nejpozději? od teď?). „do …“ zůstává jen u termínu, do kdy se musí přepnout (před spaním / odjezdem, s vysvětlením v kartě).

## 6.446 – 19. 12. 2026

- Superstránka: „Později: …“ jen tehdy, když teď žádná rada není (pak je to ta nejbližší) – dřív se ukazovalo i „Do zítra 09:50 přepni na solár“ vedle „Zatop do 13:03“. Na superstránce bez „– odhad podle plánu“ / „– podle plánu“.

## 6.445 – 19. 12. 2026

- Karta Plán: když se River během úseku nabíjí z generátoru, je to v řádku vidět – „River ŽLUT 74 % → 46 % v 19:50 · ⛽ nabití → 89 % · při odpojení 22:00“ (dřív jen „74 % → 89 %“ a nebylo jasné proč).

## 6.444 – 19. 12. 2026

- Karta Plán: „Teď jede chata ze soláru“ (místo „z solár“).

## 6.443 – 19. 12. 2026

- Karta Plán (24 h): pod každým přepnutím úsek zdroje přehledně – „River ŽLUT **73 % → 40 %** · při odpojení 22:00 · nejníž … v …“ (stav na začátku a při odpojení podle plánu; u soláru i hranice). Čísla navíc z textu řádku pryč (6.442 bylo nepřehledné).
- Superstránka nahoře: všechny naléhavé rady (akutní / hrozí problém) a z ostatních jen jedna – ta nejbližší.

## 6.442 – 19. 12. 2026

- Karta Plán (24 h, jen text, animace beze změny): u každého přepnutí stav obou zdrojů v okamžiku přepnutí podle plánu, např. „Do 16:01 přepni na River ŽLUT · solár 81 # → River ŽLUT 73 %“, a u „Teď jede chata z …“ současný stav. Čísla jsou z téhož průběhu plánu, ze kterého jsou rady; plán se průběžně přepočítává.

## 6.441 – 19. 12. 2026

- Jen do záznamu běhu: spotřeba po dnech po zásuvkách (Wh z počítadel Tapo) a body se špičkou měniče > 400 W – rozbor vysoké spotřeby 16. 12. (Petr: rozběh lednice?).

## 6.440 – 19. 12. 2026

- **Chata bez proudu nepřišla** (Petr 19. 12. 10:31: ČERV se vybila, vypadla Wi‑Fi, žádná zpráva): upozornění „má jen 10 %“ už běželo a River, která přestala posílat data (offline), se dál nekontrolovala (kód skončil hned), takže „vypnula se“ nikdy nenastalo. Teď:
  - Upozornění mají stupně; **zhoršení = nová zpráva hned** s nejvyšší prioritou, i když bylo předchozí potvrzené („Řeším“) nebo odložené (jedno místo `alarm`).
  - River chaty: ≤ 15 % „má jen …“ → ≤ 5 % „🚨 … za chvíli dojde proud“ → vybitá „🔴 Chata je bez proudu“.
  - River offline s ≤ 5 %, chata z ní naposledy jela a z chaty nic nechodí (Raspberry mlčí > 10 min) → „🔴 Chata je bez proudu“. Hlídač běží v cloudu, EcoFlow čte z cloudu – zpráva odejde i bez Wi‑Fi na chatě.

## 6.439 – 19. 12. 2026

- **Verze aplikace stála na 6.424** (Petr: „mám na telefonu 6.424 a nejde nahrát novou“): od 6.424 se při nových verzích neměnil `WEB_VER` v aplikaci (chyba v mém postupu), takže aplikace nepoznala, že je venku novější, a sama se nepřenačetla. Opraveno: nová verze jen přes `tools/bump.py` (VERSION i WEB_VER najednou, jinak chyba); hlídač při každém běhu kontroluje shodu („CHYBA VERZE“ v logu); na superstránce upozornění „Aplikace je stará – zavři ji úplně a otevři znovu“, když má hlídač novější verzi než aplikace.
- Solár přes den i v zataženém zimním dni (Petr: „když to jde, tak solár – šetří to peníze“; pravidlo 6.28): noční hranice „plná − zítřejší přebytek“ platí jen BEZ SLUNCE (od západu do východu). Dřív se „bez slunce“ poznalo podle výroby panelů – při zatažené obloze ~0 → celý den jako noc a plán solár nepoužil. Den = slunce nad obzorem, jedno místo `sun_up` pro výpočet i odhad podle plánu.

## 6.438 – 19. 12. 2026

- Stejná rada na přepnutí na stejný zdroj dvakrát (např. „ČERV má jen 10 % – přepoj na ŽLUT“ a „přepni na River ŽLUT – plán s tím počítá“) → jednou, zůstane důležitější. Jedno místo (`build_todo`, stejně jako u nabití 6.391); přepnutí na různé časy se neslučují.

## 6.437 – 19. 12. 2026

- Dobití solární baterie do plna (Petr 19. 12.: „má se to jen týden dopředu hlídat, aby se to stihlo dobít – jinak baterii prakticky nebudeme používat“): od 7. dne bez Float se vybere **nejpozdější** začátek, při kterém se podle předpovědi baterie dobije do 14. dne (dřív nejbližší možný den → dobíjení skoro každý týden). Když se v předpovědi nestihne, začne se nejpozději 14. den. Starý vybraný den se jednorázově zrušil.
- Den dobití, který začal, trvá do Float – v 9:00 už nezmizí (dřív závisel na odhadu stavu baterie). Do logu „Dobití do plna: … dní bez Float, dobít do …, začátek …“.
- Jedno místo `sol_blk`: kdy plán nebere solár (šetření na odjezd, den dobití doma) – platí pro přesný výpočet i pro odhad podle plánu (dřív odhad den dobití neznal → „do 10:53 přepni na solár“ v den dobití).
- V den dobití je „dnes dobití solární baterie do plna – nech chatu na River“ rada (dřív jen informace → na superstránce „Vše v pořádku“) a je i v kartě Plán, záložce 24 h. Texty karty: „co nejpozději, aby byla plná do …“.

## 6.436 – 18. 12. 2026

- „Nejisté %“ u River bez spojení (6.349) se nenastaví, když měla naposledy ≥ 95 % – víc se nabít nemůže. ČERV, kterou Petr po nabití na 100 % vypne, tak není „nejistá“ jen proto, že generátor dál nabíjel druhou River (a nepotlačí rady na nabíjení).

## 6.435 – 18. 12. 2026

- Zrušena rada „River nemá spojení od … a mezitím se nabíjelo – zapni ji / připoj k Wi‑Fi“ (Petr: River po nabití vždy vypíná, rada nebyla nikdy potřeba). Plán dál počítá s posledním známým %, nejistota zůstává vidět na kartě River.

## 6.434 – 18. 12. 2026

- Rada „přepni na River X“ (doma, 6.399) se nevydá, když X do času přepnutí nevydrží (výdrž z `rv_run`) – Petr 18. 12.: „přepni na ČERV teď“ při ČERV 7 %, která dojde za minuty. Nabíjená River se nevylučuje. V logu: „na River … se neradí – vydrží jen do …“.

## 6.433 – 18. 12. 2026

- Rada „Přepni na River ČERV teď – ŽLUT je na rezervě“ se vydávala, i když se ŽLUT právě nabíjela z generátoru (Petr: „app ví, že se nabíjí, a rada to nezohlednila“). Výdrž „do HH:MM“ se počítá jako vybíjení, při nabíjení neplatí. Teď: když se River, ze které chata jede, nabíjí (jediné místo `rivers_charging`), žádná rada o přepnutí kvůli rezervě a výdrž se v radách nepoužije.

## 6.432 – 18. 12. 2026

- „Flip“ v textech, když data chodí z Raspberry (Petr: „Flip data posílá“ v upozornění na regulátor): jedno místo `gw_name(cfg)` v hlídači a `gwN(d)` v aplikaci dává jméno zařízení, které posílá data (Raspberry, dokud zdroj_dat = raspberry). Použito v upozornění „Regulátor neposílá data“, teploměrech („… ho neslyší“), zásuvkách („… ji v síti nenašel“), výpisech světel a v seznamu světel v aplikaci. Texty vázané čistě na telefon Flip (jeho baterie, Wi‑Fi, verze) zůstávají, běží jen při zdroji Flip.

## 6.431 – 18. 12. 2026

- Animace plánu: odstraněn štítek „· odhad“ po konci vypočítané části. Plán na 24 h je jeden plán (Petr: „plán je z podstaty odhad, mění se, když se změní situace“); celých 24 h hlídač počítá a přepočítává každých 10 min jako dřív.

## 6.430 – 17. 12. 2026

- Plán nabíjení z generátoru: když nabíjí aspoň jeden River, počítá se s nabíjením všech velkých Riverů pod 95 % (pravidlo 6.244 „vždy obě“). Dřív se při startu generátoru, kdy Raspberry rozjíždí Rivery postupně a hlídač viděl nabíjet jen ŽLUT, nabíjela v plánu jen ona a karta ukázala „Nabíjení z generátoru: River ŽLUT“. Test na modelu (ČERV 34 %, ŽLUT 29 %): předtím jen ŽLUT → 100 %, ČERV 31 %; teď obě.

## 6.429 – 17. 12. 2026

- Oprava # (špička při rozběhu kompresoru): do bodu se místo okamžitého odběru měniče ukládá PRŮMĚR z čítače energie zásuvky za interval (`mw_avg`), okamžitá hodnota jen když čítač chybí. Příčina: 17. 12. 09:43 chytilo měření rozběh kompresoru (799 W, trvá sekundy) a # to počítalo na celých 10 min (~12 Ah = 16 #, 38 → 22 #), následovala falešná rada „přepni na River – baterie pod alarmem“. Test: špička jako okamžitá hodnota 95 → 79 #, jako průměr 94 #. Jednorázově zrušen odběr v bodě z 17. 12. 09:43.

## 6.428 – 17. 12. 2026

- Text „odhad za plánem“ změněn na „odhad podle plánu“ (rady, aplikace; aplikace pozná i starý text z uložených dat).

## 6.427 – 17. 12. 2026

- Zúžení 6.426 po testu na ranní situaci: solár smí doma pod 50 # jen poslední hodinu před odjezdem (River na méně než hodinu nemá smysl). Odjezd později v den se plánuje jako dřív. Ověřeno testem `window_plan` na situaci 06:13 (49 #, odjezd 06:24): stará verze vyšla ŽLUT, nová solár; odjezd 09:00 a 20:00 beze změny.

## 6.426 – 17. 12. 2026

- Plán se dívá na celý den, ne po úsecích. Ráno 17. 12. chata jela ze soláru (49 #), do odjezdu zbývalo 11 minut a plán doma solár pod 50 # nepustil, takže celý den vyšel ŽLUT a rada se každých 10 min měnila. Teď solár smí doma pod hranicí, když běží dál až do odjezdu (tam platí hranice „pryč“ 25 #). Jedno místo: `_search` v `window_plan`.

## 6.425 – 17. 12. 2026

- Vráceno 6.424 (pravidlo „zdroj aspoň 1 h“). Byla to domněnka z kódu a log ji vyvrátil: ráno chata už jela ze soláru a plán stejně radil ŽLUT. Skutečná příčina viz PRAVIDLA / další verze.

## 6.423 – 17. 12. 2026

- Diagnostika plánu: v logu hlídače je v každém běhu řádek „Plán – celý plán ze soláru“ (kolik # solár má, nejníž kolik a kdy, proti jaké hranici, jestli vychází a co plán vybral). Ráno 17. 12. plán mezi 06:03 a 06:23 přeskočil ze soláru na ŽLUT a zpátky a nevím proč – podle tohoto řádku to půjde určit. Chování se nemění.

## 6.422 – 17. 12. 2026

- Skutečný stav na jednom místě (Petr: „vycházej z reality vždy a všude“). `is_away` (doma / pryč) teď bere stejnou odpověď jako plán (`away_list` – včetně polohy telefonu, která má větší váhu než kalendář); dřív pět míst s radami polohu neviděla. „Které River se nabíjejí“ bylo opsané na třech místech → `rivers_charging`. Pravidlo zapsané v PRAVIDLA.md.

## 6.421 – 16. 12. 2026

- Jedno místo pro „z čeho chata teď opravdu jede“ (`cur_source`): používá ho plán (kontrola přepnutí podle plánu, rada před odjezdem / spaním), karta Plán i řetěz kroků. Dřív to byl opsaný výraz na třech místech.

## 6.420 – 16. 12. 2026

- Karta Plán a řetěz kroků: „Teď jede chata z …“ a první krok se berou ze SKUTEČNÉHO zdroje (River, ze které chata opravdu jede), ne z toho, co plán chce teď. Dřív karta psala „teď jede z ČERV“, i když chata jela ze ŽLUT, a chyběla rada „přepni na ČERV teď“ (Petr 21:42).

## 6.419 – 16. 12. 2026

- Dlaždice Plán odstraněna z přehledu River (Petr: plán tam nemá být). Je na záložce Teď a na superstránce.

## 6.418 – 16. 12. 2026

- Dlaždice Plán je teď i na hlavní stránce, záložka Teď (část Výhled). Dřív byla jen v přehledu River a na superstránce.

## 6.417 – 16. 12. 2026

- Karta Plán: u kroku „přepni na solár“ je vidět, kolik # solár podle plánu bude mít při přepnutí, nejníž a na konci úseku, a hranice (doma 50 #, pryč 25 #) – ať je rada podložená číslem (Petr: „ráno bude mít tolik jako teď, v noci se nenabíjí“).

## 6.416 – 16. 12. 2026

- **Karta Plán** (Petr: „plán na jednom místě – 24 h, týden, 14 dní“): nová dlaždice Plán na kartě Teď i na superstránce otevře kartu se třemi záložkami. **24 h** = bod po bodu stejný průběh, jaký kreslí animace (přepnutí zdroje, nabíjení z generátoru, odjezdy, spaní); **Týden** = dlouhé odjezdy, šetření soláru, dobití do plna (když začíná do 7 dní, s poznámkou, že nemusí stačit); **14 dní** = dobití solární baterie do plna kvůli zdraví. Staré texty plánu (Plán do příští možnosti pustit generátor, Dlouhé odjezdy) přesunuty z karty „Jsem pryč a spím“ do nové karty.
- **Řetěz kroků** (nové pravidlo v PRAVIDLA.md): rada na přepnutí zdroje vychází jen z plánu na 24 h – každá změna zdroje je jedna rada s časem. Rada, která plánu odporuje (např. „ČERV do 06:00“, když plán chce v 6:00 solár), se nahradí. Dřív větev „River dojde, když spím / jsem pryč“ brala nejbližší River a do plánu se nedívala.

## 6.415 – 16. 12. 2026

- Raspberry 0.55: vítání po příjezdu už nezhasne zdání přítomnosti, které právě běželo (19:42: záznam ukazuje zdání 90 s a vítání ve stejnou minutu; po 90 s zdání terasu zhasnilo). Zhasínání světel v Raspberry je jen na dvou místech (zdání, vítání) a obě teď respektují držení.

## 6.414 – 16. 12. 2026

- Záznam běhu hlídače vypisuje, co Raspberry se světly za poslední 3 h udělalo a zda to vyšlo (✓/✗) – kvůli hledání, proč po příjezdu nesvítila terasa. Jen diagnostika, chování se nemění.

## 6.413 – 16. 12. 2026
- Světla z hodinek přes prostředníka (Cloudflare) s potvrzením (Petr: „na první pokus, spolehlivě“): nový vstup `POST /cmd` – povel jde stejnou cestou jako z webu a odpověď přijde, až Raspberry skutečně přepne světlo (nebo hned chyba „Raspberry není připojené“). Klíč pro hodinky se odvozuje z klíče prostředníka (smí jen /cmd) a hlídač ho posílá hodinkám ve zprávě. Hodinky 1.17: povel nejdřív přes prostředníka, když nejde, záloha přes ntfy jako dřív.

## 6.412 – 16. 12. 2026
- Superstránka: „(+N další)“ u rady Později jde rozkliknout – ukáže všechny další rady (dřív nešlo nic otevřít). Zavře se dalším ťuknutím.

## 6.411 – 16. 12. 2026
- Čas v radách se správnou předložkou: „nejpozději zítra v 17:03“ (6.410 psalo „v zítra 17:03“).

## 6.410 – 16. 12. 2026
- Rady s časem na jiný den (nabíjení „nejpozději v 17:03“, přepnutí „do …“) píšou den: „zítra 17:03“. Dřív se čas psal bez dne a v 17:58 vypadala rada na zítřek jako zpožděná (Petr). Jedna pomocná funkce `hmd` pro texty rad.

## 6.409 – 16. 12. 2026
- Kalendář: událost s délkou 0 min se chová, jako by tam nebyla (nevytváří úsek „pryč“, nevidí se v přehledu kalendářů). Jedno místo – načtení kalendářů.

## 6.408 – 16. 12. 2026
- Plán B z 6.407 se do appky zatím nezobrazuje (jen log): první verze radila přepnout na horší River a „nabít dřív“ bez zlepšení. Vrátí se až s každým krokem spočítaným vlastním průběhem.

## 6.407 – 16. 12. 2026
- Plán B (Petr: „když hrozí pokles River pod 15 %, ať je i plán B“): když nejnižší bod průběhu plánu vyjde pod plánovací rezervou (15 %), přibude rada „plán B – River … může klesnout na N % v HH:MM: nabít dřív – od … · přepnout na … do … · nouzově solár od … (bude mít N #)“. Všechno se bere z téhož průběhu, žádná další rezerva se nepřidává.

## 6.406 – 16. 12. 2026
- Kontrola rad: rady za koncem plánu (odhad) se s plánem nesrovnávají (planý poplach u „zítra před odjezdem“).

## 6.405 – 16. 12. 2026
- Kontrola výsledných rad (jen zápis do logu a `todo_chk`, nic nemění): přepnutí zdroje musí být v plánu zdrojů, dvě přepnutí na různé zdroje nesmí být do 2 h. Rozpor = chyba v pravidlech k opravě.

## 6.404 – 16. 12. 2026
- Oprava: rada „přepni na solár“ při 45 # vznikla z mé záložní větve (když plán žádnou změnu zdroje nechtěl, radil se solár). Větev zrušena – rada o přepnutí vychází jen ze změny zdroje v plánu (pravidla pro solár platí beze změny).

## 6.403 – 16. 12. 2026
- Rada „River nemá spojení“ jen když nemá spojení žádná velká River (nelze poznat, ze které chata jede). Odpojená River, která chatu nenapájí, je normální – drží se její poslední známý stav.

## 6.402 – 16. 12. 2026
- Oprava 6.399: hledání plánu s rezervou 15 % uvnitř plánovače otevřelo cestu na solár proti pravidlům (rada „přepni na solár“ při 45 #). Plánovač zase počítá jako před 6.399 (minimum 5 %, pravidla pro solár beze změny); 15 % se používá jen k časování rady na přepnutí mezi River.

## 6.401 – 16. 12. 2026
- Velká River bez spojení s EcoFlow déle než 20 min (po výměně River spojení vždy vypadne) → rada „zkontroluj“ (kritická, když nemá spojení žádná) a jedno upozornění za výpadek; po obnovení spojení rada sama zmizí.

## 6.400 – 16. 12. 2026
- Rada „přepni na druhou River“ se časuje na okamžik, kdy napájecí River klesne na plánovací rezervu (15 %), ne až na vybití; je-li už na rezervě, radí „přepni teď“.

## 6.399 – 16. 12. 2026
- Plán zdrojů (jedno místo, `window_plan`): nejdřív se snaží držet obě River nad 15 % (`river_rezerva_noc_pct`); když to nejde, platí jako dřív minimum 5 %. Rada na přepnutí na druhou River tak přijde při ~15 %, ne až před vybitím. Nabíjení zůstává co nejpozději před odjezdem.
- Rada „do HH:MM přepni na …“ vychází z příští změny zdroje v plánu (i když plán vyjde až s nabíjením), pro čas doma i při odjezdu / spaní; upozornění 30 min předem. Žádné „doma → nic“. Nahrazuje jednorázovou verzi z 6.398.

## 6.398 – 16. 12. 2026
- Rada „do HH:MM přepni na …“, i když River dojde, když jsem doma a vzhůru (Petr: „River vydrží do 14:05 a v appce jen nabít v 16:11 – nic jiného“). Dřív pravidlo 5.280 v tomhle případě neradilo nic. Upozornění přijde 30 min před vybitím.

## 6.397 – 16. 12. 2026
- Světla z appky spolehlivěji (Petr: „někdy se povel neprovede“): s prostředníkem povel nikdy nejde záložní cestou přes ntfy (tam by se ztratil), spojení se před odesláním ověří a v případě ticha obnoví (počká až 6 s) a když do 5 s nepřijde nový stav, povel se pošle znovu (opakování po 5, 12 a 20 s, povel je „zapni / vypni“, takže nevadí).

## 6.396 – 16. 12. 2026
- Rychlejší načítání appky: data se před zašifrováním komprimují (stahuje se ~0,3 MB místo ~3,5 MB) a appka po otevření hned zobrazí poslední stažená data z paměti telefonu, čerstvá se dotáhnou na pozadí. Starý formát hlídač i web dál čtou.

## 6.395 – 16. 12. 2026
- Měření: hlídač při ukládání vypíše velikost dat celkem, po gzipu a 15 největších částí (jen názvy a bajty). Podle toho zvolíme zrychlení načítání appky.

## 6.394 – 16. 12. 2026
- **Rady o stejné věci se nahrazují** (Petr 16. 12.): nová rada ke stejnému tématu (zdroj chaty, nabíjení, topení, hrnec, palivo…) pošle novou notifikaci, která říká „dřívější rada … už neplatí“ (st.adv_last). Rady o různých věcech se neruší.
- **Animace: jedna bublina, rady se střídají po 10 min** – nejdřív naléhavé, pak elektřina, pak podle času; bublina říká „1/2“. Řádek nad animací ukazuje obě první rady. Obrázek pro hodinky má dole „⚠ 2 rady“.

## 6.393 – 16. 12. 2026
- **Úplný průchod upozorněními (Petr 16. 12.: „projdi všechno“).** Pravidlo: upozornění, které něco radí, se pošle jen k radě, která je v seznamu „Co teď / Později“. Převedeno: hrnec (suchý vzduch, i předpověď jako „Později“), „můžeš přepnout na solár“, „přepni na River“ když plán nevyšel, „dnes bude potřeba nabít“ (tichá zpráva předem), „zítra se dá nabíjet ze soláru“ (zapoj River na zásuvku), „žádná River nevydrží“ (týdenní plán), „šetříme solár … nezapojuj“, lahev PB dochází, zítřejší dobití do plna. Bezpečnostní hlášení generátoru (benzín, nabíjení neběží, River bez spojení, 200 W, za 5 min vypnout) zůstávají okamžitá, ale rada je teď i v seznamu.
- Zbylá místa ve webu, která sama rozhodovala kdy radit topení: dlaždice Teplo, přehled, superstránka (HEATNOW) a 24h plán v obrázku – čas i text teď dává hlídač (`heat.adv`, `heat.bed_adv`, `dry.adv`, rady v `todo`). Jedna hranice „ukázat hodinu před“ místo dvou (1 h a 30 min).

## 6.392 – 16. 12. 2026
- **Upozornění k radám už neposílají jednotlivé části hlídače samy** (Petr 16. 12.: „přišla notifikace přepnout na solár, v aplikaci rada není“). Rada nese své upozornění (`nt`), a `build_todo` ho pošle až po rozhodnutí, co v seznamu „Co teď / Později“ zůstane – a jen když tam rada je (varování / naléhavé). Přepnuto: „přepni teď podle plánu“ (zdroj / River), nabídka soláru při plné baterii, „vyrábí víc, než chata bere“, den dobíjení do plna, „zatop“, „před odjezdem zapoj nabíjení River ze soláru“.

## 6.391 – 16. 12. 2026
- „Co teď udělat“: stejné nabití z generátoru, které radily dvě části plánu (před dlouhou pauzou a podle potřeby okna), se ukáže jednou.

## 6.390 – 16. 12. 2026
- Rady o topení („zatop teď“ / „zatop do HH:MM“), o hrnci s vodou (suchý vzduch) a „ve 00:00 mít 24 °C“ teď dává jen hlídač (data.todo, act heat / dry / temp, „sh“ = od kdy radu ukázat v obrázku). Aplikace už sama nerozhoduje, kdy radu ukázat (dřív „zatop do“ 1 h předem a hrnec 30 min předem natvrdo ve webu); tlačítka „Zatopeno“ a „Hrnec“ radu skryjí hned. Upozornění (ntfy) beze změny.
- Seznam rad („Co teď udělat“) se sbírá od začátku běhu hlídače, ne až od plánu okna.

## 6.389 – 16. 12. 2026
- Výhled dne (solární baterie do návratu / do rána) v úsecích, kdy jsem pryč, počítá s obvyklým odběrem pryč – stejně jako plán (energy_model). Dřív počítal i pryč s odběrem doma, takže mohl hlásit „nevydrží“ proti plánu.

## 6.388 – 16. 12. 2026
- Upozornění na nabíjení z generátoru (wp_chg, wp_chg1, wp_pre) už neposílají jednotlivé části hlídače: rada „nabij“ vzniká v plánu jako každá jiná (s termínem) a upozornění z ní vyrobí build_todo – 30 min před termínem, po termínu naléhavě. Stejné pravidlo jako u přepínání zdrojů.

## 6.387 – 16. 12. 2026
- Superstránka: nejbližší pokyn „Později: …“ je vždy vidět jako samostatný tučný řádek s ⏰ (dřív drobný text pod nadpisem), s počtem dalších.

## 6.386 – 16. 12. 2026
- Nejpozdější začátek nabíjení v odhadu se musí stihnout: River se musí nabít na stejnou hodnotu jako při dřívějším začátku a mezitím nesmí klesnout pod rezervu (6.385 vybralo 16:57, kdy se už nabít nestihne).

## 6.385 – 16. 12. 2026
- Rada „nabij River z generátoru“ za plánem ukazuje **nejpozdější** začátek, se kterým pořád všechno vyjde (odhad se zkouší s odloženým začátkem po 10 min), ne první možný okamžik po spaní.

## 6.384 – 16. 12. 2026
- Rada „nabij River z generátoru – začni v HH:MM“ se ukáže i předem (jako „Později“), když odhad za plánem počítá s nabíjením. Dřív se objevila až v okně generátoru, takže hlídač radil „přepni na ŽLUTOU“ a o nabití mlčel.

## 6.383 – 16. 12. 2026
- Sjednocení rad, krok 4: upozornění na přepnutí zdroje vznikají jen z výsledné rady („Co teď / Později“) – jedno pravidlo: 30 min před termínem, naléhavé hned. Dosavadní samostatná upozornění (večer na River, před spaním, před odjezdem, zpátky na River při 50 #, …) už nic neposílají sama, takže nemůžou radit něco jiného než aplikace.
- Termín rady se pozná na jednom místě i z textu („do 17:00“, „nejpozději v 14:00“, „do půlnoci“).

## 6.382 – 16. 12. 2026
- Sjednocení rad, krok 3a: každá rada má kategorii pravidla (1 bezpečnost, 2 zdraví solární baterie, 3 úspora, 4 pohodlí – tabulka RULE_CAT na jednom místě). Když si rady k přepnutí zdroje odporují, platí ta s vyšší prioritou; úsporné rady proti tomu, co teď chce plán, se nedávají. Potlačené rady jsou v záznamu hlídače („Rada potlačena: …“).
- Výdrž River: ověřeno, že plán, odhad i „vydrží do“ už počítají stejným modelem (odběr chaty doma / pryč / v noci, kapacita ze skutečného úbytku %).

## 6.381 – 16. 12. 2026
- Sjednocení rad, krok 1 (PRAVIDLA.md): rady počítá jen hlídač. Každá rada má strukturu – co (přepnout / nabít / dolít / …), na co (solár / která River), do kdy – a hlídač ji rozdělí na „Co teď“ (před příštím odjezdem nebo spaním) a „Později“.
- Aplikace, animace, hodinky, dlaždice i stránka River radu jen přebírají: bublina v animaci z „co / na co“ (ne z textu), superstránka ukazuje i „Později: …“, stránka River a karta „Na noc“ bez vlastního výpočtu „druhá River vystačí“ a bez vlastních rad („připrav druhou River…“).

## 6.380 – 16. 12. 2026
- Flip pryč z textů, kde už to dělá Raspberry: světla („Raspberry zatím neodpovědělo, čekám…“, „Raspberry není připojené k prostředníkovi“), teploměry (kdo je slyší), Victron a kabely, zásuvka za měničem, stav systému, prostředník, data internetu (řádky „z toho Flip / Brána“ jen když Flip něco přenesl), srovnání balíku s Flipem jen když Flip ještě běží.

## 6.379 – 15. 12. 2026
- Rada k přepnutí River: když River, ze které chata jede, dojde ve chvíli, kdy jsem pryč nebo spím, rada „kdykoli do HH:MM (začátek toho úseku) přepni na druhou River“ – i když plán do příštího okna jinou River nechce. 15. 12. ráno: ČERV dojde v 19:03, pryč 17–22 → „kdykoli do 17:00 přepni na ŽLUT“ (dřív jen „večer před spaním“).

## 6.378 – 15. 12. 2026
- Rada k přepnutí před spaním: den podle večera – půlnoc (a čas do 6:00) patří k předchozímu večeru, takže ráno píše „dnes večer před spaním (do půlnoci)“ místo matoucího „zítra před spaním (do 00:00)“. „00:00“ všude v radách jako „půlnoci“.

## 6.377 – 15. 12. 2026
- Raspberry 0.54: po restartu se k prostředníkovi připojí hned – adresu si pamatuje; a když ji nemá (start bez internetu), zkouší ji získat každé 2 minuty místo 1× za hodinu. 13. 12. i 14. 12. ve 23:2x se po restartu (přepnutí zdroje) hodinu neozývalo.

## 6.376 – 14. 12. 2026
- Vnitřní animace (aplikace i hodinky): Wi‑Fi+Pi a Práce zvlášť – každé má svou ikonu, kabel a watty pod sebou v pokoji; watty žlutě, když zásuvka bere (víc než 1 W), jinak šedě; proud po kabelu jen k tomu, co bere.

## 6.375 – 14. 12. 2026
- Vnitřní animace (aplikace i hodinky): u Wi‑Fi příkon zásuvky (5) – „Wi‑Fi+Pi 6 W“ (router a Raspberry); procenta baterie jen u starého routeru s baterií.

## 6.374 – 14. 12. 2026
- River na noc: druhá River musí pokrýt jen to, co aktuální do rána nestihne – dřív se po ní chtěla celá noc od teď, takže při ČERV 99 % a ŽLUT 100 % psalo červeně „druhá River nestačí“.

## 6.373 – 14. 12. 2026
- Raspberry 0.53: zásuvka routeru (5) – na ní je teď i Raspberry a nový router nemá baterii → při novém routeru se zásuvka nikdy nevypíná (dřív by ji řízení nabíjení M7000 mohlo vypnout).

## 6.372 – 14. 12. 2026
- Nádrž generátoru – platí novější údaj (Petr, varianta C): nové hlášení generátoru (změna stavu) po posledním tankování má přednost před výpočtem (od něj se jen odečte, co se od té doby spálilo); ručně zadané tankování přepíše starší údaj generátoru, dokud generátor nenahlásí nový. Zaseknutý stejný údaj se za nové hlášení nebere.

## 6.371 – 14. 12. 2026
- Nádrž generátoru: když generátor nahlásí pokles na 2 % a míň, bere se nádrž jako prázdná a odhad (animace, karta, zásoba) jede od 0 l. Dřív zůstal odhad 16 %, i když generátor 13. 12. hlásil 0–1 % (odhad navíc přičetl falešný skok „dolito“ v 16:52). Jen přechod shora – zaseknutá 0 po dolití (9. 12.) se nepočítá.

## 6.370 – 14. 12. 2026
- Data po zařízeních: hlídač bral seznam zařízení z místa, kde není – teď ze seznamu zařízení routeru (Raspberry ho posílá v balíku), takže se oddíl „Po zařízeních“ v kartě Data opravdu plní.

## 6.369 – 13. 12. 2026
- River na noc: místo červeného „do rána nevydrží – připrav druhou River“ klidná rada „Před spaním přepni na ČERV/ŽLUT (xx % – do rána vystačí)“ – podle plánu, a když plán nic neradí, podle druhé River, která do rána vystačí. Červeně jen když nevystačí ani druhá. Platí na stránce River (souhrn i detail) i na hlavní stránce.

## 6.368 – 13. 12. 2026
- Data za období (karta 📶): nově „Po zařízeních“ – kolik které zařízení přeneslo za období a dnes (pruhy, jméno + MAC). Ze statistik nového routeru, měří se od jejich zapnutí 13. 12. večer.

## 6.367 – 13. 12. 2026
- Data chaty: když čítač routeru po výpadku proudu jen trochu klesne (nový router neuložil poslední kus), nebere se to jako vynulování – 13. 12. ve 20:01 se tak 578 MB započítalo podruhé (oprava: odečteno).

## 6.366 – 13. 12. 2026
- Raspberry 0.52 + hlídač: data po zařízeních z nového routeru – kolik MB které zařízení přeneslo (když má router zapnuté statistiky provozu), jinak aspoň počet paketů od připojení.

## 6.365 – 13. 12. 2026
- Raspberry 0.51: nový router TL‑MR100 – Raspberry samo rozpozná, který router běží (M7000 / TL‑MR100), a z nového čte spotřebu dat, seznam a počet zařízení, stav 4G; umí ho i restartovat (tlačítko i automaticky). Potřebnou knihovnu (tplinkrouterc6u) si samo doinstaluje. Baterii nový router nemá.
- Hlídač: při výměně routeru se čítač dat bere od nuly (nový router má vlastní čítač).

## 6.364 – 13. 12. 2026
- Stránka Raspberry → Ovládání: „Původní Wi‑Fi (starý router)“ – přesný název sítě (mezery jako ␣, počet znaků), viditelnost, délka hesla a zabezpečení z přečteného nastavení M7000 – pro porovnání s novým routerem.

## 6.363 – 13. 12. 2026
- Nastavení routeru v záznamu hlídače: skryté i telefonní číslo SIM a veřejná IPv6 (log je veřejný). Raspberry 0.50 telefonní čísla nepošle vůbec.

## 6.362 – 13. 12. 2026
- Tlačítka na stránce Raspberry: když zrovna není spojení s prostředníkem, aplikace ho hned naváže a povel pošle (dřív jen „zkus to za chvíli“); spojení, které se 10 s nenaváže, se zahodí a zkusí znovu (dřív mohlo navždy blokovat).
- Raspberry 0.49: nastavení routeru se vždy vejde do zprávy pro prostředníka (limit 30 000 znaků) – velké části vynechá a vypíše jejich jména.

## 6.361 – 13. 12. 2026
- Stránka Raspberry: „Neozývá se“ jen když opravdu není žádná známka života – počítá se i balík dat (každých 10 min) a připojení k prostředníkovi, stejně jako u upozornění z hlídače. Dřív stačilo, že se opozdilo jedno pravidelné hlášení (13. 12. 12:30–12:52, Raspberry přitom bylo celou dobu připojené).

## 6.360 – 13. 12. 2026
- Raspberry 0.48: tlačítko „Nastavení routeru“ na stránce Raspberry přečte celé nastavení M7000 (bez hesel) – pro přechod na nový router TL‑MR100. Ukáže se v aplikaci a jednou i v záznamu hlídače (název sítě a veřejná IP skryté).

## 6.359 – 13. 12. 2026
- Raspberry 0.47: odezva routeru každou minutu (graf „Odezva routeru“ na stránce Raspberry), tlačítka Zátěžový test routeru (15 min dotazů na router) a Test připojení k routeru (50× odpojit a připojit Wi‑Fi). Vše jen v místní síti – mobilní data nespotřebuje. Výsledek jako činnost „Test routeru“.

## 6.358 – 13. 12. 2026
- Seznam zařízení na Wi‑Fi: každé zařízení jen jednou – řádky se slučují podle MAC (zařízení mění IP adresu, dřív se pak ukázalo vícekrát); zařízení bez MAC (schovaná opakovačem) dál podle IP.

## 6.357 – 13. 12. 2026
- Raspberry 0.46: po výpadku Wi‑Fi se samo znovu připojí – neomezený počet pokusů, každých 5 min výslovně zapne připojení k síti chaty a zapíše odpověď i to, jestli síť vidí (a jak silně); když síť vidí 20 min a nepřipojí se, restartuje se (nejvýš 1× za 30 min). 13. 12. se po restartu routeru 25 min nepřipojilo.

## 6.356 – 12. 12. 2026
- Raspberry 0.45 – výpadky internetu (Petr: „Wi‑Fi vypadlo 3× za 3 dny, restart routeru a ok – proč?“):
  - při výpadku (2 min) si zapíše, jestli router odpovídá v místní síti a co hlásí o 4G (signál, připojení, síť); po obnovení pošle shrnutí do záznamů činnosti („Výpadky internetu“) – podle toho se pozná příčina;
  - když router v místní síti odpovídá, ale internet 10 min nejde, Raspberry router samo restartuje přes jeho rozhraní (znovu po 25 min, nejvýš 2× za hodinu);
  - tlačítko **Restart routeru** na stránce Raspberry → Ovládání.
  - Raspberry se při výpadku znovu připojuje k Wi‑Fi opakovaně (po 5 min a pak každých 10 min, vypnout/zapnout Wi‑Fi po 15 min a pak každých 20 min) – 12. 12. se po restartu routeru samo nepřipojilo, kroky běžely jen jednou.

## 6.355 – 12. 12. 2026
Kontrola změn 6.339–6.354 (Petr: „od kontroly pravidel je to sama chyba – projdi to pečlivě“), opravené chyby:
- **Zpráva „🚗 Odjezd …“ by chodila každých 10 min**, když poloha drží „ještě jsem na chatě“ a čas odjezdu se posouvá – teď jedna zpráva na odjezd.
- **Starý příjezd z polohy** (když telefon pak odjezd nezachytil) by při každém odjezdu z kalendáře až 12 h držel „doma“ – kamery by zůstaly vypnuté a chodily by rady. Teď platí jen příjezd z tohoto pobytu (po začátku předchozího odjezdu, nejvýš 7 dní starý).
- **Pojistka průběhu u soláru** hlásila „dojde“ až na 0 #, ne pod alarmem 12,0 V – opraveno.
- **„Nabij obě River do plna“** se neradí, když má některá River nejisté % (bez spojení a mezitím nabíjení) – 11. 12. by radila nabít ŽLUTOU s „58 %“, která měla 99 %.

## 6.354 – 12. 12. 2026
- Nesmyslné upozornění v 6:04 „nabij obě River do plna … musí skončit do 06:13“ (Petr: „proč mi pořád chodí nesmysly“): (1) hlídač četl polohu až po plánech, takže plán bral polohu z minulého běhu – odjezd 5:57 neviděl a odjezd z kalendáře posouval „za 10 min“; poloha se teď čte před plány. (2) Rada „nabij obě do plna“ jen když se nabíjení do konce okna opravdu stihne.

## 6.353 – 12. 12. 2026
- Poloha i při odjezdu podle kalendáře (Petr 5:41: „jsem na chatě, poloha to musí vidět – animace ukazuje, že jsem pryč“): když kalendář říká, že odjezd už začal, ale poslední zpráva polohy je příjezd a odjezd z polohy nepřišel, jsi pořád na chatě – odjezd se posouvá „za 10 min“, dokud poloha neohlásí odjezd (nejdéle 12 h po čase z kalendáře). Plán dál radí „před odjezdem přepni na …“, obrázek ukazuje, že jsi doma.

## 6.352 – 12. 12. 2026
- Hodinky 1.16: dlaždice **Chata – světla** (Petr: „samostatnou obrazovku jen se světly, ať se dá ťuknout“) – 4 velká tlačítka (Terasa, Ložnice, Pokoj, Chodba), žlutě svítí / šedě zhasnuto; ťuknutí světlo přepne, do potvrzení z Raspberry oranžový rámeček ⏳.
- Raspberry 0.43: povel světla z hodinek (ntfy `-cmd` se jménem světla) a stav světel do ntfy `-lt` při každé změně (nejvýš jednou za 30 min bez změny).
- Raspberry 0.44: stav světel posílá hned po startu (0.43 až po prvním přepnutí světla – dlaždice na hodinkách čekala).

## 6.351 – 12. 12. 2026
- Dlaždice Chata – uvnitř překreslená pro kulatý displej (Petr: „stěny nebudou rovné, ale zachovej schéma, kde co je, a využij celou plochu“): vlevo podél okraje zdroje (solár, River, generátor s nádrží, venku), uprostřed ⚡ přívod s odběrem, vpravo místnosti oříznuté kruhem (Terasa, Ložnice, Pokoj, Chodba, Kuchyně s lednicí, Koupelna) se světly a teplotami. Velká čísla.
- Log hlídače: odběr všech zásuvek při každém běhu („Zásuvky teď“).

## 6.350 – 12. 12. 2026
- Hodinky 1.15: třetí dlaždice **Chata – uvnitř** (Petr: „na hodinkách i tu druhou animaci – na kartě Spotřeba dnes“) – schéma V chatě (zdroje s %, toky proudu, místnosti, světla, teploty). Hlídač ho kreslí při každém běhu stejně jako obrázek chaty (web v Chrome bez okna) a posílá do ntfy `<téma>-vnitrek`; hodinky ho stahují na pozadí jako obrázek chaty. Schéma je zmenšené tak, aby se rohy (solár, ložnice, koupelna) vešly do kruhu, popisky ×1,3.

## 6.349 – 12. 12. 2026
- River bez spojení, která se mezitím mohla nabít (Petr 12. 12.: „žlutá má 99 %!“ – hlídač počítal s 58 %, ŽLUTÁ byla offline od odpoledne a večer se nabila): když je velká River offline a od jejího posledního údaje běžel generátor, hlídač její % označí jako nejisté – na stránce, v dlaždici i v obrázku „58 %?“ s poznámkou „mezitím se nabíjelo, může mít víc“ – a rada „ŽLUT nemá spojení od … a mezitím se nabíjelo – plán počítá s posledními 58 %; zapni ji / připoj k Wi‑Fi, ať ví, kolik má“. Plán počítá dál s posledním známým % (víc nevíme). Jen vypnutá River bez nabíjení – beze změny (6.5).

## 6.348 – 12. 12. 2026
- Když na úsek pryč / spaní nevydrží nic (Petr 12. 12. 3:50: River nenabité, místo rady jen varování): odhad vybere zdroj, který vydrží nejdéle (podíl potřeby, který pokryje – River nad rezervou, solár nad alarmem 12,0 V), a rada zní „před odjezdem (do …) přepni na …“. Varování pojistky pak říká „⚠ ani tak to nevydrží: dojde … “.
- Obrázek chaty: varování „dojde …“ už bublina nečte jako „zapoj …“ – ukáže „⚠ ČERV dojde 12:13“.

## 6.347 – 12. 12. 2026
- Hodinky 1.14 (Petr: „na hodinkách aspoň hodinu starý obrázek; nová data se načítají nepoužitelně dlouho“): obě dlaždice se ukážou hned z uložených dat a obrázku; probuzení, stažení souhrnu i nového obrázku běží na pozadí a po příchodu nového se dlaždice samy obnoví. Dřív dlaždice čekala na síť (až ~30 s přes telefon) a když to hodinky nedočkaly, zůstal starý obrázek. Obrázek se stahuje jen novější než ten uložený.

## 6.346 – 11. 12. 2026
- Zdání přítomnosti i podle polohy (Petr: „začíná podle kalendáře, ale když podle polohy zjistí, že jsem pryč, spustit se může“): když poloha telefonu hlásí odjezd a kalendář nic nemá, zdání přítomnosti se spustí jako při odjezdu z kalendáře (15 min po odjezdu, od západu do půlnoci) a běží, dokud poloha nehlásí příjezd. Plán a rady z odjezdu podle polohy nic neberou (rady před odjezdem by přišly pozdě). Vítání při příjezdu (terasa) je podle polohy už od 6.205.

## 6.345 – 11. 12. 2026
- Poloha telefonu má přednost před kalendářem (Petr: „hlídání polohy by mělo vidět, že doma už jsem“): příjezd podle polohy ukončí úsek „pryč“ z kalendáře, ve kterém nastal – plán, rady, kamery i zdání přítomnosti berou, že jsi doma od příjezdu.

## 6.344 – 11. 12. 2026
- Plné River na dlouhou pauzu (Petr: „zítra celý den pryč – až přijedu, ať jsou River co nejplnější; nabít obě co nejpozději, a do té doby jet z ČERVENÉ, ať se nabíjí obě, ne jen ŽLUTÁ“): když po konci dnešního okna generátoru aspoň 18 h nepůjde nabíjet a solár River nedobije (přebytek < 200 Wh), plán nabije obě River do plna co nejpozději (nabíjení skončí do konce okna, nejpozději 22:00) a do té doby jede chata z plnější River – generátor pak nabíjí obě najednou. Rady: „přepni na … – ať se do nabíjení vybijí obě“ a „nabij obě River do plna – začni v HH:MM“, upozornění 30 min předem. Animace s tím počítá. Neplatí, když jsou obě nad 90 % nebo když plán stejně radí nabíjet.

## 6.343 – 11. 12. 2026
- Super stránka: rada se už neusekne na první závorce (Petr: „rada ‚Zítra před odjezdem‘ a nic dál“). „(do 05:30)“ zůstane jako „do 05:30“, ostatní doplňky v závorkách se vynechají – „Zítra před odjezdem do 05:30 přepni na solár“.

## 6.342 – 11. 12. 2026
- Obrázek pro hodinky (Petr: „roztáhni malinko víc do šířky, ať River nejsou přes sebe; kraje jsou jakoby dokreslené“): výřez přesně podle kresby (bez rozmazaného doplňování okrajů), popisky ×1,25, čísla v bateriích ×1,1 – nepřetékají z rámečků, River vedle sebe.

## 6.341 – 11. 12. 2026
- Rada na přepnutí před odjezdem / spaním i za dosahem plánu (Petr: „plán ví, kdy se mám vrátit, a má na to reagovat“): hlavní plán počítá do návratu, za ním odhad průběhu (24 h). Když odhad přepne zdroj těsně před úsekem spaní / pryč a žádná jiná rada to neříká, je rada s časem hned (např. „zítra před odjezdem (do 05:30) přepni na solár“). Upozornění 30 min předem dál posílá plán.
- Super stránka, dlaždice Chata online: hlásí i „Regulátor mlčí …“ – stejná kontrola jako dlaždice baterie na hlavní stránce (dřív tam bylo „V pořádku“).
- Obrázek chaty: stav nádrže benzínu bíle vždy, ne jen když běží generátor.
- Obrázek pro hodinky: zase celá kresba se všemi popisky (W, nádrž, teploty ložnice / baterie / venku, řada baterií), popisky ×1,3, kresba zúžená tak, aby nic nevyjelo z kruhu; okraje vyplní rozmazaná kresba.

## 6.340 – 11. 12. 2026
- Odjezd přepisuje spaní (Petr: „když ve 3:00 odjíždím, logicky jsem vzhůru – přepnu co nejpozději, ve 3:00“): když odjezd z kalendáře začne během spaní, spaní pro plán končí 30 min před odjezdem. Při odjezdu jde přepnout (rada „před odjezdem (do 3:00) přepni na solár“), generátor ne (noční klid 22–6 h platí dál). Platí i pro „teď spíš“ v radách.
- Šetření soláru tím končí přesně v čase odjezdu (6.339 ho kvůli spaní posunulo na 0:00).
- Odhad průběhu: před úsekem, kdy nejde nic udělat (spaní / pryč), když žádná River úsek nevydrží a solár ano, přepne na solár (když jsi pryč, smí solár až na 25 # – jako hlavní plán). Dřív zůstal na River, i když došla.

## 6.339 – 11. 12. 2026
- Oprava (Petr: „zase mi to neřeklo, že mám přepnout na solár, a nechalo vycucat ŽLUTOU na 0“): odjezd so 3:00 spadl do spaní od 0:00. Plán zakazoval solár až do 3:00 (šetření na odjezd) a ve spánku přepnout nejde – solár se tak nedal použít vůbec a odhad nechal ŽLUTOU dojet na 0. Nově šetření soláru platí jen do začátku souvislého úseku pryč + spaní (tady 0:00) – od té chvíle má chata jet ze soláru a rada zní „před spaním (do 0:00) přepni na solár“.
- Odhad průběhu (animace) bere spaní a odjezd jdoucí za sebou jako jeden úsek (dřív jen noc 0–9 h, ~155 Wh) a na odjezd, na který se šetřil solár, přepne na solár.
- Pojistka: když podle průběhu dojde River na 0 % (nebo solár pod alarm) ve chvíli, kdy spíš / jsi pryč, objeví se rada „⚠ podle plánu dojde … – plán to neřeší“ a v logu „POJISTKA průběhu“.

## 6.338 – 11. 12. 2026
- Převod napětí solární baterie → % se kalibruje na tvoji baterii (Petr: „když víme bezpečně, že je plná, je to objektivně 100 # a měření musí ukazovat totéž“). Hlídač se učí klidové napětí plné baterie z ranních kontrol po Float (předtím potvrzeně plná, v noci aspoň 6 h v klidu); platí medián posledních 10 rán (aspoň 3), 12,50–12,95 V. Prázdná zůstává 11,80 V, stupnice mezi nimi se poměrně posune.
- Když nová rána nejsou (např. v létě chata stále na solaru), platí poslední naučená hodnota.
- Jeden převod pro všechno: ranní kontroly, klidové kotvy, hranice alarmu v # i odhady (dřív dvě různé tabulky).
- Detail solární baterie: řádek „Plná baterie v klidu“ (naučené napětí, z kolika rán).

## 6.337 – 11. 12. 2026
- Ranní kontrola # (Petr: „solár týden nepoužívám, a na obrázku pořád # −10 % čeká“): odchylku ranní kontroly ruší Float, který přišel po ní – hlídač ji pak nepoužije (plná je plná). Web to teď ukazuje stejně: na obrázku chaty ✓ místo „čeká“, v seznamu kontrol šedě „neplatí – pak Float (plná)“.

## 6.336 – 11. 12. 2026
- Obrázek pro hodinky znovu (Petr: „obrázek malý, velký černý rámeček; teploty nahoře nemusí být – mám je na ciferníku“): kresba chaty roztažená přes celý kulatý displej (na výšku víc – poměry jiné, ale nic podstatného v rozích), bez černých pruhů a bez teplot; dole velké čipy baterií, nad nimi výkon generátoru, když běží.
- Web: sceneSvg má volbu bez spodní řady baterií (jen pro hodinky).

## 6.335 – 11. 12. 2026
- Obrázek pro hodinky je teď kulatý přes celý displej (Petr: „oříznutý v rozích, čísla strašně malá“): nahoře velké teploty venku / pokoj, uprostřed kresba chaty (stejná jako na webu, bez drobných popisků), dole velké čipy baterií (River %, solární #), při chodu generátoru jeho výkon. Nic důležitého není v rozích.
- Hodinky 1.13: dlaždice Chata – obrázek ukazuje obrázek přes celý displej, stáří dole.

## 6.334 – 11. 12. 2026
- Planý poplach „River nabíjejí jen na ~200 W“: když výkon River řídí Raspberry, hlídač teď porovnává odběr s výkonem, který nastavilo Raspberry (ne se svým plánem). Malá brala 104 W, protože ji Raspberry samo nastavilo na 110 W, aby doběhla s velkými zároveň.

## 6.333 – 11. 12. 2026
- Hodinky 1.12: nová dlaždice **Chata – obrázek** (vedle stávající dlaždice Chata, ta zůstává beze změny). Ukazuje stejný obrázek chaty jako super stránka webu, pod ním stáří obrázku.
- Hlídač po každém běhu nakreslí obrázek chaty (web v Chrome bez okna – stejná kresba jako na webu) a pošle ho jako JPEG do ntfy `<téma>-obrazek` (krok „Obrázek pro hodinky“; jeho chyba hlídání neovlivní).
- Kontrola překladu aplikace pro hodinky na GitHubu (workflow „Hodinky – kontrola překladu“).

## 6.332 – 11. 12. 2026
- Super stránka, pruh Generátor: po ťuknutí na ⛽ Benzín / 🔥 Plyn tlačítko hned zezelená s ✓ a pod pruhem je „✓ Spuštěno na … – nastartuj generátor a zapoj River“. Potvrzení vydrží i obnovení dat, dokud hlídač nehlásí chod (nejdéle 10 min).
- Druhé ťuknutí na stejné palivo do 2 minut už povel neposílá znovu (dřív šel start 2×).

## 6.331 – 11. 12. 2026
- Super stránka: Generátor jako nízký široký pruh v jednom řádku (Petr: „ať zbyde místo na 6 dlaždic“) – vlevo stav (benzín ~% / nabíjí W, vypnout ~), vpravo ⛽ Benzín a 🔥 Plyn (Start jedním ťuknutím), při nabíjení ⏹ Ukončit; když se nevejde Wi‑Fi, červeně „nejdřív uvolni Wi‑Fi“ a tlačítko 📶.

## 6.330 – 11. 12. 2026
- Super stránka: karta Generátor pod animací – Start nabíjení jedním ťuknutím (⛽ Benzín / 🔥 Plyn), stejně jako v detailu generátoru; když se nevejde Wi‑Fi, nad tlačítky červené upozornění s proklikem. Když nabíjí: výkon, kdy vypnout a ⏹ Ukončit nabíjení. Ťuknutím mimo tlačítka detail generátoru.

## 6.329 – 11. 12. 2026
- Zůstat na stránce, na kterou se dívám (Petr: „načtou se data a objeví se super stránka – chci zůstat, kde jsem“): super stránka se ukáže jen při otevření aplikace a při návratu po aspoň 5 min; krátké odběhnutí (zhasnutý displej, notifikace) nic nemění, data se jen tiše načtou. Nová verze webu se už nenačte „pod rukama“ – jen když je vidět super stránka, nebo až při návratu do aplikace.

## 6.328 – 11. 12. 2026
- Super stránka: dlaždice Zítra výslovně „zítra: zataženo – …“ (Petr: „na obrázku slunce, v dlaždici zataženo“) – obrázek ukazuje oblohu teď (předpověď na tuto hodinu), dlaždice předpověď na zítřek.

## 6.327 – 10. 12. 2026
- Super stránka = animace (Petr: „nejlepší přehled dává naše animace“): nahoře úzký semafor (co je teď potřeba udělat / vše v pořádku), pod ním animace chaty (ťuknutí na věc v obrázku otevře její detail, ▶ přehraje plán), dole jen tři dlaždice, které v obrázku nejsou – Chata online, Data, Zítra. Nabíjení, River, generátor, teploty a světla jsou vidět v obrázku.

## 6.326 – 10. 12. 2026
- Dlaždice Na noc ukazovala místo jména River její kód („Přepni na 9P1167“) – plán posílá kód (konec výrobního čísla); teď se převede na jméno („→ Červená“, „před spaním přepni chatu na tuhle River“).

## 6.325 – 10. 12. 2026
- Super stránka podle situace (Petr vybral):
  - Malá River jen když je zapnutá (napájí 12 V nebo se nabíjí).
  - Když jsi pryč: místo Tepla dlaždice Hlídání – kamery hlídají / vypnuté, zdání přítomnosti, teplota v chatě (pod 3 °C červeně a do semaforu „hrozí mráz“), kdy přijedeš.
  - Když je třeba zatopit (do hodiny nebo hned): Teplo na první místo, orámované oranžově / červeně.
  - Generátor jen když běží, benzínu je pod 30 % nebo plán chce do 12 h nabíjet.
  - Světla jen když něco svítí nebo běží zdání přítomnosti.
  - Večer (3 h před spaním): místo Dnes dlaždice Na noc – vydrží do rána / přepni na … před spaním / nevydrží (to i do semaforu).
  - Uvolněné místo vyplní Zítra (výhled).

## 6.324 – 10. 12. 2026
- Nabíjení na první pohled (Petr: „nabíjím, ale na super stránce není vidět, co se nabíjí a jak moc“): když se nabíjí (generátor běží nebo River hlásí příkon), super stránka místo semaforu ukáže kartu „Nabíjí se“ – zdroj (generátor W, od kdy, vypnout ~, zatím kWh / ze soláru) a každou nabíjenou River s velkým %, sloupcem, příkonem a odhadem, kdy bude plná. Problém, pokud je, jako řádek v kartě. Aby se vše vešlo, při nabíjení zmizí dlaždice Světla a Venku (a Dnes při 2 River). Po skončení zase semafor. Stejná karta nahoře v detailu River.

## 6.323 – 10. 12. 2026
- River: sloupec nabití vždy zeleně, červeně až od 15 % a níž (Petr: „Červená v červené barvě evokuje problém“) – na super stránce i v detailu River; barva River jen jako ■ u jména.
- Super stránka: místo dlaždice Zítra dlaždice Malá River (%, co dělá – třeba napájí 12 V světla a do kdy vydrží).

## 6.322 – 10. 12. 2026
- Super stránka: solární baterie, River a data jako vodorovný sloupec přes celou dlaždici se stupnicí; benzín v generátoru jako palivoměr v autě (E–F, červená rezerva); teploty zůstávají teploměrem.

## 6.321 – 10. 12. 2026
- Super stránka: % a # jako svislý lineární sloupec se stupnicí místo budíku (Petr: „lineární teploměr je lepší“). Data ukazují, kolik se vyčerpalo (sloupec = vyčerpáno z limitu), zbytek v popisku.

## 6.320 – 10. 12. 2026
- Super stránka: hodnoty v % a # jako budík (solární baterie #, River %, benzín v nádrži %, data – kolik zbývá z limitu) a teploty jako teploměr (pokoj, venku – modře pod nulou). Petr: „některé hodnoty jako budík nebo teploměr, ne jen číslo“.

## 6.319 – 10. 12. 2026
- Data (Petr: „skoro 1 GB za den je s jistotou blbost“): 9. 12. ve 22:00 spadl do jedné hodiny přírůstek routeru za 4 dny, kdy Raspberry čítače neposílalo – den 9. 12. pak měl 1,3 GB a „tempo“ 559 MB/den. Opraveno: přírůstek odečten (to období pokrývá výchozí stav od operátora, zbývá se nemění), dny 6.–9. 12. v grafu jako „neměřeno“. Do budoucna se přírůstek po mezeře delší než 2 h rozpočítá na celou mezeru. Tempo se počítá z nepřetržitého měření (posledních až 3 dní), ne z dnů s mezerou.

## 6.318 – 10. 12. 2026
- Po návratu do aplikace se nejdřív neukazují stará data z paměti (Petr: „vykoukne starý údaj – Raspberry se neozývá 2 h – a za chvilku správný; první obrazovka jen zdržuje“): když jsou starší než 2 min, super stránka je zašedlá s „Načítám čerstvá data…“, dokud nepřijdou čerstvá (nejvýš 12 s, pak ukáže, co má, s poznámkou, z kdy jsou).

## 6.317 – 10. 12. 2026
- Plán (průběh dál než do okna generátoru): před spaním / odjezdem musí River, která zůstane zapojená, skončit aspoň s noční rezervou (river_rezerva_noc_pct, 15 % – stejně jako hlavní plán), ne jen s minimem 5 %. Petr: „plán nechá na noc ČERV, ráno je na 0 a ŽLUT na 100 – správně je před spaním dát ŽLUT“.
- Hlavní chyba: odhad bral jako „příští spaní / odjezd“ první v seznamu (odjezdy byly před spaním), ne nejbližší – přepnutí před dnešním spaním se proto vůbec nezvažovalo. Opraveno (nejbližší podle času); teď vychází „před spaním ŽLUT“.

## 6.316 – 10. 12. 2026
- Super stránka: podržením dlaždice (asi půl vteřiny) se všechny rozkmitají – režim úprav. Dlaždici pak jde přetáhnout na jiné místo; pořadí se uloží v tomto zařízení. Konec: „Hotovo“ nebo ťuknutí mimo dlaždice (i návrat do aplikace).

## 6.315 – 10. 12. 2026
- Záložka 🌡️ Chata zase s původními dlaždicemi (teploty, lednice, Raspberry/Wi‑Fi, plyn a voda, světla) – Petr: „takhle se má chovat jen super stránka, ostatní mají být přístupné jako dřív; některé údaje se nedaly dohledat“. Dlaždicový přehled je jen na super stránce (a nahoře v detailech, nad dosavadním obsahem).

## 6.314 – 10. 12. 2026
- Super stránka jako vrstva (Petr: „ne jako pás – odsunu a objeví se vrstva pod tím“): leží přes hlavní stránku, tažením prstem nahoru jde za prstem a odsune se, pod ní je hlavní stránka od začátku. Krátké táhnutí se vrátí zpět. Na počítači kolečko myši nebo šipka dolů. Při návratu do aplikace se vrstva zase ukáže.

## 6.313 – 10. 12. 2026
- Super stránka: další 4 dlaždice, které Petr vybral – Dnes (výroba panelů a spotřeba proti obvyklé), Data (zbývá do 12., tempo; ťuknutí → karta dat), Světla, Venku (teplota a počasí dnes/zítra). Dlaždice na super stránce menší (popisky nejvýš na 2 řádky), aby se všech 10 vešlo na obrazovku. Chata online už nese jen Raspberry a Wi‑Fi.

## 6.312 – 10. 12. 2026
- Super stránka bez hlavičky – je nad ní přes celou obrazovku; hlavička s tlačítky je až po posunutí nahoru.

## 6.311 – 9. 12. 2026
- Nová „super“ hlavní stránka (Petr: „po otevření jen dlaždice na jednu obrazovku, posunutím nahoru současná hlavní stránka“): semafor s tím nejdůležitějším, co je teď potřeba udělat (z „Co teď udělat“; i lednice, teploměr, Raspberry…), a 6 dlaždic – Solární baterie, River, Teplo, Zítra, Generátor, Chata online (Raspberry, Wi‑Fi, data). Vše rozkliknutelné. Ukáže se při otevření aplikace i při každém návratu do ní (otevřený detail se zavře).

## 6.310 – 9. 12. 2026 (Raspberry 0.42)
- Data routeru se od 6. 12. nepočítala: Raspberry z routeru bralo jen počet zařízení, čítače dat zahodilo (router je posílá jako text). Opraveno v Raspberry 0.42; hlídač zapisuje do záznamu, co router hlásí.

## 6.309 – 9. 12. 2026 (Raspberry 0.41)
- Počítadlo dat za období 13.–12. (Petr: „data se počítají do 12., od 13. se vynulují; limit 5 GB; info po každých 0,5 GB“): z čítače routeru (vše, co přes něj jde – Raspberry, kamery, Flip…). Wi‑Fi: dlaždice „Data – zbývá“ a karta s proužkem, tempem a odhadem, kolik zbude 12., graf po dnech (Raspberry / Flip / kamery a ostatní). Zpráva po každých 500 MB. Výchozí stav pro toto období: 9. 12. 21:07 zbývalo 485 MB. Nastavení: data_limit_MB, data_upozornit_MB, data_zbyva.
- Raspberry 0.41: jeho vlastní čítač „od …“ se nově obnovuje 13. (dřív 12.).

## 6.308 – 9. 12. 2026
- Raspberry má vlastní ikonu maliny místo 🍓 (to je jahoda – emoji maliny neexistuje): tlačítko nahoře, záložky, dlaždice.

## 6.307 – 9. 12. 2026
- Hlavní stránka, záložka 🌡️ Chata: místo dlaždic plných čísel semafor (chata v pořádku / hlavní problém – zatopit, lednice, teploměr neslyší, Raspberry, Wi‑Fi…) a jednoduché dlaždice: pokoj (a venku), lednice, Raspberry a Wi‑Fi, světla, plyn a voda. Ťuknutím se otevře detail se všemi čísly.

## 6.306 – 9. 12. 2026
- Dlaždice se dají ťuknout (vpravo nahoře ›): přepne na správnou záložku, rozbalí, co je potřeba, sjede na příslušný graf / část a krátce ji zvýrazní. U baterie, River, generátoru, Wi‑Fi, teplot, lednice i Raspberry. U Flipu ne.
- Záložka Flip až úplně vpravo a šedá (Raspberry · Wi‑Fi · Flip) – na dlaždici i v detailu; bez uložené volby se otevře Raspberry. Flip časem zrušíme.

## 6.305 – 9. 12. 2026
- Jména Wi‑Fi zařízení se nesmí ztratit (Petr: „zajisti, ať nic nepřepíše moje pojmenování“): hlídač si pamatuje každé jméno, které kdy bylo uložené; když ze souboru zmizí (např. ho přepíše stará verze aplikace v jiném telefonu), platí dál a web ho při další úpravě vrátí do souboru. Smazání jména je jen záměrné (✎ a prázdné → zapíše se „MAC=“). Web navíc odmítne uložit seznam, ze kterého by nějaké jméno vypadlo.

## 6.304 – 9. 12. 2026
- Topení: když odjíždíš dřív, než by v pokoji bylo pod hranicí, a vrátíš se až potom, „zatop do …“ se neradí (nový stav „odjíždíš – nezatápět“). Po příjezdu platí „po příjezdu zatop“ podle křivky. (Petr: „radí zatop do 16:16, ale zadal jsem, že odjíždím“.)
- Po každém uložení z aplikace (plán / kalendář, nastavení, palivo, jména…) se hlídač spustí hned a aplikace počká na čerstvá data (⏳ na ⚡) a sama se obnoví – jednotně pro všechna uložení. Plán už se spouštěl i dřív, teď i ostatní.

## 6.303 – 9. 12. 2026
- Přehled na první pohled i v dalších sekcích (Petr: „dlaždice u Raspberry jsou přesně to, co se mi líbí“): nahoře semafor s hlavním stavem a dlaždice s čísly, proužky a stupnicemi, pod nimi beze změny dosavadní záložky a grafy.
  - Baterie a solár: nabití #, napětí (stupnice), panely (dnes proti nejlepšímu dni), odběr, do / z baterie, regulátor.
  - River: každá River (% v její barvě a co dělá), generátor, nabíjení ze soláru, plán.
  - Generátor: stav, do River, benzín v nádrži, zásoba benzínu, plyn, za 7 dní.
  - Flip: baterie, teplota, nabíječka, kdy klesne pod 15 %. Wi‑Fi: baterie routeru, hlavní síť a opakovač (kolik z kolika), vejde se nabíjení, data dnes, signál Raspberry.
  - Teploty: dlaždice pro každý teploměr. Lednice: teplota, kompresor, jak dlouho běžel, spotřeba dnes.

## 6.302 – 9. 12. 2026 (Raspberry 0.40)
- Generátor: zásuvka 7 se zapne až 15 s poté, co naskočí (motor se zahřeje a promaže, než dostane zátěž; Petr: „motor chvíli kolísá“). Platí i po znovunaskočení motoru.

## 6.301 – 9. 12. 2026
- 🍓 Raspberry – nový přehled na první pohled (podle návrhu, který Petr schválil): nahoře semafor (vše v pořádku / hlavní problém, poslední zpráva, jak dlouho běží; když se neozývá, co udělat), 6 dlaždic (internet, Wi‑Fi signál, paměť, teplota, napájení, zařízení), pruhy za 24 h po hodinách (internet, data do aplikace, Bluetooth, zásuvky Tapo, kamery), malé grafy paměti a teploty, „Co se dělo“ (5 důležitých událostí), velká tlačítka restartu. Všechno ostatní (živé hodnoty s grafy, záznamy, černá skříňka, graf všech činností, teplota 7 dní, data po dnech, technické údaje) je dole sbalené v „Pro podrobné zkoumání“.

## 6.300 – 9. 12. 2026 (Raspberry 0.39)
- Nabíjení River ze soláru zásuvkou 8 (za měničem): jen tím, co solár dává navíc – baterie má vždy přednost. Hlídač
  říká, kdy smí (den, panely vyrábějí, solární baterie ≥ 98 #, chata jede ze soláru, nešetří se solár na odjezd);
  Raspberry zapne zásuvku při napětí baterie (Victron) ≥ 13,4 V a vypne ji, když je 3 min pod 13,1 V (panely na
  River nestačí) nebo když podmínky skončí; znovu nejdřív za 20 min. Hranice v Nastavení → River.
- Večer připomínka „☀️ Zítra se dá nabíjet River ze soláru – zapoj River na zásuvku 8“, když po dobití baterie zbude
  aspoň ~0,2 kWh; upozornění, když je zásuvka zapnutá a 10 min nic nebere (River nezapojená / plná).
- Šetření soláru na dlouhý odjezd se nezapne, když se solár do odjezdu nabije do plna i při běžném používání (utáhne den
  i noc – na jaře s delšími dny). Petr: „šetření má smysl, jen když solár neutáhne den a noc.“

## 6.299 – 9. 12. 2026
- Petr: „Dobíjení River nikdy nesmí oslabovat baterii – ta má vždy přednost, River jsou jen doplněk.“ Rada „☀️ Před
  odjezdem zapoj nabíjení River ze soláru“ se při šetření soláru na dlouhý odjezd neposílá (rozpor z PLAN_RADY.md vyřešen).

## 6.298 – 9. 12. 2026 – sjednocení rad (PLAN_RADY.md)
- O tom, co a kdy přepnout / nabít, rozhoduje jen plán okna (window_plan). Nová rada „přepni TEĎ“ je jen v plánu
  (s důvodem: šetříme solár / dobití do plna / plán s tím počítá) a jednou za den zpráva.
- Výhled dne už neskládá vlastní rady z plánu („přepni na solár – plán s tím počítá“, „šetrně přepni na River“,
  „vyrábí víc, než chata bere“, „můžeš přepnout na solár“) ani jejich zprávy – jen informuje a hlídá spodní hranici
  solární baterie (pojistka). Večerní „Kdy na River“ (druhý výpočet) už neradí ani neposílá upozornění. Obojí platí jako
  záloha, jen když plán chybí (chyba výpočtu).
- Obrázek ukazuje stejnou (nejdůležitější) radu jako dlaždice; dlaždice soláru nebere večerní výpočet, když je plán.
- Pojistky beze změny: spodní hranice solární baterie (50 / 45 #), noční „solár do rána nevydrží“, hlídání River.

## 6.297 – 9. 12. 2026
- Generátor: nová záložka „⛽ Benzín“ vedle „🔥 Lahve“ – benzín teď (nádrž, kanystry, spotřeba l/kWh, kolik kWh na plnou
  nádrž), energie z každého tankování (z generátoru / do River / v chatě), spálené litry, cena 1 kWh, benzín po měsících,
  seznam tankování. Úseky tvoří ručně zadaná tankování i dolití, které pozná generátor.
- Zásoba v kanystrech odečítá i dolití, které poznal generátor a nebylo zadané ručně.

## 6.296 – 9. 12. 2026
- Animace plánu: River se „nabíjela“ od teď, ale % jí nepřibývala – nabíjení se v průběhu počítá až od nejpozdějšího
  začátku, ale značka „nabíjí se“ se ukazovala hned. Teď značka i % od stejné chvíle; a ta chvíle je stejná jako v radě
  („začni nejpozději ve 20:00“), ne 21:31.
- Hlavní stránka: záložka Spotřeba před Výrobou.
- „Co Raspberry dělalo“: řádek „camsca“ → „Hledání kamer“ (hlídač zkracoval druh činnosti na 6 znaků).

## 6.295 – 9. 12. 2026
- Dlaždice Výhled radila „přepnout na solár? ano ✓“, i když se šetří solár na odjezd 12. 12. Když plán neměl platný výsledek
  (bylo potřeba nabíjet), dlaždice padala na výhled dne, který o šetření neví. Teď při šetření soláru vždy „ne – šetříme
  solár na …“.
- Průběh plánu (animace) za koncem plánu („dál odhad“) bral solár i při šetření soláru – teď ne.
- Plán při šetření soláru vynechával solár jen doma; na krátké „pryč“ před dlouhým odjezdem (10. 12. 6–12) ho použil.
  Teď se solár při šetření nebere nikdy do dlouhého odjezdu.
- Rada „nabij obě aspoň na 100 %“ → „nabij obě do plna“; web ukazuje stejný nejpozdější začátek jako upozornění.

## 6.294 – 9. 12. 2026
- Rada „nabij ČERV teď – poslední chvíle“ v 10:52, i když byl celý den čas. Příčina: vybral se nejmenší cíl (10 %), který
  vyjde se začátkem hned, a pro něj nejpozdější začátek – s tak malým cílem to vychází jen hned. Teď se porovná víc
  možností (nejmenší cíl, 50 %, 80 %, do plna, obě River do plna) a vybere se ta s nejpozdějším začátkem; při stejném
  začátku obě River (jedno nabíjení, levnější), pak menší nabíjení. Výpis „Nabíjení – možnosti“ v záznamu hlídače.

## 6.293 – 9. 12. 2026
- Odhad nádrže generátoru ukazoval 0 %, i když v ní bylo ~25 %: po vyjetí nádrže 6. 12. 16:11 se dolilo do plna, ale
  tankování nebylo zadané ručně, takže se počítalo od prázdné nádrže. Teď se použije i dolití, které pozná generátor
  (skok nahoru o 10 % a víc), když v té době není tankování zadané ručně: na 95 % a víc = do plna, jinak litry podle skoku.

## 6.292 – 9. 12. 2026
- Generátor se občas nepřipojí k Wi‑Fi (pomůže jeho restart). Nabíjení na tom nestojí: motor pozná Raspberry podle
  zásuvky 7, konec podle River, energie se počítá ze zásuvky 7 / příjmu River, nádrž z naučené spotřeby.
- Start: když nabíjení běží a generátor není na Wi‑Fi, řádek „ℹ️ Generátor není na Wi‑Fi – nevadí …“.
- Když se generátor znovu objeví, hlídač dopočítá mezeru: kolik mezitím vyrobil (kWh), kolik spálil (naučená spotřeba),
  motohodiny a jeho stav nádrže × náš odhad (data gen_gaps, záznam hlídače, řádek na Startu „Naposledy běžel bez Wi‑Fi…“).

## 6.291 – 9. 12. 2026
- „Vejde se nabíjení na Wi‑Fi?“ radilo uvolnit místo, i když nabíjení fungovalo. Příčina: limit opakovače 11 z nastavení,
  ale 7. 12. při nabíjení na něm bylo 12 zařízení a všechno šlo. Teď: limit = víc z nastavení a z toho, kolik zařízení na
  opakovači najednou skutečně bylo (7 dní). Naučené „co přibude“ platí podle posledních 4 nabíjení (staré záznamy jen
  7 dní). Za opakovačem se při nabíjení 7. 12. připojovalo i zařízení na .116 (MAC skrytá opakovačem) – co to je, nevím.
- Ze záznamu nabíjení 7. 12.: zásuvka 7 (40-AE-30-83-56-51, „P110“) i generátor (60-55-F9-C9-FC-90, „espressif“) jsou
  v hlavní síti.

## 6.290 – 9. 12. 2026 (Raspberry 0.38)
- Stránka 🍓 Raspberry: nová karta „🔍 Živě z Raspberry“ (přes prostředníka, odkudkoli; obnova každou minutu, jen když je
  stránka otevřená): stav, paměť, zátěž, teplota, napájení, internet, signál Wi‑Fi, výpadky internetu; grafy za 24 h
  (volná paměť, zátěž, signál Wi‑Fi); „Co Raspberry právě dělá“ – posledních 60 záznamů lidskou řečí (stejné za sebou
  sloučené, původní záznam rozbalitelný); černá skříňka z doby před posledním restartem; tlačítka „Restartovat program“
  a „Restartovat Raspberry“ s potvrzením.

## 6.289 – 9. 12. 2026 (Raspberry 0.37)
- 8. 12. se Raspberry po restartu routeru (~13:32) 3 h nepřipojilo k internetu („Temporary failure in name resolution“),
  pomohl až ruční restart. Raspberry 0.37 se opravuje samo: každou minutu zkouší internet; bez internetu po 2 min zapíše
  stav sítě (Wi‑Fi, adresa, brána, DNS, odpovídá router / internet) do černé skříňky, po 5 min se znovu připojí k Wi‑Fi,
  po 15 min vypne a zapne Wi‑Fi, po 30 min se restartuje (nejvýš 1× za 2 h).

## 6.288 – 6. 12. 2026 (Raspberry 0.36)
- Černá skříňka po výpadku ve 20:4x: Raspberry se samo restartovalo (běží 0 h), napájení v pořádku (throttled 0x0), jádro
  bez chyb. Před výpadkem: příkaz nft nestihl doběhnout (19:56), spadlo spojení s prostředníkem a GitHubem (20:23–20:28) –
  systém zpomaloval. Příčina zatím neznámá.
- Oprava chyby z Raspberry 0.31: Bluetooth každých 30 min padal na „Ble nemá st“ a znovu se spouštěl.
- Černá skříňka teď každých 5 min zapisuje i volnou paměť, swap, paměť programu, zátěž a počet vláken – při dalším
  výpadku uvidíme, jestli nedochází paměť.

## 6.287 – 6. 12. 2026 (Raspberry 0.35)
- Raspberry 6. 12. kolem 16:55 zamrzlo (zelená LED pravidelně blikala) a po restartu nebylo vidět proč – záznam se kvůli
  šetření SD karty drží jen v paměti. Raspberry 0.35 má „černou skříňku“: každých 5 min přepíše malý soubor posledními
  řádky záznamu, chybami jádra a stavem napájení; po restartu ho pošle hlídači a ten ho vypíše.
- Raspberry hlídá podpětí (slabé napájení) – nové upozornění „⚡ Raspberry má slabé napájení“ (i v noci).
- „🍓 Raspberry se neozývá“ bere novější z hlášení a balíku dat (každých 10 min), ozve se po 25 min ticha a už neskáče
  (6. 12.: 17:01 přišlo, 17:02 zmizelo, 17:05 znovu).

## 6.286 – 6. 12. 2026
- Databáze: zařízení, které v posledních 15 min odpovědělo jen někdy (notebook – Windows často neodpovídá na ping), nebo je
  teď v seznamu routeru, je 🟢 a „naposledy“ odpovídá. Dřív bylo šedé, i když bylo v síti.
- Opakovač (AA-42-…) už nemá poznámku „soukromá MAC = telefon / tablet / PC“ – jeho MAC tak jen vypadá.

## 6.285 – 6. 12. 2026
- Databáze a seznamy Wi‑Fi: některá zařízení byla dvakrát i třikrát (opakovač .120, Flip .116, notebook .195) – Raspberry
  dřív zařízení vedlo pod jinými klíči a staré záznamy zůstaly. Teď se stejné zařízení (IP + MAC) ukáže jen jednou,
  ten čerstvější záznam.

## 6.284 – 6. 12. 2026
- Router sám (192.168.0.1) byl v databázi a v „Ve které síti“ mezi zařízeními hlavní sítě a ve všech počtech. Není to
  připojené zařízení (v seznamu klientů routeru není) – teď je v databázi zvlášť jako „📡 Router M7000 sám“, do seznamů
  sítí, grafů a počtů se nepočítá. V „Zařízení – signál a dosažitelnost“ zůstává (je dobré vědět, jestli odpovídá).

## 6.283 – 6. 12. 2026
- Chyba: jména zařízení (✎) se ztrácela. Web ukládal celý seznam jmen z dat v telefonu; když se mezitím data obnovila
  z hlídače (starší seznam), přepsal jména zadaná mezitím. 6. 12. 11:25–11:32 tak zmizela 4 jména. Oprava: ✎ teď mění jen
  to jedno jméno v aktuálním souboru nastavení. Ztracená jména obnovena: (3) CERV. ECFLW 220V (R), VCHOD camera,
  chata-pi, IN CAMERA.

## 6.282 – 6. 12. 2026 (Raspberry 0.34)
- Raspberry 0.34 čte skutečnou MAC zásuvek a světel Tapo přímo od Tapa – v databázi i v seznamech je pak správná MAC a jméno
  i za opakovačem, bez mapy opakovače (poznámka „MAC hlásí Tapo samo“).
- Tlačítko „📋 Vložit mapu opakovače“ má vedle „?“ – co to je, kdy a jak.

## 6.281 – 6. 12. 2026
- Databáze zařízení: celá aktuální IP hned vedle MAC; poznámka sama pozná router (adresa .1), opakovač (adresa opakovače)
  a výrobce TP-Link (začátek MAC 10-5A-95).

## 6.280 – 6. 12. 2026
- Wi‑Fi: nová karta „📋 Databáze zařízení Wi‑Fi“ – tabulka všech zařízení rozdělená na hlavní síť a opakovač: jméno (✎),
  MAC, teď odpovídá / ne, naposledy viděno, IP, jak se hlásí, poznámka (Tapo, Raspberry, soukromá MAC = telefon/PC,
  jen v seznamu routeru, jen na mapě opakovače).
- Mapa opakovače (nastavení `opak_mapa`, tlačítko „📋 Vložit mapu opakovače“): skutečné MAC zařízení za opakovačem
  (Raspberry vidí jen MAC opakovače). Předvyplněno z mapy z 5. 12. Jména se u nich pamatují podle skutečné MAC.

## 6.279 – 6. 12. 2026
- Wi‑Fi seznamy (Ve které síti, Vejde se nabíjení?, Zařízení – signál a dosažitelnost, Co je připojené k routeru): u každého
  zařízení je vždy vidět MAC adresa pod jménem; jméno jde vždy přepsat ✎. Zařízení za opakovačem mají v síti MAC opakovače –
  u nich je napsané „MAC skrytá opakovačem“ s adresou, podle které je najdeš v mapě opakovače.

## 6.278 – 6. 12. 2026
- Prostředník (Cloudflare) hlídá ticho Raspberry: každých 10 min; když Raspberry přes 15 min neposlalo balík, spustí hlídač
  sám. Dřív hlídač spouštělo jen Raspberry a rozvrh GitHubu (v noci 6. 12. 1× za 3,5 h) – upozornění chodila pozdě.
  Potřebuje tajemství RELAY_GH_TOKEN (zadá Petr; jen „Actions: čtení a zápis“ pro chata-hlidac).

## 6.277 – 6. 12. 2026
- „🍓 Raspberry na chatě se neozývá“ bylo doporučení (kategorie 2) – v nočním klidu se neposílalo. Raspberry je teď jediný
  zdroj dat (solár, teploměry, zásuvky), proto kategorie 1 – přijde i v noci. Text bez Flipu. (6. 12. Raspberry mlčelo
  od ~00:06 a upozornění nepřišlo.)

## 6.276 – 6. 12. 2026
- Živý obrázek: po přepnutí na ČERV ukazoval napájení ze ŽLUTÉ (karta EcoFlow už ŽLUTOU ukazovala vypnutou). Příčina: obrázek
  bral napájecí River z hlídače (pozná ji až při dalším běhu), karta z EcoFlow hned. Teď: když dává 230 V právě jedna River,
  napájí chatu ona; vypnutá River chatu nikdy nenapájí. Spolu s 6.275 (230 V jiné River se nekreslí do chaty) to vypadalo
  jako „obě“.

## 6.275 – 5. 12. 2026
- Živý obrázek: chata přepnutá na ČERV, ale tok do chaty šel i ze ŽLUTÉ. Příčina: River, ze které chata nejede, ale hlásí
  výstup 230 V (> 2 W), se kreslila stejnou cestou jako River → chata. Teď do chaty vede jen River, ze které chata jede;
  u druhé zůstane jen štítek „230 V … W“.

## 6.274 – 5. 12. 2026
- Vráceno z 6.273: plán zase smí přepnout z River na River hned, když tím budou River k oknu generátoru vybité podobně
  (nabíjí se obě najednou = levnější). Petr: „je mi jedno, jestli přepnu teď nebo za 3 h“. Žádné pravidlo tomu nebránilo –
  bránila jen změna 6.273.
- Jedna rada místo dvou: „kdykoli do 00:00 přepni na River ČERV – ŽLUT dojde ~02:24“. „Výhled dne“ totéž „teď“ neradí
  (pojistka z 6.273 zůstává). Obrázek ukazuje „⏰ do 00:00 zapoj ČERV“, animace „přepni na ČERV – kdykoli do 00:00“.

## 6.273 – 5. 12. 2026
- Obrázek „přepoj na ČERV“ × dlaždice „před spaním“. Příčina: dva výpočty. Plán okna chtěl přepnout z ŽLUT na ČERV hned
  (obě River víc vybité k oknu generátoru), rada „ŽLUT dojde ~02:38, to spíš“ říkala nejpozději před spaním, a „Výhled dne“
  z plánu udělal „přepni na River ČERV“ teď. Obrázek ukazuje radu „teď“, dlaždice tu s nejvyšší prioritou.
- Oprava v plánu (jedno místo pro všechno): z River, na které chata jede, na jinou River plán přepíná až na začátku spaní /
  odjezdu (= „před spaním“) – podle dřívějších pravidel 5.280 a 6.68. Jen když to tak nevyjde, smí dřív. Obrázek, animace,
  dlaždice i upozornění pak berou stejný čas.
- Pojistka: když plán radí přepnutí s časem, „Výhled dne“ totéž neradí „teď“.

## 6.272 – 5. 12. 2026
- „Vejde se nabíjení?“: když je poslední kontrola Wi‑Fi z Raspberry starší než 25 min (např. při aktualizaci Raspberry), nepočítá se – dřív to vyšlo „opakovač 0 ✓“, což nebyla pravda.

## 6.271 – 5. 12. 2026
- Oprava: limit opakovače z nastavení se četl jako „11.0“ a převod na celé číslo selhal → vždy se použilo 8 (stejně i dřív). Teď platí číslo z nastavení.
- Hlídač vypisuje stáří poslední kontroly Wi‑Fi a kolik zařízení odpovídá (pro hledání, proč opakovač ukazoval 0).

## 6.270 – 5. 12. 2026
- Wi‑Fi: opakovač byl v seznamu dvakrát (.120 a .147). Příčina: opakovač vydává všechna zařízení za sebou pod svou MAC (AA-42-A1-05-73-3B), takže .147 není opakovač, ale EcoFlow River za ním (mapa sítě opakovače: ecoflow 24-EC-4A-80-8A-B4).
- Raspberry 0.33: síť každého zařízení podle MAC v tabulce sousedů (MAC opakovače = za opakovačem, jinak hlavní síť) – už se nehádá jen ze seznamu routeru. Adresa opakovače z nového nastavení `opakovac_ip`.
- Hlídač a web: síť po 15 min (`nh`) z Raspberry má přednost; počty, graf „ve které síti“ a „Vejde se nabíjení?“ ji používají.
- `opakovac_limit` 8 → 11: opakovač měl najednou 11 zařízení, údaj 8 (TP-Link pro V6) pro tento kus neplatí.

## 6.269 – 5. 12. 2026
- 📶 Raspberry 0.32: zařízení za opakovačem se v síti ukazují pod jeho MAC (Petr: .120 i .147 = aa:42:a1:05:73:3b) – rozlišují se podle IP (dřív splynula do jednoho a obě se jmenovala „opakovač“). Opakovač = adresa, kterou pro jeho MAC hlásí router. Jméno ✎ u nich podle IP; do hlavní sítě se počítají jen podle IP.

## 6.268 – 5. 12. 2026
- 🍓 Raspberry 0.31: Bluetooth v grafu činností červeně jen když chybí teploměr, nebo Victron, zatímco měnič běží (zásuvka měniče bere proud). Když chata jede z River a měnič je vypnutý, Victron nevysílá – to chyba není (dřív samá červená). Hlídač už Bluetooth neporovnává s Flipem.

## 6.267 – 5. 12. 2026
- 🍓 Nahoře vedle ⚡ tlačítko Raspberry → Raspberry na chatě a Wi‑Fi, záložka Raspberry. ⚡ Načíst je jen ikonka (stejně velké jako ostatní tlačítka). Detail se jmenuje „🍓 Raspberry na chatě a Wi‑Fi“.

## 6.266 – 5. 12. 2026
- 🔥 Bublina „zatop“ (i „hrnec na kamna“) v obrázku otevře Teploty → Chladnutí přímo na kartě Topení s tlačítkem „Zatopil jsem“ (zvýrazněná). Dřív otevřela záložku Data, kde tlačítko není.

## 6.265 – 5. 12. 2026
- Systém bez Flipu: žádné „nahraj Flip 1.9.30“; „Raspberry mlčí“ místo „Flip (brána) mlčí“; u zásuvek a routeru „Raspberry“ a bez rad k verzi Flipu.

## 6.264 – 5. 12. 2026
- ⚡ Načíst bez Flipu: Raspberry 0.30 po zprávě -wake pošle balík dat hned; hlídač na něj počká (nejvýš 60 s) a počítá z čerstvých dat.

## 6.263 – 5. 12. 2026
- 💻 Zásuvka 9 = „Práce“ (PC a nabíjení): vlastní statistiky od 5. 12. 17:15 (dřívější energie patřila nabíjení Flipu) – 🏠 V chatě: teď / dnes / celkem, graf 48 h a po dnech; v obrázku v pokoji místo Flipu monitor 💻 „Práce X W“. Nastavení zasuvka_prace, prace_od.
- Konec Flipu: zásuvka Flipu prázdná (nabíjení Flipu se neřídí), hlídání Brány vypnuté, zásuvky, které musí být vidět: 1, 4, 5.

## 6.262 – 5. 12. 2026
- 🍓 S daty z Raspberry: v záhlaví „Raspberry před X min · verze · CPU °C“ místo Flipu; dlaždice „Raspberry na chatě a Wi‑Fi“ (záložky Wi‑Fi a Raspberry – bez Flipu dřív zmizela celá); dole verze Raspberry místo „Flip stará verze“ (červeně).
- Verze hlídače dole červeně jen když zůstává pozadu přes 20 min (web bývá o jeden běh napřed).

## 6.261 – 5. 12. 2026
- 📶 Dlaždice Brána a Wi‑Fi: řádek „router X/10 · opakovač Y/8“ (oranžově 1 místo, červeně plno; „na nabíjení se nevejde“).
- Hlídač se sám učí, co se při nabíjení připojí a kam (zařízení, která před Startem v síti nebyla; počítá se, v kolika nabíjeních) – naučené má přednost před nastavením nabijeni_wifi.
- Nastavení → Brána a Wi‑Fi: limit opakovače, co při nabíjení přibude, MAC opakovače. Rámeček „Vejde se nabíjení?“: odkud to ví a kolik zařízení bylo na opakovači najednou nejvíc (7 dní).

## 6.260 – 5. 12. 2026
- 📶 Generátor → Start: nad tlačítky Benzín / Plyn stav Wi‑Fi – „vejde se ✓“, nebo červené „nejdřív uvolni místo!“ s proklikem rovnou na rámeček „Vejde se nabíjení?“ (Wi‑Fi a data, zvýrazněný).
- Bublina generátoru říká, co udělat (pusť / vypni / dolij / vyměň lahev), ne jen „generátor“.

## 6.259 – 5. 12. 2026
- 🐞 Bublina „generátor“ v obrázku: byla to rada „před nabíjením uvolni místo na Wi‑Fi“ (zmiňuje generátor) a obrázek ji četl jako úkol pro generátor; navíc se ukazovala, i když se nabíjet nemělo. Rada jen když se nabíjení blíží; obrázek ji neukazuje (je v „Co teď udělat“).

## 6.258 – 5. 12. 2026
- 🍓 Krok 7c (přechod z Flipu): Raspberry 0.29 – nabíjení routeru (zásuvka 5, pravidla Brány, pojistka 2 h; dokud jede Flip jen zkusmo) a hodinová historie zásuvek do -tp-hist (1× denně). Hlídač: nastavení „zdroj_dat“ (Flip / Raspberry, Nastavení → Systém) – s Raspberry čte hlídač balíky Raspberry místo Flipu, upozornění „Brána neposílá“ vypnuté (hlídá „Raspberry se neozývá“), porovnání s Flipem se vypne. Činnosti „Nabíjení routeru“ a „Historie zásuvek“ v grafu Raspberry.

## 6.257 – 5. 12. 2026
- 🔌 Vejde se nabíjení na Wi‑Fi? Teď v hlavní síti (router, max 10) a na opakovači (opakovac_limit 8 – TP-Link pro TL-WA850RE V6, u V7 neověřeno) + co při nabíjení přibude (nabijeni_wifi: zásuvka 7 a generátor na EXT, zásuvky River na hlavní – jen co teď v síti není). Když se nevejde a plán radí nabít / dal jsi Start → upozornění „Před nabíjením uvolni místo“ s tím, co jde odpojit; rada v „Co teď udělat“; karta v Wi‑Fi a data.

## 6.256 – 5. 12. 2026
- 🔎 Raspberry 0.28: každých 30 min projde celou síť (ARP) – najde i zařízení, která neznáme (např. telefon jen na EXT); kdo nereaguje na ping, ověří se ARP. Web: „neznámé .x“, pojmenování ✎ i přímo v diagnostice.

## 6.255 – 5. 12. 2026
- Diagnostika: opakovač (EXT) zeleno‑tyrkysově místo oranžové (byla skoro stejná jako červená „neodpovídalo“).

## 6.254 – 5. 12. 2026
- 📶 Diagnostika: „Ve které síti“ – hlavní síť (v seznamu routeru, počet z 10) a opakovač EXT (odpovídá, v seznamu routeru není), se jmény; časová osa „Kdo byl kdy ve které síti“ (24 h, jako světla) a graf počtu zařízení v obou sítích.

## 6.253 – 5. 12. 2026
- Diagnostika Wi‑Fi: Raspberry ukazuje svůj vlastní signál; vysvětlení, že sílu signálu hlásí jen zásuvky a světla Tapo (ostatní „signál neposílá“).

## 6.252 – 5. 12. 2026
- Raspberry 0.27: opakovač pro diagnostiku podle MAC z nastavení (opakovac_mac = AA-42-A1-05-73-3B) – jeho IP ze seznamu routeru nebo ARP; v seznamu zařízení jako „opakovač“.

## 6.251 – 5. 12. 2026
- 🔎 Diagnostika Wi‑Fi (Raspberry 0.26): signál zásuvek a světel Tapo (RSSI), dosažitelnost všech zařízení po 5 min (Tapo port 80, ostatní ping), po 30 min signál hlavní sítě a EXT, ztráta paketů k routeru a opakovači, okolní sítě a kanály. Flip → Wi‑Fi a data: závěry (slabý signál, teď neodpovídá, víc zařízení vypadlo najednou, rušení, router plný), zařízení s pruhem 7 dní, grafy ztráty a signálu, tabulka sítí. Činnost „Kontrola Wi‑Fi“ v grafu Raspberry.

## 6.250 – 5. 12. 2026
- ✎ Zařízení na routeru jdou pojmenovat (podle MAC, nastavení rt_jmena) – vlastní jméno má přednost.

## 6.249 – 5. 12. 2026
- 📶 Raspberry 0.25 čte z routeru i seznam připojených zařízení (jméno, MAC, IP; 1× za 30 min). Flip → Wi‑Fi a data → „Co je připojené k routeru“: 🟢 teď / ⚪ dřív, naše jméno podle IP (zásuvky a světla Tapo), pruh kdy bylo které připojené (7 dní).

## 6.248 – 5. 12. 2026
- 📶 Zařízení připojená k routeru M7000 (limit 10): Flip → Wi‑Fi a data → řádek „X z 10“ (10 = plný, generátor ani zásuvka 7 se nepřipojí) a graf za 7 dní. Počet z Flipu, jinak z Raspberry.

## 6.247 – 5. 12. 2026
- Raspberry 0.24: zařízení Tapo odpovídá, ale přihlášení nejde (zásuvka 7: handshake1 HTTP 403) → zapíše se do výpisu (1× za 30 min).

## 6.246 – 5. 12. 2026
- 📶 Raspberry 0.23 (Petr: „generátor nejde připojit na Wi‑Fi“ – Raspberry prohledávalo celou síť každých 20 s a přihlašovalo se ke všem Tapo): zásuvku generátoru hledá jen od Startu, než naskočí – 1× za minutu a jen na nových adresách (známá zařízení nepřihlašuje); pak už jen její adresa. Zásuvka generátoru bez proudu prohledání nespouští. Prohledání sítě 8 adres najednou (dřív 32).

## 6.245 – 5. 12. 2026
- 💡 Animovaný plán: malá River (12V světla) – obvyklý denní odběr (medián 14 dní) rozložený na tmu, kdy jsi doma a vzhůru; % klesá, tok „12 V“ svítí; nabíjí se, když běží generátor. Živý obrázek dál ukazuje skutečný stav.

## 6.244 – 5. 12. 2026
- 🐞 Animovaný plán: nabíjení z generátoru „běželo“ hodiny – nabíjená River napájela chatu, držela se na 99,x % a konec nabíjení čekal na 100 %. Plná = 99 %.
- Animovaný plán: s radou nabít se nabíjejí všechny velké River, které nejsou plné (Petr: „vždy nabíjíme obě“).
- Log: rychlost nabíjení River a průběh plánu po 30 min (kontrola).

## 6.243 – 5. 12. 2026
- 🔌 Upozornění: chata jede z River a měnič Victron je přes hodinu zapnutý → „vypni ho“ (bere ~12 Ah/den ze solární baterie, kazí ranní kontrolu).
- Bublina v animaci: červená (akutní) výrazněji odlišená od oranžové.

## 6.242 – 5. 12. 2026
- 🐞 Plán podle okna generátoru: nabíjení River se počítá v čase – do začátku nabíjení chata River vybíjí. Dřív se River „nabila“ hned a „začni nejpozději“ byl jen konec okna − doba nabíjení (ŽLUT 13 %, došla by ve 12:57, rada „začni ve 20:00“). Teď nejpozdější začátek, se kterým plán opravdu vyjde. Animovaný plán nabíjí od tohoto času, ne hned.
- 🐞 Bublina v animaci: River za slovesem (přepoj na ČERV) místo River, o které se jen mluví; černé písmo i na červené.
- River dochází: rada říká kam („přepoj chatu na River X“ / „přepni na solár“ / „pusť generátor“); při šetření soláru generátor (solár jen v nouzi).
- Kontrola přesnosti: velká odchylka bez opravy = prázdný oranžový kroužek „čeká na další ráno“ (dřív zelená tečka).

## 6.241 – 5. 12. 2026
- 🐞 Rozvrh pro Raspberry (světla, vítání, generátor, kamery, upozornění) se od 6.234 (4. 12. 21:07) neposílal – omylem smazaný řádek. Opraveno.

## 6.240 – 5. 12. 2026
- ☀️ Šetření soláru na dlouhý odjezd (Petr: „základní funkce dlouhého plánu“): odjezd za 2–7 dní, kterému žádná River nestačí → hlídač začne solár šetřit nejpozději, jak to jde, aby se do odjezdu nabil do plna i při výrobě o 40 % nižší než předpověď (solar_setrit_rezerva_pct). Do odjezdu plán doma solár nepoužívá, rady „přepni na solár“ mlčí, na soláru → „přepni na River“. Dlaždice Plán + Solár: „šetříme solár na … – nezapojuj ho“, jedna zpráva při začátku.

## 6.239 – 5. 12. 2026
- 🔌 Chata na River = měnič na solární baterii vypnutý (Petr: „vždy“): plány (okno generátoru, nepřítomnost, přebytek při odjezdu, 7 dní) už při chatě na River neodečítají měnič naprázdno (6 W ≈ 150 Wh/den), jen desulfátor – stejně jako noční předpověď.

## 6.238 – 5. 12. 2026
- ☀️ Plán na 7 dní – solár (jen info): když ho do odjezdu nezapojíš (chata doma na River), kdy bude podle předpovědi plný, kolik # bude mít při odjezdu a jestli úsek utáhne. I v upozornění „žádná River nevydrží“. Předpověď se vyžaduje jen na dny, kdy do konce úseku svítí slunce.

## 6.237 – 5. 12. 2026
- 📅 Plán na 7 dní: dlouhé úseky pryč (aspoň 4 h) za 2–7 dní – vydrží plně nabitá River? Graf potřeba × River v Plánu (Jsem pryč), dlaždice ⚠, jednou upozornění na úsek, kterému nic nestačí.
- 🏠 Vlastní spotřeba, když jsem pryč: medián odběru chaty v úsecích pryč za 30 dní (bez první hodiny po odjezdu); plán ji používá ve všech úsecích pryč (8 dní). Málo dat → jako doma.

## 6.236 – 5. 12. 2026
- 📶 Raspberry 0.22: počítadlo dat jen pro internet (nftables) – provoz v síti chaty (Tapo, River, kamery) se nepočítá; web ukazuje „Data přes internet“. Když nftables chybí, počítá dál celé Wi‑Fi a hlásí to (písmeno n).

## 6.235 – Raspberry 0.21 (5. 12. 2026)
- 🍓 Světlo „(S2) ložnice“ je jen jedno – při přepnutí River dostalo jinou IP (.150 → .151), proto se řídíme jménem (Petr). Balík dat z Raspberry: když zařízení na své adrese neodpovídá, hned prohledá síť (nejvýš 1× za 5 min) a přečte znovu podle jména – jako Flip.

## 6.235 – Raspberry 0.20 (5. 12. 2026)
- 🍓 Porovnání balíku dat s Flipem (ráno): Raspberry nevidělo světlo „(S1) pokoj“ a z dvou světel „(S2) ložnice“ (.150 a .151) jen jedno. Hledání zařízení Tapo teď zkusí přihlášení dvakrát (světlo zrovna obsluhuje Flip / odpovídá pomalu), zařízení se stejnou značkou ponechá obě (povel přepne všechna) a zařízení, které jednou neodpoví, ponechá ještě 2 h (dřív zmizelo do dalšího hledání).
- Victron: Raspberry i Flip měří naprázdno 0 VA (špička 0) – 66 W u Flipu doplňuje hlídač ze zásuvky; porovnání teď ukazuje i špičku.

## 6.235 – 4. 12. 2026 (Raspberry 0.19)
- 🍓 Krok 7a: Raspberry každých 10 min (při generátoru po 2 min) skládá stejný balík dat jako Flip – zásuvky a světla Tapo (zapnuto, W, Wh dnes, nedostupné), teploměry, Victron (průměr / špička od minulého balíku, napětí, stav, alarm) – a posílá ho přes prostředníka (posledních 20). Hlídač ho zatím jen porovnává s Flipem (výpis v běhu, na webu v kartě Raspberry řádek „Balík dat (proti Flipu)“).
- Krok 7b: router M7000 – Raspberry se přihlašuje jako Flip (šifrované rozhraní, ověřeno na napodobeném routeru), baterie, nabíjení, data; heslo správce zadá Petr „curl … | sudo bash -s router“. Zatím 1× za 30 min (router dovolí jen jedno přihlášení správce).
- Graf činností: řádky Balík dat a Router M7000 s popisem.

## 6.234 – 4. 12. 2026
- 🌡️ Raspberry v krabičce (Petr): teplota procesoru se ukládá z každého hlášení (7 dní) – graf v kartě 🍓 Raspberry (■ 80 °C zpomaluje, ■ 75 °C upozornění); upozornění „🍓 Raspberry se přehřívá“ nad pi_teplota_max (75 °C), konec o 10 °C níž.
- Záznam běhu: výpis činností Raspberry za 6 h (Bluetooth, aktualizace, kamery, upozornění).

## 6.233 – Raspberry 0.18 (4. 12. 2026)
- 🍓 Graf činností: Bluetooth červeně hned po každém restartu („teploměry 4/6“) – teploměry vysílají jen jednou za pár minut, souhrn se teď zapisuje až po 10 min poslouchání. Aktualizace červeně „URLError“ hned po restartu (síť ještě nenaběhla) – teď 3 pokusy po 20 s, krátký výpadek sítě šedě, červeně až když nejde 3× po sobě.

## 6.233 – 4. 12. 2026 (Raspberry 0.17)
- 🚨 Krok 6: rychlá upozornění přímo z Raspberry (do minuty, bez GitHubu): ⚡ chata bez 230 V déle než 1 min / ✓ zase má (pravidla jako Flip; nově si pamatuje, že chata jela z River, i když odpovídá okruh – jinak se výpadek při vypnutém měniči nepoznal), ⚠️ alarm měniče (Victron přes Bluetooth) / ✓ konec, ⛽ generátor se během nabíjení zastavil (zásuvka 7 zmizela nebo motor stojí, přestalo se nabíjet aspoň 60 s, River nejsou plné, nebyl Stop). 230 V a měnič jen jako záloha, dokud je Flip připojený k prostředníkovi (prostředník to Raspberry hlásí). Hlídač posílá v rozvrhu zásuvky River a generátoru. Graf činností: řádek Upozornění.

## 6.232 – 4. 12. 2026 (Raspberry 0.16)
- 📷 Krok 5: kamery Tapo podle přítomnosti – pryč všechny zapnuté; doma vzhůru režim soukromí; doma a spíš (spaní → vstávání) zapnuté jen noční (Petr: IN CAMERA a VCHOD, OKO ne). Hlídač posílá Raspberry okna „pryč“ a „spaní“ (rozvrh -pis „cam“), příjezd / odjezd z polohy telefonu Raspberry uplatní hned. Raspberry kamery najde v síti samo podle jména (IP se může měnit), přepíná přes pytapo (samostatný proces). Nastavení: kamery, kamery_noc. Graf činností: řádky Kamery a Hledání kamer; karta Raspberry: stav kamer.

## 6.231 – Raspberry 0.15 (4. 12. 2026)
- 🍓 Bluetooth na Raspberry poslouchá od 17:52: Pokoj, Ložnice, Lednice, Outdoor sedí s Flipem (±0,3 °C). Baterie a Koupelna – slyší, ale nepřečte; Victron neslyší. Raspberry teď posílá k ladění sílu signálu, ukázku nepřečtené zprávy (vysílá se volně, klíč ne) a jestli od MAC Victronu vůbec něco slyší.

## 6.231 – Raspberry 0.14 (4. 12. 2026)
- 🍓 Bluetooth na Raspberry byl vypnutý („No powered Bluetooth adapters found“) – Raspberry ho teď samo odblokuje (rfkill) a zapne; i instalace to dělá.

## 6.231 – 4. 12. 2026
- 🐞 Obrázek ukazoval „⇄ zapoj ŽLUT“ jako úkol na teď, i když rada (a plán) říká „před spaním (do 00:00)“ – čas byl v závorce a ta se při čtení rady vynechávala (Petr: „protichůdné, je to chyba“). Teď hlídač u rad s časem posílá i čas (at) a obrázek ukáže „⏰ 00:00 zapoj ŽLUT“; bez něj se čas „(do HH:MM)“ bere i ze závorky.
- 🐞 Přehled (Večerní kontrola) svítil oranžově, i když byly všechny 🔴 body odškrtnuté „řeším“ – teď oranžově jen dokud nějaký zbývá.

## 6.230 – 4. 12. 2026
- 💧 Suchý vzduch (Petr): rada „dej na kamna hrnec s vodou“ jen když se topí (stav „topí se“ / „zatopeno“ – bez topení hrnec nedává smysl; když teplota klesá, vlhkost stoupá, takže se nepotká se „zatop“).
  - Hlídač si nově ukládá vlhkost (body po 10 min) a z posledních 2 h předpovídá, kdy klesne pod hranici (vlhkost_min); do 3 h → rada v plánu půl hodiny předem.
  - Upozornění v telefonu (místo jen řádku v souhrnu), když je sucho teď nebo do 30 min; nejvýš 1× za 6 h; tlačítko „💧 Hrnec je na kamnech“ → 6 h klid (i na webu v kartě Teploty a Topení).
  - Obrázek: postava nese hrnec s vodou (pára), dojde ke dveřím chodby a vejde dovnitř; bublina „💧 hrnec na kamna“.

## 6.229 – 4. 12. 2026
- 🍓 Graf „Co Raspberry dělalo“: nový rozsah 6 h (před 24 h a 7 dní) – popisky po hodinách, ať jsou vidět jednotlivé činnosti (Petr).

## 6.228 – 4. 12. 2026
- 🎨 Obrázek chaty: na oranžových bublinách (rada postavy, ranní kontrola #, světla) černé písmo místo bílého – lepší kontrast (Petr). Na červené a zelené zůstává bílé.

## 6.227 – 4. 12. 2026 (Raspberry 0.13, Brána 1.9.30)
- 🍓 Krok 4: Raspberry trvale poslouchá Bluetooth – teploměry Xiaomi (MiBeacon, AES-CCM) a měnič Victron (Instant readout, AES-CTR), dekódování stejné jako ve Flipu (ověřeno na stejných datech). Každých 5 min pošle hodnoty přes prostředníka („pib“); hlídač je zatím jen vypisuje vedle hodnot z Flipu (souběžný provoz), web je ukazuje v kartě 🍓 Raspberry (řádek Bluetooth, v závorce Flip).
- Brána 1.9.30: tlačítko „🍓 Předat klíče Raspberry“ – najde Raspberry v síti chaty (port 8099) a pošle mu klíče teploměrů a Victronu zašifrované klíčem prostředníka (AES-GCM); mimo chatu nic neodejde. Raspberry je uloží do /etc/chata-pi/ble.json (600).
- Graf činností Raspberry: nové řádky „Bluetooth“ a „Klíče od Flipu“ s popisem. Hlášení Raspberry: „chybí“ b (balíček python3-bleak), k (klíče). Automatická světla se podle nich nepřepínají.

## 6.226 – 4. 12. 2026
- ⚡ Strop nabíjecího výkonu velkých River 870 W (dřív 940 W) – stejně jako v aplikaci EcoFlow (Petr: „v aplikaci je nejvíc 870 W“; 940 W je údaj pro americkou verzi 100–120 V). Platí pro hlídač i Raspberry (dostává ho v rozvrhu).

## 6.225 – 4. 12. 2026 (Raspberry 0.12)
- 🍓 Raspberry při rozdělování výkonu odečítá i jiný odběr z generátoru (generátor dává víc, než berou River – ztráty, spotřebič) jako hlídač; dávalo Žluté o ~100 W víc než hlídač (760 vs 650 W). River bez spojení se už neodečítají dvakrát (jsou v tom rozdílu) – ani u hlídače.

## 6.224 – 4. 12. 2026 (Raspberry 0.11)
- 🍓 Krok 3B: výkon River při nabíjení z generátoru řídí Raspberry na chatě – každých 10 s čte River a generátor z EcoFlow (trvalé spojení jen během nabíjení) a nastavuje výkony stejnými pravidly jako hlídač (rozpočet podle paliva, podle toho, kolik které River chybí, min/max, plná / nezapojená River → klidový výkon, River bez spojení s ručním výkonem, výpadek 90 s, konec → klidový výkon, pojistka „bere málo“).
- Hlídač podklady posílá v rozvrhu (-pis „gen.c“) hned během nabíjení; stav řízení chodí přes prostředníka („pig“). Když Raspberry řídí, hlídač výkon nenastavuje – jen v záznamu běhu vypíše, co by nastavil (kontrola). Když se Raspberry 75 s neozve, řídí zase hlídač.
- Web: v kartě ⚡ Výkon generátoru „Výkon River teď nastavuje Raspberry“; v grafu činností Raspberry nový řádek „Výkon River“ s popisem; v Nastavení → Generátor přepínač „Řídí Raspberry“ (vypnuto = řídí hlídač).

## 6.223 – 4. 12. 2026 (Raspberry 0.10)
- ⛽ Stop na webu teď opravdu zastaví nabíjení: Raspberry hned vypne zásuvku 7 (záloha přes Flip), motor doběhne bez zátěže. Hlídač ji pak „bez zátěže“ znovu nezapíná – znovu se zapne až po dalším Startu.

## 6.222 – 4. 12. 2026
- ⛽ Nabíjení z generátoru: výkon generátoru se bere z EcoFlow (čte se každých 30 s spolu s River), údaj zásuvky přes Flip jen když je čerstvý (do 2 min). Dřív starý údaj zásuvky (1748 W) proti novým údajům River vyšel jako „neznámý odběr“ ~870 W a River dostaly jen zbytek (340 + 500 W).

## 6.221 – 4. 12. 2026
- 🔕 River bez spojení s EcoFlow během nabíjení: když u ní zadáš výkon na webu („Nastavil jsem“), poplach už nechodí každou minutu – jen klidná připomínka jednou za 30 min, dokud se nepřipojí.

## 6.220 – 4. 12. 2026
- 🔋 Ranní oprava # (Petr): až když dvě rána po sobě ukážou odchylku stejným směrem – jedna aspoň 10 %, druhá aspoň 7 % (nastavení ranni_kontrola_pct, ranni_kontrola2_pct). # se opraví o průměr obou odchylek. Float opravuje vždy hned. Velká odchylka bez opravy je vidět jako „čeká na další ráno“.

## 6.219 – 4. 12. 2026
- 🔥 Tlačítko **Zatopeno** (karta Teploty, řádek „Zatop“ a upozornění ntfy): po zmáčknutí 2 h žádné „zatop“ – v upozorněních, na obrázku ani v plánu. Jakmile teplota začne stoupat, platí běžné „topí se“.

## 6.218 – 4. 12. 2026
- Raspberry 0.9 (Petr: „zásuvka 7 nemá proud, dokud neběží motor – zapni ji hned, jak se přihlásí na Wi‑Fi“): po Startu Raspberry každé 3 s zkouší zásuvku 7; jakmile je vidět (motor běží, zásuvka naskočila a přihlásila se), zapne ji. Zmizí-li (motor stojí) a znovu se objeví, zapne ji znovu. Čekání 25 s a sledování motoru přes EcoFlow zrušeno (EcoFlow zůstává pro etapu B).
## 6.217 – 4. 12. 2026
- Raspberry 0.8 – krok 3A, zásuvka 7 podle motoru: po tlačítku Start (web → prostředník, záložně rozvrh od hlídače) Raspberry sleduje generátor přes EcoFlow (jako aplikace, MQTT). Motor běží 25 s → zapne zásuvku 7 (motor startuje bez zátěže a ustálí se); motor stojí 20 s → zásuvku vypne. Konec: Stop, nebo motor stojí 15 min. Hlídač dál řídí výkony River a zásuvku 7 zapne postaru, kdyby Raspberry nemohlo.
- Graf činností Raspberry: nové řádky Start generátoru, Spojení s EcoFlow, Zásuvka 7 (s popisem).
- Instalace Raspberry: balíček paho-mqtt a účet EcoFlow (e-mail a heslo jako v aplikaci), ověří přihlášení.
## 6.216 – 4. 12. 2026
- Vráceno 6.215: zásuvka 7 se po Startu nezapíná hned – Petr: je záměrně vypnutá, motor má naskočit bez zátěže a 20–30 s se ustálit. Zapíná se dál podle běžícího motoru.
## 6.215 – 4. 12. 2026
- Nabíjení z generátoru (rozbor nabíjení 2.–3. 12.): po tlačítku Start se zásuvka 7 zapne hned (dřív až když hlídač zjistil, že River nic neberou – minuty). Povel provede Raspberry. Text „Zapínám zásuvku 7“ říká, kdo ji zapíná (Raspberry / Flip).
## 6.214 – 4. 12. 2026
- Obrázek chaty: bublina ranní kontroly # ukazuje, z kolika na kolik se opravilo („# 70→85“), ne jen „+15 %“; je pod baterií vpravo od teploměru (vlevo bývá postavička).
## 6.213 – 3. 12. 2026
- Vítání (Petr: „jsem doma, ale terasa nic“ – telefon ohlásil příjezd ve 21:28, terasa svítila do 21:48, Petr dorazil ~21:54): terasa zhasne až 20 min po pozdějším z (příjezd podle telefonu, plánovaný příchod z rozpisu), nejdéle hodinu po příjezdu. Raspberry 0.7 i záloha v hlídači.
- Rozvrh světel pro Raspberry se už neposílá každý běh (začátek okna zdání byl „teď“ a měnil se) – jen při skutečné změně nebo jednou za 2 h.
## 6.212 – 3. 12. 2026
- Graf „Co Raspberry dělalo“: názvy činností jdou rozkliknout (ⓘ) – co činnost dělá, co znamená zelený a červený čtvereček, kolikrát se za 7 dní povedla / nepovedla a posledních 6 výsledků s časem. Každá nová činnost dostane popis.
## 6.211 – 3. 12. 2026
- Graf „Co Raspberry dělalo“: vysvětlivky barevnými čtverečky (■), rozkliknutí na celou obrazovku jako ostatní grafy (ťuknutí na nadpis), zvětšení dvěma prsty (osa času; jedním prstem posun, dvojí ťuknutí zpět); popisky osy se přizpůsobí zvětšení.
## 6.210 – 3. 12. 2026
- Raspberry 0.6 + web: graf „Co Raspberry dělalo“ (dlaždice Brána → 🍓 Raspberry): pro každou činnost řádek na časové ose (24 h / 7 dní), zelená čárka = povedlo se, červená = nepovedlo, šedá = nevím. Činnosti: spouští hlídač, prostředník (spojení), povely z webu, zásuvky od hlídače, zdání přítomnosti, vítání, hledání Tapo, aktualizace. Nové činnosti se přidají samy jako další řádky.
- Raspberry posílá záznam o každé činnosti přes prostředníka (ten si jich pamatuje 1000); když spojení nejede, čekají ve frontě. Hlídač je drží 7 dní.
## 6.209 – 3. 12. 2026
- ▶ plán: při každém příjezdu odpoledne / večer (ne ráno), kdy podle křivky chladnutí bude v pokoji pod hranicí, ukáže „🔥 po příjezdu zatop (v pokoji bude ~X °C)“. Dřív se rada zatopit ukazovala jen pro „teď“ – když jsi byl pryč, v plánu chyběla.
## 6.208 – 3. 12. 2026
- Obrázek chaty: zadní stěna terasy dřevěná (prkna jako zbytek chaty, dřív béžová), podlaha terasy tmavší s prkny.
## 6.207 – 3. 12. 2026
- Web: dlaždice „Brána na chatě a Wi‑Fi“ má záložku 🍓 Raspberry – běží / ticho, kdy se ozvalo, kolik vidí zařízení Tapo, prostředník, data od 12.; v detailu graf dat po dnech, verze, teplota, kdo obstarává automatická světla.
- Upozornění „🍓 Raspberry na chatě se neozývá“ (doporučení, ne v nočním klidu), když se přes hodinu neozve; světla pak obstará hlídač přes Flip.
## 6.206 – 3. 12. 2026
- Raspberry 0.4: hlášení stavu (každých 15 min a hned po připojení) a záznamy světel jdou přes prostředníka – ntfy odmítlo hlášení (HTTP 429, denní limit zpráv na adresu, sdílený s Flipem). ntfy jen jako záloha nejvýš 1× za hodinu. Nepovedené spuštění hlídače (výpadek internetu) se v tu minutu už neopakuje.
- Prostředník si pamatuje poslední hlášení Raspberry a 60 záznamů světel; hlídač je čte při každém běhu.
## 6.205 – 3. 12. 2026
- Vítání (terasa) podle skutečného příjezdu, ne podle času z rozpisu (Petr: „světla se mají rozsvítit podle příjezdu, ne podle času“): rozsvítí se, když telefon vjede do okruhu kolem chaty (Chata poloha, „prijezd“), za tmy; zhasne po svetla_vitani_po_min. Raspberry (0.3) to dělá hned po zprávě z telefonu, bez Raspberry hlídač v nejbližším běhu. Rozsvícení 10 min před plánovaným příchodem zrušeno.
- Zdání přítomnosti jede až do plánovaného příchodu (dřív končilo ~15 min před ním kvůli vítání); po příjezdu podle polohy končí hned.
## 6.204 – 3. 12. 2026
- Raspberry krok 2 (Chata Raspberry 0.2): zásuvky a světla Tapo přímo v síti chaty. Najde je samo (podle značky v závorce jména), povely z webu a od hlídače provede hned (přes prostředníka má přednost před Flipem; povely zásuvek z ntfy -cmd, např. zásuvka 7 u generátoru). Zdání přítomnosti a vítání zapíná přesně na čas podle rozvrhu od hlídače (ntfy -pis), co udělalo, hlásí zpět (-pie → záznam světel na webu).
- Hlídač: rozvrh světel na 24 h pro Raspberry; dokud Raspberry hlásí, že světla obstará (verze ≥ 0.2, vidí Tapo, hlášení do 40 min), hlídač je sám nezapíná – jinak jako dřív (záloha).
- Prostředník: role „pi“; povely z webu jdou Raspberry, když je připojené, jinak Flipu.
- Instalace Raspberry: doinstaluje dva balíčky (jednorázově ~20 MB) a zeptá se na účet Tapo.
## 6.203 – 3. 12. 2026
- Oprava: okno generátoru se našlo, jen když jsi doma déle než hodinu – přesně hodina (dnes doma 13:00–14:00) se nepočítala, a plán tak nenabízel v poledne nabít a počítal s oknem až zítra. Teď stačí být doma celou hodinu.
## 6.202 – 2. 12. 2026
- ▶ plán je na obrázku vždy. Když plán nevychází (ani s nabitím – např. zítra celý den pryč a generátor až pozítří), přehraje se odhad stejnými pravidly a hned na začátku je „⚠ plán nevychází – ukazuju, co se stane“: je vidět, kdy a co dojde. Dřív tlačítko zmizelo.
## 6.201 – 2. 12. 2026
- Obrázky: když generátor nabíjí, je u něj vidět, do kdy poběží a jak dlouho ještě („do ~13:37 · 1 h 10 min“) – na obrázku chaty nad výkonem generátoru, v „V chatě“ v krabičce generátoru. Stejný odhad jako pruh ⛽ nahoře.
## 6.200 – 2. 12. 2026
- „🚨 malá – bez spojení“ při nabíjení z generátoru jen tehdy, když se malá během tohoto nabíjení opravdu nabíjela (stojí v kuchyni a k generátoru se připojuje jen někdy). Velké River hlídá jako dřív.
## 6.199 – 2. 12. 2026
- Raspberry na chatě, krok 1 (pi/ – Chata Raspberry 0.1): spouští hlídač přesně každých 10 minut, měří svoje data (po dnech a od 12. v měsíci), hlásí se jednou za hodinu (ntfy -pihb → log „Raspberry: …“), samo se aktualizuje. Instalace jedním příkazem (pi/install.sh).
- GitHub: plánovaný běh se přeskočí, když hlídač někdo spustil před méně než 15 min (Raspberry nebo web) – plán GitHubu zůstává jako záloha.
## 6.198 – 2. 12. 2026
- Benzín: nový záznam „nádrž vyjela do prázdna“ (v Palivu → Natankováno, zaškrtávátko; v palivo.txt „benzin | 0 | prazdna“). Je to přesný stav 0 l: odhad nádrže od něj počítá znovu a spotřeba l/kWh se zpřesní (od tankování do plna do vyjetí = celá nádrž). Zapsáno 1. 12. 21:15 (Petr: včerejší nabíjení vyčerpalo nádrž).
- Obrázek „V chatě“: žárovka v pokoji výš, domeček s neměřeným odběrem výš; Wi‑Fi a Flip světlé (na tmavém pozadí byly neviditelné); nad solárem teplota baterie; pod generátorem náplň nádrže a pod ní venkovní teplota.
## 6.197 – 2. 12. 2026
- ▶ plán ukazuje „🔥 zatop do …“ i ve chvíli, kdy se zrovna topí – podle křivky, kdy by bylo v pokoji pod hranicí, kdyby se od teď netopilo (jen když to padne před spaní).
- Oprava: dopoledne (po vstávání) se počítalo s včerejším časem spaní – stav topení vyšel „v pořádku“ a rada zatopit dopoledne nepřišla. Teď se bere dnešní večerní spaní.
- Log: řádek „Topení: stav …, zatopit do …“.
## 6.196 – 2. 12. 2026
- Obrázek „V chatě“: 🏠 v pokoji nad Wi‑Fi ukazuje odběr, který žádná zásuvka neměří (nabíječky, TV, počítač…) = kolik chata bere celkem minus lednice, Wi‑Fi, Flip, světla a ostatní měřené zásuvky. Když bere aspoň 5 W, vede k němu pohyblivá čára.
- Obrázek „V chatě“ má vždy tmavé pozadí (přes den o něco světlejší) – bílá řvala do očí.
## 6.195 – 2. 12. 2026
- Večerní kontrola 30. 11., bod 2: „🚨 … bez spojení“ při nabíjení z generátoru jen u River, která se má nabíjet. River, která byla při posledním spojení plná nebo aspoň 2 min nic nebrala (a pak se uspala), poplach nespustí.
- Bod 4: zpráva o odjezdu už neříká „před odjezdem před odjezdem“. 70 min před odjezdem se neposílá 🔌 „Přepni na River – když nepřepneš, nic se nestane“ (rada patří ke zprávě o odjezdu).
- Bod 3 (poplach při startu z webu 29. 11.) byl už opravený v 6.168 – v logu z 20:05 hlídač nabíjení ještě neviděl (0 W), dnes by poplach nešel.
## 6.194 – 2. 12. 2026
- ▶ plán ukazuje příštích 24 hodin: do dalšího okna generátoru plán, dál odhad stejnými pravidly (v liště „· odhad“). Co plán radí (přepnout, nabít), bere jako udělané – nabíjení je vidět jako běžící generátor a rostoucí % River. Když to neuděláš, příští výpočet vychází ze skutečnosti.
- Rada „před spaním přepni na …“ platí i po čase spaní, dokud nepřepneš nebo nevstaneš (dlaždice „Co teď udělat“ a postavička na obrázku, bez upozornění). Plán v tu dobu počítá s tím, že přepnout ještě jde.
## 6.193 – 2. 12. 2026 (Chata poloha 1.3)
- Režim cesty z webu (Petr: „jde to udělat tak, že to spustím v app Chata?“): když jsi pryč, je v obrázku chaty vlevo nahoře tlačítko **🚗 Jedu na chatu**. Otevře Chatu polohu odkazem chatapoloha://trip – aplikace se na okamžik ukáže, režim cesty zapne a vrátí tě zpátky do webu. Bez zpoždění, nic nemusí běžet na pozadí. Po zapnutí se hned ukáže „🚗 jedeš na chatu“.
- Chata poloha 1.3: neviditelná obrazovka pro odkazy chatapoloha://trip a chatapoloha://stop.

## 6.192 – 1. 12. 2026 (Chata poloha 1.2)
- Chata poloha 1.2 (Petr: „dá se na obrázku ukázat, jestli Chata poloha skutečně zjišťuje polohu?“ a „když se vracím, zapnu režim častější kontroly na dobu cesty“): jednou za hodinu hlášení „žiju“ (jak stará je poslední poloha telefonu) a tlačítko **🚗 Jedu na chatu** – poloha každou minutu, nejdéle 2 h, v okruhu pošle příjezd a skončí. Hlášení jdou do tématu -geohb, které Flip neodebírá (nebudí Bránu ani hlídače).
- Obrázek chaty vlevo nahoře: 📍 poloha ✓ (zeleně – aplikace se ozvala do 90 min a poloha je čerstvá), 📍 poloha 3 h (oranžově – jak dlouho poloha chybí), 🚗 jedeš na chatu (režim cesty). Klepnutí otevře Světla (příjezdy a odjezdy).

## 6.191 – 1. 12. 2026
- Plán (Petr 0:48: „podle plánu má chata od 0:00 jet ze soláru? solár je na polovině, solár měl být až ráno“): ve 22:00 radil plán přepnout na ŽLUT; rada se hodinu neplnila, a podle pravidla 6.75 s ní plán přestal počítat – jenže i pro poslední chvíli před spaním. ČERV (27 %) by v noci došla a pravidlo „aspoň hodinu na jednom zdroji“ nedovolilo přepnout až o půlnoci, takže zbyl jen solár na celou noc. Teď nesplněná rada neplatí poslední hodinu před spaním / odjezdem – plán pak zase smí poradit kteroukoli River (tady ŽLUT na noc, ráno solár).

## 6.190 – 30. 11. 2026
- Kouř z komína zjednodušen (Petr: „kouř nesignalizuje oheň v kamnech, ale že se teplota drží nebo stoupá – nebo klesá výrazně pomaleji, než by měla; chata se jakoby otepluje“; „léto nemáme ošetřené“): kouř, když je pokoj aspoň o 4 °C tepleji než venku, venku je pod 15 °C a teplota za poslední hodinu neklesla, nebo klesla méně než o čtvrtinu toho, co by bez topení podle modelu chladnutí. Podmínka „jsi doma“ z 6.189 zrušena – kouř je teď ukazatel tepla, ne přítomnosti. V létě (venku od 15 °C) kouř nikdy.

## 6.189 – 30. 11. 2026
- Kouř z komína (Petr 21:37: „v chatě 19,7 °C a prý se topí – jsem pryč, oheň může dohořívat hodinu, dvě, ale určitě se netopí; chata chladne podle harmonogramu“): kouř jen když jsi doma, nebo do 2 h po odjezdu. Navíc přísnější hranice: teplota za hodinu klesla méně než o čtvrtinu (dřív polovinu) toho, co by bez topení podle modelu – večer chata bez topení chladla −0,3 °C/h, model čekal −0,8 °C/h.

## 6.188 – 30. 11. 2026
- ▶ plán i na zvětšeném obrázku (Petr: „mělo by to celé fungovat i na zvětšeném obrázku“): na celé obrazovce je tlačítko ▶ plán vedle ✕, přehrávání běží v širokém obrázku (na šířku), ■ stop nebo ✕ ho ukončí. Během přehrávání se obrázek nepřepisuje novými daty.

## 6.187 – 30. 11. 2026
- Obrázek chaty – topení (Petr): vlevo za chatou přibyl dřevník. Když jsi doma, nespíš a blíží se „zatop do …“ (hodinu předem, nebo už je pod hranicí), postava stojí u dřevníku s náručí dřeva a bublinou „🔥 zatop do 19:30“. Večer před spaním (do 4 h) stojí u teploměru pokoje s bublinou „🛏️ ve 0:00 mít 24 °C“. Úkoly u zařízení (zapoj, přepni, nabij) mají přednost.
- ▶ plán: v přehrávání i zatopení a večerní teplota na noc. U každé akce se přehrávání zastaví na 4,5 s a tři kroky před ní a po ní zpomalí, aby se bublina dala přečíst.

## 6.186 – 30. 11. 2026
- Obrázek chaty: tlačítko **▶ plán** (Petr: „přehraj plán do zítřka“). Přehraje plán hlídače po 10 minutách až do dalšího okna generátoru: slunce a noc, ze kterého zdroje chata jede, jak ubývá solární baterie (#) a River (%), kdy jsi pryč (dron) a kdy spíš (💤). Ve chvíli, kdy máš něco udělat, se přehrávání na chvíli zastaví a postava u zařízení ukáže co („22:00 přepni na ŽLUT“, „před odjezdem přepni na solár“, „⛽ nabij obě na 100 %“). Nahoře čas a průběh, ■ stop přehrávání ukončí. Hlídač k tomu posílá průběh plánu (data.wtl) – stejný výpočet, podle kterého plán radí.

## 6.185 – 30. 11. 2026
- „V chatě“ (Petr: kde je která zásuvka – „jiné nejsou“): zásuvka nabíjení River ze soláru (8) patří k River v chodbě (čára ze soláru do River, když nabíjí), takže dole už nezůstává řádek „nevím kde“. Výklad pod obrázkem říká, kde která zásuvka je. Hlídač navíc v každém běhu ověřuje, jestli je Flip připojený k prostředníkovi (výpis „Prostředník: Flip PŘIPOJEN …“).

## 6.184 – 30. 11. 2026
- „V chatě“ (Petr: „solár značíme zeleně, ne oranžově“): solární baterie, její rámeček a toky ze soláru (do chaty i nabíjení River ze soláru) jsou zelené.

## 6.183 – 30. 11. 2026
- „V chatě“ (Petr: „nevede trasa elektřiny k lednici, světlům…“): rozvod je nakreslený vždy – tenká šedá čára = kabel od přívodu chodbou ke každému světlu, lednici a k Wi‑Fi s Flipem; pohyblivá barevná čára jen tam, kudy teď teče proud. Aktivní River se pozná i tehdy, když EcoFlow neurčí, která chatu napájí (ta s největším výstupem).

## 6.182 – 30. 11. 2026
- Obrázek „V chatě“ přepracován na schéma (Petr: „nábytek a pokaždé jiná podlaha – nepřehledné; spíš co kam jde, světlo jako světlo, lednice jako lednice, důležité jsou toky a ovládání“): vlevo zdroje (solární baterie, Žlutá, Červená, malá, generátor), uprostřed ⚡ přívod chaty, vpravo jednoduché místnosti bez nábytku (Terasa, Ložnice v patře, Pokoj, Chodba, Kuchyně, Koupelna) s teplotami. Pohyblivé čáry ukazují toky: od zdroje, ze kterého chata jede, chodbou k lednici, Wi‑Fi a Flipu a k rozsvíceným světlům; generátor → nabíjené River (+W). Barva podle zdroje, tloušťka podle W, rámeček = aktivní zdroj, šedé číslo = vypnutá River. Klepnutí na žárovku přepne světlo, na zdroj, lednici nebo teplotu otevře detail.

## 6.181 – 30. 11. 2026
- Obrázek chaty (Petr):
  - značka kontroly # je vlevo u solární baterie (vpravo vedla k vedení ke generátoru a vypadala, že patří k němu);
  - světlo terasy se rozsvítí klepnutím kamkoli na terasu (střecha, přední strana, podlaha), ne jen přesně na pásek; okno pokoje, dveře chodby a panel na střeše terasy mají dál přednost;
  - benzín v kanystru: šedé číslo, když generátor neběží, bílé, když běží; číslo je větší;
  - teplota pokoje je zpátky na chatě – na štítové stěně vedle okna kuchyně; teplota ložnice u okna ložnice pod komínem.

## 6.180 – 30. 11. 2026
- Výdrž River (večerní kontrola 27., 28. a 29. 11.: „výdrž River je nadsazená“; 30. 11. Petr: ŽLUT v noci došla na ~0, plán počítal, že vydrží do 13:49): River skutečně ubývá ~6,8 %/h, hlídač počítal s obvyklým odběrem chaty ~17 W a kapacitou ~380 Wh (podle zásuvky na výstupu River) – tedy ~4,5 %/h, a podle zásuvky v posledních nocích jen ~7–12 W. Zásuvka na výstupu River ukazuje míň, než River ztrácí (vlastní spotřeba měniče River). Teď se pro výdrž, plán a rady bere kapacita tak, aby obvyklý odběr chaty vybíjel River přesně tak rychle, jak v posledních vybíjeních skutečně ubývala (medián posledních 8 vybíjení o ≥ 20 %). Tím se opraví i rada před spaním – ŽLUT by do rána nevydržela, takže plán poradí přepnout na ČERV.

## 6.179 – 30. 11. 2026
- Nabití # zjednodušeno (Petr: „spirála podmínek a měření – zásadně zjednodušit, jedno měření a nejvýš dvě kontroly“): # = počítání ampérhodin (do baterie z regulátoru, z baterie zásuvka za měničem ÷ 0,88 + vlastní spotřeba) s pevnou kapacitou z nastavení (76 Ah). Kontroly jen dvě: ① regulátor přejde do Float → 100 #; ② ráno těsně před východem slunce, když chata v noci jela z River (baterie aspoň 6 h v klidu): klidové napětí → %, liší-li se od # o víc než 10 %, # se opraví. Pryč: klidová měření kdykoli přes den a jejich potvrzování, tolerance 8 %, „nejlepší stav za 2 dny“, okna 3–4 dny, automatické přepočítávání kapacity z testů (testy zůstávají jen jako informace ve Zdraví baterie). Pozdější ranní napětí (po rozednění) ujíždělo nahoru o 15–20 % – z nich bylo 95–100 #.
- Graf Kontrola přesnosti a značka v obrázku ukazují jen tyto dvě kontroly (✓ = ranní kontrola seděla, oranžově = # se opravil).

## 6.178 – 30. 11. 2026
- Odběr chaty na webu (Petr: „chata 123 W, zásuvka v Tapo ukazuje nejvíc 106 W – čísla nesedí“): živé hodnoty z Flipu přepisovaly odběr chaty údajem z měniče Victron, který měří VA (zdánlivý výkon – u lednice asi o pětinu víc než skutečné W). Teď platí skutečné W ze zásuvky za měničem (1), stejně jako u hlídače; Victron jen jako záloha, když zásuvka mlčí. Tím sedí i „z baterie“ (chata ÷ 0,88 + vlastní spotřeba měniče). Výpočet # v hlídači bral W ze zásuvky už dřív – ten se nemění.

## 6.177 – 30. 11. 2026
- Nabití # (kontrola přesnosti ukázala 27.–28. 11. rozdíl ampérhodin proti klidovému napětí): 27. 11. ráno chyběly v 16 bodech údaje z Flipu a chata přitom jela z River – hlídač za ně počítal běžný odběr chaty ze solární baterie (~36 W, asi 7 Ah, které neodtekly). Teď zdroj chaty z posledního známého bodu platí až 3 h (dřív 30 min), i když Flip hlásí „zdroj nevím“.

## 6.176 – 30. 11. 2026
- Nabití # solární baterie (Petr: „chci přesná čísla – kde si porovnáním dvou čísel zkontroluju, že je vše ±ok“): # se počítá z ampérhodin (co do baterie přiteklo a odteklo). Klidové napětí je nezávislá kontrola: klid # opraví, jen když se od ampérhodin liší nejvýš o 8 % (nastavení klid_tolerance_pct). Odlehlé měření se nebere – platí, až když ho potvrdí i další klid. Dřív každý klid # přepsal (30. 11. ráno +13 % bez nabíjení → 98 #; 26. 11. +18 % za 4 h bez jediné Ah).
- Solární baterie → 📊 Data, nahoře nový graf „Kontrola přesnosti“: čára = # podle ampérhodin, tečky = nabití podle klidového napětí (plná = přijato, prázdná = nebráno), ▼ = Float (má být ~100). Pod grafem poslední klidy s rozdílem („✓ sedí“ do ±5 %).
- Obrázek chaty: vedle solární baterie značka kontroly – zelené ✓ = poslední klid sedí s ampérhodinami, oranžově rozdíl v %. Klepnutí otevře graf Kontrola přesnosti.

## 6.175 – 30. 11. 2026
- Benzín v nádrži (Petr: „generátor píše stavy divně, nevěřím mu – řídit se naučenou spotřebou a po každém dolití kalibrovat“): stav nádrže už nebere čísla z generátoru. Počítá se od posledního tankování do plna (plná nádrž) − spálený benzín (energie z generátoru na benzín × spotřeba naučená z tankování do plna); částečné dolití s litry se přičte, bez litrů je stav neznámý až do příštího tankování do plna. Při tankování do plna se změřenými litry hlídač porovná odhad se skutečností (Generátor → Data → Čísla) a spotřeba se zpřesní. Dokud žádné tankování do plna není, záloha z generátoru (šedé číslo).
- Zápis tankování: litry se už nepředvyplňují (dřív tam zůstávaly 4 l z minula) – jen změřené, jinak prázdné.
- Obrázek: kanystr vždy „~“ (odhad), jasné číslo od tankování do plna, šedé = záloha / neznámé.
- Zdroj chaty na obrázku (Petr: „5 min po přepnutí na solár pořád River“): zpráva Brány jen se světly (po povelu z webu) přepsala živé hodnoty měniče a zásuvek a web se vrátil k až 10–20 min starému výpočtu hlídače. Teď si web živé hodnoty pamatuje zvlášť. Jestli to byla jediná příčina, není jisté.
- Pruh „K řešení“: klepnutí na upozornění otevře příslušnou kartu (dřív nedělalo nic) – rovnou na správné záložce: nabij River → Generátor ▶️ Start, přepni na River / River dochází → River ⏱ Teď (vybraná ta River), solární baterie → ⏱ Teď a čísla, Flip, Wi‑Fi, lednice…

## 6.174 – 30. 11. 2026
- Benzín v nádrži generátoru (Petr: „kanystr ukazuje hodnotu, která je určitě špatně – dat nemáme, ale podle výkonu generátoru a předchozího stavu můžeme dopočítat přesnější údaj; až bude generátor online, opravit“): když generátor nádrž nehlásí, hlídač ji odhadne = poslední stav z EcoFlow − co od té doby spálil (energie z generátoru na benzín × naučená spotřeba l/kWh); dolití zapsané v Lahev a palivo se přičte. Jakmile generátor nádrž zase hlásí, platí jeho číslo.
- Obrázek: kanystr s odhadem má šedé číslo s „~“ (stejně jako vypnutá River). Podrobnosti v Generátor → Data → Čísla („Benzín v nádrži“, odkud odhad je). Odhad používá i Zásoba paliva.

## 6.173 – 30. 11. 2026
- Obrázek chaty i „V chatě“ (Petr: „barvy jsou hrozné, vrať je na původní; stačí šedé číslo“): River i solární baterie mají zase původní barvy; vypnutá River (a baterie bez dat) má jen šedé číslo.

## 6.172 – 30. 11. 2026
- Obrázek chaty i „V chatě“ (Petr: „jako neaktivní tlačítko – aby bylo hned vidět, že není zapnutá“): vypnutá River je světle šedá, barva jen jemně naznačená, šedý text bez černého obrysu.

## 6.171 – 30. 11. 2026
- Obrázek chaty i „V chatě“ (Petr: „barvy nejsou tlumené, ale úplně jiné – červená je hnědá; mají být světlejší, ne jiné“): vypnutá River už není průhledná (tmavý podklad z ní dělal jinou barvu), ale má tutéž barvu zesvětlenou – smíchanou s bílou.

## 6.170 – 30. 11. 2026 (Brána 1.9.29)
- Obrázek chaty i „V chatě“ (Petr: „jasnou barvou jen to, co je reálně zapnuté – je jedno, jestli dodávají“): River, která je vypnutá (v EcoFlow offline), má tlumenou barvu; zapnutá jasnou. Solární baterie je tlumená jen, když regulátor nemá čerstvá data.
- Světla z webu (Petr 2:05: ložnice se nakonec rozsvítila, ale předtím naskočila červená hláška): po 30 s bez odpovědi už ne chyba, ale „⏳ Flip zatím neodpověděl, čekám…“; červená hláška až po 90 s.
- Brána 1.9.29: povel z webu už nečeká, až Brána dočte všechna světla a zásuvky (nedostupná zásuvka – např. při přepojování na jinou Wi‑Fi – to čtení zdržovala o několik sekund na každý pokus). Čeká se jen, když Brána zrovna mluví s tím samým světlem.

## 6.169 – 29. 11. 2026
- Obrázek chaty (Petr: „postava přijde k tomu, co se má zapojit – jednoduše, vždy“): když jsi doma a je potřeba něco zapojit nebo dolít, postava dojde k tomu zařízení (solární baterie, River, generátor), zastaví se u něj a nad hlavou má bublinu s krátkým úkolem („⇄ zapoj solár“, „🔋 nabij ŽLUT“, „⛽ dolij benzín“). Zařízení má pulzující rámeček – oranžový = brzy, červený = hned. Klepnutí na bublinu otevře kartu, kde se to dělá.
- Úkol na později (s časem nebo „při 50 #“) se ukáže jen tlumeně u postavy, např. „⏰ 21:00 nabij ŽLUT“.
- Když jsi pryč, nic se nesignalizuje (stejně by se nedalo nic udělat) – dál jen dron.

## 6.168 – 29. 11. 2026
- Nabíjení z generátoru (Petr 20:04: „zásuvka 7 se nezapnula – zase; ostatní River byly zapnuté, ale nenabíjely se a nic to nepoznalo; přišlo jen, že Červená není online, ale ta byla vypnutá, protože ji nic nenabíjelo“): generátor byl v EcoFlow offline, hlídač proto nevěděl, že běží, a zásuvku 7 nezapnul. Teď i když generátor v EcoFlow nic nehlásí: po zapnutí nabíjení (než se poprvé začne nabíjet, nejvýš 30 min) a River nic neberou → hned zapnout zásuvku 7 (každou minutu znovu, zpráva „🔌 Zapínám zásuvku 7 – River nic neberou“), po 3 min naléhavě „🚨 Nabíjení z generátoru neběží“ s tím, co zkontrolovat (generátor, zásuvka 7, vypnutá River, kabely).
- „Bez spojení s EcoFlow“ už jen když se opravdu nabíjí – vypnutá River, kterou nic nenabíjí, je offline normálně.

## 6.167 – 29. 11. 2026 (Brána 1.9.28)
- Brána 1.9.28 (deník 19:35: „Povely: Tapo 192.168.0.110: HTTP 403“ – povel od hlídače se neprovedl; terasa na příjezd nesvítila): zásuvky a světla Tapo po pár minutách ruší přihlášení (HTTP 403). Teď se Brána při 403 hned přihlásí znovu a povel / čtení zopakuje – povely se provedou a z deníku zmizí opakované „HTTP 403“ a „zase dostupná“.

## 6.166 – 29. 11. 2026
- Světlo na příjezd / příchod (Petr: „terasa se při příjezdu nerozsvítila a nesvítí ani teď; upozornění přišlo až v 19:28, kdy jsem byl doma“): rozsvícení i zhasnutí terasy (příjezd podle polohy, vítání podle plánu) jde jako zdání přítomnosti přes prostředníka rovnou do Brány s potvrzením; když nepotvrdí, i postaru přes ntfy. Zpráva „🏠 Přijíždíš“ s vyšší prioritou (telefon ji nemá odkládat).

## 6.165 – 29. 11. 2026
- Zdání přítomnosti po skutečném odjezdu (Petr: „když odjedu – teď to víme reálně – prvních 15 min nic a pak spustit“): když telefon nahlásí odjezd z okruhu, simulace začne 15 min po něm (`svetla_simulace_po_odjezdu_min`); bez polohy dál hodinu po odchodu podle plánu.
- Zdání přítomnosti spolehlivě a ověřeně (Petr: „červené křížky – nevím, co je pravda“): povel jde přes prostředníka rovnou do Brány a Brána hned pošle skutečný stav světla → ✓ / ✗ podle něj (dřív povel přes ntfy, Flip si ho vyzvedl až při dalším měření – když mezitím přišel povel zhasnout, rozsvícení se vůbec neprovedlo; ověření se jen odhadovalo z pozdějších dat). Bez prostředníka postaru.

## 6.164 – 29. 11. 2026
- Místo hlavy (pryč) létá dokola nad chatou dron (Petr): kvadrokoptéra s kamerou na závěsu, točí se vrtule, blikají světla (červené / zelené, bílý záblesk); v noci svítí a z kamery jde dolů kužel světla, jako by sledoval dění pod sebou. Na šířku létá po větším okruhu.

## 6.163 – 29. 11. 2026
- Hlava vlevo nahoře (pryč) nově (Petr: „strašná – tvář s vlasy a vousy, ne karikatura; v noci osvětlit“): profil vousáče hledícího doprava na chatu – vlasy, plnovous a knír, ucho, oko s obočím, stínovaná pleť, límec kostkované flanelky (stejný muž jako postava). Mírně se pohupuje a mrká; v noci kolem ní teplé světlo jako u postavy.

## 6.162 – 29. 11. 2026
- Poloha telefonu: „příjezd“ nahlášený dřív, než podle plánu začal současný pobyt pryč, už neplatí (Petr ráno zkoušel, odpoledne podle plánu odjel – obrázek i zdání přítomnosti ho pořád braly jako doma).

## 6.161 – 29. 11. 2026 (Chata poloha 1.1)
- Chata poloha 1.1: při vjezdu / výjezdu pošle zprávu hned (dřív ji Android odložil – výjezd 17:23, odesláno až 17:38); úloha systému jen jako záloha, když není signál.
- Zkouška z aplikace Chata poloha (Petr: ranní test „prijezd“ pak v obrázku tvrdil, že je doma): tlačítko posílá „test“ – hlídač ho jen zapíše jako ověření spojení, doma / pryč nemění.

## 6.160 – 29. 11. 2026
- Vousáč / hlava v obrázku podle stejného pravidla jako zdání přítomnosti v hlídači: „příjezd“ z telefonu platí 12 h (dřív 14 dní), „odjezd“ = pryč, jinak plán z kalendáře.

## 6.159 – 29. 11. 2026
- Vousáč v noci (Petr: „skoro není vidět“): stejné barvy jako ve dne a kolem něj teplé světlo, na zemi světlý kruh.

## 6.158 – 29. 11. 2026
- Detail EcoFlow: první graf „kolik má v baterii“ je vždy té River, která je vybraná na dlaždici EcoFlow (ťuknutá, jinak ta, co napájí chatu, jinak ta, co něco dělá) – stejně jako po klepnutí na River v obrázku.

## 6.157 – 29. 11. 2026
- Detail EcoFlow (Petr: „po klepnutí na River jsou nahoře texty – dej nahoru grafy jako u ostatních stránek“): záložky 📊 Grafy (jen grafy – nahoře „kolik má v baterii“, River, na kterou jsi klepl v obrázku, první; pak co se dělo, výstup do chaty, hodiny a kWh po dnech) / ⏱ Teď a čísla (kdo napájí chatu a jak dlouho vydrží, každá River, tabulka čísel, připojení EcoFlow, výklad) / 🔋 Kapacita. Klepnutí na River v obrázku otevře vždy Grafy.

## 6.156 – 29. 11. 2026 (Brána 1.9.27)
- **Prostředník Flip ⇄ web na Cloudflare** (Petr: „obejít ntfy“ – ntfy hlásil „daily message quota reached“, živé hodnoty z Flipu vyčerpaly denní limit zpráv a pak nechodil stav světel ani upozornění z Flipu): Worker `chata-relay` (složka `relay`, nasazuje ho workflow „Prostředník Flip ⇄ web“ do Petrova Cloudflare účtu). Flip i web drží trvalé spojení (WebSocket); stav světel, zásuvek a živé hodnoty jdou Flip → web, povely web → Flip, bez denního limitu. Poslední stav si prostředník pamatuje – web ho má hned po otevření.
- Živé hodnoty (výkony) Flip posílá jen, když je web otevřený (prostředník hlásí, že se někdo dívá; při otevření hned čerstvý stav všeho). Bez diváka jen zapnutí / vypnutí. Šetří data.
- Klíč prostředníka se odvozuje z hesla dat hlídače; web ho dostane v šifrovaných datech, Brána od hlídače (povel -fc). Bez nastaveného Cloudflare vše jede dál přes ntfy.
- ntfy zůstává na upozornění do telefonu. Záloha přes ntfy (když prostředník neběží): jen změny světel a nejvýš 60 zpráv denně, aby na upozornění vždy zbyl limit.
- Tapo HTTP 403 (vypršelé přihlášení) už není výpadek zásuvky – Brána se tiše přihlásí znovu (dřív to zbytečně měnilo stav a posílalo zprávy).

## 6.155 – 29. 11. 2026
- Celá obrazovka: rozsvěcení klepnutím na okno / dveře / pásek terasy nefungovalo – bublina se kreslila mimo zobrazení na celou obrazovku (Android pak ukazuje jen obrázek). Teď je bublina uvnitř.
- Hlídač vypisuje do záznamu běhu verzi Brány na Flipu.

## 6.154 – 29. 11. 2026
- Kouř z komína i z generátoru kontrastní k obloze: ve dne tmavě šedý, v noci světlý.

## 6.153 – 29. 11. 2026
- Vousáč v obrázku chaty (Petr: „hodně realističtější, nohy ať odpovídají chůzi“): stínovaný, kostkovaná flanelka, džíny, boty, čepice, plnovous; jde dolů k nám (zepředu) a nahoru od nás (zezadu), blíž je o kousek větší. Krok: noha vpředu delší, druhá se zvedá v koleni, ruce se kývají proti nohám, tělo se při každém kroku zhoupne.

## 6.152 – 29. 11. 2026
- Obrázek chaty – kde jsi: doma = vousáč chodí vlevo nahoru a dolů; pryč = jen jeho hlava vlevo nahoře (z profilu, tlumeně, mrká), jako by na chatu dohlížel. Podle polohy telefonu (poslední příjezd / odjezd), bez ní podle plánu (kalendáře).
- Celá obrazovka na šířku: obrázek se roztáhne na celý displej a prvky se rozestoupí (chata víc doprava, generátor dál, River s většími mezerami) – tvary a velikosti stejné; po otočení telefonu se překreslí.

## 6.151 – 29. 11. 2026 (nová aplikace Chata poloha 1.0)
- **Chata poloha** (složka `poloha`, Petr: Automate chtěl přístup ke všem souborům): vlastní malá aplikace do telefonu – systémové hlídání okruhu kolem chaty, při vjezdu pošle do ntfy `<topic>-geo` „prijezd“, při výjezdu „odjezd“ (bez signálu počká, až bude internet). Jen oprávnění internet + poloha „Povolit vždy“. Topic a poloha se zadávají v aplikaci (ne v kódu). Tlačítko „Poslat test“, deník. Po restartu telefonu se hlídání zapne samo. Wi‑Fi / hotspot dál dělá rutina Samsungu.

## 6.150 – 29. 11. 2026
- Poloha chaty v nastavení podle Petra (místo přibližné): šířka 50.10, délka 14.52 – zaokrouhleno na ~1 km (repozitář je veřejný); pro počasí, východ/západ slunce a předpověď výroby to stačí.

## 6.149 – 29. 11. 2026 (Brána 1.9.26)
- Poloha telefonu „víc napřímo“ (Petr): telefon (Automate) pošle jen jednu zprávu do ntfy `<topic>-geo` („prijezd“ / „odjezd“), bez GitHub tokenu. Brána ji hned zachytí (stejný odběr jako povely pro světla) a spustí hlídače; ten zprávu přečte a zařídí světlo na příchod, zprávu „🏠 Přijíždíš“ a zastavení zdání přítomnosti. Když Flip zrovna neběží, hlídač zprávu přečte sám při dalším běhu (do 10 min).

## 6.148 – 28. 11. 2026
- Obrázek chaty: teploměry pokoje a ložnice vlevo vedle štítu, úplně mimo chatu; teploty jako „20,6°“.
- Klepnutí na věc v obrázku otevře její podrobnosti: River → EcoFlow (vybraná ta River), solární baterie a její teplota → Solární baterie, panely → Počasí a výroba, generátor / dřevník / kanystr → Generátor, teploměr → Teploty (sjede na graf toho teploměru), komín → Teploty (pokoj). Okna, dveře a pásek terasy dál rozsvěcí; jinam = podrobnosti obrázku.
- ⤢ vpravo nahoře (obrázek chaty i V chatě): obrázek přes celou obrazovku, na Androidu se zkusí otočit na šířku (jinak nápověda „otoč telefon“); klepání funguje i tam; zavře ✕ nebo Zpět.

## 6.147 – 28. 11. 2026
- Obrázek chaty: čísla pokoje a ložnice vlevo od teploměru (mimo chatu), venkovní teplota pod kanystrem, pod solární baterií její teplota (teploměr „Baterie“, jinak z regulátoru).

## 6.146 – 28. 11. 2026
- Obrázek chaty: komín jako hranol (přední stěna, bok, víčko) a zadní svah střechy (vidět jeho okraj nad štítem).
- Hlídač vypisuje do záznamu běhu „Chladnutí: pokoj … venku … za hodinu … k …“ – ověření, proč se (ne)kouří.

## 6.145 – 28. 11. 2026
- Obrázek chaty: komín na střeše; když se topí, jde z něj kouř. Topí se = pokoj aspoň o 4 °C tepleji než venku a za poslední hodinu klesl méně než o polovinu toho, o kolik by bez topení vychladl podle naučeného modelu chladnutí (bez modelu: když teplota neklesá). Upozornění „Zatop“ se nemění (Petr: funguje dobře).

## 6.144 – 28. 11. 2026
- Oprava 6.143: při přesunu teploměrů omylem zmizela klepací místa světel a výkon generátoru v obrázku chaty – vrácené.

## 6.143 – 28. 11. 2026
- Obrázek chaty (Petr: „ať je to názorné“): teploměry tam, kde měří – venku pod generátorem, pokoj na štítové stěně pod oknem ložnice, ložnice na střeše u štítu; nahoře vlevo už teploty nejsou.
- Hadička z nádrže (kanystr) do generátoru; když běží, teče v ní benzín a vedle je ~l/h = naučená spotřeba l/kWh × výkon generátoru (odhad – generátor hlásí jen % nádrže, průtok neměří).

## 6.142 – 28. 11. 2026 (Brána 1.9.25)
- Obrázek chaty: W toků River → chata / 12 V / 230 V jsou u kabelu nad krabičkou River (nezasahují do ní), W nabíjení pod vedením od generátoru (obrázek o kousek vyšší).
- Brána 1.9.25 (Petr: „stačí hned zkontrolovat jen to jedno světlo, zbytek v normálních intervalech“): po povelu z webu přečte jen přepnuté světlo a hned pošle stav; ostatní světla a zásuvky dál po 20 s (nedostupná zařízení 60 s přeskakuje).

## 6.141 – 28. 11. 2026 (Brána 1.9.24)
- Rozsvícení z webu (Petr: „světlo se rozsvítí do 5 s, ale na obrázku se dlouho nic neděje a pak ‚Nový stav světla nepřišel‘“): Flip po povelu čekal, až přečte všechna světla i zásuvky, a nedostupná zařízení (přesouvání mezi Wi‑Fi) každé čtení zdržela o vypršení spojení. Brána 1.9.24 pošle stav světel hned po povelu a zařízení, které neodpovídá, 60 s přeskakuje, takže čtení zůstává rychlé.
- Web přijme i stav se stejnou sekundou jako předchozí (rychlý stav po povelu a hned za ním plný).

## 6.140 – 28. 11. 2026
- Rozsvícení z obrázku (Petr: „ohlásí, že je rozsvíceno, ale dveře se nerozsvítí – musel jsem obnovit stránku“): po novém stavu světel z Flipu se překreslí i obrázek chaty / V chatě otevřený v podrobnostech (dřív jen seznam Světla). Obrázky na hlavní stránce se překreslují jako první, aby je nezastavila případná chyba v dlaždicích pod nimi.

## 6.139 – 28. 11. 2026
- Rozsvěcení přímo z obrázků: V chatě klepnutím na žárovku (pokoj, chodba, terasa, ložnice); na obrázku chaty klepnutím na okno pokoje (pod terasou), dveře (chodba), okno ve štítu (ložnice) nebo LED pásek po obvodu střechy terasy. Vyskočí bublina „💡 Pokoj – Rozsvítit/Zhasnout“, povel se pošle až tlačítkem; v bublině je vidět ⏳ a ✓, když Flip potvrdí. Jinde klepnutí do obrázku dál otevírá podrobnosti.

## 6.138 – 28. 11. 2026
- Obrázek chaty: u běžícího generátoru jeho výkon ve W; W nabíjení Žluté vlevo u jejího rohu, ať se nemačká s Červenou.

## 6.137 – 28. 11. 2026
- V chatě: když se River nabíjejí, vede k nim svítící kabel – fialový zvenku od generátoru (vstupuje stěnou pokoje), oranžový od solární baterie; u malé River je taky „⚡+W“.
- Nabíjení z generátoru (Petr: ručně stáhl Červenou na 259 W, když za běhu připojil malou, a hlídač to neopravil – přišla jen hláška): když River přes 1 min bere málo (pod 260 W, hlídač chce ≥ 350 W), hlídač jí svůj výkon pošle znovu (nejvýš 1× za minutu). Hláška „nastavení se nedaří“ přijde, jen když to ani pak nepomůže (po 2 min). Dřív si hlídač pamatoval, že výkon už nastavil, a znovu ho neposílal.

## 6.136 – 28. 11. 2026
- Obrázek chaty: u nabíjení River (z generátoru i ze solární baterie) je vidět, kolik W do které River teče.

## 6.135 – 28. 11. 2026
- V chatě: teploty s ikonou teploměru; rozsvícená žárovka má jemné paprsky (pomalu pulzují).
- Obrázek chaty: střecha dřevníku s generátorem stejná jako na chatě; pod River už není „staré“; kabel z panelu na střeše vede z jeho pravého dolního rohu, z panelu na terase z levého dolního – nepřekrývají se; teploměr u teplot nahoře.

## 6.134 – 28. 11. 2026
- Obrázek „V chatě“ přesunutý do záložky Spotřeba (pod „Spotřeba dnes“).
- Větší čísla a písmena (štítky, názvy místností, % River, zásuvky dole – až ve 2 řádcích); ložnice jako podkroví se štítkem „patro“.

## 6.133 – 28. 11. 2026
- „V chatě“ předělané z technického výkresu na obrázek: stěny přesně podle Petrova náčrtu (terasa nad pokojem a chodbou, chodba, kuchyně s lednicí v rohu, koupelna), ložnice v patře jako podkroví pod střechou.
- Věci kreslené tak, aby byly hned poznat: lednice (dvířka, mrazák, ❄ když běží), River s madlem a % nabití, router s Wi‑Fi a Flip na poličce v pokoji (jejich baterie), žárovky (svítí = místnost se rozzáří), gauč, stůl na terase, linka, sprcha, záchod.
- Svítící čára ukazuje, odkud chata bere proud (solární baterie pod terasou, nebo River v chodbě) a kam vede (lednice, router a Flip).

## 6.132 – 28. 11. 2026
- **🏠 V chatě** – nová animace pod živou chatou (Petr): půdorys podle Petrova náčrtu (terasa, pokoj, chodba se Žlutou a Červenou River na stěně, lednice, kuchyně s malou River, koupelna, ložnice v patře). Tok do rozvodu = z čeho chata jede a kolik W (ze soláru – baterie + měnič pod terasou, nebo z River); lednice s W a tokem, když běží; místnosti se rozsvítí podle světel Tapo (terasa žlutým obvodem); % River a „⚡+W“ při nabíjení; 12 V a 230 V z malé River; ostatní zásuvky v řádku dole; teploty v místnostech, u lednice, baterie a venku. Živě s ostatními hodnotami. Ťuknutím detail s vysvětlivkami.
- **Pojistka v den dobíjení do plna** (Petr): když chata přes den doma přesto jede ze soláru, výrazné upozornění „⚠️ Dnes se solární baterie dobíjí do plna – přepni chatu zpátky na River“ (jednou; po přepnutí na River znovu připravené). Na dlaždici dál „dnes dobití do plna – nech chatu na River“ / „přepni na River“.

## 6.131 – 28. 11. 2026
- **Přes den ze soláru, kdykoli panely vyrábějí** (Petr: přímá spotřeba šetří i bez plné baterie – menší ztráty, nevybíjí se River = benzín): doma, chata na River, panely teď vyrábějí (≥ 10 W, průměr 30 min) a solární baterie od **`solar_den_od_pct` (70 #, nové nastavení)** → oranžová rada „přepni na solár – panely vyrábějí ~X W…“ a výrazné upozornění (jednou za den). Zpátky na River při `baterie_setrna_pct` (50 #) – rozdíl 70/50, ať se za chvíli nepřepíná zpátky.
- Nahrazuje „od 90 #“ i „2 h před západem“ (teď: panely vyrábějí). Beze změny: ve dny dobíjení do plna nic, pryč nic, večer/noc podle večerního pravidla (plná − zítřejší přebytek), plán se přepočítá podle skutečnosti. Ruší zimní „na solár až skoro plná“ (Petr: hranice 50 # a dny dobíjení do plna baterii chrání dost).

## 6.130 – 28. 11. 2026
- Zdroj chaty živě (Petr: chata 5 min na soláru, web pořád „napájí River“): když přijdou živé hodnoty z Flipu (Brána 1.9.22+) novější než výpočet hlídače, web určí zdroj chaty z nich (měnič měří → solár; měnič neslyšet a River do chaty dává → River) – dlaždice, rady i živá chata se přepnou hned, ne až s dalším během hlídače (do 10 min).

## 6.129 – 28. 11. 2026
- Solár při plné baterii (Petr: „97 # a jen zelená nabídka – musí to být výrazné, šetří to peníze“): přes den, doma, chata na River a solární baterie od `solar_start_pct` (90 #) → **rada „přepni na solár“ (oranžová)** a **výrazné upozornění** (priorita 4, jednou za den): výroba by se zahodila a vybíjí se River (= benzín). Dřív jen nepovinná zelená nabídka s tichým upozorněním. Beze změny: ve dny dobíjení do plna nic, pryč nic, 2 h před západem nic, zpátky na River při 50 #.

## 6.128 – 28. 11. 2026 (Brána 1.9.23)
- Hlídání 230 V (Petr: vypnul zásuvku River, ze které jela chata – nic nepřišlo; měnič byl vypnutý a Flip ho neslyšel, Brána 1.9.22 pak „nevěděla“): 
  - 230 V **je**, když měnič měří, River do chaty dává ≥ 5 W, **nebo odpovídá světlo či zásuvka v okruhu chaty** (ne River, ne generátor – bez proudu by neodpověděla).
  - 230 V **není**, když nic z toho a měnič slyším (neměří), **nebo chata naposledy jela z River** (měnič vypnutý, neslyšet) → po 1 min „⚡ Chata je bez 230 V“.
  - Když hlídač ještě neposlal čísla zásuvek River, Brána to zapíše do Deníku. Hlídač v -fc posílá i číslo zásuvky generátoru („gp“).

## 6.127 – 28. 11. 2026 (Brána 1.9.22)
- **Okamžitá upozornění přímo z Flipu** (Brána 1.9.22, kontrola po 20 s):
  - **⚡ Chata je bez 230 V** – až když trvá **déle než 1 min** (Petr: přepnutí zdroje kratší chvíli nehlásit). 230 V je, když měnič měří (INVERTING / LOW_POWER) nebo zásuvka River → chata dává aspoň 5 W (čísla zásuvek `zasuvky_river` posílá hlídač v ntfy -fc „rv“). Když Flip měnič neslyší a River nic nedává, neví – nehlásí. Po návratu „✓ Chata má zase 230 V“.
  - **⚠️ Měnič hlásí alarm** (přetížení, nízké napětí, přehřátí, porucha…) hned a „✓ už alarm nehlásí“, když skončí. Hlídač tenhle alarm s Bránou 1.9.22+ už neposílá (byl by dvakrát).

## 6.126 – 28. 11. 2026 (Brána 1.9.22)
- **Živě všechno, co jde** (Petr): 
  - **Z cloudu – River, generátor, regulátor**: otevřený web spustí na GitHubu „živý běh“ (`live.yml`, vlastní skupina – hlídače neblokuje): 10 min každých 30 s přečte EcoFlow a Solar Guardian a pošle živý balíček do větve `live` (web ho čte po 10 s). Po ~9 min ho web prodlouží, po zavření stránky skončí. Nic neřídí, neukládá ani neposílá upozornění; během nabíjení z generátoru EcoFlow nečte (dělá to smyčka hlídače). Data chaty to nestojí.
  - **Z Flipu – zásuvky, Victron, teploty, baterie Flipu** (Brána 1.9.22): hlídání světel rozšířené – po 20 s po Wi‑Fi/Bluetooth chaty; posílá se jen změna: zap/vyp hned, výkon (o 15 W a zároveň 20 %) nejvýš 1× za minutu; teploty a baterie Flipu jako doplněk. Spojení s ntfy se znovu používá (méně dat). Web hodnoty hned promítne do dlaždic i živé chaty.
- Plán, rady a upozornění dál po 10 min (počítá celý hlídač).

## 6.125 – 28. 11. 2026
- Světla živě (Petr: po chvíli „Web není napojený“, po obnovení stránky OK): spojení webu s ntfy se teď obnoví samo – po chybě, po návratu do aplikace (telefon spojení na pozadí zavírá), když 2 min nepřišel ani udržovací signál, a vždy před povelem Rozsvítit/Zhasnout (po napojení hned přijde poslední stav).

## 6.124 – 28. 11. 2026 (Brána 1.9.21)
- Světla živě – hledání chyby (Petr: světlo se z webu rozsvítilo, ale web to neviděl): v detailu Světla řádek „Živé spojení: ✓ napojeno / ✗ nenapojeno · poslední stav od Flipu HH:MM:SS“; když nový stav nepřijde, web napíše, kde je problém (web nenapojený / Flip stav neposlal).
- Brána 1.9.21: do Deníku zapíše každý odeslaný stav světel („Světla → web: …“) a proč se nepovedlo (světlo nejde přečíst, žádné nepřečteno, odeslání selhalo – HTTP kód / chyba); téma ntfy bez mezer.

## 6.123 – 28. 11. 2026 (Brána 1.9.20)
- **Světla živě** (Petr): Brána kontroluje světla Tapo každých 20 s po Wi‑Fi chaty (mobilní data nestojí) a při každé změně (vypínač, aplikace Tapo, zdání přítomnosti, web) pošle jejich stav do ntfy `<téma>-lt` (pár set bajtů). Web je při otevřené stránce napojený (SSE) a dlaždici Světla, detail i živou chatu překreslí hned; v detailu „🟢 živě“.
- **Zapínání světel z webu**: v detailu Světla u každého světla tlačítko Rozsvítit / Zhasnout. Povel jde rovnou Flipu přes ntfy `<téma>-ltc` (Flip ho poslouchá trvalým spojením spolu s probuzením), světlo se přepne za pár sekund a hned přijde nový stav. Povel starší než 2 min se neprovede. Když Flip do 30 s neodpoví, web to napíše (potřebuje Bránu 1.9.20).
- Téma ntfy dostává web jen v zašifrovaných datech (`nt`), v kódu ani v repozitáři není.

## 6.122 – 28. 11. 2026
- Živá chata (Petr): obloha podle počasí **na tuto hodinu** – hlídač nově stahuje z Open-Meteo hodinový kód počasí a oblačnost (`wxhc`, dnes a zítra). Zataženo = šedá obloha, víc mraků, bez slunce (v noci bez hvězd a měsíce); polojasno = mraky se sluncem. Bez hodinových dat denní předpověď jako dřív.
- U toku River → chata (a 12 V / 230 V) watty jako u panelů a baterie.
- Prosklené dveře do chodby hned vlevo vedle terasy (dobře vidět, i jejich světlo), okno pokoje na terase větší.

## 6.121 – 27. 11. 2026
- Oprava 6.120: komentář na řádku rozbil skript webu (stránka se nenačetla) – opraveno.

## 6.120 – 27. 11. 2026
- Živá chata: štítek „230 V“ jen u River, která napájí něco jiného než chatu (TV, PC…). River, ze které jede chata, ho neukazuje – to je vidět z toku po jejím kabelu do chaty.

## 6.119 – 27. 11. 2026
- Živá chata (Petr): kanystr (benzín v nádrži generátoru) stojí vedle dřevníku s generátorem, ne dole v řadě. Kabely generátor → River zase vidět vždy (rovné úseky), při nabíjení po nich běží pulzy.
- Štítky u River („12 V“, „230 V“) větší a jen když River opravdu něco dává (celkový výstup nad 2 W) – EcoFlow umí hlásit výkon měniče i při nulovém výstupu.

## 6.118 – 27. 11. 2026
- Živá chata (Petr): všechny kabely rovnými úseky – žádné oblouky; kabely od generátoru k River jen když generátor běží. Baterie (River, solární, kanystr) níž – kabely do chaty jsou dobře vidět. Zrušen stín pod chatou (vypadala jako ve vzduchu). Štítek „12 V“ (bez „světla“).

## 6.117 – 27. 11. 2026
- Živá chata (Petr: „modré uši“ u malé River): kabel každé River vede rovně nahoru do stěny chaty (dřív lomené vedení, u malé jen kousek s oblouky). River posunuté doprava pod chatu.
- Štítky „12 V světla“ / „230 V“ bez šipky (čitelnější). 12 V se bere přímo z EcoFlow (výstup autozásuvky), když ho hlásí, jinak výstup celkem − 230 V. Štítek je vidět jen, když River opravdu něco napájí.

## 6.116 – 27. 11. 2026
- Živá chata (Petr: „kanystr je jen symbol paliva v generátoru“): kanystr zase ukazuje benzín v nádrži generátoru, štítek „nádrž“ zrušen. Když je generátor vypnutý (nic nehlásí), ukáže poslední známý stav – z posledního měření, jinak konec posledního nabíjení (stejný údaj jako večerní kontrola). Stejně i výpočet zásoby paliva.

## 6.115 – 27. 11. 2026
- Živá chata (Petr: „proč není vidět množství paliva v kanystru“): kanystr ukazuje **benzín v kanystrech** (litry ze zásoby na kartě Palivo – zadané mínus dolité do generátoru, náplň podle objemu kanystrů). Benzín v **nádrži generátoru** je štítek „nádrž %“ nad dřevníkem.
- Vypnutý generátor do cloudu EcoFlow nic nehlásí (proto na obrázku „?“) – hlídač si teď pamatuje poslední známý stav nádrže (`gen_tank`), použije ho obrázek i výpočet zásoby paliva.

## 6.114 – 27. 11. 2026 (Brána 1.9.19)
- Méně dat z Flipu (Petr: internet chaty 5 GB): Brána posílá zprávy na GitHub **zkomprimované** (gzip + base64, „gz:“ – hlídač je rozbalí; staré nezkomprimované umí dál) a **každou jen jednou** – hlídač přijaté zprávy potvrzuje (seznam časů „ack“ v ntfy -fc), znovu jde jen nepotvrzená, nejdřív po 12 min, nejvýš 3× (dřív každá zpráva 3× vždy). Odeslání ~10 KB → ~1 KB.
- Brána u povelů (-cmd) a povolení nabíjení (-fc) stahuje jen poslední zprávu (dřív všechny za 3 h / 6 h); povel starší než 3 h se neprovede (jako dřív).
- Kolik dat přenese router, Flip a aplikace Brána, ukazuje web už dnes: dlaždice Flip → záložka Wi‑Fi a data.

## 6.113 – 27. 11. 2026
- Generátor „živě“ (Petr: změny při řízení generátoru vidět hned; internet chaty má jen 5 GB – Flip nic navíc neposílá): během nabíjení z generátoru hlídač na GitHubu po každém kroku řízení (~30 s) uloží malý šifrovaný živý balíček (generátor, River – %, příkon, benzín, plán nabíjení) do větve `live`. Web ho při otevřené stránce (s klíčem GitHub) načítá každých 10 s (nezměněný = nic se nestahuje) a hned překreslí dlaždice i živou chatu; po stisku Spustit/Ukončit sleduje 8 min. V pruhu generátoru „🟢 živě (N s)“.
- Data jdou jen mezi GitHubem a telefonem – internet chaty to nestojí nic. Mimo nabíjení beze změny (po 10 min).

## 6.112 – 27. 11. 2026
- Živá chata (Petr): kuchyně má dvě okna přes roh (vpředu a na štítové stěně); panel na střeše přímo nad panelem terasy; střecha terasy končí s chatou (nepřesahuje doprava); dveře uvnitř terasy = chodba (prosklené, svítí i na podlahu).
- Dole jedna řada: River (malá stranou, štítky „→ 12 V světla“ / „→ 230 V“ místo ikon), solární baterie pod terasou (svisle pod svou polohou), kanystr = benzín v nádrži generátoru (náplň + %). Větší čísla v krabičkách.
- Dřevník s generátorem: vidět čelo, bok i plochou střechu, stojí za terasou; kabely od generátoru ke všem River jsou vidět vždy, při nabíjení po nich běží pulzy. Zrušen samostatný ukazatel benzínu vedle generátoru.

## 6.111 – 27. 11. 2026
- Živá chata překreslená podle Petrovy fotky chaty: lakované prkenné stěny, červenohnědý šindel, zelené okapy, okno s bílými příčkami, stromy za chatou (jehličnany i listnáče). Pohled zleva shora – vidět štít s oknem ložnice (podkroví) i přední svah střechy s panelem.
- Terasa vpředu pod téměř vodorovným pokračováním střechy (na ní druhý panel), polovysoké zábradlí s truhlíky, uvnitř okno pokoje (při svícení i světlo na podlaze terasy) a dveře (chodba). Světlo terasy = svítící pásek po obvodu střechy terasy – odliší se od okna pokoje. Solární baterie na terase u zadní stěny.
- Generátor vpravo v nízkém „dřevníku“ s plochou střechou (čela polen), okénko svítí, když běží, výfuk s kouřem; ukazatel benzínu a kanystr před ním.

## 6.110 – 27. 11. 2026
- Živá chata (Petr): malá River stojí kousek stranou od velkých. Vpravo od River štítky, co napájí: **💡12 V** (12V výstup – autozásuvka, USB: výstup celkem − výstup měniče) a **🔌230 V** (výstup měniče), po jejím kabelu do chaty běží pulzy.
- Generátor: na boudě ukazatel benzínu v nádrži (⛽ %, zelená / pod 20 % oranžová / do 5 % červená), před boudou kanystr.
- Při jednom zapojeném panelu je zapojený ten na střeše chaty (Petr potvrdil).

## 6.109 – 27. 11. 2026
- Živá chata (Petr): generátor úplně vpravo ve vlastní boudě (větší); když běží, svítí uvnitř, z výfuku jde kouř a po kabelu obloukem dole teče proud do River, kterou nabíjí.
- River posunuté doleva – každá má delší vlastní kabel do chaty (kabely se nekříží).
- Terasa má téměř rovnou střechu. Panely jsou dva: na střeše chaty a na střeše terasy; při výrobě svítí, nezapojený (podle hlídače `pan.n` = 1) je šedý – pulzy jdou jen od zapojeného.
- Měsíc ve skutečné fázi podle data (výpočet ze synodického měsíce).
- Realističtěji: kopce a les na obzoru (v zimě zasněžené), prkna na stěnách, tašky na střeše, stíny pod stavbami, rámy a parapety oken, přechody barev nebe a země.

## 6.108 – 27. 11. 2026
- Živá chata (Petr): terasa přesunutá na boční stranu a natočená jako chata (podlaha na sloupcích, zábradlí, pergola se světlem); solární baterie pod terasou.
- River stojí před chatou (ve skutečnosti jsou uvnitř) a každá má vlastní kabel do chaty – i malá (12V světla, 💡 v rohu). Generátor vlevo, kabel k River obloukem pod nimi – žádná trasa už nevede přes jinou baterii.
- Toky energie elegantněji: tenké kabely jsou vidět vždy, při toku po nich běží zářící pulzy (barevné se světlým jádrem); čím víc W, tím rychleji.

## 6.107 – 27. 11. 2026
- Živá chata (Petr): chata natočená – vidět štít i střechu se třemi panely (při výrobě svítí, žlutě orámované); ložnice v patře pod štítem, pokoj a dveře (chodba) v přízemí; terasa s pergolou, zábradlím a světlem.
- Tečky toků energie výraznější – větší, se světlým okrajem, čára pod nimi sytější.
- Malá River: když napájí 12V světla, je nad ní štítek „💡12 V“ (a v detailu řádek s watty).

## 6.106 – 27. 11. 2026
- Web: **🏡 Živá chata** nahoře v záložce Teď – obrázek chaty podle skutečných dat: obloha podle času (slunce jde od východu k západu, v noci hvězdy a měsíc), mraky / déšť / sníh podle dnešní předpovědi (při sněžení sníh na střeše i na zemi), panely na střeši svítí žlutě podle výroby, okna podle světel Tapo (pokoj, ložnice, chodba ve dveřích, lampa na terase), solární baterie (#) a River (%) jako krabičky s náplní, z generátoru jde kouř, když běží, venkovní a vnitřní teplota.
- Web: **animované toky energie** – běžící tečky po čarách panely → baterie, baterie → chata, River → chata, generátor → River, baterie → River (nabíjení ze soláru); čím víc W, tím rychleji. Pod obrázkem jedna věta (z čeho chata jede, výkon panelů, generátor).
- Ťuknutím detail: větší obrázek, seznam „Kudy teď teče proud“ s watty a vysvětlivky. Jen zobrazení – nic nepočítá ani nepřepíná. Při zapnutém „omezit pohyb“ v telefonu se nehýbe.

## 6.105 – 27. 11. 2026
- Benzín v generátoru (Petr: „nechci vyprázdnit nádrž na 0 – pro motor to není dobré“): když motor běží a nádrž je na **5 %** a míň (`gen_benzin_dolit_pct`), naléhavě každou minutu „⛽ Benzín 5 % – dolij“. Na **2 %** (`gen_benzin_stop_pct`) hlídač zastaví nabíjení (vypne zásuvku 7) a naléhavě „🛑 VYPNI GENERÁTOR“ (motor na dálku vypnout zatím neumí). Po dolití zásuvku zase zapne a napíše „✓ Dolito“.
- Dolití se pozná podle skoku nádrže nahoru (i mezi nabíjeními) a zapíše se, kolik litrů se vešlo (skok × objem nádrže 4 l) – log a data `gen_refills`.

## 6.104 – 26. 11. 2026
- Ověření zdání přítomnosti: stav světel se bere ze všech zpráv Flipu (i ze starších, které Flip posílá znovu), ne jen z té, která přidá bod – zpráva z chvíle svícení se jinak zahodila.

## 6.103 – 26. 11. 2026
- Zdání přítomnosti – opravy (Petr: „18:31 chodba, 18:33 terasa – v jedné čtvrthodině? proč otazníky? a délku svícení“):
  - Byly to dvě čtvrthodiny (rozsvícení ~18:29 a ~18:31), ale v přehledu byl čas zhasnutí a šly hned po sobě. Teď se zapisuje **čas rozsvícení** a mezi rozsvíceními je **aspoň 5 min**.
  - **Otazníky:** ověření čekalo na data Flipu přes ntfy, ale Flip je posílá přes GitHub. Hlídač si teď z každé zprávy Flipu pamatuje stav světel a rozsvícení ověří z dat z doby svícení (✓ svítilo / ✗ nesvítilo), obvykle do 10 min. Stejně i světlo na příchod.
  - V přehledu i v grafu **délka svícení** (90 s, u příchodu minuty).

## 6.102 – 26. 11. 2026
- **📍 Poloha telefonu** (Petr: „využít na potvrzení reálné nepřítomnosti; plán z ní dělat nemůžeme – když už budu pryč, je pozdě; při příjezdu můžu dostat okamžitý pokyn; stará pravidla nerušit, kdyby lokace chybovala“): telefon (aplikace Automate, okruh ~2 km kolem chaty) pošle do ntfy `<topic>-geo` „prijezd“ / „odjezd“ a spustí hlídač. Hlídač to čte v každém běhu i ve smyčce nabíjení.
  - **Příjezd:** za tmy hned světlo na příchod (terasa, zhasne po 25 min), zpráva „🏠 Přijíždíš na chatu – co udělat: …“ (nejdůležitější rady z „Co teď udělat“), zdání přítomnosti se zastaví (do 12 h nebo do odjezdu).
  - **Odjezd:** zapíše se; zdání přítomnosti začne hodinu po skutečném odjezdu (když je pozdější než v plánu).
  - Plán, kalendář a světlo na příchod podle kalendáře platí dál jako záloha.
  - Karta 💡 Světla: příjezdy a odjezdy (seznam, svislé čáry 🏠 / 🚗 v grafu), na dlaždici poslední.

## 6.101 – 26. 11. 2026
- Zdání přítomnosti **jen večer** – od západu slunce do půlnoci (Petr: „ráno zloděje nepředpokládám“).
- **🏠 Světlo na příchod** (Petr: „10 min před příchodem se večer rozsvítí terasa a zůstane svítit, já ji ručně vypnu; když to neudělám do 20 min, sama se vypne – abych viděl na cestu“): příchod = konec úseku pryč (cesta je v něm). Za tmy první běh hlídače od ~15 min před příchodem rozsvítí terasu (hlídač běží co ~10 min → ±5 min), 20 min po příchodu ji zhasne (když ji Petr zhasl sám, nic se nestane). Posledních ~15 min před příchodem zdání přítomnosti nebliká. Nastavení `svetla_vitani`, `svetla_vitani_svetlo`, `svetla_vitani_pred_min`, `svetla_vitani_po_min`. V kartě Světla modře v grafu a „🏠 … na příchod“ v přehledu, na dlaždici čas.

## 6.100 – 26. 11. 2026
- Karta 💡 Světla: graf „Posledních 24 h“ – časová osa, řádek = světlo (terasa, chodba), značka = rozsvícení (zeleně svítilo, červeně nesvítilo, šedě bez potvrzení); ťuknutím na značku čas a světlo.

## 6.99 – 26. 11. 2026
- Zdání přítomnosti podle Petra: světla **S4 terasa a S3 chodba** (náhodně střídat); **první hodinu po odchodu se nesimuluje** (byl jsem tam – `svetla_simulace_od_h` = 1). Cesta = jsem pryč (úseky pryč z kalendáře už mají hodinu cesty tam i zpět).
- Nová dlaždice **💡 Světla** (Chata): kolik světel Tapo teď svítí, stav zdání přítomnosti (běží · příště ~HH:MM / od HH:MM / vypnuto), naposledy rozsvícené. Karta: co teď svítí (S1–S4) a přehled po dnech, kdy se co rozsvítilo (✓ Flip potvrdil · ✗ nesvítilo · ? bez potvrzení), nastavení k ní.

## 6.98 – 26. 11. 2026
- Zdání přítomnosti: po rozsvícení hlídač počká na data z probuzeného Flipu a do logu zapíše, jestli světlo opravdu svítí („Flip potvrdil: svítí“ / „nesvítí – povel neprošel?“ / „potvrzení nepřišlo“).

## 6.97 – 26. 11. 2026
- **💡 Zdání přítomnosti** (Petr: „když jsem podle plánu pryč a je po západu, rozsvítí se 4× za hodinu na 90 s – hodina rozdělená na čtvrtiny, v každé v náhodnou dobu“): v každé čtvrthodině se vylosuje okamžik; první běh hlídače po něm rozsvítí jedno ze světel Tapo ze seznamu (náhodně), probudí Flip, za 90 s zhasne (pojistka: kdyby běh nedoběhl, další ho zhasne). Platí od západu do východu slunce, jen když jsem podle plánu pryč. Nastavení `svetla_simulace` (zapnuto/vypnuto), `svetla_simulace_svetla` (části názvů: pokoj, chodba, loznice, terasa), `svetla_simulace_s` (90). Na zkoušku zapnuto jen „pokoj“.

## 6.96 – 26. 11. 2026
- Dlaždice Solární baterie: čas „na 50 #“ jako „kolem 17:10“ místo „~17:10“ a nezalomí se (Petr: vlnovka na novém řádku vypadala jako začátek další informace).

## 6.95 – 26. 11. 2026
- Úkoly 🔴 z večerní kontroly (do 36 h) jsou i v pruhu nahoře („🔴 z večerní kontroly: …“, ťuknutí otevře kontrolu), dokud je Petr v kartě 🔍 neodškrtne tlačítkem „✓ Hotovo“ (pamatuje si prohlížeč).
- Dlaždice Solární baterie srozumitelněji: když jsi pryč a chata jede z River, jen „jsi pryč – chata jede z River do návratu 13:00, nic nepřepínáš“ (bez rady a bez „co kdyby“). Doma / před odjezdem je informační řádek „ℹ jen pro představu – ze soláru by klesla na 50 # ~17:10 · do návratu 13:00 by vydržela“.

## 6.94 – 26. 11. 2026
- Výpadek cloudu Solar Guardian už hlídač nezastaví (26. 11. od 5:30: dispatch vrací 400 – hlídač dřív skončil a nepočítal plán, River ani upozornění). Pokračuje s posledními údaji regulátoru jako „regulátor bez dat“ (stejně jako když regulátor nevysílá): body se nezapisují, po 30 min přijde „📡 Regulátor neposílá data“ s napětím z Victronu, plán, River, generátor a ostatní upozornění běží dál.

## 6.93 – 26. 11. 2026
- Diagnostika: chyba čtení Solar Guardian vypíše i adresu a odpověď serveru (26. 11. od 5:30 jen „HTTP Error 400“ – je to dispatch `/device/getDevServerAddr`, přihlášení projde).
- Poslední funkční adresa datového serveru regulátoru se pamatuje a při chybě dispatche se použije (zabere od první úspěšné adresy).

## 6.92 – 26. 11. 2026
- Dlaždice Solární baterie před odjezdem: „kdyby jela ze soláru … do návratu“ se měří k hranici „pryč“ 25 # (jako plán a zpráva 🚗 Odjezd), ne k 50 # (Petr: dlaždice „na 50 # ~07:39, do návratu by nevydržela“ × zpráva „vydrží do návratu“ – rozpor). Totéž u „do návratu ✓/ne“, když chata jede ze soláru.

## 6.91 – 26. 11. 2026
Opravy podle večerní kontroly 25. 11.:
- **Zdroj chaty, když zásuvka River mlčí:** zásuvka Tapo na výstupu River nemá proud, když je River vypnutá (Petr: „logické“), a občas neodpoví i zapnutá. Místo „zdroj ?“ se vezme výstup té River z EcoFlow (online → její výstup bez 12 V, offline = vypnutá → 0 W). 25. 11. 07:11–12:43 by to bylo „River ŽLUT“ (EcoFlow hlásilo 70 W).
- **Testy kapacity se nepřepisují:** dva testy končící stejný den (24. 11.: 112 a 100 Ah) se střídaly pod jedním klíčem a každý běh je vypsal znovu. Za den se drží test z největšího odběru (nejpřesnější), všechny jsou v days[den]["qcs"]; zápis jen při změně.
- **Souhrn dne:** „🏠 Chata X kWh – ze soláru a · z River b“ a spotřebiče zvlášť (dřív „ze solární baterie 0,05 · z toho Lednice 0,20“ – lednice část dne jela z River).
- **Poplach „bez spojení s EcoFlow“** při nabíjení až po 2 min (River se po startu generátoru probouzejí).
- **Počasí:** jedno opakování po pár sekundách (SSL timeout, HTTP 429); jinak zůstává poslední úspěšná předpověď.

## 6.90 – 26. 11. 2026
- Večerní kontrola rozlišuje nálezy (Petr: „označ červeně, na co mám reagovat, a rovnou napiš jak“): **🔴 Udělej ty** (s postupem krok za krokem), **🔧 Oprava v hlídači** (stačí Claudovi napsat „oprav bod N“), **ℹ Jen info**. Na webu 🔴 červeně zvýrazněné, dlaždice ukazuje „🔴 N“ jen když je něco pro Petra, jinak zelená „pro tebe nic · oprav v hlídači N“.

## 6.89 – 26. 11. 2026
- Dlaždice Solární baterie: u blikajícího „!“ je pod stavem napsané proč, např. „! napětí 12,08 V – pod 12,2 V, omez spotřebu nebo přepni na River“ (Petr: „bliká červený vykřičník, nevím, co znamená“). Dřív se důvod ukazoval jen v detailu.

## 6.88 – 25. 11. 2026
- GitHub Actions: `actions/checkout@v5` místo v4 (v4 běží na zastaralém Node 20 – hlásila večerní kontrola). Na hlídač bez vlivu.

## 6.87 – 24. 11. 2026
- Všechny grafy u Rok / Vše (Solární baterie, Výroba, Spotřeba, River, náklady…): každý graf si z dat, která opravdu kreslí, zjistí první a poslední den a napíše je nahoru do karty („📅 28. 10. 2026 – 23. 11. 2026 (27 dní)“). U Roku, když data začínají později než před rokem, žluté „⚠ Data jsou teprve od … – za celý rok ještě nejsou“. Údaje ze Solar Guardian (výroba – celý rok) upozornění nemají, jen období (Petr: „některá data odpovídají – pozor na to“).

## 6.86 – 24. 11. 2026
- „Na co jela chata“ (Rok / Vše / Týden): nahoře velké skutečné období z dat („📅 29. 10. – 24. 11. (27 dní)“), u Roku / Vše žluté upozornění „Data jsou teprve od … – za celý rok ještě nejsou“. Když se čas počítá od pozdějšího dne než energie, je to u „Podle času“ napsané (Petr: „nemáš data za rok – má tam být velké info, za jaké období to je“).

## 6.85 – 24. 11. 2026
- Karta 🗓 Jsem pryč a spím bez přihlášení: místo jedné věty vysvětlení (v tomhle prohlížeči chybí klíč GitHubu, ukládá se jen v prohlížeči) a tlačítko „Vložit klíč“, které kartu zavře a ukáže okno pro klíč (dřív bylo schované pod kartou na hlavní stránce).

## 6.84 – 24. 11. 2026
- Karta Včera srozumitelně (Petr: „spotřeba za měničem 0,28 kWh – divné“): za měničem je jen to, co šlo ze soláru; když chata jela z River, tam nic není. Nově „🏠 Chata spotřebovala“ celkem (solár + River, stejně jako karta Spotřeba chaty) s rozdělením ze soláru · z River a lednicí; „🔋 Solární baterie za den“ +/− s vysvětlením; napětí jen nejnižší (horní hodnota je nabíjecí napětí a mátla); předpověď u výroby v závorce, oprava předpovědi v textu dole.

## 6.83 – 24. 11. 2026
- Karta Včera: „Předpověď výroby vs skutečnost“ jako graf – sloupce = skutečně vyrobeno, čárkovaně předpověď z předchozího večera (14 dní), ťuknutím rozdíl v %.

## 6.82 – 24. 11. 2026
- Minulá noc: graf „kolik se vzalo z baterie“ (nesrozumitelný) nahrazen grafem „Ráno po posledních nocích“ – nejnižší ranní napětí po každé noci s čárami hranice upozornění a alarmu.

## 6.81 – 24. 11. 2026
- Karta 🌘 Minulá noc (Přehled → Uplynulé) přehledně (Petr: „zmet čísel“): nahoře jedna věta s výsledkem („✓ Do 01:45 ze soláru, pak z River. Ráno 12,62 V (v klidu ~77 %) · nejníž 12,25 V“, barva podle nejnižšího napětí), graf napětí přes noc (šedě = chata na River), sloupcový graf posledních 14 nocí – kolik se vzalo z baterie (zeleně ráno ze soláru, šedě z River; ťuknutím ranní napětí), jedna věta „proč je ráno takové“. Předpověď, rozbor a tabulky jsou sbalené v „Podrobnosti“.

## 6.80 – 24. 11. 2026
- Zásuvka 7 po spuštění generátoru rychleji (Petr: „nefunguje, nebo s velkým zpožděním – může se zapnout do 30 s“): 24. 11. hlídač čekal 1 min a Flip povel četl až při svém měření (bez zátěže jednou za 10 min). Teď: povel hned, jak hlídač vidí motor bez zátěže, a zároveň probuzení Flipu (jako ⚡ Načíst), takže ho provede do pár sekund; opakuje se po 1 min. Nezávisí už na tom, jestli běží „relace“ nabíjení (od 6.68 se bez zásuvky nespustila – automatika by bez tlačítka na webu nezapnula nic). Naléhavé upozornění po 3 min (dřív 4).

## 6.79 – 24. 11. 2026
- Pojistka „🚨 River nabíjejí jen na ~200 W“ jen pod 90 % nabití River (24. 11. 20:30: „malá bere 248 W (chci 360 W)“ – malá byla skoro plná a nabíjení sama zpomalila, jak to River na konci dělají; generátor jel na 1400 W). Dřív hranice 95 %.
- Hlavní příčina: malá (256 Wh) na 361 W rostla ~2,4 %/min a hlídač bral víc než 2 %/min jako nevěrohodný údaj – počítal dál s 55 %, i když měla 99 %. Věrohodná rychlost se teď počítá podle příjmu a velikosti River.

## 6.78 – 24. 11. 2026
- „Co teď udělat“ a dlaždice EcoFlow ukazují nabíjení, když ho plán chce (večerní kontrola 24. 11.: plán „nabít ČERV“, rada „nic“): hlavní rada **„nabij ČERV aspoň na 35 % (když to jde, do plna) – začni nejpozději v 20:00“**, dokud River není na minimu a nenabíjí se.
- Když se nabíjí, nebo už je River nad minimem (Petr: „když dojde benzín a je to nad potřebnou hranicí, generátor hned nepouštím“), je to jen informace: „nabíjí se – minimum 35 % splněno, dál jen do plna (není nutné)“ / „ČERV 48 % – minimum splněno, dobít do plna můžeš, ale není to nutné“. Do plna nebo do konce dne.

## 6.77 – 24. 11. 2026
- Doma přes den na solár i pod 90 # (Petr: „úspora vzniká i tím, že panely krmí chatu přímo; jsem doma, při 50 # přepnu“): hranice 90 # pro přepnutí z River na solár zrušena. Plán poradí „přepni na solár – plán s tím počítá“ (jednou za den i zprávou), kdykoli tím ušetří River; při 50 # „přepni na River“. Večer a v noci platí dál zítřejší přebytek, pryč 25 #.
- Zdraví baterie: v **den dobíjení do plna** plán doma přes den solár nenabízí (dřív jen nebyla nabídka, plán ho radit mohl). Na dlaždici Solární baterie „ℹ dnes dobíjení do plna – nepřepínej na solár (chata jede z River, aby se baterie nabila do Float)“; když chata v takový den jede ze soláru, rada „přepni na River“.
- Nepovinná nabídka při plné baterii (90 #) zůstává, když s ní plán nepočítá.

## 6.76 – 24. 11. 2026
- Odjezd (Petr: „důležitější je úspora peněz při zachování zdraví baterie“): pravidlo „z River na solár až od 90 #“ při odjezdu neplatí. Plán při odjezdu poradí solár, kdykoli tím ušetří River a baterie do návratu nespadne pod 25 # (`solar_pryc_pct`). Doma přes den 90 # platí dál (baterie se nechá dobít do plna – zdraví AGM).

## 6.75 – 24. 11. 2026
Pravidla solární baterie podle Petra – **hlavní kritérium je úspora peněz (co nejméně z River / generátoru) při bezpečném vybití soláru**:
- **Přes den** (panely vyrábějí a krmí chatu přímo) smí solár až na **50 #** (jako dosud).
- **Bez slunce (večer, noc) a jsem doma** smí solár klesnout jen o tolik, kolik zítra doplní přebytek (výroba nad spotřebu chaty), tj. nejníž na „plná − zítřejší přebytek“, aspoň 50 #. Bez přebytku jede večer a noc River. Výjimka (přebytek by jinak propadl, protože baterie bude plná) se tím počítá sama. Při stejné energii vyhrává solár přes den (6.32).
- **Když jsem pryč** (přepnout nejde) smí solár až na **25 #** (`solar_pryc_pct`, alarm ~20 # + rezerva), i přes noc – každá Wh ze soláru je Wh, kterou neplatí River; baterie se pak klidně dobíjí pár dní. Pod ~20 # nikdy. Platí pro plán i pro plán odjezdu.
- **Plán vychází jen ze skutečnosti:** rada „přepni teď na X“ (doma, vzhůru), která se do hodiny nesplní, se dál nepočítá – plán počítá s tím, na čem chata jede (do přepnutí nebo do konce dne). Když pak River nevystačí, přijde rada nabít. (24. 11.: plán od 13:44 každou hodinu počítal „za hodinu přepneš na solár“, ČERV mezitím klesla na 20 % a rada „nabij“ nepřišla.)
- Když plán se solárem TEĎ počítá, rada i zpráva zní „přepni na solár – plán s tím počítá“ (ne „můžeš“) a zpráva řekne, že po hodině se přepočítá bez soláru. Nabídka při plné baterii (90 #), se kterou plán nepočítá, zůstává nepovinná.
- Beze změny: z River na solár až od 90 # (6.7), hranice 50 / 45 / ~20 #, upozornění „zpátky na River“ jen doma a vzhůru.
- Diagnostiky 6.69 a 6.70 (varianta „celou dobu solár“) odstraněny.

## 6.74 – 24. 11. 2026
- Dlaždice Solární baterie: když chata jede z River, řádek „ze soláru na 50 #“ je nově šedý „ℹ kdyby jela ze soláru – na 50 # … (jen informace)“, ať je jasné, co je rada („přepnout na solár?“) a co jen informace.

## 6.73 – 24. 11. 2026
- Oprava počítadla #: bod bez dat z Flipu (Victron spí, chata na River) se dřív počítal jako „běžná chata 30 W ze solární baterie“ (−2,9 A). V noci na River to přerušovalo klid baterie (nevznikl test kapacity) a mírně ubíralo #. Nově se vezme zdroj z posledního známého bodu (nejvýš 30 min).

## 6.72 – 24. 11. 2026
- Diagnostika (jen log): body bez slunce za posledních 9 h, které přerušily klid baterie (mezera v datech / proud) – proč z noci nevznikla klidová kotva.

## 6.71 – 24. 11. 2026
- Diagnostika testu kapacity (jen log): klidové kotvy za poslední 3 dny a u každé dvojice, proč z ní test je / není (změna nabití, doba, Ah, neznámý odběr).

## 6.70 – 24. 11. 2026
- Diagnostika plánu (jen log): i varianta „solár, dokud jde přepínat (doma a vzhůru), na noc / odjezd River podle plánu“ – kam by baterie klesla a kolik Wh z River by se ušetřilo.

## 6.69 – 24. 11. 2026
- Diagnostika plánu (jen log): když plán solár vůbec nebere (např. v noci jede River a solární baterie je plná), hlídač spočítá variantu „celou dobu solár“ – kam by baterie klesla, kdy, hranice, start soláru, kapacita a spotřeba. Podklad pro rozhodnutí, proč se v noci nejede ze soláru, když je ráno ve Float.

## 6.68 – 24. 11. 2026
- Jedno upozornění na jedno přepnutí: „🌙 Před spaním přepni chatu na River“, „🔌 Přepni chatu na River … hned / do ~HH:MM“ a „🔁 Před spaním (do …) přepni chatu na River …“ radí totéž (ze soláru na River). Teď běží jen to, které začalo první (s opakováním, Řeším / Za 30 min / Za 1 h); ostatní se nespouští (23. 11. večer jich chodilo 2–3 najednou, ~27 za 2 h). „🌙 Před spaním“ teď říká i na kterou River (podle plánu).
- „Přepni na River hned“ jen když už opravdu není čas – když plán chce River, ale přepnout stačí před spaním / do ~HH:MM, upozornění to tak napíše a přijde 30 min předem (dřív „hned“ a zároveň „do 00:00“).
- Kalendář, který jeden běh nejde načíst (vypršel čas), se vezme z posledního načtení (do 12 h) – plán kvůli tomu na chvíli neztratí odjezd a rada nepřeskočí ŽLUT → ČERV → ŽLUT.
- Před odjezdem / spaním z River na jinou River jen když ta, ze které chata jede, nevydrží do návratu / probuzení aspoň s hodinovou rezervou (24. 11. ráno: „přepni na ČERV“, i když ŽLUT vydržela do 14:09 a návrat byl 13:00). Platí pro upozornění, Co teď udělat i zprávu „🚗 Odjezd“.
- „🚗 Odjezd: nech chatu na River X“ porovnává i KTEROU River – dřív stačilo, že chata jede z nějaké River (24. 11. „nech na ČERV“, ale jela z ŽLUT).
- Nabíjení z generátoru se samo zahájí, jen když některá River opravdu bere – starý údaj o výkonu generátoru po konci nabíjení už nezaloží nové „nabíjení“ se souhrnem 0,01 kWh.

## 6.68 – 24. 11. 2026
- Nová dlaždice **🔍 Večerní kontrola** (Přehled → Dlouhodobě): naplánovaná úloha „Chata – večerní kontrola“ (Claude, každý den 19:35) zapisuje výsledek do `kontrola.txt`; dlaždice ukáže poslední výsledek (✓ bez nálezů / počet nálezů), karta historii za 30 dní a u každé kontroly **💬 Zeptat se Clauda** (nový chat s vloženým textem kontroly).

## 6.67 – 24. 11. 2026
- Náklady: plyn a voda po dnech rovnou z lahví a odečtů (dřív měsíční součet rozpočítaný na dny v měsíci – lahev zapojená 25. se roztekla i do dnů před ní).
- Primotop podle zimy: lahev se rozpočítá podle denostupňů (o kolik byl den chladnější než 18 °C) – chladný den víc, teplý málo nebo nic. Venkovní teplota po dnech z Open-Meteo u chaty (`tout_day`, 92 dní zpět, pak průběžně). Platí i v kartě Plyn a voda.

## 6.66 – 23. 11. 2026
- Voda přes zimu: záznamy „voda_vyp“ / „voda_zap“ (tlačítka 🚱 Voda zavřená / 💧 Voda puštěná v Plyn a voda, s odečtem vodoměru). Spotřeba mezi odečty se rozpočítá jen na dny, kdy voda tekla; přes zimu 0. Zapsáno: zavřeno 14. 11. 2026.
- Připomínky: voda zavřená → od 1. 3. každou sobotu v 9:00 „💧 Je voda v chatě puštěná?“, dokud nepotvrdíš; voda puštěná → každý měsíc od 1. dne denně v 9:00 „💧 Zadej stav vodoměru“, dokud v tom měsíci odečet není.

## 6.65 – 23. 11. 2026
- Lednice v teple (Petr: „neutáhne to, není to porucha, nic s tím neudělám“): když je v pokoji ≥ 25 °C (`lednice_teplo_C`), „běží bez přestávky“ a „teplá lednice“ se nehlásí – dlaždice jen oranžově „nestíhá – v pokoji X °C (teplem)“. Upozornění v teple jen když je v lednici nad 11 °C (`lednice_kriticka_C`) déle než 1 h, nebo kompresor stojí / zásuvka bez proudu. Pod 25 °C v pokoji beze změny.

## 6.64 – 23. 11. 2026
- Řádek „na 50 #“ i když chata jede z River – „ze soláru na 50 # ~HH:MM“ (kdyby se teď přepnulo); před odjezdem / během nepřítomnosti s porovnáním „do návratu HH:MM ✓ / ne“.

## 6.63 – 23. 11. 2026
- Dlaždice Solární baterie (chata ze soláru): řádek **„na 50 # ~HH:MM (za X h Y min)“** – kdy baterie klesne na spodní hranici; „do rána ne“ / „už pod 50 #“. Stejný výpočet jako výhled dne (výroba podle předpovědi, obvyklý odběr).

## 6.62 – 23. 11. 2026
- Nová dlaždice a karta **💰 Náklady** (sekce Spotřeba): **⚡ Jen elektřina** – každý den kolik chata vzala z River × cena 1 kWh v chatě z nabíjení generátorem (cena paliva ÷ využitelná energie, průměr za posledních 60 dní; ze soláru 0 Kč; i zpětně). **💰 Celkem** – elektřina + plyn a voda + jednorázové výdaje. Období Týden / 4 týdny (po dnech) / Rok (po měsících) / Vše (po rocích), tabulka **Po rocích**.
- **🔧 Jednorázové výdaje** (komponenty, opravy, náhradní díly, jiné) – zápis tlačítkem ＋ Výdaj, ukládá se do `vydaje.txt`.

## 6.61 – 22. 11. 2026
- Pojistka „River jen na 200 W“: když se nabíjí, River není plná, hlídač pro ni chce ≥ 350 W a ona přes 2 min bere jen ~200 W → naléhavě každou minutu „🚨 River nabíjejí jen na ~200 W – nastavení se nedaří“ (s poslední chybou EcoFlow); po nápravě „✓ River zase nabíjejí plným výkonem“.
- Vypnutý generátor (došlo palivo, vypnul jsem ho) se v EcoFlow tváří jako offline → už nechodí „🚨 generátor – bez spojení s EcoFlow“; to jen když River dál berou (generátor jede, jen o něm EcoFlow neví). Text u generátoru bez věty o River a Bluetooth.

## 6.60 – 22. 11. 2026
- **Oprava: River na 200 W uprostřed nabíjení.** Generátor (EcoFlow) občas hlásí 0 W, i když River berou 1400 W → hlídač usoudil „nenabíjí se“ a po 90 s stáhl všechny na 200 W. Teď se nabíjí, když generátor dává > 100 W **nebo** River berou dohromady > 150 W.
- Konec dřív: River na ≥ 99 %, která dobírá už jen < 100 W, se počítá jako plná → „⛽ Nabíjení skončilo – vypni generátor“ hned, když jsou takové všechny (dřív až když přestaly brát úplně, i 10–20 min).
- ~5 min předem „⛽ Za ~5 min hotovo – připrav se vypnout generátor“.

## 6.59 – 21. 11. 2026
- River bez spojení s EcoFlow při nabíjení z generátoru: hlídač počítá s jejím posledním nastavením (sám ho zná) jako s pevným odběrem, ostatním dá jen zbytek; upozornění každou minutu říká, na kolik jede. Když jí výkon nastavíš jinak přes Bluetooth, zadáš ho v kartě ⚡ Výkon generátoru („Nastavil jsem“, `gen_off`).
- Generátor běží (motor) bez zátěže a River nic neberou → po 1 min hlídač zapne zásuvku generátoru (7) přes Flip („🔌 Zapínám zásuvku 7“); když se do 4 min nic nezmění, naléhavě každou minutu „🚨 Generátor běží, ale nic nenabíjí – zapni zásuvku 7“. Jen během nabíjení (po ▶️ Start).

## 6.58 – 21. 11. 2026
- Oprava 6.57: falešné „🚨 generátor – bez spojení s EcoFlow“ – generátor má v datech dva záznamy a ten z vývojářského rozhraní (nepovolený) se tvářil jako offline. Teď jen když není online žádný a výkon generátoru neznáme.

## 6.57 – 21. 11. 2026
- Během nabíjení z generátoru: River nebo generátor bez spojení s EcoFlow → naléhavé „🚨 … – bez spojení s EcoFlow, oprav hned“ **každou minutu**, dokud se nepřipojí; pak „✓ … zase spojení s EcoFlow“.

## 6.56 – 21. 11. 2026
- Nabíjení z generátoru: velká River bez spojení s EcoFlow (offline) se ovládat nedá a jede na posledním nastavení (200 W) – hlídač s ní teď počítá jako s pevným odběrem (ostatním nedá celý výkon) a jednou pošle „⚠️ ŽLUT nemá spojení s EcoFlow – výkon jí nenastavím“. (21. 11.: ŽLUT offline → ČERV dostala celý výkon, ŽLUT zůstala na 200 W.)

## 6.55 – 21. 11. 2026
- Částečná lahev plynu (Petr: „cenu zadávám vždy za celou lahev, množství jen odhaduju“): cena 1 kWh = cena celé lahve ÷ 10 kg × spotřeba g/kWh ze spotřebovaných plných lahví. Odhad kg se do ceny ani do kalibrace nepočítá; v přehledu lahví „bylo v ní asi X kg (podle výroby)“. Dřív cena celé lahve ÷ kWh z částečné (103 Kč/kWh).

## 6.54 – 20. 11. 2026
- Generátor → graf Výkon generátoru: místo 48 h jen poslední (nebo běžící) nabíjení po 30 s – generátor i do River, bez zvětšování.

## 6.53 – 20. 11. 2026
- Generátor → Průběh: graf **od začátku tohoto nabíjení po 30 s** – kolik generátor dává a kolik jde do River (místo hledání v grafu za 48 h).

## 6.52 – 20. 11. 2026
- ⚡ Výkon generátoru: za políčkem „W · min 400 W“ (2 velké River × minimum 200 W); méně než 400 W web nepustí.

## 6.51 – 20. 11. 2026
- ⚡ Výkon generátoru: právě zadaný výkon (nebo Automaticky) se v nadpisu ukáže hned s „(nastavuje se)“ – data z hlídače přijdou až po skončení jeho běhu (~3 min), do té doby karta ukazovala předchozí hodnotu.

## 6.50 – 20. 11. 2026
- ⚡ Výkon generátoru: „ručně 600 W“ zůstávalo vidět i po skončení nabíjení (ukončený plán si ho pamatoval), i když se hlídač na konci nabíjení na automatiku vrátil. Teď se ukazuje jen během nabíjení, mimo něj jen čerstvě zadaný „(příští nabíjení)“.

## 6.49 – 20. 11. 2026
- Nastavení výkonu velkých River: když vývojářské rozhraní EcoFlow odmítne (od 20. 11. kód 1008 u všech tvarů), zkusí se stejná cesta jako u malé – přes přihlášení aplikace (MQTT).

## 6.48 – 20. 11. 2026
- EcoFlow od 20. 11. odmítá nastavení nabíjecího výkonu velkých River („request fail, please check your params“) – automatika ani návrat po nabíjení nefungovaly. Zkouší se i další tvary příkazu (pauza 255 jako aplikace, bez pauzy, id jako řetězec), ten, který projde, si hlídač pamatuje; v záznamu běhu je vidět, co EcoFlow vrací.

## 6.47 – 19. 11. 2026
- Generátor → Průběh: místo „Generátor 397 W z 600 W“ dva řádky – „Generátor teď dává 397 W“ a „Pro River nastaveno 600 W (ručně / automaticky)“, palivo zvlášť.
- ⚡ Výkon generátoru: nejdřív zadání a tlačítka, vysvětlení pod nimi.

## 6.46 – 19. 11. 2026
- Nabíjení z generátoru: River, která přes 2 min nic nebere, i když má nastavený výkon (nezapojená do generátoru), nedostane podíl – dostanou ho ostatní. Jakmile začne brát, zase se počítá. (Malá dostávala 200 W a brala 0 W → velké jen 2× 200 W.)

## 6.45 – 19. 11. 2026
- Zadaný výkon generátoru = kolik dostanou River dohromady, bez rezervy 100 W (600 W → 500 W k rozdělení, k tomu minimum 100 W malé River, která nebrala → velké jen 2× 200 W).

## 6.44 – 19. 11. 2026
- Generátor → Start: pořadí karet – Nabíjení (ovládání), Jiný spotřebič, Výkon generátoru, pak Průběh a Lahev.

## 6.43 – 19. 11. 2026
- Zadaný výkon generátoru zruší „ubrat pro jiný spotřebič“ (jinak by se ubíralo dvakrát – zadaný výkon už je, kolik dostanou River).

## 6.42 – 19. 11. 2026
- Výroba → Generátor → ▶️ Start: karta **⚡ Výkon generátoru** vždy vidět (i když se nenabíjí). Výkon se zadá rovnou (W) a hlídač ho do půl minuty rozdělí mezi River – už se nenastavuje v aplikaci EcoFlow. Platí do konce nabíjení (když se nenabíjí, pro příští nabíjení do 6 h); „↩︎ Automaticky“ vrátí gen_max_*. Nastavení `gen_rucne` = „W:čas“.

## 6.41 – 19. 11. 2026
- Generátor: karta ✋ Ruční výkon hned pod Průběh (před Jiný spotřebič), ať se při docházející lahvi dá rychle najít.

## 6.40 – 19. 11. 2026
- Řádky na dlaždicích se zalamují čitelně: když se hodnota vedle popisku nevejde, přejde na další řádek a zalomí se po slovech. Dřív se popisek mačkal po písmenech („p / ř / e…“) a hodnota přetékala.

## 6.39 – 19. 11. 2026
- „☀️ Dnes můžeš chatu přepnout na solární baterii“ už nechodí v okamžiku odjezdu z kalendáře (v 6:03, když už jsem byl pryč a přepnout nešlo) – před odjezdem radí plán 30 min předem (6.37). Nabídka i rada „můžeš přepnout na solár“ jen když jsem doma a vzhůru.

## 6.38 – 19. 11. 2026
- Plán: „teď přepnout“ jen když jsem doma a vzhůru – pryč nebo ve spánku plán počítá s tím, z čeho chata jede (dřív v 6:04 po odjezdu „přepnout na solár? ano ✓“).

## 6.37 – 19. 11. 2026
- Rada a upozornění „před odjezdem / spaním (do HH:MM) přepni na …“ obecně: když plán na začátku dalšího úseku, kdy jsem pryč nebo spím, chce jiný zdroj (solár ↔ River, River ↔ River), než ze kterého chata teď jede. Upozornění 30 min předem. Dřív jen když napájecí River do té doby dojde.

## 6.36 – 19. 11. 2026
- Oprava: plán posílal sloučené úseky s koncem prvního z nich (solár 05:50–06:00 místo do 10:00) → po 06:00 dlaždice psala „přepnout na solár? ne – plán jede z River“ a vedle rada „můžeš přepnout na solár“.
- Dlaždice Solární baterie: bez řádku „nabití %“ od regulátoru (vedle # matl, je v detailu); rada o přepnutí na solár se neopakuje, když ji už říká řádek „přepnout na solár?“.

## 6.35 – 19. 11. 2026
- River „se vypnula“: když chata už jede z jiné River nebo ze soláru, upozornění se zruší (✓ … chata už jede z …) – dřív zůstalo červené, i když bylo vyřešeno. Dokud vyřešené není, titulek i řádek na dlaždici EcoFlow rovnou říkají řešení: „– přepoj chatu na River X“ / „– přepni chatu na solár“ / „– pusť generátor a nabij River“.

## 6.34 – 18. 11. 2026
- Hodinky (bez nové instalace – mění se jen, co hlídač posílá): stav „solár · nabito“ (je jasné, že první řádky jsou solární baterie); když chata jede z River, jeden blok stejnými slovy jako web a okno: „🔋 ŽLUT 85 % · vydrží 13 h 23 min / do zítra 04:27 ✓ / 🏠 30 W · od 15:46 · 0,42 kWh“ a samostatný řádek „🏠 odběr“ se neposílá.

## 6.33 – 18. 11. 2026
- Spotřeba chaty: „obvykle do teď“ a procenta ze stejného zdroje jako velké číslo dlaždice (energie zásuvek – dnes denní součet, minulé dny hodinová historie zásuvek do stejné denní doby). Dřív hlídač integroval body a díry vynechal (1,03 kWh na dlaždici vs +51 % proti 0,42).
- Když je spotřeba o 30 % a aspoň o 0,15 kWh vyšší než obvykle: řádek **„proč víc“** – 1–3 největší rozdíly nad 50 Wh (zásuvky a „ostatní (TV, telefon…)“), lednice zvýrazněná ⚠. Stejný rozpad v upozornění „Chata dnes bere víc než obvykle“.

## 6.32 – 18. 11. 2026
- Oprava 6.31: „skoro stejně z River“ = rozdíl do 100 Wh od nejlepší varianty (dřív zaokrouhlení na 100 Wh – 220 a 256 Wh padly do různých stovek a varianta se solárem přes den prohrála).

## 6.31 – 18. 11. 2026
- Plán River / solár: když dvě varianty berou z River skoro stejně (po 100 Wh), vyhraje ta, kde solár jede, když panely vyrábějí (výroba jde rovnou do spotřebičů, bez ztrát baterie). Solár do noci jen když to jinak nejde. Klíč hledání: (Wh z River / 100, rezerva, −výroba spotřebovaná rovnou / 0,5 Ah, vyrovnání River, přepnutí, …).

## 6.30 – 18. 11. 2026
- Log (diagnostika plánu): když plán přejde ze soláru na River, řádek „Plán – solár dál místo …: nejníž ~X # …“ – kam by solární baterie klesla, kdyby jela dál.

## 6.29 – 18. 11. 2026
- Grafy za měničem (220 V – zásuvka za měničem, Odběr za měničem, Spotřeba chaty ze soláru, zásuvky za měničem, odběr z baterie): když chata jede z River a nejsou data, místo „Zatím málo dat“ – „Chata jede z River – měnič a zásuvka za ním jsou vypnuté, není co měřit (0 W)“.

## 6.28 – 18. 11. 2026
- Plán River / solár: zrušeno pravidlo 5.219 „solár vybíjet jen tolik, kolik zítra panely doplní“ (v zimě by se solár nezapojil nikdy). Platí jen hranice 90 # (od ní na solár) a 50 # (spodní hranice) – stejně jako nabídka a upozornění.
- „přepnout na solár? ne – až od 90 #“, jinak „ne – plán jede z River“.

## 6.27 – 18. 11. 2026
- EcoFlow: výdrž River slovy – „napájí chatu · vydrží ~13 h 23 min (do zítra 04:27)“, stejně „v klidu · utáhne chatu ~…“.
- Dlaždice Solár „přepnout na solár?“: místo „ne – šetří se“ skutečný důvod plánu – „ne – zítra by ji panely nedobily“ (zítřejší přebytek < 5 Ah), jinak „ne – plán jede z River“.

## 6.26 – 17. 11. 2026
- Plyn a voda: nová karta **Spotřeba** se záložkami 🍳 Vaření / 🔥 Primotop / 🚿 Sprcha / 💧 Voda. Voda po rocích v m³ (odečty jsou řídké – neúplný rok světlejší, pod grafem m³ a Kč za rok a od kdy do kdy odečty). Plyn po měsících / rocích v kg (lahev rozpočítaná na dny, které vydržela; světlejší = odhad, lahev ještě nedošla), pod grafem jak dlouho lahev obvykle vydrží a kolik lahví letos.
- spotreba.txt: dva zápisy primotopu z 2. 10. (koupené, zatím nezapojené lahve) zakomentovány – zápis „🔄“ = zapojení nové lahve.

## 6.25 – 17. 11. 2026
- Oprava 6.24: hlavní stránka byla prázdná (chyba v obarvování dlaždic – proměnná použitá před definicí).

## 6.24 – 17. 11. 2026
- Barvy dlaždic jedním pravidlem – barva svítí tam, kde se má něco udělat: **Solár** a **EcoFlow** podle nejhorší rady na nich (oranžová = čeká tě to, např. „nabij River – začni nejpozději ve 20:00“; červená = naléhavé). **Výhled** (noc, zítřek) jen informuje – nejvýš oranžová. **🗓 Jsem pryč a spím** bez varovné barvy (je to rozvrh).

## 6.23 – 17. 11. 2026
- Dlaždice 🧾 Plyn a voda přesunuta ze záložky Přehled (Dlouhodobě) do záložky Chata.

## 6.22 – 17. 11. 2026
- Karta Teploty / chladnutí: pod hlavním grafem zase čísla, klidným písmem – „🔥 Zatop do 16:40 (21 °C bude ~17:40)“ a „🛏️ Ve 0:00 mít aspoň 22,3 °C (ráno 7:00 → 21 °C)“; v nadpisu „teď X °C“. Velká tučná čísla v Podrobnostech pryč (byla by dvakrát).
- Graf: čára „minimum“ jen do spaní (popisek vlevo), „cíl ráno“ od spaní (popisek vpravo) – při stejné hodnotě (21 °C) se nápisy nepřekrývají.

## 6.21 – 17. 11. 2026
- „při 50.0 #“ → „při 50 #“. V Nastavení „Šetrná hranice baterie“ → „Spodní hranice baterie“.

## 6.20 – 17. 11. 2026
- Jedna sada hranic solární baterie (Petr: „moc podmínek = zmatek“): **90 #** plná → přes den nabídka na solár (místo 98 #), **50 #** spodní hranice → „přepni na River“, **45 #** důrazně (místo 75 / 70 # a starého „šetři ji“), **~20 #** alarm. Platí vždy, když chata jede ze soláru, ne jen po nabídce. Nastavení `solar_plna_pct`, `solar_zpet_pct`, `solar_zpet_durazne_pct` a nepoužívané `hash_upozornit` zrušeny.
- Ve dny dobíjení solární baterie do plna se na solár nenabízí – dlaždice „ne – dobíjí se do plna“, rada „nech chatu na River“.

## 6.19 – 17. 11. 2026
- Solár z plné baterie: upozornění při 75 # a 70 # chodí i když jsou River skoro prázdné (pod 20 %) – pak „River jsou skoro prázdné – nabij je generátorem a pak přepni chatu na River“. Pod 70 # už chata ze soláru jet nemá.

## 6.18 – 17. 11. 2026
- Plná solární baterie přes den (≥ 98 #, `solar_plna_pct`), chata na River, jsem doma, do 2 h před západem → nepovinná rada a jednou za den upozornění „☀️ Solární baterie je plná – můžeš chatu přepnout na solár“ (regulátor ve Float panely přiškrcuje, výroba by se nevyužila). Dlaždice Solár: „přepnout na solár? ano · zpět při 75 #“.
- Když po nabídce chata přejde na solár: při 75 # (`solar_zpet_pct`) „přepni chatu zpátky na River“, při 70 # (`solar_zpet_durazne_pct`) důrazně. Jen když jsem doma a vzhůru (ne v době spánku podle nastavení spaní / vstávání) a nějaká River má aspoň 20 %.

## 6.17 – 16. 11. 2026
- Log: řádek „Hodinky: venku (OUTDOOR) …, pokoj …“ – co hlídač poslal do komplikace teploty.

## 6.16 – 16. 11. 2026
- Hodinky + ciferník 1.11: velké číslo v kruhu teploty = venku u chaty z teploměru OUTDOOR (hlídač posílá `ven`, jen měření do 30 min). Když měření chybí nebo jsou data starší než 1 h, jako dřív předpověď Open-Meteo. Ciferník Chata kreslí pod ním menší šedé číslo = pokoj (title komplikace).

## 6.15 – 16. 11. 2026
- Hodinky 1.10: komplikace teploty ukazuje dvě hodnoty – hlavní venku, menší (title) teplota v pokoji na chatě. Hlídač ji posílá v souhrnu pro hodinky (`pk`, jen čerstvé měření do 30 min); hodinky ji ukážou, jen když data nejsou starší než 1 h. Komplikace se obnovuje po 10 min (dřív 30).

## 6.14 – 15. 11. 2026
- Cena → Grafy: místo „Kolik stálo nabíjení každé River“ (součty Kč závisely na tom, jak moc byla River vybitá) graf „Je některá River dražší?“ – Kč za 1 kWh, které River opravdu přibyla (přírůstek % × změřená kapacita), po nabíjeních / týdnech / měsících. Pod nadpisem cena plného nabití 0→100 % každé River za zobrazené období.

## 6.13 – 15. 11. 2026
- Cena nabíjení: přepínač „Dny“ → „Nabíjení“ – jeden sloupec / řádek = jedno nabíjení (dřív se dvě nabíjení v jednom dni sčítala). Týdny / Měsíce / Roky dál součty.
- Cena nabíjení na benzín: když je spotřeba změřená z tankování do plna, každé nabíjení = kWh × l/kWh × Kč/l (14. 11. vycházelo 60 Kč kvůli skoku ukazatele nádrže).

## 6.12 – 15. 11. 2026
- Dlaždice EcoFlow, River, která napájí chatu: „napájí chatu · vydrží ~4:13 h (do zítra 00:13)“.

## 6.11 – 15. 11. 2026
- Dlaždice EcoFlow, vypnutá River: „utáhne chatu ~12:44 h (do zítra 08:43)“ a když ji plán chystá na později, i „podle plánu od 0:00 → do … (~h:mm)“. Hlídač počítá výdrž od plánovaného přepnutí (`rv_run_plan`).

## 6.10 – 15. 11. 2026
- Rada „přepni na River X“, když chata už jede z jiné River, a upozornění na vybitou River patří na dlaždici EcoFlow, ne k soláru (u soláru jen přepnutí solár ↔ River).

## 6.9 – 15. 11. 2026
- Zásoba benzínu: z kanystrů se odečítá každé tankování generátoru po zadání zásoby (zadané litry, jinak odhad z posledního stavu nádrže × objem); celkem = kanystry + nádrž. Dřív se odečítalo spálené podle % nádrže (nespolehlivé).

## 6.8 – 15. 11. 2026
- Spotřeba benzínu: když jsou dvě tankování do plna a u druhého zadané litry, platí litry ÷ kWh mezi nimi (spolehlivější než ubylá % nádrže – ukazatel jednou po startu skočil o 22 %). Objem nádrže 4 l ověřen (Petr 15. 11.).

## 6.7 – 15. 11. 2026
- Plán: z River na solár až když je solární baterie skoro plná (`solar_start_pct`, 90 #) – do té doby jde celá výroba do baterie (plnější baterie, žádné hlášky pod 50 #). Když chata na soláru už jede, jede dál do šetrné hranice. Solár dřív jen když to jinak nejde. Rady „přepni na solár“ / „můžeš přepnout“ podle toho.
- Karta Solár → Odběr za měničem: když je měnič vypnutý (chata na River), píše to místo „Zatím málo dat“.

## 6.6 – 15. 11. 2026
- Mráz a vybitá solární baterie: upozornění i dlaždice říkají, na kolik nabít – „nabij aspoň na 50 #“ (= mraz_hash + 10, kdy upozornění končí).

## 6.5 – 15. 11. 2026
- Upozornění „River má jen X %“: druhá River se bere i vypnutá (v EcoFlow offline) podle posledního známého % – dřív se přeskočila a zpráva psala „druhá je taky skoro prázdná, pusť generátor“, i když ŽLUT měla 99 %.

## 6.4 – 14. 11. 2026
- Teploty → Chladnutí: nahoře jeden velký graf „Pokoj – teď až do rána“: skutečná teplota, odhad bez topení až do vstávání, svislé čáry teď / spaní / vstávání, vodorovné hranice cíl ráno a minimum, zelená tečka + křivka „na kolik vytopit“ (od spaní k cíli ráno), ťuknutím teplota v libovolném čase. Pod ním dvě věty (na kolik vytopit / kdy bez topení minimum). Všechno ostatní v rozbalovacích Podrobnostech.
- Hlídač: odhad chladnutí až do vstávání (dřív 10 h), nová křivka `heat.bed_curve`.

## 6.3 – 14. 11. 2026
- Grafy spotřeby: body bez měření zásuvek (doplněné z regulátoru) se v hodinách, kde měření jsou, vynechají. Dřív se plnily hodinovým průměrem zásuvek → „ostatní“ skákalo mezi skutečnou hodnotou a 0 W (průměr lednice ≈ okamžitý odběr 220 V).

## 6.2 – 14. 11. 2026
- Dlaždice Spotřeba chaty: „ostatní“ až za řádkem „obvykle do teď“ (patří k celku) – na druhém místě.

## 6.1 – 14. 11. 2026
- Barva ČERV River: karmínová do fialova (světle #c2185b, tmavě #f0508a) – dřív červená skoro jako oranžová výroba. Platí všude, kde má River svou barvu.

## 6.0 – 14. 11. 2026
- Nové číslování: 6.0 (dál 6.1, 6.2, …).
- Spotřeba chaty: „ostatní“ (neměřené – TV, telefon, PC, kamery = běžný provoz) hned za součtem – na dlaždici (dnes kWh · teď W), v tabulce Čísla i jako graf hned pod „Odběr chaty“.
- Barvy River všude stejné (ŽLUT žlutá, ČERV červená) i u jmen bez diakritiky („ZLUTA“, „CERV.“) – v grafu Výroba a spotřeba byly dřív modré.

## 5.294 – 14. 11. 2026
- Graf „Výroba a spotřeba“ (po hodinách / dnech / měsících): spotřeba z River rozdělená podle River barvou – ŽLUT žlutá, ČERV červená (ostatní modrá); v bublině kolik z které.

## 5.293 – 14. 11. 2026
- Generátor → Cena → Grafy: sloupce místo čar; plyn a benzín zvlášť vedle sebe (bez společné „celkem“). Nový graf „Kolik stálo nabíjení každé River“ (cena běhu rozdělená podle kWh, které která River dostala); v tabulce u období Kč za každou River.

## 5.292 – 14. 11. 2026
- Benzín: cena se zadává za litr (jak ukazuje stojan), litry nepovinné. Zápis 11. 11. (43) platí jako 43 Kč/l.
- Zásoba paliva (Generátor → Cena → Benzín / Plyn): kanystry (jméno, objem, kolik je v nich) a lahve PB mimo generátor. Hlídač od uložení odečítá, co generátor spálil (z ubylých % nádrže); připojenou lahev odhaduje podle spotřeby. Na dlaždici Generátor řádek „zásoba“. Nastavení `kanystry`, `lahve_pb`.
- Rada k nabíjení říká i palivo: pod `gen_plyn_min_C` (0 °C) venku v čase nabíjení benzín (plyn v mrazu špatně odpařuje), jinak plyn; když zvolené palivo došlo, to druhé.

## 5.291 – 14. 11. 2026
- Plán River: bezpečnost je podmínka – River na úsek, kdy nejde nic udělat (spaní / pryč), musí mít na konci aspoň rezervu `river_rezerva_noc_pct` (15 %). Mezi bezpečnými plány se vybere ten, kde jsou k oknu generátoru obě River co nejvíc vybité (generátor pak nabíjí obě najednou na plný výkon – úspornější). Dřív se naopak držela jedna River co nejplnější.

## 5.290 – 12. 11. 2026
- Dlaždice soláru, chata na River: „přepnout na solár?“ podle plánu (stejně jako upozornění) – „ano ✓“ / „v 15:04“ / „ne – šetří se“. Dřív podle samotného výhledu dne „ano“, i když plán solární baterii šetřil (zítra ji nebude čím dobít) a upozornění proto nepřišlo.

## 5.289 – 11. 11. 2026
- Teploty → Chladnutí přehledněji: nahoře „🔥 Topení“ (kdy zatopit, při spaní mít aspoň, graf), pak chladnutí (3 čísla), graf noci s výběrem ‹ noc ›; nastavení a všechna vysvětlení dole v „Podrobnosti a vysvětlení“. Velká čísla bez tlačítek nastavení uvnitř.
- Upozornění „zatop“: noc = když spíš (spaní → vstávání podle dne), ne pevně 22:00–6:00 – večer před spaním chodí. „Do spaní netřeba“ místo „Do 22:00“.

## 5.288 – 11. 11. 2026
- Zrušena stará večerní zpráva „🌙 Před spaním přepoj chatu na druhou River“ (River do východu slunce + 1 h). Přepnutí River řeší jen plán – ví o spaní, vstávání a odjezdu („před spaním (do 0:00)“ / „před odjezdem (do 6:00)“). Dřív obě zprávy radily různé věci. Večerní zpráva pro solární baterii zůstává.

## 5.287 – 11. 11. 2026
- Spotřeba chaty: přepínač období platí pro všechny grafy – Dnes / 48 h po hodinách, Týden po dnech (7), Rok po měsících (13, tento vedle loňského), Vše po měsících.
- Nový graf „Výroba a spotřeba po hodinách“ (Dnes / 48 h). Hned pod ním „Co kdy napájelo chatu“ (pás) a „Na co jela chata“ (koláče čas / energie).
- „Kolik hodin chata jela z čeho“ a „Spotřeba chaty po dnech“ se u Dnes / 48 h skryjí (totéž říká pás a průběh Odběru); u Roku / Vše po měsících.

## 5.286 – 11. 11. 2026
- Graf „Výroba a spotřeba po měsících“ ukazuje 13 měsíců (tento měsíc vedle loňského).
- Spotřeba chaty, Rok / Vše: nedoplňuje se zbytečně průběh po hodinách za celý rok (kreslí se jen součty).

## 5.285 – 11. 11. 2026
- Oprava 5.284: komentář v kódu spolkl sekci Spotřeba – úvodní stránka se nevykreslila.

## 5.284 – 11. 11. 2026
- Dlaždice „🗓 Jsem pryč a spím“ i v sekci ☀️ Výroba (zůstává i ve Výhledu a Přehledu).

## 5.283 – 11. 11. 2026
- Dlaždice a karta „🗓 Jsem pryč a spím“: dvě záložky 🚗 Jsem pryč / 😴 Spím, každá s vlastním Uložit. Nahoře „V kalendáři je to takto. Pokud něco nesedí, uprav to.“
- Spaní po dnech: nové nastavení `spani` („po 0:00, út 22:30, …“ – den = večer), řádek v kartě = noc (jdu spát → vstávám). Hlídač (plán, přepínání, chladnutí) bere spaní podle dne, jinak chladnuti_spat.

## 5.282 – 11. 11. 2026
- Karta „🗓 Kdy jsem pryč a kdy spím“: spaní (spát chodím v) a vstávání po dnech se zadávají přímo v kartě jako úseky, jedno tlačítko Uložit (plán + nastavení, jen co se změnilo).
- Dlaždice EcoFlow: po otevření je vybraná River, ze které jede chata; ťuknutí na jinou platí jen do zavření stránky (dřív si pamatovala poslední zobrazenou).

## 5.281 – 11. 11. 2026
- Karta 🗓 Kdy jsem pryč: nahoře hned zadání (den · úseky · doma), u dne zdroj (✎ ruční / 🗓 kalendář / ↺ jako minule), Uložit; pod tím spaní/vstávání. Vysvětlení, plán do okna generátoru a výpočet úseků jsou rozbalovací.

## 5.280 – 11. 11. 2026
- „🔄 Přepni chatu na River“: přepnout jde kdykoli doma a vzhůru (i ráno mezi vstáváním a odjezdem), nabíjet ne. Upozornění jen když River dojde ve chvíli, kdy spíš nebo jsi pryč – a to 30 min před spaním / odjezdem („před odjezdem (do 6:00)“). Dřív se jako další možnost bralo až okno generátoru (14:08) → nesmyslné „přepni teď“ v 17:14.

## 5.279 – 11. 11. 2026
- Zpráva „🔌 Přepni chatu na River“ (šetření): když je cílem výpočtu odjezd, píše „solární baterie vydrží do návratu (18:30) … Po návratu ale přepni na River“ místo nepravdivého „vydrží do rána“.

## 5.278 – 11. 11. 2026
- Nabíjení z generátoru: jestli se nabíjí, rozhoduje výkon generátoru (> 100 W), údaje River jen když generátor mlčí. 11. 11. 14:43 generátor dával 1466 W, EcoFlow u River ukázal 0 W → hlídač je stáhl na 200 W.

## 5.277 – 11. 11. 2026
- Nabíjení z generátoru: krátký výpadek nabíjení, když generátor dál běží (zakuckání, krátké přetížení) → výkony River se nesnižují a po obnovení jedou dál stejně. Klidový výkon 200 W až po 90 s bez nabíjení, nebo když motor stojí / generátor je offline. Skutečný start beze změny (nejdřív klidový výkon, výpočet po 30 s).

## 5.276 – 11. 11. 2026
- Hlášený „max“ generátoru se při řízení nabíjení vůbec nepoužívá (Petr: je to nastavení pro DC výstup / nadmořskou výšku, pro nás mimo). Strop = gen_max_benzin_W / gen_max_lpg_W.

## 5.275 – 11. 11. 2026
- Vráceno 5.274: hlášený max generátoru (1100 W) není skutečný strop – hned potom generátor dával 1581 W. Výpis rozhodnutí řízení do záznamu běhu zůstává.

## 5.274 – 11. 11. 2026
- Nabíjení z generátoru: hlášený max. výkon generátoru platí od 500 W (dřív až od 1400 W). 11. 11. generátor hlásil max 1100 W a dával přesně 1103 W, hlídač plánoval 1700 W → River spadly na klidových 200 W. Rozhodnutí řízení se nově vypisují do záznamu běhu.

## 5.273 – 11. 11. 2026
- Rady „co udělat“ patří své dlaždici (Petr: „u soláru kdy přepnout na River, u River kdy nabít“): Solární baterie = přepnutí zdroje chaty, EcoFlow = nabít River / přepojit na druhou River / zapojit nabíjení ze soláru. `todo.list[].tile` (sol / rv), seznam až 6 položek.
- Rada na dlaždici se zalamuje přes celou šířku (dřív byla oříznutá a nebyla vidět).

## 5.272 – 11. 11. 2026
- Kalendář (detail 🗓): události a doba pryč na minutu přesně (dřív po celých hodinách – 30min událost vypadala na hodinu a volné okno nebylo vidět). Barva = událost, šedá = pryč (cesta ±1 h, volno do 2 h).

## 5.271 – 11. 11. 2026
- Dlaždice soláru: když jsi dnes pryč, řádek výhledu píše „návrat 18:30 · vydrží ✓“ místo „do 18:30“ (Petr: „proč do 18:30, odjíždím v 16“ – solár musí vydržet do návratu). Detail: „Odjezd 16:00 → do návratu 18:30“. `day_fc.ret`, `day_fc.dep`.

## 5.270 – 11. 11. 2026
- Dlaždice Flip: žlutá jen když řízení nabíjení nefunguje a Flip do 12 h klesne pod 15 %. Když řízení funguje, nabíječku pod 30 % zapne samo → zelená (Petr: „proč je žlutá?“ při 32 % a „zapne se pod 30 %“).

## 5.269 – 11. 11. 2026 (Flip 1.9.18)
- Flip: když GitHub nejde (11. 11. „Unable to resolve host api.github.com“ → hlídač 24–48 min neběžel), zkusí to ještě 2× po 45 s; pak záloha přes ntfy a měření každé 2 min, dokud GitHub zase nepřijme data.
- Flip: hlídka odesílání – výpadek přes 30 min → upozornění přímo z Flipu („⚠ Hlídač X min neběží“ s důvodem); odmítnutý klíč (401/403/404) nebo chybějící klíč → upozornění hned; po obnovení „✓ Data zase chodí“.
- Flip: GitHub hlásí platnost klíče → upozornění 14 a 3 dny před vypršením.
- Nová stránka `klic.html` (z upozornění se otevře ťuknutím): co je klíč, výměna krok za krokem, co dělat při výpadku – vše rozbalovací.

## 5.268 – 11. 11. 2026
- „Regulátor mlčí“ jen když byl údaj regulátoru starý už při posledním běhu hlídače. Když hlídač neběžel (Flip neposlal data), dlaždice píše „Data nepřišla X min“ (Petr: „Regulátor mlčí 34 min“, přitom regulátor posílal). Nové `data.run_t`.
- Stav chaty (na River / na soláru) se po 30 min bez dat už neztrácí: čerstvost se měří k poslednímu běhu hlídače → nezobrazí se nesmyslný řádek „🔋 z baterie“, když chata jede na River.

## 5.267 – 11. 11. 2026
- Výdrž River v klidu („utáhne chatu do …“) počítá hlídač stejně jako „vydrží do“ u River, která chatu napájí: obvyklý odběr chaty den / noc (s lednicí), změřená kapacita, rezerva. Web dřív bral pevných 25 W – vycházelo moc optimisticky. Nové `data.rv_run`, v záznamu běhu „Výdrž River …“.

## 5.266 – 11. 11. 2026
- Dlaždice EcoFlow: o zásuvce na výstupu River už nemluví, žádné „?“ u záložky. Stará hodnota % → řádek „údaj z | včera 21:27“ (dřív oříznuto na tečky); stavový řádek se zalamuje.

(Verze 5.234–5.265 jsou popsané v commitech.)

## 5.233 – 8. 11. 2026
- Jiný spotřebič na generátoru: vráceno zadání čísla (W + Ubrat / Změnit) – vedle seznamu pojmenovaných spotřebičů zůstává (Petr; v 5.232 omylem odstraněno).

## 5.232 – 8. 11. 2026
- Jiný spotřebič na generátoru (Petr): místo zadávání čísla seznam pojmenovaných spotřebičů – ťukneš na spotřebič a River se ubere o jeho výkon. Seznam jde upravit (✏️ Upravit seznam: název, výkon 50–1500 W, 🗑 smazat, ➕ přidat, Uložit); ukládá se do nastavení `gen_spotrebice` („Název=W; Název=W“). Vybraný spotřebič je zvýrazněný a jeho jméno je v textu i v deníku.

## 5.231 – 7. 11. 2026
- Grafy (Petr: „tahle noc“ se zastavovala na jedné hodnotě): kurzor / ťuknutí jde po všech bodech grafu – i tam, kde je jen předpověď nebo jiná vrstva (venku), ne jen po hlavní čáře. Platí pro všechny čárové grafy.

## 5.230 – 7. 11. 2026
- Zpráva po restartu Brány (Petr: „Bluetooth nejde, nevidí zásuvku (1)“ – vždyť chata jede na River): když chata jede z River, měnič je vypnutý, nevysílá Bluetooth a zásuvka za ním nemá proud – to je v pořádku a nehlásí se. Ostatní zásuvky a Bluetooth na soláru se hlídají dál.

## 5.229 – 7. 11. 2026
- Přebytek při odjezdu – radši upozornit (Petr: když to nevyjde, nic se neděje): během nepřítomnosti počítá s chatou na River (z baterie jen vlastní spotřeba měniče) a hranice ~0,1 kWh.

## 5.228 – 7. 11. 2026
- Přebytek při odjezdu (Petr: baterie plná, nabíjení River ze soláru nezapojené a já pryč): odjezd do 24 h → hlídač podle předpovědi spočítá, kolik výroby během nepřítomnosti propadne (plná baterie). Aspoň ~0,2 kWh → na dlaždici „Kdy jsem pryč“ „☀️ před odjezdem zapoj nabíjení River ze soláru“, v „Co teď udělat“ s množstvím a jedna zpráva (ne alarm) večer před odjezdem (od 18:00) nebo hned, když je odjezd blíž než 12 h. Zapojení nejde poznat (zásuvka je vidět i s River na generátoru) → hlásí se vždy. Log „Přebytek při odjezdu …“.

## 5.227 – 6. 11. 2026
- Log: „Světlo …: svítí, počítadlo X Wh, příkon Y W“ – kontrola odhadu příkonu žárovek.

## 5.226 – 6. 11. 2026
- Spotřeba chaty → Grafy: pryč grafy „zásuvka 105 / 109 / 151“ – to byly neznámé adresy v síti, které Flip nenašel (bez jména); grafy jen pro pojmenovaná zařízení. Jména žárovek z Flipu (i když nejsou v seznamu jmen).
- Žárovky Tapo (světla) neměří W, jen počítadlo Wh za den → hlídač příkon odhadne z přírůstku počítadla za posledních ~30 min (zhasnuto = 0) a uloží ho k bodu jako u zásuvek. Graf světla pak ukazuje, kdy a kolik svítilo; o tolik je menší „Ostatní (neměřené)“. Platí od teď (zpětně data nejsou).

## 5.225 – 6. 11. 2026
- Sjednocení „vydrží do 22:00“ × důrazné „Přepni na River hned“ (Petr): když solární baterie vydrží bezpečně (do rána / odjezdu nad alarmem), je přepnutí podle plánu jen šetření – žádné důrazné upozornění, jen jedna zpráva „🔌 Přepni chatu na River ŽLUT … Když nepřepneš, nic se nestane – vydrží do rána, jen se víc vybije“ (i večer). Na dlaždici „➜ šetrně přepni na River ŽLUT“ (předem „šetrně na River v …“). Důrazné upozornění zůstává, jen když by solár bezpečně nevydržel.

## 5.224 – 6. 11. 2026
- Dlaždice „🗓 Kdy jsem pryč“ i v záložce Přehled (nahoře, sekce Pobyt) – Petr ji hledal tam; v záložce Teď zůstává.

## 5.223 – 6. 11. 2026
- Dlaždice Solární baterie: když plán počítá s přechodem na River později, krátce „➜ šetrně na River v 15:31“ (bez jména River; „vydrží do …“ zůstává – to je bezpečnost, tohle šetření baterie).
- Zpráva (ne alarm, priorita 3) „🔌 Přepni chatu na River ŽLUT“, když podle plánu přes den nastane čas přejít na River – jednou za den a River, jen doma a mimo noční klid. Večer platí dál „Přepni chatu na River … do ~…“.
- Záhlaví: piktogram slunce s paprsky nad horizontem a svislou šipkou vlevo (dolů západ, nahoru východ), větší; bez slova „zítra“, větší mezera mezi údaji.

## 5.222 – 6. 11. 2026
- Západ a východ slunce přesunuty do záhlaví hlavní stránky vedle „CHATA“ a verze (Petr), z dlaždice Teploty pryč. Vlastní piktogram: horizont, půlka slunce a šipka dolů (západ) / nahoru (východ). Vždy první to, co přijde teď.

## 5.221 – 6. 11. 2026
- Plán podle okna generátoru (Petr: žlutá 47 %, červená 100 % a plán „ŽLUT → ČERV → ŽLUT“ na noc): River na úsek, kdy přepnout nejde (noc od spaní do rána, odjezd), má mít co největší rezervu – dokud jde přepínat, jede načatá. Pořadí: co nejméně z River, největší rezerva River na noc / odjezd, co nejméně přepnutí, jedna River co nejplnější, méně používaná. Teď: „solár · 16:31 ŽLUT · 22:00 ČERV“.

## 5.220 – 6. 11. 2026
- Plán podle okna generátoru (Petr): solár jede, dokud panely kryjí aspoň polovinu průměrné spotřeby chaty (i s lednicí) – většina výroby jde rovnou do chaty a baterie doplácí málo (nejníž šetrná hranice). Až výroba klesne pod polovinu spotřeby, platí „vybíjet jen o zítřejší přebytek“. Bod přepnutí = chvíle, kdy výroba klesne pod polovinu spotřeby.
- Dlaždice Teploty: teploměry ve stejném pořadí jako v kartě (pokoj, ložnice, baterie, kuchyně, koupelna, lednice); i seznam „Teď“ v kartě v tomto pořadí.
- Dlaždice Teploty nahoře: nejbližší západ a východ slunce (🌇 / 🌅) – vždy první to, co přijde teď (přes den západ, po západu východ zítra).

## 5.219 – 6. 11. 2026
- Plán podle okna generátoru (Petr): když se solární baterie vybíjí (výroba menší než spotřeba – odpoledne, večer, v noci), smí jít jen na hranici „plná − zítřejší přebytek“ (co panely zítra podle předpovědi vyrobí navíc nad spotřebu chaty přes den), nejníž na šetrnou hranici. Jinak je lepší jet z River a výrobu brát rovnou do chaty – bez ztrát nabíjení a vybíjení baterie a s menším opotřebením. Když jinak nic nevyjde, platí jako dřív šetrná hranice, pak alarm.
- Log „Plán okna“ ukazuje zítřejší přebytek a hranici vybíjení v #.

## 5.218 – 6. 11. 2026
- Plán podle okna generátoru – pořadí (Petr): nejdřív co nejméně z River (plyn), pak ať jedna River zůstane co nejplnější (vydrží noc / odjezd), až pak co nejméně přepnutí; při rovnosti víc z méně používané River.
- Žádné přepnutí na méně než hodinu: každý úsek se stejným zdrojem aspoň 1 h (kromě posledního). Jen když jinak nic nevyjde, plán to pravidlo pustí.
- Rada „přepni na River“ bez plánu: načatá s aspoň 50 %, při podobném nabití (do 5 %) méně používaná.

## 5.217 – 6. 11. 2026
- Plán podle okna generátoru: doma jde přepnout i ve chvíli, kdy solár přestane stačit (výroba podle předpovědi klesne pod spotřebu) – „jeď na solár, dokud nabíjí, pak na River“. Dřív musel solár vydržet až do západu slunce, a tak plán radil River hned (Petr). Dokud solár stačí, plán počítá se solárem (když to jinak vyjde).
- Kterou River (Petr): jedna River zůstává co nejplnější na noc a odjezd (kdy přepnout nejde), mezitím jede chata z té načaté. Rady „přepni na River“ jmenují načatou (s aspoň 50 %), nebo tu z plánu. Opotřebení vyrovnává nabíjení (nabij méně používanou).
- Dlaždice a „co teď udělat“ podle plánu: když plán teď počítá s jiným zdrojem, než na kterém chata jede, ukáže „přepni na River X“ / „můžeš přepnout na solár“. Stejná rada jen jednou.

## 5.216 – 6. 11. 2026
- „🔋 … šetři ji, přepni na River“ nechodí, když se baterie zrovna nabíjí (proud z regulátoru za 30 min víc, než bere měnič) – Petr: přišlo 30 min po „můžeš na solár“.
- „Můžeš přepnout na solár“ jen nad šetrnou hranicí, nebo když panely kryjí odběr.
- Plán podle okna generátoru: pod šetrnou hranicí může solár jet, pokud se při tom nabíjí (dřív to bral jako selhání a radil River i při dobrém slunci).

## 5.215 – 6. 11. 2026
- Upozornění a dlaždice v souladu (Petr): jedno místo „co teď udělat“ (data.todo) – sestaví ho hlídač z aktivních upozornění a rad (pod alarmem, před odjezdem, kdy na River, šetři baterii, nabij River, přepoj River, přepni na solár, můžeš na solár). Dlaždice Solární baterie ukazuje to nejdůležitější („➜ …“) stejnými slovy jako upozornění.
- Plán podle okna generátoru se počítá dřív a ostatní rady se podle něj řídí: večerní „přepni na River“ bere čas a River z plánu (počítá odjezd, šetrnou hranici, další okno), „můžeš / přepni na solár“ jen když plán teď počítá se solárem, rady „přepni na River“ (pod alarmem, šetři) jmenují River z plánu.
- Krátká jména River v nadpisech upozornění („ŽLUT“, „ČERV“).

## 5.214 – 6. 11. 2026
- Dlaždice Solární baterie ráno ukazovala „➜ přepni na River teď“, i když přišlo „vydrží do 22:00“ (Petr). Ta rada je večerní (aby solár vydržel do rána) – teď se ukazuje jen od západu slunce do rána, stejně jako upozornění. Přes den platí výhled dne.

## 5.213 – 5. 11. 2026
- Krátké texty na dlaždicích (Petr: to podstatné, bez omáčky): „➜ po 22:00 přepni na River“ / „➜ do 0:00 přepni na River“ / „➜ přepni na River teď“; „pod alarmem“; „~04:02 vypne – přepni na River“; „solár se nabíjí“; „večer připrav River“; EcoFlow „výstup vypnutý“ / „⚠ zásuvka (2) nevidět“; plán „teď ŽLUT → 0:00 ČERV → 5:45 solár“, „nabij ČERV na 80 % do 20:24“ (krátká jména River).

## 5.212 – 5. 11. 2026
- Dlaždice Solární baterie: řádek „co udělat – přepni chatu na River před spaním (do ~0:00)“ – v hodnotě je i co udělat, ne jen čas (Petr). Když jsem pryč: „po návratu (22:00) přepni chatu na River před spaním“.

## 5.211 – 5. 11. 2026
- „Přepnout na River nejpozději zítra ~03:00“ (Petr: v noci spím): když by přepnutí vyšlo až po čase spaní (`chladnuti_spat`, 0:00), radí se „před spaním (do ~0:00)“ – dlaždice i upozornění.
- Dlaždice Solární baterie: řádek „🔋 z baterie 80 W (chata 62 W)“ místo „🏠 odběr 80 W“ – z baterie jde i ztráta měniče (~12 %) a měnič s desulfátorem naprázdno, proto víc než na zásuvce.

## 5.210 – 5. 11. 2026
- Souhrn nabíjení z generátoru: „běželo 1:12 h“ místo „běželo ~1,2 h“ (Petr: hodiny vždy h:mm). Prošlo celé hlídač i web – jinde už desetinné hodiny nejsou.
- Do záznamu běhu i max. výkon, který hlásí generátor.

## 5.209 – 4. 11. 2026
- Šetrná hranice solární baterie `baterie_setrna_pct` = 50 # (Petr; AGM vydrží víc cyklů bez hlubokého vybíjení). Čára „50 # šetrná“ v grafu #.
- Přes den, když jsem doma a chata jede z River, ale panely dávají víc, než chata bere (průměr 30 min ≥ odběr × 1,1): „☀️ Přepni chatu na solár – vyrábí víc, než chata bere“ (jednou za den). Spotřeba jede rovnou z panelů – šetří River (plyn) a baterii.
- Lehké upozornění: chata jede ze soláru, jsem doma, mimo noční klid, panely nekryjí odběr a baterie je pod šetrnou hranicí → „🔋 Solární baterie 48 # – šetři ji, přepni na River …“ (méně používaná). Důrazné pod alarmem zůstává (kdykoli).
- Plán podle okna generátoru: nejdřív co nejméně energie z River (plyn), pak počet přepnutí; solár přednostně jen do šetrné hranice, k alarmu až když to jinak nejde.

## 5.208 – 4. 11. 2026
- „☀️ Dnes můžeš chatu přepnout na solární baterii“ jen když solár ještě vyrábí – od východu do 2 h před západem. Dřív mohla přijít i po západu (Petr: 17:15, výroba 0 kWh) – baterie by se jen vybíjela.

## 5.207 – 4. 11. 2026
- Zjednodušeno (Petr: „nebylo zapnuto = 0“): zrušena dodatečná kontrola mazání energie nedostupných zásuvek (jednou opravila dnešek a tím splnila účel). Platí jen pravidlo z 5.206: energie se počítá jen ze živých údajů zásuvky.

## 5.206 – 4. 11. 2026
- Oprava (Petr: malá River 0,07 kWh v koláči, i když byla celý den nedostupná): nedostupná zásuvka posílá jen poslední zapamatované počítadlo – to se do denní energie započítávalo. Teď se energie počítá jen ze živých údajů. Navíc kontrola (jen zásuvky, které posílají výkon – žárovky ne): denní energie zásuvky, která ten den ani jednou nebyla dostupná (a nemá vlastní historii), se smaže – opraví i dnešek.

## 5.205 – 4. 11. 2026
- „Na co jela chata“ (Petr: ukazovalo malou River): malá River chatu nenapájí – do času se nepočítá; v energii je jako „… (jen spotřebič)“. Hlídač teď počítá hodiny „chata na River“ jen pro jednu velkou River (ta, jejíž zásuvka bere nejvíc); ostatní zásuvky River i malá = jen spotřebič. Stejně pás „Co kdy napájelo“ a sloupce hodin.
- Koláče „Na co jela chata“ i ve Spotřebě chaty → Grafy (pod výrobou a spotřebou a hodinami).

## 5.204 – 4. 11. 2026
- Plán podle okna generátoru (Petr): okno = doma a 6:00–22:00. Hlídač průběžně vezme dobu do začátku příštího okna (přes noc, odjezd, návrat) a zkusí všechna rozdělení solár / River, která jdou udělat – zdroj jde přepnout jen doma (teď, při odjezdu, po návratu, při západu / východu slunce, ve 22:00 a před spaním). Vybere to s nejmenším počtem přepnutí a nejmenší spotřebou River. Když nic nevyjde → kterou River nabít (méně používanou) na kolik % a do kdy začít, aby nabíjení skončilo v okně (do 22:00 / do odjezdu): zpráva 2 h před nejpozdějším začátkem, akutně v nejpozdější čas (nejpozději ve 20:00). Když nepomůže ani nabití obou do plna, ve 20:00 „nevydrží ani s nabitím“. Mimo okno a při nabíjení nic. Rozpis „⛽ Do příští možnosti pustit generátor“ v 🗓 Kdy jsem pryč a na dlaždici.
- Doporučení River všude podle použití: méně používaná za 30 dní (s aspoň 50 %) – upozornění „pod alarmem“, plán nepřítomnosti, kontrola při odjezdu.

## 5.203 – 4. 11. 2026
- Vypnuto „🔋 Nabij River – dnes je budeš potřebovat“ (radilo nabíjet i plné River, protože plán neuměl kombinaci noc na River + den na solár). Nahradí ho plán podle okna generátoru.

## 5.202 – 4. 11. 2026
- Z čeho jede chata: když zásuvka měniče zmizí ze sítě (Flip hlásí „gone“ – přepínač ji odpojil, nemá proud) a zásuvka na výstupu River bere, je to „chata na River“. Dřív „nevíme“, protože Victron dál hlásí INVERTING (běží naprázdno) – a výhled dne se pak nepočítal. Do záznamu běhu řádek „Výhled dne: …“.

## 5.201 – 4. 11. 2026
- Nové akutní upozornění (Petr): chata jede ze solární baterie a ta je pod alarmem v # (hranice ~12,0 V v klidu) → „🔋 Solární baterie je pod alarmem (18 # z 22 #)“ s radou „Přepni chatu na River … (100 %)“, nebo „nabij River“, když jsou prázdné. Kdykoli přes den, i doma a i když napětí při nabíjení vypadá dobře (dřív varování přes den jen v čas odjezdu a podle napětí). Konec, až chata jede z River, nebo # stoupne aspoň 5 # nad alarm.

## 5.200 – 4. 11. 2026
- Výhled dne solární baterie: když je baterie už teď pod alarmem (v #), dlaždice i rozpis píšou „pod alarmem už teď (18 # z 22 #)“ místo nesmyslného „dojde ~12:44“ s časem v minulosti (Petr).

## 5.199 – 4. 11. 2026
- Karta ⚡ Dnes: dole koláče „Na co jela chata“ (čas a energie – solár / každá River), podle přepínače období (Petr).
- Spotřeba: nový skládaný sloupcový graf „Kolik hodin chata jela z čeho“ po dnech (solár, každá River, nezjištěno), hned pod „Výroba a spotřeba po dnech“.

## 5.198 – 4. 11. 2026
- Grafy světel 2× (Petr): žárovky bez čísla v názvu Flip pozná podle adresy v síti; po restartu routeru dostaly jinou → hlídač je bral jako nová zařízení. Teď stejné jméno = stejné zařízení (drží se první adresa, data.dev_alias); záznamy pod novou adresou se jednou přesunou k původní (dny, body) a stará nedostupná adresa téhož zařízení se vynechá.
- Chladnutí: graf „Kdy zatopit“ i noční graf jsou standardní grafy – zvětšení prsty, hodnoty po ťuknutí, celá obrazovka (⤢).
- Teploty z výpadku Wi‑Fi: Flip zprávy z výpadku poslal opožděně, ale doplnění mezer (backfill) z nich bralo jen zásuvky, ne teploty. Teď i teploty. Jednorázově doplněno 3. 11. 14:17–16:11 ze záznamů běhů hlídače (flip_import.json).

## 5.197 – 4. 11. 2026
- „Generátor se zastavil – došla lahev?“ jen když se zastaví a některá River má méně než 99 %. Všechny ≥ 99 % = běžný konec (vypnul jsem, nabito) – bez hlášky (Petr).
- ▶️ Start: tlačítka „Vyměnil jsem lahev / Natankoval jsem“ obyčejná a menší, nepřebíjí Start; výrazná jen když se generátor zastavil uprostřed nabíjení.
- „✋ Ruční výkon“ během nabíjení (Petr: dochází lahev, generátor nedá plný výkon): hlídač River nenastavuje výkon (nastavíš v aplikaci EcoFlow), měření, spotřeba, cena i souhrn běží dál; „plná ~“ podle skutečného příkonu. Jen do konce tohoto nabíjení („Zpět na automatiku“ i dřív), na konci klidový výkon jako vždy. Nastavení `gen_rucne` (zapisuje web).

## 5.196 – 4. 11. 2026
- Do záznamu každého běhu hlídače řádek „EcoFlow generátor: online/offline, zdroj, výkon, palivo %, g/h, motor“ (nebo „bez údajů“) – dá se ověřit, jestli z generátoru přišla data.

## 5.195 – 4. 11. 2026
- Oprava: hlídač ze zprávy Flipu bral jen prvních 16 zásuvek. Od chvíle, kdy Flip posílá 17 (po restartu routeru přibyla položka), se poslední – (9) nabíjení Flipu – ztrácela a chodilo „(9) … není vidět – Flip ji v síti nenašel“, i když ji Flip normálně viděl a ovládal (Petr, 3. a 4. 11.). Limit zvýšen na 48.

## 5.194 – 4. 11. 2026
- Nabíjení River jednoduše (Petr): místo „⛽ Nabij … začni nejpozději“ a „⚠️ do návratu nic nevydrží“ (strašilo ráno zítřkem) jedno pravidlo. Jsem doma a River budou potřeba (solár do rána nevydrží a žádná River na noc nestačí, nebo do 24 h odjíždím a s tím, co River mají, to nevydrží) → přes den zpráva „🔋 Nabij River – dnes je budeš potřebovat“ (doporučení), od 20:00 do 22:00 akutně „⛽ Nabij River teď – poslední chvíle“. Když se River nabíjí, nic. Když nepomůže ani nabití (River plné), ve 20:00 „Ani plné River to nevydrží – omez spotřebu“.

## 5.193 – 4. 11. 2026
- EcoFlow: „?“ u River v záložkách jen když je to opravdu divné – River dodává (> 20 W), ale zásuvku na jejím výstupu Flip nevidí („⚠ zásuvka (2) na výstupu není vidět“). Vypnutý / vybitý výstup River = zásuvka bez proudu, to je normální: bez „?“, v kartě jen „výstup vypnutý – zásuvka (2) bez proudu, v pořádku“ (Petr).

## 5.192 – 3. 11. 2026
- Dva rozvrhy, ať se nepletou (Petr): v Nastavení i v 🗓 Kdy jsem pryč vysvětlení „① Kdy jsem pryč = plán na konkrétní dny, má přednost; ② Obvyklý rozvrh = šablona pro dny mimo plán“, z Nastavení odkaz na plán. Obvyklý rozvrh odjezd i návrat má v popisku „platí jen pro dny mimo plán“; prázdný návrat místo „vypnuto“ ukazuje „nevyplněno – dny mimo plán vydrží do „Výhled dne – vydržet do““.

## 5.191 – 3. 11. 2026
- Karta Chladnutí (Petr): když pokoj právě chladne, prostřední dlaždice ukazuje skutečnost i model zvlášť – „−0,9 °C/h teď skutečně (za poslední hodinu) · model −1,1 °C/h“; „kdyby se teď netopilo“ jen když nechladne. Řádek „Právě teď chladne“ zrušen (je v dlaždici).
- Jedno znaménko všude: rychlost = změna teploty za hodinu, − chladne, + otepluje se (dlaždice, „Jak chata drží teplo“, tabulka nocí, vysvětlení).

## 5.190 – 3. 11. 2026
- Vráceno 5.189: velké River přes rozhraní, které hlídač používá, čas do nabití neposílají (jen do vybití) – úprava by se nikdy neuplatnila. „plná ~“ zase jen výpočtem hlídače (Petr: čas nechat).

## 5.189 – 2. 11. 2026
- „plná ~“ u River při nabíjení z generátoru podle odhadu samotné River (EcoFlow chgRemainTime) – zná svoje zpomalení nad ~90 %, hlídač dřív ukazoval konec o ~10 min dřív (Petr). Jen když River opravdu nabíjí (> 20 W) a údaj je rozumný (0–600 min), jinak výpočet hlídače; u času je napsáno „podle River“ / „odhad hlídače“. Stejný čas pro „Generátor můžeš vypnout“ a proužek. Řízení výkonu se nemění.

## 5.188 – 2. 11. 2026
- Rozdělení výkonu generátoru: River, která během nabíjení něco dodává (napájí chatu), dostane navíc tolik W, kolik právě dodává – do baterie jí jde jen zbytek, takže dřív doběhla později než ostatní (Petr: červená s chatou ~26 W). Odhad „plná ~“ počítá taky jen s tím, co jde do baterie. Limit generátoru a rozsah 200–940 W platí dál.

## 5.187 – 2. 11. 2026
- Upozornění „⛽ Nabij <River> – začni nejpozději …“ zmizí, jakmile se ta River nabíjí (bere víc než 20 W). Dřív svítilo dál, i když už nabíjení z generátoru běželo (Petr). Když nabíjení skončí dřív, než River má dost, upozornění se vrátí.

## 5.186 – 2. 11. 2026
- Nová karta 🧾 Plyn a voda v chatě (📅 Přehled): ručně zapisované výměny lahví PB – vaření (10 kg), primotop (2 kg), sprcha (10 kg) – a odečty vodoměru (m³). Tlačítka v detailu (datum, cena / stav), zápisy jde opravit a smazat; soubor spotreba.txt.
- Lahev = od výměny do další; cena a kg rozpočítané rovnoměrně na dny, které vydržela (i přes víc měsíců). Aktuální lahev odhadem podle toho, jak dlouho lahev obvykle vydrží (medián), nikdy víc než její cena; „výměna asi …“. Voda = rozdíl odečtů rozpočítaný na dny × cena vody v daném roce.
- Cena vody pro každý rok zvlášť (2026: 11 Kč/m³), jde zadat a změnit zpětně i dopředu – změna roku přepočítá jen vodu v tom roce; rok bez ceny převezme nejbližší (odhad, *).
- Přehled Měsíce / Roky: sloupcový graf Kč (vaření, primotop, sprcha, voda), tabulka Kč a kg / m³, nahoře průměr Kč/měsíc a součet za posledních 12 měsíců.

## 5.185 – 2. 11. 2026
- „🔌 Jiný spotřebič na generátoru“ je v Generátor → ▶️ Start vidět i když se zrovna nenabíjí (dřív jen během nabíjení, Petr ho nenašel). Ubrat jde předem – platí od startu nabíjení do jeho konce; ukáže se „Připraveno: … o 300 W méně“. Ubrání starší než 6 h se při startu nepoužije.

## 5.184 – 2. 11. 2026
- Výhled dne (solární baterie): když baterie dojde ještě před večerem / návratem, řádek se jmenuje „Do 22:00: nevydrží – pod alarm ~13:47“ (dřív matoucí „Ráno nad alarmem zbude“). „Ráno nad alarmem zbude“ jen když vydrží; dojde-li až v noci, „Do rána“.
- U „Oprava noční spotřeby podle minulých nocí“ vysvětlení: počítají se jen noci, kdy chata jela ze soláru (proto v zimě dlouho „zatím ne“).

## 5.183 – 2. 11. 2026
- Karta 🌙 Noc (výhled solární baterie) je jen o solární baterii (Petr): když chata jede z River, ukáže „Chata jede z River … (21 %) – solární baterie se jen nabíjí / odpočívá“ místo „River se vybije ~12:15“ a rady „Dnes večer omez odběr / připrav druhou River“. Výdrž River a kdy přepnout dál v kartě EcoFlow a v upozorněních.
- Zmizel mrtvý řádek „Oprava z minulých nocí – zatím ne (0 z 3 nocí)“ (oprava je vypnutá od 5.101, hlídač se učí přímo noční odběr) a rozbitý text „(zítra ráno ~12:15 River vybitá dnes V)“.

## 5.182 – 2. 11. 2026
- Jiný spotřebič na generátoru (Petr): v Generátor → ▶️ Start během nabíjení „🔌 Jiný spotřebič na generátoru“ – zadáš W a „➖ Ubrat“. River pak dostanou dohromady o tolik W méně (rozdělení se hned přepočítá), jen do konce tohoto nabíjení; „Zrušit“ vrátí plný výkon. Nastavení `gen_jine` (W:čas, zapisuje web).
- Dokud je ubráno, hlídač měří spotřebič = výkon generátoru − co berou River (`x` Wh u nabíjení). Palivo (kWh na lahev, g/kWh, l/kWh, cena 1 kWh z generátoru) se dál počítá z celé výroby; cena nabíjení, kWh do nabíjení, využitelné kWh a účinnost jen z toho, co šlo do River. Spotřebič se ukáže zvlášť (kWh a Kč, „nezapočteno“) v seznamu nabíjení, tabulce nákladů a v souhrnu po nabíjení.

## 5.181 – 1. 11. 2026
- Cena nabíjení (Petr): záložka 💰 Cena u generátoru má vnitřní záložky 🔥 Plyn, ⛽ Benzín, 📈 Grafy. U každé ceny je napsáno, pro které palivo a jak se počítá.
- Benzín stejnou logikou jako plyn, ale podle nádrže: generátor hlásí stav nádrže v %, spotřeba nabíjení = ubylé % × objem nádrže (nové nastavení `gen_nadrz_l`, 4,0 l – EcoFlow Smart Generator Dual Fuel), litr = cena tankování ÷ litry, nabíjení = litry × cena litru z posledního tankování před ním. Doplnění během nabíjení (skok nahoru) se přeskočí. V záložce Benzín i kolik je teď v nádrži (l) a spotřeba l/kWh.
- Grafy po dnech / týdnech / měsících / letech: cena 1 kWh z generátoru a 1 kWh využitelné (do chaty) – plyn, benzín, celkem; účinnost nabíjení v čase; pod tím tabulka, kolik nabíjení stálo (plyn, benzín, celkem, kWh).
- Hlídač u každého nabíjení ukládá % River na začátku a konci a co River během nabíjení dodala do chaty → skutečná využitelná energie a účinnost. Ukládá všechna nabíjení (dřív jen posledních 30).

## 5.180 – 1. 11. 2026
- Oprava: upozornění „River … má jen X % – přepoj chatu“ zůstalo v horním pruhu, když se ta River vypnula / přestala posílat data (offline) – hlídač ji pak vůbec nekontroloval. Teď se zruší, jakmile je jisté, že chata jede odjinud: jiná velká River online dodává (nad 20 W), nebo chata jede ze soláru. Když jistota není (nic jiného nedodává), upozornění zůstane.

## 5.179 – 1. 11. 2026
- Oprava: „Noční klid“ (ticho) a „Výjimečné noci“ (chladnuti_vyjimky) se při uložení Nastavení čistily jako čísla – z 0:00-5:45 by zbylo 0:005:45 a z dat večerů by zmizely pomlčky. Teď se ukládají jako text beze změny. (Zatím se to nestalo – od 5.131 se Nastavení z webu neuložilo.)
- Prázdná textová pole v Nastavení ukazují šedě, co prázdné znamená (River – sériová čísla: páruje se podle jména zásuvky; Výjimečné noci: žádné), aby nevypadala jako chyba.

## 5.178 – 1. 11. 2026
- Oprava: Nastavení nešlo uložit, když v souboru chyběla nová položka (chladnuti_min_C, chladnuti_predstih_min – prázdné pole = „Zkontroluj zadaná čísla“ jen v záhlaví, snadno přehlédnutelné). Prázdná nová položka se teď přeskočí (platí výchozí), chyba se ukáže oknem a vadný řádek se orámuje červeně; kontrola pořadí napětí jen když jsou všechna tři napětí ve formuláři. Do nastaveni.txt doplněno chladnuti_min_C = 21 (Petr) a chladnuti_predstih_min = 60.

## 5.177 – 1. 11. 2026
- Kdy zatopit: když se hranice v Nastavení změnila a hlídač ještě nepřepočítal, u hodnoty „(změněno na 21 °C – přepočítá se do pár minut)“.

## 5.176 – 1. 11. 2026
- Nastavitelné hodnoty v textu v modrém rámečku s ⚙ (např. 19 °C, 60 min, 0:00, 21 °C, 30 %, 12,0 V, výkon a rezerva generátoru, lednice) – ťuknutí otevře Nastavení rovnou na té položce (zvýrazněná, kurzor v poli); po uložení zpět. Na konci každého detailu „⚙ Nastavení k této kartě“ – jen položky, které tu kartu ovlivňují (+ „Všechna nastavení“). Nastavení se otevře nad detailem.

## 5.175 – 1. 11. 2026
- Detail Spotřeba: graf „Ostatní (neměřené)“ před grafy světel.

## 5.174 – 1. 11. 2026
- Hlavní obrazovka: 5 záložek – ⚡ Teď (solární baterie, EcoFlow, výhled) · ☀️ Výroba · 🏠 Spotřeba · 🌡️ Chata · 📅 Přehled.

## 5.173 – 31. 10. 2026
- Oprava: když je měnič vypnutý, zásuvka měniče (1) je bez proudu a Flip ji neposílá. Hlídač pak hledal zásuvku měniče „podle názvu“ (220 V) a vzal zásuvku River „(2) ZLUTA ECFLW 220V“ → „chata jede ze solární baterie, River napájí spotřebič“ a večer „přepni na River“, i když chata jela z River. Záloha podle názvu jen když zásuvka měniče není v nastavení (a nikdy zásuvky River / generátoru); web stejně.

## 5.172 – 31. 10. 2026
- Večerní „🌙 Před spaním přepni chatu na River“ (solární baterie do rána nevydrží) jen když chata prokazatelně jede ze soláru (měnič dodává). Když zdroj nejde poznat, nechodí – přišlo i s chatou na River. Alarm 12,0 V zůstává.

## 5.171 – 31. 10. 2026
- Hlavní obrazovka se záložkami: ⚡ Energie (Teď, Energie dnes, Výhled) · 🌡️ Chata (teploty, lednice, Flip a Wi‑Fi) · 📅 Přehled (Uplynulé, Dlouhodobě). Pruhy upozornění, generátoru a dobití nahoře vždy. Tečka u záložky, kde je něco červeně / oranžově. Pamatuje si poslední záložku. Sekce uvnitř záložek už nejsou sbalovací.

## 5.170 – 31. 10. 2026
- Chladnutí: výjimečná noc (víc lidí v pokoji…) – tlačítkem u vybrané noci v grafu „🚫 Označit jako výjimečnou“ se uloží do nastavení chladnuti_vyjimky (data večerů); hlídač ji vynechá z učení, z hrubého odhadu i z opravy čísla na spaní (i dodatečně). Znovu ťuknutím zrušit.
- Název aplikace „🏡 Chata“ (nejen elektřina).

## 5.169 – 31. 10. 2026
- Nabíjení z generátoru: co River chybí do plna se počítá z naměřených Wh na 1 % po pásmech (poslední procenta stojí víc) a nikdy méně než 3 %, dokud nabíjí. Skoro plná River (99 %) dřív dostala jen 200 W a dobíjela se o 10 min déle než ostatní. Průběžný přepočet zůstává.

## 5.168 – 31. 10. 2026
- Generátor: nová záložka 💰 Cena – velkým písmem „🏠 1 kWh z River do chaty“ (se všemi ztrátami), pod tím plné nabití 0→100 % každé River, výroba 1 kWh z generátoru; pod tím karta Palivo a cena (lahve, nabíjení). Záložka Start jen spouštění a tlačítka paliva.

## 5.167 – 31. 10. 2026
- Dlaždice Flip: místo oříznutého „zá… (9) vypnutá · chata jede z River → nabíjí jen pod 30 %“ jeden řádek „nabíjení: nenabíjí · zapne se pod 30 %“ (podrobnosti o zásuvce (9) v detailu Flipu).

## 5.166 – 31. 10. 2026
- Palivo a cena → „Kolik to stojí“: ⚙️ výroba (1 kWh z generátoru), 🏠 užitek (1 kWh z River do chaty = výroba × kolik kWh se musí nabít na 1 kWh do chaty, i po River), 🔋 plné nabití 0→100 % každé River. U každého nabíjení i rozdělení ceny podle toho, kolik šlo do které River (od teď).

## 5.165 – 31. 10. 2026
- Plyn: nabíjení z aktuální lahve před začátkem měření g/h se dopočte jednou odhadem 660 g/h při plném výkonu (~1524 W, změřeno) = ~433 g/kWh; pak se sčítá skutečné měření.

## 5.164 – 31. 10. 2026
- Plyn – předběžný výpočet podle spotřeby generátoru: na plyn hlásí generátor spotřebu v g/h (pd.remainTime, Petr ověřil na telefonu). Při nabíjení hlídač sčítá gramy a vyrobené Wh → g/kWh. Lahev: spotřebováno kg = kWh × g/kWh, zbývá % z 10 kg, lahev ≈ X kWh, 1 kWh ≈ Y Kč (předběžně, dokud nedojede první celá lahev). Formulář: u částečné lahve „kolik kg plynu“ (5. sloupec v palivo.txt).

## 5.163 – 31. 10. 2026
- Generátor → 📊 Data: „Všechny údaje generátoru z EcoFlow“ (všechny, dřív nejvýš 80) – poslední stav při běhu (hlídač si ho uloží, i když se díváš až po nabíjení), hodnoty 300–1000 žlutě jako kandidáti na spotřebu plynu v g/h.

## 5.162 – 31. 10. 2026
- Jaká baterie: výroba dne = vyšší z modelu a skutečnosti (model v létě podceňuje – učí se jen z nepřiškrcených dnů); den, kdy regulátor přešel do Float (baterie plná), se počítá jako pokrytý. Dřív vycházelo v létě skoro celý měsíc na River. Měsíce s méně než 20 dny dat šedě „jen N dní dat“. Přepočet hned (verze výpočtu v cache).

## 5.161 – 31. 10. 2026
- Zpráva „✓ Vyřešeno: …“: místo nesrozumitelného „Už to trvá jen v historii.“ teď „Už neplatí – trvalo 03:10–04:19. Nic dělat nemusíš.“ V nočním klidu (0:00–5:45) se neposílá, jen do večerního souhrnu.

## 5.160 – 30. 10. 2026
- Chladnutí: každou noc hlídač porovná ráno skutečnost s předpovědí od nejvyšší teploty (u vybrané noci v grafu „Ráno 06:55: skutečnost 26,3 °C, předpověď 27,3 °C → −1,0 °C“; v kartě „Ráno proti předpovědi: typicky −1,0 °C“). Číslo „🛏️ Ve 0:00 mít aspoň …“ se opraví o medián posledních až 7 nocí (aspoň 3) – vychází-li ráno chladněji, mít večer víc.

## 5.159 – 30. 10. 2026
- Graf „Noc: pokoj a venku“: výběr nocí viditelně („Vyber noc:“, tlačítka se zalamují místo vodorovného posouvání); přes den (12–20 h) se rovnou otevře minulá noc, ne dnešní, která ještě nezačala.

## 5.158 – 30. 10. 2026
- Dlaždice Solární baterie: řádek „na River do ~07:11“ přejmenován na „přepnout na River – nejpozději zítra ~07:11 (aby ráno zbylo X #)“ – je to rada, ne stav (chata na River nejede).

## 5.157 – 30. 10. 2026
- Graf „Noc: pokoj a venku“: předpověď začíná od nejvyšší teploty po 0:00 (po přiložení teplota ještě chvíli stoupá), ne přímo v 0:00 – dřív začínala chladnout o 2–3 h dřív než skutečnost a byla celou noc ~3 °C níž. Stejný bod, od kterého se model učí.

## 5.156 – 30. 10. 2026
- Teploty: pevné pořadí grafů – Pokoj, Ložnice, Baterie, Kuchyně, Koupelna, Lednice (ostatní za nimi).
- Kdy zatopit: dvě výrazná čísla nahoře – „🔥 Zatop do 15:16“ a „🛏️ Ve 0:00 mít aspoň X °C“ (aby ráno v 7:00 bylo 21 °C; od spaní do rána se netopí, přiložení před spaním = rezerva). Nové nastavení „Chodím spát v“ (0:00). Zrušen nepoužitelný údaj „musí být teď ~35 °C“.
- Graf „Noc: pokoj a venku“: jen data v okně noci (dřív svislé čáry na okrajích), bez vybarvené plochy, u nadcházející noci předpověď od spaní z potřebné teploty; věta, k čemu graf je.

## 5.155 – 30. 10. 2026
- Grafy teplot (Teploty → Data) a lednice: přepínač 24 h / 48 h / Týden (pamatuje si volbu).

## 5.154 – 30. 10. 2026
- Kdy zatopit: graf vždy (i když se topí, jsi pryč nebo je noc) – posledních 6 h naměřeno, 10 h odhad „kdyby se od teď netopilo“ podle předpovědi venkovní teploty (ochlazení / oteplení se projeví); stupnice °C, mřížka, čára „teď“, pod časem venkovní teplota z předpovědi. Upozornění dál jen podle pravidel (na chatě, 6–22, teplota klesá).

## 5.153 – 30. 10. 2026
- Kdy zatopit přes den (Teploty → Chladnutí): jen když jsem na chatě (ne pryč podle plánu / rozvrhu) a 6:00–22:00. Teplota pokoje za poslední hodinu neklesá = topí se, nepočítá se. Klesá = odhad chladnutí podle naučeného modelu a předpovědi venku do 22:00; „19 °C dosáhne ~17:10 → zatop do ~16:10“. Graf: dnes naměřeno, odhad čárkovaně, hranice. Upozornění (nízká důležitost) hodinu předem, jednou za jedno chladnutí. Nastavení: chladnuti_min_C (19 °C), chladnuti_predstih_min (60 min).

## 5.152 – 30. 10. 2026
- Pás „Co kdy napájelo chatu“ a koláč času: krátký nezjištěný úsek (do 15 min) mezi dvěma známými zdroji = přepnutí / mezera mezi měřeními – napůl předchozímu a napůl dalšímu zdroji (stejný zdroj z obou stran = celý jemu). Delší zůstává „nezjištěno“. Důvod „zásuvka měniče (1) neposlala odběr“ (dřív nepřesně „měnič i Victron mlčí“).

## 5.151 – 30. 10. 2026
- Spotřeba chaty pro výhled = celá chata bez ohledu na zdroj: zásuvka měniče (1) − nabíjení River přebytkem (8) + zásuvky na výstupu River (2, 3, 6), medián 7 celých dní. Dřív v zimním režimu jen zásuvky River (0,48 kWh místo ~0,75 kWh).
- „Dnes“ v detailech = přesně od 0:00 (dřív nejméně 3 h); koláč „dnes od 0:00“.
- Hodiny všude jako hod:min („2:42 h“) – web (grafy, tabulky, popisky, koláče, proužky) i zprávy.
- Pás „Co kdy napájelo chatu“: nezjištěno s důvodem (měnič i Victron mlčí / River, ale zásuvky River bez odběru) a časy pod pásem.

## 5.150 – 30. 10. 2026
- Výhled počasí: pod sloupcem nabití solární baterie ráno v # (dnes skutečné, dál odhad) místo voltů – dřív se # převádělo na volty tabulkou, která k # nesedí (12,1 V místo skutečných 12,37 V). Alarm 12,0 V převedený do # jako jinde (dřív jinou tabulkou), kapacita jako u # (× chlad).
- Dvě orientační čárkované čáry: kolik musí panely vyrobit na celý den (24 h) a na provoz od východu do západu slunce (medián týdne). Barva dál podle výpočtu se zůstatkem z předchozího dne.
- „Jak vyšla barva dne“: tabulka po dnech v # – ráno, + výroba, − přes den, večer, − noc, ráno po (barva). Popisky s jednotkami.

## 5.149 – 30. 10. 2026
- Plán dobití solární baterie do plna: od 7. dne bez plného nabití (Float) hlídač v předpovědi na týden vybere, kdy začít a kolik dní za sebou to potrvá (chata na River, solár jen nabíjí; dní = dokud výroba nepokryje, co chybí do plna + 20 %). Z možností ta s nejmenším počtem dní; začít se musí nejpozději 14. den (konec zaručit nejde – počasí). Přepočítává se každý běh; do souhrnu, když plán vznikne / změní se začátek; večer před začátkem zpráva. Konec = Float.
- Hlavní stránka: proužek „🔋 Dobití do plna: od út 3. 11. · asi 2 dny“, během „den 1 ze 2 – chata na River“. Nastavení: plne_nabiti_od_dni (7), plne_nabiti_dni (14 = nejpozději začít).

## 5.148 – 30. 10. 2026
- Výhled počasí – pro každý den dvě hranice, stejně v létě i v zimě: zeleně = solár utáhne chatu celý den i noc, žlutě = od rána do večera (pak River), modře = ani to. Ráno = východ slunce, při odjezdu před východem hodina odjezdu; večer = západ slunce, když je chata při západu sama, hodina příjezdu (z plánu / rozvrhu). Pod sloupcem napětí ráno. Rada pod grafem a dlaždice Zítra podle toho.
- Noční dlaždice už neukazuje „Zimní provoz“ jen podle štítku; odhad nabití bere odběr podle toho, na čem chata jede. Nastavení „Zima: připojit solár od / do V“ odstraněno (nahrazeno hranicemi).

## 5.147 – 30. 10. 2026
- Letní / zimní provoz = počet zapojených panelů (Nastavení panely_pocet: 1 = léto, 2 = zima). Nic se neodhaduje z toho, na čem chata jede. Štítek „❄️ zimní provoz · 2 panely“ / „☀️ letní provoz · 1 panel“. (Nahrazuje 5.146.)

## 5.146 – 30. 10. 2026
- Zimní / letní provoz se posuzuje podle posledních 3 celých dní, ne podle toho, na čem chata jede teď. Dřív stačilo 30 min na River → každou noc „❄️ zimní provoz · chata na River“, i když chata přes den jede ze soláru. Teď zima = chata ani jeden z posledních 3 dní nejela ze soláru aspoň 2 h; jinak léto. Štítek: „zimní provoz · chata trvale na River“ / „letní provoz · přes den solární baterie“.

## 5.145 – 30. 10. 2026
- Nabíjení z generátoru (Petr: úplně jednoduše): nabíjí se = generátor dává proud (zásuvka (7) / EcoFlow generátor > 20 W) **a** některá River bere. Bez údaje o generátoru stačí, že River bere. Nabíjení River ze soláru (generátor 0 W) se za nabíjení z generátoru nepovažuje.

## 5.144 – 29. 10. 2026
- Oprava chyby z 5.137: „nabíjí se“ se bralo jako „některá River není plná“ – relace nabíjení z generátoru se sama spustila a neskončila, na hlavní stránce visel proužek „Generátor · hotovo … zbývá chvilka“ bez generátoru. Teď nabíjí = některá River opravdu bere (> 20 W) nebo generátor dodává; výkon se pak dělí mezi všechny nenabité River jako dřív. Zaseknutá relace skončí sama (bez zprávy – souhrn jen když se něco nabilo).
- Věrohodnost % River: povolená změna oběma směry (≤ 3 + 2 % za minutu) – River napájející chatu může ubývat.

## 5.143 – 29. 10. 2026
- EcoFlow a Solární baterie: barevný pás „Co kdy napájelo chatu“ – na ose čas (Dnes = 24 h, 48 h, Týden), barva = solár / která River / nezjištěno / bez napájení, pod ním hodiny celkem. Rok a Vše jen v koláčích.
- Koláč „Podle času“ pro Dnes / 48 h / Týden se počítá přímo z měření, stejně jako pás – oba se vždy shodují. Solár zeleně (oranžová se pletla s červenou River).

## 5.142 – 29. 10. 2026
- EcoFlow a Solární baterie: karta „Na co jela chata“ – dva koláčové grafy za zvolené období (Dnes / 48 h / Týden / Rok / Vše): podle času (solár, každá River, nezjištěno) a podle energie (kWh přes měnič a z výstupu každé River).
- EcoFlow: grafy „kolik má v baterii“ napřed velké River, pak malá; za malou karta „12 V (světla)“ – kolik % času byl 12 V výstup zapnutý (> 1 W), hodiny a kWh. Údaj z EcoFlow (autozásuvka / DC výstup, jinak celkový výstup − 220 V).
- Hlídač: po dnech `sh` (hodiny na solár) a `dc` (12 V výstup každé River: hodiny s údajem, zapnuto, Wh); v bodech u River `c` = W na 12 V.

## 5.141 – 29. 10. 2026
- Hlavní stránka: pod pruhem upozornění zelený proužek „⛽ Generátor · hotovo ~15:19 · zbývá 1 h 05 min“, dokud generátor nabíjí (odpočet po minutě, ťuknutí otevře Generátor). Po dobití zmizí.

## 5.140 – 29. 10. 2026
- Generátor se zastavil z jiného důvodu než palivo: stačí ho nastartovat. Jakmile River zase berou, žlutý pruh „Došla lahev?“ zmizí sám (`gen_stop.res`); čas zastavení zůstane ve formuláři, kdyby se lahev zapisovala až potom.

## 5.139 – 29. 10. 2026
- Generátor → ▶️ Start: výrazná tlačítka „🔄 Vyměnil jsem lahev“ a „⛽ Natankoval jsem“ hned pod volbou paliva. Když se generátor zastavil (posledních 3 h, ještě bez zápisu nové lahve), nad nimi žlutý pruh „⚠️ Generátor se zastavil v 13:45. Došla lahev?“. Během nabíjení a po zastavení se detail Generátor otevře rovnou na ▶️ Start.
- Zápis paliva jedním formulářem místo řady dotazů: lahev / tankování, cena (předvyplněná minulá), kdy (když se generátor zastavil / teď / jindy – výběr data a času), plná / částečně, litry u benzínu.

## 5.138 – 29. 10. 2026
- Oprava chyby: při třech River spadl výpočet kvůli zaokrouhlení (1500,0000001 > 1500 W) do větve „nevejdou se ani minima“ – nejprázdnější dostala všechno, ostatní minimum (940 W vs. 200 W, generátor nevyužitý). Teď jen když se minima opravdu nevejdou.
- Průběžná kontrola, ať všechny River doběhnou zároveň: výkony se přepočítají pod 75 % po 10 min, 75–90 % po 5 min, nad 90 % po 2 min (podle nejplnější); mění se jen River s rozdílem ≥ 30 W. Plná River → její výkon hned dostanou ostatní.
- Kontrola věrohodnosti %: při nabíjení přibude nejvýš ~2 % za minutu (+3) a skoro nic neubude; chybějící nebo nesmyslný údaj (50 % → 0 % / 100 %) se nepoužije, platí poslední dobrý (zápis do deníku). Po 20 min bez dobrého údaje se nový bere.

## 5.137 – 29. 10. 2026
- Nabíjení z generátoru jednoduše: výkon se dělí mezi všechny připojené River, které nejsou plné (podle toho, kolik každé chybí). Dřív jen mezi ty, které hlídač v tu chvíli viděl brát – jedna vypadla z výpočtu a druhá dostala všechno (940 W vs. 200 W, generátor jen 1150 W).

## 5.136 – 29. 10. 2026
- Palivo v zimě (plyn a benzín na střídačku, lahev dojde uprostřed nabíjení): hlídač si během nabíjení ukládá průběh počítadel obou paliv (po 2 min). Výměna lahve / tankování se přiřadí k času, kdy se stala – i když se zapíše až po novém startu nebo zpětně. Lahev = všechno nabíjení z plynu od jejího zápisu do další lahve, benzín mezi tím se do ní nepočítá (a naopak).
- Nabíjení, ve kterém lahev došla, se ocení po částech (stará lahev + nová); nabíjení s plynem i benzínem ukazuje obě části („plyn 0,50 + benzín 0,40 kWh“).
- Hlídač zaznamená okamžik, kdy se generátor uprostřed nabíjení zastavil. „+ nová lahev“ ho nabídne jako čas výměny; jinak jde čas zadat ručně (14:35 / 28.10. 14:35), prázdné = teď.

## 5.135 – 29. 10. 2026
- Palivo: každá lahev / tankování má vlastní cenu za 1 kWh (její cena ÷ kWh, které z ní generátor vyrobil). Nabíjení se ocení lahví, ze které se tehdy pálilo. Oprava ceny jedné lahve (✎ u ní v „Předchozí lahve“) přepočítá jen ji a její nabíjení – ostatní se nemění. „1 kWh dnes“ = poslední lahev s cenou (rozpálená = její cena ÷ průměrné kWh na lahev); z ní i cena v kartě „Jaká baterie“. Průměr kWh na lahev se počítá jen z energie, ceny do něj nevstupují.

## 5.134 – 29. 10. 2026
- Karta „Jaká baterie“: období s rokem („6. 10. 2025 – 28. 10. 2026 – celý rok i se zimou“); pod tabulkou po měsících šedé kontrolní řádky – výroba podle modelu, skutečná výroba a spotřeba kWh/den – ať je vidět, z čeho přehrání vychází.
- Skutečná kapacita River: „1 % nabití stojí: 0–20 %: X Wh · … · 80–100 %: Y Wh“ – z nabíjení (generátor po 30 s), jestli je dobíjení u plné dražší.

## 5.133 – 29. 10. 2026
- Plán nepřítomnosti: místo obecného „chatu nic neutáhne“ konkrétně „⚠️ Dnes 06:54–12:00: do návratu nic nevydrží – žlutá dojde ~10:49, červená ~07:27, solár ~07:04 – vracíš se ve 12:00“. Nabíjení se hledá pro každý úsek, na který nic nestačí (dřív jen pro první) – např. „⛽ Nabij žlutou – začni nejpozději v 13:18“ na odpolední úsek, když se nabití vejde do polední pauzy.

## 5.132 – 29. 10. 2026
- River „má jen 15 % – přepoj“ v nočním klidu jen tehdy, když River opravdu nevydrží do konce klidu (rána) – výdrž stejná jako všude (obvyklý odběr × kapacita River). Když do rána zbude aspoň rezerva, nebudí.
- Plán „Kdy jsem pryč“: pod tabulkou rozpis „Jak hlídač počítá nejbližší úseky“ – obvyklý odběr den / noc, pro každý úsek solár (# na začátku, vydrží?) a každá River (% na začátku, kolik spotřebuje, s jakou kapacitou, kolik zbude). Ať je vidět přesně, proč hlídač radí, co radí.

## 5.131 – 29. 10. 2026
- Noční klid (nastavení „Noční klid upozornění“, výchozí 0:00–5:45): v tu dobu chodí jen ohrožení chodu (kategorie 1 – baterie pod 12,0 V, River pod 15 %, lednice, měnič, Brána…). Doporučení (kategorie 2 – přepni na River, nabij River, než odjedeš, výhled dne, před spaním) se v klidu nepošlou ani nezopakují; když po skončení klidu pořád platí, přijdou normálně. 29. 10. budilo „⚠️ … chatu nic neutáhne“ od 03:46 po 10 minutách.

## 5.130 – 28. 10. 2026
- Karta „Jaká baterie“: kolik by stála energie z River – celkem i po měsících. Cena 1 kWh dodané z River do chaty = cena kWh z generátoru (palivo) × kolik Wh se do River nabije na 100 % ÷ kolik Wh River na 100 % dodá do chaty (ztráty nabíjení a měniče River) – jen ze změřených hodnot; dokud nejsou, „–“. Rozdíl mezi řádky = úspora.

## 5.129 – 28. 10. 2026
- Karta „Jaká baterie“: sloupec „zahozeno“ pryč – rozhodnutí nemění (víc uloženého slunce v létě stejně není kam dát). Rozhoduje jen počet dní s River; vysvětleno v poznámce.

## 5.128 – 28. 10. 2026
- Karta „Jaká baterie“: ⭐ doporučená varianta u každého typu (AGM, LiFePO4) = nejmenší kapacita, která i po 3 letech dá skoro stejně málo dní s River jako největší varianta toho typu (rozdíl nejvýš 5 % dní, aspoň 1 den). Zvýrazněná v obou tabulkách, dlaždice ukazuje doporučené LiFePO4.

## 5.127 – 28. 10. 2026
- Karta „Jaká baterie“: vysvětlení přímo u tabulek (co znamená „dní s River“, „po 3 letech“, „z River“, „zahozeno“); po měsících místo „23/31“ píše „23 z 31“ a pod nadpisem, jak to číst.

## 5.126 – 28. 10. 2026
- Karta „Jaká baterie“: rozbalovací „❓ Jak vybrat baterii – úvaha, ceny, sklep“ (proč rozhodují přechodná období, hrubý odhad kapacity, AGM vs LiFePO4, ohřev pod 0 °C, ceny k 28. 10. 2026, baterie ve sklepě a kabely). Přibyly varianty AGM 100 Ah a LiFePO4 200 Ah – sleduje se typ i kapacita.

## 5.125 – 28. 10. 2026
- Nová dlaždice „🔋 Jaká baterie“ (Dlouhodobě): hlídač jednou denně přehraje skutečnou historii (archiv záření, výroba bez přiškrcení ve Floatu podle naučeného modelu × zapojené panely, obvyklá spotřeba chaty den / noc) pro tvou současnou baterii, novou AGM 200 Ah a LiFePO4 50 / 100 / 150 Ah. Ukáže, kolik dní by chata potřebovala River, kolik kWh by dodala River, kolik slunce by se zahodilo, i po 3 letech stárnutí, a po měsících. Předpoklady (hloubka vybití, účinnost, stárnutí) jsou vypsané v kartě. Plní se sama přes zimu a jaro.

## 5.124 – 28. 10. 2026
- Noční předpověď solární baterie, když chata jede z River: dřív počítala s nočním odběrem chaty i tehdy („Do zítřejšího rána nevydrží – měnič se vypne ~04:24 – přepni na River“, i když chata jela z River). Teď ví, že solární baterie chatu nenapájí (bere jen desulfátor), a dlaždice Příští noc ukazuje River („River do rána vydrží, ráno zbude ~X %“), řádek 🌙 píše „Chata jede z River – solární baterie přes noc jen odpočívá“.

## 5.123 – 28. 10. 2026
- Výdrž River podle toho, kolik musí dodat do chaty: obvyklý odběr chaty z historie (den / noc zvlášť – stejné číslo jako u solární baterie) proti tomu, kolik Wh River skutečně dodá na 100 % (změřeno z minulých vybíjení, karta Skutečná kapacita; štítek × 0,9 jen dokud není změřeno). Okamžitý výkon ani úbytek % se už nepoužívají. Stejně „ráno zbude“ a plán nepřítomnosti. (Nahrazuje 5.121–5.122.)

## 5.122 – 28. 10. 2026
- Výdrž River jednoduše podle toho, jak to bylo v minulosti: medián rychlosti minulých vybíjení (%/h, vybíjení aspoň 2 h a o 20 %) – nejdřív té River, jinak všech velkých River. Výdrž = (% − rezerva) ÷ tahle rychlost. Stejně i plán nepřítomnosti. Úbytek % teď a výkon jen dokud žádná historie není.

## 5.121 – 28. 10. 2026
- Výdrž River: „vydrží do po 2. 11.“ při 90 % a 72 W byl nesmysl. Úbytek % se počítal i z hodin, kdy River jen stála (od 10:24, chata jela ze soláru) – vyšlo −0,8 %/h.
  - Úbytek % jen z doby, kdy River opravdu napájí (výstup > 3 W).
  - Fyzikální kontrola: River nemůže dodávat X W a ubývat pomaleji, než odpovídá celé její kapacitě (štítek) – takový úbytek se nepoužije.
  - Bez změřeného úbytku se počítá ze změřené kapacity River (kolik Wh skutečně dodala do chaty na 100 %, karta Skutečná kapacita), štítek × 0,9 jen dokud není změřená (bod V7).
  - Web počítá „ráno zbude“ stejným %/h jako hlídač a píše, z čeho výdrž vychází.

## 5.120 – 28. 10. 2026
- Karta EcoFlow („Chatu napájí …“), upozornění a dlaždice teď rozhodují o tom, jestli chata jede z River, jedním výpočtem. Dřív EcoFlow ukazoval „chata jede z River“ podle toho, že River dodává, zatímco upozornění bralo „nevíme“ – proto ve 22:00 karta říkala River a upozornění „přepni na River“. „River napájí chatu“ (river_sup) teď platí jen při stejném výsledku jako upozornění.

## 5.119 – 28. 10. 2026
- Oprava chyby z 5.113: ve 22:00 přišlo „🌙 Před spaním přepni chatu na River“, i když chata hodinu jela z River. Po přepnutí na River je měnič bez proudu – jeho zásuvka (1) neodpovídá a Victron se často vůbec neozve. 5.113 to bralo jako „nevíme, z čeho chata jede“, takže hlídač nevěděl, že je chata na River.
  - Teď: zásuvka (1) i Victron mlčí a River dodává = chata na River (jako před 5.113). „Nevíme“ jen když Victron hlásí, že měnič běží, a jen jeho zásuvka neodpovídá (výpadek spojení se zásuvkou).
  - Body historie si ukládají i stav Victronu; body z 5.113–5.118 označené „nevíme“ se přepočítají podle nového pravidla.

## 5.118 – 28. 10. 2026
- Plán „🗓 Kdy jsem pryč“ (dlaždice ve Výhledu): tabulka na 8 dní – pro každý den „doma“ nebo úseky od–do (i víc za den, i přes půlnoc), „Jako minulý týden“, Uložit. Ukládá se do plan.txt. Den, který v plánu není, jede podle obvyklého rozvrhu v Nastavení (odjezd / návrat).
- V neděli ve 20:00 přijde „📅 Doplň plán na příští týden“ – tlačítko rovnou otevře tabulku (když už je týden vyplněný, nepřijde).
- Tlačítko 🚗 nahoře: „Odjíždím – kdy se vrátíš?“ zapíše úsek do plánu a hlídač hned zkontroluje, jestli zapojený zdroj vydrží do návratu; pošle „✓ Můžeš jet …“, nebo co přepnout.
- Čím chata pojede, až budu pryč (30 h dopředu): pro každý úsek postupně solár → zapojená River → druhá velká River (doma mezi úseky jede chata ze zapojené River).
  - Když na některý úsek nic nevydrží: „⛽ Nabij {River} – začni nejpozději v HH:MM“ – nabíjení jen v době, kdy jsem doma a smí běžet generátor (6:00–22:00, noční klid), i s polední pauzou, když se do ní vejde. Přijde 2 h před nejpozdějším začátkem. Když se nabití nikam nevejde: „⚠️ … chatu nic neutáhne“.
  - V čas odjezdu: když zapojená River nevydrží do návratu – „🔋 Než odjedeš: … přepoj na …“.
  - Výdrž River: změřený úbytek % (jinak změřená kapacita River, jinak štítek × 0,9); rychlost nabíjení z minulých nabíjení (jinak 600 W).
- Výhled dne, večerní „Přepni na River do …“ a ranní „můžeš na solár“ berou odjezdy a návraty z plánu (i dva úseky za den). Upozornění, na která musím reagovat na místě, nechodí, když jsem podle plánu pryč.

## 5.117 – 28. 10. 2026
- Nastavení „Výhled dne – návrat“ (den_navrat): čas návratu pro každý den zvlášť. Ve dny s časem odjezdu musí chata na soláru vydržet do návratu – podle toho ranní kontrola soláru, dlaždice „do HH:MM“ i večerní „Přepni chatu na River do …“. Den bez času návratu = „Výhled dne – vydržet do“ (22:00).

## 5.116 – 28. 10. 2026
- Nové doporučení večer: „🔌 Přepni chatu na River do ~HH:MM“ (s tlačítky Řeším / Za 30 min / Za 1 h), od západu slunce, když chata jede ze soláru.
  - Před dnem s odjezdem (čas v rozvrhu „Výhled dne – kontrola před odjezdem“): v čase odjezdu musí v baterii zbýt tolik #, aby solár s předpovědí výroby utáhl chatu do večera (den_do). Hlídač spočítá nejpozdější čas přepnutí a ozve se půl hodiny předem.
  - Když by zítra solár nestačil ani s plnou baterií, nebo už ani přepnutí hned nezajistí ranní zásobu, šetřit na ráno nemá smysl → doporučení hlídá jen „do rána nad alarmem“ (s časem, dřív než alarm ve 22:00). Stejně ve dnech bez odjezdu.
  - Na dlaždici Solární baterie řádek „na River: do ~HH:MM (ráno X #)“.
  - Alarmy (pod 12,0 V a ve 22:00 „do rána nevydrží“) zůstávají beze změny.
- Ráno „☀️ Můžeš přepnout chatu na solár“: v den s odjezdem v čas z rozvrhu (jako dřív), v den bez času v rozvrhu jednou, jakmile to poprvé vyjde.

## 5.115 / Brána 1.9.17 – 28. 10. 2026
- Vstupní kontrola všech údajů (regulátor, jeho historie, Flip – Victron, zásuvky, teploměry, telefon – a EcoFlow): hodnota mimo fyzikálně možný rozsah (např. baterie 25 V, zásuvka −5 W, 150 °C, 1446 %) se zahodí jako „nevíme“ místo aby vstoupila do výpočtů. Do Deníku jednou denně: „Nesmyslné hodnoty zahozeny …“.
- Odvozené hodnoty se po opravě dat přepočítají, dokud jsou jejich data v historii (14 dní): testy kapacity (test, který z opravených dat už nevychází, se zruší – zapíše se do Deníku), kapacita z nabíjení, zdraví baterie, noci „na River“ v učení předpovědi.
- Energie River za den: dodáno se bere z počítadla zásuvky na výstupu River (tak už bylo), u nabíjení se nově ukládá, kolik hodin dne je opravdu změřeno.
- Brána 1.9.17: už neposílá hodinovou historii „zásuvky za měničem“ hledané podle jména („220“ sedělo i na zásuvku River); hlídač bere historii každé zásuvky podle jejího čísla.

## 5.114 – 28. 10. 2026
- Čas měření: bod regulátoru se zapisuje s časem, kdy regulátor měřil (dřív s časem běhu hlídače – až o 30 min později), a stejné měření, které už doplnila historie Solar Guardianu, se nezapíše podruhé. „Regulátor mlčí od …“ ukazuje skutečný čas posledního měření.
- Data z Flipu (zásuvky, odběr, Victron, teploty) jdou k bodu regulátoru ze stejné chvíle (±5 min), jinak do vlastního bodu – dřív se lepila k poslednímu bodu, i když byla až 20 min stará. EcoFlow stejně.
- Denní energie zásuvek se načítá i když regulátor zrovna neposílá data, podle času měření; přírůstek přes půlnoc se rozdělí mezi oba dny podle času. Stejné nebo starší měření se nezapočítá dvakrát.
- # bere odběr z nejbližších dat Flipu (do 5 min), i když jsou ve vlastním bodě.

## 5.113 – 28. 10. 2026
- Z čeho chata jede – jeden výpočet pro hlídač i web, jen ze změřených údajů. Dřív se na ~12 místech počítalo po svém a „zásuvka za měničem neodpověděla“ se brala jako 0 W, tedy „chata na River“ – i když měnič běžel a jen vypadlo spojení se zásuvkou (1).
  - solár = zásuvka za měničem > 3 W; River = měnič nedodává (zásuvka ≤ 3 W nebo Victron hlásí OFF) a River ano; nic = ani jedno; **nevíme** = zásuvka (1) neodpověděla a Victron nehlásí OFF.
  - Každý nový bod historie si zapíše, z čeho chata v tu chvíli jela (i se stavem Victronu). Starší body bez stavu Victronu se počítají jako dřív.
  - „Nevíme“ se nikam nepočítá: ani do hodin na River, ani do typického nočního odběru, ani do učení noci; spotřeba z té doby se do podílu solár / River nedělí. # v tu dobu počítá s obvyklým odběrem a úsek označí jako odhad (test kapacity ho nepoužije) – dřív s nulovým odběrem.
  - Web ukazuje „měnič vypnutý“ jen když to hlásí Victron; jinak „Zásuvka (1) neodpovídá – odběr ani zdroj chaty nevíme“.

## 5.112 – 28. 10. 2026
- Kvalita hodinové spotřeby zásuvek (z ní je „Ah z bat. přes noc“, zdraví baterie, druh noci): u nocí od 13. 10. vycházelo skoro 0 Wh, i když zásuvka za den naměřila ~0,6 kWh – rozbor nocí pak ukazoval nesmyslných 6–7 Ah.
  - Hodinová data za minulý den se už nepřepíšou horšími: když zásuvka později pošle za stejný den o hodně méně (podrobnou historii si po čase nepamatuje a vrací nuly), zůstanou původní.
  - Hodinová data dne se použijí, jen když jejich součet sedí s tím, co hlídač ten den načítal živě (0,6–1,5×). Jinak „nevíme“ – v tabulce „–“, ne vymyšlené číslo. Hlídač si proto živý součet ukládá zvlášť (opravy z historie ho nemění).
  - Zdroj je historie zásuvky podle jejího čísla (drží se 120 dní); starší historie „zásuvky za měničem“, kterou Brána hledá podle jména, je jen záloha a prochází stejnou kontrolou.
  - Denní součet zásuvky se z historie už nesníží, když z ní energie zmizela.
  - Rozbor nocí a zdraví baterie se po každé opravě dat přepočítají (dřív se spočítaly jednou a zůstaly).
- Karta „Proč je ranní minimum takové“: rozbalovací „Rozpis zásuvky za měničem“ – po nocích Wh v noci, součet dne z historie a živě, ✗ u dnů, které kontrolou neprošly, a jestli chata ráno jela ze soláru nebo z River.

## 5.111 – 28. 10. 2026
- Rozbor nocí (karta „Proč je ranní minimum takové“): sloupec „Ah z bat. přes noc“ byl od 13. 10. prázdný. Noc se počítala jednou, ráno po východu, ale Brána posílá hodinovou spotřebu zásuvky za měničem jen za celé uplynulé dny – ranní hodiny noci tedy ještě chyběly a noc zůstala bez spotřeby navždy. Teď se spotřeba doplňuje, jakmile data dorazí (u minulých nocí hned, u čerstvé noci další den), i když stažení historie regulátoru selže.

## 5.110 – 28. 10. 2026
- Noc má jeden výsledek a jedno slovo všude: po západu rozhoduje jen noční předpověď – dlaždice Solární baterie („do rána“), dlaždice Noc, řádek 🌙, karta Teď v detailu baterie, souhrn i upozornění. Pokles pod 12,0 V = „nevydrží“ (červeně, s časem); slovo „těsně“ zmizelo. Dřív karta Teď ukazovala „došla by ~02:36“ z výhledu dne, zatímco dlaždice psala „těsně“ z noční předpovědi.

## 5.109 – 28. 10. 2026
- Grafy odběru (Spotřeba chaty / ze solární baterie / z River, spotřebiče): díry doplněné z hodinové historie, kterou si pamatují samy zásuvky (Brána ji posílá 1× denně a hned, když se zásuvka znovu objeví). Chybějící hodnota v bodě i celé hodiny bez dat z Flipu se doplní průměrem té hodiny.

## 5.108 – 28. 10. 2026
- Detail Dnes, graf Výroba: popisek podle zvoleného rozsahu – „kWh za hodinu“ (Dnes), „kWh za den“ (48 h, Týden), „kWh za měsíc“ (Rok, Vše).

## 5.107 – 28. 10. 2026
- „🌥 Panely nevyrábí“ podle počasí: hlídač si ukládá hodinovou předpověď záření (Open-Meteo, `wxh`). Upozornění jen když má svítit (očekávaný výkon = záření × Wp panelů × 0,7 ≥ 150 W) a panely dávají pod 5 % z toho (min. 5 W) aspoň hodinu. Při zatažení nepřijde.

## 5.106 – 28. 10. 2026
- Lednice: upozornění podle teploty až když je nad 8 °C déle než 2 h a za poslední hodinu neklesá (dřív stačilo půl hodiny). Po nákupu se lednice ohřeje, ale teplota klesá → nic.

## 5.105 – 28. 10. 2026
- Test kapacity: klidové měření platí až **6 h po posledním nabíjení** (a 2 h bez proudu). 24. 10. kleslo napětí po nabíjení z 12,56 na 12,40 V při odběru jen 1,9 Ah – povrchové napětí po nabíjení drží mnohem déle než 2 h, testy z 5.101 proto zase dávaly ~55 Ah. Dosavadní testy se zahazují; dokud nejsou 2 nové, platí 150 Ah.

## 5.104 – 28. 10. 2026 · Brána 1.9.16
- Výpadky, které Brána obnovila prohledáním sítě, posílá hlídači (`pdown`): Deník „🔌 … neodpovídala (spojení vypršelo · .IP) – Brána prohledala síť → zase dostupná / pořád nedostupná“, v souhrnu ve 22:00 řádek „Neodpovídaly (Brána obnovila): … N×“. Zapisují se všechna zařízení, kterým vypršelo spojení (i světla).
- Brána 1.9.15 navíc: v záznamu celý text chyby (odkud Flip volal).

## 5.103 – 28. 10. 2026 · Brána 1.9.15
- Brána: když zásuvka, která má být vidět, neodpovídá, prohledá celou síť hned v tom samém měření (nejvýš 1× za 5 min) a zásuvky přečte znovu. 28. 10. se (1), .150 a .193 třikrát vrátily přesně po celém prohledání sítě (10:08, 10:37, 11:09), samy ne. Příčina zatím neznámá – tohle zkracuje výpadek na jedno měření.

## 5.102 – 28. 10. 2026
- Když zásuvka měniče (1) neodpovídá, ale Victron hlásí, že měnič běží (INVERTING), web už nepíše „měnič vypnutý“, ale „měnič běží, zásuvka (1) neodpovídá“. Upozornění „(1) není vidět“ to uvádí taky (zásuvka proud má, neodpovídá jen po Wi‑Fi).

## 5.101 – 28. 10. 2026 · výpočty baterie sjednoceny (V1–V3)
- **Kapacita (V1):** test kapacity jen ze skutečného klidu (≥ 2 h bez proudu a bez slunce): „klid → klid“ (změna nabití ≥ 15 %) nebo „plná (Float) → klid“. Starý test z ranního napětí během odběru (dával ~58 Ah) se nepoužívá. Dokud nejsou 2 nové testy, počítá se s `kapacita_odhad_Ah` = 150 Ah. „Zdraví baterie“ ukazuje jen nové testy.
- **Jedno nabití (V2):** naučený převod napětí („plná“ = 12,57 V) vypnut – všude obecná tabulka AGM. Nabití pro 7denní výhled = #.
- **Jedna předpověď noci (V3):** předpověď do rána (22:00, souhrn, dlaždice Příští noc) počítá z # a z obvyklého nočního odběru – stejně jako výhled dne (`night_load_a`). Bez opravy „±V z minulých nocí“; učí se jen noční odběr. Zbytky zrušeného „sniž odběr do …“ z webu odstraněny.

## 5.100 – 28. 10. 2026
- Počítadla baterie EcoFlow (celkem vybito `accuDsgEnergy`, SOH, cykly) se čtou i u velkých River (vývojářské rozhraní). Dřív jen u River čtených přes aplikaci (malá), proto u velkých chyběl řádek „měnič River: z baterie do chaty dojde … %“. Výpočet účinnosti naběhne s prvním vybíjením po této verzi.

## 5.99 – 28. 10. 2026
- Deník: chyby zásuvek jen u zásuvek, které mají být vidět (1, 4, 5, 9; měnič jen když dodává), a jen jednou za měření Flipu. Dřív se zapisovaly i zásuvky River / generátoru / nabíjení River bez proudu (to je normální) a každá zpráva Flipu se počítala při každém běhu hlídače znovu („21×“).

## 5.98 – 28. 10. 2026
- Hlavní stránka: sekce „Energie dnes“ (výroba, spotřeba) hned pod zdroji, „Chata“ až za ní. Pořadí: Zdroje → Energie dnes → Chata → Výhled → Uplynulé → Dlouhodobě.

## 5.97 – 28. 10. 2026 · Brána 1.9.14
- Zásuvka, která má být vidět (1, 4, 5, 9; měnič jen když dodává), nejde aspoň 10 min → Brána při dalším měření prohledá celou síť (nejvýš 1× za 30 min) a zapíše to do záznamu. 28. 10. byla zásuvka (1) nedostupná 07:45–10:08 (spojení vypršelo na správné adrese .112) a ozvala se hned po celém prohledání sítě; tím se ověří, jestli to pomáhá pokaždé. Seznam posílá hlídač v povolení `-fc` (`stale`).
- Brána: záznam se dá označit a kopírovat, nové tlačítko „Kopírovat“ (celý záznam do schránky).

## 5.96 – 28. 10. 2026
- Dlaždice „Chata celkem“ a „Spotřebiče“ sloučené do jedné „🏠 Spotřeba chaty“ (sekce Energie dnes): dnes kWh, teď W, obvykle do teď a pod tím jednotlivé zásuvky podle dnešní spotřeby. Dlaždice Spotřebiče v sekci Chata zrušena.

## 5.95 – 28. 10. 2026 · upozornění zjednodušena (tři druhy)
- **1 Ohrožení chodu** a **2 doporučení s úkolem**: jedno upozornění na jednu věc, jedna veličina, jedna hranice. Tlačítka **Řeším / Za 30 min / Za 1 h**; dokud to trvá a nepotvrdíš, přijde znovu po 10 min; když se to spraví samo, přijde „✓ …“.
  - Solární baterie: jen pod 12,0 V „přepni na River“ (místo 12,2 / 12,0 / 11,6 V a 50 / 30 #).
  - River, ze které něco jede, pod 15 % (velká i malá) – místo 15 / 10 / 5 % a „vypnula se“ (text se změní).
  - Brána neposílá data, regulátor neposílá data (i chyba cloudu), Flip mimo Wi‑Fi, zásuvky nejsou vidět (jedno pro všechny), Flip pod 20 % a nenabíjí se, router pod 25 %, lednice nechladí (teplota i kompresor), velký úbytek na kabelech, proud u pojistky, alarm měniče, panely nevyrábí, horký Flip, vybitá baterie v mrazu.
  - Doporučení: 22:00 „před spaním přepni na River“ (solár i River, ze které chata jede), ráno v čas z rozvrhu „solár do večera nevydrží“, po nabíjení z generátoru „vypni generátor“ se souhrnem (opakuje se, dokud generátor běží).
- **3 Přehled**: vše ostatní jen v souhrnu ve 22:00 v části „👀 K pozornosti“ (Float, pod 12,2 V, dny bez nabití, kapacita, sezóna, panely, spotřeba, odběr navíc, noční odběr, odpor kabelů, teploměry, suchý vzduch, EcoFlow, GitHub, restart Brány, River na 100 %). V souhrnu je i „🚨 Trvá“.
- Zrušeno: upozornění podle #, „Flip se nenabíjí – vydrží do“, „Než odjedeš: Flip“, „Lednice bez proudu“ (hlásí zásuvka), „Generátor běží naprázdno“, „Generátor doběhl“, připomínka EcoFlow, zprávy o zapnutí nabíjení River. Nastavení `telefon_upozornit`, `hash_upozornit`, `river_auto_notifikace`, `river_auto_pv_on`, `river_auto_off_min`, `predpoved_noc` odstraněna.
- Web: „K řešení“ ukazuje přesně upozornění, která právě trvají.

## 5.94 – 28. 10. 2026 · Brána 1.9.13
- Nedostupná zásuvka: Brána 1.9.13 pošle přesný důvod a adresu, na kterou se zkoušela připojit – „odmítla spojení“ / „adresa v síti není“ / „spojení vypršelo“ / „spojila se, ale neodpověděla“. Hlídač ho dá do upozornění „(N) není vidět“ i do Deníku.

## 5.93 – 28. 10. 2026
- Chyba čtení očíslované zásuvky se zapisuje do Deníku hlídače („⚠️ Zásuvka (N) nejde přečíst: …“). Opakovaná chyba je jeden řádek s časem od–do a počtem. Deník drží 14 dní (Brána jen ~40 řádků).

## 5.92 – 28. 10. 2026 · Brána 1.9.12
- Solární baterie plná (Float): Flip se nabíjí doplna (do 100 %), bez ohledu na pravidlo 75 / 80 % – energie by se jinak zahodila. Hlídač posílá v povolení `full`, Brána 1.9.12 ho použije (platí 75 min od posledního povolení).
- Oprava: když zásuvku měniče (1) nešlo přečíst (chyba čtení), web psal „měnič vypnutý“. Teď „vypnutý“ jen když je zásuvka nedostupná nebo chybí; při chybě čtení „zásuvka (1) nejde přečíst“.

## 5.91 – 27. 10. 2026
- Nabíjení Flipu (a routeru) jedním pravidlem: **když svítí, do 80 %** – začne, když panely pokryjí chatu i nabíječku (~15 W), přestane při 80 % nebo když panely nepokryjí ani chatu. Jinak (noc, mrak, River) jen pod 30 %. Zrušeno „slunce navíc“ (čekání na Float / nabíjecí napětí) a „odpoledne z panelů“. Důvod: energie z panelů jde rovnou do nabíječky, večer by se brala ze solární baterie i se ztrátou.
- Detail Flip: řádek „Nabíjet ze slunce: ano / ne – proč“ a srozumitelný výklad.

## 5.90 – 27. 10. 2026
- Detail Flip, řádek „Slunce navíc: ne“: když panely dávají víc než chata, píše „přebytek ~X W nabíjí solární baterii, ta má přednost“.

## 5.89 – 27. 10. 2026
- Skutečná kapacita River: vybíjení se rozdělí, když River aspoň 1 h stála (výstup ≤ 3 W). Dřív se slepila vybíjení přes celé dny („právě se vybíjí od předevčírem“) a do poklesu % se počítala i doba, kdy zásuvka nic nenaměřila. Vybíjení se přepočítají.

## 5.88 – 27. 10. 2026
- Výhled dne („⚠️ Dnes ~HH:MM solární baterie dojde“): odběr přes den = obvyklý odběr chaty (medián posledních 7 dní za den ÷ 24 h), ne průměr za poslední 3 h. Ráno 27. 10. vzal špičku 57 W a počítal s ní celý den (obvykle ~24 W).

## 5.87 – 27. 10. 2026
- „🪫 Flip na chatě má X % – Flip se nenabíjí“: když nabíjení Flipu řídí hlídač (zásuvka 9 je vidět), chodí jen stupně pod 25 % (výchozí 20 / 10 / 0 %). Nad tím se Flip nenabíjí schválně (dobíjí se až pod 30 %). Dřív přišlo i ráno při běžném vybíjení přes noc.

## 5.86 – 26. 10. 2026
- Noc zjednodušena na dvě pravidla: (1) od 22:00 (`nutne_river_v`) – když předpověď říká, že solární baterie klesne do rána pod 12,0 V a chata jede ze soláru → „⚠️ TEĎ přepni chatu na River“ (opakuje se do přepnutí / „Přepínám“); (2) skutečné napětí 12,2 / 12,0 V. Zrušeno večerní „🌙 nevydrží – přepni“ (chodilo hodinu po západu) a „🌙 sniž odběr do …“; nastavení „Předpověď do příštího rána“ odstraněno. Souhrn ve 22:00 ukazuje stejný výpočet jako rozhodnutí ve 22:00.

## 5.85 – 26. 10. 2026
- Upozornění „River jen X % – přepoj chatu“ (15 / 10 / 5 %) jen když River opravdu dodává (výstup > 20 W a nenabíjí se). Dřív přišlo i během nabíjení z generátoru.
- Vypnutá / nedostupná River: šedě poslední známé % s časem (dlaždice EcoFlow i detail), stav „vypnutá · EcoFlow ji nevidí“.
- Po skončení nabíjení z generátoru upozornění „⛽ Nabíjení z generátoru skončilo“: kolik dodal generátor, každá River % začátek → konec a kWh (příjem podle EcoFlow po ~30 s), celkem do River a kolik % z energie generátoru. Starší „Generátor doběhl“ se pak už neposílá.
- Graf „Co se nabilo do které River“ bere nově příjem River měřený během nabíjení (~30 s); v Číslech generátoru „Do River dnes“.

## 5.84 – 26. 10. 2026
- Záložky i v detailech spotřeby (Spotřeba celkem, ze solární baterie, z River, Spotřebiče): 📊 Grafy / 🔢 Čísla (čísla + výklad). Generátor: 📊 Data (grafy, běhy, čísla) / ▶️ Start (spuštění nabíjení, palivo). Volba se pamatuje.

## 5.83 – 26. 10. 2026
- Detail Teploty: záložky 🌡️ Data a ❄️ Chladnutí. Detail Solární baterie: záložky 📊 Data (grafy) a ⏱ Teď a čísla (teď, dnes, včera, nejnižší stavy, výklad). Volba se pamatuje.

## 5.82 – 26. 10. 2026
- Detail EcoFlow: záložky 📊 Data a 🔋 Skutečná kapacita (pamatuje si poslední).

## 5.81 – 26. 10. 2026
- Malá River: když napájí 12V osvětlení (výstup > 2 W, nenabíjí se), upozornění při 20 % a 10 % (vysoká priorita) a 5 % (nejvyšší) s časem, kdy světla zhasnou; a „Malá River se vypnula“, když pod 3 % přestane dodávat. Znovu až po nabití nad 30 %.

## 5.80 – 26. 10. 2026
- Úbytek na kabelech: posuzuje se i odpor cesty regulátor → baterie → měnič (mΩ, od 5 A) – nezávisí na proudu, takže špatný spoj se pozná i v noci při malém odběru (dřív jen úbytek ≥ 0,35 V, který při malém proudu nenastane). Upozornění po 2 platných měřeních, když úbytek ≥ 0,35 V nebo odpor ≥ 20 mΩ. „Stálé slunce“ relativně: výkon panelů ± 10 % (aspoň ± 10 W). Denní odpor spojů od 5 A (dřív 8 A).

## 5.79 – 26. 10. 2026
- Úbytek na kabelech: počítají se jen měření, kde má rozdíl napětí regulátor − měnič smysl – bez slunce (panely < 5 W), nebo při stálém slunci (± 10 W proti předchozímu bodu a posun mezi měřeními ≤ 60 s). Když jdou mraky, napětí se mění z vteřiny na vteřinu a měření regulátoru a měniče nejsou ze stejné chvíle. Upozornění „Velký úbytek“ až po dvou platných měřeních po sobě (dřív hned po prvním, pak potvrzení / vyvrácení). Platí i pro denní odpor spojů.

## 5.78 – 26. 10. 2026
- Lišta problémů: „Flip má X % a nenabíjí se“ jen když by se nabíjet měl (pod spodní hranicí, výchozí 30 %) a nenabíjí, nebo by se vybil a zásuvka nabíjení nejde ovládat. Dřív se hlásilo pod 50 % – v rozporu s pravidly nabíjení (nad hranicí se šetří).

## 5.77 / Flip 1.9.11 – 26. 10. 2026
- Oprava Bluetooth: po chybě „Bluetooth sken selhal“ zůstávala v systému stará registrace skenu a každý další pokus končil chybou 1 (sken už běží), dokud se Bluetooth ručně nevypnulo. Teď se stará registrace vždy zruší.
- Denní restart Brány (nastavení brana_restart, výchozí 22:10): Bluetooth sken znovu, nová spojení se zásuvkami a prohledání sítě, znovu poslech probuzení – bez ukončení aplikace. Po prvním měření zpráva „✓ Brána úspěšně restartována“ (nízká priorita), nebo „⚠️ Brána po restartu nefunguje celá“ s výčtem (vysoká). Když se Flip do 25 min neozve, „🚨 Brána se po restartu neozvala“.

## 5.76 / Flip 1.9.10 – 26. 10. 2026
- Router: chyba čtení ukazuje, ve kterém kroku (1 klíč, 2 přihlášení, 3 stav baterie), na jaké adrese a jaký typ chyby; čekání na odpověď 20 s (dřív 8 s).

## 5.75 – 26. 10. 2026
- Kapacita River: počítadlo EcoFlow bms_bmsInfo.accuDsgEnergy je ve Wh – u vybíjení „z baterie X Wh → do chaty Y %“ a u River „měnič River: z baterie do chaty dojde Z %“ (počítá se od teď, body mají počítadlo od 5.73).

## 5.74 – 26. 10. 2026
- Skutečná kapacita: i nabíjení – kolik Wh River vzala ze zásuvky (vstup podle EcoFlow, generátor / síť) při nárůstu aspoň o 20 %, přepočet na 0 → 100 % a „zpátky dá X %“ (poměr toho, co dá do chaty, a co potřebuje na nabití). Tabulka nabíjení v rozbalení.

## 5.73 – 26. 10. 2026
- EcoFlow: hlídač ukládá počítadla baterie, která EcoFlow posílá (klíče s accu / soh / cycle – celkem nabito / vybito, stav, cykly) a do bodů počítadlo vybité energie („de“). Karta Skutečná kapacita: rozbalovací „počítadla baterie od EcoFlow“ a u vybíjení i kolik dala baterie podle EcoFlow – z toho půjde spočítat ztráty měniče River (jednotku a název počítadla ověříme z prvních dat).

## 5.72 – 26. 10. 2026
- Skutečná kapacita River: energie z počítadla zásuvky (hodinová historie Tapo) – přesná i přes díry v datech; vybíjení se nepřeruší dírou do 3 h (dřív 40 min → noc červené se rozpadla a nezapočítala). Kratší úseky stejného vybíjení se nahradí celým. Úseky přepočítány.
- Karta přehledně: u každé River „pojme asi X Wh“, spolehlivost (spolehlivé / zatím odhad), srovnání s novou River; tabulka vybíjení v rozbalení se zdrojem energie.

## 5.71 – 26. 10. 2026
- Kapacita River: výpočet padal (po bodu, kdy se River nabíjela, chyběl začátek úseku – TypeError), takže se karta nespočítala. Opraveno; případná chyba výpočtu se teď ukáže přímo v kartě.

## 5.70 – 26. 10. 2026
- Karta „Skutečná kapacita“ je vidět vždy – když chybí výpočet, napíše proč.

## 5.69 – 26. 10. 2026
- Detail EcoFlow: nová karta „Skutečná kapacita“ – pro každou River z vybíjení (pokles aspoň o 20 %, bez nabíjení) kolik opravdu dala (zásuvka Tapo na jejím výstupu, jinak výstup z EcoFlow) a přepočet na 100 % (Wh i % ze jmenovité kapacity). Tabulka posledních vybíjení a právě probíhající. Úseky se pamatují i déle než 14 dní.

## 5.68 – 26. 10. 2026
- River (velká): kromě „Vyměň River“ pod 15 % nově upozornění pod 10 % a pod 5 % (nejvyšší priorita, „brzy se vypne“) a „River se vypnula“, když River pod 5 % přestane dodávat. Dřív přišlo jen jedno upozornění při 15 % a pak nic.

## 5.67 – 26. 10. 2026
- Nové upozornění „🐢 Flip neposílá data přes GitHub“: když data z Flipu chodí přes 90 min jen záložní cestou (ntfy). Hlídač pak běží jen podle plánu GitHubu (v noci po 30–45 min) a v grafech jsou díry – „Brána neposílá data“ se přitom nespustí, protože data (opožděně) chodí.

## 5.66 – 25. 10. 2026
- Malá River: když dodává proud z 12V autozásuvky (osvětlení chaty), ukáže se „napájí 12 V (světla) · X W · vydrží ~HH:MM“ (podle výstupu z EcoFlow a %). Dřív „zapnutá · zásuvka (6) nečte“ – zásuvka (6) je na AC výstupu a 12 V nevidí; hranice „dodává“ byla 20 W.

## 5.65 / Flip 1.9.9 – 25. 10. 2026
- Router: když se baterie routeru jednou nepřečte (přihlášení v aplikaci tpMiFi, router zaneprázdněný), Brána 60 min použije poslední úspěšné přečtení (pokud bylo ≥ 50 %) a nezapíná hned nabíjení „pro jistotu“. Dřív stačil jeden nepovedený pokus a zásuvka (5) se zapnula.

## 5.64 – 25. 10. 2026
- Nabití #: klidové napětí (≥ 2 h bez proudu) se převádí obecnou tabulkou AGM, ne naučeným převodem (ten bere „plnou“ z napětí na začátku noci pod odběrem – 12,57 V – a klidové 12,40 V pak dělal 77 % místo ~55 %). # tak odpovídá napětí.

## 5.63 – 25. 10. 2026
- Nabití #: klid pro srovnání aspoň 2 h (po nabíjení drží baterie hodiny vyšší napětí a # vycházelo moc vysoko). Detail Solární baterie: řádek „Jak se # spočítalo“ – kdy byla baterie v klidu, jaké napětí, kolik % to podle převodu je, kolik Ah od té doby, a převod (plná / prázdná v klidu pro tvou baterii).

## 5.62 – 25. 10. 2026
- Nabití #: když 3 dny nebylo plné nabití (Float – v zimě běžné), bralo se jako „100 #“ nejlepší stav za 2 dny → # vycházelo moc vysoko (43 # při 11,75 V). Teď se # srovná podle klidového napětí: poslední chvíle, kdy baterie byla aspoň 60 min bez slunce a s proudem do ±0,8 A (typicky chata na River nebo noc bez odběru), nejvýš 4 dny zpět; od ní se počítají ampérhodiny. Na webu „srovnáno podle klidového napětí …“.

## 5.61 – 25. 10. 2026
- Dlaždice „Flip (brána) a Wi‑Fi“: přepínač 📱 Flip / 📶 Wi‑Fi přímo na dlaždici (s % obou). Wi‑Fi ukazuje baterii routeru, nabíjení, zásuvku (5) a data dnes. Volba je společná s detailem.

## 5.60 – 25. 10. 2026
- Detail Flipu: místo matoucího „Při poklesu pod 30 % dobít na 80 % – vydrží do 9:41“ (počítané, jako by klesl teď) nově „Pod 30 % klesne ~HH:MM → pak se dobije na ~X %, aby vydržel do …“, nebo „Bez nabíjení vydrží nad 30 % až do …“.

## 5.59 – 25. 10. 2026
- Flip a router se odpoledne (3 h až 1 h před západem) nabíjí do plna (Flip 80 %, router 90 %) přímo z panelů, když panely pokryjí chatu i nabíječku (po ztrátách měniče). Energie uložená v telefonu / routeru přeskočí ztrátu nabití a vybití solární baterie (~15–20 %) – v noci ji stejně spotřebují. Když panely nestíhají, nenabíjí se (šlo by to ze solární baterie). Detail Flipu: řádek „Odpoledne z panelů do plna“.

## 5.58 / Flip 1.9.8 – 25. 10. 2026
Revize celého řízení nabíjení Flipu a routeru (cíl: šetřit solární baterii i River, nikdy neohrozit funkci):
- „Slunce navíc“ (Flip do 80 %, router do 90 %) jen když regulátor panely škrtí: solární baterie plná (Float) nebo ji drží na nabíjecím napětí (Boost / absorpce, s teplotní kompenzací), a čistý výkon do baterie není záporný. Dřív stačilo „panely − odběr ≥ 15 W“ – jenže ve fázi Bulk jde každý watt navíc do solární baterie, takže nabíjení Flipu / routeru jí bralo. Stejná podmínka jako automatické nabíjení River.
- Ztráty měniče a jeho vlastní spotřeba se počítají (odběr / 0,88 + 6 W).
- Flip: bez povolení od hlídače se už nepředpokládá „smí nabíjet“ (výchozí ne).
- Router: když zásuvka nepřijme pojistku, Brána ji nezkouší vypínat každých 10 min (přepínala by se), znovu až za 6 h.
- Detail Flipu: řádek „Slunce navíc ano / ne“ s důvodem (Float / Boost a napětí, od kdy regulátor škrtí); u Flipu i chyba pojistky; vysvětlení přepsané.

## 5.57 / Flip 1.9.7 – 25. 10. 2026
- Pojistka zásuvek Flipu (9) a routeru (5) se dokud Brána běží každých 30 min obnovuje („zapnout za 3 h / 2 h“ znovu od začátku). Dřív po 3 h zásuvku zapnula, i když Brána běžela, a Flip se nad 80 % zbytečně nabíjel, než ho Brána při dalším měření vypnula.

## 5.56 / Flip 1.9.6 – 25. 10. 2026
- Flip: spodní hranice nabíjení 30 % (dřív pevně 20 %) – nastavitelná (flip_min_pct), posílá ji hlídač, takže příště bez nové verze Flipu. Větší rezerva pro výpadek proudu v chatě.
- Router: z přebytku slunce se nabíjí jen do 90 % (nabíjení 98 → 100 % nemá smysl). V detailu u „přebytek ze slunce“ i aktuální výkon panelů a odběr chaty.

## 5.55 – 25. 10. 2026
- Nabíjení Flipu: do 80 % jen ze skutečného přebytku slunce (panely − odběr ≥ 15 W, nebo Float). Dřív stačil Boost a na River se nabíjel kdykoli → telefon byl pořád skoro plný i když chatě chyběl proud. Jinak (i na River) jen pod 20 % a jen na tolik, aby vydržel do slunce (Flip 1.9.2+).

## 5.54 – 25. 10. 2026
- Teploměr, který Flip zrovna neslyší, ukazuje poslední známou teplotu a vlhkost šedě s časem („před 2 h“) místo „Flip ho neslyší“ (nejvýš 7 dní stará). Lednice a mráz dál hlídají jen čerstvé hodnoty.
- Router: „přebytek ze slunce“ jen při skutečném přebytku (panely − odběr ≥ 20 W). Dřív stačil Boost regulátoru a router se nabíjel, i když se solární baterie vybíjela.

## 5.53 / Flip 1.9.5 – 25. 10. 2026
- Router se nevypínal („zásuvka nepřijala pojistku“): Tapo přijme „zapnout za …“ jen u vypnuté zásuvky. Teď Brána zásuvku vypne, hned nastaví odpočet „za 2 h zapnout“; když ho zásuvka nepřijme, okamžitě ji zase zapne. Když už odpočet v zásuvce je, upraví ho (edit_countdown_rule). Stejně pro pojistku nabíjení Flipu. Chyba zásuvky je vidět v detailu Wi‑Fi.

## 5.52 – 25. 10. 2026
- Detail „Flip (brána) a Wi‑Fi“ rozdělen na záložky 📱 Flip a 📶 Wi‑Fi a data (pamatuje si poslední).
- Wi‑Fi: nový graf „Data po hodinách – router“ (48 h) – kdy se data přenáší; hlídač ukládá přírůstky dat do bodů (nr router, np Flip). Čítače, které router hlásí (celkem od vynulování, dnes…), přehledně v MB/GB.

## 5.51 – 25. 10. 2026
- Chladnutí: prostřední číslo je rovnou pro dnešní rozdíl teplot – „kdyby se teď netopilo −X °C/h (rozdíl 14 °C)“. „Na 10 °C rozdílu“ jen v řádku „Jak chata drží teplo“. Dokud se model nenaučí z úseků, hrubý odhad přímo z nocí bez topení (pokles/h ÷ rozdíl uvnitř − venku).

## 5.50 – 25. 10. 2026
- Chladnutí: „minulá noc“ se počítá přímo z naměřených teplot v okně noci (0–7 h) – číslo je hned, i když se z noci model nenaučí (označí „topilo se“, když teplota v noci stoupla). Když se model zatím z žádné noci nenaučil, rozbalovací „Proč se zatím neučí“ ukáže důvody. Úseky přepočítány.

## 5.49 – 25. 10. 2026
- Chladnutí – přehledněji: nahoře 3 velká čísla (minulá noc °C/h · ztráta na 10 °C rozdílu · teď uvnitř / venku), tabulka nocí sbalená.
- Nový graf „Noc: Pokoj a venku“ (20:00–8:00): skutečná teplota v pokoji, předpověď čárkovaně (od 0:00 z naměřené teploty, u probíhající noci od teď), venkovní teplota, vybarvený rozdíl teplot, šedě noc bez topení; přepínání nocí za poslední týden. Hlídač drží venkovní teplotu za 8 dní.

## 5.48 – 25. 10. 2026
- Grafy: na mobilu (prst) se bublina s hodnotami ukazuje nad grafem u prstu, ne pod prstem.
- Venkovní teplota: graf byl prázdný – body po hodině se kreslily jako přerušená čára (mezera > 40 min); opraveno.
- EcoFlow: River, u které EcoFlow neposílá %, nemá prázdný graf, jen větu „Nemáme – EcoFlow neposílá“.
- Chladnutí: v kartě „Noc … klesala X °C za hodinu (z → na, venku)“ a v tabulce sloupec °C/h (skutečný průměr noci). Rychlost chladnutí chaty („na 10 °C“) se bere z posledních 3 h noci – na začátku ještě hřejí kamna a výsledek vycházel moc malý. Úseky přepočítány.

## 5.47 / Flip 1.9.4 – 25. 10. 2026
- Flip 1.9.3 nešel přeložit (RouterM7000: proměnná „k“ dvakrát) – opraveno.

## 5.46 – 25. 10. 2026
- Chladnutí: učí se jen z noci 0:00–7:00 (nastavitelné) – přes den se topí udržovacím topením a výsledek by zkreslilo; dosavadní úseky přepočítány.
- Srozumitelné číslo hned (i před 5 nocemi, označené „zatím z N nocí“): „chata ztrácí X °C za hodinu na každých 10 °C rozdílu proti venku“, „kdyby se teď netopilo, klesala by ~Y °C/h“, „právě teď chladne Z °C/h“; tabulka nocí po °C/h na 10 °C.
- Venkovní teplota: druhý pokus jiným formátem, při chybě znovu za 10 min; prázdný graf ukáže důvod.
- EcoFlow: prázdný graf „kolik má v baterii“ vysvětlí, že EcoFlow u River neposílá % (případně je offline).

## 5.45 – 25. 10. 2026
- Výdrž River („vydrží do“, hodinky, upozornění „do rána nevydrží“): podle skutečného úbytku % od chvíle, kdy River chatu napájí (nejvýš 12 h, aspoň 1,5 h a 3 %). Dřív podle výkonu v jednotlivých měřeních – ten nezachytil ztráty ani celý odběr (River s 24 % po 10 h „vydrží do 21:04“). Detail EcoFlow ukazuje „výdrž podle úbytku od … (−X %/h)“.

## 5.44 / Flip 1.9.3 – 25. 10. 2026
- Data internetu: Flip čte z routeru M7000 přenesená data (wan.totalStatistics a další čítače, počet připojených zařízení) a měří, kolik dat přenesl celý telefon přes Wi‑Fi a z toho aplikace Brána. Hlídač počítá přírůstky po dnech (days.net = rt / ph / app).
- Detail „Flip (brána) a Wi‑Fi“: karta „Data internetu – dnes“ (router, z toho Flip, z toho Brána, ostatní = kamery a jiná zařízení) a graf dat za den (14 dní). Rozbalovací „Co router posílá“ pro kontrolu názvů čítačů.

## 5.43 – 25. 10. 2026
- Upozornění s radou pro chatu na soláru se nepošlou, když chata jede z River (nová kontrola cabin_on_river, s pamětí 30 min):
  - „Solární baterie pod 50 # / 30 # – omez odběr nebo přepni na River“ – počká, až chata zase pojede ze soláru;
  - „⚠️ Solární baterie slábne – šetři spotřebu“ – stejně;
  - „🛑 Odpoj spotřebiče“ / „Měnič se vypíná“ – místo toho „Solární baterie pod X V, i když chata jede z River“ (něco ji vybíjí);
  - noční „sniž odběr do …“ / „solár do rána nevydrží – přepni na River“.
- Ostatní odběr (světla, kamery, wifi): noci na River dávaly 0 W (měnič nedodává) → falešné „šlo míň proudu“ a nižší běžný odběr v dalších výpočtech. Teď jen z doby, kdy měnič dodává; posledních 14 dní přepočítáno.

## 5.42 – 25. 10. 2026
- Detail Flipu: graf „Baterie routeru (Wi‑Fi)“ za 48 h, šedé pozadí = zásuvka routeru zapnutá (s Flipem 1.9), dřív = router hlásí nabíjení; čáry 40 % a 80 %. Hlídač ukládá do bodů rbc (router se nabíjí) a rcon (zásuvka routeru zapnutá).
- Karta přejmenována na „Flip (brána) a Wi‑Fi“.

## 5.41 / Flip 1.9.2 – 25. 10. 2026
- Nabíjení Flipu v noci na soláru: po poklesu pod 20 % se dobije jen na cíl, aby vydržel do doby, kdy panely mají přebytek (východ + 3 h, typická rychlost vybíjení za 24 h, rezerva 5 %, 25–80 %). Dřív zásuvka vypnula hned nad 20 % a celou noc se přepínala kolem 20 %. Bez spojení s hlídačem dobije na 40 %.
- Detail Flipu: řádek „Při poklesu pod 20 % – dobít jen na X %“.

## 5.40 / Flip 1.9.1 – 25. 10. 2026
- Nabíjení routeru: chata na River už není důvod nabíjet (proud z River zadarmo není, River musí vydržet noc). Navíc nabíjí jen z přebytku ze slunce, a to jen do 100 %. Hlídač posílá v povolení -fc nový příznak „rfree“.

## 5.39 – 25. 10. 2026
- Chata na River (podle EcoFlow): odběr a výdrž River se počítají jen od chvíle, kdy River chatu napájí (nejvýš 3 h). Dřív se průměrovaly celé 3 h včetně doby před přepnutím ze soláru → hodinky ukazovaly „🏠 4 W“ místo skutečných ~19 W a výdrž „vydrží do“ vycházela moc optimisticky. Hodinky teď v 🏠 ukazují aktuální odběr z River.

## 5.38 – 25. 10. 2026
- Baterie teploměrů: hlídač si pamatuje poslední známou hodnotu (Xiaomi ji vysílá jen občas) a ukazuje ji pořád; po 3 dnech bez nové hodnoty šedě v závorce. V detailu Teploty „(změřeno …)“.

## 5.37 – 25. 10. 2026
- Chladnutí: výpadek teploměru do 70 min úsek chladnutí nepřeruší (dřív 40 min); větrání se pozná podle rychlosti poklesu od chvíle, kdy se předchozí hodnota poprvé objevila (opakovaná stará hodnota z mlčícího teploměru už nevypadá jako větrání), hranice = 2× nejrychlejší běžné chladnutí.

## 5.36 – 24. 10. 2026
- Chladnutí pokoje (nový modul chladnuti.py): hlídač z teplot pokoje po dotopení a venkovní teploty (Open-Meteo, Praha-Hrdlořezy) učí rychlost chladnutí chaty k (Newtonův zákon). Prvních 60 min po vrcholu se vynechá (kamna hřejí), větrání (prudký pokles) a hodina po něm taky.
- Od 5 večerů předpověď: „ráno v 7:00 bude ~X °C“ a „aby bylo 21 °C, musí být při dotopení ~Z °C“. Zatím jen v detailu Teploty, žádná upozornění.
- Nastavení chladnuti_teplomer (Pokoj), chladnuti_rano (7:00), chladnuti_cil_C (21), venku_sirka / venku_delka.

## 5.35 – 24. 10. 2026
- Nastavení: u každé položky otazník ⓘ – po klepnutí se rozbalí, co nastavení dělá, co řídí a co znamená změna.
- Sekce „Zásuvky (konec IP adresy)“ přejmenována na „Zásuvky, lednice, teploměry a Flip“ (zásuvky se zadávají číslem).

## 5.34 / Flip 1.9.0 – 24. 10. 2026
- Nabíjení routeru M7000 zásuvkou (5): pod 40 % nabíjí, od 80 % zásuvku vypne a router jede z baterie, mezi tím nechá jak je. Chata na River nebo přebytek ze slunce → nabíjí. Baterii nejde přečíst (nebo údaj starší než 25 min) → nabíjí.
- Pojistka: před vypnutím se v zásuvce nastaví odpočet „za 2 h zapnout“; když ho zásuvka nepřijme, zásuvku nevypne.
- Upozornění „Router na chatě má jen X %“ pod 25 % (znovu až po nabití nad 35 %).
- Nastavení zasuvka_router (5) a router_nabijeni_rizeni; web: řádek „Nabíjení routeru“ v detailu Flipu, v dlaždici „zásuvka zapnutá / z baterie“.

## 5.33 – 24. 10. 2026
- Flip (dlaždice i detail): řádek „Router M7000“ je vidět vždy – buď % baterie routeru, nebo proč se nečte (chybí heslo v Bráně, stará verze Flipu, chyba přihlášení).

## 5.32 – 24. 10. 2026
- Dlaždice Lednice: když je teplo jen podle teploměru (kompresor v pořádku), je v červeném řádku „v lednici 8,1 °C – nad 8 °C“ a „cykluje normálně“ v řádku kompresor (dřív červeně „cykluje normálně“).

## 5.31 – 24. 10. 2026 · Flip 1.8.0
- Flip 1.8.0: baterie routeru M7000 – přihlášení přepsané na šifrovaný protokol, který router opravdu používá (AES-128-CBC + RSA podpis, jako jeho webová stránka; postup podle projektů tplink-battery-monitor a mimif-battery). Dřív „router nevrátil nonce“. % baterie je v jeho údaji „voltage“ (0–100), nabíjení „charging“. Po přečtení se odhlásí (router dovolí jen jedno přihlášení správce) a čte nejvýš 1× za 9 min.

## 5.30 – 24. 10. 2026
- Naléhavé „TEĎ přepni chatu na River“ (od 22:00) má tlačítka **Přepínám / Za 30 min / Za 1 h** – odložení ztiší upozornění do zvoleného času, pak se ozve znovu (když chata pořád jede ze soláru a baterie do rána nevydrží); další noc zase od 22:00. Připomenutí s každým během hlídače (~10 min) místo naplánovaného za 5 min.

## 5.29 – 24. 10. 2026
- Oprava: web 5.26–5.28 zůstal prázdný (chyba při načtení – adresa souboru paliva se skládala dřív, než byla známá adresa repozitáře).

## 5.28 – 24. 10. 2026
- Nabíjení z generátoru: River na 99–100 %, která přestala brát, je hotová hned (dřív čekání 2 min). Když jsou všechny River plné a nic se nenabíjí, nabíjení končí hned a přijde „Generátor běží naprázdno – vypni ho“ (dřív až po 10 min).
- Palivo: zapsána lahev PB od 23. 10. 21:00, cena 460 Kč (odhad – upřesnit). U aktuální lahve / tankování odkaz „upravit cenu“.

## 5.27 – 24. 10. 2026
- Nabíjení z generátoru: River dostane klidových 200 W až když opravdu přestane brát (plná – 2 min nic), ne už při 99 % – poslední procento se tím zdržovalo.

## 5.26 – 24. 10. 2026
- Palivo a cena (detail Generátor): tlačítka „+ nová lahev“ (PB 10 kg) a „+ natankováno“ (benzín) – cena, u benzínu litry, plná / částečně. Hlídač měří energii generátoru podle paliva (výkon generátoru během nabíjení) → kWh na aktuální lahev, kolik zbývá (podle průměru), kWh na lahev a cena za 1 kWh (průměr jen z plných, už spotřebovaných lahví; částečná = odhad z průměru), cena každého nabíjení. Záznamy v palivo.txt.

## 5.25 – 24. 10. 2026
- Oprava: tlačítko Benzín / Plyn se občas „ztratilo“ – spouštělo hlídače na GitHubu, a když mezitím přišel běh z Flipu, GitHub čekající běh s povelem zahodil (čekat smí jen jeden). Teď web povel zapíše i do nastavení (gen_povel = start:lpg:čas) a převezme ho kterýkoli další běh hlídače.

## 5.24 – 24. 10. 2026
- Postup nabíjení z generátoru doplněn: nechat generátor 1–2 min zahřát a pak v aplikaci Tapo ručně zapnout zásuvku (7) (v Tapo „Stav po obnovení napájení: Vypnuto“).

## 5.23 – 24. 10. 2026
- Nabíjení z generátoru: krátký postup přímo nad tlačítky (zmáčkni palivo → nastartuj → za 30 s nastaví → konec vypnutím generátoru) a celý postup v Návodu (sekce „⛽ Nabíjení z generátoru – postup“).

## 5.22 – 24. 10. 2026
- Spotřeba proti obvyklé: dlaždice Chata celkem – „obvykle do teď 0,26 kWh · +15 %“ (medián posledních 7 dní do stejné denní doby), „obvykle za den“, „minulá noc 0,35 kWh · obvykle 0,30 (+17 %)“ (18–6 h). Oranžová, když je dnes o 50 % a 0,15 kWh víc než obvykle; pak jedno upozornění za den „Chata dnes bere víc než obvykle – nezůstalo něco zapnuté?“. Večerní souhrn má řádek „🏠 Chata dnes … obvykle … · minulá noc …“.
- Graf „Výroba a spotřeba po dnech“: čárkovaná čára „potřeba ~X kWh“ = obvyklá spotřeba (medián 14 dní) + ztráty nabíjení (÷ 0,85) – kolik musí solár vyrobit, aby baterie stačila.
- Detail Chata celkem: nový graf „Spotřeba chaty po dnech“ s čárkovanou obvyklou spotřebou (klouzavý medián 14 dní – velké výkyvy se neprojeví), v bublině odchylka v %.

## 5.21 – 24. 10. 2026
- Suchý vzduch: hranice 40 % (dřív 35 %) – upozornění s rezervou, než vzduch opravdu vyschne. Znovu až po návratu nad 45 %.

## 5.20 – 24. 10. 2026
- Dlaždice Teploty jako tabulka: jméno | °C | 💧 vlhkost | 🔋 baterie teploměru – sloupce zarovnané pod sebou.
- Suchý vzduch: v obytných místnostech (Pokoj, Loznice, Kuchyne – Nastavení) pod 35 % vlhkosti dvě měření po sobě → „💧 Suchý vzduch – Pokoj 28 %: dej na kamna hrnec s vodou, ať se odpařuje“ (nejvýš 1× za 12 h, znovu až po návratu nad 40 %). Na dlaždici vlhkost oranžově.

## 5.19 – 24. 10. 2026 · Flip 1.7.9
- Změna času (25. 10., 3:00 → 2:00): grafy a součty jdou podle skutečného času (časová razítka), den změny má prostě 25 h. Opraveno, co s tím počítalo špatně: hodinová historie zásuvek (Flip 1.7.9 bere den od půlnoci do půlnoci – 23 / 25 hodin, dřív vždy 24 → poslední hodina dne chyběla) a doplňování běhů generátoru z ní (hodiny podle skutečně uplynulého času – jinak posun o hodinu).

## 5.18 – 24. 10. 2026 · Flip 1.7.8
- Oprava: řízení nabíjení Flipu se nikdy nerozběhlo („Zásuvka nabíječky: čeká na první měření“). Flip zjišťoval zapnuto / vypnuto jen u zásuvek bez měření (P100), zásuvka (9) měří (P110) → Flip ji bral jako „nejde přečíst“ a nic nepřepínal. Flip 1.7.8 čte stav u všech zásuvek a když řízení nejde, pošle proč (web ukáže důvod).

## 5.17 – 24. 10. 2026
- Nabíjení Flipu ze soláru podle přebytku: když panely dávají aspoň o 15 W víc, než chata bere (nebo regulátor je ve Float / Boost), Flip se nabíjí – přes den co nejvíc, ať se nemusí nabíjet v noci z baterie / River. Důvod v kartě Flip („přebytek ze slunce 34 W“ / „čeká na přebytek“).

## 5.16 – 24. 10. 2026
- Výdrž Flipu podle typického vybíjení za posledních 24 h (všechny úseky bez nabíjení, aspoň 3 h dat), ne jen podle posledního úseku – krátké intenzivní používání (zkoušení vzdálené plochy) dávalo „48 % – vydrží do 21:40“.

## 5.15 – 24. 10. 2026
- Hlavní stránka přeskládaná do rozbalovacích sekcí: **Teď** (Solární baterie, EcoFlow – vždy rozbalené), **Chata** (Teploty, Lednice, Flip, Spotřebiče – dřív schované ve Spotřebě), **Energie dnes** (Výroba + Spotřeba pohromadě), **Výhled**, **Uplynulé**, **Dlouhodobě**. Sekce s červeným nebo oranžovým příznakem se rozbalí sama, jinak zůstane, jak ji naposledy necháš (pamatuje prohlížeč). Sbalená sekce má v záhlaví krátký souhrn (oranžové / červené dlaždice první). Známá výměna baterie sekci Dlouhodobě nerozbaluje.

## 5.14 – 24. 10. 2026
- Teploty: „Baterie (baterie)“ / „Lednice (lednice)“ – role v závorce jen když ji jméno teploměru samo neříká.

## 5.13 – 24. 10. 2026
- Hlídání teploměrů: seznam v Nastavení („Koupelna, Pokoj, Loznice, Kuchyne, Baterie, Lednice“). Když některý 60 min nepošle hodnotu, přijde „🌡️ Teploměr … nehlásí“ i s důvodem (Flip ho neslyší / slyší, ale nejde přečíst – s Flipem 1.7.7), po návratu „zase hlásí“. Baterie teploměru: upozornění při 10 % a 5 % (znovu až po výměně), na dlaždici 🔋 % u každého. Dlaždice Teploty ukazuje i chybějící teploměry ze seznamu a je oranžová, když některý chybí nebo má slabou baterii.

## 5.12 – 24. 10. 2026
- Detail Teploty: zpět i teploměry, které v posledním měření chyběly (koupelna zmizela – 5.10 ukazoval jen ty z posledního měření). Jména se slučují podle očištěného jména, takže „,Název“ a „Název“ jsou jeden graf.

## 5.11 – 24. 10. 2026 · Flip 1.7.7
- Teploměry – proč některé nemají data: Flip 1.7.7 posílá i teploměry bez hodnot a u každého kolik jeho zpráv zachytil a kolik přečetl. Web: „Flip ho neslyší – mimo dosah“ / „slyší, ale nejde přečíst – zkontroluj klíč a MAC“.

## 5.10 – 24. 10. 2026
- Teploměry: jméno bez čárek / středníků na začátku a konci („, ,Lednice“ → „Lednice“). Detail Teploty jen s teploměry, které Flip posílá teď – starší jména po přejmenování zmizí, jejich historie se přičte k očištěnému jménu.

## 5.09 – 24. 10. 2026
- Dlaždice Teploty otevírala detail „Chata celkem“. Teď vlastní detail Teploty: graf teploty každého teploměru (48 h, u lednice hranice upozornění, u baterie 0 °C), teď (teplota, vlhkost, baterie teploměru, stáří) a výklad.

## 5.08 – 24. 10. 2026 · Flip 1.7.6
- Flip 1.7.6: pole „Teploměry Xiaomi“ víceřádkové (Enter = další teploměr) – dřív jednořádkové, víc teploměrů nešlo zadat. Teploměry jde oddělit i středníkem.

## 5.07 – 24. 10. 2026
- Detail EcoFlow přeskládán (přehled River): nahoře „Chatu napájí ŽLUTÁ · 45 % · ~60 W – vydrží do ~03:40“ (velkým písmem) + vydrží do rána / co udělat; pod tím každá River s % a co dělá, generátor jedním řádkem s odkazem. Pak grafy (co se dělo, kolik má každá River v baterii, z River do chaty), nově po dnech „Kolik hodin která River napájela chatu“ a „Kolik která River dodala“ (střídání River přes zimu), čísla (kWh a hodiny), EcoFlow – připojení sbalené, výklad. Samostatné grafy výstupu každé River zrušeny (nahradily je sloupce po dnech).
- Detail Generátor (vše kolem nabíjení): tlačítka a běžící nabíjení → výkon generátoru → co se nabilo do které River (kWh/den) → dodal po dnech → běhy → čísla (dnes, 7 dní, běhy, palivo a motohodiny z generátoru) → výklad.
- Hlídač si po dnech ukládá, kolik hodin která River napájela chatu (a kolik jen spotřebič).

## 5.06 – 24. 10. 2026
- Generátor i bez zásuvky (7): během nabíjení si hlídač každých 30 s ukládá výkon generátoru a kolik berou River (z EcoFlow) a počítá denní součet (kWh). Graf „Výkon generátoru“ a „Dodal po dnech“ i dlaždice Generátor to používají, když zásuvka (7) data nemá (např. včera, když se ztrácela data z Flipu). Dlaždice Generátor: „→ River dnes nic“ místo matoucího „až z EcoFlow“.

## 5.05 – 24. 10. 2026
- Dlaždice EcoFlow: % nabití vybrané River velkým písmem (hlavní údaj), výkon zásuvky na jejím výstupu do řádku pod tím. Generátor dál ve W.

## 5.04 – 24. 10. 2026
- Hodinky (a dlaždice Noc / River) „% až z EcoFlow“, i když EcoFlow % posílá: kterou River chata jede, se poznalo jen ze zásuvky na jejím výstupu a % se k ní nedoplnilo. Teď se zásuvka spáruje s River z EcoFlow (Nastavení „Spárování River s EcoFlow“, jinak podle prvních 3 písmen jména bez diakritiky) a doplní se %, výdrž a „vydrží do ~HH:MM ✓/✗“ – výdrž podle skutečného odběru ze zásuvky.

## 5.03 – 23. 10. 2026
- Upozornění „(1) 220 měnič není vidět“ i když chata jede z River: měnič hlásil „běží“, ale zásuvka (1) je při chatě na River odpojená přepínačem. Teď se zásuvka měniče nehlídá, když některá zásuvka na výstupu River bere proud (chata na River).

## 5.02 – 23. 10. 2026
- Upozornění „Flip se nenabíjí“ nesmyslně ve 22:34 při 82 %: Flip nabíjení řídí hlídač zásuvkou (9) a nad 80 % ho schválně nenabíjí. Teď se upozorňuje jen když řízení nejde (zásuvka (9) není vidět, řízení vypnuté) nebo Flip i tak klesne pod 18 %. Ranní „Než odjedeš“ jen 2 h od času ranní kontroly, ne kdykoli později během dne.

## 5.01 – 23. 10. 2026
- Generátor na dlaždicích a v detailu: když nabíjí, údaje z EcoFlow (nezávisle na Flipu) – výkon, od kdy a na jaké palivo, kolik bere která River (W a %), celkem do River, kolik dodal za toto nabíjení (kWh, součet příjmů River × čas) a kdy vypnout. Detail Generátor: karta nabíjení nahoře.

## 5.00 – 23. 10. 2026
- Graf nabití River srozumitelněji: „Žlutá – kolik má v baterii“, popis „% nabití, jak ho ukazuje displej River a aplikace EcoFlow · 100 % = plná“.

## 4.99 – 23. 10. 2026
- Graf „Nabití River“: pro každou River zvlášť (dřív jen první dvě podle pořadí – žlutá chyběla). Body si pamatují konec SN, takže změna pořadí River nic nepřehodí.
- Graf zásuvky generátoru během nabíjení 21:00–21:40 prázdný: data z Flipu se v té době ztrácela (opraveno ve 4.98), nic dalšího.

## 4.98 – 23. 10. 2026
- Oprava „Flip se neozval 1 h“ během nabíjení z generátoru: hlídač na konci každého běhu spouštěl další běh sám a ten nahradil čekající běh s daty z Flipu (GitHub nechá čekat jen jeden) – data z Flipu se tak ztrácela. Teď se další běh spustí jen když žádný nečeká; čekající běh (z Flipu) smyčku převezme.

## 4.97 – 23. 10. 2026
- Nabíjení z generátoru: „nastavit a nechat“. Výkony se nastaví 30 s po začátku nabíjení a dál se mění jen při změně – River přibyla, River odešla (plná / odpojená, její výkon dostanou ostatní), nové palivo / rezerva, nový start. Průběžné dorovnávání (4.94–4.96) zrušeno – River bere přesně nastavený výkon, korekce zbytečně cukaly a generátor na plný výkon s rezervou 0 W jednou vypadl. Rezerva zpět na 100 W. Když se nabíjení úplně zastaví (generátor vypadl, došlo palivo), dostanou všechny River hned klidový výkon – nový start je nepřetíží.

## 4.96 – 23. 10. 2026
- Nabíjení z generátoru: když se uvolní výkon (jiná River doběhla nebo vypadla) a nastavené výkony jsou v součtu o víc než 150 W pod tím, co generátor dá, přidá se hned – ne až po 5 min.

## 4.95 – 23. 10. 2026
- Nabíjení z generátoru – méně korekcí: výkon River se mění nejdřív 5 min po poslední změně (od 90 % nabití po 1 min) a jen o ≥ 50 W. Hned jen snížení, kdyby součet přetížil generátor. Rezerva generátoru 0 W (Petr: celý jmenovitý výkon, špička je o 100 W výš).

## 4.94 – 23. 10. 2026
- Nabíjení z generátoru – oprava kolísání: River po změně výkonu chvíli „nabíhá“ (příjem na chvíli ~0) a hlídač ji vyřadil z výpočtu → druhá dostala všechno, pak zase naopak (jedna naplno, druhá 150 W, i když měly obě 7–8 %). Teď River vypadne z výpočtu jen když je plná (≥ 99 %), offline, nebo nebere nic aspoň 2 min. Výkon River se mění nejdřív 60 s po poslední změně a jen o ≥ 50 W (snížení hned). Max. výkon hlášený generátorem se bere jen v rozsahu 1400–2500 W.

## 4.93 – 23. 10. 2026
- Tlačítka ⛽ Benzín / 🔥 Plyn vždy spustí nabíjení znovu na daném palivu (i během nabíjení – např. když dojde benzín a nastartuješ na plyn): River hned dostanou klidové výkony, 30 s po začátku nabíjení vypočítané podle nového paliva. Zelené = palivo, na kterém právě nabíjí.

## 4.92 – 23. 10. 2026
- Palivo jako přepínač: dvě tlačítka ⛽ Benzín / 🔥 Plyn, zelené a ✓ je vždy jen jedno. Neběží: zmáčknutí = spustit nabíjení na tom palivu. Běží: druhé tlačítko přepne palivo. Pod nimi ⏹ Ukončit.

## 4.91 – 23. 10. 2026
- Nabíjení z generátoru: palivo rovnou tlačítkem – „⛽ Spustit – benzín“ / „🔥 Spustit – plyn“ (zapíše palivo do nastavení a spustí). Během nabíjení „Přepnout na plyn / benzín“ (platí do 30 s) a „⏹ Ukončit“.

## 4.90 – 23. 10. 2026
- Nabíjení z generátoru: max. výkon i podle generátoru – generátor přes aplikaci EcoFlow hlásí pd.oilMaxOutPower (nejspíš max podle zvoleného paliva). Bere se menší z nastavení a hlášení generátoru, takže při zapomenutém přepnutí na plyn se nepřetíží (pokud údaj opravdu odpovídá palivu – ověří se při prvním běhu, pak půjde ruční přepínání zrušit). Karta ukazuje „generátor hlásí max … W“.

## 4.89 – 23. 10. 2026
- Nabíjení z generátoru: když generátoru dojde palivo (nabíjení se zastaví), River hned dostanou klidové výkony a po novém startu se zase 30 s čeká, než hlídač nastaví vypočítané. Změna paliva v Nastavení (benzín → plyn) platí i během běžícího nabíjení (hlídač si nastavení načítá každých 30 s).

## 4.88 – 23. 10. 2026
- Nabíjení z generátoru řídí i malou River (přes přihlášení aplikace EcoFlow, MQTT „acChgCfg“, 100–360 W): dostane podíl podle toho, kolik jí chybí, aby skončila se všemi zároveň; mimo nabíjení 100 W (Nastavení → Generátor → Klidový výkon malé River). Velké dál přes vývojářské rozhraní.
- Hlídač čte skutečně nastavený nabíjecí výkon z River (mppt.cfgChgWatts, přes aplikaci) – když ho někdo změní v aplikaci EcoFlow, mimo nabíjení ho vrátí na klidový.

## 4.87 – 23. 10. 2026
- Nabíjení z generátoru – tlačítko a rychlé řízení: v detailu EcoFlow (nahoře) a Generátor tlačítko „⛽ Spustit nabíjení z generátoru“ / „⏹ Ukončit“. Po spuštění hlídač běží ve smyčce: každých 30 s čte EcoFlow přes aplikaci (živě) a přenastavuje výkony, po ~3 min spustí další běh sám (bez čekání na Flip), dokud nabíjení neskončí.
- Mimo nabíjení mají velké River 200 W (dřív 650 W), takže start generátoru nic nepřetíží. 30 s po začátku nabíjení vypočítané výkony (max podle paliva − rezerva − malá River, rozdělené podle toho, kolik které chybí, 200–940 W). Jakmile se některá River přestane nabíjet (plná / odpojená), hned zpět na 200 W – při dalším startu je vše nachystané. Libovolný počet River (1–3).
- Malá River se počítá z jejího vlastního příjmu (přes aplikaci EcoFlow); výkon generátoru ze zásuvky (7), nebo z generátoru přes aplikaci.
- Konec: tlačítko, nebo 10 min nic nenabíjí (po tlačítku bez nabíjení 30 min) → všem 200 W; když generátor dál dodává, „Generátor běží naprázdno – vypni ho“. Bez tlačítka se nabíjení pozná samo (pomaleji, podle měření Flipu).

## 4.86 – 23. 10. 2026
- Nabíjení River ze soláru se zase samo zapne: místo vypnutí v nastavení (4.85) automatika pozná, že zásuvka (8) není vidět (vypínač – 3 měření po sobě), čeká a nic neposílá. Jakmile se zásuvka objeví (na jaře zapneš vypínač), běží sama dál a přijde zpráva „Nabíjení River ze soláru zase běží“. Nastavení vráceno na zapnuto.

## 4.85 – 23. 10. 2026 · Flip 1.7.5
- Flip 1.7.5: světelné pásky / světla Tapo (modely L…) – zapnuto / vypnuto a spotřeba dnes (Wh) z get_device_usage. Je to odhad světla (jako v aplikaci Tapo), okamžitý příkon světlo neměří. Na webu ve Spotřebičích „0,02 kWh odhad · svítí“.
- Dlaždice „Ze soláru“ přejmenována na „Ze solární baterie“ (je to odběr přes měnič, ne výroba panelů).

## 4.84 – 23. 10. 2026
- Dlaždice EcoFlow: River zapnutá, ale její zásuvka se nečte → „zapnutá · zásuvka (6) nečte“ (dřív chybně „AC výstup vypnutý“ – nerozlišíme, jestli je zásuvka bez proudu, nebo ji Flip nevidí).

## 4.83 – 23. 10. 2026
- EcoFlow: všechny River i generátor se čtou přes přihlášení aplikace (živá data, u River 2 Pro 175 údajů místo 20). Vývojářské rozhraní u červené vracelo starou hodnotu „nabíjí 150 W“ (inv.inputWatts), když už nenabíjela. Vývojářské rozhraní zůstává jako záloha, když aplikace neodpoví. Řádek „zkouška …“ jen u zařízení, které nejde přečíst.

## 4.82 – 23. 10. 2026
- Oprava: dlaždice Generátor, Ze soláru a Z River ukazovaly „undefined“ (chyba ve 4.79 / 4.80 – hodnota zakomentovaná).
- Malá River už nedostává „do rána nevydrží“ ani „vyměň River“ – chatu nenapájí. Upozornění „River do rána nevydrží“ jen když chata opravdu jede z velké River (ne ze soláru).
- Dlaždice EcoFlow: zásuvka na výstupu River bez proudu není chyba – „vypnutá“, nebo když ji EcoFlow vidí online „zapnutá · AC výstup vypnutý“ (místo „Flip zásuvku (6) nenašel“).
- Karta „EcoFlow – připojení“: u každé River všechny výkony, které EcoFlow hlásí (k vyřešení „nabíjí 151 W“, když nenabíjí).

## 4.81 – 23. 10. 2026
- EcoFlow: River, která je offline, má výkon nabíjení / odběru 0 – EcoFlow u offline zařízení vrací poslední hodnoty, takže „nabíjí se 150 W“ viselo i po odpojení. U výkonu River na dlaždici EcoFlow stáří údaje („před 8 min“), když je starší než 5 min.

## 4.80 – 23. 10. 2026
- Spotřeba dnes: dlaždice Z River zelená jen když některá River právě dodává proud (zásuvka na jejím výstupu > 2 W), jinak šedá. Stejně Ze soláru – šedá, když měnič nic nedodává.

## 4.79 – 23. 10. 2026
- Dlaždice Generátor (Výroba dnes) šedá, když generátor neběží (jako Solár v noci).

## 4.78 – 23. 10. 2026
- Dlaždice EcoFlow – záložky: vypnutá River šedě, zapnutá plným písmem se zelenou tečkou (EcoFlow ji vidí online; bez EcoFlow = zásuvka na jejím výstupu má proud; generátor = běží), rámeček = údaje pod záložkami patří téhle. Nabíjení z jiné River se nerozlišuje (výjimečná situace) – „nabíjí se · W“, z generátoru jen když běží; River, která něco napájí: „dodává W“.
- Dlaždice Solární baterie – barva podle výhledu: zelená jen když vydrží do rána; do 22:00 ano, do rána ne → oranžová; ani do 22:00 → červená (po západu podle noční předpovědi: vypne se před 22:00 červená, později oranžová; těsně / „sniž odběr“ oranžová). Chata na River: beze změny.
- Dlaždice Solár (výroba): šedá, když panely nevyrábí (noc).

## 4.77 – 23. 10. 2026
- Oprava vymyšlených stavů na dlaždici EcoFlow: „generátor běží“ a „nabíjí se z generátoru“ u River, které se vůbec nenabíjely. Hlídač bral jako běh generátoru i to, že se některá River nabíjí (červená z malé). Teď běh generátoru jen podle jeho zásuvky (7); „běh“ vzniklý jen z nabíjení River se zahodí. River: „nabíjí se z generátoru“ jen když generátor opravdu běží, „nabíjí se z malé“ když jiná River dává podobný výkon, jinak „nabíjí se · W“ bez zdroje; River, která dává výkon, „dodává W → nabíjí červenou“. River bez dat z EcoFlow při běžícím generátoru: „generátor běží – nabíjí se?“.

## 4.76 – 23. 10. 2026
- EcoFlow přes přihlášení aplikace (krok 2): generátor a malá River (u vývojářského rozhraní 1006) se čtou stejnou cestou jako aplikace EcoFlow – přihlášení e-mailem a heslem (GitHub Secrets ECOFLOW_EMAIL, ECOFLOW_PASSWORD), MQTT aplikace, dotaz „latestQuotas“. Malá River: % a nabíjení jako u velkých. Generátor: palivo %, výkon, max. výkon, typ, stav motoru, režim + všechny číselné údaje k dohledání benzín / plyn (karta „EcoFlow – připojení“ → „Všechny údaje generátoru“). Neoficiální cesta – když EcoFlow přihlášení odmítne, další pokus až za hodinu (ať účet nezablokuje). Token se pamatuje ve stavu hlídače (šifrovaná data), přihlášení nejvýš 1× za týden.

## 4.75 – 23. 10. 2026
- Oprava: noci, kdy chata jela z River (aspoň 20 % noci bez odběru přes měnič), se už nepočítají do učení noční předpovědi napětí – solární baterie neměla odběr, takže „bylo o 0,44 V víc“ nic neříká a kazilo opravu dalších předpovědí. Označí se i zpětně (body za 14 dní). Na webu „chata jela z River – nepočítá se“. (Výhled dne v Ah takové noci vynechával už dřív.)

## 4.74 – 23. 10. 2026
- Oprava: dlaždice Solární baterie („do rána ne“) a Noc („do zítřejšího rána vydrží“) si odporovaly – každá brala jiný výpočet. Teď obě stejně: po západu noční předpověď (napětí, odběr za poslední hodinu, oprava z minulých nocí – podle ní chodí i večerní upozornění), přes den výhled dne (stejný jako „do 22:00 / do rána“ na dlaždici baterie).

## 4.73 – 23. 10. 2026
- Lednice: graf „Jak dlouho kompresor běžel“ – % dne po dnech (30 dní). Z měření zásuvky lednice, každé měření váží čas do dalšího (bez průměrování; mezery nad 15 min se nepočítají). V bublině hodiny běhu, počet rozběhů, příkon za běhu a za kolik hodin jsou data; den s daty pod 20 h je světlejší. Hlídač si to ukládá do denních součtů, takže graf vydrží i po smazání podrobných bodů (14 dní).

## 4.72 – 23. 10. 2026
- Upozornění „🔌 (1) 220 měnič není vidět“: zásuvky, které mají být vidět pořád (Nastavení → Zásuvky, výchozí 1, 4, 5, 9), hlídač hlídá podle čísla a jména. Když je Flip nepřečte ve 2 měřeních po sobě a aspoň 8 min (přepnutí solár / River chvíli trvá), přijde upozornění s důvodem (nenalezena / bez proudu / odmítá přihlášení) a po návratu „je zase vidět“. Zásuvka měniče jen když Victron hlásí, že měnič běží. Na webu dlaždice Systém → Problém. Zásuvky, které mají proud jen někdy (River, generátor, nabíjení ze soláru), se nehlídají.

## 4.71 – 23. 10. 2026 · Flip 1.7.4
- Flip 1.7.4 – zásuvky s novou adresou hned: když některá známá zásuvka na své adrese neodpovídá (River, generátor, nabíjení se zapnou a router jim dá jinou IP), Flip v tomtéž měření prohledá síť, přihlásí se jen na adresy, které nepatří fungujícím zásuvkám, pozná zásuvku podle čísla ve jméně („(7) …“) a hned ji přečte na nové adrese. Do záznamu: „Zásuvky na nové adrese: (7) → .xxx“. Zásuvky, které odmítají přihlášení (401), zkouší jen 1× za hodinu. Nahrazuje hledání generátoru z 1.7.3.
- Zásuvky bez čísla ve jméně se takhle dohledat nedají (jen plným hledáním po 6 h) – v aplikaci Tapo jim dej číslo do jména.

## 4.70 – 23. 10. 2026
- EcoFlow zkouška generátoru / malé River (4.67) už jen 1× za den, když je generátor online (35 s). Spouštěla se při každém ručním spuštění – to je i každé odeslání z Flipu, a s Flipem po 2 min by hlídač zbytečně zdržovala (běh 1 min 45 s místo ~20 s).

## 4.69 – 23. 10. 2026 · Flip 1.7.3
- Flip 1.7.3 – nabíjení z generátoru: dokud zásuvka generátoru (7) bere proud, Flip měří a posílá každé 2 min (jinak 10 min) → hlídač běží stejně často a hned přerozděluje výkon River. Po vypnutí generátoru ještě ~5 min po 2 min (zaznamená konec), pak zpět na 10 min.
- Flip 1.7.3: když zásuvka generátoru chybí, Flip ji v síti hledá při každém měření (po startu generátoru může mít jinou adresu – dřív nejdřív za 30 min). Tlačítko „Odeslat teď“ síť prohledá vždy. Častá hledání se do záznamu nezapisují, dokud se nic nezmění.

## 4.68 – 23. 10. 2026
- Nabíjení z generátoru (krok 1 – bez dat z generátoru): hlídač při běhu generátoru nastavuje nabíjecí výkon velkých River (River 2 Pro přes EcoFlow) tak, aby se nabily zároveň a generátor jel naplno = co nejkratší běh. K dispozici = max. generátoru podle paliva (benzín 1800 W / plyn 1600 W ze štítku) − rezerva 100 W − co bere malá River (zásuvka generátoru − příjem velkých). Rozdělení podle toho, kolik které chybí do 100 %, 200–940 W na River; nejdřív se snižuje, pak zvyšuje. Po běhu nastaví velkým 650 W, ať příští start nepřetíží generátor. Upozornění „Generátor běží naprázdno – vypni ho“, když je zásuvka generátoru pod proudem a nic nebere.
- Web: karta „Nabíjení z generátoru“ (detail EcoFlow i Generátor) – výkon generátoru, malá River, nastavení každé River, kdy bude plná a kdy generátor vypnout. Nastavení → Generátor: řízení, palivo, max. výkony, rezerva, výkon po běhu.
- EcoFlow zkouška (4.67) potvrdila: generátor a malá River i při zapnutí 1006, MQTT od nich nic – údaje přes vývojářské rozhraní nedávají.

## 4.67 – 23. 10. 2026
- EcoFlow: u generátoru a malé River (chyba 1006 u „všech údajů“) hlídač zkouší jiné cesty – vybrané údaje (POST /device/quota: palivo pd.oilVal, typ pd.type, výkon, max. výkon pd.oilMaxOutPower …) na obou serverech EcoFlow a 35 s poslech MQTT (oficiální certifikát pro vývojáře). Spouští se při ručním spuštění a sám, když je generátor online (nejvýš 1× za 30 min, generátor rychle usíná). Výsledek v kartě „EcoFlow – připojení“ pod zařízením („zkouška …“).

## 4.66 – 23. 10. 2026
- EcoFlow: zkušební nastavení nabíjecího výkonu River (workflow vstup `efset` „konec SN:W“, PUT /device/quota, acChgCfg). V kartě „EcoFlow – připojení“ odpověď EcoFlow a nastavené nabíjecí výkony (klíče *chg*watt*) k ověření.

## 4.65 – 23. 10. 2026
- EcoFlow funguje: žlutá a červená (River 2 Pro) posílají nabití, spárování podle jména sedí. Malá (River 2) a Smart Generator: EcoFlow přes vývojářské rozhraní údaje nedává (chyba 1006) – na webu „EcoFlow % neposílá“ / „tento model … nepodporuje“ místo chyby.

## 4.64 – 23. 10. 2026
- EcoFlow diagnostika: u každého zařízení v kartě „EcoFlow – připojení“ kolik údajů EcoFlow vrátil (nebo chyba) a všechna čísla nabití, která posílá (k porovnání s displejem).

## 4.63 – 23. 10. 2026
- EcoFlow: zrušeno párování zásuvek s River „podle pořadí“ (přiřazovalo procenta jiné River). Páruje se ručně podle konce SN (Nastavení), podle jména, nebo podle prvních 3 písmen prvního slova (zlu / cer / mal).

## 4.62 – 23. 10. 2026
- EcoFlow: spárování podle jména bez diakritiky („Žlutá“ = „ZLUTA“). Kapacita každé River podle modelu z EcoFlow (River 2 Pro 768 Wh, menší modely méně) – nabití z generátoru a výdrž se počítají s ní. Když model posílá nabití pod jinými názvy (malá River), v kartě „EcoFlow – připojení“ se ukáže, co posílá – podle toho se doplní.

## 4.61 – 23. 10. 2026
- Nastavení: nový typ pole pro volný text – jména teploměrů a spárování River (dřív pole nechávalo jen číslice a jména teploměrů by se smazala).
- EcoFlow: ruční spárování zásuvek River se zařízeními EcoFlow (Nastavení „Spárování River s EcoFlow“: `číslo zásuvky:konec SN`). Karta „EcoFlow – připojení“ ukazuje, jak je co spárované.

## 4.60 – 23. 10. 2026
- EcoFlow: při chybě se ukáže odpověď obou serverů (Evropa api-e i USA api), ne jen posledního.

## 4.59 – 23. 10. 2026
- EcoFlow – diagnostika: hlídač ukládá, co EcoFlow API vrátilo (seznam zařízení na účtu: jméno, konec SN, online, %), nebo chybu. V detailu EcoFlow karta „EcoFlow – připojení“; v dlaždici místo „až z EcoFlow“ „EcoFlow chyba“ / „EcoFlow nespárováno“.

## 4.58 – 23. 10. 2026 (Flip 1.7.2)
- Flip 1.7.2: router M7000 posílá odpovědi zakódované v base64 – aplikace je teď rozbalí (dřív chyba „Value ewoJ… cannot be converted to JSONObject“).

## 4.57 – 23. 10. 2026 (Flip 1.7.1)
- Flip 1.7.1: tlačítko „Zastavit bránu“ neutrální barvou (červená vypadala jako chyba).
- docs/pokracovani.md – shrnutí pravidel a otevřených věcí pro pokračování v novém chatu.

## 4.56 – 23. 10. 2026 (Flip 1.7.0)
- **Flip 1.7.0 – nový vzhled aplikace:** karty (Stav, Ovládání, Nastavení, Oprávnění, Záznam), tmavý vzhled. Nastavení je zamčené – jen přehled (hesla skrytá), upravuje se po „✏️ Upravit nastavení“ → Uložit / Zrušit. U každého tlačítka „?“ s vysvětlením. Záznam se rozbaluje.
- **Baterie routeru M7000 – zatím jen čtení:** Flip se přihlásí do webového rozhraní routeru (heslo správce ve Flipu) a pošle stav baterie. Na webu v dlaždici Flip řádek „router M7000“ (nebo důvod, proč čtení nejde). Řízení nabíjení až po ověření.

## 4.55 – 23. 10. 2026
- Solární baterie / hlavička: „chata na River“ jen když River opravdu dodává. Když měnič nemá proud a River nedodává (třeba právě při přepínání River → solár, než zásuvky naběhnou), píše se „měnič vypnutý“ / „měnič bez proudu“.

## 4.54 – 23. 10. 2026
- Dlaždice Flip: místo „až s Flip 1.6“ skutečný důvod, proč řízení nabíjení neběží – stará verze (s číslem), Flip nevidí zásuvku (9), zásuvka nedostupná / odmítá přihlášení.

## 4.53 – 22. 10. 2026 (Flip 1.6.0)
- **Nabíjení Flipu zásuvkou (9):** hlídač posílá povolení (ntfy <téma>-fc): chata na River → kdykoli, chata na soláru → jen když panely dodávají (≥ 30 W). Flip sám a i bez internetu: pod 20 % nabíjí vždy, od 80 % vypne (znovu pod 75 %), **nad 42 °C vypne** (zpět pod 36 °C), bez spojení s hlídačem nabíjí pod 40 %. Při vypnutí odpočet v zásuvce „za 3 h zapnout“ (pojistka, když aplikace spadne). Upozornění „🔥 Flip je horký“ nad 40 °C.
- **Po restartu telefonu brána naběhne sama i bez odemčení** (Direct Boot – nastavení v úložišti dostupném před zadáním PIN, start při LOCKED_BOOT_COMPLETED). Dřív po restartu (aktualizace) čekala, až někdo Flip odemkne.
- Web: dlaždice **📱 Flip** (baterie, nabíjení a proč, teplota, vydrží do) s grafy baterie a teploty, a **🧊 Lednice** (kompresor teď, podíl běhu za 24 h vs obvykle, rozběhy, teplota z teploměru) s grafy a doporučeními. Historie baterie a teploty Flipu se ukládá do bodů.
- Nastavení: zásuvka nabíječky Flipu, řídit nabíjení, Flip horký nad.

## 4.52 – 22. 10. 2026 (Flip 1.5.0)
- **Teploměry Xiaomi** (Mi Temperature and Humidity Monitor 2 / LYWSD03MMC, originální firmware): Flip poslouchá jejich Bluetooth vysílání (MiBeacon, šifrované – klíč „BLE KEY“ z účtu Xiaomi) a posílá teplotu, vlhkost a baterii. Ve Flipu nové pole „Teploměry Xiaomi“: řádky `MAC KLÍČ jméno`.
- Web: dlaždice **Teploty** (u Spotřebičů). Nastavení: teploměr u solární baterie (jeho teplota má přednost před regulátorem – mráz, kapacita v chladu), teploměr v lednici + upozornění, když je v lednici tepleji než 8 °C déle než 30 min.

## 4.51 – 22. 10. 2026
- **Výdrž Flipu:** hlídač si pamatuje baterii Flipu (24 h) a z posledního úseku bez nabíjení spočítá, jak rychle ubývá. Když se nenabíjí a pod 15 % klesne do 12 h → „📱 Flip se nenabíjí – vydrží jen do ~HH:MM“ (jednou za vybíjení). V ranní čas z rozvrhu (před odjezdem), když se vybije do 48 h → „📱 Než odjedeš: Flip se nenabíjí…“. Stupně 50/30/20/10/0 % zůstávají.
- Web: v hlavičce u Flipu „vydrží do …“, upozornění nahoře i s časem.

## 4.50 – 22. 10. 2026
- **Zvýšený odběr večer (PC…):** když by baterie do rána nevydržela jen kvůli tomu, že teď chata bere víc než běžně v noci, přijde nejdřív rada „🌙 Aby solár vydržel do rána, sniž odběr do HH:MM“ (běžný noční odběr = medián nocí za 7 dní, s rezervou 10 %). „Nevydrží – přepni na River“ a naléhavé ve 22:00 až když se do té doby odběr nesníží. Dlaždice Noc ukazuje totéž.
- Noční předpověď bere odběr za **poslední hodinu** (dřív 3 h) – po vypnutí PC se spraví do hodiny.
- Stav baterie z napětí: při větším odběru se počítá s větším poklesem napětí (~10 mΩ) – dřív pod zátěží vycházel horší.

## 4.49 – 22. 10. 2026
- **Plné nabití solární baterie:** když regulátor 14 dní nepřešel do Floatu, jedna klidná připomínka (Výchozí, přes den), další nejdřív za týden. Na webu jen tichý řádek nahoře (jako zdraví baterie). V Zdraví baterie „Naposledy plně nabitá“. Nastavení: Připomenout plné nabití po (dní).

## 4.48 – 22. 10. 2026
- **Hlídání lednice** (zásuvka lednice): upozornění, když kompresor stojí déle než 3 h (nechladí – porucha, vypnutá), běží bez přestávky déle než 2 h (dveře, námraza), nebo zásuvka lednice ≥ 1 h nejde přečíst, když ostatní jdou. Hranice se přizpůsobí posledním 7 dnům (×1,5 nejdelšího běžného stání / běhu) – v zimě ve studené chatě stojí kompresor déle. Po návratu do normálu „✓ Lednice zase normálně běží“. Na webu nahoře.
- **Mráz u solární baterie** (teplota z regulátoru): první mráz v sezóně – informace; mráz a nabití pod 40 # → upozornění (vybitá AGM může zamrznout). Na webu nahoře.
- **Kapacita v chladu:** výhled dne / do rána i noční předpověď počítají s menší kapacitou (−0,6 %/°C pod 15 °C; 0 °C ×0,91). V rozpisu výhledu řádek „Kapacita v chladu“.
- Nastavení: Hlídat lednici, hranice v hodinách; Hlídat mráz, teplota, hranice #.

## 4.47 – 21. 10. 2026
- Kabely a spoje: web bere stejnou hranici jako upozornění hlídače (Nastavení – odpor kabelů, 20 mΩ). Dřív byla dlaždice žlutá a nahoře upozornění už od 10 mΩ – po opravě spojů (~10 mΩ) svítilo, i když hlídač napsal „v normě“. Teď: pod hranicí zelená a nic nahoře; nad hranicí nebo při nepotvrzeném/potvrzeném poplachu upozornění + návod.

## 4.46 – 21. 10. 2026
- Poplach „🔥 Velký úbytek napětí na kabelech“ má vždy pokračování z dalšího spárovaného měření: **potvrzení** („trvá – 2., 3., 4. měření po sobě“, pak asi jednou za hodinu) nebo **vyvrácení** („✓ zase v normě – poplach se nepotvrdil“). Platí i pro dnešní poplach z 12:01.
- Kabely a spoje: dlaždice zase trvale (zelená = v normě). V okně kontroly nahoře **graf úbytku** (3 dny), pod ním stav; návod jen při problému a při každém novém poplachu s čistým zápisem. Po vyvrácení návod zmizí.

## 4.45 – 21. 10. 2026
- Kabely a spoje (spoje opraveny, ztráta v normě): dlaždice na hlavní stránce jen při problému. Při **zvýšené i velké** ztrátě upozornění nahoře + dlaždice s návodem (dřív nahoře jen velká). Zapsaný postup (měření, odškrtnuté kroky) se po návratu do normy smaže – příště návod začne od začátku. V normě je stav dál v detailu Zdraví baterie → Kabely a spoje.

## 4.44 – 21. 10. 2026
- Dlaždice Solární baterie: „do rána ano ✓“ a „ráno zbude ~N #“ na dvou řádcích (dřív se nevešlo – „do …“).
- **Zdraví baterie** (výměna na jaře) už neotravuje: když je to jediné upozornění, nahoře jen malý řádek „✓ Nic naléhavého · baterie: …“. Když jsou i jiná upozornění, je na konci seznamu jako připomínka (+ N další). Ostatní upozornění beze změny.

## 4.43 – 20. 10. 2026
- Noční odběr pro výhled do rána: i z nocí na River (zásuvky River měří stejný odběr chaty), okno 7 nocí – v zimě, kdy noci jedou z River, je pořád z čeho brát.
- Oprava z učení výhledu jen z nocí za posledních 45 dní – po zimě bez nocí na soláru se stará oprava nepoužije (×1).

## 4.42 – 20. 10. 2026
- **Výhled do rána se učí:** při západu slunce si hlídač zapíše, kolik Ah chata do rána spotřebuje, při východu to porovná se skutečností (z #). Oprava noční spotřeby = medián poměru skutečnost / odhad z posledních až 7 nocí (aspoň 2, ×0,6–1,6). Poměr místo rozdílu – sedí i když se noci prodlužují. Jen noci celé na soláru.
- Rozpis výhledu: oprava a posledních 5 nocí „čekal → bylo“.

## 4.41 – 20. 10. 2026
- Dlaždice Solární baterie: u „do rána: ano ✓“ i odhad, kolik # zbude ráno (např. „ráno ~35 #“).

## 4.40 – 20. 10. 2026
- Výhled „do rána“ přes den: po západu počítá s **nočním** odběrem (medián nocí za poslední 3 dny, chata na soláru), ne s denním průměrem za 3 h; v noci bez rezervy +15 % a do „východ + nabíjení od východu“ – stejně jako noční předpověď. Dřív byl zbytečně pesimistický.
- Rozpis výhledu (detail Solární baterie): noční spotřeba a kolik Ah ráno zbude nad alarmem.

## 4.39 – 20. 10. 2026
- Výhled dne / do rána: když byl regulátor dnes ve Floatu (baterie plná, výrobu přiškrtil), nesnižuje se zbývající výroba podle dnešní (přiškrcené) výroby – oprava ×1 místo nižší.

## 4.38 – 19. 10. 2026
- Graf „Výroba a spotřeba po dnech“ i v detailu **Chata celkem** (první graf; při rozsahu rok / celkem po měsících). V detailu Solár zůstává.

## 4.37 – 19. 10. 2026
- **Výroba a spotřeba po dnech / měsících** (graf „Výroba po dnech“ – detail Solár i Grafy): u každého dne výroba a vedle ní spotřeba chaty **celkem** – ze soláru (i se ztrátami měniče) a z River. Po ťuknutí: „výroba pokryla spotřebu“ nebo „chybělo X kWh“.
- Zrušen graf „Výroba vs. spotřeba ze solární baterie“ (počítal jen spotřebu ze soláru – ve dny na River ukazoval falešný přebytek).

## 4.36 – 19. 10. 2026
- Dlaždice EcoFlow: River, u které je napsáno „nabíjí se z generátoru / ze soláru“, má zelený pruh a tečku (dřív šedé – počítal se jen výstup přes její zásuvku).

## 4.35 – 19. 10. 2026
- Detail Generátor: nahoře grafy – výkon generátoru (W, zásuvka generátoru, 48 h) a kolik dodal po dnech (kWh, 14 dní); pod nimi seznam běhů.

## 4.34 – 19. 10. 2026
- Generátor: energie běhu = počítadlo zásuvky generátoru minus to, co dnes dodaly už ukončené běhy. Dřív se počítalo až od chvíle, kdy hlídač běh poprvé uviděl – když začal v mezeře (Flip nemohl posílat), web ukazoval méně (0,29 kWh místo 1,3 kWh). Opraví i právě běžící běh.

## 4.33 – 19. 10. 2026 (Flip 1.4.1)
- Flip 1.4.1: zprávy, které čekaly ve frontě pro ntfy (ntfy je odmítal), pošle taky přes GitHub – hlídač jimi doplní mezeru v grafech.

## 4.32 – 19. 10. 2026 (Flip 1.4.0)
- **Data z Flipu jdou rovnou na GitHub** se spuštěním hlídače (parametr `flip`), ne přes ntfy. ntfy.sh od 12:21 odmítal zprávy z chaty (HTTP 429 – limit). ntfy zůstává na upozornění, probouzení Flipu a jako záloha, když GitHub nejde.
- Flip posílá s nejnovější zprávou i starší (každou 3×, kdyby GitHub čekající běh zrušil); hlídač je spáruje podle času, dvakrát nic nezapočítá. Poslední dvě zprávy si hlídač pamatuje pro běhy bez dat z Flipu.
- Historie zásuvek přes ntfy: po chybě další pokus až za hodinu (dřív 3 zprávy navíc v každém kole).
- Flip do záznamu píše i text odpovědi serveru při chybě (ať je vidět, který limit).

## 4.31 – 19. 10. 2026
- Návod: záložní spouštění hlídače každých 10 min přes cron-job.org (GitHub vynechal plánované běhy 12:22–12:57 při výpadku internetu na chatě → upozornění „Regulátor neposílá data“ přišlo pozdě).

## 4.30 – 19. 10. 2026
- „☀️ Dnes můžeš chatu přepnout na solární baterii“ přijde i **během dne**, jakmile to poprvé vyjde (baterie se dobíjí a do 22:00 ubývá hodin) – nejen ráno v čas z rozvrhu. Jednou za den, jen do 22:00, jen když chata jede z River a den má v rozvrhu čas.

## 4.29 – 19. 10. 2026
- Dlaždice Solární baterie: když chata jede z River, řádek „🏠 odběr 0 W · měnič vyp.“ (zkrácený na „o…“) zmizel – že chata jede z River, je napsané nad ním.

## 4.28 – 19. 10. 2026
- Zvětšení prsty opravdu opraveno: Chrome posílal pohyb prstu jen původnímu (už překreslenému) grafu, takže reagovalo jen první nepatrné zvětšení. Teď plynule, oba prsty v grafu.
- Graf si dotyk bere celý (prohlížeč při mírném svislém pohybu začal posouvat stránku a druhý prst ignoroval); posun stránky prstem přes graf dělá graf sám, i s doběhem. Při posouvání se neukazuje hodnota.

## 4.27 – 19. 10. 2026
- Oprava zvětšení prsty: po prvním překreslení grafu přestal reagovat pohyb prstů (dotyk zůstal na starém, vyměněném grafu). Pohyb teď sleduje celá stránka.

## 4.26 – 19. 10. 2026
- Dlaždice Solární baterie, když chata jede z River: místo dvou řádků jeden **„přepnout na solár?“** – **ano ✓** (vydrží do rána), **do 22:00** (přes den ano, večer zpět na River), **ne**. Rozpis v detailu.
- Web se po vydání nové verze **sám načte znovu** (zkontroluje při obnovení dat, nejvýš jednou za 5 min); service worker už nebere starou kopii z mezipaměti prohlížeče.

## 4.25 – 19. 10. 2026
- Zvětšení prsty funguje v **každém grafu** (i bez otevření přes celou obrazovku); stránka se dál posouvá nahoru/dolů. Výřez zůstane i po obnovení dat, dvojité ťuknutí = zpět na celé období.
- Dlaždice Solární baterie (chata na River): „na soláru do 22:00“ ukazuje krátce **ano ✓ / ne** (dřív „nestačila by“, popisek se zkracoval na „na soláru…“).

## 4.24 – 19. 10. 2026
- Graf přes celou obrazovku: **zvětšení prsty** – dva prsty od sebe = podrobnější časová osa (popisky času se zjemní, osa y se přizpůsobí výřezu), jeden prst = posun v čase, dvojité ťuknutí = zpět na celé období. Ťuknutím dál hodnoty.

## 4.23 – 19. 10. 2026
- Když chata jede z River (měnič vypnutý), už se nehlásí „Victron neposílá“ (lišta nahoře ani Systém); v hlavičce „Victron vypnutý (chata na River)“.

## 4.22 – 18. 10. 2026
- Hlavní stránka, řádek Teď: když chatu napájí River, je **dlaždice EcoFlow první** a Solární baterie druhá; po přepojení na solár zase naopak.

## 4.21 – 18. 10. 2026
- **Hodinky 1.9 – dlaždice při chatě na River:** jde o chatu, ne o solár. Nahoře která River napájí, velké číslo **% nabití River** (s EcoFlow; do té doby odběr ve W a „% až z EcoFlow“), **vydrží do ~HH:MM ✓/✗** (do rána), řádek 🏠 odběr · od kdy · kWh, malým řádkem solár (V a #). Barva podle toho, jestli River vydrží do rána. Hlídač posílá hodinkám i od kdy River napájí, kolik dodala a jestli vydrží do rána.

## 4.20 – 18. 10. 2026
- Dlaždice Solární baterie: když chata jede z River (měnič vypnutý), místo „V klidu“ **„Odpojená – chata jede z River“**; při nabíjení ze slunce „Nabíjí se · … · chata na River“.

## 4.19 – 18. 10. 2026
- Dlaždice Solární baterie: pod „do 22:00“ řádek **„do rána: ano ✓ / ne“** (do hodiny po zítřejším východu). Přes den stejný opatrný výpočet jako výhled dne (pokračuje přes noc bez výroby), v noci noční předpověď (pod 12,0 V = ne). Při chatě na River „na soláru do rána“.

## 4.18 – 18. 10. 2026
- Graf přes celou obrazovku: bilance a Nabití # (jedna karta) se zvětšují **každý zvlášť** – ťukni na nadpis toho, který chceš. Zvětšené okno se dá posouvat, kdyby bylo vyšší než obrazovka.

## 4.17 – 18. 10. 2026
- Detail Solární baterie: **Nabití #** je teď v jedné kartě **pod grafem bilance** („Nabití # – kam to vede“, stejná časová osa) – samostatný graf # nahoře zmizel.
- **Pozadí podle režimu regulátoru** (oranžová Boost, zelená Float) ve všech grafech solární baterie: napětí, proud, odběr, úbytek na kabelech, #, nabití %, noc.
- **Svislé čáry pro orientaci v čase** ve všech časových grafech (do 16 dní): půlnoc (slabá plná) a východ ☀ / západ ☾ slunce (tečkovaně); od 5 dní jen půlnoci.

## 4.16 – 18. 10. 2026
- Detail **Solární baterie**, graf Do baterie / z baterie: nad grafem souhrn „Dnes: do baterie … , z baterie … → baterie +/− X kWh · nabití A # → B #“ (graf Nabití # je hned nad ním). (4.15 to dalo jen do staré dlaždice Bilance v Podrobnostech.)

## 4.15 – 18. 10. 2026
- Dlaždice **Bilance** – kam to vede: nahoře souhrn s výsledkem „→ baterie +/− X kWh · nabití A # → B #“; pod grafem bilance (místo napětí) graf **Nabití #** se stejnou časovou osou – stoupá = nabíjí, klesá = vybíjí. Do grafu bilance se # nepřidává (jiná jednotka, byl by v tom zmatek).

## 4.14 – 18. 10. 2026
- Graf bilance přehledněji: místo dvou čárkovaných čar **plochy** – panely do baterie jako světle oranžová plocha **nahoru**, odběr chaty jako světle modrá plocha **dolů**, výsledek (bilance) zůstává jako plná čára.

## 4.13 – 18. 10. 2026
- Graf **Do baterie (+) / z baterie (−)** (detail baterie i dlaždice Bilance): k bilanci přibyly čárkovaně **panely do baterie** (oranžová) a **odběr chaty** (modrá, i se ztrátami měniče) – je vidět, jestli bilance klesla kvůli slunci nebo kvůli odběru. Ťuknutím všechny tři hodnoty.

## 4.12 – 18. 10. 2026
- **Ráno v čas z rozvrhu i nabídka soláru:** když chata jede z River a solární baterie by s dnešní výrobou (s rezervou) vydržela do 22:00, přijde „☀️ Dnes můžeš chatu přepnout na solární baterii – večer zase přepoj na River“ (Výchozí). Večerní „Zítra můžeš…“ zůstává. Na dlaždici při River řádek „na soláru do 22:00: vydržela by ✓ / nestačila by“.

## 4.11 – 18. 10. 2026
- Detail Solární baterie: **Výhled do 22:00** jako přehledný rozpis – v baterii nad alarmem (Ah), ještě vyrobí (+Ah), spotřebuje (−Ah), bilance. Řádky s dlouhou hodnotou (např. Nabití #) jsou pod popiskem přes celou šířku – texty se už nepřekrývají.

## 4.10 – 18. 10. 2026
- Detail Solární baterie → Teď: řádek **Výhled do 22:00** s rozpisem (z kolika #, kolik ještě dnes vyrobí, odběr), ať je vidět, z čeho „dojde ~…“ vychází.

## 4.09 – 18. 10. 2026
- **Oprava výhledu dne (planý poplach):** zbývající výroba se počítala jako „předpověď na den − co už vyrobil“. Když dnes panely dávaly víc, než předpověď čekala, vyšlo, že už nic nevyrobí, a přišlo varování, i když se baterie nabíjela. Teď se předpověď opraví podle dnešní skutečné výroby (vyrábí-li dnes 2× víc, čeká se 2× víc i odpoledne) a rozdělí podle tvaru dne; rezerva −20 % výroby, +15 % odběru.

## 4.08 – 18. 10. 2026
- Nastavení: čas se vybírá ze dvou rozbalovacích seznamů (hodina : minuta po 5 min) – políčko „čas“ prohlížeče na telefonu nešlo otevřít. Zkontrolována všechna pole Nastavení.

## 4.07 – 18. 10. 2026
- Nastavení: **Kontrola před odjezdem** má po rozkliknutí řádek pro každý den (přepínač + čas); „Vydržet do“ a „Naléhavě: přepni na River“ mají výběr času (a vypínač). Oprava: čas se dřív při ukládání poškodil (dvojtečka a písmena se mazaly).

## 4.06 – 18. 10. 2026
- Výhled dne počítá **s rezervou**: výroba podle předpovědi −30 %, odběr +15 % – rozhodující je ranní kontrola; raději zbytečně přepnout na River, než aby přes den došla energie.

## 4.05 – 18. 10. 2026
- **Výhled dne – vydrží chata na soláru do večera?** Když chata jede ze solární baterie, hlídač po každém měření spočítá: co je v baterii nad alarmem 12,0 V (z #) + výroba, kterou podle předpovědi ještě dnes dají panely − odběr chaty (průměr 3 h). Na dlaždici Solární baterie řádek **„do 22:00: vydrží ✓ / dojde ~14:30“**.
- Upozornění **„⚠️ Dnes ~14:30 solární baterie dojde – přepni chatu na River“** (Vysoká): v čas z **týdenního rozvrhu** `den_kontrola` (výchozí út a čt 5:30, ostatní dny 7:00, víkend 8:00 – před odjezdem) a během dne kdykoli, když se výhled zhorší (dřív vycházelo, teď ne). Jednou za den, jen když chata jede ze soláru. Noc dál řeší večerní a 22:00 upozornění. Do kolika vydržet: `den_do` (22:00).

## 4.04 – 18. 10. 2026
- Vráceno: „⛽ Generátor doběhl“ je zase **Malá** priorita (generátor už je vypnutý, jen informace). Akci vyžaduje stav „River nabitá, generátor běží naprázdno“ – to hlásí „⛽ … nabitá na 100 %“ (Vysoká), funguje až s daty z EcoFlow.

## 4.03 – 18. 10. 2026
- „⛽ Generátor doběhl“ je **Vysoká** priorita s pokynem: zavři přívod paliva a vypni hlavní vypínač.

## 4.02 – 18. 10. 2026
- Priority upozornění sjednocené (v ntfy lze každé dát jiný zvuk): **Nejvyšší** = teď jednej, **Vysoká** = důležité, **Výchozí** = doporučení, **Malá** = jen informace. „Baterie nabitá (Float)“ a „Regulátor zase posílá data“ přesunuté do Malé. Přehled v návodu.

## 4.01 – 18. 10. 2026
- **Naléhavé „⚠️ TEĎ přepni chatu na River“:** od 22:00 (nastavení `nutne_river_v`) do rána – když chata jede ze solární baterie a předpověď říká, že baterie v noci klesne pod 12,0 V. Nejvyšší priorita, opakuje se po ~5 min, dokud neťukneš v notifikaci na **„Přepínám“**, chata nepřejde na River (zásuvka měniče ≤ 3 W a River dodává – pak přijde „✓ Chata jede z River“) nebo nevyjde slunce. Jednou za noc. Po potvrzení může dorazit ještě jedno už naplánované připomenutí.
- Večerní předpověď (hodinu po západu) teď jasně: „🌙 Solární baterie do rána nevydrží – přepni chatu na River“.

## 4.00 – 18. 10. 2026
- Oprava: v grafu přes celou obrazovku se po ťuknutí neukazovala hodnota (bublina byla schovaná pod oknem grafu).

## 3.99 – 18. 10. 2026
- Graf přes celou obrazovku bez režimu celé obrazovky Chrome – odpadla otravná hláška „Pokud chcete ukončit režim celé obrazovky…“. Graf dál vyplní celé okno; na šířku otoč telefon.

## 3.98 – 18. 10. 2026
- **Graf přes celou obrazovku:** ťuknutí na **nadpis grafu** (vpravo ⤢) zobrazí jen ten graf na celou obrazovku a otočí ho na šířku; hodnoty po ťuknutí do grafu fungují dál. Zavře se ✕ v nadpisu nebo gestem zpět. (Ťuknutí přímo do grafu dál ukazuje hodnoty.)

## 3.97 – 17. 10. 2026
- Detail **Solár** standardně: nahoře přepínač období a grafy, pod nimi rozpis výroby, spotřeby, ztrát a bilance.

## 3.96 – 17. 10. 2026
- Detail **Solár**: nový graf **Výroba vs. spotřeba ze solární baterie** po dnech (Rok / Vše po měsících) – dva sloupce vedle sebe: výroba podle regulátoru a odběr z baterie (zásuvka za měničem ÷ 0,88 + vlastní spotřeba měniče). Výroba pod odběrem = baterie ten den ubývala. Ťuknutím přebytek / kolik chybělo.

## 3.95 – 17. 10. 2026
- Smazán nepoužitý graf „Odběr z měniče“ (Victron, VA) – ukazoval totéž co zásuvka za měničem; napětí z Victronu zůstává v grafu napětí a v úbytku na kabelech, alarmy měniče chodí jako upozornění.

## 3.94 – 17. 10. 2026
- Dlaždice „Zítra“ přejmenována na **„Zítra a počasí“**.

## 3.93 – 17. 10. 2026
- Zdraví baterie: do 5 testů kapacity je verdikt označený **„Předběžné“** s rozpětím (test od Floatu kapacitu spíš podhodnotí) – o výměně rozhodovat až po týdnu testů.

## 3.92 – 17. 10. 2026
- **Testy kapacity pro každé ráno po opravě spojů** (ne jen dnešní): hlídač při každém běhu projde všechna rána, pro která má body (14 dní) – např. Float 15. 10. → ráno 16. 10. a Float 16. 10. → ráno 17. 10. Oprava chyby: dnešní test bral jako „předchozí plné nabití“ až dnešní odpolední Float (po ránu) a nevyšel. Odběr se bere ze zásuvky 220 V za měničem (ne z Victronu). V seznamu testů je i čas Floatu, od kterého se počítalo.

## 3.91 – 17. 10. 2026
- **Nabití 1446 %** na dlaždici Solární baterie: regulátor (Solar Guardian) poslal nesmyslnou hodnotu. Nabití % mimo 0–100 se teď zahodí (při čtení, při doplňování historie i z už uložených bodů a dnů) a web ho neukáže („–“).

## 3.90 – 17. 10. 2026
- **Oprava # (ráno ~0 #):** kapacita pro # a předpovědi se brala z nočního odhadu z poklesu napětí (ten kolísal až k ~20 Ah) – s tak malou kapacitou vycházelo ráno skoro 0 #, i když baterie prázdná nebyla. Noční odhad se už nepoužívá: do 2 úspěšných testů kapacity se počítá se štítkem (200 Ah), pak s mediánem testů. Zdroj kapacity je u grafu Nabití #.

## 3.89 – 17. 10. 2026
- **Oprava spojů (pojistka) 14. 10.** – nové nastavení `oprava_spoju = 2026-10-14 18:00`: starší data se neberou pro **kontrolu kabelů** (odpor, úbytek), **přechody do Float** (špatný spoj mohl regulátor přepnout do Float dřív, než byla baterie plná – nepočítají se jako „plná“ pro # ani test kapacity) a **testy kapacity**.
- **Zdraví baterie – verdikt jen z testů kapacity z ampérhodin** (s odběrem z Victronu, ne odhad), od 2 úspěšných testů medián; do té doby „Zatím neznámo“. Noční odhad z poklesu napětí (kolísal mezi ~20 a ~125 Ah) zůstává jen jako orientační graf a na verdikt nemá vliv.
- **Nový dvoubodový test kapacity** (pro zimu, kdy baterie do plna nedojde): večer 2 h po západu a ráno před sluncem nabití z klidového napětí, mezi tím spočítané Ah; kapacita = Ah ÷ rozdíl nabití (aspoň 12 Ah a 12 %). Méně přesný než test od plného nabití – rozhoduje medián. Seznam testů (i neúspěšných s důvodem) v okně Zdraví baterie.

## 3.88 – 17. 10. 2026
- Detail solární baterie: v tabulkách **Dnes / Včera** řádek **Nejnižší / nejvyšší nabití #** (nad % regulátoru, které je teď označené „(regulátor)“); v **Nejnižší stav za období** i nejnižší # s datem (# se počítá od poloviny října – v nadpisu „# od …“). Tabulka po dnech má sloupec **Min #**. Hlídač ukládá i nejvyšší # dne (`hq_max`), dopočte se z bodů za posledních 14 dní.

## 3.87 – 17. 10. 2026
- **Oprava výroby „Dnes“:** v 5 ráno ukazovala 0,89 kWh, i když ještě nesvítilo. Denní počítadlo regulátoru se nenuluje o půlnoci, takže po půlnoci ještě hlásí starou hodnotu a hlídač ji připsal k novému dni. Teď: před východem slunce je výroba 0; potom se počítá od poslední hodnoty před východem (a když se počítadlo vynuluje, od nuly). Stejně se znovu přepočítá celá historie výroby ze Solar Guardianu (dny po slunečném dni mohly mít výrobu přičtenou z předchozího dne).

## 3.86 – 17. 10. 2026
- **Flip 1.3.11 – Victron po zavření aplikace:** výsledky Bluetooth skenu Android doručuje jen aplikaci, která smí polohu. Služba Flipu byla jen typu „připojené zařízení“ – s polohou „jen při používání“ o ni přišla, jakmile se aplikace zavřela (proto po instalaci Victron jednou šel a pak už ne). Teď je služba i typu **„poloha“** (z otevřené aplikace se to obnoví vždy při jejím otevření). Když to Android z pozadí nedovolí, zapíše to do Deníku.
- V aplikaci Flipu stav **„✓ Poloha: Povolit vždy“** / „⚠ Poloha není Povolit vždy“ a tlačítko, které otevře nastavení aplikace (Oprávnění → Poloha → Povolit vždy). Řádek „Victron – záložní hledání“ v Deníku uvádí i stav polohy.

## 3.85 – 16. 10. 2026
- Dlaždice Solární baterie: napětí a nabití # **pod sebou** (vedle sebe se pletly).

## 3.84 – 16. 10. 2026
- Dlaždice Solární baterie: **nabití # stejně velké jako napětí** vedle V (např. „12,74 V  86 #“; pod 50 # oranžově, pod 30 # červeně). Z řádku „nabití“ zmizelo, zůstalo tam jen % regulátoru.

## 3.83 – 16. 10. 2026
- **Flip 1.3.10 spouští hlídače sám po každém měření** (každých ~10 min): data na webu i hodinkách jsou pak čerstvá za 2–3 min místo 30–45 min (dřív čekal Flip i hlídač každý na svůj termín). V Nastavení Flipu nové pole **GitHub token** (stejný jako na webu u ⚡ Načíst). Bez tokenu funguje jako dřív. Probuzení z webu (⚡ Načíst) hlídače znovu nespouští – ten už běží.
- **Hodinky 1.8: ťuknutí na dlaždici = změřit hned.** Hodinky pošlou Flipu „hodinky“ (ntfy `…-wake`), Flip změří a spustí hlídače; dlaždice ukáže „⏳ měří se…“ a do 5 min se obnovuje každou minutu, než přijdou nová data. Nejvýš jednou za 2 min. Když Flip spí / je bez internetu, nic se nestane a dlaždice ukáže data z dalšího běhu.

## 3.82 – 16. 10. 2026
- **Hodinky 1.7:** nabití # na dlaždici jako samostatný výrazný řádek pod napětím (menší než V, větší a tučný oproti ostatnímu; pod 50 # oranžově, pod 30 # červeně). Hlídač posílá `hq` zvlášť (ve stavu už ne).

## 3.81 – 16. 10. 2026
- **Flip 1.3.9:** vrácen poslech Victronu jako do 1.3.6 – v 1.3.7 se sken restartoval po každém měření a příjem na pozadí se tím zhoršil (Android sken spuštěný se zhasnutým displejem nemusí rozběhnout); intenzivní hledání zase 20 s. Zůstává z 1.3.8: oprávnění poloha „Povolit vždy“, záložní hledání bez filtru se záznamem do Deníku, zásuvky v Deníku podle čísla. Obsahuje vše z 1.3.4–1.3.6 (fronta, probuzení z aplikace, čerstvá jména zásuvek).

## 3.80 – 16. 10. 2026
- **Upozornění na nabití #:** pod **50 #** (baterie rychle stárne – omez odběr / přepni na River) a pod **30 #** (hrozí poškození); každé jednou, znovu až po nabití nad 60 #. Nastavení `hash_upozornit`.
- Graf Nabití #: čárkovaná hranice s popiskem „50 #“
- Hodinky (dlaždice): místo % regulátoru nabití **#** („86 # · nabíjí“); komplikace dál ukazuje napětí

## 3.79 – 16. 10. 2026
- Nabití #: **100 # = přechod regulátoru do Float**, i když tam vydrží jen chvíli (dřív aspoň 30 min) – je to nejlepší stav, jaký máme. Platí i pro test kapacity.

## 3.78 – 16. 10. 2026
- **Oprava Nabití #:** ve Float ukazovalo 40 # – kotva „nejlepší stav za 7 dní“ se při dopočtu historie (díry v datech, odhadnutý odběr) rozjela vysoko. Teď se každý okamžik vztahuje k **nejbližšímu skutečnému plnému nabití** (Float ≥ 30 min): po něm kolik ubylo, před ním kolik do plného chybělo (do 3 dnů) – i dnešní ráno se tak srovná podle dnešního Floatu. „Nejlepší stav“ jen jako nouzovka za 2 dny. Přepočítává se z bodů při každém běhu. V detailu: „Float od …, plná se počítá od …“.

## 3.77 – 16. 10. 2026
- **Graf Nabití # je v detailu solární baterie první**, s čárkovanou hranicí **50 #** (doporučená spodní hranice pro AGM) a 100 #. Pro Rok / Vše graf **nejnižšího # každého dne** (ukládá se od 16. 10. 2026).
- Výklad: kdy je baterie „prázdná“ – měnič vypíná při ~11,6 V (≈ 10–20 #), pro životnost AGM nejít pod 50 #.

## 3.76 – 16. 10. 2026
- **Kapacita baterie se testuje sama:** jednou denně ráno (hodinu po východu), když byla baterie předchozí den skutečně plná (Float ≥ 30 min) a přes noc z ní ubylo aspoň 20 Ah (do ~85 % podle napětí). Nabití ráno z klidového napětí AGM (opraveno o pokles odběrem), kapacita = odebrané Ah ÷ ubylý podíl. Od 2 úspěšných testů se pro # a předpovědi bere jejich medián (dřív jen Zdraví baterie / štítek). Výsledky testů ve výkladu detailu baterie, zdroj kapacity u grafu Nabití #.

## 3.75 – 16. 10. 2026
- **Nabití # (spočítané z Ah):** vedle % regulátoru (z napětí) nový údaj se značkou **#**. Počítá ampérhodiny – co do baterie přiteklo z regulátoru (účinnost nabíjení ~90 %) a co odteklo do měniče (zásuvka 220 V + ztráty + vlastní spotřeba + desulfátor). **100 #** = baterie skutečně plná (Float aspoň 30 min); když plná nebyla, nejlepší stav za posledních 7 dní. Při každém plném nabití se srovná. Kapacita ze Zdraví baterie; v detailu i odebrané Ah. Dlaždice: „72 % · 86 #“, detail: řádek v Teď, graf **Nabití #**, výklad.

## 3.74 – 16. 10. 2026
- **Okno EcoFlow ukazuje nabíjení:** v řádku Teď nový řádek **Nabíjení ze soláru** (zásuvka 8: nabíjí / vypnuto, a kterou River – pozná se z názvu zásuvky, např. „(8) nabíjení River malý“); River při běžícím generátoru „nabíjí se z generátoru“, při zapnuté zásuvce 8 „nabíjí se ze soláru“. Na časové ose řádek **Ze soláru**, v tabulce doba nabíjení ze soláru (dnes / období). Kolik energie šlo do které River, ukáže až EcoFlow.
- Hlídač ukládá do bodů, kdy byla zásuvka nabíjení ze soláru zapnutá (`rc`).

## 3.73 – 16. 10. 2026
- **Nabíjení River ze soláru jen ve Float** (nastavení „Nabíjet River už v Boostu“ vypnuto): solární baterie se vždy dobije úplně, i za cenu ztráty přebytku. Když je River zapnutá a regulátor je v Boostu, automatika ji vypne.

## 3.72 – 16. 10. 2026
- **Automatika River v Boostu přísnější:** nabíjení River se v Boostu vypne, jakmile napětí klesne o 0,15 V pod nabíjecí (dřív až pod ~13,55 V) – to znamená, že panely nestačí na baterii i River a baterie by nedostávala plný proud. Solární baterie má vždy přednost.

## 3.71 – 16. 10. 2026
- **Flip 1.3.8 – Victron:** test Bluetooth (displej svítí) měnič vidí, poslech na pozadí ne. Aplikace teď umí oprávnění **poloha „Povolit vždy“** (nastavit ručně: Nastavení → Aplikace → Chata brána → Oprávnění → Poloha → Povolit vždy) – Android pak doručuje vysílání Bluetooth i aplikaci na pozadí. Když filtrovaný poslech nic nechytí, zkusí Flip 15 s hledání **bez filtru** (jako Test Bluetooth) a zapíše do Deníku, jestli svítil displej a co viděl – pozná se, kde je příčina.
- **Flip: zásuvky v Deníku podle našeho čísla** „(8) …“, ne podle IP. Zásuvky, které odmítají přihlášení (401), číslo prozradit nemůžou – Deník napíše, ať se v Tapo zapne „Kompatibilita s třetími stranami“.

## 3.70 – 16. 10. 2026
- Hlavička kratší, tři řádky bez slova „před“: „Regulátor 2 min“, „Victron 1 h 7 min“, „Flip 3 min · 54 % ⚡“. Baterie Flipu: nabíjí = zelená s ⚡, nenabíjí = bílá, 20 % a méně = červená.

## 3.69 – 16. 10. 2026
- Dlaždice River v řádku Teď se jmenuje **EcoFlow** (tři River a generátor)
- Hlavička: tři řádky stejného tvaru – **Regulátor: před x min**, **Victron: před y min** (oranžově, když přes hodinu nic), **Flip: před z min · baterie %**

## 3.68 – 16. 10. 2026
- **Okno River – výjimka z „grafy napřed“:** pod přepínačem období je nahoře tabulka čísel. Sloupec **dnes** je vždy, druhý sloupec se řídí přepínačem: Dnes → včera, 48 h, 7 dní, rok, celkem (součty kWh). Navíc řádek River celkem a počet běhů generátoru. Grafy až pod ní.

## 3.67 – 16. 10. 2026
- River žlutý opravdu žlutý (na tmavém pozadí byl oranžový) – vlastní barva `--rvy`

## 3.66 – 16. 10. 2026
- Barvy River podle jména: **žlutý = žlutá, červený = červená, malý = modrá**; generátor fialová (aby se nepletl s červenou)

## 3.65 – 16. 10. 2026
- **Okno River (dlaždice v řádku Teď):** 4 zařízení – tři River a generátor, záložky na dlaždici se stavem teď (napájí chatu / napájí spotřebič / nabíjí se / nic nedělá; generátor běží / neběží). Detail: Teď (všechna 4 zařízení), **Co se dělo** (časová osa – kdy která River napájela a kdy běžel generátor), Z River do chaty, každá River zvlášť, Generátor, Nabití a Nabíjení River (připravené – ukážou se, až poběží EcoFlow), Běhy generátoru, Čísla (dnes / včera / ⌀ 7 dní), Výklad. Pro Rok / Vše sloupce kWh po dnech.
- **Dlaždice Z River** ukazuje jen spotřebu (bez „teď nenapájí“)
- Hlídač pošle jednorázovou **připomínku**, až poprvé dorazí data z EcoFlow (ovládání nabíjení a optimalizace generátoru – `docs/napady.md`)

## 3.64 – 16. 10. 2026
- **Flip 1.3.7 – Victron:** poslech Bluetooth se po každém měření spustí znovu (Android/Samsung dlouho běžící sken na pozadí potichu utlumí – výsledky pak chodily jen, když skenovala jiná aplikace, např. VictronConnect); když nic nechytí, intenzivní hledání 40 s (dřív 20 s)
- Lišta „K řešení“: **Victron neposílá** (od …), když z měniče přes hodinu nepřišla data, i když Flip jinak posílá

## 3.63 – 16. 10. 2026
- **Odběr navíc se potvrzuje průměrem:** 16. 10. v 9:57 přišlo upozornění „za měničem 146 W“, ale graf zásuvky 220 V v aplikaci Tapo celé ráno nepřekročil ~70 W – jedno okamžité měření bylo mimo. Teď se z počítadla energie zásuvky (stejné, ze kterého kreslí graf Tapo) spočítá průměr za posledních ~10 min (dvě poslední zprávy Flipu); upozornění přijde, jen když odběr navíc ukazuje i průměr. Velký odběr (≥ 300 W okamžitě) se hlásí hned jako dřív. Zahozená špička se zapíše do Deníku.
- Upozornění uvádí i průměr za posledních ~10 min

## 3.62 – 16. 10. 2026
- **Flip 1.3.6 – hodnoty zásuvek vždy ke správné zásuvce:** jméno zásuvky se dřív bralo z mezipaměti podle IP adresy (až hodinu staré). Když se po restartu routeru adresy přeházely, naměřené W se mohly připsat jiné zásuvce – web a upozornění pak ukazovaly jinou hodnotu než aplikace Tapo. Teď se jméno čte ze zásuvky při každém měření, číslo zásuvky rozhoduje podle něj (ne podle staré mapy adres) a při nesouladu Flip zásuvky znovu vyhledá. Posílá i otisk zařízení (`d`).
- Upozornění na odběr navíc uvádí, která fyzická zásuvka 220 V hodnotu hlásila (jméno, IP, otisk zařízení) – pro kontrolu s aplikací Tapo.
- (3.61: vysvětlení přes nabíjení River bylo chybné – River nebyl zapojený. Úprava upozornění tam zůstává jen pro případ, že zásuvka 8 je opravdu zapnutá.)

## 3.61 – 16. 10. 2026
- **Odběr navíc a nabíjení River:** zásuvka 8 (nabíjení River ze soláru) je za měničem a neměří – když je zapnutá, celé nabíjení se jevilo jako „odběr navíc“. Když ji ovládá automatika (zapnutá nebo právě vypnutá – Flip povel provede až při dalším měření), upozornění se neposílá; automatika ji při vybíjení vypne sama. Bez automatiky upozornění přijde s poznámkou, že je zapnutá zásuvka nabíjení River.
- Upozornění na odběr navíc vypíše i **měřené zásuvky** v tu chvíli a čas měření

## 3.60 – 16. 10. 2026
- **Nouzové spuštění Flipu z aplikace:** tlačítko ⚡ Načíst teď kromě hlídače probudí i Flip – změří a odešle hned, nečeká na svůj 10min budík. Hlídač počká na jeho data (nejvýš ~2 min) a teprve pak je zpracuje.
- **Flip 1.3.5:** drží trvalé spojení na ntfy téma `<téma>-wake`; po zprávě změří hned (nejvýš 1× za minutu). Bez internetu se spojení obnovuje každých 30 s. Obsahuje i frontu z 1.3.4.

## 3.59 – 16. 10. 2026
- **Flip 1.3.4 – nic se neztratí při výpadku internetu:** když se zpráva nepodaří odeslat (router / 4G na chvíli bez spojení), Flip to za 20 s zkusí znovu a pak ji uloží do fronty (až ~1 den); při dalším odeslání pošle nejdřív frontu. Každá zpráva nese čas měření (`ts`), hlídač ji zařadí na správné místo. Probuzení telefonu prodlouženo na 4 min (hledání zásuvek se do 2 min nemuselo vejít).
- Hlídač: zprávy Flipu řadí podle času měření; doplňování z historie regulátoru za posledních 6 h (dřív 3 h) – pro případ, že GitHub hlídače delší dobu nespustí

## 3.58 – 16. 10. 2026
- **Hodnoty v grafech po ťuknutí:** bublina s hodnotou byla v detailech schovaná pod oknem (byla vidět jen svislá čára). Teď je nahoře a na telefonu zůstane, dokud neťukneš jinam nebo neposuneš stránku.
- **Bodový graf nejnižšího napětí:** přímo v grafu je napsaná poslední hodnota a nejnižší noc se zátěží (hodnota + datum)
- Časy v bublinách „dnes 13:30“, „včera 06:40“, jinak „14. 10. 13:30“ – bez dnů v týdnu

## 3.57 – 15. 10. 2026
- **Díry v datech z Flipu se doplní zpětně:** hlídač (plánované spouštění GitHubu) běží často jen po 30–45 min místo 10. Data regulátoru se doplňovala z historie Solar Guardianu už od 3.47, ale zásuvky, odběr a napětí Victronu se ukládaly jen při běhu. Teď se při každém běhu projdou všechny zprávy Flipu za posledních 12 h (ntfy je drží) a doplní se do mezer – k bodu regulátoru ze stejné chvíle, jinak jako samostatný bod.

## 3.56 – 15. 10. 2026
- **Zpět gestem / tlačítkem telefonu** zavře otevřený detail (i zásuvku, kabely, nastavení) a vrátí na hlavní stránku – dřív aplikace zmizela

## 3.55 – 15. 10. 2026
- **Stav solární baterie rozlišuje fáze nabíjení** (dlaždice i hodinky): **Nabíjí se** (Boost pod ~14,1 V, plný proud) · **Dobíjí se** (Boost nad 14,1 V – napětí drží, proud klesá; regulátor už ukazuje ~100 %, ale baterie ještě není plná) · **Nabito** (Float). Float se už nikdy neukazuje jako „nabíjí se“.

## 3.54 – 15. 10. 2026
- **Rozdíl napětí regulátor − měnič už není záporný:** napětí Victronu se přiřadí jen k bodu regulátoru ze stejné chvíle (do 2,5 min); dřív se porovnávaly údaje až 20 min od sebe. Od rozdílu se odečte stálý rozdíl kalibrace přístrojů změřený v klidu. Graf se jmenuje **Úbytek napětí na kabelech**, s červenou hranicí upozornění.
- **Upozornění na kabely a spoje:** 🔥 hned, když úbytek přesáhne 0,35 V (jako u natavené pojistky – max 1× za 6 h); 🔧 jednou denně, když odpor cesty regulátor → baterie → měnič za 24 h vyjde nad 20 mΩ. Nastavení `kabely_ubytek_V`, `kabely_odpor_mOhm`.
- Dlaždice Kabely a spoje počítá jen ze spárovaných měření (pár hodin po nasazení se data sbírají)

## 3.53 – 15. 10. 2026
- **Tři pohledy na spotřebu:** Chata celkem → vše; **Ze soláru** → jen doba, kdy chatu napájela solární baterie; **Z River** → jen doba, kdy jela River (chata nebo samostatný spotřebič). Platí pro všechny grafy i tabulku.
- Místo složeného grafu po zásuvkách jen **odběr chaty** (součet) daného pohledu
- **Čísla sedí:** ze soláru + z River = celkem. Denní kWh z počítadel zásuvek, rozdělení na solár / River podle průběhu po 10 min (dřív se dělilo až od nasazení 3.51, proto nesouhlasila); dlaždice Ze soláru / Z River počítají stejně jako detail
- Rozdělení podle skutečných dat od 14. 10. 2026 (noc 14./15. 10. jela chata z River)

## 3.52 – 15. 10. 2026
- **Hlavní okruh chaty jede vždy z jednoho zdroje:** když měnič dodává (> 3 W), všechny měřené zásuvky jsou ze soláru a co zároveň dává River, je samostatný neměřený spotřebič (TV, nabíjení telefonu) → „ostatní z River“. Chata je „na River“ jen když měnič nedává nic a River ano. Místo rozdělování podle poměru výkonu.
- Podle toho i šedé pozadí v grafech, hodinky („River napájí chatu“ jen při přepojené chatě) a dlaždice River („napájí chatu“ / „napájí spotřebič“)

## 3.51 – 15. 10. 2026
- **Spotřeba dnes:** nahoře dlaždice **Chata celkem** (kWh dnes, W teď), pod ní **Ze soláru** (měřeno na zásuvce 220 V + řádek „vč. ztrát“ měniče) a **Z River**
- **Detail Spotřeba** (rozklik kterékoli z nich nebo Spotřebičů):
  - **Co bralo kdy** – složený graf: lednice, Wi‑Fi, další zásuvky a „ostatní (neměřené)“; šedé pozadí = chata na River. Rok / Vše = sloupce kWh po dnech
  - **220 V**: změřeno na zásuvce + kolik to vzalo z baterie (+12 % ztráty měniče, měnič naprázdno, desulfátor)
  - Každá zásuvka zvlášť (W; pro delší období kWh po dnech rozdělené ze soláru / z River), pak **Ostatní (neměřené)** = celkem − měřené zásuvky
  - Tabulka: dnes / včera / ⌀ 7 dní, u každého ☀ ze soláru a R z River; výklad dole
- Hlídač: spotřeba každé zásuvky se dělí na solár / River podle výkonu obou zdrojů v tu chvíli (`days.tps`) – od 15. 10. 2026
- Historie: 220 V, lednice a Wi‑Fi se ze staré historie (uložené pod IP adresou) jednou přejmenují na nová čísla podle starého jména; ostatní zásuvky od 14. 10. 2026
- Desulfátor (JCP‑2‑ABC, max 0,02 A ≈ 0,25 W) přičten ke stálému odběru z baterie (`desulfator_W`)

## 3.50 – 15. 10. 2026
- Noci na River se rozpoznávají až **od 15. 10. 2026** (nastavení `river_noci_od`). Dřív v noci River nejel a jeho zásuvky sloužily jinak → všechny starší noci = solární baterie se zátěží.

## 3.49 – 15. 10. 2026
- **Noci na River se nemíchají s nocemi na solární baterii:** u každého dne se pozná, jestli ~6 h před nejnižším napětím chatu napájela solární baterie (odběr za měničem), nebo River (baterie bez zátěže). Zdroj: body hlídače, starší dny hodinová spotřeba zásuvky měniče z Tapo.
  - Bodový graf: ● plný = noc se zátěží (spojené čarou – trend vybíjení), ○ šedý prázdný = noc na River (nesrovnatelné, mimo čáru); v bublině popis
  - Graf napětí: kroužek minima dne šedý, když byla noc na River
  - „Nejnižší stav za období“ počítá napětí jen z nocí se zátěží; u Dnes / Včera poznámka „(noc na River)“

## 3.48 – 15. 10. 2026
- **Čas nejnižšího napětí dne:** v bublině bodového grafu („min 12,31 V v 06:40“) – hned je vidět, jestli to bylo ráno (stav baterie), nebo přes den (spotřebič)
- **Graf napětí:** nejnižší bod každého dne označený červeným kroužkem s hodnotou – stejné číslo jako v bodovém grafu
- Hlídač jednou doplní body za celých 14 dní z historie Solar Guardianu a dnešní minimum přepočítá jen z měření

## 3.47 – 15. 10. 2026
- **Nejnižší napětí dne sedí s grafem napětí:** dřív se do něj počítal i vlastní údaj regulátoru, který chytá okamžité propady (rozběh lednice, měniče) a nuluje se až po setmění – v grafu (body po 10–40 min) ten moment nebyl. Teď min/max dne jen z měření; historie se jednou znovu projde. Okamžitý propad regulátoru je v bublině bodového grafu pro informaci.
- **Hustší graf:** mezi běhy hlídače (v noci i po 30–40 min) se body doplní z historie Solar Guardianu (~10 min)
- **Napětí:** Victron čárkovaně nad regulátorem + nový graf **rozdílu napětí regulátor − měnič** (úbytek na kabelech)
- Při otevření aplikace „Načítám data z chaty… N s“ místo černé obrazovky

## 3.46 – 15. 10. 2026
- **Detail Solární baterie přeskládaný:** nahoře grafy, pod nimi číselné údaje, dole výklad
- Pořadí grafů: do/z baterie (sčítací) → výkon panelů → napětí → odběr z baterie → nejnižší napětí každého dne (body) → výroba
- **Napětí v jednom grafu:** regulátor (modře) a měnič Victron (oranžově); v bublině i jejich rozdíl
- Zpět **bodový graf nejnižšího napětí dne** (bod = den, v bublině i nejnižší % a nejvyšší napětí)
- Pryč: graf nabití % (je to jen přepočet napětí regulátorem), samostatné grafy nejnižšího / nejvyššího napětí a nabití dne

## 3.45 – 15. 10. 2026
- **Dlaždice Solární baterie** (hlavní stránka): napětí, stav (Nabíjí se · Boost / Vybíjí se / Nabito · Float / V klidu) a 3 údaje – nabití % (regulátor), panely W, odběr z baterie W. Žádný výklad; jen u akutního stavu (regulátor mlčí, pod 12,2 / 12,0 V, odběr navíc) blikající ❗.
- **Detail Solární baterie** – nejdřív data, pak grafy, výklad až dole:
  - Teď (napětí, %, panely, odběr, do/z baterie, stav, regulátor, teplota, Victron) · Dnes · Včera (nejnižší/nejvyšší napětí i nabití) · Nejnižší stav za 7 dní / 30 dní / rok / celou historii (s datem)
  - Grafy podle důležitosti: výkon panelů → odběr z baterie → do/z baterie (bilance se ztrátami měniče) → napětí → nabití % → nejnižší napětí dne → **nejnižší nabití dne** → nejvyšší napětí dne → výroba po dnech / měsících
  - Když chata jede z River, grafy to ukazují šedě; odběr ze solární baterie je pak jen měnič (vypnutý = 0 W), spotřeba River se sem nepočítá
- Hlídač: denní **nejnižší a nejvyšší nabití (%)** se ukládá a jednorázově se doplní z historie Solar Guardianu (po měsících zpět, jako napětí)

## 3.44 – 15. 10. 2026
- **Hodinky – River jako zdroj i bez EcoFlow:** dlaždice se dřív přepnula na River jen podle dat z EcoFlow (ta zatím nechodí), proto celou noc ukazovala solár. Teď se River pozná i ze zásuvky na jejím výstupu (zasuvky_river, odběr > 3 W): „🔋 River malý · 45 W / od 22:10 · 0,42 kWh“. Až půjde EcoFlow, přibude % a do kdy vydrží.
- Hodinky: „🏠 W“ = odběr celé chaty (solár + River), ne jen za měničem
- Web, dlaždice Noc: když chatu napájí River a % neznáme, ukáže kterou River a kolik dodala

## 3.43 – 15. 10. 2026
- **Flip 1.3.3:** po hledání v síti se zahodí staré relace se zásuvkami (hledání se přihlásilo znovu a zásuvky staré relace zrušily → „HTTP 403“ a 0/14); při HTTP 403/401 se zásuvka hned zkusí znovu s novým přihlášením; ruční seznam adres se používá jen, když hledání nic nenajde (dřív se míchaly staré neplatné adresy → „6/14 (7 vypnuté)“)
- Spotřebiče: jen zásuvky pojmenované „(N) …“ nebo živé, bez starých záznamů podle IP

## 3.42 – 14. 10. 2026
- **Hlavní stránka po vrstvách:**
  - **Teď:** Solární baterie · River (stav: která napájí chatu a kolik W; % nabití až z EcoFlow)
  - **Výroba dnes:** Solár (kWh, teď W, kolik šlo do River automatikou, předpověď) · Generátor (kWh ze zásuvky nabíjení z generátoru, běží / naposledy, do kterých River – až z EcoFlow)
  - **Spotřeba dnes:** Ze solární baterie (měnič − nabíjení River) · Z River (celkem a po každé River, ● napájí teď)
  - **Spotřebiče:** každá zásuvka, která není zdroj – dnes kWh a teď W (lednice, router…)

## 3.41 – 14. 10. 2026
- **Flip 1.3.2 hlásí, jestli je na Wi‑Fi.** Po restartu routeru se Flip umí přepnout na mobilní data a pak nevidí zásuvky (14. 10. se to stalo). Hlídač pošle notifikaci „📶 Flip není na Wi‑Fi chaty“ a web to ukáže v liště k řešení.
- Flip 1.3.1: hledání zásuvek zapisuje do záznamu výsledek (sítě, kolik adres odpovídá, kolik zásuvek Tapo, chyby)

## 3.40 – 14. 10. 2026
- Hlídač sám převede zásuvku na číslo z jejího jména („(3) (R) …“ → 3), i když Flip pošle starou IP – funguje se starším Flipem i s ručním seznamem adres

## 3.39 – 14. 10. 2026
- Zásuvky přenastaveny na čísla z názvů (Flip 1.3): (1) měnič 220, (2) River žlutý, (3) River červený, (4) lednice, (5) wifi router, (6) malá River, (7) nabíjení z generátoru, (8) nabíjení River ze solár (automatika)

## 3.38 – 14. 10. 2026
- **Historie přímo ze zásuvek:** zásuvka Tapo si sama pamatuje hodinovou energii. Flip 1.3 ji z každé měřicí zásuvky pošle jednou denně a hned, když se zásuvka znovu objeví (generátor naskočil) – 7 dní zpět. Hlídač podle ní **opraví denní součty** zásuvek a **doplní / opraví běhy generátoru**, i když je Flip nezachytil (v seznamu „z historie zásuvky“ / „opraveno podle zásuvky“).
- Rychlé 30s hlídání z verze 3.37 zrušeno (Flip není na nabíječce, Android by ho stejně uspal). Pro přesný konec stačí před vypnutím generátoru dát na Flipu „Odeslat teď“.
- Flip si pamatuje i zásuvky, které při hledání v síti neměly proud; u zásuvky, která se znovu objeví, posílá čas objevení, a když zmizí, ještě 40 min poslední stav počítadla a čas zmizení.

## 3.36 – 14. 10. 2026
- **Flip 1.3: zásuvky podle čísla ve jménu, ne podle IP.** Flip sám prohledá síť (při spuštění, každých 6 h a když zásuvka zmizí), najde všechny zásuvky Tapo a pozná je podle čísla v první závorce jména v aplikaci Tapo – „(3) (R) River žlutý“ = zásuvka 3. Router může přidělovat adresy, jak chce. V Nastavení hlídače se pak zásuvky zadávají tímto číslem. Bez čísla ve jménu platí konec IP adresy jako dřív. Ruční seznam adres na Flipu dál funguje (a určí i další podsíť k prohledání).
- Web: jména zásuvek bez úvodních závorek, u zásuvky vidět číslo a IP

## 3.35 – 14. 10. 2026
- Zásuvky River přenastaveny na .188 (žlutá), .170 (červená), .166 (malá) – zásuvky dostaly od routeru nové adresy
- Dlaždice River řekne, když Flip zásuvku River nečte („? R3 · Flip zásuvku .165 nečte – přidej ji na Flipu“), a upozorní na zásuvky s „River“ v názvu, které nejsou přiřazené v Nastavení

## 3.34 – 14. 10. 2026
- **River podle zásuvek Tapo** (každá River má svou zásuvku na výstupu): dlaždice River má vždy záložky pro všechny River (● svítí ta, která právě napájí), ukazuje okamžitý výkon a „↑ dnes“ dodanou energii, i když EcoFlow data nechodí; % a nabíjení z EcoFlow, když jsou
- Spotřeba chaty: „teď: solár 30 W + R1 65 W“ – vidět, když chatu napájí víc zdrojů naráz; po zdrojích ze zásuvek (● = právě napájí)

## 3.33 – 14. 10. 2026
- **Pevná struktura hlavní stránky** – dlaždice se už nepřeskupují, mění se jen jejich obsah:
  - hlavička: vlevo čas dat z regulátoru a baterie Flipu, vpravo Načíst · ↻ · ⚙
  - tenká lišta **„Nic k řešení“ / „N věcí k řešení“** jen pro mimořádné věci (regulátor nebo Flip mlčí, Flip se vybíjí, baterie pod alarmem, odběr navíc, River skoro prázdná, vadné spoje…); ťuknutím podrobnosti. Pravidelné věci (noc, zítřek) tam nejsou
  - **Teď:** Solární baterie · River se záložkami pro každou River (● svítí = napájí nebo se nabíjí, šedá = vypnutá; i vypnutá ukáže poslední % a dnešní ↓ nabito / ↑ dodáno)
  - **Dnes:** Spotřeba chaty (celkem + solár + každá River) · Výroba a nabíjení (slunce → baterie, slunce → River, generátor, do River celkem)
  - **Výhled:** noc, zítřek · Uplynulé · Dlouhodobě – pevné pořadí
- Hlídač počítá pro každou River denní energii: nabito a dodáno (z EcoFlow), první a poslední %

## 3.32 – 14. 10. 2026
- **Záznam běhů generátoru:** hlídač si pamatuje každý běh (od–do, kolik dodal přes zásuvku Tapo, River z → na %, nabito kWh, účinnost). Na hlavní stránce dlaždice „⛽ Generátor běží“ a po vypnutí „poslední běh …“ ještě 36 h; ťuknutím seznam všech běhů. Po skončení běhu notifikace „⛽ Generátor doběhl“ se souhrnem.

## 3.31 – 14. 10. 2026
- **Generátor a nabíjení River na hlavní stránce:** když generátor dodává (zásuvka Tapo generátoru) nebo je online v EcoFlow, nebo když se River nabíjí mimo automatiku, nahoře se objeví dlaždice „⛽ Generátor běží / River se nabíjí“ – výkon, % River, za jak dlouho bude plná, kolik dnes dodal generátor. Dřív to bylo schované jen v detailu baterie.

## 3.30 – 14. 10. 2026
- **Baterie Flipu nahoře na stránce:** „📱 Flip 64 % · ⚡ nabíjí se“ / „nenabíjí se!“ (oranžově), pod 20 % červeně, a když Flip mlčí, „mlčí před …“
- **Notifikace po stupních** 50, 30, 20, 10 a 0 % (když se nenabíjí) – každý stupeň jednou, po nabití znovu; od 20 % vyšší priorita. Nastavení `telefon_upozornit`
- Notifikace „Brána neposílá data“ řekne, kolik % měl Flip naposledy a jestli se nabíjel (vybitý Flip vs. jiná příčina)

## 3.29 – 14. 10. 2026
- **Generátor EcoFlow Smart Generator** (SN „DG…“) z účtu EcoFlow se už nepočítá jako River (nepletl by výdrž River ani automatiku). Na webu v sekci River vlastní karta „⛽ … (EcoFlow)“ s online stavem a rozbalovacím seznamem všeho, co generátor posílá – podle toho se pak udělá pořádná dlaždice (výkon, palivo, olej, motohodiny).

## 3.28 – 14. 10. 2026
- Regulátor mlčí: místo jedné „diagnózy“ seznam možných příčin (zaseknutý Wi‑Fi modul regulátoru, vypadlá Wi‑Fi / router, regulátor bez napájení, výpadek cloudu) a tip „vypni a zapni Wi‑Fi modul regulátoru“; když je router na zásuvce Tapo, řekne, jestli má proud

## 3.27 – 14. 10. 2026
- **Regulátor neposílá data:** poplach už po **30 min** (dřív 120). Notifikace řekne, od kdy mlčí a proč nejspíš: když Flip posílá, internet na chatě jde → regulátor nemá napájení z baterie (pojistka, kabel) nebo vypadl Wi‑Fi modul; přidá napětí z Victronu. Když se zase ozve, přijde „Regulátor zase posílá data“.
- Web při mlčícím regulátoru: červený verdikt „Regulátor neposílá data – údaje níže nejsou aktuální“, červená hlavička „Regulátor mlčí od dnes 12:06 – jeho údaje jsou STARÉ“, dlaždice baterie ukazuje aktuální napětí z Victronu a zvlášť poslední (staré) z regulátoru.

## 3.26 – 14. 10. 2026
- **River jako zdroj chaty:** hlídač pozná, která River teď chatu napájí (výstup EcoFlow > příjem), a spočítá, na jak dlouho vydrží při průměrném odběru za poslední 3 h (kapacita 768 Wh, rezerva 5 %, ztráty měniče River ~10 % – vše v Nastavení).
  - Web: nahoře široká dlaždice **„River 2 Pro – napájí chatu“** (%, výdrž v hodinách, „Do zítřejšího rána vydrží – zítra ráno ~35 %“ / „Vybije se dnes ~23:40 – do zítřejšího rána nevydrží“); dlaždice noci počítá s River; baterie se jmenuje „Solární baterie teď“
  - Notifikace večer: „🔋 River do zítřejšího rána nevydrží“ (jednou za noc)
  - Hodinky (dlaždice): „🔋 River 62 % · ~10 h / do zítra 3:40“ místo předpovědi solární baterie – bez nové verze aplikace v hodinkách; komplikace dál ukazuje napětí

## 3.25 – 14. 10. 2026
- Dlaždice Baterie teď při odběru navíc už neradí „vypni River“ naslepo: ukáže rozpad (za měničem X W: lednice, světla/kamery/wifi, River) a „Co dalšího je zapnuté? Odpoj to“. Když se opravdu nabíjí River, napíše to zvlášť (automatika ho při vybíjení vypne sama). Nabíjení River se do „navíc“ nepočítá.

## 3.24 – 14. 10. 2026
- **Rozbor nocí z historie:** hlídač si z historie regulátoru (Solar Guardian: napětí, proud, režim, teplota baterie) a z hodinové spotřeby zásuvky za měničem (Tapo) spočítá posledních **90 nocí** (`nh`) – večerní napětí, ranní minimum, kolik Ah regulátor přes den dodal a kolik z toho čistě zůstalo v baterii, od kdy byla ve Float, kolik se přes noc odebralo, délka noci, teplota. Karta 🔎 tak porovnává posledních 5 nocí s obdobím, kdy to bylo v pořádku (ne jen s 14 dny vlastních měření). Načítá se postupně, plně za ~1 h.

## 3.23 – 14. 10. 2026
- **🔎 Proč je ranní minimum takové** (detail noci z dneška na zítřek i noci ze včerejška na dnešek): porovná posledních 5 nocí se staršími (14 dní podrobných měření) a vypíše, co se změnilo – jak moc se baterie přes den nabila (čistý přítok Ah, výroba, Float), kolik se přes noc odebralo (Ah, W, lednice, světla/kamery/wifi, délka noci), jak rychle napětí klesá na 10 Ah a teplota baterie. Pod tím tabulka po nocích.

## 3.22 – 14. 10. 2026
- „Odběr navíc“ zase hned při první kontrole (bez čekání na 2 běhy – radši falešný poplach než vybitá baterie, třeba při 600 W)
- Když zásuvka lednice nepošle hodnotu, počítá se s lednicí naplno (**80 W**, Nastavení → „Lednice naplno“), ne s 0 W. Notifikace pak píše „lednice neměřená – počítám ~80 W“
- Potvrzeno z notifikace 14. 10. 8:43: „běžně ~13 W“ = lednice chyběla, 66 W za měničem byl běžící kompresor

## 3.21 – 14. 10. 2026
- **Falešný poplach „Odběr navíc“:** když zásuvka lednice zrovna neposlala hodnotu (chyba čtení), brala se lednice jako 0 W a běžící kompresor (~60 W) se hlásil jako odběr navíc. Teď se bez platného měření lednice nic nepočítá, poplach přijde až když odběr navíc trvá **2 kontroly po sobě** a notifikace i Deník ukazují celý rozpad: měnič = lednice + běžně + navíc

## 3.20 – 14. 10. 2026
- **Jedno pravidlo pro čas:** ráno / noc / večer / den se všude píše vždy s *dnes / zítra / včera* (nebo *dnešní / zítřejší / včerejší*), žádné názvy dní v týdnu vedle toho. Platí pro dlaždice, verdikt, detaily, kartu Počasí, Nastavení, notifikace i hodinky.
  - Noci se jmenují oběma dny: **Noc z dneška na zítřek** (přes den a večer), **Noc ze včerejška na dnešek (běží)** (po půlnoci do východu), v Uplynulých **Noc ze včerejška na dnešek**
  - Napětí „12,11 V zítra ráno“, texty „Do zítřejšího rána vydrží“, „Zítra ráno bude baterie slabá“, „Včera večer 12,54 → dnes ráno 11,98 V“, „Od dnešní půlnoci chata spotřebovala…“
  - Notifikace: „Baterie do zítřejšího rána nejspíš nevydrží“, „měnič se vypne zítra ~3:40“; hodinky „🌙 zítra ráno ~12,2 V ✓“
- Opraveno: karta Počasí psala u varování den, *po kterém* je ráno slabé, místo dne toho rána; pod sloupcem dne je teď napětí **ten den ráno**
- Opraveno: večerní souhrn psal u zítřka napětí „ráno pak“ z pozítřího rána – teď „zítra ráno … · pozítří ráno …“

## 3.19 – 14. 10. 2026
- Noci se jmenují podle rána: **Noc na čtvrtek**, **Minulá noc (na středu)**; napětí „V čt ráno“, text „Zítra (čt) ráno bude baterie slabá“ – žádné „ráno“ bez určení dne

## 3.18 – 14. 10. 2026
- **Oddělená minulost a budoucnost.** Dlaždice podle denní doby:
  - **Dnes** – ráno předpověď výroby na dnešek, přes den „vyrobeno zatím z předpovědi“, po západu výsledek dne a bilance; spotřeba vždy „od půlnoci“
  - **Příští noc** – přes den „Dnes v noci“ (odhad ráno podle počasí), po západu přesná předpověď („Dnešní noc“ / „Noc teď“)
  - nová sekce **Uplynulé**: **Minulá noc** (večer → nejníž → ráno, odebráno, předpověď vs skutečnost) a **Včera** (výroba vs předpověď, spotřeba)
- **Noční předpověď se učí:** hlídač si hodinu po západu zapíše očekávané ranní napětí, ráno změří skutečnost a medián rozdílu z posledních 10 nocí opravuje další předpovědi (max ±0,4 V); zpětně doplněno ~12 nocí
- **Oprava spotřeby zásuvek za den:** počítá se z přírůstků počítadla Tapo (počítadlo se nenuluje přesně o půlnoci – dřív se do nového dne přenesla část včerejška, např. 0,95 kWh už v 8 ráno)
- Opraveno: odhad „Dnes v noci“ bral napětí o den později

## 3.17 – 13. 10. 2026
- Detail Baterie teď a Dnes: přepínač i **Rok** a **Vše** – nejnižší a nejvyšší napětí dne a výroba po měsících za poslední rok / celou historii (i minulé roky)

## 3.16 – 13. 10. 2026
- Graf do baterie / z baterie: část pod nulou (vybíjení) červeně, nad nulou zeleně

## 3.15 – 13. 10. 2026
- V detailech vždy nejdřív data, potom vysvětlení (Baterie, Noc, Počasí – sloupce před doporučením, Zdraví baterie – verdikt a graf před vysvětlením)
- Detail Dnes: výroba po dnech / měsících / letech (dlouhodobý přehled)
- Všechny údaje: co zatím není na žádné dlaždici, je označené fialovým rámečkem NEPOUŽITO (odběr teď s údaji Victronu, graf nabití v %, graf odběru z měniče)

## 3.14 – 13. 10. 2026
- Dlaždice Dnes je oranžová, když baterii za den po ztrátách ubylo (jen informace – nepočítá se do „věcí k řešení“)

## 3.13 – 13. 10. 2026
- Detail **Dnes**: přehledné účetnictví energie – výroba, spotřeba chaty (lednice, běžný odběr, navíc), ztráty (účinnost a vlastní spotřeba měniče, nabíjení AGM) a výsledná bilance baterie; dlaždice Dnes říká, kolik baterii po všech ztrátách přibylo / ubylo

## 3.12 – 13. 10. 2026
- Každá dlaždice otevře jen to, co k ní patří (Baterie, Noc, Dnes mají vlastní přehled a grafy s přepínačem Dnes / 48 h / Týden)
- Patička: 🗂 Všechny údaje – kompletní původní přehled, aby se nic neztratilo

## 3.11 – 13. 10. 2026
- **Nová hlavní stránka**: nahoře verdikt (Všechno v pořádku / 1 věc k řešení + co udělat), pod tím dlaždice Teď (baterie, noc, zítra, River, dnes) a Dlouhodobě (kabely a spoje, zdraví baterie, panely, systém). Problémové dlaždice jsou vždy první, barevný proužek ukazuje stav.
- Podrobnosti, grafy a vysvětlení se otevřou až po ťuknutí na dlaždici (detail); Deník v patičce

## 3.10 – 13. 10. 2026
- Upozornění „blíží se zimní provoz“ a karta počasí: místo matoucího „chata potřebuje 1,07 kWh“ rozpad – kolik spotřebuje chata sama, kolik vezme měnič (účinnost + vlastní spotřeba) a kolik ztráty při nabíjení baterie

## 3.9 – 13. 10. 2026
- **Ciferník Chata 1.9 + hodinky 1.6:** horní řádek bere jen komplikaci slunce z aplikace Chata (ikonka podle toho, co přijde); aplikace na hodinkách ukazuje svou verzi
- **Ciferník Chata 1.8:** horní řádek (slunce) se už nepřekrývá s levým subdialem – v editoru se dají spolehlivě vybrat
- **Ciferník Chata 1.7 + hodinky 1.5:** teplota z vlastní komplikace „Chata – teplota venku“ (Open-Meteo, poloha hodinek, jinak chata) – počasí systému na Xiaomi nefungovalo; ikonky východu/západu jsou přímo v ciferníku (obrázek z komplikace se nezobrazoval)
- **Ciferník Chata 1.6 + hodinky 1.4:** u východu/západu ikonka slunce na obzoru s výraznou šipkou (nahoru/dolů) místo šipky v textu (pletla se s jedničkou)
- **Ciferník Chata 1.5:** v úsporném režimu stejný ciferník (bez černého podkladu), jen bez vteřinovky
- **Ciferník Chata 1.4:** realističtější vzhled – tmavší modrý sunburst se světlými a tmavými výsečemi, zapuštěné subdialy s leštěnou obrubou a vrženým stínem, kovové hodinové číslice (kromě míst se subdialy), odlesk sklíčka pod 45° středem, výraznější vteřinovka, široké „zploštělé“ písmo Saira Expanded
- **Ciferník Chata 1.3:** tři větší symetrické subdialy s trojúhelníkem po obvodu a velkým číslem, ikonky místo nápisů, den (PO) a datum rovně pod horními subdialy, nahoře jen nejbližší východ/západ, hodinové čárky na vnějším věnci, diagonální odlesk sklíčka; napětí na 1 desetinné místo
- **Hodinky 1.3:** otevřením aplikace Chata na hodinkách se hned obnoví komplikace (napětí, slunce) i dlaždice
- **Hodinky 1.2:** komplikace slunce ukazuje jen nejbližší událost, obnova každých 10 min
- **Ciferník Chata 1.2:** všechno písmo zhruba 2× větší, datum po obvodu nahoře místo číslic 11–12–1, subdialy bez drobných čísel stupnice
- **Ciferník Chata 1.1:** oprava – hodinky ho odmítaly (náhradní typ komplikace musí být mezi podporovanými)
- **Ciferník Chata** pro hodinky (Watch Face Format): analogový letecký styl, subdialy napětí chaty / baterie hodinek / teplota, datum po obvodu, východ a západ slunce, úsporný režim
- **Hodinky 1.1:** nová komplikace „východ / západ slunce“; napětí v ukazateli na 2 desetinná místa
- Hlídač posílá hodinkám polohu chaty

## 3.8 – 13. 10. 2026
- **Kabely a spoje**: porovnání napětí regulátoru a měniče → odhad odporu kabelů a spojů. Při zvýšené ztrátě karta na hlavní stránce (regulátor pak baterii nedobíjí).
- Ťuknutím **návod krok za krokem**: schéma s měřicími body, políčka pro naměřená napětí s okamžitým vyhodnocením, hledání špatného spoje, oprava, ověření. Odškrtávání kroků.

## 3.7 – 13. 10. 2026
- Nová dlaždice **Bilance teď** nahoře přes celou šířku: kolik opravdu jde do baterie / z baterie (i s odběrem měniče, který regulátor nevidí). Když regulátor hlásí Float/Boost, ale baterie se vybíjí, napíše to na rovinu. Ťuknutím graf bilance za den s režimy regulátoru a napětí.

## 3.6 – 13. 10. 2026
- Automatika River: vypnout hned, když se baterie vybíjí (čistý proud pod −2 A) nebo ve Float napětí klesne pod ~13,3 V; po neúspěšném pokusu delší pauza (20 → 40 → 80 → 120 min)
- Štítek stavu: „Vybíjí se · Float/Boost“, když regulátor hlásí Float/Boost, ale baterie se vybíjí (už ne „Nabito“)
- Dlaždice Nabití: vysvětlení, že regulátor při odběru ukazuje méně

## 3.5 – 13. 10. 2026
- **Flip 1.2:** oprava čtení Victronu na pozadí – filtr skenu „výrobce Victron + první bajt 0x10“ (prázdný filtr Samsung nepřijal, takže na pozadí nic nechodilo, i když Test Bluetooth fungoval)
- **Flip 1.2:** přesné budíky po 10 min i v úsporném režimu (dřív Android běh natahoval na ~17 min)

## 3.4 – 13. 10. 2026
- Notifikace: ťuknutí otevře zprávu v ntfy, přehled je tlačítko „Přehled“ pod notifikací

## 3.3 – 13. 10. 2026
- Upozornění na odběr z baterie jen při odběru NAVÍC nad běžný (lednice + světla, kamery, wifi) ≥ 40 W; kvůli běžnému odběru (zašlé slunce) nepřijde

## 3.2 – 13. 10. 2026
- Oprava: přechod Boost → Float (pokles na ~13,7 V) už River nevypíná jako „regulátor neudrží napětí“
- Nové upozornění „⚡ Odběr X W – bere se z baterie“: přes den chata bere víc, než panely dají (čistý proud do baterie pod −2 A)
- Spotřebováno dnes: velké číslo = vše za měničem (jako zásuvka), rozpad lednice · běžný odběr · navíc (nabíjení, River)
- Stav River na hlavní stránce: kdy znovu zkusí a proč se naposledy vypnula; Float text bez rozporu

## 3.1 – 13. 10. 2026
- Dokumentace: Návod (docs/navod.md), Technická dokumentace (docs/technicka.md) a Historie změn – v aplikaci přes „📖 Návod“ dole na stránce (vlastní převod Markdownu, bez cizích knihoven)
- Notifikace „🔋 Baterie nabitá (Float)“ místo „na 100 %“

## 3.0 – 13. 10. 2026
- Graf výkonu panelů (detail dlaždice i sekce Grafy): barevné pozadí podle režimu nabíjení (Boost / Float / vyrovnávací), režim i v bublině

## 2.9 – 13. 10. 2026
- Dlaždice na hlavní stránce otevřou graf (Dnes / Týden): nabití + napětí, panely + proud z regulátoru, výroba po hodinách + přírůstek, spotřeba + přírůstek
- Oprava hlavičky oken (Nastavení, zásuvka, graf) – křížek vedle nadpisu

## 2.8 – 13. 10. 2026
- Automatika River: zapnout po 1 měření, pauza po vypnutí 20 min, zapnutí/vypnutí potichu (Deník + souhrn; notifikace volitelně)

## 2.7 – 13. 10. 2026
- Automatika River i v Boostu: zapnout, když regulátor drží nabíjecí napětí (s teplotní kompenzací), vypnout hned, když ho neudrží (River by brala z baterie)
- Hlavní stránka: proud z regulátoru a čistý proud do baterie (po odečtení měniče)

## 2.6 – 13. 10. 2026
- Automatika River: priorita solární baterie – vypnout hned, když napětí spadne pod 13,0 V (baterie se vybíjí); slabé panely stačí jedno čerstvé měření po přepnutí; bez 30min tolerance

## 2.5 – 13. 10. 2026
- Oprava automatiky River: ve Float regulátor škrtí panely, takže zapnutí už nečeká na 150 W; zapne se ve Float (2 kontroly) 1 h po východu až 2 h před západem, po zapnutí 30 min tolerance, vypnutí při slabém slunci / poklesu napětí, pak 1 h pauza
- Hlavní stránka: režim nabíjení (Boost / Float / vyrovnávací)

## 2.4 – 13. 10. 2026
- Procenta jen z regulátoru (dlaždice Nabití, hodinky); všude jinde napětí: předpověď do rána, výhled, zimní doporučení, notifikace, souhrn
- Zimní prahy připojení solární baterie ve voltech (zima_pripojit_od_V / do_V)

## 2.3 – 13. 10. 2026
- Kalibrace napětí → % na Petrovu baterii (plná = klidové napětí večer po dni ve Float), používá odhad nabití, předpověď do rána, výhled
- Výhled: pod sloupci očekávané napětí ráno (léto) / večer (zima) místo procent
- Popisky: „z baterie i se ztrátami měniče“, „Victron (Bluetooth): nic nepřichází“

## 2.2 – 13. 10. 2026
- Hodinky (Wear OS, Xiaomi Watch 5): nová aplikace `hodinky/` – komplikace s napětím baterie a dlaždice se základními údaji; hlídač posílá shrnutí do ntfy `<téma>-hodinky`

## 2.1 – 13. 10. 2026
- Spotřeba chaty = lednice + ostatní (světla, kamery, wifi), bez nabíjení River přebytkem; popisek výhledu odlišuje spotřebu chaty a potřebnou výrobu (vč. ztrát)
- Dlaždice Spotřebováno dnes: nabíjení River zvlášť

## 2.0 – 12. 10. 2026
- Zdraví baterie: verdikt jen z nočních měření nad 12,1 V (hlubší vybití nadsazuje), nabíjecí metoda jen orientačně (Float ≠ plná → podhodnocuje); přepočet
- Kapacita z noci nezávislá na nastavení (~10400 / mV na 10 Ah)
- Předpověď do rána, výhled a odhad nabití počítají se skutečnou (naměřenou) kapacitou, ne s 200 Ah

## 1.9 – 12. 10. 2026
- Panely: hranice podle skutečného chování pojistky – přidat 2. panel do 100 % (30 A), radit odpojení nad 115 %, okamžité varování nad 110 %; na webu „nejvíc naměřeno se 2 panely – pojistka vydržela“

## 1.8 – 12. 10. 2026
- Web: hlavní obrazovka (baterie, odběr, dlaždice, počasí) + rozbalovací sekce Zásuvky, Panely, Zdraví baterie, Grafy, Deník, Tabulka s jednořádkovým shrnutím; pamatuje si otevřené sekce
- Panely: sekce se zobrazí i bez předpovědi počasí; když chybí naměřené proudy, napíše to

## 1.7 – 12. 10. 2026
- Oprava: planý poplach „odpoj druhý panel“ – proud dvou panelů se bere ze dnů, kdy opravdu jely 2 panely (dřív dělení odhadnutým počtem a násobení 2 → dvojnásobek); chybné hodnoty > 45 A pryč
- „Odpoj panel“ až nad 95 % pojistky; web ukazuje, ze kterých dnů výpočet vychází

## 1.6 – 12. 10. 2026
- Panely 1/2 a pojistka 30 A: denní špička nabíjecího proudu (i z historie), rozpoznání počtu panelů v minulých letech, nejhorší případ podle roční doby
- Doporučení: přidat druhý panel (jen když jeden nestačí a dva jsou bezpečné do jara), počkat, odpojit s předstihem na jaře; okamžité varování při proudu ≥ 90 % pojistky
- Předpověď výroby počítá s počtem zapojených panelů
- Web: sekce Panely v kartě Počasí, nastavení Panely a pojistka

## 1.5 – 12. 10. 2026
- Předpověď výroby podle počasí (Open-Meteo): model difúzní + přímé záření po ročních obdobích, učí se z historie (archiv počasí), vynechává přiškrcené dny (Float), zpětná vazba předpověď → skutečnost → oprava
- Letní / zimní provoz (automaticky podle měniče a River, nebo ručně); v zimě „kdy připojit solární baterii“, upozornění den předem; upozornění na přechod sezón
- Vlastní odhad stavu nabití (počítání Ah + klidové napětí v noci + Float)
- Ostatní odběr za měničem (světla, kamery, wifi) + upozornění na změnu v noci
- Hluboká vybití pod 12,0 / 11,8 V po měsících
- Web: karta Počasí a výroba, řádek Ostatní v zásuvkách, nové nastavení

## 1.4 – 12. 10. 2026
- Web: dlaždice „Spotřebováno dnes“ (výstup měniče, odběr ze solární baterie vč. ztrát, River); proud baterie přesunut pod „Panely teď“

## 1.3 – 12. 10. 2026
- Web: jedna karta „Zdraví baterie“ – verdikt slovy (dobrá / opotřebovaná / slabá / vyměnit), zbývající Ah a %, posledních 14 dní, srovnání s loňskem / začátkem sledování
- Graf: medián po týdnech / měsících s barevnými pásmy místo jednotlivých teček; poslední měření rozepsaná slovy

## 1.2 – 12. 10. 2026
- Kapacita baterie z nabíjení do plna (Ah od rána do Float, odečtený odběr měniče), i zpětně z historie Solar Guardianu
- Web: graf „Kapacita baterie – odhad“ (noc vs. nabíjení, jmenovitá kapacita)
- Flip beze změny (1.1)

## 1.1 – 12. 10. 2026
- Večerní souhrn s deníkem (automatika, upozornění, chyby, spolehlivost), Deník událostí na webu
- Ověření, že zásuvka River povel provedla
- Web: nadpis velkými písmeny, číslo verze, kontrola verzí (web · hlídač · Flip), sevřenější horní karta
- Flip: posílá svou verzi, verze v nadpisu aplikace

## 1.0 – do 12. 10. 2026
- Vše předchozí (hlídač, web, brána na Flipu, zdraví baterie, automatika River)
