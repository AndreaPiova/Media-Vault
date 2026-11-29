import json,requests,time
TK="2dca580c2a14b55200e784d157207b4d"
inp={x["id"]:x for x in json.load(open("scripts/series-names-input.json",encoding="utf-8"))}
def J(u,**p):
    p["api_key"]=TK
    for t in range(3):
        try:
            r=requests.get("https://api.themoviedb.org/3"+u,params=p,timeout=30)
            if r.ok: return r.json()
        except Exception: time.sleep(2)
out={}
for i in ["s7","s22","s37","s54","s63","s77","s88"]:
    it=inp[i]; tid=it["tmdb"]
    d=J("/tv/%s"%tid,language="it-IT"); e=J("/tv/%s"%tid,language="en-US")
    SE={x["season_number"]:x for x in (e or {}).get("seasons",[])}
    out[i]={"titolo":it["title"],"file":it["eps"],"tmdb":[{"n":x["season_number"],"it":x.get("name"),"en":SE.get(x["season_number"],{}).get("name"),"ep":x["episode_count"],"anno":(x.get("air_date") or "")[:4]} for x in d["seasons"]]}
json.dump(out,open("data/series-mismatch.json","w"),ensure_ascii=False,indent=1); print("ok")
