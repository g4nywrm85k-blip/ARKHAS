import re,requests,time
from bots import HEADERS
for tag,u in [('OUT','https://www.extra.com/en-sa/mobiles-tablets/mobiles/smartphone/apple-iphone-12-5g-256gb-red/p/100203652'),('IN','https://www.extra.com/en-sa/electronics/television/oledtv/samsung-77inch-4k-smart-tv-oled-120-hz/p/100512788')]:
    t=requests.get(u,headers=HEADERS,timeout=40).text; sku=u.split('/')[-1]; print('##',tag,len(t))
    for k in list(re.finditer(r'"stockLevelStatus"|"stock":null',t))[:14]: print('  S',k.start(),repr(t[max(0,k.start()-260):k.start()+130]))
    for p in [r'(?i)add-to-cart|addToCart',r'(?i)out-of-stock|outofstock|notify-me|notifyMe',r'data-stock[\w-]*="[^"]*"',r'(?i)<[^>]+(?:stock|purchas)[^>]+>',r'"purchasable":\w+',r'ACC\.[\w.]*(?:stock|Stock)[\w.]*\s*=\s*[^;]+;',r'"code":"'+sku+'"']:
        m=list(re.finditer(p,t)); print('  P',p,len(m),[t[max(0,x.start()-60):x.end()+80].replace('\n',' ') for x in m[:4]])
    time.sleep(2)
