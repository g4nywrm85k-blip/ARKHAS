import re,requests,bots,json,time
def g(u):
    try: return requests.get(u,headers=bots.HEADERS,timeout=25)
    except Exception as e:
        class X: status_code=0; text=type(e).__name__; headers={}; url=u
        return X()
x=g("https://www.amman3d.com/store-products-sitemap.xml").text; L=re.findall(r"<loc>(.*?)</loc>",x); print("ZZ amman3d",len(L),L[:4])
st={"name":"Amman 3D","base":"https://www.amman3d.com","own_brand":True}
n=0
for u in L[::max(1,len(L)//45)][:45]:
    r=g(u); row=bots._page_row(st,u,r.text); print("ZZ A",r.status_code,(row["title"][:75],row["price_jod"],row["in_stock"],bool(row["image"]),row["category"][:20]) if row else ("none",u[-60:])); time.sleep(.5)
print("ZZ LD",[json.dumps(p,ensure_ascii=False)[:700] for p in bots._ld_products(g(L[0]).text)][:1])
B="https://store.3dio.io"; r=g(B); print("ZZ=== 3dio",r.status_code,r.url,re.findall(r"<title[^>]*>(.*?)</title>",r.text,re.S)[:1]); print("ZZ rob",g(B+"/robots.txt").status_code,g(B+"/robots.txt").text[:700].replace("\n"," ; "))
print("ZZ text",re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>"," ",r.text,flags=re.S))[:900])
for p in ("/wp-json/wc/store/v1/products?per_page=8","/products.json?limit=8","/sitemap.xml","/wp-sitemap.xml"):
    y=g(B+p); print("ZZ",p,y.status_code,y.headers.get("content-type"),y.headers.get("x-wp-total"),y.text.count("<loc>"),y.text[:250].replace("\n"," "))
    if "json" in p and y.status_code==200 and y.text[:1] in "[{":
        d=json.loads(y.text); d=d if isinstance(d,list) else d.get("products",[])
        for q in d: print("ZZ   ",q.get("name") or q.get("title"),(q.get("prices") or {}).get("price"),(q.get("prices") or {}).get("currency_code"),[v.get("price") for v in q.get("variants",[])[:2] if isinstance(v,dict)])
