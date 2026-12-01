import requests,re,json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"it-IT,it;q=0.9"}
out={}
for k,u in {"aot3":"https://www.panini.it/shp_ita_it/l-attacco-dei-giganti-3-mgema003isbnr5-it08.html","aot34":"https://www.panini.it/shp_ita_it/l-attacco-dei-giganti-34-mgema034-it08.html","opm30":"https://www.panini.it/shp_ita_it/one-punch-man-30-mmaon051-it08.html"}.items():
    rr=requests.get(u,headers=UA,timeout=40); t=rr.text.replace("\\/","/").replace("&amp;","&")
    imgs=re.findall(r'https://www\.panini\.it/media/catalog/product/[^"\'\s<>\\]+',t)
    seen=[]
    for x in imgs:
        if x not in seen: seen.append(x)
    og=re.findall(r'og:image"[^>]*content="([^"]+)"',t)+re.findall(r'content="([^"]+)"[^>]*og:image',t)
    gal=[m.start() for m in re.finditer(r'mage/gallery/gallery',t)]
    out[k]={"len":len(t),"og":og,"imgs":seen[:25],"gallery_ctx":[],"status":rr.status_code,"head":t[:2400],"anyimg":re.findall(r"https?://[^\"\'\s<>]+\.(?:jpg|jpeg|png|webp)",t)[:15],"sku":re.findall(r'"sku":"([^"]+)"',t)[:3]}
json.dump(out,open("data/panini-page.json","w"),ensure_ascii=False,indent=1); print("ok")
