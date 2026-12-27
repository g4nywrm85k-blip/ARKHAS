"""Saudi test prices -> the file the site engine reads. python3 conv_sa.py out.csv in1.csv in2.csv ..."""
import csv,re,sys,json,os
from run import FIELDS
RATE=5.29; DAY=os.environ.get('DAY') or __import__('datetime').date.today().isoformat(); seen=set(); n=0
# real stock seen on the page for shops whose page data always says 'in stock'
STK={u:st for u,st,_ in json.load(open('../sa/stock2.json'))} if os.path.exists('../sa/stock2.json') else {}
def cat(t,u):
    # a section hint where the title alone is not clear ("Split AC", "Xiaomi 17T")
    if re.search(r'/(?:smartphone|television|laptops)/',u): return {'smartphone':'Mobile Phones','television':'Televisions','laptops':'Laptops'}[re.search(r'/(smartphone|television|laptops)/',u)[1]]
    if re.search(r'(?i)deflector|bracket|cover|remote|copper|pipe|cleaner|cooler|heater|vacuum',t): return ''
    if re.search(r'(?i)\bbtu\b|\b(?:split|window|cassette|duct|floor.?standing|concealed)[ -]*(?:inverter )?a\.?c\b',t): return 'Air Conditioners'
    if re.search(r'(?i)^(?:xiaomi|redmi|poco|itel|tecno|infinix|zte|oppo|vivo|realme|honor|huawei|nothing|motorola|nokia)\b',t) and re.search(r'(?i)\b\d{2,4} ?(?:gb|tb)\b|\d\+\d{2,3}\b',t) and not re.search(r'(?i)\bpad\b|tablet|tab\b|watch|band|laptop|book|buds|tv\b',t): return 'Mobile Phones'
    return ''
from match import codes
def more(r):
    """The shop's own section, for the shops read in full (tools, toys, baby, kitchen...)."""
    if r.get('cat'): return re.sub(r'(?i)default category,?|[^,]*(?:deal|sale|focus|collection|ksa|uae|offer|yalla|brand)[^,]*,?','',r['cat']).strip(', ')[-120:]
    m=re.search(r'extra\.com/en-sa/(.+?)/[^/]+/p/',r['url']) if r.get('read_on') and not r.get('shop') else None
    return m[1].replace('/',' > ').replace('-',' ') if m else ''
WORDY=re.compile(r'^\d+(?:PLACE|SERIES|INCH|STAGE|PIECE|SPEED|LITER|LITRE|LITRES|BLACK|WHITE|WATT|BLU|PRO)|(?:PRO|PLUS|MAX|BLACK|WHITE|SILVER|INCH|SERIES)$|^(?:SPARK|HOT|NOTE|GALAXY|IPHONE|LG|HP|SAMSUNG|TCL)\d')
# makers' model numbers that shops write in their own field; used to find the number in another shop's page address or picture name
KNOWN={}
# clothes, shoes and beds are not on the site
WEAR=re.compile(r"(?i)\b(?:t-?shirts?|shirts?|shorts|trousers|pants|joggers|leggings?|tights|bottoms|tank tops?|crop tops?|polo|hoodie|sweatshirt|jersey|fleece|jackets?|gilet|vest|coat|poncho|briefs|boxers?(?! ?ing)|bras?\b|underwear|socks?|shoes?|trainers|sneakers?|flip-?flops|sandals?|boots?(?! ?(?:bag|dryer|jack))|swimsuits?|bikinis?|jammers?|briefs|burkini|wetsuits?|rash ?guards?|neck warmer|headband|beanie|caps?(?= -|$)|gloves(?=.*(?:running|hiking|ski|cycling))|dress|skirt|skort|abaya|hijab|pyjamas?|dressing gown|one-piece|leotard|base layer|skechers)\b")
BED=re.compile(r"(?i)\b(?:iron|metal|wooden|steel)(?: frame)? (?:bunk )?bed\b|\bbed frame|\bbunk bed|\bmattress(?! (?:cleaner|vacuum|pump))|\bsofas?\b|\bwardrobe\b")
# things with no place on the site, and spare parts nobody else sells
PETS=re.compile(r'(?i)\b(?:cat|dog|pet|kitten|puppy|aquarium|bird|hamster)s? (?:food|litter|collar|leash|bed|bowl|toy|treats?|cage|carrier|shampoo|tree|scratch\w*)\b|للقطط|للكلاب|أحواض السمك|حوض سمك|رمل قطط')
MAKEUP=re.compile(r'(?i)\b(?:brow|eyebrow|lip|eyeliner) (?:pencil|liner|pen)\b|\beyeliner\b|\bhair removal (?:cream|wax|sugar)|إزالة الشعر|تنظيف الوجه|أظافر|رموش|حواجب')
SPARE=re.compile(r'(?i)\b(?:gasket|thermocouple|evaporator|condenser fan|thermostat|solenoid|relay|contactor|capacitor|o-?ring|bearing|bushing|seal kit|burner valve|gas valve|valve kit|heating element|element|circuit board|pcb|control board|motor|timer|knob|spring|hinge|switch|sensor|probe|igniter|pilot|fuse|compressor|spare|replacement|repair kit|screw|washer|shaft|gear|impeller|nozzle|belt)\b')
CARPART=re.compile(r'مساعد|سست|بوشات|بوش |أذرعة|أذرع تحكم|شيال|صدام|دعامية|دفرنس|دفنس|ونش|سنوركل|تعليق|مقصات|سلندر|رديتر|(?i:shock absorber|suspension|leaf spring|coil spring|bull ?bar|control arm)')
# Cat Shoo, Aleef Secret: pets have no section. GCC Gamers ships from the UAE, VAT and customs come on top of its price
# services, service cards, giveaways, tobacco and gel-blaster guns: not products for this site
BAD=re.compile(r'(?i)^(?:split |window )?(?:ac|refrigerator|freezer|washer|washing machine|dishwasher|oven|tv) (?:repair|cleaning)\b|\bac pro clean\b|freon recharge|protection certificate|vip service card|\bcare\+|\bAI PRO\b.*(?:month|worth)|google ai pro|perplexity|\(not for sale\)|\biqos\b|tobacco heater|\bvapes?\b|e-?cigarette|gel (?:ball )?blaster|\bcondoms?\b|خدمة تركيب|^صيانة|^تنظيف مكيف')
def drop(r,t):
    s=r['store']
    return bool(BAD.search(t)) or s in ('Cat Shoo','Aleef Secret','GCC Gamers') or bool(PETS.search(t)) or '/pet-supplies/' in r['url'] or s in('Home Utensils','Nahdi','Miniso') and bool(MAKEUP.search(t)) or s=='Ekuep' and bool(SPARE.search(t)) and not re.search(r'(?i)grinder|coffee|kitchen timer|digital timer|oven|fryer|refrigerator|mixer|blender',t) or s=='Alrimaya' and bool(CARPART.search(t))
def learn(paths):
    for p in paths:
        for r in csv.DictReader(open(p,encoding='utf8')):
            m=re.sub(r'[^A-Z0-9]','',re.split(r'[./( ]',(r['mpn'] or (r['sku'] if r['store'] in('Redsea','Samsung') else '')).upper().strip())[0])
            if len(m)>=7 and len(re.findall(r'\d',m))>=2 and re.search('[A-Z]',m) and not WORDY.search(m) and codes(m): KNOWN.setdefault(m,set()).add(r['store'])
def offer(r):
    """What the shop's page itself adds to the price: 'code:extra10;cash:1000;voucher:2700;until:2026-12-27'."""
    x=r.get('offer') or ''; o=[]
    k=re.search(r'(?i)code\s+([A-Za-z0-9]{3,15})\b',x)
    if k: o.append('code:'+k[1])
    b=re.search(r'(?i)cash ?back[^\d|]{0,8}([\d,.]+)|([\d,.]+) SAR cash ?back',x); v=re.search(r'(?i)voucher[^\d|]{0,8}([\d,.]+)',x)
    if (b or v) and r['store']=='Almanea': o.append('voucher:%d'%num((v or b)[1]))   # in Arabic the shop calls both of them a shopping voucher
    elif b: o.append('cash:%d'%num(b[1] or b[2]))
    elif v: o.append('voucher:%d'%num(v[1]))
    if o and r.get('offer_until'): o.append('until:'+r['offer_until'])
    return ';'.join(o)
def hidden(r):
    p=[x for x in r['url'].split('?')[0].split('/') if x]; T=re.sub(r'%\w\w','-',' '.join(p[-2:])+' '+r['image'].split('?')[0].rsplit('/',1)[-1]).upper(); k=re.findall(r'[A-Z0-9]+',T); best=''
    for n in (1,2,3,4):
        for i in range(len(k)-n+1):
            x=''.join(k[i:i+n])
            if len(x)>len(best) and KNOWN.get(x,set())-{r['store']}: best=x
    return best
gone={}
num=lambda x: float(re.sub(r'[^\d.]','',str(x)) or 0)
# a barcode that one shop puts on several different products is wrong for all but one of them: not used
import collections; GT=collections.defaultdict(set)
for p in sys.argv[2:]:
    for r in csv.DictReader(open(p,encoding='utf8')):
        if r.get('gtin'): GT[(r['store'],r['gtin'])].add(re.sub(r'(?i)[- _/]*(?:bk|blk|black|wh|wt|white|gy|gry|grey|gray|bl|blue|rd|red|gd|gold|pk|gn|sl)$','',(r['mpn'] or r['sku'] or '').strip()).upper())
SHARED={k for k,v in GT.items() if len(v)>1}; print('barcodes used twice in one shop',len(SHARED))
learn(sys.argv[2:]); found=0; sets=0
with open(sys.argv[1],'w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,FIELDS); w.writeheader()
    for p in sys.argv[2:]:
        for r in csv.DictReader(open(p,encoding='utf8')):
            a=num(r['price']); o=num(r['old'])
            # Al Assly's page data gives prices without VAT; its own page shows them with 15% added, in whole riyals
            if r['store']=='Al Assly': a,o=float(int(a*1.15+.5)),float(int(o*1.15+.5))
            if not a or r["store"]=="LG" or (r["url"],r["mpn"] if r["store"]=="Apple" else "") in seen or (r["store"]=="Alsaif Gallery" and "d6" in p) or r.get("offer_until") and r["offer_until"]<DAY and False: continue
            seen.add((r['url'],r['mpn'] if r['store']=='Apple' else '')) if r['store']!='Redsea' else None
            t=re.sub(r'(?i)\s*-\s*Jarir Bookstore( KSA)?$','',r['title']).strip().replace(' | ',' '); m=(r['mpn'] or (r['sku'] if r['store'] in('Redsea','Samsung') else '')).strip()
            if r['store']=='Jarir' and not (re.search(r'\d ?(GB|TB)\b',t) and not re.search('laptop|drive|ssd',t,re.I)) and m and m.lower() not in t.lower() and re.search('[A-Za-z]',m) and re.search(r'\d',m) and len(m)>5: t+=' '+m
            t=re.sub(r'(?i)[ ,&-]*(?:and |is )?(?:microwave|dishwasher|freezer|oven|fridge)(?:[ ,&/-]*(?:and )?(?:microwave|dishwasher|freezer|oven|fridge))*[ -](?:safe|proof|friendly|resistant)\b(?! glove)',' ',t).strip(' ,-'); t=re.sub(r'\s+',' ',t); t=re.sub(r'(?i)\(total (?=[\d.]+ ?(?:c\.?f|cu))','(',t)
            if drop(r,t): gone[r['store']]=gone.get(r['store'],0)+1; continue
            if WEAR.search(t) and (r['store']=='Decathlon' or not re.search(r'(?i)toy|doll|lego|barbie',t)) or BED.search(t): continue
            # two products sold as one set: no other shop has the same set, and its model numbers would confuse the rest
            if r['store']=='Alsaif Gallery' and any(sum(len(x)>16 and w in x for x in re.split(r' [-+] ',t))>1 for w in ('Philips','فيليبس','Braun','براون','Kenwood','كينوود','Tornado','تورنيدو','Tefal','تيفال','Black','Kion','كيون','Kumtel','كومتيل','Edison','اديسون','Rebune','ريبون')): sets+=1; continue
            if not codes(t) and not codes(m):
                h=hidden(r)
                if h: m=h; t+=' '+h; found+=1
            if r['store']=='Alsaif Gallery' and not r['gtin']: r['gtin']=(re.search(r'-(\d{12,14})\.html',r['url']) or ['',''])[1]
            ok=('InStock' in r['stock'] or 'Limited' in r['stock']) and not re.search('out',r['stock2'],re.I)
            if r['store'] in ('Zagzoog','Infiniarc') and STK and not r.get('shop'): ok=STK.get(r['url'],'') in ('add to cart','in stock')
            if r['store']=='eXtra' and not r['stock2'].startswith('qty'): continue  # old reading without real stock
            w.writerow(dict(store=r['store'],title=t,variant='',sku=m,price_jod=a/RATE,old_price_jod=o/RATE if o>a else '',in_stock=ok,url=r['url'],image=r['image'],category='IKEA: '+t if r['store']=='IKEA' else cat(t,r['url']) or more(r),note=offer(r),scraped_at=r.get('read_on') or DAY,vendor=r['brand'],gtin='' if (r['store'],r['gtin']) in SHARED else r['gtin'])); n+=1
print(n,'model number found in the address or picture:',found,'sets left out',sets)

print('left out',sorted(gone.items(),key=lambda x:-x[1]))
