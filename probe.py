import re,time,json,requests,io
from bots import HEADERS
from bs4 import BeautifulSoup
from PIL import Image
V=json.load(open('tools/verify.json'))
s=requests.Session(); s.headers.update(HEADERS)
print(s.get('https://media.action.jo/robots.txt').text[:400])
r=s.get(V['media.action.jo'][0][1],timeout=30); m=re.search(r'srcset="([^"]*fit=contain[^"]*)"',r.text,re.I); print(m and re.findall(r'image/([^/]+)/\S+ (\d+w)',m[1]))
for p in ('w=440,h=440,f=webp,q=100,fit=contain/','w=300,f=webp,q=70,fit=cover/'):
    for u,_ in V['media.action.jo'][:8]:
        z=u.replace('media.action.jo/','media.action.jo/cdn-cgi/image/'+p); r=s.get(z,timeout=25); time.sleep(.6)
        print(p,r.status_code,r.headers.get('content-type'),len(r.content)//1024,'KB',Image.open(io.BytesIO(r.content)).size if r.ok else '')
