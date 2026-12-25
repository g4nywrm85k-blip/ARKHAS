from lib_sa import *
B='https://www.apple.com'; H=['/sa-en/shop/buy-iphone','/sa-en/shop/buy-ipad','/sa-en/shop/buy-mac','/sa-en/shop/buy-watch','/sa-en/shop/buy-airpods','/sa-en/airpods/','/sa-en/shop/buy-homepod']
P=set()
for h in H:
    r=g(B+h)
    if r is None or r.status_code!=200: print('no',h,r.status_code if r is not None else None); continue
    P|=set(re.findall(r'/sa-en/shop/buy-(?:iphone|ipad|mac|watch|airpods|homepod)/[\w-]+',r.text)); time.sleep(1.3)
P={p for p in P if 'carrier' not in p and 'accessor' not in p}; print(len(P),sorted(P)); R={}
def grab(t,u):
    n=0
    for m in re.finditer(r'\{"sku":"([A-Z0-9]+)","partNumber":"([^"]+)","price":\{"fullPrice":([\d.]+)[^}]*\},"category":"([^"]*)","name":"((?:[^"\\]|\\.)*)"',t):
        nm=html.unescape(json.loads('"'+m[5]+'"')).replace('\xa0',' ').replace('\u2011','-')
        if m[2] not in R: n+=1; R[m[2]]=dict(store='Apple',title='Apple '+nm if not nm.startswith('Apple') else nm,brand='Apple',sku=m[1],mpn=m[2],gtin='',price=m[3],old='',cur='SAR',stock='InStock',stock2='',image='',url=B+u)
    return n
for p in sorted(P):
    r=g(B+p)
    if r is None or r.status_code!=200: print('no',p); continue
    n=grab(r.text,p); im=re.search(r'<meta property="og:image" content="([^"]+)"',r.text)
    for x in R.values():
        if x['url']==B+p and im: x['image']=html.unescape(im[1])
    sub=set(re.findall(re.escape(p)+r'/[\w.%-]+',r.text)); print(p,n,len(sub),sorted(sub)[:2],flush=True); time.sleep(1.3)
    if n==0:
        for s in sorted(sub)[:40]:
            q=g(B+s)
            if q is not None and q.status_code==200: grab(q.text,s)
            time.sleep(1.3)
        print('   after',sum(x['url'].startswith(B+p) for x in R.values()))
R=list(R.values()); os.makedirs('data',exist_ok=True)
with open('data/prices-apple.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),R[:4])
