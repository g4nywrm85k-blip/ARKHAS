import re,time,requests
from bots import HEADERS
def g(u):
    time.sleep(2)
    try: r=requests.get(u,headers=HEADERS,timeout=40)
    except Exception as e: print("LOOK",u,repr(e)[:200]); return ""
    print("LOOK",r.status_code,len(r.text),u); return r.text
for l in g("https://www.mumzworld.com/robots.txt").splitlines(): print("LOOK R",l[:200])
t=g("https://www.mumzworld.com/sa-en/c/toys-learning").replace('\\"','"')
for k in ("total_count","page_info","total_pages","current_page","page_size","children","rel=\"next\"","?page=","?p=","load more","pageSize"):
    for m in list(re.finditer(re.escape(k),t,re.I))[:3]: print("LOOK K",k,"|",re.sub(r"\s+"," ",t[max(0,m.start()-100):m.start()+200]))
L=sorted(set(re.findall(r'/sa-en/c?/?[a-z0-9\-/]+',t))); print("LOOK links",len(L),L[:150])
sku=lambda t:re.findall(r'"sku":"([^"]+)","small_image"',t.replace('\\"','"'))
a=sku(t)
for q in ("?page=2","?p=2"): b=sku(g("https://www.mumzworld.com/sa-en/c/toys-learning"+q)); print("LOOK same",q,len(a),len(b),len(set(a)&set(b)))
for u in ("https://www.mumzworld.com/sitemap.xml","https://www.mumzworld.com/sa-en/sitemap.xml"):
    x=g(u); print("LOOK S",re.findall(r"<loc>(.*?)</loc>",x)[:40])
