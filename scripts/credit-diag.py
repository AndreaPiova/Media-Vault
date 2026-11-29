import requests, json, time
out={}
tests={"tmdb":"https://api.themoviedb.org/3/search/person?api_key=2dca580c2a14b55200e784d157207b4d&query=Eiichiro+Oda",
"wiki":"https://en.wikipedia.org/w/api.php?action=query&format=json&generator=search&gsrsearch=Eiichiro+Oda&gsrlimit=2&prop=pageimages&piprop=thumbnail&pithumbsize=300",
"jikan":"https://api.jikan.moe/v4/people?q=Eiichiro+Oda&limit=2",
"anilist_get":"https://graphql.anilist.co"}
for k,u in tests.items():
    t=time.time()
    try:
        r=requests.get(u,headers={"User-Agent":"MediaVaultBot/1.0 (personal media tracker)"},timeout=20); out[k]={"s":r.status_code,"t":round(time.time()-t,1),"b":r.text[:250]}
    except Exception as e: out[k]={"err":str(e)[:200],"t":round(time.time()-t,1)}
try:
    r=requests.post("https://graphql.anilist.co",json={"query":"query{Staff(search:\"Eiichiro Oda\"){name{full} image{large}}}"},timeout=20); out["anilist"]={"s":r.status_code,"b":r.text[:250]}
except Exception as e: out["anilist"]={"err":str(e)[:200]}
json.dump(out,open("data/credit-diag.json","w"),indent=1,ensure_ascii=False); print(out)
