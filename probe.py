import json,random,re,time
from collections import defaultdict,Counter
from playwright.sync_api import sync_playwright
B='https://habibideal.com/'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
random.seed(2)
with sync_playwright() as pw:
    b=pw.chromium.launch(); c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True); g=c.new_page()
    g.add_init_script("window.goatcounter={no_onload:true}"); g.goto(B,wait_until='domcontentloaded'); g.wait_for_timeout(3000)
    D=g.evaluate('fetch("/d/top.json").then(r=>r.json())'); print('top keys',list(D)[:20])
    P={p['i']:p for p in D['items']}; T=set(P)
    for s in ['phones','tablets-watches','laptops','tv-audio','home-appliances','gaming','accessories','cameras','security','tools','kids','beauty','kitchen','sports','stationery','power','bags','car','toys']:
        try:
            x=g.evaluate('s=>fetch(`/d/c-${s}.json`).then(r=>r.ok?r.json():null)',s); L=x.get('items',x) if isinstance(x,dict) else x
            print(s,len(L) if L else None)
            for p in L or []: P[p['i']]=p
        except Exception as e: print(s,repr(e)[:80])
    print('sections',len(P),'no picture',sum(not p.get('g') for p in P.values()),'http',sum(str(p.get('g')).startswith('http:') for p in P.values()))
    H=defaultdict(list)
    for p in P.values():
        if str(p.get('g')).startswith('https:'): H[p['g'].split('/')[2]].append(p['g'])
    J='''us=>Promise.all(us.map(u=>new Promise(z=>{const t=performance.now(),i=new Image();let d=0;const f=k=>{if(!d){d=1;z([u,k,Math.round(performance.now()-t),i.naturalWidth,i.naturalHeight])}};i.referrerPolicy="no-referrer";i.onload=()=>f("ok");i.onerror=()=>f("ERR");setTimeout(()=>f("SLOW"),20000);i.src=u})))'''
    size={}; g.on('response',lambda r:size.__setitem__(r.url,(r.status,r.headers.get('content-length'),r.headers.get('content-type'))) if r.request.resource_type=='image' else None)
    for h,L in sorted(H.items(),key=lambda x:-len(x[1])):
        S=random.sample(L,min(48,len(L))); R=[]
        for i in range(0,len(S),8): R+=g.evaluate(J,S[i:i+8])
        ms=sorted(r[2] for r in R); kb=[int(size[r[0]][1])//1024 for r in R if r[0] in size and size[r[0]][1]]; tiny=[r[0] for r in R if r[1]=='ok' and r[3]<60]
        print(f'{h:34} products {len(L):6} tested {len(S):3}',dict(Counter(r[1] for r in R)),'typical ms',ms[len(ms)//2],'slowest',ms[-1],'KB avg/max',(sum(kb)//len(kb),max(kb)) if kb else '','tiny',len(tiny),flush=True)
        for r in [r for r in R if r[1]!='ok'][:3]: print('      ',r[1],size.get(r[0]),r[0][:170])
    top=[P[i]['g'] for i in T if P[i].get('g')]; R=[]
    for i in range(0,len(top),10): R+=g.evaluate(J,top[i:i+10])
    print('FRONT PAGE items',len(T),'with picture',len(top),Counter(r[1] for r in R)); [print('   ',r[1],size.get(r[0]),r[0][:170]) for r in R if r[1]!='ok'][:20]
    b.close()
