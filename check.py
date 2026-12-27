import csv,re,json,sys,time,collections
from playwright.sync_api import sync_playwright
AR=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')
def nums(t):
    o=set()
    for m in re.findall(r'\d[\d,]*(?:\.\d+)?',t.translate(AR)):
        try: o.add(float(m.replace(',','')))
        except ValueError: pass
    return o
out=[]
def one(pg,s,p,u):
    try:
        r=pg.goto(u,wait_until='domcontentloaded',timeout=45000); pg.wait_for_timeout(4500)
        code=r.status if r else 0; body=pg.evaluate('document.body.innerText'); html=pg.content()
    except Exception as e: return dict(store=s,ours=p,url=u,res='error '+type(e).__name__)
    if code in (403,429): return dict(store=s,ours=p,url=u,res='blocked %d'%code)
    N=nums(body); has=lambda v:any(abs(n-v)<=(1.01 if v>=50 else .06) for n in N)
    a,x,d=has(p),has(p*1.15),has(p/1.15)
    ex=bool(re.search(r'valueAddedTaxIncluded\\?"\s*:\s*\\?"?false',html,re.I))
    res='both' if a and x else 'OK' if a else 'EXVAT' if x else 'DIVIDED' if d else 'none'
    near=[t.strip()[:110] for t in body.split('\n') if re.search(r'SAR|ر\.س|ريال|\u20c1|VAT|ضريب',t,re.I)][:10]
    return dict(store=s,ours=p,url=u,res=res,exvat_flag=ex,code=code,lines=near)
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(locale='en-US',viewport={'width':1280,'height':1600}); pg=ctx.new_page()
    for s,p,u in csv.reader(open('sample.csv')):
        d=one(pg,s,float(p),u); out.append(d); print(d['store'],d['ours'],d['res'],flush=True); time.sleep(1.5)
    b.close()
json.dump(out,open('result.json','w'),ensure_ascii=False,indent=0)
