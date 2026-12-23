import re,requests,bots
h=requests.get("https://store.3dio.io/",headers=bots.HEADERS,timeout=30).text
L=sorted(set(re.findall(r'href="https://store\.3dio\.io(/[^"#?]+\.html)"',h)))
for u in L:
    if u.count("/")>=2: print("ZZ",u)
