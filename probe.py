import re,requests,bots,json
def g(u):
    try: return requests.get(u,headers=bots.HEADERS,timeout=25)
    except Exception as e:
        class X: status_code=0; text=type(e).__name__; headers={}; url=u
        return X()
for B in ("https://amman3d.com","https://www.amman3d.com","https://3dio.jo","https://3d-io.com","https://3dio-jo.com","https://www.3dio.store","https://3diojo.com"):
    r=g(B); t=re.search(r"<title[^>]*>(.*?)</title>",r.text,re.S); print("ZZ=====",B,r.status_code,r.url,t and t[1].strip()[:90])
    if r.status_code in(0,404): continue
    x=g(B+"/robots.txt"); print("ZZ robots",x.status_code,x.text[:600].replace("\n"," ; "))
    if r.status_code!=200: continue
    print("ZZ text",re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>"," ",r.text,flags=re.S))[:500])
    for p in ("/wp-json/wc/store/v1/products?per_page=5","/products.json?limit=3","/sitemap.xml","/wp-sitemap.xml"):
        y=g(B+p); print("ZZ",p,y.status_code,y.headers.get("content-type"),y.headers.get("x-wp-total"),y.text.count("<loc>"),y.text[:300].replace("\n"," "))
        if "json" in p and y.status_code==200 and y.text[:1] in "[{":
            d=json.loads(y.text); d=d if isinstance(d,list) else d.get("products",[])
            for q in d[:5]: print("ZZ   ",q.get("name") or q.get("title"),(q.get("prices") or {}).get("price"),(q.get("prices") or {}).get("currency_code"),[v.get("price") for v in q.get("variants",[])[:3]] if isinstance(q.get("variants"),list) and q.get("variants") and "price" in q["variants"][0] else "")
