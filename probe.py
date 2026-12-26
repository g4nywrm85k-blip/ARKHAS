import sys,re,time,json
sys.path.insert(0,'sa')
from read import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b,pg=browser(pw); L=[]
    def on(r):
        if r.request.resource_type in('fetch','xhr') and 'json' in (r.headers.get('content-type') or '') or 'graphql' in r.url:
            try: t=r.text()
            except Exception: t=''
            if 'final_price' in t: L.append((r.request.method,r.status,r.url[:300],len(t),len(set(re.findall(r'"sku":"([^"]+)"',t))),(r.request.post_data or '')[:700]))
    pg.on('response',on)
    pg.goto('https://www.mumzworld.com/sa-en/c/toys-learning',wait_until='domcontentloaded',timeout=90000); pg.wait_for_timeout(6000)
    print('title',pg.title(),'cards',pg.evaluate("document.querySelectorAll('a[href*=\"/sa-en/\"] img').length"))
    for i in range(4):
        n=len(L); pg.evaluate("scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(3000)
        x=pg.get_by_text(re.compile(r'^\s*load more\s*$',re.I)); c=x.count(); print('load more buttons',c)
        if c:
            try: x.first.click(timeout=6000)
            except Exception as e: print('click',str(e)[:160])
        pg.wait_for_timeout(4000); print('answers',len(L)-n)
    for l in L[:6]: print(l)
    print([t for t in pg.evaluate("[...document.querySelectorAll('button,a')].map(e=>e.innerText.trim()).filter(t=>/more|next|page|^\\d+$/i.test(t)).slice(0,30)")])
    b.close()
