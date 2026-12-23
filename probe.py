import re, json, requests, urllib.robotparser as rp
from concurrent.futures import ThreadPoolExecutor
from bots import HEADERS, _ld_products
D="""www.strapsjo.com www.dna.jo www.cellbay.jo estorejo.com citycenter.jo gts.jo jotechwave.com iservicejo.com officejo.com yellowstore.jo
homeplug.jo newtonstores.com abutawileh.com www.dadagroup.jo ayyadpc.com os-jo.com pccircle.com maysaloon-jo.com midteks.com eagleco.net
www.theprofpc.com wetechjo.com www.youcamjor.com action.jo www.catchyjo.net www.wardmobile.net ammanzone.com garmin.jo www.ammanhardware.com
newvision.jo markat.io albarakasooq.com umniat.com""".split()
def get(u,**k):
    try: return requests.get(u,headers=HEADERS,timeout=25,**k)
    except Exception as e: return type("R",(),{"status_code":e.__class__.__name__,"text":"","url":u,"headers":{},"json":lambda s:None})()
def one(d):
    b="https://"+d; o=[f"\n=== {d}"]
    h=get(b); t=h.text
    o.append(f"home {h.status_code} {h.url} len={len(t)}")
    r=get(b+"/robots.txt"); p=rp.RobotFileParser(); p.parse(r.text.splitlines() if r.status_code==200 else [])
    ok=lambda path: p.can_fetch(HEADERS["User-Agent"],b+path)
    o.append(f"robots {r.status_code} home={ok('/')} products.json={ok('/products.json')} wcapi={ok('/wp-json/wc/store/v1/products')}")
    if ok('/products.json'):
        s=get(b+"/products.json?limit=250")
        try:
            ps=s.json()["products"]; m=get(b+"/meta.json")
            cur=m.json().get("currency") if m.status_code==200 else "?"
            n=len(ps); pg=1
            while len(ps)==250 and pg<40:
                pg+=1; ps=get(b+f"/products.json?limit=250&page={pg}").json().get("products",[]); n+=len(ps)
            o.append(f"SHOPIFY products={n} currency={cur}")
            for x in s.json()["products"][:4]: o.append(f"   {x['variants'][0]['price']} | {x['title'][:80]} | {x.get('product_type')} | avail={x['variants'][0].get('available')}")
            types={}
            for x in s.json()["products"]: types[x.get('product_type')]=types.get(x.get('product_type'),0)+1
            o.append("   types "+str(sorted(types.items(),key=lambda z:-z[1])[:10]))
        except Exception as e: o.append(f"shopify no ({s.status_code})")
    if ok('/wp-json/wc/store/v1/products'):
        s=get(b+"/wp-json/wc/store/v1/products?per_page=20")
        try:
            ps=s.json(); assert isinstance(ps,list) and ps
            o.append(f"WOO total={s.headers.get('X-WP-Total')} cur={ps[0]['prices']['currency_code']}/{ps[0]['prices']['currency_minor_unit']}")
            for x in ps[:4]: o.append(f"   {x['prices']['price']} | {x['name'][:80]} | {[c['name'] for c in x['categories']][:3]} | stock={x['is_in_stock']}")
        except Exception as e: o.append(f"woo no ({s.status_code})")
    s=get(b+"/sitemap.xml"); locs=re.findall(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]]+)",s.text)
    sm=re.findall(r"(?im)^sitemap:\s*(\S+)",r.text) if r.status_code==200 else []
    o.append(f"sitemap {s.status_code} n={len(locs)} first={locs[:3]} last={locs[-2:]} robots-sitemaps={sm[:3]}")
    g=re.search(r'name="generator" content="([^"]+)"',t); o.append("generator "+(g.group(1) if g else "-")+" hints="+",".join(k for k in ["route=product","woocommerce","cdn.shopify","Magento","nopCommerce","__NEXT_DATA__","_next/","odoo","prestashop","JOD","Cloudflare","cf-chl"] if k.lower() in t.lower()))
    tx=re.sub(r"<[^>]+>"," ",re.sub(r"(?s)<(script|style).*?</\1>"," ",t))
    o.append("phones "+str(sorted(set(re.findall(r"(?:\+?962|\b0)[\s\-()]*7[789][\d\s\-]{7,10}|(?:\+?962|\b0)[\s\-(]*\(?0?6\)?[\s\-]?\d[\d\s\-]{6,8}",t)))[:5]))
    a=[m.group(0).strip()[:130] for m in re.finditer(r"[^.\n]{0,60}(?:Street|St\.|Mall|Circle|Complex|شارع|مجمع|الدوار|دوار)[^.\n]{0,60}",tx)]
    o.append("addr "+str([re.sub(r"\s+"," ",x) for x in a[:4]]))
    links=[l for l in re.findall(r'href="([^"#]+)"',t) if re.search(r"product|/p/|item|shop/|collection|categor",l,re.I)]
    o.append("links "+str(sorted(set(links))[:5]))
    return "\n".join(map(str,o))
with ThreadPoolExecutor(12) as e:
    for x in e.map(one,D): print(x)
