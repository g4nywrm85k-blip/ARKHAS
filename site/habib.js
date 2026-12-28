/* Habib, the shopping helper that sits at the side of every page.
   He works with the prices already on this site: no outside service, no cookies, nothing about the visitor leaves the page.
   One file for the main page and for the /ar/ and /en/ pages. */
(()=>{
if(window.__habib)return;window.__habib=1;
const LIVE=true;  // false = only people who opened the site once with ?habib see him
try{if(/[?&]habib\b/.test(location.search))localStorage.setItem("hb-try","1");if(!LIVE&&!localStorage.getItem("hb-try"))return}catch(e){if(!LIVE)return}
const LS=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}};
const SS=(k,v)=>{try{if(v===undefined)return sessionStorage.getItem(k);sessionStorage.setItem(k,v)}catch(e){return null}};
const MAIN=!!document.getElementById("vHome");
const RTL=MAIN?window.LANG==="ar":document.documentElement.lang==="ar";
let AR=RTL;  // the language of the answer: the page's, or the one the visitor writes in
const T=(en,ar)=>AR?ar:en;
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num=v=>{v=+v;return Number.isInteger(v)?v.toLocaleString("en"):v.toFixed(2)};
const jd=v=>num(v)+T(" JOD",v>=3&&v<=10&&Number.isInteger(+v)?" دنانير":" دينار");
const safe=u=>/^https:\/\//.test(u||"")?u:"";
const out=u=>{u=safe(u);if(!u)return "";try{const x=new URL(u);x.searchParams.set("utm_source","habibideal");x.searchParams.set("utm_medium","price_comparison");return x.href}catch(e){return u}};
const hit=(path,title)=>{if(!/habibideal\.com$/.test(location.hostname))return;
  const u="https://habibideal.goatcounter.com/count?"+new URLSearchParams({p:path,t:title||"",e:"true",s:screen.width,rnd:Math.random().toString(36).slice(2)});
  if(!(navigator.sendBeacon&&navigator.sendBeacon(u)))new Image().src=u};
const stores=k=>T(`${k} store${k>1?"s":""}`,k===1?"محل واحد":k===2?"محلين":k<=10?`${k} محلات`:`${k} محل`);

/* ---------- the data ---------- */
let D=null;const cache={};
const get=u=>cache[u]||(cache[u]=fetch("/"+u+(D?"?"+D.updated:"")).then(r=>{if(!r.ok)throw 0;return r.json()}).catch(()=>{delete cache[u];return null}));
const load=async()=>D||(D=await get("d/top.json"));
const nrm=x=>String(x).toLowerCase().replace(/[أإآ]/g,"ا").replace(/ة/g,"ه").replace(/ى/g,"ي").replace(/[\u064b-\u0652ـ]/g,"").replace(/[٠-٩]/g,d=>"٠١٢٣٤٥٦٧٨٩".indexOf(d));
const prep=p=>{if(!p._h){p._h=nrm(p.n+" "+p.b+" "+(p.m||""));p._c=p._h.replace(/[\s-]+/g,"")}return p};
const section=async s=>(await get(`d/c-${s}.json`)||[]).map(prep);
const full=async id=>(await get(`d/p/${id.slice(0,2)}.json`)||{})[id];

// kinds of product he can talk about: key -> [English, Arabic, words people type]
const K={tv:["TV","شاشة","شاشه شاشات تلفزيون تلفاز tv tvs television televisions"],phone:["Phone","موبايل","موبايل موبايلات تلفون هاتف خلوي phone phones mobile smartphone"],laptop:["Laptop","لابتوب","لابتوب لابتوبات laptop laptops notebook"],
fridge:["Fridge","ثلاجة","ثلاجه ثلاجات براد فريزر fridge fridges refrigerator freezer"],washer:["Washing machine","غسالة","غساله غسالات washer washing"],ac:["Air conditioner","مكيف","مكيف مكيفات ac conditioner"],
airfryer:["Air fryer","قلاية هوائية","قلايه airfryer fryer"],earbuds:["Earbuds","سماعات أذن","ايربودز بودز earbuds airpods buds"],headphones:["Headphones","سماعات رأس","سماعه سماعات headphone headphones headset"],tablet:["Tablet","تابلت","تابلت ايباد tablet ipad"],watch:["Smart watch","ساعة ذكية","ساعه ساعات watch smartwatch"],
vacuum:["Vacuum","مكنسة","مكنسه مكانس vacuum hoover"],robotvac:["Robot vacuum","مكنسة روبوت","روبوت robot"],coffee:["Coffee machine","ماكينة قهوة","قهوه coffee espresso"],dishwasher:["Dishwasher","جلاية","جلايه جلايات dishwasher"],dryer:["Clothes dryer","نشافة","نشافه dryer"],microwave:["Microwave","مايكرويف","مايكرويف ميكروويف ميكرويف مايكروويف microwave"],cooker:["Gas cooker","فرن غاز","غاز cooker"],oven:["Oven","فرن","فرن افران oven"],
console:["Game console","بلايستيشن وأجهزة ألعاب","بلايستيشن بليستيشن اكسبوكس console playstation xbox nintendo"],monitor:["Computer screen","شاشة كمبيوتر","monitor monitors"],camera:["Camera","كاميرا","كاميرا كاميرات camera cameras"],seccam:["Security camera","كاميرا مراقبة","مراقبه cctv"],soundbar:["Soundbar","ساوند بار","ساوندبار soundbar"],speaker:["Speaker","سماعة بلوتوث","سبيكر speaker speakers"],powerstation:["Power station","محطة طاقة","محطه طاقه powerstation ecoflow"],powerbank:["Power bank","باور بانك","باوربانك powerbank"],printer:["Printer","طابعة","طابعه printer"],blender:["Blender","خلاط","خلاط blender"],heater:["Heater","صوبة","صوبه صوبات دفايه heater"],water:["Water cooler","كولر ماء","كولر cooler"],drill:["Drill","دريل","درل دريل drill"],stroller:["Stroller","عرباية أطفال","عربايه عربيه stroller"],lego:["LEGO","ليغو","ليغو ليجو lego"],
iron:["Iron","مكوى","مكوى مكوي مكوايه مكواه iron"],kettle:["Kettle","غلاية","غلايه كيتل kettle"],hairdryer:["Hair dryer","سشوار","سشوار استشوار hairdryer"],shaver:["Shaver","ماكينة حلاقة","حلاقه shaver trimmer razor"],mixer:["Mixer","عجانة","عجانه mixer"],multicooker:["Electric pot","طنجرة كهربائية","طنجره multicooker"],
toycar:["Toy car","سيارة لعبة","toycar"],doll:["Doll","لعبة عروسة","باربي doll barbie"],fan:["Fan","مروحة","مروحه مراوح fan"],projector:["Projector","بروجكتر","بروجكتر بروجكتور projector"],keyboard:["Keyboard","كيبورد","كيبورد keyboard"],mouse:["Mouse","ماوس","ماوس mouse"],actioncam:["Action camera","كاميرا أكشن","gopro actioncam جوبرو"],instantcam:["Instant camera","كاميرا فورية","instax polaroid instantcam"],toaster:["Toaster","محمصة","محمصه toaster"],juicer:["Juicer","عصارة","عصاره juicer"],luggage:["Luggage","شنطة سفر","luggage suitcase"],backpack:["Backpack","شنطة ظهر","backpack"],air:["Air purifier","منقي هواء","purifier"],hood:["Hood","شفاط","شفاط hood"],hob:["Hob","مسطح غاز","مسطح hob"],treadmill:["Treadmill","تردميل","تردميل treadmill"],carseat:["Car seat","كرسي سيارة للأطفال","carseat"],geyser:["Water heater","سخان مياه","سخان سخانات كيزر قيزر جيزر geyser geysers boiler"],heatpump:["Heat pump","مضخة حرارية","heatpump"],mic:["Microphone","مايك","مايك مايكروفون mic microphone"],charger:["Charger","شاحن","شاحن شواحن charger chargers"],case:["Phone case","كفر","كفر كفرات case cases cover"],foodproc:["Food processor","محضّرة طعام","محضره processor chopper مفرمه"],network:["Router","راوتر","راوتر router wifi mesh"],controller:["Controller","يد تحكم","controller dualsense gamepad"],smartlock:["Smart lock","قفل ذكي","قفل smartlock"],doorbell:["Doorbell","جرس باب","جرس doorbell"],grill:["Grill","شواية","شوايه منقل grill bbq"],generator:["Generator","مولد","مولد generator"],pressurewasher:["Pressure washer","مضخة غسيل","pressurewasher karcher"],bike:["Bike","بسكليت","بسكليت دراجه bike bicycle"],tripod:["Tripod","ترايبود","ترايبود tripod gimbal"],ladder:["Ladder","سلم","سلم ladder"]};
const FIRST=["tv","phone","laptop","washer","fridge","ac","airfryer","earbuds","headphones"];
const kn=k=>K[k]?T(K[k][0],K[k][1]):k;
const KW={};for(const k in K){KW[k]=k;for(const w of K[k][2].split(" "))KW[w]=k}
delete KW.air;
const BR={};for(const [k,v] of Object.entries({"ايفون":"iphone","سامسونج سامسونغ":"samsung","جالاكسي جلاكسي جالكسي قالاكسي قالكسي غالاكسي":"galaxy","شاومي":"xiaomi","ريدمي":"redmi","هواوي":"huawei","هونر اونر":"honor","ابل":"apple","سوني":"sony","دايسون":"dyson","انكر":"anker","بوش":"bosch","بيكو":"beko","هايسنس":"hisense","شارب":"sharp","لينوفو":"lenovo","اسوس":"asus","ديل":"dell","نينجا":"ninja","فيليبس":"philips","ال جي":"lg","ماك ماكبوك":"macbook","برو":"pro","ماكس":"max","بلس":"plus","الترا":"ultra","ميني":"mini","جري":"gree","ميديا":"midea","كاريير":"carrier","توشيبا":"toshiba","باناسونيك":"panasonic","هيتاشي":"hitachi","هاير":"haier","كاندي":"candy","ويرلبول":"whirlpool","جورينيه":"gorenje","زيرو":"zero","ماكيتا":"makita","ديلونجي ديلونغي":"delonghi","تيفال":"tefal","براون":"braun","كينوود":"kenwood","كونتي":"conti","سونا":"sona","نسبريسو":"nespresso","مولينكس":"moulinex","دايو":"daewoo","لوجيتك":"logitech","كانون":"canon","نيكون":"nikon","بوز":"bose","ايسر":"acer","سكايورث":"skyworth","اوبو":"oppo","ريلمي":"realme","انفينكس انفينيكس":"infinix","تكنو":"tecno","بوكو":"poco","بيكسل":"pixel","نوت":"note","فولد":"fold","فليب":"flip","سمارت":"smart","نانو":"nano","اوليد":"oled","ماجيك":"magic","جيبسون":"gibson","اكسبوكس":"xbox","نينتندو":"nintendo","ايربودز":"airpods","بلايستيشن بليستيشن":"playstation","ايباد":"ipad"}))for(const w of k.split(" "))BR[w]=v;
const STOP=new Set("طيب اوكي ok okay so حسنا يلا بكم وبكم منها منهم وصوته صوته هادي هاديه quiet silent خربت خربان خربانه انكسرت broke broken وحده تكون ما خفيف خفيفه light lightweight للسفر السفر travel جيم للجيم الجيم gym رياضه للرياضه بتوقع توقع الاذن اذن screen picture صوره الصوره know heard بتعرف سمعت احكيلي tell عن مقارنه كبيره للعيله للرسم رسم drawing and or then also plus both وكمان رايك رايكم opinion think about has had baby babies للاطفال اطفال للاولاد بيبي ملابس ram رام ال اقي الاقي بلاقي بلوتوث للرحلات رحلات للصيفيه للشتويه مستعجل مستعجله بسرعه urgent dinar dinars el il al son daughter wife husband mom dad mother father sister brother kid kids ابني بنتي ولدي زوجتي مرتي زوجي جوزي اختي اخوي bigger smaller larger اكبر اصغر them him her he she his وال ال لحد عشان علشان مشان راح رح اشوف اعرف كلهم اكيد فقط hates loves for because so very please want wanna gonna عندي لقيت شفت عرضلي عرضولي عرضوا نازل حاسس بفكر حابب حابه بحاجه مش مزبوط كاش tell about looking search searching find buying best a my wants think thinking which's بدي بدنا اريد عايز ابغى احسن افضل ارخص عرض سعر كم لقيلي لاقي لاقيلي جبلي من في على عن مع او شو وين انا ممكن هل يا حبيب لو سمحت حجم انش بوصه دينار jod jd inch انش بوصه المتوفر حلو حلوه منيح منيحه كويس قوي جديد جديده بسعر سعرها سعره ارخصها ممتاز عنجد بس هو هي هاي هاد هذا هذه اي كمان برضو الي اللي لو بحب محتاج لازمني لازم عندكم عندك في فيه موجود متوفر اسعار شوف شوفلي ورجيني ورجني اعطيني عطيني احكيلي قديش قديه بقديش كيف ليش لاني نوع انواع تكون يكون مناسب مناسبه yes no can could would should you me we us our do does is are it its that this these those which what whats where how much many of on in at to by with from have has there any good great nice quality new some one get give tell suggest recommend recommendation options option please thanks hi hello hey habib jordan amman store stores shop today now cheaper better other others another more else next expensive cheap less higher premium buy ones them only just really very big small under pls plz university school college student students study studying work office home house family kitchen room bedroom living best-value value money price prices cost costs deal deals sale offer offers bro man dude اشتري اشتريلي اشتريها نشتري تشتري شراء جامعه الجامعه للجامعه مدرسه للمدرسه للدراسه دراسه للشغل شغل للبيت للعيله عيله للغرفه غرفه للمطبخ للصالون صالون لغرفه نوم النوم طالب لطالب اغلى غالي غاليه احلى افخم اعلى غيره غيرهم غيرها ثاني ثانيه كمان اكثر اقل زياده كبير كبيره صغير صغيره وسط متوسط جدا كثير كتير شوي معقول معقوله الها اله لها له لاختي لاخوي لامي لابوي رخيص رخيصه ياريت بالله والله يعني انا احنا عم بدور دور ادور دورلي حدا واحد وحده the a an i im want need best cheapest cheap deal price for of find me show under below about around good please buy to looking new".split(" "));

// two words that mean one thing
const PH=[[/(phones?|mobiles?|smartphones?)( under \d+| cheap)? (?:for|with|that has)(?: an?| the)?(?: good| great| best| nice)? (?:camera|photos?|pictures?)(?=\s)/g,"phone$2 photography"],[/((?:ال)?(?:موبايل|تلفون|هاتف|جوال))((?: \S+)?)(?: مع| فيه| ب| اله)? (?:ب)?(?:ال)?كاميرا(?=\s)/g,"$1$2 تصوير"],[/سماعات? (?:لل|ل ?ال)?(?:جيم|رياضه|ركض)|(?:gym|running|workout) (?:headphones?|earphones?|buds)/g,"earbuds"],[/غسالتي/g,"غساله"],[/ثلاجتي|برادي/g,"ثلاجه"],[/شاشتي|تلفزيوني/g,"شاشه"],[/موبايلي|تلفوني|جوالي/g,"موبايل"],[/لابتوبي/g,"لابتوب"],[/مكيفي/g,"مكيف"],[/جلايتي/g,"جلايه"],[/(?:ما|مش|لا) (?:تكون |يكون |بدي )?(?:غاليه?|اياها غاليه)|not (?:too |very |so )?expensive/g," ارخص "],[/washing machines?/g,"washer"],[/air ?fryers?|قلايه هوائيه/g,"airfryer"],[/robot(?:ic)? vacuums?(?: cleaners?)?|مكنسه روبوت|روبوت مكنسه|roomba/g,"robotvac"],[/vacuum cleaners?|مكنسه كهربائيه/g,"vacuum"],[/gas (?:cooker|oven|stove|range)s?|\bstoves?\b|طباخ غاز|فرن غاز|غاز طباخ/g,"cooker"],[/power ?banks?|باور بانك/g,"powerbank"],[/smart ?watch(?:es)?|ساعه ذكيه|ساعات ذكيه/g,"watch"],[/hair ?dryers?/g,"hairdryer"],
[/air ?condition(?:er|ers|ing)?|\ba\.?c\.?s?\b/g,"ac"],[/sound ?bars?|ساوند بار/g,"soundbar"],[/water (?:cooler|dispenser)s?|كولر (?:مي|ماء|مويه)/g,"water"],[/coffee (?:machine|maker)s?|espresso machines?|ماكينه قهوه|مكنه قهوه/g,"coffee"],[/smart ?tvs?|شاشه تلفزيون|شاشه سمارت|televisions?/g,"tv"],[/(?:security|surveillance|cctv) cameras?|كاميرات? مراقبه/g,"seccam"],[/computer (?:screen|monitor)s?|gaming monitors?|شاشه كمبيوتر/g,"monitor"],[/clothes dryers?/g,"dryer"],[/ear ?(?:buds?|phones?)|سماعات? (?:اذن|بلوتوث)/g,"earbuds"],
[/(?:rice|pressure) cookers?|طنجره (?:ضغط|كهربائيه)/g,"multicooker"],[/(?:electric )?(?:razors?|beard trimmers?)|ماكينه حلاقه/g,"shaver"],[/mobile phones?|smart ?phones?|cell ?phones?/g,"phone"],[/instant cameras?/g,"instantcam"],[/action cameras?/g,"actioncam"],[/car ?seats?|كرسي سياره|كراسي سياره/g,"carseat"],[/اتش بي/g,"hp"],[/جي بي ال/g,"jbl"],[/ام اس اي/g,"msi"],[/شنطه سفر|شنط سفر/g,"luggage"],[/كيتشن ?ماشين|kitchen ?machine|stand mixer/g,"mixer"],[/heat ?pumps?(?! ?dry)|مضخه حراريه|مضخات حراريه|هيت بمب/g,"heatpump"],[/(?:electric )?water heaters?|سخان (?:مي|ماء|مويه|مياه|كهربا|كهرباء)/g,"geyser"],[/pressure washers?/g,"pressurewasher"],[/smart locks?|قفل ذكي/g,"smartlock"],[/food processors?|محضره طعام/g,"foodproc"],[/split units?(?: acs?)?|split acs?|(?:وحده |مكيف )?سبليت|كندشن/g," ac "],[/fridges?|refrigerators?/g,"fridge"],[/no[ -]?frost|نو ?فروست/g,"nofrost"],[/ (?:for|with|on) (?:my |the |a )?(?:ps5|playstation ?\d?|xbox|gaming)(?=\s)/g," gaming"],[/ two (?=[a-z])/g," 2 "],[/ three (?=[a-z])/g," 3 "],[/ (?:a )?couple of (?=[a-z])/g," 2 "],[/سماعه بلوتوث|سماعات بلوتوث|bluetooth speakers?/g,"speaker"],[/غساله صحون|جلايه صحون/g,"dishwasher"],[/سماعه اذن/g,"earbuds"],[/شاشتين/g,"2 tv"],[/مكيفين/g,"2 ac"],[/موبايلين|تلفونين/g,"2 phone"],[/لابتوبين/g,"2 laptop"],[/play ?station|(?:ال)?بلاي ?ستيشن|(?:ال)?بلي ?ستيشن/g,"playstation"],[/\bps ?([45])\b/g,"playstation $1"],[/ال جي|إل جي/g,"lg"],[/تي سي ال/g,"tcl"],[/سمارت باي/g,"smartbuy"],[/ليدرز/g,"leaders"],[/دميه|دميا/g,"dumyah"]];
const WN=[["ثلاثميه|تلتميه|ثلاثمئه|تلاتميه",300],["اربعميه|اربعمئه",400],["خمسميه|خمسمئه|خمسميت",500],["ستميه|ستمئه",600],["سبعميه|سبعمئه",700],["ثمنميه|تمنميه|ثمانمئه|تمانميه",800],["تسعميه|تسعمئه",900],["ميتين|مئتين|ميتان",200],["ميه|مئه|ميت",100],["الفين",2000],["الف",1000]];
const AZ={};for(const [k,v] of Object.entries({"بدي":"bade baddi badde bidi biddi bidde badi bdi bede bddi","شو":"shu sho shoo chou","كم":"kam adesh 2adesh addesh qadesh gadesh adeish 2adeish","سعر":"si3er se3er si3r se3r s3r s3er sa3er","ارخص":"arkhas ar5as arkhass arxas","احسن":"a7san ahsan a7sen","تحت":"ta7t taht ta7et","فوق":"foo2 fo2 foug","هديه":"hdia hdiye hadiye hadiyeh hadia hdeye hadeye hadieh hdiyye","امي":"mama ummi emmi immi","ابوي":"baba abooy abouy abui","زوجتي":"marti marati zawjti zawjati","زوجي":"zoji jozi zawji","خطيبتي":"khatibti 5atibti","اختي":"ukhti o5ti okhti u5ti","اخوي":"akhooy akhoy a5ooy a5oy","صاحبي":"sa7bi sahbi sadiqi","tv":"shasha shashe sheshe shashat telvizyon telefizyon","phone":"mobail mobayl talifon telefon jawwal khalawi 5alawi","washer":"ghassale ghassaleh ghasale ghasaleh ghasala ghassala 8assale 8asale ghsaleh","fridge":"tallaje tallajeh thallaje thallajeh talaje talajeh talaja barrad","ac":"mukayyef mukayef mkayef mkayyef mokayef mokayyef mokayaf mkayyif","airfryer":"2alaye 2allaye alaye allaye 2alayeh qallaye","vacuum":"mukanse mukanseh miknase mknaseh muknse","laptop":"labtob labtop","earbuds":"samma3at sama3at","microwave":"maykrowave mikrowave","cooker":"ghaz","اجهز":"ajahez ajahhez jahhez jahez ajhaz tajheez tajhiz","افرش":"afresh afrosh afrush","بيت":"beit bait bayt beet baytee beity","مطبخ":"matbakh matba5","2000":"alfain alfen alfeen","1000":"alf","100":"miyye miyeh miye miyyeh","500":"5omsmiyye khamsmiyye khomsmiyeh 5amsmeyeh","قارن":"qaren garen 2aren karen karin 2arin","ولا":"wala walla willa","مرحبا":"marhaba mar7aba merhaba","كيفك":"kifak keefak kefak kifik keefik kefik","غير":"gheir ghair 8er","بدون":"bidoon bdoon bdon bidun","دينار":"dinar dinars dananeer lera lira","منيح":"mni7 mnih mneeh mnee7 kwayes kwayyes kuwayes","شكرا":"shukran shokran yeslamo yislamo","معي":"ma3i ma3ay ma3y","عندي":"3andi 3endi 3indi","غساله":"ghassaleh2","ل":"la lal lel","ب":"b bi bel bil","و":"w wa ou","بديش":"bdish biddish badish baddish","مش":"mish mesh","انت":"inta enta","مين":"meen","احكي":"a7ki ahki ehki i7ki","مع":"ma3 maa3","حدا":"7ada hada 7adan","موظف":"mowazaf mwazaf muwazaf mowazzaf","مشكله":"mushkile moshkile mushkele moshkele meshkle mishkle","اي":"ay ayy","شي":"ishi eshi shi","اسعار":"as3ar as3aar asaar","ال":"el il al","عروض":"3orood 3orod 3rood oroud"}))for(const w of v.split(" "))AZ[w]=k;
const SOFT=new Set("la lal b bi w wa karen walla ay mama baba dinar dinars shi ou lira alf adesh kam barrad labtop labtob bel jahez el il al".split(" "));  // also English, or a name
const arabizi=t=>{const w=t.split(/(\s+)/),k=x=>x.replace(/[^a-z0-9]/g,"");return w.some(x=>AZ[k(x)]&&!SOFT.has(k(x)))?w.map(x=>AZ[k(x)]||x).join("").replace(/(\s)([لب]) (?=\S)/g,"$1$2 "):t};
const clean=text=>{let s=" "+arabizi(nrm(text)).replace(/(\d)[,،](?=\d{3})/g,"$1").replace(/(\d+)\s*["”″]/g,"$1 inch ").replace(/[؟?!،,;:()“”"']+/g," ").replace(/\.(?=\s|$)/g," ")+" ";
  s=s.replace(/(\d+(?:\.\d+)?)\s*k(?=\s)/g,(_, n)=>(n==4||n==8)&&/tv|شاش|تلفز|inch|انش|screen|monitor|camera|كاميرا|video/.test(s)?n+"k":n*1000).replace(/(\d+)\s*(?:الاف|الف)(?=\s)/g,(_, n)=>n*1000);
  for(const [w,n] of WN)s=s.replace(new RegExp("(\\s(?:و|ب|ل)?)(?:"+w+")(?=\\s)","g"),(_, a)=>a+(/[وبل]$/.test(a)?" ":"")+n);
  s=s.replace(/(\d000)\s+و\s*(\d{2,3})(?=\s)/g,(_, a,b)=>+a+ +b);
  for(const [a,b] of PH)s=s.replace(a,b);return s.replace(/\s+/g," ")};
const UNIT="(?!\\d|\\s*(?:inch|in\\s|انش|بوصه|gb|g\\s|tb|جيجا|جيغا|غيغا|تيرا|متر|m\\s|m2|meters?|metres?|people|persons?|kids|شخص|اشخاص|افراد|نفر|kg|كيلو|tons?\\s|طن|hz|w\\s|watts?|واط|months?|years?|سنه|سنين|شهر))";
const LOW=/(?:^|\s)(?:ال)?(?:ارخص|اوفر|cheap|cheapest|lowest|budget friendly)(?=\s|$)/;
const BRANDS=new Set("samsung lg sony tcl hisense sharp toshiba panasonic philips bosch beko siemens whirlpool midea haier candy hoover gorenje gree carrier hitachi aux york fujitsu frigidaire atlas trisa comfee ramco electrolux smeg ariston indesit ignis national conti newton sona tefal braun kenwood delonghi moulinex dyson bissell karcher xiaomi redmi poco honor huawei apple iphone google pixel oneplus oppo realme infinix tecno nokia motorola lenovo hp dell asus acer msi macbook jbl bose anker soundcore marshall beats garmin amazfit fitbit nintendo playstation xbox lego canon nikon fujifilm gopro dji ninja nespresso dolce breville skyworth chiq magic iview gguard g-guard sharp general york daikin makita dewalt ingco total stanley cecotec ecovacs roborock ecoflow logitech razer".split(" "));
// a sentence -> what (and how many), size, storage, budget, and the other words
function understand(text){
  let s=clean(text).replace(/\s\d{1,2}\s*(?:years?(?: old)?|yrs?|yo|سنين|سنوات|سنه)(?=\s)|\s(?:عمره|عمرها|aged?)\s*\d{1,2}(?=\s)/g," "),hi=0,lo=0,gb=0;
  const m=s.match(/(?:بين|between|from|من)\s*(\d{2,5})\s*(?:و|ل|لـ|to|and|-|الى|لحد)\s*(\d{2,5})/)||s.match(/\s(\d{2,5})\s*-\s*(\d{2,5})(?=\s)/);
  if(m&&+m[2]>+m[1]){lo=+m[1];hi=+m[2];s=s.replace(m[0]," ")}
  let ram="";s=s.replace(/(\d{1,3})\s*(?:gb|جيجا|جيغا|giga)?\s*(?:ram|رام|memory|ذاكره)(?=\s)|(?:ram|رام)\s*(\d{1,3})\s*(?:gb|جيجا|جيغا)?(?=\s)/,(_, a,b)=>{ram=`(?:^|\\D)${a||b}\\s?gb`;return " "});
  s=s.replace(/(\d{1,4})\s*(?:gb|جيجا|جيغا|غيغا|giga|gig)(?=\s)/,(_, n)=>{gb=+n;return " "}).replace(/([12])\s*(?:tb|تيرا|تيرابايت|tera)(?=\s)/,(_, n)=>{gb=n*1024;return " "});
  // "سماعة" is a headphone and a speaker: JBL's Flip, Clip, Charge and Go are speakers
  if(/jbl/.test(s)&&/ (?:flip|clip|charge|xtreme|boombox|partybox|party box|grip|go \d) ?/.test(s))s=s.replace(/ (?:ال)?(?:سماعه|سماعات|سماعة|headphones?|speakers?|سبيكر)(?= )/g," speaker ");
  // "17 pro max 256": 256 GB, not "at most 256 dinars"
  s=s.replace(/(pro max|برو ماكس|pro|ultra|plus|air|fold ?\d?|flip ?\d?|برو|الترا|بلس)\s+(128|256|512|1024)(?=\s)/,(_, a,n)=>{gb=+n;return a+" "}).replace(/pro max/g,"pro m§x").replace(/pro m§x\s+(\d{3,4})(?=\s)/,(_, n)=>{hi=+n;return "pro m§x "});
  const eat=(re,f)=>{s=s.replace(re,(_, n)=>{f(+n);return " "})};
  if(!hi&&!lo)eat(new RegExp("(?:فوق|اكثر من|اعلى من|over|above|more than|at least)\\s*(\\d{2,5})"+UNIT),n=>lo=n);
  if(!hi)eat(new RegExp("(?:budget|ميزاني\\S*|معي|معاي|معايا|بحدود|حدود|تحت|اقل من|ارخص من|cheaper than|لحد|لغايه|حوالي|بحوالي|تقريبا|max(?:imum)?|under|below|less than|up to|around|about|spend|within|only have|i have|i got|price)[^\\d]{0,12}?(\\d{2,5})"+UNIT),n=>hi=n);
  if(!hi)eat(/\s(?:ب|بـ|ل|for|with)?\s?(\d{1,5})\s*(?:jds?|jods?|dinars?|dinar|دينار|دنانير|ليره|ليرات|نيره|نيرات)(?=\s)/,n=>hi=n);
  if(!hi)eat(new RegExp("\\s(?:ب|بـ|بمبلغ|بقيمه)\\s?(\\d{2,5})"+UNIT),n=>hi=n);
  if(!hi)eat(new RegExp("\\s(?:for|with|ل)\\s?(\\d{3,5})"+UNIT),n=>hi=n);
  s=s.replace(/\s(?:jds?|jods?|dinars?|دينار|دنانير)(?=\s)/g," ").replace(/m§x/g,"max");
  const notB=[];s=s.replace(/(?:^|\s)(?:بديش|ما بدي|مش|غير|الا|بدون|not|no|except|without|dont want(?: an?)?|don t want(?: an?)?)\s+(?:an? |ال)?([a-z\u0621-\u064a]+)(?=\s)/g,(m,w)=>{const b=BR[w]||w;if(!BRANDS.has(b))return m;notB.push(b==="iphone"?"apple":b);return b==="iphone"?" phone ":" "});
  let re="",litre=null;const du=(x,u)=>{re=`(?:^|[^\\d.])${String(+x).replace(".","\\.")}(?:\\.0)?\\s*(?:${u})`;return " "};
  s=s.replace(/طن ونص|طن و نص/g," 1.5 طن").replace(/(?:^|\s)طنين/g," 2 طن").replace(/\s(\d(?:\.\d)?)\s*(?:tons?|طن)(?=\s)/,(_, x)=>du(x,"ton|طن|t\\b")+(/ac |مكيف/.test(s)?"":" ac ")).replace(/\s(?:tons?|طن)(?=\s)/,x=>re||!/ac |مكيف/.test(s)?x:du(1,"ton|طن|t\\b")).replace(/\s(\d{1,2}(?:\.\d)?)\s*(?:kgs?|kilos?|كيلو|كغ|كجم)(?=\s)/,(_, x)=>du(x,"k\\.?g|kilo|كغ|كيلو|كجم"))
    .replace(/geyser|water heater|كيزر|قيزر|جيزر|سخان/.test(s)?/\s(\d{2,3})\s*(?:l|lt|liters?|litres?|لتر)(?=\s)/:/\s(\d{3})\s*(?:l|lt|liters?|litres?|لتر)(?=\s)/,(_, x)=>{litre=[x*.9,x*1.12];return " "});
  if(/ nofrost /.test(s)){s=s.replace(/ nofrost /g," ");if(!re)re="no[ -]?frost|نو ?فروست|بدون تراكم|frost ?free"}
  if(/صوبه غاز|صوبات غاز|دفايه غاز|gas heaters?/.test(s)){s=s.replace(/(?:صوبه|صوبات|دفايه) غاز|gas heaters?/g," heater ");re="gas\\b|غاز"}
  if(/geyser|water ?heater|solar heater|كيزر|قيزر|جيزر|سخان/.test(s)){
    if(/شمس|solar/.test(s)){s=s.replace(/ (?:solar|(?:ال)?شمسي\S*|طاقه|for \d+ (?:people|persons?)|ل ?\d+ (?:اشخاص|شخص|انفار|نفر))(?= )/g," ").replace(/ heater /," geyser ");re="solar|شمسي"}
    else if(/ (?:gas|(?:ال)?غاز) /.test(s)){s=s.replace(/ (?:gas|(?:ال)?غاز) /," ");re="\\bgas\\b|غاز"}
    else if(/مع (?:ال)?تركيب|شامل (?:ال)?تركيب|with install|installed/.test(s)){s=s.replace(/(?:مع|شامل) (?:ال)?تركيب|with install\S*|installed/," ");re="^(?!.*غير\\s+شامل).*شامل"}
    if(!litre)s=s.replace(/ for \d+ (?:people|persons?)(?= )/," ")}
  if(ram&&!re)re=ram;
  const kinds=[],words=[];let size=0,qty=0;
  for(const w0 of s.split(" ").filter(Boolean)){const w=w0.replace(/^(?:وال|بال|لل|و(?=ال)|ال)(?=.{3})/,"");
    if(/^لل/.test(w0)&&kinds.length&&KW[w])continue;let k=KW[w0]||KW[w]||KW[w.replace(/^و(?=.{3})/,"")]||(/^[a-z]+s$/.test(w)?KW[w.slice(0,-1)]:"");
    if(k){const last=words[words.length-1];qty=/^[1-6]$/.test(last)?+words.pop():1;const o=kinds.find(x=>x[0]===k);o?o[1]=Math.max(o[1],qty):kinds.push([k,qty]);
      if(/iphone|airpods|ipad|playstation|xbox|nintendo|instax|gopro|ecoflow|barbie|ايباد|باربي|ايربودز/.test(w0))words.push(BR[w0]||{"ايباد":"ipad","باربي":"barbie"}[w0]||w0);continue}
    if(STOP.has(w0)||STOP.has(w))continue;words.push(BR[w0]||BR[w]||BR[w.replace(/^[وبل](?=.{3})/,"")]||w)}
  if(!gb&&words.length>1){const i=words.findIndex(w=>/^(?:64|128|256|512|1024)$/.test(w));if(i>0&&!/laptop|لابتوب|macbook/.test(s)){gb=+words[i];words.splice(i,1)}}
  // next to a fridge or a washer, "فرن" is the gas cooker
  {const o=kinds.find(k=>k[0]==="oven");if(o&&kinds.some(k=>["fridge","washer","dishwasher"].includes(k[0]))&&!kinds.some(k=>k[0]==="cooker"))o[0]="cooker"}
  const inchy=kinds.some(k=>k[0]==="tv"||k[0]==="monitor")||/ (?:inch|انش|بوصه) /.test(s);
  if(inchy){const i=words.findIndex(w=>/^\d{2,3}$/.test(w)&&+w>=19&&+w<=116);if(i>=0){size=+words[i];words.splice(i,1);if(!kinds.length)kinds.push(["tv",1])}}
  return {s,kinds,kind:kinds.length===1?kinds[0][0]:"",size,gb,hi,lo,low:LOW.test(s),words,re,litre,notB};
}
const RX={},hasW=(p,w)=>{const r=RX[w]||(RX[w]=w.length<4||BRANDS.has(w)||/^\d+$/.test(w)?new RegExp("(?:^|[^a-z0-9\u0621-\u064a])"+w.replace(/[^a-z0-9\u0621-\u064a]/g,"\\$&")+(/^\d+$/.test(w)?"(?![a-z0-9])":/[a-z]$/.test(w)&&(w.length<4||BRANDS.has(w))?"(?![a-z])":"")):1);return r===1?p._h.includes(w):r.test(p._h)};
// products that hold every word, best known first
const wfile=x=>"d/w/"+[...x.slice(0,2)].map(c=>c.charCodeAt(0).toString(16)).join("-")+".json";
async function find(words,kind){
  await load();let secs;
  if(kind&&D.kinds[kind])secs=[D.kinds[kind]];
  else{const M=await Promise.all(words.map(async w=>{const n={},f=w.length>1&&await get(wfile(w));if(f)for(const x in f)if(x.startsWith(w))for(const [c,k] of f[x])n[D.order[c]]=(n[D.order[c]]||0)+(x===w?k*1e3:k);return n}));
    const ok=M.filter(m=>Object.keys(m).length);if(!ok.length||(words.length<3&&ok.length<words.length&&!/\d/.test(words.join(""))))return [];
    secs=Object.keys(ok[0]).filter(c=>ok.every(m=>m[c])).sort((a,b)=>Math.min(...ok.map(m=>m[b]))/(D.cats[b]||1)-Math.min(...ok.map(m=>m[a]))/(D.cats[a]||1)).slice(0,2)}
  const all=(await Promise.all(secs.map(section))).flat();
  const c=words.join("");
  const hit=all.filter(p=>(!kind||p.t===kind)&&(words.every(w=>hasW(p,w))||(c.length>3&&/\d/.test(c)&&p._c.includes(c))));
  if(hit.length||words.length<3)return hit;
  return all.filter(p=>(!kind||p.t===kind)&&words.filter(w=>hasW(p,w)).length>=words.length-1&&words.filter(w=>/\d/.test(w)||BRANDS.has(w)).every(w=>hasW(p,w)));
}
// parts and add-ons that stores file under the product itself: a RAM stick is not a laptop, a frame is not a TV
const JUNK={laptop:/\b(extender|portable monitor|triple screen|ram|sodimm|so-dimm|ddr\d (?:ram|memory)|memory|dock|docking|hub|adapter|charger|battery|bag|sleeve|stand|cooler|cooling|cooling pad|skin|cable|ssd|hdd|nvme|enclosure|caddy|backpack|lock|webcam|privacy|protector|desk|table|mouse|headset)\b|رام|شاحن|حقيب|شنط|قاعد|ستاند|بطاري|مبرد/i,
  tv:/\b(frame bezel|bezel|tv frame|frame vg|vg-|mount|bracket|stand|remote|cable|box|stick|antenna|receiver|cabinet|table|cover|protector|trolley|lnb)\b|حامل|ريموت|ستاند|طاول|رسيفر|قاعد/i,
  phone:/\b(rig|gimbal|tripod|pen|cuff|silicone|wallet|grip|case|cover|protector|charger|cable|holder|stand|battery|lens|strap|sim tray|screen for|lcd)\b|كفر|شاحن|لاصق|حماي/i,
  tablet:/\b(moft|float|protection|mount|glass|case|cover|protector|charger|cable|holder|stand|pencil|pen|keyboard|folio|sleeve)\b|كفر|شاحن|لاصق|قلم/i,
  watch:/\b(strap|band only|protector|charger|cable|case|cover|stand|dock)\b|شاحن|حماي/i,
  ac:/\b(chain block|hoist|remote|bracket|cover|cleaner|filter|hose|pipe|stand|fan only)\b|ريموت|فلتر/i,fridge:/\b(organi[sz]er|bin|stabili[sz]er|filter|stand|magnet|thermometer|deodor\w*)\b|منظم|فلتر/i,washer:/\b(stand|cover|hose|cleaner|tablets|stabili[sz]er|pedestal|bag)\b|منظف|غطاء/i,
  airfryer:/\b(liner|paper|basket|accessor\w*|mat|rack|tongs)\b|ورق/i,coffee:/\b(capsules?|pods?|filter|tamper|descal\w*|cup|grinder brush|milk jug|cleaner)\b|كبسول|فلتر/i,vacuum:/\b(flask|thermos|bottle|kit for|buddy kit|bags?|filter|brush head|roller|hose|battery|spare|tool|grooming|compatible|attachment|docking|wall mount)\b|فلتر|كيس/i};
// and these must say what they are
const MUST={washer:/\d\s*(?:\/\s*\d+\s*)?k\.?g|kilo|كغ|كيلو|كجم|washing machine|غسال/i,ac:/\bton\b|طن|btu|condition|مكيف/i,fridge:/fridge|refrig|freezer|ثلاج|فريزر|براد|\d\s*(?:l\b|lit|لتر)/i};
Object.assign(MUST,{console:/console|slim|digital edition|series [xs]|switch (?:2|oled|lite)|steam deck|ps5 pro|playstation 5 pro|جهاز/i,instantcam:/camera|instax (?:mini|square|wide) ?(?:\d|evo|liplay|link)|كاميرا/i,coffee:/machine|maker|espresso|nespresso|lattissima|dedica|magnifica|dolce|ماكين|صانع|مكن/i,tablet:/tablet|tab\b|pad\b|ipad|تابلت|ايباد|آيباد|fire/i,watch:/watch|band|fit|garmin|amazfit|ساعة|ساعه/i,robotvac:/robot|roborock|deebot|روبوت/i,vacuum:/vacuum|hoover|مكنس/i,projector:/projector|بروج/i,drill:/drill|driver|دريل|درل|مثقاب/i,shaver:/shaver|trimmer|clipper|groom|حلاق|razor/i,mixer:/mixer|عجان|خفاق/i,hairdryer:/dry|airwrap|style|سشوار|مجفف|straight|curl/i,speaker:/speaker|soundlink|partybox|charge|flip|boom|سماع|مكبر/i,microwave:/microwave|ميكرو|مايكرو/i,airfryer:/fryer|قلاي/i,oven:/oven|فرن/i,keyboard:/keyboard|كيبورد|لوحة/i});
Object.assign(JUNK,{console:/game\b(?!.*console)|controller|dualsense(?!.*console)|headset|stand|charger|case|cover|skin|dock|cable|wheel|razer|pxn|racing|logitech|zelda|collector|لعبة|يد /i,instantcam:/\bfilm\b|album|case|frame|paper/i,robotvac:/cloth|mop cloth|filter|brush|bag|kit|spare|skip hop|straw|bottle|pads?\b/i,projector:/star|galaxy|night light|remote|screen|mount|stand|lamp/i,drill:/\bbits?\b|set of|\d+x\d+|chuck|adapter|sds plus|ريش|holder|stand/i,shaver:/tooth|dental|foil|replacement|blade refill|kids|oil|brush/i,mixer:/formula|concrete|audio|dj|paint|munchkin|channel|faucet|tap|basin|shower|bowl only/i,hairdryer:/holder|stand|attachment|nozzle|diffuser|brush set|removal/i,speaker:/ceiling|cable|stand|mount|bracket|case|lights|wire/i,lego:/light kit|display case|storage/i,microwave:/cover|plate|rack|cart|bowl|container/i,oven:/dish|tray|glove|mitt|cleaner|طبق|صينية|thermometer|paper/i,earbuds:/case|tips|cover|cable|adapter/i,headphones:/case|stand|hanger|cable|cushion|pads?\b|adapter/i,keyboard:/cover|protector|skin|wrist|keycaps?|cleaner/i,powerbank:/case|cable|holder/i,multicooker:/rack|lid|steamer basket/i,toycar:/seat|charger/i});
Object.assign(JUNK,{ac:/\b(chain block|hoist|remote|bracket|cover|cleaner|filter|hose|pipe|stand|fan only|pallet|jack|forklift|crane|truck|winch|trolley)\b|ريموت|فلتر/i,oven:/dish|tray|glove|mitt|cleaner|طبق|صينية|thermometer|paper|iron|مكوا|كوي/i,printer:/toner|cartridge|ribbon|ink (?:bottle|refill|tank for)|labels?\b|paper|roll|خرطوش|حبر|ورق/i});
Object.assign(MUST,{printer:/print|طابع/i});Object.assign(JUNK,{stroller:/hooks?\b|organi[sz]er|\bbag\b|\bfan\b|rain ?cover|blanket|net\b|cup ?holder|toy|doll|muff|علاق|غطاء|لعبة/i});Object.assign(JUNK,{doorbell:/رسم|طين|craft|toy|bracket|chime only/i,mic:/lightning|adapter|cable|stand|\barm\b|earphone|headset|3\.5 ?mm|pop filter|cover/i,charger:/converter|strap|holder|cable only|female/i,iron:/solder|silicone|hair|curl|board|weld|cover/i,heater:/water|kettle|سخان|غلاي|fan heater part/i,drill:/\bbits?\b|set of|\d+x\d+|chuck|adapter|sds plus|ريش|holder|stand|تروس|تجميع|دليل|سياج|ملحق|[إا]ضافات|لقاعد|قطع غيار|gear assembly|spare/i,oven:/ware|dish|tray|glove|mitt|cleaner|طبق|صينية|thermometer|paper|iron|مكوا|كوي|mou?ld|pyrex/i});
// a laptop that lists its memory, SSD or webcam is still a laptop
const CPU=/intel|\bcore\b|ryzen|celeron|pentium|\bi[3579]\b|\bm[1-5]\b|snapdragon|athlon|\bn\d{3}\b|macbook|معالج/i,NOTLAP=/\b(extender|triple screen|dual screen|kingston|valueram|crucial|sodimm|laptop (?:ram|memory)|memory module|xmp|portable monitor|bag|sleeve|backpack|cooling pad|laptop stand|protector|keyboard cover|charger for|adapter for|mini pc|all[- ]in[- ]one|desktop|optiplex|tower|sff)\b|حقيب|شنط|شاحن ل/i;
const isLap=p=>CPU.test(p.n)&&!NOTLAP.test(p.n)&&p.p>=170;
const real=(p,k)=>k==="laptop"?isLap(p)||!JUNK.laptop.test(p.n)&&!NOTLAP.test(p.n):!(k==="fridge"&&/freezer|فريزر/i.test(p.n)&&!/fridge|refrig|ثلاج|براد|(?:top|bottom)[ -](?:mount|freezer)/i.test(p.n))&&!(JUNK[k]&&JUNK[k].test(p.n))&&!(MUST[k]&&!MUST[k].test(p.n))&&!(k==="washer"&&/pressure|karcher|kärcher|pump|cordless|\bbar\b|makita|ضغط|لاسلكي|dhw/i.test(p.n))&&!(k==="ac"&&/رفع|بلانكو/.test(p.n));
const EXTRA=/\b(redmi|note|poco|tab|pro|max|plus|ultra|mini|air|fe|lite|fold|flip|duo|edge)\b/g;
const fame=p=>(p.x?1e3:0)+Math.min(p.k,9)*30+(p.g?20:0)-Math.min(p.n.length,140)/7;
const MAIN_K=new Set(["phone","tv","laptop","tablet","watch","console","fridge","washer","camera","headphones","earbuds"]);
// "iPhone 17" means the plain 17 first, then the Pro and the Max
const byFame=(a,words=[])=>{const f=new Map(a.map(p=>[p,(MAIN_K.has(p.t)?400:0)+fame(p)-(real(p,p.t)?0:500)-new Set((p._h.match(EXTRA)||[]).filter(w=>!words.includes(w))).size*220]));return [...a].sort((x,y)=>f.get(y)-f.get(x))};

/* ---------- how he looks ---------- */
const eye=x=>`<ellipse class="eye" cx="${x}" cy="-46" rx="26" ry="34" fill="#fffbea"/>`;
const HEAD=`<path d="M0 -170 V-226" stroke="#141109" stroke-width="12"/><circle class="ant" cx="0" cy="-240" r="22" fill="#ff5a1f"/><rect x="-206" y="-86" width="46" height="120" rx="23" fill="#ff5a1f"/><rect x="160" y="-86" width="46" height="120" rx="23" fill="#ff5a1f"/><rect x="-170" y="-172" width="340" height="280" rx="96" fill="#ffd23f"/><rect x="-128" y="-122" width="256" height="170" rx="66" fill="#15120b"/>${eye(-52)}${eye(52)}<path d="M-26 14 Q0 34 26 14" stroke="#fffbea" stroke-width="10" fill="none" stroke-linecap="round"/>`;
const BODY=`<path d="M-120 130 H120 L96 262 Q0 300 -96 262Z" fill="#ffd23f"/><path d="M0 224 C-44 196 -40 162 -18 162 C-6 162 0 172 0 178 C0 172 6 162 18 162 C40 162 44 196 0 224Z" fill="#ff5a1f"/><path class="arm2" d="M-130 150 Q-200 190 -186 262" stroke="#ffd23f" stroke-width="40" fill="none" stroke-linecap="round"/><path class="arm" d="M130 150 Q200 190 190 262" stroke="#ffd23f" stroke-width="40" fill="none" stroke-linecap="round"/>`;
const TOYS=`<g class="tv"><rect x="-190" y="-470" width="380" height="216" rx="18" fill="#15120b"/><rect x="-174" y="-454" width="348" height="184" rx="8" fill="#ff9f43"/><path d="M-174 -330 L-70 -420 L20 -340 L80 -390 L174 -316 V-278 Q174 -270 166 -270 H-166 Q-174 -270 -174 -278Z" fill="#8a3b5e"/><circle cx="96" cy="-420" r="22" fill="#ffd23f"/></g>`;
const GLASS=`<g class="gl"><path d="M-116 -78 H116" stroke="#ff5a1f" stroke-width="14"/><path d="M-112 -80 H-10 Q-12 -14 -60 -14 Q-108 -14 -112 -80Z M112 -80 H10 Q12 -14 60 -14 Q108 -14 112 -80Z" fill="#ff5a1f"/><path d="M-92 -66 L-66 -66 M32 -66 L58 -66" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g>`;
const AIR=`<g class="zz" fill="#15120b" stroke="#fffbea" stroke-width="16" paint-order="stroke" font-family="Rubik,sans-serif" font-weight="900"><text x="120" y="-190" font-size="90">z</text><text x="180" y="-250" font-size="120">Z</text></g><g class="nt" fill="#ff5a1f"><path d="M-230 -150 v-110 l80 -20 v104 a26 20 0 1 1 -16 -18 v-56 l-48 12 v82 a26 20 0 1 1 -16 6z"/><path d="M196 -210 v-104 l22 0 q6 40 46 46 v26 q-34 0 -48 -20 v60 a28 22 0 1 1 -20 -8z"/></g>`;
const CSS=`:host{all:initial;color-scheme:light}*{box-sizing:border-box;min-width:0}
.r{font:16px/1.5 Rubik,system-ui,sans-serif;color:#141109}
button,input{font:inherit;color:inherit}button{cursor:pointer}[hidden]{display:none!important}
:focus-visible{outline:3px solid #ff5a1f;outline-offset:2px}
.me{position:fixed;z-index:15;bottom:max(14px,env(safe-area-inset-bottom));inset-inline-end:12px;width:84px;height:106px;--d:${RTL?-1:1};padding:0;border:0;background:none;filter:drop-shadow(0 0 1.5px #141109) drop-shadow(0 5px 7px rgba(20,17,9,.38));-webkit-tap-highlight-color:transparent}
.me svg{display:block;width:100%;height:100%;overflow:visible;animation:fl 3.2s ease-in-out infinite}
.eye{transform-box:fill-box;transform-origin:center;animation:bl 4.6s infinite}
.ant{animation:an 1.4s ease-in-out infinite alternate}.arm{transform-box:fill-box;transform-origin:10% 5%}
.all,.top{transform-box:fill-box;transform-origin:50% 100%}.arm2{transform-box:fill-box;transform-origin:90% 5%}
.tv,.gl,.zz,.nt{opacity:0;transform-box:fill-box;transform-origin:50% 50%}
.dance .all{animation:da .44s ease-in-out 12 alternate}.dance .top{animation:db .44s ease-in-out 12 alternate}.dance .arm{animation:wv .44s ease-in-out 12 alternate}.dance .arm2{animation:w2 .44s ease-in-out 12 alternate-reverse}.dance .nt{animation:nt 1.3s ease-out 4}
.flip .all{transform-origin:50% 62%;animation:fp 1.5s cubic-bezier(.4,0,.3,1)}.flip .arm{animation:up1 1.5s}.flip .arm2{animation:up2 1.5s}
.sleep .eye{animation:none;transform:scaleY(.09)}.sleep .top{animation:nod 2.6s ease-in-out infinite alternate}.sleep .zz{animation:zz 2.4s ease-in-out infinite}.sleep .ant{animation:none;opacity:.3}
.cool .gl{animation:gl 5.6s ease-out}.cool .top{animation:db .5s ease-in-out 1s 9 alternate}.cool .arm{animation:wv .5s ease-in-out 1s 9 alternate}
.hide .all{animation:hd 5.4s ease-in-out}.hide .eye{animation:lk 5.4s}
.lift .tv{animation:tv 5.4s ease-in-out}.lift .arm{animation:h1 5.4s ease-in-out}.lift .arm2{animation:h2 5.4s ease-in-out}.lift .all{animation:tr .22s ease-in-out 1s 18 alternate}
.walk .all{animation:wk 5.6s ease-in-out}.walk .top{animation:db .28s ease-in-out 20 alternate}
.look .eye{animation:lk 3.2s ease-in-out}.look .top{animation:db .8s ease-in-out 4 alternate}
@keyframes da{from{transform:translateX(-16px) rotate(-7deg)}50%{transform:translateY(-26px)}to{transform:translateX(16px) rotate(7deg)}}@keyframes db{from{transform:rotate(8deg)}to{transform:rotate(-8deg)}}
@keyframes w2{to{transform:rotate(115deg)}}@keyframes nt{0%{opacity:0;transform:translateY(60px) rotate(-14deg)}30%,70%{opacity:1}to{opacity:0;transform:translateY(-50px) rotate(16deg)}}
@keyframes fp{0%{transform:none}14%{transform:scale(1.12,.8)}50%{transform:translateY(-190px) rotate(calc(180deg*var(--d)))}84%{transform:rotate(calc(360deg*var(--d)))}90%{transform:rotate(calc(360deg*var(--d))) scale(1.12,.82)}to{transform:rotate(calc(360deg*var(--d)))}}
@keyframes up1{20%,75%{transform:rotate(-125deg)}}@keyframes up2{20%,75%{transform:rotate(125deg)}}
@keyframes nod{from{transform:rotate(4deg)}to{transform:rotate(13deg) translateY(10px)}}@keyframes zz{0%{opacity:0;transform:translate(-30px,40px) scale(.5)}40%,70%{opacity:1}to{opacity:0;transform:translate(24px,-50px) scale(1.1)}}
@keyframes gl{0%{opacity:0;transform:translateY(-190px)}14%,90%{opacity:1;transform:none}to{opacity:0;transform:translateY(-120px)}}
@keyframes hd{0%,100%{transform:none}18%,30%{transform:translateX(calc(430px*var(--d)))}44%,58%{transform:translateX(calc(215px*var(--d))) rotate(calc(-14deg*var(--d)))}66%{transform:translateX(calc(430px*var(--d)))}84%{transform:translateX(calc(-30px*var(--d)))}}
@keyframes lk{0%,100%{transform:none}25%,40%{transform:translateX(-26px)}60%,78%{transform:translateX(26px)}}
@keyframes tv{0%{opacity:0;transform:translateY(-170px)}16%,86%{opacity:1;transform:none}to{opacity:0;transform:translateY(-170px)}}@keyframes h1{0%,100%{transform:none}14%,88%{transform:rotate(-112deg)}}@keyframes h2{0%,100%{transform:none}14%,88%{transform:rotate(112deg)}}@keyframes tr{from{transform:rotate(-2.4deg)}to{transform:rotate(2.4deg)}}
@keyframes wk{0%,100%{transform:none}42%,52%{transform:translateX(calc(-330px*var(--d)))}}
.say.j{padding:8px 13px}
.me:hover .arm,.hi .arm{animation:wv .5s ease-in-out 5 alternate}
@keyframes fl{50%{transform:translateY(-6px)}}@keyframes bl{0%,95%,100%{transform:scaleY(1)}97.5%{transform:scaleY(.1)}}@keyframes an{to{opacity:.45}}@keyframes wv{to{transform:rotate(-105deg)}}
.say{position:fixed;z-index:15;bottom:calc(max(14px,env(safe-area-inset-bottom)) + 44px);inset-inline-end:102px;max-width:min(250px,calc(100vw - 124px));background:#fff;border:2.5px solid #141109;border-radius:18px;border-end-end-radius:5px;padding:11px 14px;box-shadow:4px 4px 0 #ffd23f;animation:up .35s cubic-bezier(.2,1.4,.4,1)}
.say p{margin:0;font-weight:500;cursor:pointer}.say p b{font-weight:800;display:block}
.say .x{position:absolute;top:-15px;inset-inline-start:-15px;width:32px;height:32px;border-radius:50%;border:2.5px solid #141109;background:#ffd23f;font-weight:800;line-height:1;padding:0}
@keyframes up{from{opacity:0;transform:translateY(12px) scale(.92)}}
.pn{position:fixed;z-index:16;bottom:max(14px,env(safe-area-inset-bottom));inset-inline-end:14px;width:390px;height:min(640px,calc(100dvh - 90px));display:flex;flex-direction:column;background:#fffbea;border:3px solid #141109;border-radius:22px;box-shadow:6px 6px 0 #ffd23f,0 18px 50px rgba(20,17,9,.35);overflow:hidden;animation:up .25s ease-out}
@media(max-width:760px){.me{bottom:calc(env(safe-area-inset-bottom) + 72px)}.say{bottom:calc(env(safe-area-inset-bottom) + 116px)}}
@media(max-width:560px){.pn{inset-inline:0;bottom:0;width:auto;height:min(86dvh,720px);border-width:3px 0 0;border-radius:22px 22px 0 0;box-shadow:0 -10px 40px rgba(20,17,9,.4)}}
.hd{display:flex;align-items:center;gap:10px;background:#141109;color:#fff;padding:9px 12px;flex:none}
.hd svg{width:46px;height:46px;flex:none}.hd b{display:block;font-size:18px;font-weight:900;line-height:1.15}.hd small{color:#d9cfa8;font-size:13px}
.hd span{flex:1}.hd button{min-width:44px;min-height:44px;border:0;border-radius:12px;background:none;color:#fff;font-size:20px;font-weight:800}
.lg{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:14px 12px 6px;display:flex;flex-direction:column;gap:9px}
.b{max-width:88%;padding:9px 13px;border-radius:16px;overflow-wrap:anywhere;animation:up .2s ease-out}
.h{align-self:flex-start;background:#fff;border:2px solid #141109;border-end-start-radius:4px}
.u{align-self:flex-end;background:#ffd23f;font-weight:600;border-end-end-radius:4px}
.b p{margin:0}.b p+p{margin-top:6px}.n{color:#6b6350;font-size:14px}
.ch{display:flex;flex-wrap:wrap;gap:7px;animation:up .2s ease-out}
.ch button{min-height:42px;padding:6px 14px;border-radius:99px;border:2px solid #141109;background:#fff;font-weight:600;text-align:start}
.ch button:hover{background:#ffd23f}.ch .go{background:#ff5a1f;border-color:#141109;color:#141109;font-weight:800}
.c{display:flex;gap:10px;align-items:center;background:#fff;border:2px solid #141109;border-radius:16px;padding:9px;text-decoration:none;color:inherit;position:relative;animation:up .25s ease-out}
.c .im{width:70px;height:70px;flex:none;display:grid;place-items:center}.c img{max-width:100%;max-height:100%;object-fit:contain}
.c .tx{flex:1}.c h4{margin:0;font-size:14px;font-weight:600;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;unicode-bidi:plaintext}
.c strong{font-size:19px;font-weight:900}.c s{color:#6b6350;font-size:13px;margin-inline-start:6px}.c .n{display:block;line-height:1.35}
.tg{display:inline-block;background:#141109;color:#ffd23f;font-size:12.5px;font-weight:800;border-radius:7px;padding:1px 8px;margin-bottom:3px}
.c.w{background:#fff3c4}
table{width:100%;border-collapse:collapse;background:#fff;border:2px solid #141109;font-size:14px;table-layout:fixed}
.tb{border-radius:14px;animation:up .25s ease-out}th,td{padding:8px;border-bottom:1px solid #eadfb8;text-align:start;vertical-align:top;overflow-wrap:anywhere}tr:last-child>*{border-bottom:0}
thead th{font-weight:700;font-size:13px;line-height:1.3;unicode-bidi:plaintext;border-bottom:2px solid #141109}tbody th{color:#6b6350;font-weight:500;width:26%;font-size:13px}thead th:first-child{width:26%}
td.w{background:#ffe27a;font-weight:800}td a{color:#a83206;font-weight:700}
.ls{background:#fff;border:2px solid #141109;border-radius:16px;overflow:hidden}.ls a{display:flex;align-items:center;gap:9px;padding:8px 10px;border-bottom:1px solid #eadfb8;text-decoration:none;color:inherit}.ls .im{width:44px;height:44px;flex:none;display:grid;place-items:center}.ls img{max-width:100%;max-height:100%;object-fit:contain}.ls .tx{flex:1;line-height:1.3}.ls i{font-style:normal;font-weight:800;font-size:13px;color:#a83206;display:block}.ls b{font-weight:500;font-size:13.5px;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;unicode-bidi:plaintext;text-align:start}.ls small{color:#6b6350;font-size:12.5px}.ls strong{font-weight:900;font-size:16px}.tt{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 12px;background:#141109;color:#ffd23f}.tt span{font-size:14px}.tt strong{font-size:19px}
.of{display:flex;align-items:center;gap:8px;background:#fff;border:2px solid #141109;border-radius:14px;padding:7px 11px}.of b{flex:1;font-weight:600}.of em{font-style:normal;font-weight:900}
.of a{background:#ff5a1f;color:#141109;font-weight:800;text-decoration:none;border-radius:10px;padding:8px 12px;font-size:14px}
.f{display:flex;gap:8px;padding:10px 12px max(10px,env(safe-area-inset-bottom));border-top:2px solid #eadfb8;flex:none;background:#fffbea}
.f input{flex:1;min-height:46px;border:2px solid #141109;border-radius:13px;padding:0 13px;background:#fff;font-size:16px}.f input::placeholder{color:#6b6350;opacity:1}
.f button{min-width:52px;min-height:46px;border:2px solid #141109;border-radius:13px;background:#ffd23f;font-weight:900;font-size:19px}
.dt{display:flex;gap:5px;padding:13px}.dt i{width:8px;height:8px;border-radius:50%;background:#ff5a1f;animation:dt .8s infinite alternate}.dt i:nth-child(2){animation-delay:.2s}.dt i:nth-child(3){animation-delay:.4s}@keyframes dt{to{opacity:.2;transform:translateY(-4px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}`;
const host=document.createElement("div");host.id="habib";host.setAttribute("data-clarity-mask","true");  const R=host.attachShadow({mode:"open"});
R.innerHTML=`<style>${CSS}</style><div class="r" dir="${RTL?"rtl":"ltr"}" lang="${RTL?"ar":"en"}">
<button class="me" type="button" aria-haspopup="dialog" aria-label="${T("Ask Habib, your shopping helper","اسأل حبيب، مساعدك بالتسوّق")}"><svg viewBox="-230 -270 460 570" aria-hidden="true"><g class="all">${TOYS}${BODY}<g class="top">${HEAD}${GLASS}</g>${AIR}</g></svg></button>
<div class="say" hidden><button class="x" type="button" aria-label="${T("Close","إغلاق")}">×</button><p></p></div>
<section class="pn" role="dialog" aria-label="${T("Habib","حبيب")}" hidden><div class="hd"><svg viewBox="-215 -270 430 390" aria-hidden="true">${HEAD.replace('stroke="#141109" stroke-width="12"','stroke="#fffbea" stroke-width="12"')}</svg><span><b>${T("Habib","حبيب")}</b><small></small></span><button type="button" class="again" aria-label="${T("Start again","ابدأ من جديد")}">↺</button><button type="button" class="cl" aria-label="${T("Close","إغلاق")}">✕</button></div>
<div class="lg" role="log" aria-live="polite"></div>
<form class="f"><input type="text" autocomplete="off" enterkeyhint="send" maxlength="120" aria-label="${T("Write to Habib","اكتب لحبيب")}" placeholder="${T("e.g. furnish a house for 2000","مثلاً: أجهّز بيت بـ 2000")}"><button aria-label="${T("Send","إرسال")}">${RTL?"←":"→"}</button></form></section></div>`;
const q=s=>R.querySelector(s),me=q(".me"),say=q(".say"),pn=q(".pn"),log=q(".lg"),inp=q(".f input");

/* ---------- the chat ---------- */
let run=0,ask=null;  // ask: what the next typed words answer
// a long answer starts at its first line, under the question
const down=()=>requestAnimationFrame(()=>{const u=[...log.querySelectorAll(".u")].pop(),end=log.scrollHeight-log.clientHeight;log.scrollTo({top:u?Math.min(end,log.scrollTop+u.getBoundingClientRect().top-log.getBoundingClientRect().top-10):end,behavior:"smooth"})});
const add=(cls,h)=>{const d=document.createElement("div");d.className=cls;d.innerHTML=h;log.append(d);down();return d};
const habib=h=>add("b h",h),user=s=>add("b u",esc(s));
const chips=a=>{const d=add("ch","");for(const [l,f,go] of a){if(!l)continue;const b=document.createElement("button");b.type="button";b.textContent=l;if(go)b.className="go";
  b.addEventListener("click",()=>{log.querySelectorAll(".ch").forEach(x=>x.remove());user(l);ask=null;f()});d.append(b)}down();return d};
const busy=()=>{const d=add("b h dt","<i></i><i></i><i></i>");return ()=>d.remove()};
const think=async f=>{const id=run,stop=busy();try{const r=await f();stop();return id===run?r:undefined}catch(e){stop();if(id===run)habib(T("I couldn't load the prices. Try again in a minute.","ما قدرت أحمّل الأسعار. جرّب بعد دقيقة."));return undefined}};
const url=id=>(MAIN?"#p-":"/#p-")+id;
const img=p=>{const u=safe(p.g),s=u&&window.hdSmall?hdSmall(u):u;return u?`<img src="${esc(s)}" alt="" loading="lazy" referrerpolicy="no-referrer"${s!==u?` data-u="${esc(u)}"`:""} onerror="if(this.dataset.u){this.src=this.dataset.u;delete this.dataset.u}else this.parentNode.remove()">`:""};
const card=(p,tag,why,w)=>{const a=add("",`<a class="c${w?" w":""}" href="${url(esc(p.i))}">${img(p)?`<div class="im">${img(p)}</div>`:""}<div class="tx">${tag?`<span class="tg">${esc(tag)}</span>`:""}<h4>${esc(p.n)}</h4><strong>${jd(p.p)}</strong>${p.o&&!p.at?`<s>${num(p.o)}</s>`:""}<span class="n">${why||`${T("at","عند")} <bdi>${esc(p.s)}</bdi>${p.k>1?` · ${stores(p.k)}`:""}`}</span></div></a>`);
  a.querySelector("a").addEventListener("click",()=>{hit("habib/product",p.n);if(MAIN&&innerWidth<=560)close()});return a};
const menu=()=>chips([[T("Help me choose","ساعدني أختار"),choose,1],[T("Compare two products","قارن بين منتجين"),compare],[T("Find me the best deal","لاقيلي أحسن سعر"),deal],here()&&[T("Is this price good?","سعر هالمنتج منيح؟"),()=>isGood(here())]].filter(Boolean));
const here=()=>MAIN&&location.hash.startsWith("#p-")?location.hash.slice(3):"";
const tongue=ar=>{AR=ar;log.dir=ar?"rtl":"ltr";log.lang=ar?"ar":"en"};
const start=async()=>{run++;ask=null;ctx=null;log.innerHTML="";tongue(RTL);await load();const n=D?D.stores.length:58;
  q(".hd small").textContent=T("Ask me anything","اسألني أي شي");
  habib(`<p>${T("Hi, I'm <b>Habib</b>.","مرحبا، أنا <b>حبيب</b>.")}</p><p>${T("How can I help you?","كيف بقدر أساعدك؟")}</p><p class="n">${T("Ask me anything, like: compare prices.","اسألني أي شي، زي: قارن أسعار.")}</p>`);menu()};

/* 1. help me choose */
function choose(){hit("habib/choose");habib(T("What do you need?","شو لازمك؟"));kinds(FIRST)}
const kinds=a=>chips([...a.map(k=>[kn(k),()=>narrow({kind:k})]),a===FIRST&&[T("Something else","إشي ثاني"),()=>{habib(T("Pick one, or write it below.","اختار، أو اكتبه تحت."));kinds(Object.keys(K).filter(k=>!FIRST.includes(k)))}]].filter(Boolean));
const inch=z=>T(z+'"',z+" إنش");
const cut=n=>n.length>58?n.slice(0,58).replace(/\s\S*$/,"")+"…":n;
const nice=v=>{const m=v<100?10:v<400?50:v<2000?100:500;return Math.max(m,Math.round(v/m)*m)};
const litres=p=>{const m=p.n.match(/(\d{2,4}(?:\.\d)?)\s*(?:l\b|lit|ltr|لتر)/i);return m?+m[1]:0};
const fits=(p,w)=>(!w.not||p.i!==w.not)&&(!w.re||new RegExp(w.re,"i").test(p.n))&&(!w.litre||(litres(p)>=w.litre[0]&&litres(p)<=w.litre[1]))&&(!w.size||(w.size===85?p.z>=83:p.z===w.size))&&(!w.gb||p.gb===w.gb)&&(!w.brand||p.b===w.brand)&&(!w.hi||p.p<=w.hi)&&(!w.lo||p.p>=w.lo)&&(!w.notB||!w.notB.some(b=>hasW(p,b)))&&(!w.words||w.words.every(x=>hasW(p,x)));
async function narrow(w){LASTP="";
  const all=await think(async()=>{await load();const s=D.kinds[w.kind];return s?(await section(s)).filter(p=>p.t===w.kind&&good(p,w.kind)):[]});if(!all)return;
  const mid=all.filter(p=>!w.size||fits(p,{size:w.size})).map(p=>p.p).sort((a,b)=>a-b),med=mid[mid.length>>1]||0,ok=all.filter(p=>p.p>=med*(w.size?.35:.2));  // a 5-dinar "TV" is a cable, not a TV
  if(w.words){const known=w.words.filter(x=>ok.some(p=>hasW(p,x)));w={...w,words:known.length?known:null}}
  if(w.words&&w.words.length>1&&!ok.some(p=>w.words.every(x=>hasW(p,x)))){const c=x=>ok.filter(p=>hasW(p,x)).length,b=[...w.words].sort((x,y)=>BRANDS.has(y)-BRANDS.has(x)||/\d/.test(y)-/\d/.test(x)||c(x)-c(y)),keep=[];for(const x of b)if(ok.some(p=>[...keep,x].every(z=>hasW(p,z))))keep.push(x);w={...w,words:keep}}
  if(w.re&&!ok.some(p=>fits(p,w))&&ok.some(p=>fits(p,{...w,re:""})))w={...w,re:"",note:T("I couldn't find exactly that, so these are the closest I have.","ما لقيت نفس الطلب بالضبط، فهدول أقرب إشي عندي.")};
  const left=ok.filter(p=>fits(p,w));
  if(!left.length){const near=ok.filter(p=>fits(p,{...w,hi:0,lo:0})).sort((a,b)=>a.p-b.p);
    if(near.length&&w.hi){habib(T(`Nothing up to ${jd(w.hi)}. The cheapest that fits is ${jd(near[0].p)}:`,`ما في إشي لحد ${jd(w.hi)}. أرخص إشي بناسبك بـ ${jd(near[0].p)}:`));near.slice(0,3).forEach((p,i)=>card(p,"","",!i));ctx={w,last:near.slice(0,3)};return chips([[T("Any price","أي سعر"),()=>narrow({...w,hi:0,lo:0,money:1})],[T("Main menu","القائمة"),menu]])}
    habib(T("Nothing in stock fits that exactly. Let's loosen it.","ما في إشي متوفر بهالمواصفات بالضبط. خلينا نوسّعها شوي."));
    return chips([[T("Any price","أي سعر"),()=>narrow({...w,hi:0,lo:0,money:1})],[T("Any brand","أي ماركة"),()=>narrow({...w,brand:"",anyB:1,words:null})],[T("Start again","من جديد"),choose]])}
  ctx={w,last:[]};
  if(w.kind==="tv"&&!w.size&&!w.anyZ){const c={};for(const p of left)if(p.z)c[p.z>=83?85:p.z]=(c[p.z>=83?85:p.z]||0)+1;
    const s=Object.keys(c).map(Number).sort((a,b)=>c[b]-c[a]).slice(0,7).sort((a,b)=>a-b);
    if(s.length>1){habib(T("What size? Measure from your sofa: about 1.5 to 2 metres suits 55\", 2 to 2.5 metres suits 65\".","أي حجم؟ قيس المسافة من الكنبة: متر ونص لمترين بناسبها 55، ومترين لمترين ونص بناسبها 65."));
      return chips([...s.map(z=>[z===85?T("85\" and up","85 وأكبر"):inch(z),()=>narrow({...w,size:z})]),[T("Not sure","مش متأكد"),()=>narrow({...w,anyZ:1})]])}}
  if(["phone","tablet"].includes(w.kind)&&!w.gb&&!w.anyG){const c={};for(const p of left)if(p.gb)c[p.gb]=(c[p.gb]||0)+1;const s=Object.keys(c).map(Number).filter(g=>c[g]>4).sort((a,b)=>a-b);
    if(s.length>1){habib(T("How much storage? 256 GB is comfortable for photos and videos.","كم السعة؟ 256 مريحة للصور والفيديوهات."));return chips([...s.map(g=>[g>=1024?g/1024+" TB":g+" GB",()=>narrow({...w,gb:g})]),[T("I don't mind","مش فارقة"),()=>narrow({...w,anyG:1})]])}}
  if(!w.hi&&!w.lo&&!w.money&&left.length>5){const s=left.map(p=>p.p).sort((a,b)=>a-b),cut=[...new Set([.25,.5,.78].map(x=>nice(s[Math.floor(s.length*x)])))];
    if(cut.length>1){habib(T("What's your budget?","كم ميزانيتك؟"));
      return chips([[T(`Up to ${num(cut[0])}`,`لحد ${num(cut[0])}`),()=>narrow({...w,hi:cut[0]})],...cut.slice(1).map((c,i)=>[AR?`من ${num(cut[i])} لـ ${num(c)}`:`${num(cut[i])} to ${num(c)}`,()=>narrow({...w,lo:cut[i],hi:c})]),[T(`Over ${num(cut[cut.length-1])}`,`فوق ${num(cut[cut.length-1])}`),()=>narrow({...w,lo:cut[cut.length-1]})],[T("Any budget","مش مهم"),()=>narrow({...w,money:1})]])}}
  if(!w.brand&&!w.anyB&&!w.words&&left.length>5){const c={};for(const p of left)if(p.b)c[p.b]=(c[p.b]||0)+Math.min(p.k,4);const b=Object.keys(c).sort((x,y)=>c[y]-c[x]).slice(0,6);
    if(b.length>1){habib(T("Any favourite brand?","في ماركة بتحبها؟"));return chips([[T("The best price, any brand","أحسن سعر، أي ماركة"),()=>narrow({...w,anyB:1}),1],...b.map(x=>[x,()=>narrow({...w,brand:x})])])}}
  if(w.low){const a=[...left].sort((x,y)=>x.p-y.p).slice((w.skip||0)*3,(w.skip||0)*3+3);if(a.length){habib(T(`The cheapest of ${num(left.length)} in stock:`,`أرخص إشي من ${num(left.length)} متوفر:`));a.forEach((p,i)=>card(p,"","",!i));return after(a,left,w)}}
  picks(left,w,w.skip||0)}
const nP=n=>n===1?"منتج واحد متوفر":n===2?"منتجين متوفرين":n<=10?`${n} منتجات متوفرة`:`${num(n)} منتج متوفر`;
// three picks, each with its reason
function picks(a,w,skip=0){
  hit("habib/picks",w.kind||"");
  const pool=a.filter(p=>!p.at),src=(pool.length>2?pool:a),used=new Set();
  const take=(tag,sort,why,cond)=>{const p=src.filter(p=>!used.has(p.i)&&(!cond||cond(p))).sort(sort)[skip];if(p){used.add(p.i);res.push([p,tag,why&&why(p)])}};
  const res=[],off=p=>p.o&&p.o>p.p&&(p.o-p.p)/p.o<.75?(p.o-p.p)/p.o:0,at=p=>`${T("at","عند")} <bdi>${esc(p.s)}</bdi>`;
  if(w.hi){const b=src.filter(p=>p.p>=w.hi*.45).sort((x,y)=>worth(y,w.hi)-worth(x,w.hi))[skip];if(b){used.add(b.i);res.push([b,T("Best for your budget","الأنسب لميزانيتك"),at(b)+(b.k>1?` · ${T(`cheapest of ${stores(b.k)}`,`الأرخص من ${stores(b.k)}`)}`:"")])}}
  if(!w.hi)take(T("Most compared","الأكثر انتشاراً"),(x,y)=>y.k-x.k||off(y)-off(x)||x.p-y.p,p=>`${at(p)} · ${T(`sold by ${stores(p.k)}, this is the cheapest`,`موجود عند ${stores(p.k)}، وهذا أرخص سعر`)}`,p=>p.k>1);
  take(T("Biggest discount","أكبر خصم"),(x,y)=>off(y)-off(x),p=>`${at(p)} · ${T(`${Math.round(off(p)*100)}% off`,`خصم ${Math.round(off(p)*100)}%`)}`,p=>off(p)>.04);
  take(T("Lowest price","الأقل سعراً"),(x,y)=>x.p-y.p,p=>at(p)+(p.k>1?` · ${stores(p.k)}`:""));
  // always up to three when there are three
  for(const p of [...src].sort((x,y)=>worth(y,w.hi||1e4)-worth(x,w.hi||1e4))){if(res.length>2||skip)break;if(used.has(p.i))continue;used.add(p.i);res.push([p,T("Also good","خيار ثاني"),at(p)+(p.k>1?` · ${stores(p.k)}`:"")])}
  if(!res.length){habib(T("That's all I have for this.","هدول كل اللي عندي."));return chips([[T("Start again","من جديد"),choose],[T("Main menu","القائمة"),menu]])}
  habib(a.length<4?T("Here's what I found:","هاي اللي لقيته:"):`${T(`I went through ${num(a.length)} in stock. My picks:`,`دوّرت بـ ${nP(a.length)}. هاي اختياراتي:`)}`);
  res.forEach(([p,t,y],i)=>card(p,t,y,!i));
  habib(`<p class="n">${w.note||T("I compare prices, not quality. Check the specs and warranty with the store.","أنا بقارن الأسعار، مش الجودة. تأكد من المواصفات والكفالة من المحل.")}</p>`);
  after(res.map(x=>x[0]),a,w,skip)}
const after=(res,a,w,skip=w.skip||0)=>{ctx={w:{...w,skip},last:res};const c={};if(!w.brand&&!w.words)for(const p of a)if(p.b)c[p.b]=(c[p.b]||0)+Math.min(p.k,4);const b=Object.keys(c).sort((x,y)=>c[y]-c[x]).slice(0,7);
  chips([res.length>1&&[T("Compare the first two","قارن أول اثنين"),()=>versus(res[0].i,res[1].i)],a.length>3&&skip<6&&[T("Show me others","غيرهم"),()=>w.low?narrow({...w,skip:skip+1}):picks(a,w,skip+1)],!w.low&&a.length>3&&[T("The cheapest","الأرخص"),()=>narrow({...w,low:1,skip:0})],b.length>1&&[T("By brand","حسب الماركة"),()=>{habib(T("Which brand?","أي ماركة؟"));chips(b.map(x=>[x,()=>narrow({...w,brand:x,skip:0})]))}],[T("Main menu","القائمة"),menu]].filter(Boolean))};

/* 2. compare two */
function compare(){hit("habib/compare");const h=here();
  if(h){habib(T("Compare the product on this page, or two others?","بدك تقارن المنتج اللي بالصفحة، ولا اثنين غيرهم؟"));
    return chips([[T("This one","هذا المنتج"),()=>second(h),1],[T("Two others","اثنين غيرهم"),first]])}first()}
const first=()=>{habib(T("Write the first product. For example: iPhone 17 256","اكتب اسم المنتج الأول. مثلاً: iPhone 17 256"));ask=s=>pick(s,p=>second(p.i));inp.focus()};
const second=async id=>{const f=await think(()=>full(id));if(!f)return;habib(`${T("First:","الأول:")} <b><bdi>${esc(f[0].n)}</bdi></b><p>${T("And the second one?","والثاني؟")}</p>`);ask=s=>pick(s,p=>versus(id,p.i),id);inp.focus()};
// typed words -> up to five products to tap
async function pick(s,then,not,quick){
  const w=understand(s);if(w.size)w.words.push(String(w.size));
  if(!w.kind&&/^ ?(?:samsung )?(?:iphone \d|galaxy [sa]\d|[sa]\d\d(?: |$)|pixel \d|redmi note)/.test(w.words.join(" "))&&!/case|cover|كفر|charger|شاحن|لاصق|protector/.test(w.s))w.kind="phone";
  let r=await think(async()=>{let r=w.words.length?await find(w.words,w.kind):w.kind?await pool(w.kind):[];
    if(!r.length&&w.kind&&w.words.length)r=await find(w.words);return r});if(!r)return;
  const main=r.filter(p=>!FLOOR[p.t]||good(p,p.t));if(main.length||(w.kind&&FLOOR[w.kind]))r=main;
  if(w.gb&&r.length&&!r.some(p=>p.x&&p.gb===w.gb)){habib(T(`I don't have the ${w.gb>=1024?w.gb/1024+" TB":w.gb+" GB"} one in stock. The closest:`,`نسخة ${w.gb>=1024?w.gb/1024+" TB":w.gb+" GB"} مش متوفرة هلأ. الأقرب:`));w.gb=0}
  r=byFame(r.filter(p=>p.x&&p.i!==not&&(!w.gb||p.gb===w.gb)),w.words);
  // "xiaomi 15" is the Xiaomi 15, not a watch that lasts 15 days
  {const kk=w.words.filter(x=>x!==String(w.size)),i=kk.findIndex((x,i)=>i&&/^\d{1,4}$/.test(x)&&/^[a-z]+$/.test(kk[i-1]));if(i>0){const t=new RegExp(kk[i-1]+"[\\s-]*"+kk[i]+"(?![0-9a-z])"),a=r.filter(p=>t.test(p._h));if(a.length||/^(?:iphone|xiaomi|redmi|honor|poco|pixel|oneplus|realme|note|galaxy)$/.test(kk[i-1]))r=a}}
  if(w.low)r=r.slice(0,12).sort((a,b)=>a.p-b.p);r=r.slice(0,w.low?12:8);if(r.length===1)return then(r[0]);
  // a clear model ("iphone 17", "s26 ultra"): take it, and offer the other versions
  const key=w.words.filter(x=>x!==String(w.size)),dom=r.length>1&&/\d/.test(key.join(""))&&r[0].k>3&&r.slice(1).every(p=>p.k*3<=r[0].k),plain=r.filter(p=>(MAIN_K.has(p.t)||dom&&p===r[0])&&good(p,p.t)&&!(p._h.match(EXTRA)||[]).some(x=>!key.includes(x))&&!/used|مستعمل|refurb|renewed/i.test(p.n)&&!key.some(x=>/^m\d$/.test(x)&&(p._h.match(/\bm[1-9]\b/g)||[]).some(y=>y!==x)));
  if((quick||/\d/.test(key.join("")))&&plain.length&&r.length>1){const g0=w.gb||w.low?0:Math.min(...plain.filter(p=>p.gb&&p.t===plain[0].t&&p.k>1).map(p=>p.gb)),top=w.low?[...plain].sort((a,b)=>a.p-b.p)[0]:g0&&isFinite(g0)&&plain[0].gb>g0?plain.find(p=>p.gb===g0&&p.k>1):plain[0],rest=r.filter(p=>p!==top).slice(0,5);await then(top);
    const c=log.querySelector(".ch:last-of-type")||[...log.querySelectorAll(".ch")].pop();if(c&&rest.length){const b=document.createElement("button");b.type="button";b.textContent=T("Another version of ","نسخة ثانية من ")+key.join(" ");b.addEventListener("click",()=>{log.querySelectorAll(".ch").forEach(x=>x.remove());user(b.textContent);list(rest)});c.insertBefore(b,c.lastElementChild)}return}
  // comparing "iphone 17 and 18" when only the 18 Pro is in stock: take the closest one and say so
  if(quick&&r.length>1&&r.every(p=>p.t===r[0].t)){const top=[...r].sort((a,b)=>a.p-b.p)[0];habib(T(`The plain <b>${esc(key.join(" "))}</b> isn't in stock at my stores. The closest one:`,`<b>${esc(key.join(" "))}</b> العادي مش متوفر عند محلاتي. أقرب واحد:`));return then(top)}
  function list(r){r=r.slice(0,5);habib(T("Which one exactly?","أي واحد بالضبط؟"));
    chips(r.map(p=>[`${p.n.length>74?p.n.slice(0,72)+"…":p.n} (${jd(p.p)})`,()=>then(p)]));ask=x=>{const u=understand(x);u.words.length&&!u.kinds.length&&!u.hi&&x.trim().split(/\s+/).length<5&&!/\b(?:hey|do you|what|which|how|who|why|compare|vs)\b|شو|كيف|ليش|بتعرف|مين|قارن/i.test(x)?pick(x,then,not):free(x)}}
  if(!r.length&&!not&&!w.kinds.length&&!w.words.some(x=>/\d/.test(x)||BRANDS.has(x)))return lost();
  if(!r.length){{const q=`<b><bdi>${esc(w.words.join(" ").slice(0,40))}</bdi></b>`;habib(w.words.length?T(`I couldn't find ${q} in stock. Try the brand and model, like: Samsung S26 Ultra`,`ما لقيت ${q} متوفر. جرّب الماركة والموديل، مثلاً: Samsung S26 Ultra`):T("I couldn't find that in stock.","ما لقيته متوفر."))};ask=not?x=>pick(x,then,not):null;if(!not)menu();return}
  list(r)}
const low=h=>{const v=(h||[]).map(x=>Array.isArray(x)?+x[x.length-1]:+x).filter(x=>x>0);return v.length?Math.min(...v):0};
async function versus(a,b){
  const r=await think(()=>Promise.all([full(a),full(b)]));if(!r)return;if(!r[0]||!r[1]){habib(T("One of them isn't in today's prices.","واحد منهم مش موجود بأسعار اليوم."));return menu()}
  hit("habib/versus",r[0][0].n+" / "+r[1][0].n);
  const P=r.map(([p,o,h])=>{const live=o.filter(x=>x[3]).sort((x,y)=>x[1]-y[1]);return {p,o:live,h,best:live[0],top:live[live.length-1]}});
  const row=(n,f,win)=>{const v=P.map(f);if(v.every(x=>x===""||x===undefined))return "";const w=win?win(P[0],P[1]):-1;return `<tr><th scope="row">${n}</th>${v.map((x,i)=>`<td${i===w?' class="w"':""}>${x===""||x===undefined?"-":x}</td>`).join("")}</tr>`};
  const lo=f=>(x,y)=>{const a=f(x),b=f(y);return !a||!b||a===b?-1:a<b?0:1},price=x=>x.best?x.best[1]:0;
  add("tb",`<table><thead><tr><th></th>${P.map(x=>`<th scope="col">${esc(x.p.n)}</th>`).join("")}</tr></thead><tbody>`+
    row(T("Cheapest","أرخص سعر"),x=>x.best?jd(x.best[1]):T("Out of stock","غير متوفر"),lo(price))+row(T("At","عند"),x=>x.best?`<bdi>${esc(x.best[0])}</bdi>`:"")+
    row(T("In stock at","متوفر عند"),x=>x.o.length?stores(x.o.length):"",(x,y)=>x.o.length===y.o.length?-1:x.o.length>y.o.length?0:1)+
    row(T("Dearest store","أغلى محل"),x=>x.o.length>1?`${jd(x.top[1])}<br><bdi class="n">${esc(x.top[0])}</bdi>`:"")+
    row(T("Discount","الخصم"),x=>x.best&&x.best[2]>x.best[1]?Math.round((1-x.best[1]/x.best[2])*100)+"%":"")+
    row(T("Brand","الماركة"),x=>esc(x.p.b||""))+row(T("Size","الحجم"),x=>x.p.z?inch(x.p.z):"")+row(T("Storage","السعة"),x=>x.p.gb?(x.p.gb>=1024?x.p.gb/1024+" TB":x.p.gb+" GB"):"")+
    (P.every(x=>x.p.z&&x.best)&&P[0].p.z!==P[1].p.z?row(T("Per inch","سعر الإنش"),x=>jd(Math.round(x.best[1]/x.p.z*100)/100),lo(x=>x.best[1]/x.p.z)):"")+
    row("",x=>`<a href="${url(x.p.i)}">${T("All prices","كل الأسعار")}</a>`)+`</tbody></table>`).querySelectorAll("a").forEach(l=>l.addEventListener("click",()=>{if(MAIN&&innerWidth<=560)close()}));
  const [x,y]=P;let v;
  if(!x.best||!y.best)v=T("Only one of them is in stock right now, so that decides it.","واحد منهم بس متوفر هلأ، فالقرار محسوم.");
  else if(x.best[1]===y.best[1])v=T("Same price. Take the one whose specs and warranty suit you.","نفس السعر. خذ اللي مواصفاته وكفالته بتناسبك أكثر.");
  else{const c=x.best[1]<y.best[1]?x:y,e=c===x?y:x,g=e.best[1]-c.best[1],pc=Math.round(g/e.best[1]*100);
    v=T(`<b><bdi>${esc(cut(c.p.n))}</bdi></b> saves you ${jd(g)} (${pc}%).`,`<b><bdi>${esc(cut(c.p.n))}</bdi></b> بوفّر عليك ${jd(g)} (${pc}%).`)+" "+(pc<=5?T("That's small, so choose the one you like more.","الفرق بسيط، فخذ اللي بتحبه أكثر."):T("Pay more only if the other one has something you really need.","ادفع أكثر بس إذا الثاني فيه إشي لازمك فعلاً."))}
  habib(`<p>${v}</p><p class="n">${T("I compare prices, not quality. Check the specs and warranty with the store.","أنا بقارن الأسعار، مش الجودة. تأكد من المواصفات والكفالة من المحل.")}</p>`);
  const go=P.filter(z=>z.best&&safe(z.best[4]));buy(go.map(z=>[z.best,z.p]));
  chips([[T("Compare others","قارن غيرهم"),first],[T("Main menu","القائمة"),menu]])}
const buy=a=>{for(const [o,p] of a){const d=add("",`<div class="of"><b><bdi>${esc(o[0])}</bdi></b><em>${jd(o[1])}</em><a href="${esc(out(o[4]))}" target="_blank" rel="noopener">${T("Go to store","للمحل")}</a></div>`);d.querySelector("a").addEventListener("click",()=>hit(`go/${o[0]}/${p.i}`,p.n))}};

/* 3. the best deal */
function deal(){hit("habib/deal");habib(T("On what? Write the product, or see today's best.","على شو؟ اكتب المنتج، أو شوف أقوى عروض اليوم."));
  chips([[T("Today's best offers","أقوى عروض اليوم"),today,1],[T("Main menu","القائمة"),menu]]);ask=s=>pick(s,p=>best(p.i));inp.focus()}
async function today(){const t=await think(load);if(!t)return;const by={};for(const p of t.items)by[p.i]=p;const a=t.deals.map(i=>by[i]).filter(p=>p&&p.x).slice(0,4);
  habib(T("The biggest differences between stores today:","أكبر فروقات بين المحلات اليوم:"));a.forEach((p,i)=>card(p,"",`${T("at","عند")} <bdi>${esc(p.s)}</bdi>${p.d>0?` · ${T("saves","بتوفّر")} ${jd(p.d)}`:""}`,!i));
  chips([[T("Help me choose","ساعدني أختار"),choose],[T("Main menu","القائمة"),menu]])}
let LASTP="";
async function best(id){LASTP=id;
  const f=await think(()=>full(id));if(!f)return;const [p,o,h]=f,a=o.filter(x=>x[3]).sort((x,y)=>x[1]-y[1]);
  if(!a.length){habib(T("It's out of stock everywhere right now.","مش متوفر عند أي محل هلأ."));return menu()}
  const g0=a[a.length-1][1]-a[0][1],g=g0>=1?g0:0;
  habib(`${T("Found it! Cheapest is","لقيت الأرخص! عند")} <b><bdi>${esc(a[0][0])}</bdi></b>: <b>${jd(a[0][1])}</b>.${g>0?" "+T(`That's ${jd(g)} less than the dearest store.`,`أرخص بـ ${jd(g)} من أغلى محل.`):""}`);
  card(p,"","",1);buy(a.filter(x=>safe(x[4])).slice(0,4).map(x=>[x,p]));verdict(p,a,h);
  chips([[T("Compare it with another","قارنه مع غيره"),()=>second(id)],[T("Find another","دوّر على غيره"),deal],[T("Main menu","القائمة"),menu]])}
function verdict(p,a,h){const l=low(h),n=(h||[]).length,now=a[0][1];
  if(n>=5&&l)habib(now<=l?T("It's also the lowest price since I started tracking it. Good time to buy.","وهذا أقل سعر من يوم ما بلّشت أتابعه. وقت منيح للشراء."):T(`It was ${jd(l)} before. If you're not in a hurry, wait.`,`كان بـ ${jd(l)} قبل. إذا مش مستعجل، استنى شوي.`))}
async function isGood(id){hit("habib/good");const f=await think(()=>full(id));if(!f)return;const [p,o,h]=f,a=o.filter(x=>x[3]).sort((x,y)=>x[1]-y[1]);
  if(!a.length){habib(T("It's out of stock everywhere right now.","مش متوفر عند أي محل هلأ."));return menu()}
  if(a.length===1)habib(T(`Only <bdi>${esc(a[0][0])}</bdi> has it in stock, at ${jd(a[0][1])}, so there's nothing to compare it with.`,`بس <bdi>${esc(a[0][0])}</bdi> عنده إياه متوفر، بـ ${jd(a[0][1])}، فما في مع شو نقارنه.`));
  else{const avg=a.reduce((s,x)=>s+x[1],0)/a.length,d=Math.round(avg-a[0][1]);habib(T(`Cheapest is ${jd(a[0][1])} at <bdi>${esc(a[0][0])}</bdi>. The average of ${stores(a.length)} is ${jd(Math.round(avg))}. ${d>0?`So you save about ${jd(d)}.`:"They all cost about the same."}`,`الأرخص ${jd(a[0][1])} عند <bdi>${esc(a[0][0])}</bdi>. معدّل ${stores(a.length)} هو ${jd(Math.round(avg))}. ${d>0?`يعني بتوفّر حوالي ${jd(d)}.`:"كلهم تقريباً نفس السعر."}`))}
  verdict(p,a,h);if(safe(a[0][4]))buy([[a[0],p]]);chips([[T("Compare it with another","قارنه مع غيره"),()=>second(id),1],[T("Main menu","القائمة"),menu]])}

/* typed words with no question open */
let ctx=null;  // what we were just talking about, so "cheaper" or "in Samsung" makes sense
const FLOOR={geyser:30,heatpump:600,fridge:150,washer:95,tv:85,cooker:110,vacuum:25,microwave:40,iron:10,kettle:8,airfryer:32,coffee:28,water:50,ac:190,heater:14,dishwasher:180,blender:15,hairdryer:14,shaver:12,mixer:22,speaker:12,console:150,actioncam:90,instantcam:55,drill:22,robotvac:90,multicooker:22,toycar:12,doll:12,lego:15,tablet:60,earbuds:12,headphones:15,watch:22,projector:45,keyboard:12,powerbank:12,oven:90,laptop:170,phone:45,monitor:50,printer:40,soundbar:30,camera:120,washdry:250,dryer:180,powerstation:90,treadmill:120,hob:50,hood:50,air:40,fan:14,toaster:12,juicer:15,carseat:30,stroller:40,luggage:15};
const good=(p,k)=>p.x&&p.t===k&&real(p,k)&&p.p>=(FLOOR[k]||0);
const pool=async k=>{await load();const s=D.kinds[k];return s?(await section(s)).filter(p=>good(p,k)):[]};
const offOf=p=>p.o&&p.o>p.p&&(p.o-p.p)/p.o<.75?(p.o-p.p)/p.o:0;
const major=p=>BRANDS.has(nrm(p.b||""));
// the best buy up to a price: near the budget, sold by several stores, really reduced, a brand people know
const worth=(p,cap)=>1.15*Math.min(p.p/cap,1)+.22*Math.log2(p.k+1)+.9*offOf(p)+(p.g?.2:0)+(major(p)?.4:0)-(p.at?.12:0);
const choose1=(a,cap,skip)=>a.filter(p=>p.p<=cap&&!(skip&&skip.has(p.i))).sort((x,y)=>worth(y,cap)-worth(x,cap))[0];

/* a whole house, a kitchen or any list of things inside one budget */
const HOUSE=[["fridge",5],["washer",4],["tv",4],["cooker",3.6],["vacuum",1.3],["microwave",1.1],["iron",.5],["kettle",.4]];
const KITCHEN=[["fridge",5],["cooker",3.6],["microwave",1.2],["dishwasher",3],["kettle",.4],["blender",.6],["toaster",.4]];
const EXTRAS=["airfryer","coffee","water","heater","blender","ac","dishwasher"];
async function bundle(list,budget,o={}){
  const id=run,data=await think(async()=>{const m={};for(const [k] of [...list,...(o.extras===false?[]:EXTRAS.map(k=>[k]))])if(!m[k])m[k]=await pool(k);
    if(m.tv&&o.size){const z=m.tv.filter(p=>o.size>=83?p.z>=83:p.z===o.size);if(z.length)m.tv=z}else if(m.tv&&o.house)m.tv=m.tv.filter(p=>p.z>=43);if(m.cooker)m.cooker=m.cooker.filter(p=>/cooker|oven|range|غاز|فرن|طباخ|burner/i.test(p.n)&&!/rice|slow|pressure|egg|portable|camp|single|2 burner|greenhouse|heater|built[- ]?in|بلت|بلد ?[اإ]ن|مدمج|رز|ضغط/i.test(p.n));
    if(m.fridge&&o.house)m.fridge=m.fridge.filter(p=>!/عرض|زجاجي|gibas|mini|bar|showcase|beverage|display cooler|glass door|wine|freezer only|chest|91 ?l|4[0-9] ?l|9[0-9] ?l|1[0-4]\d ?l|office|upright freezer/i.test(p.n));
    if(m.kettle)m.kettle=m.kettle.filter(p=>/kettle|غلاي/i.test(p.n));if(m.iron)m.iron=m.iron.filter(p=>/iron|مكو|كوي/i.test(p.n)&&!/solder|silicone|hair|curl|board|weld|cover/i.test(p.n));if(m.vacuum)m.vacuum=m.vacuum.filter(p=>!/\bcar\b|mini|handheld|cordless mini|mite|mattress|upholster/i.test(p.n));return m});
  if(!data)return;
  let want=list.filter(([k])=>data[k]&&data[k].length).map(([k,w,q])=>({k,w:w*(q||1),q:q||1,a:data[k]}));
  const floor=x=>{const v=x.a.map(p=>p.p).sort((a,b)=>a-b);return v[Math.floor(v.length*.08)]||v[0]};
  want.forEach(x=>x.f=floor(x));const drop=[];
  const sum=f=>want.reduce((s,x)=>s+f(x),0);
  if(budget&&sum(x=>x.f*x.q)>budget)want.forEach(x=>{const v=x.a.map(p=>p.p).sort((a,b)=>a-b);x.f=v[1]||v[0]});
  if(budget)while(want.length>1&&sum(x=>x.f*x.q)>budget)drop.push(want.pop());
  for(const x of [...drop].sort((a,b)=>a.f*a.q-b.f*b.q))if(sum(y=>y.f*y.q)+x.f*x.q<=budget){want.push(x);drop.splice(drop.indexOf(x),1)}
  const W=sum(x=>x.w),free=budget?budget-sum(x=>x.f*x.q):0;let left=budget||0;
  const picks=[],used=new Set(o.avoid||[]);
  const take=x=>{const cap=budget?Math.min(x.f+free*x.w/W/x.q,left/x.q):x.a.map(p=>p.p).sort((a,b)=>a-b)[Math.floor(x.a.length*.35)];
    const p=choose1(x.a,cap,used)||[...x.a].sort((a,b)=>a.p-b.p).find(p=>p.p*x.q<=left||!budget);if(!p){drop.push(x);return}used.add(p.i);picks.push({k:x.k,q:x.q,p});left-=p.p*x.q};
  want.forEach(take);
  // money left: make the big things better, then add something useful
  if(budget&&o.upgrade!==false)for(const y of picks.filter(x=>["fridge","tv","washer","cooker"].includes(x.k)||!o.house)){if(left<budget*.05)break;const cap=y.p.p+left*.5/y.q,b=choose1(data[y.k],cap,new Set([...used].filter(i=>i!==y.p.i)));if(b&&b.p>y.p.p){left-=(b.p-y.p.p)*y.q;used.delete(y.p.i);used.add(b.i);y.p=b}}
  if(budget&&o.house&&o.extras!==false&&!drop.length)for(const k of EXTRAS){if((k==="heater"&&!data.tv)||picks.some(x=>x.k===k)||!data[k]||!data[k].length)continue;const f=floor({a:data[k]});if(f>left||picks.length>10)continue;const p=choose1(data[k],Math.min(left,Math.max(f*1.6,left*.6)));if(p&&p.p<=left){picks.push({k,q:1,p,plus:1});left-=p.p}}
  if(id!==run)return;
  if(!picks.length){habib(T("That budget is too small for this list. Tell me the one thing you need most.","هالميزانية صغيرة على هالقائمة. احكيلي أكثر إشي لازمك."));return kinds(FIRST)}
  const total=picks.reduce((s,x)=>s+x.p.p*x.q,0),shops=new Set(picks.map(x=>x.p.s)).size;
  hit("habib/bundle",String(budget||""));
  const count=picks.reduce((n,x)=>n+x.q,0),thing=n=>n===1?"غرض واحد":n===2?"غرضين":n<=10?`${n} أغراض`:`${n} غرض`;
  const missing=drop.map(x=>kn(x.k)).join(T(", ","، "));
  habib(budget?(drop.length&&o.house?T(`Not everything, but the essentials yes: <b>${count} things for ${jd(Math.round(total))}</b>. ${jd(budget)} doesn't cover: ${missing}.`,`مش كل إشي، بس الأساسيات أكيد: <b>${thing(count)} بـ ${jd(Math.round(total))}</b>. اللي ما بغطيها ${jd(budget)}: ${missing}.`)
      :T(`${o.house?"Yes, you can! ":""}<b>${count} things for ${jd(Math.round(total))}</b>${budget-total>=5?`, and you keep ${jd(Math.round(budget-total))}`:""}.`,`${o.house?"أكيد بتقدر! ":""}<b>${thing(count)} بـ ${jd(Math.round(total))}</b>${budget-total>=5?`، وبضل معك ${jd(Math.round(budget-total))}`:""}.`))
    :T(`Here's a sensible start: <b>${jd(Math.round(total))}</b> for ${count} things.`,`هاي بداية معقولة: <b>${jd(Math.round(total))}</b> لـ ${thing(count)}.`));
  const d=add("",`<div class="ls">${picks.map(x=>`<a href="${url(esc(x.p.i))}">${img(x.p)?`<span class="im">${img(x.p)}</span>`:""}<span class="tx"><i>${esc(kn(x.k))}${x.q>1?" × "+x.q:""}${x.plus?T(" (extra)"," (زيادة)"):""}</i><b>${esc(x.p.n)}</b><small>${T("at","عند")} <bdi>${esc(x.p.s)}</bdi></small></span><strong>${num(x.p.p*x.q)}</strong></a>`).join("")}<div class="tt"><span>${T("Total","المجموع")} · ${T(`from ${stores(shops)}`,`من ${stores(shops)}`)}</span><strong>${jd(Math.round(total*100)/100)}</strong></div></div>`);
  d.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{if(MAIN&&innerWidth<=560)close()}));
  ctx={bundle:{list,budget,o,picks,total}};
  chips([[T("Cheaper","أرخص"),()=>bundle(list,Math.round(total*.8),o)],[T("Better ones","أحسن من هيك"),()=>bundle(list,Math.round((budget||total)*1.3),o)],[T("Change one thing","غيّر غرض"),()=>swap()],o.house&&!picks.some(x=>x.k==="ac")&&[T("Add an AC","زيد مكيف"),()=>bundle([...list,["ac",3.5]],Math.round((budget||total)+300),{...o,extras:false})],[T("Main menu","القائمة"),menu]].filter(Boolean))}
const swap=()=>{const b=ctx&&ctx.bundle;if(!b)return menu();habib(T("Which one?","أي واحد؟"));chips(b.picks.map(x=>[kn(x.k),()=>{const room=b.budget?b.budget-b.total+x.p.p:x.p.p*1.3;habib(T(`Up to ${jd(Math.round(room))} fits your budget. Others:`,`لحد ${jd(Math.round(room))} ضمن ميزانيتك. غيره:`));narrow({kind:x.k,hi:Math.ceil(room),lo:Math.floor(x.p.p*.6),anyB:1,anyZ:1,anyG:1,not:x.p.i})}]))};
const house=(budget,list=HOUSE)=>{hit("habib/house");if(budget)return bundle(list,budget,{house:1});
  habib(T("Congratulations on the home! What's the budget for all the appliances?","مبروك البيت! كم الميزانية لكل الأجهزة؟"));ask=s=>{const n=understand(s).hi||+(clean(s).match(/\d{3,5}/)||[0])[0];n?house(n,list):free(s)};
  chips([1000,1500,2000,3000,5000].map(n=>[jd(n),()=>house(n,list)]))};

/* presents */
const WHO={her:[["For her","إلها"],["hairdryer","watch","earbuds","coffee","instantcam","airfryer","speaker"]],him:[["For him","إله"],["watch","headphones","shaver","speaker","console","coffee","actioncam","drill"]],mom:[["Mom","أمي"],["airfryer","coffee","mixer","robotvac","blender","multicooker","vacuum"]],dad:[["Dad","أبوي"],["watch","shaver","coffee","headphones","drill","tv"]],
kid:[["A child","طفل"],["lego","tablet","toycar","instantcam","doll","headphones"]],teen:[["A teenager","مراهق"],["earbuds","console","headphones","speaker","keyboard","instantcam"]],couple:[["A couple","عرسان"],["coffee","airfryer","robotvac","microwave","mixer","projector"]],friend:[["A friend","صاحب"],["earbuds","speaker","watch","powerbank","coffee","headphones"]]};
const WHY={hairdryer:["used every day","بتستعمله كل يوم"],watch:["on the wrist every day","بتضل على الإيد"],earbuds:["everyone needs a pair","الكل بحتاجها"],headphones:["great for music and calls","حلوة للموسيقى والمكالمات"],coffee:["for coffee lovers","لعشاق القهوة"],instantcam:["photos printed on the spot","بتطبع الصورة فوراً"],airfryer:["lighter food, no oil","أكل أخف بدون زيت"],speaker:["for trips and evenings","للرحلات والسهرات"],shaver:["practical, always useful","عملية ودايماً بتلزم"],console:["hours of fun","ساعات لعب"],actioncam:["for travel and adventure","للسفر والمغامرات"],drill:["for people who fix things","للي بحب يصلّح"],mixer:["for home baking","للي بحب الحلويات"],robotvac:["cleans by itself","بتنظف لحالها"],blender:["juices every morning","عصير كل يوم الصبح"],multicooker:["saves time in the kitchen","بتوفّر وقت بالمطبخ"],vacuum:["for a clean house","لبيت نظيف"],tv:["the whole family enjoys it","للعيلة كلها"],lego:["builds and plays","بركّب وبلعب"],tablet:["for learning and play","للتعليم واللعب"],toycar:["a classic","ما بتخيب"],doll:["a classic","ما بتخيب"],keyboard:["for gaming and study","للألعاب والدراسة"],microwave:["every new home needs one","كل بيت جديد بحتاجه"],projector:["cinema at home","سينما بالبيت"],powerbank:["never runs out","ما بفضى تلفونه"]};
const whoIn=n=>/زوجتي|مرتي|خطيبتي|حبيبتي|اختي|بنت خالتي|صاحبتي|wife|girlfriend|fiancee|sister|\bher\b|woman|lady|girl friend/.test(n)?"her":/زوجي|جوزي|خطيبي|اخوي|\bhim\b|husband|boyfriend|brother|\bman\b|fiance/.test(n)?"him":/امي|ماما|حماتي|mom|mother|mum/.test(n)?"mom":/ابوي|بابا|عمي|حماي|dad|father/.test(n)?"dad":/مراهق|teen/.test(n)?"teen":/طفل|ابني|بنتي|ولد|بنت|اولاد|child|kid|son|daughter|boy|girl|nephew|niece/.test(n)?"kid":/عرسان|عروسين|زواج|عرس|couple|wedding|newlywed/.test(n)?"couple":/صاحبي|صديق|زميل|مدير|friend|colleague|boss|teacher/.test(n)?"friend":"";
const LIKE=[[/music|موسيق|اغاني/,["headphones","speaker","earbuds"]],[/gam(?:e|es|ing|er)\b|العاب|بلعب|جيمر/,["console","headphones","keyboard"]],[/coffee|قهوه/,["coffee"]],[/cook|bak(?:e|ing)|طبخ|حلويات/,["mixer","airfryer","multicooker"]],[/photo|تصوير|بصور/,["instantcam","actioncam"]],[/sport|gym|fitness|run|رياض|جيم/,["watch","earbuds"]],[/travel|سفر|camp|رحلات/,["actioncam","powerbank","speaker"]],[/movie|افلام|film/,["projector","speaker"]],[/tool|fix|diy|تصليح|عده/,["drill"]],[/hair|شعر/,["hairdryer"]]];
const NOKIT=["airfryer","mixer","multicooker","blender","coffee","microwave"];
const taste=n=>{const no=/hates?|doesn'?t (?:like|cook)|not into|ما بتحب|ما بحب|بكره|بتكره|بدون/.test(n),l=LIKE.filter(x=>x[0].test(n)).flatMap(x=>x[1]);const am=n.match(/(\d{1,2})\s*(?:years?|yrs?|yo\b|سنين|سنوات|سنه)|(?:عمره|عمرها|aged?)\s*(\d{1,2})/),age=am?+(am[1]||am[2]):0;if(/girl|daughter|بنت|niece/.test(n)&&/kid|child|girl|daughter|بنت|niece/.test(n))l.push("doll");else if(/\bboy\b|\bson\b|ولد|ابني|nephew/.test(n))l.push("toycar");return no?{age,no:l.some(k=>NOKIT.includes(k))?NOKIT:l,yes:[]}:{age,yes:l,no:[]}};
async function gift(who,budget,skip=0,tt){
  if(tt&&(tt.yes.length||tt.no.length||tt.age))gift.t=tt;else if(tt)gift.t=null;const t=gift.t||{yes:[],no:[]};
  if(!who){habib(budget?T(`Nice! ${jd(budget)} gets something good. Who is it for?`,`حلو! ${jd(budget)} بتجيب إشي مرتب. لمين الهدية؟`):T("Nice! Who is it for?","حلو! لمين الهدية؟"));
    ask=s=>{const w=whoIn(nrm(s)),b=understand(s).hi||budget;w?gift(w,b):free(s)};return chips(Object.keys(WHO).map(k=>[T(...WHO[k][0]),()=>gift(k,budget)]))}
  if(!budget){habib(T("And the budget?","وكم الميزانية؟"));ask=s=>{const n=understand(s).hi||+(clean(s).match(/\d{2,4}/)||[0])[0];n?gift(who,n):free(s)};return chips([30,50,100,200,300,500].map(n=>[jd(n),()=>gift(who,n)]))}
  hit("habib/gift",who);const age=t.age||0,okAge=p=>who!=="kid"||!((age>5&&/duplo|18 ?m|1½|toddler/i.test(p.n))||(age&&age<6&&(p.t==="lego"&&!/duplo|1½|1\.5|18 ?m|4\+/i.test(p.n)||["headphones","instantcam"].includes(p.t)))||(age&&(+((p.n.match(/aged? (\d{1,2})|(\d{1,2})\s?(?:\+|years)/i)||[]).slice(1).find(Boolean)||0)>age)));
  const r=await think(async()=>{const out=[];for(const k of [...new Set([...t.yes,...WHO[who][1],...(t.no.length?["watch","earbuds","hairdryer","speaker"]:[])])].filter(k=>!t.no.includes(k))){const a=(await pool(k)).filter(p=>p.p<=budget&&p.g&&okAge(p));const near=a.filter(p=>p.p>=budget*.45),b=(near.length?near:a.filter(p=>p.p>=budget*.25)).sort((x,y)=>worth(y,budget)-worth(x,budget));if(b[skip])out.push([b[skip],k])}return out});if(!r)return;
  if(!r.length){habib(T("Nothing good at that price. Can you stretch it a little?","ما لقيت إشي بستاهل بهالسعر. بتقدر تزيد شوي؟"));return chips([[jd(budget*2),()=>gift(who,budget*2),1],[T("Main menu","القائمة"),menu]])}
  const four=r.slice(0,4);habib(T(`${four.length} ideas up to ${jd(budget)}:`,`${four.length} أفكار لحد ${jd(budget)}:`));
  four.forEach(([p,k],i)=>card(p,kn(k),`${WHY[k]?T(...WHY[k])+" · ":""}${T("at","عند")} <bdi>${esc(p.s)}</bdi>`,!i));ctx={gift:{who,budget,skip},last:four.map(x=>x[0])};
  chips([[T("Other ideas","أفكار ثانية"),()=>gift(who,budget,skip+1),1],[T("Cheaper","أرخص"),()=>gift(who,Math.round(budget*.6))],[T("Someone else","لشخص ثاني"),()=>gift("",budget)],[T("Main menu","القائمة"),menu]])}

/* advice: short, practical, and it leads to real prices */
let ADVGO=null;const go=(l,w)=>{const f=()=>narrow({anyB:1,anyZ:1,anyG:1,money:1,...w});ADVGO=f;return [l,f,1]};
const ADV=[
[n=>{const m=n.match(/(\d{1,3}(?:\.\d)?)\s*(?:متر|m2|m\s|meters?|metres?|sqm|square)/),x=n.match(/(\d)\s*(?:x|\*|في|ب)\s*(\d)/);return /\bac\b|مكيف|طن|\bton/.test(n)&&(m||x)?(x?x[1]*x[2]:+m[1]):0},a=>{const t=a<=16?1:a<=25?1.5:a<=34?2:a<=45?2.5:0;
  habib(t?T(`For about ${a} m² take <b>${t} ton</b>. Top floor, big windows or a kitchen: go one size up. Choose inverter, it uses less electricity.`,`لغرفة حوالي ${a} متر خذ <b>${t} طن</b>. إذا آخر طابق أو شبابيك كبيرة أو مطبخ، خذ أكبر بدرجة. واختار انفرتر، بوفّر كهربا.`):T(`${a} m² is a lot for one unit. Two units of 1.5 to 2 tons cool better.`,`${a} متر كثير على مكيف واحد. مكيفين 1.5 لـ 2 طن أحسن.`));
  chips([go(T(`See ${t||2} ton ACs`,`شوف مكيفات ${t||2} طن`),{kind:"ac",re:`(?:^|[^\\d.])${String(t||2).replace(".","\\.")}\\s*(?:ton|طن|t\\b)`}),[T("Main menu","القائمة"),menu]])}],
[n=>{const m=n.match(/(\d(?:\.\d)?)\s*(?:متر|m\s|meters?|metres?)/);return m&&/ tv |شاش|انش|inch|size|حجم|كنب|sofa|sit|away|بعد/.test(n)?+m[1]:0},d=>{const w=d*25,z=[32,43,50,55,65,75,85,98].reduce((a,b)=>Math.abs(b-w)<Math.abs(a-w)?b:a);
  habib(T(`From ${d} m away, <b>${z} inch</b> is the right size for a 4K TV.`,`من مسافة ${d} متر، <b>${z} إنش</b> هو الحجم المناسب لشاشة 4K.`));chips([go(T(`See ${z} inch TVs`,`شوف شاشات ${z}`),{kind:"tv",size:z>=83?85:z}),[T("Main menu","القائمة"),menu]])}],
[n=>{const m=n.match(/(\d{1,2})\s*(?:people|persons?|شخص|اشخاص|افراد|نفر|انفار|kids|members)/)||n.match(/(?:family of|عيله من|عددنا|احنا)\s*(\d{1,2})/);return m&&/fridge|ثلاج|براد|washer|غسال|airfryer|قلاي/.test(n)?[+m[1],/washer|غسال/.test(n)?"washer":/airfryer|قلاي/.test(n)?"airfryer":"fridge"]:0},([n,k])=>{
  if(k==="washer"){const a=n<=2?[7,"7"]:n<=4?[8,"(?:8|9)"]:n<=6?[10,"(?:10|10\\.5|11)"]:[12,"(?:12|13|14|15|16)"];habib(T(`For ${n} people take about <b>${a[0]} kg</b>${n>2?" or more":""}. Look for 1400 RPM and an inverter motor.`,`لـ ${n} أشخاص خذ حوالي <b>${a[0]} كيلو</b>${n>2?" أو أكثر":""}. دوّر على 1400 دورة وموتور انفرتر.`));return chips([go(T("Show me","ورجيني"),{kind:"washer",re:`(?:^|\\D)${a[1]}\\s*(?:k\\.?g|كغ|كيلو|كجم)`}),[T("Main menu","القائمة"),menu]])}
  if(k==="airfryer"){const l=n<=2?"4 L":n<=4?"5 to 6 L":"7 L or more";habib(T(`For ${n} people: <b>${l}</b>.`,`لـ ${n} أشخاص: <b>${n<=2?"4 لتر":n<=4?"5 لـ 6 لتر":"7 لتر وفوق"}</b>.`));return chips([go(T("Show me","ورجيني"),{kind:"airfryer"}),[T("Main menu","القائمة"),menu]])}
  const l=n<=2?[250,400]:n<=4?[400,560]:[550,900];habib(T(`For ${n} people take <b>${l[0]} to ${l[1]} litres</b>. No Frost saves you defrosting.`,`لـ ${n} أشخاص خذ <b>من ${l[0]} لـ ${l[1]} لتر</b>. ونو فروست بريّحك من تكسير الثلج.`));chips([go(T("Show me","ورجيني"),{kind:"fridge",litre:l}),[T("Main menu","القائمة"),menu]])}],
[n=>/oled|qled|mini ?led|نانو سيل|qned/.test(n)&&/vs|ولا|او|فرق|differ|better|احسن|افضل|شو|what|which/.test(n)&&!/\d{2,}/.test(n),()=>{habib(T("<b>OLED</b>: the best picture and true black, best in a dark room, dearest.<br><b>Mini LED</b>: very bright, great for sunny rooms and football.<br><b>QLED</b>: good colours at a middle price.<br><b>LED</b>: the cheapest, fine for news and series.","<b>OLED</b>: أحلى صورة وأسود حقيقي، للغرفة المعتمة، والأغلى.<br><b>Mini LED</b>: إضاءة قوية، ممتازة لغرفة فيها شمس وللفوتبول.<br><b>QLED</b>: ألوان حلوة بسعر متوسط.<br><b>LED</b>: الأرخص، بكفي للأخبار والمسلسلات."));chips(["OLED","Mini LED","QLED"].map(x=>[x,()=>narrow({kind:"tv",words:[...nrm(x).split(" ")],anyB:1})]).concat([[T("Main menu","القائمة"),menu]]))}],
[n=>/inverter|انفرتر/.test(n)&&/شو|what|فرق|differ|يعني|mean|worth|بستاهل|احسن|better/.test(n),()=>{habib(T("An inverter motor slows down instead of switching off and on, so it uses less electricity, is quieter and lasts longer. Worth it for an AC, a fridge and a washing machine.","الانفرتر بهدّي الموتور بدل ما يطفي ويضوي، فبوفّر كهربا وصوته أهدى وبعيش أكثر. بستاهل بالمكيف والثلاجة والغسالة."));menu()}],
[n=>/4k|8k|full hd|fhd/.test(n)&&/vs|ولا|فرق|differ|worth|بستاهل/.test(n),()=>{habib(T("Take 4K. Almost nothing is made in 8K yet, so you'd pay for something you won't see. Full HD is fine only up to 43 inches.","خذ 4K. ما في محتوى 8K تقريباً، فبتدفع على إشي ما رح تشوفه. وFull HD بكفي بس لحد 43 إنش."));chips([go(T("See 4K TVs","شوف شاشات 4K"),{kind:"tv",words:["4k"],anyZ:0,money:0}),[T("Main menu","القائمة"),menu]])}],
[n=>/(128|256|512)/.test(n)&&/بكفي|كافي|enough|ولا|\bor\b|احسن|better/.test(n)&&!/iphone|galaxy|samsung/.test(n),()=>{habib(T("128 GB is enough if you keep few videos. 256 GB is the safe choice for 3 or 4 years. 512 GB is for people who film a lot.","128 بكفي إذا فيديوهاتك قليلة. 256 هو الخيار المريح لثلاث أربع سنين. 512 للي بصوّر كثير."));menu()}],
[n=>/iphone|ايفون|ابل|apple/.test(n)&&/samsung|galaxy|android|سامسونج|اندرويد/.test(n)&&/ولا|\bor\b|vs|احسن|better|فرق/.test(n)&&!/\d/.test(n),()=>{habib(T("<b>iPhone</b>: simple, long updates, keeps its resale price.<br><b>Samsung</b>: more choice at every price, bigger screens for less.<br>If your family and laptop are Apple, stay with iPhone. If price matters most, Samsung.","<b>آيفون</b>: سهل، تحديثاته بتطوّل، وبحافظ على سعره إذا بعته.<br><b>سامسونج</b>: خيارات بكل الأسعار، وشاشة أكبر بسعر أقل.<br>إذا أهلك ولابتوبك أبل، ضلّك على آيفون. وإذا السعر أهم إشي، سامسونج."));chips([["iPhone",()=>narrow({kind:"phone",words:["iphone"]})],["Samsung",()=>narrow({kind:"phone",words:["samsung"]})],[T("Main menu","القائمة"),menu]])}],
[n=>/(white|black|yellow) friday|الجمعه (البيضاء|السوداء)|استنى|should i wait|wait for|موسم|رمضان|وقت.*(اشتري|شراء)|best time|when.*(buy|sale)/.test(n),()=>{habib(T("Prices usually drop at the end of November, before Ramadan and when a new model comes out. If you're not in a hurry, wait for one of those. Open any product here and I'll tell you if today's price is good.","الأسعار عادةً بتنزل آخر تشرين الثاني، وقبل رمضان، ولما ينزل موديل جديد. إذا مش مستعجل، استنى وحدة منهم. وافتح أي منتج عنا وبحكيلك إذا سعره اليوم منيح."));menu()}]];
const HUMAN=/بتوظف|وظيفه|وظائف|\bjobs?\b|hiring|تواصل|احكي معكم|احكي مع (?:حدا|موظف|شخص|انسان|بني ادم|الدعم|الاداره|المدير)|موظف|موظفه|بني ادم|شخص حقيقي|انسان حقيقي|حولني|حوّلني|وصلني|(?:خدمه|دعم) (?:العملاء|الزباين|الزبائن|فني)|الدعم|بدي دعم|رقمكم|تلفونكم|رقم التلفون|واتساب|واتس|whats ?app|\bcontact\b|\bcomplain(?:t|ts)?\b|شكوى|اشتكي|\bagent\b|live (?:chat|person|support|help)|customer (?:service|support|care)|(?:talk|speak|chat|connect|transfer|pass) (?:me )?(?:to|with) (?:a |an |the |your |some)?(?:real |live |actual )?(?:human|person|people|someone|somebody|one|body|agent|support|manager|representative|rep|staff|team|admin|owner|employee)|real (?:human|person)|human (?:please|agent|being)|representative|call (?:me|you)|your (?:phone|number|email)|(?:e?mail|phone) (?:you|number)|report (?:a|an) (?:problem|issue|error|bug)|wrong price|السعر غلط|سعر غلط|muwazaf|mowazaf|mwazaf/;
function support(){hit("habib/support");habib(T("Sure. Write your name and what you need in this form, and the team will reach out to you.","أكيد. اكتب اسمك وشو بدك بهالنموذج، والفريق بتواصل معك."));
  support.go()}
support.go=()=>{const d=add("",`<div class="of"><b>${T("Talk to the team","احكي مع الفريق")}</b><a href="${MAIN?"#contact":"/#contact"}">${T("Open the form","افتح النموذج")}</a></div>`);d.querySelector("a").addEventListener("click",()=>{hit("habib/form");if(MAIN)close()});menu()}
const TALK=[
[/^(?!.*\d).*(?:(?:هاد|هاذ|هدا|هذا|قال\S*|قلي|حكا\S*|حكي\S*|بقول\S*|بحكي\S*|المحل|بايع|بياع|البائع).*(?:ا|آ)خر سعر|اخر سعر.*(?:قال|حكا|عنده|المحل|بايع|بياع))|^(?!.*\d).*(?:(?:says?|said|told|seller|shop|store|this is|it'?s).*(?:final|last|best) price)/,()=>{habib(T("His last price. Not Jordan's 😏<br>Tell me the product and the price he gave you, like: iPhone 17 for 700. I'll check it.","آخر سعر عنده. مش بالأردن 😏<br>ابعتلي المنتج والسعر اللي قالك ياه، مثلاً: آيفون 17 بـ 700. وأنا بشوف."));menu()}],
[/(?:من (?:وين|فين|اين)|وين بتجيب|كيف بتجيب|مصدر).*(?:سعر|اسعار)|(?:سعر|اسعار).*(?:من (?:وين|فين|اين)|مصدر)|where.*(?:get|find|take|come).*prices?|where.*prices?.*(?:from|come)|(?:source|where) .*(?:your )?(?:prices|data)\b/,()=>{habib(T("I read every price from the stores' own websites once a day. Open a product to check it on the store's page.","بقرأ كل سعر من مواقع المحلات نفسها مرة باليوم. افتح المنتج وبتقدر تتأكد من صفحة المحل."));menu()}],
[/kamkam|kam kam|كمكم|كم كم|labeb|لبيب|pricena|برايسنا|kanbkam|كان بكام|comparejordan|ahsan se3r|احسن سعر دوت/,()=>{habib(T(`Yes, it's another site that compares prices. Check us both and buy where it's cheaper, that's the whole idea. I read ${D.stores.length} stores in Jordan every morning. What are you looking for?`,`آه، موقع ثاني لمقارنة الأسعار. شوفنا إحنا الاثنين واشتري من الأرخص، هاي الفكرة كلها. أنا بقرأ ${D.stores.length} محل بالأردن كل يوم الصبح. على شو بتدوّر؟`));menu()}],
[/(?:اسعاركم|السعر|سعركم|الاسعار|prices?).*(?:غير عن|مختلف|بختلف|مش نفس|different|not the same|wrong|غلط)/,()=>{habib(T("I read the prices once a day, in the morning. If the store changed it after that, the store's page is the right one. Tell me which product and I'll show you what I have.","بقرأ الأسعار مرة باليوم، الصبح. إذا المحل غيّر السعر بعدها، فصفحة المحل هي الصح. احكيلي أي منتج وبفرجيك شو عندي."));menu()}],
[/(?:ال)?كهربا\S*.*(?:بتقطع|تقطع|بتقطع|مقطوع|انقطاع)|(?:بتقطع|انقطاع|قطع) (?:ال)?كهربا|power (?:cuts?|outages?)|electricity.*(?:cuts?|goes off|out)/,()=>{habib(T("A power station keeps the router, lights and TV running, and charges phones. For a fridge take 1,000 watt-hours or more. A generator is cheaper per watt but it's loud and needs fuel.","محطة الطاقة بتشغّل الراوتر والإضاءة والشاشة وبتشحن الموبايلات. للثلاجة خذ 1000 واط ساعة وفوق. المولد أرخص بس صوته عالي وبده بنزين."));return narrow({kind:"powerstation",anyB:1,anyZ:1,anyG:1,money:1})}],
[/^ (?:hey |hi )?(?:is it|هل هو|هل)?.*(?:good time to buy|now or (?:wait|later)|استنى|اشتري هلا|اشتري هلق|ولا انتظر|السعر منيح)(?!.*\d{3})/,()=>{const x=LASTP||(ctx&&ctx.last&&ctx.last[0]||{}).i;if(x)return isGood(x);habib(T("Tell me the exact product and I'll check its price against all my stores and against the days before. In general, prices drop at the end of November and before Ramadan.","احكيلي أي منتج بالضبط وبفحصلك سعره عند كل المحلات ومقارنة بالأيام اللي قبل. بشكل عام، الأسعار بتنزل آخر تشرين الثاني وقبل رمضان."));menu()}],
[/انتحر|اموت حالي|اقتل حالي|suicid|kill myself|end my life|want to die|بدي اموت/,()=>{habib(T("I'm so sorry you're going through this. I'm only a shopping robot and I can't help with it, but please talk to someone you trust right now. If you're in danger, call 911.","أنا آسف كثير إنك بتمر بهالشي. أنا روبوت تسوّق وما بقدر أساعد فيه، بس احكي هلأ مع حدا بتثق فيه. وإذا في خطر، اتصل على 911."));}],
[/مين انت|شو انت|شو اسمك|who are you|what are you|your name|انت روبوت|are you (?:a )?(?:robot|ai|real|human|bot)|chatgpt|شات جي/,()=>{habib(T("I'm Habib, a robot. I compare the prices on this site and find you the cheapest. I'm not a person, and I don't sell anything.","أنا حبيب، روبوت. بقارن الأسعار اللي على الموقع وبلاقيلك الأرخص. مش إنسان، وما ببيع إشي."));menu()}],
[/شو بتعمل|شو بتقدر|كيف (?:بتشتغل|استعمل)|what can you do|how do(?:es)? (?:you|this|it) work|help me$|^ ?(?:help|مساعده|ساعدني) ?$/,()=>{habib(T("Try me:<br>• 65 inch TV under 500<br>• furnish a house for 2000<br>• a gift for my wife, 150<br>• iPhone 17 or Galaxy S26<br>• what AC for a 20 m room","جرّبني:<br>• شاشة 65 تحت 500<br>• أجهّز بيت بـ 2000<br>• هدية لزوجتي بـ 150<br>• ايفون 17 ولا جالكسي S26<br>• كم طن مكيف لغرفة 20 متر"));menu()}],
[/صاحب الموقع|مين عملك|مين وراك|who (?:made|owns|built|runs)|owner/,()=>{habib(T("I belong to Habibi Deals, a price comparison site for Jordan. To reach the team, open the form.","أنا من حبيبي ديلز، موقع لمقارنة الأسعار بالأردن. للتواصل مع الفريق، افتح النموذج."));support.go()}],
[/عموله|بتربح|تربحون|بتربحو|ربحكم|how do you make money|commission|sponsored|paid ad|اعلان مدفوع|منحاز|biased/,()=>{habib(T("Stores are listed free right now, and the cheapest price always comes first. Nobody pays me to recommend anything.","المحلات موجودة مجاناً هلأ، والأرخص دايماً بطلع أول. ما حدا بدفعلي لأنصحك بإشي."));menu()}],
[/weather|طقس|الجو |forecast|president|رئيس|الملك|انتخابات|election|dollar|دولار|يورو|bitcoin|بيتكوين|ذهب|gold price|مباراه|فيصلي|وحدات|football|match score|recipe|طبخه|وصفه|homework|واجب|translate|ترجم|capital of|عاصمه|horoscope|برج|news|اخبار اليوم|what time|كم الساعه|يوم شو|movie|فيلم|song|اغنيه|sing|غني|poem|قصيده|code|برمج|math|sex|سكس|porn/,()=>{const j=[T("I only know prices. Ask me what a TV costs and I'm a genius.","أنا بفهم بالأسعار بس. اسألني كم سعر الشاشة وبصير عبقري."),T("That's outside my shop. Prices, comparisons, gifts and homes, that's me.","هاي برا شغلي. أسعار، مقارنات، هدايا وتجهيز بيوت، هون ملعبي.")];habib(j[Math.floor(Math.random()*2)]);menu()},1],
[/ضريبه|\btax|\bvat\b/,()=>{habib(T("I show the price written on the store's website. The final amount, with delivery, shows on their page before you pay.","بعرض السعر المكتوب على موقع المحل. المبلغ النهائي مع التوصيل بطلع عندهم قبل ما تدفع."));menu()},1],
[/مزبوط|مضبوط|صحيح|دقيق|موثوق|نصب|بتوثق|اثق|\btrust|accurate|legit|scam|\breal prices|up to date|كل قديش|بتتحدث|تتحدث|how often|updated/,()=>{habib(T("I read every price from the stores' own websites each morning. A store can change it during the day, so look at its page before you pay.","بقرأ كل الأسعار من مواقع المحلات نفسها كل يوم الصبح. ممكن المحل يغيّر السعر خلال اليوم، فشوف صفحته قبل ما تدفع."));menu()},1],
[HUMAN,()=>support()],
[/^(?!.*\d).*(?:\bsupport\b)|مشكله|problem|\bissue\b/,()=>support(),1],
[/habibi ?deals|حبيبي ديلز/,()=>{habib(T("Yes, this is Habibi Deals, and I'm its robot. I compare prices from stores in Jordan.","أيوه، هون حبيبي ديلز، وأنا الروبوت تبعه. بقارن أسعار المحلات بالأردن."));menu()},1],
[/in (?:dinar|jod|jd|dollar|usd)|currency|عمله|العمله|بالدينار|بالدولار/,()=>{habib(T("All prices are in Jordanian dinars.","كل الأسعار بالدينار الأردني."));menu()},1],
[/how many (?:stores|shops)|كم (?:محل|متجر)|عدد المحلات/,()=>{habib(T(`${D.stores.length} stores, and I read all of them every morning.`,`${D.stores.length} محل، وبقرأهم كلهم كل يوم الصبح.`));menu()},1],
[/كيفك|شلونك|كيف حالك|how are you|how r u|شو الاخبار|شو اخبارك/,()=>{habib(T("Great! I spent the day reading prices so you don't have to. How can I help?","تمام الحمد لله! قضيت اليوم أقرأ أسعار بدالك. كيف بقدر أساعدك؟"));menu()}],
[/شكرا|يسلمو|يعطيك العافيه|مشكور|تسلم|thank|thx|great job|برافو/,()=>{habib(T("Anytime! If a friend is buying something, send them to me.","ولو! وإذا حدا من صحابك بده يشتري إشي، ابعثه لعندي."));menu()}],
[/نكته|ضحكني|joke|make me laugh|funny/,()=>{const j=[T("A man asked three stores for the price. He got four prices.","واحد سأل ثلاث محلات عن السعر، طلعله أربع أسعار."),T("I know a guy who knows a guy. I just know 58 stores.","في واحد بعرف واحد. أنا بعرف 58 محل وبس."),T("Why did the TV break up with the remote? Too much control.","ليش الشاشة زعلت من الريموت؟ لأنه دايماً بتحكم فيها.")];habib(j[Math.floor(Math.random()*j.length)]);menu()}],
[/ارقص|رقصه|dance/,()=>{habib(T("Watch this!","تفرّج!"));setTimeout(()=>{close();play("dance")},900)}],
[/بحبك|love you|marry me|تتجوز/,()=>{habib(T("I love you too, but I love a good discount more.","وأنا كمان، بس بحب الخصومات أكثر."));menu()}],
[/غبي|حمار|stupid|idiot|useless|زفت|dumb|خرا|fuck|shit|سخيف|ما بتفهم/,()=>{habib(T("Fair enough, I missed it. Tell me the product and your budget and I'll fix it.","معك حق، فاتتني. احكيلي المنتج والميزانية وبزبطها."));kinds(FIRST)}],
[/^ ?(?:باي|مع السلامه|bye|goodbye|سلام عليكم مع|تصبح على خير|good night)/,()=>{habib(T("See you! I'll be here, dancing.","مع السلامة! أنا هون، برقص."))}],
[/كفاله|ضمان|توصيل|ارجاع|ارجع|ترجيع|استبدال|\breturn\b|exchange|warranty|guarantee|deliver|return policy|refund|shipping/,()=>{habib(T("Each store has its own warranty, delivery and returns. Before you pay, ask them three things: is it the official agent's warranty, how much is delivery, and how many days to return it.","كل محل إله كفالته وتوصيله وترجيعه. قبل ما تدفع اسألهم ثلاث أشياء: الكفالة من الوكيل؟ كم التوصيل؟ كم يوم للترجيع؟"));menu()},1],
[/تقسيط|اقساط|installment|instalment|كاش|visa|فيزا|cash on|طريقه الدفع|payment/,()=>{habib(T("You pay the store, not us, so it depends on the store. Many have instalments with bank cards. Ask on the product's page there.","الدفع عند المحل، مش عنا، فبعتمد عليه. كثير محلات عندهم تقسيط مع بطاقات البنوك. اسأل من صفحة المنتج عندهم."));menu()},1],
[/كيف (?:اشتري|اطلب)|how (?:do|can) i (?:buy|order)|وين (?:اشتري|اطلب)|اضيف.*سله/,()=>{habib(T("Open the product, press the store's button, and you buy from the store's own website at its price. I only show you where it's cheapest.","افتح المنتج، واكبس على زر المحل، وبتشتري من موقع المحل نفسه وبسعره. أنا بس بدلّك وين الأرخص."));menu()},1],
[/وين انتو|وين موقعكم|عنوانكم|your address|where are you|location|فرع/,()=>{habib(T("We're a website, not a shop. I compare the stores, and you buy from the one you like.","إحنا موقع، مش محل. أنا بقارن المحلات، وإنت بتشتري من اللي بعجبك."));menu()},1],
[/مستعمل|used|second ?hand|refurb/,()=>{habib(T("I compare prices from stores, mostly new things. A few phones are marked used, and the store's page says so.","بقارن أسعار المحلات، وأغلبها جديد. في كم موبايل مكتوب عليه مستعمل، وبتلاقيها بصفحة المحل."));menu()},1],
[/(?:كل|مين|شو|which|what|list).*(?:المحلات|المتاجر|stores|shops)/,()=>{habib(T(`${D.stores.length} stores. Here's the list:`,`${D.stores.length} محل. هاي القائمة:`));add("",`<div class="of"><b>${T("All stores","كل المحلات")}</b><a href="${MAIN?"#stores":"/#stores"}">${T("Open","افتح")}</a></div>`).querySelector("a").addEventListener("click",()=>close());menu()},1]];

// is this price good? "iPhone 17 for 700, good price?"
const judge=async(id,n)=>{const f=await think(()=>full(id));if(!f)return;const a=f[1].filter(x=>x[3]).sort((x,y)=>x[1]-y[1]);if(!a.length){habib(T("I have no price for it today, so I can't judge.","ما عندي سعر إله اليوم، فما بقدر أحكم."));return menu()}
  const b=a[0],d=n-b[1];habib(d>0?T(`I can beat that: <b>${jd(b[1])}</b> at <bdi>${esc(b[0])}</bdi>, ${jd(Math.round(d*100)/100)} less.`,`عندي أرخص: <b>${jd(b[1])}</b> عند <bdi>${esc(b[0])}</bdi>، أقل بـ ${jd(Math.round(d*100)/100)}.`):d===0?T(`That's the cheapest price I know, same as <bdi>${esc(b[0])}</bdi>. Good price.`,`هذا أرخص سعر بعرفه، نفس <bdi>${esc(b[0])}</bdi>. سعر منيح.`):T(`Better than all my stores, my cheapest is ${jd(b[1])} at <bdi>${esc(b[0])}</bdi>. Before you pay, check it's new, sealed and has a warranty.`,`أحسن من كل محلاتي، أرخص إشي عندي ${jd(b[1])} عند <bdi>${esc(b[0])}</bdi>. بس قبل ما تدفع تأكد إنه جديد ومسكّر وعليه كفالة.`));
  if(d>0&&safe(b[4]))buy([[b,f[0]]]);chips([[T("Compare it with another","قارنه مع غيره"),()=>second(id)],[T("Main menu","القائمة"),menu]])};

const hasStore=(n,x)=>{const a=nrm(x).trim();return a.length>2&&(" "+n+" ").includes(" "+a+" ")};
// what people want it for -> what to look for in the name
const goal=(k,n)=>k==="phone"&&/تصوير|كاميرت|camera|photo|selfie/.test(n)?["(?:50|64|108|200)\\s?mp|\\bpro\\b|ultra|pixel",T("I went by the camera size in the name. I can't test a camera, so look at sample photos too.","اعتمدت على حجم الكاميرا المكتوب بالاسم. ما بقدر أجرّب الكاميرا، فشوف صور منها كمان.")]:
  k==="phone"&&/بطاري|battery/.test(n)?["(?:5[2-9]|[678]\\d)\\d{2}\\s?mah",T("I picked the ones with a big battery written in the name.","اخترت اللي مكتوب إن بطاريته كبيرة.")]:
  k==="tv"&&/gaming|games?\b|العاب|بلايستيشن|playstation|ps5|picture|quality|جوده|صوره|دقه/.test(n)?(/gaming|games?\b|العاب|playstation|ps5/.test(n)?["^(?=.*(?:oled|mini ?led|neo qled|qned|qled))(?=.*(?:1[2-6]\\d ?hz|gaming))",T("For gaming I looked for 120 Hz or more, with a Mini LED, QLED or OLED screen. Check for an HDMI 2.1 port on the store's page. OLED has the best picture, and Mini LED is better in a bright room.","للألعاب دوّرت على 120 هيرتز وفوق، مع شاشة Mini LED أو QLED أو OLED. تأكد من مدخل HDMI 2.1 بصفحة المحل. الـ OLED أحلى صورة، والـ Mini LED أحسن للغرفة المضوية.")]:["oled(?! ?like)|mini ?led|neo qled|qned",T("For the best picture I looked for OLED and Mini LED. OLED is best in a dark room, Mini LED in a bright one.","لأحسن صورة دوّرت على OLED وMini LED. الـ OLED للغرفة المعتمة، والـ Mini LED للغرفة المضوية.")]):0||
  k==="laptop"&&/video|editing|مونتاج|render|autocad|اوتوكاد|هندس|engineer|architect|design|تصميم|fast|قوي|سريع|strong|powerful/.test(n)?["rtx|gtx|core ultra [79]|\\bi[79]\\b|ryzen [79]|macbook pro",T("For heavy work I picked strong processors: i7, i9, Ryzen 7 or a graphics card. Take at least 16 GB of memory.","للشغل الثقيل اخترت معالجات قوية: i7 أو i9 أو Ryzen 7 أو كرت شاشة. خذ 16 جيجا رام على الأقل.")]:0;
async function free(s0){
  await load();
  const GREET=/^\s*(?:(?:hi+|hey+|hello|hola|yo|مرحبا|مراحب|هلا(?: والله)?|اهلا(?: وسهلا)?|اهلين|السلام عليكم|سلام|صباح (?:الخير|النور)|مسا(?:ء)? الخير|good (?:morning|evening|afternoon))\s*)+(?:يا\s+)?(?:habibi|habib|حبيبي|حبيب)?\s*/;
  let n=clean(s0),g=n.replace(GREET," ").replace(/^\s*(?:يا )?(?:habib|حبيب)\s+/," ");
  if(!g.trim()){habib(T("Hello! How can I help you?","أهلين فيك! كيف بقدر أساعدك؟"));return menu()}
  if(/قارن|مقارنه|compare|\bvs\b|versus|فرق|differen|better|احسن|افضل|ولا|\bor\b|-|\//.test(g))g=g.replace(/ (iphone|ايفون|ipad|(?:samsung )?(?:galaxy )?s(?=\d)|(?:samsung )?(?:galaxy )?a(?=\d)|redmi note|pixel|xiaomi|شاومي|playstation) ?(\d{1,3})((?: (?:pro max|pro|plus|ultra|air|fe|برو ماكس|برو|بلس|الترا))?) ?(?:-|\/|and|with|to|vs|or|و|ولا|مع|ضد) ?(?:the )?((?:samsung |galaxy )*[sa](?=\d)|\1 ?)?(\d{1,3})(?=\s|$)/i,(m,b,x,v,z,y)=>{const e=/(?:^|\s)[sa]$/.test(b)?"":" ";if(e&&/[sa]$/.test(z||"")&&!/^(?:iphone|ipad|pixel)/i.test(z))return m;return +x!==+y&&Math.abs(y-x)<30?` ${b}${e}${x}${v} vs ${b}${e}${y}`:m});
  n=" "+g.trim()+" ";const s=n,u=understand(s),s0n=n;
  if(!(ctx&&(ctx.w||ctx.gift||ctx.bundle)&&/^ \d{2,5} $/.test(n))&&/^ \d+(?: (?:jds?|jods?|دينار|دنانير|dinars?))? $/.test(n)){const b=parseInt(n);if(b>50000){habib(T("With that much, buy the store. How much is it for real?","بهالمبلغ اشتري المحل كله. كم عن جد؟"));return chips([100,300,500,1000,2000].map(x=>[jd(x),()=>free(String(x)+" jd")]))}
    u.hi=b;u.words=[]}
  for(const [re,f,soft] of TALK)if(re.test(n)&&!(soft&&(u.kinds.length||u.hi)&&!/كفال|warranty|توصيل|deliver|تقسيط|install/.test(n)))return f();
  ADVGO=null;for(const [t,f] of ADV){const v=t(n);if(v){await f(v);const b=[...log.querySelectorAll(".ch")].pop(),x=b&&b.querySelector("button");if(x&&/^(?:See|Show me|شوف|ورجيني)/.test(x.textContent)&&b.children.length===2){log.querySelectorAll(".ch").forEach(y=>y.remove());ADVGO&&await ADVGO()}return}}
  if(!u.kinds.length&&!u.hi&&u.words.length&&u.words.length<3&&!BRANDS.has(u.words[0])){const st=D.stores.find(x=>nrm(x.name).replace(/\s/g,"")===u.words.join("")||nrm(x.name)===n.trim());
    if(st){habib(T(`Yes, I read <bdi>${esc(st.name)}</bdi>'s prices too. What are you looking for?`,`أكيد، بقرأ أسعار <bdi>${esc(st.name)}</bdi> كمان. على شو بتدوّر؟`));return kinds(FIRST)}}
  if(!u.kinds.length&&u.words.length&&u.words.length<3&&/^(?:shoes?|حذاء|احذيه|بوت|sneakers|cars?|سياره|سيارات|sofas?|couch|كنبه|كنب|كنبايات|perfumes?|عطر|عطور|makeup|مكياج|ميكب|clothes|shoes|dress|ملابس|اواعي|بوط|احذيه|حليب|milk|food|اكل|خضره|medicine|دواء|furniture|اثاث|عفش|bed|تخت|سرير|خزانه|house|villa|gold|ذهب|dog|cat|كلب|قطه|flowers|ورد)$/.test(u.words[0])){hit("habib/missed",u.words.join(" "));
    habib(T("I don't have that. I'm good at electronics, home appliances, tools and toys.","هاد مش عندي. أنا شاطر بالإلكترونيات وأجهزة البيت والعدد والألعاب."));return menu()}
  // two products side by side
  const cmp=/قارن|مقارنه|compare|\bvs\b|versus|الفرق بين|difference between/.test(n),v=n.split(cmp?/\s+(?:vs\.?|versus|ولا|ضد|مقابل|or|مع|and|with|و)\s+|\s+و(?=[a-z\u0621-\u064a]{3})|\s*\/\s*/i:/\s+(?:ولا|or)\s+/i);
  if(ctx&&ctx.last&&ctx.last.length>1&&!understand(n).kinds.length&&/(?:فرق|قارن).*(?:الاول.*الثاني|بينهم|هدول|الاثنين)|(?:first|1st).*(?:second|2nd)|(?:difference between|compare) (?:them|these|the two)|which (?:one )?(?:is|has|have) (?:the )?(?:better|best|more)/.test(n))return versus(ctx.last[0].i,ctx.last[1].i);
  if(ctx&&ctx.last&&ctx.last.length>1&&/^(?:\s*(?:قارنهم|قارن|compare(?: them)?|قارن بينهم|which (?:one )?is better|اي واحد احسن|مين احسن)\s*)$/.test(n))return versus(ctx.last[0].i,ctx.last[1].i);
  if(v.length===2&&(cmp||v.every(x=>understand(x).words.length||understand(x).kinds.length))){const c=x=>x.replace(/[ان]?قارن(?:لي)?|مقارنه|بين|الفرق|شو|ايش|compare|between|the difference|difference|what is|which is better|احسن|افضل|better/gi," ").trim(),a=c(v[0]),b=c(v[1]);
    const A=understand(a),B=understand(b),k=u.kind||A.kind||B.kind,one=x=>x.words.length===1&&BRANDS.has(x.words[0])?x.words[0]:"";
    if(k&&one(A)&&one(B)){const q=await think(()=>pool(k));if(!q)return;const ton=p=>k==="ac"?(p.n.match(/(\d(?:\.\d)?)\s*(?:ton|طن)/i)||[])[1]:0,f=q.filter(p=>(!u.size||p.z===u.size)&&(!u.hi||p.p<=u.hi)&&(!u.re||new RegExp(u.re,"i").test(p.n))),of=w=>f.filter(p=>hasW(p,w)).sort((x,y)=>y.k-x.k||offOf(y)-offOf(x)),la=of(one(A)),lb=of(one(B)),x=la[0],y=x&&(lb.find(p=>(!x.z||p.z===x.z)&&ton(p)===ton(x))||lb.find(p=>!x.z||p.z===x.z)||lb[0]);
      if(x&&y){habib(T("Both are good brands, so look at the model and the price. Here are the ones most stores sell:","الماركتين منيحات، فالفرق بالموديل والسعر. هاي أكثر موديلات موجودة بالمحلات:"));return versus(x.i,y.i)}}
    if(a&&b&&A.words.length&&B.words.length)return pick(a,p=>pick(b,z=>versus(p.i,z.i),p.i,1),0,1)}
  if(cmp&&u.words.length<2)return compare();
  if(!u.kinds.length&&(/(?:who|which|what|where|مين|وين|اي|شو).*(?:cheapest|lowest|best) (?:price|store|shop|place)|(?:مين|وين|اي|شو).*(?:ارخص|احسن) (?:محل|مكان|متجر|سعر)|(?:ارخص|احسن) (?:محل|مكان|متجر)/.test(n)||D.stores.filter(x=>hasStore(n,x.name)).length>1)){
    habib(T("No store is the cheapest at everything. It changes from one product to the next, and that's why I'm here. Tell me what you want to buy.","ما في محل هو الأرخص بكل إشي. بختلف من منتج لمنتج، وعشان هيك أنا موجود. احكيلي شو بدك تشتري."));return kinds(FIRST)}
  // the whole house
  const HS=/furnish|equip|(?:new|whole|entire|full|empty) (?:house|home|apartment|flat|place)|house electronics|home appliances|all (?:the )?(?:appliances|electronics)|(?:my|a|an|the) (?:house|home|apartment|flat|studio)\b|افرش|بفرش|نفرش|اجهز|تجهيز|نجهز|جهاز (?:العروس|عروس|بيت)|كل الاجهزه|اجهزه (?:البيت|كهربائيه|بيت)|بيت|شقه|ستوديو|عرسي|بتجوز|اتجوز|زواجي|getting married|moving (?:in|out)/;
  if(!u.kinds.length&&/kitchen|مطبخ/.test(n)){const b=u.hi||+(n.match(/\s(\d{3,5})\s/)||[0,0])[1];return house(b,KITCHEN)}
  const isGift=/gift|present|هديه|هدايا|اهدي|اهديه|عيد ميلاد\S*|birthday|anniversary|عيد الام|mother'?s day|valentine/.test(n);
  if(HS.test(n)&&!isGift&&(u.kinds.length<2||/furnish|equip|افرش|جهز/.test(n))&&!(ctx&&ctx.bundle&&u.kinds.length===1&&/بدون|without|remove|شيل|زيد|ضيف|add/.test(n)))if(!u.kinds.length||/furnish|equip|افرش|بفرش|نفرش|جهز|تجهيز/.test(n)){const L=[...HOUSE];for(const [k,q] of u.kinds)if(!L.some(x=>x[0]===k))L.splice(4,0,[k,k==="ac"?3.5:(FLOOR[k]||50)/50,q]);return house(u.hi||+(n.match(/\s(\d{3,5})\s/)||[0,0])[1],L)}
  if((isGift&&(u.kinds.length<1||(whoIn(s0n)&&!/ (?:tv|phone|laptop|watch|شاشه|موبايل|لابتوب|ساعه) /.test(n))))||(whoIn(s0n)&&u.kinds.length<1&&/something|اشي|شي |شغله|idea|فكره|افكار|what (?:can|should|to)|شو /.test(n)))return gift(whoIn(s0n),u.hi||+(u.s.match(/\s(\d{2,4})\s/)||[0,0])[1],0,taste(n));
  // several things, one budget
  if(!u.hi&&(u.kinds.length>1||(u.kinds[0]||[])[1]>1)){const l=u.words[u.words.length-1];if(/^\d{3,5}$/.test(l||""))u.hi=+u.words.pop()}
  if(u.kinds.length>1||(u.kinds.length===1&&u.kinds[0][1]>1)){const w=Object.fromEntries([...HOUSE,...KITCHEN]);return bundle(u.kinds.map(([k,q])=>[k,w[k]||(FLOOR[k]||50)/45,q]),u.hi||0,{extras:false,size:u.size})}
  // is that a good price?
  if(u.hi&&u.words.length&&/منيح|كويس|غالي|رخيص|good (?:price|deal)|fair|expensive|worth|عادي/.test(n)&&/\d/.test(u.words.join("")))return pick(u.words.join(" "),p=>judge(p.i,u.hi));
  if(/^ (?:(?:is (?:it|this|that) (?:good|cheap|worth it|a good (?:price|deal)))|how much(?: is it)?|where(?: is it)?|منيح|كويس|هاد منيح|بستاهل|بكم|كم سعره|كم سعرها|وين|وينه|the first(?: one)?|الاول|اول واحد) $/.test(n)&&ctx&&ctx.last&&ctx.last.length)return best(ctx.last[0].i);
  if(!u.kinds.length&&/on sale|today'?s? (?:deals?|offers?|best)|deals? today|offers? today|discounts?|عروض|خصومات|تنزيلات|لقطات/.test(n))return today();
  if(/^ (?:i am|i'm|im|انا|حاسس حالي|حاسه حالي)?\s*(?:so |very |كثير )?(?:sad|depressed|tired|bored|lonely|زعلان|زعلانه|مكتئب|تعبان|تعبانه|زهقان|زهقانه|مخنوق|حزين) $/.test(n)){habib(T("I'm sorry to hear that. I'm only a shopping robot, but talking to someone close to you really helps. I'm here if you need anything.","سلامتك. أنا بس روبوت تسوّق، بس الحكي مع حدا قريب منك بفرق عن جد. وأنا هون إذا لزمك إشي."));return menu()}
  if(!u.kinds.length&&!u.hi&&/(?:want|need|like) to buy|what (?:should|can|do) i buy|(?:شو|ايش) (?:اشتري|بشتري|لازم اشتري)|help me (?:choose|buy|pick)|ساعدني|recommend|انصحني/.test(n)&&(!u.words.length||u.words.every(x=>/^(?:something|nice|cool|to|اشي|شي|حلو|انصحني|اختار|pick|choose)$/.test(x))))return choose();
  // only a brand: what does it make?
  if(!u.kinds.length&&u.words.length===1&&BRANDS.has(u.words[0])&&!(ctx&&ctx.w)&&!["iphone","macbook","airpods","playstation","xbox"].includes(u.words[0])){const b=u.words[0],a=await think(()=>find([b]));if(!a)return;const c={};for(const p of a)if(p.x&&K[p.t]&&good(p,p.t))c[p.t]=(c[p.t]||0)+1;const ks=Object.keys(c).sort((x,y)=>c[y]-c[x]).slice(0,8);
    if(ks.length===1)return narrow({kind:ks[0],words:[b],hi:u.hi,anyB:1});if(ks.length){habib(T("What from them?","شو بدك منهم؟"));return chips(ks.map(k=>[kn(k),()=>narrow({kind:k,words:[b],hi:u.hi,anyB:1})]))}}
  // going on from the last answer
  const szs=[32,43,50,55,65,75,85],big=/bigger|larger|اكبر/.test(n),sml=/smaller|اصغر/.test(n);
  if(ctx&&ctx.w&&!u.kinds.length){const m=n.match(/^ (?:and|و|طيب|او|or|what about|how about|شو عن|ولو|لو)?\s*(\d{2,4})(?: (?:inch|انش))? $/);
    if(ctx.w.kind==="tv"&&m&&+m[1]>=24&&+m[1]<=100)return narrow({...ctx.w,size:+m[1]>=83?85:+m[1],skip:0,anyB:1,money:1});if(m)return narrow({...ctx.w,hi:+m[1],lo:0,skip:0});
    if(big||sml){const c=ctx.w,z=(ctx.last||[]).map(p=>p.z).filter(Boolean)[0]||c.size;if(c.kind==="tv"&&z){const i=szs.findIndex(x=>x>=Math.min(z,85));return narrow({...c,size:szs[Math.max(0,Math.min(szs.length-1,i+(big?1:-1)))],hi:0,lo:0,money:1,anyB:1,skip:0})}
      if(c.kind==="fridge"){const l=Math.max(...(ctx.last||[]).map(litres).filter(Boolean),0)||450;return narrow({...c,litre:big?[l+10,1200]:[100,l-40],hi:0,lo:0,money:1,anyB:1,skip:0})}
      if(c.kind==="phone")return narrow({...c,re:big?"6\\.[89]|7\\.\\d":"5\\.\\d|6\\.[1-3]",anyB:1,anyG:1,money:1,skip:0})}}
  if(ctx&&!u.kinds.length){const small=!u.words.length||u.words.every(x=>BRANDS.has(x)||/^(?:oled|qled|mini|led|4k|inverter|انفرتر)$/.test(x));
    const down=/ارخص|اقل|cheaper|less|غالي|expensive|too much/.test(n),up=/احسن|افخم|اغلى|اعلى|better|premium|higher|best/.test(n),more=/غير|ثاني|كمان|other|more|another|else|next/.test(n);
    if(ctx.bundle&&(small||/بدون|without|remove|شيل/.test(n))){const b=ctx.bundle;if(u.hi)return bundle(b.list,u.hi,b.o);if(down)return bundle(b.list,Math.round(b.total*.8),b.o);if(up)return bundle(b.list,Math.round((b.budget||b.total)*1.3),b.o);if(more)return bundle(b.list,b.budget,{...b.o,avoid:[...(b.o.avoid||[]),...b.picks.map(x=>x.p.i)]})}
    if(ctx.gift&&small){const c=ctx.gift,w=whoIn(n);if(w||u.hi)return gift(w||c.who,u.hi||c.budget);if(down)return gift(c.who,Math.round(c.budget*.6));if(up)return gift(c.who,Math.round(c.budget*1.5));if(more)return gift(c.who,c.budget,c.skip+1)}
    if(ctx.w&&small){const c={...ctx.w},p=ctx.last||[];if(u.words.length){c.words=u.words;c.brand="";c.anyB=1}if(u.size)c.size=u.size;if(u.gb)c.gb=u.gb;if(u.hi||u.lo){c.hi=u.hi;c.lo=u.lo}
      if(u.words.length||u.size||u.gb||u.hi||u.lo)return narrow({...c,skip:0});if(down&&p.length)return narrow({...c,low:1,lo:0,hi:Math.max(1,Math.round(Math.min(...p.map(x=>x.p))*.95)),skip:0});if(up&&p.length)return narrow({...c,low:0,lo:Math.round(Math.max(...p.map(x=>x.p))),hi:0,skip:0});if(more)return narrow({...c,skip:(c.skip||0)+1});if(/جامع|مدرس|دراس|شغل|school|universit|college|study|work|office/.test(n)&&!c.hi)return narrow({...c,money:0,anyB:1,skip:0})}}
  if(ctx&&ctx.bundle&&u.kinds.length===1){const b=ctx.bundle,k=u.kinds[0][0];if(/بدون|without|remove|شيل|no /.test(n))return bundle(b.list.filter(x=>x[0]!==k),b.budget,b.o);if(/زيد|ضيف|كمان|add|also|plus|وكمان/.test(n)&&!b.list.some(x=>x[0]===k))return bundle([...b.list,[k,(FLOOR[k]||50)/55]],b.budget,{...b.o})}
  // one kind of thing
  let model=u.words.some(x=>/\d/.test(x))||u.words.filter(x=>!BRANDS.has(x)).length>1;
  const GL=/gaming|picture|quality|جوده|للتصوير|تصوير|كاميرته|كاميرتها|camera|photos?|photography|selfie|بطاريته|بطاريتها|بطاريه|battery|video|editing|مونتاج|render(?:ing)?|autocad|اوتوكاد|هندسه|engineering|architect\w*|design|تصميم|قويه|قوي|fast|سريع|strong|powerful/;
  if(u.kind)u.words=u.words.filter(x=>!GL.test(x)&&!["with","best"].includes(x));
  // "laptop for school 300": the last number is money
  if(u.kind&&!u.hi&&!u.lo){const l=u.words[u.words.length-1];if(/^\d{2,4}$/.test(l||"")&&+l>=Math.max(FLOOR[u.kind]||20,20)&&+l%5===0&&!(u.words.length>1&&BRANDS.has(u.words[u.words.length-2])&&+l<100)&&!u.words.slice(0,-1).some(x=>/\d/.test(x))){u.hi=+u.words.pop();}}
  const known=u.kind&&model&&u.words.length&&!u.words.some(x=>/\d/.test(x))?(await find(u.words,u.kind)).length:1;
  model=u.words.some(x=>/\d/.test(x))||u.words.filter(x=>!BRANDS.has(x)).length>1;
  if(u.kind&&(!model||!known)){hit("habib/typed",u.kind);const play=/gaming|games?\b|العاب|للالعاب|قيمنج|جيمنج|fortnite|fifa|pubg|ببجي/.test(n);if(play)u.words=u.words.filter(x=>!/gam|العاب|قيمنج|جيمنج|fortnite|fifa|pubg|ببجي/.test(x));
    const w={kind:u.kind,re:play&&u.kind!=="tv"?({laptop:"rtx|gtx|gaming|radeon rx",tv:"120 ?hz|144 ?hz|gaming",monitor:"gaming|144|165|180|240"}[u.kind]||""):"",size:u.size>=83?85:u.size,gb:u.gb,hi:u.hi,lo:u.lo,low:u.low,litre:u.litre,words:u.words.length?u.words:null};if(u.re)w.re=u.re;if(u.notB.length)w.notB=u.notB;const G=goal(u.kind,n);if(G){w.re=G[0];w.note=G[1]}
    if(w.re||w.litre||w.size||w.gb||w.hi||w.lo||w.low||w.words)Object.assign(w,{anyZ:1,anyG:1,money:1,anyB:1});return narrow(w)}
  if(u.hi&&ctx&&ctx.gift)return gift(ctx.gift.who,u.hi);
  if(u.words.length)return pick(s,p=>u.hi&&!u.low?judge(p.i,u.hi):best(p.i));
  if(u.hi){const b=u.hi;habib(T(`${jd(b)}, nice. What is it for?`,`${jd(b)}، حلو. لشو بدك تصرفهم؟`));ctx=null;return chips([[T("A gift","هدية"),()=>gift("",b)],b>=500&&[T("Home appliances","أجهزة بيت"),()=>house(b)],...FIRST.filter(k=>(FLOOR[k]||0)<=b).slice(0,6).map(k=>[kn(k),()=>narrow({kind:k,hi:b,money:1,anyB:1,anyZ:1,anyG:1})])].filter(Boolean))}
  lost()}
const lost=()=>{hit("habib/missed");habib(T("I'm good at prices and shopping, not at everything. Try something like:<br>• 65 inch TV under 500<br>• furnish a house for 2000<br>• a gift for my mom, 100","أنا شاطر بالأسعار والتسوّق، مش بكل إشي. جرّب مثلاً:<br>• شاشة 65 تحت 500<br>• أجهّز بيت بـ 2000<br>• هدية لأمي بـ 100"));menu()};

/* ---------- opening and closing ---------- */
let opened=false;
function open(){say.hidden=true;SS("hb-hi","1");me.hidden=true;pn.hidden=false;if(!opened){opened=true;hit("habib/open",location.pathname);start()}
  else if(here()&&!log.querySelector(".ch"))menu();if(innerWidth>560)inp.focus();else q(".cl").focus()}
function close(){pn.hidden=true;me.hidden=false;me.focus({preventScroll:true})}
me.addEventListener("click",open);say.querySelector("p").addEventListener("click",open);
say.querySelector(".x").addEventListener("click",()=>{say.hidden=true;SS("hb-hi","1")});
q(".cl").addEventListener("click",close);q(".again").addEventListener("click",start);
pn.addEventListener("keydown",e=>{if(e.key==="Escape"){e.stopPropagation();close()}});
q(".f").addEventListener("submit",e=>{e.preventDefault();const s=inp.value.trim();if(!s)return;inp.value="";log.querySelectorAll(".ch").forEach(x=>x.remove());user(s);{const w=s.toLowerCase().replace(/[\s/]+/g," ").slice(0,60);if(!/@|(?:[\d٠-٩][\s-]?){7,}/.test(w))hit("habib-asked/"+w)}const ab=nrm(s).split(/[^a-z0-9\u0621-\u064a]+/).some(w=>AZ[w]&&!SOFT.has(w));if(/[\u0621-\u064a]/.test(s)||ab)tongue(true);else if((s.match(/[a-z]{2,}/gi)||[]).length>1&&!/^[\w\s-]*\d[\w\s-]*$/.test(s)||/^(?:hi+|hello|hey|help|thanks?)\W*$/i.test(s))tongue(false);const f=HUMAN.test(clean(s))?0:ask;ask=null;(f||free)(s)});
// the hello next to him: only the first time someone lands on the home page
function hello(){if(LS("hb-hi")||SS("hb-hi")||location.hash||location.pathname!=="/"||!pn.hidden)return;const lp=document.getElementById("lp");if(lp&&!lp.hidden)return setTimeout(hello,1500);
  say.querySelector("p").innerHTML=T("<b>Hi, I'm Habib!</b>Your smart shopping assistant. How can I help?","<b>مرحبا، أنا حبيب!</b>مساعدك الذكي بالتسوّق. كيف بقدر أساعدك؟");
  say.classList.remove("j");say.hidden=false;me.classList.add("hi");LS("hb-hi","1");setTimeout(()=>{if(!say.hidden){say.hidden=true;SS("hb-hi","1")}},3000)}
// when nobody needs him he keeps himself busy; now and then he says something. Quiet for people who turned animations off
const MOVES={dance:5400,flip:1500,cool:5600,hide:5400,lift:5400,walk:5600,look:3200,sleep:9500};
const JOKES={dance:T("I dance when prices drop.","برقص كل ما ينزل سعر."),flip:T("Your turn.","دورك."),cool:T("Too cool to overpay.","أنا ما بدفع زيادة."),hide:T("Has the traffic cleared?","خلصت الأزمة؟"),lift:T("Found one cheaper!","لقيتها أرخص!"),walk:T("Just checking store number 59…","رايح أشوف المحل رقم 59…"),look:T("Still thinking?","لسا بتفكر؟"),sleep:T("Wake me when you've decided…","صحّيني لما تقرر…")};
let bag=[],told=0,busyT=0;
const still=()=>matchMedia("(prefers-reduced-motion:reduce)").matches;
function joke(m){if(location.hash.startsWith("#p-"))return;say.querySelector("p").textContent=JOKES[m];say.classList.add("j");say.hidden=false;const id=++busyT;setTimeout(()=>{if(busyT===id&&say.classList.contains("j"))say.hidden=true},2500)}
function play(m){me.classList.remove("hi",...Object.keys(MOVES));void me.offsetWidth;me.classList.add(m);
  if(told<4&&say.hidden&&(told===0||Math.random()<.45)){told++;setTimeout(()=>{if(pn.hidden)joke(m)},m==="hide"?2300:m==="walk"?4900:700)}
  setTimeout(()=>{me.classList.remove(m);if(m==="sleep"&&pn.hidden)play("flip")},MOVES[m])}
function idle(){setTimeout(()=>{if(pn.hidden&&!document.hidden&&!still()&&(say.hidden||say.classList.contains("j"))){if(!bag.length)bag=Object.keys(MOVES).sort(()=>Math.random()-.5);play(bag.pop())}idle()},11000+Math.random()*8000)}
host.play=play; const hush=e=>{if(!say.hidden&&!e.composedPath().includes(host))say.hidden=true}; addEventListener("scroll",hush,{passive:true,capture:true}); addEventListener("pointerdown",hush,{passive:true,capture:true});
const ready=()=>{document.body.append(host);setTimeout(hello,1800);idle()};
document.body?ready():addEventListener("DOMContentLoaded",ready);
})();
