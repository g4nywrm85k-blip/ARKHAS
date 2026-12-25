from lib_sa import *
import lib_sa, bots
from collections import Counter
KW=re.compile(r'\btv\b|television|smart-tv|led-tv|qled|oled|soundbar|speaker|headphone|earbud|headset|laptop|tablet|ipad|iphone|galaxy|smartphone|smart-watch|monitor|printer|camera|power-bank|refriger|fridge|freezer|washing-machine|washer|dryer|dishwasher|air-condition|split-ac|window-ac|btu|cooler|heater|fan-|vacuum|coffee-m|espresso|air-fryer|fryer|blender|mixer|microwave|oven|cooker|kettle|iron-|steam|juicer|toaster|grinder|food-processor|hair-dryer|shaver|trimmer|drill|purifier|playstation|xbox|nintendo|water-dispenser|hob|hood',re.I)
NO=re.compile(r'cover|case-|bag-|stand-|bracket|mount|cable|filter|spare|glove|tray|book|toy|rug|sheet|bottle|flask|thermos|tablecloth|mat-|lamp|curtain|cup-|mug|plate|bowl',re.I)
def tam():
    U=[u for u in locs('https://tamkeenstores.com.sa/sitemap-en/product-en.xml') if '/en/product/' in u]; random.shuffle(U); return read('Tamkeen',U)
def saco():
    U=[u for u in locs('https://www.saco.sa/sitemap_en.xml') if '/en/product/' in u]; E=[u for u in U if KW.search(u) and not NO.search(u)]
    print('SACO',len(U),len(E)); random.shuffle(E); return read('SACO',E)
def inf():
    U=[u for u in locs('https://www.infiniarc.com/sitemap.xml') if '/ar/' not in u and '/shop/' in u and u.count('/')>4]; print('Infiniarc',len(U)); random.shuffle(U); return read('Infiniarc',U)
def saif():
    U=tree('https://alsaifgallery.com/media/sitemap/SA_en_index.xml'); P=[u for u in U if '/p-' in u]; E=[u for u in P if KW.search(u) and not NO.search(u)]
    print('Alsaif',len(P),len(E)); random.shuffle(E); return read('Alsaif Gallery',E)
def sams():
    paths=['/smartphones/all-smartphones/','/tablets/all-tablets/','/watches/all-watches/','/audio-sound/all-audio-sound/','/tvs/all-tvs/','/audio-devices/all-audio-devices/','/refrigerators/all-refrigerators/','/washers-and-dryers/all-washers-and-dryers/','/air-conditioners/all-air-conditioners/','/vacuum-cleaners/all-vacuum-cleaners/','/monitors/all-monitors/','/microwave-ovens/all-microwave-ovens/','/dishwashers/all-dishwashers/','/cooking-appliances/all-cooking-appliances/']
    R=bots.samsung({'name':'Samsung','base':'https://www.samsung.com/sa_en','pages':paths}); print('Samsung',len(R),R[:1],Counter(x['category'] for x in R))
    return [dict(store='Samsung',title=x['title']+' '+(x['variant'] or ''),brand='Samsung',sku=x['sku'],mpn=x['sku'],gtin='',price=x['price_jod'],old=x['old_price_jod'] or '',cur='SAR',stock='InStock' if x['in_stock'] else 'OutOfStock',stock2='',image=x['image'],url=x['url']) for x in R]
def aw():
    # the shop's own menu pages, only those linked from its home page
    b='https://www.abdulwahed.com'; H=g(b+'/en') ; t=H.text if H is not None else ''
    K=sorted(set(re.findall(r'href="(/en/[^"#?]+)"',t))); C=[k for k in K if re.search(r'-c-\d+|/category|/c/',k)]; P=[k for k in K if '/product/' in k]
    print('AW links',len(K),'cats',len(C),C[:12],'products',len(P)); seen=set(P)
    for c in C[:150]:
        r=g(b+c); 
        if r is None or r.status_code!=200: continue
        n=set(re.findall(r'(/en/product/[a-z0-9%-]+-p-\d+)',r.text)); seen|=n; time.sleep(GAP)
    U=[b+x for x in seen]; print('AW products found',len(U)); R=[]; bad=0
    for u in U:
        if time.time()-START>CAP: break
        s=time.time(); r=g(u)
        if r is None or r.status_code!=200: bad+=1; continue
        q=r.text; pid=u.rsplit('-',1)[-1]; h=re.search(r'<h1[^>]*>(.*?)</h1>',q,re.S); tt=re.sub('<[^>]+>','',h[1]).strip() if h else ''
        m=re.search(r'\\"mobilePrice\\":\{\\"amount\\":([\d.]+),\\"currency\\":\\"SAR\\".{0,120}?\\"original_amount\\":([\d.]+)?',q)
        if m and tt: R.append(dict(store='Abdul Wahed',title=html.unescape(tt),brand='',sku=pid,mpn='',gtin=(re.search(r'\\"(?:gtin|barcode|ean)\\":\\"(\d{8,14})',q) or ['',''])[1],price=m[1],old=m[2] or '',cur='SAR',stock='OutOfStock' if re.search(r'\\"(?:in_?stock|isInStock)\\":false',q) else 'InStock',stock2='',image='',url=u))
        else:
            bad+=1
            if bad<3: print('AW no',u,tt[:80],[q[max(0,k.start()-60):k.start()+120] for k in list(re.finditer('mobilePrice|SAR',q))[:3]])
        time.sleep(max(0,GAP-(time.time()-s)))
    print('Abdul Wahed read',len(R),'bad',bad); return R
with T(6) as X: F=[X.submit(f) for f in (tam,saco,inf,saif,sams,aw)]
R=[]
for f in F:
    try: R+=f.result()
    except Exception as e: print('FAILED',repr(e))
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-more.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),Counter(x['store'] for x in R))
