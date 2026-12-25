"""Saudi test prices -> the file the site engine reads. python3 conv_sa.py out.csv in1.csv in2.csv ..."""
import csv,re,sys
from run import FIELDS
import json,os
RATE=5.29; seen=set(); n=0
# real stock seen on the page for shops whose page data always says 'in stock'
STK={u:st for u,st,_ in json.load(open('../sa/stock2.json'))} if os.path.exists('../sa/stock2.json') else {}
def cat(t,u):
    # a section hint where the title alone is not clear ("Split AC", "Xiaomi 17T")
    if re.search(r'/(?:smartphone|television|laptops)/',u): return {'smartphone':'Mobile Phones','television':'Televisions','laptops':'Laptops'}[re.search(r'/(smartphone|television|laptops)/',u)[1]]
    if re.search(r'(?i)deflector|bracket|cover|remote|copper|pipe|cleaner|cooler|heater|vacuum',t): return ''
    if re.search(r'(?i)\bbtu\b|\b(?:split|window|cassette|duct|floor.?standing|concealed)[ -]*(?:inverter )?a\.?c\b',t): return 'Air Conditioners'
    if re.search(r'(?i)^(?:xiaomi|redmi|poco|itel|tecno|infinix|zte|oppo|vivo|realme|honor|huawei|nothing|motorola|nokia)\b',t) and re.search(r'(?i)\b\d{2,4} ?(?:gb|tb)\b|\d\+\d{2,3}\b',t) and not re.search(r'(?i)\bpad\b|tablet|tab\b|watch|band|laptop|book|buds|tv\b',t): return 'Mobile Phones'
    return ''
num=lambda x: float(re.sub(r'[^\d.]','',str(x)) or 0)
with open(sys.argv[1],'w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,FIELDS); w.writeheader()
    for p in sys.argv[2:]:
        for r in csv.DictReader(open(p,encoding='utf8')):
            a=num(r['price']); o=num(r['old'])
            if not a or r["store"]=="LG" or (r["url"],r["mpn"] if r["store"]=="Apple" else "") in seen or (r["store"]=="Alsaif Gallery" and "d6" in p): continue
            seen.add((r['url'],r['mpn'] if r['store']=='Apple' else '')) if r['store']!='Redsea' else None
            t=re.sub(r'(?i)\s*-\s*Jarir Bookstore( KSA)?$','',r['title']).strip().replace(' | ',' '); m=(r['mpn'] or (r['sku'] if r['store'] in('Redsea','Samsung') else '')).strip()
            if r['store']=='Jarir' and not (re.search(r'\d ?(GB|TB)\b',t) and not re.search('laptop|drive|ssd',t,re.I)) and m and m.lower() not in t.lower() and re.search('[A-Za-z]',m) and re.search(r'\d',m) and len(m)>5: t+=' '+m
            ok=('InStock' in r['stock'] or 'Limited' in r['stock']) and not re.search('out',r['stock2'],re.I)
            if r['store'] in ('Zagzoog','Infiniarc') and STK: ok=STK.get(r['url'],'') in ('add to cart','in stock')
            if r['store']=='eXtra' and not r['stock2'].startswith('qty'): continue  # old reading without real stock
            w.writerow(dict(store=r['store'],title=t,variant='',sku=m,price_jod=a/RATE,old_price_jod=o/RATE if o>a else '',in_stock=ok,url=r['url'],image=r['image'],category=cat(t,r['url']),note='',scraped_at='2026-12-25',vendor=r['brand'],gtin=r['gtin'])); n+=1
print(n)
