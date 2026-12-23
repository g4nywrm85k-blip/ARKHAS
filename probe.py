import re,requests,bots
B="https://volumejo.com"
r=requests.get(B+"/robots.txt",headers=bots.HEADERS,timeout=20); print("ROB",r.status_code,r.text[:700].replace("\n"," ; "))
h=requests.get(B,headers=bots.HEADERS,timeout=20).text
print("TXT",re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>"," ",h,flags=re.S))[:900]); print("LEN",len(h),"shopify" in h.lower(),"woocommerce" in h.lower(),"__NEXT" in h, re.findall(r'src="([^"]+)"',h)[:8])
for p in ("/products.json?limit=3","/wp-json/wc/store/v1/products?per_page=3","/sitemap.xml"):
    x=requests.get(B+p,headers=bots.HEADERS,timeout=20); print("GET",p,x.status_code,x.headers.get("content-type"),x.text[:500].replace("\n"," "))
