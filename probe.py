import re,html,json,gzip,requests,time
from bots import HEADERS,_ld_products
def g(u,**k):
    try: return requests.get(u,headers=HEADERS,timeout=40,**k)
    except Exception as e: print('ERR',u,type(e).__name__)
def locs(u):
    r=g(u)
    if r is None: return []
    b=r.content
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    return [html.unescape(x) for x in re.findall(r'<loc>\s*(.*?)\s*</loc>',b.decode('utf8','replace'))]
def page(u):
    r=g(u)
    if r is None: return
    t=r.text; print('PAGE',u,r.status_code,len(t),r.url)
    try: 
        p=_ld_products(t); print('  LD',json.dumps(p,ensure_ascii=False)[:1100])
    except Exception as e: print('  LDERR',e)
    for m in list(re.finditer(r'(?i)"[a-z_]*price[a-z_]*"\s*:\s*[^,}]{1,60}',t))[:14]: print('  P',m.group()[:110])
    for m in re.findall(r'<meta[^>]+(?:price|availability|gtin|sku)[^>]*>',t)[:8]: print('  M',m[:200])
    print('  next',('__NEXT_DATA__' in t),'self.__next_f' in t)
print('== eXtra'); L=locs('https://www.extra.com/en-sa/sitemap.xml'); P=[x for x in L if '/Product-' in x]; print(len(P))
A=[]
for x in P: A+=locs(x)
print('products',len(A),len(set(A)))
from collections import Counter
print(Counter('/'.join(a.split('/en-sa/')[-1].split('/')[:2]) for a in set(A)).most_common(70))
for u in A[::len(A)//4 or 1][:4]: page(u); time.sleep(1.5)
print('== Almanea'); L=[x for x in locs('https://www.almanea.sa/index_sitemap.xml') if re.search(r'-c-\d+-',x)]; A=set()
for x in L: A|={u for u in locs(x) if '/product/' in u and '/en/' in u}
A=sorted(A); print('products',len(A))
for u in A[::len(A)//3][:3]: page(u); time.sleep(1.5)
print('== Redsea'); n=0
for i in range(1,10):
    p=g(f'https://redsea.com/products.json?limit=250&page={i}').json()['products']; n+=len(p); print(i,len(p))
    if not p: break
    time.sleep(1.5)
print('== Zagzoog')
for u in ('https://zagzoog.com/sitemap.xml','https://zagzoog.com/sitemap-0.xml','https://zagzoog.com/en/','https://zagzoog.com/ar/'):
    r=g(u); print(u,r.status_code,r.headers.get('content-type'),len(r.text),r.text[:200] if 'xml' in u else '')
    if u.endswith('/'):
        K=sorted(set(re.findall(r'href="([^"]+)"',r.text))); print(len(K),K[:60]); print([k for k in K if 'product' in k][:10])
for n,b in {'Alkhunaizan':'https://www.alkhunaizan.sa','Abdul Wahed':'https://www.abdulwahed.com','Tamkeen':'https://tamkeenstores.com.sa','Hnak':'https://hnak.com'}.items():
    print('==',n); r=g(b+'/robots.txt')
    if r is None: continue
    print(r.status_code,r.text[:1800])
    for m in (re.findall(r'(?im)^sitemap:\s*(\S+)',r.text) or [b+'/sitemap.xml'])[:4]:
        L=locs(m); print('MAP',m,len(L),L[:4],L[-2:])
        for s in [x for x in L if '.xml' in x][:8]: K=locs(s); print('   SUB',s,len(K),K[1:3])
