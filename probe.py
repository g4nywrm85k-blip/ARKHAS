import re,requests,bots,json
def g(u):
    try: return requests.get(u,headers=bots.HEADERS,timeout=25)
    except Exception as e:
        class X: status_code=0; text=type(e).__name__; headers={}
        return X()
for B in ("https://printie3d.com","https://store.jordan-automation.com","https://mikroelectron.com","https://www.mikroelectron.com"):
    print("ZZ=====",B)
    r=g(B+"/robots.txt"); print("ZZ robots",r.status_code,r.text[:900].replace("\n"," ; "))
    for p in ("/wp-json/wc/store/v1/products?per_page=2","/products.json?limit=2","/sitemap.xml","/wp-sitemap.xml","/sitemap_index.xml"):
        x=g(B+p); t=x.text; print("ZZ",p,x.status_code,x.headers.get("content-type"),x.headers.get("x-wp-total"),t.count("<loc>"),t[:350].replace("\n"," "))
x=g("https://printie3d.com/sitemap.xml").text; L=re.findall(r"<loc>(.*?)</loc>",x); S=[u for u in L if "/store/" in u]; print("ZZ store urls",len(S),S[:6])
for u in S[:3]:
    h=g(u).text
    for j in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',h,re.S)[:4]: print("ZZ LD",u[-50:],j[:900])
    print("ZZ parse",[str(p)[:500] for p in bots._ld_products(h)][:2])
