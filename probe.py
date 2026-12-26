import sys; sys.path.insert(0,'.'); sys.path.insert(0,'sa')
import re,html,gzip,json,requests,random,time
from bots import HEADERS,_ld_products
def g(u):
    try: return requests.get(u,headers=HEADERS,timeout=60)
    except Exception as e: print('ERR',u,repr(e)[:80])
def locs(u):
    r=g(u)
    if r is None or r.status_code!=200: print('map',u,r is not None and r.status_code); return []
    b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    return [html.unescape(x) for x in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>',b.decode('utf8','replace'))]
def show(n,U,k=3):
    print('\n==',n,len(U)); 
    for u in random.sample(U,min(k,len(U))):
        s=time.time(); r=g(u)
        if r is None: continue
        t=r.text; p=(_ld_products(t) or [None])[0]; print(' ',r.status_code,len(t),round(time.time()-s,1),'s',u)
        print('    LD',json.dumps(p,ensure_ascii=False)[:700] if p else None)
        if not p: print('    ',re.findall(r'<meta[^>]+(?:og:|price)[^>]*>',t)[:8],[t[max(0,m.start()-60):m.start()+90] for m in list(re.finditer(r'(?i)"price|SAR|ريال',t))[:6]])
        time.sleep(1)
for h in ('pcpalace.com.sa','gccgamers.com','www.ikea.com','mamasandpapas.com.sa','www.dewalt.sa','www.dyson.sa','www.philips.sa','panda.sa'):
    r=g(f'https://{h}/robots.txt'); print('\nROBOTS',h,r is not None and r.status_code); print(r.text[:900] if r is not None else '')
M=locs('https://pcpalace.com.sa/sitemap.xml'); print(M); P=[]
for m in M:
    if 'product' in m: P+=locs(m)
show('PC Palace en',[u for u in P if '/en/products/' in u]); print('all',len(P)); r=g('https://pcpalace.com.sa/en/products?page=2'); print('list page',r is not None and (r.status_code,len(r.text)))
G=locs('https://gccgamers.com/sa/sitemap.xml'); print([u for u in random.sample(G,min(12,len(G)))]); show('GCC Gamers',[u for u in G if '/category' not in u])
M=[x for x in locs('https://www.ikea.com/sitemaps/sitemap.xml') if 'en-SA' in x]; print(M); I=[]
for m in M:
    if 'prod-' in m: I+=locs(m)
show('IKEA',I)
M=locs('https://en.mamasandpapas.com.sa/sitemap_index.xml'); print(M); show('M&P',[u for u in locs('https://en.mamasandpapas.com.sa/sitemap-0-image-ProductCatalog_en_SA_mnp.xml') if u.endswith('.html')])
D=locs('https://dewalt.sa/sitemap.xml'); print(random.sample(D,min(8,len(D)))); show('Dewalt',[u for u in D if '/almuntaj/' in u],2)
D=locs('https://www.dyson.sa/media/sa/sitemap_en.xml'); show('Dyson',[u for u in D if u.count('/')>5],2)
D=locs('https://panda.sa/sitemap.xml'); print(D[-8:]); show('Panda',[u for u in locs(D[5]) if '/en/p/' in u],2)
