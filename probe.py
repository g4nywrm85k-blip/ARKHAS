import json,time,requests
from collections import Counter
from playwright.sync_api import sync_playwright
from bots import HEADERS
V=json.load(open('tools/closed.json'))
with sync_playwright() as pw:
    b=pw.chromium.launch(); g=b.new_page(user_agent=HEADERS['User-Agent']); g.goto('https://habibideal.com/',wait_until='domcontentloaded'); g.wait_for_timeout(1500)
    for h,L in V.items():
        c=Counter()
        for u in L: c[g.evaluate('u=>new Promise(z=>{const i=new Image();i.referrerPolicy="no-referrer";setTimeout(()=>z("slow"),15000);i.onload=()=>z(i.naturalWidth>2?"ok":"tiny");i.onerror=()=>z("ERR");i.src=u})',u)]+=1; time.sleep(.5)
        r=requests.get(L[0],headers=HEADERS,timeout=20); print(h,dict(c),r.status_code,r.headers.get('content-type'),L[0][:120],flush=True)
    b.close()
