import re,requests,bots,json,collections
g=lambda u:requests.get(u,headers=bots.HEADERS,timeout=40).text
A=[]
for n in (0,1):
    L=re.findall(r"<loc>(.*?)</loc>",g(f"https://mikroelectron.com/sitemap-{n}.xml")); A+=L; print("ZZ",n,len(L),L[:3],L[len(L)//2:len(L)//2+3])
print("ZZ shapes",collections.Counter(re.sub(r"https://[^/]+","",u).split("/")[1] if u.count("/")>2 else "" for u in A).most_common(12))
K=[u for u in A if re.search(r"3d-?print|filament|-pla|petg|creality|bambu|ender|resin",u,re.I)]; print("ZZ 3d",len(K),K[:25])
P=[u for u in K if "product" in u] or K
for u in P[:4]:
    h=g(u); d=bots._ld_products(h); print("ZZ P",u,len(h),[json.dumps({k:p.get(k) for k in("name","sku","brand","category","offers")},ensure_ascii=False)[:500] for p in d][:1], re.findall(r"[^<>]{0,30}(?:JOD|JD|د\.أ)[^<>]{0,20}",h)[:4])
