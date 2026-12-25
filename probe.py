import json,re,time,requests
from collections import Counter,defaultdict
from playwright.sync_api import sync_playwright
from bots import HEADERS
U=['https://bashitidepot.com/wp-content/uploads/2021/06/ConcreteWorking13-scaled.jpg','https://bashitidepot.com/wp-content/uploads/2021/06/PliersCutters37-scaled.jpg','https://www.talabat.com/assets/images/grocery-placeholder.svg','https://spectrumco.maxapex.net/Archive/BASHITI/Materials/2020832.jpg','https://media.mikroelectron.com/18940/wumfFOwlZ5sSRHgv1dhPhYgn2lFAhsaxyfzrXUZC.webp','https://midteks.com/image/cache/catalog/products/New-Add/HT-414-650x400.JPG']
for u in U:
    for nm,h in (('no referrer',{}),('our site as referrer',{'Referer':'https://habibideal.com/'})):
        try: r=requests.get(u,headers={**HEADERS,**h},timeout=25); print(nm,r.status_code,r.headers.get('content-type'),len(r.content),{k:v for k,v in r.headers.items() if k.lower() in('server','cross-origin-resource-policy','cf-mitigated','x-sucuri-id','location')},u[-50:]); 
        except Exception as e: print(nm,repr(e)[:160])
        if r.status_code!=200 and nm[0]=='n': print('    ',re.sub(r'\s+',' ',r.text)[:260])
        time.sleep(1)
r=requests.get('https://bashitidepot.com/',headers=HEADERS,timeout=25); print('shop page',r.status_code,len(r.text)); im=re.findall(r'<img[^>]+?(?:data-src|src)="(https?://[^"]+\.(?:jpe?g|png|webp)[^"]*)"',r.text); print(im[:6])
for u in im[:3]:
    q=requests.get(u,headers=HEADERS,timeout=25); print(q.status_code,q.headers.get('content-type'),u)
with sync_playwright() as pw:
    b=pw.chromium.launch(); g=b.new_page(); g.on('requestfailed',lambda r:print('failed',r.failure,r.url[-60:])); g.on('response',lambda r:print('resp',r.status,r.headers.get('content-type'),r.url[-60:]) if r.request.resource_type=='image' else None)
    g.goto('https://habibideal.com/',wait_until='domcontentloaded'); g.wait_for_timeout(1500)
    print('------ now three pictures')
    for ref in ('no-referrer','origin'):
        print(ref,g.evaluate('([us,ref])=>Promise.all(us.map(u=>new Promise(z=>{const i=new Image();i.referrerPolicy=ref;i.onload=()=>z("ok "+i.naturalWidth);i.onerror=()=>z("ERR");i.src=u+"?x="+ref})))',[U[:2],ref]))
    N=Counter(); K=Counter(); ex=defaultdict(list)
    T=g.evaluate('fetch("/d/top.json").then(r=>r.json())')
    print(T['cats'] if isinstance(T['cats'],list) else list(T['cats'].items())[:30])
    b.close()
