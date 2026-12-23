"""AllTimePeak.com name search (Steve 2026-12-13): type a name, land at its place.

Writes site/search.json (the index) and site/search.js (the search box). Everything runs in the visitor's browser: the index
is a static file of this site, loaded only when the search opens; no server, no tracking, no cookies, no storage, no foreign
script (CSP script-src 'self', connect-src 'self'). The index holds only what the pages already show:

- Sport: everyone with a card (site/data.js CARDS; link opens the card, /sport/#a=<name>), and everyone else who stands in a
  list of a sport (DATA[].lists; link opens the sport, unfolds that list and marks the row, /sport/#s=<sport>&l=<i>&n=<name>).
  Someone with a card is listed once, at the card. Without a card: each sport once, at the best place in its lists.
- History: everyone ranked in a century of physics, mathematics or painting (results/hist_<field>_v1.csv), everyone shown
  only in the biggest idea list (hist_<field>_idea_v1.csv), and every universal mind (hist_breadth_v1.csv). Link:
  /history/#f=<field>&c=<century>&q=<Wikidata id> (&p=3 for the biggest idea); the page unfolds the century, shows enough rows
  and marks the person. Persons without an English or German name in Wikidata are left out (nothing to type).

Format: {"g": [[label_en, label_de, url_prefix], ...], "e": [[name_en, name_de or 0, group, place, key], ...]}; the link of
an entry is url_prefix + encodeURIComponent(key). Usage: python3 scripts/search_index.py (launch_extras.py calls it)."""
import csv, hashlib, json, os, re

FIELDS_H = {"physics": ("Physics", "Physik"), "mathematics": ("Mathematics", "Mathematik"),
            "painting": ("Painting before 1800", "Malerei vor 1800"), "breadth": ("Universal minds", "Universalgeister")}
IDEA = {"physics": ("biggest idea", "Größte Idee"), "mathematics": ("biggest idea", "Größte Idee"), "painting": ("biggest work", "Größtes Werk")}


def cen_en(c):
    n = -c // 100 if c < 0 else c // 100 + 1
    s = "th" if 10 < n % 100 < 14 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{s} c. BC" if c < 0 else f"{n}{s} century"


def cen_de(c):
    return f"{-c // 100}. Jh. v. Chr." if c < 0 else f"{c // 100 + 1}. Jh."


def sport_data():
    s = open("site/data.js", encoding="utf-8").read()
    d = json.JSONDecoder()
    cards, e = d.raw_decode(s, s.index("=") + 1)
    assert s[e:e + 6] == ",DATA=", "site/data.js layout changed"
    data, _ = d.raw_decode(s, e + 6)
    return cards, data


class Index:
    def __init__(self):
        self.g, self.gi, self.e = [], {}, []

    def group(self, en, de, prefix):
        k = (en, de, prefix)
        if k not in self.gi:
            self.gi[k] = len(self.g)
            self.g.append([en, de, prefix])
        return self.gi[k]

    def add(self, name, name_de, g, place, key):
        self.e.append([name, 0 if not name_de or name_de == name else name_de, g, place, key])


def place(x):
    m = re.match(r"=?(\d+)", str(x or ""))
    return int(m.group(1)) if m else 0


# One person under two names in the lists: the short name is not a second search result.
SAME = {"Football": {"Ronaldo": "Ronaldo Nazário"}}


def sport(ix):
    cards, data = sport_data()
    gd = {x["g"]: x["gd"] for x in data}
    for name, c in cards.items():
        fl = c.get("fl") or ["", ""]
        g = ix.group(c["s"] + (" · " + fl[0] if fl[0] else ""), gd[c["s"]] + (" · " + fl[1] if fl[1] else ""), "/sport/#a=")
        ix.add(name, None, g, int(c["rk"]), name)
    for x in data:
        best = {}
        x_same = SAME.get(x["g"], {})
        everyone = {v for l in x["lists"] for r in l["r"] for v in r} if x_same else ()
        for i, l in enumerate(x["lists"]):
            cols = l["c"]
            j = next((k for k, h in enumerate(cols) if h in ("player", "boxer", "driver", "quarterback")), None)
            if j is None:
                continue
            r0 = cols.index("rank") if "rank" in cols else None
            for r in l["r"]:
                n = r[j]
                if not n or n in cards or n in x_same and x_same[n] in everyone:
                    continue
                p = place(r[r0]) if r0 is not None else 0
                if n not in best or (p and (not best[n][1] or p < best[n][1])):
                    best[n] = (i, p)
        for n, (i, p) in best.items():
            l = x["lists"][i]
            g = ix.group(x["g"] + " · " + l["t"][0], x["gd"] + " · " + l["t"][1],
                         "/sport/#s=" + _q(x["g"]) + f"&l={i}&n=")
            ix.add(n, None, g, p, n)


def _q(s):
    from urllib.parse import quote
    return quote(s, safe="")


def unnamed(n):
    return not n or re.fullmatch(r"Q\d+", n)


def history(ix):
    for f in ("physics", "mathematics", "painting"):
        ranked = set()
        for r in csv.DictReader(open(f"results/hist_{f}_v1.csv", encoding="utf-8")):
            if not r["rank_in_century"] or unnamed(r["name"]):
                continue
            c = int(r["century"])
            ranked.add(r["id"])
            g = ix.group(FIELDS_H[f][0] + " · " + cen_en(c), FIELDS_H[f][1] + " · " + cen_de(c), f"/history/#f={f}&c={c}&q=")
            ix.add(r["name"], None if unnamed(r["name_de"]) else r["name_de"], g, int(r["rank_in_century"]), r["id"])
        p = f"results/hist_{f}_idea_v1.csv"
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                if r["id"] in ranked or not r["rank_in_century"] or unnamed(r["name"]):
                    continue
                c = int(r["century"])
                g = ix.group(f"{FIELDS_H[f][0]} · {cen_en(c)} · {IDEA[f][0]}", f"{FIELDS_H[f][1]} · {cen_de(c)} · {IDEA[f][1]}",
                             f"/history/#f={f}&p=3&c={c}&q=")
                ix.add(r["name"], None if unnamed(r["name_de"]) else r["name_de"], g, int(r["rank_in_century"]), r["id"])
    rows = list(csv.DictReader(open("results/hist_breadth_v1.csv", encoding="utf-8")))
    byc = {}
    for r in rows:   # the page lists each century as stored, the place is the position there
        byc.setdefault(int(r["century"]), []).append(r)
    for c, L in byc.items():
        for r in L:
            if unnamed(r["name"]):
                continue
            g = ix.group(FIELDS_H["breadth"][0] + " · " + cen_en(c), FIELDS_H["breadth"][1] + " · " + cen_de(c), f"/history/#f=breadth&c={c}&q=")
            ix.add(r["name"], None if unnamed(r["name_de"]) else r["name_de"], g, 0, r["id"])


def build():
    ix = Index()
    sport(ix)
    history(ix)
    j = json.dumps({"g": ix.g, "e": ix.e}, ensure_ascii=False, separators=(",", ":"))
    open("site/search.json", "w", encoding="utf-8").write(j)
    v = hashlib.sha256(j.encode()).hexdigest()[:10]
    js = JS.replace("__V__", v)
    open("site/search.js", "w", encoding="utf-8").write(js)
    return hashlib.sha256(js.encode()).hexdigest()[:10], len(ix.e), len(j)


# The search box. Language follows <html lang>, which every page sets; texts in both languages, no "GOAT".
JS = r"""/* AllTimePeak.com name search: built by scripts/search_index.py. Static index, runs in the browser, stores nothing. */
(()=>{'use strict';
const T={de:{b:'Suchen',ph:'Name, z. B. Pelé oder Newton',lab:'Name suchen',hint:'Sportlerinnen, Sportler und historische Figuren. Akzente und kleine Tippfehler sind egal.',none:'Kein Treffer. Gesucht wird in Sport und Geschichte, nicht in Wirtschaft.',load:'Lädt …',err:'Die Suche konnte nicht geladen werden.',pl:'Platz',sp:'Sport',hi:'Geschichte',cl:'Schließen'},
 en:{b:'Search',ph:'Name, e.g. Pelé or Newton',lab:'Search a name',hint:'Athletes and historical figures. Accents and small typos do not matter.',none:'No match. The search covers sport and history, not the economy.',load:'Loading …',err:'The search could not be loaded.',pl:'place',sp:'Sport',hi:'History',cl:'Close'}};
const L=()=>document.documentElement.lang==='en'?'en':'de',esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MAP={'ß':'ss','æ':'ae','œ':'oe','ø':'o','ł':'l','đ':'d','ð':'d','þ':'th','ı':'i','ŀ':'l'};
const norm=s=>String(s).toLowerCase().replace(/[ßæœøłđðþıŀ]/g,c=>MAP[c]).normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
let IX=null,P=null,box,inp,out,sel=-1,res=[];
function load(){if(P)return P;P=fetch('/search.json?v=__V__',{credentials:'omit'}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{
 IX=j.e.map(e=>{const a=norm(e[0]),b=e[1]?norm(e[1]):'',t=[...new Set((a+' '+b).split(' ').filter(Boolean))];return {e,a,b,t}});IX.G=j.g}).catch(()=>{P=null;throw 0});return P}
// edit distance with transpositions, stops early above m; typos allowed: 1 from 4 letters, 2 from 7 (against the whole word, from 5 letters also its start)
function ed(a,b,m){if(Math.abs(a.length-b.length)>m)return m+1;let p2=null,p=[...Array(b.length+1).keys()];
 for(let i=1;i<=a.length;i++){const c=[i];let lo=i;for(let j=1;j<=b.length;j++){let v=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));
  if(p2&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])v=Math.min(v,p2[j-2]+1);c.push(v);if(v<lo)lo=v}if(lo>m)return m+1;p2=p;p=c}return p[b.length]}
const tol=n=>n>=7?2:n>=4?1:0;
function tok(q,t){let s=0;for(const w of t){if(w===q)return 4;if(w.startsWith(q))s=Math.max(s,3);else{const m=tol(q.length);if(m&&s<2){
 const d=Math.min(ed(q,w,m),q.length>=5&&w.length>q.length?ed(q,w.slice(0,q.length),m):m+1);if(d<=m)s=Math.max(s,2-d*.4)}}}return s}
function find(q){const Q=norm(q);if(!Q)return [];const qs=Q.split(' '),R=[];
 for(const x of IX){let s=0,ok=true;for(const w of qs){const v=tok(w,x.t);if(!v){ok=false;break}s+=v}if(!ok)continue;
  if(x.a.startsWith(Q)||x.b.startsWith(Q))s+=3;if(x.a===Q||x.b===Q)s+=3;R.push([s,x])}
 R.sort((a,b)=>b[0]-a[0]||(a[1].e[3]||999)-(b[1].e[3]||999)||a[1].e[0].length-b[1].e[0].length);return R.slice(0,10).map(r=>r[1].e)}
function url(e){const g=IX.G[e[2]];return g[2]+encodeURIComponent(e[4])}
function draw(){const t=T[L()],q=inp.value;if(!q.trim()){out.innerHTML=`<p class="atp-sh">${t.hint}</p>`;res=[];return}
 if(!IX){out.innerHTML=`<p class="atp-sh">${t.load}</p>`;load().then(draw,()=>{out.innerHTML=`<p class="atp-sh">${t.err}</p>`});return}
 res=find(q);sel=res.length?0:-1;const de=L()==='de';
 out.innerHTML=res.length?`<ul role="listbox" id="atpSL">${res.map((e,i)=>{const g=IX.G[e[2]],nm=de&&e[1]?e[1]:e[0],al=e[1]?(de?e[0]:e[1]):'';
  return `<li role="option" id="atpSO${i}" aria-selected="${i===sel}"><a href="${esc(url(e))}"><span class="atp-sk">${g[2].startsWith('/sport')?t.sp:t.hi}</span><b>${esc(nm)}</b>${al&&norm(al)!==norm(nm)?` <i>${esc(al)}</i>`:''}<small>${esc(de?g[1]:g[0])}${e[3]?' · '+t.pl+' '+e[3]:''}</small></a></li>`}).join('')}</ul>`:`<p class="atp-sh">${t.none}</p>`;
 inp.setAttribute('aria-activedescendant',res.length?'atpSO0':'')}
function mark(){out.querySelectorAll('li').forEach((li,i)=>{li.setAttribute('aria-selected',i===sel);if(i===sel)li.scrollIntoView({block:'nearest'})});inp.setAttribute('aria-activedescendant',sel>=0?'atpSO'+sel:'')}
function open(){const t=T[L()];if(!box){box=document.createElement('div');box.className='atp-sp';box.id='atpSP';box.hidden=true;
  box.innerHTML='<div class="atp-sw"><div class="atp-sf"><input type="search" id="atpSI" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="go" role="combobox" aria-expanded="true" aria-controls="atpSL" aria-autocomplete="list"><button class="atp-sx" type="button"></button></div><div class="atp-so" aria-live="polite"></div></div>';
  document.body.appendChild(box);inp=box.querySelector('input');out=box.querySelector('.atp-so');
  inp.addEventListener('input',draw);
  inp.addEventListener('keydown',e=>{if(e.key==='ArrowDown'&&res.length){sel=(sel+1)%res.length;mark();e.preventDefault()}else if(e.key==='ArrowUp'&&res.length){sel=(sel-1+res.length)%res.length;mark();e.preventDefault()}
   else if(e.key==='Enter'&&sel>=0){e.preventDefault();go(url(res[sel]))}else if(e.key==='Escape')close()});
  box.addEventListener('click',e=>{if(e.target===box||e.target.closest('.atp-sx')){close();return}const a=e.target.closest('a');if(a){e.preventDefault();go(a.getAttribute('href'))}})}
 inp.placeholder=t.ph;inp.setAttribute('aria-label',t.lab);const x=box.querySelector('.atp-sx');x.textContent='×';x.setAttribute('aria-label',t.cl);
 box.hidden=false;document.getElementById('atpS').setAttribute('aria-expanded','true');inp.focus();inp.select();draw();load().catch(()=>{})}
function close(back=true){if(!box||box.hidden)return;box.hidden=true;const b=document.getElementById('atpS');b.setAttribute('aria-expanded','false');if(back)b.focus()}
function go(h){close(false);const u=new URL(h,location.href);if(u.pathname===location.pathname){if(location.hash===u.hash)dispatchEvent(new Event('hashchange'));else location.hash=u.hash}else location.href=u.href}
function label(){const b=document.getElementById('atpS');if(!b)return;const t=T[L()];b.setAttribute('aria-label',t.lab);b.title=t.lab;b.querySelector('span').textContent=t.b}
function init(){const b=document.getElementById('atpS');if(!b)return;b.hidden=false;label();b.addEventListener('click',()=>box&&!box.hidden?close():open());
 new MutationObserver(()=>{label();if(box&&!box.hidden){open()}}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
 document.addEventListener('keydown',e=>{if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!/^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName||''))&&!e.target.isContentEditable){e.preventDefault();open()}})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
"""

if __name__ == "__main__":
    print("search index:", build())
