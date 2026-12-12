import json, urllib.parse, urllib.request, sys
titles = ["Rod_Laver","Novak_Djokovic","Steffi_Graf","Usain_Bolt","Muhammad_Ali","Michael_Schumacher","Lewis_Hamilton","Pelé","Lev_Yashin","Diego_Maradona","Lionel_Messi","Michael_Jordan","LeBron_James","Wayne_Gretzky"]
vals = " ".join(f'<https://en.wikipedia.org/wiki/{urllib.parse.quote(t)}>' for t in titles)
q = f"""
SELECT ?article ?item ?label ?birth ?death (GROUP_CONCAT(DISTINCT ?ctryL; separator="; ") AS ?countries) WHERE {{
  VALUES ?article {{ {vals} }}
  ?article schema:about ?item; schema:isPartOf <https://en.wikipedia.org/> .
  ?item rdfs:label ?label FILTER(lang(?label)="en")
  OPTIONAL {{ ?item wdt:P569 ?birth }}
  OPTIONAL {{ ?item wdt:P570 ?death }}
  OPTIONAL {{ ?item wdt:P1532 ?ctry . ?ctry rdfs:label ?ctryL FILTER(lang(?ctryL)="en") }}
}} GROUP BY ?article ?item ?label ?birth ?death
"""
url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q)
req = urllib.request.Request(url, headers={"User-Agent": "eraless-research/0.1 (private, non-commercial)"})
d = json.load(urllib.request.urlopen(req, timeout=60))  # nosec B310  -- fixed https addresses only
out = []
for b in d["results"]["bindings"]:
    g = lambda k, b=b: b.get(k, {}).get("value", "")
    out.append({"article": urllib.parse.unquote(g("article").rsplit("/",1)[1]), "qid": g("item").rsplit("/",1)[1], "label": g("label"),
                "birth": g("birth")[:10], "death": g("death")[:10], "sport_country": g("countries")})
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for o in sorted(out, key=lambda o: o["article"]): print(o)
