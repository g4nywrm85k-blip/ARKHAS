"""Saudi draft page: takes site/index.html and writes the Saudi version to the folder given. Not public."""
import re,sys,shutil,pathlib,json
LIVE='live' in sys.argv; sys.argv=[x for x in sys.argv if x!='live']  # live = the public page at habibideal.com/sa/
out=pathlib.Path(sys.argv[1]); s=open('site/index.html',encoding='utf8').read()
s=re.sub(r'<!--jo-country-->.*?<!--/jo-country-->\n?','',s,flags=re.S).replace('const AR={"Jordan":"الأردن",','const AR={')
def rep(a,b,n=1):
    global s
    assert a in s,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# 1. Saudi Arabic instead of the Jordanian wording (to be checked by a Saudi reader)
AR={
"Find the cheapest price in Jordan.":"اعرف أرخص سعر في السعودية.","Comparing Jordanian stores, updated every morning.":"نقارن أسعار المحلات السعودية، ونحدّثها كل صباح.",
"Best offers":"أفضل العروض","Weekly deals":"عروض الأسبوع","Contact us":"تواصل معنا","Price drops":"نزل سعرها","Stores":"المحلات","Price drops this week":"نزل سعرها هذا الأسبوع","Cheapest":"الأرخص","Visit store":"زيارة المحل","Write a review":"اكتب تقييم","No reviews yet. Bought from this store? Be the first.":"ما فيه تقييمات للحين. اشتريت من هذا المحل؟ كن أول واحد.","This store is not on the site today.":"هذا المحل غير موجود في الموقع اليوم.",
"We compare each store's price with its own price a week ago. No big drops right now, so check back tomorrow morning.":"نقارن سعر كل محل بسعره قبل أسبوع. ما فيه نزول كبير الحين، ارجع بكرة الصباح.",
"Where it is cheapest":"وين تلقاه أرخص","Most stores":"أكثر المحلات","Lowest price":"الأقل سعراً","Show more":"عرض المزيد","Filters":"تصفية",
"Stores we compare.":"المحلات اللي نقارنها.","Known Jordanian stores with their own websites. Check the warranty with the store before you buy.":"محلات معروفة في السعودية ولها مواقعها الخاصة. تأكد من الضمان مع المحل قبل ما تشتري.",
"Prices come from store websites and update every morning. Always check the final price at the store before you buy. We count visits, searches, questions to Habib and store clicks, and use Microsoft Clarity to see how pages are used (taps and scrolling), without cookies and never who you are.":"الأسعار من مواقع المحلات وشاملة الضريبة، وتتحدّث كل صباح. تأكد دايماً من السعر النهائي عند المحل قبل ما تشتري. نعدّ الزيارات وكلمات البحث والأسئلة لحبيب والضغطات على المحلات، ونستخدم Microsoft Clarity عشان نشوف كيف تُستخدم الصفحات (الضغط والتمرير)، بدون كوكيز وبدون ما نعرف مين أنت.",
"Phones":"جوالات","Laptops":"لابتوبات وكمبيوتر","TV & audio":"شاشات وصوتيات","Search phones, TVs, tools, toys…":"ابحث عن جوال، شاشة، مكيف…","Search products":"ابحث عن منتج",
"Best offers in Jordan today":"أفضل العروض في السعودية اليوم","In 2+ stores":"في أكثر من محل","Store":"المحل","Price from (JOD)":"السعر من (ريال)","Price to (JOD)":"السعر إلى (ريال)",
"No prices yet. Check back tomorrow morning.":"ما فيه أسعار الحين. ارجع بكرة الصباح.","No products match these filters. Clear one and try again.":"ما فيه منتجات بهذي التصفية. شيل وحدة وجرّب مرة ثانية.","Nothing found. Try another word, like \\\"iphone 16\\\" or \\\"washing machine\\\".":"ما لقينا شي. جرّب كلمة ثانية، مثل \\\"iphone 16\\\" أو \\\"غسالة\\\".","Prices could not load. Please try again in a minute.":"ما قدرنا نحمّل الأسعار. جرّب بعد دقيقة.",
"This product isn't in today's prices.":"هذا المنتج غير موجود في أسعار اليوم.","Out of stock everywhere right now":"غير متوفر الحين في أي محل","Loading store prices…":"جاري تحميل أسعار المحلات…","Go to store":"للمحل","No store details.":"ما فيه تفاصيل.",
"No in-stock price recorded yet. We check every morning.":"ما فيه سعر مسجل للحين. نفحص كل صباح.","Tracking started today":"بدأنا نتابع السعر اليوم","↓ Lowest price so far":"↓ أقل سعر حتى الآن",
"The cheapest in-stock price in Jordan. We check every morning, so this chart grows day by day.":"أرخص سعر متوفر في السعودية. نفحص كل صباح، والرسم يكبر يوم بعد يوم.","The cheapest in-stock price in Jordan, checked every morning.":"أرخص سعر متوفر في السعودية، نفحصه كل صباح.",
"Dishwashers":"غسالات صحون","Clothes dryers":"نشافات ملابس","Heaters":"دفايات","Water coolers":"برادات مي","Chargers":"شواحن","Rice & pressure cookers":"قدور كهربائية","Pots & pans":"قدور ومقالي"}
AR.update(json.loads('{"Open each store. Your cart there is already filled, and you pay the store directly.": "افتح كل محل. سلتك هناك جاهزة ومعبّاية، وتدفع للمحل مباشرة.", "Not in these stores, open them from the list below:": "مو موجودة في هذي المحلات، افتحها من القائمة تحت:", "Everything a new home needs, with the cheapest price in Jordan for one real model of each. Untick what you don\'t need and the total changes.": "كل شي يحتاجه البيت الجديد، مع أرخص سعر في السعودية لموديل حقيقي من كل نوع. شيل اللي ما تبيه، والمجموع يتغيّر.", "The total of the items you ticked, at the cheapest store for each. An item we started tracking later counts at its first price.": "مجموع الأغراض اللي اخترتها، من أرخص محل لكل غرض. الغرض اللي بدأنا نتابعه بعدين محسوب بأول سعر له.", "Shoppers compare prices here, then go to your website to buy. Being listed is free right now.": "الناس تقارن الأسعار هنا، وبعدها تروح لموقعك وتشتري. الإضافة مجانية حالياً.", "Send us your store with this form.": "أرسل لنا معلومات محلك في هذا النموذج.", "We check that it is a real store in Jordan with clear prices in JOD.": "نتأكد إنه محل حقيقي في السعودية وأسعاره واضحة بالريال.", "Your prices appear on the site and update every morning.": "أسعارك تظهر في الموقع وتتحدّث كل صباح.", "Fill in the form and we will reach out.": "عبّي النموذج ونتواصل معك."}'))
miss=[]
for k,v in AR.items():
    a='"'+k+'":"'
    if a not in s: miss.append(k); continue
    i=s.index(a)+len(a); j=re.compile(r'(?<!\\)"').search(s,i).start(); s=s[:i]+v+s[j:]
print('not found:',miss)
# 2. words
s=s.replace('LOC=RTL?"ar-JO-u-nu-latn"','LOC=RTL?"ar-SA-u-ca-gregory-nu-latn"').replace('" JOD"," د.أ"','" SAR"," ر.س"').replace('منقارن ${n} منتج من ${s0} متجر','نقارن ${n} منتج من ${s0} محل').replace('قارن الأسعار بالأردن','قارن الأسعار في السعودية')
s=s.replace('k===1?"متجر واحد":k===2?"متجرين":k<=10?`${k} متاجر`:`${k} متجر`','k===1?"محل واحد":k===2?"محلين":k<=10?`${k} محلات`:`${k} محل`')
i=s.index('const AR={'); body=s[:i]; js=s[i:]; k0=js.index('};\nconst RTL'); ar,js=js[:k0],js[k0:]
en=lambda x:x.replace('Jordanian stores','Saudi stores').replace('in Jordan','in Saudi Arabia').replace('(JOD)','(SAR)').replace(' JOD',' SAR').replace('Jordan ','Saudi ').replace('الأردن','السعودية')
keys=lambda x:re.sub(r'"((?:[^"\\]|\\.)*)":"',lambda m:'"'+en(m[1])+'":"',x)
s=en(body)+keys(ar)+en(js)
# 3. parts that are only for Jordan stay out of the draft
s=s.replace('const COUNTER="habibideal"','const COUNTER=""').replace('const SOON=[["Dumyah","https://www.dumyah.com/"]]','const SOON=[]')
s=re.sub(r'const AD=\[[^\]]*\]','const AD=[]',s)
assert 'if(D.wed&&D.wed[0]>9)' in s; s=s.replace('if(D.wed&&D.wed[0]>9)','if(0)').replace('if(h==="newlyweds")return wed();','')  # the wedding list is Jordan's
s=s.replace('<a href="#newlyweds" data-t>Newlyweds</a>','').replace('<a href="#weekly" data-t>Weekly deals</a>','')
if not LIVE: s=s.replace('<a href="#contact" data-t>Contact us</a>','')
s=re.sub(r'<section class="wk band" id="weekly">.*?</section>','',s,flags=re.S)
if not LIVE: s=re.sub(r'<section class="ct band" id="contact">.*?</section>','',s,flags=re.S)
s=re.sub(r'<a class="sellb"[^>]*>.*?</a>','',s); s=re.sub(r'<div class="wrap" style="margin-top:12px"><a href="#sell".*?</div>','',s,flags=re.S)
s=s.replace('svDraw();svHome();insDraw();','svDraw();svHome();')
rep('$("weekly").hidden=$("shops").hidden=!home','$("shops").hidden=!home')  # no weekly signup in the draft
s=re.sub(r'<link rel="canonical"[^>]*>|<meta name="google-site-verification"[^>]*>|<script type="application/ld\+json">.*?</script>|<link rel="manifest"[^>]*>|<meta property="og:[^>]*>|<meta name="claude:search"[^>]*>','',s,flags=re.S)
s=s.replace('</title>','</title><meta name="claude:search" content="Private draft of the Saudi version of a price comparison site: choose country and language, search products, browse sections and see each store price in riyals, cheapest first.">',1)
s=s.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">',1)
s=re.sub(r'<title>.*?</title>','<title>Habibi Deals KSA (draft)</title>',s,1); s=re.sub(r'<meta name="description"[^>]*>','',s,1)
# what the shop adds on top of its price, as written on its own page
a='esc(o[5].startsWith("Checked ")'; i=s.index('${o[5]?` · ${'+a); j=s.index('</small></div><em>${jd(o[1])}</em>',i); s=s[:i]+'${o[5]&&OFFER(o[5])?`<b class="ofr">${esc(OFFER(o[5]))}</b>`:""}'+s[j:]
s=s.replace('async function product(id){','window.OFFER=(x,ar=RTL)=>{const o=Object.fromEntries(String(x).split(";").map(y=>y.split(":"))),n=v=>(+v).toLocaleString("en"),p=[];if(o.cash)p.push(ar?`كاش باك ${n(o.cash)} ر.س`:`${n(o.cash)} SAR cash back`);if(o.voucher)p.push(ar?`قسيمة شرائية ${n(o.voucher)} ر.س`:`${n(o.voucher)} SAR shopping voucher`);if(o.code)p.push(ar?`كود خصم: ${o.code}`:`Discount code: ${o.code}`);if(o.until&&p.length){const d=new Date(o.until+"T12:00:00");p.push((ar?"حتى ":"until ")+d.toLocaleDateString(ar?"ar-SA-u-ca-gregory-nu-latn":"en-GB",{day:"numeric",month:"long"}))}return p.join(" · ")};\nasync function product(id){',1)
s=s.replace('$("offers").innerHTML=O.map(','$("offers").innerHTML=(O.some(o=>o[5]&&OFFER(o[5]))?`<p class="ofn">${T("Cash back, vouchers and codes are shown as the store writes them. They are not taken off the price. Check the terms at the store.","الكاش باك والقسائم والأكواد معروضة مثل ما يكتبها المحل، وما خصمناها من السعر. تأكد من الشروط عند المحل.")}</p>`:"")+O.map(',1)
s=s.replace('</head>','<style>.ofr{display:block;width:fit-content;margin-top:5px;background:var(--y);border:2px solid var(--k);border-radius:9px;padding:2px 9px;font-size:13.5px;font-weight:700;color:#141109}.ofn{margin:0 0 10px;font-size:14px;color:#6b6350}</style></head>',1)
s=s.replace('hd-lang','hd-lang-sa'); s=re.sub(r'T\("JOD or less","[^"]*"\)','T("SAR or less","ريال أو أقل")',s)
# 4. country first, then language
s=s.replace('<h2 id="lph">','<h2><span lang="ar" dir="rtl">وين تتسوّق؟</span><span lang="en" dir="ltr">Where do you shop?</span></h2><p class="ctry"><b aria-current="true">🇸🇦 السعودية</b><a href="https://habibideal.com/">🇯🇴 الأردن</a></p><h2 id="lph">',1)
s=s.replace('</head>','<style>.ctry{display:flex;gap:10px;justify-content:center;margin:12px 0 22px}.ctry>*{flex:1;min-height:56px;display:grid;place-items:center;border-radius:14px;border:3px solid var(--k);font-weight:800;font-size:18px;text-decoration:none;background:#fff;color:#141109}.ctry b{background:var(--y)}.draft{background:#ff5a1f;color:#141109;text-align:center;font-weight:800;padding:8px 12px;font-size:15px}</style></head>',1)
s=s.replace('<header class="top">','<div class="draft">Saudi draft, not public · 🇸🇦 نسخة تجريبية</div><header class="top">',1)
for a,b in [('المتاجر','المحلات'),('متاجر','محلات'),('المتجر','المحل'),('متجر','محل'),('منقارن','نقارن'),('عم نعرض','نعرض'),('لتلاقي','عشان تلقى'),('هون','هنا'),('هلأ','الحين'),('بهالمحل','في هذا المحل'),('هالمحل','هذا المحل'),('بدك','تبي'),('بكرا الصبح','بكرة الصباح')]: s=s.replace(a,b)
for l in open('site_sa_words.txt',encoding='utf8'):
    x,y=l.rstrip('\n').split(' => ')
    if x.strip() not in s: print('site word not found:',x)
    s=s.replace(x.strip(),y.strip())
s=s.replace('microwave:"Microwaves"','cooler:"Air coolers",microwave:"Microwaves"',1).replace('"Air purifiers":"','"Air coolers":"مكيفات صحراوية","Air purifiers":"',1)
left=sorted(set(re.findall(r'.{25}(?:Jordan|JOD|أردن|دينار).{15}',s))); print('left',len(left),left[:12])
s=s.replace('(د.أ)','(ريال)')  # price filter label
out.mkdir(parents=True,exist_ok=True); (out/'index.html').write_text(s,encoding='utf8')
if LIVE:
    s=s.replace('<div class="draft">Saudi draft, not public · 🇸🇦 نسخة تجريبية</div>','').replace('<meta name="robots" content="noindex,nofollow">','')
    s=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="claude:search" content="Price comparison website for Saudi Arabia, in Arabic and English. Shoppers search a product, browse sections and see each store price in riyals, cheapest first.">',s,count=1)
    s=re.sub(r'<title>.*?</title>','<title>حبيبي ديلز السعودية Habibi Deals | مقارنة أسعار المحلات في السعودية</title><meta name="description" content="قارن أسعار الجوالات والشاشات والمكيفات والأجهزة المنزلية والعدد والألعاب بين محلات السعودية، واعرف أرخص سعر. Compare prices in Saudi Arabia, free, in Arabic and English."><meta property="og:type" content="website"><meta property="og:site_name" content="Habibi Deals"><meta property="og:title" content="حبيبي ديلز السعودية | Habibi Deals KSA"><meta property="og:description" content="اعرف أرخص سعر في السعودية. Find the cheapest price in Saudi Arabia."><meta property="og:image" content="https://habibideal.com/logo.png">',s,count=1)
    s=s.replace('const COUNTER=""','const COUNTER="habibideal-sa"')  # Saudi has its own counter, apart from Jordan's
    # Saudi visits are counted apart: every path starts with /sa (events with sa/). Fails the build if main's code moves
    s,k=re.subn(r'(const hit=\([^)]*\)=>\{)',r'\1path=event?"sa/"+path:"/sa"+path;',s,count=1); assert k==1,'visit counter not found'
    s=s.replace('href="https://habibideal.com/">🇯🇴 الأردن','href="/" onclick="try{localStorage.setItem(\'hd-country\',\'jo\')}catch(e){}">🇯🇴 الأردن')
    s=s.replace('<form id="sf"','<button type="button" class="cty" aria-label="Change country" onclick="document.getElementById(\'lp\').hidden=false">🇸🇦 <span data-t>Saudi Arabia</span> <i aria-hidden="true">▾</i></button>\n<form id="sf"',1).replace('const AR={','const AR={"Saudi Arabia":"السعودية",',1); assert 'class="cty"' in s
    s=s.replace('<b aria-current="true">🇸🇦 السعودية</b>','<b aria-current="true" role="button" tabindex="0" onclick="if(window.LANG)document.getElementById(\'lp\').hidden=true">🇸🇦 السعودية</b>').replace('.ctry b{background:var(--y)}','.ctry b{background:var(--y);cursor:pointer}.cty{flex:none;background:var(--y);color:var(--k);border:0;border-radius:99px;padding:7px 14px;font-weight:800;font-size:15px;white-space:nowrap;cursor:pointer;min-height:40px}.cty i{font-style:normal;font-size:12px}@media(max-width:760px){header.top .wrap{gap:7px;padding-left:12px;padding-right:12px}header.top .logo{font-size:19px;gap:6px}header.top .lang{min-width:42px;padding:0 8px}.cty{padding:0 8px;min-width:40px;font-size:17px}.cty span,.cty i{display:none}}',1)
    s=s.replace('<script>','<script>try{localStorage.setItem("hd-country","sa")}catch(e){}</script>\n<script>',1)
    (out/'index.html').write_text(s,encoding='utf8')
# how often prices are really read: the very large shops are read a third a day
FRESH=[("Prices come from store websites and update every morning.","Prices come from store websites and are updated daily. Some very large stores are read in parts, so a price can be up to 3 days old."),
 ("الأسعار من مواقع المحلات وشاملة الضريبة، وتتحدّث كل صباح.","الأسعار من مواقع المحلات ونحدّثها يومياً. بعض المحلات الكبيرة جداً نقرأها على دفعات، فممكن يكون السعر قديم لين 3 أيام."),
 ("updated every morning.","updated daily."),("ونحدّثها كل صباح","ونحدّثها يومياً"),("update every morning","are updated daily"),("تتحدّث كل صباح","تتحدّث يومياً"),
 ("check back tomorrow morning","check back tomorrow"),("Check back tomorrow morning","Check back tomorrow"),("ارجع بكرة الصباح","ارجع بكرة"),
 ("We check every morning","We check daily"),("نفحص كل صباح","نفحص يومياً"),("checked every morning","checked daily"),("نفحصه كل صباح","نفحصه يومياً")]
HFRESH=[("and I read all of them every morning.","and I check their prices daily, the very large ones in parts."),("وأقرأهم كلهم كل يوم الصباح.","وأحدّث أسعارهم كل يوم، والكبيرة جداً على دفعات."),
 ("stores in Saudi Arabia every morning.","stores in Saudi Arabia, every day."),("كل يوم الصباح","كل يوم"),("once a day, in the morning","once a day"),("مرة في اليوم، الصباح","مرة في اليوم"),("each morning","every day")]
if LIVE:
    s=(out/'index.html').read_text(encoding='utf8')
    for x,y in FRESH:
        assert x in s,x; s=s.replace(x,y)
    (out/'index.html').write_text(s,encoding='utf8')
import habib_sa
h=habib_sa.change(open('site/habib.js',encoding='utf8').read(),len(sys.argv)>2,LIVE); h=h.replace('fetch("/"+u','fetch("/sa/"+u').replace('e:"true"','e:"true"') if LIVE else h; h=h.replace('p:path,t:title','p:"sa/"+path,t:title') if LIVE else h; assert not LIVE or '/sa/"+u' in h; 
if LIVE:
    x='habibideal.goatcounter.com'; assert x in h,'Habib visit counter not found'; h=h.replace(x,'habibideal-sa.goatcounter.com')
    for x,y in HFRESH:
        assert x in h,x; h=h.replace(x,y)
(out/'habib.js').write_text(h,encoding='utf8')
for f in ('logo.svg','logo.png','app-180.png'): shutil.copy('site/'+f,out/f)
if (out/'d').exists(): shutil.rmtree(out/'d')
data={str(f.relative_to('site')):f.read_text(encoding='utf8') for f in pathlib.Path('site/d').rglob('*.json')}
if len(sys.argv)>2:
    # preview: everything in a few files, because it cannot hold 1,300 small ones or load outside pictures
    ST=json.load(open(sys.argv[2])); L=json.load(open('data/list.json'))['items']; T={p['i'] for p in json.load(open('site/d/top.json'))['items']}; Q=[p for p in L if p['g'] in ST and (p['i'] in T or p['k']>1)]; img={p['i']:ST[p['g']] for p in Q}; print('pictures',len(img)); (out/'img.json').write_text(json.dumps(img))
    core={k:data.pop(k) for k in ('d/top.json',)}; (out/'top.json').write_text(core['d/top.json'],encoding='utf8'); data.pop('d/newlyweds.json',None)
    # everything else in packed files, each read when it is needed (d/p by its first letter, the search words in 64 packs)
    import gzip,base64,collections
    def pk(k):
        n=k[2:-5]
        return 'p-'+n[2] if n.startswith('p/') else 'w-%d'%(sum(map(ord,n))%8) if n.startswith('w/') else 'f-all' if n.startswith('f-') else 's-all' if n.startswith('s/') else re.sub('[^a-z0-9-]','-',n)
    G=collections.defaultdict(dict)
    for k,v in data.items(): G[pk(k)][k]=json.loads(v)
    (out/'z').mkdir(exist_ok=True); [f.unlink() for f in (out/'z').glob('*')]
    for n,v in G.items(): (out/'z'/(n+'.json')).write_text(json.dumps(base64.b64encode(gzip.compress(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode(),9)).decode()))
    print('packs',len(G)); [(out/x).unlink() for x in ('all.json',) if (out/x).exists()]
    a='<script>\n{\nconst AR='; assert a in s
    s=s.replace(a,"""<script>
{const F=window.fetch.bind(window),T0=F("top.json").then(r=>r.json()),P=F("img.json").then(r=>r.json()),Z={};
const pk=k=>{const n=k.slice(2,-5);return n.startsWith("p/")?"p-"+n[2]:n.startsWith("w/")?"w-"+[...n].reduce((a,c)=>a+c.codePointAt(0),0)%8:n.startsWith("f-")?"f-all":n.startsWith("s/")?"s-all":n.replace(/[^a-z0-9-]/g,"-")};
const get=n=>Z[n]=Z[n]||F("z/"+n+".json").then(r=>r.ok?r.json():null).then(b=>b?new Response(new Blob([Uint8Array.from(atob(b),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("gzip"))).json():{}).catch(e=>{delete Z[n];throw e});
window.fetch=(u,o)=>{const k=decodeURIComponent(String(u).split("?")[0]).replace(/^\\//,"");if(k==="d/top.json")return T0.then(t=>({ok:true,status:200,json:()=>Promise.resolve(t)}));return k.startsWith("d/")?get(pk(k)).then(a=>({ok:k in a,status:k in a?200:404,json:()=>Promise.resolve(structuredClone(a[k]))})):F(u,o)};
window.IMGP=P.then(p=>window.IMG=p)}
</script>
<script>
{
const AR=""",1)
    m=re.search(r'const pic=\(p,big\)=>\{.*?\};\n',s); assert m
    s=s.replace(m[0],'const pic=p=>{const u=window.IMG&&IMG[p.i],f=ICON[p.c]||ICON.Other;return u?`<img src="data:image/webp;base64,${u}" alt="" class="ok" loading="lazy" decoding="async">`:f};\n',1).replace('fetch("d/top.json",{cache:"no-cache"}).then(r=>r.json())','IMGP.then(()=>fetch("d/top.json")).then(r=>r.json())',1)
    assert 'IMG[p.i]' in s and 'IMGP.then(()=>' in s
    (out/'index.html').write_text(s,encoding='utf8')
else: shutil.copytree('site/d',out/'d')
print(sum(f.stat().st_size for f in out.rglob('*') if f.is_file())//1024,'KB',sum(1 for f in out.rglob('*') if f.is_file()),'files')
