from lib_sa import *
A=[]
for i in ('','_1'): A+=locs(f'https://www.hnak.com/en-sa/media/sitemap/sitemap_extended_en_products{i}.xml'); time.sleep(1)
KW=re.compile(r'\btv\b|television|smart-tv|led-tv|qled|oled|soundbar|speaker|headphone|earbud|headset|laptop|tablet|ipad|iphone|galaxy|redmi|xiaomi|honor|smartphone|smart-watch|monitor|printer|camera|power-bank|refriger|fridge|freezer|washing-machine|washer|dryer|dishwasher|air-condition|split-ac|window-ac|btu|cooler|heater|fan-|vacuum|coffee-m|espresso|air-?fryer|fryer|blender|mixer|microwave|oven|cooker|kettle|iron-|steam|juicer|toaster|grinder|food-processor|hair-dryer|shaver|trimmer|drill|purifier|playstation|xbox|nintendo|water-dispenser|hob|hood',re.I)
NO=re.compile(r'cover|case-|case$|bag-|stand-|bracket|mount|cable|filter|spare|glove|tray|book|toy|rug|sheet|bottle|flask|thermos|tablecloth|mat-|lamp|curtain|cup-|mug|plate|bowl|skechers|shirt|perfume|dress|sandal|shoe|protector|strap|sticker',re.I)
E=[u for u in dict.fromkeys(A) if KW.search(u) and not NO.search(u)]; print(len(A),len(E)); random.shuffle(E)
for u in [x for x in E if re.search('samsung|lg-|hisense|apple|haier|philips',x)][:4]:
    t=g(u).text; i=t.find('product_desc_title'); print('##',u); print(t[max(0,i-900):i+2600].replace('\\"','"')); 
    for k in ('stock_status','"brand','manufacturer','model','salable','only_x_left','barcode','ean'): print(k,[t[m.start()-20:m.start()+90].replace('\\"','"') for m in list(re.finditer(k,t))[:3]])
    time.sleep(1.5)
