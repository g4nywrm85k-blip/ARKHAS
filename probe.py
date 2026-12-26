import requests,re,time,json
H={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
def get(u,**k):
    try: return requests.get(u,headers=H,timeout=40,**k)
    except Exception as e: return None
def text(h): return re.sub(r"\s+"," ",re.sub(r"<(script|style).*?</\1>|<[^>]+>"," ",h,flags=re.S))
B="yellowstore.jo platinum.jo alaryanmobile.com jarirstore.com ammarmobile.com bmsmena.com almohanadtech.com nasertech.com compujordan.com gds.jo cse.jo www.macfront.com whiteangeljo.com mcc-jo.com pro4card.com abulawi.com".split()
for d in B:
    b="https://"+d; print("\n=====",d)
    home=get(b+"/"); h=home.text if home is not None else ""
    t=text(h)
    print(" addr:",[t[max(0,m.start()-50):m.end()+60] for m in list(re.finditer(r"Amman|Irbid|Zarqa|عمان|عمّان|إربد",t))[-2:]])
    print(" tel:",sorted(set(re.findall(r"(?:\+?962|\b0)[ -]?(?:7[789]|6)[ -]?\d{3}[ -]?\d{3,4}",t)))[:3])
    for name,u in (("shopify","/products.json?limit=3"),("woo","/wp-json/wc/store/v1/products?per_page=3")):
        r=get(b+u); 
        if r is not None and r.ok and r.headers.get("content-type","").startswith("application/json"):
            j=r.json(); p=j.get("products") if isinstance(j,dict) else j
            if name=="shopify": print(" SHOPIFY",[(x["title"][:40],x["variants"][0]["price"]) for x in p])
            else: print(" WOO total",r.headers.get("x-wp-total"),[(x["name"][:40],x["prices"]["price"],x["prices"]["currency_code"],x["prices"]["currency_minor_unit"]) for x in p])
        time.sleep(1)
    rob=get(b+"/robots.txt"); rt=rob.text if rob is not None and rob.ok else ""
    print(" robots:",[l for l in rt.splitlines() if re.match(r"(?i)(sitemap|crawl-delay)",l)][:4])
    sm=[l.split(":",1)[1].strip() for l in rt.splitlines() if l.lower().startswith("sitemap")] or [b+"/sitemap.xml",b+"/index.php?route=extension/feed/google_sitemap"]
    for s in sm[:3]:
        r=get(s)
        if r is None: continue
        loc=re.findall(r"<loc>\s*(.*?)\s*</loc>",r.text)
        print(" map",s,r.status_code,len(loc),loc[:2],loc[len(loc)//2:len(loc)//2+3])
        if len(loc)>20:
            u=loc[len(loc)//2].replace("&amp;","&").replace("<![CDATA[","").replace("]]>","")
            p=get(u)
            if p is not None: print("  page",p.status_code,"ld:",re.findall(r'"price"\s*:\s*"?[\d.]+',p.text)[:3],"meta:",re.findall(r'(?:price:amount|itemprop="price")[^>]{0,40}',p.text)[:2])
            break
    for k in ('class="product-layout','class="product-thumb',"product-card","product-item"):
        if k in h: print(" card",k,h.count(k))
    time.sleep(1)
