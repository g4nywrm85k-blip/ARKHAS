import requests
H={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
r=requests.get("https://abulawi.com/wp-json/wc/store/v1/products",params={"per_page":50,"page":1},headers=H,timeout=60)
print(r.status_code,r.headers.get("x-wp-total"),r.text[:150])
