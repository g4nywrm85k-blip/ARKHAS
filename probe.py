import re,requests,bots,json
g=lambda u:requests.get(u,headers=bots.HEADERS,timeout=40).text
h=g("https://mikroelectron.com/category/filament"); i=h.find('"cover"'); print("ZZ cat",len(h),h.count('"cover"'),h.count("/product/"),h[max(0,i-900):i+900].replace("\n"," "))
print("ZZ next",re.findall(r'<script id="__NEXT_DATA__"[^>]*>(.{0,300})',h)[:1], re.findall(r'[?&]page=\d+',h)[:5], re.findall(r'"(?:total|lastPage|last_page|totalPages|pages|count)":\d+',h)[:8])
u=re.findall(r'/product/me-\d+',h)[:3]; print("ZZ links",u)
q=g("https://mikroelectron.com"+(u[0] if u else "/product/me-6743")); print("ZZ prod",len(q),[json.dumps(x,ensure_ascii=False)[:900] for x in bots._ld_products(q)][:1]); 
for m in list(re.finditer(r'"price"',q))[:3]: print("ZZ price",q[max(0,m.start()-300):m.start()+200].replace("\n"," "))
print("ZZ meta",re.findall(r'<meta[^>]+(?:price|og:title|currency)[^>]*>',q)[:6])
