"""Puts tonight's shops together:  python sa/collect.py <folder with tonight's csv files> <folder with last night's branch> <date>
A shop that failed or came back much smaller keeps its last good prices for up to 3 nights, marked with the day they were read."""
import csv,glob,gzip,json,os,sys
from collections import Counter
new,last,day=sys.argv[1:4]
F='store title brand sku mpn gtin price old cur stock stock2 image url offer offer_until read_on'.split()
J=lambda p,d:json.load(open(p)) if os.path.exists(p) else d
good=J(f'{last}/good.json',{}); prev={}
P=sorted(glob.glob(f'{last}/prices-sa-*.csv.gz'))
if P:
    for r in csv.DictReader(gzip.open(P[-1],'rt',encoding='utf8',newline='')): prev.setdefault(r['shop'],[]).append(r)
ALL='extra jarir almanea khunaizan tamkeen saco alsaif zamil abdulwahed redsea sony apple samsung zagzoog infiniarc bh hnak'.split()
out=[]; H=[f'Saudi prices {day}']; bad=[]
for s in ALL:
    f=[x for x in glob.glob(f'{new}/**/{s}.csv',recursive=True)]; R=list(csv.DictReader(open(f[0],encoding='utf8',newline=''))) if f else []
    n=len(R); g=good.get(s,{}).get('n',0); note=''
    if n<max(3,.6*g):
        o=prev.get(s,[]); age=(__import__('datetime').date.fromisoformat(day)-__import__('datetime').date.fromisoformat(good[s]['day'])).days if g else 99
        bad.append(f'{s}: read {n}, normally {g}')
        if o and age<=3: R=o; note=f' - kept prices of {good[s]["day"]}'
        elif g: R=[]; note=' - left out, too old'
    else:
        good[s]={'n':max(n,int(.8*g)),'day':day}
        old={r['url']+r['sku']:r['price'] for r in prev.get(s,[])}; ch=[(float(old[k]),float(r['price'])) for r in R if (k:=r['url']+r['sku']) in old and float(old[k])!=float(r['price'])]
        jump=sum(b<a*.4 or b>a*2.5 for a,b in ch); note=f' - {len(ch)} prices changed'+(f', {jump} by a lot' if jump else '')
        if len(old)>50 and jump>.05*len(old): bad.append(f'{s}: {jump} prices jumped, check the reader')
        for r in R: r['read_on']=day
    for r in R: r['shop']=s
    out+=R; H.append(f'{s:12} {len(R):6} in stock {sum(r["stock"] in ("InStock","LimitedAvailability") for r in R):6} offers {sum(bool(r.get("offer")) for r in R):5}{note}')
H.append(f'total {len(out)}'); H.append('PROBLEMS: '+('; '.join(bad) or 'none'))
os.makedirs(last,exist_ok=True)
with gzip.open(f'{last}/prices-sa-{day}.csv.gz','wt',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,['shop']+F,restval='',extrasaction='ignore'); w.writeheader(); w.writerows(out)
json.dump(good,open(f'{last}/good.json','w')); open(f'{last}/health-{day}.txt','w').write('\n'.join(H)+'\n'); print('\n'.join(H))
for x in sorted(glob.glob(f'{last}/prices-sa-*.csv.gz'))[:-40]+sorted(glob.glob(f'{last}/health-*.txt'))[:-60]: os.remove(x)
