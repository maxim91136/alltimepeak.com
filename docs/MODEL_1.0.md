# All-Time Peak – How we compute (model 1.0)

**Status:** model 1.0, frozen on 2026-12-08 (Steve: "Das Modell kannst du einfrieren"), after three checks: our own, an independent recomputation from the rules and an external review (verdict: freeze). It states the rules of RULES.md **v1.81** in one place, in the order in which the numbers are computed. RULES.md stays as the history of every decision (v1.1 to v1.81); where an older section of RULES.md reads differently, this text decides. Changes follow section 0: every change is the next step, 1.1, 1.2, …

**What this project is for:** to show how far free data reach. Sport belongs to the millions who play and follow it, yet the data on defence, build-up play and entire leagues sit behind commercial licences. We do not guess and we do not ask rights holders: we measure only what anyone can recompute from free data, with the same rules for everyone – and show openly where the wall stands.

---

## 0. What may change

- **Model 1.0 is frozen:** this text and its results stay as they are, as the reference.
- **Every change is the next step: 1.1, 1.2, …** (Steve, 2026-12-08: no big jumps). That holds for a change to the formula, the weights, the windows or the admission criteria as much as for new data or a new field. Each step gets a new version of this text, its date and its reason, and its results are shown next to those of the step before.
- **New data under unchanged rules** (new seasons, corrected raw data) is a data update of the current step, with a changelog line; it needs no new step.
- **Always:** rules are written before computing; a rule changed after a result was seen is a new version, and old and new results are both kept. Every number has a source and a date. A gap stays a gap; nothing is estimated, imputed or filled in.

## 1. The question

All-Time Peak asks how far an athlete stood above the best of his own time in his own field, and how much remains of him beyond the results. The answer is a model computed from freely available data, not a proof. "GOAT" is the name of place 1 of the model and is always shown as such.

There are **two lists, never ranked against each other:** individual sports and team sports. In a team sport the measured result is shared with teammates or with material built by a team, and open data cannot take that share out; Formula 1 counts as a team sport (the car). So there are **two GOATs**, one per list. (A joint list failed its fairness test and stays in the archive.)

## 2. Admission: who is in the index

A **field** is a sport, a gender and, in team sports, a role. It enters the index only if it meets all seven criteria; a field that fails keeps its own list on the page, marked "not in the index" with the criterion it fails. No exceptions, no requests to rights holders; unclear means out.

| | Criterion |
|---|---|
| K1 | **Results, not votes.** The main measure counts titles, wins or season statistics, not awards decided by a jury or a vote. |
| K2 | **Full reference group.** At least 23 athletes with a value in the main measure. |
| K3 | **Country known** for at least 80 % of the 50 best of the main measure (from the data, the Olympic medal list or Wikidata: country for sport P1532, else citizenship P27 if there is exactly one). |
| K4 | **Same data basis** for every athlete of the field: one window, one measure. |
| K5 | **Free licence** for every source of the main measure (free of charge, with credit; a non-commercial licence only while the page is non-commercial, and named). |
| K6 | **Legacy available:** a Wikidata item with at least one Wikipedia article and a year of birth. |
| K7 | **Role named.** A team field measures one role or all roles of its sport, and its label says which; every role, part of the game or span of seasons that free data do not reach is a named gap of that field. Nobody measurable is left out because others of his sport cannot be measured; nobody unmeasurable is guessed. |

Today: 44 of 53 fields, 26 sports (21 individual, 5 team). Out: eight fields with jury awards only (K1: handball men and women, football women, field hockey men and women, rugby union men, ice hockey women, basketball women) and darts women (K2).

**Team sports, roles and gaps (K7):**

| Sport | Measured | Named gaps |
|---|---|---|
| Football | attack: goals and assists, club, from 2009-10 | goalkeepers, defenders, midfielders whose game is build-up or defence; everything before 2009-10 |
| Ice hockey | forwards; defencemen by attack (points); goalkeepers by save percentage, 1982-83 to 2017-18 | defensive play; defencemen and goalkeepers from 2018-19 |
| Basketball | every position (box score) | individual defence beyond steals and blocks |
| American football | quarterbacks, to 2022 | every other position; seasons from 2023 |
| Formula 1 | drivers | the share of the car |

**Individual sports** have no roles, but they have gaps, named the same way: women's boxing; in cricket bowlers, short formats and women; in baseball the Negro Leagues and seasons from 2022; World titles before 1950 (gymnastics), 1973 (swimming) and 1983 (athletics), where only Olympic titles count.

Tested and not published: a World Cup measure by position from every free World Cup line-up 1930–2026. For goalkeepers and defenders the free data hold only the team's goals conceded, not saves or tackles; the test ranked Neuer 104th of 284 goalkeepers and Beckenbauer 468th of 1,221 defenders. That is false precision, so it is shown as evidence of the gap, not as a ranking.

## 3. The value of an athlete in his field

Every field has one **main measure** and may have **variants** that measure the same thing with other data or another method (docs/FIELD_MEASURES.md). A list that measures only part of a field's role (a scorer list) is not a variant.

All measures are taken against the athlete's own time:
- **Season models** (football, basketball, ice hockey, American football, tennis, chess, Formula 1, boxing; boxing's seasons are years of an Elo, see below): each season's value against the top ten of that season, d = (value − mean of the top ten) / their spread. Career blocks: D = mean of the best five seasons, P = best three seasons in a row, L = seasons with d ≥ 1 (at most 15), T = share of the available titles won. Weights: D 0.40, P 0.25, L 0.20, T 0.15 (ice hockey, American football, Formula 1); with the strength blocks E (own Elo) and S (strength of the rivals) D 0.30, P 0.20, L 0.15, T 0.15, E 0.10, S 0.10 (tennis, chess, boxing); with S as strength of league or playoff opponents D 0.36, P 0.225, L 0.18, T 0.135, S 0.10 (football, basketball).
- **Baseball:** career OPS (batters) and ERA (pitchers) relative to the league of each year.
- **Cricket:** the Test batting average against the average of all other Test batsmen of the same years.
- **Title fields** (athletics, swimming, gymnastics, wrestling, judo, karate, table tennis, squash, golf, darts, sumo, MMA): individual titles at the events every athlete of the window could win, each counted once – for athletics, swimming and gymnastics Olympic Games plus World Championships (gymnastics: World Championships from 1950, the first edition after the war with apparatus finals for men and women).
- **Win fields** (alpine skiing, cross-country skiing, biathlon, road cycling): World Cup wins, where the data allow weighted by the number of races per season; big wins in cycling.
- **Boxing, the data:** the season model above runs on an Elo over all bouts between world champions (men). Everything comes from English Wikipedia: the champions from the "World <class> boxing champions" categories, the weight class from each world title won, bouts and world title bouts (block T) from each boxer's record. No other source.

## 4. Lead over the field: X

For each field, list variant and scenario: X = (value − mean of places c … c+n−1) / spread of places 1 … n.
- n, the number of rivals: **10 or 20** (5 was dropped: five values are too few to measure a spread).
- c, where the reference starts: **place 2, 3 or 4**, so that one or two other greats of the same time do not make a champion smaller.
- The ten best of the main measure of each field are its **ranked athletes**; an athlete missing from a variant takes that variant's lowest value.

## 5. Weights for the field

X is multiplied by two weights, each a scenario axis (on or off):
- **Size:** √(ln M / ln M_ref), M = national member federations of the field's world federation, M_ref = the median over the admitted fields.
- **Breadth:** √(ln(1+B) / ln(1+B_ref)), B = effective number of countries among the 50 best of the field's main measure, taken in windows of 20 athletes neighbouring in time and averaged (an unbiased estimate, at most 20), B_ref = the median.

## 6. Scenarios

Variants (up to 3) × rivals (10, 20) × size (on, off) × breadth (on, off) × start (2, 3, 4) = **72 scenarios**, each weighing the same. Our lists are the **mean over all scenarios**, never one chosen setting.

## 7. Standing in the list: K

In each scenario, K = (X − mean of all ranked athletes of the list) / their spread, separately for individual and team sports.

## 8. Legacy

What remains beyond the results, from open Wikipedia and Wikidata data:
- **Identity:** the athlete's Wikidata item, found through his English article or, without one, by name and sport.
- **Aura** = ln of the number of Wikipedia language editions with an article (Wikidata sitelinks).
- **Impact** = Σ w·ln(1 + links) / Σ w over the ten Wikipedias with the most active editors on 2026-12-08 (en, fr, es, de, it, ja, ru, zh, pl, fa), w = √(active editors), links = articles of that Wikipedia that link to the athlete's article directly or through a redirect (no article = 0).
- **Era correction:** one straight line of each against the year of birth over the ranked athletes of the index; the distance to the line counts (the uncorrected value is a stress variant).
- Each is scaled half against the ranked athletes of his own field and half against all ranked athletes of the index; **Legacy = ½ Aura + ½ Impact.**

## 9. The DL Peak score and the GOAT

- **DL Peak score = (1 − w)·K + w·Legacy**, w = 10, 15, 20 or 25 % (dominance counts at least three quarters).
- Only **Elite** athletes (top 3 of a field by mean X) are in this list.
- **Runs:** every scenario once with all fields and once without each field in turn (45 runs with today's 44 fields), × the four Legacy weights × Legacy corrected and uncorrected = 25,920 runs.
- **Order:** the mean DL Peak score over the runs that contain the athlete. Beside it, as robustness: the share of all runs in which he is first and in the top three of his list.
- A GOAT, king or card from a team field names its role ("first in team sports, measured: football, attack").

## 10. The ladder

| Rank | Who |
|---|---|
| **GOAT** | place 1 of each list (individual sports, team sports) |
| **Apex** | places 1–3 of each list: the three kings |
| **Alpha** | top ten of each list |
| **Hunter** | first of a field by mean X (ties share it) |
| **Elite** | places 1–3 of a field by mean X (ties at place 3 included) |

## 11. The builder

The visitor's own list, computed in the browser from the published numbers only (main variant of each field): list (individual or team), rivals (10, 20), where the reference starts, size (federations, off), breadth (on, off), how strongly size counts (damped, strong), Legacy (0–25 %), and a weight per sport (0–2). Our setting is marked; every lever says it is a matter of taste. Settings live in the link; nothing is stored.

## 12. What a result is

A result is the order with its robustness (shares of first places and top-three places) and its named limits and gaps.

## 13. Named limits (shown on the page)

- Team sports stand on 5 sports and 7 fields, 3 of them ice hockey; no women's team sport meets K1, so the team list is men only.
- The gaps of K7 (section 2).
- Data begin with the records of each source; whoever dominated before them or outside them is missing (for example the WHA in ice hockey, the Negro Leagues in baseball). Gymnasts before 1950, swimmers before 1973 and athletes before 1983 count Olympic titles only.
- The gaps of the individual sports (section 2): women's boxing; cricket bowlers, short formats and women; baseball from 2022.
- **Short windows make a lead easier.** X compares an athlete with the best of his field's window. Football is measured from 2009-10 only (15 years), basketball over 50, cricket over 130: a short window holds fewer greats, so place 2 in football counts about as much as place 1 in the NBA (Lewandowski 1.46, Jordan 1.44). Across all fields the effect is weak (correlation of window length with the leader's X −0.14, with place 3 −0.29), football is the extreme. A common window for every field is the next step (1.1).
- Legacy favours recent decades and large-language media (corrected by year of birth and by ten languages, not removed).
- Size counts federations, not players: open player numbers for every sport do not exist.

## 14. Reproducibility

`PYTHONHASHSEED=0 python3 scripts/rebuild_all.py` rebuilds every list from data/raw (check sums in data/raw/CHECKSUMS.sha256); the tests run before every push. Three checks before model 1.0: an own check, an independent recomputation from the rules (matched the published scores to three decimals) and an external review.
