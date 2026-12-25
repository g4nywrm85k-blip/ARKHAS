"""Saudi test prices -> the file the site engine reads. python3 conv_sa.py out.csv in1.csv in2.csv ..."""
import csv,re,sys
from run import FIELDS
RATE=5.29; seen=set(); n=0
num=lambda x: float(re.sub(r'[^\d.]','',str(x)) or 0)
with open(sys.argv[1],'w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,FIELDS); w.writeheader()
    for p in sys.argv[2:]:
        for r in csv.DictReader(open(p,encoding='utf8')):
            a=num(r['price']); o=num(r['old'])
            if not a or r["url"] in seen or r["store"]=="Alsaif Gallery": continue
            seen.add(r['url']) if r['store']!='Redsea' else None
            t=re.sub(r'\s*-\s*Jarir Bookstore KSA$','',r['title']).strip(); m=(r['mpn'] or (r['sku'] if r['store'] in('Redsea','Samsung') else '')).strip()
            if r['store']=='Jarir' and not (re.search(r'\d ?(GB|TB)\b',t) and not re.search('laptop|drive|ssd',t,re.I)) and m and m.lower() not in t.lower() and re.search('[A-Za-z]',m) and re.search(r'\d',m) and len(m)>5: t+=' '+m
            ok=('InStock' in r['stock'] or 'Limited' in r['stock']) and not re.search('out',r['stock2'],re.I)
            w.writerow(dict(store=r['store'],title=t,variant='',sku=m,price_jod=a/RATE,old_price_jod=o/RATE if o>a else '',in_stock=ok,url=r['url'],image=r['image'],category='',note='',scraped_at='2026-12-25',vendor=r['brand'],gtin=r['gtin'])); n+=1
print(n)
