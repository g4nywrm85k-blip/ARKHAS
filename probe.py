from lib_sa import *
import lib_sa
_r=lib_sa.row
def row4(n,u,t):
    if n=='Zamil AC':
        r=_r(n,u,t); m=re.search(r'"model":"([^"]+)"',t)
        if r and m: r['mpn']=m[1].split(' - ')[0]; r['title']+=' '+r['mpn']
        return r
    r=_r(n,u,t)
    if r is None:
        for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S):
            try: o=json.loads(html.unescape(s),strict=False)
            except Exception: continue
            for p in ([o] if isinstance(o,dict) else o)+(o.get('@graph',[]) if isinstance(o,dict) else []):
                if isinstance(p,dict) and 'Product' in str(p.get('@type')):
                    f=p.get('offers') or {}; f=f[0] if isinstance(f,list) and f else f
                    im=p.get('image'); im=im[0] if isinstance(im,list) and im else im
                    return dict(store=n,title=str(p.get('name')),brand='LG' if n=='LG' else '',sku=p.get('sku') or '',mpn=p.get('mpn') or p.get('model') or p.get('sku') or '',gtin=p.get('gtin13') or p.get('gtin') or '',price=f.get('price') or '',old='',cur=f.get('priceCurrency') or '',stock=str(f.get('availability') or '').split('/')[-1],stock2='',image=im if isinstance(im,str) else '',url=u)
    return r
lib_sa.row=row4
def zamil(): return read('Zamil AC',[u for u in locs('https://zamilac.com/sitemap-en.xml') if '/en/product/' in u])
def lg():
    S=[x for x in locs('https://www.lg.com/sitemap.xml') if 'sa_en' in x]; print('LG maps',S[:10]); U=[]
    for s in S: U+=[x for x in tree(s)] if '.xml' in s else [s]
    P=[u for u in dict.fromkeys(U) if re.search(r'/sa_en/(tv|laundry|refrig|air-cond|monitor|audio|speaker|vacuum|cooking|dish|kitchen|laptop|projector|air-pur|styler|microwave|computing|soundbar|refrigerators|lifestyle)',u) and u.count('/')>=6 and not re.search(r'/all-|/buying|/tips|/guide|/compare|/reviews',u)]
    print('LG',len(U),len(P),P[:6],P[-4:]); return read('LG',P[:1500])
def look(n,u,pat,w=420,k=3):
    r=g(u)
    if r is None: print('##',n,'NONE'); return ''
    t=r.text; print('##',n,r.status_code,len(t),r.url)
    for p in pat:
        m=list(re.finditer(p,t)); print('  ',p,len(m)); [print('      ',repr(t[max(0,x.start()-200):x.start()+w])) for x in m[:k]]
    time.sleep(1.3); return t
def looks():
    t=look('apple','https://www.apple.com/sa-en/shop/buy-iphone',[r'href="[^"]*buy-iphone/[^"]+"'],160,6)
    L=sorted(set(re.findall(r'/sa-en/shop/buy-iphone/[\w-]+',t))); print(L)
    if L: look('apple2','https://www.apple.com'+L[0],[r'"partNumber"',r'"fullPrice"',r'"sku"'],500)
    look('hp','https://www.hp.com/sa-en/shop/laptops-tablets.html',[r'data-price-amount',r'product-item-info',r'data-product-sku|data-sku'],700,2)
    print(g('https://www.hp.com/robots.txt').text[:1500])
    look('honor','https://www.honor.com/sa-en/shop/',[r'"price"\s*:',r'data-price',r'SAR&nbsp;|SAR ?\d'],500,3)
    look('samsung','https://www.samsung.com/sa_en/smartphones/all-smartphones/',[r'"price"',r'SAR',r'modelCode|data-modelcode'],300,3)
    m=[x for x in locs('https://www.samsung.com/sa_en/b2c-sitemap.xml')]; print('SAMSUNG map',len(m),m[:5],[x for x in m if x.count('/')>6][:10])
    for x in [x for x in m if re.search(r'-sm-|qa\d\d|-rs\d\d|-ww',x)][:2]: look('samsung p',x,[r'"price"',r'"offers"'],300,2)
with T(3) as X: a=X.submit(zamil); b=X.submit(lg); c=X.submit(looks)
R=[]
for f in (a,b,c):
    try: R+=f.result() or []
    except Exception as e: print('FAILED',repr(e))
os.makedirs('data',exist_ok=True)
with open('data/prices-lg.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),R[:2],R[-2:])
