import re,time,requests,json
from bots import HEADERS
def g(u,**p):
    r=requests.get(u,params=p,headers=HEADERS,timeout=60);time.sleep(1.2)
    m=re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>',r.text,re.S);return json.loads(m[1])["props"]["pageProps"] if m else {}
B="https://arabiemart.com/jo-en/category/"
d=g(B+"electronics")
print([p["productMasterId"][:6] for p in d["products"][:3]],d["slugs"]["pagination"],json.dumps(d["products"][0],ensure_ascii=False)[:900])
for q in({"page":1},{"page":2},{"pageNo":1},{"p":2}):
    x=g(B+"electronics",**q);print(q,[p["productMasterId"][:6] for p in x.get("products",[])[:3]],x.get("page"),flush=True)
for c in d["categories"]:
    try:
        x=g(B+c["linkRewrite"]);print(c["categoryKey"],"|",c["categoryDetails"]["en"]["categoryLabel"],"|",c["enabled"],"|",x["slugs"]["pagination"]["totalRecords"],"|",(x["products"] or [{}])[0].get("productLabel"),flush=True)
    except Exception as e:print(c["categoryKey"],repr(e)[:100])
