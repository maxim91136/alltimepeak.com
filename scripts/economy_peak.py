"""AllTimePeak economy, rules E1.0 (RULES.md, section Economy): weight and prosperity of each country in the world economy,
smoothed over three years, peak year, today and peak status, in PPP (1990-) and current US$ (1960-).
Data: data/raw/worldbank (World Development Indicators, CC BY 4.0).
Writes results/economy_v1.csv (one row per country and view), results/economy_series_v1.csv (smoothed yearly values)
and results/economy_leader_v1.csv (the world's number one per year and view). Usage: python3 scripts/economy_peak.py"""
import csv, json, os

RAW = "data/raw/worldbank"
VIEWS = {"ppp": "NY.GDP.MKTP.PP.CD", "usd": "NY.GDP.MKTP.CD"}
POP = "SP.POP.TOTL"
MIN_WEIGHT = 1.0   # percent of the world, smoothed, in any year and either view (E1.0 point 5)
START = {"DEU": 1991}   # E1.1 point 1: no back-chained unified Germany before 1991


def load(ind):
    out = {}
    for r in json.load(open(os.path.join(RAW, ind + ".json"), encoding="utf-8"))[1]:
        if r["value"] is not None and r["countryiso3code"]:
            out.setdefault(r["countryiso3code"], {})[int(r["date"])] = float(r["value"])
    return out


def smooth(series):
    """Mean of the year and the two before; all three must exist (E1.0 point 3)."""
    return {y: (series[y] + series[y - 1] + series[y - 2]) / 3 for y in series if y - 1 in series and y - 2 in series}


def peak(series):
    """Highest value, earlier year on a tie (E1.0 point 4)."""
    y = min(series, key=lambda k: (-round(series[k], 12), k))
    return y, series[y]


def economies():
    meta = json.load(open(os.path.join(RAW, "countries.json"), encoding="utf-8"))[1]
    return {c["id"]: c["name"] for c in meta if c["region"]["value"] != "Aggregates"}


def compute():
    names = economies()
    pop = load(POP)
    res, series, leaders = [], [], []
    shares, raw = {}, {}
    first_of = {v: min(load(i)['WLD']) for v, i in VIEWS.items()}
    for view, ind in VIEWS.items():
        gdp = load(ind)
        world, wpop = gdp["WLD"], pop["WLD"]
        last = max(world)
        for c in names:
            if c not in gdp:
                continue
            w = {y: 100 * v / world[y] for y, v in gdp[c].items() if y in world and y >= START.get(c, 0)}
            p = {y: (v / pop[c][y]) / (world[y] / wpop[y]) for y, v in gdp[c].items() if y in world and y >= START.get(c, 0) and pop.get(c, {}).get(y) and wpop.get(y)}
            shares[(view, c)] = (smooth(w), smooth(p), last)
            raw[(view, c)] = w
    keep = {c for (view, c), (w, _, _) in shares.items() if w and max(w.values()) >= MIN_WEIGHT}
    for (view, c), (w, p, last) in sorted(shares.items()):
        if c not in keep or not w:
            continue
        py, pv = peak(w)
        qy, qv = peak(p) if p else (None, None)
        row = {"view": view, "iso3": c, "country": names[c], "first": min(w), "last": max(w),
               "weight_peak_year": py, "weight_peak": round(pv, 4), "weight_today": round(w.get(last, float("nan")), 4),
               "weight_status": round(100 * w[last] / pv, 1) if last in w else "",
               "weight_peak_at_start": "yes" if py == min(w) else "",
               "prosperity_peak_year": qy if qy is not None else "", "prosperity_peak": round(qv, 4) if qv is not None else "",
               "prosperity_today": round(p[last], 4) if last in p else "", "prosperity_status": round(100 * p[last] / qv, 1) if qv and last in p else "",
               "prosperity_peak_at_start": "yes" if p and qy == min(p) else ""}
        row["series_from"] = min(raw[(view, c)])
        row["late_start"] = "yes" if min(raw[(view, c)]) > first_of[view] else ""
        row["today_window"] = f"{max(w) - 2}-{max(w)}"
        if last not in w:   # E1.1 point 6: last complete window instead
            row["weight_today"] = round(w[max(w)], 4); row["weight_status"] = round(100 * w[max(w)] / pv, 1)
        res.append(row)
        for y in sorted(w):
            series.append({"view": view, "iso3": c, "year": y, "weight": round(w[y], 5), "prosperity": round(p[y], 5) if y in p else ""})
    for view in VIEWS:
        ys = sorted({y for (v, c), w in raw.items() if v == view and c in keep for y in w})
        for y in ys:
            top = sorted(((raw[(view, c)][y], c) for c in keep if (view, c) in raw and y in raw[(view, c)]), reverse=True)
            if len(top) >= 2:
                leaders.append({"view": view, "year": y, "first": top[0][1], "first_weight": round(top[0][0], 4),
                                "second": top[1][1], "second_weight": round(top[1][0], 4), "lead": round(top[0][0] - top[1][0], 4)})
    compute.raw = raw
    return res, series, leaders


def write(rows, fn):
    with open(fn, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def main():
    res, series, leaders = compute()
    write(res, "results/economy_v1.csv"); write(series, "results/economy_series_v1.csv"); write(leaders, "results/economy_leader_v1.csv")
    rawrows = [{"view": v, "iso3": c, "year": y, "weight": round(x, 5)} for (v, c), w in sorted(compute.raw.items()) if c in {r["iso3"] for r in res} for y, x in sorted(w.items())]
    write(rawrows, "results/economy_yearly_v1.csv")   # E1.2: unsmoothed yearly weight for the race chart
    for view in VIEWS:
        rs = sorted((r for r in res if r["view"] == view), key=lambda r: -r["weight_today"])
        print(f"== {view}: {len(rs)} countries")
        for r in rs[:15]:
            print(f'{r["country"][:22]:22s} peak {r["weight_peak_year"]} {r["weight_peak"]:6.2f}  today {r["weight_today"]:6.2f}  status {r["weight_status"]:5}  '
                  f'prosp peak {r["prosperity_peak_year"]} today {r["prosperity_today"]} status {r["prosperity_status"]}')


if __name__ == "__main__":
    main()
