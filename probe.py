import re,sys
from bots import HEADERS
from playwright.sync_api import sync_playwright
Q=['بدي أجهز بيت بألفين دينار','بدي أجهز بيت بألفين دينار']
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(user_agent=HEADERS['User-Agent'],viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
    g=c.new_page(); g.add_init_script('window.goatcounter={no_onload:true}'); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]))
    g.goto('https://habibideal.com/'); g.wait_for_timeout(1200); g.click('[data-lang=ar]'); g.wait_for_timeout(1500)
    J='''async q=>{const r=document.getElementById("habib").shadowRoot,l=r.querySelector(".lg"),f=r.querySelector(".f"),i=f.querySelector("input");if(q[0]==="+")q=q.slice(1);else r.querySelector(".again").click();await new Promise(z=>setTimeout(z,250));const n=l.children.length;i.value=q;f.dispatchEvent(new Event("submit",{cancelable:true,bubbles:true}));for(let k=0;k<60;k++){await new Promise(z=>setTimeout(z,100));if(!l.querySelector(".dt")&&l.children.length>n+1&&k>4)break}await new Promise(z=>setTimeout(z,150));return [...l.children].slice(n).filter(x=>!x.matches(".u")).map(x=>x.matches(".ch")?"  ["+[...x.children].map(y=>y.textContent).join(" | ")+"]":"  "+x.innerText.replace(/\\s*\\n\\s*/g," / ")).join("\\n")}'''
    g.evaluate('document.getElementById("habib").shadowRoot.querySelector(".me").click()'); g.wait_for_timeout(600)
    for q in Q: print('>>',q); print(g.evaluate(J,q)[:1500])
    g.evaluate(J,Q[0]); g.wait_for_timeout(500); g.screenshot(path='/tmp/hb.png'); print('errors',er)
