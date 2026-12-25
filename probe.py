from lib_sa import *
import lib_sa
def row2(n,u,t):
    for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S):
        try: o=json.loads(s)
        except Exception:
            try: o=json.loads(s,strict=False)
            except Exception: continue
        for p in (o.get('jsonld') or [] if isinstance(o,dict) else []):
            if p.get('@type')!='Product': continue
            f=(p.get('offers') or [{}]); f=f[0] if isinstance(f,list) and f else (f or {}); nm=p.get('name'); nm=nm[0] if isinstance(nm,list) and nm else nm
            m=re.search(r'original_price\\":([\d.]+)',t); im=p.get('image') or ['']
            return dict(store=n,title=html.unescape(str(nm or '')),brand=(p.get('brand') or {}).get('name',''),sku=p.get('sku') or '',mpn=p.get('mpn') or '',gtin='',price=f.get('price') or '',old=m[1] if m else '',cur=f.get('priceCurrency') or '',stock=(lambda q:('InStock' if int(q[1])>0 else 'OutOfStock') if q else 'Unknown')(re.search(r'\\"qty\\":(\d+)',t)),stock2='',image=im[0] if isinstance(im,list) else im,url=u)
lib_sa.row=row2
def khun():
    U=[u for u in locs('https://www.alkhunaizan.sa/sitemap_en.xml') if re.search(r'-p-',u)]; random.shuffle(U); return read('Alkhunaizan',U)
def zag():
    from playwright.sync_api import sync_playwright
    C=[u for u in tree('https://zagzoog.com/sitemap.xml') if '/en/shop/?category_id' in u]; R={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US')
        for i,u in enumerate(C):
            try: pg.goto(u,wait_until='domcontentloaded',timeout=60000); pg.wait_for_selector('a[href*="/product-page/"]',timeout=15000)
            except Exception as e: print('Zag',u,type(e).__name__); continue
            for _ in range(14):
                pg.mouse.wheel(0,2500); pg.wait_for_timeout(450)
            X=pg.evaluate('''()=>[...document.querySelectorAll('a[href*="/product-page/"]')].map(a=>{let e=a;for(let k=0;k<7&&e.parentElement;k++){e=e.parentElement;if(/\\d{2,}/.test(e.innerText)&&e.innerText.length>30&&e.querySelectorAll('a[href*="/product-page/"]').length<6)if(e.innerText.length>45)break}return [a.getAttribute('href'),e.innerText.slice(0,400),(a.querySelector('img')||{}).src||'']})''')
            if i<2: print('ZAG RAW',u,len(X),json.dumps(X[:4],ensure_ascii=False)[:1800])
            for h,tx,im in X:
                s=h.rstrip('/').split('/')[-1]
                if s not in R or len(tx)>len(R[s][0]): R[s]=(tx,im,u)
            time.sleep(1)
        b.close()
    print('Zagzoog products seen',len(R))
    return [dict(store='Zagzoog',title=v[0].replace('\n',' | '),brand='',sku=s,mpn=s,gtin='',price='',old='',cur='SAR',stock='',stock2='',image=v[1],url='https://zagzoog.com/en/product-page/'+s+'/') for s,v in R.items()]
with T(1) as X: F=[X.submit(khun)]
R=[]
for f in F:
    try: R+=f.result()
    except Exception as e: print('FAILED',repr(e))
os.makedirs('data',exist_ok=True)
with open('data/prices-sa-two.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R))
