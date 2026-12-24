import requests,re,json,bots,collections
S=requests.Session();S.headers.update(bots.HEADERS)
def g(u):
    try:return S.get(u,timeout=25)
    except Exception as e:
        class X:status_code=0;text=str(e)[:200];headers={}
        return X()
r=g("https://kettaneh.com.jo/robots.txt");print("KET ROBOTS",re.sub(r"\n\s*\n","\n","\n".join(l for l in r.text.split("\n") if not l.startswith("#")))[:900])
L=re.findall(r"<loc>\s*(.*?)\s*</loc>",g("https://kettaneh.com.jo/sitemap.xml").text);print(len(L),collections.Counter("/".join(u.split("/")[3:7]) for u in L).most_common(25))
for u in L:
    if "/midea/" in u or "/haier/" in u:print("  ",u)
r=g("https://store.marji.jo/en/product/gree-clivia-wall-mounted-ac-with-artificial-intelligence-technology").text
i=r.find("<h1");print("MARJI",re.sub(r"\s+"," ",r[max(0,i-1500):i+7000]))
print("MARJI JSON",re.findall(r"(?:variants|options|prices)[^<]{0,1200}",r)[:4])
p=g("https://auxjo.com/wp-json/wc/store/v1/products?per_page=100").json();x=[q for q in p if q["name"]=="CX"][0];print("AUX",json.dumps(x)[:3500])
v=g("https://auxjo.com/wp-json/wc/store/v1/products?type=variation&per_page=100");print("AUXV",v.status_code,v.text[:1800])
h=g("https://rokonbaghdad-jo.com/en/category/electric-heaters").text;i=h.find("aiz-card-box");print("ROK",re.sub(r"\s+"," ",h[max(0,i-200):i+3500]))
h=g("https://rokonbaghdad-jo.com/en").text;print("ROKC",sorted(set(re.findall(r'href="(https://rokonbaghdad-jo.com/en/category/[^"]+)"',h))))
print("ROKADDR",re.findall(r"(?:Address|العنوان|location).{0,200}",re.sub(r"<[^>]+>|\s+"," ",h))[:4])
a=[]
for n in range(1,13):
    q=g(f"https://www.ammancart.com/products.json?limit=250&page={n}").json()["products"]
    if not q:break
    a+=q
c=collections.Counter(x["product_type"] for x in a);print("ACART types",c.most_common(90));print(sum(1 for x in a if any(v["available"] for v in x["variants"])),"available of",len(a))
for x in a:
    if x["product_type"] in("Air Conditioners","Water Heaters") or re.search("heat pump|water heater|geyser|boiler",x["title"],re.I):print("  ",x["product_type"],x["variants"][0]["price"],any(v["available"] for v in x["variants"]),x["vendor"],"|",x["title"][:80])
