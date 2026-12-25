from lib_sa import *
from collections import Counter
t=g('https://www.jarir.com/robots.txt').text
i=t.find('DEFAULT FOR ALL OTHER'); print(t[i:i+3000]); print(re.findall(r'(?i)crawl-delay.*',t))
C=locs('https://www.jarir.com/sa-en/media/sitemap/sitemap_sa_en_category_1.xml')
print('categories',len(C)); print([c.replace('https://www.jarir.com/sa-en/','') for c in C][:400])
L=locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'); A=[]
for x in L:
    if 'product' in x: A+=locs(x); time.sleep(1.2)
print('all',len(A))
def tail(u):
    w=u.rsplit('/',1)[-1].replace('.html','').split('-'); return '-'.join(w[-3:-1])
c=Counter(tail(u) for u in A); print(c.most_common(260))
W=re.compile(r'smartphone|laptop|tablet|television|smart-tv|-tvs?-|monitor|headphone|earbud|smartwatch|smart-watch|console|printer|camera|speaker|router|ipad|iphone|galaxy|macbook|playstation|xbox|nintendo',re.I)
E=[u for u in A if W.search(u) and not re.search(r'book|978[0-9]{10}',u.rsplit('/',1)[-1].replace('macbook','').replace('notebook',''))]
print('electronics',len(E)); random.shuffle(E); print(E[:25])
for u in E[:4]:
    r=g(u); print(u,r.status_code,len(r.text)); print('  ',row('Jarir',u,r.text))
    for k in list(re.finditer(r'(?i)(final_price|"price"|special_price|sku"|gtin|barcode|stock)',r.text))[:12]: print('    ',repr(r.text[max(0,k.start()-60):k.start()+110]))
    time.sleep(1.5)
