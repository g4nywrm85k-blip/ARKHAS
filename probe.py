import re,requests,time
from bots import HEADERS
for n,u,P in [('eXtra','https://www.extra.com/en-sa/electronics/television/oledtv/samsung-77inch-4k-smart-tv-oled-120-hz/p/100512788',[r'(?i)cash ?back',r'extra10',r'(?i)"wasPrice"|"oldPrice"|13999']),('eXtra2','https://www.extra.com/en-sa/large-appliances-/cookers/gas-cookers/toshiba-gas-cooker-60x90cm-5-burner-stainless-steel-grey/p/100455013',[r'(?i)cash ?back',r'extra1\d',r'(?i)"productStatus":"[^"]+"']),('Almanea','https://www.almanea.sa/en/product/samsung-77-inch-4k-uhd-smart-oled-tv-qa77s85haexsa-p-139900599477009',[r'(?i)cash ?back',r'(?i)voucher']),('Almanea2','https://www.almanea.sa/en/product/samsung-galaxy-a57-256gb-8gb-5g-dual-sim-dark-blue-p-170100502030080',[r'(?i)cash ?back',r'(?i)voucher|coupon']),('Alkhunaizan','https://www.alkhunaizan.sa/en/product/samsung-tv-lifestyle-frame-qled-85-inch-smart-144-hz-anti-glare-and-anti-reflection-screen-tizen-system-p-qa85ls03heuxsa',[r'(?i)cash ?back',r'(?i)voucher|coupon|promo_?code']),('Tamkeen','https://tamkeenstores.com.sa/en/product/tcl-65-inch-q-mini-led-aipq-pro-dlg',[r'(?i)cash ?back',r'(?i)coupon|voucher'])]:
    r=requests.get(u,headers=HEADERS,timeout=40); t=r.text; print('##',n,r.status_code,len(t))
    for p in P:
        m=list(re.finditer(p,t)); print('  ',p,len(m)); seen=set()
        for x in m:
            c=t[max(0,x.start()-170):x.end()+190].replace('\n',' ')
            if c[150:200] in seen: continue
            seen.add(c[150:200]); print('      ',x.start(),repr(c)); 
            if len(seen)>7: break
    time.sleep(1.5)
