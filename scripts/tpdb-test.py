import os,json,requests,io
from PIL import Image
U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
out={}
j=requests.get(U+"/functions/v1/tpdb",params={"q":"Fargo","type":"shows","year":"2014"},headers={"apikey":K,"x-vault-key":V},timeout=60).json()
ps=j["posters"][:3]
for p in ps:
    for nome,u in (("thumb",p["thumb"]),("full",p["full"])):
        try:
            r=requests.get(u,headers={"Origin":"https://andreapiova.github.io","User-Agent":"Mozilla/5.0"},timeout=60)
            try: sz=Image.open(io.BytesIO(r.content)).size
            except Exception: sz=None
            out[p["id"]+"_"+nome]={"url":u[:110],"status":r.status_code,"bytes":len(r.content),"size":sz,"acao":r.headers.get("access-control-allow-origin"),"ct":r.headers.get("content-type")}
        except Exception as e: out[p["id"]+"_"+nome]={"err":str(e)[:100]}
json.dump(out,open("data/tpdb-fn-test.json","w"),ensure_ascii=False,indent=1); print("ok")
