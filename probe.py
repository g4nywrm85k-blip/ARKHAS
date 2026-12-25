import json,re,io,os,time,base64
from playwright.sync_api import sync_playwright
from bots import HEADERS
from PIL import Image
L=json.load(open('tools/verify.json')); ok=0; S=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US',viewport={'width':1000,'height':900})
    for s,p,t,u in L:
        try:
            r=pg.goto(u,wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(6000); x=pg.evaluate('document.body.innerText')
        except Exception as e: print('ERR',s,p,type(e).__name__,u); continue
        v=float(p); f={f'{v:,.0f}',f'{v:.0f}',f'{v:,.2f}',f'{v:.2f}'}; n=re.sub(r'[\u00a0\u202f]',' ',x)
        hit=[k for k in f if re.search(r'(?<![\d,.])'+re.escape(k)+r'(?![\d,]|\.\d)',n)]; ok+=bool(hit)
        c=re.findall(r'[^\n]*(?:SAR|SR|⃁|ر\.س)[^\n]*|\n[\d,]{3,7}(?:\.\d\d)?(?=\n)',n)[:8]
        out=re.search(r'(?im)^\s*(out of stock|sold out|notify me.*|unavailable)\s*$',n); add=re.search(r'(?i)add to (?:cart|bag)|buy now|اضف',n); print('SOLD?' if out and not add else 'stock',end=' '); print('OK ' if hit else 'NO ',s,p,'|',t,'|',r.status if r else '','' if hit else (u,c,n[:200].replace('\n',' / ')),flush=True)
        try: S.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg',quality=60))).resize((330,297)))
        except Exception: pass
    b.close()
print('match',ok,'of',len(L))
if S:
    o=Image.new('RGB',(6*336,(len(S)+5)//6*303),'white')
    for i,m in enumerate(S): o.paste(m,(i%6*336,i//6*303))
    q=io.BytesIO(); o.save(q,'JPEG',quality=70); os.makedirs('data',exist_ok=True); open('data/prices-shot.csv','w').write(base64.b64encode(q.getvalue()).decode())
