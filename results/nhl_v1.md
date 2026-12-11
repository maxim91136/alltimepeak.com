# Result: Ice hockey, NHL skaters – whole field (METRICS v2.27, RULES v1.4)

Run 2026-12-04 · `python3 scripts/nhl_run.py` · Seed 20261203 · Private.
Data: "Scoring leaders" tables of the English Wikipedia NHL season articles 1917–18 to 2025–26 (CC BY-SA; 108 seasons, 1,105 rows, 363 players), "Hart Memorial Trophy" (rev. 1373703907), "Art Ross Trophy" (rev. 1366210368), "List of Stanley Cup champions" (rev. 1388708622). 75 players with 5+ listed seasons are scored. Cross-check: the points leader agrees with the Art Ross Trophy list in all 78 comparable seasons.

Season value = (goals + 0.75 · assists) per game against the listed scoring leaders of the season. Cups = Stanley Cups in seasons in which the player was among the scoring leaders. Assist range = rank with assist weight 0.5 and 1.0.

| Rank | Tier | Player | Listed seasons | Hart | Cups | Best season (d) | D | P | L | T | Rank range | Efficiency | Assist range |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Wayne Gretzky | 1979–1997 (16) | 9 | 4 | 1982 (3.0) | 2.76 | 2.83 | 12 | 0.688 | 1–1 | 1 | 1–1 |
| 2 | 2 | Mario Lemieux | 1985–2002 (10) | 3 | 1 | 1992 (2.89) | 2.45 | 2.64 | 8 | 0.35 | 2–6 | 2 | 2–2 |
| 3 | 2 | Gordie Howe | 1949–1969 (21) | 6 | 4 | 1951 (2.65) | 2.23 | 2.51 | 8 | 0.381 | 2–13 | 3 | 3–3 |
| 4 | 2 | Phil Esposito | 1964–1974 (10) | 2 | 2 | 1973 (2.48) | 2.25 | 2.22 | 7 | 0.3 | 2–10 | 5 | 4–5 |
| 5 | 2 | Connor McDavid | 2016–2025 (10) | 3 | 0 | 2020 (2.49) | 1.88 | 2.16 | 9 | 0.3 | 3–11 | 7 | 4–9 |
| 6 | 2 | Guy Lafleur | 1974–1979 (6) | 2 | 4 | 1976 (2.24) | 1.83 | 2.06 | 5 | 0.667 | 3–12 | 4 | 5–6 |
| 7 | 2 | Sidney Crosby | 2005–2024 (13) | 2 | 3 | 2012 (2.66) | 2.04 | 2.13 | 5 | 0.269 | 3–22 | 8 | 7–12 |
| 8 | 2 | Jaromir Jagr | 1993–2006 (11) | 1 | 0 | 1999 (2.22) | 2.03 | 2.11 | 7 | 0.091 | 6–17 | 12 | 8–11 |
| 9 | 2 | Bobby Orr | 1969–1974 (6) | 3 | 2 | 1969 (2.62) | 1.59 | 1.55 | 5 | 0.667 | 3–16 | 6 | 9–17 |
| 10 | 2 | Bobby Hull | 1959–1971 (11) | 2 | 0 | 1965 (2.59) | 1.9 | 1.92 | 6 | 0.182 | 5–19 | 13 | 6–13 |
| 11 | 2 | Bill Cowley | 1936–1944 (8) | 2 | 2 | 1938 (2.41) | 1.79 | 2.06 | 4 | 0.375 | 4–30 | 9 | 10–14 |
| 12 | 3 | Charlie Conacher | 1930–1935 (5) | 0 | 1 | 1934 (2.6) | 1.87 | 2.23 | 5 | 0.1 | 7–19 | 14 | 10–15 |
| 13 | 2 | Jean Beliveau | 1954–1970 (12) | 2 | 8 | 1955 (1.92) | 1.51 | 1.4 | 5 | 0.5 | 6–21 | 11 | 11–13 |
| 14 | 2 | Alexander Ovechkin | 2005–2014 (8) | 3 | 0 | 2007 (2.3) | 1.58 | 2.16 | 3 | 0.375 | 6–31 | 10 | 7–16 |
| 15 | 3 | Nikita Kucherov | 2016–2025 (8) | 2 | 1 | 2018 (2.0) | 1.53 | 1.51 | 5 | 0.312 | 9–26 | 15 | 14–15 |
| 16 | 3 | Maurice Richard | 1944–1956 (11) | 1 | 4 | 1946 (2.01) | 1.61 | 1.47 | 5 | 0.273 | 8–24 | 16 | 8–21 |
| 17 | 3 | Stan Mikita | 1961–1969 (9) | 2 | 0 | 1966 (2.14) | 1.63 | 1.43 | 5 | 0.222 | 8–25 | 17 | 12–19 |
| 18 | 3 | Cy Denneny | 1917–1925 (8) | 0 | 2 | 1923 (2.04) | 1.36 | 1.5 | 5 | 0.125 | 13–27 | 20 | 17–18 |
| 19 | 3 | Bernie Geoffrion | 1951–1960 (7) | 1 | 3 | 1960 (2.18) | 1.29 | 1.06 | 4 | 0.357 | 10–31 | 19 | 18–20 |
| 20 | 3 | Babe Dye | 1920–1926 (6) | 0 | 1 | 1922 (2.15) | 1.34 | 1.57 | 4 | 0.083 | 15–29 | 22 | 16–22 |
| 21 | 3 | Howie Morenz | 1923–1932 (10) | 3 | 3 | 1927 (2.42) | 1.21 | 1.22 | 2 | 0.45 | 7–36 | 18 | 19–21 |
| 22 | 3 | Max Bentley | 1942–1950 (5) | 1 | 1 | 1945 (2.19) | 0.82 | 1.69 | 3 | 0.3 | 13–47 | 21 | 20–24 |
| 23 | 3 | Ted Lindsay | 1947–1956 (8) | 0 | 3 | 1949 (1.61) | 1.13 | 0.88 | 3 | 0.188 | 17–37 | 24 | 23–30 |
| 24 | 3 | Nels Stewart | 1925–1937 (10) | 2 | 1 | 1925 (2.28) | 0.85 | 1.29 | 2 | 0.25 | 14–48 | 23 | 22–34 |
| 25 | 4 | Nathan MacKinnon | 2017–2025 (8) | 1 | 0 | 2023 (1.39) | 1.04 | 1.08 | 3 | 0.125 | 20–39 | 27 | 25–26 |

## Reading

- Gretzky is alone in tier 1 (rank range 1–1, also under every weight and assist variant). Behind him Lemieux, Howe, Esposito, McDavid and Lafleur form a tier whose order is open.
- McDavid is already 5th and still active.

## Limits

- Only scorers are visible. Goalkeepers and defence are not measured; Bobby Orr appears only because he reached the scoring leaders as a defenceman.
- A season counts only if the player was among about ten scoring leaders, so long careers just below that level are understated (e.g. Messier, Yzerman, Sakic have fewer listed seasons than top years).
- Before 1942 the league was small and seasons short; z-scores favour such fields. WHA seasons (Hull, Howe, Gretzky 1978–79) are not in.
- Cups are only credited in listed seasons and not after a trade during the season.
