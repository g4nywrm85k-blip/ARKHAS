import sys
from lib_sa import *
from collections import Counter
PART=int(sys.argv[1])
def extra():
    done=set(open('tools/done.txt').read().split()); A=[]
    for x in locs('https://www.extra.com/en-sa/sitemap.xml'):
        if '/Product-' in x: A+=locs(x)
    A=[a for a in dict.fromkeys(A) if not re.search(r'/p/MP',a) and re.search(r'/p/(\w+)',a) and re.search(r'/p/(\w+)',a)[1] not in done]
    O=[r'mobiles-tablets/mobiles/smartphone',r'electronics/television',r'large-appliances-/(refrig|washing|air-cond|dish|dryer|freez|cook)',r'computer/laptops',r'mobiles-tablets/(tablets|wearable)/',r'large-appliances',r'electronic-games/(device|console|play)',r'mobiles-tablets/(mobiles|tablets|wearable)(?!.*(?:case|cover|protector|strap|band))',r'small-appliances/(food|home-env)',r'electronics/(home-ent|audio)|video',r'electronic-games']
    def rank(a):
        for i,p in enumerate(O):
            if re.search(p,a,re.I): return i
    B=[(rank(a),a) for a in A]; B=[b for b in B if b[0] is not None]; B.sort()
    print('eXtra left',len(A),'wanted',len(B),Counter(b[0] for b in B)); N=2850
    U=[b[1] for b in B][(PART-1)*N:PART*N]; return read('eXtra',U)
def lulu():
    S=locs('https://gcc.luluhypermarket.com/en-sa/sitemap/products-1'); print('Lulu list',len(S),S[:6])
    W=re.compile(r'(?i)samsung|\blg\b|-lg-|hisense|tcl|sony|apple|iphone|ipad|macbook|galaxy|xiaomi|redmi|poco|honor|huawei|oppo|vivo|lenovo|\bhp-|asus|acer|dell|philips|braun|bosch|midea|haier|toshiba|panasonic|whirlpool|beko|candy|kenwood|moulinex|tefal|delonghi|ninja|dyson|anker|jbl|bose|playstation|xbox|nintendo|nikai|hommer|super-general|haam|gree|refrigerator|washing-machine|air-condition|smart-tv|led-tv|laptop|smartphone|air-fryer|vacuum-cleaner|microwave|blender|coffee-m')
    N=re.compile(r'(?i)shampoo|conditioner-\d+ml|toothp|toothbrush-(?!.*sonic)|razor|baby|diaper|avent|coffee-(?!ma)|juice|cream|soap|biscuit|cable|case|cover|screen-protect|bulb|battery-')
    U=[u for u in S if W.search(u) and not N.search(u)]; print('Lulu wanted',len(U),U[:5]); random.shuffle(U); return read('Lulu',U)
J=[extra,lulu] if PART==1 else [extra]
with T(2) as X: F=[X.submit(f) for f in J]
R=[]
for f in F:
    try: R+=f.result()
    except Exception as e: print('FAILED',repr(e))
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-p.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R))
