import json,time,requests
from collections import Counter
from playwright.sync_api import sync_playwright
from bots import HEADERS
V=json.load(open('tools/closed.json')); bad=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for nm,ua in (('named',HEADERS['User-Agent']),('test browser',None)):
        g=b.new_page(**({'user_agent':ua} if ua else {})); g.goto('https://habibideal.com/',wait_until='domcontentloaded'); g.wait_for_timeout(1500)
        for h,L in V.items():
            c=Counter(); w=[]
            for u in L[:60 if ua else 8]:
                t=time.time(); r=g.evaluate('u=>new Promise(z=>{const i=new Image();i.referrerPolicy="no-referrer";setTimeout(()=>z("slow"),15000);i.onload=()=>z(i.naturalWidth>2?"ok "+i.naturalWidth:"tiny");i.onerror=()=>z("ERR");i.src=u})',u); c[r.split()[0]]+=1; w.append(r)
                if r=='ERR' and ua: bad.append(u)
                time.sleep(.4)
            print(nm,h,dict(c),w[:5],flush=True)
    b.close()
for u in bad[:12]:
    r=requests.get(u,headers=HEADERS,timeout=20); print(r.status_code,r.headers.get('content-type'),u[:140],r.text[:80].replace('\n',' ') if r.status_code!=200 else '')
for u in V['clean-acabes'][:12]:
    r=requests.get(u,headers=HEADERS,timeout=20); print(r.status_code,r.headers.get('content-type'),r.headers.get('last-modified'),len(r.content)//1024,'KB')
