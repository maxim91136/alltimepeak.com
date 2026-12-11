# Result: Football, judgement of contemporaries, run 2 (METRICS v2.11 + v2.12) · separate list

Run 2026-12-04 · `python3 scripts/football_judgement_run.py v2` · Data: data/seasons/football_award_podiums_v1.csv · Private.

**What this measures:** how the experts of the time ranked a player. Podium places in the Ballon d'Or (1956–2026), FIFA World Player (1991–2009), The Best (2016–2025) and, for 1971–1990 only, South American Footballer of the Year. 1st = 3 points, 2nd = 2, 3rd = 1, the best place per year. This is reputation, not performance data, and it is the only signal that covers playmakers and defenders before 1995. Never merged with the goal-based lists.

| Rank | Player | Points | 1st | 2nd | 3rd | Rank range | Career years without an open award |
|---|---|---|---|---|---|---|---|
| 1 | Lionel Messi | 40 | 9 | 6 | 1 | 1–1 | 0 |
| 2 | Cristiano Ronaldo | 30 | 5 | 7 | 1 | 2–2 | 0 |
| 3 | Zinedine Zidane | 13 | 3 | 1 | 2 | 3–7 |  |
| 4 | Zico | 13 | 3 | 2 | 0 | 3–9 |  |
| 5 | Ronaldo Nazário | 12 | 3 | 1 | 1 | 5–6 | 0 |
| 6 | Franz Beckenbauer | 11 | 2 | 2 | 1 | 4–11 |  |
| 7 | Michel Platini | 11 | 3 | 0 | 2 | 4–7 | 0 |
| 8 | Johan Cruyff | 10 | 3 | 0 | 1 | 3–11 | 0 |
| 9 | Elías Figueroa | 10 | 3 | 0 | 1 | 8–13 |  |
| 10 | Marco van Basten | 9 | 3 | 0 | 0 | 5–21 | 0 |
| 11 | Diego Maradona | 9 | 2 | 1 | 1 | 11–18 | 5 |
| 12 | Alfredo Di Stéfano | 8 | 2 | 1 | 0 | 10–15 | 11 |
| 13 | Luis Suárez Miramontes | 8 | 1 | 2 | 1 | 9–21 | 3 |
| 14 | Kevin Keegan | 8 | 2 | 1 | 0 | 12–18 | 0 |
| 15 | Karl-Heinz Rummenigge | 8 | 2 | 1 | 0 | 13–19 | 0 |
| 16 | Raymond Kopa | 7 | 1 | 1 | 2 | 8–20 | 7 |
| 17 | Eusébio | 7 | 1 | 2 | 0 | 16–24 | 0 |
| 18 | Bobby Charlton | 7 | 1 | 2 | 0 | 17–28 | 0 |
| 19 | Gerd Müller | 7 | 1 | 1 | 2 | 10–31 | 0 |
| 20 | Ronaldinho | 7 | 2 | 0 | 1 | 16–26 |  |
| 21 | Lothar Matthäus | 6 | 2 | 0 | 0 | 14–41 |  |
| 22 | Luís Figo | 6 | 2 | 0 | 0 | 15–47 |  |
| 23 | Robert Lewandowski | 6 | 2 | 0 | 0 | 17–53 | 0 |
| 24 | Kylian Mbappé | 6 | 0 | 2 | 2 | 12–136 | 0 |
| 25 | Ubaldo Fillol | 6 | 0 | 3 | 0 | 24–149 |  |
| 26 | Romerito | 6 | 1 | 1 | 1 | 25–58 |  |
| 27 | Gianni Rivera | 5 | 1 | 1 | 0 | 26–31 | 0 |
| 28 | Ruud Gullit | 5 | 1 | 1 | 0 | 27–39 | 0 |
| 29 | Hristo Stoichkov | 5 | 1 | 1 | 0 | 28–42 | 0 |
| 30 | Roberto Baggio | 5 | 1 | 1 | 0 | 29–43 | 0 |

169 players have at least one podium place. Rank range = best and worst rank over the four point schemes (3/2/1, 5/3/1, podium count, wins only). Last column only for players in the career-method pool; empty = not computed.

## Reading

- **Messi (40 points) and Cristiano Ronaldo (30) are far ahead in every scheme** (range 1–1 and 2–2). Since 2007 the awards are worldwide, and the two shared the podium for 15 years. Part of the gap is the award history: older players had one award per year, open to fewer players.
- **The playmakers show up here:** Zidane 3, Platini 7, Cruyff 8, Maradona 11. In the goal-based career list they were 15, 18 and 14 (Zidane not scored there).
- **Zico 4th:** the South American award 1971–1990 (3 wins). He never had a chance at the Ballon d'Or.
- **Ronaldo Nazário 5th** (3 wins, range 5–6): the experts of his time put him at the top. Messi was never compared with him in the same year.
- **Pelé 34th is a gap in the data, not a judgement.** No award was open to him in 15 of his 22 career years (1956–1970, his best years). Maradona has 5 such years (1986–1990 at Napoli, the World Cup of 1986 included).
- Steve's names: Franck Ribéry rank 148, 1 points (3rd 2013), Arjen Robben no podium, Harry Kane rank 74, 3 points (Ballon d'Or 2026), Lewandowski rank 23, 6 points, Bergkamp rank 40, 4 points.

## Revision v2.12

Run 1 (v2.11, results/football_judgement_v1.csv) also counted the South American award after 1990. From 1986 it only covers players at clubs in the Americas, so it lifted Tevez, Verón or Chilavert above Gerd Müller and Eusébio. Run 2 uses it only where no worldwide award was open (1971–1990). The change is written in METRICS v2.12.

## Check

Ballon d'Or 1977 (Simonsen 74, Keegan 71, Platini 70) matches RSSSF and France Football's published result; the 1972 tie for 2nd (Müller and Netzer) matches. Other years not yet checked against a second source.
