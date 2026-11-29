import json,re,requests,time,io,os
from PIL import Image
TK="2dca580c2a14b55200e784d157207b4d"
WANT=[("Fear the Walking Dead",2015,"fear_the_walking_dead"),("The Walking Dead: World Beyond",2020,"the_walking_dead_world_beyond"),("Tales of the Walking Dead",2022,"tales_of_the_walking_dead"),("The Walking Dead: Dead City",2023,"the_walking_dead_dead_city"),("The Walking Dead: Daryl Dixon",2023,"the_walking_dead_daryl_dixon"),("The Walking Dead: The Ones Who Live",2024,"the_walking_dead_the_ones_who_live"),("Vikings: Valhalla",2022,"vikings_valhalla")]
def J(u,**p):
    p["api_key"]=TK
    for t in range(3):
        try:
            r=requests.get("https://api.themoviedb.org/3"+u,params=p,timeout=30)
            if r.ok: return r.json()
        except Exception: time.sleep(2)
def img(path,size="original"):
    for t in range(3):
        try:
            r=requests.get("https://image.tmdb.org/t/p/%s%s"%(size,path),timeout=60)
            if r.ok: return Image.open(io.BytesIO(r.content)).convert("RGB")
        except Exception: time.sleep(2)
def poster(path,out):
    im=img(path); 
    if not im: return False
    w,h=im.size; tw=int(h*2/3)
    if w>tw: l=(w-tw)//2; im=im.crop((l,0,l+tw,h))
    elif w<tw: th=int(w*3/2); t=(h-th)//2; im=im.crop((0,t,w,t+th))
    im.resize((780,1170),Image.LANCZOS).save(out,"JPEG",quality=85,optimize=True); return True
def backdrop(path,out):
    im=img(path)
    if not im: return False
    if im.width>1400: im=im.resize((1400,int(im.height*1400/im.width)),Image.LANCZOS)
    w,h=im.size; px=im.load(); f=int(h*0.35); bg=(10,10,26)
    for y in range(h-f,h):
        a=(y-(h-f))/f
        for x in range(w):
            c=px[x,y]; px[x,y]=tuple(int(c[i]*(1-a)+bg[i]*a) for i in range(3))
    im.save(out,"JPEG",quality=85,optimize=True); return True
os.makedirs("covers/serie-tv",exist_ok=True); out={}
for name,yr,slug in WANT:
    j=J("/search/tv",query=name,first_air_date_year=yr) or {}
    c=[x for x in j.get("results",[]) if x["name"].lower()==name.lower()]
    if not c: out[slug]={"errore":"non trovato"}; continue
    tid=sorted(c,key=lambda x:-x.get("popularity",0))[0]["id"]
    d=J("/tv/%s"%tid,language="it-IT"); en=J("/tv/%s"%tid,language="en-US"); cr=J("/tv/%s/aggregate_credits"%tid,language="en-US") or {}
    rt=[x for x in (d.get("episode_run_time") or []) if x]
    seasons=[]
    for x in d["seasons"]:
        if x["season_number"]>=1 and x["episode_count"]>0:
            seasons.append({"n":x["season_number"],"ep":x["episode_count"],"anno":(x.get("air_date") or "")[:4],"trama":x.get("overview") or "","poster":x.get("poster_path")})
    cast=sorted([a for a in cr.get("cast",[])],key=lambda a:(-(1 if a.get("profile_path") else 0)*0,-a.get("total_episode_count",0)))
    cast=[a for a in cast if a.get("profile_path")][:10]
    rec={"tmdb":tid,"titolo":d["name"],"status":d.get("status"),"anno":(d.get("first_air_date") or "")[:4],"fine":(d.get("last_air_date") or "")[:4],"runtime":rt,"trama":d.get("overview") or (en or {}).get("overview"),"generi_it":[g["name"] for g in d.get("genres",[])],"generi_en":[g["name"] for g in (en or {}).get("genres",[])],"creatori":[c["name"] for c in d.get("created_by",[])],"rete":[n["name"] for n in d.get("networks",[])],"stagioni":seasons,"cast":[{"nome":a["name"],"foto":"https://image.tmdb.org/t/p/w185"+a["profile_path"],"ep":a.get("total_episode_count")} for a in cast],"creatori_foto":[],"img":{}}
    for cn in d.get("created_by",[]):
        if cn.get("profile_path"): rec["creatori_foto"].append({"nome":cn["name"],"foto":"https://image.tmdb.org/t/p/w185"+cn["profile_path"]})
    if d.get("poster_path") and poster(d["poster_path"],"covers/serie-tv/series_%s_poster.jpg"%slug): rec["img"]["poster"]=True
    if d.get("backdrop_path") and backdrop(d["backdrop_path"],"covers/serie-tv/series_%s_backdrop.jpg"%slug): rec["img"]["backdrop"]=True
    for s in seasons:
        p=s.pop("poster")
        if p and poster(p,"covers/serie-tv/series_%s_s%d.jpg"%(slug,s["n"])): rec["img"]["s%d"%s["n"]]=True
    out[slug]=rec; time.sleep(0.3)
json.dump(out,open("data/spinoffs.json","w"),ensure_ascii=False,indent=1); print("ok",{k:(v.get("titolo"),v.get("img")) for k,v in out.items()})
