import re,requests,urllib.robotparser as rp,json
from concurrent.futures import ThreadPoolExecutor as T
from bots import HEADERS
C='''bhstore.com.sa eddy.com.sa eddy.sa mestores.com binmomen.com.sa shaker.com.sa lg.com/sa_en sonyworld.sa sony.sa apple.com/sa consumer.huawei.com/sa-en honor.com/sa-en ankersaudi.com anker.sa sa.jbl.com jbl.com.sa dyson.sa dyson.com.sa delonghi.com/en-sa lenovo.com/sa/en hp.com/sa-en microless.com/saudi saudi.microless.com gear-up.me pcd.com.sa ezpc.sa pcgaming.sa pcgaming.com.sa gamestore.sa geekay.com/sa store.stc.com.sa stcstore.com.sa virginmegastore.sa virginmegastore.com.sa homecentre.com/sa danubehome.com/sa carrefourksa.com hommer.sa homer.com.sa midea.com/sa hisense.sa tcl.com/sa alandalus.com.sa alhasanstore.com alfuhod.com fouzan.com aleph.sa istyle.sa istore.sa axiomtelecom.com/sa cellucity.sa techno-store.sa dr-phone.sa ubuy.com.sa xcite.com.sa najma.sa sharafdg.com/sa bosch-home.com.sa philips.sa smeg.sa kitchenaid.sa ninjakitchen.sa ninja.sa nespresso.sa braun.sa alsaif1.com alsaifhome.com nice.sa basicelectronics.sa alfaisaliah.com modern-electronics.com meco.com.sa aljazeera.sa aljedaie.com gree.com.sa zamilac.com'''.split()
def go(d):
    base='https://'+(d if '/' in d or d.count('.')>2 or d.startswith('sa.') or d.startswith('store') or d.startswith('consumer') or d.startswith('saudi') else d); host=base.split('/')[2]
    o=[d]
    try:
        r=requests.get(base,headers=HEADERS,timeout=25); t=r.text
        o+=[r.status_code,r.url[:70],len(t),(re.findall(r'<title[^>]*>\s*(.*?)\s*</title>',t,re.S) or [''])[0][:70].replace('\n',' '),'SAR%d'%len(re.findall(r'SAR|ر\.س|ريال',t))]
        plat=[k for k in('cdn.shopify','salla','zid.store','woocommerce','Magento','mage/','vtex','__NEXT_DATA__','shopware','hybris') if k in t]; o.append(plat)
        H='https://'+r.url.split('/')[2]
        q=requests.get(H+'/robots.txt',headers=HEADERS,timeout=20)
        if q.status_code==200 and '<html' not in q.text[:300].lower():
            p=rp.RobotFileParser(); p.parse(q.text.splitlines()); o.append('robots '+('ok' if p.can_fetch('HabibiDealsPriceBot',H+'/x') else 'NO')); o.append(re.findall(r'(?i)sitemap:\s*(\S+)',q.text)[:3])
        else: o.append('robots %s'%q.status_code)
        if 'cdn.shopify' in t:
            j=requests.get(H+'/products.json?limit=250',headers=HEADERS,timeout=25); 
            if j.status_code==200:
                P=j.json()['products']; o.append(('shopify',len(P),[(x['title'][:40],x['variants'][0]['price']) for x in P[:3]]))
    except Exception as e: o.append(type(e).__name__)
    return o
with T(12) as x:
    for o in x.map(go,C): print('##',*o,flush=True)
