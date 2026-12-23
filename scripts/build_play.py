"""AllTimePeak play pages (preview): writes site/play-data.js for /duel/ and /time-travel/ from the site's own data files.
Nothing is estimated or added: values and orders are those of the sport, economy, history, books, video-games and questions pages.
Duel pool: the first three of every sport field with a lead (x > 0). Time travel: every athlete card with years, plus who led
economy, history, books, video games and question words in that year. The pages themselves come from video-games/index.html
(same head, navigation and footer), only <main> is rendered by play.js.
Usage: python3 scripts/build_play.py"""
import json, re, os

SITE = "site"


def consts(path, *names):
    s = open(os.path.join(SITE, path), encoding="utf-8").read()
    out = {}
    for n in names:
        m = re.search(r"(?:^|[\s,;])" + n + r"\s*=\s*", s)
        out[n], _ = json.JSONDecoder().raw_decode(s, m.end())
    return out


def years(yr):
    """Season strings to years: '1974–75–1988–89' -> (1974, 1989), '1979–1998' -> (1979, 1998); none -> None."""
    m = re.findall(r"\d{4}", str(yr or ""))
    if not m:
        return None
    a, b = int(m[0]), int(m[-1])
    if re.search(m[-1] + r"–\d{2}$", str(yr)):
        b += 1
    return (a, b) if b >= a else None


def r2(x):
    return round(x, 2)


def build():
    D = consts("data.js", "CARDS", "DATA")
    cards, data = D["CARDS"], D["DATA"]
    duel, time = [], []
    for d in data:
        for f in d["fields"]:
            if f.get("st") == "ok" and f.get("top"):
                for i, (n, x, *_) in enumerate(f["top"][:3]):
                    if x > 0:
                        duel.append([n, d["g"], d["gd"], f["p"], f.get("pd") or f["p"], r2(x), i + 1])
    by = {d["g"]: d for d in data}
    for n, c in cards.items():
        j, d = years(c.get("yr")), by.get(c.get("s"))
        f = d and next((x for x in d["fields"] if x["f"] == c.get("f")), None)
        if j and f and (c.get("x") or 0) > 0:
            time.append([n, d["g"], d["gd"], f["p"], f.get("pd") or f["p"], r2(c["x"]), c.get("rk"), j[0], j[1]])

    E = consts("economy/eco-data.js", "ECO")["ECO"]
    eco = {}
    for m in ("ppp", "usd"):
        runs = []
        for j, iso, _v in E["l"][m]:
            if runs and runs[-1][0] == iso and runs[-1][2] == j - 1:
                runs[-1][2] = j
            else:
                runs.append([iso, j, j])
        eco[m] = [[E["n"][iso][0], E["n"][iso][1], a, b] for iso, a, b in runs]

    H = consts("history/hist-data.js", "HIST")["HIST"]
    hist = {}
    for f in ("physics", "mathematics", "painting"):
        hist[f] = [[c[0], c[6][0][0], c[6][0][1]] for c in H[f]["c"] if c[6]]
    hist["breadth"] = [[c[0], c[4][0][0], c[4][0][1]] for c in H["breadth"]["c"] if c[4]]

    def works(path):
        Q = consts(path, "Q")["Q"]
        out = []
        for k, (a, b) in Q["e"].items():
            s = Q["ep"][k]["single"]
            if s:
                out.append([a, b, s[0][1], s[0][2], s[0][3]])   # epoch from, to, de, en, year of the work
        return out

    games = "video-games/g-data.js" if os.path.exists(os.path.join(SITE, "video-games/g-data.js")) else "games/g-data.js"
    Q = consts("questions/q-data.js", "Q")["Q"]
    quest = {l: [[Q["e"][e][0], Q["e"][e][1], x[0][0]] for e, x in Q["b"][l].items() if x] for l in ("de", "en")}
    return {"duel": duel, "time": time, "x": {"eco": eco, "hist": hist, "books": works("books/b-data.js"),
                                             "games": works(games), "quest": quest}}


CSS = """<style>/*atp:play*/.pl-hero{padding-top:28px;text-align:center}.pl-hero h1{margin:6px 0 10px}.pl-hero .sub{max-width:56ch;margin:0 auto}
.pl{max-width:760px;margin:0 auto}.pl .kick{text-align:center}.pl-card{background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin:14px 0}
.pl-mid{text-align:center}.pl-mid p{margin:6px 0;color:var(--mute)}.pl-big{display:block;font:800 clamp(56px,12vw,96px)/1 var(--disp);color:var(--gold);text-align:center}
.pl-vs{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:stretch}.pl-vs>span{align-self:center;font:800 22px/1 var(--disp);color:var(--gold)}
.pl-duel{display:flex;flex-direction:column;gap:4px;align-items:center;justify-content:center;text-align:center;min-height:200px;padding:18px 12px;border-radius:20px;border:1px solid var(--line);background:var(--surf);color:var(--ink);font:inherit;cursor:pointer;transition:transform .15s,border-color .15s}
.pl-duel:hover:not(:disabled){border-color:var(--gold);transform:translateY(-2px)}.pl-duel b{font:800 clamp(24px,4.4vw,34px)/1.05 var(--disp)}.pl-duel small{color:var(--mute);font-size:13px;letter-spacing:.04em}
.pl-duel strong{font:800 34px/1 var(--disp);color:var(--gold);margin-top:8px}.pl-duel.win{border:2px solid var(--gold)}.pl-duel.out{opacity:.55}.pl-duel:disabled{cursor:default}
.pl-btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 26px;margin:8px auto 0;border-radius:999px;border:1px solid var(--gold);background:transparent;color:var(--gold);font:700 16px/1 var(--sans);cursor:pointer;text-decoration:none}
.pl-btn.on{background:var(--goldf);border-color:var(--goldf);color:#141c33}.pl-foot{text-align:center;padding:26px 0 0}.pl-foot .lead{font-size:14px}.pl-links a{color:inherit}.gold{color:var(--gold)}
.pl-year{text-align:center;margin:4px 0 18px}.pl-year input{width:100%;margin:10px 0 4px;accent-color:var(--gold);height:32px}.pl-scale{display:flex;justify-content:space-between;color:var(--mute);font-size:13px}
.pl-list{display:grid;gap:8px}.pl-row{display:flex;align-items:center;gap:14px;padding:12px 16px;border-radius:14px;background:var(--surf);border:1px solid var(--line);color:inherit;text-decoration:none}
.pl-row:hover{border-color:var(--gold)}.pl-nr{font:800 22px/1 var(--disp);color:var(--mute);min-width:22px;text-align:center}.pl-nr.gold{color:var(--gold)}
.pl-m{flex:1;display:flex;flex-direction:column}.pl-m b{font:800 20px/1.1 var(--disp)}.pl-m small{color:var(--mute);font-size:13px}.pl-row em{font:800 22px/1 var(--disp);color:var(--gold);font-style:normal}
.pl-h{font:800 26px/1 var(--disp);text-align:center;margin:30px 0 4px}.pl-kv div{display:flex;justify-content:space-between;gap:14px;padding:10px 0;border-bottom:1px solid var(--line)}.pl-kv div:last-child{border:0}
.pl-kv span{color:var(--mute);font-size:14px}.pl-kv b{font:800 19px/1.15 var(--disp);text-align:right}
.pl-dots{display:flex;gap:6px;justify-content:center;margin:0 0 16px}.pl-dots i,.pl-res>i{width:18px;height:18px;border-radius:5px;border:1.5px solid var(--line);box-sizing:border-box;flex:none}.pl-dots .now{border-color:var(--gold)}
.pl-dots .ok,.pl-res>.ok{background:var(--goldf);border-color:var(--goldf)}.pl-dots .no,.pl-res>.no{background:var(--mute);opacity:.45}.pl-say{margin:8px 0 0;color:var(--gold)}.pl-hero{padding-bottom:0}#plMain{padding-top:12px;scroll-margin-top:112px}#plMain .pl-h{margin-bottom:14px}
.pl-res{display:grid;grid-template-columns:18px 1fr 1fr;gap:28px;align-items:center;padding:10px 16px;border-radius:14px;background:var(--surf);border:1px solid var(--line)}
.pl-res a{display:flex;justify-content:space-between;align-items:baseline;gap:8px;color:var(--mute);text-decoration:none}.pl-res a b{font:700 17px/1.15 var(--disp)}.pl-res a em{font:700 15px/1 var(--disp);font-style:normal}.pl-res a.w{color:var(--ink)}.pl-res a.w em{color:var(--gold)}
.pl-range{display:block;width:calc(100% - 16px);height:auto;margin:10px auto 0;cursor:pointer;touch-action:pan-y;overflow:visible}.pl-range path{fill:var(--mute);fill-opacity:.05;stroke:var(--mute);stroke-opacity:.28;stroke-width:.8}
.pl-range #plOn path{fill:var(--goldf);fill-opacity:.2;stroke:var(--goldf);stroke-opacity:.9;stroke-width:1.2}.pl-range #plOn .top{fill-opacity:.75}.pl-range line{stroke:var(--gold);stroke-width:1.5;stroke-dasharray:3 4}
.pl-range text{font:700 19px var(--disp);fill:var(--gold);paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}.pl-range .ax{font:600 12px var(--sans);fill:var(--mute)}
.pl-ctl{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;align-items:center;margin:8px 0 0}.pl-ctl .pl-btn{margin:0;padding:0 20px}.pl-ctl label{color:var(--mute);font-size:15px}.pl-year .pl-ctl input{width:96px;height:48px;margin:0 0 0 6px;border-radius:999px;border:1px solid var(--line);background:var(--surf);color:var(--ink);font:700 17px var(--sans);text-align:center}
@media (max-width:820px){#plMain{scroll-margin-top:64px}}@media (max-width:520px){.pl-res{padding:10px 12px;gap:10px}.pl-res a{flex-direction:column;gap:2px}.pl-vs{grid-template-columns:1fr;gap:8px}.pl-vs>span{justify-self:center}.pl-duel{min-height:140px}}</style>"""

PAGES = {
    "duel": ("duel", "AllTimePeak.com – Duell: Wer lag weiter vorn?", "Duell", "Duel",
             "Zwei Sportgrößen aus verschiedenen Sportarten: Wer hat sich weiter vom Rest seiner Disziplin abgesetzt? Zehn Runden, aus offenen Daten."),
    "time-travel": ("time", "AllTimePeak.com – Zeitreise: Wer stand ganz oben?", "Zeitreise", "Time travel",
                    "Ein Jahr wählen, 1800 bis 2026: Wer lag im Sport, in der Wirtschaft, in Büchern und Videospielen vorn? Aus offenen Daten."),
}


def page(folder, kind, title, de, en, desc, v):
    s = open(os.path.join(SITE, "video-games/index.html"), encoding="utf-8").read()
    s = re.sub(r"<title>.*?</title>", "<title>" + title + "</title>", s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, s, count=1)
    s = s.replace("https://alltimepeak.com/video-games/", "https://alltimepeak.com/" + folder + "/")
    s = re.sub(r'("@type": "WebPage", "name": ")[^"]*', lambda m: m.group(1) + "AllTimePeak.com – " + de, s, count=1)
    s = re.sub(r'("inLanguage": \["de", "en"\], "description": ")[^"]*', lambda m: m.group(1) + desc, s, count=1)
    s = s.replace(' aria-current="page"', "")
    s = re.sub(r'<span class="atp-nh">.*?</span></span>', '<span class="atp-nh"><span class="atpl" lang="de">' + de +
               '</span><span class="atpl" lang="en">' + en + "</span></span>", s, count=1)
    s = s.replace("<body>", '<body data-page="' + kind + '">', 1)
    end = "<!--atp:head-->" if "<!--atp:head-->" in s else "</head>"   # same place whether launch_extras.py has run or not
    s = s.replace(end, CSS + end, 1)
    s = re.sub(r'<script src="/video-games/g-data\.js[^"]*"></script><script src="/video-games/g\.js[^"]*"></script>',
               '<script src="/play-data.js?v=' + v + '"></script><script src="/play.js?v=' + v + '"></script>', s)
    assert "/play.js" in s and "g.js" not in s.split("</footer>")[1]
    os.makedirs(os.path.join(SITE, folder), exist_ok=True)
    open(os.path.join(SITE, folder, "index.html"), "w", encoding="utf-8").write(s)


def main():
    P = build()
    with open(os.path.join(SITE, "play-data.js"), "w", encoding="utf-8") as f:
        f.write("/* AllTimePeak play data, written by scripts/build_play.py from the site's own data files. */\nconst PLAY=")
        json.dump(P, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    import hashlib
    v = hashlib.sha1((json.dumps(P) + open(os.path.join(SITE, "play.js"), encoding="utf-8").read()).encode(), usedforsecurity=False).hexdigest()[:10]
    for folder, (kind, title, de, en, desc) in PAGES.items():
        page(folder, kind, title, de, en, desc, v)
    print("play-data.js:", len(P["duel"]), "duel entries,", len(P["time"]), "cards with years")


if __name__ == "__main__":
    main()
