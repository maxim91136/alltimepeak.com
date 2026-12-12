# AllTimePeak.com

[English](README.md) | **Deutsch**

Wer hat sich am weitesten vom Rest abgesetzt? AllTimePeak.com misst das mit offenen, aufgeschriebenen Regeln statt mit Meinung, in getrennten Bereichen:

- **Sport** (`/sport/`): in jedem Feld, wie weit eine Sportlerin oder ein Sportler der Konkurrenz der eigenen Zeit voraus war (Dominanz, beste Phase, Karrierelänge, Titel). Genannt wird, wer innerhalb einer Disziplin den größten Vorsprung vor den Zeitgenossen hatte, kein „Größter aller Zeiten“; über Sportarten hinweg gibt es kein Urteil. Die Unterzeile der Seite („a take on the GOAT question“) beschreibt die Frage, keinen Titel.
- **Wirtschaft** (`/economy/`): der Anteil jedes Landes an der Weltwirtschaft seit 1960, sein Höhepunkt und wo es heute steht.
- **Geschichte** (`/history/`): Physik, Mathematik, Malerei vor 1800 und Universalgeister: die Stärksten jedes Jahrhunderts, gemessen an den Spuren in offenen Daten und nur gegen die eigenen Zeitgenossen.

Jede Zahl hat Quelle und Stand, jede Regel steht fest, bevor gerechnet wird, und was offene Daten nicht fair messen können, bleibt eine benannte Lücke. Ergebnisse sind Modelle, keine Beweise.

## Was in diesem Repository liegt

| Pfad | Inhalt |
|---|---|
| `RULES.md` | Die Regeln für alle Bereiche (Sport: Modell 1.x; Wirtschaft: Abschnitt Economy, E1.x; Geschichte: H1.x). Versioniert; festgelegt vor dem Rechnen. Auf Englisch. |
| `STATUS.md` | Aktuelle Seiten und Ergebnisse, erzeugt aus den Ergebnisdateien. |
| `HYPOTHESES.md`, `PILOT.md` | Die Ausgangsfragen und die Pilotauswahl. |
| `data/` | Quellenregister (`SOURCES.md`), Definition der Maße (`METRICS.md`) und die verwendeten Daten. |
| `scripts/` | Nachvollziehbare Läufe, einer je Sportart oder Auswertung. |
| `results/` | Ergebnistabellen und Berichte, jeweils an eine Regelversion gebunden. |
| `profiles/`, `docs/` | Profile, Pläne und Entscheidungen. |
| `site/` | Die statische Seite (kein Tracking, keine Cookies): Start `/`, `/sport/`, `/economy/`, `/history/`, Rechtliches. |
| `tests/` | Unit-Tests für das Modell und die Ergebnisdateien. |

Die Arbeitsdokumente (Regeln, Modell, Quellen) sind auf Englisch; die Seite selbst ist zweisprachig.

## Bauen

```
PYTHONHASHSEED=0 python3 scripts/rebuild_all.py     # alles, etwa 25 Minuten
python3 scripts/economy_peak.py && python3 scripts/build_economy.py   # nur Wirtschaft
python3 scripts/build_site.py && python3 scripts/build_hub.py         # nur Seiten
```

Die Seite wird aus diesem Repository ausgeliefert: Jeder Push auf `main` bringt `site/` auf alltimepeak.com (Cloudflare Workers, `wrangler.jsonc`, kein Build-Schritt auf dem Server).

## Tests

```
python3 -m unittest discover -s tests
```

## Grundsätze

- Erst Regeln, dann rechnen. Regeländerungen brauchen neue Version, Datum und Begründung.
- Jede Zahl braucht Quelle und Stand. Lieber eine Lücke als eine Schätzung.
- Gemessen wird nur, was aufgezeichnet wurde; wer vor oder außerhalb der Aufzeichnungen dominierte, fehlt.
- Keine Fotos, Logos, Gesichter oder Zitate von Sportlern.
- Daten nur aus Quellen, deren Lizenz eine öffentliche Seite erlaubt; unklare Lizenz = raus (z. B. Chessmetrics, OlimpBase, NBA.com-Werte, Olympedia, open-boxing).

## Lizenz

**Zwei Lizenzen:** Programme und Skripte stehen unter MIT ([`LICENSE`](LICENSE)). Texte, Methode und eigene Daten, auch die Rechenergebnisse, stehen unter CC BY 4.0 ([`LICENSE-TEXT.md`](LICENSE-TEXT.md)), Namensnennung „Dreier-Peak-Index von Steve Dreier (Dreier Labs), AllTimePeak.com, CC BY 4.0“. Das Verfahren für Sport und Geschichte heißt **Dreier-Peak-Index**; die Namen sind nicht Teil der Lizenz. Fremde Daten behalten die Bedingungen ihrer Quelle: Ergebnisse aus Tennis- und Formel-1-Daten nur nichtkommerziell (CC BY-NC-SA 4.0), Ergebnisse aus Wikipedia, Fjelstul und Baseball Databank unter gleichen Bedingungen (Share-Alike). Bilder sind nicht frei. Die vollständige Tabelle steht in [`LIZENZ.md`](LIZENZ.md).
