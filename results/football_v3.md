# Result: Football, run 3 – goals only in every league (METRICS v2.9, RULES v1.4) · main football list

Run 2026-12-04 · `python3 scripts/football_run.py data/raw/football/top5_scorers_1995_2025.txt results/football_v3.csv goals` · Seed 20261203 · Private.

Same data as run 2 (top-5 leagues 1995-96 to 2025-26). Difference: assists are ignored everywhere, because only 22 of 155 league-seasons (mostly La Liga) have an assist table. Run 2 stays as the goals-plus-assists variant.

| Rank | Tier | Player | Seasons | Listed seasons | Ballon d'Or | League titles | D | P | L | T | Rank range | Efficiency |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Lionel Messi | 2006–2023 | 15 | 8 | 9 | 2.36 | 2.43 | 10 | 0.833 | 1–2 | 1 |
| 2 | 1 | Robert Lewandowski | 2011–2026 | 15 | 0 | 12 | 2.56 | 2.67 | 11 | 0.4 | 1–3 | 2 |
| 3 | 1 | Cristiano Ronaldo | 2006–2022 | 16 | 5 | 7 | 2.08 | 1.84 | 10 | 0.531 | 2–6 | 3 |
| 4 | 2 | Kylian Mbappé | 2016–2026 | 9 | 0 | 6 | 2.36 | 2.3 | 8 | 0.333 | 3–6 | 4 |
| 5 | 2 | Harry Kane | 2014–2026 | 12 | 1 | 2 | 2.26 | 2.45 | 9 | 0.167 | 3–9 | 6 |
| 6 | 2 | Zlatan Ibrahimović | 2004–2017 | 12 | 0 | 9 | 2.34 | 2.45 | 5 | 0.375 | 3–20 | 5 |
| 7 | 2 | Thierry Henry | 1999–2009 | 8 | 0 | 3 | 2.0 | 2.46 | 5 | 0.188 | 5–22 | 7 |
| 8 | 2 | Edinson Cavani | 2008–2019 | 11 | 0 | 4 | 1.96 | 1.72 | 4 | 0.182 | 5–31 | 8 |
| 9 | 3 | Pauleta | 1997–2007 | 8 | 0 | 0 | 1.99 | 1.76 | 5 | 0.0 | 7–30 | 13 |
| 10 | 2 | Luis Suárez | 2012–2021 | 9 | 0 | 5 | 1.62 | 1.43 | 4 | 0.278 | 6–32 | 9 |
| 11 | 3 | Karim Benzema | 2007–2023 | 12 | 1 | 4 | 1.58 | 1.56 | 4 | 0.25 | 7–33 | 10 |
| 12 | 3 | Erling Haaland | 2019–2026 | 7 | 0 | 2 | 1.71 | 1.82 | 3 | 0.143 | 7–35 | 12 |
| 13 | 3 | Mohamed Salah | 2015–2025 | 9 | 0 | 2 | 1.76 | 1.1 | 5 | 0.111 | 8–35 | 15 |
| 14 | 2 | Ronaldo | 1996–2006 | 7 | 2 | 1 | 1.48 | 1.22 | 3 | 0.357 | 6–36 | 11 |
| 15 | 3 | Luca Toni | 2001–2015 | 8 | 0 | 1 | 1.65 | 1.46 | 4 | 0.062 | 7–46 | 17 |
| 16 | 3 | Lautaro Martínez | 2020–2026 | 6 | 0 | 3 | 1.25 | 1.61 | 3 | 0.25 | 7–43 | 14 |
| 17 | 3 | Ciro Immobile | 2013–2023 | 8 | 0 | 0 | 1.69 | 1.39 | 4 | 0.0 | 9–42 | 20 |
| 18 | 3 | Sonny Anderson | 1995–2003 | 6 | 0 | 3 | 1.15 | 1.44 | 3 | 0.25 | 9–45 | 16 |
| 19 | 3 | Roy Makaay | 1998–2007 | 7 | 0 | 3 | 1.13 | 1.51 | 3 | 0.214 | 12–39 | 18 |
| 20 | 3 | Ruud van Nistelrooy | 2001–2008 | 6 | 0 | 3 | 1.14 | 1.02 | 4 | 0.25 | 12–37 | 19 |

## Reading

- Messi is first again and the most secure result (range 1–2). Lewandowski second (1–3), Cristiano Ronaldo third (2–6).
- Cristiano Ronaldo gains most against run 2 (6 → 3): in La Liga he was measured partly on assists, where Özil, Di María and Messi led; on goals alone he had 10 seasons at 1 SD or more above his league's top scorers (run 2: 5).
- Tier 1 = Messi, Lewandowski, Cristiano Ronaldo. Mbappé, Kane, Ibrahimović, Henry follow in tier 2.
- Run 2's lead for Lewandowski came from the uneven assist data, not from his play. Run 3 is the main list from now on.
- R9: rank 14 (range 6–36). Unchanged conclusion; PSV years via the career method.

## Best single seasons (added 2026-12-04, same run, no new rule)

Season value d = standard deviations above the season's top-10 scorers. With about 11 names per list the highest possible d is about 3, so the top seasons sit close together.

- Highest: Lewandowski 2017-18 (2.96), Kane 2025-26 (2.88, 36 goals), Higuaín 2015-16 and Lautaro Martínez 2023-24 (2.84), Ibrahimović 2013-14 (2.80).
- Messi's best: 2018-19 (2.73, 36 goals), 2017-18 (2.32), 2012-13 (2.30, 46 goals). His 50-goal season 2011-12 scores lower because Cristiano Ronaldo scored 46 in the same league.
- Ronaldo Nazário's best: 1996-97 Barcelona (2.48, 34 goals, 9 ahead of the 2nd), 2003-04 (2.33). Inter 1997-98 only 1.27 (25 goals, Bierhoff 27).
- Cristiano Ronaldo's best: 2020-21 Serie A (2.32), 2007-08 Premier League (2.22).

For hypothesis 2 (R9 at his peak ahead of Messi): R9's best season is close to Messi's best and above Cristiano Ronaldo's, but below Messi's; Messi had more such seasons.
