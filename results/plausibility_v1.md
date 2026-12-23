# Plausibility check

Written by scripts/plausibility.py after every computation. Prüfsteine do not enter any computation.

## 1. Duplicate persons

None.

### To check by hand: possible name changes

- **Biathlon, women**: Natalia Prikazchikova (same first name, country and record as Natalia Ivanova: name change? check and record in data/checks/different_persons.tsv)

## 2. Prüfsteine

| Field | Name | Expected top | Place | Status | Explanation |
|---|---|---|---|---|---|
| Swimming, men | Michael Phelps | 3 | 1 | ok |  |
| Swimming, men | Mark Spitz | 10 | 34 | explained | Schwimm-WM erst ab 1973; Spitz zählt nur mit Olympia (benannte Grenze) |
| Swimming, women | Katie Ledecky | 3 | 1 | ok |  |
| Athletics, men | Usain Bolt | 5 | 1 | ok |  |
| Athletics, men | Carl Lewis | 5 | 2 | ok |  |
| Athletics, men | Jesse Owens | 15 | 58 | explained | Leichtathletik-WM erst ab 1983; frühe Athleten nur mit Olympia (benannte Grenze) |
| Gymnastics, women | Simone Biles | 3 | 1 | ok |  |
| Gymnastics, women | Larisa Latynina | 5 | 2 | ok |  |
| Tennis, men | Novak Djokovic | 3 | 2 | ok |  |
| Tennis, men | Roger Federer | 3 | 1 | ok |  |
| Tennis, men | Rafael Nadal | 5 | 4 | ok |  |
| Tennis, women | Serena Williams | 3 | 1 | ok |  |
| Tennis, women | Steffi Graf | 3 | 2 | ok |  |
| Tennis, women | Martina Navratilova | 5 | 4 | ok |  |
| Chess | Garry Kasparov | 3 | 4 | explained | Daten erst ab 2001 (Modell 1.4c); Kasparovs Spitzenjahre 1985–2000 sind eine benannte Lücke |
| Chess | Magnus Carlsen | 3 | 1 | ok |  |
| Golf, men | Jack Nicklaus | 3 | 1 | ok |  |
| Golf, men | Tiger Woods | 3 | 2 | ok |  |
| Boxing | Muhammad Ali | 20 | 36 | explained | Elo nur über Kämpfe zwischen Weltmeistern; bevorzugt lange, späte Karrieren (benannt) |
| Boxing | Sugar Ray Robinson | 20 | 104 | explained | Viele Gegner ohne WM-Titel; zählen im Elo nicht (benannt) |
| Boxing | Floyd Mayweather Jr. | 5 | 3 | ok |  |
| Cricket, Test batting | Don Bradman | 1 | 1 | ok |  |
| Cricket, Test batting | Sachin Tendulkar | 20 | 20 | ok |  |
| Road cycling, men | Eddy Merckx | 1 | 1 | ok |  |
| Alpine skiing, men | Ingemar Stenmark | 3 | 1 | ok |  |
| Alpine skiing, women | Mikaela Shiffrin | 3 | 1 | ok |  |
| Cross-country skiing, women | Marit Bjørgen | 3 | 1 | ok |  |
| Biathlon, men | Ole Einar Bjørndalen | 3 | 1 | ok |  |
| Biathlon, men | Martin Fourcade | 3 | 3 | ok |  |
| Judo, men | Teddy Riner | 3 | 1 | ok |  |
| Wrestling, men | Aleksandr Karelin | 5 | 1 | ok |  |
| Darts, men | Phil Taylor | 1 | 1 | ok |  |
| Squash, men | Jahangir Khan | 3 | 1 | ok |  |
| Table tennis, men | Ma Long | 3 | 1 | ok |  |
| MMA, men | Jon Jones | 5 | 1 | ok |  |
| Sumo | Hakuhō Shō | 3 | 1 | ok |  |
| Baseball, batters | Babe Ruth | 3 | 1 | ok |  |
| Baseball, batters | Ted Williams | 5 | 2 | ok |  |
| Baseball, pitchers | Pedro Martínez | 10 | 2 | ok |  |
| Ice hockey, forwards | Wayne Gretzky | 1 | 1 | ok |  |
| Ice hockey, forwards | Mario Lemieux | 5 | 3 | ok |  |
| Ice hockey, forwards | Gordie Howe | 5 | 2 | ok |  |
| Ice hockey, defencemen | Bobby Orr | 1 | 1 | ok |  |
| Ice hockey, defencemen | Nicklas Lidström | 5 | 7 | explained | Verteidiger nur am Angriff gemessen (benannte Lücke K7) |
| Ice hockey, goalkeepers | Dominik Hasek | 3 | 1 | ok |  |
| Ice hockey, goalkeepers | Martin Brodeur | 5 | 7 | explained | Fangquote misst Spitzenjahre, nicht lange Karrieren |
| Basketball | Michael Jordan | 1 | 1 | ok |  |
| Basketball | LeBron James | 3 | 2 | ok |  |
| Basketball | Kareem Abdul-Jabbar | 5 | 6 | explained | RAPTOR beginnt 1976/77, seine besten Jahre 1969–1976 liegen davor (benannte Lücke, Modell 1.4a) |
| Basketball | Bill Russell | 10 | not in list | explained | RAPTOR beginnt 1976/77 (benannte Lücke, Modell 1.4a) |
| Basketball | Wilt Chamberlain | 10 | not in list | explained | RAPTOR beginnt 1976/77 (benannte Lücke, Modell 1.4a) |
| American football, quarterbacks | Tom Brady | 3 | 5 | explained | Unser Maß ist der Vorsprung je Saison auf die anderen QBs (Regular Season); da lagen Manning, Young, Unitas weiter vorn. Bradys 7 Titel zählen pro Saison (T 15 %), Länge zu 20 % mit Deckel 15 Saisons. Externe Prüfung 08.12.2026: sauber erklärt, kein Rechenfehler. |
| American football, quarterbacks | Peyton Manning | 3 | 1 | ok |  |
| Formula 1 | Michael Schumacher | 3 | 1 | ok |  |
| Formula 1 | Lewis Hamilton | 3 | 2 | ok |  |
| Formula 1 | Juan Fangio | 5 | 3 | ok |  |
| Formula 1 | Ayrton Senna | 10 | 6 | ok |  |
| Football | Lionel Messi | 1 | 1 | ok |  |
| Football | Cristiano Ronaldo | 3 | 3 | ok |  |

## 3. Build effects on X (report only)

| Field | SD top 10 / top 23 | Share of ties in top 23 | Flag |
|---|---|---|---|
| American football, quarterbacks | 0.54 | 0.0 | top ten squeezed |
| Tennis, men | 0.6 | 0.0 | top ten squeezed |
| Formula 1 | 0.65 | 0.0 | top ten squeezed |
| Tennis, women | 0.71 | 0.0 | top ten squeezed |
| Boxing | 0.76 | 0.0 |  |
| Baseball, pitchers | 0.79 | 0.04 |  |
| Table tennis, men | 0.82 | 0.83 | mostly ties |
| Ice hockey, forwards | 0.82 | 0.0 |  |
| Basketball | 0.84 | 0.0 |  |
| Wrestling, men | 0.85 | 0.7 | mostly ties |
| Weightlifting, men | 0.85 | 0.78 | mostly ties |
| MMA, men | 0.85 | 0.35 |  |
| Basketball, women | 0.86 | 0.52 |  |
| Ice hockey, defencemen | 0.86 | 0.0 |  |
| Karate, men | 0.89 | 0.83 | mostly ties |
| Weightlifting, women | 0.91 | 0.83 | mostly ties |
| Karate, women | 0.91 | 0.83 | mostly ties |
| Chess | 0.92 | 0.0 |  |
| Athletics, women | 0.92 | 0.78 | mostly ties |
| Squash, women | 0.93 | 0.61 | mostly ties |
| Table tennis, women | 0.94 | 0.83 | mostly ties |
| Biathlon, women | 0.95 | 0.04 |  |
| Golf, women | 0.95 | 0.65 | mostly ties |
| Football | 0.96 | 0.04 |  |
| Judo, women | 0.96 | 0.7 | mostly ties |
| MMA, women | 0.96 | 0.39 |  |
| Baseball, batters | 0.98 | 0.09 |  |
| Sumo | 1.0 | 0.3 |  |
| Gymnastics, men | 1.0 | 0.65 | mostly ties |
| Athletics, men | 1.01 | 0.61 | mostly ties |
| Road cycling, women | 1.04 | 0.65 | mostly ties |
| Ice hockey, women | 1.06 | 0.74 | mostly ties |
| Squash, men | 1.06 | 0.61 | mostly ties |
| Alpine skiing, men | 1.07 | 0.04 |  |
| Alpine skiing, women | 1.07 | 0.04 |  |
| Biathlon, men | 1.08 | 0.0 |  |
| Golf, men | 1.08 | 0.61 | mostly ties |
| Cross-country skiing, women | 1.13 | 0.0 |  |
| Handball | 1.13 | 0.57 |  |
| Ice hockey, goalkeepers | 1.13 | 0.0 |  |
| Swimming, men | 1.13 | 0.61 | mostly ties |
| Cross-country skiing, men | 1.15 | 0.09 |  |
| Road cycling, men | 1.15 | 0.52 |  |
| Handball, women | 1.16 | 0.7 | mostly ties |
| Swimming, women | 1.18 | 0.61 | mostly ties |
| Gymnastics, women | 1.2 | 0.65 | mostly ties |
| Wrestling, women | 1.23 | 0.74 | mostly ties |
| Cricket, Test batting | 1.25 | 0.0 |  |
| Judo, men | 1.28 | 0.74 | mostly ties |
| Darts, men | 1.33 | 0.61 | mostly ties |
