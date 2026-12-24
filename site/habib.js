/* Habib, the shopping helper that sits at the side of every page.
   He works with the prices already on this site: no outside service, no cookies, nothing about the visitor leaves the page.
   One file for the main page and for the /ar/ and /en/ pages. */
(()=>{
if(window.__habib)return;window.__habib=1;
const LIVE=false;  // false = only people who opened the site once with ?habib see him; true = everybody
try{if(/[?&]habib\b/.test(location.search))localStorage.setItem("hb-try","1");if(!LIVE&&!localStorage.getItem("hb-try"))return}catch(e){if(!LIVE)return}
const LS=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}};
const SS=(k,v)=>{try{if(v===undefined)return sessionStorage.getItem(k);sessionStorage.setItem(k,v)}catch(e){return null}};
const MAIN=!!document.getElementById("vHome");
const RTL=MAIN?window.LANG==="ar":document.documentElement.lang==="ar";
const T=(en,ar)=>RTL?ar:en;
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num=v=>{v=+v;return Number.isInteger(v)?v.toLocaleString("en"):v.toFixed(2)};
const jd=v=>num(v)+T(" JOD"," دينار");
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
vacuum:["Vacuum","مكنسة","مكنسه مكانس vacuum hoover"],robotvac:["Robot vacuum","مكنسة روبوت","روبوت robot"],coffee:["Coffee machine","ماكينة قهوة","قهوه coffee espresso"],dishwasher:["Dishwasher","جلاية","جلايه جلايات dishwasher"],dryer:["Clothes dryer","نشافة","نشافه dryer"],microwave:["Microwave","مايكرويف","مايكرويف ميكروويف microwave"],cooker:["Gas cooker","فرن غاز","غاز cooker"],oven:["Oven","فرن","فرن افران oven"],
console:["Game console","بلايستيشن وأجهزة ألعاب","بلايستيشن بليستيشن اكسبوكس console playstation xbox nintendo"],monitor:["Computer screen","شاشة كمبيوتر","monitor monitors"],camera:["Camera","كاميرا","كاميرا كاميرات camera cameras"],seccam:["Security camera","كاميرا مراقبة","مراقبه cctv"],soundbar:["Soundbar","ساوند بار","ساوندبار soundbar"],speaker:["Speaker","سماعة بلوتوث","سبيكر speaker speakers"],powerstation:["Power station","محطة طاقة","محطه طاقه powerstation ecoflow"],powerbank:["Power bank","باور بانك","باوربانك powerbank"],printer:["Printer","طابعة","طابعه printer"],blender:["Blender","خلاط","خلاط blender"],heater:["Heater","صوبة","صوبه صوبات دفايه heater"],water:["Water cooler","كولر ماء","كولر cooler"],drill:["Drill","دريل","درل دريل drill"],stroller:["Stroller","عرباية أطفال","عربايه عربيه stroller"],lego:["LEGO","ليغو","ليغو ليجو lego"]};
const FIRST=["tv","phone","laptop","washer","fridge","ac","airfryer","earbuds","headphones"];
const kn=k=>K[k]?T(K[k][0],K[k][1]):k;
const KW={};for(const k in K)for(const w of K[k][2].split(" "))KW[w]=k;
const BR={};for(const [k,v] of Object.entries({"ايفون":"iphone","سامسونج سامسونغ":"samsung","جالاكسي جلاكسي":"galaxy","شاومي":"xiaomi","ريدمي":"redmi","هواوي":"huawei","هونر اونر":"honor","ابل":"apple","سوني":"sony","دايسون":"dyson","انكر":"anker","بوش":"bosch","بيكو":"beko","هايسنس":"hisense","شارب":"sharp","لينوفو":"lenovo","اسوس":"asus","ديل":"dell","نينجا":"ninja","فيليبس":"philips","ال جي":"lg","ماك ماكبوك":"macbook","برو":"pro","ماكس":"max","بلس":"plus","الترا":"ultra","ميني":"mini","جري":"gree","ميديا":"midea","كاريير":"carrier","توشيبا":"toshiba","باناسونيك":"panasonic","هيتاشي":"hitachi","هاير":"haier","كاندي":"candy","ويرلبول":"whirlpool","جورينيه":"gorenje","ماكيتا":"makita","ايربودز":"airpods","بلايستيشن بليستيشن":"playstation"}))for(const w of k.split(" "))BR[w]=v;
const STOP=new Set("بدي بدنا اريد عايز ابغى احسن افضل ارخص عرض سعر كم لقيلي لاقي لاقيلي جبلي من في على عن مع او شو وين انا ممكن هل يا حبيب لو سمحت حجم انش بوصه دينار jod jd inch the a an i want need best cheapest cheap deal price for of find me show under below about around good please buy to looking new".split(" "));

// "شاشة 65 تحت 500" -> what, size, budget, the other words
function understand(text){
  let s=" "+nrm(text).replace(/\bps ?([45])\b/g,"playstation $1").replace(/ال جي/g,"lg").replace(/[؟?!،,.]+(?=\s|$)/g," ").replace(/["”]/g," inch ")+" ",hi=0,lo=0;
  s=s.replace(/(?:تحت|اقل من|لحد|لغايه|حدود|حوالي|بحدود|ميزانيتي|ميزانيه|under|below|less than|up to|max budget|budget(?: of)?|around)\s*(\d{2,5})/,(_, n)=>{hi=+n;return " "});
  s=s.replace(/(?:فوق|اكثر من|over|above|more than)\s*(\d{2,5})/,(_, n)=>{lo=+n;return " "});
  if(!hi)s=s.replace(/\s(?:ب|بـ)?(\d{2,5})\s*(?:دينار|دنانير|jod|jd)/,(_, n)=>{hi=+n;return " "});
  let kind="",size=0;const words=[];
  for(const w0 of s.split(/\s+/).filter(Boolean)){const w=w0.replace(/^ال(?=.{3})/,"");
    const k=KW[w0]||KW[w];if(k&&!kind){kind=k;if(/iphone|airpods|ipad|playstation|xbox|lego|nintendo|ايباد|بلايستيشن/.test(w0))words.push(BR[w0]||w0);continue}
    if(k||STOP.has(w0)||STOP.has(w))continue;words.push(BR[w0]||BR[w]||w)}
  if((kind==="tv"||kind==="monitor")){const i=words.findIndex(w=>/^\d{2,3}$/.test(w)&&+w>=19&&+w<=116);if(i>=0){size=+words[i];words.splice(i,1)}}
  return {kind,size,hi,lo,words};
}
// products that hold every word, best known first
const wfile=x=>"d/w/"+[...x.slice(0,2)].map(c=>c.charCodeAt(0).toString(16)).join("-")+".json";
async function find(words,kind){
  await load();let secs;
  if(kind&&D.kinds[kind])secs=[D.kinds[kind]];
  else{const M=await Promise.all(words.map(async w=>{const n={},f=w.length>1&&await get(wfile(w));if(f)for(const x in f)if(x.startsWith(w))for(const [c,k] of f[x])n[D.order[c]]=(n[D.order[c]]||0)+k;return n}));
    const ok=M.filter(m=>Object.keys(m).length);if(!ok.length)return [];
    secs=Object.keys(ok[0]).filter(c=>ok.every(m=>m[c])).sort((a,b)=>Math.min(...ok.map(m=>m[b]))/(D.cats[b]||1)-Math.min(...ok.map(m=>m[a]))/(D.cats[a]||1)).slice(0,2)}
  const all=(await Promise.all(secs.map(section))).flat();
  const c=words.join("");
  return all.filter(p=>(!kind||p.t===kind)&&(words.every(w=>p._h.includes(w))||(c.length>3&&/\d/.test(c)&&p._c.includes(c))));
}
// parts and add-ons that stores file under the product itself: a RAM stick is not a laptop, a frame is not a TV
const JUNK={laptop:/\b(extender|portable monitor|triple screen|ram|sodimm|so-dimm|ddr\d (?:ram|memory)|memory|dock|docking|hub|adapter|charger|battery|bag|sleeve|stand|cooler|cooling|cooling pad|skin|cable|ssd|hdd|nvme|enclosure|caddy|backpack|lock|webcam|privacy|protector|desk|table|mouse|headset)\b|رام|شاحن|حقيب|شنط|قاعد|ستاند|بطاري|مبرد/i,
  tv:/\b(frame bezel|bezel|tv frame|frame vg|vg-|mount|bracket|stand|remote|cable|box|stick|antenna|receiver|cabinet|table|cover|protector|trolley|lnb)\b|حامل|ريموت|ستاند|طاول|رسيفر|قاعد/i,
  phone:/\b(pen|case|cover|protector|charger|cable|holder|stand|battery|lens|strap|sim tray|screen for|lcd)\b|كفر|شاحن|لاصق|حماي/i,
  tablet:/\b(case|cover|protector|charger|cable|holder|stand|pencil|pen|keyboard|folio|sleeve)\b|كفر|شاحن|لاصق|قلم/i,
  watch:/\b(strap|band only|protector|charger|cable|case|cover|stand|dock)\b|شاحن|حماي/i,
  ac:/\b(chain block|hoist|remote|bracket|cover|cleaner|filter|hose|pipe|stand|fan only)\b|ريموت|فلتر/i,fridge:/\b(organi[sz]er|bin|stabili[sz]er|filter|stand|magnet|thermometer|deodor\w*)\b|منظم|فلتر/i,washer:/\b(stand|cover|hose|cleaner|tablets|stabili[sz]er|pedestal|bag)\b|منظف|غطاء/i,
  airfryer:/\b(liner|paper|basket|accessor\w*|mat|rack|tongs)\b|ورق/i,coffee:/\b(capsules?|pods?|filter|tamper|descal\w*|cup|grinder brush|milk jug|cleaner)\b|كبسول|فلتر/i,vacuum:/\b(flask|thermos|bottle|kit for|buddy kit|bags?|filter|brush head|roller|hose|battery|spare)\b|فلتر|كيس/i};
// and these must say what they are
const MUST={washer:/\d\s*(?:\/\s*\d+\s*)?k\.?g|kilo|كغ|كيلو|كجم|washing machine|غسال/i,ac:/\bton\b|طن|btu|condition|مكيف/i,fridge:/fridge|refrig|freezer|ثلاج|فريزر|براد|\d\s*(?:l\b|lit|لتر)/i};
const real=(p,k)=>!(JUNK[k]&&JUNK[k].test(p.n))&&!(MUST[k]&&!MUST[k].test(p.n))&&!(k==="washer"&&/pressure|karcher|kärcher|pump|cordless|\bbar\b/i.test(p.n))&&!(k==="ac"&&/رفع|بلانكو/.test(p.n));
const EXTRA=/\b(pro|max|plus|ultra|mini|air|fe|lite|fold|flip|duo|edge)\b/g;
const fame=p=>(p.x?1e3:0)+Math.min(p.k,9)*30+(p.g?20:0)-Math.min(p.n.length,140)/7;
const MAIN_K=new Set(["phone","tv","laptop","tablet","watch","console","fridge","washer","camera","headphones","earbuds"]);
// "iPhone 17" means the plain 17 first, then the Pro and the Max
const byFame=(a,words=[])=>{const f=new Map(a.map(p=>[p,(MAIN_K.has(p.t)?400:0)+fame(p)-(real(p,p.t)?0:500)-new Set((p._h.match(EXTRA)||[]).filter(w=>!words.includes(w))).size*220]));return [...a].sort((x,y)=>f.get(y)-f.get(x))};

/* ---------- how he looks ---------- */
const eye=x=>`<ellipse class="eye" cx="${x}" cy="-46" rx="26" ry="34" fill="#fffbea"/>`;
const HEAD=`<path d="M0 -170 V-226" stroke="#141109" stroke-width="12"/><circle class="ant" cx="0" cy="-240" r="22" fill="#ff5a1f"/><rect x="-206" y="-86" width="46" height="120" rx="23" fill="#ff5a1f"/><rect x="160" y="-86" width="46" height="120" rx="23" fill="#ff5a1f"/><rect x="-170" y="-172" width="340" height="280" rx="96" fill="#ffd23f"/><rect x="-128" y="-122" width="256" height="170" rx="66" fill="#15120b"/>${eye(-52)}${eye(52)}<path d="M-26 14 Q0 34 26 14" stroke="#fffbea" stroke-width="10" fill="none" stroke-linecap="round"/>`;
const BODY=`<path d="M-120 130 H120 L96 262 Q0 300 -96 262Z" fill="#ffd23f"/><path d="M0 224 C-44 196 -40 162 -18 162 C-6 162 0 172 0 178 C0 172 6 162 18 162 C40 162 44 196 0 224Z" fill="#ff5a1f"/><path d="M-130 150 Q-200 190 -186 262" stroke="#ffd23f" stroke-width="40" fill="none" stroke-linecap="round"/><path class="arm" d="M130 150 Q200 190 190 262" stroke="#ffd23f" stroke-width="40" fill="none" stroke-linecap="round"/>`;
const CSS=`:host{all:initial;color-scheme:light}*{box-sizing:border-box;min-width:0}
.r{font:16px/1.5 Rubik,system-ui,sans-serif;color:#141109}
button,input{font:inherit;color:inherit}button{cursor:pointer}[hidden]{display:none!important}
:focus-visible{outline:3px solid #ff5a1f;outline-offset:2px}
.me{position:fixed;z-index:15;bottom:max(14px,env(safe-area-inset-bottom));inset-inline-end:12px;width:84px;height:106px;padding:0;border:0;background:none;filter:drop-shadow(0 0 1.5px #141109) drop-shadow(0 5px 7px rgba(20,17,9,.38));-webkit-tap-highlight-color:transparent}
.me svg{display:block;width:100%;height:100%;overflow:visible;animation:fl 3.2s ease-in-out infinite}
.eye{transform-box:fill-box;transform-origin:center;animation:bl 4.6s infinite}
.ant{animation:an 1.4s ease-in-out infinite alternate}.arm{transform-box:fill-box;transform-origin:10% 5%}
.me:hover .arm,.hi .arm{animation:wv .5s ease-in-out 5 alternate}
@keyframes fl{50%{transform:translateY(-6px)}}@keyframes bl{0%,95%,100%{transform:scaleY(1)}97.5%{transform:scaleY(.1)}}@keyframes an{to{opacity:.45}}@keyframes wv{to{transform:rotate(-105deg)}}
.say{position:fixed;z-index:15;bottom:calc(max(14px,env(safe-area-inset-bottom)) + 44px);inset-inline-end:102px;max-width:min(250px,calc(100vw - 124px));background:#fff;border:2.5px solid #141109;border-radius:18px;border-end-end-radius:5px;padding:11px 14px;box-shadow:4px 4px 0 #ffd23f;animation:up .35s cubic-bezier(.2,1.4,.4,1)}
.say p{margin:0;font-weight:500;cursor:pointer}.say p b{font-weight:800;display:block}
.say .x{position:absolute;top:-15px;inset-inline-start:-15px;width:32px;height:32px;border-radius:50%;border:2.5px solid #141109;background:#ffd23f;font-weight:800;line-height:1;padding:0}
@keyframes up{from{opacity:0;transform:translateY(12px) scale(.92)}}
.pn{position:fixed;z-index:16;bottom:max(14px,env(safe-area-inset-bottom));inset-inline-end:14px;width:390px;height:min(640px,calc(100dvh - 90px));display:flex;flex-direction:column;background:#fffbea;border:3px solid #141109;border-radius:22px;box-shadow:6px 6px 0 #ffd23f,0 18px 50px rgba(20,17,9,.35);overflow:hidden;animation:up .25s ease-out}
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
.of{display:flex;align-items:center;gap:8px;background:#fff;border:2px solid #141109;border-radius:14px;padding:7px 11px}.of b{flex:1;font-weight:600}.of em{font-style:normal;font-weight:900}
.of a{background:#ff5a1f;color:#141109;font-weight:800;text-decoration:none;border-radius:10px;padding:8px 12px;font-size:14px}
.f{display:flex;gap:8px;padding:10px 12px max(10px,env(safe-area-inset-bottom));border-top:2px solid #eadfb8;flex:none;background:#fffbea}
.f input{flex:1;min-height:46px;border:2px solid #141109;border-radius:13px;padding:0 13px;background:#fff;font-size:16px}.f input::placeholder{color:#6b6350;opacity:1}
.f button{min-width:52px;min-height:46px;border:2px solid #141109;border-radius:13px;background:#ffd23f;font-weight:900;font-size:19px}
.dt{display:flex;gap:5px;padding:13px}.dt i{width:8px;height:8px;border-radius:50%;background:#ff5a1f;animation:dt .8s infinite alternate}.dt i:nth-child(2){animation-delay:.2s}.dt i:nth-child(3){animation-delay:.4s}@keyframes dt{to{opacity:.2;transform:translateY(-4px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}`;
const host=document.createElement("div");host.id="habib";const R=host.attachShadow({mode:"open"});
R.innerHTML=`<style>${CSS}</style><div class="r" dir="${RTL?"rtl":"ltr"}" lang="${RTL?"ar":"en"}">
<button class="me" type="button" aria-haspopup="dialog" aria-label="${T("Ask Habib, your shopping helper","اسأل حبيب، مساعدك بالتسوّق")}"><svg viewBox="-230 -270 460 570" aria-hidden="true">${BODY}${HEAD}</svg></button>
<div class="say" hidden><button class="x" type="button" aria-label="${T("Close","إغلاق")}">×</button><p></p></div>
<section class="pn" role="dialog" aria-label="${T("Habib","حبيب")}" hidden><div class="hd"><svg viewBox="-215 -270 430 390" aria-hidden="true">${HEAD.replace('stroke="#141109" stroke-width="12"','stroke="#fffbea" stroke-width="12"')}</svg><span><b>${T("Habib","حبيب")}</b><small></small></span><button type="button" class="again" aria-label="${T("Start again","ابدأ من جديد")}">↺</button><button type="button" class="cl" aria-label="${T("Close","إغلاق")}">✕</button></div>
<div class="lg" role="log" aria-live="polite"></div>
<form class="f"><input type="text" autocomplete="off" enterkeyhint="send" maxlength="120" aria-label="${T("Write to Habib","اكتب لحبيب")}" placeholder="${T("e.g. 65 inch TV under 500","مثلاً: شاشة 65 تحت 500")}"><button aria-label="${T("Send","إرسال")}">${RTL?"←":"→"}</button></form></section></div>`;
const q=s=>R.querySelector(s),me=q(".me"),say=q(".say"),pn=q(".pn"),log=q(".lg"),inp=q(".f input");

/* ---------- the chat ---------- */
let run=0,ask=null;  // ask: what the next typed words answer
const down=()=>requestAnimationFrame(()=>log.scrollTo({top:log.scrollHeight,behavior:"smooth"}));
const add=(cls,h)=>{const d=document.createElement("div");d.className=cls;d.innerHTML=h;log.append(d);down();return d};
const habib=h=>add("b h",h),user=s=>add("b u",esc(s));
const chips=a=>{const d=add("ch","");for(const [l,f,go] of a){if(!l)continue;const b=document.createElement("button");b.type="button";b.textContent=l;if(go)b.className="go";
  b.addEventListener("click",()=>{log.querySelectorAll(".ch").forEach(x=>x.remove());user(l);ask=null;f()});d.append(b)}down();return d};
const busy=()=>{const d=add("b h dt","<i></i><i></i><i></i>");return ()=>d.remove()};
const think=async f=>{const id=run,stop=busy();try{const r=await f();stop();return id===run?r:undefined}catch(e){stop();if(id===run)habib(T("I couldn't load the prices. Try again in a minute.","ما قدرت أحمّل الأسعار. جرّب بعد دقيقة."));return undefined}};
const url=id=>(MAIN?"#p-":"/#p-")+id;
const img=p=>safe(p.g)?`<img src="${esc(p.g)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.remove()">`:"";
const card=(p,tag,why,w)=>{const a=add("",`<a class="c${w?" w":""}" href="${url(esc(p.i))}">${img(p)?`<div class="im">${img(p)}</div>`:""}<div class="tx">${tag?`<span class="tg">${esc(tag)}</span>`:""}<h4>${esc(p.n)}</h4><strong>${jd(p.p)}</strong>${p.o&&!p.at?`<s>${num(p.o)}</s>`:""}<span class="n">${why||`${T("at","عند")} <bdi>${esc(p.s)}</bdi>${p.k>1?` · ${stores(p.k)}`:""}`}</span></div></a>`);
  a.querySelector("a").addEventListener("click",()=>{hit("habib/product",p.n);if(MAIN&&innerWidth<=560)close()});return a};
const menu=()=>chips([[T("Help me choose","ساعدني أختار"),choose,1],[T("Compare two products","قارن بين منتجين"),compare],[T("Find me the best deal","لاقيلي أحسن سعر"),deal],here()&&[T("Is this price good?","سعر هالمنتج منيح؟"),()=>good(here())]].filter(Boolean));
const here=()=>MAIN&&location.hash.startsWith("#p-")?location.hash.slice(3):"";
const start=async()=>{run++;ask=null;log.innerHTML="";await load();const n=D?D.stores.length:58;
  q(".hd small").textContent=T(`I know ${n} stores`,`بعرف ${n} محل`);
  habib(`<p>${T(`Hi, I'm <b>Habib</b>. You know a guy, I know ${n} stores.`,`أهلين، أنا <b>حبيب</b>. إنت بتعرف واحد، أنا بعرف ${n} محل.`)}</p><p>${T("What are you looking for?","شو بدك تشتري؟")}</p>`);menu()};

/* 1. help me choose */
function choose(){hit("habib/choose");habib(T("What do you need?","شو لازمك؟"));kinds(FIRST)}
const kinds=a=>chips([...a.map(k=>[kn(k),()=>narrow({kind:k})]),a===FIRST&&[T("Something else","إشي ثاني"),()=>{habib(T("Pick one, or write it below.","اختار، أو اكتبه تحت."));kinds(Object.keys(K).filter(k=>!FIRST.includes(k)))}]].filter(Boolean));
const inch=z=>T(z+'"',z+" إنش");
const cut=n=>n.length>58?n.slice(0,58).replace(/\s\S*$/,"")+"…":n;
const nice=v=>{const m=v<100?10:v<400?50:v<2000?100:500;return Math.max(m,Math.round(v/m)*m)};
const fits=(p,w)=>(!w.size||(w.size===85?p.z>=83:p.z===w.size))&&(!w.gb||p.gb===w.gb)&&(!w.brand||p.b===w.brand)&&(!w.hi||p.p<=w.hi)&&(!w.lo||p.p>=w.lo)&&(!w.words||w.words.every(x=>p._h.includes(x)));
async function narrow(w){
  const all=await think(async()=>{await load();const s=D.kinds[w.kind];return s?(await section(s)).filter(p=>p.t===w.kind&&p.x&&real(p,w.kind)):[]});if(!all)return;
  const mid=all.filter(p=>!w.size||fits(p,{size:w.size})).map(p=>p.p).sort((a,b)=>a-b),med=mid[mid.length>>1]||0,ok=all.filter(p=>p.p>=med*(w.size?.35:.2));  // a 5-dinar "TV" is a cable, not a TV
  const left=ok.filter(p=>fits(p,w));
  if(!left.length){habib(T("Nothing in stock fits that exactly. Let's loosen it.","ما في إشي متوفر بهالمواصفات بالضبط. خلينا نوسّعها شوي."));
    return chips([[T("Any price","أي سعر"),()=>narrow({...w,hi:0,lo:0,money:1})],[T("Any brand","أي ماركة"),()=>narrow({...w,brand:"",anyB:1,words:null})],[T("Start again","من جديد"),choose]])}
  if(w.kind==="tv"&&!w.size&&!w.anyZ){const c={};for(const p of left)if(p.z)c[p.z>=83?85:p.z]=(c[p.z>=83?85:p.z]||0)+1;
    const s=Object.keys(c).map(Number).sort((a,b)=>c[b]-c[a]).slice(0,7).sort((a,b)=>a-b);
    if(s.length>1){habib(T("What size? Measure from your sofa: about 1.5 to 2 metres suits 55\", 2 to 2.5 metres suits 65\".","أي حجم؟ قيس المسافة من الكنبة: متر ونص لمترين بناسبها 55، ومترين لمترين ونص بناسبها 65."));
      return chips([...s.map(z=>[z===85?T("85\" and up","85 وأكبر"):inch(z),()=>narrow({...w,size:z})]),[T("Not sure","مش متأكد"),()=>narrow({...w,anyZ:1})]])}}
  if(["phone","tablet"].includes(w.kind)&&!w.gb&&!w.anyG){const c={};for(const p of left)if(p.gb)c[p.gb]=(c[p.gb]||0)+1;const s=Object.keys(c).map(Number).filter(g=>c[g]>4).sort((a,b)=>a-b);
    if(s.length>1){habib(T("How much storage? 256 GB is comfortable for photos and videos.","كم السعة؟ 256 مريحة للصور والفيديوهات."));return chips([...s.map(g=>[g>=1024?g/1024+" TB":g+" GB",()=>narrow({...w,gb:g})]),[T("I don't mind","مش فارقة"),()=>narrow({...w,anyG:1})]])}}
  if(!w.hi&&!w.lo&&!w.money&&left.length>5){const s=left.map(p=>p.p).sort((a,b)=>a-b),cut=[...new Set([.25,.5,.78].map(x=>nice(s[Math.floor(s.length*x)])))];
    if(cut.length>1){habib(T("What's your budget?","كم ميزانيتك؟"));
      return chips([[T(`Up to ${num(cut[0])}`,`لحد ${num(cut[0])}`),()=>narrow({...w,hi:cut[0]})],...cut.slice(1).map((c,i)=>[RTL?`من ${num(cut[i])} لـ ${num(c)}`:`${num(cut[i])} to ${num(c)}`,()=>narrow({...w,lo:cut[i],hi:c})]),[T(`Over ${num(cut[cut.length-1])}`,`فوق ${num(cut[cut.length-1])}`),()=>narrow({...w,lo:cut[cut.length-1]})],[T("Any budget","مش مهم"),()=>narrow({...w,money:1})]])}}
  if(!w.brand&&!w.anyB&&!w.words&&left.length>5){const c={};for(const p of left)if(p.b)c[p.b]=(c[p.b]||0)+Math.min(p.k,4);const b=Object.keys(c).sort((x,y)=>c[y]-c[x]).slice(0,6);
    if(b.length>1){habib(T("Any favourite brand?","في ماركة بتحبها؟"));return chips([[T("The best price, any brand","أحسن سعر، أي ماركة"),()=>narrow({...w,anyB:1}),1],...b.map(x=>[x,()=>narrow({...w,brand:x})])])}}
  picks(left,w)}
// three picks, each with its reason
function picks(a,w,skip=0){
  hit("habib/picks",w.kind||"");
  const pool=a.filter(p=>!p.at),src=(pool.length>2?pool:a),used=new Set();
  const take=(tag,sort,why,cond)=>{const p=src.filter(p=>!used.has(p.i)&&(!cond||cond(p))).sort(sort)[skip];if(p){used.add(p.i);res.push([p,tag,why&&why(p)])}};
  const res=[],off=p=>p.o&&p.o>p.p&&(p.o-p.p)/p.o<.75?(p.o-p.p)/p.o:0,at=p=>`${T("at","عند")} <bdi>${esc(p.s)}</bdi>`;
  take(T("Most compared","الأكثر انتشاراً"),(x,y)=>y.k-x.k||off(y)-off(x)||x.p-y.p,p=>`${at(p)} · ${T(`sold by ${stores(p.k)}, this is the cheapest`,`موجود عند ${stores(p.k)}، وهذا أرخص سعر`)}`,p=>p.k>1);
  take(T("Biggest discount","أكبر خصم"),(x,y)=>off(y)-off(x),p=>`${at(p)} · ${T(`${Math.round(off(p)*100)}% off`,`خصم ${Math.round(off(p)*100)}%`)}`,p=>off(p)>.04);
  take(T("Lowest price","الأقل سعراً"),(x,y)=>x.p-y.p,p=>at(p)+(p.k>1?` · ${stores(p.k)}`:""));
  if(!res.length){habib(T("That's all I have for this.","هدول كل اللي عندي."));return chips([[T("Start again","من جديد"),choose],[T("Main menu","القائمة"),menu]])}
  habib(`${T(`I went through ${num(a.length)} in stock. My picks:`,`دوّرت بـ ${num(a.length)} منتج متوفر. هاي اختياراتي:`)}`);
  res.forEach(([p,t,y],i)=>card(p,t,y,!i));
  habib(`<p class="n">${T("I compare prices, not quality. Check the specs and warranty with the store.","أنا بقارن الأسعار، مش الجودة. تأكد من المواصفات والكفالة من المحل.")}</p>`);
  chips([res.length>1&&[T("Compare the first two","قارن أول اثنين"),()=>versus(res[0][0].i,res[1][0].i)],a.length>3&&skip<6&&[T("Show me others","غيرهم"),()=>picks(a,w,skip+1)],[T("Start again","من جديد"),choose],[T("Main menu","القائمة"),menu]].filter(Boolean))}

/* 2. compare two */
function compare(){hit("habib/compare");const h=here();
  if(h){habib(T("Compare the product on this page, or two others?","بدك تقارن المنتج اللي بالصفحة، ولا اثنين غيرهم؟"));
    return chips([[T("This one","هذا المنتج"),()=>second(h),1],[T("Two others","اثنين غيرهم"),first]])}first()}
const first=()=>{habib(T("Write the first product. For example: iPhone 17 256","اكتب اسم المنتج الأول. مثلاً: iPhone 17 256"));ask=s=>pick(s,p=>second(p.i));inp.focus()};
const second=async id=>{const f=await think(()=>full(id));if(!f)return;habib(`${T("First:","الأول:")} <b><bdi>${esc(f[0].n)}</bdi></b><p>${T("And the second one?","والثاني؟")}</p>`);ask=s=>pick(s,p=>versus(id,p.i),id);inp.focus()};
// typed words -> up to five products to tap
async function pick(s,then,not){
  const w=understand(s);if(w.size)w.words.push(String(w.size));
  let r=await think(async()=>{let r=w.words.length?await find(w.words,w.kind):w.kind?(await section((await load()).kinds[w.kind]||"")).filter(p=>p.t===w.kind):[];
    if(!r.length&&w.kind&&w.words.length)r=await find(w.words);return r});if(!r)return;
  r=byFame(r.filter(p=>p.x&&p.i!==not&&(!w.hi||p.p<=w.hi)),w.words).slice(0,5);
  if(!r.length){habib(T("I couldn't find that in stock. Try the brand and model, like: Samsung S26 Ultra","ما لقيته متوفر. جرّب الماركة والموديل، مثلاً: Samsung S26 Ultra"));ask=x=>pick(x,then,not);return}
  habib(T("Which one exactly?","أي واحد بالضبط؟"));
  chips(r.map(p=>[`${p.n.length>74?p.n.slice(0,72)+"…":p.n} (${jd(p.p)})`,()=>then(p)]));ask=x=>pick(x,then,not)}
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
async function best(id){
  const f=await think(()=>full(id));if(!f)return;const [p,o,h]=f,a=o.filter(x=>x[3]).sort((x,y)=>x[1]-y[1]);
  if(!a.length){habib(T("It's out of stock everywhere right now.","مش متوفر عند أي محل هلأ."));return menu()}
  const g=a[a.length-1][1]-a[0][1];
  habib(`${T("Found it! Cheapest is","لقيت الأرخص! عند")} <b><bdi>${esc(a[0][0])}</bdi></b>: <b>${jd(a[0][1])}</b>.${g>0?" "+T(`That's ${jd(g)} less than the dearest store.`,`أرخص بـ ${jd(g)} من أغلى محل.`):""}`);
  card(p,"","",1);buy(a.filter(x=>safe(x[4])).slice(0,4).map(x=>[x,p]));verdict(p,a,h);
  chips([[T("Compare it with another","قارنه مع غيره"),()=>second(id)],[T("Find another","دوّر على غيره"),deal],[T("Main menu","القائمة"),menu]])}
function verdict(p,a,h){const l=low(h),n=(h||[]).length,now=a[0][1];
  if(n>=5&&l)habib(now<=l?T("It's also the lowest price since I started tracking it. Good time to buy.","وهذا أقل سعر من يوم ما بلّشت أتابعه. وقت منيح للشراء."):T(`It was ${jd(l)} before. If you're not in a hurry, wait.`,`كان بـ ${jd(l)} قبل. إذا مش مستعجل، استنى شوي.`))}
async function good(id){hit("habib/good");const f=await think(()=>full(id));if(!f)return;const [p,o,h]=f,a=o.filter(x=>x[3]).sort((x,y)=>x[1]-y[1]);
  if(!a.length){habib(T("It's out of stock everywhere right now.","مش متوفر عند أي محل هلأ."));return menu()}
  if(a.length===1)habib(T(`Only <bdi>${esc(a[0][0])}</bdi> has it in stock, at ${jd(a[0][1])}, so there's nothing to compare it with.`,`بس <bdi>${esc(a[0][0])}</bdi> عنده إياه متوفر، بـ ${jd(a[0][1])}، فما في مع شو نقارنه.`));
  else{const avg=a.reduce((s,x)=>s+x[1],0)/a.length,d=Math.round(avg-a[0][1]);habib(T(`Cheapest is ${jd(a[0][1])} at <bdi>${esc(a[0][0])}</bdi>. The average of ${stores(a.length)} is ${jd(Math.round(avg))}. ${d>0?`So you save about ${jd(d)}.`:"They all cost about the same."}`,`الأرخص ${jd(a[0][1])} عند <bdi>${esc(a[0][0])}</bdi>. معدّل ${stores(a.length)} هو ${jd(Math.round(avg))}. ${d>0?`يعني بتوفّر حوالي ${jd(d)}.`:"كلهم تقريباً نفس السعر."}`))}
  verdict(p,a,h);if(safe(a[0][4]))buy([[a[0],p]]);chips([[T("Compare it with another","قارنه مع غيره"),()=>second(id),1],[T("Main menu","القائمة"),menu]])}

/* typed words with no question open */
async function free(s){
  const n=nrm(s);
  if(/^(مرحبا|هلا|اهلا|اهلين|سلام|السلام|hi|hello|hey|صباح|مسا)/.test(n)&&n.length<26){habib(T("Hello! What can I find for you?","أهلين فيك! شو بدك ألاقيلك؟"));return menu()}
  if(/(شكرا|يسلمو|thanks|thank you|مشكور)/.test(n)){habib(T("Anytime. That's what I'm here for.","ولو! أنا هون دايماً."));return menu()}
  if(/(مين انت|شو انت|who are you|انت روبوت|are you (a )?(robot|ai|real))/.test(n)){habib(T("I'm Habib, a robot. I compare the prices on this site and find the cheapest. I'm not a person, and I don't sell anything.","أنا حبيب، روبوت. بقارن الأسعار اللي على الموقع وبلاقيلك الأرخص. مش إنسان، وما ببيع إشي."));return menu()}
  if(/(كفاله|توصيل|ارجاع|ترجيع|warranty|delivery|return|refund)/.test(n)&&!understand(s).kind){habib(T("The store decides that, not me. Open the store's page and ask before you pay.","هاي عند المحل، مش عندي. افتح صفحة المحل واسألهم قبل ما تدفع."));return menu()}
  const cmp=/قارن|مقارنه|compare|\bvs\b|versus/.test(n),v=s.split(cmp?/\s+(?:vs\.?|versus|ولا|ضد|مقابل|or|مع|and|with|و)\s+|\s+و(?=[A-Za-z\u0621-\u064a]{3})|\s*\/\s*/i:/\s+(?:ولا|or)\s+/i);
  if(v.length===2&&(cmp||/ ولا | or /i.test(s))){const c=x=>x.replace(/قارن(?:لي)?|مقارنة|بين|compare|between/gi," ").trim();const b=c(v[1]);return pick(c(v[0]),p=>{pick(b,z=>versus(p.i,z.i),p.i)})}
  if(cmp)return compare();
  const w=understand(s);
  if(w.kind&&!w.words.some(x=>/\d/.test(x))){w.brand="";if(!w.words.length)w.words=null;else{w.anyB=1}if(w.hi||w.lo)w.money=1;hit("habib/typed",w.kind);return narrow(w)}
  if(w.words.length)return pick(s,p=>best(p.i));
  habib(T("I didn't get that. Write a product, like: 65 inch TV under 500. Or pick one:","ما فهمت عليك. اكتب منتج، مثلاً: شاشة 65 تحت 500. أو اختار:"));menu()}

/* ---------- opening and closing ---------- */
let opened=false;
function open(){say.hidden=true;SS("hb-hi","1");me.hidden=true;pn.hidden=false;if(!opened){opened=true;hit("habib/open",location.pathname);start()}
  else if(here()&&!log.querySelector(".ch"))menu();if(innerWidth>560)inp.focus();else q(".cl").focus()}
function close(){pn.hidden=true;me.hidden=false;me.focus({preventScroll:true})}
me.addEventListener("click",open);say.querySelector("p").addEventListener("click",open);
say.querySelector(".x").addEventListener("click",()=>{say.hidden=true;SS("hb-hi","1")});
q(".cl").addEventListener("click",close);q(".again").addEventListener("click",start);
pn.addEventListener("keydown",e=>{if(e.key==="Escape"){e.stopPropagation();close()}});
q(".f").addEventListener("submit",e=>{e.preventDefault();const s=inp.value.trim();if(!s)return;inp.value="";log.querySelectorAll(".ch").forEach(x=>x.remove());user(s);const f=ask;ask=null;(f||free)(s)});
// the hello next to him: once per visit, after the language is chosen
function hello(){if(SS("hb-hi")||!pn.hidden)return;const lp=document.getElementById("lp");if(lp&&!lp.hidden)return setTimeout(hello,1500);
  say.querySelector("p").innerHTML=T("<b>Hi, I'm Habib!</b>Your smart shopping assistant. Want help choosing?","<b>أهلين، أنا حبيب!</b>مساعدك الذكي بالتسوّق. بدك أساعدك تختار؟");
  say.hidden=false;me.classList.add("hi");setTimeout(()=>{if(!say.hidden){say.hidden=true;SS("hb-hi","1")}},14000)}
const ready=()=>{document.body.append(host);setTimeout(hello,1800)};
document.body?ready():addEventListener("DOMContentLoaded",ready);
})();
