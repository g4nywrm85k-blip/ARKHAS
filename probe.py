import urllib.request,urllib.error
u="https://www.dumyah.com/en/electronics/television-and-video/televisions/hisense-tv-65-inch-uhd-4k"
try:
    r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}),timeout=30);b=r.read().decode("utf8","replace");print("##",r.status,len(b),"379.00" in b)
except urllib.error.HTTPError as e: print("##",e.code,e.headers.get("cf-mitigated"),e.read(300).decode("utf8","replace").replace("\n"," ")[:150])
except Exception as e: print("## err",e)
