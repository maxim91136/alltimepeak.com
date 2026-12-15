"""Historical figures (RULES H1.0-H1.5): the result files keep the rules, and /history/ shows exactly what they hold."""
import csv, json, os, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def rows(f):
    return list(csv.DictReader(open(os.path.join(ROOT, "results", f"hist_{f}_v1.csv"), encoding="utf-8")))


def rd(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


class NoDoubleCount(unittest.TestCase):
    def test_peak_not_in_breadth(self):
        # H1.8 point 2: the item counted as peak is left out of the breadth pillars
        import hist_score as hs
        from hist_idea import ideas
        for f in ("physics", "mathematics", "painting"):
            pop = [p for p in hs.load(f + "_pop") if hs.dates_ok(p["by"], p["dy"])][:3000]
            best = ideas(f)
            ids = [p["id"] for p in pop if p["id"] in best][:300]
            sub = [p for p in pop if p["id"] in ids]
            _, full = hs.pillars(f, sub)
            _, cut = hs.pillars(f, sub, {i: best[i][1] for i in ids})
            for i in ids:
                self.assertLessEqual(full[i][0] - cut[i][0], 1, (f, i))
                self.assertGreaterEqual(full[i][0] - cut[i][0], 0, (f, i))
        # the corrections are applied: Hooke does not get Newton's law of gravitation
        self.assertNotEqual(ideas("physics").get("Q46830", (0, ""))[1], "Q134465")


class Results(unittest.TestCase):
    def test_dates_and_traces(self):
        from hist_score import dates_ok, share_behind
        for f, a, b in (("physics", "concepts", "students"), ("mathematics", "concepts", "students"), ("painting", "paintings", "museums")):
            R = rows(f)
            for r in R:
                self.assertTrue(dates_ok(int(r["born"]), int(r["died"])), (f, r["name"]))   # H1.3 point 1
                self.assertLessEqual(int(r["died"]), 2000)
                if r["rank_in_century"]:   # H1.3 point 2: ranked only with a trace, window of at least 30
                    self.assertGreater(int(r[a]) + int(r[b]) + int(r["idea"]), 0, (f, r["name"]))   # H1.8 point 5
                    # H1.8 point 3: half breadth (two pillars), half peak
                    want = (float(r["pct_" + a]) + float(r["pct_" + b])) / 4 + float(r["pct_idea"]) / 2
                    self.assertAlmostEqual(float(r["score"]), want, delta=0.02)
                    self.assertGreaterEqual(int(r["window_n"]), 30)
            self.assertFalse(any(int(r["century"]) >= 2000 for r in R), f)
        # share_behind: equal values count half
        self.assertEqual(share_behind(1, [0, 1, 1, 2]), 100 * (1 + 0.5) / 3)

    def test_century_of_main_work(self):
        # H1.9: century of the main work (biggest idea, earliest recorded year), else birth + 40 at most death
        dates = json.loads(rd("data", "raw", "hist", "idea_dates.json"))["dates"]
        for f in ("physics", "mathematics", "painting", "breadth"):
            for r in rows(f):
                b, d, y = int(r["born"]), int(r["died"]), int(r["year"])
                self.assertEqual(int(r["century"]), (min(y, 1999) // 100) * 100, (f, r["name"]))
                if r["year_basis"] == "prime":
                    self.assertEqual(y, min(b + 40, d), (f, r["name"]))
                else:
                    self.assertTrue(b + 10 <= y <= d, (f, r["name"]))
        P = {r["id"]: r for r in rows("physics")}
        self.assertEqual((P["Q937"]["century"], P["Q937"]["year"], P["Q937"]["year_basis"]), ("1900", "1916", "P571"))  # Einstein
        self.assertEqual(P["Q9021"]["century"], "1900")   # Planck, quantum 1900/1901
        M = {r["id"]: r for r in rows("mathematics")}
        self.assertEqual((M["Q7091"]["year"], M["Q7091"]["year_basis"]), ("1832", "prime"))   # Galois died at 20
        # the score is untouched by the grouping: same share of contemporaries by birth
        self.assertEqual(P["Q937"]["score"], "98.82")

    def test_physics_entrants(self):
        # H1.6: Newton has no occupation physicist in Wikidata but enters physics through his named laws
        R = {r["id"]: r for r in rows("physics")}
        self.assertIn("Q935", R)
        self.assertEqual(int(R["Q935"]["concepts"]), 13)
        self.assertEqual(R["Q935"]["century"], "1600")

    def test_breadth_rule(self):
        pil = {"music": "arts", "theatre_film": "arts", "visual_arts": "arts", "literature": "arts", "mathematics": "science",
               "physics_astronomy": "science", "chemistry": "science", "biology": "science", "medicine": "science",
               "earth_geography": "science", "architecture": "tech", "engineering": "tech", "statecraft_military": "mind",
               "history_languages": "mind", "law_economy_society": "mind", "philosophy_theology": "mind"}
        for r in rows("breadth"):
            fl = [x.split(":")[0] for x in r["field_list"].split()]
            self.assertEqual(len(fl), int(r["fields"]))
            self.assertGreaterEqual(len(fl), 3)
            self.assertGreaterEqual(len({pil[x] for x in fl}), 2, r["name"])
            self.assertNotEqual(r["name"], r["id"])

    def test_museums_one_source_each(self):
        own = json.load(open(os.path.join(ROOT, "data", "raw", "hist", "painting_museum_own.json")))
        self.assertEqual({r["m"] for r in own}, {"Q160236", "Q214867"})
        self.assertTrue(all(r["w"].startswith(("met:", "nga:")) for r in own))


class Page(unittest.TestCase):
    def setUp(self):
        if not os.path.exists(os.path.join(ROOT, "site", "history", "hist-data.js")):
            self.skipTest("site not built")
        L = rd("site", "history", "hist-data.js").splitlines()
        self.H = json.loads(L[0][len("const HIST="):].rstrip(";"))
        self.W = json.loads(L[1][len("const WORKS="):].rstrip(";"))

    def test_page_matches_results(self):
        for f in ("physics", "mathematics", "painting"):
            R = [r for r in rows(f) if r["rank_in_century"]]
            self.assertEqual(self.H[f]["ranked"], len(R))
            for c, n, _w, ct, _nr, _early, top in self.H[f]["c"]:
                firsts = [r["id"] for r in R if int(r["century"]) == c and r["rank_in_century"] == "1"]
                if not top:
                    self.assertEqual(firsts, [], (f, c)); continue
                # H1.10: exactly one first place, taken from the level-first group
                self.assertEqual([p[-1] for p in top if p[7] == 1][:1], [top[0][-1]], (f, c))
                self.assertIn(top[0][-1], firsts, (f, c))
                self.assertEqual([p[7] for p in top], list(range(1, len(top) + 1)), (f, c))
                self.assertEqual(sum(ct.values()), n)
        self.assertEqual(self.H["breadth"]["n"], len(rows("breadth")))
        # H1.4: the pillar lists use the same shares; Einstein is level first by concepts in his century
        pc = self.H["physics"]["pil"]["1900"][0]   # H1.9: Einstein's main work is of 1916
        self.assertEqual([p[-1] for p in pc[:2]], ["Q9021", "Q937"])   # H1.10: strict share order, Planck 100.0 before Einstein 99.99
        for f in ("physics", "mathematics", "painting"):
            for c, (A, B, *I) in self.H[f]["pil"].items():
                I = I[0] if I else []   # centuries without a ranked idea have no third list
                self.assertTrue(all(p[4] > 0 for p in A) and all(p[5] > 0 for p in B), (f, c))
                self.assertTrue(len(I) <= 10 and all(p[4] > 0 for p in I), (f, c))   # H1.7: only counted ideas
        # H1.7: Newton (H1.6 entrant) leads physics of his century by his biggest idea; no software by name
        I17 = [p for p in self.H["physics"]["pil"]["1600"][2] if p[8] == 1]
        self.assertIn("Q935", [p[-1] for p in I17])
        self.assertNotIn("Leonardo AI", [p[5] for c in self.H["mathematics"]["pil"].values() for p in (c[2] if len(c) > 2 else [])])

    def test_notable_works(self):
        # H1.5: display only, at most 3, only for people shown, only from the fetched Wikidata file
        for f in ("hist_score.py", "hist_breadth.py"):
            self.assertNotIn("notable_works", rd("scripts", f))
        raw = {**json.loads(rd("data", "raw", "hist", "notable_works_more.json"))["works"],
               **json.loads(rd("data", "raw", "hist", "notable_works.json"))["works"]}
        import build_history as bh
        shown = bh.shown_ids(bh.data())   # every list in full, after "show all"
        self.assertTrue(set(self.W) <= shown)
        for pid, W in self.W.items():
            self.assertTrue(1 <= len(W) <= 3, pid)
            titles = {t for w in raw[pid] for t in w[1:4] if t}
            for en, de in W:
                self.assertIn(en, titles); self.assertIn(de, titles)
        self.assertEqual(self.W["Q207544"][0], ["The Wonderful Wizard of Oz", "Der Zauberer von Oz"])
        self.assertEqual(self.W["Q762"][0], ["Mona Lisa", "Mona Lisa"])
        self.assertNotIn("Q57103", self.W)     # only a "list of things named after" entry
        self.assertTrue(all(not t.lower().startswith("list of things named after") for W in self.W.values() for w in W for t in w))

    def test_show_more(self):
        # Steve 12.12.: 10 per list first, the rest on "show more"/"show all" from hist-all-<field>.js, nothing lost
        import build_history as bh
        D = bh.data()
        for f in ("physics", "mathematics", "painting"):
            js = rd("site", "history", f"hist-all-{f}.js").splitlines()[0]
            self.assertTrue(js.startswith(f"(window.HX=window.HX||{{}}).{f}="))
            X = json.loads(js[js.index("=", 20) + 1:].rstrip().rstrip(";"))
            self.assertEqual(sum(len(x["L"]) for x in X.values()), self.H[f]["ranked"])
            for row in self.H[f]["c"]:
                c, nr, top = row[0], row[4], row[6]
                self.assertLessEqual(len(top), bh.SHOW)
                self.assertEqual(len(X[str(c)]["L"]), nr)
                full = [X[str(c)]["P"][i][-1] for i, _v, _r in X[str(c)]["L"]]
                self.assertEqual(full[:len(top)], [p[-1] for p in top], (f, c))
                ranks = [r for _i, _v, r in X[str(c)]["L"]]
                self.assertEqual(ranks, sorted(ranks), (f, c))
            for c, n in self.H[f]["pn"].items():
                full = D[f]["pil"][c]
                self.assertEqual(n, [len(x) for x in full], (f, c))
        js = rd("site", "history", "hist.js")
        for must in ("Alle {n} zeigen", "Show all {n}", "Weniger zeigen", "Show fewer"):
            self.assertIn(must, js)
        # Steve 12.12.: every century folded at first, in all four views and the universal minds
        self.assertNotIn("' open'", js)
        # unranked blocks name the reason: no trace, under 30 people to compare with, or none of the ranked has this pillar
        for must in ("Niemand mit gezählter Spur.", "jeweils unter 30 Vergleichspersonen", "Gewertet sind hier nur Personen ohne {p}.",
                     "Nobody with a counted trace.", "in Wikidata ohne deutschen oder englischen Namen"):
            self.assertIn(must, js)
        self.assertEqual(js.count('<details class="cc">'), 3)

    def test_rules_of_the_page(self):
        page, js = rd("site", "history", "index.html"), rd("site", "history", "hist.js")
        self.assertNotIn('noindex', page)   # public since Steve's start of 11.12.2026
        self.assertNotRegex(page, r"<script>(?!\s*$)")   # no inline script
        self.assertIn("A Dreier Labs™ project", page)
        for word in ("GOAT", "greatest of all time", "größte aller Zeiten", "größter aller Zeiten"):
            self.assertNotIn(word, js + page)
        for must in ("Wikidata (CC0)", "Wikidata P800", "RULES H1.5", "Metropolitan Museum of Art", "National Gallery of Art", "Ein Ergebnis ist ein Modell"):
            self.assertIn(must, js)


if __name__ == "__main__":
    unittest.main()
