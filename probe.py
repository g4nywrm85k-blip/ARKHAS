from lib_sa import *
import lib_sa, bots
from collections import Counter
KW=re.compile(r'\btv\b|television|smart-tv|led-tv|qled|oled|soundbar|speaker|headphone|earbud|headset|laptop|tablet|ipad|iphone|galaxy|smartphone|smart-watch|monitor|printer|camera|power-bank|refriger|fridge|freezer|washing-machine|washer|dryer|dishwasher|air-condition|split-ac|window-ac|btu|cooler|heater|fan-|vacuum|coffee-m|espresso|air-fryer|fryer|blender|mixer|microwave|oven|cooker|kettle|iron-|steam|juicer|toaster|grinder|food-processor|hair-dryer|shaver|trimmer|drill|purifier|playstation|xbox|nintendo|water-dispenser|hob|hood',re.I)
NO=re.compile(r'cover|case-|bag-|stand-|bracket|mount|cable|filter|spare|glove|tray|book|toy|rug|sheet|bottle|flask|thermos|tablecloth|mat-|lamp|curtain|cup-|mug|plate|bowl',re.I)
def tam():
    U=[u for u in locs('https://tamkeenstores.com.sa/sitemap-en/product-en.xml') if '/en/product/' in u]; random.shuffle(U); return read('Tamkeen',U)
import lib_sa
_row=lib_sa.row
def row3(n,u,t):
    r=_row(n,u,t)
    if r and n=='Alsaif Gallery':
        m=re.search(r'"offers":\{"@type":"Offer","price":([\d.]+),"sale_price":([\d.]+)',t)
        if m and float(m[2])>0:
            r['price']=m[2]; r['old']=m[1] if float(m[1])>float(m[2]) else ''
        s=re.search(r'"seller":\{[^}]{0,200}?"name":"([^"]+)"',t.replace('\\"','"')); r['stock2']=(s[1] if s else '')[:40]
    return r
lib_sa.row=row3
def saco():
    done=set(open('tools/done.txt').read().split())
    U=[u for u in locs('https://www.saco.sa/sitemap_en.xml') if '/en/product/' in u]; E=[u for u in U if KW.search(u) and not NO.search(u) and u.rsplit('-p-',1)[-1] not in done]
    print('SACO left',len(E)); return read('SACO',E)
def saif():
    U=tree('https://alsaifgallery.com/media/sitemap/SA_en_index.xml'); P=[u for u in U if '/p-' in u]; E=[u for u in P if KW.search(u) and not NO.search(u)]
    print('Alsaif',len(P),len(E)); random.shuffle(E); return read('Alsaif Gallery',E)
with T(2) as X: F=[X.submit(f) for f in (saco,saif)]
R=[]
for f in F:
    try: R+=f.result()
    except Exception as e: print('FAILED',repr(e))
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-six.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R))
