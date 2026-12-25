from lib_sa import *
import bots
from playwright.sync_api import sync_playwright
R=[]
def bh(pw):
    b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US',viewport={'width':1280,'height':1600}); P={}
    J='''()=>[...document.querySelectorAll('a[href*="/details/"]')].map(a=>({u:a.href,t:(a.querySelector('h4')||a).innerText.trim(),x:a.innerText,i:(a.querySelector('img')||{}).src||''}))'''
    for c in ['1','2','3','4','5','6','189','190','118']:
        n0=len(P)
        for page in range(1,25):
            try: pg.goto(f'https://bhstore.com.sa/sa-en/browse/{c}'+(f'?page={page}' if page>1 else ''),wait_until='domcontentloaded',timeout=60000); pg.wait_for_selector('a[href*="/details/"]',timeout=15000)
            except Exception as e: print('BH',c,page,type(e).__name__); break
            last=-1
            for _ in range(40):
                pg.mouse.wheel(0,2500); pg.wait_for_timeout(500); k=pg.evaluate('document.querySelectorAll(\'a[href*="/details/"]\').length')
                if k==last and _>5: break
                last=k
            new=0
            for d in pg.evaluate(J):
                if d['u'] not in P: P[d['u']]=d; new+=1
            if page==1: print('BH cat',c,'on page',last,'new',new,[d['t'][:60] for d in list(P.values())[-2:]],pg.evaluate('''()=>[...document.querySelectorAll('.pagination a,[class*=pagin] *')].map(e=>e.innerText.trim()).filter(x=>x).slice(0,12)'''),flush=True)
            if not new: break
        print('BH',c,len(P)-n0,flush=True)
        if time.time()-START>25*60: break
    n=0
    for u,d in P.items():
        if time.time()-START>58*60: print('BH time up',n); break
        m=re.findall(r'([\d,]+(?:\.\d+)?)\s*SAR',d['x']); pr=[float(x.replace(',','')) for x in m]
        t=''
        try: pg.goto(u,wait_until='domcontentloaded',timeout=45000); pg.wait_for_selector('h1,h2,h3',timeout=9000); pg.wait_for_timeout(700); t=pg.evaluate('document.body.innerText')
        except Exception: pass
        md=re.search(r'(?i)(?:model(?: ?(?:no|number|name))?\.?|sku)\s*[:\n]\s*([A-Z0-9][A-Z0-9\-/. ]{3,30})',t)
        if n<3: print('BH PAGE',u,repr(t[:1500]),flush=True)
        d['m']=md[1].strip() if md else ''; n+=1
        # the price is the last one before "Add to Cart"; "Saved" comes first
        body=d['x'].split('\n'); q=[float(x.replace(',','')) for x in re.findall(r'([\d,]+(?:\.\d+)?)\s*SAR',re.sub(r'(?i)saved[^\n]*\n?\s*[\d,.]+\s*SAR','',d['x']))]
        R.append(dict(store='BH Store',title=d['t']+(' '+d['m'] if d['m'] else ''),brand='',sku=d['m'],mpn=d['m'],gtin='',price=q[0] if q else '',old=q[1] if len(q)>1 else '',cur='SAR',stock='OutOfStock' if re.search(r'(?i)out of stock|sold out|notify me',t or d['x']) else 'InStock',stock2=d['x'][:160].replace('\n',' | '),image=d['i'],url=u)); time.sleep(.5)
    b.close(); print('BH read',n)
def sams():
    paths=['/smartphones/all-smartphones/','/tablets/all-tablets/','/watches/all-watches/','/audio-sound/all-audio-sound/','/tvs/all-tvs/','/audio-devices/all-audio-devices/','/refrigerators/all-refrigerators/','/washers-and-dryers/all-washers-and-dryers/','/air-conditioners/all-air-conditioners/','/vacuum-cleaners/all-vacuum-cleaners/','/monitors/all-monitors/','/microwave-ovens/all-microwave-ovens/','/dishwashers/all-dishwashers/','/cooking-appliances/all-cooking-appliances/']
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US')
        pg.goto('https://www.samsung.com/sa_en'+paths[0],wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(9000)
        for _ in range(5): pg.mouse.wheel(0,1500); pg.wait_for_timeout(900)
        print('SAM',pg.url,pg.title(),len(pg.evaluate(bots.SAMSUNG_JS)),pg.evaluate("[...document.querySelectorAll('[class*=product-card],[class*=pd21],[class*=card]')].slice(0,400).map(e=>e.className).filter(x=>typeof x=='string').reduce((a,x)=>(a[x.slice(0,60)]=(a[x.slice(0,60)]||0)+1,a),{})"))
        print('SAM text',repr(pg.evaluate('document.body.innerText')[1500:4200])); 
        h=pg.evaluate("(()=>{const e=[...document.querySelectorAll('*')].filter(e=>/SAR/.test(e.textContent)&&e.children.length<14&&e.textContent.length<600&&e.querySelector('a'));return e.slice(0,2).map(x=>x.outerHTML.slice(0,2500))})()"); print('SAM html',h); b.close()
try: sams()
except Exception as e: print('SAM FAILED',repr(e)[:400])
try:
    with sync_playwright() as pw: bh(pw)
except Exception as e: print('BH FAILED',repr(e)[:400])
os.makedirs('data',exist_ok=True)
with open('data/prices-bh.csv','w',newline='') as f:
    w=csv.DictWriter(f,'store title brand sku mpn gtin price old cur stock stock2 image url'.split()); w.writeheader(); w.writerows(R)
print('total',len(R),R[:3])
