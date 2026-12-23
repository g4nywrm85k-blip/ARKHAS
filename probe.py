import re,json,requests
from bs4 import BeautifulSoup
from bots import HEADERS,_ld_products
S=requests.Session(); S.headers.update(HEADERS)
def get(u,**k): return S.get(u,timeout=40,**k)
def page(u):
    try:
        r=get(u); s=BeautifulSoup(r.text,'html.parser'); ld=_ld_products(r.text)
        print('PAGE',r.status_code,round(r.elapsed.total_seconds(),1),r.url[:140],len(r.text)); print('  h1',(s.h1.get_text(' ',strip=True)[:90] if s.h1 else None),'| ld',len(ld),json.dumps(ld[0],ensure_ascii=False)[:700] if ld else '', '| itemprop',[(e.get('itemprop'),(e.get('content') or e.get_text(strip=True))[:30]) for e in s.select('[itemprop]')][:8])
        if not ld: print('  prices',re.findall(r'.{30}(?:JOD|JD|دينار|د\.أ).{20}',s.get_text(' ',strip=True))[:4])
        return r,s
    except Exception as e: print('PAGE FAIL',u,repr(e)[:150]); return None,None
def maps(b,m,pat,n=2):
    try:
        L=[u.replace('&amp;','&') for u in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?([^<\]\s]+)',get(m).text)]; P=[u for u in L if re.search(pat,u)]
        print('\n#####',b,len(L),len(P))
        for u in [P[len(P)//3],P[2*len(P)//3]][:n]: page(u)
        return P
    except Exception as e: print('MAP FAIL',b,repr(e)[:150]); return []
maps('safari','https://www.safarihardware.com/sitemap.xml','/product/')
maps('esco','https://esco.jo/sitemap-products.xml','/en/products/')
maps('total','https://www.totaltools.jo/sitemap.xml',r'/en/.+/.+/.+')
maps('skinior','https://skinior.com/sitemap.xml',r'skinior.com/shop/(?!category|brand)')
maps('topbeauty','https://topbeautyjo.com/sitemap.xml','/shop/')
for b in ('dumyah','shalati'): maps(b,f'https://www.{b}.com/sitemap/products-1.xml','/en/',1)
maps('kenzi','https://www.kenzionline.com/sitemap/product-1.xml','/en/',1)
x=get('https://www.dumyah.com/sitemap/sitemap.xml').text; print(re.findall(r'<loc>([^<]+)',x))
c=re.findall(r'<loc>([^<]+)',get('https://www.dumyah.com/sitemap/categories.xml').text); print(len(c),[u for u in c if '/en/' in u and u.count('/')<=4][:60])
print('robots dumyah',get('https://www.dumyah.com/robots.txt').text[:900])
def listing(u):
    r,s=page(u)
    if not s: return
    a=[e for e in s.select('a[href]') if re.search(r'\d\s*(JOD|JD)',(e.parent.parent.get_text(' ',strip=True) if e.parent and e.parent.parent else ''))]
    print('  LIST cards?',len(a))
    m=re.search(r'\d+\.\d\d\s*(?:<[^>]+>\s*)*JOD',r.text)
    if m: i=m.start(); print('  HTML',re.sub(r'\s+',' ',r.text[max(0,i-2600):i+500]))
    print('  scripts',[ (t.get('id'),t.get('type'),len(t.string or '')) for t in s.select('script') if len(t.string or '')>3000][:6])
listing('https://www.dumyah.com/en/toy-store-list?limit=100&page=3')
listing('https://www.kenzionline.com/en/toys-834?page=2&limit=100')
listing('https://samirandghassan.com/art-supplies?limit=100')
listing('https://www.readers.jo/')
page('https://readers.jo/index.php?route=extension/feed/google_sitemap')
for u in ('https://www.ammanhardware.com/policies/contact-information','https://www.ammanhardware.com/pages/contact','https://shophuna.com/policies/contact-information','https://shophuna.com/pages/about-us','https://healthboutiquejo.com/policies/contact-information','https://www.bambinijo.com/policies/contact-information','https://brotherssportjo.com/policies/contact-information','https://genieperfume.shop/policies/contact-information','https://www.safarihardware.com/contact/','https://www.barakasports.com/policies/contact-information'):
    try:
        t=BeautifulSoup(get(u).text,'html.parser'); m=t.select_one('main') or t; print('CONTACT',u,'|',m.get_text(' ',strip=True)[:380])
    except Exception as e: print('CONTACT FAIL',u,repr(e)[:80])
