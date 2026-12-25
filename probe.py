import json,random,requests,time
from collections import Counter,defaultdict
from playwright.sync_api import sync_playwright
from bots import HEADERS
random.seed(8); s=requests.Session(); s.headers.update(HEADERS); B='https://habibideal.com/'
top=s.get(B+'d/top.json').json(); P=[]
for k in top['cats']: P+=s.get(B+f'd/c-{k}.json').json()
print('updated',top['updated'],'products',len(P),'no picture',sum(not p['g'] for p in P)); H=defaultdict(list)
for p in P:
    if p['g'].startswith('https'): H[p['g'].split('/')[2]].append(p)
with sync_playwright() as pw:
    b=pw.chromium.launch(); g=b.new_page(user_agent=HEADERS['User-Agent']); g.add_init_script("window.goatcounter={no_onload:true}"); g.goto(B,wait_until='domcontentloaded'); g.wait_for_timeout(2500); tot=Counter(); ok_all=0; w=0
    for h,L in sorted(H.items(),key=lambda x:-len(x[1])):
        c=Counter()
        for p in random.sample(L,min(12,len(L))):
            c[g.evaluate('''async u=>{const t=v=>new Promise(z=>{const i=new Image();i.referrerPolicy="no-referrer";setTimeout(()=>z(0),15000);i.onload=()=>z(1);i.onerror=()=>z(0);i.src=v});const s=hdSmall(u);if(await t(s))return "ok";return s!==u&&await t(u)?"ok, full":"FAIL"}''',p['g'])]+=1; time.sleep(.15)
        f=c['FAIL']/sum(c.values()); w+=f*len(L); tot+=c
        if c['FAIL']: print(h,len(L),dict(c),flush=True)
    print(dict(tot),'| about',round(w),'of',len(P),'products would still show the drawing because the shop picture fails')
    b.close()
