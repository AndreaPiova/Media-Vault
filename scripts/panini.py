import requests,re,json,io,zipfile,time,os
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9"}
DIAG={}
WANT={"attacco-dei-giganti":("Attacco dei Giganti",list(range(1,35))),"slam-dunk":("Slam Dunk",[11]),"one-punch-man":("One Punch Man",[18,27,28,29,30,33]),"spy-x-family":("Spy x Family",[6,10,15])}
import urllib.parse
S=requests.Session(); S.headers.update(UA)
def is_chal(t): return len(t)<8000 and "cookietest" in t
def get(u,**k):
    for t in range(6):
        try:
            r=S.get(u,timeout=40,**k)
            for _ in range(3):
                if r.status_code==200 and is_chal(r.text):
                    m=re.search(r"decodeURIComponent\('([^']+)'\)",r.text)
                    if not m: break
                    r=S.get("https://www.panini.it"+urllib.parse.unquote(m.group(1)),timeout=40)
                else: break
            if r.status_code==200 and not is_chal(r.text): return r
            DIAG.setdefault("pagina:"+u.rsplit("/",1)[-1][:50],[]).append(str(r.status_code)+("c" if is_chal(r.text) else ""))
            time.sleep(6*(t+1))
        except Exception as e:
            DIAG.setdefault("pagina:"+u.rsplit("/",1)[-1][:50],[]).append("ERR"); time.sleep(4)
rep={"sitemap":[], "vicini":{}, "trovati":{}, "mancanti":[]}
idx=get("https://www.panini.it/sitemap.xml"); subs=re.findall(r"<loc>([^<]+)</loc>",idx.text) if idx else []
rep["sitemap"]=subs
urls=set()
for sm in subs:
    r=get(sm)
    if not r: continue
    t=r.text
    # sitemap annidate
    inner=re.findall(r"<loc>([^<]+\.xml)</loc>",t)
    docs=[t]+[ (get(x).text if get(x) else "") for x in inner]
    for d in docs:
        for u in re.findall(r"<loc>([^<]+\.html)</loc>",d): 
            if re.search(r"giganti|slam-dunk|one-punch|spy-x-family",u): urls.add(u)
print(len(urls),"url candidati",flush=True)
rep["candidati"]=sorted(urls)
found={}; alt={}
cand={}
for u in urls:
    slug=u.rsplit("/",1)[1][:-5]
    for key,(nome,vols) in WANT.items():
        pre="l-attacco-dei-giganti" if key=="attacco-dei-giganti" else key
        m=re.match(r"^%s-(\d+)-(m[a-z0-9]+)-it08$"%re.escape(pre),slug)
        if m and int(m.group(1)) in vols: cand.setdefault((key,int(m.group(1))),[]).append((slug,u))
        elif key in slug: rep["vicini"].setdefault(key,[]).append(slug)
def isvar(slug): return bool(re.search(r"(v\d?|cv|c)-it08$",slug))
for k,l in cand.items():
    l=sorted(l,key=lambda x:(isvar(x[0]),x[0]))
    found[k]=l[0][1]; alt[k]=[x[0] for x in l]
rep["alternative"]={"%s %d"%(k[0],k[1]):v for k,v in alt.items()}
def img_of(u):
    r=get(u)
    if not r: return None
    t=r.text.replace("\\/","/").replace("&amp;","&")
    og=re.findall(r'og:image"[^>]*content="([^"]+)"',t)+re.findall(r'content="([^"]+)"[^>]*og:image',t)
    outs=[]
    for x in og:
        if "media/catalog/product" in x:
            b=x.split("?")[0]; outs+=[b,b+"?quality=100&fit=bounds&height=3000&width=3000&canvas=3000:3000",b+"?quality=100&fit=bounds&height=1500&width=1500&canvas=1500:1500",b.replace(".jpg",".JPG")]
    return outs
def dl(u):
    try:
        r=S.get(u,timeout=60)
        DIAG.setdefault(u.split("?")[0].rsplit("/",1)[-1],[]).append("%d %dKB %s"%(r.status_code,len(r.content)//1024,r.headers.get("content-type","")))
        return (r.content,r.headers.get("content-type","")) if r.status_code==200 else (None,"")
    except Exception as e:
        DIAG.setdefault(u.split("?")[0].rsplit("/",1)[-1],[]).append("ERR "+str(e)[:60]); return (None,"")
zf=zipfile.ZipFile("panini-covers.zip","w",zipfile.ZIP_DEFLATED); man=[]
def one(item):
    (key,v),u=item; nome=WANT[key][0]
    time.sleep(1.5)
    c=img_of(u) or []
    for x in dict.fromkeys(c):
        b,ct=dl(x)
        if b and len(b)>25000: return key,v,u,x,b,ct
    return key,v,u,None,None,None
with ThreadPoolExecutor(1) as ex:
    for key,v,u,x,b,ct in ex.map(one,sorted(found.items())):
        nome=WANT[key][0]
        if b:
            ext="png" if "png" in ct else "webp" if "webp" in ct else "jpg"
            fn="%s/%s %02d.%s"%(nome,nome,v,ext); zf.writestr(fn,b); man.append("%s | pagina: %s | immagine: %s | %d KB"%(fn,u,x,len(b)//1024))
            rep["trovati"]["%s %d"%(nome,v)]={"img":x,"pagina":u,"alternative":alt.get((key,v))}
        else: rep["mancanti"].append("%s %d (pagina trovata ma senza immagine: %s)"%(nome,v,u))
for key,(nome,vols) in WANT.items():
    for v in vols:
        if (key,v) not in found: rep["mancanti"].append("%s %d (pagina non trovata nel sito)"%(nome,v))
zf.writestr("elenco_fonti.txt","\n".join(man)); zf.close()
rep["diag"]={k:v for k,v in DIAG.items()}
os.makedirs("data",exist_ok=True); json.dump(rep,open("data/panini-report.json","w"),ensure_ascii=False,indent=1)
print(len(rep["trovati"]),"scaricate;",len(rep["mancanti"]),"mancanti; zip",os.path.getsize("panini-covers.zip")//1024,"KB")
