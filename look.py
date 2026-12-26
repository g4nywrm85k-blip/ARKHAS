import re,time,random,sys
sys.path.insert(0,'sa')
from lib_sa import *
ix=locs("https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_index.xml"); print("LOOK index",ix)
P=[]
for x in ix:
    time.sleep(1.5); L=locs(x); print("LOOK",x,len(L),random.sample(L,min(5,len(L))))
    if 'product' in x: P+=L
print("LOOK products",len(P))
for u in random.sample(P or L,6):
    time.sleep(2); r=g(u); t=r.text; print("LOOK",r.status_code,len(t),u); print("LOOK row",row('Mumzworld',u,t))
    s=t.replace('\\"','"')
    for k in ('stock_status','final_price','ld+json','categories_without_path_base'):
        m=re.search(re.escape(k),s); print("LOOK K",k,"|",re.sub(r'\s+',' ',s[max(0,m.start()-80):m.start()+260]) if m else None)
