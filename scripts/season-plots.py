import json,re,requests,time,unicodedata
TK="2dca580c2a14b55200e784d157207b4d"
I=json.load(open("scripts/season-plots-input.json",encoding="utf-8"))
def nn(x): return re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",str(x)).encode("ascii","ignore").decode().lower()).strip()
def J(u,**p):
    p["api_key"]=TK
    for t in range(3):
        try:
            r=requests.get("https://api.themoviedb.org/3"+u,params=p,timeout=30)
            if r.ok: return r.json()
        except Exception: time.sleep(2)
out={"series":{},"anime":{}}; ids={}
for sid,title,year,tid,sn in I["series"]:
    if sid not in ids:
        t=tid
        if not t:
            j=J("/search/tv",query=title,first_air_date_year=year) or {}
            c=[x for x in j.get("results",[]) if nn(x.get("name",""))==nn(title) or nn(x.get("original_name",""))==nn(title)]
            t=c[0]["id"] if c else None
        ids[sid]=t
    t=ids[sid]
    if not t: out["series"]["%s_%d"%(sid,sn)]={"err":"no tmdb"}; continue
    it=J("/tv/%s/season/%d"%(t,sn),language="it-IT") or {}; en=J("/tv/%s/season/%d"%(t,sn),language="en-US") or {}
    out["series"]["%s_%d"%(sid,sn)]={"titolo":title,"it":it.get("overview") or "","en":en.get("overview") or "","ep":len(it.get("episodes",[]) or en.get("episodes",[]))}
    time.sleep(0.2)
Q="query($ids:[Int]){Page(perPage:50){media(idMal_in:$ids,type:ANIME){idMal title{romaji english} description(asHtml:false) episodes seasonYear format}}}"
mal=[x[2] for x in I["anime"]]
for t in range(4):
    r=requests.post("https://graphql.anilist.co",json={"query":Q,"variables":{"ids":mal}},timeout=40)
    if r.status_code==429: time.sleep(40); continue
    d={m["idMal"]:m for m in r.json()["data"]["Page"]["media"]}
    for a,i,m,lab in I["anime"]: out["anime"]["%s_%d"%(a,i)]={"label":lab,"mal":m,"desc":(d.get(m) or {}).get("description"),"ep":(d.get(m) or {}).get("episodes"),"year":(d.get(m) or {}).get("seasonYear")}
    break
json.dump(out,open("data/season-plots.json","w"),ensure_ascii=False,indent=1); print("ok")
