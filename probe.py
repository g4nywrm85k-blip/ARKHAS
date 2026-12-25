from lib_sa import *
import urllib.robotparser as rp
print(g('https://www.hnak.com/robots.txt').text[:1800])
A=[]; M=locs('https://www.hnak.com/media/sitemap/sitemap_extended_en_index.xml'); print(M[:20])
for m in M:
    a=locs(m); print(m,len(a),a[:2]); A+=a; time.sleep(1)
A=list(dict.fromkeys(A)); from collections import Counter
print(len(A),Counter('/'.join(u.split('/')[3:5]) if u.count('/')>4 else 'root' for u in A).most_common(8)); random.shuffle(A)
KW=re.compile(r'tv|refriger|iphone|galaxy|washing|split|fryer|laptop',re.I); P=[u for u in A if KW.search(u)][:3]
for u in P:
    r=g(u); t=r.text; print('##',r.status_code,len(t),u); q=row('Hnak',u,t); print('row',q)
    if not q or not q['price']:
        for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S)[:3]: print('LD',s[:600])
        seen=0
        for k in re.finditer(r'(?i)(final_price|special_price|"price"|salable|is_in_stock|stock_status|barcode|"sku|model|mpn|cash ?back|coupon)',t):
            seen+=1
            if seen%9==1 and seen<90: print('   ',repr(t[max(0,k.start()-60):k.start()+130]))
    time.sleep(1.5)
for b in ['https://shaker-store.com','https://arrow.sa']:
    r=g(b); t=r.text; print('=====',b,len(t),sorted(set(re.findall(r'href="([^"#?]+)"',t)))[:40]); q=g(b+'/robots.txt'); print(q.status_code,q.text[:300]); time.sleep(1)
