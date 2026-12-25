from lib_sa import *
import lib_sa
R=[]
for i in range(1,30):
    r=g(f'https://sonyworld.sa/en/products.json?limit=250&page={i}')
    P=r.json()['products'] if r is not None and r.status_code==200 else []
    if not P: print('Sony stop',i,r.status_code if r is not None else None); break
    for q in P:
        for v in q['variants']: R.append(dict(store='Sony World',title=q['title']+('' if v['title']=='Default Title' else ' '+v['title']),brand=q['vendor'],sku=v.get('sku') or '',mpn=v.get('sku') or '',gtin=v.get('barcode') or '',price=v['price'],old=v.get('compare_at_price') or '',cur='SAR',stock='InStock' if v.get('available') else 'OutOfStock',stock2='',image=(q.get('images') or [{}])[0].get('src',''),url='https://sonyworld.sa/en/products/'+q['handle']))
    time.sleep(1.5)
print('Sony World',len(R),R[:3])
os.makedirs('data',exist_ok=True)
with open('data/prices-sony.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
def look(n,u,pat='',links=''):
    r=g(u)
    if r is None: print('##',n,u,'NONE'); return ''
    t=r.text; print('##',n,r.status_code,len(t),r.url,flush=True)
    for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S):
        if 'Product' in s: print('   LD',s[:500].replace('\n',' '))
    for p in [pat] if pat else []:
        k=list(re.finditer(p,t)); print('   ',p,len(k)); [print('       ',repr(t[max(0,x.start()-120):x.start()+160])) for x in k[:4]]
    if links: print('   links',len(set(re.findall(links,t))),sorted(set(re.findall(links,t)))[:12])
    time.sleep(1.3); return t
def sm(n,u,filt):
    try: L=tree(u)
    except Exception as e: L=[]; print(n,repr(e))
    M=[x for x in L if re.search(filt,x)]; print('SM',n,len(L),len(M),M[:5],L[:3],flush=True); return M
for n,u,f in [('dyson','https://www.dyson.sa/media/sa/sitemap_en.xml','.'),('zamil','https://zamilac.com/sitemap-en.xml','product'),('honor','https://www.honor.com/honor-all-sitemap.xml','/sa-en/')]:
    M=sm(n,u,f)
    for x in M[len(M)//2:len(M)//2+2]: look(n,x,r'SAR|"price"')
look('lg','https://www.lg.com/sa_en/tv-soundbars/all-tvs/',r'SAR|"price"|obsSellingPrice',r'href="(/sa_en/[^"]+)"')
look('lg2','https://www.lg.com/sa_en/laundry/washing-machines/',r'SAR|"price"|obsSellingPrice',r'href="(/sa_en/[^"]+)"')
t=g('https://www.lg.com/robots.txt').text; print('LG robots',t[:900])
look('huawei','https://consumer.huawei.com/sa-en/shop/',r'SAR|"price"',r'href="([^"]*sa-en/shop[^"]+)"')
look('huawei2','https://consumer.huawei.com/sa-en/phones/',r'SAR|"price"')
look('apple','https://www.apple.com/sa/shop/buy-iphone',r'SAR|"price"|ر\.س',r'href="([^"]*/sa/shop/buy-iphone[^"]*)"'); print('APPLE robots',g('https://www.apple.com/robots.txt').text[:1500])
look('honor','https://www.honor.com/sa-en/shop/',r'SAR|"price"')
look('philips','https://www.philips.sa/en/c-m-ho/cooking/airfryer/latest',r'SAR|"price"')
look('hp','https://www.hp.com/sa-en/shop/laptops.html',r'SAR|"price"')
look('delonghi','https://www.delonghi.com/en-sa/c/coffee',r'SAR|"price"',r'href="([^"]*/en-sa/p[^"]*)"')
for u in ['https://www.samsung.com/robots.txt','https://bhstore.com.sa/robots.txt','https://bhstore.com.sa/sa-en','https://bhstore.com.sa/sitemap.xml','https://api.bhstore.com.sa/']: print('##',u,(lambda r:(r.status_code,r.text[:900]) if r is not None else None)(g(u)))
