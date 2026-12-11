# Result: NFL quarterbacks, run 1 (METRICS v2.7, RULES v1.4)

Run 2026-12-04 · scripts/nfl_run.py · Seed 20261203 · Data: nflverse player_stats_season (regular season 1999–2024), downloaded 2026-12-04; NFL data under NFL terms → private only. MVP and Super Bowl lists from English Wikipedia (revisions in the script).

**A model, not a proof.** Field: all quarterbacks with 200+ attempts per season; 75 with 5+ eligible seasons scored; reference group (v1.3) 39.

| Rank | Tier | Quarterback | Seasons | MVP | Super Bowls | D | P | L | T | Score | Rank range | Efficiency |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Peyton Manning | 1999–2015 | 5 | 2 | 2.0 | 2.21 | 6 | 0.375 | 2.375 | 1–4 | 1 |
| 2 | 1 | Tom Brady | 2001–2022 | 3 | 7 | 1.86 | 1.51 | 5 | 0.31 | 1.949 | 1–6 | 3 |
| 3 | 1 | Aaron Rodgers | 2008–2024 | 4 | 1 | 1.86 | 1.19 | 4 | 0.281 | 1.705 | 1–6 | 4 |
| 4 | 1 | Patrick Mahomes | 2018–2024 | 2 | 3 | 1.21 | 1.47 | 3 | 0.5 | 1.693 | 1–7 | 2 |
| 5 | 1 | Kurt Warner | 1999–2009 | 2 | 0 | 0.9 | 1.75 | 2 | 0.222 | 1.197 | 3–20 | 5 |
| 6 | 1 | Drew Brees | 2002–2020 | 0 | 1 | 1.27 | 0.85 | 4 | 0.026 | 1.132 | 3–9 | 7 |
| 7 | 1 | Philip Rivers | 2006–2020 | 0 | 0 | 1.13 | 1.62 | 3 | 0.0 | 1.106 | 4–13 | 6 |
| 8 | 1 | Lamar Jackson | 2019–2024 | 2 | 0 | -0.07 | 0.0 | 2 | 0.333 | 0.593 | 4–35 | 8 |
| 9 | 2 | Matt Ryan | 2008–2022 | 1 | 0 | 0.05 | 0.0 | 1 | 0.067 | 0.179 | 6–30 | 10 |
| 10 | 2 | Tony Romo | 2006–2014 | 0 | 0 | 0.24 | 0.0 | 1 | 0.0 | 0.161 | 7–23 | 12 |
| 11 | 2 | Steve McNair | 1999–2007 | 1 | 0 | -0.48 | 0.31 | 1 | 0.111 | 0.135 | 6–45 | 11 |
| 12 | 2 | Rich Gannon | 1999–2003 | 1 | 0 | -0.58 | 0.38 | 0 | 0.2 | 0.094 | 8–34 | 9 |

## Reading

- Peyton Manning and Tom Brady lead tier 1; Brady's range is 1–6, Manning's 1–4.
- Manning leads on dominance and peak (best seasons further above the field). Brady leads on titles: 7 Super Bowls as starter, 3 MVPs.
- Mahomes is 2nd under the efficiency weights (highest title share, short career so far).

## Flags

- Source starts in 1999: Manning (from 1998), Warner, McNair, Gannon are cut off.
- Super Bowl starter = champion team's quarterback with the most attempts. This misnames two seasons: 2000 Ravens (Banks instead of Dilfer) and 2017 Eagles (Wentz instead of Foles). The 1999 Rams title (Warner) is not counted because the team code did not match. None of these affect Brady or Manning; to be fixed by hand.
- Quarterback rushing, offensive line and receivers are not separated from the quarterback's numbers.

## Correction: Super Bowl starters (METRICS v2.24, 2026-12-04) – now the main NFL result

File: results/nfl_qb_v2.csv (`python3 scripts/nfl_run.py data/raw/nflverse/qb_season_reg_1999_2024.csv v2`). Run 1 credited Tony Banks (2000) and Carson Wentz (2017) instead of Trent Dilfer and Nick Foles, and missed Kurt Warner's 1999 title. Dilfer and Foles have fewer than 5 eligible seasons and are not scored.

| Rank | Tier | Quarterback | MVP | Super Bowls | Rank range | Run 1 |
|---|---|---|---|---|---|---|
| 1 | 1 | Peyton Manning | 5 | 2 | 1–4 | 1 |
| 2 | 1 | Tom Brady | 3 | 7 | 1–6 | 2 |
| 3 | 1 | Aaron Rodgers | 4 | 1 | 1–6 | 3 |
| 4 | 1 | Patrick Mahomes | 2 | 3 | 1–7 | 4 |
| 5 | 1 | Kurt Warner | 2 | 1 | 3–18 | 5 |
| 6 | 1 | Drew Brees | 0 | 1 | 3–9 | 6 |
| 7 | 1 | Philip Rivers | 0 | 0 | 4–13 | 7 |
| 8 | 1 | Lamar Jackson | 2 | 0 | 4–35 | 8 |
| 9 | 2 | Matt Ryan | 1 | 0 | 6–30 | 9 |
| 10 | 2 | Tony Romo | 0 | 0 | 7–23 | 10 |
| 11 | 2 | Steve McNair | 1 | 0 | 6–46 | 11 |
| 12 | 2 | Rich Gannon | 1 | 0 | 8–34 | 12 |

Changes: Kurt Warner now has 1 Super Bowl (rank 5 unchanged, score higher); Carson Wentz falls from 36th to 41st. The top 4 are unchanged.
