import re, json, requests
from bots import HEADERS, _ld_products
def get(u,**k):
    try: return requests.get(u,headers=HEADERS,timeout=40,**k)
    except Exception as e: return type("R",(),{"status_code":e.__class__.__name__,"text":repr(e),"url":u,"headers":{}})()
S="https://sik.search.blue.cdtapps.com"
r=get(S+"/robots.txt"); print("sik robots",r.status_code,r.text[:300])
for u in ["/jo/en/product-list-page?category=li001&size=24","/jo/en/product-list-page/more-products?category=li001&start=0&end=24","/jo/en/product-list-page/more-products?category=products&start=0&end=1000","/jo/en/product-list-page/more-products?category=li001&start=0&end=1000"]:
    r=get(S+u); print("SIK",r.status_code,u,len(r.text)); 
    try:
        j=r.json(); print(json.dumps(j)[:1800]); 
        def walk(x):
            if isinstance(x,dict):
                if isinstance(x.get("productWindow"),list): print(" window",len(x["productWindow"]),x.get("productCount"),x.get("total"))
                for v in x.values(): walk(v)
            elif isinstance(x,list):
                for v in x[:2]: walk(v)
        walk(j)
    except Exception as e: print(r.text[:300])
h=get("https://www.ikea.com/jo/en/cat/lighting-li001/").text
i=h.find("productWindow"); print("embedded",i,h[max(0,i-300):i+1200]); print(len(re.findall('data-product-number',h)), re.findall(r'data-category="[^"]+"',h)[:3])
c=re.findall(r"<loc>([^<]+)",get("https://www.ikea.com/sitemaps/cat-en-JO_1.xml").text); print([x for x in c if re.search(r"-[a-z]{2}\d{3}/$",x)])
print(json.dumps(_ld_products(get("https://os-jo.com/gigabyte-z490-aorus-elite-intel-z490-lga-1200-with-direct-12-1-phases-digital-vrm-motherboard").text))[-900:])
for u in ["https://citycenter.jo/lenovo-new-thinkcentre-neo-50t-gen-5-2024-tower-desktop-14gen-intel-core-i5-10-cores-black"]: print(json.dumps(_ld_products(get(u).text))[-700:])
for u in ["https://abutawileh.com/p/hisense-hisense-refrigerator-531l-a-side-by-side-rs3p725nai","https://action.jo/en/product/ac1200-dual-band-wireless-router","https://ayyadpc.com/product/razer-blackshark-v2-x-wired-gaming-headset-green","https://www.theprofpc.com/shop/western-digital-purple-4tb-sata3-hard-drive"]: print(u, json.dumps([p.get("offers") for p in _ld_products(get(u).text)[:1]])[:700])
