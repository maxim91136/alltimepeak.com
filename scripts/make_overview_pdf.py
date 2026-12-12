"""All-Time Peak: one PDF with every computed list as a rank-range chart (private overview for Steve).
Usage: python3 scripts/make_overview_pdf.py  -> results/eraless_overview.pdf
Each page: top 12 of one list. Dot = rank, line = rank range (5-95 % of the bootstrap, or best-worst over
point schemes for the judgement list). Shade and label = tier. Nothing is computed here; it only draws the result files.
"""
import csv, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
TIER = {1: "#1757ac", 2: "#338ced", 3: "#84b9f3"}          # ordinal blue ramp (steps 600/400/250)
TOP = 12

LISTS = [
    ("Formel 1", "Fahrer 1950–2026 · Abstand zum Feld, Titel", "results/f1_v1_3.csv", "driver", "rank_p5", "rank_p95"),
    ("Basketball (NBA)", "Spieler 1976/77–2021/22 · RAPTOR (FiveThirtyEight), MVP und Titel", "results/nba_raptor_v2.csv", "player", "rank_p5", "rank_p95"),
    ("NFL-Quarterbacks", "1999–2024 · EPA, ANY/A, MVP, Super Bowl", "results/nfl_qb_v1.csv", "quarterback", "rank_p5", "rank_p95"),
    ("Fußball: Saisons", "Top-5-Ligen 1995-96 bis 2025-26 · nur Tore", "results/football_v3.csv", "player", "rank_p5", "rank_p95"),
    ("Fußball: Karriere", "36 Stürmer aller Epochen · Torjägertitel, Abstand, Tore pro Spiel", "results/football_career_v3.csv", "player", "rank_p5", "rank_p95"),
    ("Fußball: Urteil der Zeitgenossen", "Ballon d'Or, FIFA, The Best (Südamerika 1971–90) · Podiumspunkte", "results/football_judgement_v2.csv", "player", "rank_best", "rank_worst"),
    ("Tennis Männer", "1968–2025 · Elo, Grand Slams", "results/tennis_atp_v1.csv", "player", "rank_p5", "rank_p95"),
    ("Tennis Frauen", "1968–2025 · Elo, Grand Slams", "results/tennis_wta_v1.csv", "player", "rank_p5", "rank_p95"),
    ("Schach", "FIDE-Elo 1966–2025 · Weltmeisterjahre", "results/chess_v1.csv", "player", "rank_p5", "rank_p95"),
]


def nice(n):
    if "," in n:
        last, first = [x.strip() for x in n.split(",", 1)]
        first = re.sub(r"\s+[A-Z]\.$", "", first).replace("Robert James", "Bobby")
        return f"{first} {last}"
    return n.replace("Lebron", "LeBron")


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def page(pdf, title, sub, path, namecol, lo, hi):
    rs = rows(path)[:TOP]
    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=0.34, right=0.95, top=0.86, bottom=0.12)
    n = len(rs)
    xmax = max(int(r[hi]) for r in rs) + 2
    for i, r in enumerate(rs):
        y = n - 1 - i
        tier = int(r.get("tier") or 1) if r.get("tier") else None
        col = TIER.get(tier, TIER[3]) if tier else TIER[2]
        a, b, k = int(r[lo]), int(r[hi]), int(r["rank"])
        ax.plot([a, b], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
        ax.scatter([k], [y], s=90, color=col, edgecolor=SURFACE, linewidth=2, zorder=3)
        ax.text(b + 0.6, y, f"{a}–{b}" + (f"  · Stufe {tier}" if tier else ""), va="center", fontsize=9, color=INK2)
        ax.text(-0.02, y, f"{k}.  {nice(r[namecol])}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(0.5, xmax + 6)
    ax.set_ylim(-0.8, n - 0.2)
    ax.set_yticks([])
    ax.set_xlabel("Platz (links = besser) · Punkt = Platz, Linie = Spanne", color=INK2, fontsize=9)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    fig.text(0.06, 0.95, title, fontsize=20, color=INK, weight="bold")
    fig.text(0.06, 0.92, sub, fontsize=10, color=INK2)
    tiers = sorted({int(r["tier"]) for r in rs if r.get("tier")})
    if tiers:
        x = 0.06
        for t in tiers:
            fig.patches.append(plt.Rectangle((x, 0.885), 0.012, 0.008, transform=fig.transFigure, color=TIER.get(t, TIER[3])))
            fig.text(x + 0.018, 0.884, f"Stufe {t}", fontsize=9, color=INK2)
            x += 0.11
        fig.text(x + 0.01, 0.884, "Gleiche Stufe = nicht sicher trennbar", fontsize=9, color=INK2)
    fig.text(0.06, 0.05, f"All-Time Peak · privat · Stand 04.12.2026 · Quelle: {path}", fontsize=7, color=INK2)
    pdf.savefig(fig, facecolor=SURFACE)
    plt.close(fig)


def cover(pdf):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.06, 0.93, "All-Time Peak – Meister aller Klassen", fontsize=24, weight="bold", color=INK)
    fig.text(0.06, 0.9, "Wer stand am weitesten über dem eigenen Feld? Stand 04.12.2026, privat.", fontsize=11, color=INK2)
    y = 0.84
    fig.text(0.06, y, "Liste", fontsize=10, color=INK2, weight="bold"); fig.text(0.42, y, "Spitze (Platz 1 · 2 · 3)", fontsize=10, color=INK2, weight="bold")
    y -= 0.035
    for title, _, path, namecol, _lo, _hi in LISTS:
        rs = rows(path)[:3]
        fig.text(0.06, y, title, fontsize=11, color=INK)
        fig.text(0.40, y, " · ".join(nice(r[namecol]) for r in rs), fontsize=9.5, color=INK)
        y -= 0.033
    y -= 0.02
    notes = ["So liest man die Seiten: Punkt = Platz, Linie = Spanne, in der der Platz bei 1000 Neuziehungen",
             "der Daten lag. Überlappen sich Linien, ist die Reihenfolge nicht sicher.",
             "Nicht gerechnet: Eishockey, Leichtathletik, Handball, Cricket, Schwimmen, Baseball, Turnen, Radsport.",
             "Boxen mit Elo ist nur eine Variante (nur WM-Kämpfe in den Daten, nicht verlässlich).",
             "Fußball: drei Listen, bewusst nicht verrechnet. Kein Gesamtwert über alle Sportarten."]
    for t in notes:
        fig.text(0.06, y, t, fontsize=9, color=INK2); y -= 0.025
    pdf.savefig(fig); plt.close(fig)


if __name__ == "__main__":
    with PdfPages("results/eraless_overview.pdf") as pdf:
        cover(pdf)
        for spec in LISTS:
            page(pdf, *spec)
    print("ok")
