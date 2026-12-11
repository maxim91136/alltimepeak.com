# All-Time Peak – what each field of the dominance list measures (PLAN 1.1, 2026-12-05)

Inventory for the decision in PLAN 1.1. Nothing here changes a result.

## The four kinds of value

| Kind | Fields (main list) | What it rewards | Length of dominance counted? |
|---|---|---|---|
| **Career model** (season d against the season's top ten; blocks D, P, L, T, sometimes S) | football, ice hockey (3 fields), basketball, American football QBs, tennis (2), boxing, chess, Formula 1 | level per season and how many seasons, plus titles | yes (L block) |
| **Title count** | athletics (2), swimming (2), gymnastics (2), wrestling (2) | how often first at Olympics and World Championships | yes, by adding up |
| **Rate** | cricket batting, baseball batters, baseball pitchers | level per innings or plate appearance over a career | no; length only as a qualification (2,000 runs, 5,000 PA, 1,500 IP) |
| **Award points** | handball | honours won (World Player of the Year, MVP, top scorer) | yes, by adding up |

Variants already mix kinds inside one field: football has career, goals-only and judgement variants; wrestling has titles, Olympic golds and the title run.

## Where this bites

- **Bradman against Gretzky.** Bradman is measured by his level per innings (99.94); Gretzky by twenty seasons of level and titles. A rate rewards a short brilliant career as much as a long one, a sum rewards length.
- **Title counts depend on how many titles a sport offers.** A swimmer can win several per championship, a wrestler or a hammer thrower one. X standardises within each field, which removes the scale but not the kind.
- **Award points depend on who hands out awards and since when** (handball, about 1990 on).

## Options for the rule (to decide, then compute)

**A. Same two parts in every field.** For each field compute **level** (the athlete's best stretch, for example the mean of the best five seasons or editions against the field) and **length** (number of seasons or editions at the top, for example with d ≥ 0 or with a title), and combine them with one fixed weight for all fields.
- Career-model fields have both already (D/P and L).
- Title fields: level = titles per edition in the athlete's best stretch, length = editions with a title; needs only the edition lists we have.
- Rate fields: needs season-by-season data. Baseball has it (Baseball Databank); cricket needs Test averages per series or year (open source to find).
- Handball: only awards; level and length both from award years.

**B. Keep the kinds, label them.** Every field shows its kind in the list, and the cards say what is measured. Cheaper, honest, but the list still compares unlike things.

**C. Duel sports apart.** For wrestling, boxing, tennis, squash, fencing: record and streak where bout records exist for the whole field (PLAN 1.1a), in place of titles.

Recommendation: A as the goal, B until each field has both parts, C folded into A for duel sports once bout records are found. Order of work: baseball (data in hand), wrestling and the title fields (edition lists in hand), cricket (data to find), handball last.

## Data basis per field (RULES v1.31 §3n-1, first pass 2026-12-05)

Question per field: is the main measure built from the same indicators for every athlete in the list? If not, which window has the full basis? "Same" = applied as is; "window" = the rule must be applied (seasons outside not counted, athletes with fewer than 5 seasons or less than half inside go to the legends); "chances" = same indicators, but the number of events per season changed (named limit, as with World Cup races).

| Field | Main measure | Verdict | Window / note |
|---|---|---|---|
| Football | goals and assists per league-season | **applied** (v2.54) | 2009-10 to 2024-25 |
| Cricket, Test batting | career batting average | same | 1877 on; one indicator for all |
| Baseball, batters | OPS against the league | same | checked 2026-12-05: sacrifice flies missing before 1954 and hit-by-pitch in the 1870s, but player and league OPS of a season are built the same way, so the ratio is comparable |
| Baseball, pitchers | ERA against the league | same | checked: earned runs and outs present for every season; before 1912/13 reconstructed by researchers (named) |
| Formula 1 | points share, team-mate duel, wins | same | 1950 on; before 1958 no constructors' title (named) |
| American football, QB | FiveThirtyEight VALUE per game | same | 1950 on; one formula, another author after 2022 (named) |
| Chess | rating (FIDE January lists via Wikidata) | same within window | 2001 on (model 1.4c); before 2001 a named gap |
| Tennis, men and women | Elo over tour matches | window | 1968 on (Open Era); pro years before 1968 not recorded (Laver, Rosewall, Gonzales) |
| Boxing | Ring year-end rankings (1924 on), Elo over records, hybrid | same, chances | checked: pool bouts per boxer 2–3.5 per decade from the 1920s on (thin before 1920; no ranked boxer mostly before 1924 in the top lists); more title bouts since the 1980s (four sanctioning bodies) favour modern boxers in the Elo variant (named) |
| Ice hockey, skaters | (goals + 0.75 · assists) per game | same | 1917-18 on; from 2018-19 the field is the scoring-leader table (top ten available); corrected 2026-12-05 |
| Ice hockey, defencemen | as skaters | same | 1917-18 to 2017-18 |
| Ice hockey, goalkeepers | save % (from 1982-83), goals against before | **window** | 1982-83 to 2017-18 |
| Basketball | scoring, true shooting, assists, rebounds, steals + blocks per game | **window** | steals and blocks from 1973-74; source to 2009-10 plus later lists; window from 1973-74 |
| Handball | honours points (player of the year, MVPs, top scorers) | **window** | from 2004 (all four honours exist), RULES v1.34 |
| Wrestling, men and women | world-level titles | same, chances | World Championships yearly only since the 1950s (men), women from 1987, Olympics from 2004 |
| Alpine, cross-country, biathlon | World Cup wins (weighted where the season data passed) | same, chances | alpine 1967 on, biathlon 1978, cross-country 1982; races per season grew |
| Road cycling | big wins (Grand Tours, Monuments, World Championship) | same | Worlds from 1927 |
| Athletics, swimming | individual golds, Olympics and World Championships | same, chances | Worlds from 1983 (athletics) and 1973 (swimming); Paris 2024 not in the Olympic source |
| Gymnastics | Olympic individual medals | same | Olympics only; Paris 2024 missing |

Next: apply the windows to ice hockey (3 fields), basketball, handball and tennis, then check baseball and boxing. Expected movers: Wilt Chamberlain and Bill Russell (careers before 1973-74) to the legends; Gordie Howe and Bobby Hull partly outside the hockey window; Laver's pro years stay unmeasured.

