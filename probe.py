import sys,re,random,time,urllib.robotparser as rp
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
sys.path.insert(0,'sa')
import socket
socket.setdefaulttimeout(25)
from lib_sa import *
import read as R
def top(n,U,used):
    U=list(dict.fromkeys(U)); print(f'\n## {n}: {len(U)} product pages in its list, we read {used}',flush=True)
    W=Counter()
    for u in U:
        for w in set(re.findall(r'[a-z]{4,}',urlsplit(u).path.lower())): W[w]+=1
    print('  words',W.most_common(45)); print('  examples',random.sample(U,min(6,len(U))))
def have(n):
    try:
        if n=='SACO':
            U=[u for u in locs('https://www.saco.sa/sitemap_en.xml') if '/en/product/' in u]; top(n,U,sum(bool(R.KW.search(u) and not R.NO.search(u)) for u in U))
        if n=='Jarir':
            A=[]; S=locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'); print('jarir maps',len(S),S[:4])
            for x in S[:40]: A+=locs(x) if '.xml' in x else [x]; time.sleep(1.2)
            top(n,A,2753)
        if n=='Alsaif':
            U=[u for u in tree('https://alsaifgallery.com/media/sitemap/SA_en_index.xml') if '/p-' in u]; top(n,U,2410)
        if n=='Hnak':
            A=[]
            for i in ('','_1','_2'): A+=locs(f'https://www.hnak.com/en-sa/media/sitemap/sitemap_extended_en_products{i}.xml'); time.sleep(1.5)
            top(n,A,1758)
        if n=='Almanea':
            A=[]
            for x in locs('https://www.almanea.sa/index_sitemap.xml'): A+=locs(x); time.sleep(1.2)
            top(n,A,2900)
        if n=='eXtra':
            S=locs('https://www.extra.com/en-sa/sitemap.xml'); print('extra maps',S[:8]); A=[]
            for x in S: A+=locs(x); time.sleep(1.2)
            top(n,[u for u in A if '/p/' in u],8448)
    except Exception as e: print(n,repr(e)[:200])
NEW='''Toy Time|https://toytime.sa
Toys R Us MENA|https://www.toysrusmena.com/sa/en
IKEA|https://www.ikea.com/sa/en/
Xiaomi|https://www.mi.com/sa/
Homeworks|https://www.homeworks.com.sa
GCC Gamers|https://gccgamers.com/en-sa
GCC Gamers2|https://www.gccgamers.com
PC Palace|https://pcpalace.com.sa
Computer Shop|https://computershop.com.sa
CShop|https://cshop.sa
Hyper PC|https://hyperpc.sa
Game Box|https://gamebox.sa
Gamers Plus|https://gamersplus.sa
Games Corner|https://gamescorner.sa
Dream2000|https://www.dream2000.com.sa
Raya|https://www.rayashop.com
Axiom|https://www.axiomtelecom.com/sa-en
Mobily shop|https://shop.mobily.com.sa
Zain|https://eshop.sa.zain.com
Huawei|https://consumer.huawei.com/sa-en/
Anker|https://anker.com.sa
Ugreen|https://ugreen.sa
Baseus|https://baseus.sa
Porodo|https://porodo.sa
Green Lion|https://greenlion.sa
Home Center|https://www.homecentre.com/sa/en
Nesma|https://nesmatrading.com
Al Sorayai|https://www.alsorayai.com
Kitchen Aid|https://www.kitchenaid.sa
Philips|https://www.philips.sa
Dyson|https://www.dyson.sa
Bosch tools|https://www.bosch-professional.com/sa/en
Dewalt|https://dewalt.sa
Tools Mart|https://toolsmart.sa
Tools House|https://toolshouse.sa
Adawat|https://adawat.sa
Al Edd|https://aled.sa
Total Tools|https://totaltools.sa
Total Tools2|https://www.total-tools.sa
Ingco|https://ingco.sa
Ingco2|https://ingco.com.sa
Speedo Tools|https://aljubail-tools.com
Tawreed|https://tawreed.sa
Haraj|https://hrajplus.sa
Kidz|https://kidz.sa
Kids Kingdom|https://kidskingdom.sa
Baby Land|https://babyland.sa
Baby Mart|https://babymart.sa
Mamas and Papas|https://www.mamasandpapas.com.sa
Early Learning|https://www.elctoys.com/sa/en
Hamleys|https://www.hamleys.sa
Lego|https://www.lego.sa
Lego cert|https://legocertifiedstores.com/sa
Sun Sand|https://www.sssports.com/en-sa
Go Sport|https://www.go-sport.sa
Fitness|https://fitnessworld.sa
Paper|https://papermoon.sa
Obeikan retail|https://www.obeikanretail.com
Rifqa|https://www.maktaba.sa
Kitchens|https://matbakhi.sa
Rayyan|https://www.alrayyan-home.com
Tupperware|https://www.tupperware.sa
Pan Home|https://www.panhome.com/sa/en
Danube Home|https://danubehome.com/saudi
Cam store|https://camerastore.sa
Photo|https://www.advancedmediatrading.com
Cartech|https://cartech.sa
Eddy|https://eddy.sa
Eddy2|https://www.eddy.com.sa
United Matbouli|https://unitedmatbouli.com
Alhaddad|https://www.alhaddad.com.sa
Shaker|https://shaker.com.sa
LG shaker|https://www.lgshaker.com
Haier|https://www.haier.com/sa
Midea|https://midea.sa
Toshiba|https://alabdulkarim.com
Olayan|https://www.gce.sa
BinDawood|https://www.bindawood.com
Tamimi|https://shop.tamimimarkets.com
Othaim|https://www.othaimmarkets.com
City Flower|https://cityflower.net
Ezdan|https://ansar.sa
Hyper Panda|https://panda.sa
Dukan|https://nana.sa
Styli|https://stylishop.com'''
def new(l):
    n,u=l.split('|'); o=[f'\n-- {n} {u}']; base='https://'+urlsplit(u).netloc
    try:
        q=requests.get(base+'/robots.txt',headers=HEADERS,timeout=25); p=rp.RobotFileParser(); p.parse(q.text.splitlines() if q.status_code==200 and '<html' not in q.text[:500].lower() else []); a=p.can_fetch('HabibiDealsPriceBot',u); d=p.crawl_delay('HabibiDealsPriceBot')
        o.append(f'   robots {q.status_code} allowed {a} delay {d}'); S=p.site_maps() or [base+'/sitemap.xml']
        if not a: return '\n'.join(o)
        time.sleep(1.5); h=requests.get(u,headers=HEADERS,timeout=30); T1=re.findall(r'<title[^>]*>(.*?)</title>',h.text,re.S)[:1]; o.append(f'   home {h.status_code} {len(h.text)} {h.url[:80]} {str(T1)[:120]} shopify {"cdn.shopify" in h.text} salla {"salla" in h.text.lower()} zid {"zid.store" in h.text} SAR {len(re.findall("SAR|ر.س|ريال",h.text))}')
        if h.status_code!=200: return '\n'.join(o)
        for x in S[:4]:
            time.sleep(1.5); L=locs(x) if True else []; o.append(f'   map {x[:100]} -> {len(L)} {L[:3]}')
            if L and '.xml' in L[0]:
                Y=[y for y in L if re.search('prod',y,re.I)] or L; time.sleep(1.5); M=locs(Y[0]); o.append(f'     {len(L)} maps, first product map {Y[0][:110]} -> {len(M)} {M[1:3]}')
    except Exception as e: o.append('   '+repr(e)[:160])
    return '\n'.join(o)
with ThreadPoolExecutor(16) as p:
    F=[]
    for r in p.map(new,NEW.split('\n')): print(r,flush=True)
    [f.result() for f in F]
