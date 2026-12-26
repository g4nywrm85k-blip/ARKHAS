"""The rest of the big Saudi shops (tools, toys, baby, kitchen, school...), one third of a shop at a time.
python sa/more.py <shop> <part 0-2>   writes out/<shop>-<part>.csv"""
from read import *
import zlib
SHOP,PART=sys.argv[1],int(sys.argv[2]); PARTS=int(os.environ.get('PARTS') or 3)
mine=lambda u: zlib.crc32(u.encode())%PARTS==PART
SKIP=re.compile(r'dress|perfume|parfum|fragrance|make-?up|cosmetic|lipstick|mascara|eyeliner|shampoo|lotion|skin-?care|vitamin|supplement|capsule|tablets-\d|underwear|bra-|lingerie|abaya|t-?shirt|trouser|jeans|sandal|shoes?-|slipper|sneaker|gift-?card|swimsuit|bikini|burkini',re.I)
def saco():
    return read('SACO',mix([u for u in locs('https://www.saco.sa/sitemap_en.xml') if '/en/product/' in u and not (KW.search(u) and not NO.search(u)) and not SKIP.search(u) and mine(u)]))
def alsaif():
    return read('Alsaif Gallery',mix([u for u in tree('https://alsaifgallery.com/media/sitemap/SA_en_index.xml') if '/p-' in u and not (KW.search(u) and not NO.search(u)) and not SKIP.search(u) and mine(u)]))
def extra():
    A=[]
    for x in locs('https://www.extra.com/en-sa/sitemap.xml'):
        if '/Product-' in x: A+=locs(x); time.sleep(1)
    O=re.compile(r'large-appliances|computer/laptops|electronics/(television|home-ent|audio)|video|small-appliances/(food|home-env)|electronic-games|mobiles-tablets/(mobiles|tablets|wearable)(?!.*(?:case|cover|protector|strap|band))',re.I)
    A=[a for a in dict.fromkeys(A) if not re.search(r'/p/MP',a) and re.search(r'/p/(\w+)',a) and not O.search(a) and not SKIP.search(a) and '/furniture' not in a]
    print('eXtra rest',len(A)); return read('eXtra',mix([a for a in A if mine(a)]))
def extramp():
    """Products of the other sellers on eXtra's own site, in our sections."""
    A=[]
    for x in locs('https://www.extra.com/en-sa/sitemap.xml'):
        if '/Product-' in x: A+=locs(x); time.sleep(1)
    A=[a for a in dict.fromkeys(A) if re.search(r'/p/MP',a) and not SKIP.search(a) and not re.search(r'/furniture|fashion|beauty|grocery|watch-?es',a,re.I)]
    from collections import Counter as C
    print('eXtra other sellers',len(A),C(a.split('/en-sa/')[-1].split('/')[0] for a in A).most_common(25),flush=True); return read('eXtra',mix([a for a in A if mine(a)]))
def jarir():
    A=[]
    for x in locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'):
        if 'product' in x: A+=[html.unescape(u).replace(' ','') for u in locs(x) if not re.search(r'97[89]\d{10}|books?-|jrb\d|ebook|-book',u)]; time.sleep(1.2)
    A=list(dict.fromkeys(A)); print('Jarir without books',len(A),random.sample(A,20) if len(A)>20 else A,flush=True)
    W=re.compile(r'toy|game|lego|puzzle|doll|barbie|hot-wheels|nerf|board|pen-|pens|pencil|marker|notebook|paper|school|backpack|bag|calculator|craft|paint|colou?r|office|chair|desk|stapler|glue|scissor|ruler|folder|file|binder|label|envelope|charger|cable|case|cover|protector|power-?bank|mouse|keyboard|hub|adapter|memory|flash|hard-?drive|ssd|router|ink|toner|cartridge|stand|mount|strap|microphone|tripod|lunch|bottle|globe|telescope|smart|camera',re.I)
    B=[u for u in A if W.search(u) and not SKIP.search(u)]; print('Jarir wanted',len(B),flush=True); return read('Jarir',mix([u for u in B if mine(u)]))
def mumz(tops=None):
    """The shop shows 24 products and loads the next ones when a visitor scrolls down; our named browser does the same."""
    import urllib.robotparser as rp
    from playwright.sync_api import sync_playwright
    TOP='toys-learning outdoor baby-activity-gear nursery-bedroom travel-gear feeding-and-nursing diapers bath-and-skin-care health-safety back-to-school household-supplies party-supplies'.split()
    C=locs('https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_category.xml'); L=[]
    for t in tops or TOP[PART::PARTS]:
        sub=[c for c in C if re.search(rf'/c/{t}/[^/]+$',c)]; L+=(sub or [])+[f'https://www.mumzworld.com/sa-en/c/{t}']
    q=requests.get('https://catalog.mumzworld.com/robots.txt',headers=HEADERS,timeout=30); r=rp.RobotFileParser(); r.parse(q.text.splitlines() if q.status_code==200 and '<html' not in q.text[:300].lower() else [])
    if not r.can_fetch(HEADERS['User-Agent'],'https://catalog.mumzworld.com/graphql'): print('Mumzworld: not allowed, stop'); return []
    S={}; print('Mumzworld sections',len(L),flush=True)
    def take(items):
        for p in items or []:
            m=((p.get('price_range') or {}).get('minimum_price') or {}); f=m.get('final_price') or {}; o=(m.get('regular_price') or {}).get('value')
            if not p.get('sku') or p['sku'] in S or f.get('currency')!='SAR' or not f.get('value'): continue
            S[p['sku']]=dict(store='Mumzworld',title=html.unescape(p.get('name') or ''),brand=html.unescape(p.get('brand') or ''),sku=p['sku'],mpn='',gtin='',price=f['value'],old=o if o and o>f['value'] else '',cur='SAR',stock='InStock' if p.get('stock_status')=='IN_STOCK' else 'OutOfStock',stock2='',image=(p.get('small_image') or {}).get('url',''),url='https://www.mumzworld.com/sa-en/'+(p.get('url_key') or ''),cat=', '.join(p.get('categories_without_path_base') or []))
    with sync_playwright() as pw:
        b,pg=browser(pw); got=[]
        def on(r):
            if 'GetCategories' in r.url:
                try: d=r.json()['data']['products']; got.append(len(d['items'])); take(d['items'])
                except Exception: pass
        for u in L:
            if time.time()-START>CAP or LIMIT and len(S)>LIMIT: break
            pg.close(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US',viewport={'width':1280,'height':1600}); pg.route(re.compile(r'\.(png|jpe?g|webp|gif|woff2?|mp4)(\?|$)'),lambda r:r.abort()); pg.on('response',on); n0=len(S)
            try:
                r=pg.goto(u,wait_until='domcontentloaded',timeout=90000)
                if not r or r.status!=200: print(u,'answer',r and r.status); continue
                t=pg.content().replace('\\"','"')   # the first 24 are in the page itself
                for m in re.finditer(r'"items":(\[\{"brand":)',t):
                    try: take(json.JSONDecoder().raw_decode(t[m.start(1):])[0])
                    except Exception: pass
                pg.wait_for_timeout(2500); dry=0
                while dry<4 and time.time()-START<CAP and not (LIMIT and len(S)>LIMIT):
                    k=len(got); pg.evaluate("scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(1500)
                    if len(got)==k: dry+=1; pg.evaluate("scrollBy(0,-900)"); pg.wait_for_timeout(900)
                    else:
                        dry=0
                        if got[-1]<12: break
            except Exception as e: print(u,repr(e)[:120])
            print(u.split('/c/')[-1],'+',len(S)-n0,'total',len(S),round(time.time()-START),'s',flush=True)
        b.close()
    return list(S.values())
def one(n,base,tidy=lambda t:t):
    """A shop's own product feed, one line per product: the cheapest size that is in stock."""
    if PART: return []
    R=[]
    for i in range(1,160):
        r=g(f'{base}/products.json?limit=250&page={i}'); P=r.json()['products'] if r is not None and r.status_code==200 else []
        for q in P:
            V=[v for v in q['variants'] if float(v.get('price') or 0)>0]; A=[v for v in V if v.get('available')]
            if not V: continue
            v=min(A or V,key=lambda v:float(v['price'])); o=v.get('compare_at_price'); L=len({x['price'] for x in A or V})>1
            R.append(dict(store=n,title=tidy(q['title']),brand=q['vendor'],sku=str(q['id']),mpn='',gtin=v.get('barcode') or '',price=v['price'],old=o if o and float(o)>float(v['price']) else '',cur='SAR',stock='InStock' if A else 'OutOfStock',stock2='from' if L else '',image=(q.get('images') or [{}])[0].get('src',''),url=f'{base}/products/'+q['handle'],cat=q.get('product_type') or ''))
        if len(P)<250: break
        time.sleep(1.5)
    print(n,'read',len(R)); return R
def gccgamers():
    return read('GCC Gamers',mix([u for u in locs('https://gccgamers.com/sa/sitemap.xml') if '/sa/product/' in u]) if not PART else [])
def pcpalace():
    A=[]
    for x in locs('https://pcpalace.com.sa/sitemap.xml'):
        if 'products' in x: A+=[u for u in locs(x) if '/en/products/' in u]
    return read('PC Palace',mix([u for u in dict.fromkeys(A) if mine(u)]))
def ikea():
    A=[]
    for x in locs('https://www.ikea.com/sitemaps/sitemap.xml'):
        if 'prod-en-SA' in x: A+=[u for u in locs(x) if '/sa/en/p/' in u]
    return read('IKEA',mix([u for u in dict.fromkeys(A) if mine(u)]))
def mamas():
    A=[u for u in locs('https://en.mamasandpapas.com.sa/sitemap-0-image-ProductCatalog_en_SA_mnp.xml') if u.endswith('.html')]
    W=re.compile(r'dress(?!-up)|t-?shirt|shirt|trouser|jogger|pyjama|romper|sleepsuit|bodysuit|cardigan|jumper|legging|shorts|socks|jacket|coat|pramsuit|dungaree|all-in-one|outfit|\bhat\b|mitten|shoes?|bootie|skirt|blouse|sweat|jeans|top-|vest|swim|bib-set-of|tights|hoodie|polo|waistcoat|suit-?set|piece-set',re.I)
    return read('Mamas & Papas',mix([u for u in dict.fromkeys(A) if not W.search(u.rsplit('/',1)[-1])]) if not PART else [])
def maps(u,want):
    o=[]; c=lambda x:x.replace('<![CDATA[','').replace(']]>','')
    for x in map(c,locs(u)):
        if '.xml' in x: o+=[c(y) for y in locs(x)] if re.search(want,x) else []
        else: o.append(x)
    return o
# name in the file, name shown, how its product pages are listed, which pages are products
PAGES={'masdar':('Masdar',lambda:maps('https://www.masdaronline.com/sitemap.xml','Product-en'),r'/p/\d'),
 'nice':('Nice',lambda:maps('https://www.nice.com.sa/sitemap_index.xml','product'),r'/en/.*\.html'),
 'tavola':('Tavola',lambda:locs('https://www.tavolashop.com/media/sitemaps/ksa_english_sitemap.xml'),r'/sa-en/[^/]+$'),
 'ekuep':('Ekuep',lambda:locs('https://www.ekuep.com/storage/sitemap.xml'),r'/en/[^/]{12,}$'),
 'alrimaya':('Alrimaya',lambda:[u.replace('http://','https://') for u in locs('https://alrimaya.com/sitemap.xml')],r'-\d+$|---'),
 'pccity':('PC City',lambda:maps('https://pccity.com.sa/sitemap_index.xml','product-sitemap'),r'pccity\.com\.sa/.+'),
 's7abh':('Sahabah',lambda:maps('https://s7abh.com/sitemap.xml','products'),r'/en/products/'),
 'mahd':('Mahd Eledad',lambda:maps('https://mahdeledad.com/sitemap.xml','sitemap-'),r'/p\d{6,}'),
 'elburoj':('El Buroj',lambda:maps('https://elburoj.com/sitemap.xml','sitemap-'),r'/en/.*/p\d{6,}'),
 'tamam':('Tamam',lambda:maps('https://tamamstore.com/ar/sitemap.xml','sitemap-'),r'/en/.*/p\d{6,}'),
 'koolen':('Koolen',lambda:maps('https://koolen.com.sa/ar/sitemap.xml','sitemap-'),r'/p\d{6,}'),
 'narsom':('Narsom',lambda:maps('https://narsom.com/sitemap.xml','sitemap-'),r'/en/.*/p\d{6,}'),
 'aletawi':('Aletawi',lambda:maps('https://aletawiksa.com/sitemap.xml','products'),r'/products/'),
 'jadeer':('Jadeer',lambda:maps('https://jadeerstore.com/sitemap.xml','products'),r'/products/'),
 'toyzer':('Toyzer',lambda:maps('https://toyzer.sa/sitemap.xml','sitemap-'),r'/p\d{6,}'),
 'alassly':('Al Assly',lambda:maps('https://alassly.com/sitemap_index.xml','product-sitemap'),r'/product/'),
 'aleef':('Aleef Secret',lambda:maps('https://aleefksa.com/sitemap.xml','products'),r'/products/'),
 'gamerzone':('Gamerzone',lambda:maps('https://gamerzone.sa/sitemap.xml','products'),r'/products/'),
 'miniso':('Miniso',lambda:maps('https://miniso.sa/sitemap.xml','sitemap-'),r'/p\d{6,}')}
FEED={'homeutensils':('Home Utensils','https://homeutensils.com.sa'),'mallofsa':('Mall of SA','https://www.mallofsa.com'),'kykbs':('Kan Yama Kan','https://www.kykbs.com'),'wheels':('Wheels Bikes','https://wheelsbikes.com'),
 'alqudra':('AlQudra Sports','https://www.alqudra.sa'),'missions':('Missions','https://missions.com.sa'),'bostan':('Bostan','https://bostan.com.sa'),'catshoo':('Cat Shoo','https://catshoop1.com')}
# food, make-up, clothes and similar are not on the site
OUT=re.compile(r'شامبو|بلسم|عطر|مكياج|أحمر شفاه|روج|ماسكارا|محدد عيون|كريم (?!كراميل)|لوشن|سيروم|بشرة|واقي شمس|مزيل العرق|فيتامين|مكمل|كبسول|مكسرات|بودرة لوز|شوكولات|بسكويت|بهار|شاي (?!ال)|عسل|زيت زيتون|مجفف بالتجميد|بن محمص|حبوب قهوة|وشاح|فستان|عباية|حذاء|جوارب|سروال|negotiable|shipment',re.I)
def nahdi():
    """The pharmacy's baby, toy, school, home and device products; nothing medical, no make-up and no food."""
    import urllib.robotparser as rp
    r=g('https://www.nahdionline.com/robots.txt'); M=re.findall(r'(?im)^sitemap:\s*(\S+)',r.text); A=[]
    for m in M:
        for x in locs(m):
            if '.xml' in x:
                if not re.search('image|blog|categor|brand|page',x): A+=locs(x); time.sleep(.5)
            else: A.append(x)
    q=rp.RobotFileParser(); q.parse(r.text.splitlines())
    W=re.compile(r'toy|doll|lego|puzzle|barbie|hot-wheels|play-?set|game|stroller|car-?seat|walker|feeding-?bottle|baby-bottle|breast-?pump|steri[sl]i[sz]er|high-?chair|bouncer|crib|playpen|backpack|lunch-?box|water-bottle|thermos|scooter|bike|ride-on|kitchen|plate|bowl|knife|pan\b|kettle|blender|air-fryer|vacuum|hair-?dryer|straightener|curler|shaver|trimmer|epilator|toothbrush-(?:electric|head)|electric-toothbrush|humidifier|air-purifier|massag|scale|thermometer|blood-pressure-monitor|charger|cable|power-?bank|headphone|speaker|pencil|colou?ring|craft|storage|organi[sz]er',re.I)
    X=re.compile(r'milk|formula|cereal|puree|shampoo|cream|lotion|serum|mask|perfume|parfum|eau-de|vitamin|supplement|tablet|capsule|syrup|gummies|snack|biscuit|lip|mascara|foundation|concealer|dress|sock|pajama|diaper|wipe|soap|toothpaste|oil|spray|gel\b',re.I)
    B=[u for u in dict.fromkeys(A) if '/en-sa/' in u and '/pdp/' in u and W.search(u) and not X.search(u) and q.can_fetch(HEADERS['User-Agent'],u)]
    print('Nahdi listed',len(A),'wanted',len(B),flush=True); return read('Nahdi',mix([u for u in B if mine(u)]))
def generic():
    if SHOP in PAGES:
        n,f,w=PAGES[SHOP]; U=[u for u in dict.fromkeys(f()) if re.search(w,u)]; print(n,'product pages',len(U),flush=True)
        R=read(n,mix(U)) if not PART else []
    else: n,b=FEED[SHOP]; R=one(n,b)
    K=[r for r in R if not OUT.search(r['title']+' '+(r.get('cat') or ''))]; print(n,'kept',len(K),'of',len(R)); return K
def decathlon(): return one('Decathlon','https://decathlon.com.sa/en',lambda t:re.sub(r'\s+',' ',re.sub(r'\s\d{7}$','',t)).strip())
def samsonite(): return one('Samsonite','https://samsonite.com.sa',lambda t:'Samsonite '+t.strip() if 'samsonite' not in t.lower() else t)
R=[]
try: R=dict(saco=saco,alsaif=alsaif,extra=extra,extramp=extramp,jarir=jarir,mumz=mumz,decathlon=decathlon,samsonite=samsonite,gccgamers=gccgamers,pcpalace=pcpalace,ikea=ikea,mamas=mamas,nahdi=nahdi,**{k:generic for k in [*PAGES,*FEED]})[SHOP]()
except Exception as e: print('FAILED',repr(e)[:600])
R=[r for r in R if r.get('price') and r.get('title')]; os.makedirs('out',exist_ok=True); day=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).date().isoformat()
if R:
    with open(f'out/{SHOP}-{PART}.csv','w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,F+['cat','read_on'],restval='',extrasaction='ignore'); w.writeheader(); [w.writerow({**r,'read_on':day}) for r in R]
from collections import Counter
print(SHOP,PART,'saved',len(R),Counter(r['stock'] for r in R)); [print('  ',json.dumps(r,ensure_ascii=False)[:420]) for r in R[:3]]
