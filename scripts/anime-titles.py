import json,requests,time
L=json.load(open("scripts/anime-titles-input.json",encoding="utf-8"))
ids=sorted({x["mal"] for x in L if x["mal"]})
Q="query($ids:[Int],$p:Int){Page(page:$p,perPage:50){media(idMal_in:$ids,type:ANIME){idMal title{romaji english native} synonyms seasonYear format}}}"
out={}
for k in range(0,len(ids),50):
    b=ids[k:k+50]
    for t in range(4):
        try:
            r=requests.post("https://graphql.anilist.co",json={"query":Q,"variables":{"ids":b,"p":1}},timeout=40)
            if r.status_code==429: time.sleep(40); continue
            for m in r.json()["data"]["Page"]["media"]: out[m["idMal"]]=m
            break
        except Exception as e: time.sleep(5)
    time.sleep(3)
json.dump(out,open("data/anime-season-titles.json","w"),ensure_ascii=False,indent=0); print(len(out),"/",len(ids))
