import json,re
from playwright.sync_api import sync_playwright
from bots import HEADERS
from collections import Counter
C=Counter()
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US')
    for s,t,p,u in json.load(open('tools/stock.json')):
        try: pg.goto(u,wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(6000); x=pg.evaluate('document.body.innerText')
        except Exception as e: x='ERR '+type(e).__name__
        v=[l.strip()[:60] for l in x.split('\n') if re.search(r'(?i)stock|add to (?:cart|bag|basket)|notify|unavailable|sold out|buy now|available',l)][:6]
        dis=pg.evaluate("[...document.querySelectorAll('button')].filter(b=>/add to cart|buy/i.test(b.innerText)).map(b=>b.innerText.trim().slice(0,20)+(b.disabled?' DISABLED':'')).slice(0,3)")
        print(s,p,t,v,dis,flush=True)
    b.close()
