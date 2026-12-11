# Result: Football career method, run 1 (METRICS v2.10, RULES v1.4)

Run 2026-12-04 · `python3 scripts/football_career_run.py` · Seed 20261203 · Private.
Data: data/seasons/football_career_v1.csv (infobox league apps and goals per club), data/seasons/football_career_titles_v1.csv (league top-scorer titles, checked against the league navboxes).

**What this measures:** how often a player was his league's top scorer (per competition played) and how many league goals he scored per match, compared with players of the same era. It is a list of goal threat over a whole career. It does not see playmaking, defending or peak seasons. A separate list: never merged into the seasonal list (football_v3).

| Rank | Tier | Player | Group | Career | Era | Comp. | Scorer titles | Title rate | Goals/league match | z titles | z goals (era) | Rank range | Weights |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Kylian Mbappé | bridge | 2015–2025 | 1990– | 11 | 8 | 0.727 | 0.784 | 3.12 | 1.08 | 1–4 | 1–3 |
| 2 | 1 | Gerd Müller | career | 1963–1981 | 1970–1989 | 19 | 7 | 0.368 | 0.877 | 1.06 | 2.33 | 1–6 | 1–4 |
| 3 | 1 | Pelé | career | 1956–1977 | –1969 | 22 | 11 | 0.5 | 0.937 | 1.82 | 1.51 | 1–6 | 2–4 |
| 4 | 1 | Marco van Basten | career | 1981–1994 | 1970–1989 | 14 | 6 | 0.429 | 0.779 | 1.41 | 1.73 | 1–8 | 2–4 |
| 5 | 1 | Lionel Messi | bridge | 2003–2026 | 1990– | 24 | 10 | 0.417 | 0.84 | 1.34 | 1.44 | 2–8 | 5–5 |
| 6 | 1 | Eusébio | career | 1957–1979 | –1969 | 26 | 7 | 0.269 | 0.981 | 0.49 | 1.67 | 4–10 | 6–10 |
| 7 | 1 | Robert Lewandowski | bridge | 2005–2026 | 1990– | 22 | 9 | 0.409 | 0.706 | 1.29 | 0.57 | 4–12 | 6–9 |
| 8 | 2 | Alfredo Di Stéfano | career | 1945–1965 | –1969 | 22 | 8 | 0.364 | 0.722 | 1.03 | 0.77 | 5–12 | 7–8 |
| 9 | 1 | Cristiano Ronaldo | bridge | 2002–2025 | 1990– | 23 | 7 | 0.304 | 0.788 | 0.69 | 1.1 | 4–11 | 7–9 |
| 10 | 2 | Harry Kane | bridge | 2009–2025 | 1990– | 17 | 6 | 0.353 | 0.69 | 0.97 | 0.46 | 5–15 | 8–11 |
| 11 | 2 | Flórián Albert | career | 1958–1973 | –1969 | 16 | 3 | 0.188 | 0.729 | 0.02 | 0.79 | 8–16 | 10–13 |
| 12 | 2 | Karl-Heinz Rummenigge | career | 1974–1988 | 1970–1989 | 15 | 4 | 0.267 | 0.519 | 0.48 | 0.16 | 8–19 | 11–13 |
| 13 | 2 | Ronaldo Nazário | career | 1993–2011 | 1990– | 19 | 3 | 0.158 | 0.729 | -0.15 | 0.72 | 9–18 | 12–16 |
| 14 | 2 | Diego Maradona | career | 1976–1996 | 1970–1989 | 27 | 6 | 0.222 | 0.527 | 0.22 | 0.21 | 10–18 | 12–15 |
| 15 | 2 | Michel Platini | career | 1972–1986 | 1970–1989 | 15 | 3 | 0.2 | 0.519 | 0.09 | 0.16 | 10–20 | 15–16 |
| 16 | 2 | Zlatan Ibrahimović | bridge | 1999–2022 | 1990– | 26 | 5 | 0.192 | 0.636 | 0.05 | 0.11 | 11–19 | 16–17 |
| 17 | 2 | Oleh Blokhin | career | 1969–1989 | 1970–1989 | 22 | 5 | 0.227 | 0.455 | 0.25 | -0.23 | 11–20 | 14–18 |
| 18 | 2 | Johan Cruyff | career | 1964–1983 | 1970–1989 | 20 | 2 | 0.1 | 0.568 | -0.48 | 0.45 | 12–20 | 14–20 |
| 19 | 3 | Omar Sívori | career | 1954–1968 | –1969 | 16 | 1 | 0.062 | 0.516 | -0.7 | 0.06 | 16–22 | 19–21 |
| 20 | 3 | Jean-Pierre Papin | career | 1981–2003 | 1990– | 24 | 5 | 0.208 | 0.488 | 0.14 | -0.86 | 15–25 | 18–22 |
| 21 | 3 | Thierry Henry | bridge | 1994–2014 | 1990– | 22 | 4 | 0.182 | 0.483 | -0.01 | -0.89 | 17–27 | 19–24 |
| 22 | 3 | Paolo Rossi | career | 1975–1986 | 1970–1989 | 11 | 1 | 0.091 | 0.41 | -0.54 | -0.5 | 17–29 | 21–22 |
| 23 | 3 | Denis Law | career | 1956–1973 | –1969 | 18 | 0 | 0.0 | 0.468 | -1.06 | -0.11 | 21–24 | 20–27 |
| 24 | 3 | Hristo Stoichkov | career | 1981–2003 | 1990– | 23 | 2 | 0.087 | 0.474 | -0.56 | -0.95 | 20–33 | 24–28 |
| 25 | 3 | Allan Simonsen | career | 1971–1989 | 1970–1989 | 20 | 0 | 0.0 | 0.404 | -1.06 | -0.54 | 23–30 | 23–29 |
| 26 | 3 | Kevin Keegan | career | 1968–1985 | 1970–1989 | 17 | 1 | 0.059 | 0.345 | -0.72 | -0.9 | 21–33 | 25–29 |
| 27 | 3 | George Best | career | 1963–1983 | 1970–1989 | 24 | 1 | 0.042 | 0.353 | -0.82 | -0.85 | 22–33 | 27–28 |
| 28 | 3 | Bobby Charlton | career | 1956–1980 | –1969 | 21 | 0 | 0.0 | 0.324 | -1.06 | -0.61 | 25–29 | 25–30 |
| 29 | 3 | Gianni Rivera | career | 1958–1978 | –1969 | 21 | 1 | 0.048 | 0.243 | -0.78 | -0.89 | 23–32 | 26–30 |
| 30 | 3 | Ruud Gullit | career | 1979–1997 | 1970–1989 | 19 | 0 | 0.0 | 0.37 | -1.06 | -0.74 | 25–33 | 26–31 |
| 31 | 3 | Dennis Bergkamp | career | 1986–2005 | 1990– | 20 | 3 | 0.15 | 0.364 | -0.2 | -1.67 | 22–36 | 23–35 |
| 32 | 4 | Luis Suárez Miramontes | career | 1953–1972 | –1969 | 20 | 0 | 0.0 | 0.255 | -1.06 | -0.85 | 28–33 | 31–32 |
| 33 | 4 | Raymond Kopa | career | 1949–1966 | –1969 | 18 | 0 | 0.0 | 0.227 | -1.06 | -0.94 | 30–34 | 32–33 |
| 34 | 4 | Roberto Baggio | career | 1982–2003 | 1990– | 22 | 0 | 0.0 | 0.447 | -1.06 | -1.13 | 30–35 | 33–34 |
| 35 | 4 | Igor Belanov | career | 1979–1996 | 1970–1989 | 19 | 0 | 0.0 | 0.28 | -1.06 | -1.29 | 33–36 | 34–35 |
| 36 | 5 | Stanley Matthews | career | 1932–1965 | –1969 | 35 | 0 | 0.0 | 0.099 | -1.06 | -1.39 | 34–36 | 36–36 |

Comp. = competitions counted for the title rate (club seasons; Argentine Metropolitano and Nacional count twice per year). Rank range = 5–95 % of 1000 draws; Weights = best and worst rank over the ±50 % weight variants.

## Reading

- Tier 1 mixes the eras: Mbappé, Gerd Müller, Pelé, Van Basten, Messi, Eusébio, Lewandowski, Cristiano Ronaldo. The top seven cannot be ordered with confidence (ranges overlap from 1 to 12).
- **The bridge players check the method.** Messi (5), Lewandowski (7), Cristiano Ronaldo (9) and Kane (10) sit close together, as in the seasonal list. That speaks for the method. The order among them differs from the seasonal list (Messi first there), because this method has no peak measure.
- **Mbappé first is a career-stage effect.** He has 11 seasons, all at his best; his decline years are still missing. Messi's and Cristiano Ronaldo's late years (MLS, Saudi Arabia) count in full. Read Mbappé's place as provisional.
- **Gerd Müller and Pelé** are the strongest old players: Müller 7 Bundesliga scorer titles and 0.88 goals per league match, Pelé 11 Paulista titles and 0.94 (state league included, see flags).
- **Van Basten** ranks 4th although injury ended his career at 28: 6 titles in 14 seasons (the seasons without matches 1993–95 count, which lowers him).
- **Cruyff (18), Maradona (14), Platini (15), Baggio (34), Bergkamp (31)**: the method does not see creative play. Maradona scored 0.53 per league match and was top scorer 6 times, but his value was in creating goals. Under-measured, flagged; not a verdict.
- **Ronaldo Nazário (13):** high goals per match (0.73, PSV 42 goals in 46 matches) but only 3 titles in 19 competitions; his injured seasons and the Corinthians years lower the rate.

## Flags

- Seasons come from infobox year ranges: youth, loan, lower-division and injured years count for everyone; overlapping loans can add a season.
- Infobox totals for active players already include part of 2026-27; their season count stops at 2025-26.
- Pelé's and Ronaldo Nazário's Brazilian apps include state leagues (infobox convention). Pelé's titles are Paulista titles only.
- Titles in weaker leagues count like others (Saudi Arabia, MLS, Colombia 1949–53 outside FIFA, Poland).
- The margin to the 2nd-best scorer (weight 0.20) is not collected yet; T and G carry 0.5 each.
- Second source: titles checked against a second Wikipedia page per league (navboxes). Sample against official sources (bundesliga.com, fcbayern.com, 2026-12-04): Gerd Müller 427 Bundesliga matches / 365 goals and top scorer 1967, 1969, 1970, 1972, 1973, 1974, 1978 match (infobox 453/398 adds Regionalliga 1964-65); Lewandowski 384 / 312 Bundesliga matches Dortmund+Bayern infobox (131+253, 74+238). Other players not yet checked.
