import re,requests,bots,time,sections
S={"name":"3D I/O","base":"https://store.3dio.io","max_pages":30}
for k in range(4):
    try: h=requests.get(S["base"]+"/",headers=bots.HEADERS,timeout=30).text; print("ZZ ok try",k); break
    except Exception as e: print("ZZ",type(e).__name__); time.sleep(45)
else: raise SystemExit
L=sorted(set(re.findall(r'href="https://store\.3dio\.io(/[^"#?]+\.html)"',h))); C=[u for u in L if u.count("/")>=2]
print("ZZ CATS",C)
seen={}
for u in C:
    try: v=bots.magento({**S,"pages":[u]})
    except Exception as e: print("ZZ E",u,type(e).__name__); continue
    print("ZZ C",u,len(v),sum(r["url"] not in seen for r in v))
    for r in v: seen.setdefault(r["url"],r)
    time.sleep(1)
for r in seen.values(): print("ZZ P",sections.three_d(sections.tidy_3d(r["title"]),r["category"],float(r["price_jod"] or 0),True),"|",sections.tidy_3d(r["title"])[:60],"|",r["price_jod"],r["in_stock"],bool(r["image"]))
