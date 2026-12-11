# Result: Football career method, run 2 – with margin to the 2nd scorer (METRICS v2.14)

Run 2026-12-04 · `python3 scripts/football_career_run.py v2` · Seed 20261203 · Private. Run 1 (without margin) stays: results/football_career_v1.md.

New: for every top-scorer title, how far ahead of the next scorer the player finished (own goals ÷ best other − 1; shared title = 0). Weights T 0.40, M 0.20, G 0.40. Data: data/seasons/football_career_margins_v1.csv (RSSSF and Wikipedia season pages; modern seasons from the seasonal raw file).

| Rank | Tier | Player | Scorer titles | Title rate | Goals/league match | Margin to 2nd (seasons found) | Rank range |
|---|---|---|---|---|---|---|---|
| 1 | 1 | Pelé | 11 | 0.5 | 0.937 | not found (0 of 11) | 1–5 |
| 2 | 1 | Kylian Mbappé | 8 | 0.727 | 0.784 | 21 % (8 of 8) | 1–6 |
| 3 | 1 | Gerd Müller | 7 | 0.368 | 0.877 | 33 % (7 of 7) | 1–6 |
| 4 | 1 | Marco van Basten | 6 | 0.429 | 0.779 | 26 % (6 of 6) | 1–8 |
| 5 | 1 | Lionel Messi | 10 | 0.417 | 0.84 | 29 % (10 of 10) | 2–8 |
| 6 | 1 | Eusébio | 7 | 0.269 | 0.981 | 45 % (2 of 7) | 3–7 |
| 7 | 1 | Robert Lewandowski | 9 | 0.409 | 0.706 | 34 % (9 of 9) | 4–10 |
| 8 | 2 | Cristiano Ronaldo | 7 | 0.304 | 0.788 | 19 % (7 of 7) | 6–12 |
| 9 | 2 | Harry Kane | 6 | 0.353 | 0.69 | 28 % (6 of 6) | 6–14 |
| 10 | 2 | Alfredo Di Stéfano | 8 | 0.364 | 0.722 | 16 % (7 of 8) | 6–13 |
| 11 | 2 | Ronaldo Nazário | 3 | 0.158 | 0.729 | 41 % (3 of 3) | 7–14 |
| 12 | 2 | Zlatan Ibrahimović | 5 | 0.192 | 0.636 | 44 % (5 of 5) | 9–16 |
| 13 | 2 | Karl-Heinz Rummenigge | 4 | 0.267 | 0.519 | 22 % (4 of 4) | 9–19 |
| 14 | 2 | Johan Cruyff | 2 | 0.1 | 0.568 | 31 % (2 of 2) | 12–19 |
| 15 | 2 | Flórián Albert | 3 | 0.188 | 0.729 | 0 % (1 of 3) | 11–21 |
| 16 | 2 | Oleh Blokhin | 5 | 0.227 | 0.455 | 21 % (5 of 5) | 12–21 |
| 17 | 3 | Diego Maradona | 6 | 0.222 | 0.527 | 8 % (2 of 6) | 13–21 |
| 18 | 2 | Paolo Rossi | 1 | 0.091 | 0.41 | 50 % (1 of 1) | 12–20 |
| 19 | 3 | Jean-Pierre Papin | 5 | 0.208 | 0.488 | 39 % (5 of 5) | 13–21 |
| 20 | 3 | Michel Platini | 3 | 0.2 | 0.519 | 6 % (3 of 3) | 13–22 |
| 21 | 3 | Thierry Henry | 4 | 0.182 | 0.483 | 22 % (4 of 4) | 17–24 |
| 22 | 3 | Omar Sívori | 1 | 0.062 | 0.516 | 8 % (1 of 1) | 19–24 |
| 23 | 3 | Denis Law | 0 | 0.0 | 0.468 | – | 21–24 |
| 24 | 3 | Hristo Stoichkov | 2 | 0.087 | 0.474 | not found (0 of 2) | 21–32 |
| 25 | 4 | Allan Simonsen | 0 | 0.0 | 0.404 | – | 24–29 |
| 26 | 4 | Kevin Keegan | 1 | 0.059 | 0.345 | not found (0 of 1) | 22–33 |
| 27 | 4 | Bobby Charlton | 0 | 0.0 | 0.324 | – | 25–29 |
| 28 | 4 | Dennis Bergkamp | 3 | 0.15 | 0.364 | 15 % (3 of 3) | 23–35 |
| 29 | 4 | Ruud Gullit | 0 | 0.0 | 0.37 | – | 25–32 |
| 30 | 4 | Luis Suárez Miramontes | 0 | 0.0 | 0.255 | – | 28–32 |
| 31 | 4 | George Best | 1 | 0.042 | 0.353 | 0 % (1 of 1) | 26–35 |
| 32 | 4 | Gianni Rivera | 1 | 0.048 | 0.243 | 0 % (1 of 1) | 26–34 |
| 33 | 4 | Raymond Kopa | 0 | 0.0 | 0.227 | – | 29–33 |
| 34 | 4 | Roberto Baggio | 0 | 0.0 | 0.447 | – | 29–36 |
| 35 | 4 | Igor Belanov | 0 | 0.0 | 0.28 | – | 33–36 |
| 36 | 5 | Stanley Matthews | 0 | 0.0 | 0.099 | – | 35–36 |

## Reading

- **Pelé first is mostly a data effect.** For none of his 11 Paulista titles was the 2nd scorer found; by the rule his score uses titles and goals only, as in run 1. Counting his missing margin as average instead puts him 3rd (Mbappé 1, Müller 2). Read Pelé as "top 3, place open".
- **Who dominated his scorer titles most clearly:** Eusébio (+45 % on the 2 seasons found; 40 goals vs 21 in 1972-73), Ibrahimović (+44 %), Ronaldo Nazário (+41 %: 30 vs 18 at PSV 1994-95, 34 vs 25 at Barcelona 1996-97), Papin (+39 %), Lewandowski (+34 %), Gerd Müller (+33 %, incl. 40 vs 22 in 1971-72). Messi +29 %, Cristiano Ronaldo +19 %.
- **Close titles:** Platini (+6 %, three titles by one goal each), Maradona (+8 %, one shared), Di Stéfano (+16 %).
- **Effect on the order:** Mbappé, Müller, Van Basten, Messi stay in tier 1. Cristiano Ronaldo moves from 9 to 8 but leaves tier 1; R9 rises from 13 to 11; Platini falls from 15 to 20.
- Gaps: 2nd place not found for Pelé (11 titles), Eusébio (5 of 7), Albert (2 of 3), Maradona's Argentine titles (4 of 6), Keegan, Stoichkov, Di Stéfano 1947. Listed in the data file.

Overview of the three lists with this run: results/football_overview_v2.csv (Messi 1/5/1, Cristiano Ronaldo 3/8/2, Pelé –/1/34).
