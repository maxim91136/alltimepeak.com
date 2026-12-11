# All-Time Peak – decisions and open points (as of 2026-12-04)

Internal lab, private repo; nothing is published. Rules: RULES.md (v1.4), metrics: data/METRICS.md (v2.7), sources: data/SOURCES.md, overview: STATUS.md, expectations: HYPOTHESES.md.

## Decisions by Steve
| Date | Decision |
|---|---|
| 2026-12-03 | RULES v1 approved, weights D 0.40 · P 0.25 · L 0.20 · T 0.15 |
| 2026-12-03 | Three lists: individual sports, team sports, hybrid |
| 2026-12-03 | Two data tiers: private may use everything lawfully reachable; release flag per source |
| 2026-12-03 | Football: assists count; all sports get several components incl. defence (METRICS v2) |
| 2026-12-04 | Wikipedia statistics tables allowed as last resort with second-source check (RULES v1.1) |
| 2026-12-04 | "What we measure": distance to one's own field (RULES v1.2); expectations written down before computing |
| 2026-12-04 | METRICS weights approved; basketball position groups (v2.2) |
| 2026-12-04 | Block z-scores against the relevant population (RULES v1.3) |
| 2026-12-04 | Second fixed weighting "efficiency" for all sports (RULES v1.4) |
| 2026-12-04 | Boxing on the career level via Ring rankings (v2.3–v2.6) |
| 2026-12-04 | Priority now: football; other new sports (cricket, swimming, baseball, gymnastics, cycling) postponed |
| 2026-12-04 | Handball added to the sports list |
| 2026-12-04 | Order after chess: boxing with Elo, then handball, then ice hockey with the whole field (not only Gretzky; who is best stays open) |
| 2026-12-04 | Priority on men's lists for most sports; tennis keeps both lists. Existing women's lists stay; further women's lists are not a priority for now |
| 2026-12-04 | Guiding idea (Steve): "Meister aller Klassen" – among many grandmasters, who is the grandmaster of grandmasters. Name stays All-Time Peak; the phrase is for the page and the hybrid list later. Nothing is published now; the product is English, wording to be settled when a page is planned. |
- Boxing (2026-12-04): the hybrid of Ring career method and Elo at 50/50 (METRICS v2.23) is the working main ranking for now: Naoya Inoue 1st (3.23), Canelo Álvarez 2nd (3.13), Mayweather 3rd (2.86). Both source lists stay visible. Inoue and Canelo are still active, so this is a snapshot. Several lists per sport are fine for now; how to merge them in general is decided later.
- Elo counts in the main score wherever the sport has one, with strength (E) and competition (S) as blocks (RULES v1.5).

- NFL (2026-12-04): Super Bowl starters corrected from a fixed list (METRICS v2.24, results/nfl_qb_v2.csv). F1: Schumacher 1997 follows the official record, results stand, season flagged (v2.25).

- Team Elo (Steve, 2026-12-04: "häng es an"): after ice hockey, add team Elo as competition block for football (league and club strength) and NBA (opponent strength); no individual Elo for team-sport players. Check the terms of clubelo.com and the FiveThirtyEight NBA Elo data first.
- Plan (Steve, 2026-12-04): after handball and ice hockey no further sports for now; next a page to browse the numbers. Open: where it lives. GitHub Pages of a private repository is publicly reachable on this plan, which conflicts with "nothing is published"; needs Steve's decision (private artifact page as alternative). Decided by Steve (2026-12-04): the page stays private until the public start and is served as static files from site/, built from this repository on every push to main. Rebuild the page with `python3 scripts/build_site.py` after new results.
- Handball source search (2026-12-04): no open season statistics found (IHF and EHF publish per tournament, Statista is paid). Workable from Wikipedia: IHF World Player of the Year since 1988 (no award 1991–93, 2017, 2020, 2022), tournament MVP, All-Star teams and top scorers of World Championship, Olympics and European Championship, and medals. Proposal: an honours-based list like the football judgement list, not a season-statistics list.

- Ice hockey whole field done (2026-12-04, v2.27): Gretzky alone in tier 1. As agreed, no further sports for now; next: team Elo for football and NBA.

- Team Elo done for football (2026-12-04, v2.28, football run 4). Not done for the NBA: in one closed league the mean opponent rating is constant by construction; done the same day with regular-season records instead of Elo (v2.29, NBA run 3).

- Numbers page (Steve, 2026-12-04): German and English, switch on the page, browser language as default. The model, rules and data files stay English.

- Direction (Steve, 2026-12-04): what exists is a draft; the idea is held back for now. If it goes public, it is done properly: ask the official bodies and leagues (NBA, NFL and the others) for permission to use their data, then publish with what is openly available plus what was provided on request, and say exactly that on the page. Licence questions are settled then, not now.

## Layers (Steve, 2026-12-04)

The project is built in layers; each can be checked on its own, and each higher layer carries more assumptions. A change below recomputes everything above (versioned rules).

| Layer | What | Kind | State |
|---|---|---|---|
| 1 | Data: what happened, with source and date | facts | data/, SOURCES.md |
| 2 | Ranking per sport: dominance, peak, longevity, titles under fixed rules | facts plus weights | RULES.md, METRICS.md, results/ |
| 3 | Era adjustment: how strong against the own field | model | season d, strength and competition (v1.5) |
| 4 | Probability: who would have won, with a range | model with strong assumptions | only where Elo exists (tennis, chess, boxing); not built as its own output yet |
| 5 | Across sports: who was furthest ahead of his field | interpretation | open; hypothesis 11 (Gretzky); needs a rule for comparing sports |

Every output states its layer. The result is a tool to play the question through cleanly, not an answer to "who was the greatest".

## Computed (whole fields)
Formula 1 (results/f1_v1_3.md), NBA (results/nba_v2.md), boxing (results/boxing_v3.md), NFL quarterbacks (results/nfl_qb_v1.md), efficiency variant (results/efficiency_v1_4.md).

## Open points
- Football: season fields per league (top scorers and assists), modern era first; depth-C career method for Pelé, Yashin, Eusébio.
- Boxing: non-title bouts missing (no permitted full-record source); BoxRec terms unread.
- NBA: careers before 1984-85 cut off (Bird, Magic, Kareem) in the current run; an open source for 1946-47 to 2009-10 is loaded (databaseBasketball), run 4 to follow.
- Tennis: Sackmann repository gone; solved via archival mirror (2026-12-04), tennis run 1 done.
- Athletics: world lists only at World Athletics (not usable).
- Cross-sport: no field-depth correction yet (RULES §3).
- Boxing Elo over Wikipedia records (v2.21) favours boxers since about 1980; idea: add bouts against Ring top-10 contenders without a title. Hybrid idea: percentile ranks instead of z-scores so both halves count equally at the top.
- Chess run 2 (v2.22): Carlsen ahead of Kasparov only through the rise of FIDE ratings; run 1 stays beside it.

## Open data only (Steve, 2026-12-04)

- No paid data licences, ever. Everything is built on data that can be reached without asking; every source is named.
- Requests to federations and leagues run separately. What is granted is added and named as provided on request.
- Public wording later: based on publicly available data; data were also requested, and granted by those named.
- Research result and order of integration: docs/DATA_ROUTES.md (version 2). Twelve open collections loaded into data/raw/open/.
- Not used: sites whose terms forbid copying (Sports Reference, NHL.com, BoxRec, World Athletics, Transfermarkt) and copies of them.
- Repository renamed to maxim91136/alltimepeak (Steve, 2026-12-05). Code package and Worker keep the name eraless until the domain goes live.

- 2026-12-09 (Steve): internal review fixed: one field ranking computed the same way on the page and in the console (model 1.4b). Chessmetrics out, unclear licence (1.4c). Boxing lists off the page (Argüello first in a weak era); named limit "a lead in a weak era can look bigger" instead of per-athlete era hints (1.5, computed and found unfit). Console turns the four building blocks (1.6).
- 2026-12-09 (Steve: "leg los"): second area Economy at `/economy/` (World Bank WDI, rules E1.0, external review → E1.1, charts E1.2). The external review's "Zenit-Index" not taken (set weights, prosperity counted twice).
- 2026-12-09 (Steve): start page `/` for all areas; sport moved to `/sport/`; no names or results on the start page. Ideas for further areas are kept separately.
