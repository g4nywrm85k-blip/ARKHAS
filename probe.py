import bots,run,csv,re,requests
H=bots.HEADERS
rows=bots.BOTS["shopify"]({"name":"EcoFlow Jordan","bot":"shopify","base":"https://www.trustenergy-jo.com/en"})
print("rows",len(rows),"priced",sum(bool(r["price_jod"]) for r in rows))
for r in rows:
    if r["price_jod"]: print(r["price_jod"],r["old_price_jod"],r["in_stock"],"|",r["title"],"|",r["category"][:40],"|",r["url"][-60:])
r=requests.get("https://www.trustenergy-jo.com/en/products/ecoflow-river-2-max-portable-power-station-500w-512wh",headers=H,timeout=40)
t=re.sub(r"<script.*?</script>|<style.*?</style>","",r.text,flags=re.S); t=re.sub(r"<[^>]+>"," ",t); t=re.sub(r"\s+"," ",t)
print("page",r.status_code,re.findall(r".{40}(?:JD|JOD|VAT|[Tt]ax).{40}",t)[:8])
