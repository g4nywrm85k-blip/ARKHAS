"""The rest of the big Saudi shops (tools, toys, baby, kitchen, school...), one third of a shop at a time.
python sa/more.py <shop> <part 0-2>   writes out/<shop>-<part>.csv"""
from read import *
import zlib
SHOP,PART=sys.argv[1],int(sys.argv[2]); PARTS=3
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
def jarir():
    A=[]
    for x in locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'):
        if 'product' in x: A+=[html.unescape(u).replace(' ','') for u in locs(x) if not re.search(r'97[89]\d{10}|books?-|jrb\d|ebook|-book',u)]; time.sleep(1.2)
    A=list(dict.fromkeys(A)); print('Jarir without books',len(A),random.sample(A,20) if len(A)>20 else A,flush=True)
    W=re.compile(r'toy|game|lego|puzzle|doll|barbie|hot-wheels|nerf|board|pen-|pens|pencil|marker|notebook|paper|school|backpack|bag|calculator|craft|paint|colou?r|office|chair|desk|stapler|glue|scissor|ruler|folder|file|binder|label|envelope|charger|cable|case|cover|protector|power-?bank|mouse|keyboard|hub|adapter|memory|flash|hard-?drive|ssd|router|ink|toner|cartridge|stand|mount|strap|microphone|tripod|lunch|bottle|globe|telescope|smart|camera',re.I)
    B=[u for u in A if W.search(u) and not SKIP.search(u)]; print('Jarir wanted',len(B),flush=True); return read('Jarir',mix([u for u in B if mine(u)]))
def mumz():
    # a section always answers with its first 24 products, whatever page is asked. So: every section the shop lists, 24 of each
    C=[c for c in dict.fromkeys(locs('https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_category.xml')) if '/sa-en/c/' in c and not re.search(r'cloth|shoes|fashion|wear|pharmacy|beauty|skin|vitamin|nutrition|formula|food|snack|grocer|book|maternity|gift-?card|uae|kuwait|qatar|bahrain|oman|jordan',c,re.I) and mine(c)]
    C=mix(C)[:LIMIT or None]; print('Mumzworld sections',len(C),flush=True); S={}; bad=0
    for n,c in enumerate(C,1):
        if time.time()-START>CAP or bad>=8: print('stopped at',n,'bad answers',bad); break
        for _ in (1,):
            s=time.time(); r=g(c)
            if r is None or r.status_code in (403,429): bad+=1; print(c,'answer',r is not None and r.status_code); time.sleep(5); break
            if r.status_code!=200: time.sleep(1.6); break
            bad=0
            t=r.text.replace('\\"','"').replace('\\\\','\\'); 
            for b in re.split(r'(?=\{"brand":)',t)[1:]:
                k=re.search(r'"sku":"([^"]+)","small_image":\{"url":"([^"]+)"',b); m=re.search(r'"final_price":\{"currency":"SAR","value":([\d.]+)\},"regular_price":\{"currency":"SAR","value":([\d.]+)',b); nm=re.search(r'"name":"((?:[^"\\]|\\.)*)","__typename":"ProductInterface"',b); q=re.search(r'"stock_status":"(\w+)"',b); y=re.search(r'"url_key":"([^"]+)"',b)
                if not (k and m and nm and y): continue
                if k[1] in S: continue
                j=lambda v: json.loads('"'+v+'"') if '\\' in v else v; br=re.match(r'\{"brand":"([^"]*)"',b); cat=re.search(r'"categories_without_path_base":\[([^\]]*)\]',b)
                S[k[1]]=dict(store='Mumzworld',title=html.unescape(j(nm[1])),brand=html.unescape(j(br[1])) if br else '',sku=k[1],mpn='',gtin='',price=m[1],old=m[2] if float(m[2])>float(m[1]) else '',cur='SAR',stock='InStock' if q and q[1]=='IN_STOCK' else 'OutOfStock',stock2='',image=j(k[2]),url='https://www.mumzworld.com/sa-en/'+y[1],offer='',offer_until='',cat=html.unescape(j(cat[1].replace('"',''))) if cat else c.split('/c/')[1])
            if n%50==0: print(n,'sections',len(S),'products',flush=True)
            time.sleep(max(0,1.6-(time.time()-s)))
    return [r for r in S.values() if not SKIP.search(r['url'])]
def one(n,base,tidy=lambda t:t):
    """A shop's own product feed, one line per product: the cheapest size that is in stock."""
    if PART: return []
    R=[]
    for i in range(1,80):
        r=g(f'{base}/products.json?limit=250&page={i}'); P=r.json()['products'] if r is not None and r.status_code==200 else []
        for q in P:
            V=[v for v in q['variants'] if float(v.get('price') or 0)>0]; A=[v for v in V if v.get('available')]
            if not V: continue
            v=min(A or V,key=lambda v:float(v['price'])); o=v.get('compare_at_price'); L=len({x['price'] for x in A or V})>1
            R.append(dict(store=n,title=tidy(q['title']),brand=q['vendor'],sku=str(q['id']),mpn='',gtin=v.get('barcode') or '',price=v['price'],old=o if o and float(o)>float(v['price']) else '',cur='SAR',stock='InStock' if A else 'OutOfStock',stock2='from' if L else '',image=(q.get('images') or [{}])[0].get('src',''),url=f'{base}/products/'+q['handle'],cat=q.get('product_type') or ''))
        if len(P)<250: break
        time.sleep(1.5)
    print(n,'read',len(R)); return R
def decathlon(): return one('Decathlon','https://decathlon.com.sa/en',lambda t:re.sub(r'\s+',' ',re.sub(r'\s\d{7}$','',t)).strip())
def samsonite(): return one('Samsonite','https://samsonite.com.sa',lambda t:'Samsonite '+t.strip() if 'samsonite' not in t.lower() else t)
R=[]
try: R=dict(saco=saco,alsaif=alsaif,extra=extra,jarir=jarir,mumz=mumz,decathlon=decathlon,samsonite=samsonite)[SHOP]()
except Exception as e: print('FAILED',repr(e)[:600])
R=[r for r in R if r.get('price') and r.get('title')]; os.makedirs('out',exist_ok=True); day=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).date().isoformat()
if R:
    with open(f'out/{SHOP}-{PART}.csv','w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,F+['cat','read_on'],restval='',extrasaction='ignore'); w.writeheader(); [w.writerow({**r,'read_on':day}) for r in R]
from collections import Counter
print(SHOP,PART,'saved',len(R),Counter(r['stock'] for r in R)); [print('  ',json.dumps(r,ensure_ascii=False)[:420]) for r in R[:3]]
