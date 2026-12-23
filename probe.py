import re, json, requests
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from bots import HEADERS, _ld_products
def get(u,**k):
    try: return requests.get(u,headers=HEADERS,timeout=40,**k)
    except Exception as e: return type("R",(),{"status_code":e.__class__.__name__,"text":"","url":u,"headers":{},"content":b""})()
def text(h):
    s=BeautifulSoup(h,"html.parser"); [x.decompose() for x in s(["script","style","svg"])]; return re.sub(r"\s+"," ",s.get_text(" "))
def contact(d):
    b="https://"+d; o=[f"\n=== {d}"]; h=get(b); s=BeautifulSoup(h.text,"html.parser")
    ls=[]
    for a in s.select("a[href]"):
        if re.search(r"about|contact|location|branch|store|warrant|من.?نحن|اتصل|تواصل|فروع|كفالة",(a["href"]+a.get_text()),re.I) and not re.search(r"product|collections/|instagram|facebook",a["href"]):
            u=a["href"]; u=u if u.startswith("http") else b+("" if u.startswith("/") else "/")+u
            if d.replace("www.","") in u and u not in ls: ls.append(u)
    for u in ls[:5]:
        t=text(get(u).text); hits=[t[max(0,m.start()-90):m.end()+110] for m in re.finditer(r"(?:Street|\bSt\.|Mall|Circle|Building|شارع|مجمع|دوار|authori[sz]ed|official (?:agent|distributor)|registered|وكيل|سجل تجاري)",t,re.I)]
        o.append(f" {u}\n    "+" || ".join(hits[:4]))
    return "\n".join(o)
def ikea(_):
    o=["\n=== ikea"]
    for u in ["https://www.ikea.com/jo/en/cat/products-products/","https://www.ikea.com/jo/en/cat/products-products/?page=2","https://www.ikea.com/jo/en/cat/lighting-li001/?page=2"]:
        r=get(u); s=BeautifulSoup(r.text,"html.parser"); c=s.select("[data-product-number]"); 
        o.append(f"{u} {r.status_code} {len(r.text)} cards={len(c)} attrs={[dict((k,v) for k,v in x.attrs.items() if k.startswith('data-')) for x in c[:2]]}")
        for x in c[:1]: o.append(re.sub(r"\s+"," ",str(x))[:2500])
        m=re.search(r"(\d[\d,]*)\s*(?:items|products|results)",text(r.text)); o.append(str(m and m.group(0)))
    P=[len(re.findall("<loc>",get(f"https://www.ikea.com/sitemaps/prod-en-JO_{i}.xml").text)) for i in range(1,6)]; o.append(str(P))
    c=re.findall(r"<loc>([^<]+)",get("https://www.ikea.com/sitemaps/cat-en-JO_1.xml").text); o.append(f"cats {len(c)} {c[:4]}")
    return "\n".join(o)
def micro(_):
    o=["\n=== micro"]
    r=get("https://newtonstores.com/shop/mlg55nu850b6la-55-lg-nano-4k-uhd-ai-nu85-smart-tv-55-inch-55nu850b6la-14607"); s=BeautifulSoup(r.text,"html.parser")
    o.append(str([re.sub(r"\s+"," ",str(x))[:200] for x in s.select("[itemprop]")][:16])); o.append(str([re.sub(r"\s+"," ",str(x))[:200] for x in s.select(".oe_price,.o_not_available,[class*=stock]")][:6]))
    L=re.findall(r"<loc>([^<]+)",get("https://eagleco.net/sitemap.xml").text); o.append(str(L[100:103]+L[1500:1503])); o.append(json.dumps(_ld_products(get(L[1500]).text))[:1500])
    g=get("https://garmin.jo/p/010-02904-21/"); o.append(json.dumps(_ld_products(g.text))[:900])
    h=get("https://homeplug.jo/en/shop-by-category.html"); o.append(str(sorted(set(re.findall(r'https://homeplug\.jo/en/shop-by-category/[a-z\-]+\.html',h.text)))))
    t=get("https://action.jo/en"); o.append(text(t.text)[-900:]); o.append(str([len(re.findall("<loc>",get(f"https://action.jo/sitemap/en/product-sitemap-{i}.xml").text)) for i in range(1,6)]))
    o.append(re.sub(r"\s+"," ",get("https://www.dadagroup.jo/robots.txt").text)[800:2600])
    n=get("https://newvision.jo/wp-json/wc/store/v1/products?per_page=5&lang=en"); o.append(str([x["name"] for x in n.json()]))
    return "\n".join(o)
J=[(contact,d) for d in "gts.jo wetechjo.com www.catchyjo.net www.wardmobile.net garmin.jo www.strapsjo.com www.ammanhardware.com fotografia-jo.com univisionjo.com www.mediatekjo.com eagleco.net estorejo.com ayyadpc.com citycenter.jo iservicejo.com www.theprofpc.com newtonstores.com action.jo".split()]+[(ikea,0),(micro,0)]
def run(j):
    try: return j[0](j[1])
    except Exception as e: return f"{j[1]} ERR {e!r}"
with ThreadPoolExecutor(10) as e:
    for x in e.map(run,J): print(x)
