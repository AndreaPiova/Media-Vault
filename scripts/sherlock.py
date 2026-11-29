import requests,io,time
from PIL import Image
TK="2dca580c2a14b55200e784d157207b4d"
def J(u,**p):
    p["api_key"]=TK
    return requests.get("https://api.themoviedb.org/3"+u,params=p,timeout=30).json()
path=None;info=None
for kind in ("movie","tv"):
    r=J("/search/"+kind,query="Sherlock: The Abominable Bride")
    for x in r.get("results",[]):
        if "abominable" in (x.get("title") or x.get("name") or "").lower() and x.get("poster_path"): path=x["poster_path"]; info=(kind,x.get("title") or x.get("name"),x.get("release_date")); break
    if path: break
print(info)
im=Image.open(io.BytesIO(requests.get("https://image.tmdb.org/t/p/original"+path,timeout=60).content)).convert("RGB")
w,h=im.size; tw=int(h*2/3)
if w>tw: l=(w-tw)//2; im=im.crop((l,0,l+tw,h))
elif w<tw: th=int(w*3/2); t=(h-th)//2; im=im.crop((0,t,w,t+th))
im.resize((780,1170),Image.LANCZOS).save("covers/serie-tv/series_sherlock_the_abominable_bride.jpg","JPEG",quality=85,optimize=True)
