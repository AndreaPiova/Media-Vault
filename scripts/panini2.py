import requests,re,json,zipfile,time,os,urllib.parse
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9"}
S=requests.Session(); S.headers.update(UA)
urls=json.load(open("scripts/panini2-input.json",encoding="utf-8"))
def chal(t): return len(t)<8000 and "cookietest" in t
def page(u):
    for t in range(8):
        try:
            r=S.get(u,timeout=40)
            for _ in range(3):
                if r.status_code==200 and chal(r.text):
                    m=re.search(r"decodeURIComponent\('([^']+)'\)",r.text)
                    if not m: break
                    r=S.get("https://www.panini.it"+urllib.parse.unquote(m.group(1)),timeout=40)
                else: break
            if r.status_code==200 and not chal(r.text): return r.text
        except Exception: pass
        time.sleep(8)
zf=zipfile.ZipFile("panini-covers2.zip","w",zipfile.ZIP_DEFLATED); man=[]; mis=[]; t0=time.time()
for nome,u in urls.items():
    if time.time()-t0>1100: mis.append(nome+" (tempo)"); continue
    t=page(u)
    if not t: mis.append(nome+" (pagina non raggiungibile)"); continue
    t=t.replace("\\/","/").replace("&amp;","&")
    og=re.findall(r'og:image"[^>]*content="([^"]+)"',t)+re.findall(r'content="([^"]+)"[^>]*og:image',t)
    c=[x.split("?")[0] for x in og if "media/catalog/product" in x]
    ok=False
    for x in c:
        r=S.get(x,timeout=60)
        if r.status_code==200 and len(r.content)>25000:
            fn="%s/%s.jpg"%(nome.rsplit(" ",1)[0],nome); zf.writestr(fn,r.content); man.append("%s | %s | %s | %d KB"%(fn,u,x,len(r.content)//1024)); ok=True; break
    if not ok: mis.append(nome+" (nessuna immagine nella pagina)")
    time.sleep(2)
zf.writestr("elenco_fonti.txt","\n".join(man)+"\n\nMANCANTI:\n"+"\n".join(mis)); zf.close()
json.dump({"scaricate":len(man),"mancanti":mis},open("data/panini2-report.json","w"),ensure_ascii=False,indent=1); print(len(man),mis)
