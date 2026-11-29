import json,re,requests,time,unicodedata
TK="2dca580c2a14b55200e784d157207b4d"
inp=json.load(open("scripts/series-names-input.json",encoding="utf-8"))
def nn(x): return re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",str(x)).encode("ascii","ignore").decode().lower()).strip()
def J(u,**p):
    p["api_key"]=TK
    for t in range(3):
        try:
            r=requests.get("https://api.themoviedb.org/3"+u,params=p,timeout=30)
            if r.ok: return r.json()
            if r.status_code==429: time.sleep(5)
        except Exception: time.sleep(2)
    return None
GEN=re.compile(r"^(stagione|season|staffel|series|saison|temporada|parte|part|miniserie|limited series)\s*\d*$",re.I)
out={}; rep={}
for it in inp:
    tid=it["tmdb"]
    if not tid:
        j=J("/search/tv",query=it["title"],first_air_date_year=it["year"]) or {}
        c=[x for x in j.get("results",[]) if nn(x.get("name",""))==nn(it["title"]) or nn(x.get("original_name",""))==nn(it["title"])]
        tid=c[0]["id"] if c else None
    if not tid: rep[it["id"]]="no tmdb"; continue
    d=J("/tv/%s"%tid,language="it-IT"); en=J("/tv/%s"%tid,language="en-US")
    if not d: rep[it["id"]]="no dati"; continue
    S=[x for x in d.get("seasons",[]) if x["season_number"]>=1]
    SE={x["season_number"]:x for x in (en or {}).get("seasons",[])}
    eps=it["eps"] or []
    if len(S)!=len(eps): rep[it["id"]]="stagioni diverse tmdb %d / file %d"%(len(S),len(eps)); continue
    names=[]
    for i,x in enumerate(S):
        n=(x.get("name") or "").strip(); e=(SE.get(x["season_number"],{}).get("name") or "").strip()
        # nome vero solo se non generico in nessuna lingua e conta episodi coerente
        if n and not GEN.match(n) and not GEN.match(e) and nn(n)!=nn(d.get("name","")) : names.append(n)
        else: names.append("")
    if any(names): out[it["id"]]={"titolo":it["title"],"nomi":names,"ep_tmdb":[x["episode_count"] for x in S],"ep_file":eps}
    time.sleep(0.15)
json.dump({"nomi":out,"scartate":rep},open("data/series-season-names.json","w"),ensure_ascii=False,indent=1)
print(len(out),"serie con nomi;",len(rep),"scartate")
