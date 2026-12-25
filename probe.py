from lib_sa import *
from collections import Counter
A=[]
for x in locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'):
    if 'product' in x: A+=[html.unescape(u).replace(' ','') for u in locs(x)]; time.sleep(1.2)
W=re.compile(r'smartphones?-|smart-phones?-|laptops?-|tablet-pc-|smart-tvs?-|-tvs?-|monitors?-|headphones?-|earphones?-|headsets?-|earbuds|smart-watch(?:es)?-|consoles?-|printers?-|cameras?-|speakers?-|soundbars?-|routers?-|projectors?-|air-condition|refriger|washing|vacuum|coffee-m|air-fry|microwave|desktop|all-in-one',re.I)
N=re.compile(r'accessor|cases?-|cover|sleeve|bands?-|protect|strap|bags?-|cable|charger|ink|toner|cartridge|/[^/]*(?:97[89][0-9]{10})|renewed|gift|toy|book-|books-|ebook|stand|mount|skin',re.I)
E=[u for u in dict.fromkeys(A) if W.search(u.rsplit('/',1)[-1]) and not N.search(u)]
print('all',len(A),'wanted',len(E)); print(Counter('-'.join(u.rsplit('/',1)[-1].replace('.html','').split('-')[-3:-1]) for u in E).most_common(60))
P=re.compile(r'smartphone|smart-phone|laptop|tablet-pc|smart-tv|-tvs?-|console',re.I)
a=[u for u in E if P.search(u)]; b=[u for u in E if u not in set(a)]; random.shuffle(a); random.shuffle(b)
R=read('Jarir',a+b)
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-jarir.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R))
