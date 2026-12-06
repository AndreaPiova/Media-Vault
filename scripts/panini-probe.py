import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"en-US,en;q=0.9","Accept":"text/html"}
S=requests.Session(); S.headers.update(UA)
out={}
for k,u in {"season":"https://theposterdb.com/posters/2117200","season5":"https://theposterdb.com/posters/2125297"}.items():
    r=S.get(u,timeout=30); open("data/tpdb-%s.html"%k,"w",encoding="utf-8").write(r.text); out[k]=[r.status_code,len(r.text),r.text.count("hovereffect"),r.text.count("data-poster-id"),r.text.count("images.theposterdb.com")]
print(out); json.dump(out,open("data/tpdb-probe.json","w"))
