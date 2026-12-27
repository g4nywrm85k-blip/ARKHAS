import requests,re
H={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
for u in ("https://darwishelectronics.jo/","https://store.jordan-automation.com/"):
    try:
        r=requests.get(u,headers=H,timeout=40); t=r.text
        print("##",u,r.status_code,r.headers.get("cf-mitigated"),len(t),"prices",len(re.findall(r"JOD|JD|د\.ا|دينار",t)),re.findall(r"<title>(.*?)</title>",t)[:1])
    except Exception as e: print("## err",u,type(e).__name__)
# daily try 2026-12-27
