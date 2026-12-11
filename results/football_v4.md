# Result: Football, run 4 – goals with league strength (METRICS v2.28, RULES v1.6; recomputed 2026-12-11, RULES v1.82)

Run 2026-12-11 · `python3 scripts/football_run.py data/raw/football/top5_scorers_1995_2025.txt results/football_v4.csv goals strength` · Seed 20261203 · Private. League strength from data/seasons/football_league_strength_v2.csv (club Elo on the schochastics results, ODC-By 1.0; produced by scripts/football_run5.py). The first version of 2026-12-04 used engsoccerdata and is replaced. Same field as run 3 (results/football_v3.md).

S = mean Elo of the league's clubs in the player's best 5 seasons. Weights D 0.36 · P 0.225 · L 0.18 · T 0.135 · S 0.10.

| Rank | Tier | Player | Seasons | Leagues | D | P | L | T | S | Rank range | Without S |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Lionel Messi | 2006–2023 | ESP,FRA | 2.98 | 3.04 | 11 | 0.833 | 1634 | 1–2 | 1 |
| 2 | 1 | Robert Lewandowski | 2011–2026 | ESP,GER | 3.11 | 3.2 | 13 | 0.4 | 1618 | 1–3 | 2 |
| 3 | 1 | Cristiano Ronaldo | 2006–2022 | EPL,ESP,ITA | 2.71 | 2.44 | 15 | 0.531 | 1605 | 2–3 | 3 |
| 4 | 2 | Harry Kane | 2014–2026 | EPL,GER | 2.87 | 3.04 | 9 | 0.167 | 1622 | 4–8 | 5 |
| 5 | 2 | Kylian Mbappé | 2016–2026 | ESP,FRA | 2.92 | 2.9 | 8 | 0.333 | 1577 | 4–7 | 4 |
| 6 | 2 | Zlatan Ibrahimović | 2004–2017 | EPL,ESP,FRA,ITA | 2.91 | 2.99 | 5 | 0.375 | 1563 | 4–23 | 6 |
| 7 | 2 | Erling Haaland | 2019–2026 | EPL,GER | 2.3 | 2.41 | 6 | 0.143 | 1648 | 5–21 | 9 |
| 8 | 2 | Thierry Henry | 1999–2009 | EPL,ESP | 2.58 | 3.05 | 5 | 0.188 | 1562 | 6–29 | 7 |
| 9 | 2 | Karim Benzema | 2007–2023 | ESP,FRA | 2.17 | 2.15 | 6 | 0.25 | 1621 | 5–26 | 10 |
| 10 | 2 | Luis Suárez | 2012–2021 | EPL,ESP | 2.19 | 1.97 | 6 | 0.278 | 1623 | 5–23 | 11 |
| 11 | 2 | Edinson Cavani | 2008–2019 | FRA,ITA | 2.52 | 2.22 | 5 | 0.182 | 1565 | 6–33 | 8 |
| 12 | 2 | Mohamed Salah | 2015–2025 | EPL,ITA | 2.41 | 1.72 | 5 | 0.111 | 1631 | 7–29 | 14 |
| 13 | 2 | Lautaro Martínez | 2020–2026 | ITA | 1.85 | 2.21 | 4 | 0.25 | 1605 | 6–39 | 16 |
| 14 | 3 | Ronaldo | 1996–2006 | ESP,ITA | 2.09 | 1.84 | 5 | 0.357 | 1554 | 8–34 | 13 |
| 15 | 3 | Pauleta | 1997–2007 | ESP,FRA | 2.58 | 2.3 | 5 | 0.0 | 1542 | 9–37 | 12 |
| 16 | 3 | Sergio Agüero | 2007–2019 | EPL,ESP | 1.8 | 1.86 | 5 | 0.2 | 1611 | 8–34 | 19 |
| 17 | 3 | Luca Toni | 2001–2015 | GER,ITA | 2.33 | 1.99 | 5 | 0.062 | 1571 | 8–47 | 15 |
| 18 | 3 | Ciro Immobile | 2013–2023 | ITA | 2.33 | 2.02 | 4 | 0.0 | 1584 | 9–44 | 18 |
| 19 | 3 | Roy Makaay | 1998–2007 | ESP,GER | 1.75 | 2.17 | 5 | 0.214 | 1562 | 13–37 | 17 |
| 20 | 3 | Pierre-Emerick Aubameyang | 2011–2024 | EPL,FRA,GER | 1.92 | 1.91 | 5 | 0.0 | 1612 | 12–37 | 23 |

League strength (mean club Elo, v2): 1995 GER 1572, ITA 1562, EPL 1548, FRA 1506, ESP 1486 · 2005 ESP 1582, GER 1572, EPL 1570, ITA 1566, FRA 1550 · 2016 ESP 1636, EPL 1611, GER 1608, ITA 1582, FRA 1558.

## Reading

- The first six keep their order (Messi, Lewandowski, Cristiano Ronaldo, Kane, Mbappé, Ibrahimović); Haaland moves from 11th to 7th.
- 56 of 81 ranks move, at most 9 places (Raúl 48 to 39). The shifts are not only the league-strength block: D, P, L and T also differ from the 2026-12-04 file (e.g. Messi D 2.36 to 2.98), because that file came from an earlier state of scripts/football_run.py. The two causes were not separated.
- League strength reaches the player blocks only through the best five seasons, so the effect is coarse; league means differ by a few dozen points.

**Recomputed 2026-12-11 (RULES v1.82):** league strength S now comes from data/seasons/football_league_strength_v2.csv (schochastics results, ODC-By 1.0) instead of engsoccerdata (together with the script changes since 2026-12-04, see Reading). 56 of 81 ranks moved, at most 9 places (Raúl 48 to 39); the first six stay in the same order; Haaland 11 to 7.
