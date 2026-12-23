# AllTimePeak.com

**English** | [Deutsch](README.de.md)

Who pulled furthest away from the rest? AllTimePeak.com measures it with open, documented rules instead of opinion, in separate areas:

- **Sport** (`/sport/`): in every field, how far an athlete stood ahead of the competition of their time (dominance, best spell, career length, titles). It names who stood furthest ahead of their contemporaries within one discipline, not a "greatest of all time"; there is no verdict across sports.
- **Economy** (`/economy/`): each country's share of the world economy since 1960, its peak and where it stands today.
- **History** (`/history/`): physics, mathematics, painting before 1800 and universal minds: the strongest of each century, measured by the traces in open data and only against their own contemporaries.
- **Questions** (`/questions/`): which question stood furthest ahead of all others in its window: whole question sentences in books since 1800 (Google Books Ngram), in seven languages, first questions to an AI chatbot in every language (WildChat-1M) and question words in web search worldwide (Google Trends, nine languages). Each window on its own, never added up; spoken questions are a named gap (rules Q1.x).
- **Books** (`/books/`) and **video games** (`/video-games/`): which work stood ahead in its epoch, by the number of Wikipedia languages with an article on it; single works and series apart (rules B1.x, V1.x).
- To play with the numbers: **Duel of the day** (`/duel/`) and **Time travel** (`/time-travel/`).
- One short page per measured sport, for example `/en/sport/tennis/` (German `/sport/tennis/`), written by `scripts/sport_pages.py`.

Every number has a source and a date, every rule is written down before anything is computed, and whatever open data cannot measure fairly stays a named gap. Results are models, not proof.

## What is in this repository

| Path | Content |
|---|---|
| `RULES.md` | The rules for all areas (sport: model 1.x; economy: section Economy, E1.x; history: H1.x; questions: Q1.x; books: B1.x; video games: V1.x). Versioned; fixed before computing. |
| `STATUS.md` | Current pages and results, generated from the result files (`scripts/build_status.py`). |
| `HYPOTHESES.md`, `PILOT.md` | Questions the work started from and the pilot set. |
| `data/` | Source register (`SOURCES.md`), metric definitions (`METRICS.md`) and the data used. |
| `scripts/` | Reproducible runs, one per sport or analysis. |
| `results/` | Result tables and reports, each tied to a rules version. |
| `profiles/`, `docs/` | Athlete profiles, plans and decisions. |
| `site/` | The static site (no tracking, no cookies): start page, six areas, duel, time travel, legal pages. |
| `tests/` | Unit tests for the model and the result files. |

## Build

```
PYTHONHASHSEED=0 python3 scripts/rebuild_all.py     # everything, about 5 minutes; needs numpy, pandas, pyarrow, pillow, fonttools, brotli
python3 scripts/economy_peak.py && python3 scripts/build_economy.py   # economy only
python3 scripts/build_site.py && python3 scripts/build_hub.py && python3 scripts/launch_extras.py   # sport and start page only
```

The site is served from this repository: every push to `main` deploys `site/` to alltimepeak.com (Cloudflare Workers, `wrangler.jsonc`, no build step on the server).

## Run the tests

```
python3 -m unittest discover -s tests
node --test "tests/*.test.mjs"
```

## Principles

- Rules first, then computing. Changes to the rules need a new version, a date and a reason.
- Every number needs a source and a date. A gap is better than a guess.
- Only what was recorded is measured; whoever dominated before or outside the records is missing.
- No photos, logos, faces or quotes of athletes.
- Data only from sources whose licence allows a public page; unclear licence = out (e.g. Chessmetrics, OlimpBase, NBA.com values, Olympedia, open-boxing).

## Licence

**Two licences:** the programs and scripts are under MIT ([`LICENSE`](LICENSE)). Texts, the method and our own data, including the computed results, are under CC BY 4.0 ([`LICENSE-TEXT.md`](LICENSE-TEXT.md)), credit "Dreier Peak Index by Steve Dreier (Dreier Labs), AllTimePeak.com, CC BY 4.0". The method of sport and history is called the **Dreier Peak Index**; the names are not part of the licence. Third-party data keeps the terms of its source: results from tennis and Formula 1 data are non-commercial only (CC BY-NC-SA 4.0), results from Wikipedia, Fjelstul and Baseball Databank share alike. Images are not free. The full table is in [`LIZENZ.md`](LIZENZ.md).
