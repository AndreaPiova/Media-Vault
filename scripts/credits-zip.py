import traceback,sys
try:
    import json,os,re,io,time,zipfile,unicodedata,html,csv,requests
    from urllib.parse import quote
    U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
    H={"apikey":K,"Authorization":"Bearer "+K,"x-vault-key":V}
    UA={"User-Agent":"MediaVaultBot/1.0 (personal media tracker)"}
    TK="2dca580c2a14b55200e784d157207b4d"
    inp=json.load(open("scripts/credits-zip-input.json",encoding="utf-8")); names=inp["names"]; static=inp["static"]
    def nn(x): return re.sub(r"[^a-z0-9 ]"," ",unicodedata.normalize("NFKD",str(x)).encode("ascii","ignore").decode().lower()).split()
    def fz(x): return " ".join(sorted(re.sub(r"oo|ou","o",re.sub(r"uu","u",w)) for w in nn(x)))
    def J(u,**kw):
        for t in range(2):
            try:
                r=requests.get(u,headers=UA,timeout=10,**kw)
                if r.status_code==429: time.sleep(15); continue
                return r.json() if r.ok else None
            except Exception: time.sleep(2)
    g=requests.get(U+"/rest/v1/kv?key=eq.mv_credit_photos&select=value",headers=H,timeout=40).json()[0]["value"]
    ga=requests.get(U+"/rest/v1/kv?key=eq.mv_credit_audit&select=value",headers=H,timeout=40).json()
    aud=(ga[0]["value"] if ga else {}).get("audit",{})
    have={}
    for n,u in static.items(): have[n]={"url":u,"fonte":"file (TMDB)","stato":"già presente"}
    for cat in ("series","anime","manga","films"):
        for tid,d in (g.get(cat) or {}).items():
            for n,u in d.items():
                if n not in have: have[n]={"url":u,"fonte":"","stato":"già presente"}
    for k,v in aud.items():
        n=k.split("|",1)[1]
        if n in have: have[n]["fonte"]=v.get("src","")+(" - "+v.get("note","") if v.get("note") else ""); have[n]["stato"]="da verificare" if v.get("weak") else have[n]["stato"]
    for n in have:
        if not have[n]["fonte"]:
            u=have[n]["url"]; have[n]["fonte"]="tmdb" if "tmdb" in u else "anilist" if "anilist" in u else "wikipedia/commons" if "wiki" in u else "altro"
    # candidati nuovi per i mancanti
    OK={}
    def probe(k,u):
        try: requests.get(u,headers=UA,timeout=6); OK[k]=True
        except Exception: OK[k]=False
    probe('kitsu','https://kitsu.io/api/edge/people?page[limit]=1')
    print('kitsu raggiungibile:',OK['kitsu'],flush=True)
    def kitsu(n):
        if not OK['kitsu']: return None
        j=J("https://kitsu.io/api/edge/people",params={"filter[name]":n,"page[limit]":6})
        for x in (j or {}).get("data",[]):
            a=x["attributes"]; im=(a.get("image") or {}).get("original")
            if im and fz(a.get("name",""))==fz(n): return {"url":im,"fonte":"Kitsu people: "+a["name"],"pagina":"https://kitsu.app/people/"+str(x["attributes"].get("slug") or x["id"])}
    def wikip(n,lang):
        j=J("https://%s.wikipedia.org/w/api.php"%lang,params={"action":"query","format":"json","generator":"search","gsrsearch":n,"gsrlimit":3,"prop":"pageimages|info","piprop":"thumbnail","pithumbsize":300,"inprop":"url","redirects":1})
        for p in sorted(((j or {}).get("query",{}).get("pages",{}) or {}).values(),key=lambda p:p.get("index",9)):
            t=re.sub(r"\(.*?\)","",p.get("title","")).strip()
            if fz(t)==fz(n) and p.get("thumbnail"): return {"url":p["thumbnail"]["source"],"fonte":"Wikipedia %s: %s"%(lang,p["title"]),"pagina":p.get("fullurl","")}
    def tmdbp(n):
        j=J("https://api.themoviedb.org/3/search/person",params={"api_key":TK,"query":n})
        for x in (j or {}).get("results",[]):
            if fz(x["name"])==fz(n) and x.get("profile_path"): return {"url":"https://image.tmdb.org/t/p/w185"+x["profile_path"],"fonte":"TMDB %s (%s)"%(x["name"],x.get("known_for_department")),"pagina":"https://www.themoviedb.org/person/%d"%x["id"]}
    missing=[n for n in names if n not in have]
    new={}; T0=time.time()
    for n in missing:
        if time.time()-T0>240: print('tempo ricerca esaurito',flush=True); break
        r=None
        for fn in (kitsu,lambda x:wikip(x,"en"),lambda x:wikip(x,"it"),lambda x:wikip(x,"ja"),lambda x:wikip(x,"ko"),lambda x:wikip(x,"zh"),lambda x:wikip(x,"fr"),lambda x:wikip(x,"es"),tmdbp):
            try: r=fn(n)
            except Exception: r=None
            if r: break
            time.sleep(0.3)
        if r: new[n]=r
    def fetch(url):
        for t in range(2):
            try:
                r=requests.get(url,headers=UA,timeout=25)
                if r.ok and r.content: 
                    ct=r.headers.get("content-type","")
                    ext="png" if "png" in ct else "webp" if "webp" in ct else "gif" if "gif" in ct else "svg" if "svg" in ct else "jpg"
                    return r.content,ext
            except Exception: time.sleep(2)
        return None,None
    def safe(n): return re.sub(r"[^\w.\- ()]+","_",n).strip()
    folders={"Creatore serie":"01_serie_creatori","Regista film":"02_film_registi","Autore/creatore anime":"03_anime_autori","Studio anime":"04_anime_studi","Autore manga":"05_manga_autori","Editore manga":"06_manga_editori"}
    from concurrent.futures import ThreadPoolExecutor
    urls={}
    for n in names:
        src=have.get(n) or new.get(n)
        if src: urls[n]=src['url']
    with ThreadPoolExecutor(8) as ex: DL=dict(zip(urls.keys(),ex.map(fetch,urls.values())))
    rows=[]; zf=zipfile.ZipFile("credits-check.zip","w",zipfile.ZIP_DEFLATED)
    for n,d in names.items():
        ruolo=d["ruoli"][0]; fold=folders.get(ruolo,"09_altro")
        src=have.get(n); stato=None
        if src: stato=src["stato"]
        elif n in new: src=new[n]; stato="NUOVA da verificare"
        path=""
        if src:
            b,ext=DL.get(n,(None,None))
            if b:
                sub="00_NUOVE_da_verificare" if n in new and n not in have else fold
                path="%s/%s.%s"%(sub,safe(n),ext); zf.writestr(path,b)
            else: stato=(stato or "")+" (download fallito)"
        else: stato="MANCANTE"
        rows.append({"nome":n,"ruolo":" / ".join(d["ruoli"]),"titoli":"; ".join(sorted(set(d["titoli"]))[:6])+(" …" if len(set(d["titoli"]))>6 else ""),"stato":stato,"fonte":(src or {}).get("fonte",""),"pagina":(src or {}).get("pagina",""),"url":(src or {}).get("url",""),"file":path})
    order={"MANCANTE":0,"NUOVA da verificare":1,"da verificare":2,"già presente":3}
    rows.sort(key=lambda r:(order.get(r["stato"].split(" (")[0],4),r["ruolo"],r["nome"]))
    out=io.StringIO(); w=csv.DictWriter(out,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows); zf.writestr("elenco.csv","\ufeff"+out.getvalue())
    h=["<!doctype html><meta charset=utf-8><title>Credits MediaVault</title><style>body{font:14px system-ui;background:#0f0f1a;color:#e8e8f5}table{border-collapse:collapse;width:100%%}td,th{border-bottom:1px solid #2a2a44;padding:6px;vertical-align:top;text-align:left}img{width:70px;height:100px;object-fit:cover;border-radius:6px;background:#222}.s-MANCANTE{color:#f87171}.s-NUOVA{color:#fbbf24}.s-da{color:#fb923c}.s-già{color:#86efac}a{color:#a78bfa}</style><h2>Foto e loghi credits (%d nomi)</h2><table><tr><th>Immagine<th>Nome<th>Ruolo<th>Titoli<th>Stato<th>Fonte</tr>"%len(rows)]
    for r in rows:
        cls="s-"+r["stato"].split(" ")[0]
        img='<img src="%s" loading=lazy>'%quote(r["file"]) if r["file"] else ""
        pg=('<a href="%s">%s</a>'%(html.escape(r["pagina"]),html.escape(r["fonte"]))) if r["pagina"] else html.escape(r["fonte"])
        h.append("<tr><td>%s<td><b>%s</b><td>%s<td>%s<td class=%s>%s<td>%s</tr>"%(img,html.escape(r["nome"]),html.escape(r["ruolo"]),html.escape(r["titoli"]),cls,html.escape(r["stato"]),pg))
    zf.writestr("index.html","\n".join(h)); zf.close()
    st={}
    for r in rows: st[r["stato"].split(" (")[0]]=st.get(r["stato"].split(" (")[0],0)+1
    print(st, os.path.getsize("credits-check.zip")//1024,"KB")
    json.dump({"stati":st,"nuove":{k:{"fonte":v["fonte"],"pagina":v["pagina"]} for k,v in new.items()}},open("data/credits-zip-report.json","w"),ensure_ascii=False,indent=1)

except Exception:
    open('data/credits-zip-error.txt','w').write(traceback.format_exc()); raise
