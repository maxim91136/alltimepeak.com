# All-Time Peak – dominance list, depth-of-field variant (2026-12-04)

Rule: RULES v1.10 section 3c. Weight w = √(ln N / ln N_ref) by the number of people who play the sport (federation counts, data/seasons/participation_v1.csv); stronger variant ln N / ln N_ref; low and high counts; 48 scenarios. Only the 11 fields with a sourced count (no athletics, boxing, gymnastics, American football, Formula 1).

| Rank | Tier | Athlete | Field | Weight | X weighted | Rank range |
|---|---|---|---|---|---|---|
| 1 | 1 | Michael Phelps | Swimming, men | 1.0 | 2.77 | 1–2 |
| 2 | 1 | Katie Ledecky | Swimming, women | 1.0 | 2.57 | 2–4 |
| 3 | 1 | Wayne Gretzky | Ice hockey, skaters | 0.91 | 2.31 | 2–9 |
| 4 | 1 | Bobby Orr | Ice hockey, defencemen | 0.91 | 2.16 | 2–8 |
| 5 | 1 | Lionel Messi | Football | 1.057 | 1.88 | 1–68 |
| 6 | 2 | Mathias Gidsel | Handball | 0.996 | 1.78 | 5–10 |
| 7 | 2 | Novak Djokovic | Tennis, men | 1.031 | 1.59 | 3–16 |
| 8 | 1 | Garry Kasparov | Chess | 1.079 | 1.56 | 1–24 |
| 9 | 2 | Magnus Carlsen | Chess | 1.079 | 1.55 | 4–106 |
| 10 | 2 | Steffi Graf | Tennis, women | 1.031 | 1.48 | 6–19 |
| 11 | 2 | LeBron James | Basketball | 1.079 | 1.48 | 4–12 |
| 12 | 2 | Kareem Abdul-Jabbar | Basketball | 1.079 | 1.47 | 9–106 |
| 13 | 2 | Dominik Hasek | Ice hockey, goalkeepers | 0.91 | 1.4 | 8–17 |
| 14 | 2 | Robert Lewandowski | Football | 1.057 | 1.4 | 7–106 |
| 15 | 2 | Anatoly Karpov | Chess | 1.079 | 1.31 | 12–63 |
| 16 | 1 | Michael Jordan | Basketball | 1.079 | 1.24 | 2–18 |

## Reading
- Weights: basketball 1.08, chess 1.08 (with the broad count; 0.74 with rated players only), football 1.06, tennis 1.03, handball 1.00, swimming 1.00, ice hockey 0.91 (0.82 in the strong form).
- The top four do not change. Gretzky's and Orr's leads are large enough to survive a pool 150 times smaller than football's.
- Football, basketball and chess move up (Messi 5th, Kasparov 8th, LeBron 11th, Jordan 16th with range 2–18).
- Why the effect is small: doubling the number of players does not double how good the best one is; the expected best of a pool grows roughly with the square root of its logarithm. A proportional weight would make every ice hockey player worthless and is not used.

## Limits
- Federations count differently: broad counts (football, basketball, tennis) against registered counts (ice hockey, swimming, handball, chess low). Sports with broad counts gain from that.
- Pool size is not the same as competition at the top: most countries never produce a world-class player. A second measure (number of nations with athletes at the top level) is not built yet.
