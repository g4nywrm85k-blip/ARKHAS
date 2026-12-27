"""Habib for the Saudi draft: riyals, Saudi budgets, Saudi Arabic. Reads site/habib.js, gives the changed text."""
import re
def calls(s):
    """Every T(english, arabic): start and end of the arabic argument."""
    out=[]; i=0
    while True:
        m=re.compile(r'(?<![\w.$])T\(').search(s,i)
        if not m: return out
        p=m.end(); args=[]; st=p; d=0; ok=True
        while p<len(s):
            c=s[p]
            if c in '"\'`':
                p=skip(s,p); continue
            if c in '([{': d+=1
            elif c in ')]}':
                if d==0: args.append((st,p)); break
                d-=1
            elif c==',' and d==0: args.append((st,p)); st=p+1
            p+=1
        if len(args)==2: out.append(args[1])
        i=m.end()
def skip(s,p):
    q=s[p]; p+=1
    while s[p]!=q:
        if s[p]=='\\': p+=2; continue
        if q=='`' and s.startswith('${',p):
            d=1; p+=2
            while d:
                if s[p] in '"\'`': p=skip(s,p); continue
                d+= (s[p]=='{') - (s[p]=='}'); p+=1
            continue
        p+=1
    return p+1

def change(s,preview=False,live=False):
    def rep(a,b,n=1):
        nonlocal s
        assert s.count(a)>=1,('not found',a[:90]); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    # 1. the sentences
    W=[l.rstrip('\n').split(' => ') for l in open('habib_sa_words.txt',encoding='utf8') if l.strip()]
    for a,b in W: assert a.strip() in s,a
    for a,b in sorted(W,key=lambda x:-len(x[0].strip())): s=s.replace(a.strip(),b)
    # 2. riyals
    rep('T(" JOD",v>=3&&v<=10&&Number.isInteger(+v)?" دنانير":" دينار")','T(" SAR"," ريال")')
    rep('/in (?:dinar|jod','/(?:in|بال) ?(?:dinar|دينار|jod')
    rep('const num=v=>{v=+v;','const num=v=>{v=+v;if(v>=100&&Math.abs(v-Math.round(v))<.06)v=Math.round(v);')
    rep(':v.toFixed(2)}',':v.toLocaleString("en",{minimumFractionDigits:2,maximumFractionDigits:2})}')
    rep("His last price. Not Jordan's","His last price. Not Saudi Arabia's"); rep('like: iPhone 17 for 700. ','like: iPhone 17 for 3200. ')
    rep('All prices are in Jordanian dinars.','All prices are in Saudi riyals.')
    for a,b in [('stores in Jordan','stores in Saudi Arabia'),('from stores in Jordan','from stores in Saudi Arabia'),('comparison site for Jordan','comparison site for Saudi Arabia')]:
        if a in s: s=s.replace(a,b)
    rep('prices drop at the end of November and before Ramadan','prices drop in November (White Friday), before Ramadan and around National Day')
    rep('Prices usually drop at the end of November, before Ramadan and when a new model comes out.','Prices usually drop in November (White Friday), before Ramadan, around National Day and when a new model comes out.')
    rep('call 911.','call 997 or 911.')
    rep("I know a guy who knows a guy. I just know 58 stores.",'"+`I know a guy who knows a guy. I just know ${D.stores.length} stores.`+"')
    rep('"فيه واحد يعرف واحد. أنا أعرف ${D.stores.length} محل وبس."','`فيه واحد يعرف واحد. أنا أعرف ${D.stores.length} محل وبس.`')
    rep('Just checking store number 59…','Just checking one more store…')
    rep('Many have instalments with bank cards.','Many offer Tabby or Tamara instalments.')
    # 3. budgets: a riyal is about a fifth of a dinar
    rep('luggage:15};','luggage:15,cooler:20};for(const k in FLOOR)FLOOR[k]*=5;')
    rep('(FLOOR[k]||50)/55','(FLOOR[k]||250)/275'); rep('(FLOOR[k]||50)/50','(FLOOR[k]||250)/250'); rep('(FLOOR[k]||50)/45','(FLOOR[k]||250)/225')
    rep('p.p>=170','p.p>=850'); rep('Math.max(FLOOR[u.kind]||20,20)','Math.max(FLOOR[u.kind]||100,100)'); rep(r'if(/^\d{2,4}$/.test(l||"")',r'if(/^\d{2,5}$/.test(l||"")')
    rep('[1000,1500,2000,3000,5000]','[5000,8000,12000,20000,30000]'); rep('[30,50,100,200,300,500]','[100,200,500,1000,1500,3000]'); rep('[100,300,500,1000,2000]','[500,1500,3000,5000,10000]')
    rep('b>50000','b>300000'); rep('b>=500&&[T("Home appliances"','b>=3000&&[T("Home appliances"'); rep('Math.round((budget||total)+300)','Math.round((budget||total)+1800)'); rep('budget-total>=5?','budget-total>=25?',0)
    rep(r'match(/\d{2,4}/)',r'match(/\d{2,5}/)'); rep(r'u.s.match(/\s(\d{2,4})\s/)',r'u.s.match(/\s(\d{2,5})\s/)'); rep(r'ولو|لو)?\s*(\d{2,4})(?: (?:inch|انش))? $/',r'ولو|لو)?\s*(\d{2,5})(?: (?:inch|انش))? $/')
    rep(r'pro m§x\s+(\d{3,4})(?=\s)',r'pro m§x\s+(\d{3,5})(?=\s)')
    for a,b in [('65 inch TV under 500','65 inch TV under 2500'),('furnish a house for 2000','furnish a house for 10000'),('a gift for my wife, 150','a gift for my wife, 700'),('a gift for my mom, 100','a gift for my mom, 500')]: s=s.replace(a,b)
    # 4. words Saudis type, turned into words Habib already knows
    SA={"بدي":"ابي ابغى ابغا ابغي ودي نبي نبغى ابيه ابيها ابغاه ابغاها","بدك":"تبي تبغى","شو":"وش ايش وشو","مش":"مو مهوب","بديش":"مابي ماابي مابغى","منيح":"زين","منيحه":"زينه","موبايل":"جوال الجوال","موبايلات":"جوالات الجوالات","امي":"الوالده والده والدتي","ابوي":"الوالد والد والدي","زوجتي":"حرمتي حرمه المدام مدامتي","صاحبي":"خويي خوي","اعطيني":"عطني","ورجيني":"ورني وريني","بستاهل":"يستاهل تستاهل","بكفي":"يكفي تكفي","حدا":"احد","الدينار":"الريال الريالات","دينار":"ريال ريالا ريالات رس سعودي","dinar":"sar sr riyal riyals ryal ryals","حجم":"مقاس","زعلان":"طفشان","يعطيك العافيه":"يعطيكم","جامعه":"كليه","كثير":"مره","اي":"اية","اجهز":"ااثث اثث نأثث"}
    js='const SW={};for(const [k,v] of Object.entries('+__import__('json').dumps(SA,ensure_ascii=False)+'))for(const w of v.split(" "))SW[w]=k;\nconst saudi=t=>t.replace(/[؟?!،,؛;]+(?=\\s|$)/g," ").replace(/ر\\.\\s?س\\.?/g," ريال ").replace(/(\\d)(ريال|sar|sr)(?=\\s|$)/g,"$1 $2").replace(/(?:ما|لا) (?:ابي|ابغى|ابغا)(?=\\s)/g,"بديش").replace(/\\s(\\d{2})[ ,]?\\d00 ?(?:btu|وحده)(?=\\s)/g,(m,x)=>({11:" 1 طن",12:" 1 طن",17:" 1.5 طن",18:" 1.5 طن",22:" 2 طن",24:" 2 طن",30:" 2.5 طن",36:" 3 طن"})[x]||m).split(/(\\s+)/).map(w=>SW[w]||(m=>m&&SW[m[2]]&&m[2].length>3?(m[1]==="لل"?"ل":m[1])+SW[m[2]]:w)(w.match(/^(لل|وال|ال|[لبو])(.+)$/))).join("");\n'
    rep('const clean=text=>',js+'const clean=text=>'); rep('arabizi(nrm(text))','saudi(arabizi(nrm(text)))')
    rep('const WN=[','const WN=[["عشره الاف|عشر الاف",10000],["ثلاثه الاف|ثلاث الاف",3000],["اربعه الاف|اربع الاف",4000],["خمسه الاف|خمس الاف",5000],["سته الاف|ست الاف",6000],["سبعه الاف|سبع الاف",7000],["ثمانيه الاف|ثمان الاف",8000],["تسعه الاف|تسع الاف",9000],')
    rep('معي|معاي','ما يتعدى|ما تتعدى|لا يتجاوز|ما يزيد عن|في حدود|معي|معاي')
    # 5. air conditioners: Saudi shops write BTU, people say tons
    rep('let re="",litre=null;','const BTU={1:"11|12|13",1.5:"17|18|19",2:"21|22|23|24|25",2.5:"26|27|28|29|30|31",3:"32|33|34|35|36|37"};let re="",litre=null;')
    rep('=>du(x,"ton|طن|t\\\\b")+','=>du(x,"ton|طن|t\\\\b"+(BTU[+x]?`)|(?:^|\\\\D)(?:${BTU[+x]})[, ]{0,2}\\\\d{3}\\\\)?\\\\s*(?:btu`:""))+')
    rep('re:`(?:^|[^\\\\d.])${String(t||2).replace(".","\\\\.")}\\\\s*(?:ton|طن|t\\\\b)`','re:`(?:^|\\\\D)(?:${{1:"11|12|13",1.5:"17|18|19",2:"21|22|23|24|25",2.5:"26|27|28|29|30|31"}[t||2]})[, ]{0,2}\\\\d{3}\\\\)?\\\\s*btu`')
    rep('خذ <b>${t} طن</b>.','خذ <b>${t} طن</b> (حوالي ${t*12} ألف وحدة).'); rep('take <b>${t} ton</b>.','take <b>${t} ton</b> (about ${num(t*12000)} BTU).')
    rep('ac:/\\bton\\b|طن|btu|condition|مكيف/i','ac:/\\bton\\b|طن|btu|condition|مكيف|\\ba\\.?c\\b|split/i')
    rep('ac:["Air conditioner","مكيف"','cooler:["Air cooler","مكيف صحراوي","aircooler صحراوي"],ac:["Air conditioner","مكيف"')
    rep('const PH=[','const PH=[[/(?:مكيف|مبرد) صحراوي|desert (?:air )?coolers?|air coolers?|evaporative coolers?/g,"aircooler"],')
    rep('const PH=[','const PH=[[/(?:مكيف(?:ات)? )?(?:سبليت|اسبليت|جداري)|split (?:units?|acs?|air conditioners?)/g,"ac split"],[/(?:مكيف(?:ات)? )?(?:شباك|نافذه)(?= )|window (?:units?|acs?|air conditioners?)/g,"ac window"],[/قدر (?:ال)?(?:ضغط|رز|كهربا\\S*)(?: كهربا\\S*)?/g,"multicooker"],')
    rep('Object.assign(MUST,{printer:','Object.assign(JUNK,{mixer:/mud|mortar|cement|formula|concrete|audio|dj|paint|channel|faucet|tap|basin|shower|bowl only/i,heater:/sandwich|water|kettle|سخان|غلاي|fan heater part/i});Object.assign(MUST,{printer:')
    rep('  if(ram&&!re)re=ram;','  if(/washer|غسال/.test(s)&&/ (?:فل )?(?:اوتوماتيك|اتوماتيك|fully automatic|automatic) /.test(s)){s=s.replace(/ (?:فل )?(?:اوتوماتيك|اتوماتيك|fully automatic|automatic)(?= )/," ");if(!re)re="^(?!.*(?:twin|semi|حوض)).*"}\n  if(ram&&!re)re=ram;')
    rep('[/تقسيط|اقساط','[/كاش ?باك|cash ?back|قسيمه|قسائم|كوبون|coupon|voucher|(?:كود|رمز) خصم|promo code|discount code/,()=>{habib(T("When a store writes a cash back, a voucher or a discount code on the product, you see it under the store\'s name on the product page here. I don\'t take it off the price, because the terms are the store\'s.","إذا المحل كاتب كاش باك أو قسيمة أو كود خصم على المنتج، تلقاه تحت اسم المحل في صفحة المنتج هنا. ما نخصمه من السعر، لأن الشروط عند المحل."));menu()},1],\n[/تقسيط|اقساط')
    # 6. the contact form is not on the draft
    if not live:
        rep('Sure. Write your name and what you need in this form, and the team will reach out to you.','The contact form will be here when the Saudi site opens.')
        rep('أكيد. اكتب اسمك ووش تحتاج في النموذج، والفريق يتواصل معك.','نموذج التواصل بيكون هنا لما يفتح الموقع السعودي.')
        i=s.index('support.go=()=>{'); j=s.index('\n',i); s=s[:i]+'support.go=()=>menu();'+s[j:]
    # 7. what the shop offers on top of the price
    rep('const buy=a=>{for(const [o,p] of a){const d=add("",`<div class="of"><b><bdi>${esc(o[0])}</bdi></b>','const buy=a=>{for(const [o,p] of a){const d=add("",`<div class="of"><b><bdi>${esc(o[0])}</bdi>${o[5]&&window.OFFER?`<small style="display:block;color:#a83206">${esc(OFFER(o[5],AR))}</small>`:""}</b>')
    s=s.replace('"hb-try"','"hb-try-sa"').replace('"hb-hi"','"hb-hi-sa"')
    if preview:  # the preview page cannot load outside pictures
        m=re.search(r'const img=p=>\{.*?\};\n',s); assert m; s=s.replace(m[0],'const img=p=>window.IMG&&IMG[p.i]?`<img src="data:image/webp;base64,${IMG[p.i]}" alt="" loading="lazy">`:"";\n',1)
    left=[]
    for a,b in calls(s):
        for m in re.finditer(r'(?<![\u0621-\u064a])(?:هلأ|شو|إشي|مش|بدك|بده|هاي|هاد|هدول|منيح\w*|حدا|هون|لسا|ليش(?! )|احكي\w*|بقدر|بقارن|بقرأ|كفال\w*|موبايل\w*|دينار|دنانير|الأردن|بت\w{3,}|بي\w{4,}|هال\w+)(?![\u0621-\u064a])',s[a:b]): left.append((m[0],s[a:b][:70]))
    print('jordanian words left:',left[:20]); print('Jordan left:',[s[max(0,m.start()-50):m.start()+30] for m in re.finditer(r'Jordan|JOD|دينار أ',s)][:9])
    return s
if __name__=='__main__':
    t=change(open('site/habib.js',encoding='utf8').read()); open('/tmp/habib_sa.js','w',encoding='utf8').write(t)
