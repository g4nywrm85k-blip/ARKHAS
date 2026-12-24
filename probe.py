import os,re,json,collections,requests
os.environ["MINUTES"]="6"
import bots,stores
for n in ("Izzat Marji","AUX Jordan","Kettaneh"):
    s=[x for x in stores.STORES if x["name"]==n][0]
    try:
        r=bots.BOTS[s["bot"]](s);print("\n===",n,len(r))
        for x in r[:45]:print("  ",x["price_jod"],x["old_price_jod"],x["in_stock"],"|",x["title"][:110],"|",x["category"][:40],"|",x["url"][-50:],"|",x["image"][-30:])
    except Exception as e:print("FAIL",n,repr(e)[:400])
S=requests.Session();S.headers.update(bots.HEADERS)
s=[x for x in stores.STORES if x["name"]=="Amman Cart"][0]
r=bots.shopify(s);print("\n=== Amman Cart",len(r),"in stock",sum(x["in_stock"] for x in r));print(json.dumps(r[0],ensure_ascii=False)[:700])
for x in r:
    if re.search(r"gree|midea|heat pump|geyser|water heater",x["title"],re.I):print("  ",x["price_jod"],x["in_stock"],x["title"][:90],"|",x["category"])
for u in ("split-air-conditioners","air-conditioning-and-heating"):
  h=S.get("https://rokonbaghdad-jo.com/en/category/"+u,timeout=40).text;i=h.find("aiz-card-box");j=h.find("aiz-card-box",i+20);print("\nROKCARD",u,len(re.findall("aiz-card-box",h)),re.sub(r"<svg.*?</svg>","",re.sub(r"\s+"," ",h[i:j]),flags=re.S)[1000:6500] if u[0]=="s" else "");print("PAGES",sorted(set(re.findall(r"[?&]page=\d+",h)))[:12],re.findall(r"rokonbaghdad.{0,3}[^<]{0,80}(?:Amman|عمان)[^<]{0,80}",h)[:3],re.findall(r"[^<>]{0,60}(?:Street|شارع)[^<>]{0,60}",h)[:3])
for u in ("https://kettaneh.com.jo/en/categories/commercial-industrial-air-conditioning-solutions/midea/heat-pump","https://kettaneh.com.jo/en/categories/commercial-industrial-air-conditioning-solutions/midea/vrf"):
  t=S.get(u,timeout=40).text;t=re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>|\s+"," ",t,flags=re.S);print("\nKET",u,re.sub(r"\s+"," ",t)[900:3800])
