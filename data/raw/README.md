# Raw data kept for reproducibility

Each folder keeps the terms of its source (table below and `LIZENZ.md`). Sources with unclear terms are not part of the public repository.

| Folder | Content | Source and terms | Retrieved |
|---|---|---|---|
| jolpica/ | Jolpica-F1 API cache, standings, results, qualifying 1950–2026 (tar.gz) | Jolpica-F1, CC BY-NC-SA 4.0 (non-commercial, credit, share-alike) | 2026-12-03/04 |
| nflverse/ | Quarterback regular-season rows of nflverse player_stats_season (headshot URLs removed) | nflverse-data, CC BY 4.0 (repository licence, read 2026-12-07); credit nflverse | 2026-12-04 |
| open-boxing/ | bouts, champions, rankings, reigns, titles, undisputed periods | open-boxing commit bd210a7; code MIT, data licence not stated | 2026-12-04 | **[Removed 2026-12-11, RULES v1.81.]**
| wikidata_master_2026-12-03.json | Master data of the first 14 pilots | Wikidata, CC0 | 2026-12-03 |

Not kept, by licence or because it no longer exists:
- StatsBomb event data: the user agreement forbids redistributing the data; only derived counts are in data/seasons/.
- NBA.com season tables: not used any more (RULES v1.81, 2026-12-11); the derived season files were removed. Basketball rests on FiveThirtyEight RAPTOR (CC BY 4.0) and English Wikipedia.
- Wikipedia tables: copied values with revision numbers are in the result scripts and data files.

Rerun: unpack jolpica (`tar -xzf data/raw/jolpica/jolpica_1950_2026.tar.gz -C /tmp`), then `python3 scripts/f1_run.py /tmp/jolpica results/f1_v1_3`; `python3 scripts/nfl_run.py data/raw/nflverse/qb_season_reg_1999_2024.csv`; basketball: `python3 scripts/nba_raptor_run.py`.
- `football/top5_scorers_1995_2025_raw.txt`: grid-parser export of English Wikipedia season pages (top-5 leagues, 1995-96 to 2025-26), as downloaded 2026-12-04. `football/top5_scorers_1995_2025.txt`: cleaned with `scripts/fetch/football_prep_v2.py` (CSS remains removed, GER2013 names fixed, ESP2010 goals and champions 1995–2024 from the run-1 file). Known gaps: GER1995, GER1996, EPL2009 have no scorer list.

## open/ – open collections loaded 2026-12-04 (see docs/DATA_ROUTES.md)

Large files are gzip-compressed copies of the originals; nothing was edited.

| Folder | Origin (commit) | Terms | Files |
|---|---|---|---|
| open/hockey_databank/ | rippinrobr/hockey-databank (de59443), Hockey Databank v13.0 | free use incl. commercial; show the credit sentence from readme.txt | Scoring, Goalies, Master, AwardsPlayers, Teams, TeamsPost, SeriesPost, ScoringSC, GoaliesSC, HOF |
| open/databasebasketball/ | briandk/2009-nba-data (d4d35a8), databaseBasketball.com download 2009 | free; name www.databaseBasketball.com wherever used | player seasons, playoffs, all-star, careers, team seasons, draft, coaches |
| open/fivethirtyeight/ | fivethirtyeight/data (4c1ff5e) | CC BY 4.0 | historical_RAPTOR_by_player, nbaallelo |
| open/nfeloqb/ | greerreNFL/nfeloqb (abffb65) | 538 model data CC BY 4.0 to 2022; no licence stated for later seasons | qb_elos |
| open/football_schochastics/ | schochastics/football-data (6ba5e7e) | Open Data Commons Attribution 1.0 | games.parquet, goals_time/ (23 competitions) |
| open/international_results/ | martj42/international_results (ca84241) | CC0 | results, goalscorers, shootouts, former_names |
| open/worldcup_fjelstul/ | jfjelstul/worldcup (35a8667) | CC BY-SA 4.0; credit "Joshua C. Fjelstul, Ph.D." with link | goals, appearances, squads, awards, matches, tournaments, players, standings |
| open/chessmetrics/ | JGravier/chessplayers (e7dd066), Chessmetrics by Jeff Sonas | CC BY 4.0 | yearly 1851–2000, monthly 2001–2004 |
| open/f1db/ | F1DB release of 2026-12-04 (f1db-csv.zip) | CC BY 4.0 | 47 CSV files |
| open/olympics_galli/ | KeithGalli/Olympics-Dataset (3ead732), collected from Olympedia | repo code MIT; the data are Olympedia's (© OlyMADMen 2006–2026, no licence stated, read 2026-12-07): unclarified (RULES v1.74) | results 1896–2022, bios | **[Removed 2026-12-11, RULES v1.81.]**

## Wikipedia lists added 2026-12-04 (CC BY-SA, revisions in the file headers)
- nba/wikipedia_mvp.txt (NBA MVP 1955-56 to 2025-26), nba/wikipedia_champions_2011_2026.txt, nfl/wikipedia_ap_mvp.txt (AP MVP 1957–2025).

- open/football_schochastics/goals_assists_2000_2025.csv.gz: every goal of goals_time2 (12 leagues) with scorer and assist provider, extracted from the per-match JSON (commit 6ba5e7e), 152,023 rows.
