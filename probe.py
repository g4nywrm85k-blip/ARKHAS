import re,json,requests,collections
from concurrent.futures import ThreadPoolExecutor
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
from bots import HEADERS,_ld_products
B="""https://bashitihardware.com https://bashitidepot.com https://www.bashitistores.com https://www.ammanhardware.com https://www.safarihardware.com https://esco.jo https://www.total-jo.com https://www.totaltools.jo https://acejordan.com https://www.acejordan.com https://ace.jo
https://www.almashreqjo.com https://istiklallibrary.com https://samirandghassan.com https://www.samirandghassan.com https://www.shalati.com
https://beautyboxjo.com https://skinior.com https://tajclass.com https://topbeautyjo.com https://www.bathandbodyworks.jo https://shophuna.com https://healthboutiquejo.com https://genieperfume.shop https://abulailasperfumes.com https://bluemoonjo.com
https://www.dumyah.com https://www.bambinijo.com https://theoutfit.me https://www.kenzionline.com https://kanzooz.com https://matjarii.com https://abdeenbabyshop.com
https://www.zananirijo.com https://brotherssportjo.com https://www.barakasports.com https://www.hypermax.com.jo https://floward.com https://pharmacy1.com https://www.pharmacy-1.com https://www.mumzworld.com https://sportsworld.jo https://www.decathlon.jo https://www.virginmegastore.jo https://readers.jo https://www.goldentulip.jo https://www.wardexpress.com""".split()
def get(u,**k): return requests.get(u,headers=HEADERS,timeout=25,**k)
def one(b):
    o=[f"\n=== {b}"]
    try:
        r=get(b); t=r.text; s=BeautifulSoup(t,'html.parser'); tx=s.get_text(' ',strip=True)
        o.append(f"home {r.status_code} {r.url} {len(t)} | {(s.title.get_text(strip=True) if s.title else '')[:90]}")
        o.append("addr: "+' || '.join(dict.fromkeys(m.strip() for m in re.findall(r'.{0,60}(?:\+?962|Street|St\.|شارع|Circle|الدوار|Mall).{0,60}',tx)[:5])))
    except Exception as e: o.append(f"home FAIL {type(e).__name__} {str(e)[:90]}"); return '\n'.join(o)
    if r.status_code>=400: return '\n'.join(o)
    try:
        rb=get(b+'/robots.txt'); rp=RobotFileParser(); rp.parse(rb.text.splitlines() if rb.status_code==200 else [])
        ua=HEADERS['User-Agent']; o.append('robots '+str(rb.status_code)+' '+str({p:rp.can_fetch(ua,b+p) for p in ('/products.json','/wp-json/wc/store/v1/products','/products/x','/product/x','/en/x')})+' maps '+str(re.findall(r'(?i)sitemap:\s*(\S+)',rb.text)[:4]))
    except Exception as e: o.append('robots FAIL')
    try:
        q=get(b+'/products.json',params={'limit':250}); P=q.json()['products']; o.append(f"SHOPIFY {len(P)} first page; "+str([(p['title'][:50],p['variants'][0]['price'],p.get('product_type')) for p in P[:3]]))
        n=0
        for a in (1000,2500,5000,10000,20000,25000):
            try:
                if get(b+'/products.json',params={'limit':250,'page':a//250}).json().get('products'): n=a
                else: break
            except Exception: break
        o.append(f"  size >= {n}"); o.append('  currency '+str(re.findall(r'"?currency"?:\s*"?([A-Z]{3})|Shopify.currency = \{"active":"(\w+)"',t)[:2])); return '\n'.join(o)
    except Exception: pass
    try:
        q=get(b+'/wp-json/wc/store/v1/products',params={'per_page':3}); P=q.json(); o.append(f"WOO total {q.headers.get('X-WP-Total')} "+str([(p['name'][:50],p['prices']['price'],p['prices']['currency_code'],p['prices']['currency_minor_unit']) for p in P[:3]])); return '\n'.join(o)
    except Exception: pass
    try:
        todo=re.findall(r'(?i)sitemap:\s*(\S+)',rb.text)[:3] or [b+'/sitemap.xml']; L=[]; seen=0
        while todo and seen<9:
            x=get(todo.pop(0)); seen+=1; l=[u.replace('&amp;','&') for u in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?([^<\]\s]+)',x.text)]
            o.append(f"  map {x.status_code} {x.url[:90]} {len(l)} {'INDEX' if '<sitemapindex' in x.text else ''} {l[:2]} {l[-1:]}")
            if '<sitemapindex' in x.text: todo+=sorted(l,key=lambda u:-('prod' in u))[:6]
            else: L+=l
    except Exception as e: o.append('  map FAIL '+type(e).__name__)
    links=[a['href'] for a in s.select('a[href]')]; o.append('  links '+str(list(dict.fromkeys(l for l in links if len(l)>25))[:8])); o.append('  gen '+str([m.get('content') for m in s.select('meta[name=generator]')])+' '+' '.join(k for k in ('opencart','route=product','magento','Magento','odoo','nopcommerce','salla','zid','__NEXT_DATA__','bigcommerce','cs-cart') if k in t))
    return '\n'.join(o)
with ThreadPoolExecutor(12) as p:
    for x in p.map(one,B): print(x,flush=True)
