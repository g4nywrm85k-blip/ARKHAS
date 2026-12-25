import re,time,requests,json
from bots import HEADERS
def g(u,**p):
    r=requests.get(u,params=p,headers=HEADERS,timeout=60);time.sleep(1.5);return r
for b in("https://arabiemart.com","https://electro-buzz.com","https://www.alnajmalthaaqib.com"):
    print("\n####",b)
    for q in("/robots.txt","/sitemap.xml"):
        try:
            r=g(b+q);print(q,r.status_code,r.text[:1800].replace("\n"," | "))
        except Exception as e:print(q,repr(e)[:200])
for u in("https://electro-buzz.com/products.json?limit=5","https://arabiemart.com/jo-en","https://arabiemart.com/jo-en/product/beko-181-1-5-ton-inverter-air-conditioner-10146541/MPJO0000000606","https://www.alnajmalthaaqib.com/products/tube-200-streamlined"):
    try:
        r=g(u);t=r.text;print("\n##",u,r.status_code,len(t),r.headers.get("content-type"))
        print(re.findall(r'<script type="application/ld\+json">(.{0,900})',t)[:3]);print(re.findall(r'"price[^,]{0,60}',t)[:10]);print(re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>"," ",t,flags=re.S))[:900])
        print(sorted(set(re.findall(r'href="(/jo-en/[^"]+)"',t)))[:60]);print(sorted(set(re.findall(r'https?://[a-z.\-]*(?:api|cdn)[^"\s\\]{0,90}',t)))[:12])
    except Exception as e:print(u,repr(e)[:200])
