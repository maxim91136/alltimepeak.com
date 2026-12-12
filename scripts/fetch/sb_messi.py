import json, os, sys, time, urllib.request, collections
RAW=sys.argv[1]; OUT=sys.argv[2]
B="https://raw.githubusercontent.com/statsbomb/open-data/master/data"
def get(url, fn):
    if not os.path.exists(fn):
        for a in range(4):
            try:
                urllib.request.urlretrieve(url, fn); break  # nosec B310  -- fixed https addresses only
            except Exception as e:
                print("retry", url, e, flush=True); time.sleep(5*(a+1))
        else: raise SystemExit("fail "+url)
    return json.load(open(fn))
seasons=[37,38,39,40,41,21,22,23,24,25,26,27,2,1,4,42,90]
MESSI=5503
res={}
for sid in seasons:
    ms=get(f"{B}/matches/11/{sid}.json", f"{RAW}/m_{sid}.json")
    sname=ms[0]["season"]["season_name"]
    s=collections.Counter(); s["matches_in_data"]=len(ms)
    for m in ms:
        mid=m["match_id"]; fn=f"{RAW}/e_{mid}.json"
        ev=get(f"{B}/events/{mid}.json", fn)
        played=False; mins=0
        for e in ev:
            if e.get("player",{}).get("id")==MESSI:
                played=True
                t=e["type"]["name"]
                if t=="Shot":
                    s["shots"]+=1
                    if e["shot"]["outcome"]["name"]=="Goal": s["goals"]+=1
                    if e["shot"].get("type",{}).get("name")=="Penalty": s["pen_att"]+=1
                    s["xg"]+=e["shot"].get("statsbomb_xg",0)
                elif t=="Pass":
                    p=e["pass"]
                    if p.get("goal_assist"): s["assists"]+=1
                    if p.get("shot_assist") or p.get("goal_assist"): s["key_passes"]+=1
                    if "outcome" not in p: s["passes_completed"]+=1
                    s["passes"]+=1
                elif t=="Dribble":
                    s["dribbles"]+=1
                    if e["dribble"]["outcome"]["name"]=="Complete": s["dribbles_completed"]+=1
                elif t in ("Interception","Ball Recovery","Block"): s["def_actions"]+=1
                elif t=="Duel" and e.get("duel",{}).get("type",{}).get("name")=="Tackle": s["def_actions"]+=1
        if played: s["apps"]+=1
        os.remove(fn)
    s["xg"]=round(s["xg"],2)
    res[sname]=dict(s); print(sname, dict(s), flush=True)
json.dump(res, open(OUT,"w"), indent=1)
