"""RULES v1.81 (K7): the role each team field measures and its named gaps, in English and German. Shown on the page at the GOAT, the kings,
the cards and each sport. A field not listed here measures its whole sport without a named role gap (individual sports)."""

ROLES = {
    "Football": {
        "role": ("attack (goals and assists, club, from 2009–10)", "Angriff (Tore und Vorlagen, Verein, ab 2009/10)"),
        "gaps": ("goalkeepers, defenders and midfielders whose game is build-up or defence; everything before 2009–10. Club line-ups and defensive data over decades are not openly available. Every World Cup line-up since 1930 was tested (openly available): for these roles they hold only the team's goals conceded, not saves or tackles. The result ranked Neuer 104th and Beckenbauer 468th, so it is not shown here.",
                 "Torhüter, Verteidiger und Mittelfeldspieler, deren Spiel Aufbau oder Abwehr ist; alles vor 2009/10. Aufstellungen und Defensivdaten der Vereine über Jahrzehnte sind nicht frei zugänglich. Getestet wurden alle WM-Aufstellungen seit 1930 (frei zugänglich): Für diese Rollen enthalten sie nur die Gegentore der Mannschaft, keine Paraden oder Zweikämpfe. Neuer landete auf Platz 104, Beckenbauer auf 468. Darum steht das Ergebnis hier nicht."),
    },
    "American football, quarterbacks": {
        "role": ("quarterbacks", "Quarterbacks"),
        "gaps": ("every other position, no openly available season data for them; seasons from 2023 (the CC BY source ends 2022).", "alle anderen Positionen, keine frei zugänglichen Saisondaten; Saisons ab 2023 (die CC-BY-Quelle endet 2022)."),
    },
    "Ice hockey, forwards": {
        "role": ("forwards, attack", "Stürmer, Angriff"),
        "gaps": ("play without the puck; from 2018–19 only the scoring leaders.", "Spiel ohne Puck; ab 2018/19 nur die Scorer-Besten."),
    },
    "Ice hockey, defencemen": {
        "role": ("defencemen, measured by attack (points per game)", "Verteidiger, gemessen am Angriff (Punkte pro Spiel)"),
        "gaps": ("defensive play; seasons from 2018–19 (the open source ends with 2017–18).", "Defensivspiel; Saisons ab 2018/19 (die frei zugängliche Quelle endet mit 2017/18)."),
    },
    "Ice hockey, goalkeepers": {
        "role": ("goalkeepers (save percentage)", "Torhüter (Fangquote)"),
        "gaps": ("seasons before 1982–83 (save percentage not recorded for everyone) and from 2018–19.",
                 "Saisons vor 1982/83 (Fangquote nicht für alle erfasst) und ab 2018/19."),
    },
    "Basketball": {
        "role": ("every position (RAPTOR wins above replacement; FiveThirtyEight estimates the defence)", "alle Positionen (RAPTOR, Siege über Ersatzniveau; die Verteidigung schätzt FiveThirtyEight)"),
        "gaps": ("seasons before 1976–77 and from 2022–23. The openly licensed source (FiveThirtyEight, CC BY) covers 1976–77 to 2021–22; defence is an estimate from box score and plus-minus.",
                 "Saisons vor 1976/77 und ab 2022/23. Die frei lizenzierte Quelle (FiveThirtyEight, CC BY) reicht von 1976/77 bis 2021/22; die Verteidigung ist eine Schätzung aus Boxscore und Plus-Minus."),
    },
    "Formula 1": {
        "role": ("the driver", "der Fahrer"),
        "gaps": ("the share of the car cannot be separated, which is why Formula 1 counts as a team sport.",
                 "der Anteil des Autos lässt sich nicht trennen, darum zählt die Formel 1 als Teamsport."),
    },
}


def role(field, de=False):
    r = ROLES.get(field)
    return r["role"][1 if de else 0] if r else ""


def gaps(field, de=False):
    r = ROLES.get(field)
    return r["gaps"][1 if de else 0] if r else ""


# RULES v1.81: the reach of free data per team sport, for the block under the two GOATs (short chips: measured / gap)
REACH = [
    ("Football", "Fußball", [("Attack: goals, assists (club, from 2009–10)", "Angriff: Tore, Vorlagen (Verein, ab 2009/10)")],
     [("Goalkeepers", "Torhüter"), ("Defenders", "Verteidiger"), ("Midfield: build-up, defence", "Mittelfeld: Aufbau, Abwehr"), ("Before 2009–10", "Vor 2009/10")]),
    ("Ice hockey", "Eishockey", [("Forwards", "Stürmer"), ("Defencemen (attack)", "Verteidiger (Angriff)"), ("Goalkeepers 1982–83 to 2017–18", "Torhüter 1982/83–2017/18")],
     [("Defensive play", "Defensivspiel"), ("Defence and goalkeepers from 2018–19", "Abwehr und Torhüter ab 2018/19"), ("League strength in expansion years (1967–1974, WHA)", "Ligastärke in Erweiterungsjahren (1967–1974, WHA)")]),
    ("Basketball", "Basketball", [("Every position (RAPTOR; FiveThirtyEight estimates the defence)", "Alle Positionen (RAPTOR; die Verteidigung schätzt FiveThirtyEight)")],
     [("Before 1976–77", "Vor 1976/77"), ("From 2022–23", "Ab 2022/23")]),
    ("American football", "American Football", [("Quarterbacks", "Quarterbacks")],
     [("Every other position", "Alle anderen Positionen"), ("From 2023", "Ab 2023")]),
    ("Formula 1", "Formel 1", [("Drivers", "Fahrer")],
     [("Share of the car", "Anteil des Autos")]),
]

# The external check before model 1.0: the individual sports have gaps too, named like those of the team sports
REACH_I = [("Women's boxing", "Frauenboxen"), ("Cricket: bowlers, short formats, women", "Cricket: Bowler, Kurzformate, Frauen"),
           ("Baseball: Negro Leagues, from 2022", "Baseball: Negro Leagues, ab 2022"),
           ("World titles before 1950, 1973, 1983 (gymnastics, swimming, athletics)", "WM-Titel vor 1950, 1973, 1983 (Turnen, Schwimmen, Leichtathletik)")]
