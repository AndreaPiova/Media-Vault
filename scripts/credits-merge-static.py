import json,os,time,requests
U=os.environ["SB_URL"]; K=os.environ["SB_PUBKEY"]; V=os.environ["SB_VAULT_KEY"]
H={"apikey":K,"Authorization":"Bearer "+K,"x-vault-key":V,"Content-Type":"application/json"}
static=json.load(open("scripts/credits-zip-input.json",encoding="utf-8"))["static"]
cur=requests.get(U+"/rest/v1/kv?key=eq.mv_credit_photos&select=value",headers=H,timeout=40).json()[0]["value"]
ser=cur.setdefault("series",{}); aggiunte=0
for tid,d in static.items():
    t=ser.setdefault(tid,{})
    for n,u in d.items():
        if n not in t: t[n]=u; aggiunte+=1
cur["ts"]=int(time.time()*1000)
r=requests.post(U+"/rest/v1/kv?on_conflict=key",headers={**H,"Prefer":"return=minimal,resolution=merge-duplicates"},json={"key":"mv_credit_photos","value":cur},timeout=60)
print("aggiunte",aggiunte,"HTTP",r.status_code,"titoli serie",len(ser))
json.dump({"aggiunte":aggiunte,"http":r.status_code,"titoli_serie":len(ser)},open("data/credits-merge-report.json","w"))
