import json, os, sys, time, urllib.request
BASE="https://api.jolpi.ca/ergast/f1"
OUT=sys.argv[1]
def get(path):
    fn=os.path.join(OUT, path.strip('/').replace('/','_')+".json")
    if os.path.exists(fn): return json.load(open(fn))
    for attempt in range(4):
        try:
            r=urllib.request.Request(BASE+path, headers={"User-Agent":"eraless-research/0.1 (private, non-commercial)"})
            d=json.load(urllib.request.urlopen(r, timeout=60)); break  # nosec B310  -- fixed https addresses only
        except Exception as e:
            print("retry",path,e, file=sys.stderr); time.sleep(10*(attempt+1))
    else: raise SystemExit("failed "+path)
    json.dump(d, open(fn,"w")); time.sleep(1.0); return d
def paged(kind, year):
    rows=[]; off=0
    while True:
        d=get(f"/{year}/{kind}.json?limit=100&offset={off}")
        races=d["MRData"]["RaceTable"]["Races"]; rows.extend(races)
        tot=int(d["MRData"]["total"]); off+=100
        if off>=tot: break
    return rows
years=sorted(set(range(1991,2007))|set(range(2010,2013))|set(range(2007,2027)))
for y in years:
    get(f"/{y}/driverStandings.json?limit=100")
    paged("results", y); paged("qualifying", y)
    print(y, "ok", flush=True)
