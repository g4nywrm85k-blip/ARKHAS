import re,html,json,gzip,requests,time,random,csv,os,datetime
from concurrent.futures import ThreadPoolExecutor as T
from bots import HEADERS,_ld_products
random.seed(7); START=time.time(); CAP=62*60; GAP=1.25
def g(u,**k):
    for i in range(3):
        try:
            r=requests.get(u,headers=HEADERS,timeout=40,**k)
            if r.status_code not in (429,500,502,503,504): return r
        except Exception: pass
        time.sleep(15*(i+1))
def locs(u):
    r=g(u)
    if r is None or r.status_code!=200: return []
    b=r.content
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    return [html.unescape(x) for x in re.findall(r'<loc>\s*(.*?)\s*</loc>',b.decode('utf8','replace'))]
def tree(u):
    o=[]
    for x in locs(u): o+= tree(x) if '.xml' in x else [x]
    return o
def row(n,u,t):
    p=(_ld_products(t) or [None])[0]
    m=lambda k:(re.search(r'<meta[^>]+property="product:'+k+r'"[^>]+content="([^"]*)"',t) or [0,''])[1]
    if not p: return None
    f=p.get('offers') or {}
    if isinstance(f,list): f=f[0] if f else {}
    b=p.get('brand'); b=b.get('name') if isinstance(b,dict) else b
    lp=re.search(r'"price":\s*"([\d.]+)",\s*"priceCurrency":\s*"SAR",\s*"priceType":\s*"https://schema.org/ListPrice"',t)
    return dict(store=n,title=html.unescape(str(p.get('name') or '')),brand=b or '',sku=p.get('sku') or '',mpn=p.get('mpn') or '',gtin=p.get('gtin') or p.get('gtin13') or p.get('gtin12') or '',price=f.get('price') or f.get('lowPrice') or m('price:amount'),old=lp[1] if lp else '',cur=f.get('priceCurrency') or m('price:currency'),stock=str(f.get('availability') or '').split('/')[-1],stock2=m('availability'),image=(p.get('image') if isinstance(p.get('image'),str) else (p.get('image') or [''])[0]),url=u)
def read(n,U):
    U=list(dict.fromkeys(U)); print(n,'to read',len(U),flush=True); R=[]; bad={}; nold=0
    for i,u in enumerate(U):
        if time.time()-START>CAP: print(n,'time up at',i,flush=True); break
        s=time.time(); r=g(u)
        if r is None: bad['none']=bad.get('none',0)+1
        elif r.status_code!=200:
            bad[r.status_code]=bad.get(r.status_code,0)+1
            if r.status_code==403 and bad[403]>5: print(n,'blocked, stop',flush=True); break
        else:
            q=None
            try: q=row(n,u,r.text)
            except Exception as e: bad[type(e).__name__]=bad.get(type(e).__name__,0)+1
            if q: R.append(q)
            else:
                nold+=1
                if nold<=2:
                    t=r.text; print('NOLD',n,u,len(t),re.findall(r'<title>(.*?)</title>',t)[:1],re.findall(r'<meta[^>]+(?:og:|price)[^>]*>',t)[:8])
                    for k in list(re.finditer(r'(?i)(sar|ريال|ر\.س|price|"sku|barcode|ean)',t))[:400:25]: print('    ',repr(t[max(0,k.start()-80):k.start()+120]))
        time.sleep(max(0,GAP-(time.time()-s)))
    print(n,'read',len(R),'no data',nold,'bad',bad,round(time.time()-START),'s',flush=True); return R
def almanea():
    U=set()
    for x in locs('https://www.almanea.sa/index_sitemap.xml'):
        if re.search(r'-c-\d+-',x): U|={u for u in locs(x) if '/en/product/' in u}
    U=sorted(U); random.shuffle(U); return read('Almanea',U)
def khun():
    U=[u for u in locs('https://www.alkhunaizan.sa/sitemap_en.xml') if re.search(r'-p-|/product',u)]
    print('Alkhunaizan',len(U),U[:3]); random.shuffle(U); return read('Alkhunaizan',U)
def zag():
    U=tree('https://zagzoog.com/sitemap.xml'); P=[u for u in U if 'product' in u]; E=[u for u in P if '/en/' in u] or P
    print('Zagzoog',len(U),len(P),len(E),E[:2],U[:3]); random.shuffle(E); return read('Zagzoog',E)
def extra():
    A=[]
    for x in locs('https://www.extra.com/en-sa/sitemap.xml'):
        if '/Product-' in x: A+=locs(x)
    A=[a for a in dict.fromkeys(A) if not re.search(r'/p/MP',a)]
    W=re.compile(r'/en-sa/(mobiles-tablets/(mobiles|tablets|wearable)|computer/laptops|tv|television|electronics?|video|large-appliances|home-appliances|white|major|refriger|washer|air-cond|gaming|electronic-games/consoles?|small-appliances/(food|home-env))',re.I)
    B=[a for a in A if W.search(a)]; C=[a for a in A if a not in set(B)]
    from collections import Counter
    print('eXtra own items',len(A),'wanted',len(B),Counter('/'.join(a.split('/en-sa/')[-1].split('/')[:2]) for a in A).most_common(60))
    big=[a for a in B if not re.search(r'small-appliances',a)]; small=[a for a in B if a not in set(big)]
    random.shuffle(big); random.shuffle(small); return read('eXtra',big+small+C[:0])
def red():
    R=[]
    for i in range(1,8):
        p=g(f'https://redsea.com/en/products.json?limit=250&page={i}').json()['products']
        if not p: break
        for q in p:
            for v in q['variants']: R.append(dict(store='Redsea',title=q['title']+('' if v['title']=='Default Title' else ' '+v['title']),brand=q['vendor'],sku=v.get('sku') or '',mpn='',gtin=v.get('barcode') or '',price=v['price'],old=v.get('compare_at_price') or '',cur='SAR',stock='InStock' if v.get('available') else 'OutOfStock',stock2='',image=(q.get('images') or [{}])[0].get('src',''),url='https://redsea.com/en/products/'+q['handle']))
        time.sleep(1.5)
    print('Redsea read',len(R)); return R
with T(5) as X: F=[X.submit(f) for f in (almanea,khun,zag,extra,red)]
R=[]
for f in F:
    try: R+=f.result()
    except Exception as e: print('FAILED',repr(e))
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-test.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),datetime.datetime.utcnow())
