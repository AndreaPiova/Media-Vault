import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9"}
out={}
for k,u in {"aot1":"https://www.panini.it/shp_ita_it/l-attacco-dei-giganti-1-mgema001isbnr7-it08.html","slam11":"https://www.panini.it/shp_ita_it/slam-dunk-11-mslan011isbn-it08.html"}.items():
    t=requests.get(u,headers=UA,timeout=40).text.replace("\\/","/").replace("&amp;","&")
    imgs=re.findall(r'https://www\.panini\.it/media/catalog/product/[^"\'\s<>\\]+',t)
    seen=[]
    for x in imgs:
        if x not in seen: seen.append(x)
    og=re.findall(r'og:image"[^>]*content="([^"]+)"',t)+re.findall(r'content="([^"]+)"[^>]*og:image',t)
    gal=[m.start() for m in re.finditer(r'mage/gallery/gallery',t)]
    out[k]={"len":len(t),"og":og,"imgs":seen[:25],"gallery_ctx":[t[max(0,g-100):g+600] for g in gal[:1]],"sku":re.findall(r'"sku":"([^"]+)"',t)[:3]}
json.dump(out,open("data/panini-page.json","w"),ensure_ascii=False,indent=1); print("ok")
