import requests,re,json
from concurrent.futures import ThreadPoolExecutor as T
from bots import HEADERS
L='''eddy.sa eddy.com.sa mestores.com shaker.com.sa shakerstore.com virginmegastore.sa danubehome.com/sa alhasanstore.com alfuhod.com alandalus.com.sa nice.sa techno-store.sa ezpc.sa pcgaming.sa gamestore.sa homzmart.com/sa alsaif1.com alsaifhome.com hommer.sa basicelectronics.sa fouzan.com aleph.sa istyle.sa axiomtelecom.com cellucity.sa dr-phone.sa najma.sa arrow.sa alghanemstore.com.sa alkhaleejcomputers.com alrugaibstore.com almutlaq.com almutlaqstore.com homecentre.com/sa ace.sa acesaudi.com aceuae.com/sa goldenscent.com niceonesa.com hnak.com bestbuyksa.com alarabiastore.com alostoura.com baytalebaa.com toyou.io mzeed.sa al-jedaie.com haier.com/sa mideaksa.com midea.com.sa hisenseksa.com tclksa.com philips.com.sa nikai.com nikaistore.com blackbox.com.sa 4sale.sa tejouri.com altayer.sa saudi.ounass.com kitchenaid.sa ariston.com.sa bosch-home.com/sa siemens-home.bsh-group.com/sa smeg.sa ninjakitchen.sa ankersaudi.com jbl.com.sa sa.jbl.com xiaomi.sa mi.com/sa mi-store.sa nothing.sa oppo.com/sa'''.split()
def f(d):
    b='https://'+d
    try:
        r=requests.get(b,headers=HEADERS,timeout=20); t=r.text; o=[d,r.status_code,r.url[:50],len(t)//1000]; k=[n for n,p in dict(shopify='cdn.shopify',salla='cdn.salla|salla.sa',zid='zid.store|zid.sa',magento='Magento|mage/',woo='woocommerce',next='__NEXT_DATA__|_next/').items() if re.search(p,t)]; o.append('+'.join(k)); o.append(re.sub(r'\s+',' ',(re.search(r'<title[^>]*>(.*?)</title>',t,re.S) or ['',''])[1])[:50])
        base=re.match(r'https?://[^/]+',r.url)[0]
        if 'shopify' in k:
            q=requests.get(base+'/products.json?limit=5',headers=HEADERS,timeout=20); o.append(('pj',q.status_code,[(x['title'][:30],x['variants'][0]['price']) for x in q.json()['products'][:2]] if q.status_code==200 else ''))
        q=requests.get(base+'/robots.txt',headers=HEADERS,timeout=15); o.append(re.findall(r'(?im)^sitemap:\s*(\S+)',q.text)[:2] if q.status_code==200 else q.status_code)
        return o
    except Exception as e: return [d,type(e).__name__]
with T(12) as X:
    for o in X.map(f,L): print(o if len(o)>2 else ' '.join(o))
