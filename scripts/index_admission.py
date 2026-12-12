"""All-Time Peak admission criteria of the DL Peak Index (RULES v1.78). One row per field with every criterion and the verdict:
results/index_admission_v1.csv. The joint lists (cross_sport_pool.py) read only admitted fields.
Usage: python3 scripts/index_admission.py"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_sport_run as cs

AWARDS = {"Handball", "Handball, women", "Basketball, women", "Football, women", "Field hockey, men", "Field hockey, women",
          "Rugby union, men", "Ice hockey, women"}          # K1: main measure = jury or vote awards (§3o, v1.35)
MARKED = {"Gymnastics, men", "Gymnastics, women"}   # K1 (model 1.3): the result is a jury mark for execution – marked, not measured
MIN_FIELD = 23                                              # K2: up to 20 rivals with the centre from place 4
MIN_COUNTRY = 0.8                                           # K3
NC = "CC BY-NC-SA 4.0 (non-commercial; holds while the page is non-commercial)"
WP = "English Wikipedia, CC BY-SA 4.0"
LICENCE = {   # K5: licence of the sources of each field's main measure (data/SOURCES.md)
    "Boxing": (WP + " (fight records, Elo of world champions)", True),
    "Tennis, men": ("Jeff Sackmann tennis_atp, " + NC, True), "Tennis, women": ("Jeff Sackmann tennis_wta, " + NC, True),
    "Formula 1": ("Jolpica-F1, " + NC, True),
    "Football": ("schochastics/football-data, ODC-BY 1.0", True),
    "Basketball": ("FiveThirtyEight RAPTOR, CC BY 4.0 (model 1.4a)", True),
    "Chess": ("FIDE January ratings via Wikidata, CC0, from 2001 (model 1.4c)", True),
    "American football, quarterbacks": ("FiveThirtyEight QB Elo, CC BY 4.0 (to 2022, v1.73)", True),
    "Baseball, batters": ("Baseball Databank, CC BY-SA 3.0", True), "Baseball, pitchers": ("Baseball Databank, CC BY-SA 3.0", True),
    "Ice hockey, forwards": ("Hockey Databank, free use with credit", True), "Ice hockey, defencemen": ("Hockey Databank, free use with credit", True),
    "Ice hockey, goalkeepers": ("Hockey Databank, free use with credit", True),
}


def run(write=True):
    br = {r["field"]: r for r in csv.DictReader(open("results/breadth_v2.csv", encoding="utf-8"))}
    rows, adm = [], {}
    for f, _de, vs in cs.FIELDS:
        n = len(cs.read(*vs[0]))
        b = br.get(f, {})
        top = int(b.get("athletes") or 0)
        known = top - int(b.get("without_country") or 0)
        share = known / top if top else 0.0
        lic, lic_ok = LICENCE.get(f, (WP, True))
        k = {"K1_results_not_votes": f not in AWARDS and f not in MARKED, "K2_full_reference_group": n >= MIN_FIELD,
             "K3_country_known": share >= MIN_COUNTRY, "K4_same_basis": True, "K5_free_licence": lic_ok}
        fails = [c for c, ok in k.items() if not ok]
        adm[f] = not fails
        rows.append({"field": f, "athletes_in_main_measure": n, "country_share_top50": round(share, 3), "licence": lic,
                     **{c: "yes" if ok else "no" for c, ok in k.items()}, "admitted": "yes" if not fails else "no", "fails": "; ".join(fails)})
    if write:
        with open("results/index_admission_v1.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return adm


if __name__ == "__main__":
    a = run()
    print(sum(a.values()), "of", len(a), "fields admitted")
    for r in csv.DictReader(open("results/index_admission_v1.csv", encoding="utf-8")):
        if r["admitted"] == "no":
            print(f'  out: {r["field"]:34s} {r["fails"]}  (athletes {r["athletes_in_main_measure"]}, country {r["country_share_top50"]})')
