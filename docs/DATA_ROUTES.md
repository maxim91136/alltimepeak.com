# All-Time Peak – data routes (version 2, 2026-12-04)

## Direction (Steve, 2026-12-04)

No paid data licences. The project is built on data anyone can reach without asking, and every source is named. Requests to federations and leagues run separately; whatever comes back is added and named as "provided on request". Public wording later: "based on publicly available data".

Version 1 of this file (first pass, partner prices) is in the git history (da327cb).

## What was searched

GitHub, open-data registers and the web, per sport, for collections that can be downloaded whole. Each collection below was cloned, its licence text read in the copy, and its coverage counted from the files. Copies are in `data/raw/open/` (see `data/raw/README.md` for commits).

## Loaded and checked (2026-12-04)

| Sport | Collection | Coverage counted | Terms as read | Closes |
|---|---|---|---|---|
| Ice hockey | Hockey Databank v13 (via rippinrobr/hockey-databank) | 52,261 skater seasons and 4,862 goalie seasons, 1909-10 to 2017-18; NHL, WHA, NHA, PCHA, WCHL; awards, teams, playoff series | free use incl. commercial; fixed credit sentence must be shown | all skaters, goalkeepers, WHA, up to 2017-18 |
| Basketball | databaseBasketball.com 2009 (via briandk/2009-nba-data) | 21,961 player seasons NBA and ABA, 1946-47 to 2009-10; playoffs, all-star, team seasons, draft | free to use; name the site wherever the numbers are used | NBA before 1984-85, ABA |
| Basketball | FiveThirtyEight RAPTOR, historical | 19,159 player seasons 1976-77 to 2021-22; offence and defence separately, wins above replacement | CC BY 4.0 | defence; a second player measure |
| Basketball | FiveThirtyEight NBA Elo | every game 1946-47 to 2014-15 with team Elo, NBA and ABA (126,314 rows) | CC BY 4.0 | team strength before 1984-85 |
| American football | nfeloqb `qb_elos.csv` (538 QB model to 2022, continued after) | 18,427 games 1920 to 2026; starting QB and QB game value from 1950 | 538 data CC BY 4.0; repo states no licence for its continuation | quarterbacks before 1999 |
| Football | schochastics/football-data, results | 1,309,501 matches 1888 to Sept 2025; 207 top divisions; European Cup/Champions League from 1955, UEFA Cup/Europa League, Libertadores from 1960, all continental cups | Open Data Commons Attribution 1.0 | European results after 2017, England 2022-23, league strength worldwide, South America |
| Football | schochastics/football-data, goals | every goal with scorer and minute in 23 competitions: Bundesliga from 1963, the other four big leagues from 1990, Champions League from 1990, to Nov 2024 (about 560,000 goals) | Open Data Commons Attribution 1.0 | full scorer tables, not only the top five per season; goals in Europe |
| Football | martj42/international_results | every men's international 1872 to 2026 with scorers | CC0 | national-team record |
| Football | Fjelstul World Cup Database | all World Cups: squads, appearances, goals, awards | CC BY-SA 4.0 | World Cup record, awards |
| Chess | Chessmetrics lists (via JGravier/chessplayers) | yearly ratings 1851 to 2000 (26,715 rows), monthly 2001–2004 | CC BY 4.0 on the collection; ratings by Jeff Sonas, who states no licence for the original: **out since model 1.4c (2026-12-09)** | the time before 1967 (Morphy to Botvinnik); one rating method across 150 years |
| Formula 1 | F1DB | all results, grids, standings 1950 to 2026 (47 files) | CC BY 4.0 | replaces the non-commercial Jolpica source |
| Olympic sports | KeithGalli/Olympics-Dataset | 308,408 results 1896 to 2022, all sports; 45,916 athletics, 26,526 swimming | repo MIT; origin is Olympedia | medals and placings for athletics, swimming, gymnastics, amateur boxing, handball | **[Removed 2026-12-11, RULES v1.81: Olympedia terms; Wikipedia medallist lists instead.]**

## Found, not loaded yet

| Sport | Source | What it has | Terms | Note |
|---|---|---|---|---|
| Ice hockey | MoneyPuck | skater and goalie season files from 2008-09 | free for non-commercial use with credit | would cover 2018-19 to today; site not reachable from the workspace, needs the browser |
| Basketball | nbadb (Kaggle, labelled CC BY-SA 4.0) | box scores of every game since 1946 | extracted from stats.nba.com | would cover 2010 to today |
| Baseball | Lahman database; Retrosheet | complete player seasons from 1871 | CC BY-SA 3.0; free with credit sentence | whole new sport, complete data |
| Cricket | Cricsheet | ball-by-ball of international and league matches | open licence, to read | new sport |
| Football | goals_time2 in the same collection | per-match goal files for 12 leagues, 2000–2025 | ODC Attribution | 177 MB; only if the first goals file is not enough |
| Football | StatsBomb open data | event data for chosen competitions (all Messi league seasons) | free with credit; no redistribution | already used for single counts |
| Tennis | Sackmann | already in use | CC BY-NC-SA | – |
| Everything | Wikipedia / Wikidata | season pages, award lists, records, bout records | CC BY-SA 4.0 / CC0 | fallback for what no collection has |

## Gaps that stay open

| Sport | Gap | Why |
|---|---|---|
| NFL | every position except quarterback before 1999 | no open collection found; the complete history sits at Pro Football Reference |
| NHL | 2018-19 to today in full | MoneyPuck (non-commercial) or Wikipedia season pages |
| NBA | 2010 to today in full | nbadb or Wikipedia; RAPTOR ends 2021-22 |
| Football | assists; a measure for defenders and goalkeepers; scorers before 1990 outside Germany | no open collection; old eras through RSSSF by hand |
| Boxing | complete professional records, contenders | BoxRec is the only complete register; Wikipedia records stay the route |
| Handball | season statistics | no open collection at all; Olympic and World Championship squads through the Olympic file and Wikipedia |
| Athletics, swimming | world lists per year | federation sites; Olympic results are in, world championships through Wikipedia |

## Sites that show the data but forbid copying it

Sports Reference (all its sites), NHL.com, BoxRec, World Athletics and Transfermarkt show their numbers to everyone, but their terms forbid automated copying or building a database from them. They are not used. Free collections that are plain copies of these sites are not used either.

## Integrated (2026-12-04, Steve: "implement everything we could get")

All seven steps below are done; results in results/open_data_runs_v1.md. Cricket stays out (Steve: later).

## Order of integration (as done)

1. Ice hockey run 2: all skaters and goalkeepers from the Databank.
2. NBA run 4: seasons 1946-47 to 1983-84 from databaseBasketball; RAPTOR as a second view with defence.
3. Football run 5: full scorer tables, results to 2025, Europe after 2017.
4. NFL: quarterbacks from 1950.
5. Chess: the time before 1967 from Chessmetrics. (Dropped 2026-12-09, model 1.4c: no licence for the original; chess now counts FIDE January ratings from 2001, earlier years a named gap.)
6. F1: switch the source to F1DB (same numbers expected; check).
7. Olympic sports as their own lists (athletics, swimming), after the rule for comparing sports.

Each step gets its METRICS version and, where a ranking may move, a hypothesis recorded first.
