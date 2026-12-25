import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import re,html,json,gzip,requests,time,random,csv,os,datetime
from concurrent.futures import ThreadPoolExecutor as T
from bots import HEADERS,_ld_products
random.seed(int(time.time())//86400); START=time.time(); CAP=int(os.environ.get('MINUTES') or 300)*60; GAP=1.25; LIMIT=int(os.environ.get('LIMIT') or 0)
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
ROW={}  # a store with its own way of reading a page
def read(n,U):
    U=list(dict.fromkeys(U)); U=U[:LIMIT] if LIMIT else U; print(n,'to read',len(U),flush=True); R=[]; bad={}; nold=0
    for i,u in enumerate(U):
        if time.time()-START>CAP: print(n,'time up at',i,flush=True); break
        s=time.time(); r=g(u)
        if r is None: bad['none']=bad.get('none',0)+1
        elif r.status_code!=200:
            bad[r.status_code]=bad.get(r.status_code,0)+1
            if r.status_code==403 and bad[403]>5: print(n,'blocked, stop',flush=True); break
        else:
            q=None
            try: q=(ROW.get(n) or row)(n,u,r.text)
            except Exception as e: bad[type(e).__name__]=bad.get(type(e).__name__,0)+1
            if q: R.append(q)
            else:
                nold+=1
                if nold<=2:
                    t=r.text; print('NOLD',n,u,len(t),re.findall(r'<title>(.*?)</title>',t)[:1],re.findall(r'<meta[^>]+(?:og:|price)[^>]*>',t)[:8])
                    for k in list(re.finditer(r'(?i)(sar|ريال|ر\.س|price|"sku|barcode|ean)',t))[:400:25]: print('    ',repr(t[max(0,k.start()-80):k.start()+120]))
        time.sleep(max(0,GAP-(time.time()-s)))
    print(n,'read',len(R),'no data',nold,'bad',bad,round(time.time()-START),'s',flush=True); return R
