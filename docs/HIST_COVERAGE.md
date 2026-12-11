# Historical figures: coverage test v0 (2026-12-10)

Counts only, no names, no ranking. Source: Wikidata Query Service (CC0), queried 2026-12-10 through Steve's browser (the service blocks the workspace). Persons with the occupation (P106, direct value only) physicist, mathematician, composer, painter; death year known and ≤ 2000; grouped by birth century. Table: results/hist_coverage_v0.csv. Script for reruns: scripts/hist_coverage.py (same queries; needs a connection the service does not block).

Share of each field's persons that a pillar reaches, by birth:

| Field / pillar | before 1500 | 1500s | 1600s | 1700s | 1800s | 1900–2000 |
|---|---|---|---|---|---|---|
| Physics, persons | 66 | 119 | 260 | 986 | 4,197 | 3,823 |
| … something named after them (P138) | 45 % | 24 % | 26 % | 27 % | 24 % | 13 % |
| … doctoral students recorded (P184) | 3 % | 9 % | 15 % | 9 % | 16 % | 18 % |
| … "influenced" recorded (P737) | 29 % | 8 % | 8 % | 4 % | 3 % | 1 % |
| … women | 0 | 0 | 2 | 12 | 144 | 200 |
| Mathematics, persons | 542 | 691 | 967 | 1,898 | 5,774 | 3,625 |
| … named after (P138) | 30 % | 18 % | 14 % | 17 % | 19 % | 17 % |
| … doctoral students (P184) | 3 % | 5 % | 6 % | 7 % | 18 % | 39 % |
| … women | 7 | 2 | 8 | 18 | 318 | 287 |
| Composition, persons | 676 | 1,543 | 2,243 | 5,608 | 23,652 | 12,922 |
| … MusicBrainz ID (recordings) | 63 % | 54 % | 44 % | 31 % | 31 % | 47 % |
| … RISM ID (surviving sources) | 45 % | 78 % | 74 % | 74 % | 34 % | 10 % |
| … women | 26 | 23 | 39 | 232 | 1,832 | 809 |
| Painting, persons | 2,029 | 3,284 | 6,424 | 12,406 | 70,851 | 30,453 |
| … work in an open museum (Met, NGA, AIC, Cleveland, Rijksmuseum, as Wikidata records it) | 26 % | 20 % | 16 % | 11 % | 4 % | 3 % |
| … women | 21 | 55 | 251 | 988 | 11,198 | 5,044 |

Findings:
1. "Influenced by" (P737) is far too thin to carry a measure (a few per cent, falling to 1 %). Out as a pillar.
2. OpenAlex IDs are almost never on Wikidata persons who died by 2000 (3 in physics). A citation pillar would need matching by name: not for v1.
3. "Named after" (P138) reaches a quarter of physicists and a fifth of mathematicians in every century, the early ones included. Caveat before any rule: P138 also counts streets, schools, ships and asteroids. Only concepts of the field may count (laws, theorems, units, equations, effects), which needs a type filter; the share above is an upper bound.
4. Composition carries best: two independent pillars (recordings in MusicBrainz, surviving sources in RISM) reach large shares from 1500 on; RISM covers the older centuries, MusicBrainz the younger.
5. Painting through open museums reaches old masters (before 1800: 3,591 painters in at least one of five museums) but only 3–4 % after 1800. The museum dumps themselves (CC0) must be read for v1; Wikidata's copy of collections is incomplete.
6. Cohort sizes: every field has well over 30 persons per 50-year window from 1500 on; before 1500 only mathematics, composition and painting do.
7. Women: few before 1800 in every field (named, not corrected; principle v1.79).

## Quality probe (2026-12-11): can a single work's reception be measured?

Steve: counting traces measures quantity; one outstanding work (Mona Lisa, Last Supper) can outweigh ten others. Probe on 12 famous works and 24 ordinary ones (other paintings by Leonardo and Rembrandt, random Rijksmuseum paintings). Signal: works by others recorded as based on, inspired by, depicting or derived from the work. Script: scripts/hist_quality_probe.py.

| Work | based on | inspired by | depicted in | derivatives |
|---|---|---|---|---|
| Hamlet | 77 | 4 | 11 | 3 |
| Don Quixote | 55 | 10 | 13 | 18 |
| Mona Lisa | 32 | 4 | 23 | 0 |
| The Last Supper | 5 | 1 | 2 | 3 |
| Guernica | 5 | 1 | 2 | 4 |
| The Night Watch | 4 | 0 | 2 | 3 |
| Girl with a Pearl Earring | 3 | 1 | 2 | 1 |
| The Birth of Venus | 1 | 5 | 0 | 0 |
| The Creation of Adam | 2 | 1 | 0 | 0 |
| The Starry Night | 0 | 1 | 0 | 0 |
| Principia | 0 | 0 | 1 | 0 |
| St Matthew Passion | 0 | 0 | 0 | 0 |
| 24 ordinary paintings | 0 in 21, at most 8 (Leonardo, Virgin and Child with St Anne) | | | |

Reading: the signal separates outstanding from ordinary works in painting and literature; it is thin (single digits, a few edits decide) and misses some (Starry Night). Music and science works are hardly covered. "Described by source" (P1343) is too thin and mostly modern databases: not usable.

## Music probe (2026-12-11): recordings per work in MusicBrainz

Peak = recordings of the work or of its most-recorded part (two levels of parts). Two most and two least linked works (Wikidata sitelinks, used only to pick test cases) per composer. Script: scripts/hist_music_probe.py.

| Composer | Work | Recordings (peak) |
|---|---|---|
| Beethoven | Symphony No. 9 | 1126 |
| Beethoven | Symphony No. 5 | 812 |
| Beethoven | Bagatelle op. 33 no. 6 / no. 7 | 37 / 37 |
| Mozart | The Magic Flute | 299 |
| Mozart | Land der Berge (attributed) | 22 |
| Mozart | two obscure works | 158 / 11 |
| Bach | Goldberg Variations | 232 |
| Bach | Well-Tempered Clavier | 70 (preludes and fugues sit a third level down, not reached) |
| Bach | Christ, du bist der helle Tag BWV 766 / Präludium BWV 568 | 47 / 27 |

Reading: clear for the big orchestral works (factor 20–30), mixed for Bach and Mozart (an obscure Mozart work at 158, half of The Magic Flute). The value depends on how MusicBrainz splits a work into parts. Cost: 1–5 minutes per large work through the web service (1 request a second); finding each composer's strongest work means checking every work (Bach over 1,000), which is only feasible with the MusicBrainz data dump (core data CC0, several GB).
