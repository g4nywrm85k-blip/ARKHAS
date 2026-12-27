import requests,re,json
H={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
B="https://www.trustenergy-jo.com"
def get(u):
    try: return requests.get(B+u,headers=H,timeout=40)
    except Exception as e: print(u,"ERR",type(e).__name__)
for u in ("/robots.txt","/products.json?limit=250","/wp-json/wc/store/v1/products?per_page=50","/en/collections/ecoflow","/sitemap.xml"):
    r=get(u)
    if r is None: continue
    print("##",u,r.status_code,r.headers.get("content-type","")[:30],len(r.text))
    if u.startswith("/robots"): print(r.text[:700])
    elif "json" in r.headers.get("content-type",""):
        d=r.json(); P=d.get("products",[]) if isinstance(d,dict) else d
        print("products",len(P))
        for p in P[:60]:
            v=(p.get("variants") or [{}])[0]
            print(" ",p.get("title") or p.get("name"),"|",p.get("vendor"),"|",v.get("price"),v.get("compare_at_price"),v.get("available"),"|",p.get("handle"))
    else:
        t=r.text
        print(re.findall(r"<title>(.*?)</title>",t,re.S)[:1], "shopify" if "cdn.shopify" in t else "", re.findall(r"<loc>(.*?)</loc>",t)[:8])
        print([m for m in re.findall(r"/(?:en/)?products?/[\w-]+",t)][:8])
        print(re.findall(r".{60}(?:JOD|JD|د\.ا).{30}",t)[:5])
        for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>',t,re.S)[:3]: print("LD",s[:400])
