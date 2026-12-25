import json
from collections import Counter
d=json.load(open('data/list.json')); I=d['items']; o=json.load(open('data/offers.json'))['offers']
L={p['i']:[x for x in o[p['i']] if x[3]] for p in I}; N=Counter(len(v) for v in L.values())
two=[(max(x[1] for x in v)-min(x[1] for x in v),k,v) for k,v in L.items() if len(v)>1]
print('products',len(I),'live per n stores',sorted(N.items()),'2+',len(two),'3+',sum(len(v)>2 for _,_,v in two),'same',sum(a<1 for a,_,_ in two),'>=100',sum(a>=100 for a,_,_ in two),'>=10%',sum(a/max(x[1] for x in v)>=.1 for a,_,v in two))
w=Counter()
for a,k,v in two:
    if a>=1:
        m=min(x[1] for x in v)
        for x in v:
            if x[1]==m: w[x[0]]+=1
print('cheapest',w.most_common()); print('stores',[(s,sum(any(x[0]==s for x in v) for v in L.values())) for s in dict.fromkeys(x[0] for v in L.values() for x in v)])
nm={p['i']:p for p in I}; print('cats 2+',Counter(nm[k]['c'] for _,k,_ in two).most_common(10))
for a,k,v in sorted(two,key=lambda z:-z[0]/max(x[1] for x in z[2]))[:16]: print(round(a/max(x[1] for x in v)*100),nm[k]['n'][:60],[(x[0],x[1]) for x in v])
