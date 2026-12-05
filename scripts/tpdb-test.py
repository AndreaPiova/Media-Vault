import os,json,requests,time
U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
out={}
def call(name,params):
    t=time.time()
    try:
        r=requests.get(U+"/functions/v1/tpdb",params=params,headers={"apikey":K,"x-vault-key":V},timeout=90)
        j=r.json()
        out[name]={"status":r.status_code,"sec":round(time.time()-t,1),"match":j.get("match"),"n":len(j.get("posters",[])),"scartati":j.get("scartati"),"tried":j.get("tried"),"dbg":(j.get("dbg") or [])[:14],"err":j.get("error"),"dim":[(p["w"],p["h"]) for p in j.get("posters",[])[:5]],"cand":(j.get("candidates") or [])[:3]}
    except Exception as e: out[name]={"err":str(e)[:200]}
call("aot_giapponese",{"q":"Shingeki no Kyojin","type":"shows","tmdb":"1429","tt":"tv","year":"2013"})
call("aot_solo_giapponese_senza_tmdb",{"names":"進撃の巨人|Attack on Titan","type":"shows"})
call("inception",{"q":"Inception","type":"movies","tmdb":"27205","tt":"movie","year":"2010"})
call("nome_inesistente",{"q":"zzzxqq titolo inesistente","type":"shows"})
json.dump(out,open("data/tpdb-fn-test.json","w"),ensure_ascii=False,indent=1); print("ok")
