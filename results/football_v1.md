# Result: Football, run 1 – scorers in the top-5 leagues (METRICS v2.8, RULES v1.4)

Run 2026-12-04 · scripts/football_run.py · Seed 20261203 · Data: data/raw/football/top5_scorers_1995_2024.txt (Wikipedia season pages, revisions per line). Private.

**This is a ranking of scorers, not of footballers.** Only players in the top-scorer and top-assist tables (5–11 per league-season) appear. Midfielders, defenders and goalkeepers are invisible here; Zidane does not appear once.

| Rank | Tier | Player | Seasons | Listed seasons | Ballon d'Or | League titles | D | P | L | T | Rank range | Efficiency |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Lionel Messi | 2006–2023 | 16 | 8 | 9 | 2.27 | 2.49 | 9 | 0.781 | 1–2 | 1 |
| 2 | 1 | Robert Lewandowski | 2011–2025 | 13 | 0 | 11 | 1.97 | 2.0 | 11 | 0.423 | 1–3 | 2 |
| 3 | 2 | Kylian Mbappé | 2018–2025 | 6 | 0 | 4 | 2.01 | 1.99 | 6 | 0.333 | 3–5 | 3 |
| 4 | 1 | Cristiano Ronaldo | 2006–2022 | 16 | 5 | 7 | 1.79 | 1.36 | 7 | 0.531 | 2–8 | 5 |
| 5 | 2 | Zlatan Ibrahimović | 2006–2017 | 10 | 0 | 8 | 1.92 | 1.93 | 5 | 0.4 | 3–17 | 4 |
| 6 | 2 | Harry Kane | 2014–2025 | 11 | 0 | 1 | 1.83 | 1.73 | 7 | 0.045 | 4–11 | 7 |
| 7 | 2 | Thierry Henry | 1999–2009 | 8 | 0 | 3 | 1.67 | 1.83 | 5 | 0.188 | 5–16 | 6 |
| 8 | 3 | Edinson Cavani | 2009–2019 | 9 | 0 | 3 | 1.49 | 1.24 | 4 | 0.167 | 6–25 | 9 |
| 9 | 2 | Luis Suárez | 2012–2021 | 8 | 0 | 4 | 1.4 | 1.31 | 3 | 0.25 | 5–26 | 8 |
| 10 | 2 | Mohamed Salah | 2017–2025 | 7 | 0 | 2 | 1.43 | 1.07 | 4 | 0.143 | 5–29 | 10 |
| 11 | 3 | Karim Benzema | 2007–2023 | 14 | 1 | 4 | 1.19 | 1.19 | 3 | 0.214 | 6–30 | 11 |
| 12 | 3 | Erling Haaland | 2020–2025 | 5 | 0 | 2 | 1.08 | 1.52 | 2 | 0.2 | 8–31 | 12 |
| 13 | 3 | Sergio Agüero | 2007–2019 | 10 | 0 | 4 | 1.07 | 1.06 | 3 | 0.2 | 8–33 | 15 |
| 14 | 3 | Pauleta | 1997–2007 | 7 | 0 | 0 | 1.17 | 1.11 | 4 | 0.0 | 8–33 | 19 |
| 15 | 3 | Roy Makaay | 1999–2006 | 5 | 0 | 3 | 0.85 | 1.24 | 2 | 0.3 | 10–28 | 13 |
| 16 | 3 | Ronaldo | 1996–2006 | 6 | 2 | 0 | 1.0 | 0.64 | 3 | 0.333 | 6–34 | 14 |

## Reading

- Messi is first and the most secure result (range 1–2): highest dominance and peak, 8 Ballon d'Or, 9 league titles in listed seasons.
- Lewandowski is second (range 1–3), mainly through longevity: 11 seasons at 1 SD or more above the top scorers of his league, the most of anyone.
- Cristiano Ronaldo is 4th (range 2–8): as many goals in listed seasons as Messi (476 vs 473), but more often second in his league's list, which lowers D and P.
- Mbappé (3rd) and Haaland are active; Mbappé has only 6 listed seasons.

## Ronaldo Nazário (R9)

Rank 16 (range 6–34). The data treat him badly for reasons outside his play: his PSV and Cruzeiro years are outside the top-5 leagues; his injured seasons are missing (correct, RULES §2), but his 2002-03 season with 23 goals is missing because Wikipedia's table had a tied rank that the parser dropped; his league titles with Real Madrid are therefore not counted either. A fair R9 result needs these seasons added by hand.

## Second-source check

Messi's La Liga goals in 2006-07, 2008-09 and 2009-10 match the StatsBomb event counts (14, 23, 34).

## Flags

- Fields are small (median 7 players per league-season), so d is measured against the top scorers, not a full top 10.
- Assist tables exist for only 22 of 150 league-seasons; all others are goals only.
- No tables parsed for Bundesliga 1995-96, 1996-97 and Premier League 2009-10.
- Tied ranks are sometimes dropped; league strength is not corrected.
