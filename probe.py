from lib_sa import *
for u in ('https://www.alkhunaizan.sa/en/product/tcl-tv-qled-75-inch-smart-60-hz-game-master-3-0-dolby-atmos-hdr-10-google-tv-system-p-75p71l','https://www.alkhunaizan.sa/en/product/tcl-freezer-chest-7-1-cu-ft-200-l-basket-key-lock-convertible-to-refrigerator-white-p-f257cfwl'):
    t=g(u).text
    for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S): print('LD',len(s),repr(s[:200]),'...',repr(s[-1100:]))
    i=t.find('final_price'); print('FP',repr(t[max(0,i-900):i+500]))
    print('esc LD', [repr(t[k.start()-600:k.start()+300]) for k in list(re.finditer('priceValidUntil',t))[:1]])
U=tree('https://zagzoog.com/sitemap.xml'); C=[u for u in U if 'product' not in u and '/en/' in u]; print(len(C),C[:60])
u='https://zagzoog.com/en/product-page/ZSRF595SIH/'; t=g(u).text
for k in list(re.finditer('ZSRF595SIH',t))[:14]: print('Z',repr(t[max(0,k.start()-250):k.start()+450]))
for u in C[:80]:
    if re.search('catalog|cat|shop|air|tv|refrig',u):
        t=g(u).text; n=len(re.findall(r'\\"sku\\":',t)); print('CAT',u,len(t),n)
        if n>5:
            k=t.find('\\"sku\\":'); print(repr(t[k-1200:k+900])); break
        time.sleep(1.3)
