import re,time
from playwright.sync_api import sync_playwright
from bots import HEADERS
with sync_playwright() as pw:
    b=pw.chromium.launch(); c=b.new_context(user_agent=HEADERS['User-Agent'],viewport={'width':390,'height':844}); g=c.new_page(); g.add_init_script("window.goatcounter={no_onload:true};localStorage.setItem('hd-lang','ar')")
    cd=c.new_cdp_session(g); cd.send('Network.enable'); cd.send('Network.emulateNetworkConditions',{'offline':False,'latency':120,'downloadThroughput':4e6/8,'uploadThroughput':1e6/8})
    V="[...document.querySelectorAll('#grid a[href^=\"#p-\"]')].some(e=>e.getBoundingClientRect().width>60)"
    for s in ('c-tools','c-accessories','c-appliances','c-toys','c-kitchen','c-phones'):
        p=c.new_page(); p.add_init_script("window.goatcounter={no_onload:true};localStorage.setItem('hd-lang','ar')"); k=c.new_cdp_session(p); k.send('Network.enable'); k.send('Network.emulateNetworkConditions',{'offline':False,'latency':120,'downloadThroughput':4e6/8,'uploadThroughput':1e6/8})
        t=time.time(); p.goto('https://habibideal.com/#'+s,wait_until='commit'); p.wait_for_function(V,timeout=60000); a=time.time()-t; p.wait_for_function("!sortl.hidden&&!fbtn.hidden",timeout=90000); print(s,'first products',round(a,1),'s, everything',round(time.time()-t,1),'s',flush=True); p.close()
    g.goto('https://habibideal.com/'); g.wait_for_timeout(4000)
    print([x.evaluate('e=>e.outerHTML.slice(0,160)') for x in g.query_selector_all('input')][:8])
    print(g.evaluate("[...document.querySelectorAll('*')].filter(e=>e.shadowRoot).map(e=>e.id+' '+e.tagName)"))
    b.close()
