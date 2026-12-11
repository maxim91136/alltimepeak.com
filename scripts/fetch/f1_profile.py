import json, os, sys, glob, csv
D=sys.argv[1]; drv=sys.argv[2]; out=sys.argv[3]
def load(pat): 
    races=[]
    pre=pat.split("*")[0]
    for f in sorted(fn for fn in os.listdir(D) if fn.startswith(pre)): f=os.path.join(D,f); races+=json.load(open(f))["MRData"]["RaceTable"]["Races"]
    return races
rows=[]
for y in range(1991,2027):
    st=json.load(open(os.path.join(D,f"{y}_driverStandings.json?limit=100.json")))
    lists=st["MRData"]["StandingsTable"]["StandingsLists"]
    if not lists: continue
    S=lists[0]["DriverStandings"]
    me=[s for s in S if s["Driver"]["driverId"]==drv]
    res=load(f"{y}_results.json?*")
    q=load(f"{y}_qualifying.json?*")
    starts=[(r,x) for r in res for x in r["Results"] if x["Driver"]["driverId"]==drv]
    if not starts and not me: continue
    total=sum(float(s["points"]) for s in S)
    pts=float(me[0]["points"]) if me else 0.0
    pos=me[0].get("positionText","") if me else ""
    wins=sum(1 for r,x in starts if x["position"]=="1")
    # race h2h vs teammate (same constructor, same race), by positionOrder (classification incl. retirements)
    rw=rl=0; mates=set()
    for r,x in starts:
        c=x["Constructor"]["constructorId"]
        for o in r["Results"]:
            if o["Constructor"]["constructorId"]==c and o["Driver"]["driverId"]!=drv:
                mates.add(o["Driver"]["familyName"])
                if int(x["position"])<int(o["position"]): rw+=1
                else: rl+=1
    qw=ql=0; poles=0
    for r in q:
        mine=[x for x in r["QualifyingResults"] if x["Driver"]["driverId"]==drv]
        if not mine: continue
        x=mine[0]; c=x["Constructor"]["constructorId"]
        if x["position"]=="1": poles+=1
        for o in r["QualifyingResults"]:
            if o["Constructor"]["constructorId"]==c and o["Driver"]["driverId"]!=drv:
                if int(x["position"])<int(o["position"]): qw+=1
                else: ql+=1
    rows.append(dict(season=y,team=";".join(sorted({x["Constructor"]["name"] for r,x in starts})),starts=len(starts),
        champ_pos=pos,points=pts,points_all_drivers=total,points_share=round(pts/total,4) if total else "",
        wins=wins,win_share=round(wins/len(res),4) if res else "",poles=poles,
        race_h2h=f"{rw}-{rl}",quali_h2h=f"{qw}-{ql}",teammates="; ".join(sorted(mates)),field_drivers=len(S)))
with open(out,"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r["season"],r["team"],r["starts"],r["champ_pos"],r["points"],r["points_share"],r["wins"],r["poles"],r["race_h2h"],r["quali_h2h"],r["teammates"])
