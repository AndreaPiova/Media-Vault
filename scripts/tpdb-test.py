import os,json,requests,time
U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
out={}
def call(name,params):
    t=time.time()
    try:
        r=requests.get(U+"/functions/v1/tpdb",params=params,headers={"apikey":K,"x-vault-key":V},timeout=90)
        j=r.json()
        out[name]={"status":r.status_code,"sec":round(time.time()-t,1),"match":j.get("match"),"n":len(j.get("posters",[])),"scartati":j.get("scartati"),"tried":j.get("tried"),"dbg":(j.get("dbg") or [])[:14],"trovati":j.get("trovati"),"pagina":{k:v for k,v in (j.get("pagina") or {}).items() if k!="campione"},"campione":(j.get("pagina") or {}).get("campione","")[:700],"err":j.get("error"),"dim":[(p["w"],p["h"]) for p in j.get("posters",[])[:5]],"cand":(j.get("candidates") or [])[:3]}
    except Exception as e: out[name]={"err":str(e)[:200]}
call("fargo_stagione_1",{"q":"Fargo","type":"shows","tmdb":"60622","tt":"tv","year":"2014","season":"1"})
time.sleep(4)
call("fargo_serie_intera",{"q":"Fargo","type":"shows","tmdb":"60622","tt":"tv","year":"2014"})
json.dump(out,open("data/tpdb-fn-test.json","w"),ensure_ascii=False,indent=1); print("ok")
