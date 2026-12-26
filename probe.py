import sys,re,time,json,random,urllib.robotparser as rp
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
sys.path.insert(0,'sa')
from lib_sa import *
def rob(b):
    q=requests.get(b+'/robots.txt',headers=HEADERS,timeout=30); p=rp.RobotFileParser(); p.parse(q.text.splitlines()); return p,q.text
def look(n,base,cats,pages,plink):
    o=[f'\n===== {n}']
    try:
        p,t=rob(base); o.append('robots: '+' | '.join(x for x in t.splitlines() if re.match(r'(?i)(user-agent|disallow|crawl|allow)',x))[:1500]); time.sleep(1.5)
        C=cats(); o.append(f'categories {len(C)} {random.sample(C,min(8,len(C)))}')
        for u in random.sample(C,min(3,len(C))):
            for q in pages:
                v=u+q; ok=p.can_fetch('HabibiDealsPriceBot',v); 
                if not ok: o.append(f'  not allowed {v}'); continue
                time.sleep(1.5); r=g(v)
                if r is None: o.append('  none '+v); continue
                T1=r.text; L=list(dict.fromkeys(re.findall(plink,T1))); pr=re.findall(r'(?i)"(?:final_?price|price|special_?price|finalPrice|sellingPrice|value)\\?"\s*:\s*\{?\\?"?[\d.]+',T1)
                o.append(f'  {r.status_code} {v} {len(T1)//1024}KB products {len(L)} {L[:2]} prices {len(pr)} {pr[:3]} total {re.findall(r"(?i)(?:total_?count|total_?products|totalResults|nbHits|toolbar-number)[^0-9]{1,20}(\d+)",T1)[:4]}')
                if q==pages[0]:
                    k=T1.find(L[2]) if len(L)>2 else -1
                    if k>0: o.append('     '+repr(T1[max(0,k-900):k+1300]))
    except Exception as e: o.append(repr(e)[:300])
    return '\n'.join(o)
def smap(us,f):
    def h():
        A=[]
        for u in us:
            for x in locs(u):
                if '.xml' in x and re.search('cat',x,re.I): time.sleep(1.2); A+=locs(x)
                else: A.append(x)
        return [x for x in A if re.search(f,x) and '.xml' not in x]
    return h
J=[('SACO','https://www.saco.sa',smap(['https://www.saco.sa/sitemap_en.xml'],r'/en/(?!product/)[^?]+'),['','?page=2'],r'/en/product/[^"\\?# ]+'),
('Alsaif','https://alsaifgallery.com',smap(['https://alsaifgallery.com/media/sitemap/SA_en_index.xml'],r'SA_en/(?!p-)'),['','?p=2'],r'SA_en/p-[^"\\?# ]+'),
('Hnak','https://www.hnak.com',smap(['https://www.hnak.com/en-sa/media/sitemap/sitemap_extended_en_categories.xml','https://www.hnak.com/en-sa/media/sitemap/sitemap_extended_en.xml'],r'en-sa/'),['','?p=2'],r'hnak\.com/en-sa/[a-z0-9-]+\.html'),
('Mumzworld','https://www.mumzworld.com',smap(['https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_index.xml'],r'sa-en/'),['','?page=2','?p=2'],r'/sa-en/[a-z0-9-]{12,}(?=")'),
]
with ThreadPoolExecutor(4) as x:
    for r in x.map(lambda j:look(*j),J): print(r,flush=True)
S=locs('https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_index.xml'); print(S)
for b in ('https://decathlon.com.sa','https://samsonite.com.sa'):
    p,t=rob(b); u=b+'/products.json?limit=250&page=1'; print(b,'feed allowed',p.can_fetch('HabibiDealsPriceBot',u)); r=g(u); q=r.json()['products'] if r.status_code==200 else []; print(r.status_code,len(q)); [print('  ',x['title'],x['product_type'],x['vendor'],[(v['price'],v['available'],v['sku'],v.get('barcode')) for v in x['variants'][:2]]) for x in q[:4]]
