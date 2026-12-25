import json,requests,collections
from concurrent.futures import ThreadPoolExecutor
P=json.load(open("pics.json"))
UA={"User-Agent":"HabibiDealsPriceBot/1.0 (+https://habibideal.com)","Accept":"image/avif,image/webp,image/*,*/*;q=0.8"}
F="https://storage.googleapis.com/clean-acabes-gcp-pro-cdn-emart-gcs01/JO_Image-991f96f0-5d57-4b8e-8fea-b8f601be10b120260316133928.jpeg_GyrToi.jpeg"
r=requests.get(F,headers=UA,timeout=30);print("FRIDGE",r.status_code,dict(r.headers),r.content[:200])
def t(u):
    try:
        r=requests.get(u,headers=UA,timeout=25,stream=True);b=next(r.iter_content(16),b"");r.close()
        return (r.status_code,r.headers.get("content-type","")[:40],r.headers.get("content-length") if r.status_code==200 and int(r.headers.get("content-length") or 9999)<600 else ""),u
    except Exception as e:return (repr(e)[:50],"",""),u
with ThreadPoolExecutor(12) as x:
    for k,v in P.items():
        R=list(x.map(t,v));c=collections.Counter(a for a,u in R);bad=[u for a,u in R if a[0]!=200 or not str(a[1]).startswith("image")]
        print(k,len(v),dict(c),bad[:2] if bad else "",flush=True)
