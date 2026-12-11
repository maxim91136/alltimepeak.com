# All-Time Peak – plan (2026-12-05)

Steve: "Erst ans Fundament, bevor wir erweitern." Order = priority. Nothing here is a result; each step gets its rule before it is computed.

## 1. Foundation: one meaning for the dominance list

1.1 **One kind of value per field.** Inventory and options: docs/FIELDS.md (2026-12-05). **Decided: A (Steve, 2026-12-05), RULES v1.20.** Order: season fields and baseball first, then the title fields (edition data with years to extract), handball (years in hand), cricket (year data to find). Today the fields feed four different things into X:
  - career model scores with longevity and titles: football, ice hockey, basketball, NFL, tennis, boxing, chess, F1
  - title counts: athletics, swimming, gymnastics
  - pure rates without longevity: cricket average, baseball OPS and ERA relative to the league
  - award points: handball
  So Bradman is measured by his level per innings and Gretzky by a 20-year career model. Decide (rule first): either every field gets the same two parts (level and length of dominance), or the list says per field which one it measures.

1.1a **Duel sports: records and streaks** (Steve, 2026-12-05: Karelin "can't be ignored"). Find open bout-by-bout records for wrestling, squash, boxing, fencing, tennis (tennis has them already); if they exist for the whole field, add one record/streak measure for all duel sports alike. Until then Karelin stands in the box beside the list (RULES v1.18).
  Proposal to decide first (2026-12-05): **title share** = titles won / top championships entered (Olympics and World Championships), for every title-based field alike; computable from data already in use once start lists are in (Karelin 12 of 13). Second, where open bout records exist for the whole field: **bout win share** against the ten best of the same field.

1.2 **Main measure.** X has a ceiling (3.0 for ten); X_rest has none but grows very large when the chasers are tight (Bradman 27). Decide which is main, or a third, robust form (for example distance in median spreads), fixed before computing.

1.3 **Field size and depth of data.** Some fields have the whole population (NHL, baseball, cricket), some only award winners (handball) or medallists. Write down per field what "the field" is, and test how much this moves the list.

1.4 **Uncertainty in one place.** Rank ranges come from variants × field sizes. Add the depth weighting and both measures as scenarios of one run instead of separate lists.

## 2. Foundation: data quality

2.1 Reproducible: one command rebuilds every list, the dominance list and the page from data/raw; fails on a changed check sum. **Done 2026-12-05:** scripts/rebuild_all.py (26 steps, about 7 minutes, same result twice in a row); data/raw/CHECKSUMS.sha256; eight result files whose raw data are not in the repo (tennis, older boxing, football v4, NFL v2, F1) are frozen and checked by results/FROZEN.sha256. Found and fixed on the way: ties in the championship lists and the bootstrap draws depended on Python's random set order.
2.2 Tests per run: check values (Ruth 714, Bradman 99.94, Gretzky's Hart count, Phelps 28 golds), name joins (nobody listed twice), every list sorted and complete. **Done 2026-12-05:** tests/test_results.py.
2.3 Freshness: baseball 2022–2025, Paris 2024 in the Olympic source (Ledecky), seasons 2025-26 where open.
2.4 Source and licence audit per file (needed before anything could ever be public).

## 3. Known gaps inside existing sports

3.1 Football: before 1963 and outside the top-5 leagues (Pelé, Di Stéfano, Puskás, Eusébio, Cruyff are missing or under-measured); defenders and goalkeepers; assists before 2009.
3.2 Athletics: world records and winning margins (Bolt, Bubka, Duplantis).
3.3 Women: football, basketball, ice hockey, cricket have no women's field yet.
3.4 Cricket: bowlers (Muralitharan, Barnes); baseball: the published OPS+ as variant; Negro Leagues as named gap.

## 3a. Depth of field, second measure (Steve and his wife, 2026-12-05; moved up)

- Missing survey shares: wrestling, handball, athletics, gymnastics, F1, chess. Find a source that measures the same thing (weekly practice), or leave them out of the weighting as now.
- Breadth: **measured 2026-12-05 for 15 fields (RULES v1.21, results/breadth_v1.csv); weighting still open.** From how many countries do the field's best come? Effective number of countries among each field's top 50 (1 / sum of squared country shares). Data: birth country (NHL, baseball), team (cricket), NOC (Olympic sports), nationality lists elsewhere.
- Breadth and concentration are two things: the NBA gathers the world's best in one league (the best meet each other: good for the measure), while a sport played seriously in five countries draws on a thin pool (bad). Measure both before weighting with either.

## 3a-1. World Cup fields per season (2026-12-05, attempt 1; alpine done in attempt 2, METRICS v2.48; nordic attempt 3, METRICS v2.49: only biathlon women pass)

- Goal: wins per season against each season's field (RULES v1.20), so that seasons with more races do not favour the present (Klæbo, Shiffrin).
- Attempt: winners read from all 154 Wikipedia season pages (alpine 1967–2026, cross-country 1982–2026, biathlon 1978–2026). Check against the career lists failed: alpine close (Hirscher 67 = 67, Maier 54 = 54, Stenmark 89 against 86, Shiffrin 98 against 110), cross-country and biathlon far off (Bjørgen 32 against 114, Bjørndalen 23 against 95), because older pages use other table layouts and stage events sit in separate tables. Not used.
- Next: alpine first (one layout to add, the race numbers on the pages also give races per season); cross-country and biathlon need a page-by-page reader or another open source (none found on GitHub). Until then the career totals stand with the named limit on the cards.

## 3b. Two sports (Steve, 2026-12-05)

- A separate fact list, not part of the dominance list: athletes at the top in two different sports. First source in hand: the open Olympic data (medals in two sports, grouped by sport, not discipline: track and road cycling are one sport). First look: Ester Ledecká (gold in snowboard and alpine skiing), Eddie Eagan (gold in boxing and bobsleigh, summer and winter), Christa Luding (speed skating and track cycling). Pro leagues (Bo Jackson, Deion Sanders, Jim Thorpe) need another source.
- Not doable fairly: "how good would X be in another sport". No data measures it; a simulation would be invented numbers. Stays out.

## 4. Profiles and cards

4.1 Top-ten cards finished: why dominant, three or four numbers, signature traits (RULES v1.9), what the data do not show.
4.2 Müller profile: the with/without test for "makes his team better".

## 5. Page

5.1 Start with the dominance list and one paragraph on how it is measured; then the cards; the 48 lists behind one level.
5.2 A method page and a sources page in plain language.
5.3 Check on desktop and 390 px.

## 6. New sports, only for candidates for the top

Checked 2026-12-05 (Steve: "wen haben wir noch nicht drin?"). Whole groups of sport are missing: **no winter sport at all**, no cycling, no golf, no motor sport but F1, no racket sport but tennis, no judo, no darts or snooker, no rugby. Candidates with an exceptional lead, to confirm with sources before any rule:
- Cycling: Eddy Merckx.
- Alpine skiing: Ingemar Stenmark, Mikaela Shiffrin (World Cup wins).
- Nordic: Marit Bjørgen, Ole Einar Bjørndalen (biathlon).
- Squash: Jahangir Khan (years unbeaten).
- Judo: Teddy Riner (long unbeaten run, world titles).
- Golf: Tiger Woods, Jack Nicklaus.
- Darts: Phil Taylor (world titles).
- Snooker: Stephen Hendry, Ronnie O'Sullivan.
- Motorcycle racing: Giacomo Agostini.
- Surfing: Kelly Slater (world titles).
- Badminton and table tennis: Lin Dan, Ma Long.
- Rowing: Steve Redgrave; sailing: Ben Ainslie; fencing: Aladár Gerevich; weightlifting: Naim Süleymanoğlu.
Order proposal: winter sports and cycling first (largest gaps, open data likely), then squash, judo, golf, darts.

Earlier note:

Only where someone could plausibly reach the top ten of the dominance list:
- Squash: Jahangir Khan (about five years unbeaten).
- Golf: Tiger Woods (2000 season), Jack Nicklaus (majors).
- Wrestling: Aleksandr Karelin (13 years unbeaten internationally).
Everything else waits.

## 7. Side quest (Steve, 2026-12-05): beyond sport

Idea, not started: other categories with the same method (rule first, then data, then compute). Who shaped humanity most, the greatest inventor or scientist, the greatest ruler or conqueror; positive and negative influence kept apart, every figure on historical evidence.
- First step when we start: define what "influence" is measured by, per category, before collecting anything (fame and influence are not the same).
- Open data to check then: Wikidata (CC0), Wikipedia page views and language editions, the MIT Pantheon data set (licence to check).
- Sport stays the main work until the foundation (1–2) is done.

## 8. King of Kings: a fair joint score (Steve, 2026-12-05; nothing computed)

Goal (Steve): across all sports and eras that the data allow, who stands furthest above everyone else. The joint list cannot answer it (RULES v1.28). Before any rule is written:

- **First more team fields** (RULES v1.28 §3k), so that both lists rest on a similar number of fields. Candidates with open per-player data or long award records: women's football, volleyball, water polo, rugby union, field hockey, basketball women (WNBA), ice hockey women, cricket bowling (individual), NBA by position. Each assigned by the §3j rule before computing.
- **Ideas for the joint score, to be chosen with Steve, not yet decided:**
  - A. Lead within one's own list: measure each athlete against the ten best of his list (individual or team) the way X measures against the ten best of a field; then the two list leaders are compared by how far each stands above his own list, not by raw X.
  - B. Equal halves: individual and team lists count equally (each half of the joint score), whatever their number of fields.
  - C. Top of each field only: one representative per field, every field weighted the same, team fields counted in the same number as individual fields (draw or best-matched pairs).
  - D. No joint score: show the two winners side by side and say why they cannot be ranked against each other.
- Framing stays (RULES v1.13): "most dominant on record", not "the greatest".

