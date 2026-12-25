import re,html,json,requests,urllib.robotparser as RP
from concurrent.futures import ThreadPoolExecutor as T
from urllib.parse import urlsplit
from bots import HEADERS
UA='HabibiDealsPriceBot'
L={'SA':'''Jarir|https://www.jarir.com/sa-en/
eXtra|https://www.extra.com/en-sa/
Amazon Saudi|https://www.amazon.sa/
Noon Saudi|https://www.noon.com/saudi-en/
Almanea|https://www.almanea.sa/
SWSG|https://swsg.co/
Alkhunaizan|https://www.alkhunaizan.sa/
Black Box|https://www.blackbox.com.sa/
Lulu Saudi|https://gcc.luluhypermarket.com/en-sa/
Carrefour Saudi|https://www.carrefourksa.com/mafsau/en/
Virgin Megastore Saudi|https://www.virginmegastore.sa/
SACO|https://www.saco.sa/
IKEA Saudi|https://www.ikea.com/sa/en/
Samsung Saudi|https://www.samsung.com/sa_en/
Redsea|https://redsea.com/
Alsaif Gallery|https://alsaifgallery.com/
Abdul Wahed|https://www.abdulwahed.com/
Zagzoog|https://www.zagzoog.com/
Tamkeen Stores|https://tamkeenstores.com.sa/
Bin Momen|https://binmomen.com.sa/
Sheta and Saif|https://shetaandsaif.com/
Infiniarc|https://infiniarc.com/
Hnak|https://hnak.com/
stc store|https://www.stc.com.sa/
Panda|https://panda.sa/
Home Centre Saudi|https://www.homecentre.com/sa/en/
Xiaomi Saudi|https://www.mi.com/sa/
Anker Saudi|https://ankersaudi.com/
Danube|https://danube.sa/''',
'AE':'''Sharaf DG|https://uae.sharafdg.com/
Jumbo|https://www.jumbo.ae/
Emax|https://uae.emaxme.com/
Amazon UAE|https://www.amazon.ae/
Noon UAE|https://www.noon.com/uae-en/
Virgin Megastore UAE|https://www.virginmegastore.ae/
Lulu UAE|https://gcc.luluhypermarket.com/en-ae/
Carrefour UAE|https://www.carrefouruae.com/mafuae/en/
Axiom Telecom|https://www.axiomtelecom.com/
Eros|https://www.eros.ae/
ACE UAE|https://www.aceuae.com/
Danube Home|https://danubehome.com/ae/en/
IKEA UAE|https://www.ikea.com/ae/en/
Samsung UAE|https://www.samsung.com/ae/
Microless|https://uae.microless.com/
Geekay|https://www.geekay.com/
Gear-up|https://gear-up.me/
Letstango|https://www.letstango.com/
Menakart|https://www.menakart.com/
Better Life|https://betterlifeuae.com/
OurShopee|https://www.ourshopee.com/
Cartlow|https://www.cartlow.com/
Revibe|https://revibe.me/
Jackys|https://www.jackys.com/
Grand Stores|https://www.grandstores.com/
GCC Gamers|https://gccgamers.com/
Home Centre UAE|https://www.homecentre.com/ae/en/
du|https://shop.du.ae/
etisalat by e&|https://www.etisalat.ae/
Dubai Duty Free|https://www.dubaidutyfree.com/
Xiaomi UAE|https://www.mi.com/ae/
Plug-ins|https://www.pluginselectronix.com/'''}
def plat(t):
    s=t[:400000].lower()
    for k,p in (('Shopify','cdn.shopify.com|/cdn/shop/'),('Salla','salla.'),('Zid','zid.store'),('Magento','mage/|magento'),('WooCommerce','woocommerce'),('SAP Hybris','hybris|/medias/'),('Salesforce','demandware'),('Next.js','__next_data__|/_next/')):
        if re.search(p,s):return k
    return 'own system'
BL=re.compile(r'captcha|access denied|just a moment|pardon our interruption|request unsuccessful|cf-chl|px-captcha|are you a human',re.I)
def one(a):
    c,l=a;n,u=l.split('|');o=dict(c=c,n=n,u=u);b='{0.scheme}://{0.netloc}'.format(urlsplit(u))
    try:
        r=requests.get(b+'/robots.txt',headers=HEADERS,timeout=30);o['robots']=r.status_code
        rp=RP.RobotFileParser();rp.parse(r.text.splitlines() if r.status_code==200 and '<html' not in r.text[:300].lower() else [])
        o['home_ok']=rp.can_fetch(UA,u);o['pj_ok']=rp.can_fetch(UA,b+'/products.json');o['smap']=len(rp.site_maps() or [])
    except Exception as e:o['robots']=type(e).__name__;o['home_ok']=o['pj_ok']=None;return o
    if o['home_ok'] is False:return o
    try:
        r=requests.get(u,headers=HEADERS,timeout=40);o['st']=r.status_code;o['len']=len(r.text);o['final']=r.url[:70]
        o['blk']=bool(BL.search(r.text[:20000])) and len(r.text)<60000
        o['plat']=plat(r.text);o['prices']=len(re.findall(r'(?:SAR|AED|ر\.س|د\.إ|ريال|درهم)',r.text))
        m=re.search(r'<title[^>]*>(.*?)</title>',r.text,re.S|re.I);o['title']=html.unescape(m[1]).strip()[:70] if m else ''
    except Exception as e:o['st']=type(e).__name__;return o
    if o['plat']=='Shopify' and o['pj_ok']:
        try:
            r=requests.get(b+'/products.json?limit=5',headers=HEADERS,timeout=30);p=r.json()['products'];o['pj']=[(x['title'][:40],x['variants'][0]['price']) for x in p[:3]]
        except Exception as e:o['pj']=type(e).__name__
    return o
J=[(c,l) for c,v in L.items() for l in v.splitlines()]
with T(8) as p:
    for o in p.map(one,J):print(json.dumps(o,ensure_ascii=False))
