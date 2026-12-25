from lib_sa import *
def look(n,u,pat,w=420,k=3,b=200):
    r=g(u)
    if r is None: print('##',n,'NONE'); return ''
    t=r.text; print('##',n,r.status_code,len(t),r.url)
    for p in pat:
        m=list(re.finditer(p,t)); print('  ',p,len(m)); [print('      ',repr(t[max(0,x.start()-b):x.start()+w])) for x in m[:k]]
    time.sleep(1.3); return t
t=look('apple','https://www.apple.com/sa-en/shop/buy-iphone',[r'buy-iphone/[\w-]+'],160,3)
L=sorted(set(re.findall(r'/sa-en/shop/buy-iphone/[\w-]+',t))); print(L)
if L: look('apple2','https://www.apple.com'+L[0],[r'"partNumber"',r'"fullPrice"',r'"sku"',r'"prices"'],600,2)
for x in ['buy-mac/macbook-air','buy-ipad/ipad-air','buy-watch','buy-airpods']: look('apple '+x,'https://www.apple.com/sa-en/shop/'+x,[r'"partNumber"',r'"fullPrice"'],300,1)
look('hp','https://www.hp.com/sa-en/shop/laptops-tablets.html',[r'data-price-amount',r'product-item-info',r'data-product-sku|data-sku|"sku"',r'Page|page-link|\?p=2'],900,2)
r=g('https://www.hp.com/robots.txt').text; print('HP robots',[l for l in r.splitlines() if re.search(r'^User-agent: \*|shop|\?|sa-en',l)][:60])
look('honor','https://www.honor.com/sa-en/shop/',[r'"price"\s*:',r'data-price',r'data-(?:sku|spu)',r'SAR(?:&nbsp;| )?\s*\d'],700,2); look('honor2','https://www.honor.com/sa-en/phones/',[r'SAR(?:&nbsp;| )?\s*\d',r'"price"'],400,2)
t=look('lulu','https://gcc.luluhypermarket.com/en-sa/bosch-series-4-front-load-washer-dryer-9-5-kg-1400-rpm-black/p/2474786/',[r'(?i)retail_price',r'(?i)in_stock',r'"price',r'SAR'],300,3)
S=locs('https://gcc.luluhypermarket.com/en-sa/sitemap/products-1'); print('LULU',len(S),len([x for x in S if re.search(r'gb|inch|kg|litre|btu|w-',x)])); print(S[::60])
