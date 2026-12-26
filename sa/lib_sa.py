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
def pic(x):
    if isinstance(x,list): x=x[0] if x else ''
    if isinstance(x,dict): x=x.get('contentUrl') or x.get('url') or ''
    return x if isinstance(x,str) else ''
OWN={'شركة قصر الحاسبات التجارية','سحابة الإلكترونيات','انية المنزل الراقي','High Point','متجر العطاوي للاتصالات','جدير | Jadeer','Aleef Secret','Gamerzone Saudi Arabia'}  # the shop's own name written as the brand
def row(n,u,t):
    p=(_ld_products(t) or [None])[0]
    m=lambda k:(re.search(r'<meta[^>]+property="product:'+k+r'"[^>]+content="([^"]*)"',t) or [0,''])[1]
    if not p: return None
    f=p.get('offers') or {}
    if isinstance(f,list): f=f[0] if f else {}
    b=p.get('brand'); b=b.get('name') if isinstance(b,dict) else b
    lp=re.search(r'"price":\s*"([\d.]+)",\s*"priceCurrency":\s*"SAR",\s*"priceType":\s*"https://schema.org/ListPrice"',t)
    return dict(store=n,title=html.unescape(str(p.get('name') or '')),brand='' if b in OWN else b or '',sku=p.get('sku') or '',mpn=p.get('mpn') or '',gtin=p.get('gtin') or p.get('gtin13') or p.get('gtin12') or '',price=f.get('price') or f.get('lowPrice') or m('price:amount'),old=lp[1] if lp else '',cur=f.get('priceCurrency') or m('price:currency'),stock=str(f.get('availability') or '').split('/')[-1],stock2=m('availability'),image=pic(p.get('image')),url=u)
ROW={}  # a store with its own way of reading a page
FAST=int(os.environ.get('FAST') or 1)  # pages at the same time; one shop's own speed limit always wins
def limit_of(u):
    """The shop's own speed limit (Crawl-delay in its robots.txt), in seconds."""
    import urllib.robotparser as rp; from urllib.parse import urlsplit
    p=urlsplit(u); q=rp.RobotFileParser(); r=g(f'{p.scheme}://{p.netloc}/robots.txt')
    if r is None or r.status_code!=200: return 0
    q.parse(r.text.splitlines()); a=HEADERS['User-Agent']; return float(q.crawl_delay(a) or q.crawl_delay('*') or 0)
def read(n,U):
    """Fast first; "too fast" (429/503) puts the shop on slow reading; a refusal (403) ends the reading of that shop."""
    U=list(dict.fromkeys(U)); U=U[:LIMIT] if LIMIT else U
    own=limit_of(U[0]) if U else 0; st=dict(w=1 if own else max(1,FAST),gap=own or (GAP if FAST<2 else .25),slow=False,stop=False,n403=0,nold=0,ok=0)
    print(n,'to read',len(U),'at the same time',st['w'],'own limit',own,flush=True); R=[]; bad={}
    def do(u):
        if st['stop']: return None
        s=time.time(); q=None
        try: r=requests.get(u,headers=HEADERS,timeout=40)
        except Exception: r=None
        if r is not None and r.status_code in (429,503):
            if not st['slow']: st['slow']=True; print(n,'said',r.status_code,'after',st['ok'],'pages -> slow reading',flush=True)
            try: time.sleep(min(600,max(20,int(r.headers.get('Retry-After') or 60))))
            except ValueError: time.sleep(60)
            r=g(u)
        elif r is None or r.status_code in (500,502,504): time.sleep(5); r=g(u)
        if r is None: bad['none']=bad.get('none',0)+1
        elif r.status_code!=200:
            bad[r.status_code]=bad.get(r.status_code,0)+1
            if r.status_code==403:
                st['n403']+=1
                if st['n403']>5 and not st['stop']: st['stop']=True; print(n,'refused, stop after',st['ok'],'pages',flush=True)
        else:
            st['ok']+=1; st['n403']=0
            try: q=(ROW.get(n) or row)(n,u,r.text)
            except Exception as e: bad[type(e).__name__]=bad.get(type(e).__name__,0)+1
            if not q:
                st['nold']+=1
                if st['nold']<=2: t=r.text; print('NOLD',n,u,len(t),re.findall(r'<title>(.*?)</title>',t)[:1],re.findall(r'<meta[^>]+(?:og:|price)[^>]*>',t)[:8])
        time.sleep(max(0,(GAP if st['slow'] else st['gap'])-(time.time()-s))); return q
    i=0
    while i<len(U) and not st['stop']:
        if time.time()-START>CAP: print(n,'time up at',i,flush=True); break
        w=1 if st['slow'] else st['w']; k=U[i:i+w*(10 if w>1 else 1)]; i+=len(k)
        if w>1:
            with T(w) as x: R+=[q for q in x.map(do,k) if q]
        else: R+=[q for q in map(do,k) if q]
        if i%2000<len(k): print('  ',n,i,'of',len(U),round(time.time()-START),'s',flush=True)
    print(n,'read',len(R),'no data',st['nold'],'bad',bad,'slow' if st['slow'] else 'fast',round(time.time()-START),'s',flush=True); return R
