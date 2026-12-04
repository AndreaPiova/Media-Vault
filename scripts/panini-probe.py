import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9","Accept":"text/html"}
S=requests.Session(); S.headers.update(UA)
out={}
r=S.get("https://theposterdb.com/posters/2261",timeout=30); open("data/tpdb-media.html","w",encoding="utf-8").write(r.text); out["media"]=[r.status_code,len(r.text)]
ids=re.findall(r'/api/assets/(\d+)',r.text)[:3]; out["assets"]=ids
for i in ids[:2]:
    a=S.get("https://theposterdb.com/api/assets/%s"%i,timeout=30); out["asset"+i]=[a.status_code,a.headers.get("content-type"),len(a.content)]
    b=S.get("https://theposterdb.com/api/assets/%s?thumb=true"%i,timeout=30); out["thumb"+i]=[b.status_code,b.headers.get("content-type"),len(b.content)]
print(out); json.dump(out,open("data/tpdb-probe.json","w"))
