import re,time
from playwright.sync_api import sync_playwright
from bots import HEADERS
U=['https://bashitidepot.com/wp-content/uploads/2021/06/ConcreteWorking13-scaled.jpg','https://bashitidepot.com/wp-content/uploads/2021/06/PliersCutters37-scaled.jpg','https://media.mikroelectron.com/18940/wumfFOwlZ5sSRHgv1dhPhYgn2lFAhsaxyfzrXUZC.webp','https://midteks.com/image/cache/catalog/products/New-Add/HT-414-650x400.JPG','https://cdn.shopify.com/s/files/1/0000/0001/x.jpg']
with sync_playwright() as pw:
    for nm,ua in (('our named reader',HEADERS['User-Agent']),('plain test browser',None)):
        b=pw.chromium.launch(); g=b.new_page(**({'user_agent':ua} if ua else {})); g.goto('https://habibideal.com/',wait_until='domcontentloaded'); g.wait_for_timeout(1500)
        for u in U[:4]: print(nm,'| inside our site:',g.evaluate('u=>new Promise(z=>{const i=new Image();i.referrerPolicy="no-referrer";i.onload=()=>z("ok "+i.naturalWidth);i.onerror=()=>z("ERR");i.src=u})',u),u[-46:]); time.sleep(1)
        r=g.goto(U[0]); print(nm,'| opened directly:',r.status,r.headers.get('content-type'),re.sub(r'\s+',' ',g.content())[:300])
        b.close()
