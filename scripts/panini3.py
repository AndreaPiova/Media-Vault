import requests,zipfile,json,time
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Referer":"https://www.panini.it/"}
S=requests.Session(); S.headers.update(UA)
L={"Attacco dei Giganti 03":["mgema003isbnr5","mgema003isbnr6","mgema003isbnr4","mgema003isbnr3"],"Attacco dei Giganti 06":["mgema006isbnr5","mgema006isbnr6","mgema006isbnr4"],"Attacco dei Giganti 12":["mgema012isbnr3","mgema012isbnr4","mgema012isbnr2"],"Attacco dei Giganti 15":["mgema015isbnr3","mgema015isbnr4","mgema015isbnr2"],"Attacco dei Giganti 21":["mgema021isbn","mgema021isbnr","mgema021isbnr2"],"Attacco dei Giganti 22":["mgema022isbnr2","mgema022isbnr3","mgema022isbnr"],"Attacco dei Giganti 26":["mgema026r","mgema026isbn","mgema026"],"Attacco dei Giganti 27":["mgema027isbnr","mgema027isbn","mgema027isbnr2"],"Attacco dei Giganti 32":["mgema032isbnr","mgema032isbn","mgema032r"],"Attacco dei Giganti 33":["mgema033isbn","mgema033isbnr","mgema033"],"Attacco dei Giganti 34":["mgema034","mgema034isbn","mgema034isbnr"],"One Punch Man 30":["mmaon051","mmaon051isbn","mmaon051r"]}
zf=zipfile.ZipFile("panini-covers3.zip","w",zipfile.ZIP_DEFLATED); man=[]; mis=[]; log={}
for nome,codes in L.items():
    done=False
    for c in codes:
        for case in (str.lower,str.upper):
            cc=case(c); u="https://www.panini.it/media/catalog/product/%s/%s/%s_0.jpg"%(cc[0],cc[1],cc)
            try:
                r=S.get(u,timeout=60)
                log.setdefault(nome,[]).append("%s %d %dKB"%(u.rsplit('/',1)[-1],r.status_code,len(r.content)//1024))
                if r.status_code==200 and len(r.content)>25000 and "image" in r.headers.get("content-type",""):
                    zf.writestr("%s/%s.jpg"%(nome.rsplit(" ",1)[0],nome),r.content); man.append("%s | %s | %d KB"%(nome,u,len(r.content)//1024)); done=True; break
            except Exception as e: log.setdefault(nome,[]).append("ERR")
        if done: break
    if not done: mis.append(nome)
zf.writestr("elenco_fonti.txt","\n".join(man)+"\n\nMANCANTI:\n"+"\n".join(mis)); zf.close()
json.dump({"scaricate":len(man),"mancanti":mis,"log":log},open("data/panini3-report.json","w"),ensure_ascii=False,indent=1); print(len(man),mis)
