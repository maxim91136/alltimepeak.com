"""Reader names of the data columns, German and English, for cards and tables (used by build_site.py).

A short key can mean different things in different sports: `b` is a BDO title in darts and a British Open title in squash.
SPORT therefore goes before the general names. tests/test_labels.py checks that no raw key reaches the page.
"""
GENERAL = {
    "wins": ("Siege", "Wins"), "adj_wins": ("Siege, gewichtet nach Rennen je Saison", "Wins, weighted by races per season"),
    "ap_mvp": ("AP-MVP", "AP MVP"), "championships_as_starter": ("Meistertitel als Starter", "Championships as starter"),
    "olympic_gold": ("Olympia-Gold", "Olympic gold"), "world_gold": ("WM-Gold", "World gold"), "gold": ("Gold", "Gold"),
    "silver": ("Silber", "Silver"), "bronze": ("Bronze", "Bronze"), "medals": ("Medaillen", "Medals"),
    "HR": ("Home Runs", "Home runs"), "W": ("Siege", "Wins"), "mvp": ("MVP", "MVP"),
    "champion_years": ("Jahre als Weltmeister", "Years as world champion"), "peak_rating": ("höchste Wertungszahl", "Peak rating"),
    "peak_elo": ("höchste Elo", "Peak Elo"), "tests": ("Tests", "Tests"), "runs": ("Runs", "Runs"), "average": ("Durchschnitt", "Average"),
    "average_era": ("Schnitt gegen Zeitgenossen", "Average vs. contemporaries"), "grand_tours": ("Grand Tours", "Grand Tours"),
    "monuments": ("Monumente", "Monuments"), "world_championships": ("WM-Titel", "World titles"), "ballon_dor": ("Ballon d'Or", "Ballon d'Or"),
    "league_titles": ("Meistertitel", "League titles"), "goals": ("Tore", "Goals"), "league_titles_from_2009": ("Meistertitel ab 2009/10", "League titles from 2009–10"), "goals_np": ("Ligatore ohne Elfmeter", "League goals without penalties"), "assists": ("Vorlagen", "Assists"),
    "titles": ("Titel", "Titles"), "slams": ("Grand Slams", "Grand Slams"), "hart": ("Hart Trophy", "Hart Trophy"),
    "norris": ("Norris Trophy", "Norris Trophy"), "vezina": ("Vezina Trophy", "Vezina Trophy"), "stanley_cups": ("Stanley Cups", "Stanley Cups"),
    "olympic": ("Olympiasiege", "Olympic titles"), "world": ("WM-Titel", "World titles"),
    "world_player_of_the_year": ("Welthandballer", "World Player of the Year"), "tournament_mvp": ("bester Turnierspieler", "Tournament MVP"),
    "title_bouts": ("Titelkämpfe (gewonnen/gesamt)", "Title bouts (won/total)"), "classes": ("Gewichtsklassen", "Weight classes"),
    "seasons_in_window": ("Saisons im Zeitraum", "Seasons in the period"), "seasons_recorded": ("Saisons in den Quellen", "Seasons on record"),
    "share_in_window": ("Anteil im Zeitraum", "Share in the period"),
    "poy": ("Spieler des Jahres", "Player of the Year"), "ERA": ("ERA", "ERA"), "noc": ("Land", "Country"),
    # English names of the general columns (the German ones are in COLS_DE, build_site_v13.py)
    "D": ("D Dominanz", "D dominance"), "P": ("P Spitze", "P peak"), "L": ("L Dauer", "L longevity"), "T": ("T Titel", "T titles"),
    "E": ("E Stärke", "E strength"), "S": ("S Konkurrenz", "S opposition"), "Q": ("Q Gegner", "Q opponents"),
    "rank_p5": ("Platz 5 %", "Rank 5 %"), "rank_p95": ("Platz 95 %", "Rank 95 %"),
}
SPORT = {
    "Basketball": {"fmvp": ("Finals-MVP", "Finals MVP"), "wcmvp": ("WM-MVP", "World Cup MVP")},
    "Cycling": {"g": ("Grand Tours", "Grand Tours"), "m": ("Monumente", "Monuments"), "w": ("WM-Titel", "World titles")},
    "Darts": {"p": ("PDC-WM-Titel", "PDC world titles"), "b": ("BDO-WM-Titel bis 1993", "BDO world titles to 1993"),
              "s": ("BDO/WDF-WM-Titel ab 1994", "BDO/WDF world titles from 1994"), "w": ("WM-Titel", "World titles")},
    "Football": {"poy": ("FIFA-Weltfußballerin", "FIFA women's player"), "ball": ("Goldener Ball (WM)", "Golden Ball (World Cup)"),
                 "boot": ("Goldener Schuh (WM)", "Golden Boot (World Cup)")},
    "Golf": {"m": ("Major-Siege", "Major wins")},
    "Handball": {"wpoy": ("Welthandballerin", "World Player of the Year"), "top": ("Torschützenkönigin", "Top scorer")},
    "Ice hockey": {"g": ("beste Torhüterin (WM)", "Best goaltender (Worlds)"), "d": ("beste Verteidigerin (WM)", "Best defender (Worlds)"),
                   "f": ("beste Stürmerin (WM)", "Best forward (Worlds)")},
    "Karate": {"w": ("WM-Titel", "World titles"), "o": ("Olympiasiege", "Olympic titles")},
    "MMA": {"u": ("UFC-Titelkämpfe gewonnen", "UFC title fights won"), "ui": ("Interimstitel (UFC)", "Interim titles (UFC)"),
            "o": ("Titelkämpfe gewonnen (andere Ligen)", "Title fights won (other promotions)"),
            "oi": ("Interimstitel (andere Ligen)", "Interim titles (other promotions)")},
    "Squash": {"w": ("WM-Titel", "World titles"), "b": ("British-Open-Siege", "British Open wins")},
    "Sumo": {"y": ("Turniersiege (Yūshō)", "Tournament wins (yūshō)")},
    "Table tennis": {"w": ("WM-Titel im Einzel", "World singles titles"), "o": ("Olympiasiege im Einzel", "Olympic singles titles")},
}
# What a card counts and what it leaves out, in one plain sentence per field: a reader who knows the career must see at once why a number is lower.
NOTES = {
    "Football": ("Gezählt werden die Ligen von England, Spanien, Italien, Deutschland und Frankreich ab 2009/10, denn erst ab da nennen die freien Daten auch Vorlagen. "
                 "Nicht dabei: frühere Titel und Auszeichnungen, andere Ligen, Pokale, Champions League, Elfmeter.",
                 "Counted are the leagues of England, Spain, Italy, Germany and France from 2009–10, when the open data start to name assists. "
                 "Not included: earlier titles and awards, other leagues, cups, the Champions League, penalties."),
    "Basketball": ("Gezählt werden NBA-Saisons von 1976/77 bis 2021/22, so weit reichen die freien Daten. Frühere Auszeichnungen sind nicht dabei.",
                   "Counted are NBA seasons from 1976–77 to 2021–22, as far as the open data reach. Earlier awards are not included."),
    "Tennis, men": ("Gezählt wird ab 1968, dem Beginn der Profi-Ära. Frühere Grand-Slam-Titel sind nicht dabei.", "Counted from 1968, the start of the Open Era. Earlier Grand Slam titles are not included."),
    "Tennis, women": ("Gezählt wird ab 1968, dem Beginn der Profi-Ära. Frühere Grand-Slam-Titel sind nicht dabei.", "Counted from 1968, the start of the Open Era. Earlier Grand Slam titles are not included."),
}
