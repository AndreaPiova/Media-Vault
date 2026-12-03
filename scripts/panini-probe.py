import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9","Accept":"text/html"}
out={}
for k,u in {"home":"https://theposterdb.com/","search":"https://theposterdb.com/search?term=Vis+a+Vis&section=shows","robots":"https://theposterdb.com/robots.txt","api":"https://theposterdb.com/api/assets/1"}.items():
    try:
        r=requests.get(u,headers=UA,timeout=25); t=r.text
        out[k]={"s":r.status_code,"len":len(t),"server":r.headers.get("server"),"cf":bool(re.search("cloudflare|cf-chl|Just a moment",t[:3000]+str(r.headers),re.I)),"head":t[:250].replace("\n"," "),"posters":re.findall(r'https://theposterdb\.com/api/assets/\d+',t)[:5]}
    except Exception as e: out[k]={"err":str(e)[:120]}
json.dump(out,open("data/tpdb-probe.json","w"),ensure_ascii=False,indent=1); print("ok")
