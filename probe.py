import re,html,json,gzip,requests,urllib.robotparser as RP
from bots import HEADERS
UA='HabibiDealsPriceBot'
H=dict(HEADERS)
def g(u,**k):
    try:
        r=requests.get(u,headers=H,timeout=40,**k); return r
    except Exception as e: print('ERR',u,type(e).__name__); return None
def body(r):
    b=r.content
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    return b.decode('utf8','replace')
print('UA',H.get('User-Agent'))
S={'Jarir':'https://www.jarir.com','eXtra':'https://www.extra.com','Almanea':'https://www.almanea.sa','Redsea':'https://redsea.com','Zagzoog':'https://zagzoog.com'}
for n,b in S.items():
    print('\n=====',n)
    r=g(b+'/robots.txt')
    if r is None: continue
    t=r.text; print(r.status_code,t[:3500])
    rp=RP.RobotFileParser(); rp.parse(t.splitlines())
    maps=re.findall(r'(?im)^sitemap:\s*(\S+)',t) or [b+'/sitemap.xml']
    seen=0
    for m in maps[:12]:
        r=g(m)
        if r is None: continue
        try: x=body(r)
        except Exception as e: print('bad',m); continue
        L=re.findall(r'<loc>\s*(.*?)\s*</loc>',x)
        print('MAP',m,r.status_code,len(x),len(L),L[:3],L[-2:])
        if '<sitemapindex' in x and seen<10:
            for s in L[:10]:
                seen+=1; q=g(html.unescape(s))
                if q is None: continue
                try:
                    y=body(q); K=re.findall(r'<loc>\s*(.*?)\s*</loc>',y)
                    print('   SUB',s,q.status_code,len(K),K[:2],K[-1:],'allowed',[rp.can_fetch(UA,k) for k in K[:1]])
                except Exception as e: print('   bad',s)
