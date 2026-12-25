import re,requests
from bots import HEADERS
t=requests.get("https://arabiemart.com/jo-en/category/electronics",headers=HEADERS,timeout=60).text
print(sorted(set(re.findall(r'(?:src|srcSet|srcset)="([^"]{5,260})',t)))[:14])
import html
for m in re.findall(r'<img[^>]+>',t)[:6]:print(html.unescape(m)[:600])
F="https://storage.googleapis.com/clean-acabes-gcp-pro-cdn-emart-gcs01/JO_Image-991f96f0-5d57-4b8e-8fea-b8f601be10b120260316133928.jpeg_GyrToi.jpeg"
from urllib.parse import quote
for w in(384,640,828):
    u=f"https://arabiemart.com/_next/image?url={quote(F,safe='')}&w={w}&q=75"
    r=requests.get(u,headers=HEADERS,timeout=60);print(w,r.status_code,r.headers.get("content-type"),len(r.content),r.headers.get("cache-control"),r.text[:80] if r.status_code!=200 else "")
r=requests.get("https://theoutfit.me/wp-content/uploads/196012513628.jpg",headers={"User-Agent":HEADERS["User-Agent"]},timeout=40);print(r.status_code,r.headers.get("content-type"))
