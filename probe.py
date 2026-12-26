import sys; sys.path.insert(0,'sa'); sys.path.insert(0,'.')
from lib_sa import *
r=g('https://alassly.com/robots.txt'); print(r.status_code,r.text[:600]); M=re.findall(r'(?im)^sitemap:\s*(\S+)',r.text) or ['https://alassly.com/sitemap.xml']; print(M)
A=[]
for m in M:
    L=locs(m); print(m,len(L),L[:6])
    for x in L:
        if '.xml' in x: k=locs(x); print('  ',x,len(k),k[1:3]); A+=k
        else: A.append(x)
P=[u for u in dict.fromkeys(A) if re.search(r'/p\d{5,}|/p/|product',u)]; print(len(A),len(P))
for u in random.sample(P,min(3,len(P))): r=g(u); print(r.status_code,u); print(str(row('x',u,r.text))[:400]); time.sleep(1)
r=g('https://alsdairi.sa/sitemap.xml'); A=[]
for x in locs('https://alsdairi.sa/sitemap.xml'):
    if 'product' in x: A+=locs(x)
print('sdairi',len(A)); u=A[5]; t=g(u).text; print(u,len(t),re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S)[:3].__repr__()[:900]); print([t[max(0,m.start()-60):m.start()+80] for m in list(re.finditer('"price|data-price|sale_price',t))[:5]])
