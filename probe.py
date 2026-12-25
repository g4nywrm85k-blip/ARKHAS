from lib_sa import *
def show(n,u,pats=(),w=250):
    r=g(u)
    if r is None: print('##',n,u,'NONE'); return ''
    t=r.text; print('##',n,r.status_code,len(t),r.url,flush=True)
    for p in pats:
        k=list(re.finditer(p,t)); print('   ',p,len(k))
        for x in k[:3]: print('       ',repr(t[max(0,x.start()-40):x.start()+w]))
    time.sleep(1.5); return t
t=show('extra robots','https://www.extra.com/robots.txt'); print(t[:3500])
for u in ['https://www.extra.com/en-sa/electronics/television/c/1-109','https://www.extra.com/en-sa/electronics/television/c/1-109?pageSize=96','https://www.extra.com/en-sa/electronics/television/c/1-109?q=:relevance&pageSize=96&pg=2']:
    t=show('extra list',u,[r'"priceData"',r'modelNumber|"model"|"sku"|"code":"1\d{8}"',r'selectedPageSize',r'unbxd|algolia|"totalNumberOfResults"|numberOfPages',r'productsInStock|inStockFlag'],500)
    print('   products',len(set(re.findall(r'/p/(1\d{8})',t))))
for u in ['https://gcc.luluhypermarket.com/robots.txt','https://gcc.luluhypermarket.com/en-sa/sitemap.xml','https://gcc.luluhypermarket.com/sitemap.xml','https://www.luluhypermarket.com/robots.txt','https://gcc.luluhypermarket.com/en-sa/electronics/']:
    t=show('lulu',u); print(t[:1500]); print([x for x in re.findall(r'<loc>(.*?)</loc>',t) if 'sa' in x][:20])
for u in ['https://www.mi.com/robots.txt','https://www.mi.com/sa-ar/','https://www.mi.com/sa/','https://www.mi.com/sa-ar/sitemap.xml','https://www.mi.com/sa-ar/store/','https://www.mi.com/sa-ar/product-list/xiaomi/']:
    t=show('mi',u,[r'(?i)SAR|ر\.س']); print(repr(t[:600])); print(sorted(set(re.findall(r'href="([^"]*sa[^"]*)"',t)))[:60])
for u in ['https://www.ikea.com/sa/en/','https://sik.search.blue.cdtapps.com/sa/en/product-list-page/more-products?category=st004&start=0&end=24','https://www.ikea.com/robots.txt','https://www.ikea.com/sitemaps/sitemap.xml']:
    t=show('ikea',u); print(repr(t[:900])); print([x for x in re.findall(r'<loc>(.*?)</loc>',t) if 'en-SA' in x][:10])
