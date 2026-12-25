from lib_sa import *
from playwright.sync_api import sync_playwright
L=json.load(open('tools/bh.json')); R=[]; bad=0
def work(part):
    global bad
    o=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US'); pg.route(re.compile(r'\.(png|jpe?g|webp|gif|woff2?)(\?|$)'),lambda r:r.abort())
        for u,t,p,old,im in part:
            x=''
            try: pg.goto(u,wait_until='domcontentloaded',timeout=45000); pg.wait_for_function("/Model Code|not found/i.test(document.body.innerText)",timeout=12000); pg.wait_for_timeout(300); x=pg.evaluate('document.body.innerText')
            except Exception as e: bad+=1
            m=re.search(r'\n([^\n]+)\n([^\n]+)\nModel Code:\s*\n?([^\n|]+)',x); q=re.search(r'Model Code:.{0,120}?(?:Was:\s*([\d,.]+) SAR\s*)?([\d,.]+) SAR',x,re.S)
            n=lambda s:float(s.replace(',','')) if s else ''
            md=m[3].strip() if m else ''; pr=n(q[2]) if q else float(p)
            o.append(dict(store='BH Store',title=t+(' '+md if md else ''),brand=m[1].strip() if m else '',sku=md,mpn=md,gtin='',price=pr,old=(n(q[1]) if q else old) or '',cur='SAR',stock='OutOfStock' if re.search(r'(?i)out of stock|sold out|notify me',x[:4000]) else 'InStock',stock2='' if q and abs(pr-float(p))<1 else f'list {p}',image=im,url=u)); time.sleep(.6)
        b.close()
    return o
with T(2) as X: 
    for o in X.map(work,[L[::2],L[1::2]]): R+=o
os.makedirs('data',exist_ok=True)
with open('data/prices-bh.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),'model',sum(bool(r['mpn']) for r in R),'bad',bad,'price differs',sum(bool(r['stock2']) for r in R),R[:2])
