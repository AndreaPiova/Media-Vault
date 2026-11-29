import json, os, re, time, unicodedata, requests
U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
H={"apikey":K,"Authorization":"Bearer "+K,"x-vault-key":V,"Content-Type":"application/json"}
TK="2dca580c2a14b55200e784d157207b4d"
UA={"User-Agent":"MediaVaultBot/1.0 (personal media tracker)"}
inp=json.load(open("scripts/credit-missing-input.json",encoding="utf-8"))
def nn(x): return re.sub(r"[^a-z0-9 ]"," ",unicodedata.normalize("NFKD",str(x)).encode("ascii","ignore").decode().lower()).split()
def norm(x): return " ".join(nn(x))
def fz(x):
    t=[re.sub(r"oo|ou","o",re.sub(r"uu","u",w)) for w in nn(x)]
    return " ".join(sorted(t))
def tok(x): return " ".join(sorted(nn(x)))
def J(url,**kw):
    for t in range(3):
        try:
            r=requests.get(url,headers=UA,timeout=30,**kw)
            if r.status_code==429: time.sleep(20); continue
            return r.json() if r.ok else None
        except Exception: time.sleep(3)
    return None
def tmdb_person(n):
    j=J("https://api.themoviedb.org/3/search/person",params={"api_key":TK,"query":n,"language":"en-US"})
    ex=[x for x in (j or {}).get("results",[]) if norm(x["name"])==norm(n) and x.get("profile_path")]
    if not ex: return None
    pref={"Directing":3,"Writing":3,"Creator":3,"Production":2,"Acting":1}
    ex.sort(key=lambda x:(-pref.get(x["known_for_department"],0),-x.get("popularity",0)))
    p=ex[0]; return {"url":"https://image.tmdb.org/t/p/w185"+p["profile_path"],"src":"tmdb","note":"%s pop %d (%d omonimi)"%(p["known_for_department"],p.get("popularity",0),len(ex)),"weak":pref.get(p["known_for_department"],0)<2}
ANI_OFF=[0]
DBG={}
def ani_staff(n):
    if ANI_OFF[0]>=2: return None
    q="query($s:String){Page(perPage:25){staff(search:$s){id name{full alternative} image{large} favourites}}}"
    L=[]
    for sq in sorted(set([n]+[w for w in n.split() if len(w)>=3]),key=len,reverse=True)[:3]:
        for t in range(2):
            try:
                r=requests.post("https://graphql.anilist.co",json={"query":q,"variables":{"s":sq}},headers=UA,timeout=30)
                if r.status_code==429:
                    ANI_OFF[0]+=1
                    if ANI_OFF[0]>=2: return None
                    time.sleep(30); continue
                if not r.ok: break
                ANI_OFF[0]=0
                for x in r.json()["data"]["Page"]["staff"]:
                    if any(fz(y)==fz(n) for y in [x["name"]["full"]]+(x["name"]["alternative"] or [])) and x.get("image") and x["image"].get("large") and "default" not in x["image"]["large"]: L.append(x)
                break
            except Exception: time.sleep(3)
        time.sleep(1.0)
        if L: break
    if not L: return None
    L.sort(key=lambda x:-(x["favourites"] or 0)); return {"url":L[0]["image"]["large"],"src":"anilist","note":"%s fav %s (%d)"%(L[0]["name"]["full"],L[0]["favourites"],len(L)),"weak":False}
def jikan_person(n):
    if JK_OFF[0]: return None
    try: requests.get("https://api.jikan.moe/v4/people?q=x&limit=1",headers=UA,timeout=6)
    except Exception: JK_OFF[0]=1; return None
    time.sleep(1.1)
    j=J("https://api.jikan.moe/v4/people",params={"q":n,"limit":8})
    for x in (j or {}).get("data",[]):
        names=[x.get("name","")]+[y for y in (x.get("alternate_names") or [])]
        if any(tok(y)==tok(n) for y in names) and x.get("images",{}).get("jpg",{}).get("image_url") and "questionmark" not in x["images"]["jpg"]["image_url"]:
            return {"url":x["images"]["jpg"]["image_url"],"src":"jikan","note":"MAL people","weak":True}
    return None
def wiki(n,rx,lang="en",extra=(),core=False):
    qs=[n]+list(extra)
    for q in qs:
        j=J("https://%s.wikipedia.org/w/api.php"%lang,params={"action":"query","format":"json","generator":"search","gsrsearch":q,"gsrlimit":4,"prop":"pageimages|description","piprop":"thumbnail","pithumbsize":300,"redirects":1})
        pages=sorted(((j or {}).get("query",{}).get("pages",{}) or {}).values(),key=lambda p:p.get("index",9))
        for p in pages:
            t=p.get("title","")
            okname = (norm(re.sub(r"\(.*?\)","",t))==norm(n)) or tok(re.sub(r"\(.*?\)","",t))==tok(n) or (core and norm(n).replace(" ","") in norm(t).replace(" ",""))
            d=p.get("description") or ""
            if re.search(r"imprint|marvel|actor|actress|footballer|singer",d,re.I) and not re.search(r"director|writer|producer|artist",d,re.I): continue
            if okname and p.get("thumbnail") and (re.search(rx,d+" "+t,re.I) or not d):
                return {"url":p["thumbnail"]["source"],"src":"wiki-"+lang,"note":t+" | "+(d or "senza descrizione"),"weak":not d}
        time.sleep(0.4)
    return None
def tmdb_company(n):
    j=J("https://api.themoviedb.org/3/search/company",params={"api_key":TK,"query":n})
    for x in (j or {}).get("results",[]):
        if norm(x["name"])==norm(n) and x.get("logo_path"): return {"url":"https://image.tmdb.org/t/p/w185"+x["logo_path"],"src":"tmdb-company","note":x["name"],"weak":True}
    return None

def wd(n,rx,prop,langs=("en","it","ja","ko","zh")):
    for lg in langs:
        j=J("https://www.wikidata.org/w/api.php",params={"action":"wbsearchentities","format":"json","search":n,"language":lg,"limit":5,"uselang":lg})
        for e in (j or {}).get("search",[]):
            lab=[e.get("label",""),*[a for a in e.get("aliases",[]) if isinstance(a,str)]] if False else [e.get("label","")]+([e["match"]["text"]] if e.get("match") else [])
            if not any(fz(y)==fz(n) for y in lab): continue
            if not re.search(rx,(e.get("description") or ""),re.I): continue
            g=J("https://www.wikidata.org/w/api.php",params={"action":"wbgetentities","format":"json","ids":e["id"],"props":"claims"})
            try: f=g["entities"][e["id"]]["claims"][prop][0]["mainsnak"]["datavalue"]["value"]
            except Exception: continue
            from urllib.parse import quote
            return {"url":"https://commons.wikimedia.org/wiki/Special:FilePath/"+quote(f.replace(" ","_"))+"?width=300","src":"wikidata","note":e["id"]+" "+(e.get("description") or ""),"weak":False}
        time.sleep(0.3)
    return None
def commons_logo(n):
    j=J("https://commons.wikimedia.org/w/api.php",params={"action":"query","format":"json","generator":"search","gsrnamespace":6,"gsrsearch":n+" logo","gsrlimit":5,"prop":"imageinfo","iiprop":"url","iiurlwidth":300})
    for p in sorted(((j or {}).get("query",{}).get("pages",{}) or {}).values(),key=lambda p:p.get("index",9)):
        t=p.get("title","")
        if "logo" in t.lower() and all(w in norm(t) for w in nn(camel(n))[:2]) and p.get("imageinfo"):
            return {"url":p["imageinfo"][0].get("thumburl") or p["imageinfo"][0]["url"],"src":"commons","note":t,"weak":True}
    return None
PERS=r"director|producer|writer|screenwriter|creator|filmmaker|author|showrunner|manga|novelist|artist|illustrator|mangaka|cartoonist|composer"
def camel(n): return re.sub(r"(?<=[a-z])(?=[A-Z])"," ",n)
def resolve(n,k):
    r=resolve0(n,k)
    if r: return r
    if k in("tmdb","staff"): return wd(n,r"director|writer|producer|screenwriter|creator|author|manga|artist|novelist|illustrator|cartoonist|filmmaker|television","P18")
    if k=="studio": return wd(n,r"studio|animation|company|anime","P154") or commons_logo(n) or commons_logo(camel(n))
    if k=="publisher":
        b="Planet Manga" if "Panini" in n else n
        return wd(b,r"publish|comics|manga|editor|imprint|company","P154") or commons_logo(b)
    return None
def resolve0(n,k):
    if k=="tmdb":
        tp=tmdb_person(n)
        if tp and not tp["weak"]: return tp
        return wiki(n,PERS) or jikan_person(n)
    if k=="staff":
        a=ani_staff(n)
        if a: return a
        tp=tmdb_person(n)
        if tp and not tp["weak"]: return tp
        return jikan_person(n) or wiki(n,PERS+"|company|publisher|video game|studio|group") or wiki(n,PERS+"|company|group",lang="ja")
    if k=="studio":
        return wiki(n,r"animation|anime|studio|company",extra=(n+" (company)",n+" anime studio",camel(n)+" anime"),core=True) or wiki(camel(n),r"animation|anime|studio|company",extra=(camel(n)+" anime studio",),core=True) or tmdb_company(n)
    if k=="publisher":
        base=re.sub(r"\(.*?\)","",n).strip()
        return wiki(base if "Panini" not in n else "Planet Manga",r"publish|comics|manga|editore|fumett|casa editrice",lang="it",extra=(base,"Planet Manga" if "Panini" in n else base)) or wiki(base,r"publish|comics|manga",extra=(base+" (publisher)",)) or tmdb_company(base)
    return None
res={}; T0=time.time()
for i,(n,d) in enumerate(inp.items()):
    if time.time()-T0>1500: print("tempo esaurito, salto il resto",flush=True); break
    try: r=resolve(n,d["kind"])
    except Exception as e: r=None
    res[n]=r; print("%2d %-38s %s"%(i,n,("OK "+r["src"]+" "+r["note"][:50]) if r else "--"),flush=True)
    time.sleep(0.3)
# merge su Supabase
g=requests.get(U+"/rest/v1/kv?key=eq.mv_credit_photos&select=value",headers=H,timeout=40).json()
cur=g[0]["value"] if g else {"series":{},"anime":{},"manga":{},"films":{}}
ga=requests.get(U+"/rest/v1/kv?key=eq.mv_credit_audit&select=value",headers=H,timeout=40).json()
aud=ga[0]["value"] if ga else {"audit":{}}
found=0; miss=[]
for n,d in inp.items():
    r=res.get(n)
    if r and r.get("url"):
        found+=1
        for c,i in d["targets"]: cur.setdefault(c,{}).setdefault(i,{})[n]=r["url"]
        aud.setdefault("audit",{})[d["kind"]+"|"+n]={"src":r["src"],"note":r["note"],"weak":r["weak"],"n":len(d["targets"])}
    else: miss.append(d["kind"]+"|"+n)
ts=int(time.time()*1000)
cur["ts"]=ts; cur["missing"]=miss; aud["ts"]=ts
P={**H,"Prefer":"return=minimal,resolution=merge-duplicates"}
w1=requests.post(U+"/rest/v1/kv?on_conflict=key",headers=P,json={"key":"mv_credit_photos","value":cur},timeout=60)
w2=requests.post(U+"/rest/v1/kv?on_conflict=key",headers=P,json={"key":"mv_credit_audit","value":aud},timeout=60)
rep={"dbg":dict(list(DBG.items())[:4]),"trovate":found,"mancanti":miss,"http":[w1.status_code,w2.status_code],"weak":[n for n,r in res.items() if r and r["weak"]]}
os.makedirs("data",exist_ok=True); json.dump({"report":rep,"res":res},open("data/credit-missing-report.json","w"),ensure_ascii=False,indent=1)
print(json.dumps(rep,ensure_ascii=False))
