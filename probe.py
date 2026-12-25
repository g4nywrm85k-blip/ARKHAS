import re,time,json,requests
from urllib.parse import urljoin
from bots import HEADERS
from bs4 import BeautifulSoup
V=json.load(open('tools/verify.json'))
s=requests.Session(); s.headers.update(HEADERS)
def get(u):
    try:
        r=s.get(u,timeout=25); time.sleep(.6); ct=r.headers.get('content-type','')
        return (len(r.content)//1024 if r.status_code==200 and 'image' in ct else -1), r.status_code
    except Exception as e: return -1,type(e).__name__
def wp(sz): return lambda u: re.sub(r'(-scaled)?(\.\w+)$',lambda m:f'-{sz}{m[2]}',u) if '/wp-content/uploads/' in u and not re.search(r'-\d+x\d+\.\w+$',u) else None
C={'300x300':wp('300x300'),'600x600':wp('600x600'),
 'odoo512':lambda u:u.replace('image_1920','image_512') if 'image_1920' in u else None,
 's400':lambda u:re.sub(r'=s1000$','=s400',u) if u.endswith('=s1000') else None,
 'ikea_s3':lambda u:u.replace('_s5.','_s3.') if '_s5.' in u else None,
 'wix':lambda u:u.replace('w_500,h_500','w_350,h_350') if 'w_500,h_500' in u else None}
seen={}
for h,L in V.items():
    L=L[:8]; full=[get(x[0]) for x in L]; ok=[a for a,_ in full if a>=0]
    print(h,f'full {len(ok)}/{len(L)} avg {sum(ok)//max(1,len(ok))} KB max {max(ok or [0])}',[b for a,b in full if a<0],flush=True)
    for n,f in C.items():
        c=[f(x[0]) for x in L]; c=[x for x in c if x]
        if not c: continue
        r=[get(x) for x in c]; ok=[a for a,_ in r if a>=0]; print('    ',n,f'{len(ok)}/{len(c)} avg {sum(ok)//max(1,len(ok))} KB',flush=True)
    # what the shop's own page uses for its small pictures
    if 'wp-content' in L[0][0] or h in ('media.action.jo','images.gts.jo','eagleco.net','media.ayyadpc.com','os-jo.com','www.shalati.com','rokonbaghdad-jo.com','homeplug.jo','image.citycenter.jo','printie3d.com'):
        try:
            r=s.get(L[0][1],timeout=30); b=BeautifulSoup(r.text,'html.parser'); S=[]
            for i in b.find_all('img'):
                for k in ('src','data-src','srcset','data-srcset'):
                    v=i.get(k) or ''
                    if v and 'data:' not in v[:6] and 'logo' not in v.lower(): S.append(f"{k}={v[:260]}")
            S=list(dict.fromkeys(S)); print('     page',r.status_code,len(S)); [print('       ',x) for x in S[-4:]]
        except Exception as e: print('     page',repr(e)[:80])
        time.sleep(1.5)
