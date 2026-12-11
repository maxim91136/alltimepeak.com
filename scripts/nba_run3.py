"""All-Time Peak NBA helpers (playoff series and team lists from English Wikipedia, CC BY-SA 4.0). RULES v1.81: the NBA.com season values and the runs 1 to 3 built on them are removed; this file keeps only the open-data helpers used by nba_raptor_run.py."""
import csv, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

RAW = "data/raw/nba"
MIN_SERIES = 3


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().replace(" III", "").strip()


def load_series():
    lines = [l.strip() for l in open(f"{RAW}/wikipedia_playoff_series_won_1985_2026.txt", encoding="utf-8") if l.strip()]
    lines += [l[1:].strip() for l in open(f"{RAW}/player_team_corrections.txt", encoding="utf-8") if l.startswith("+")]
    out = {}
    for l in lines:
        y, _, w, lo, rec = l.split(";")
        a, b = rec.split("-")
        out.setdefault(int(y), []).append((w, lo, int(a) / (int(a) + int(b))))
    return out


def load_teams():
    teams = {}
    for l in open(f"{RAW}/wikipedia_player_teams.txt", encoding="utf-8"):
        name, rest = l.strip().split(":", 1)
        d = teams.setdefault(norm(name), {})
        for part in rest.split(","):
            ys, t = part.split("=")
            a, _, b = ys.partition("-")
            for y in range(int(a), int(b or a) + 1):
                d[y] = t
    for l in open(f"{RAW}/player_team_corrections.txt", encoding="utf-8"):
        if l.startswith(("#", "+")) or not l.strip():
            continue
        name, y, t = l.strip().split(";")
        teams[norm(name)][int(y)] = t
    return teams


def series_won(team_short, year, series):
    return [s for s in series.get(year, []) if s[0].startswith(team_short)]
