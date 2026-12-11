# All-Time Peak – Season metrics per sport

Version 2.18 · 2026-12-04 · Weights approved by Steve (2026-12-04); v2.2 adds the basketball position rule (no weight change). Nothing computed yet. Replaces v1 (one number per sport was too thin and rewarded only offence; Steve, 2026-12-03).

## Principle

- The season metric `m` is a **profile of several components**, not one number.
- Each component is standardised within the season **and the same position group** (defenders vs defenders, centres vs centres, goalkeepers vs goalkeepers). Then the components are combined with the weights below.
- Offence, playmaking and defence each have a component where data exists. Where a stat was not recorded in an era, it is left out **for the whole field of that season**, the other weights are rescaled, and the season is flagged.
- **Assist weight `a`** (assist relative to a goal/basket) is a model parameter, not a fact. Default 0.75, always shown with a sensitivity run over 0.5–1.0. Reason: an assist creates the chance but the finisher completes it; in ice hockey up to two assists are credited per goal, so equal weight would over-count assists.
- Individual awards (MVP, Ballon d'Or, Norris, Vezina, etc.) are a separate check across positions and count in T.

## Data depth (added 2026-12-03, Steve: "play it through as far as possible")

Every athlete gets a data-depth grade, shown next to the score:

- **A, full:** all components for most seasons (roughly the 2000s onward in team sports).
- **B, partial:** some components missing (roughly 1970s–1990s).
- **C, thin:** mainly scoring, titles and awards (before the 1970s).

Lower depth means wider uncertainty ranges; a C athlete is never placed above an A athlete with a non-overlapping range on thin evidence alone. Modern legends are scored first because data is richest there.

## Components and weights

| Sport | Components (weight) | Not recorded in early eras |
|---|---|---|
| Basketball | Scoring per game (0.25) · Shooting efficiency, true shooting % (0.15) · Assists per game (0.20) · Rebounds per game (0.15) · Defence: steals + blocks per game (0.25) | Steals/blocks before 1973-74; rebounds before 1950-51 |
| Ice hockey, skaters | Goals per game (0.30) · Assists per game, × a (0.25) · Plus/minus per game as defence proxy (0.25) · Points share of team (0.20) | Plus/minus before 1959-60 |
| Ice hockey, goalkeepers | Save % (0.60) · Goals against per game vs league (0.40) | Save % before the 1980s |
| Football, outfield | Goals per match (0.40) · Assists per match, × a (0.25) · Defence/build-up where recorded (tackles, interceptions, progressive passes) (0.35) | Assists before the 1990s; defensive stats before ~2000 |
| Football, goalkeeper | Team goals conceded per match vs league (0.50) · Clean-sheet rate (0.50) | Team-dependent; flagged |
| Tennis | Match win rate (0.50) · Win rate vs top-10 opponents (0.30) · Service + return games won (0.20) | Serve/return stats before 1991 |
| Formula 1 | Share of season points (0.40) · Head-to-head vs teammate, races and qualifying (0.40) · Wins share (0.20) | – |
| Athletics | Season best as % gap to season's 10th best (0.70) · Championship placing (0.30) | – |
| Boxing (2-year window) | Wins vs current or later world champions (0.50) · Wins vs ranked opponents (0.30) · Stoppage rate in those wins (0.20) | Rankings before 1925 |

## Basketball position groups (v2.2, 2026-12-04, set before the grouped run)

Positions come from Wikidata (P413, CC0). Mapping: point guard, shooting guard → G; small forward, power forward, point forward → F; center → C; swingman → G and F. Players listed in more than one group are standardised in each of their groups and their season value is the mean over those groups. Players without a Wikidata position are standardised against the whole season pool and flagged. Field for d: top 10 of the season across all groups (the season value is already position-relative).

**Removed 2026-12-11 (RULES v1.81): the NBA.com values and the runs built on them (results/nba_v1a to v4) are gone; basketball is measured by RAPTOR (results/nba_raptor_v2.csv).** (History, no longer used.) Pool per season: NBA.com "Season Leaders" list (NBA's own qualification rule) with at least 50 games. Seasons of the pilot athletes that miss NBA's qualification but have 50+ games are added from their career pages and scored against the same season parameters.

## Boxing on the career level (v2.3, 2026-12-04, approved by Steve; replaces the two-year windows)

**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** Source of the field: The Ring year-end rankings per weight class, 1924–2025 (open-boxing rankings.csv; position 0 = Ring champion, 1–10 = top 10). One list per class and year, the same for every era.

Unit: a boxer's year-ends in the Ring top 10 (any class; if ranked in two classes in one year, the better position counts once).

- **D (dominance):** share of the boxer's ranked year-ends spent as Ring champion (position 0).
- **P (peak):** longest run of consecutive year-ends as Ring champion, in years.
- **L (longevity):** number of year-ends as Ring champion or No. 1 (cap 15).
**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** - **T (titles):** world title bouts won / world title bouts contested (open-boxing bouts.csv).

Reference population (RULES v1.3 analogue): every boxer who was Ring champion at at least one year-end. Barred years (RULES §2) are removed: Muhammad Ali 1967–1969, when The Ring kept him as champion while he was banned from boxing. Bootstrap resamples a boxer's ranked year-ends. Main and efficiency weights as in RULES v1.4.

Limits: ordinal ranks, not margins; The Ring's own judgement decides the list; title bouts only for T.

**v2.4 (2026-12-04, found in boxing run 2):** The Ring named no champions in most classes from about 1990 to 2001, so the best boxers of that period (e.g. Roy Jones Jr., No. 1 from 1993 to 2000) could not reach position 0. Rule: in a class and year where The Ring list has no champion, its No. 1 counts as top (position 0). Year-ends missing from the source (e.g. 2010) stay missing. Run 2 without this rule is kept for comparison (results/boxing_v2_without_v2_4.csv).

## Boxing v2.5 (2026-12-04, Steve: refine the method; fixed before the v2.5 run)

Two blocks added, one rule changed. The v2.4 run stays for comparison.

**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** - **Q, quality of opposition:** number of *different* opponents beaten in world title bouts who were world champions at some point in their career (open-boxing champion IDs). Rematches against the same opponent count once.
- **S, strength of era:** for each year-end the boxer was at the top of his class, the share of that class's Ring top 10 (positions 0–10) who were world champions at some point; S is the mean over his top years. High S = he was on top when the field was full of champions (e.g. heavyweight 1970s), low S = a thinner field.
- **P bridging:** a class change does not break the run at the top if the boxer is at the top of the new class at the next listed year-end, with at most one year-end in between in which he is not listed; year-ends missing from the source do not break a run either.

Boxing weights (main): D 0.30 · P 0.20 · L 0.15 · T 0.10 · Q 0.15 · S 0.10.
Boxing weights (efficiency): D 0.30 · P 0.20 · L 0.075 · T 0.175 · Q 0.15 · S 0.10.
These are boxing-specific; the four-block weights of RULES §4 stay for all other sports.

**v2.6 (same day, found in the v2.5 run):** "world champion at some point" (any sanctioning body) is not era-neutral: since the 1980s four bodies crown champions, so almost every modern top-10 boxer counts and S and Q rose for every modern boxer (S for W. Klitschko 0.74, Ali 0.39). v2.6 counts a boxer as a top opponent only if he was at the top of a Ring list at least once (one per class and year in every era). v2.5 results are kept for comparison.

Known limits:  S uses The Ring's top 10, so The Ring's judgement still matters; title bouts only.

## American football, quarterbacks (v2.7, 2026-12-04, fixed before the first NFL run)

Source: nflverse player_stats_season (regular season, 1999–2024). Position group: quarterbacks only (other positions later, each in its own group).
Eligible season: at least 200 pass attempts. Field: all eligible quarterbacks of the season; d vs their top 10.

Season components (standardised within the season's eligible quarterbacks):
- passing EPA per dropback (attempts + sacks) 0.35
- adjusted net yards per attempt, ANY/A = (passing yards + 20·TD − 45·INT − sack yards) / (attempts + sacks) 0.30
- touchdown rate (TD / attempts) 0.15
- interception rate, inverted (−INT / attempts) 0.10
- passing yards per game 0.10

T: (AP MVP awards + 0.5 × Super Bowl wins as the champion team's starting quarterback) / eligible seasons. Starting quarterback = the champion team's quarterback with the most pass attempts that season.
Limits: rushing by quarterbacks not counted; team and offensive line strongly affect quarterback numbers; seasons before 1999 not in the source.

## Football, top-5 leagues, modern era (v2.8, 2026-12-04, fixed before the first football run)

Source: league season pages of the English Wikipedia (Premier League, La Liga, Serie A, Bundesliga, Ligue 1/Division 1), tables "top goalscorers" and, where present, "top assists" (RULES v1.1: Wikipedia as last resort; check: each season's top scorer against a second source where available, and the pilots' totals against their profiles).
Seasons: 1995-96 to 2024-25.
Field per league-season: every player in either table. Season value m = 0.62·z(goals) + 0.38·z(assists) within the league-season; where a season has no assist table, goals only for everyone (v2.1 rule). A player listed only in one table has the other value missing for that season, and m uses the available component only (flagged). d vs the top 10 of the league-season by m.
Population: players with at least 5 league-seasons in these tables. T: (Ballon d'Or wins + 0.5 × league titles) / eligible seasons — league titles from the same season pages (champion club = player's club in the table).
Limits: only scorers and assist leaders appear, so midfield and defence are invisible; goals per match is not available, season totals are used (same schedule within a league-season); penalties are not separated; leagues of different strength are not corrected (a goal in Serie A 1998 counts like one in Ligue 1 2015 relative to its own field).

## Depth C football (v2.1, Steve 2026-12-04)

Where no season field exists (no top-scorer lists per league season), outfield players of depth C are measured on the career level:

| Component | Weight | Note |
|---|---|---|
| League top-scorer titles, share of active seasons | 0.40 | From federation or RSSSF top-scorer lists |
| Margin to 2nd-best scorer in those seasons | 0.20 | Only where the 2nd place is recorded; otherwise left out and reweighted |
| Goals per official match, career | 0.40 | Official matches only; compared with other depth-C forwards of the same era |

Goalkeepers of depth C: own team's goals conceded per match vs league, per season (team level, flagged).
Depth C results are never merged into the seasonal list without their wider uncertainty range.

## Football, same rule for every league (v2.9, 2026-12-04, Claude under Steve's standing go; fixed before run 3)

Reason: run 2 showed that the Wikipedia season pages carry assist tables mostly for La Liga (22 of 155 league-seasons). Mixing goals and assists there and goals only elsewhere treats players by league, not by play.
Rule: the main football list uses **goals only in every league-season**; the field is the top-scorer table. The goals-plus-assists list (v2.8 rule) stays as a labelled variant, not the main result, until one assist source covers all leagues.

## Football career method, first run (v2.10, 2026-12-04, Claude under Steve's standing go; fixed before any data were read)

Puts the v2.1 depth-C rule into practice for players without season fields, and measures modern players the same way as a bridge.

**Pool (fixed in advance):**
- Ballon d'Or winners 1956–1994 who played as forwards or attacking midfielders: Matthews, Di Stéfano, Kopa, Luis Suárez Miramontes, Sívori, Law, Eusébio, Bobby Charlton, Flórián Albert, George Best, Rivera, Gerd Müller, Cruyff, Blokhin, Simonsen, Keegan, Rummenigge, Paolo Rossi, Platini, Belanov, Gullit, Van Basten, Papin, Roberto Baggio, Stoichkov. Not in the pool: Yashin (goalkeeper, own method), Masopust, Beckenbauer, Matthäus (midfield and defence; this method only sees goals).
- Pilot and Steve's names: Pelé, Maradona, Bergkamp, Ronaldo Nazário (whole career, incl. PSV).
- Bridge, depth A players from the seasonal list: Messi, Cristiano Ronaldo, Lewandowski, Kane, Mbappé, Ibrahimović, Henry.

**Components:**
| Component | Weight | Definition in this run |
|---|---|---|
| Top-scorer titles per season | 0.40 | Titles as top scorer of a national top-division league (shared titles count), from the player's English Wikipedia honours section, checked against the league's top-scorer list. Divided by club seasons, counted from the infobox year ranges (union of years; European season leagues end−start, calendar-year leagues end−start+1). Argentine Metropolitano and Nacional count as two competitions per year. |
| Margin to 2nd | 0.20 | Not in this run (2nd place not collected); weight moved pro rata to the other two. Open point. |
| Goals per league match | 0.40 | League goals ÷ league matches, summed over the infobox senior career (all clubs and divisions). Standardised within the era group of the career midpoint: up to 1969, 1970–1989, from 1990. |

Score = weighted mean of the z-values over the whole pool. Uncertainty: 1000 draws (seed 20261203): titles ~ Binomial(seasons, share), goals ~ Poisson(goals); rank range 5–95 %. Weight variants ±50 % as in RULES.
Flags: infobox seasons include youth, loan and lower-division years for everyone; titles in weaker leagues (e.g. Saudi Arabia, USA) count like others; Pelé's league is the Campeonato Paulista. Results stay a separate list and are never merged into the seasonal list.

## Football: judgement of contemporaries (v2.11, 2026-12-04, Claude under Steve's standing go; fixed before any data were read)

Why: goals and scorer titles do not see playmakers and defenders (career method run 1: Cruyff 18, Maradona 14). Before 1995 there are no assist or event data. The only era-wide signal for every position is how the experts of the time ranked players. RULES §1a allows individual awards for team sports.
This is a **separate list**. It measures reputation among contemporaries, not performance data, and is labelled so.

**Awards (podium places 1–3 per year, from the English Wikipedia award pages):**
- Ballon d'Or (1956–, 2020 not awarded). Eligibility: Europeans only 1956–1994, players at European clubs 1995–2006, worldwide from 2007.
- South American Footballer of the Year (El Mundo / El País, 1971–).
- FIFA World Player of the Year (1991–2009) and The Best FIFA Men's Player (2016–).

**Per year:** 1st = 3 points, 2nd = 2, 3rd = 1; a player gets the best of the awards in a year (no double counting).
**Pool:** every player with at least one podium place in these awards (rule-based, no hand selection).
**Main score:** sum of podium points over the career. **Variants for the rank range:** 5/3/1 points; podium years counted (1/1/1); wins only. Rank range = best and worst rank over main plus variants.
**Known gaps (shown per player):** years without any award open to the player (e.g. Pelé 1956–1970, Maradona's Ballon d'Or years before 1995, Di Stéfano before 1956) are counted as missing, not as zero, and the list says how many prime years were uncovered. No points share: from 2022 the Ballon d'Or publishes ranks only, so ranks are used for all years.

## Football judgement, revision (v2.12, 2026-12-04, after run 1; Claude under Steve's standing go)

Problem seen in run 1: from 1986 the South American award (El País) only covers players at clubs in the Americas, a regional field. Mixed with the worldwide awards it lifted players who were never in the world's top three (Tevez 10th, Verón 22nd, Chilavert 28th) above Gerd Müller and Eusébio.
Rule: the South American award counts **only for 1971–1990**, the years in which no worldwide award was open to South Americans (Ballon d'Or Europeans only, FIFA award from 1991). From 1991 only Ballon d'Or, FIFA World Player and The Best count. Run 1 stays as a variant (results/football_judgement_v1.csv).

## Football overview of the three lists (v2.13, 2026-12-04, Claude under Steve's standing go; fixed before computing)

The three football lists measure different things (season goals 1995–2026, career goals all eras, judgement of contemporaries). They are **not merged into one score**.
The overview shows, per player, the rank and percentile in each list (percentile = share of the list's pool ranked below or level, 1 − (rank − 1)/N) and "–" where the player is not in a list.
Players shown: everyone in the career pool, the top 20 of each list, and the players Steve named (Zidane, Ribéry, Robben). Reading order: number of lists in which the player is in the top 10 %, then the best percentile. This order is for reading only; it is not a result.
Name mapping: "Ronaldo" in the seasonal list = Ronaldo Nazário.

## Football career method: margin to the 2nd scorer (v2.14, 2026-12-04, Claude under Steve's standing go; fixed before computing)

Fills the open component of v2.10 (weight 0.20).
- Per title season: margin = own goals ÷ goals of the best other scorer − 1. Shared title = 0.
- Player value M = mean margin over the title seasons where the 2nd place was found. Seasons not found are left out; a player with no recorded title season has no M, and his score uses T and G at 0.5 each (as in run 1).
- M is standardised over all players who have it (no era groups: a ratio to the same season's 2nd scorer is already era-neutral).
- Weights with M: T 0.40, M 0.20, G 0.40. Uncertainty as in v2.10 (M is not resampled).
- Sources and gaps: data/seasons/football_career_margins_v1.csv (RSSSF and Wikipedia season pages); 1995+ top-5 seasons from the seasonal raw file.

## Tennis, singles, Open Era (v2.15, 2026-12-04, Claude under Steve's standing go; fixed before computing)

Source: Jeff Sackmann's ATP and WTA match files (CC BY-NC-SA 4.0), via the archival mirror github.com/Aneeshers/tennis-sackmann-archive (upstream snapshot June 2026; tour-level matches 1968 to May 2026). Men and women are separate lists.
**Season metric: Elo rating.** Elo already weighs every win by the opponent's strength, so it works across eras without counting titles twice.
- All tour-level singles matches in the files (Grand Slams, tour events, year-end finals, Olympics, Davis/Fed Cup), in date order and by round within a tournament. Walkovers are left out.
- Start 1500. K = 250 / (matches played + 5)^0.4 (the FiveThirtyEight tennis Elo). No surface split, no bonus for Grand Slams.
- Season value = Elo at the end of the calendar year. A season is eligible with at least 20 matches in that year.
- d = standard deviations above the top 10 year-end Elo of eligible players (as in every sport). 2026 is incomplete (to May) and has no season value; its matches still move the ratings.
**Blocks:** D, P, L as in RULES. T = Grand Slam singles titles ÷ (4 × eligible seasons).
**Population:** players with at least 5 eligible seasons; reference group as in v1.3 (any season with d ≥ 0).
**Limits:** amateurs and professionals before 1968 were separate circuits (Laver's, Rosewall's and Gonzales's pro years are missing); early Australian Opens were often skipped by top players; Elo needs a few seasons to settle, so the first Open Era years carry wider error.

## Chess, open rating list (v2.16, 2026-12-04, Steve: chess belongs in; Claude fixed the rule before computing)

**Season metric: the official Elo rating.** Chess has kept Elo since 1970 (FIDE), so no own model is needed.
- Season value for year y = the player's rating in the first list published in year y+1 (end-of-year snapshot). d = standard deviations above the top 10 of that list (as in every sport).
- Sources: OlimpBase historical FIDE lists 1967–2001 (top 20 per list; "free for non-commercial use, cite the source"); Wikidata Elo statements (P1087, CC0, monthly FIDE values imported) for the January lists 2002–2026 (players rated 2640 or more). The FIDE rating site itself is not used: its terms forbid storing any part of it.
- Second-source check: Wikidata January values against FIDE's own top list for 2002, 2005, 2010 and 2014 (read, not stored). Wikidata's January 2001 values do not match OlimpBase and are only used as the inactivity baseline for 2002. A Wikidata January list with fewer than 10 players rated 2700+ is treated as a data gap (2022 and 2023 are incomplete in Wikidata), so seasons 2021 and 2022 are missing. Added 2026-12-04 before computing.
- Inactive players: a season without rated games is left out. Before 2002 the known case in the top 10 is Fischer 1973–1975 (frozen rating after the 1972 match). Wikidata also keeps ratings of inactive players, so from 2002 a rating that is unchanged against the previous January counts as inactive and is left out (FIDE's own rule: one year without games). Added 2026-12-04 before computing, after seeing Kamsky (inactive 1996–2004) in the Wikidata January 2002 values.
- **T** = years as world champion of the classical title line (Spassky 1969–71, Fischer 1972–74, Karpov 1975–84, Kasparov 1985–99, Kramnik 2000–06, Anand 2007–12, Carlsen 2013–22, Ding 2023, Gukesh 2024–) ÷ eligible seasons. The split FIDE titles 1993–2006 are not counted (flag).
- Population: players with at least 5 seasons in the lists; blocks and weights as in RULES.
**Limits:** no ratings before 1967 (Capablanca, Lasker, Botvinnik's prime, Tal's peak are missing; Chessmetrics would be a later step); rating inflation across decades is answered by the distance to the same list's top 10, not by raw numbers; women are in the open list (Judit Polgar), a separate women's list is not built yet.

## Boxing with Elo over world title bouts (v2.17, 2026-12-04, Steve: "Boxen mit Elo"; fixed before computing)

Second boxing measure next to the career method (v2.3–v2.6); both stay, neither replaces the other until Steve decides.
**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** - Bouts: open-boxing bouts.csv, world title bouts 1912 to today, status FINISHED. Win = 1, draw = 0.5, no contest left out. Boxers are identified by champion_id, challengers without one by name.
- Elo as in tennis (v2.15): start 1500, K = 250 / (bouts so far + 5)^0.4, no weight-class split (one pound-for-pound pool; boxers who change class carry their rating).
- Season value = Elo at the end of the year for boxers active that year (a title bout in that year or the year before). d = standard deviations above the year's top 10 active boxers.
- Barred years as in v2.3 (Muhammad Ali 1967–1969) are left out.
- Blocks D, P, L as in RULES; T = title bouts won ÷ title bouts fought (as in v2.3). Main and efficiency weights of RULES v1.4. Population: boxers with at least 5 active seasons.
- Limits: only title bouts are in the data (non-title wins against strong opponents are missing); the many belts since the 1960s mean more title bouts per year in later eras, so modern ratings can move further; one pool for all classes means a heavyweight and a flyweight never meet, so their ratings are linked only through the shared 1500 start.

## Boxing Elo, field per weight class (v2.18, 2026-12-04, after run 4; Claude under Steve's standing go)

Problem seen in run 4 (v2.17): the pound-for-pound field grew from 34 active title fighters in 1950 to 267 in 2002 and 307 in 2016 (more classes, four belts). The top 10 of such a large pool sit close together, so nobody can stand far above it: Roy Jones Jr (7th of 267 in 2002) and Lennox Lewis end up with negative dominance, Joe Louis (1st of 34 in 1950) far ahead. That is field size, not performance.
Rule: same Elo ratings as v2.17, but d is measured against the top 10 of the boxer's own weight class in that year (class of his last title bout up to that year-end). A class-year needs at least 3 active boxers, otherwise the season has no value. Everything else as v2.17. Run 4 stays as a variant (results/boxing_elo_v1.csv).

## Boxing career method, identity fix (v2.20, 2026-12-04, found while checking Lomachenko; fixed before recomputing)

Problem: run 3 matched The Ring year-end entries to title bouts by name. Where the two lists spell a name differently (Vasiliy/Vasyl Lomachenko, Saul Alvarez, Gennady Golovkin, Miguel Angel Cotto, nicknames in brackets), the boxer had no title bouts, T became a gap, and he was left out: 59 of 484 Ring champions, among them Golovkin, Álvarez, Cotto, Lomachenko, Spence, Bradley, Winky Wright, Sergio Martínez, Galíndez and Braddock.
Rule: a Ring entry is identified by its champion_id where the source gives one; only entries without an ID are matched by name. Method and weights unchanged. Run 3 stays as results/boxing_v3_v2_6.csv; the fixed run is results/boxing_v3_v2_6_idfix.csv and becomes the main boxing result.

## Boxing Elo over full Wikipedia records (v2.21, 2026-12-04, Steve: "guck auf Wikipedia"; fixed before computing)

Replaces the title-bout-only Elo (v2.17/v2.18), which stays as a variant.
**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** - **Pool:** every world champion in open-boxing champions.csv whose English Wikipedia article has a "Professional boxing record" table. Source: those tables (CC BY-SA), used under RULES v1.1 as last resort. Cross-check: every pool bout that is also a title bout in open-boxing bouts.csv is compared on year and winner; mismatches are listed and the bout is left out.
- **Identity:** a boxer is his Wikipedia article (redirects resolved). An opponent is a pool member only if the record links to that article; unlinked or other opponents are outside the pool.
- **Bouts:** every bout between two pool members, title or not, counted once. If the two articles disagree on the result, the bout is left out and listed. Win 1, loss 0, draw 0.5; no contest and no decision left out. Activity: a boxer is active in a year with any professional bout in his record (pool or not).
- **Elo:** start 1500, K = 250 / (pool bouts so far + 5)^0.4, bouts in date order, one pound-for-pound rating.
**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** - **Season:** Elo at year-end for active boxers (a bout that year or the year before). d against the top 10 of the boxer's weight class that year (class of his latest world title reign begun by that year-end; before his first reign, the class of the first reign; open-boxing reigns.csv). A class-year needs at least 3 active pool boxers. Barred years: Muhammad Ali 1967–1969.
**[History: open-boxing data removed 2026-12-11, RULES v1.81; boxing now from Wikipedia, see v2.21 ff.]** - **Blocks and weights:** RULES v1.5 (D, P, L, T, E, S; S = Elo of the class top 10 without the boxer in his best 5 seasons). T = world title bouts won / world title bouts (open-boxing, by champion ID). Population: boxers with at least 5 seasons.
- **Variant "close decisions" (hypothesis 10):** wins by split decision (SD) or majority decision (MD) count 0.5 for both boxers, as an undecided bout. Everything else unchanged. Both lists are shown.
- **Fetch note (2026-12-04, before computing the final run):** a first pass missed 333 champions, among them Ali, Lewis, Pacquiao, Chávez and Lomachenko, whose record sits under a differently named heading or in a linked sub-article ("Main article: …"). A second pass accepts any section heading containing "boxing record" or "professional record" (not amateur, kickboxing or exhibition) and follows a hatnote link once. Same table parsing otherwise.
- **Limits:** opponents outside the pool (contenders who never won a world title) are not rated, so losses to them are missing; Wikipedia records are compiled by volunteers and can be incomplete for early eras.

## Tennis run 2: strength and competition (v2.19, 2026-12-04, Steve; fixed before computing)

Same Elo, seasons, population and reference group as v2.15. Added per RULES v1.5:
- E = mean of the player's 5 highest year-end Elo values (eligible seasons).
- S = for the player's best 5 seasons by d, the mean year-end Elo of that season's top 10 eligible players other than the player; mean over those seasons.
- Main weights D 0.30 · P 0.20 · L 0.15 · T 0.15 · E 0.10 · S 0.10. Bootstrap resamples seasons jointly for d, E and S. Shown beside it: rank with the v2.15 weights (without E and S) and the efficiency weights.
- Published with the top-10 mean Elo per year, so the era drift is visible.
Run 1 stays as it is (results/tennis_*_v1.csv).

## Chess run 2: strength and competition (v2.22, 2026-12-04, Steve: Elo counts in the main score; fixed before computing)

Same lists, seasons, inactivity and gap rules as v2.16. Added per RULES v1.5:
- E = mean of the player's 5 highest season ratings (official FIDE Elo).
- S = for the player's best 5 seasons by d, the mean rating of that season's top 10 other than the player; mean over those seasons.
- Weights D 0.30 · P 0.20 · L 0.15 · T 0.15 · E 0.10 · S 0.10; bootstrap resamples seasons jointly. Shown beside it: rank with the v2.16 weights.
- Known limit, stated before computing: FIDE ratings at the top rose over the decades (the top-10 mean per year is published with the result). Whether that is inflation or real strength is disputed; E and S therefore favour later players, and the run 1 list stays visible.
Run 1 stays as results/chess_v1.csv.

## Boxing hybrid: Ring career method plus Elo (v2.23, 2026-12-04, Steve: "Elo plus Ringwertung"; fixed before computing)

Test of a combined ranking; both source lists stay as they are.
- Population: boxers scored in both lists (Ring career method with identity fix, results/boxing_v3_v2_6_idfix.csv; Elo over Wikipedia records, results/boxing_wiki_elo_main.csv), matched by name as written in the champion list.
- Each list's score is turned into a z-score within this common population. Hybrid = 0.5 · z(Ring) + 0.5 · z(Elo). Equal weights because neither list has a claim to be better: the Ring list is fairer across eras, the Elo list sees every opponent.
- Shown with both source ranks and, as range, the widest span of the two lists' 5–95 % rank ranges re-ranked inside the common population is not computed; instead the hybrid is recomputed with weights 0.25/0.75 and 0.75/0.25 and the best and worst rank are shown.
- Limit: the Elo half still favours boxers since about 1980 (v2.21), so the hybrid carries half of that bias.

## NFL quarterbacks, Super Bowl starters corrected (v2.24, 2026-12-04; fixed before recomputing)

Problem in run 1: the Super Bowl starter was taken as the champion team's quarterback with the most regular-season pass attempts. That is wrong where the starter changed during the season (2000 Baltimore: Tony Banks instead of Trent Dilfer; 2017 Philadelphia: Carson Wentz instead of Nick Foles), and 1999 was missing (the data file codes the St. Louis Rams differently).
Rule: the winning starting quarterback of each Super Bowl is taken from a fixed list (English Wikipedia "List of Super Bowl starting quarterbacks", rev. 1388420014). Everything else as v2.7. Run 1 stays as results/nfl_qb_v1.csv; the corrected run is results/nfl_qb_v2.csv.

## Formula 1, Schumacher 1997 (v2.25, 2026-12-04, Claude under Steve's standing go; closes an open point, no recomputation)

The FIA excluded Michael Schumacher from the 1997 championship classification (collision with Villeneuve at Jerez) but let his race results, wins and points stand. Rule: we follow the official record. His 1997 results stay in the season metric (they are his results on track); the season carries the flag "excluded from the championship classification"; no title is involved (Villeneuve was champion). The source data already count it this way, so results/f1_v1_3 is unchanged.

## Handball, men: honours list (v2.26, 2026-12-04, Steve: handball belongs in; fixed before computing)

No permitted season statistics exist (IHF and EHF publish per tournament only), so handball gets an honours list like the football judgement list, not the D/P/L/T model.
- Honours counted: IHF World Player of the Year (1988–2025; not awarded 1991–93, 2017, 2020, 2022) = 3 points; most valuable player of a World Championship, Olympic tournament or European Championship = 2; top scorer of one of these tournaments = 1 (shared top scorers get 1 each).
- Sources (English Wikipedia, CC BY-SA, last resort under RULES v1.1): "IHF World Player of the Year" rev. 1378442726; "IHF World Men's Handball Championship" rev. 1374993663 (top scorers); "European Men's Handball Championship" rev. 1386062782 (top scorers, MVPs 1994–2026); the tournament articles of the World Championships 1938–2025 and Olympic tournaments 1976–2024 (MVP and top scorer from the infobox). Cross-check: World Championship top scorers appear in two articles; they must agree on the player.
- Range: the rank is also computed with weights 2/2/1 and 3/2/0; best and worst rank are shown.
- Limits: MVP awards are only recorded from 1990 (World Championship), 2004 (Olympics) and 1994 (European Championship), the player award from 1988, so players before about 1990 can only score as top scorers; medals with the national team are not counted, because complete squad lists are not collected yet (gap, not estimate); goalkeepers and defenders can only score through awards; club handball (Champions League, leagues) is not in.

## Ice hockey, NHL skaters: whole field over the season scoring leaders (v2.27, 2026-12-04, Steve: whole field, not only Gretzky; fixed before computing)

Puts the ice-hockey sheet into practice with what a permitted source offers (NHL terms forbid compiling; RULES v1.1 exception: Wikipedia tables with cross-check). Like football v2.9, the field is the season's leader table.
- **Field:** the "Scoring leaders" table of each English Wikipedia article "YYYY–YY NHL season", 1917–18 to 2025–26 (about ten players by points, with games, goals, assists). No season 2004–05 (lockout).
- **Season metric:** (goals + a · assists) per game, a = 0.75 (METRICS assist weight). d = standard deviations above the mean of the listed players of that season. A season is eligible only if the player is listed. Plus/minus and points share of team are left out for the whole field (not available for all seasons); flagged.
- **Blocks:** D, P, L as in RULES. T = (Hart Memorial Trophy awards + 0.5 × Stanley Cups won with the team the table lists for him that season) ÷ eligible seasons. Sources: Wikipedia "Hart Memorial Trophy" and "List of Stanley Cup champions".
- **Population:** players with at least 5 listed seasons; reference group as in RULES v1.3. Main and efficiency weights; bootstrap as usual; in addition the rank range for a = 0.5 and a = 1.0.
- **Cross-check:** the first row of each season table is compared with the points leader in Wikipedia "Art Ross Trophy" (awarded from 1947–48) by player; mismatches are listed, the season is flagged.
- **Limits:** only forwards and a few defencemen who reached the scoring leaders are visible; goalkeepers and defence are not measured. Seasons outside the leader table do not count, so longevity is understated for players who were good but not top ten. Before 1942 the league had few teams and short seasons; before 1926 other major leagues competed (PCHA, WCHL). WHA seasons are not in.

## Football: club Elo and league strength (v2.28, 2026-12-04, Steve: team Elo as competition; fixed before computing)

- **[Replaced 2026-12-11, RULES v1.82: the same Elo (K 20, home 60, start 1500) now runs on the schochastics results (ODC-By 1.0), see METRICS v2.32; engsoccerdata is no longer used.]** **Source:** engsoccerdata by James Curley (github.com/jalapic/engsoccerdata, commit 872c5c3, GPL ≥ 2; compiled from RSSSF and others): top-tier league results of England (1888–2024/25), Spain, Italy, Germany, France, Portugal and the Netherlands, and the European Cup / Champions League 1955–2017. clubelo.com is not used (no readable terms).
- **Elo:** every club starts at 1500 at its first top-tier match. K = 20, home advantage 60 points (none in finals on neutral ground is not modelled), result 1 / 0.5 / 0, matches in date order. A club entering the top tier for the first time, or returning, takes the mean rating of the clubs that left that league after the previous season (first season of a league: 1500), so promotion does not change a league's mean; only European matches move rating between leagues.
- **League strength** of a league-season = mean Elo of its clubs after the last match of the season.
- **Use (RULES v1.6):** football main list (v2.9, goals) gets S = mean league strength over the player's best 5 seasons by d. Run 3 stays as results/football_v3.csv; the new run is results/football_v4.csv, with the rank without S beside it.
- **Gap found while computing:** the source has no English top-tier results for 2022–23; that season is skipped in the Elo and takes the league strength of 2021–22. Seasons after the last one in the source (2025–26) take the last value.
- **Limits:** European results in the source end in 2017, so league strengths are frozen at their 2016–17 relation from 2017–18 on (flagged); before 1955 the leagues are not linked. Only the top tier is rated. League strength says nothing about a single opponent.

## NBA: strength of eliminated playoff opponents (v2.29, 2026-12-04, Steve; fixed before computing)

- **Series:** every playoff series 1985–2026 from the English Wikipedia articles "YYYY NBA playoffs" (series headings "A vs. B" and the line "X wins series").
- **Team strength:** regular-season wins ÷ games of the losing team, from the standings tables of "YYYY–YY NBA season".
- **Player to team:** the team of each season from the regular-season table of the player's Wikipedia article; in a season with several teams, the last one listed.
- **S** = mean strength of the opponents eliminated in all series the player's team won in his eligible seasons (the seasons in data/seasons/nba_relevant_v1_3.txt). At least 3 series, otherwise no S.
- **Run:** results/nba_v3.csv with RULES v1.7 weights and the rank without S beside it; run 2 stays.
- **Cross-check:** the Finals winner of each year must equal the champion list already used in run 2 (titles per player must match where the player was eligible).
- **Limits:** a team's regular-season record is a coarse strength measure (injuries, resting players, conference imbalance); the first round is counted like the Finals; S rewards strong opposition only in series that were won.

## Ice hockey run 2: all skaters, defencemen, goalkeepers (v2.30, 2026-12-04, Steve: use every open source; fixed before computing)

- **Source:** Hockey Databank v13 (data/raw/open/hockey_databank; Scoring, Goalies, Master, AwardsPlayers, SeriesPost, Teams), NHL seasons 1917-18 to 2017-18. Seasons 2018-19 to 2025-26: the Wikipedia scoring-leader tables of run 1 (leaders only).
- **Skaters:** value as in v2.27, (G + 0.75·A) / GP, stints of one season added. Eligible: games played ≥ half of the season's team schedule. Field = the ten highest values of the season (from 2018-19: the listed leaders). Titles: Hart 1 + Stanley Cup 0.5 (team of the last stint), share of eligible seasons.
- **Defencemen (own list):** players with position D; same value; field = top ten defencemen; titles Norris 1 + Hart 1 + Cup 0.5. Ends 2017-18.
- **Goalkeepers (own list):** eligible with minutes ≥ 40 % of the team schedule × 60. Value = save percentage where shots against are recorded for every eligible goalkeeper of the season (from 1982-83), otherwise minus goals against per 60 minutes. Field = top ten; titles Vezina 1 + Hart 1 + Cup 0.5. Ends 2017-18.
- **Population:** at least 5 eligible seasons; reference group, weights, bootstrap as usual.
- **Cross-check:** goals and assists of every Wikipedia leader row 1917–2017 against the Databank row of the same player and season.
- **Limits:** other leagues (WHA, PCHA, WCHL, NHA) are in the source but not in the lists, so Howe's and Hull's WHA years are missing. From 2018-19 only leaders are visible for skaters, nothing for defence and goalkeepers. Goals against before 1982 measure the team as much as the goalkeeper; the Vezina before 1981 went to the team with the fewest goals against. No Norris before 1953-54.
- **Output:** results/nhl_v2.csv, nhl_defence_v1.csv, nhl_goalies_v1.csv, open_data_runs_v1.md. Run 1 stays.

## NBA run 4: seasons from 1946-47 (v2.31, 2026-12-04, Steve: use every open source; fixed before computing)

- **Source for 1946-47 to 2009-10:** databaseBasketball.com download 2009 (data/raw/open/databasebasketball): season totals of every NBA player. ABA rows are not used in this list. Traded players: the season total row.
- **Season value:** the v2.2 components and weights (scoring, true shooting, assists, rebounds, steals + blocks), standardised within the position group (G, F, C from the source's player table). A component not recorded in a season (rebounds before 1950-51, steals and blocks before 1973-74) is dropped and the other weights rescaled.
- **Eligible:** games played ≥ 60 % of the most games any player had that season. Field = top ten of the season.
- **Removed 2026-12-11 (RULES v1.81): the NBA.com values and the runs built on them (results/nba_v1a to v4) are gone; basketball is measured by RAPTOR (results/nba_raptor_v2.csv).** **Seasons 2010-11 to 2025-26 (history):** the stored season values of run 2 (data/seasons/nba_relevant_v1_3.txt, 46 players, NBA.com). Other players have no values after 2009-10.
- **Titles:** MVP 1 (Wikipedia list, awarded from 1955-56) + championship 0.5. Champion = winner of the last playoff game of the year in FiveThirtyEight's game file (to 2015), then the Finals rows of the v2.29 series file. The player's team = his team row in the source (none in a season with a trade); from 2010-11 the v2.29 team file.
- **S (RULES v1.7):** as v2.29, with the playoff series before 1985 built from FiveThirtyEight's game file (a series = all playoff games of two teams in one year; loser strength = regular-season share of wins from the same file). Team codes of the two sources are linked by the season's win–loss record.
- **Cross-checks:** new season values against the stored NBA.com values for the same player-seasons 1984-85 to 2009-10 (correlation); series built from the game file against the Wikipedia series file 1985–2015.
- **Limits:** no ABA seasons (Erving, Gilmore, Barry); MVP not awarded before 1955-56, so Mikan's era has only team titles; before 1973-74 defence is invisible in the value; players who became relevant only after 2009-10 and are not among the 46 are missing.
- **Output:** results/nba_v4.csv (summary results/open_data_runs_v1.md). Runs 2 and 3 stay.

## NBA second view: RAPTOR (v2.31b, same date)

FiveThirtyEight's historical RAPTOR file, 1976-77 to 2021-22: season value = wins above replacement (regular season and playoffs, the file's `war_total`). Field = top ten of the season; titles as above. Own list (results/nba_raptor_v1.csv), not mixed into run 4: it is another author's composite, includes defence and playoffs, and covers 46 seasons only.

## Football run 5: every goal, results to 2025 (v2.32, 2026-12-04, Steve: use every open source; fixed before computing)

- **Goals:** schochastics/football-data, `goals_time` (data/raw/open/football_schochastics): every league goal with scorer for the Bundesliga from 1963-64 and for England, Spain, Italy and France from 1990-91, complete seasons to 2023-24. Seasons 2024-25 and 2025-26: the Wikipedia scorer tables of run 3.
- **Season value:** league goals of the season (v2.9: goals only, same rule for every league). Field = the ten highest scorers of the league-season; every scorer gets a d. From 2024-25 the field is the listed table.
- **Player identity:** the name as written in the source, compared without accents and case. Two different players with the same spelling would be merged (limit).
- **Titles:** Ballon d'Or 1 (winners from data/seasons/football_award_podiums_v1.csv, from 1956) + league title 0.5 for the club the player scored most for. Champion from 1995-96: the Wikipedia value already in the run-3 file. Before 1995-96: the table rebuilt from the goals file (matches of a club that do not appear are goalless draws; 2 points per win, 3 in England; ties by goal difference). Rebuilt tables are checked against the Wikipedia champions 1995-96 to 2023-24 with the points rule of the time. Exception: France 1992-93 has no champion (title withdrawn).
- **S (RULES v1.6):** league strength from a new club Elo (same parameters as v2.28) over schochastics `games.parquet`: top divisions of England, Spain, Italy, Germany, France, Portugal and the Netherlands plus Champions League, UEFA Cup / Europa League and Conference League, 1888 to September 2025. A tie decided on penalties counts as a draw. Output data/seasons/football_league_strength_v2.csv. This closes the two gaps of v2.28 (Europe after 2017, England 2022-23).
- **Cross-checks:** season top scorer of the goals file against the run-3 Wikipedia table, 1995-96 to 2023-24 (same player, same goals); rebuilt champions as above; league strengths v2 against v1 up to 2016.
- **Limits:** own goals are not marked in the source and count for the name given; Bundesliga players have 27 more seasons of visibility than the other four leagues; no goals before 1990 outside Germany, so the career lists (v2.10, v2.14) remain the view on older players; cup and European goals are in the source but not used here.
- **Output:** results/football_v5.csv (summary results/open_data_runs_v1.md). Runs 3 and 4 stay.

## NFL quarterbacks from 1950 (v2.33, 2026-12-04, Steve: use every open source; fixed before computing)

- **Source:** nfeloqb `qb_elos.csv` (data/raw/open/nfeloqb): every game 1950 to 2025 with the starting quarterback of each team and his game VALUE (FiveThirtyEight's quarterback measure from passing and rushing numbers, adjusted for the opposing defence; FiveThirtyEight to 2022, nfeloqb's continuation after). Season 2026 is in progress and left out. NFL and AFL (1960–69) games both count.
- **Season value:** mean game VALUE over the player's regular-season starts. Eligible: starts ≥ half of his team's regular-season games. Field = top ten of the season.
- **Titles:** AP MVP 1 (Wikipedia list, from 1957) + 0.5 for starting and winning the season's deciding game: the Super Bowl from 1966; the NFL and the AFL championship games 1960–1965; the NFL championship game before 1960.
- **Cross-check:** Super Bowl winning starters 1999–2024 against the fixed list of v2.24.
- **Relation to run 2:** run 2 (nflverse, EPA-based, 1999–2024) stays. This is a separate list with a longer view and another author's measure.
- **Limits:** VALUE is FiveThirtyEight's formula, not ours; after 2022 the continuation is another author's model; quarterbacks only.
- **Output:** results/nfl_qb_v3.csv.

## Chess before 1967: Chessmetrics (v2.34, same date; fixed before computing)

- **Source:** Chessmetrics ratings by Jeff Sonas, yearly lists 1851–2000 and monthly 2001–2004 (data/raw/open/chessmetrics; the December list of each year is used for 2001–2004).
- **Season value:** the player's rating in the year's list. Field = top ten of the year. Rating as E (RULES v1.5); S = mean rating of the top ten without the player.
- **Titles:** world champion title held at the year's end 1 (list from data/raw/chess or the chess run file), share of eligible years.
- **Use:** an own list over 1851–2004 with one rating method for all eras. The FIDE lists (runs 1 and 2) stay the main view from 1967.
- **Limits:** Chessmetrics is a retroactive calculation by one author; its weighting of old games and its inflation correction are his choices. Ends in 2004 (Carlsen not in it).
- **Output:** results/chess_chessmetrics_v1.csv.

## Formula 1 on F1DB (v2.35, same date)

- **Source switch:** F1DB release of 2026-12-04 (CC BY 4.0) replaces Jolpica (CC BY-NC-SA) for the F1 list. Method unchanged (v1.3).
- **Check:** every season's champion and points of the top ten must match the Jolpica run; differences are listed. If all match, the F1 list keeps its numbers and only the source changes.

## Olympic honours lists: athletics, swimming, artistic gymnastics (v2.36, 2026-12-04; fixed before computing)

- **Source:** KeithGalli/Olympics-Dataset (collected from Olympedia), Summer Games 1896 to 2020 (Tokyo, held 2021). Paris 2024 is not in the source.
- **What counts:** individual medal events of the Olympic Games only (no relays, no team events, no Youth Olympic Games, no non-medal or handicap events of 1900–1906, no Intercalated Games). Points per Olympic final place: 1st 8, 2nd 7 … 8th 1. Medals stripped for doping are as the source records them (no medal).
- **List:** athletes ranked by total points; ties by golds, then medals. Men and women in one list with a column for the event gender. No model blocks, no rank range: four-yearly Games give too few seasons for D, P and L (RULES needs 5). This is a record list (layer 1–2), not a ranking under the model.
- **Limits:** Olympics only; world championships (from 1983 in athletics, 1973 in swimming) and world records are not in; athletes with many events (swimming, gymnastics) collect more points than one-event athletes; boycotts (1980, 1984) cost whole fields their Games.
- **Output:** results/olympic_athletics_v1.csv, olympic_swimming_v1.csv, olympic_gymnastics_v1.csv.

## Olympic record lists, correction (v2.37, 2026-12-04, Steve's question: Ottey first without a gold)

Two faults in v2.36: (1) the source's `place` is the place in the last round an athlete ran, not the final place: a heat win counted as a final win (Ottey 2004 200 m, "1"; Bolt 2004 200 m heat, "5"). (2) Points 8 to 1 rewarded many finals over winning.
Rule from now: medals only (the only places the source records reliably), ordered as an Olympic medal table: golds, then silvers, then bronzes. No points, no own weights. v2.36 lists are replaced.

## Across sports: fields and variants (v2.38, 2026-12-04, RULES v1.8; fixed before computing)

| Field | Main list (value) | Variants |
|---|---|---|
| Boxing | boxing_hybrid_v1 (hybrid) | boxing_v3_v2_6_idfix, boxing_wiki_elo_main (score) |
| Tennis, men | tennis_atp_v2 | tennis_atp_v1 |
| Tennis, women | tennis_wta_v2 | tennis_wta_v1 |
| Chess | chess_v1 | chess_v2, chess_chessmetrics_v1 |
| Football | football_v5 | football_v4, football_career_v3, football_judgement_v2 |
| Handball | handball_v1 (points) | – |
| Ice hockey, skaters | nhl_v2 | nhl_v1 |
| Ice hockey, defencemen | nhl_defence_v1 | – |
| Ice hockey, goalkeepers | nhl_goalies_v1 | – |
| Basketball | nba_v4 | nba_raptor_v1, nba_v3 |
| American football, quarterbacks | nfl_qb_v3 | nfl_qb_v2 |
| Formula 1 | f1_v1_3 | – |
| Athletics, men / women | olympic_athletics_v1 (individual golds, by gender) | – |
| Swimming, men / women | olympic_swimming_v1 (golds) | – |
| Gymnastics, men / women | olympic_gymnastics_v1 (golds) | – |

Scenarios: variant k of every field at once (main where a field has fewer variants), each with field sizes 5, 10, 20. Identity across lists by surname and first initial. Output results/cross_sport_v1.csv and .md.
Limits: depth of field not corrected; record-list fields use one count (golds) where model fields use four to six blocks; Olympic fields count the Games only (no world championships), which shortens the elite of athletics and swimming.

## Athletics and swimming with World Championships (v2.39, 2026-12-04, Steve: Bolt's profile is incomplete; fixed before computing)

- **Value:** individual golds at the Olympic Games (v2.37 source, to 2020) plus individual golds at the World Championships (Wikipedia medallist lists, athletics from 1976/1980/1983, swimming from 1973, to 2025; data/raw/open/world_championships_golds.txt). Relays not counted. Gymnastics unchanged (Olympics only).
- **Joining names:** first name plus first part of the last surname, accents ignored ("Jackie Joyner" = "Jackie Joyner-Kersee", "Shelly-Ann Fraser" = "Shelly-Ann Fraser-Pryce"); fixed aliases: Valerie Vili = Valerie Adams; Aleksandr Popov = Alexander Popov; Michael Groß = Michael Gross. Wilson Boit Kipketer (steeplechase) is not Wilson Kipketer (800 m).
- **Lists:** results/championship_athletics_v1.csv, championship_swimming_v1.csv (golds, then silvers, then bronzes, both events counted).
- **Dominance list:** these become the main lists of the athletics and swimming fields; the Olympic-only lists become variants (so the rank ranges show both).
- **Limits:** athletes before 1983 (athletics) and 1973 (swimming) had only the Olympics; since 1991/2001 World Championships come every two years, so modern athletes have more chances. World records and winning margins are still not counted; Paris 2024 is not in the Olympic source.

## Football run 6: goals and assists (v2.40, 2026-12-04, Steve: "without assists half the character is missing"; fixed before computing)

- **Source:** schochastics/football-data `goals_time2` (commit 6ba5e7e, ODC Attribution): every league goal with scorer and, where recorded, assist provider; extracted to data/raw/open/football_schochastics/goals_assists_2000_2025.csv.gz. Assists are recorded from 2009-10 in the five big leagues (about three quarters of goals have one; penalties and solo goals have none). Run 6 therefore covers 2009-10 to 2024-25, top five leagues. Own goals are not counted.
- **Season value (v2.8 rule, now with one source for all leagues):** m = 0.62·z(goals) + 0.38·z(assists) within the league-season, over every player with at least one goal or assist. Field = the ten best m of the league-season.
- **Second list, creators:** assists only, same field rule. It answers "who sets up team-mates" (Müller profile claim 2, measure now fixed as: league assists per season, distance to the ten best of the league-season, top five leagues 2009–2025; minutes played are not in the source, so not per 90).
- **Names:** the source writes "Surname I." ("Messi L."); identity = surname + initial within the five leagues, joined with the run-5 names where both match in the same league-season.
- **Titles:** Ballon d'Or 1 + league title 0.5 (club the player scored or assisted most for; champions as in run 5).
- **S:** league strength v2 (as run 5).
- **Limits:** no minutes, so a player with few games is not credited per game; seasons before 2009-10 are not in this run (Messi's first five seasons, Müller fully covered); an assist is the data provider's judgement.
- **Output:** results/football_v6.csv (goals and assists), results/football_creators_v1.csv (assists).
- **Dominance list:** football_v6 joins the football field as a variant (main stays run 5, which reaches back to 1963; run 6 starts in 2009).

## Honest limits

- Old eras: defence is mostly invisible in the data. Early defenders, and players like Maradona whose value was creation, stay under-measured; flagged, not estimated.
- Plus/minus is a weak defence proxy (team-dependent).
- Established composite stats (e.g. Win Shares, PER) are copyrighted computations of others' sites; we compute our own from raw box-score numbers only.

Weights are a judgement; approved by Steve on 2026-12-04. Changes only as a new version.

## Football run 7: best available measure per season (v2.41, 2026-12-04, RULES v1.12; fixed before computing)

- Seasons 2009-10 to 2024-25, top five leagues: the run-6 value (0.62 · z goals + 0.38 · z assists within the league-season).
- All other seasons (Bundesliga 1963-64 to 2008-09, other top-5 leagues 1990-91 to 2008-09): the run-5 value (league goals).
- Identity: a run-6 name (surname + initial) is joined to a run-5 player where exactly one run-5 player with that surname and initial scored the same number of goals in the same league-season; the join learnt there holds for all his seasons. Unjoined run-6 names stay as their own players.
- Identity, corrected after the first run (2026-12-04; a matching rule, not a model change): the first run split Ibrahimović, Rooney, Gómez and others into two players, because the two goal files differ by a goal now and then and one initial can be two players in two leagues. Now: the join is learnt per league; a season votes for the one run-5 player with the same goals, or else for the only run-5 player with that surname and initial (also one-word names such as "Neymar", and ß = ss); the join needs three of four votes. 6,553 of 7,262 run-6 names joined, 53 ambiguous; no player is listed twice.
- Blocks, weights (WEIGHTS_TEAM_S), titles (Ballon d'Or + 0.5 · league title) and S (league strength) as in run 5.
- New column seasons_with_assists: how many of the player's counted seasons are measured with assists.
- Output results/football_v7.csv. In the dominance list it replaces run 5 as main football list; runs 5 and 6 become variants.
- Result run 7 (results/football_v7.csv, 359 players): Messi alone in tier 1 (range 1–1); then Lewandowski, Mbappé, Cristiano Ronaldo, Gerd Müller (rank 5, range 3–13), Kane, Ibrahimović, Suárez. Thomas Müller rank 45 (range 34–59), 16 of 16 seasons with assists. Dominance list with run 7 as main football list: Messi 5th (range 3–99), with depth of field 4th (range 2–70).

## Cricket, Test batting (v2.42, 2026-12-04, RULES v1.14; fixed before computing)

- Source: Wikipedia "List of <country> Test cricketers" for all twelve Test nations (revisions in data/raw/cricket/wikipedia_test_batting_extract.txt); 3,289 player rows, 2,459,681 runs; extract of the 105 rows with 1,000+ runs and an average of 45+.
- Lists: results/cricket_batting_v1.csv (2,000+ runs, main), cricket_batting_1000_v1.csv, cricket_batting_5000_v1.csv; columns rank, player, country, career, tests, runs, average.
- Dominance list: field "Cricket, Test batting", value = average; the three lists are its variants (main first).
- Result (2026-12-04): main list 83 batsmen; Bradman 99.94 first in all three, next Pollock 60.97 (2,000+), Sid Barnes 63.06 (1,000+), Barrington 58.67 (5,000+). Dominance list run 4: Bradman 2.98 and Phelps 2.77 share tier 1 (range 1–2), both near the ceiling of X; lead over the rest (RULES v1.15): Bradman 26.9, Phelps 7.4, ranks 1 and 2 in every scenario.

## Baseball (v2.43, 2026-12-05, RULES v1.16; fixed before computing)

- Source: Baseball Databank, clone of github.com/cbwinslow/baseballdatabank (fork of chadwickbureau/baseballdatabank, whose original is no longer reachable), commit 8a908d51833ee99b56fce165c93dc99ee8886d6f (2022-10-22), seasons 1871–2021. Check values before use: career home runs Ruth 714, Aaron 755, Bonds 762, Gehrig 493, Williams 521.
- Season OPS = OBP + SLG; OBP = (H + BB + HBP) / (AB + BB + HBP + SF); SLG = (H + 2B + 2·3B + 3·HR) / AB; PA = AB + BB + HBP + SF + SH. League OPS from all batters of the league and year. Stints in one league and year are summed.
- Season ERA = 27 · ER / IPouts; league ERA from all pitchers of the league and year; weight IPouts.
- Lists: results/baseball_batters_v1.csv (5,000 PA), _3000_v1, _7000_v1; results/baseball_pitchers_v1.csv (1,500 IP), _1000_v1, _2500_v1. Columns rank, player, bats/throws, career, PA or IP, value, plus HR (batters) or W (pitchers).
- Result (2026-12-05): batters (5,000 PA, 1,032): Ruth 157.8, Williams 155.2, Bonds 144.7, Gehrig 143.0, Hornsby 141.4; order as in the published OPS+ (Ruth 206, Williams 190, Bonds 182), our ratio is compressed (OPS / league OPS instead of OBP and SLG each against the league). Pitchers (1,500 IP, 761): Kershaw 170.0, Pedro Martinez 168.2, Walter Johnson 163.8; with 1,000 IP Mariano Rivera 225.7 first. Dominance list run 5: Ruth 7th (X 2.11, range 6–15), lead over the rest 7th (3.22, range 5–14).
- Known difference, not changed after the result: the published OPS+ adds OBP and SLG ratios separately, which weighs slugging more and would widen Ruth's lead over Williams. Whether to add it as a variant is for a later rule, fixed before computing.

## Wrestling (v2.44, 2026-12-05, RULES v1.17)

- Source: data/raw/wrestling/wikipedia_world_level_champions_extract.txt (three Wikipedia lists of World and Olympic champions; revisions and check sums in the file); Olympic medals from the open Olympic data (to 2020).
- Lists: results/wrestling_men_v1.csv, wrestling_women_v1.csv (world-level titles), olympic_wrestling_men_v1.csv, olympic_wrestling_women_v1.csv (variant). Not in the depth weighting: the survey has no wrestling share.
- Result: men Karelin 12, López 10, Medved 10, Saitiev 9; women Yoshida 16, Icho 14, Obara 9. Dominance list run 6: Karelin 7th (range 6–61), Yoshida 8th (range 4–29); lead over the rest Karelin 3.53, Yoshida 3.49.
- Run variant (2026-12-05, RULES v1.19): data/raw/wrestling/wikipedia_title_runs_extract.txt; results/wrestling_runs_men_v1.csv, wrestling_runs_women_v1.csv. Men: Karelin 12 straight (1988–1999), then Rezantsev, Medved, Khadartsev 7. Women: Yoshida 16 straight (2002–2015), Icho 7. Dominance list run 7: Karelin 7th (range 2–61), Yoshida 8th (range 2–29).

## Reproducibility (2026-12-05, PLAN 2.1)

- scripts/rebuild_all.py rebuilds every list from data/raw with PYTHONHASHSEED=0 and checks data/raw/CHECKSUMS.sha256 and results/FROZEN.sha256 first. Ties in the championship and Olympic lists are now broken by name. Effect of both fixes: ranks inside ties and a few bootstrap rank ranges moved slightly (for example Carlsen 17–230 → 17–225); no main rank in the top 40 of the dominance list changed.

## Breadth (v2.45, 2026-12-05, RULES v1.21)

- scripts/breadth_run.py, results/breadth_v1.csv: effective number of countries among each field's 50 best; 15 fields with country data.
- Broadest: athletics women 15.5 (18 of 50 without country), wrestling women 10.1, men 9.9, gymnastics men 8.6, F1 7.7. Narrowest: baseball 1.13 (both), ice hockey 1.4–1.6 (NHL fields: Canada 39–42 of 50).
- Limits: athletics and swimming lists have no country for World Championship medallists without an Olympic medal (12–18 of 50); the Soviet Union counts as one country; ice hockey and baseball measure their league, not the sport.
- Added 2026-12-05 (RULES v1.21a): football 10.0 (10 of 50 without a single Wikidata match, among them Cristiano Ronaldo, Mbappé, Suárez, Salah and Neymar, so football is broader still), chess 11.7, handball 11.7, tennis men 8.9, women 8.2, boxing 3.5, basketball 1.2 (17 of 50 without a match), American football QBs 1.0. Raw: data/raw/wikidata/countries_top50_2026-12-05.txt.
- Limits: Wikidata's "country for sport" splits one person's country by era for some (chess: Soviet Union and Russia both appear), which inflates chess a little; football measures the nationalities in the top five European leagues, not the world.

## Alpine skiing and road cycling (v2.46, 2026-12-05, RULES v1.24)

- scripts/ski_cycling_run.py; raw extracts in data/raw/skiing/ and data/raw/cycling/ (revisions and check sums inside). Lists: alpine_men_v1, alpine_women_v1, olympic_alpine_men_v1, olympic_alpine_women_v1, cycling_road_v1, cycling_grand_tours_v1.
- Result: Stenmark 86, Shiffrin 110, Merckx 33 big wins. Main list (pool-weighted): Merckx 5th, Shiffrin 6th, Stenmark 9th. Breadth: skiing 7.0 and 8.0 (Austria, Switzerland), cycling 5.7 (Italy, Belgium). Size: no comparable survey share (neutral).

## Cross-country skiing and biathlon (v2.47, 2026-12-05, RULES v1.25)

- data/raw/nordic/wikipedia_world_cup_wins_extract.txt (revisions and check sums inside); lists crosscountry_men_v1, crosscountry_women_v1, biathlon_men_v1, biathlon_women_v1 and olympic_crosscountry_*/olympic_biathlon_* (variants). Breadth: cross-country from the World Cup lists, biathlon from the Olympic medal lists (the biathlon World Cup list gives no nation).
- Result: Klæbo 113, Bjørgen 114, Bjørndalen 95, Forsberg 42. Main list: Klæbo 5th, Forsberg 11th, Bjørgen 12th, Bjørndalen 17th.
- Named limit, larger here than anywhere: the number of World Cup races per season has grown (sprints from 1996, stage events from 2006); career totals compare eras unfairly. Level and length per season (RULES v1.20) address it.

## Alpine World Cup wins weighted by races per season (v2.48, 2026-12-05, RULES v1.26)

- Raw: data/raw/skiing/wikipedia_seasons_extract.txt, 60 season pages 1966–67 to 2025–26 (revision per season inside): races per season and gender, the ten best win counts per season, season wins of every skier with 10+ wins. Pre-1980 parallel slaloms left out (not counted by the career lists); five name changes merged.
- Data check (§3i-1): top 20 per gender against the career lists: 22 exact, 17 within 1–2, Odermatt +3 (career list older than the end of 2025–26). Passed; joint winners written without a separator stay as one string (a handful of single wins).
- scripts/ski_cycling_run.py → alpine_men_adj_v1, alpine_women_adj_v1: adj_wins = Σ wins × R_ref / R_s (R_ref median 35 men, 33 women); D and L from season d against the season's ten best. Main value of the alpine fields; career totals and Olympic golds are variants.
- Result: Stenmark 98.6, Hirscher 62.2, Tomba 54.5, Odermatt 53.9; Shiffrin 99.8, Moser-Pröll 87.6, Vonn 78.4. Main list: Stenmark 4th (was 10th), Shiffrin 12th (was 7th), Forsberg enters the top ten (10th). List A: Shiffrin 4th, Stenmark 7th. Skiers with fewer than five winning seasons (Killy, Greene) have no D.

## Cross-country and biathlon World Cup per season (v2.49, 2026-12-05, RULES v1.26)

- Raw: data/raw/nordic/wikipedia_seasons_extract.txt, 45 cross-country season pages (1981–82 to 2025–26) and 49 biathlon season pages (1977–78 to 2025–26), revision per season inside. New reader for all page layouts: every table with a "Winner" column under a calendar, race or podium heading; relays, team and mixed events and cancelled races left out; stages and tour overall wins counted, as the career lists count them; ties credit each winner; 14 name changes merged.
- Data check (§3i-1, top 20 per field against the career lists, differences of 1–2 allowed):
  - Biathlon women: 18 exact, 2 within 1–2 (Forsberg 41 against 42, Elvira Öberg 14 against 16). **Passed.**
  - Biathlon men: 12 exact, 6 within 1–2; Roetsch 10 against 15, Kirchner 7 against 11 (1980s and early 1990s; likely World Championship races that counted for the World Cup then and are not on the season pages). **Failed.**
  - Cross-country men: 18 exact, 1 within 1–2; Klæbo 116 against 113. **Failed** (by one win over the limit).
  - Cross-country women: 15 exact, 4 within 1–2; Diggins 34 against 31. **Failed** (by one win over the limit).
- Found on the way: the alpine men's check (v2.48) let Odermatt's +3 through with a reason; by the letter of §3i-1 that is a fail as well. Open for Steve: apply the rule strictly (alpine men, cross-country and biathlon men back to career totals) or a new rule version with a tolerance that scales with the total. Until he decides, alpine stays as computed in v2.48, and the three failed nordic fields stay on career totals.
- scripts/ski_cycling_run.py → biathlon_women_adj_v1 (R_ref 25; seasons 1982–83 to 1984–85 left out, incomplete on the pages): Forsberg 46.1, Disl 39.2, Domracheva 33.1, Neuner 32.6. Main value of the field. Main list: Forsberg stays 10th.

## Rule §3i-1 applied strictly (v2.50, 2026-12-05, Steve: "streng")

- Alpine men failed the check (Odermatt 57 against 54, beyond ±2), so the men's field goes back to career totals; alpine_men_adj_v1 removed, the men's season data stay in the raw extract. Alpine women (all within ±2) and biathlon women stay weighted; cross-country and biathlon men stay on career totals (v2.49).
- Main list: Bradman, Phelps, Messi, Ledecky, Klæbo, Merckx, Karelin 7th, Yoshida, Stenmark 9th, Forsberg 10th; Bjørgen 11th, Shiffrin 12th. List A has no alpine men again (career totals carry no level and length per season).

## Individual and team lists (v2.51, 2026-12-05, RULES v1.27)

- scripts/cross_sport_pool.py also writes cross_sport_pool_individual_v1 (22 fields) and cross_sport_pool_team_v1 (8 fields): same X, weights and 72 scenarios, ranks and ranges within each list; rank_joint gives the place in the joint list. TEAM_FIELDS in scripts/cross_sport_run.py.
- Individual: Bradman, Phelps, Ledecky, Klæbo, Merckx, Karelin, Yoshida, Stenmark, Forsberg, Bjørgen. Team: Messi, Gidsel, Schumacher, Gretzky, Orr, Mikkel Hansen, Manning, Lewandowski, Hašek, Karabatić; LeBron James 13th, Jordan 18th.
- Site: both lists first, the joint list after them with "not a fair comparison"; page title "All-Time Peak" (Steve).

## King of Kings, ways A and D (v2.52, 2026-12-05, RULES v1.29)

- scripts/cross_sport_pool.py → king_A_v1 (K, K_rest, ranges over 72 scenarios), king_A_fairness_v1, king_D_v1.
- A: Messi (team) K 2.26, Bradman 2.15, Phelps 1.01, Gidsel 0.97, Ledecky, Klæbo, Schumacher, Gretzky, Merckx, Orr. Ranges: Messi 1–84, Bradman 1–7. By K_rest: Messi 3.68, Bradman 2.77.
- Fairness test (§3l): 5 team athletes in the top ten, 11 in the top 20; all 72 scenarios inside the band. Passed.
- Caveat kept with the result: the team list stands on 8 fields; its ten best are spread wider (Messi 2.67, then 2.02 down to 1.00) than the individual list's (2.98 down to 2.26), so a lead counts for more there. To be recomputed as team fields are added (§3k).
- D: Bradman (X 2.98, lead 0.24 over Phelps, 22 fields) and Messi (X 2.67, lead 0.65 over Gidsel, 8 fields), not ranked.

## Football scorer list out of the field (v2.53, 2026-12-05, RULES v1.30)

- football_career_v3 renamed "Goalscorers across eras" on the page; removed from the football variants in scripts/cross_sport_run.py. The football field now has 5 variants (run 7, 5, 6, 4, judgement); scenarios in the pool list and King of Kings: 60 (was 72, the largest field sets the number of list variants).
- Team list: Messi range 1–5 (was 1–53). King of Kings A: Messi first in the main scenario, range 1–10 (was 1–84), first in 25 of 60 scenarios; Bradman range 1–7, first in 11; Phelps first in 13. Fairness test passed in all 60. New column scenarios_first.
- Open check: do other fields carry variants that measure only a part (Olympic golds only in the winter fields and wrestling)? To be looked at under the §3m rule.

## Fair profiles, top group, ladder (v2.54, 2026-12-05, RULES v1.31 and v1.31a)

- Football field = football_full_v1 (scripts/football_full.py): run 6 (2009-10 to 2024-25, goals and assists), players with 5+ seasons in the window and at least half of their recorded seasons inside it (122 players). Messi first (389 goals, 196 assists, 14 of 19 seasons in the window), Lewandowski, Mbappé, Cristiano Ronaldo. Runs 4, 5, 7 and the judgement list stay as own lists, not variants.
- Legends without a fair measure: results/legends_v1.csv, 28 footballers from the top 20 of runs 7, the judgement and the scorer list who are not on the full basis (Pelé, Gerd Müller, Zidane, Platini, Beckenbauer, Ronaldo Nazário and others): proven from our open data, claimed apart (Pelé: Guinness 1,279 including friendlies, 757 official).
- Top group, first computation with places 4–13 as centre and scale: X exploded (spread of places 4–13 down to 0.11 of places 1–10 in cricket, 0.13 in women's wrestling; Bradman 30.5, Yoshida 23.1); not used. v1.31a fix: centre places 4–13, scale places 1–10. Scenarios 108 (centre 4/2/3 × sizes × size and breadth weights × list variants).
- Individual list: Bradman 3.41, Phelps 3.35, Karelin 3.32, Ledecky, Klæbo, Merckx, Forsberg, Stenmark, Yoshida, Bjørgen. Team list: Messi 3.53 (range 1–7), Gidsel, Schumacher, Gretzky, Mikkel Hansen, Lewandowski, Orr, Hamilton, Karabatić, Fangio. Rivals: Djokovic 18→13, Federer 34→24, Nadal 65→53 in the individual list; Cristiano Ronaldo 27→25 in the team list.
- King of Kings A: Messi K 2.33 (range 1–12), Bradman 1.52 (1–49), Phelps 1.11, Gidsel, Karelin, Schumacher, Ledecky, Gretzky, Klæbo, Merckx. Fairness test passed in all 108 scenarios (4 team in the top ten, 11 in the top 20).
- Ladder (results/ladder_v1.csv): Apex Messi; Alpha Bradman (individual), Messi (team); Hunter and Elite per field.
- Column data_basis in both lists: only football is checked so far; the other 29 fields follow (docs/FIELDS.md).

## Windows applied (v2.55, 2026-12-05, RULES v1.34)

- scripts/runlib.py window(): seasons outside a field's window are dropped; a player stays with 5+ seasons inside and at least half of his recorded seasons inside; the rest is written to results/window_out_<field>.csv (sorted by best season d) and merged into results/legends_v1.csv by scripts/legends.py (football part now results/legends_football_v1.csv).
- Basketball (nba_run4, from 1973-74): 865 players kept. Top: Jordan, LeBron James, O'Neal, Abdul-Jabbar, Magic Johnson, Antetokounmpo, Bird. Legends: Robertson, Mikan, Chamberlain, Cousy, Schayes, Russell, West and others. The basketball field now has one variant (nba_v4); RAPTOR and run 3 are own lists.
- Goalkeepers (nhl_run2, 1982-83 to 2017-18): 96 kept. Hasek, Roy, Tim Thomas, Belfour, Rask. Legends: Plante, Dryden, Parent, Esposito, Hall, Sawchuk.
- Handball (from 2004): Gidsel 24, Hansen 20, Karabatić 18, Balić 14. Legends: Dujshebaev, Yoon, Richardson, Kang, Lövgren.
- Skaters and defencemen need no window (goals and assists per game from 1917-18); docs/FIELDS.md corrected.
- Team list: Messi, Gidsel, Schumacher, Hasek (new), Gretzky, Hansen, Lewandowski, Orr, Hamilton, Karabatić. Individual list unchanged. King of Kings A: Messi first (first in more scenarios than before), Bradman second; fairness test passed in all 108.
- Fields with the data basis checked: football, basketball, ice hockey (3), handball. Still to check: baseball pitchers, boxing Elo variant; tennis named as partly measured.

## Data basis, last checks (v2.56, 2026-12-05)

- Baseball: same basis (player and league values of a season built alike; early earned runs reconstructed, named). Boxing: same basis from the 1920s; the Elo variant favours the era of four sanctioning bodies (named, not corrected). Tennis: named as partly measured before 1968. With this every field's data basis is checked.
- Efficiency: basketball (points, assists, rebounds, steals and blocks per game, true shooting) and ice hockey (goals and assists per game) already measure per game; cricket (average) and baseball (OPS, ERA) are rates. Football has no appearances in the open source (named gap). The World Cup fields count wins, weighted by races per season where the season data passed.


## Women's football from honours (v2.57, 2026-12-05)

- Data: data/raw/honours/football_women.txt (English Wikipedia, three pages, revisions named). Points: FIFA women's player award 3, World Cup Golden Ball 2, Golden Boot 1; honours from 2001 (RULES v1.35). scripts/honours_run.py.
- Field: Marta 21, Birgit Prinz 12, Aitana Bonmatí 11, Carli Lloyd 8, Alexia Putellas 6, Mia Hamm 6. Legends (half or more of the honours before 2001): Jennings, Akers, Riise, Aarønes, Sun Wen, Sissi.
- Team list: Marta 2nd (X 3.20, range 1–7). King of Kings A: Messi, Bradman, Marta; fairness test passed in all 108 (team athletes in the main top 10: 5).
- H52 partly: Marta first and in the team top ten; second is Prinz, not Putellas.

## Field hockey and rugby men from player-of-the-year awards (v2.58, 2026-12-05)

- Data: data/raw/honours/hockey_men.txt, hockey_women.txt, rugby_men.txt (English Wikipedia, revisions named). One award a year, 3 points (RULES v1.36).
- Fields: hockey men Dwyer 5 awards, de Nooijer and Harmanpreet Singh 3; hockey women Aymar 8, then four players with 2; rugby men Carter and McCaw 3, Beauden Barrett and du Toit 2.
- Team list: Messi, Aymar, Marta, Dwyer, Gidsel, Schumacher, Hasek, Carter, McCaw, Gretzky. King of Kings A: Messi, Bradman, Aymar, Phelps, Marta; fairness test passed in all 108.
- Named limit: fields with one award a year are thin; a leader with few awards over a flat field reaches a high X (rugby: 3 awards). Not corrected.
- Site: every list shows each athlete's highest ladder rank as a badge (podium and table), the ladder itself unchanged.

## Build your own list (v2.59, 2026-12-05)

- results/builder_v1.json: X of the 339 listed athletes for n 5/10/20 and centre places 2/3/4 (main variant of each field), with the participation and breadth weights per field. scripts/cross_sport_pool.py writes it; the site recomputes in the browser (RULES v1.37).
- Check: with our settings the builder gives our individual list, team list and King of Kings A (top six compared, equal values).
- v2.59a: ready-made models, plain words with one sentence per lever, a column with the rank in our list, list against a friend's link, top five as a picture (RULES v1.37a). Checked in a browser: models give Aymar (women only), Messi (men and open), Bradman (our list); no page errors.

## Robustness (v2.60, 2026-12-05, RULES v1.38)

- Individual list, top 3 in how many of 108 scenarios: Bradman 79, Phelps 72, Klæbo 20, Yoshida 20, Karelin 14, Ledecky 13. Top 10: Phelps 94, Ledecky 88, Bradman 85.
- Team list: Messi 87, Aymar 84, Dwyer 66, Schumacher 33, Marta 32; Messi, Aymar, Marta and Dwyer top 10 in all 108.
- King of Kings A, top 3: Aymar 70, Bradman 55, Messi 53, Phelps 45; Messi top 10 in 107.
- Reading: the robust core is Bradman and Phelps (individual) and Messi and Aymar (team); places 3 to 10 depend on taste.

## Ice hockey, women from directorate awards (v2.61, 2026-12-05, RULES v1.39)

- Data: data/raw/honours/hockey_ice_women.txt (English Wikipedia, revision named). Best goaltender, defender, forward of each World Championship, 2 points each, from 1999.
- Field: Hiirikoski 14, Räty 10, Ruggiero 8, Harvey and Knight 6. Legends (before 1999): Heaney, Nieminen, Granato and others.
- Team list: Messi, Aymar, Marta, Hiirikoski, Dwyer, Gidsel, Schumacher, Hasek, Carter, McCaw. Fairness test passed in all 108.
- Volleyball and water polo: named gaps (no honour list that exists in every year).
- Named concern: six of the team top ten now come from honours fields (counts of awards, thin and flat below the leader). A leader with a few awards over a field of single winners reaches a high X. To be examined before going public (docs/LAUNCH.md).

## Test of the honours fields (v2.62, 2026-12-05, RULES v1.40, H57 not confirmed)

- results/honours_test_v1.csv (scripts/honours_test.py). Honours field built as ours (3 points per player-of-the-year award) against the performance field of the same sport, n 10, centre places 4–13.
- Leader X, performance / honours: football men 3.12 / 2.66 (Messi both), basketball 2.42 / 2.76 (Jordan both), ice hockey skaters 3.28 / 3.24 (Gretzky both). Mean ratio 1.02: honours fields do not lift their leader. No correction.
- Below the leader the two ways differ: 4 to 5 of the honours top ten are in the performance top ten. Honours fields measure the leader about right, the places behind him less well (named on the site).
- Limit: football has only five Ballon d'Or winners in the window, a small field.

## Honours band in the scenarios (v2.63, 2026-12-05, RULES v1.41)

- 324 scenarios (108 × honours factor 0.85 / 1 / 1.15). Fairness test passed in all 324.
- King of Kings A, first in how many scenarios: Aymar 88, Messi 59, Phelps 52, Bradman 38. Top 3: Bradman 176, Aymar 175, Phelps 145, Messi 142. Top 10: Messi 296, Aymar 271, Phelps 257, Bradman 244.
- Reading: in the main scenario Messi is first (Apex); across the scenarios four athletes share the top, none holds it alone. The honest claim is "four at the top", with Messi first by our settings.

## Lists as the average over all scenarios (v2.64, 2026-12-05, RULES v1.42)

- King of Kings A by mean K over 324 scenarios: Aymar 1.031, Messi 1.002 (level: ahead in at least a third), Phelps 0.737 (level with Messi), Bradman 0.580 (level with Phelps), Dwyer 0.376, Hiirikoski 0.205, Marta 0.032. Apex shared: Aymar and Messi.
- Individual list by mean X: Bradman 3.50, Phelps 3.50 (level; Alpha shared), Ledecky 3.20, Merckx 2.96, Bjørgen 2.90. Team list: Aymar 3.37, Messi 3.33 (level; Alpha shared), Dwyer 3.10, Hiirikoski 3.03, Marta 2.96.
- Fields (Hunter, Elite) by mean X over the scenarios too: e.g. alpine women Vonn before Shiffrin (career and adjusted variants averaged).
- The former single setting is the builder's "middle setting"; there Messi is first.

## Recheck and one share per sport (v2.65, 2026-12-06, RULES v1.43)

- Independent recheck (fresh code, raw data): field X Aymar 3.362, Messi 3.119; weights Messi 1.133, Aymar 1.0 → X_pool 3.53 / 3.36, as published. Arithmetic right.
- Found: the new team fields had no participation share and got weight 1, as if middle-sized sports. Fixed by RULES v1.43 (women's football takes football's share, field hockey and women's ice hockey the survey's ice-and-field-hockey share).
- King of Kings A, mean K over 324 scenarios: Messi 1.096, Phelps 0.777 (level), Aymar 0.751 (level), Bradman 0.630 (level), Marta 0.590 (level). Apex shared: Messi and Phelps.
- Team list: Messi 3.37, Aymar 3.25 (level; Alpha shared), Marta 3.17, Dwyer 2.98, Hiirikoski 2.92. Individual list unchanged at the top: Bradman and Phelps 3.53 (Alpha shared).
- The earlier result "Aymar first" rested on the missing share; withdrawn.

## Lead without ceiling: test run and withdrawal (v2.66, 2026-12-06, RULES v1.44/v1.44a)

- Test run with 648 scenarios: uncapped leader X Bradman 27.5, Aymar 13.9, Phelps 8.0, Gretzky 5.7, Marta 5.4, Messi 4.6 (capped all near 3.1–3.4). King of Kings by mean K became Aymar, Bradman, Phelps, Messi.
- Withdrawn: the uncapped half dominated the mean, and tied award counts (four players with two FIH awards) shrink the spread of the others and inflate the leader. The list "lead over the rest" (results/cross_sport_rest_v1.csv) keeps the uncapped view: Bradman by far first.
- Pool back to 324 scenarios: King of Kings Messi 1.096, Phelps 0.777, Aymar 0.751, Bradman 0.630.

## Independent recheck and the season top group (v2.67, 2026-12-06, RULES v1.45, v1.46)

- Independent recheck (separate agent, fresh code, no project code read): X_pool of the top ten of all 35 fields within 0.02; honours points identical; King of Kings main order identical; cricket, alpine women and road cycling reproduced. Found and fixed: Harmanpreet Singh dropped from the lists by the name key (surname + first initial); Tendulkar's average 53.86 → 53.78. Ambiguities written into RULES v1.46; docs/FIELD_MEASURES.md lists the main measure of every field.
- Season top group (v1.45): every field keeps its first; top three changed in football (Ronaldo 3rd), ice hockey skaters (Howe 2nd), basketball (Abdul-Jabbar 3rd).
- King of Kings by mean K: Aymar 0.815, Phelps 0.771, Messi 0.737, Bradman 0.626, Marta 0.626; each level with the one above. First places: Aymar 61, Phelps 56, Bradman 42, Messi 41 of 324. Top 10: Marta 266, Messi 265, Phelps 256. The top five are a chain of level athletes; the order inside it moves with every honest correction.
- v2.67a (RULES v1.47): Apex group of six along the chain of level athletes: Aymar, Phelps, Messi, Bradman, Marta, Dwyer (Dwyer level with Marta: ahead of her in at least a third of the scenarios, though his mean K is 0.08 against 0.63). Alpha: Bradman and Phelps (individual); Aymar, Messi, Marta, Dwyer (team).

## One weight for all, breadth complete, Apex level with the first (v2.68, 2026-12-06, RULES v1.48–v1.50)

- Participation weight out of our lists (only 18 of 35 fields had a share); 162 scenarios. Breadth now for every field (honours fields from the winners' nationalities: field hockey men 6.0, football women 5.2, rugby 4.3, ice hockey women 3.3, field hockey women 2.4).
- King of Kings A by mean K: Bradman 0.70, Dwyer 0.59, Aymar 0.48, Messi 0.42, Phelps 0.27, Marta 0.12. Ahead of Bradman in: Aymar 46 %, Messi 41 %, Dwyer 37 %, Phelps 22 %.
- Apex (level with the first, v1.50): Bradman, Dwyer, Aymar, Messi. Alpha individual: Bradman; team: Dwyer, Messi, Aymar.
- H61 partly: Messi lost most (football's weight 1.13 gone). Dwyer's rise rests on an honours field (award counts, ±15 % band in the scenarios).

## Participation back as a scenario axis (v2.69, 2026-12-06, RULES v1.52)

Steve chose option 3: both official sources side by side. Axis members / heads / off, √(ln N / ln N_ref), 486 scenarios; data/seasons/participation_v3.csv (source, date, definition per row).

- Weights are small: members 0.91 (IBU, 64 nations) to 1.04 (World Athletics, ITF, 214); heads 0.98 (UCI) to 1.10 (FIFA); 23 of 35 fields have no comparable headcount and stay neutral in that source.
- King of Kings (mean K): Messi 0.72, Phelps 0.64, Dwyer 0.49, Aymar 0.43, Bradman 0.42, Marta 0.36. All six are level with the first (≥ 1/3 of scenarios ahead): Apex group of 6. Under v1.50 (off only) Bradman was first with 0.70.
- Alpha: individual Phelps and Bradman (lead 0.02); team Messi, Dwyer, Marta, Aymar.
- Fairness test passed in 486 of 486 scenarios.
- Why Bradman drops: cricket has 111 ICC members (weight 0.97) and no comparable headcount; football has 211 members (1.03) and 38 m registered players (1.10). The lists are close enough that a few per cent move the top.

## MMA, men and women (v2.70, 2026-12-06, RULES v1.53)

World-title fights won from the English Wikipedia champion lists (UFC rev 1388646384, Pride 1338994764, WEC 1261623836, Strikeforce 1316720981, Bellator 1383796237, ONE 1387832142, Dream 1330429135, Invicta 1388938071), from 2001. Check (scripts/mma_check.py): our count agrees with each list's own table "Most wins in title bouts" for every fighter in UFC (40), WEC, Strikeforce, Bellator and Invicta; ONE's records table is behind its own title history for 4 fighters (Pacio, Moraes, Lee, Malykhin), the history is counted. ONE's kickboxing, Muay Thai and grappling titles are left out.

- Men: Jon Jones 15.5, Demetrious Johnson 13.5, Georges St-Pierre 12.5, Anderson Silva 11. Jones is 10th of the individual list (X 2.5).
- Women: Cris Cyborg 12.75, Amanda Nunes and Valentina Shevchenko 11. With other promotions at 1 Cyborg leads by more (16); at 0.5 Nunes and Shevchenko lead (Cyborg 9.5). Cyborg is 16th of the individual list.
- Apex unchanged (6); fairness test passed in 486 of 486 scenarios. Breadth: men 2.98, women 3.45 (USA, Brazil first).

## Judo, men and women (v2.71, 2026-12-06, RULES v1.54)

Individual golds at Olympic Games and World Championships from the English Wikipedia medal lists (World Championships rev 1381874366, 489 golds; Olympics rev 1389103113, 165 golds), all weight classes and open, team events left out. Rowspan cells (the same winner over several years) are carried down; joint winners both count. Check: Olympic individual golds agree with the page's own "Multiple medalists" table; its extra golds for Riner, Agbegnenou, Buchard, Cysique, Malonga and Dicko are mixed-team golds, which the rule leaves out.

- Men: Teddy Riner 14 (11 World, 3 Olympic), Hifumi Abe 7, David Douillet 6. Riner is 16th of the individual list (range 1–98), Hunter.
- Women: Ryoko Tani 9, Tong Wen 8, Clarisse Agbegnenou and Uta Abe 7. Tani 33rd (range 2–230).
- Apex unchanged (Messi, Dwyer, Phelps, Aymar, Marta, Bradman); with two more individual fields the K of the individual list moves (Phelps 0.64 → 0.48, Bradman 0.42 → 0.24), all six stay level with the first. Fairness test passed. Breadth: women 7.44, men 3.81.

## One stable scale for both lists (v2.72, 2026-12-06, RULES v1.55)

K now against all ranked athletes of one's list. Check: builder middle setting with and without judo gives the same podium (Messi 3.15, Marta 2.88, Karelin 2.65); before, Karelin and Marta swapped.
- King of Kings (mean K): Phelps 2.646, Bradman 2.643, Messi 2.563, Dwyer 2.456, Aymar 2.410, Marta 2.407, Ledecky 2.386.
- Apex (level with the first in ≥ 1/3 of scenarios): Phelps, Bradman, Messi, Dwyer, Marta (5). Aymar is ahead of Phelps in 23.5 % of scenarios and leaves the group, although her mean K is a hair above Marta's (Marta is ahead of the first in 34.2 %).
- Fairness test passed (team share in band in 398 of 486 scenarios, 82 %; before 100 %).
- Karelin 18th of King of Kings (mean), 3rd in the builder's middle setting; Jones 20th, Riner 21st.

## Apex from stress runs (v2.73, 2026-12-06, RULES v1.56/v1.56a)

18,954 runs (486 scenarios × full and 38 left-out fields). Top 3 in half (v1.56): nobody (Bradman 47.9 %, Phelps 38.4 %, Messi 33.4 %). Top 5 in half (v1.56a, Steve, after seeing): Phelps 61.1 %, Bradman 60.5 % → Apex; Messi 43.9 %, Dwyer 34.3 %, Schumacher 27.8 %, Aymar 27.6 %, Marta 26.5 %. Messi, Dwyer, Marta and Aymar stay Alpha of the team list.

## Legacy, block Aura = reach (v2.74, 2026-12-06, RULES v1.57; renamed from "Greatness, reach" in v2.75, RULES v1.58a; file results/aura_reach_v1.csv, column aura, formerly G)

389 of 390 ranked athletes with a value (Zhong Xiue, wrestling: no English article). 12 matched by sport disambiguation, 6 by hand (Scherbo, Fischer, Spassky, Tim Thomas, Luis Suárez, Cavani), named in the raw file. Read through the English Wikipedia API in the browser, because the server address was rate-limited.
- By G (inside the sport): Aymar 2.58 (32 languages; her sport's middle is far lower), Phelps 2.46 (101), Orr 2.31, Bradman 2.29, Bolt 2.24, Ledecky 2.21, Bjørgen 2.21, Schumacher 2.14, Bjørndalen 2.06, Dæhlie 2.02; Messi 1.97 (197, but Ronaldo 185 and Mbappé 119 are close).
- By languages: Messi 197, Ronaldo 185, Schumacher 145, Federer 141, Djokovic 136, Nadal 135, Bolt 119, Mbappé 119, Jordan 115.

## Legacy index: Aura and Impact, era-corrected (v2.76, 2026-12-06, RULES v1.59-v1.61)

- Data: data/raw/legacy/impact_era_2026-12-06.tsv (links = English Wikipedia articles linking to the athlete, search linksto; born = "<year> births" category), read in the browser; 389 ranked athletes, no gap beyond Xiue Zhong (no article).
- Era line over all athletes: language editions ×1.03 per decade of birth (younger slightly more), links ×0.94 per decade (older slightly more). The correction is small; the uncorrected index is kept as column legacy_raw for the GOAT stress test.
- Result results/legacy_v1.csv: Messi 2.20, Cristiano Ronaldo 2.10, Serena Williams 2.05, Federer 1.92, Jordan 1.80, Nadal, Schumacher, Djokovic, Phelps 1.68, Bolt 1.59. Bradman 33rd (1.17), Karelin 50th, Aymar 70th, Marta 63rd.

## Five more sports as title fields (v2.77, 2026-12-06, RULES v1.62)

- Sources (English Wikipedia, revisions in data/raw/honours/countries_more.txt and the raw JSON): chronological list of men's major golf champions, women's major golf championships, PDC/BDO/WDF World Darts Championship, World Squash Championships, British Open Squash Championships, list of sumo top-division champions, World Table Tennis Championships medalists, Olympic medalists in table tennis. Parsed by scripts/titles_more.py; checked against the pages' own record tables (sumo: Hakuhō 45, Taihō 32, Chiyonofuji 31; golf: Nicklaus 18, Woods 15; darts: Taylor 16).
- Firsts: Golf men Nicklaus 18 (Woods 15), golf women Mickey Wright 13 from 1950 (Berg, Zaharias, Suggs legends), darts men Phil Taylor 16 points (Bristow 5), darts women Trina Gulliver 10, squash men Jahangir Khan 16 (Jansher 14), squash women Nicol David 13, sumo Hakuhō 45, table tennis men Ma Long 5, women Deng Yaping 5.
- King of Kings after the rebuild (stable scale, v1.55): Phelps 2.71, Bradman 2.71, Messi 2.56, Dwyer, Ledecky, Aymar, Marta, Phil Taylor 2.36 (8th), Merckx, Bjørgen. Apex unchanged: Bradman 61 %, Phelps 60 % of 23,814 stress runs top 5.
- Legacy for the 87 new top-ten athletes read the same way (rows appended to the raw files; Mikuru Suzuki has no Impact value: her article moved to a later name, so links point to a redirect). Legacy list: Messi, Cristiano Ronaldo, Serena Williams, Federer, Tiger Woods (5th), Jordan.

## GOAT, first computation (v2.78, 2026-12-06, RULES v1.58, v1.61)

- Elite and above (top 3 of a field, ties included), GOAT score (1 − w) K + w Legacy over 23,814 stress runs × w 10/15/20/25 % × Legacy corrected/uncorrected = 190,512 runs (results/goat_v1.csv).
- First in: Phelps 24.5 %, Messi 20.9 %, Bradman 16.3 %, Schumacher 9.5 %, Serena Williams 8.7 %. Top 3 in: Phelps 58 %, Bradman 52 %, Messi 47 %. Mean score: Phelps 2.48, Messi 2.45, Bradman 2.41.
- By the rule (first in at least half of all runs) nobody is GOAT. Not decided here: the rule stands until Steve decides.

## Karate as title fields; GOAT after the rebuild (v2.79, 2026-12-06, RULES v1.69)

- Karate: World Karate Championships edition pages 1980–2025 and Olympic 2020 (scripts/titles_more.py). Men: Rafael Aghayev 5, Ryo Kiyuna 5 (4 world kata, Olympic 2020), Steven Da Costa 4. Women: Atsuko Wakai, Guusje van Mourik, Yuki Mimura 4 each. The gold cell spanning both bronze rows is counted once.
- Legacy for the 20 new top-ten athletes read server-side; gaps: Yuki Mimura, Mie Nakayama, Tsuguo Sakamoto (no English article found as karateka).
- GOAT over 198,288 runs: Phelps first in 24.0 %, Messi 21.0 %, Bradman 15.6 % (unchanged order). Dominance top-5 share: Bradman 60.3 %, Phelps 59.7 %, Messi 39.6 %.

## Handball, basketball and road cycling, women (v2.80, 2026-12-06, RULES v1.70)

- Sources (English Wikipedia, CC BY-SA 4.0, read 2026-12-06, revision ids in data/raw/honours/countries_women.txt): "IHF World Player of the Year" (women), "IHF World Women's Handball Championship" (top scorers and best players by tournament), "European Women's Handball Championship" (top scorers, best players), the women's Olympic handball tournament articles 1976–2024 (MVP from 2016, top scorer where a table exists); "WNBA Most Valuable Player", "WNBA Finals Most Valuable Player", "FIBA Women's Basketball World Cup Most Valuable Player"; "UCI Road World Championships – Women's road race", "Giro d'Italia Women", "Tour de France Femmes", "La Vuelta Femenina" (2023 on; its predecessor Madrid Challenge not counted), "Tour of Flanders (women's race)", "Paris–Roubaix Femmes", "Liège–Bastogne–Liège Femmes", "Milan–San Remo Women". Pages kept in data/raw/women/; read by scripts/women_more.py.
- Names: article titles with redirects followed (data/raw/women/redirects_2026-12-06.json), so renamed players count once (e.g. Stine Bredal Oftedal = Stine Oftedal Dahmke). Footnotes are removed before reading, so a stripped winner is not counted (Giro 2001: Nicole Brändli).
- Leaders: handball Cristina Neagu and Henny Reistad 16 points each; basketball A'ja Wilson 21; road cycling Annemiek van Vleuten 12 big wins.
- Flags for breadth: the flag beside the athlete in the same tables; two athletes without a flag (gap).
- Legacy for the 30 listed athletes: same measures as v1.57/v1.59/v1.60, read through the article wikitext, the REST language links and the search page (scripts/legacy_fetch_rest.py), because the MediaWiki API answered 429 for hours; checked on Cristina Neagu (31 editions, 231 links, as the API gave).
- Found, not yet corrected (open point for every field): the linksto search counts links to the article's current title only, not links through its redirects. A recently renamed article gets too few: Stine Oftedal Dahmke 7 links under her new title, 176 under the old one.

## Cricket against contemporaries, Impact through redirects (v2.81, 2026-12-06, RULES v1.71, v1.72)

- Cricket: runs per dismissal of all Test batsmen per year from the twelve "List of <country> Test cricketers" pages (3,321 player rows, 2,464,607 runs; data/seasons/cricket_rpd_v1.csv by scripts/cricket_era.py). All years: 30.11. Decades agree with published figures within about half a run (1970s 30.7, 1980s 30.3). The lists now read every Test batsman of these pages, not the extract of averages from 45 up, so an early batsman whose adjusted average rises above that line is counted. Bradman 99.94 → 97.61 (his years 30.83 without him); next Everton Weekes 63.30 (58.62 raw).
- Impact: Special:WhatLinksHere, namespace 0, links only, after following the list name's redirect (data/raw/legacy/impact_links_2026-12-06.tsv by scripts/impact_wlh.py, 523 athletes). No athlete lost links; largest gains: Adam Peaty 15 → 520, Bradman 700 → 960, Canelo Álvarez 338 → 399, Stine Oftedal Dahmke 7 → 182.
- Effect on the DL Peak Index: Phelps first in 30.1 % of 209,952 runs (was 24.3 %), Messi 21.7 %, Schumacher 9.8 %, Bradman 9.6 % (was 16.1 %). By mean score the top three stay Phelps, Messi, Bradman.
