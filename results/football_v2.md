# Result: Football, run 2 – scorers in the top-5 leagues incl. 2025-26 (METRICS v2.8, RULES v1.4)

Run 2026-12-04 · `python3 scripts/football_run.py data/raw/football/top5_scorers_1995_2025.txt results/football_v2.csv` · Seed 20261203 · Private.

**Still a ranking of scorers, not of footballers.** Only players in the top-scorer and top-assist tables appear. Run 1 stays unchanged for comparison (results/football_v1.md).

## What changed against run 1

- Data: 155 league seasons 1995-96 to 2025-26 (run 1: to 2024-25), read with a grid parser that keeps tied ranks. Median 11 players per list (run 1 fewer). Cleaning in scripts/fetch/football_prep_v2.py.
- Ronaldo Nazário's 2002-03 season (23 goals, Real Madrid champion) is now in.
- Harry Kane's 2025-26 season (36 Bundesliga goals) and his 2026 Ballon d'Or (awarded 26 Oct 2026) count.
- 86 players with 5+ listed seasons (run 1: 48), reference population 76.

| Rank | Tier | Player | Seasons | Listed seasons | Ballon d'Or | League titles | D | P | L | T | Rank range | Efficiency |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Robert Lewandowski | 2011–2026 | 15 | 0 | 12 | 2.54 | 2.67 | 11 | 0.4 | 1–3 | 2 |
| 2 | 1 | Lionel Messi | 2006–2023 | 16 | 8 | 9 | 2.07 | 2.28 | 9 | 0.781 | 1–5 | 1 |
| 3 | 1 | Kylian Mbappé | 2016–2026 | 9 | 0 | 6 | 2.36 | 2.3 | 8 | 0.333 | 2–5 | 3 |
| 4 | 1 | Harry Kane | 2014–2026 | 12 | 1 | 2 | 2.26 | 2.45 | 9 | 0.167 | 2–9 | 5 |
| 5 | 1 | Zlatan Ibrahimović | 2004–2017 | 12 | 0 | 9 | 2.34 | 2.45 | 5 | 0.375 | 2–20 | 4 |
| 6 | 1 | Cristiano Ronaldo | 2006–2022 | 16 | 5 | 7 | 1.89 | 1.56 | 5 | 0.531 | 3–15 | 6 |
| 7 | 2 | Thierry Henry | 1999–2009 | 9 | 0 | 3 | 2.0 | 2.46 | 5 | 0.167 | 5–28 | 7 |
| 8 | 2 | Edinson Cavani | 2008–2019 | 11 | 0 | 4 | 1.96 | 1.72 | 4 | 0.182 | 5–31 | 8 |
| 9 | 2 | Pauleta | 1997–2007 | 8 | 0 | 0 | 1.99 | 1.76 | 5 | 0.0 | 6–29 | 12 |
| 10 | 2 | Luis Suárez | 2012–2021 | 9 | 0 | 5 | 1.66 | 1.45 | 4 | 0.278 | 5–30 | 9 |
| 11 | 2 | Erling Haaland | 2019–2026 | 7 | 0 | 2 | 1.71 | 1.82 | 3 | 0.143 | 6–31 | 10 |
| 12 | 2 | Mohamed Salah | 2015–2025 | 9 | 0 | 2 | 1.76 | 1.1 | 5 | 0.111 | 7–32 | 14 |
| 13 | 2 | Luca Toni | 2001–2015 | 8 | 0 | 1 | 1.65 | 1.46 | 4 | 0.062 | 7–43 | 16 |
| 14 | 2 | Ronaldo | 1996–2006 | 7 | 2 | 1 | 1.4 | 1.08 | 3 | 0.357 | 6–36 | 11 |
| 15 | 2 | Lautaro Martínez | 2020–2026 | 6 | 0 | 3 | 1.25 | 1.61 | 3 | 0.25 | 6–45 | 13 |
| 16 | 2 | Ciro Immobile | 2013–2023 | 8 | 0 | 0 | 1.69 | 1.39 | 4 | 0.0 | 8–41 | 20 |
| 17 | 2 | Sonny Anderson | 1995–2003 | 6 | 0 | 3 | 1.15 | 1.44 | 3 | 0.25 | 9–41 | 15 |
| 18 | 2 | Roy Makaay | 1998–2007 | 7 | 0 | 3 | 1.13 | 1.51 | 3 | 0.214 | 11–39 | 17 |
| 19 | 2 | Ruud van Nistelrooy | 2001–2008 | 6 | 0 | 3 | 1.14 | 1.02 | 4 | 0.25 | 11–38 | 18 |
| 20 | 2 | Karim Benzema | 2007–2023 | 14 | 1 | 4 | 1.29 | 1.04 | 3 | 0.214 | 8–44 | 19 |

## Reading

- Tier 1 holds six players: Lewandowski, Messi, Mbappé, Kane, Ibrahimović, Cristiano Ronaldo. Lewandowski (range 1–3) and Messi (range 1–5) cannot be separated; the order of the two flipped against run 1.
- Why it flipped: with longer lists the field each season is measured against is deeper. Messi's dominance D fell (2.27 → 2.07), Lewandowski gained two listed seasons (one lost to a name-format error in run 1, plus 2025-26) and his D rose (1.97 → 2.54). Messi stays first in the efficiency variant.
- Kane rises from 6 to 4 (range 2–9): 36 goals in 2025-26, Ballon d'Or 2026 counted, nine seasons at 1 SD or more above his league's top scorers.
- Caveat: La Liga pages carry assist tables more often than the other leagues, so Spanish seasons mix goals and assists while most others are goals only. This hits Messi and Ronaldo (both mostly La Liga) differently from Bundesliga and Premier League scorers. To fix in run 3: either goals only everywhere, or assists from one source for all leagues.

## Ronaldo Nazário (R9)

Rank 14 (range 6–36), up from 16. Dominance and peak (D 1.40, P 1.08) stay far below Messi's (2.07, 2.28) in these data. Still missing: PSV 1994–96 and Cruzeiro (outside the top-5 leagues) and every injured season. Next step: career method (level C) for his PSV years.
