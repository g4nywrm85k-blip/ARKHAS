import re,time,json,requests,io
from bots import HEADERS
from bs4 import BeautifulSoup
from PIL import Image
V=json.load(open('tools/verify.json'))
s=requests.Session(); s.headers.update(HEADERS)
def get(u):
    try:
        r=s.get(u,timeout=25); time.sleep(.6)
        if r.status_code!=200 or 'image' not in r.headers.get('content-type',''): return None
        try: d=Image.open(io.BytesIO(r.content)).size
        except Exception: d=('?','?')
        return len(r.content)//1024,d
    except Exception as e: return None
def sub(a,b): return lambda u: re.sub(a,b,u) if re.search(a,u) else None
W=lambda z:sub(r'^(?!.*-\d+x\d+\.\w+$)(.*?)(-scaled)?(\.\w+)$',rf'\1-{z}\3')
C={'media.ayyadpc.com':[sub(r'\.\w+$','-320w.webp'),sub(r'\.\w+$','-640w.webp')],
'images.gts.jo':[sub(r'-1000x700(\.\w+)$',r'-550x400\1'),sub(r'-1000x700(\.\w+)$',r'-250x250\1')],
'os-jo.com':[sub(r'-1200x1200(\.\w+)$',r'-400x400\1')],
'www.shalati.com':[sub(r'-1200x1200(\.\w+)$',r'-520x520\1')],
'www.ikea.com':[sub(r'_s5\.','_s4.'),sub(r'_s5\.','_s3.')],
'files.cdn-files-a.com':[sub(r'/normal_','/400_')],'static.s123-cdn-static-d.com':[sub(r'/normal_','/400_')],
'iservicejo.com':[W('400x400'),W('300x300')],'www.youcamjor.com':[W('430x430'),W('300x300')],'wetechjo.com':[W('300x300')],'pccircle.com':[W('600x600'),W('300x300')],'theoutfit.me':[W('600x600')],'bashitidepot.com':[W('600x600')],
'newtonstores.com':[sub('image_1920','image_512'),sub('image_1920','image_256')],'lh3.googleusercontent.com':[sub('=s1000$','=s400')],'newvision.jo':[W('430x430')],'garmin.jo':[sub('-xl.jpg','-lg.jpg')]}
for h,F in C.items():
    for k,f in enumerate(F):
        c=[f(x[0]) for x in V[h]]; c=[x for x in c if x]
        if not c: print(h,k,'none'); continue
        r=[get(x) for x in c]; ok=[a for a in r if a]; print(h,c[0][-32:],f'{len(ok)}/{len(c)} avg {sum(a for a,_ in ok)//max(1,len(ok))} KB',[a[1] for a in ok[:4]],flush=True)
for u in ('https://action.jo/en',V['media.action.jo'][0][1],'https://eagleco.net/',V['homeplug.jo'][0][1],'https://homeplug.jo/','https://newvision.jo/shop/'):
    try:
        r=s.get(u,timeout=30); b=BeautifulSoup(r.text,'html.parser'); S=[]
        print('PAGE',u,r.status_code)
        for i in b.find_all(['img','source']):
            for k in ('src','data-src','srcset','data-srcset'):
                v=i.get(k) or ''
                if re.search(r'media\.action|/uploads/|/media/catalog',v): S.append(f'{k}={v[:300]}')
        for x in list(dict.fromkeys(S))[3:8]: print('   ',x)
    except Exception as e: print(repr(e)[:80])
    time.sleep(1.5)
top=s.get('https://habibideal.com/d/top.json'); print('top.json',len(top.content)//1024,'KB, sent',top.headers.get('content-length'),top.headers.get('content-encoding'))
for k in top.json()['cats']:
    r=s.get(f'https://habibideal.com/d/c-{k}.json',stream=True); print(k,'sent',int(r.headers.get('content-length',0))//1024,'KB'); r.close()
