import json,io,base64,requests,time,gzip,os
from concurrent.futures import ThreadPoolExecutor as T
from collections import defaultdict
from PIL import Image
from bots import HEADERS
D=defaultdict(list)
for i,u in json.load(open('tools/img.json')): D[u.split('/')[2]].append((i,u))
def host(L):
    o={}; bad=0
    for i,u in L:
        try:
            r=requests.get(u,headers=HEADERS,timeout=30); im=Image.open(io.BytesIO(r.content)); 
            if im.mode in('RGBA','LA','P'):
                im=im.convert('RGBA'); w=Image.new('RGBA',im.size,'white'); w.alpha_composite(im); im=w
            im=im.convert('RGB'); im.thumbnail((220,220)); b=io.BytesIO(); im.save(b,'WEBP',quality=52); o[i]=base64.b64encode(b.getvalue()).decode()
        except Exception as e:
            bad+=1
            if bad<3: print(u,type(e).__name__)
        time.sleep(.4)
    print(L[0][1].split('/')[2],len(o),'bad',bad,flush=True); return o
with T(8) as x: R=list(x.map(host,D.values()))
o={k:v for r in R for k,v in r.items()}; os.makedirs('data',exist_ok=True)
open('data/prices-img.csv','w').write(json.dumps(o)); print(len(o),sum(map(len,o.values()))//1024,'KB')
