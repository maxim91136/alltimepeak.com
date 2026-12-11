# All-Time Peak – Source register

Version 1 · 2026-12-03. One row per source: link, terms, checked on, intended use, status.
"Checked" means the terms page was actually read on that date. Unchecked sources are **not used**.

| # | Source | Link | Terms / licence | Checked | Intended use | Status |
|---|---|---|---|---|---|---|
| 1 | Wikidata | https://www.wikidata.org/wiki/Wikidata:Licensing | CC0 for all structured data; no attribution required | 2026-12-03 | Master data only: birth year, sport, nation | **Allowed** |
| 2 | Jeff Sackmann, tennis_atp (men's results) | https://github.com/JeffSackmann/tennis_atp | CC BY-NC-SA 4.0: attribution required, non-commercial only, share-alike | 2026-12-03 | Tennis match results, season metric | **Allowed for internal, non-commercial use.** Conflicts with any later commercial product; re-check before any release |
| 3 | Jeff Sackmann, tennis_wta (women's results) | https://github.com/JeffSackmann/tennis_wta | Licence not read yet; assumed same author, but not assumed same terms | not checked | Women's tennis results | **Not used until checked** |
| 4 | Sports Reference (incl. Basketball-Reference) | https://www.sports-reference.com/data_use.html | Bars bots/scrapers without written permission when they harm the site; bars building a database or service that substitutes for theirs; bars use to train or prompt AI models; some datasets not redistributable | 2026-12-03 | – | **Not usable** for this project |
| 5 | BoxRec | https://boxrec.com/terms | Terms page could not be fetched | not checked | Boxing records | **Not used until terms are read** |
| 6 | Official World Golf Ranking | https://www.owgr.com/ | Terms not read | not checked | Golf ranking / field strength | **Not used until checked** |
| 7 | Golf majors (official results from the four championship organisers) | – (links to be added per organiser) | Terms not read | not checked | Top-tier titles in golf | **Not used until checked** |
| 8 | Official federation results (athletics, swimming, etc.) | – (to be named per sport) | Terms not read | not checked | Candidate third sport | **Open** |

## Candidates from the legal report (03.12.2026), not yet checked by us

The report lists these terms. We have not read the pages ourselves, so they stay **not used** until checked.

| Source | Link | Terms according to report | Status |
|---|---|---|---|
| openfootball | https://github.com/openfootball/football.json | public domain | Not used until checked (football is a team sport, outside the pilot) |
| Retrosheet (baseball) | https://www.retrosheet.org/notice.txt | free, also commercial, notice required | Not used until checked (team sport; individual metric to be defined) |
| Lahman database (SABR) | https://sabr.org/lahman-database/ | no licence stated on the page; ask first | Not used; needs written clearance |
| FiveThirtyEight Elo, Olympic datasets | – | licence unchecked | Open |

## Search for football, basketball, ice hockey, boxing (2026-12-03, search only, terms pages not read)

| Sport | Finding | Status |
|---|---|---|
| Football | Free player datasets found are scrapes of FBref/Transfermarkt/WhoScored. schochastics/football-data (Open Data Commons Attribution) holds match results, not player statistics. | Player-level source open. Scraped copies are not used (they inherit Sports Reference terms) |
| Basketball | Kaggle datasets exist (some CC0) but point to Basketball-Reference as origin. nba_api is an MIT-licensed client; NBA.com has its own Terms of Use. | NBA.com terms to read; Kaggle copies not used |
| Ice hockey | Hockey-Reference is Sports Reference. The NHL published its own historical database in 2017. | NHL terms to read |
| Boxing | BoxRec is a commercial site with registration. A FiveThirtyEight dataset was built from it. Boxerbook says it cites commission sheets; not verified. | Terms to read; no copies |

## Formula 1 (2026-12-03, search only)

| Source | Link | Finding | Status |
|---|---|---|---|
| Jolpica-F1 (successor of Ergast) | https://github.com/jolpica/jolpica-f1 | Code Apache-2.0; API use bound to its own TERMS.md (not read yet); covers 1950 to today | Terms to read, then likely usable |

## Release flag (added after Steve's decision, 2026-12-03)

Each row above gets a flag: **release = yes/no/unknown**. Rows 1 (Wikidata, master data) = yes. Row 2 (Sackmann) = no (non-commercial). Rows 4–5 = no. Everything unchecked = unknown, treated as no. Old-era football data (1950s–70s) will mostly come from hand-compiled historical sources; candidates (e.g. RSSSF, IFFHS, award lists) are to be named and their terms read before use.

## Notes

- The report's source table agrees with rows 1, 2 and 4 above.

- Row 4 matters for the pilot: Basketball is not feasible via Sports Reference. Another basketball source with permitted terms must be found first.
- Row 2 matters later: share-alike and non-commercial terms limit what can be published or sold if the project ever leaves "internal".
- Add a row before using any new source. Update "Checked" whenever terms are re-read.
- Every data file in `data/` must name its source row number and retrieval date.

## Terms read on 2026-12-03 (pilot sources)

Tier: **private** = may be used in this private repo; **release** = may go into anything published.

| Source | For | Terms as read | Private | Release | How we use it |
|---|---|---|---|---|---|
| Jolpica-F1 TERMS.md · https://raw.githubusercontent.com/jolpica/jolpica-f1/main/TERMS.md | F1 (Schumacher) | Free for non-commercial use only; data CC BY-NC-SA 4.0; rate limits apply; no guarantee of correctness | yes | no | API within rate limits, credit Jolpica |
| Sackmann tennis_wta · https://github.com/JeffSackmann/tennis_wta | Tennis (Graf) | CC BY-NC-SA 4.0: credit, non-commercial, share-alike | yes | no | Download, credit Sackmann / Tennis Abstract |
| NBA.com Terms of Use · https://www.nba.com/termsofuse | Basketball (Jordan) | Stats only for news or private non-commercial use, with attribution to NBA.com; no regularly updated stats database without consent | yes, small and attributed | no | Single-player season lookups, attributed; no database product | **[Removed 2026-12-11, RULES v1.81: not used, files deleted from the working tree.]**
| NHL.com Terms of Service · https://www.nhl.com/info/terms-of-service | Ice hockey (Gretzky) | Bans scraping and entering content into a database without written permission; personal non-commercial viewing only | no automated use | no | Not used as data source. Alternative needed (check opensport/hockey.db, public domain per its README) |
| BoxRec · terms page not reachable | Boxing (Ali) | Per a third-party client README, BoxRec terms since 2018 ban software extraction; not read first-hand | no automated use | no | Not used until terms read first-hand; alternative needed |
| RSSSF · https://www.rsssf.org/ | Football, old eras | Copying in whole or part allowed with acknowledgement to RSSSF; "all rights reserved" also stated | yes | yes, with credit (re-check before release) | Main source for 1950s–70s football, credit RSSSF |
| World Athletics · terms page not reachable | Athletics (Bolt) | not read | open | open | Retry |

Open after this round: ice hockey (Gretzky) and boxing (Ali) need a source whose terms allow use; athletics terms still to read.

## Second round, 2026-12-03 (gaps: Gretzky, Ali, Bolt)

| Source | For | Terms as read | Private | Release | Decision |
|---|---|---|---|---|---|
| World Athletics T&C · https://worldathletics.org/terms-and-conditions | Athletics | Private viewing only; no database from their material (s. 3.1.1); no bots/scrapers (s. 4.1) | look-up only | no | Not a data source. Bolt: hand-checked individual facts (championship results, season bests) with source per number |
| opensport/hockey.db · https://github.com/opensport/hockey.db | Ice hockey | Public domain per README; visible data only from 2015-16 | yes | yes | No Gretzky-era player stats; not enough |
| NHLData (CRAN) | Ice hockey | CC0; game scores only, no player stats | yes | yes | Not enough for players |
| open-boxing · https://github.com/edhwright/open-boxing | Boxing | Code MIT; data licence not stated; world title bouts since 1911 | yes (private) | unknown | Candidate for Ali's title fights; ask author about data licence before release | **[Removed 2026-12-11, RULES v1.81.]**

Gretzky: no open player-stats source found. Fallback: hand-checked season lines (games, goals, assists) from official league records, one number at a time with source; no automated copying.

## StatsBomb open data (checked 2026-12-03)

https://github.com/statsbomb/open-data · Credit StatsBomb when publishing; full terms in LICENSE.pdf (not read yet). Event data (passes, tackles, interceptions, shots) for selected competitions, e.g. La Liga 2004/05–2020/21 (17 seasons), World Cups 1958, 1962, 1970 and later, Serie A 1986/87, Champions League finals. Coverage is **selected matches**, not whole league seasons, so it cannot build a full season field. Use: profile check for single players (e.g. defensive and build-up actions), not the main metric. Private: yes after LICENSE.pdf is read · Release: unknown.

## Retrievals
| Date | Source | What | File |
|---|---|---|---|
| 2026-12-03 | Wikidata SPARQL | Master data, 14 pilot athletes | data/master.csv |
| 2026-12-03 | Jolpica-F1 API (api.jolpi.ca) | Driver standings, race results, qualifying 1991–2026 | data/seasons/f1_*.csv (derived) |
| 2026-12-04 | NBA.com player career pages (Jordan 893, LeBron 2544), read in Chrome | Regular-season per-game stats, awards list (Jordan) | data/seasons/nba_*.csv | **[Removed 2026-12-11, RULES v1.81: not used, files deleted from the working tree.]**
| 2026-12-04 | English Wikipedia "Wayne Gretzky", rev. 1389237462 (CC BY-SA 4.0), read in Chrome | Season table, regular season and playoffs | data/seasons/nhl_wayne_gretzky.csv |
| 2026-12-04 | RSSSF player pages (Pelé data and internationals, Maradona league goals and internationals, Yashin internationals), read in Chrome | Career totals; credit to each RSSSF author | profiles/pele.md, diego-maradona.md, lev-yashin.md |

## StatsBomb licence read (2026-12-04)

StatsBomb Public Data User Agreement (last updated 8 Sep 2023, LICENSE.pdf in the repo): use for analysis and research; **no** distribution or reproduction of the data to third parties; **no** commercial exploitation of the data or derived analysis; any publication of analysis must carry the StatsBomb logo; StatsBomb asks users to register name and email on its website. Private: yes (derived counts only, raw data not committed). Release: no without written consent. Registration: Steve's decision (personal data).

| 2026-12-04 | StatsBomb open data, La Liga 2004/05–2020/21 events | Messi season counts (derived) | data/seasons/football_lionel_messi_laliga.csv |
| 2026-12-04 | RSSSF "USSR – Final Tables 1924–1992", read in Chrome | Dinamo Moscow and league goals against 1950–1970 (derived) | data/seasons/football_lev_yashin_dinamo_ga.csv |
| 2026-12-04 | open-boxing data (git clone, commit bd210a7): bouts, reigns, The Ring heavyweight rankings | Ali world title bouts, reigns (derived) | data/seasons/boxing_muhammad_ali_title_bouts.csv | **[Removed 2026-12-11, RULES v1.81.]**
| 2026-12-04 | English Wikipedia "Usain Bolt", rev. 1389082894, read in Chrome | Season bests with world rank, championship results | data/seasons/athletics_usain_bolt_*.csv |
| 2026-12-04 | NBA.com "Season Leaders" pages (stats/leaders), regular season, per game, all qualified players, 1984-85 to 2025-26, read in Chrome | League field per season (42 seasons, 159–271 qualified players each); NBA.com attribution, private non-commercial use | kept in the browser session only; not yet in repo (run pending position groups) | **[Removed 2026-12-11, RULES v1.81: not used, files deleted from the working tree.]**

Note: NBA.com's player list page (stats/players) starts in 1996-97; the Season Leaders page covers earlier seasons. Only players meeting NBA's qualification rule appear there, so seasons like Jordan 2001-02 (60 games) and LeBron 2018-19, 2020-23 are not in the field list and must be added from the career pages.

## American football (2026-12-04, search only)

nflverse (github.com/nflverse): play-by-play and player stats from 1999, code MIT. The package states that NFL data belong to their owners and fall under their terms of use; FTN charting data (2023+) is CC BY-SA 4.0 with credit to FTN Data via nflverse. Private: yes, with these caveats; release: no. Pro-Football-Reference is Sports Reference (not usable).
| 2026-12-04 | nflverse-data release player_stats/player_stats_season.csv (GitHub release download) | QB season stats 1999–2024 (derived) | results/nfl_qb_v1.csv |
| 2026-12-04 | English Wikipedia league season pages, top-5 leagues 1995-96 to 2024-25 (MediaWiki API in Chrome) | Top scorers, top assists, champions | data/raw/football/top5_scorers_1995_2024.txt |
| 2026-12-04 | Same pages re-read with grid parser (tied ranks kept), 1995-96 to 2025-26; champions from the run-1 file, 2025-26 from the infobox | Top scorers, top assists | data/raw/football/top5_scorers_1995_2025.txt (+ _raw) |
| 2026-12-04 | English Wikipedia player pages (36 forwards, infobox and honours, rev ids in the titles file) and league top-scorer navboxes (19 templates) via MediaWiki API in Chrome | Career apps, goals, scorer titles | data/seasons/football_career_v1.csv, football_career_titles_v1.csv |
| 2026-12-04 | English Wikipedia award pages: Ballon d'Or, South American Footballer of the Year, FIFA World Player of the Year, The Best FIFA Men's Player (rev ids in file); check against RSSSF europa-poy77 | Podium places 1956–2026 | data/seasons/football_award_podiums_v1.csv |
| 2026-12-04 | RSSSF season pages (Germany, USSR, Colombia, Argentina 1978, Switzerland 1988/89) and RSSSF Netherlands top scorers list; English Wikipedia season pages (Serie A, French Division 1, La Liga 1950s, Primeira Divisão 1972-73, MLS, Saudi Pro League, Ekstraklasa) | Top scorers 1–3 in title seasons | data/seasons/football_career_margins_v1.csv |
| 2026-12-04 | Portuguese, Spanish, Hungarian, Bulgarian and German Wikipedia season pages (MediaWiki API, rev ids in file) | Top scorers 1–3 in title seasons (Pelé, Maradona, Di Stéfano, Albert, Stoichkov) | data/seasons/football_career_margins_v2.csv |
| 2026-12-04 | Jeff Sackmann ATP/WTA match files (CC BY-NC-SA 4.0) via archival mirror github.com/Aneeshers/tennis-sackmann-archive, commit 83733587 (upstream June 2026); the original repos github.com/JeffSackmann/tennis_atp and tennis_wta return 404 | Tour-level singles matches 1968 to May 2026 | data/raw/tennis/sackmann_atp_wta_matches_1968_2026.tar.gz |
| 2026-12-04 | OlimpBase historical FIDE rating lists (olimpbase.org/Elo, free for non-commercial use, cite source) | Top 20 of the first list of each year 1967–2001 | data/raw/chess/olimpbase_top20_1967_2001.txt |
| 2026-12-04 | Wikidata Elo statements P1087 (CC0) via query.wikidata.org | January ratings 2001–2026, 2640+ | data/raw/chess/wikidata_elo_january_2001_2026.txt |
| 2026-12-04 | FIDE ratings site (ratings.fide.com): terms forbid storing any part – read only for the four check lists, nothing stored; not a source | – | – |
| 2026-12-04 | Ballon d'Or 2026 = Harry Kane, ceremony 26 Oct 2026 (NBC Sports, Sports Illustrated, Irish News reports) | BdO dictionary in scripts/football_run.py | – |
| 2026-12-04 | English Wikipedia, "Professional boxing record" tables of 1,361 world champions (MediaWiki API, CC BY-SA 4.0), reduced to bouts between champions | Boxing Elo run 5 (METRICS v2.21); cross-checked against open-boxing title bouts | data/raw/boxing/wikipedia_pool_bouts.txt, wikipedia_activity.txt |
| 2026-12-04 | English Wikipedia (CC BY-SA 4.0): IHF World Player of the Year, World and European Men's Handball Championship articles, tournament articles 1938–2025 and Olympic tournaments 1976–2024, read through the MediaWiki API | Handball honours (player award, MVPs, top scorers) | data/seasons/handball_honours_v1.csv |
| 2026-12-04 | English Wikipedia (CC BY-SA 4.0), MediaWiki API: "Scoring leaders" tables of the 108 NHL season articles 1917–18 to 2025–26; "Hart Memorial Trophy" rev. 1373703907; "Art Ross Trophy" rev. 1366210368; "List of Stanley Cup champions" rev. 1388708622 | NHL whole field (METRICS v2.27); cross-check leader vs Art Ross in 78 seasons | data/raw/nhl/ |
| 2026-12-04 | engsoccerdata by James Curley (github.com/jalapic/engsoccerdata, commit 872c5c3, GPL >= 2; asks to be named as source): top-tier results of seven leagues and European Cup 1955–2017, reduced copy | Club Elo and league strength (METRICS v2.28). If anything is ever released: GPL terms and attribution apply | data/raw/football/engsoccerdata_top_tier_and_european_cup.csv.gz, data/seasons/football_league_strength_v1.csv | **[Removed 2026-12-11, RULES v1.82: GPL and RSSSF-compiled origin; replaced by schochastics results (ODC-By 1.0).]**
| 2026-12-04 | clubelo.com | not a source: no terms or API page readable (site redirects to the start page) | – |
| 2026-12-04 | FiveThirtyEight NBA Elo (github.com/fivethirtyeight/data, CC BY 4.0; game data from Basketball-Reference, 1946–2015; later file no longer online) | not used: a single closed league gives no competition signal from mean Elo (RULES v1.6) | – |
| 2026-12-04 | English Wikipedia (CC BY-SA 4.0), MediaWiki API: "YYYY NBA playoffs" 1985–2026 (series and winners), "YYYY–YY NBA season" standings, regular-season tables of 46 player articles (team per season) | NBA run 3, strength of eliminated playoff opponents (METRICS v2.29) | data/raw/nba/ |

## Open collections, 2026-12-04 (Steve: open data only, no paid licences)

Licence texts read in the cloned copies. Full table with coverage: docs/DATA_ROUTES.md; copies and commits: data/raw/README.md.

| Source | Link | Terms as read | Private | Release | Credit to show |
|---|---|---|---|---|---|
| Hockey Databank v13 | https://github.com/rippinrobr/hockey-databank | free use incl. commercial products, credit sentence required | yes | yes | sentence in data/raw/open/hockey_databank/readme.txt |
| databaseBasketball.com | https://www.databasebasketball.com/stats_download.htm | free to use as one likes; reference the site wherever used; no guarantee of accuracy | yes | yes | www.databaseBasketball.com |
| FiveThirtyEight data | https://github.com/fivethirtyeight/data | CC BY 4.0 | yes | yes | FiveThirtyEight |
| nfeloqb | https://github.com/greerreNFL/nfeloqb | no licence file; 538 part CC BY 4.0 | yes | to 2022 yes; later seasons unknown | FiveThirtyEight; nfelo |
| schochastics/football-data | https://github.com/schochastics/football-data | Open Data Commons Attribution 1.0; author asks for a note when used | yes | yes | David Schoch, football-data |
| martj42/international_results | https://github.com/martj42/international_results | CC0 | yes | yes | none required |
| Fjelstul World Cup Database | https://github.com/jfjelstul/worldcup | CC BY-SA 4.0 | yes | yes, share-alike | © 2023 Joshua C. Fjelstul, Ph.D., licence link, repository link |
| Chessmetrics via JGravier/chessplayers | https://github.com/JGravier/chessplayers | CC BY 4.0 | yes | yes | J. Gravier; Chessmetrics (Jeff Sonas) |
| F1DB | https://github.com/f1db/f1db | CC BY 4.0 | yes | yes | F1DB |
| KeithGalli/Olympics-Dataset | https://github.com/KeithGalli/Olympics-Dataset | repo MIT; data collected from Olympedia, whose own terms were not read | yes | unknown | Keith Galli; Olympedia | **[Removed 2026-12-11, RULES v1.81.]**
| MoneyPuck | https://moneypuck.com/data.htm | free for non-commercial use and for journalists, with credit; no scraping beyond the listed files | yes | no | MoneyPuck.com |

Not used, unchanged: Sports Reference sites, NHL.com, BoxRec, World Athletics, Transfermarkt (terms forbid automated copying or database building), and free collections that are copies of them.

## Participation counts for depth of field (RULES v1.10, read 2026-12-04)
Federation figures as reported (FIFA Big Count 2006; FIBA quick facts and World Basketball Day release; ITF Global Tennis Report 2019/2024; FIDE rating analytics and FIDE/YouGov 2012; IHF marketing page and Wikipedia infobox; IIHF Survey of Players; FINA General Survey 2019). Used as counts only; definitions differ (see data/seasons/participation_v1.csv).

- Ipsos, "Global Views on Sports and Exercise", July 2021 (https://www.ipsos.com/en-us/news-polls/global-views-to-sports-2021, report PDF linked there): weekly practice by sport, 29 countries. Used for pool sizes (RULES v1.11). World population 8.2 billion as multiplier (UN World Population Prospects 2024, rounded).

- Ipsos, Global Views on Sports and Exercise (July 2021), slide 9 "Which of these sports do you ever practice or play in a normal week?": cricket 3 %, read 2026-12-05 (data/seasons/participation_v2.csv). Same slide: baseball/softball 2 %, rugby 1 %, for later fields.

## Competition number (model 1.2, data/seasons/competition_v1.csv, read 2026-12-08)

Countries that competed in the last World Championship cycle, qualification included, counted by Olympic committee. Source and date per sport in the CSV. Marked cases:
- Squash 28: union of the countries in the 2025 PSA World Championships, men and women (English Wikipedia event pages, CC BY-SA 4.0).
- Sumo ≥ 30 (lower bound): 2025 Sumo World Championships, Bangkok. Sources differ: "about 30 nations" (IOC president's message, Bangkok Post, 2025-09), "more than 40 countries and regions" (BGTN, 2025-09-14), "over 50 countries" (Montsame, 2025-09-15). No free entry list found.
- MMA ≥ 70 (lower bound, pre-event figure): IMMAF, 2025-09-09: "Over 700 fighters from more than 70 countries are expected" for the 2025 IMMAF World Championships, Tbilisi. Pre-event, not the final list of starters.
- Golf 65: USGA, entries accepted for the U.S. Open from 80 other countries (2025, usopen.com, 2025-04-15) and 49 (2026, USGA media centre); mean of both plus the USA.
- Formula 1 45: FIA Karting World Championship OK/OK-Junior 2025, "Forty-five nations from five continents" (Vroomkart, 2025-09-05).

## Status 2026-12-10 (December review, finding 8)

The list on the page (footer, every view) is the register of what is published; it follows RULES model 1.6a. Not used any more and not on the page: OlimpBase (model 1.4a; terms "free for non-commercial use" were not enough), Chessmetrics (model 1.4c), NBA.com season values (model 1.4a), the Olympedia-derived Olympics dataset (v1.78, replaced by Wikipedia medallist lists), open-boxing (v1.78). Rows above that say "not used" or "private only" describe the state of 2026-12-03 to 12-04 and are history, not current use.

## Historical figures (RULES H1.0–H1.5, added 2026-12-11)

| Source | Link | Terms / licence | Checked | Used for | Status |
|---|---|---|---|---|---|
| Wikidata (persons, occupations, dates, citizenship, named concepts, doctoral students, notable works, discoveries, collections) | https://www.wikidata.org/wiki/Wikidata:Licensing | CC0 | 2026-12-03 | Populations and traces of every field; Wikidata's record of collections for the Art Institute of Chicago, the Cleveland Museum of Art and the Rijksmuseum; notable works shown beside each name (P800, titles only, display only, fetched 2026-12-11, H1.5) | **Allowed**, release = yes |
| Metropolitan Museum of Art, Open Access (MetObjects.csv) | https://github.com/metmuseum/openaccess | CC0 (README read 2026-12-11; attribution asked for, not required) | 2026-12-11 | Paintings per painter, matched by the museum's own Wikidata link for the artist | **Allowed**, release = yes, credited |
| National Gallery of Art, Open Data (objects, objects_constituents, constituents) | https://github.com/NationalGalleryOfArt/opendata | CC0 (README read 2026-12-11) | 2026-12-11 | Paintings per painter, matched by the museum's own Wikidata link | **Allowed**, release = yes, credited |
| Cleveland Museum of Art, Open Access | https://github.com/ClevelandMuseumArt/openaccess | CC0 (README read 2026-12-11) | 2026-12-11 | Not read for counting: the dump names artists only as text, without a Wikidata link; matching by name would be guessing (H1.3). Wikidata's record stays | Allowed, not used directly |
| Art Institute of Chicago, public data dump | https://artic-api-data.s3.amazonaws.com/artic-api-data.tar.bz2 (documented at https://api.artic.edu/docs/) | CC0 for the data (descriptive texts excepted), per the API documentation | 2026-12-11 | Same as Cleveland: no Wikidata link for artists; Wikidata's record stays | Allowed, not used directly |
| Rijksmuseum, data services | https://data.rijksmuseum.nl/ | CC0 per the museum | not checked from the workspace (host blocked) | Wikidata's record stays | Not used directly |
| MusicBrainz core data | https://musicbrainz.org/doc/About/Data_License | Core data CC0; supplementary data CC BY-NC-SA (not to be used) | 2026-12-10 (coverage test) | Composition (recordings): field postponed (H1.1) | **Not used yet** |
| RISM Online | https://rism.online/ | CC BY 3.0 per RULES H1.0 (credit RISM) | 2026-12-10 (coverage test) | Composition (surviving sources): field postponed (H1.1) | **Not used yet** |

Retrievals: Wikidata Query Service 2026-12-10/11 through Steve's browser (the workspace cannot reach it), files in data/raw/hist/; museum dumps downloaded 2026-12-11 from the links above, read by scripts/hist_museums.py into data/raw/hist/painting_museum_own.json (the dumps themselves are not kept in the repository); labels and dates of the 200 universal minds and language-neutral labels ("mul") of ranked persons without an English label, 2026-12-11 through Steve's browser (data/raw/hist/breadth_persons.json, labels_mul.json).
