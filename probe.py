from lib_sa import *
import bots
from collections import Counter
# prices here are in riyals, written before or after the number
bots.SAMSUNG_JS=bots.SAMSUNG_JS.replace(r"p = (el.innerText || '').match(/([\d,]+(?:\.\d+)?)\s*(?:JD|JOD)(?!\s*\/)/);", r"p = (el.innerText || '').match(/(?:SAR|SR)\s*([\d,]+(?:\.\d+)?)(?!\s*\/)/) || (el.innerText || '').match(/([\d,]+(?:\.\d+)?)\s*(?:SAR|SR)(?!\s*\/)/);")
assert 'SAR' in bots.SAMSUNG_JS
bots.SAMSUNG_JS=bots.SAMSUNG_JS.replace('JD|JOD','SAR|SR')
def sams():
    paths=['/smartphones/all-smartphones/','/tablets/all-tablets/','/watches/all-watches/','/audio-sound/all-audio-sound/','/tvs/all-tvs/','/audio-devices/all-audio-devices/','/refrigerators/all-refrigerators/','/washers-and-dryers/all-washers-and-dryers/','/air-conditioners/all-air-conditioners/','/vacuum-cleaners/all-vacuum-cleaners/','/monitors/all-monitors/','/microwave-ovens/all-microwave-ovens/','/dishwashers/all-dishwashers/','/cooking-appliances/all-cooking-appliances/']
    R=bots.samsung({'name':'Samsung','base':'https://www.samsung.com/sa_en','pages':paths}); print('Samsung',len(R),R[:1],Counter(x['category'] for x in R))
    return [dict(store='Samsung',title=x['title']+' '+(x['variant'] or ''),brand='Samsung',sku=x['sku'],mpn=x['sku'],gtin='',price=x['price_jod'],old=x['old_price_jod'] or '',cur='SAR',stock='InStock' if x['in_stock'] else 'OutOfStock',stock2='',image=x['image'],url=x['url']) for x in R]

R=[]
try: R=sams()
except Exception as e: print('FAILED',repr(e)[:500])
if len(R)<20:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US'); pg.goto('https://www.samsung.com/sa_en/smartphones/all-smartphones/',wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(9000)
        for _ in range(5): pg.mouse.wheel(0,1500); pg.wait_for_timeout(900)
        print(repr(pg.evaluate('document.body.innerText')[1200:4500])); print(pg.evaluate("[...document.querySelectorAll('a')].map(a=>(a.getAttribute('aria-label')||a.title||a.innerText||'').trim()).filter(x=>/SM-|[A-Z]{2}\\d{3}/.test(x)).slice(0,15)")); b.close()
os.makedirs('data',exist_ok=True)
with open('data/prices-sam.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),R[:3])
