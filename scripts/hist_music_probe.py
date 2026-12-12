"""Probe 2026-12-11: recordings per work in MusicBrainz (peak = most-recorded part, two levels of parts deep), famous vs obscure works of Bach, Mozart, Beethoven. Run from /tmp/h with q.py; results in docs/HIST_COVERAGE.md."""
import json,time,urllib.request
from q import q
UA={"User-Agent":"AllTimePeak-probe/0.1 (kontakt@dreierlabs.com)"}
def mb(path):
    for k in range(6):
        try:
            time.sleep(1.1)
            return json.load(urllib.request.urlopen(urllib.request.Request("https://musicbrainz.org/ws/2/"+path,headers=UA),timeout=30))  # nosec B310  -- fixed https addresses only
        except Exception:
            time.sleep(3*(k+1))
    return None
def rec(mbid): d=mb(f"recording?work={mbid}&limit=1&fmt=json"); return d["recording-count"] if d else -1
def parts(mbid):
    d=mb(f"work/{mbid}?inc=work-rels&fmt=json")
    return [r["work"]["id"] for r in (d or {}).get("relations",[]) if r["type"]=="parts" and r["direction"]=="forward"]
def peak(mbid,depth=0):
    best=rec(mbid)
    if depth<2:
        for p in parts(mbid)[:25]:
            best=max(best,peak(p,depth+1))
    return best
comp={"Q1339":"Bach","Q254":"Mozart","Q255":"Beethoven"}
out=[];T0=time.time()
for c,n in comp.items():
    rs=q(f"""SELECT ?w ?l ?mb (COUNT(?sl) AS ?s) WHERE {{ ?w wdt:P86 wd:{c}; wdt:P435 ?mb. OPTIONAL{{?w rdfs:label ?l FILTER(lang(?l)="en")}} OPTIONAL{{?sl schema:about ?w}} }} GROUP BY ?w ?l ?mb ORDER BY DESC(?s)""")
    pick=rs[:2]+rs[-2:]
    for r in pick:
        mbid=r["mb"]["value"]; p=peak(mbid); whole=rec(mbid)
        line=f'{n:9} sitelinks {r["s"]["value"]:>3}  whole {whole:>4}  peak {p:>5}  {r.get("l",{}).get("value","?")[:50]}'
        print(line,round(time.time()-T0),flush=True); out.append(line)
open("m2.out","w").write("\n".join(out))
