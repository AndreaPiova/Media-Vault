import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9","Accept":"text/html,application/xhtml+xml"}
out={}
for k,u in {"home":"https://www.panini.it/","search":"https://www.panini.it/shp_ita_it/catalogsearch/result/?q=attacco+dei+giganti+1","search2":"https://www.panini.it/shp_ita_it/catalogsearch/result/index/?q=attacco%20dei%20giganti","sitemap":"https://www.panini.it/sitemap.xml","robots":"https://www.panini.it/robots.txt"}.items():
    try:
        r=requests.get(u,headers=UA,timeout=25); t=r.text
        out[k]={"s":r.status_code,"len":len(t),"head":t[:300],"prodotti":re.findall(r'https://www\.panini\.it/shp_ita_it/[a-z0-9\-]+\.html',t)[:12],"img":re.findall(r'https://[^"\']+\.(?:jpg|png)',t)[:8]}
    except Exception as e: out[k]={"err":str(e)[:150]}
json.dump(out,open("data/panini-probe.json","w"),ensure_ascii=False,indent=1); print("ok")
