import re,time,os,io,base64
from collections import Counter
from PIL import Image
from playwright.sync_api import sync_playwright
from bots import HEADERS
S=['','c-phones','c-laptops','c-tv-audio','c-appliances','c-gaming','c-tablets-watches','c-accessories','c-tools','c-toys','c-kitchen','c-baby','c-cameras','c-security','c-car','c-power-stations','drops','deals','newlyweds','weekly','s-arabi-e-mart','s-mediatek','s-action-market']
sh=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for s in S:
        c=b.new_context(user_agent=HEADERS['User-Agent'],viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True); g=c.new_page()
        g.add_init_script("window.goatcounter={no_onload:true};localStorage.setItem('hd-lang','ar')")
        cd=c.new_cdp_session(g); cd.send('Network.enable'); cd.send('Network.emulateNetworkConditions',{'offline':False,'latency':120,'downloadThroughput':4e6/8,'uploadThroughput':1e6/8})
        by=Counter(); big=[]; g.on('response',lambda r:big.append((int(r.headers.get('content-length') or 0)//1024,r.url)) if r.request.resource_type=='image' else None)
        try:
            g.goto('https://habibideal.com/'+('#'+s if s else ''),wait_until='domcontentloaded'); g.wait_for_timeout(3000); t0=time.time(); g.wait_for_function("[...document.querySelectorAll(\"a[href^='#p-']\")].some(e=>e.getBoundingClientRect().width>60)",timeout=45000); wt=time.time()-t0+3; g.wait_for_timeout(1500)
            for _ in range(5): g.mouse.wheel(0,900); g.wait_for_timeout(1300)
            J='''()=>{let ok=0,wait=0,icon=0;for(const e of document.querySelectorAll("a[href^='#p-']")){const r=e.getBoundingClientRect();if(r.width<60||r.bottom<-300||r.top>innerHeight||r.left>innerWidth-20||r.right<20)continue;const i=e.querySelector("img");if(!i)icon++;else if(i.complete&&i.naturalWidth)ok++;else wait++}return [ok,wait,icon]}'''
            a=g.evaluate(J); al=g.evaluate('''()=>{const L=[...document.querySelectorAll("a[href^='#p-']")].filter(e=>e.getBoundingClientRect().width>60);return [L.length,L.filter(e=>!e.querySelector("img")).length]}'''); big.sort(reverse=True)
            print(f'{wt:.0f}s','|',f'{s or "home":18} on screen after a quick scroll: loaded {a[0]}, still loading {a[1]}, icon only {a[2]} | page cards {al[0]}, without picture {al[1]} | pictures {len(big)}, {sum(x[0] for x in big)} KB, biggest',[(k,u.split('/')[2]) for k,u in big[:3]],flush=True)
            if s in('','c-phones','c-appliances','c-tools','c-toys','c-laptops','s-arabi-e-mart','s-action-market'): sh.append(Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=70))).resize((300,649)))
        except Exception as e: print(s,repr(e)[:200])
        c.close()
    b.close()
o=Image.new('RGB',(306*len(sh),649),'white')
for i,m in enumerate(sh): o.paste(m,(i*306,0))
q=io.BytesIO(); o.save(q,'JPEG',quality=70); os.makedirs('data',exist_ok=True); open('data/prices-shot.csv','w').write(base64.b64encode(q.getvalue()).decode())
