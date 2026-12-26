import sys; sys.path.insert(0,'sa'); sys.path.insert(0,'.')
from lib_sa import *
def maps(u,want,no='zzz'):
    o=[]
    for x in locs(u):
        x=x.replace('<![CDATA[','').replace(']]>','')
        if '.xml' in x:
            if re.search(want,x) and not re.search(no,x): o+=[y.replace('<![CDATA[','').replace(']]>','') for y in locs(x)]
        else: o.append(x)
    return o
S={'Masdar':(lambda:maps('https://www.masdaronline.com/sitemap.xml','Product-en'),'/p/'),
'Nice':(lambda:maps('https://www.nice.com.sa/sitemap_index.xml','product'),r'/en/.*\.html'),
'Tavola':(lambda:locs('https://www.tavolashop.com/media/sitemaps/ksa_english_sitemap.xml'),'sa-en'),
'Ekuep':(lambda:locs('https://www.ekuep.com/storage/sitemap.xml'),'/en/'),
'Alrimaya':(lambda:locs('https://alrimaya.com/sitemap.xml'),'.'),
'PC City':(lambda:maps('https://pccity.com.sa/sitemap_index.xml','product-sitemap'),'.'),
's7abh':(lambda:maps('https://s7abh.com/sitemap.xml','products'),'/products/'),
'Mahd Eledad':(lambda:maps('https://mahdeledad.com/sitemap.xml','sitemap-'),r'/p\d{6,}'),
'Elburoj':(lambda:maps('https://elburoj.com/sitemap.xml','sitemap-'),r'/en/.*/p\d{6,}'),
'Tamam':(lambda:maps('https://tamamstore.com/ar/sitemap.xml','sitemap-'),r'/p\d{6,}'),
'Koolen':(lambda:maps('https://koolen.com.sa/ar/sitemap.xml','sitemap-'),r'/p\d{6,}'),
'Narsom':(lambda:maps('https://narsom.com/sitemap.xml','sitemap-'),r'/p\d{6,}'),
'Miniso':(lambda:maps('https://miniso.sa/sitemap.xml','sitemap-'),r'/p\d{6,}'),
'Speero':(lambda:maps('https://speero.net/sitemap.xml','products'),'.')}
SH={'Home Utensils':'https://homeutensils.com.sa','Mall of SA':'https://www.mallofsa.com','Kykbs':'https://www.kykbs.com','Wheels Bikes':'https://wheelsbikes.com','Alqudra':'https://www.alqudra.sa','Missions':'https://missions.com.sa','Bostan':'https://bostan.com.sa','Cat Shoo':'https://catshoop1.com','Highpoint':'https://highpoint.sa','NMA':'https://nmastores.com'}
def page(n):
    o=[]
    try:
        f,w=S[n]; A=f(); U=[u for u in dict.fromkeys(A) if re.search(w,u)]; o.append(f'== {n} listed {len(A)} wanted {len(U)}'); s0=time.time()
        for u in random.sample(U or A,min(5,len(U or A))):
            s=time.time(); r=g(u); 
            if r is None: o.append('  none '+u); continue
            q=row(n,u,r.text); o.append(f'  {r.status_code} {len(r.text)} {time.time()-s:.1f}s {u[:110]}'); 
            o.append('     '+(json.dumps({k:str(v)[:80] for k,v in q.items() if v and k not in("store","url")},ensure_ascii=False) if q else 'NO LD '+str([r.text[max(0,m.start()-50):m.start()+80] for m in list(re.finditer(r'(?i)itemprop="price|"price"|product:price',r.text))[:3]])))
            time.sleep(1)
    except Exception as e: o.append(n+repr(e)[:200])
    return '\n'.join(o)
def shop(n):
    b=SH[n]; o=[]; N=0; ex=[]
    try:
        q=g(b+'/robots.txt').text; o.append(f'== {n} products.json barred: '+str('products.json' in q))
        for i in range(1,60):
            r=g(f'{b}/products.json?limit=250&page={i}'); 
            if r is None or r.status_code!=200: o.append(str(r and r.status_code)); break
            P=r.json()['products']; N+=len(P); ex+=P[:2]
            if len(P)<250: break
            time.sleep(1)
        cur=g(b+'/cart.js'); cur=cur.json().get('currency') if cur is not None and cur.status_code==200 else '?'
        o.append(f'   products {N} currency {cur}'); 
        for p in random.sample(ex,min(4,len(ex))): o.append('    '+str((p['title'][:70],p['vendor'],p.get('product_type'),p['variants'][0]['price'],p['variants'][0].get('available'))))
    except Exception as e: o.append(n+repr(e)[:200])
    return '\n'.join(o)
with T(12) as x:
    A=[x.submit(page,n) for n in S]+[x.submit(shop,n) for n in SH]
    for a in A: print(a.result(),flush=True)
