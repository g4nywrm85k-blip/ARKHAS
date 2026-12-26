import sys,re,random,time,urllib.robotparser as rp
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
sys.path.insert(0,'sa')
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
NEW='''Mumzworld|https://www.mumzworld.com/sa-en
FirstCry|https://www.firstcry.sa
Toys R Us|https://www.toysrus.com.sa
Babyshop|https://www.babyshopstores.com/sa/en
Mothercare|https://www.mothercare.com.sa/en
Toy Triangle|https://toytriangle.com
Danube Home|https://danubehome.com/sa/en
Homebox|https://www.homeboxstores.com/sa/en
Nice|https://www.nice-sa.com
Nice2|https://nice.sa
Homzmart|https://homzmart.com/en-sa
Abyat|https://www.abyat.com/sa/en
Raqtan|https://raqtan.com
Mr DIY|https://www.mrdiy.sa
Sun and Sand|https://en-saudi.sssports.com
Decathlon|https://www.decathlon.sa
Intersport|https://www.intersport.com.sa
Nahdi|https://www.nahdionline.com
Al Dawaa|https://www.al-dawaa.com
Alessa|https://www.alessa.sa
PCD|https://pcd.com.sa
Obeikan|https://obeikanbookshops.com
Al Rugaib|https://www.alrugaibfurniture.com
Samsonite|https://www.samsonite.com.sa
Centrepoint|https://www.centrepointstores.com/sa/en
Geekay|https://www.geekay.com/en-sa
Modern Electronics|https://sony-world.com
Lulu|https://gcc.luluhypermarket.com/en-sa
Ubuy|https://www.ubuy.com.sa
Whites|https://www.whites.sa
Tefal|https://www.tefal-me.com/sa
Kitchen Pro|https://www.alhokairtools.com
Toolbox|https://www.toolsouq.com
ACE|https://www.acehardware.sa
Bosch home|https://www.bosch-home.com.sa'''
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
with ThreadPoolExecutor(12) as p:
    F=[p.submit(have,n) for n in ('SACO','Jarir','Alsaif','Hnak','Almanea','eXtra')]
    for r in p.map(new,NEW.split('\n')): print(r,flush=True)
    [f.result() for f in F]
