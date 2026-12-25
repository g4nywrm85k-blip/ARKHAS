import json,re,os
from concurrent.futures import ThreadPoolExecutor as T
from collections import Counter
from playwright.sync_api import sync_playwright
from bots import HEADERS
L=json.load(open('tools/stock.json')); RX={'Zagzoog':r'(?m)^\s*(Add to cart|Out of Stock|Notify me)\s*$','Infiniarc':r'(?m)^\s*(In Stock|Out of Stock)\s*$'}
def work(s):
    o=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US'); pg.route(re.compile(r'\.(png|jpe?g|webp|gif|woff2?)(\?|$)'),lambda r:r.abort())
        for n,u,p in [x for x in L if x[0]==s]:
            x=''
            try:
                pg.goto(u,wait_until='domcontentloaded',timeout=60000)
                try: pg.wait_for_function("/(^|\\n)\\s*(add to cart|out of stock|in stock|notify me)\\s*(\\n|$)/i.test(document.body.innerText)",timeout=9000)
                except Exception: pass
                pg.wait_for_timeout(700); x=pg.evaluate('document.body.innerText')
            except Exception as e: pass
            m=re.search(RX[s],x,re.I); v=float(p); seen=f'{v:,.0f}' in x or f'{v:.0f}' in x
            o.append([u,(m[1].lower() if m else ''),seen]); pg.wait_for_timeout(500)
        b.close()
    print(s,Counter(x[1] for x in o),'price seen',sum(x[2] for x in o),'of',len(o),flush=True); return o
with T(2) as X: R=[r for o in X.map(work,['Zagzoog','Infiniarc']) for r in o]
os.makedirs('data',exist_ok=True); open('data/prices-stock.csv','w').write(json.dumps(R))
