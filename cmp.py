import csv,json,re,sys
from collections import defaultdict,Counter
M=list(csv.DictReader(open('data/matched.csv'))); pid={r['url']:r['id'] for r in M}
src=[l for l in csv.DictReader(open('data/prices-2026-12-25.csv')) if l['in_stock']=='True']
nz=lambda x:re.sub(r'[^A-Z0-9]','',x.upper())
B=defaultdict(list)
for r in src:
    e=r['gtin'].lstrip('0')
    if 8<=len(e)<=14 and e.isdigit(): B['G'+e].append(r)
    m=nz(re.split(r'[./( ]',r['sku'])[0])
    if len(m)>=6 and re.search('[A-Z]',m) and re.search(r'\d',m): B['M'+m].append(r)
miss=[];drop=Counter()
for k,g in B.items():
    if len({r['store'] for r in g})<2: continue
    ids={pid.get(r['url']) for r in g}
    if None in ids: 
        for r in g:
            if r['url'] not in pid: drop[r['store']]+=1
    if len(ids-{None})>1 or None in ids: miss.append((k,g))
print('missed groups',len(miss),drop)
for k,g in miss[::max(1,len(miss)//28)]: print(k,[(r['store'],round(float(r['price_jod'])*5.29),r['title'][:58],pid.get(r['url'],'-')[:5]) for r in g])
