import os,sys,csv,glob,collections,requests,run,bots
os.environ["MINUTES"]="6"
for u in ("https://volumejo.com","https://www.volume-jo.com","https://volumeshop-jo.com","https://volumestore.jo","https://volumejordan.com","https://volume-store.com"):
    try:
        x=requests.get(u,headers=bots.HEADERS,timeout=12); import re; t=re.search(r"<title[^>]*>(.*?)</title>",x.text,re.S); print("VOL",u,x.status_code,x.url,t and t[1].strip()[:90])
    except Exception as e: print("VOL",u,type(e).__name__)
sys.argv=["run.py","Brandat","Brand VIP"]; run.main()
for f in glob.glob("data/prices-*.csv"):
    R=list(csv.DictReader(open(f)))
    for s in ("Brandat","Brand VIP"):
        v=[r for r in R if r["store"]==s]; print("ST",s,len(v),"stock",sum(str(r["in_stock"]).lower() in("true","1") for r in v),"img",sum(bool(r["image"]) for r in v),"gtin",sum(bool(r["gtin"]) for r in v))
        for r in v[::max(1,len(v)//14)][:14]: print("   ",r["title"][:70],"|",r["variant"][:20],r["price_jod"],r["old_price_jod"],r["category"][:50])
