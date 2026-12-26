import sys,re,time,json,random,urllib.robotparser as rp
sys.path.insert(0,'sa')
from lib_sa import *
from collections import Counter
# Mumzworld: what one product in a category page looks like
u='https://www.mumzworld.com/sa-en/c/toys-learning'
C=locs('https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_category.xml'); print(len(C)); T=[x for x in C if re.search(r'/sa-en/c/[a-z0-9-]+$',x) or re.search(r'/sa-en/[a-z0-9-]+$',x)]; print(T[:80])
D=Counter('/'.join(x.split('/sa-en/')[-1].split('/')[:3]) for x in C); print(D.most_common(90))
for v in ('https://www.mumzworld.com/sa-en/c/toys-learning','https://www.mumzworld.com/sa-en/toys-learning','https://www.mumzworld.com/sa-en/c/toys','https://www.mumzworld.com/sa-en/c/outdoor/swimming-beach-water-sports/swimming-pools'):
    r=g(v); t=r.text if r is not None else ''; print(r.status_code if r is not None else None,v,len(t)//1024,re.findall(r'"sku\\?":\\?"([^"\\]+)',t)[:5],len(set(re.findall(r'"sku\\?":\\?"([^"\\]+)',t))),re.findall(r'(?i)(?:total_?count|nbHits|nbPages|hitsPerPage|last_page|page_size)[^0-9]{1,8}(\d+)',t)[:8]); time.sleep(1.5)
i=t.find('sku'); 
for m in list(re.finditer(r'\\?"sku\\?":',t))[:2]: print(repr(t[max(0,m.start()-1200):m.start()+1800])); print('-----')
P=locs('https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_product_6.xml'); print(len(P),P[-3:])
for x in P[-2:]:
    r=g(x); print(r.status_code,x,len(r.text)//1024,str(_ld_products(r.text))[:900]); time.sleep(1.5)
# Jarir without books
S=locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'); A=[]
for x in S: A+=[y for y in locs(x) if not re.search(r'97[89]\d{10}|books?-|jrb\d|ebook|-book',y)]; time.sleep(1.2)
A=list(dict.fromkeys(A)); print('Jarir without books',len(A)); W=Counter()
for x in A:
    for w in set(re.findall(r'[a-z]{4,}',x.split('/sa-en/')[-1])): W[w]+=1
print(W.most_common(160)); print(random.sample(A,25))
