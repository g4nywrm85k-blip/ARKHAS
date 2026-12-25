import re,html,requests,collections
from concurrent.futures import ThreadPoolExecutor as T
from bots import HEADERS
from stores import STORES
from urllib.parse import urlsplit
BAD={'p','reel','reels','explore','stories','tv','accounts','share','sharer','about','legal','developer','web','embed.js','static'}
def find(t):
    t=html.unescape(t).replace('\\/','/').replace('%2F','/')
    c=collections.Counter(m.lower().strip('.') for m in re.findall(r'instagram\.com/(?:#!/|_u/)?([A-Za-z0-9_.]{2,30})',t))
    return [(k,n) for k,n in c.most_common(5) if k not in BAD]
def one(s):
    if s.get('status')!='ready':return s['name'],s.get('status'),None,''
    b=s.get('base') or s.get('url') or ''
    u=urlsplit(b);u=f'{u.scheme}://{u.netloc}/' if u.netloc else b
    try:
        r=requests.get(u,headers=HEADERS,timeout=40);return s['name'],r.status_code,find(r.text),u
    except Exception as e:return s['name'],type(e).__name__,[],u
with T(12) as p:R=list(p.map(one,STORES))
miss=[x for x in R if x[2]==[] and x[3]]
from playwright.sync_api import sync_playwright as P
got={}
with P() as p:
    b=p.chromium.launch()
    for n,c,_,u in miss:
        try:
            g=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US');g.goto(u,timeout=45000,wait_until='domcontentloaded');g.wait_for_timeout(4000)
            for _ in range(4):g.mouse.wheel(0,6000);g.wait_for_timeout(500)
            got[n]=find(g.content());g.close()
        except Exception as e:got[n]=[('ERR '+type(e).__name__,0)]
for n,c,h,u in R:print(n,'|',c,'|',h or got.get(n),'|',u)
