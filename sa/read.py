"""Reads one Saudi shop politely and writes out/<shop>.csv.   python sa/read.py extra
Prices are in riyals, as the shop's own page shows them. Pages a shop does not let robots open are never opened."""
from lib_sa import *
import lib_sa, bots
F='store title brand sku mpn gtin price old cur stock stock2 image url offer offer_until'.split()
KW=re.compile(r'\btv\b|television|smart-tv|led-tv|qled|oled|soundbar|speaker|headphone|earbud|headset|laptop|tablet|ipad|iphone|galaxy|smartphone|smart-watch|monitor|printer|camera|power-bank|refriger|fridge|freezer|washing-machine|washer|dryer|dishwasher|air-condition|split-ac|window-ac|btu|cooler|heater|fan-|vacuum|coffee-m|espresso|air-fryer|fryer|blender|mixer|microwave|oven|cooker|kettle|iron-|steam|juicer|toaster|grinder|food-processor|hair-dryer|shaver|trimmer|drill|purifier|playstation|xbox|nintendo|water-dispenser|hob|hood',re.I)
NO=re.compile(r'cover|case-|bag-|stand-|bracket|mount|cable|filter|spare|glove|tray|book|toy|rug|sheet|bottle|flask|thermos|tablecloth|mat-|lamp|curtain|cup-|mug|plate|bowl',re.I)
def mix(U): random.shuffle(U); return U
def browser(pw,pics=False):
    b=pw.chromium.launch(); pg=b.new_page(user_agent=HEADERS['User-Agent'],locale='en-US',viewport={'width':1280,'height':1600})
    if not pics: pg.route(re.compile(r'\.(png|jpe?g|webp|gif|woff2?)(\?|$)'),lambda r:r.abort())
    return b,pg
n_=lambda s: float(str(s).replace(',','')) if s else ''

# --- shops read page by page ---
def r_extra(n,u,t):
    r=row(n,u,t)
    if not r: return
    m=re.search(r'"purchasable":(\w+),"stock":\{"stockLevelStatus":\{"code":"(\w+)"[^}]*\},"stockLevel":(\d+)',t)
    r['stock']=('OutOfStock' if m[1]!='true' or m[2]=='outOfStock' else 'InStock') if m else 'Unknown'; r['stock2']='qty '+m[3] if m else ''
    w=re.search(r'"wasPrice":\{[^}]*?"value":([\d.]+)',t); r['old']=w[1] if w else ''
    g_=re.search(r'"productTags":(\[.*?\]),"preOrderTags"',t); L=[]
    if g_:
        try: L=[x.get('label') or '' for x in json.loads(g_[1])]
        except Exception: L=re.findall(r'"label":"([^"]+)"',g_[1])
    r['offer']=' | '.join(re.sub(r'\s*[€\u20c1]\s*',' SAR ',x).strip() for x in L if re.search(r'(?i)code|cash ?back|voucher',x)); return r
def extra():
    A=[]
    for x in locs('https://www.extra.com/en-sa/sitemap.xml'):
        if '/Product-' in x: A+=locs(x)
    A=[a for a in dict.fromkeys(A) if not re.search(r'/p/MP',a) and re.search(r'/p/(\w+)',a)]
    O=[r'mobiles-tablets/mobiles/smartphone',r'electronics/television',r'large-appliances-/(refrig|washing|air-cond|dish|dryer|freez|cook)',r'computer/laptops',r'mobiles-tablets/(tablets|wearable)/',r'large-appliances',r'electronic-games/(device|console|play)',r'mobiles-tablets/(mobiles|tablets|wearable)(?!.*(?:case|cover|protector|strap|band))',r'small-appliances/(food|home-env)',r'electronics/(home-ent|audio)|video',r'electronic-games']
    def rank(a):
        for i,p in enumerate(O):
            if re.search(p,a,re.I): return i
    B=sorted((rank(a),a) for a in A if rank(a) is not None); print('eXtra wanted',len(B)); return read('eXtra',[b[1] for b in B] if not LIMIT else mix([b[1] for b in B]))
def jarir():
    A=[]
    for x in locs('https://www.jarir.com/sa-en/sitemap_sa_en.xml'):
        if 'product' in x: A+=[html.unescape(u).replace(' ','') for u in locs(x)]; time.sleep(1.2)
    W=re.compile(r'smartphones?-|smart-phones?-|laptops?-|tablet-pc-|smart-tvs?-|-tvs?-|monitors?-|headphones?-|earphones?-|headsets?-|earbuds|smart-watch(?:es)?-|consoles?-|printers?-|cameras?-|speakers?-|soundbars?-|routers?-|projectors?-|air-condition|refriger|washing|vacuum|coffee-m|air-fry|microwave|desktop|all-in-one',re.I)
    N=re.compile(r'accessor|cases?-|cover|sleeve|bands?-|protect|strap|bags?-|cable|charger|ink|toner|cartridge|/[^/]*(?:97[89][0-9]{10})|renewed|gift|toy|book-|books-|ebook|stand|mount|skin',re.I)
    return read('Jarir',mix([u for u in dict.fromkeys(A) if W.search(u.rsplit('/',1)[-1]) and not N.search(u)]))
def r_almanea(n,u,t):
    r=row(n,u,t)
    if r:
        T_=t.replace('\\"','"'); L=dict.fromkeys(re.findall(r'"label_text":"([^"]*(?:Voucher|Cash ?Back|Code)[^"]*)"',T_,re.I)); r['offer']=' | '.join(L)
        d=re.search(r'"active_to":"(\d{4}-\d\d-\d\d)',T_) if L else None; r['offer_until']=d[1] if d else ''
    return r
def almanea():
    U=set()
    for x in locs('https://www.almanea.sa/index_sitemap.xml'):
        if re.search(r'-c-\d+-',x): U|={u for u in locs(x) if '/en/product/' in u}
    return read('Almanea',mix(sorted(U)))
def r_khun(n,u,t):
    for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S):
        try: o=json.loads(s,strict=False)
        except Exception: continue
        for p in (o.get('jsonld') or [] if isinstance(o,dict) else []):
            if p.get('@type')!='Product': continue
            f=(p.get('offers') or [{}]); f=f[0] if isinstance(f,list) and f else (f or {}); nm=p.get('name'); nm=nm[0] if isinstance(nm,list) and nm else nm
            m=re.search(r'original_price\\":([\d.]+)',t); im=p.get('image') or ['']; q=re.search(r'\\"qty\\":(\d+)',t)
            c=re.search(r'\\"coupon_title\\":\\"([^"\\]+)',t); k=re.search(r'\\"coupon_code\\":\\"([^"\\]+)',t); show='\\"show_promo_code\\":true' in t
            return dict(store=n,title=html.unescape(str(nm or '')),brand=(p.get('brand') or {}).get('name',''),sku=p.get('sku') or '',mpn=p.get('mpn') or '',gtin='',price=f.get('price') or '',old=m[1] if m else '',cur=f.get('priceCurrency') or '',stock=('InStock' if int(q[1])>0 else 'OutOfStock') if q else 'Unknown',stock2='',image=im[0] if isinstance(im,list) else im,url=u,offer=' '.join(x[1] for x in (c,k) if x) if show else '')
def khunaizan(): return read('Alkhunaizan',mix([u for u in locs('https://www.alkhunaizan.sa/sitemap_en.xml') if '-p-' in u]))
def tamkeen(): return read('Tamkeen',mix([u for u in locs('https://tamkeenstores.com.sa/sitemap-en/product-en.xml') if '/en/product/' in u]))
def saco(): return read('SACO',mix([u for u in locs('https://www.saco.sa/sitemap_en.xml') if '/en/product/' in u and KW.search(u) and not NO.search(u)]))
def r_alsaif(n,u,t):
    r=row(n,u,t); m=re.search(r'"offers":\{"@type":"Offer","price":"?([\d.]+)"?,"sale_price":"?([\d.]+)',t)
    if r and m and float(m[2])>0: r['price'],r['old']=m[2],m[1]
    elif r and not m: r['price']=''   # without the sale price we do not know the real price
    return r
def alsaif():
    P=[u for u in tree('https://alsaifgallery.com/media/sitemap/SA_en_index.xml') if '/p-' in u]; return read('Alsaif Gallery',mix([u for u in P if KW.search(u) and not NO.search(u)]))
def r_zamil(n,u,t):
    r=row(n,u,t); m=re.search(r'"model":"([^"]+)"',t)
    if r and m: r['mpn']=m[1].split(' - ')[0]; r['title']+=' '+r['mpn']
    return r
def zamil(): return read('Zamil AC',[u for u in locs('https://zamilac.com/sitemap-en.xml') if '/en/product/' in u])
def r_aw(n,u,q):
    h=re.search(r'<h1[^>]*>(.*?)</h1>',q,re.S); tt=re.sub('<[^>]+>','',h[1]).strip() if h else ''
    m=re.search(r'\\"mobilePrice\\":\{\\"amount\\":([\d.]+),\\"currency\\":\\"SAR\\".{0,120}?\\"original_amount\\":([\d.]+)?',q)
    if m and tt: return dict(store=n,title=html.unescape(tt),brand='',sku=u.rsplit('-',1)[-1],mpn='',gtin=(re.search(r'\\"(?:gtin|barcode|ean)\\":\\"(\d{8,14})',q) or ['',''])[1],price=m[1],old=m[2] or '',cur='SAR',stock='OutOfStock' if re.search(r'\\"(?:in_?stock|isInStock)\\":false',q) else 'InStock',stock2='',image=(re.search(r'<meta property="og:image" content="([^"]+)"',q) or ['',''])[1],url=u)
def abdulwahed():
    b='https://www.abdulwahed.com'; H=g(b+'/en'); K=sorted(set(re.findall(r'href="(/en/[^"#?]+)"',H.text if H is not None else ''))); seen={k for k in K if '/product/' in k}
    for c in [k for k in K if re.search(r'-c-\d+|/category|/c/',k)][:150]:
        r=g(b+c)
        if r is not None and r.status_code==200: seen|=set(re.findall(r'(/en/product/[a-z0-9%-]+-p-\d+)',r.text))
        time.sleep(GAP)
        if LIMIT and len(seen)>LIMIT: break
    return read('Abdul Wahed',mix([b+x for x in sorted(seen)]))
def shopi(n,base):
    R=[]
    for i in range(1,20):
        r=g(f'{base}/products.json?limit=250&page={i}'); p=r.json()['products'] if r is not None and r.status_code==200 else []
        if not p: break
        for q in p:
            for v in q['variants']: R.append(dict(store=n,title=q['title']+('' if v['title']=='Default Title' else ' '+v['title']),brand=q['vendor'],sku=v.get('sku') or '',mpn=(v.get('sku') or '') if n=='Sony World' else '',gtin=v.get('barcode') or '',price=v['price'],old=v.get('compare_at_price') or '',cur='SAR',stock='InStock' if v.get('available') else 'OutOfStock',stock2='',image=(q.get('images') or [{}])[0].get('src',''),url=f'{base}/products/'+q['handle']))
        time.sleep(1.5)
    print(n,'read',len(R)); return R
def redsea(): return shopi('Redsea','https://redsea.com/en')
def sony(): return shopi('Sony World','https://sonyworld.sa/en')
def apple():
    B='https://www.apple.com'; P=set(); R={}
    for h in ['/sa-en/shop/buy-iphone','/sa-en/shop/buy-ipad','/sa-en/shop/buy-mac','/sa-en/shop/buy-watch','/sa-en/shop/buy-airpods','/sa-en/airpods/','/sa-en/shop/buy-homepod']:
        r=g(B+h)
        if r is not None and r.status_code==200: P|=set(re.findall(r'/sa-en/shop/buy-(?:iphone|ipad|mac|watch|airpods|homepod)/[\w-]+',r.text))
        time.sleep(1.3)
    def grab(t,u):
        k=0; im=re.search(r'<meta property="og:image" content="([^"]+)"',t)
        for m in re.finditer(r'\{"sku":"([A-Z0-9]+)","partNumber":"([^"]+)","price":\{"fullPrice":([\d.]+)[^}]*\},"category":"([^"]*)","name":"((?:[^"\\]|\\.)*)"',t):
            nm=html.unescape(json.loads('"'+m[5]+'"')).replace('\xa0',' ').replace('\u2011','-')
            if m[2] not in R: k+=1; R[m[2]]=dict(store='Apple',title='Apple '+nm if not nm.startswith('Apple') else nm,brand='Apple',sku=m[1],mpn=m[2],gtin='',price=m[3],old='',cur='SAR',stock='InStock',stock2='',image=html.unescape(im[1]) if im else '',url=B+u)
        return k
    for p in sorted(x for x in P if 'carrier' not in x and 'accessor' not in x)[:LIMIT or None]:
        r=g(B+p); time.sleep(1.3)
        if r is None or r.status_code!=200: continue
        if not grab(r.text,p):
            for s in sorted(set(re.findall(re.escape(p)+r'/[\w.%-]+',r.text)))[:40]:
                q=g(B+s); time.sleep(1.3)
                if q is not None and q.status_code==200: grab(q.text,s)
    print('Apple read',len(R)); return list(R.values())

# --- shops that only show their prices in a browser ---
def samsung():
    a=r"match(/([\d,]+(?:\.\d+)?)\s*(?:JD|JOD)(?!\s*\/)/)"; b=r"match(/([\d,]+(?:\.\d+)?)\s*(?:JD|JOD)\s*Save/i)"; assert a in bots.SAMSUNG_JS and b in bots.SAMSUNG_JS
    bots.SAMSUNG_JS=bots.SAMSUNG_JS.replace(a,r"match(/(?:\u20c1|SAR)\s*([\d,]+(?:\.\d+)?)(?!\s*\/)/)").replace(b,r"match(/Regular Price:\s*(?:\u20c1|SAR)\s*([\d,]+(?:\.\d+)?)/i)")
    P=['smartphones','tablets','watches','audio-sound','tvs','audio-devices','refrigerators','washers-and-dryers','air-conditioners','vacuum-cleaners','monitors','microwave-ovens','dishwashers','cooking-appliances']
    R=bots.samsung({'name':'Samsung','base':'https://www.samsung.com/sa_en','pages':[f'/{p}/all-{p}/' for p in P][:1 if LIMIT else None]}); print('Samsung read',len(R))
    return [dict(store='Samsung',title=x['title']+' '+(x['variant'] or ''),brand='Samsung',sku=x['sku'],mpn=x['sku'],gtin='',price=x['price_jod'],old=x['old_price_jod'] or '',cur='SAR',stock='InStock' if x['in_stock'] else 'OutOfStock',stock2='',image=x['image'],url=x['url']) for x in R]
def zagzoog():
    from playwright.sync_api import sync_playwright
    C=[u for u in tree('https://zagzoog.com/sitemap.xml') if '/en/shop/?category_id' in u]; P={}; R=[]; bad=0
    with sync_playwright() as pw:
        b,pg=browser(pw,True)
        for u in C[:2 if LIMIT else None]:
            try: pg.goto(u,wait_until='domcontentloaded',timeout=60000); pg.wait_for_selector('a[href*="/product-page/"]',timeout=15000)
            except Exception as e: print('Zagzoog',u,type(e).__name__); continue
            for _ in range(14): pg.mouse.wheel(0,2500); pg.wait_for_timeout(450)
            for h,im in pg.evaluate('''()=>[...document.querySelectorAll('a[href*="/product-page/"]')].map(a=>[a.getAttribute('href'),(a.querySelector('img')||{}).src||''])'''): 
                s=h.rstrip('/').split('/')[-1]; P[s]=im if im and '/web/default/' not in im else P.get(s,'')
            time.sleep(1)
        b.close(); b,pg=browser(pw); print('Zagzoog seen',len(P),flush=True)
        for s,im in list(P.items())[:LIMIT or None]:
            u='https://zagzoog.com/en/product-page/'+s+'/'; x=''
            try:
                pg.goto(u,wait_until='domcontentloaded',timeout=60000); pg.wait_for_function("/(^|\\n)\\s*(add to cart|out of stock|notify me)\\s*(\\n|$)/i.test(document.body.innerText)",timeout=12000); pg.wait_for_timeout(700); x=pg.evaluate('document.body.innerText')
            except Exception: pass
            if len(R)+bad<2: print('ZAG RAW',s,repr(x[:1500]),flush=True)
            r=zag_row(s,im,u,x)
            if r: R.append(r)
            else: bad+=1
            pg.wait_for_timeout(500)
        b.close()
    print('Zagzoog read',len(R),'bad',bad); return R
def zag_row(s,im,u,x):
    st=re.search(r'(?im)^\s*(add to cart|out of stock|notify me)\s*$',x); L=[l.strip() for l in x.split('\n') if l.strip()]
    i=next((i for i,l in enumerate(L) if l.startswith('SKU:')),None)
    if not st or not i: return
    # under the SKU: "34% Off", the price, "Incl. VAT", the price before the discount, "Save", the difference
    a=[]
    for l in L[i+1:i+8]:
        if re.match(r'(?i)save',l): break
        if re.fullmatch(r'(?:SAR|\u20c1)?\s*[\d,]+(?:\.\d+)?\s*(?:SAR|\u20c1)?',l): a.append(n_(re.search(r'[\d,.]+',l)[0]))
    return dict(store='Zagzoog',title=L[i-1].rstrip('.')+' '+s,brand='',sku=s,mpn=s,gtin='',price=min(a[:2]) if a else '',old=max(a[:2]) if len(a)>1 and a[0]!=a[1] else '',cur='SAR',stock='InStock' if st[1].lower()=='add to cart' else 'OutOfStock',stock2='',image='' if '/web/default/' in im else im,url=u)
def infiniarc():
    from playwright.sync_api import sync_playwright
    R=read('Infiniarc',mix([u for u in locs('https://www.infiniarc.com/sitemap.xml') if '/ar/' not in u and '/shop/' in u and u.count('/')>4])); 
    # its page data always says "in stock"; the real answer is only on the visible page
    with sync_playwright() as pw:
        b,pg=browser(pw)
        for r in R:
            x=''
            try: pg.goto(r['url'],wait_until='domcontentloaded',timeout=60000); pg.wait_for_function("/(^|\\n)\\s*(out of stock|in stock)\\s*(\\n|$)/i.test(document.body.innerText)",timeout=9000); x=pg.evaluate('document.body.innerText')
            except Exception: pass
            m=re.search(r'(?im)^\s*(In Stock|Out of Stock)\s*$',x); r['stock']={'in stock':'InStock','out of stock':'OutOfStock'}.get(m[1].lower(),'Unknown') if m else 'Unknown'; pg.wait_for_timeout(500)
        b.close()
    return R
def bh():
    from playwright.sync_api import sync_playwright
    J='''()=>[...document.querySelectorAll('a[href*="/details/"]')].map(a=>({u:a.href,t:(a.querySelector('h4')||a).innerText.trim(),i:(a.querySelector('img')||{}).src||''}))'''; P={}; R=[]; bad=0
    with sync_playwright() as pw:
        b,pg=browser(pw,True)
        for c in ['1','2','3','4','5','6','189','190','118'][:1 if LIMIT else None]:
            for page in range(1,25):
                try: pg.goto(f'https://bhstore.com.sa/sa-en/browse/{c}'+(f'?page={page}' if page>1 else ''),wait_until='domcontentloaded',timeout=60000); pg.wait_for_selector('a[href*="/details/"]',timeout=15000)
                except Exception as e: print('BH',c,page,type(e).__name__); break
                last=-1
                for i in range(40):
                    pg.mouse.wheel(0,2500); pg.wait_for_timeout(500); k=pg.evaluate('document.querySelectorAll(\'a[href*="/details/"]\').length')
                    if k==last and i>5: break
                    last=k
                D=[d for d in pg.evaluate(J) if d['u'] not in P]; P.update({d['u']:d for d in D})
                if not D or LIMIT: break
        b.close(); print('BH seen',len(P),flush=True); b,pg=browser(pw)
        for u,d in list(P.items())[:LIMIT or None]:
            if time.time()-START>CAP: print('BH time up'); break
            x=''
            try: pg.goto(u,wait_until='domcontentloaded',timeout=45000); pg.wait_for_function("/Model Code|not found/i.test(document.body.innerText)",timeout=12000); pg.wait_for_timeout(300); x=pg.evaluate('document.body.innerText')
            except Exception: pass
            m=re.search(r'\n([^\n]+)\n([^\n]+)\nModel Code:\s*\n?([^\n|]+)',x); q=re.search(r'Model Code:.{0,120}?(?:Was:\s*([\d,.]+) SAR\s*)?([\d,.]+) SAR',x,re.S)
            if not q: bad+=1; continue
            md=m[3].strip() if m else ''; o=re.search(r'(?i)[^\n]{0,30}[\d,.]+ SAR (?:cash ?back|voucher)[^\n]{0,30}',x[:5000]); im='' if d['i'].startswith('data:') else d['i']
            R.append(dict(store='BH Store',title=d['t'].split('\n')[0]+(' '+md if md else ''),brand=m[1].strip() if m else '',sku=md,mpn=md,gtin='',price=n_(q[2].strip('.,')),old=n_((q[1] or '').strip('.,')),cur='SAR',stock='OutOfStock' if re.search(r'(?i)out of stock|sold out|notify me',x[:4000]) else 'InStock',stock2='',image=im,url=u,offer=o[0].strip() if o else '')); pg.wait_for_timeout(600)
        b.close()
    print('BH read',len(R),'bad',bad); return R
def r_hnak(n,u,t):
    T_=t.replace('\\"','"'); i=T_.find('"productData":{"redirect_code"')
    if i<0: return
    x=T_[i:i+90000]; f=lambda p:(re.search(p,x) or ['',''])[1]; c=lambda v:html.unescape(v).replace('\\\\u0026','&').replace('\\u0026','&')
    m=re.search(r'"regular_price":\{"currency":"SAR","value":([\d.]+)\},"final_price":\{"currency":"SAR","value":([\d.]+)',x)
    if not m: return
    md=f(r'"code":"[a-z_]*model_number"[^{}]*?"value":"([^"]+)"')
    return dict(store=n,title=c(f(r'"name":"((?:[^"\\]|\\.)*)"')),brand=c(f(r'"mpbrand":"([^"]*)"')),sku=f(r'"sku":"([^"]+)"'),mpn=md if re.search(r'\d',md) and re.search('[A-Z]',md) and ' ' not in md else '',gtin=f(r'"code":"barcode"[^{}]*?"value":"(\d{8,14})"'),price=m[2],old=m[1] if float(m[1])>float(m[2]) else '',cur='SAR',stock='InStock' if f(r'"stock_status":"(\w+)"')=='IN_STOCK' else 'OutOfStock',stock2='qty '+f(r'"product_saleable_qty":"?(\d+)'),image=f(r'"thumbnail":\{"label":"[^"]*","url":"([^"?]+)'),url=u)
def hnak():
    A=[]
    for i in ('','_1'): A+=locs(f'https://www.hnak.com/en-sa/media/sitemap/sitemap_extended_en_products{i}.xml'); time.sleep(1.5)
    K=re.compile(KW.pattern+'|redmi|xiaomi|honor|airfryer',re.I); N=re.compile(NO.pattern+'|case$|skechers|shirt|perfume|dress|sandal|shoe|protector|strap|sticker',re.I)
    return read('Hnak',mix([u for u in dict.fromkeys(A) if K.search(u) and not N.search(u)]))
ROW.update({'Hnak':r_hnak,'eXtra':r_extra,'Almanea':r_almanea,'Alkhunaizan':r_khun,'Alsaif Gallery':r_alsaif,'Zamil AC':r_zamil,'Abdul Wahed':r_aw})
SHOPS=dict(extra=extra,jarir=jarir,almanea=almanea,khunaizan=khunaizan,tamkeen=tamkeen,saco=saco,alsaif=alsaif,zamil=zamil,abdulwahed=abdulwahed,redsea=redsea,sony=sony,apple=apple,samsung=samsung,zagzoog=zagzoog,infiniarc=infiniarc,bh=bh,hnak=hnak)
if __name__=='__main__':
    s=sys.argv[1]; R=[]
    try: R=SHOPS[s]()
    except Exception as e: print('FAILED',repr(e)[:600])
    R=[r for r in R if r.get('price') and r.get('title')]; os.makedirs('out',exist_ok=True)
    with open(f'out/{s}.csv','w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,F,restval='',extrasaction='ignore'); w.writeheader(); w.writerows(R)
    from collections import Counter
    print(s,'saved',len(R),Counter(r['stock'] for r in R),'with offer',sum(bool(r.get('offer')) for r in R),Counter(r.get('offer') for r in R if r.get('offer')).most_common(5)); print(json.dumps(R[:2],ensure_ascii=False)[:900])
