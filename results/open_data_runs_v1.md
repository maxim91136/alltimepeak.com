# All-Time Peak – runs on open collections (2026-12-04)

Steve's direction: build on every open source, no paid licences. Rules were written into data/METRICS.md (v2.30–v2.36) and expectations into HYPOTHESES.md (12–16) before computing. Scripts: scripts/nhl_run2.py, nba_run4.py, football_run5.py, open_runs.py (nfl, chess, f1, olympics); shared steps in scripts/runlib.py. Lists show only players of the reference group (RULES v1.3).

## Ice hockey (results/nhl_v2.csv, nhl_defence_v1.csv, nhl_goalies_v1.csv)
- Every NHL skater 1917-18 to 2017-18 from the Hockey Databank, leader tables after. 153 skaters in the list.
- Skaters: Gretzky 1 (alone in tier 1, range 1–1), Lemieux, Howe, McDavid, Crosby, Esposito, Lafleur, Béliveau, Orr, Hull.
- Defencemen: Orr 1 (alone in tier 1), Coffey, Kelly, Harvey, Shore.
- Goalkeepers: Hašek 1, Plante, Dryden, Durnan, Roy (tier 1).
- Cross-check: 976 of 1,025 Wikipedia leader rows equal in goals and assists; most differences are early seasons and name spellings.

## Basketball (results/nba_v4.csv and nba_raptor_v1.csv: removed 2026-12-11, RULES v1.81; the lines below are history, the current basketball list is results/nba_raptor_v2.csv)
- Seasons from 1946-47 (databaseBasketball), NBA.com values after 2009-10; S from playoff series back to 1947.
- LeBron 1, Kareem 2, Jordan 3 (one tier, ranges 1–5), then Shaquille O'Neal, Oscar Robertson, Magic, Cousy, Giannis, Bird, Chamberlain; Russell 17th (11 titles, low season value: defence before 1973-74 is invisible).
- RAPTOR view 1977–2022 (FiveThirtyEight, with defence): Jordan 1, LeBron 2, Bird 3, Magic 4, Kareem 5.
- Checks: new season values correlate 0.945 with the stored NBA.com values (320 player-seasons); all 363 Wikipedia series 1985–2015 found in the game file.

## Football (results/football_v5.csv, data/seasons/football_league_strength_v2.csv)
- Every league goal: Bundesliga from 1963-64, the other four from 1990-91, Wikipedia tables for 2024-26. League strength from 234,757 rated matches to September 2025.
- Messi 1, Lewandowski 2, C. Ronaldo 3 (tier 1); Mbappé, Kane, Gerd Müller, Ibrahimović, Henry, Cavani, Benzema.
- Checks: season top scorer equal to Wikipedia in 125 of 141 league-seasons (rest: ties and one-goal differences); rebuilt champions 133 of 143.

## American football (results/nfl_qb_v3.csv)
- Quarterbacks 1950–2025 by FiveThirtyEight/nfelo game VALUE. Tier 1 (15 players, wide ranges): P. Manning, S. Young, Unitas, Montana, Staubach, Mahomes, Brees, Brady, Marino, Fouts …
- Check: all 26 Super Bowl winning starters 1999–2024 equal to the fixed list.

## Chess (results/chess_chessmetrics_v1.csv)
- One rating method 1851–2004: Kasparov 1 (alone in tier 1), Lasker 2, then Alekhine, Fischer, Botvinnik, Karpov, Capablanca, Steinitz.

## Formula 1
- F1DB checked against the Jolpica numbers: 764 top-ten places in 77 seasons; 18 differences, all name spellings, tie order or counted-versus-gross points (1955, 1967, 1977). Champions identical. The F1 list keeps its numbers; F1DB is the source of record for any release.

## Olympic record lists (results/olympic_*_v1.csv, corrected v2.37)
- Individual Olympic medals 1896–2020, ordered like a medal table (golds, then silvers, then bronzes). Athletics: Ewry, C. Lewis, Nurmi, Bolt, Zátopek. Swimming: Phelps, Ledecky, Egerszegi. Gymnastics: Čáslavská, Latynina, Andrianov. Paris 2024 not in the source.
- v2.36 (points per place) was wrong: the source's place is the last round run, not the final place, and points rewarded many finals over winning (Ottey first without a gold).
