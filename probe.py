import requests,re,json,bots,collections
S=requests.Session();S.headers.update(bots.HEADERS)
def g(u,**k):
    try:r=S.get(u,timeout=25,**k);return r
    except Exception as e:
        class X:status_code=0;text=str(e)[:150];url=u;headers={}
        return X()
AC=re.compile(r"air.?con|split|\bac\b|مكيف|ton\b|طن|heat ?pump|مضخة حرار|boiler|geyser|سخان|بويلر",re.I)
def rob(b):
    r=g(b+"/robots.txt");t=r.text if r.status_code==200 and "<html" not in r.text[:300].lower() else "";print(" robots",r.status_code,"|",re.sub(r"\s*\n\s*"," ; ",t)[:500])
for b in ["https://store.marji.jo","https://darcomjo.com","https://auxjo.com","https://kettaneh.com.jo","https://rokonbaghdad-jo.com","https://www.ammancart.com","https://www.almarkazeyah.com","https://qasitli.com","https://jordan-em.com","https://kingdomjewel.com.jo","https://diamondstar.jo","https://arabi-mart.com","https://arabimart.jo","https://arabiemart.com","https://www.petra-eng.com.jo","https://jormall.net","https://alezdihar.jo","https://www.generalviva.jo"]:
    print("\n=====",b);h=g(b+"/");print(" home",h.status_code,h.url,len(h.text),re.findall(r"<title[^>]*>(.*?)</title>",h.text,re.S)[:1]);
    if not h.status_code:print("  ",h.text);continue
    rob(b)
    tx=re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>|\s+"," ",h.text,flags=re.S)
    print(" contact",re.findall(r"(?:\+?962|0)[ \-]?[67][\d \-]{7,10}",tx)[:4],"| JOD:",len(re.findall(r"JOD|JD|د\.أ|دينار",tx)),"|",re.findall(r"(?:Street|St\.|شارع|Amman|عمان).{0,60}",tx)[:3])
    p=g(b+"/products.json?limit=250&page=1")
    try:
        a=p.json()["products"];n=len(a);pg=2
        while len(a)%250==0 and a and pg<12:
            q=g(b+f"/products.json?limit=250&page={pg}").json()["products"]
            if not q:break
            a+=q;pg+=1
        m=[x for x in a if AC.search(x["title"]+" "+(x.get("product_type") or ""))]
        print(" SHOPIFY",len(a),"AC-like",len(m),collections.Counter(x.get("product_type") for x in a).most_common(8),"updated",max(x["updated_at"] for x in a)[:10] if a else "")
        for x in m[:14]:v=x["variants"][0];print("   ",v["price"],v["available"],x["vendor"],"|",x["title"][:90],x["updated_at"][:10])
        continue
    except Exception as e:print(" no shopify",p.status_code)
    for u in ("/wp-json/wc/store/v1/products?per_page=100","/wp-json/wc/store/products?per_page=100"):
        p=g(b+u)
        try:
            a=p.json();assert isinstance(a,list);print(" WOO",u,p.headers.get("X-WP-Total"),len(a))
            for x in a[:12]:print("   ",x["prices"]["price"],x["prices"]["currency_code"],x["prices"].get("price_range"),x["is_in_stock"],x["name"][:80],"|",[c["name"] for c in x["categories"]][:2])
            break
        except Exception as e:print(" no woo",p.status_code)
    for u in ("/sitemap.xml","/sitemap_index.xml"):
        p=g(b+u);L=re.findall(r"<loc>\s*(.*?)\s*</loc>",p.text);print(" ",u,p.status_code,len(L),L[:4],[x for x in L if "product" in x][:3])
for u in ["https://store.marji.jo/en/product/gree-clivia-wall-mounted-ac-with-artificial-intelligence-technology","https://kettaneh.com.jo/en/categories/commercial-industrial-air-conditioning-solutions/midea/rac","https://kettaneh.com.jo/en/categories/commercial-industrial-air-conditioning-solutions","https://kettaneh.com.jo/en/categories/commercial-industrial-air-conditioning-solutions/midea/midea-eco-master-split-air-conditioner-1-ton-ai-powered-comfort-effortless-saving-white","https://auxjo.com/product/cx/","https://rokonbaghdad-jo.com/en/category/electric-heaters"]:
    r=g(u);print("\n#####",u,r.status_code,len(r.text));print(" LD",json.dumps(bots._ld_products(r.text),ensure_ascii=False)[:1500]);t=re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>|\s+"," ",r.text,flags=re.S);print(" TXT",re.sub(r"\s+"," ",t)[:2600]);print(" LINKS",sorted(set(re.findall(r'href="([^"]*(?:product|categor)[^"]*)"',r.text)))[:40])
    i=r.text.find("JOD");print(" HTML",re.sub(r"\s+"," ",r.text[max(0,i-1500):i+500]) if i>0 else "")
