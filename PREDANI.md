# PŘEDÁNÍ – chata-hlidac (stav 20. 12. 2026, verze 6.464)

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
- Bezpečnost: nikdy hesla/klíče, nikdy nevypisuj ntfy téma (repo a logy jsou veřejné), přesné souřadnice chaty nejsou v repu,
  data jsou šifrovaná (AES‑GCM) – heslo nemáš a nesmíš je dešifrovat (text karet v aplikaci vidí jen Petr).

## Projekt

- Repo **KptDundee/chata-hlidac** (veřejné). Klon: `gh repo clone KptDundee/chata-hlidac /home/claude/chata-hlidac -- -q`
- `hlidac.py` – hlídač (GitHub Actions, každých ~10 min). **Všechna rozhodnutí** (plán, rady, upozornění, animace) jen tady. ~12 500 řádků.
- `web/index.html` – aplikace (PWA). Jen zobrazuje, co spočítal hlídač, a posílá povely.
- `pi/chata_pi.py` – Raspberry Pi (0.55): jen vykonává (řízení nabíjení, Tapo zásuvky/světla, měření). Zásuvku 5 (router + Raspberry) nikdy neřídí.
- `hodinky/` – Wear OS aplikace 1.17. `relay/` – Cloudflare Worker (prostředník). `tests/test_pravidla.py` – testy pravidel.
- Off‑grid chata: solární baterie (AGM, „#“ = stav), velké River ČERV a ŽLUT (EcoFlow River 2 Pro, nabíjení max 870 W), malá River
  (12 V světla), generátor (benzín 1800 W / plyn 1600 W, jen 6–22 h, vypíná ho Petr), Raspberry na zásuvce 5.

## Pracovní postup (vždy)

1. Nová verze **jen** přes `python3 tools/bump.py X.YYY` – nastaví VERSION i WEB_VER a spustí testy; když neprojdou, verze se nevydá.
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
  `bal_why` (důvod vyrovnání), `sol_blk` (kdy plán solár nebere), `sun_up` (den = slunce nahoře), `gen_rates` (výkon generátoru pro River),
  `gen_small` / `small_plan` (malá River), `full_charge_plan` (dobití solární baterie do plna, co nejpozději do 14. dne).
- Skutečnost: `cur_source` (z čeho chata teď jede), `rivers_charging`, `is_away`, `sup_forget`.
- Rady: `todo_add`, `build_todo` (sloučení, rozpory jen ve stejnou dobu, upozornění k radám). Katalog rad v PRAVIDLA.md.
- Upozornění: `alarm` (stupně `lvl` – zhoršení = nová zpráva), `check_river` (River ≤15 / ≤5 % / bez proudu), `pi_silence`
  („z chaty nechodí data“ = Raspberry není připojené k prostředníkovi – nic víc), `predict_empty` (30 min předem podle úbytku zdroje).

## Otevřené body (nic z toho bez Petrova „ano“)

- Varianta „večer část, příště obě“ (6.464) zatím jen v odhadu plánu, ne v nabíjení, které plán radí v právě běžícím okně generátoru.
- Testy zatím nepokrývají: světla a zdání přítomnosti, topení/mráz, palivo, síť a Raspberry, „odjezd přepisuje spaní“, texty superstránky.
- Hodinky 1.17 – Petr je má; spojení s telefonem občas padá (19. 12.).
- Starší: plán B pro River < 15 %, offline funkce Raspberry, hystereze přepínání ŽLUT ↔ solár, zrušení záložky Flip v aplikaci,
  12V plán, servisní intervaly generátoru (motorUseTime existuje, intervaly od Petra chybí).
