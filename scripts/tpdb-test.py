import os,json,requests,time
U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
out={}
def call(name,params,key=True):
    h={"apikey":K}
    if key: h["x-vault-key"]=V
    t=time.time()
    try:
        r=requests.get(U+"/functions/v1/tpdb",params=params,headers=h,timeout=60)
        try: j=r.json()
        except Exception: j={"raw":r.text[:300]}
        out[name]={"status":r.status_code,"sec":round(time.time()-t,1),"match":j.get("match"),"n":len(j.get("posters",[])) if isinstance(j,dict) else None,"error":j.get("error") if isinstance(j,dict) else None,"raw":j.get("raw") if isinstance(j,dict) else None,"primi":[{k:p[k] for k in("id","title","by","kind","thumb")} for p in (j.get("posters") or [])[:6]],"cand":(j.get("candidates") or [])[:4]}
    except Exception as e: out[name]={"err":str(e)[:200]}
call("fargo",{"q":"Fargo","type":"shows","year":"2014"})
call("inception",{"q":"Inception","type":"movies","year":"2010"})
call("aot",{"q":"Attack on Titan","type":"shows"})
call("senza_chiave",{"q":"Fargo","type":"shows"},key=False)
json.dump(out,open("data/tpdb-fn-test.json","w"),ensure_ascii=False,indent=1); print("ok")
