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
NEW='''Fnac|https://fnac.sa
Fnac2|https://www.fnac.sa
Masdar|https://www.masdaronline.com/ar
Nice|https://www.nice.com.sa/en/
Tavola|https://www.tavolashop.com/sa-en/
Ekuep|https://www.ekuep.com
Qasr Alawani|https://www.qasralawani.com
Mahd Eledad|https://mahdeledad.com
Elburoj|https://elburoj.com
Tamam|https://tamamstore.com
Saudi Gamerz|https://saudigamerz.com
PC City|https://pccity.com.sa
PC Doctor|https://pcd.com.sa
Electron Tech|https://electron-tech.com.sa
s7abh|https://s7abh.com
Softland|https://softland.com.sa
SV Comp|https://svcomp.com
PC Sea|https://pcsea.com.sa
Damas|https://www.damas-u.com
3D Mobile|https://3dmobile.com.sa
Rush|https://rushstore.sa
Koolen|https://koolen.com.sa
Home Utensils|https://homeutensils.com.sa
Mall of SA|https://mallofsa.com
Narsom|https://narsom.com
Kykbs|https://kykbs.com
Wheels Bikes|https://wheelsbikes.com
Alqudra|https://alqudra.sa
Missions|https://missions.com.sa
Highpoint|https://highpoint.sa
Bostan|https://bostan.com.sa
Shopkiz|https://shopkiz.com
Nmastores|https://nmastores.com
Aljawaher|https://aljawaher.online
Alrugaib|https://alrugaibfurniture.com
Tanatel|https://tanatel.com.sa
Trespetit|https://trespetit.sa
Catpark|https://catpark.sa
Miniso|https://miniso.sa
Miniso2|https://www.miniso.com.sa
Alsunaidi|https://alsunaidi.com
Alsunaidi2|https://www.alsunaidi.com.sa
Asnas|https://asnas.sa
Mukaab|https://mukaab.sa
Tesah|https://9.sa
Thaki|https://thaki.sa
Govee|https://govee.sa
Toy Triangle|https://toytriangle.com
Toytime|https://toytime.com.sa
Toy Store|https://toystore.com.sa
Khaimat|https://toystent.com
AlHokair|https://www.fg4.com.sa
Virgin|https://www.virginmegastore.sa/en
Xcite|https://www.xcite.com.sa
Yellow Chick|https://almutlaqfurniture.com
Al Sweilem|https://www.alsweilem.com
Nesto|https://nestoksa.com
Farm|https://farm.com.sa
Danube|https://www.danube.sa
Bin Dawood2|https://bindawood.com
Tools Souq|https://ghaliahtools.com
Bosch Home|https://www.bosch-home.com/sa/en/
Mi Store|https://mi-store.sa
Ugreen2|https://ugreen.com.sa
Momax|https://momax.sa
Goui|https://goui.com.sa
Levore|https://levore.sa
Levore2|https://levore.com.sa
Aukey|https://aukey.sa
Joyroom|https://joyroom.sa
Eloquii|https://electroon.com.sa
Alfanar|https://alfanar.com
Al Fanar store|https://store.alfanar.com
Tradeling|https://www.tradeling.com/sa-en
Supply me|https://sary.com
Moglix|https://www.moglix.sa
Industry|https://www.indumart.sa
Camera Hub|https://cameraksa.com
Photo Saudi|https://www.zoomksa.com
Al Ismail|https://www.alesayi-retail.com
Autoparts|https://speero.net
Petromin|https://www.petrominexpress.com
Hunting|https://alshaya-outdoor.com
Outdoor|https://alrimaya.com
Kashta|https://kashtat.sa'''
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
