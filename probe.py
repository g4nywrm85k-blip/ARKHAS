import re,time,gzip,json,requests
from bots import HEADERS
S={"Jafar Shop":"https://www.jafarshop.com","HUNA":"","Cart":"","Amman Hardware":""}
from stores import STORES
for s in STORES:
    if s["name"] in S:S[s["name"]]=s["base"]
S["Tahboub"]="https://tahboubonline.com"
out=[]
def g(u,**p):
    r=requests.get(u,params=p,headers=HEADERS,timeout=60);time.sleep(1.2);return r
for n,b in S.items():
    try:
        x=g(b+"/robots.txt").text;print("##",n,b,"robots products.json/collections lines:",[l for l in x.splitlines() if re.search("collections|products|json",l)][:25])
        sm=g(b+"/sitemap.xml").text;P=re.findall(r"<loc>([^<]*sitemap_products[^<]*)</loc>",sm);print("product sitemaps",len(P))
        print("page 100:",len(g(b+"/products.json",limit=250,page=100).json().get("products",[])),"page 101:",g(b+"/products.json",limit=250,page=101).status_code)
        t=0
        for u in P:
            if "/ar/" in u or "/en/" in u:continue
            t+=len(re.findall(r"<loc>[^<]*/products/",g(u.replace("&amp;","&")).text))
        print("products in sitemap",t,flush=True)
        C=[]
        for p in range(1,40):
            c=g(b+"/collections.json",limit=250,page=p).json().get("collections",[])
            if not c:break
            C+=c
        print("collections",len(C));out.append({"store":n,"n":t,"collections":[(c["handle"],c["title"],c.get("products_count")) for c in C]})
    except Exception as e:print("ERR",n,repr(e)[:300],flush=True)
json.dump(out,open("cols.json","w"),ensure_ascii=False)
