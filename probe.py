import json,re,requests
from playwright.sync_api import sync_playwright
from bots import HEADERS
L=json.load(open('tools/stock.json'))
RX={'eXtra':r'(?i)"(?:in_?stock\w*|stockLevel\w*|stockStatus|outOfStock\w*|availab\w*|purchasable|productStatus\w*|sellable\w*|stock)"\s*:\s*(?:\{[^{}]{0,160}\}|"[^"]{0,40}"|[\w.]+)','Alkhunaizan':r'(?i)\\?"(?:in_?stock\w*|stock\w*|is_?salable|salable\w*|qty|quantity|availab\w*|is_available|out_of_stock)\\?"\s*:\s*(?:\\?"[^"\\]{0,40}\\?"|[\w.]+)'}
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US')
    for s,t,p,u in L:
        r=requests.get(u,headers=HEADERS,timeout=40).text
        raw=sorted(set(re.findall(RX[s],r)))[:16]
        try: pg.goto(u,wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(7000); x=pg.evaluate('document.body.innerText')
        except Exception as e: x='ERR '+type(e).__name__
        v=[l.strip() for l in x.split('\n') if re.search(r'(?i)stock|add to (?:cart|bag|basket)|notify|unavailable|sold out|buy now',l)][:8]
        print('##',s,p,t,'\n   SEEN',v,'\n   RAW',str(raw)[:900],flush=True)
    b.close()
