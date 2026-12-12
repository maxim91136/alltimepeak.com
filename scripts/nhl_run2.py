"""All-Time Peak NHL run 2 (METRICS v2.30): all skaters, defencemen and goalkeepers from the Hockey Databank,
seasons 2018-19 onward for skaters from the Wikipedia leader tables of run 1.
Usage: python3 scripts/nhl_run2.py -> results/nhl_v2.csv, nhl_defence_v1.csv, nhl_goalies_v1.csv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
import nhl_run as r1

D = "data/raw/open/hockey_databank/"
A_W = 0.75
LAST = 2017


def num(x):
    return int(x) if x not in ("", None) else 0


def load():
    rd = lambda f: rl.read_gz(D + f + ".csv.gz", "latin-1")
    master = {r["playerID"]: r for r in rd("Master") if r["playerID"]}
    names = {p: (r["firstName"] + " " + r["lastName"]).strip() for p, r in master.items()}
    sched = {}
    for r in rd("Teams"):
        if r["lgID"] == "NHL":
            sched[int(r["year"])] = max(sched.get(int(r["year"]), 0), num(r["G"]))
    champs = {int(r["year"]): r["tmIDWinner"] for r in rd("SeriesPost") if r["round"] == "SCF"}
    awards = {}
    for r in rd("AwardsPlayers"):
        if r["lgID"] == "NHL" and r["award"] in ("Hart", "Norris", "Vezina"):
            awards.setdefault(r["award"], {}).setdefault(r["playerID"], set()).add(int(r["year"]))
    sk, go = {}, {}
    for r in rd("Scoring"):
        if r["lgID"] != "NHL" or r["pos"] == "G":
            continue
        k = (r["playerID"], int(r["year"]))
        e = sk.setdefault(k, {"gp": 0, "g": 0, "a": 0, "pos": r["pos"], "tm": r["tmID"], "st": 0})
        e["gp"] += num(r["GP"]); e["g"] += num(r["G"]); e["a"] += num(r["A"])
        if num(r["stint"]) >= e["st"]:
            e["st"], e["tm"] = num(r["stint"]), r["tmID"]
    for r in rd("Goalies"):
        if r["lgID"] != "NHL":
            continue
        k = (r["playerID"], int(r["year"]))
        e = go.setdefault(k, {"min": 0, "ga": 0, "sa": 0, "sa_ok": True, "tm": r["tmID"], "st": 0})
        e["min"] += num(r["Min"]); e["ga"] += num(r["GA"]); e["sa"] += num(r["SA"]); e["sa_ok"] &= r["SA"] != ""
        if num(r["stint"]) >= e["st"]:
            e["st"], e["tm"] = num(r["stint"]), r["tmID"]
    return master, names, sched, champs, awards, sk, go


def titles(seasons, team_of, champs, awards, kinds):
    out, extra = {}, {}
    for p, ss in seasons.items():
        ys = [y for y, _ in ss]
        aw = {k: sum(1 for y in ys if y in awards.get(k, {}).get(p, ())) for k in kinds}
        cups = sum(1 for y in ys if team_of.get((p, y)) and champs.get(y) == team_of[(p, y)])
        out[p] = (sum(aw.values()) + 0.5 * cups, len(ys))
        extra[p] = {**{k.lower(): v for k, v in aw.items()}, "stanley_cups": cups}
    return out, extra


def main():
    master, names, sched, champs, awards, sk, go = load()
    # --- Wikipedia leaders: cross-check 1917-2017, field 2018+
    wrows, waw = r1.load()
    key_to_ids = {}
    for p in master:
        key_to_ids.setdefault(r1.key(names[p]), []).append(p)
    career = {}
    for (p, _y), e in sk.items():
        career[p] = career.get(p, 0) + e["g"] + e["a"]
    def pid(k, y):
        c = [p for p in key_to_ids.get(k, []) if (p, y) in sk] or key_to_ids.get(k, [])
        return max(c, key=lambda p: career.get(p, 0)) if c else None
    n = ok = 0
    bad = []
    for r in wrows:
        if r["y"] > LAST:
            continue
        n += 1
        p = pid(r["k"], r["y"])
        e = sk.get((p, r["y"])) if p else None
        if e and e["g"] == r["g"] and e["a"] == r["a"]:
            ok += 1
        else:
            bad.append((r["y"], r["name"], r["g"], r["a"], (e["g"], e["a"]) if e else None))
    print("cross-check Wikipedia leader rows vs Databank:", n, "rows,", ok, "equal,", len(bad), "different or unmatched")
    print(" examples:", bad[:8])
    # --- skaters
    vals, team_of = {}, {}
    for (p, y), e in sk.items():
        if e["gp"] * 2 >= sched[y] and e["gp"] > 0:
            vals.setdefault(y, {})[p] = (e["g"] + A_W * e["a"]) / e["gp"]
            team_of[(p, y)] = e["tm"]
    seasons = rl.season_ds(vals)
    late = {}
    wid = {}
    for r in wrows:
        if r["y"] > LAST:
            p = pid(r["k"], r["y"]) or pid(r["k"], LAST) or "w:" + r["k"]
            wid[r["k"]] = p
            names.setdefault(p, r["name"])
            late.setdefault(r["y"], {})[p] = (r["g"] + A_W * r["a"]) / r["gp"]
            late.setdefault(("team", r["y"]), {})[p] = r["team"]
    for y in sorted(k for k in late if isinstance(k, int)):
        for p, s in rl.season_ds({y: late[y]}, field_n=len(late[y])).items():
            seasons.setdefault(p, []).extend(s)
    tit, extra = titles(seasons, team_of, champs, awards, ("Hart",))
    for p, ss in seasons.items():                      # Hart and Cup 2018+ from the run-1 award file
        h = sum(1 for y, _ in ss if y > LAST and wid.get(waw["HART"].get(y)) == p)
        c = sum(1 for y, _ in ss if y > LAST and r1.won_cup(late[("team", y)].get(p, ""), waw["CUP"].get(y + 1)))
        if h or c:
            tit[p] = (tit[p][0] + h + 0.5 * c, tit[p][1]); extra[p]["hart"] += h; extra[p]["stanley_cups"] += c
    rows = rl.score(seasons, tit, names, extra=extra)
    rl.write(rows, "results/nhl_v2.csv")
    print("skaters: eligible seasons", sum(len(v) for v in vals.values()), "players scored", len(rows)); rl.show(rows, 20)
    # --- forwards (RULES v1.81: every role in exactly one field; the skaters list above held defencemen too)
    fpos = {}
    for line in open("data/raw/nhl/positions_2018plus_2026-12-08.txt", encoding="utf-8"):
        if not line.startswith("#") and line.strip():
            n, _q, ps = line.rstrip("\n").split("|")
            fpos[r1.key(n)] = "defenseman" not in ps.lower()
    fvals = {y: {p: v for p, v in d.items() if not sk[(p, y)]["pos"].startswith("D")} for y, d in vals.items()}
    fseasons = rl.season_ds(fvals)
    for y in sorted(k for k in late if isinstance(k, int)):
        keep = {p: v for p, v in late[y].items() if fpos.get(r1.key(names.get(p, "")), True) and not (p in master and str(master[p].get("pos", "")).startswith("D"))}
        for p, s_ in rl.season_ds({y: keep}, field_n=len(keep)).items():
            fseasons.setdefault(p, []).extend(s_)
    ftit, fextra = titles(fseasons, team_of, champs, awards, ("Hart",))
    for p, ss in fseasons.items():
        h = sum(1 for y, _ in ss if y > LAST and wid.get(waw["HART"].get(y)) == p)
        c = sum(1 for y, _ in ss if y > LAST and r1.won_cup(late[("team", y)].get(p, ""), waw["CUP"].get(y + 1)))
        if h or c:
            ftit[p] = (ftit[p][0] + h + 0.5 * c, ftit[p][1]); fextra[p]["hart"] += h; fextra[p]["stanley_cups"] += c
    frows = rl.score(fseasons, ftit, names, extra=fextra)
    rl.write(frows, "results/nhl_forwards_v1.csv")
    print("forwards scored", len(frows)); rl.show(frows, 12)
    # --- defencemen
    dvals = {y: {p: v for p, v in d.items() if sk[(p, y)]["pos"].startswith("D")} for y, d in vals.items()}
    ds = rl.season_ds(dvals)
    tit, extra = titles(ds, team_of, champs, awards, ("Norris", "Hart"))
    rows = rl.score(ds, tit, names, extra=extra)
    rl.write(rows, "results/nhl_defence_v1.csv")
    print("defencemen scored", len(rows)); rl.show(rows, 12)
    # --- goalkeepers
    gvals, gteam = {}, {}
    for (p, y), e in go.items():
        if e["min"] >= 0.4 * sched[y] * 60:
            gvals.setdefault(y, {})[p] = e
            gteam[(p, y)] = e["tm"]
    gv = {}
    for y, d in gvals.items():
        use_sv = all(e["sa_ok"] and e["sa"] > 0 for e in d.values())
        gv[y] = {p: (1 - e["ga"] / e["sa"]) if use_sv else -60 * e["ga"] / e["min"] for p, e in d.items()}
    gs = rl.season_ds(gv)
    gs, gout = rl.window(gs, start=1982, end=LAST)             # RULES v1.34: save percentage for everyone
    rl.write_out(gout, names, "Ice hockey, goalkeepers", "career mostly before 1982-83 (save percentage not recorded for every goalkeeper)", "results/window_out_goalkeepers.csv")
    print("goalkeepers window 1982-83 to", LAST, ": kept", len(gs), "left out", len(gout))
    tit, extra = titles(gs, gteam, champs, awards, ("Vezina", "Hart"))
    rows = rl.score(gs, tit, names, extra=extra)
    rl.write(rows, "results/nhl_goalies_v1.csv")
    print("goalkeepers scored", len(rows), "save-percentage seasons from", min(y for y, d in gvals.items() if all(e["sa_ok"] and e["sa"] > 0 for e in d.values())))
    rl.show(rows, 12)


if __name__ == "__main__":
    main()
