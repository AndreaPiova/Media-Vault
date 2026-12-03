import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9","Accept":"text/html"}
S=requests.Session(); S.headers.update(UA)
out={}
for k,u in {"shows":"https://theposterdb.com/search?term=Fargo&section=shows","movies":"https://theposterdb.com/search?term=Inception&section=movies","anime":"https://theposterdb.com/search?term=Attack+on+Titan&section=shows"}.items():
    r=S.get(u,timeout=30); open("data/tpdb-%s.html"%k,"w",encoding="utf-8").write(r.text); out[k]=[r.status_code,len(r.text)]
print(out)
