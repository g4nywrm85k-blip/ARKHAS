import sys
from lib_sa import *
import lib_sa
_r=lib_sa.row
def rowx(n,u,t):
    r=_r(n,u,t)
    if r:
        m=re.search(r'"purchasable":(\w+),"stock":\{"stockLevelStatus":\{"code":"(\w+)"[^}]*\},"stockLevel":(\d+)',t)
        r['stock']=('OutOfStock' if m[1]!='true' or m[2]=='outOfStock' else 'InStock') if m else 'Unknown'; r['stock2']='qty '+m[3] if m else ''
        w=re.search(r'"formattedValue":"[^"]*"[^{}]{0,80}\},"wasPrice"|"wasPrice":\{[^}]*?"value":([\d.]+)',t); r['old']=w[1] if w and w[1] else ''
    return r
lib_sa.row=rowx
PART=int(sys.argv[1]); first=open('tools/first.txt').read().split(); F=set(first); A=[]
for x in locs('https://www.extra.com/en-sa/sitemap.xml'):
    if '/Product-' in x: A+=locs(x)
A=[a for a in dict.fromkeys(A) if not re.search(r'/p/MP',a) and re.search(r'/p/(\w+)',a)]
O=[r'mobiles-tablets/mobiles/smartphone',r'electronics/television',r'large-appliances-/(refrig|washing|air-cond|dish|dryer|freez|cook)',r'computer/laptops',r'mobiles-tablets/(tablets|wearable)/',r'large-appliances',r'electronic-games/(device|console|play)',r'mobiles-tablets/(mobiles|tablets|wearable)(?!.*(?:case|cover|protector|strap|band))',r'small-appliances/(food|home-env)',r'electronics/(home-ent|audio)|video',r'electronic-games']
def rank(a):
    if re.search(r'/p/(\w+)',a)[1] in F: return -1
    for i,p in enumerate(O):
        if re.search(p,a,re.I): return i
B=sorted((rank(a),a) for a in A if rank(a) is not None); N=2800; print('eXtra wanted',len(B),'shared first',sum(b[0]==-1 for b in B))
R=read('eXtra',[b[1] for b in B][(PART-1)*N:PART*N])
from collections import Counter
print(Counter(r['stock'] for r in R),'with old price',sum(bool(r['old']) for r in R))
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-p.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
