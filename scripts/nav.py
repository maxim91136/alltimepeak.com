"""AllTimePeak.com area navigation (Steve 2026-12-15): six areas no longer fit the bar, so they stand in three groups of two.

  Menschen / People : Sport, Geschichte (History)
  Kultur / Culture  : Bücher (Books), Videospiele (Video games)
  Welt / World      : Wirtschaft (Economy), Fragen (Questions)

Lean after a review with Gemini (15.12., Steve: "zu aufgebläht"): no tiles, icons, questions or group names in the bar.
Wide screens (>= 1100 px): one flat row of six links, the groups only as a wider gap (21 px) between pairs.
Narrower screens: one button with the current area ("Bereiche" on the start page); it opens a small panel of three
columns, gold group name on top, two text links below. Spacing follows the Fibonacci steps 5, 8, 13, 21.
Both languages are in the markup; the page's <html lang> picks one (CSS in launch_extras). nav.js only opens and closes.
The ids aSport … aGm stay on the inline labels because every page script writes the area names into them.
Used by launch_extras.py, which runs after all page builds and replaces each page's <nav class="area"> with this."""
import html

GROUPS = [
    ("Menschen", "People", [
        ("/sport/", "aSport", "Sport", "Sport"),
        ("/history/", "aHist", "Geschichte", "History"),
    ]),
    ("Kultur", "Culture", [
        ("/books/", "aBk", "Bücher", "Books"),
        ("/video-games/", "aGm", "Videospiele", "Video games"),
    ]),
    ("Welt", "World", [
        ("/economy/", "aEco", "Wirtschaft", "Economy"),
        ("/questions/", "aQ", "Fragen", "Questions"),
    ]),
]
AREAS = [a for _, _, g in GROUPS for a in g]
PLAY = [("/duel/", "", "Duell", "Duel"), ("/time-travel/", "", "Zeitreise", "Time travel")]   # not in the bar below 821 px, but named on the button

CHEV = '<svg class="atp-nc" viewBox="0 0 12 12" width="10" height="10" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def both(de, en):
    return f'<span class="atpl" lang="de">{html.escape(de)}</span><span class="atpl" lang="en">{html.escape(en)}</span>'


def nav(current):
    """current: the page's path ('/' for the start page). Lean after Gemini's review (15.12.): no tiles, icons or questions."""
    cur = lambda u: ' aria-current="page"' if u == current else ""
    inline = "".join(
        '<span class="atp-ng">' + "".join(f'<a href="{u}"{cur(u)}><span id="{i}">{de}</span></a>' for u, i, de, en, *_ in g) + "</span>"
        for gde, gen, g in GROUPS)
    here = next(((de, en) for u, i, de, en, *_ in AREAS + PLAY if u == current), ("Bereiche", "Areas"))
    panel = "".join(
        f'<div class="atp-pg"><p>{both(gde, gen)}</p>'
        + "".join(f'<a href="{u}"{cur(u)}>{both(de, en)}</a>' for u, i, de, en, *_ in g)
        + "</div>" for gde, gen, g in GROUPS)
    pic = " atp-pic" if current == "/" else ""   # start page: the bar lies on the photo, light text in both themes
    return (f'<!--atp:nav--><nav class="atp-nav{pic}" aria-label="Bereiche">'
            f'<div class="atp-nl">{inline}</div>'
            f'<button class="atp-nb" id="atpNb" type="button" aria-expanded="false" aria-controls="atpNp"><span class="atp-nh">{both(*here)}</span>{CHEV}</button>'
            f'<div class="atp-np" id="atpNp" hidden><div class="atp-nw">{panel}</div></div>'
            "</nav><!--/atp:nav-->")


CSS = """
.atp-nav{display:flex;align-items:center;margin-left:13px;min-width:0}
.atp-nl{display:flex;align-items:center;gap:21px}
.atp-ng{display:flex;gap:3px}
.atp-ng a{text-decoration:none;font:600 14px/1 var(--sans,system-ui);padding:8px 11px;border-radius:999px;color:var(--mute,#bcc6da);white-space:nowrap}
.atp-ng a:hover{background:var(--surf2,rgba(255,255,255,.1));color:var(--ink,#fff)}
.atp-ng a[aria-current]{background:var(--surf2,rgba(255,255,255,.14));color:var(--ink,#fff)}
.atp-pic .atp-ng a{color:rgba(255,255,255,.86)}.atp-pic .atp-ng a:hover,.atp-pic .atp-ng a[aria-current]{color:#fff;background:rgba(255,255,255,.14)}
.atp-nb{display:none;align-items:center;gap:8px;height:34px;padding:0 13px;border-radius:999px;border:1px solid rgba(242,196,109,.55);background:transparent;color:var(--ink,#fff);font:700 14px/1 var(--sans,system-ui);cursor:pointer;white-space:nowrap;min-width:0}
.atp-pic .atp-nb{color:#fff}
.atp-nb .atp-nc{flex:none;color:var(--gold,#f2c46d);transition:transform .2s}
.atp-nb[aria-expanded=true]{background:rgba(242,196,109,.14)}.atp-nb[aria-expanded=true] .atp-nc{transform:rotate(180deg)}
.atp-nh{overflow:hidden;text-overflow:ellipsis}
.atp-np{position:fixed;left:0;right:0;top:var(--atp-nt,62px);bottom:0;z-index:40;background:rgba(5,8,18,.5);padding:8px 13px 0;overflow:auto}
.atp-np[hidden]{display:none}
.atp-nw{max-width:560px;margin:0 auto;display:grid;grid-template-columns:repeat(3,1fr);background:#121a30;border:1px solid var(--line,#36466f);border-radius:13px;padding:21px 8px;box-shadow:0 21px 55px rgba(0,0,0,.5);text-align:center}
:root[data-theme=light] .atp-nw{background:var(--surf,#fff)}
.atp-pg{display:flex;flex-direction:column;align-items:center;gap:5px}.atp-pg+.atp-pg{border-left:1px solid var(--line,#36466f)}
.atp-pg p{margin:0 0 8px;font:700 11px/1 var(--mono,ui-monospace,monospace);letter-spacing:.21em;text-transform:uppercase;color:var(--gold,#f2c46d)}
.atp-pg p .atpl{margin-right:-.21em}
.atp-pg a{text-decoration:none;color:var(--ink,#f3f5fa);font:600 16px/1.2 var(--sans,system-ui);padding:8px 8px;border-radius:8px}
.atp-pg a:hover{color:var(--gold,#f2c46d)}
.atp-pg a[aria-current]{color:var(--gold,#f2c46d);box-shadow:inset 0 -2px 0 var(--gold,#f2c46d);border-radius:0}
@media (max-width:1099px){.atp-nl{display:none}.atp-nb{display:inline-flex}.atp-nav{flex:0 1 auto}}
@media (max-width:480px){.atp-nav{margin-left:5px}.atp-nb{padding:0 10px;gap:5px;font-size:13.5px}.atp-pg a{font-size:15px}}
@media (prefers-reduced-motion:reduce){.atp-nb .atp-nc{transition:none}}
#th::before{content:attr(data-g)}

/* Header like the app (Steve 2026-12-18): from 821 px two rows. Row 1: logo left, tools right. Row 2: all eight areas, equal width, centred, the current one in gold.
   nav.js builds row 2; below 821 px the button and panel above stay. */
.atp-tabs{display:none}
@media (min-width:821px){
.atp-nav{display:none!important}
header .wrap{justify-content:space-between}
header .wrap>.sp,header .wrap>.tb-sp{flex:1}
.atp-tabs{display:flex;justify-content:center;gap:4px;max-width:1180px;margin:0 auto;padding:0 16px 10px}
.atp-tabs a{flex:0 1 128px;text-align:center;text-decoration:none;white-space:nowrap;font:600 14px/1 var(--sans,system-ui);padding:9px 6px;border-radius:999px;color:var(--mute,#bcc6da)}
.atp-tabs a:hover{color:var(--ink,#fff);background:var(--surf2,rgba(255,255,255,.08))}
.atp-tabs a[aria-current]{color:var(--gold,#f2c46d);background:rgba(242,196,109,.12)}
header:has(.atp-pic):not(.solid) .atp-tabs a{color:rgba(255,255,255,.86)}
header:has(.atp-pic):not(.solid) .atp-tabs a[aria-current]{color:var(--gold,#f2c46d)}
body.atp-kopf-fest #m{padding-top:var(--atp-reihe,0px)}
body.atp-kopf .atp-sp{top:var(--atp-kopf,58px)!important}
html{scroll-padding-top:calc(var(--atp-kopf,0px) + 12px)}
}
"""
