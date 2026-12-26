import sys; sys.path.insert(0,'sa'); sys.path.insert(0,'.')
from lib_sa import *
import urllib.robotparser as rp, socket; socket.setdefaulttimeout(25)
L='''toysrus.com.sa www.toysrus.com.sa aletawiksa.com za.sa mobilesystems.sa naghamstore.sa ab55d.com jadeerstore.com rttoys.sa toyzer.sa khymatoys.com alassly.com alsdairi.sa alghanim-store.com
www.fnac.sa fnac.sa www.homzmart.com homzmart.com/sa-en www.abyat.com/sa/en www.firstcry.sa www.whites.sa www.nahdionline.com www.orangebedbath.com www.orange-bedbath.com www.athome.com.sa www.redtag.sa www.maxfashion.com
www.petshop.sa petzone.com www.petzone.com/sa www.aleefksa.com
www.dabdoob.com/sa dabdoob.com www.toychoc.com www.babyfirst.sa www.joyalukkas.sa www.thechildrensplace.sa
drones.sa www.djiarsstore.com arabhardware.net www.alfuttaim-homeworks.com.sa www.acehardware.sa www.aceuae.com www.elabdlibraries.com
www.jumbo.sa www.sharafdg.com/sa www.x-cite.com www.shop.stc.com.sa www.lulu.sa
store.unv.sa www.cctv.sa www.sahm.sa www.smart-home.sa www.lighting.sa www.nakheel-lighting.com www.alnasser-lighting.com
www.officesupplies.sa www.office1.sa www.alwarraq.sa maktabat.com www.obeikandl.com www.rushd.com www.jamalon.com
www.autozone.sa www.carparts.sa www.motorsa.com www.almuftah.com www.odiparts.com odiparts.com
www.camping.sa www.sayadin.com sunandsandsports.com www.sssports.com www.adventurehq.com www.intersport.sa
www.ounass.sa www.crateandbarrel.com.sa www.potterybarn.com.sa www.westelm.com.sa www.hm.com
gamestation.sa www.gamestop.sa zain-games.com store.playstation.com gamezone.sa gamerzone.sa mygamez.sa
desertcart.com.sa extrastores.com alhabibshop.com alfarisstores.com www.alshathri.com altaleb.sa alnahdi-electronics.com alandalus-stores.com alamalstores.com carrefourksa.com'''.split()
def one(h):
    o=[f'-- {h}']; b='https://'+h; root='https://'+h.split('/')[0]
    try:
        r=requests.get(root+'/robots.txt',headers=HEADERS,timeout=20); q=rp.RobotFileParser(); q.parse(r.text.splitlines() if r.status_code==200 else [])
        if not q.can_fetch(HEADERS['User-Agent'],root+'/') : return o[0]+' robots says no'
        sm=re.findall(r'(?im)^sitemap:\s*(\S+)',r.text) if r.status_code==200 else []
        r=requests.get(b,headers=HEADERS,timeout=25); t=r.text
        if r.status_code!=200: return o[0]+f' answer {r.status_code}'
        kind='shopify' if 'cdn.shopify' in t else 'salla' if 'salla' in t else 'zid' if 'zid.store' in t else '-'
        o[0]+=f' | {r.url[:60]} | {len(t)} | {kind} | SAR {len(re.findall("SAR|ر.س|ريال",t))} | '+(re.findall(r'<title[^>]*>(.*?)</title>',t,re.S) or [''])[0].strip()[:80]
        base='/'.join(r.url.split('/')[:3])
        if kind=='shopify':
            N=0
            for i in range(1,8):
                P=requests.get(f'{base}/products.json?limit=250&page={i}',headers=HEADERS,timeout=30).json()['products']; N+=len(P)
                if len(P)<250: break
                time.sleep(1)
            o.append(f'    products {N}{"+" if N>=1750 else ""} e.g. '+' ; '.join(p['title'][:40]+' '+p['variants'][0]['price'] for p in P[:4])); return '\n'.join(o)
        U=[]
        for m in (sm or [base+'/sitemap.xml'])[:4]:
            for x in locs(m)[:60]:
                x=x.replace('<![CDATA[','').replace(']]>','')
                if '.xml' in x:
                    if len(U)<60000 and not re.search('image|blog|categor|brand|page',x): U+=locs(x)
                else: U.append(x)
        P=[u for u in dict.fromkeys(U) if re.search(r'/p\d{5,}|/products?/|/p/|\.html$|-p-|\.p$|\d{6,}',u)]
        o.append(f'    listed {len(U)} products? {len(P)}')
        for u in random.sample(P,min(3,len(P))):
            r=requests.get(u,headers=HEADERS,timeout=30); q=row(h,u,r.text) if r.status_code==200 else None
            o.append(f'    {r.status_code} {u[-90:]} '+(json.dumps({k:str(q[k])[:60] for k in ('title','brand','price','cur','stock','gtin') if q[k]},ensure_ascii=False) if q else 'no data')); time.sleep(1)
    except Exception as e: o.append('    '+type(e).__name__)
    return '\n'.join(o)
with T(20) as x:
    for a in x.map(one,dict.fromkeys(L)): print(a,flush=True)
