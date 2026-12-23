"""All-Time Peak: rebuild every list, the dominance list, the cards and the page from data/raw in one command (PLAN 2.1).

Usage:
  python3 scripts/rebuild_all.py            check the raw data against data/raw/CHECKSUMS.sha256, rebuild, check frozen results
  python3 scripts/rebuild_all.py --record   write the check sums anew (only after a deliberate change of raw data)

Every step runs with PYTHONHASHSEED=0, so set and dict order (and with it the bootstrap draws) are the same on every run.
Results whose raw input is not in this repository (FROZEN) are not rebuilt; their check sums are verified instead.
"""
import hashlib, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_SUMS = "data/raw/CHECKSUMS.sha256"
FROZEN_SUMS = "results/FROZEN.sha256"

STEPS = [
    "nhl_run.py", "nhl_run2.py",
    "football_run5.py", "football_run6.py", "football_run7.py", "football_career_run.py v3", "football_judgement_run.py v2", "football_full.py",
    "open_runs.py olympics", "open_runs.py championships",
    "handball_run.py", "mma_titles.py", "mma_check.py", "titles_more.py", "women_more.py", "honours_run.py", "chess_run.py v4", "nba_raptor_run.py", "cricket_era.py", "cricket_run.py", "baseball_run.py", "wrestling_run.py", "judo_run.py", "weightlifting_run.py", "ski_cycling_run.py",
    "boxing_wiki_build.py", "boxing_wiki_elo_run.py", "boxing_wiki_elo_run.py close",   # RULES v1.80: boxing from Wikipedia only (the open-boxing hybrid is no longer built)
    "cross_sport_run.py", "cross_sport_run.py --rest", "cross_sport_depth.py", "legends.py", "honours_test.py", "field_measures.py", "dominance_a.py", "breadth_run.py", "breadth_b2.py", "aura_run.py", "legacy_run.py", "cross_sport_pool.py", "field_ranking.py", "dominance_cards.py", "build_site.py", "og_images.py", "economy_peak.py", "build_economy.py", "history_coins.py", "build_history.py", "build_questions.py", "build_books.py", "build_games.py", "build_hub.py", "build_play.py", "legal_pages.py", "launch_extras.py", "sport_pages.py --og", "build_status.py", "plausibility.py",
]

# Inputs of the dominance list made from raw data outside this repository (earlier sessions, or files whose licence does not allow
# a copy here, such as the nfeloqb table behind nfl_qb_v3): verified, not rebuilt.
FROZEN = [
    "results/tennis_atp_v1.csv", "results/tennis_atp_v2.csv", "results/tennis_wta_v1.csv", "results/tennis_wta_v2.csv",
    "results/football_v4.csv", "results/nfl_qb_v2.csv", "results/nfl_qb_v3.csv", "results/f1_v1_3.csv",
]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def raw_files():
    out = []
    for d, _, fs in os.walk("data/raw"):
        for f in fs:
            p = os.path.join(d, f)
            if p != RAW_SUMS:
                out.append(p)
    return sorted(out)


def write_sums(path, files):
    with open(path, "w") as f:
        for p in files:
            f.write(f"{sha(p)}  {p}\n")


def check_sums(path):
    bad = []
    want = {}
    for line in open(path):
        h, p = line.rstrip("\n").split("  ", 1)
        want[p] = h
        if not os.path.exists(p):
            bad.append(f"missing {p}")
        elif sha(p) != h:
            bad.append(f"changed {p}")
    return want, bad


def main():
    os.chdir(ROOT)
    if "--record" in sys.argv:
        write_sums(RAW_SUMS, raw_files())
        write_sums(FROZEN_SUMS, FROZEN)
        print("check sums written:", RAW_SUMS, FROZEN_SUMS)
        return
    want, bad = check_sums(RAW_SUMS)
    new = [p for p in raw_files() if p not in want]
    if bad or new:
        sys.exit("raw data differ from " + RAW_SUMS + ":\n  " + "\n  ".join(bad + [f"new {p}" for p in new])
                 + "\nRecord them only after a deliberate change: python3 scripts/rebuild_all.py --record")
    _, bad = check_sums(FROZEN_SUMS)
    if bad:
        sys.exit("frozen results differ from " + FROZEN_SUMS + ":\n  " + "\n  ".join(bad))
    env = dict(os.environ, PYTHONHASHSEED="0")
    for step in STEPS:
        t = time.time()
        r = subprocess.run([sys.executable] + ("scripts/" + step).split(), env=env, capture_output=True, text=True)
        print(f"{step:32s} {'ok' if r.returncode == 0 else 'FAILED'} {time.time() - t:5.0f} s")
        if r.returncode:
            sys.exit(r.stdout[-2000:] + r.stderr[-2000:])
    print("rebuilt; compare with: git status --short results site")


if __name__ == "__main__":
    main()
