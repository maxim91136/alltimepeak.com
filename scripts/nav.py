"""AllTimePeak.com area navigation (Steve 2026-12-15): six areas no longer fit the bar, so they stand in three groups of two.

  Menschen / People : Sport, Geschichte (History)
  Werke / Works     : Bücher (Books), Videospiele (Video games)
  Welt / World      : Wirtschaft (Economy), Fragen (Questions)

Wide screens (>= 1100 px) show the groups in the bar: a small gold group name above its two areas.
Narrower screens show one button with the current area ("Bereiche" on the start page); it opens a panel with
all six areas as tiles, each with its question. Spacing follows the Fibonacci steps 5, 8, 13, 21, 34 (golden ratio).
Both languages are in the markup; the page's <html lang> picks one (CSS in launch_extras). nav.js only opens and closes.
The ids aSport … aGm stay on the inline labels because every page script writes the area names into them.
Used by launch_extras.py, which runs after all page builds and replaces each page's <nav class="area"> with this."""
import html

GROUPS = [
    ("Menschen", "People", [
        ("/sport/", "aSport", "Sport", "Sport", "Wer lag am weitesten vorn?", "Who was furthest ahead?", "sport"),
        ("/history/", "aHist", "Geschichte", "History", "Wer war seiner Zeit voraus?", "Who was ahead of their time?", "hist"),
    ]),
    ("Werke", "Works", [
        ("/books/", "aBk", "Bücher", "Books", "Welches Buch stand vorn?", "Which book stood ahead?", "book"),
        ("/video-games/", "aGm", "Videospiele", "Video games", "Welches Videospiel stand vorn?", "Which video game stood ahead?", "game"),
    ]),
    ("Welt", "World", [
        ("/economy/", "aEco", "Wirtschaft", "Economy", "Welches Land stand am höchsten?", "Which country stood highest?", "eco"),
        ("/questions/", "aQ", "Fragen", "Questions", "Welche Frage stand vorn?", "Which question stood ahead?", "q"),
    ]),
]
AREAS = [a for _, _, g in GROUPS for a in g]

# small line icons, 24 x 24, drawn in currentColor (gold in the panel); own drawings, no third-party symbols
_S = 'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
    "sport": f'<circle cx="12" cy="14.5" r="5.5" {_S}/><path d="M8.5 3.5 12 9l3.5-5.5" {_S}/><path d="m12 11.8.9 1.8 2 .3-1.45 1.4.35 2-1.8-.95-1.8.95.35-2-1.45-1.4 2-.3z" fill="currentColor"/>',
    "hist": f'<circle cx="12" cy="12" r="8.5" {_S}/><circle cx="12" cy="12" r="5.5" {_S} stroke-dasharray="1.4 1.6"/><path d="M12 9.2v5.6M9.2 12h5.6" {_S}/>',
    "book": f'<path d="M12 6.5C10 5 7 4.6 3.5 5v13c3.5-.4 6.5 0 8.5 1.5 2-1.5 5-1.9 8.5-1.5V5C17 4.6 14 5 12 6.5zM12 6.5v13" {_S}/>',
    "game": f'<path d="M9.5 3.5h5v6h6v5h-6v6h-5v-6h-6v-5h6z" {_S}/><circle cx="12" cy="12" r="1.3" fill="currentColor"/>',
    "eco": f'<path d="M3.5 20.5h17" {_S}/><path d="m4 16 5-5 3.5 3L20 6.5" {_S}/><path d="M15.5 6.5H20V11" {_S}/>',
    "q": f'<path d="M9 9a3 3 0 1 1 4.2 2.75c-.75.35-1.2 1-1.2 1.85V14.5" {_S}/><circle cx="12" cy="18" r="1.1" fill="currentColor"/><circle cx="12" cy="12" r="9" {_S}/>',
}
GRID = ('<svg class="atp-ni" viewBox="0 0 21 21" width="18" height="18" aria-hidden="true">'
        + "".join(f'<rect x="{x}" y="{y}" width="5" height="5" rx="1.4" fill="currentColor"/>' for y in (0, 8, 16) for x in (3, 13))
        + "</svg>")
CHEV = '<svg class="atp-nc" viewBox="0 0 12 12" width="10" height="10" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def both(de, en):
    return f'<span class="atpl" lang="de">{html.escape(de)}</span><span class="atpl" lang="en">{html.escape(en)}</span>'


def icon(k):
    return f'<svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true">{ICONS[k]}</svg>'


def nav(current):
    """current: the page's path ('/' for the start page)."""
    cur = lambda u: ' aria-current="page"' if u == current else ""
    inline = "".join(
        f'<div class="atp-ng"><span class="atp-gl">{both(gde, gen)}</span><span class="atp-gp">'
        + "".join(f'<a href="{u}"{cur(u)}><span id="{i}">{de}</span></a>' for u, i, de, en, *_ in g)
        + "</span></div>" for gde, gen, g in GROUPS)
    here = next(((de, en) for u, i, de, en, *_ in AREAS if u == current), ("Bereiche", "Areas"))
    panel = "".join(
        f'<section class="atp-pg"><h2>{both(gde, gen)}</h2><div class="atp-pt">'
        + "".join(f'<a href="{u}"{cur(u)}>{icon(k)}<b>{both(de, en)}</b><small>{both(qde, qen)}</small></a>'
                  for u, i, de, en, qde, qen, k in g)
        + "</div></section>" for gde, gen, g in GROUPS)
    pic = " atp-pic" if current == "/" else ""   # start page: the bar lies on the photo, light text in both themes
    return (f'<!--atp:nav--><nav class="atp-nav{pic}" aria-label="Bereiche">'
            f'<div class="atp-nl">{inline}</div>'
            f'<button class="atp-nb" id="atpNb" type="button" aria-expanded="false" aria-controls="atpNp">{GRID}<span class="atp-nh">{both(*here)}</span>{CHEV}</button>'
            f'<div class="atp-np" id="atpNp" hidden><div class="atp-nw">{panel}</div></div>'
            "</nav><!--/atp:nav-->")


# Fibonacci spacing 5/8/13/21/34; panel 610 wide (Fibonacci, and 610/377 = golden ratio for its frame on tablets)
CSS = """
.atp-nav{display:flex;align-items:center;margin-left:13px;min-width:0}
.atp-nl{display:flex;align-items:stretch;gap:0}
.atp-ng{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 13px;position:relative}
.atp-ng+.atp-ng::before{content:"";position:absolute;left:0;top:8px;bottom:8px;width:1px;background:linear-gradient(180deg,transparent,rgba(242,196,109,.45),transparent)}
.atp-gl{font:700 9.5px/1 var(--mono,ui-monospace,monospace);letter-spacing:.21em;text-transform:uppercase;color:var(--gold,#f2c46d);opacity:.9;margin-bottom:5px}
.atp-gp{display:flex;gap:3px}
.atp-gp a{text-decoration:none;font:600 14px/1 var(--sans,system-ui);padding:6px 10px;border-radius:999px;color:var(--mute,#bcc6da);white-space:nowrap}
.atp-gp a:hover{background:var(--surf2,rgba(255,255,255,.1));color:var(--ink,#fff)}
.atp-gp a[aria-current]{background:var(--surf2,rgba(255,255,255,.14));color:var(--ink,#fff);box-shadow:inset 0 -2px 0 var(--gold,#f2c46d)}
.atp-pic .atp-gp a{color:rgba(255,255,255,.86)}.atp-pic .atp-gp a:hover{color:#fff;background:rgba(255,255,255,.14)}
.atp-nb{display:none;align-items:center;gap:8px;height:36px;padding:0 13px 0 10px;border-radius:999px;border:1px solid rgba(242,196,109,.55);background:rgba(242,196,109,.1);color:var(--ink,#fff);font:700 14px/1 var(--sans,system-ui);cursor:pointer;white-space:nowrap;min-width:0}
.atp-pic .atp-nb{color:#fff;background:rgba(10,14,28,.35)}
.atp-nb .atp-ni{color:var(--gold,#f2c46d);flex:none}.atp-nb .atp-nc{flex:none;opacity:.8;transition:transform .2s}
.atp-nb[aria-expanded=true]{background:rgba(242,196,109,.22)}.atp-nb[aria-expanded=true] .atp-nc{transform:rotate(180deg)}
.atp-nh{overflow:hidden;text-overflow:ellipsis}
.atp-np{position:fixed;left:0;right:0;top:var(--atp-nt,62px);bottom:0;z-index:40;background:rgba(5,8,18,.55);padding:8px 13px 0;overflow:auto}
.atp-np[hidden]{display:none}
.atp-nw{max-width:610px;margin:0 auto;background:var(--surf,#1f2a48);border:1px solid var(--line,#36466f);border-top:2px solid var(--gold,#f2c46d);border-radius:21px;padding:21px 21px 8px;box-shadow:0 21px 55px rgba(0,0,0,.5)}
.atp-pg{margin:0 0 13px}
.atp-pg h2{margin:0 0 8px;text-align:center;font:700 11px/1 var(--mono,ui-monospace,monospace);letter-spacing:.34em;text-transform:uppercase;color:var(--gold,#f2c46d);display:flex;align-items:center;gap:13px}
.atp-pg h2 .atpl{margin-right:-.34em}.atp-pg h2::before,.atp-pg h2::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(242,196,109,.5))}.atp-pg h2::after{transform:scaleX(-1)}
.atp-pt{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.atp-pt a{display:grid;grid-template-columns:21px 1fr;column-gap:8px;row-gap:5px;align-items:center;align-content:start;text-decoration:none;color:var(--ink,#f3f5fa);padding:13px;border-radius:13px;border:1px solid var(--line,#36466f);background:var(--bg,#0f1730)}
.atp-pt a svg{color:var(--gold,#f2c46d);grid-row:1}
.atp-pt b{font:700 15px/1.2 var(--sans,system-ui)}
.atp-pt small{grid-column:1/3;font:500 12.5px/1.35 var(--sans,system-ui);color:var(--mute,#bcc6da)}
.atp-pt a:hover{border-color:rgba(242,196,109,.6)}
.atp-pt a[aria-current]{border-color:var(--gold,#f2c46d);background:rgba(242,196,109,.12);box-shadow:inset 0 0 0 1px var(--gold,#f2c46d)}
@media (max-width:1099px){.atp-nl{display:none}.atp-nb{display:inline-flex}.atp-nav{flex:0 1 auto}}
@media (max-width:480px){.atp-nav{margin-left:5px}.atp-nb{height:34px;padding:0 10px 0 8px;gap:5px;font-size:13.5px}.atp-nw{padding:13px 13px 5px;border-radius:13px}.atp-pt a{padding:10px}.atp-pt small{font-size:12px}}
@media (max-width:359px){.atp-nb .atp-ni{display:none}}
@media (prefers-reduced-motion:reduce){.atp-nb .atp-nc{transition:none}}
"""
