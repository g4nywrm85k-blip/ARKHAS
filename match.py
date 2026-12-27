"""Step 2: keep electronics, group the same product across stores, write the website's data files.

  python match.py data/prices-2026-12-21.csv     -> site/d/ (what visitors load), data/list.json, data/offers.json

How it works (rules, no AI):
  1. KIND: every listing gets a kind ("tv", "phone", "case"...) from its title, else its store category.
     No kind = not electronics or a home appliance, so it is left out (perfume, tools, bedding...).
  2. One store's colour variants at the same price become one listing.
  3. SAME PRODUCT across stores, only within the same kind, if either
       a) the maker's model number is the same (UA65M70HAUXTW, WH-1000XM6, XP444C10...), or
       b) phones: same brand, same model name, same storage (and same RAM if both stores say it).
     Different screen size, storage, or a price more than 1.9x apart = never merged.
If unsure, products stay separate. A missed match is better than a false saving.
"""
import collections
import csv
import datetime
import gzip
import hashlib
import json
import pathlib
import re
import shutil
import sys

import photo
import cctv
import wedding
import sections
import os
SA = os.environ.get('COUNTRY') == 'sa'  # Saudi draft: prices are matched in dinars and shown in riyals
RATE = 5.29
if SA:
    from stores_sa import STORES as ALL_STORES
else:
    from stores import STORES as ALL_STORES

SHOP = {s["name"]: s.get("section", "") for s in ALL_STORES}
OFF = {s["name"] for s in ALL_STORES if s.get("status") == "off"}  # their saved prices are not shown either
EXTRA = set(sections.SECTION)  # types that are not electronics

MAX_RATIO = 1.9  # same product, but one store almost double: more likely a wrong match

# ---------------------------------------------------------------- 1. kinds
# (kind, site category, pattern). First match wins, so accessories come before devices.
NOT_ELECTRONICS = re.compile(
    r"perfume|eau de|parfum|cologne|lipstick|lip gloss|mascara|foundation|concealer|shampoo|hair conditioner|blush|serum|sunscreen|toothpaste|lotion|duvet|bed ?sheet|fitted sheet|quilt|comforter|towel|bath ?mat|\brug\b|carpet|candle|jigsaw|puzzle|\bdoll|lego|die-?cast|\btoys?\b|sluban|brick|building (?:set|toy)|\bvinyl\b|frying pan|casserole|cookware|cutlery|dinner set|plate set|glass set|\bmug\b|tumbler|thermos\b|water bottle|lunch box|teapot|serving tray|suitcase|sunglasses|wallet|bracelet|wrench|screwdriver|plier|hammer\b|drill|grinder disc|cutting disc|\bsaw\b|\bsaws\b|nailer|welding|chisel|sandpaper|spanner|gift card|stationery|\bshirt|\bshoes|\bboots|gloves|robe\b|diaper|baby bottle|padel|hedge|lawn ?mower|chainsaw|jadever|workpro|air compressor|multimeter|casio|daniel ?klein|bigotti| عطر|عطور|بارفان|بارفيوم|تواليت|أحمر شفاه|ماسكارا|كريم|شامبو|بلسم|كونسيلر|سيروم|سيرم|لحاف|منشفة|مناشف|سجاد|شمع|مفك|كماشة|مطرقة|مفتاح ربط|منشار|صنفرة|طقم سكاكين|مقلاة|قدر |قدور|صحن|أطباق|كاسات|حذاء|قفاز|لعبة|ألعاب أطفال|\bhape\b|vtech|minnie|mickey|barbie|disney|paw patrol|blood pressure|thermometer|glucose|soap dish|changing mat|memory foam|emtop|\bwadfow|\bsocket set|hedge|jigsaw|لقمة|لقم |جلاخ|درل|شنيور|مثقاب|أزميل|ملزمة|كشاف رأس|ضغط الدم|car wash|مونستر جام|سيارات مصبوبة|قلادات|شاحنة|شاحنات|رافعة شوكية", re.I)
TOOLS = re.compile(r"^\s*(?:TOTAL|JADEVER|INGCO|WORKPRO|EMTOP)\b")
K = [
 ("powerstation", "Power stations", r"(?!\s*(?:لوح|solar panel|foldable))(?!.*(?:power ?bank|باور ?بانك|ever ?frost|بطارية إضافية|extra battery|desktop power|powercombo|لتشغيل المولد))(?:.*(?:portable power station|(?<!charging )power ?station|power ?house \d|محطة طاقة|محطات طاقة|محطة كهرباء|مولد طاقة محمول|dji power \d))"),
 ("part", "Accessories", r"replacement|spare|filter\b|\brefill|dust ?bag|\bdescal|cleaning (?:kit|solution|tablet)|فلتر|قطع غيار|بديل"),
 ("part", "Accessories", r"(?:phone|pixel|galaxy|redmi|honor|huawei|oneplus|xiaomi|note|\ba\d\d|\bs\d\d).*(?:\blcd\b|back ?glass|charging port|\bflex\b|housing|digitizer)|\blcd for\b|lens camera for"),
 ("network", "Accessories", r"(?:desktop|gigabit|ethernet|unmanaged|\bpoe|-port).*\bswitch(?:es)?\b(?!.*(?:nintendo|keyboard|kvm|hdmi))"),
 ("security", "Accessories", r"access control|face recognition"),
 ("case", "Accessories", r"\buniq\b(?!.*(?:power ?bank|cable|charger\b))|nillkin|spigen|dux ducis"),
 ("protector", "Accessories", r"screen protect|tempered glass|lens (?:protect|guard)|camera (?:protect|lens)|screen guard|glass protector|privacy (?:glass|filter|screen)|panzerglass|واقي|لزق|حماية شاش|حماية عدس|حامي شاش|زجاج مقوى"),
 ("case", "Accessories", r"(?<!charging )(?<!charge )\bcases?\b(?! fan)|\bcovers?\b(?! screen)|protective shell|\bsleeve\b|\bfolio\b|\bpouch|\bbackpack|\bbags?\b(?!ged|less)|كفر|حافظة|غطاء حماية|جراب|شنط|حقيبة"),
 ("strap", "Accessories", r"\bstraps?\b|watch ?bands?\b|\bloop band|سوار ساعة|حزام ساعة"),
 ("powerbank", "Accessories", r"power ?bank|باور ?بان?ك|بنك طاقة"),
 ("charger", "Accessories", r"\bchargers?\b|charging (?:station|stand|dock|pad|base)|power adapter|wall adapter|شاحن(?!ة|ات)|شواحن|قاعدة شحن|رأس شحن"),
 ("cable", "Accessories", r"\bcables?\b|\bcord\b|كابل|كيبل|وصلة شحن"),
 ("mount", "Accessories", r"\bholders?\b|(?<!dual )(?<!top )(?<!bottom )\bmounts?\b|wall bracket|\bbracket|\btripod|selfie stick|\bgimbal|osmo mobile|phone stand|laptop stand|tv stand|monitor (?:arm|stand)|حامل|حوامل|ستاند|تريبود|ترايبود|سيلفي|مثبت"),
 ("adapter", "Accessories", r"\badapters?\b|\badaptors?\b|\bhubs?\b|docking|dongle|card reader|converter|محول|موزع يو|موزعات منافذ"),
 ("tracker", "Accessories", r"airtag|smart ?tag|\btracker\b|tracking tag|جهاز تتبع|أجهزة تتبع"),
 ("storage", "Accessories", r"(?!.*(?:core|ryzen|intel|laptop|macbook|\brtx|\bi[3579]-\d|ideapad|vivobook|zenbook|thinkpad|thinkbook|\bram\b|recorder|\bnvr|\bdvr|playstation|ps5|xbox|win ?11))(?:.*\bssd\b|.*\bhdd\b)|hard (?:disk|drive)|flash (?:drive|memory)|memory card|micro ?sd|usb drive|\bnvme\b(?!.*laptop)|(?<!\w)sd card|فلاش|هارد|كرت ذاكرة|بطاقة ذاكرة"),
 ("pen", "Accessories", r"\bstylus|smart ?pen|apple pencil|\bs ?pen\b|قلم لمس|أقلام لمس"),
 ("soundbar", "TV & audio", r"sound ?bar|ساوند ?بار|مكبر صوت بار"),
 ("mic", "TV & audio", r"^(?!.*(?:head ?phone|headset|ear ?bud|earphone|over-ear|on-ear|in-ear|\bspeakers?\b|web ?cam|smart ?watch|soundbar|سماع|مكبر صوت))(?:.*(?:microphone|wireless mic|\bmic\b(?! )|\bdji mic|ميكروفون|مايك(?!رو)))"),
 ("earbuds", "TV & audio", r"ear ?buds|airpods|\bbuds\b|earphone|in-ear|\btws\b|neckband|سماعات أذن|سماعة أذن|إيربودز|ايربودز|tune (?:flex|beam|buds)|wf-\d"),
 ("headphones", "TV & audio", r"headphones?|head phones?|headsets?|over-ear|on-ear|سماعات رأس|سماعة رأس|wh-\d"),
 ("monitor", "Laptops", r"^(?!.*(?:\btv\b|laptop|notebook|core|ryzen|\brtx|\bssd|\bram\b|graphics|cable|projector|adapter|\bhub\b))(?=.*\b\d{2,3} ?hz\b)(?=.*(?:\bips\b|\bva\b|\boled\b|curved))(?=.*(?:\bfhd\b|\bqhd\b|\bwqhd\b|\bwuxga\b|full hd|displayport|gaming|\buhd\b)).*\b(?:2[1-9]|3[0-9]|4[59])(?:\.\d)? ?(?:\"|”|″|inch)"),
 ("speaker", "TV & audio", r"speakers?\b|party ?box|boom ?box|\bstereo\b|karaoke|sound ?tower|مكبر صوت|مكبرات صوت|سماعة بلوتوث|سماعات بلوتوث|سبيكر|سماعة محمولة"),
 ("headphones", "TV & audio", r"سماعات|سماعة"),
 ("projector", "TV & audio", r"projector|بروجكتر|بروجيكتور|جهاز عرض"),
 ("monitor", "Laptops", r"\bmonitors?\b(?!ing)(?!.*(?:baby|blood))|شاشة كمبيوتر|شاشة ألعاب"),
 ("tv", "TV & audio", r"\btvs?\b|televisions?|\bqled\b|\boled tv|mini ?led|google tv|تلفزيون|شاشة سمارت"),
 ("streamer", "TV & audio", r"tv (?:box|stick)|fire tv|chromecast|\breceiver\b|echo (?:show|dot)|رسيفر"),
 ("ring", "Tablets & watches", r"\boura ring|smart ?ring\b|galaxy ring|aizo ring|خاتم ذكي|الخاتم الذكي"),
 ("watch", "Tablets & watches", r"smart ?watch|apple watch|galaxy (?:watch|fit)|watch (?:gt|fit|ultra|series|se|s\d|d\d|\d)|smart ?band|\bband \d|fitness (?:band|tracker)|ساعة ذكية|ساعة .{0,14}الذكية|ساعات ذكية"),
 ("tablet", "Tablets & watches", r"\bipad\b|\btablets?\b(?!s)|galaxy tab|matepad|redmi pad|xiaomi pad|honor pad|\btab [a-z]?\d|تابلت|آيباد|جهاز لوحي"),
 ("printer", "Accessories", r"\bprinters?\b|\bscanner\b|\btoner|ink cartridge|\binks?\b|طابعة|حبر|تونر"),
 ("laptop", "Laptops", r"laptop|notebook|macbook|chromebook|ideapad|thinkpad|vivobook|zenbook|omnibook|matebook|لابتوب|حاسوب محمول"),
 ("pc", "Laptops", r"\bpsu\b|80 ?plus|(?:modular|atx).*power supply|desktop|all-in-one pc|gaming pc|mac ?mini|\bimac\b|mini pc|\bcpu\b|graphics card|geforce|motherboard|حاسوب|كمبيوتر مكتبي"),
 ("console", "Gaming", r"playstation (?:5|4)(?: slim| pro)? ?(?:console|digital|disc)?|\bps5\b|\bps4\b|xbox series|nintendo switch|بلايستيشن"),
 ("controller", "Gaming", r"controller|dualsense|joystick|gamepad|يد تحكم"),
 ("mouse", "Accessories", r"\bmouse\b|\bmice\b|ماوس"),
 ("keyboard", "Accessories", r"keyboards?|كيبورد|لوحة مفاتيح"),
 ("network", "Accessories", r"router|\bmodem\b|wi-?fi extender|range extender|access point|أكسس بوينت|مقو[ّ]?ي واي|mesh wi-?fi|\bmi-?fi\b|network switch|راوتر|مقوي شبكة|مودم"),
 ("security", "Accessories", r"(?:security|surveillance|ip|wi-?fi|outdoor|indoor|dome|bullet|baby) camera|\bcctv\b|\bnvr\b|\bdvr\b|network video recorder|doorbell|smart lock|قفل ذكي|كاميرا مراقبة|كاميرات مراقبة|كاميرا أمان|مسجل فيديو|جرس باب"),
 ("camera", "Accessories", r"action camera|web ?cam|aputure|nanlite|godox|soft ?box|ring light|(?:video|studio) light|rgb led (?:light panel|tube)|\bgopro|osmo (?:pocket|action)|\bcamera\b|\bdrone\b|\bdji\b|instax|درون|كاميرا"),
 ("robotvac", "Home appliances", r"robot(?:ic)? ?vacuum|vacuum robot|\bdeebot|roborock|cleaning robot|مكنسة روبوت|روبوت المكنسة|مكنسة ذكية|robot"),
 ("vacuum", "Home appliances", r"vacuum|\bhoover\b|spot cleaner|steam mop|مكنسة|مكانس"),
 ("washdry", "Home appliances", r"washer[ -/&]*(?:and )?dryer|wash(?:er)? ?/? ?dry|غسالة ونشافة"),
 ("dishwasher", "Home appliances", r"dish ?washer|dish washer|جلاية|جلايات|غسالة صحون"),
 ("pwasher", "", r"pressure washer|car wash|ماكينة غسيل ضغط|غسيل ضغط"),
 ("washer", "Home appliances", r"washing machine|\bwasher\b|front load|top load|غسالة"),
 ("hairdryer", "Home appliances", r"hair ?dryer|hair (?:styler|curl(?:er|ing)|straightener|curler|clipper|trimmer)|straightener|curling|air ?wrap|air glam|سشوار|مجفف شعر|مصفف|مكواة شعر|تجعيد الشعر|مجعد|فرد الشعر"),
 ("dryer", "Home appliances", r"clothes dryer|tumble|condenser dryer|heat pump dryer|dryer\b|نشافة|مجفف ملابس"),
 ("shaver", "Home appliances", r"\bshavers?\b|trimmer|epilator|hair clipper|\bipl\b|toothbrush|multi ?grooming|ماكينة حلاقة|تشذيب|إزالة الشعر|فرشاة أسنان كهربائية"),
 ("fridge", "Home appliances", r"refrigerators?|\bfridge|freezers?|mini ?bar\b|side[ -]by[ -]side|bottom mount|top mount|ثلاجة|فريزر|براد"),
 ("microwave", "Home appliances", r"microwave|ميكروويف|مايكرويف"),
 ("airfryer", "Home appliances", r"air ?fry(?:er|ing)?s?|\bfryers?\b|قلاية"),
 ("hood", "Home appliances", r"\bhoods?\b|شفاط"),
 ("hob", "Home appliances", r"\bhobs?\b|hot plate|induction|مسطح|عين كهرباء"),
 ("cooker", "Home appliances", r"gas (?:cooker|oven|stove)|cooker 90|cooking range|burner|free ?standing (?:gas|cooker)|فرن غاز|طباخ|gas \d+ ?cm"),
 ("oven", "Home appliances", r"\bovens?\b|فرن"),
 ("multicooker", "Home appliances", r"rice cooker|pressure cooker|multi ?cooker|slow cooker|طنجرة كهربائية|طباخة أرز"),
 ("coffee", "Home appliances", r"espresso|coffee (?:maker|machine|grinder)|nespresso|cappuccino|إسبريسو|اسبريسو|ماكينة قهوة|صانعة قهوة|مطحنة قهوة"),
 ("kettle", "Home appliances", r"kettle|غلاية|كاتيل"),
 ("blender", "Home appliances", r"blenders?|smoothie|خلاط"),
 ("mixer", "Home appliances", r"stand mixer|hand mixer|dough mixer|kitchen machine|\bmixer\b|عجانة|عجان"),
 ("foodproc", "Home appliances", r"food pro(?:c|cc)essor|\bchopper|meat (?:grinder|mincer)|محضرة طعام|فرامة|مفرمة"),
 ("juicer", "Home appliances", r"juicer|citrus press|عصارة"),
 ("toaster", "Home appliances", r"toaster|sandwich ?maker|\bgrill\b|waffle|panini|محمصة|حماصة|توستر|شواية|صانعة ساندويش"),
 ("iron", "Home appliances", r"steam iron|\birons?\b(?! man)|garment steamer|\bsteamer\b|steam generator|مكوى|مكواة|كواية|بخار للملابس"),
 ("heater", "Home appliances", r"\bheaters?\b(?!.*water)|oil radiator|\bradiator|صوبة|دفاية"),
 ("ac", "Home appliances", r"air[ -]condition|\bsplit unit|\b\d(?:\.\d)?[ -]?ton\b|مكيف"),
 ("fan", "Home appliances", r"stand fan|tower fan|wall fan|ceiling fan|\bfan\b|مروحة"),
 ("air", "Home appliances", r"purifier|humidifier|dehumidifier|منقي هواء|مرطب"),
 ("water", "Home appliances", r"water (?:dispenser|cooler|heater|purifier)|موزع مياه|برادة مياه|كولر"),
 ("power", "Accessories", r"power strip|surge protect|extension (?:lead|socket)|\bups\b|smart (?:plug|switch|bulb)|وصلة توزيع"),
 ("phone", "Phones", r"\biphone|galaxy (?:s|a|m|z|note)|\bredmi\b|\bpoco\b|google pixel|\bhonor (?:x|magic|\d|play|choice)|\boppo\b|\bvivo\b|\brealme\b|\btecno\b|\binfinix\b|\bnokia\b|motorola|\bmoto g|\brazr\b|\bnubia\b|\bhuawei (?:nova|pura|mate)|smart ?phone|mobile phone|هاتف|موبايل"),
]
KINDS = [(k, c, re.compile(p, re.I)) for k, c, p in K]
CATEGORY = {**{k: c for k, c, _ in K}, "geyser": "Home appliances", "heatpump": "Home appliances"}
CATEGORY["smarthome"] = "Accessories"
CATEGORY["cooler"] = "Home appliances"
CATEGORY.update(sections.SECTION)
CATEGORY.update(photo.SECTION)
CATEGORY.update(cctv.SECTION)
CATEGORY["webcam"] = "Accessories"
# IKEA: only its electronics and appliances. Furniture, lamps, kitchenware and everything else stay out.
IKEA_KIND = [(k, re.compile(p, re.I)) for k, p in [
    ("powerbank", r"^power bank$"), ("smarthome", r"^hub for smart|(?:motion|window|quality|leakage|humidity) sensor$|^remote control$|^plug(?: with remote control)?$"),
    ("fridge", r"^(?:integrated |freestanding |built-in )?(?:fridge|freezer|refrigerator)"), ("dishwasher", r"dishwasher(?!.*(?:front|rack|basket))"), ("washdry", r"washer-?/?dryer|washing machine.*dryer"),
    ("washer", r"washing machine(?!.*(?:cabinet|front))"), ("microwave", r"^microwave"), ("oven", r"^(?:forced air |fan |combi |.*pyrolytic |built-in )?oven(?!.*(?:dish|glove|mitt|cabinet|serving|-safe))"),
    ("hob", r"(?:induction|gas|ceramic|glass) .*hob$|^hob\b"), ("hood", r"extractor hood|cooker hood"), ("air", r"^air purifier"), ("speaker", r"speaker$|speaker lamp"), ("charger", r"wireless charger$|usb charger$|^battery charger"), ("power", r"smart plug|power strip")]]
# store categories used only when the title says nothing clear
STORE_CAT_SKIP = re.compile(r"cookware|toy|perfume|watches$|watches\b(?<!smart watches)|textile|عطور|شنط|أدوات|عدد|car care|بودرة|كريم|skin care|hardware & tools|construction", re.I)


SAFE = re.compile(r"(?:(?:dishwasher|microwave|freezer|oven|fridge)(?:[ ,&/-]|&amp;|and)*)+(?:safe|proof|friendly)\b", re.I)  # "dishwasher safe" is not a dishwasher


def kind_of(title, cat):
    """Kind of product, or '' if it is not electronics / a home appliance."""
    title = SAFE.sub(" ", title)
    if NOT_ELECTRONICS.search(title) or TOOLS.search(title):
        return ""
    # "TV + free wall bracket", "Laptop with bag": judge by the part before the extra
    main = re.split(r"\s\+\s?(?:free|هدية)|\bwith\b(?! ?out)|\s?\+\s?free| مع | مزود", title, maxsplit=1, flags=re.I)[0]
    if len(main) < 12:
        main = title
    # "Case for iPhone", "كفر لجهاز": what comes before "for" is the product
    head = re.split(r"\bfor\b|\bcompatible\b| لجهاز | لهاتف | لـ ", main, maxsplit=1, flags=re.I)[0]
    for text in (head if len(head) > 7 else main, main, title):
        for k, c, rx in KINDS:
            if rx.search(text):
                # an accessory word anywhere before "for" already matched above; a device named only after "for" is not a device
                if text is not head and k in ("phone", "tablet", "laptop", "watch", "console", "tv") and head != main:
                    return kind_from_cat(cat)
                return k if c else ""
    return kind_from_cat(cat)


# accessories count only when they belong to a device ("soap holder", "cushion cover" do not)
GADGET = re.compile(r"phone|mobile|\bgalaxy|\bipad|tablet|laptop|macbook|\bwatch|airpods|ear ?buds|usb|hdmi|type-?c|lightning|magsafe|magnetic|wireless|charg|camera|gopro|\bdji|playstation|\bps[45]\b|xbox|nintendo|\btvs?\b|monitor|printer|ethernet|cat ?[5678]|audio|bluetooth|vacuum|coffee|espresso|purifier|selfie|\bmic|car (?:holder|mount)|هاتف|هواتف|موبايل|جوال|آيفون|ايفون|جالاكسي|آيباد|تابلت|لابتوب|ماك ?بوك|ساعة ذكية|ساعة آبل|كاميرا|شاحن|لاسلكي|مغناطيسي|بلوتوث|شاشة|تلفزيون|مكنسة|قهوة", re.I)
NEEDS_GADGET = {"part", "protector", "case", "strap", "cable", "mount", "adapter", "pen"}
# a "phone" for 12 JOD is really something for a phone
FLOOR = {"powerstation": 120, "phone": 45, "tablet": 45, "laptop": 110, "tv": 60, "monitor": 30, "fridge": 45, "washer": 60, "ac": 100, "geyser": 30, "heatpump": 600, "console": 90, "watch": 10}


def eans(r):
    """Barcodes (EAN-13 / UPC) of a listing. The last digit must be right, so shop numbers are not taken for barcodes."""
    out = set()
    for x in (r.get("gtin"), r.get("sku"), *re.findall(r"\b\d{12,13}\b", r["title"])):
        x = re.sub(r"\s", "", str(x or "")).split("-")[0]
        if re.fullmatch(r"\d{12,13}", x):
            x = x.zfill(13)
            # 02 and 2x are made up inside a shop; long rows of zeros are placeholders
            if (10 - sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(x[:12])) % 10) % 10 == int(x[12]) and x[0] != "2" and x[:2] != "02" and "00000" not in x:
                out.add(x)
    return out


def agree(rows):
    """Stores describe the same model differently ("12 Microphones" in a headphone title). When the exact model number
    is sold by several stores at a similar price, the type most of them say wins."""
    by = collections.defaultdict(list)
    for r in rows:
        if not r["used_cat"].startswith("IKEA:"):
            for c in codes(r["title"]) | {"EAN" + x for x in eans(r)}:
                if len(c) >= 6 and re.search("[A-Z]", c) and not SPEC.search(c):
                    by[c].append(r)
    for c, g in sorted(by.items()):
        if len(g) > 30 or len({r["store"] for r in g}) < 2 or len({r["kind"] for r in g}) < 2:
            continue
        votes = {}
        for r in g:
            if r["kind"]:
                votes.setdefault(r["kind"], set()).add(r["store"])
        # a tie: the real device wins over words that are often only a feature of it
        best = max(sorted(votes), key=lambda k: (len(votes[k]), k not in FEATURE))
        ref = sorted(r["price_jod"] for r in g if r["kind"] == best)
        mid = ref[len(ref) // 2]
        for r in g:
            if r["kind"] != best and mid / 1.6 <= r["price_jod"] <= mid * 1.6 and (best in EXTRA or not (NOT_ELECTRONICS.search(r["title"]) or TOOLS.search(r["title"]))) and (r["kind"] or not sections.OUT.search(r["title"])):
                r["kind"] = best


SPEC = re.compile(r"^I[3579]\d{4}|^\d{4,5}(?:F|K|KF|HX|H|U|X|X3D)$|INCH|PORT$|MBPS|GBPS|MTS$|MAH|^(?:BE|AX|AC)\d+$|DDR|HDMI|^RTX|^CR\d+$|LUMEN|WATT|HZ$")
FEATURE = {"part", "storage", "speaker", "mic", "case", "cable", "charger", "adapter", "mount", "network", "fan", "power", "protector"}


LAST = ["washdry", "washer", "dishwasher", "oven", "cooker", "hob", "water", "kettle", "blender", "toaster"]


def sa_kind(kind, t):
    if re.search(r"desert (?:air )?cooler|evaporative|\bair cooler\b|(?:مكيف|مبرد) (?:صحراوي|هواء)", t, re.I) and not re.search(r"\bpad\b|pump|cover|motor|filter for", t, re.I):
        return "cooler"
    if kind == "ac" and re.search(r"straw|\bhp\b", t, re.I) and not re.search(r"btu|ton\b", t, re.I):
        return "cooler"
    if kind in ("washer", "dryer", "washdry"):
        return "washdry" if re.search(r"combo(?!.*\btub)|washer[ -/&]*(?:and )?dryer|dry(?:ing|er)? 100%|100% dry|wash\S* ?\d* ?(?:kg)?.{0,14}\bdry(?:er|ing)? \d+ ?kg|\d+ ?/ ?\d+ ?kg", t, re.I) else kind
    if re.search(r"water (?:dispenser|cooler)|dispenser.*water|loading (?:hot|cooler)|موزع مياه|برادة", t, re.I) and not re.search(r"refrigerator|fridge|filter for|ice maker only", t, re.I) and kind in ("washer", "part", "cooler", "kettle", "", "water"):
        return "water"
    if kind in ("airfryer", "part") and re.search(r"built-?in.*oven|\boven\b.*(?:8 programs|gas|electric).*60", t, re.I):
        return "oven"
    return kind


def sa_agree(rows):
    """Saudi shops: the type most shops give to one model wins, also when the number is written with other endings."""
    by = collections.defaultdict(list)
    for r in rows:
        r["kind"] = sa_kind(r["kind"], r["title"])
        for c in codes(r["title"]) | codes(r.get("sku", "")):
            if len(c) >= 6 and re.search("[A-Z]", c) and not SPEC.search(c):
                by[c].append(r)
    keys, root = sorted(by), {}
    for n, c in enumerate(keys):
        root.setdefault(c, c)
        for d in keys[n + 1:n + 40]:
            if not d.startswith(c):
                break
            if same_code(c, d):
                root.setdefault(d, root[c])
    fam = collections.defaultdict(dict)
    for c in keys:
        for r in by[c]:
            fam[root[c]][id(r)] = r
    for g in fam.values():
        g = list(g.values())
        if len(g) > 40 or len({r["store"] for r in g}) < 2 or len({r["kind"] for r in g}) < 2:
            continue
        votes = {}
        for r in g:
            if r["kind"]:
                votes.setdefault(r["kind"], set()).add(r["store"])
        if not votes:
            continue
        best = max(sorted(votes), key=lambda k: (len(votes[k]), k not in FEATURE | {"tableware", "kitchentool", "airfryer", "hardware", "cookware"}, -LAST.index(k) if k in LAST else -99))
        ref = sorted(r["price_jod"] for r in g if r["kind"] == best)
        mid = ref[len(ref) // 2]
        for r in g:
            if r["kind"] != best and mid / 1.6 <= r["price_jod"] <= mid * 1.6:
                r["kind"] = best


def refine(kind, title, cat, price):
    if kind in NEEDS_GADGET and not GADGET.search(title) and not GADGET.search(cat):
        return ""
    if kind == "powerstation" and (price < FLOOR[kind] or re.search(r"\bcase\b|cover|\bbag\b|cable", title, re.I)):
        return "powerbank" if price < 120 else "power"
    if price < FLOOR.get(kind, 0):
        return "case" if GADGET.search(title) and kind in ("phone", "tablet", "laptop") and not re.search("notebook", title, re.I) else ""
    return kind


def kind_from_cat(cat):
    if not cat or STORE_CAT_SKIP.search(cat):
        return ""
    for k, c, rx in KINDS:
        if rx.search(cat.replace("&amp;", "&")):
            return k if c else ""
    return ""


# ---------------------------------------------------------------- 2. facts in a title
BRANDS = {
    "apple": "Apple", "iphone": "Apple", "ipad": "Apple", "macbook": "Apple", "airpods": "Apple", "imac": "Apple",
    "samsung": "Samsung", "galaxy": "Samsung", "سامسونج": "Samsung", "xiaomi": "Xiaomi", "redmi": "Xiaomi", "poco": "Xiaomi", "شاومي": "Xiaomi",
    "honor": "Honor", "huawei": "Huawei", "هواوي": "Huawei", "oppo": "Oppo", "vivo": "Vivo", "realme": "Realme", "tecno": "Tecno",
    "infinix": "Infinix", "ecoflow": "EcoFlow", "إيكوفلو": "EcoFlow", "kodak": "Kodak", "كوداك": "Kodak", "أنكر": "Anker", "solix": "Anker", "سوليكس": "Anker", "nokia": "Nokia", "motorola": "Motorola", "moto": "Motorola", "google": "Google", "pixel": "Google",
    "oneplus": "OnePlus", "hp": "HP", "dell": "Dell", "lenovo": "Lenovo", "asus": "Asus", "acer": "Acer", "msi": "MSI", "lg": "LG",
    "sony": "Sony", "سوني": "Sony", "playstation": "Sony", "ps5": "Sony", "xbox": "Microsoft", "nintendo": "Nintendo", "tcl": "TCL",
    "hisense": "Hisense", "jbl": "JBL", "anker": "Anker", "soundcore": "Anker", "kingston": "Kingston", "sandisk": "SanDisk",
    "logitech": "Logitech", "canon": "Canon", "nikon": "Nikon", "dji": "DJI", "philips": "Philips", "braun": "Braun", "krups": "Krups",
    "tefal": "Tefal", "ninja": "Ninja", "dyson": "Dyson", "bosch": "Bosch", "whirlpool": "Whirlpool", "ariston": "Ariston",
    "beko": "Beko", "vestel": "Vestel", "conti": "Conti", "magic": "Magic", "ecovacs": "Ecovacs", "delonghi": "De'Longhi",
    "de'longhi": "De'Longhi", "kenwood": "Kenwood", "moulinex": "Moulinex", "cecotec": "Cecotec", "ufesa": "Ufesa", "tapo": "Tapo",
    "tp-link": "TP-Link", "dahua": "Dahua", "steamone": "SteamOne", "skyworth": "Skyworth", "candy": "Candy", "electrolux": "Electrolux",
}
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
# things that look like a model number but are a spec or a chip
SPEC = re.compile(r"^(?:\d+(?:WATTS?|LITS?|LTRS?|GMIN|GRAMS?|BTUS?|HOURS?|HROURS|FUNCTIONS?|BURNERS?|MINS?|SEC|PERSONS?|GB|TB|MB|MAH|WH?|KW|HZ|KHZ|IN|INCH|L|LTR|LITER|LITRE|KG|G|MM|CM|M|PA|KPA|BTU|K|MP|V|A|AH|RPM|ML|FPS|PCS?|DPI|MBPS|GBPS|H|HR|HRS|HOURS|NM|BAR|SETS?|TON|CORE|TH|ND|RD|IN1|WAY|PORT|PORTS|CH|CHANNELS?|PROGRAMS?|D|P|X|DB|NITS|YEARS?|MONTHS?|POE|HDDS?|LED|GEN|SPEED|CUPS?|STAGE|LAYERS?|GHZ\w*|MHZ|PIECES?|CORES|MS|MTS|DEGREES?|BIT|MG|CC|PACKS?|COUNT|GBE|VA|PSI|MET(?:ER|RE)S?|AWG|PINS?|INH|KMH|DIGITS?|STEPS?|KEYS?|POCKETS?|GM|LINES?|TOOTH|TEETH|OUTLETS?|CTFCT|HP|CMS?|MMX|INCHES)"
                  r"|80PLUS\w*|(?:AX|AC|BE)\d{3,5}|80211\w*|\d+X\d+\w*|I[3579]\d*\w*|\d{4,5}(?:H|HX|U|P|HS|HK|KF|F|HQ|G\d)|RTX\w+|GTX\w+|RX\d+\w*|DDR\d\w*|LPDDR\w*|HDR\w*|WIFI\w*|BT\d+|USB\w*|HDMI\w*|IP[X\dX]\w*|IPX?\d+|TYPE\w|WIN\d+|ANDROID\d+|4K\w*|8K\w*|FHD\w*|QHD\w*|UHD\w*|1080P|2160P|R\d{1,3}|GPT\d?|PD\d+W?|QC\d\w*|S?\d{2,3}V\w*|IOS\d+|INCH\d+|M\d|A\d{2}(?:PRO)?|5G\w*|4G\w*|MP3|AAA?\d*|CLASS\d+|CORE\w*|ULTRA\d*|GALAXY\w+|IPHONE\w+|IPAD\w*|IP\d+\w*|SERIES\d+|XBOX\w*)$")
STORE_SKU = re.compile(r"^[A-Z]{3}\d{4}ST\d+$|^\d+[A-Z]?$")  # the stores' own numbers


SA_SPEC = re.compile(r"^\d+(?:CU|CUFT|CFT|CF|FT|LI|LTRS|PLACE\w*|SETTING\w*|SERIES|HX|PROGRAM\w*|BAR)$|^R(?:32|290|410A?|134A?|600A?)$|^(?:WEBOS|LGA|INSTA|TIZEN|QNED|QLED|OLED|VIDAA)\d+$|^\d{2,3}CU")


def codes(text):
    """Maker model numbers in a text, without spaces or dashes."""
    out = set()
    for t in re.findall(r"[A-Z0-9][A-Z0-9\-/.]{3,}", (text or "").upper().translate(DIGITS)):
        raw = re.sub(r"[^A-Z0-9]", "", t)
        if SA:
            if SA_SPEC.match(raw):
                continue
            raw = re.sub(r"^SS(?=(?:WA|WW|WD|WF|DV|RT|RS|RF|RR|RL|RZ|UA|QA|AR|MS|MG|MC|DW)\d)|^LG(?=\d\d)", "", raw)
            raw = re.sub(r"(?<=\d[CH]\d)(?:[NUS][KJ]\d|NR\d|SN\d)+$", "", raw)  # LG: AM182C0.UK2-NK2 is AM182C0
        if STORE_SKU.match(raw) or SPEC.match(raw):
            continue
        if len(raw) >= 5 and re.search("[A-Z]", raw) and len(re.findall(r"\d", raw)) >= 2:
            if "/" in t and all(SPEC.match(re.sub(r"[^A-Z0-9]", "", x)) or len(x) < 3 for x in t.split("/")):
                continue
            out.add(raw)
    return out


REGION = re.compile(r"^(?:JO|JOR|LV|UK|EU|ME|MEA|LEV|BK|WH|BLK|WHT|N|GY|SL|\d{2}|\d|AE|A|B|APZPELF|XTW|TW)$")


# Saudi shops: one writes the short model, another adds the maker's market letters (LK182H0 = LK182H0.NK0, DV80T7220BX = DV80T7220BX/YL)
SA_END = re.compile(r"^(?:YL|ZA|SG|SA|SSSA|SSA|MG|MF|ME|MEA|60HZ|GIFT|[NUS]K\d(?:[NU]K\d)?|[NU]J\d|NR\d|SN\d|T3|T3N|T3DB\w{0,3}|A\w{2,3}N?(?:NAG|GH|AG)|AM[A-Z]{1,2}|E|A|CE|GMRSA|20\d\d)$")
SA_COLOUR = re.compile(r"^(?:W|B|S|WH|BK|BL|BLK|WHT|SS|BZ|WZ|BCE|WZE|BZE|H)$")  # only at almost the same price


def same_code(a, b):
    if SA:  # SRS-ULT50 and SRS-ULT500 are two products: the same number with one more digit
        p, q = sorted((a, b), key=len)
        if q.startswith(p) and len(q) > len(p) and p[-1].isdigit() and q[len(p)].isdigit():
            return False
    if a == b:
        return True
    s, l = sorted((a, b), key=len)
    if not l.startswith(s) or len(s) < 6:
        return False
    if SA and len(s) >= 6 and (SA_END.match(l[len(s):]) or SA_COLOUR.match(l[len(s):])):
        return True
    return bool(REGION.match(l[len(s):]))


def gb(text):
    t = (text or "").lower().translate(DIGITS).replace("جيجابايت", "gb").replace("تيرابايت", "tb")
    v = [int(n) * (1024 if u == "tb" else 1) for n, u in re.findall(r"(\d+)\s*(gb|tb)\b", t)]
    v += [int(b) for b in re.findall(r"\b\d{1,2}\s*/\s*(\d{2,4})\s*gb", t)]
    return v


def storage(title, variant):
    for src in (variant, title):
        v = [256 if n == 265 else n for n in gb(src) if n >= 32]   # "265GB" is a store typo
        if v:
            return v[0] if len(set(v)) == 1 else (None if src == title else max(v))
    return 0


def rams(title, variant):
    t = f"{title} {variant}".lower().translate(DIGITS)
    v = {n for n in gb(t) if 1 < n < 32}
    v |= {int(a) for a in re.findall(r"\b(\d{1,2})\s*/\s*\d{2,4}\s*gb", t)}
    v |= {int(a) for a in re.findall(r"\bram\s*(\d{1,2})\b", t)}
    for a, b in re.findall(r"(\d{1,2})\s*(?:gb)?\s*\+\s*(\d{1,2})\s*(?:gb)", t):
        if int(b) < 32:
            v |= {int(a), int(a) + int(b)}
    return v


def inches(title, variant):
    for src in (variant, title):
        t = (src or "").lower().translate(DIGITS)
        v = re.findall(r"(\d{2,3}(?:\.\d+)?)\s*(?:\"|”|″|''|-?\s?inch|‑inch|in\b|بوصة|إنش|انش)", t)
        v = {round(float(x)) for x in v if 20 <= float(x) <= 120}
        if v:
            return v
    return set()


USED = re.compile(r"\bused\b|like new|refurb|open ?box|renewed|pre-?owned|مستعمل|مجدد", re.I)
PHONE_NOISE = re.compile(r"\b(?:apple|samsung|xiaomi|mobile|phone|smartphone|smart phone|dual|sim|card|open|market|ver|version|with|new|5g|4g|lte|official|warranty|esim|ram|rom|edition|international|global|middle east)\b", re.I)
PHONE_RX = [
    re.compile(r"(iphone)\s*(\d{2}e?|air|se|duo)\s*(pro ?max|pro|plus|mini)?", re.I),
    re.compile(r"(galaxy)\s*(s\d{2}e?|a\d{2}s?|m\d{2}|z ?fold ?\d|z ?flip ?\d|note ?\d{2})\s*(ultra|plus|\+|fe|edge)?", re.I),
    re.compile(r"(redmi note|note)\s*(\d{2}[a-z]?)\s*(pro ?max|pro ?plus|pro ?\+|pro|s\b)?(?=.*(?:xiaomi|redmi|\d))", re.I),
    re.compile(r"(redmi)\s*(a?\d{1,2}[a-z]?)\s*(pro|plus|\+)?", re.I),
    re.compile(r"(poco)\s*([a-z]\d{1,2}[a-z]?)\s*(pro|ultra|plus)?", re.I),
    re.compile(r"(honor)\s*(?:choice\s*|mobile\s*)?(magic ?v?\d+|play ?\d+\w?|x\d+\w?|t\d+|\d{3})\s*(lite|pro|plus|\+|smart)?", re.I),
    re.compile(r"(infinix)\s*(?:mobile\s*)?((?:hot|smart|note|gt)\s*\d+i?)\s*(pro ?plus|pro ?\+|pro|plus|\+)?", re.I),
    re.compile(r"(tecno)\s*((?:spark|camon|pova|pop)\s*(?:go\s*)?\d+c?)\s*(pro ?plus|pro|premier|ultra)?", re.I),
    re.compile(r"(oppo)\)?\s*(?:موديل\s*)?(?:رينو\s*)?\(?(reno ?\d+|a\d+\w?|find ?\w\d+)\s*(f\b|pro|x\b)?", re.I),
    re.compile(r"(pixel)\s*(\d+a?)\s*(pro ?xl|pro ?fold|pro)?", re.I),
    re.compile(r"(razr|edge|moto g)\s*(\d+)\s*(ultra|pro|fusion|neo|plus)?", re.I),
    re.compile(r"(nova|pura)\s*(\d+\w?)\s*(max|pro|ultra|plus|se|i\b)?", re.I),
]


def phone_name(title):
    t = title.translate(DIGITS)
    for rx in PHONE_RX:
        m = rx.search(t)
        if m:
            fam, num, tail = (re.sub(r"\s+", "", (x or "").lower()) for x in m.groups())
            fam = {"note": "redminote"}.get(fam, fam)
            tail = tail.replace("+", "plus")
            five = "5g" if re.search(r"\b5g\b", t, re.I) and fam not in ("iphone",) else ""
            return f"{fam} {num} {tail}".strip(), five
    return "", ""


AR_EN = [("ريفر", "river"), ("ديلتا", "delta"), ("ماكس", "max"), ("بلس", "plus"), ("ألترا", "ultra"), ("برو", "pro"), ("إير", "air"),
         ("ميني", "mini"), ("سوليكس", "solix"), ("كوداك", "kodak"), ("الجيل الثاني", "gen 2"), ("دي جي آي باور", "dji power"), ("باور تانك", "powertank")]


def station_name(title):
    """'EcoFlow RIVER 3 Max' and 'إيكوفلو ريفر 3 ماكس' -> 'river3max'. '' if the title gives no clear model."""
    t = title.lower().translate(DIGITS)
    for a, b in AR_EN:
        t = t.replace(a, b)
    m = re.search(r"\b(river|delta)\s*(pro)?\s*(\d)\s*(c\b)?", t)
    if m:
        extra = [w for w in ("max", "plus", "ultra", "pro", "air", "ups", "mini") if re.search(rf"\b{w}\b", t)]
        size = re.search(rf"{m[1]}\s*3\s*(1500|1000|2000)\b", t)
        return m[1] + m[3] + (m[4] or "") + "".join(extra) + (size[1] if size else "")
    m = re.search(r"\b([cf]\d{3,4}x?)\b(\s*dc\b)?", t)
    if m and "solix" in t:
        return m[1] + ("dc" if m[2] else "") + ("gen2" if re.search(r"gen\s*2", t) else "") + ("+panel" if re.search(r"\+.*(?:panel|لوح)", t) else "")
    m = re.search(r"kodak\s*(s\d{3,4})\b", t) or re.search(r"(powertank[ -]?600)", t) or re.search(r"(dji power \d{3,4}(?: mini| v2)?)", t)
    return re.sub(r"\W", "", m[1]) if m else ""


SHORT = {"powerbank", "charger", "cable", "adapter", "earbuds", "headphones", "speaker", "mic", "mouse", "keyboard", "network", "powerstation"}


def short_codes(title):
    """Short maker numbers like PB92 or K10 that codes() skips."""
    return {t for t in re.findall(r"\b[A-Z]{1,3}-?\d{2,3}[A-Z]?\b", title) if not SPEC.match(t.replace("-", "")) and not re.match(r"(?:PD|QC|IP|BT|USB|CAT|ANC|LED|RGB|XM)", t)}


def brand_of(title):
    for w in re.findall(r"[a-z][a-z'\-]*\d?|[\u0600-\u06ff]+", title.lower()):
        if w in BRANDS:
            return BRANDS[w]
    return ""


# ---------------------------------------------------------------- brand shown on the site (for the brand filter)
# Only for display: matching uses brand_of() above.
MAKERS = """Apple Samsung Xiaomi Honor Huawei Oppo Vivo Realme Tecno Infinix Nokia Motorola OnePlus HP Dell Lenovo Asus Acer MSI LG Sony Microsoft
Nintendo TCL Hisense JBL Anker Kingston SanDisk Logitech Canon Nikon DJI Philips Braun Krups Tefal Ninja Dyson Bosch Whirlpool Ariston Beko Vestel Conti
Ecovacs De'Longhi Kenwood Moulinex Cecotec Ufesa Tapo TP-Link Dahua SteamOne Skyworth Candy Electrolux EcoFlow Kodak Yesido Ugreen Mcdodo Lenyes WiWU Belkin
Promate Joyroom Acefast Haing Sona Redragon Fantech Panasonic Sharp Havit Baseus Meetion Ariete Remax Shark Powerology Geepas Princess Gorenje Makita Samix
Ingco Hoover Frigidaire Haier Toshiba Hitachi Daewoo Midea Gree Arzum Ferre Simfer Lexical Sonifer Tornado Hyundai Castro Sayona Toyohama AUX G-Guard CHiQ
CEMOR Ignis Bissell Olsenmark BaByliss Remington Rowenta Severin Sencor Nutricook Cosori Bose Marshall Sennheiser Beats Harman Razer HyperX Corsair Gigabyte
GameMax ADATA Crucial Seagate Hikvision Ezviz Imou Garmin Fitbit Amazfit Haylou QCY Soundpeats Edifier Creative Epson Brother Pantum Nespresso Smeg KitchenAid
Russell-Hobbs Black+Decker Bompani Glemgas Siemens Miele AEG Zanussi Indesit Hotpoint Kumtel Fakir Karcher Roborock Dreame iRobot Eufy Insta360 GoPro Fujifilm
Oral-B Gillette Rozia VGR Kemei Trust Rapoo Genius A4Tech Spigen Nillkin Uniq PanzerGlass ESR Mophie Energizer Duracell Varta Porodo Dobe Hoco Usams Borofone
Orico Vention Mercusys D-Link Tenda Netgear Ubiquiti Zotac Intel AMD Sapphire NZXT DeepCool Lexar PNY Transcend Verbatim Aula Berlinger-Haus Home-Electric
Super-Crest National-Sonic Perfect-House Green-Lion General-Viva Blaupunkt Grundig Black-Shark Ulefone Blackview Nothing itel ZTE Nubia Alcatel Meta Oculus
Prestigio ViewSonic BenQ AOC Philco Wansa Magefesa Taurus Solac Jura Gaggia Saeco Sage Breville Nutribullet Vitamix Cuisinart Oster Hamilton-Beach Izola
Rush-Brush Toby's Kospet Mibro Noise Boya Hollyland Saramonic Rode Maono Fifine Audio-Technica Jabra Plantronics Poly Yealink Grandstream Al-Baik ALBAIK Arshia
Vidvie Awei Celebrat LDNIO Budi Nitecore Momax Mcdodo Eltech WaterPlus Bestway Trista Tekmaz Spark Jmary Skinarma XO Elba KDK Divoom Samax Sades Proove Flipper Petra Bluetti Home-Master Olympia Godox Nanlite Aputure Amaran SmallRig Ulanzi Neewer Sigma Tamron Viltrox Laowa DZOFilm Tokina KingJoy Manfrotto Benro Kupo Zhiyun Colbor Nicefoto Falcam PGYTECH Lowepro Feelworld Atomos Blackmagic Telesin K&F EIRMAI Jmary Polaroid Panasonic Zeiss Samyang TTArtisan Yongnuo FilmGear Sirui Frying""".replace(" Frying", "").split()
MAKER = {b.replace("-", " ").lower() if b in ("Russell-Hobbs", "Berlinger-Haus", "Home-Electric", "Super-Crest", "National-Sonic", "Perfect-House", "Green-Lion",
         "General-Viva", "Black-Shark", "Hamilton-Beach", "Rush-Brush", "Home-Master", "Al-Baik") else b.lower(): b.replace("-", " ") if "-" in b and b not in
         ("TP-Link", "D-Link", "G-Guard", "Oral-B", "Audio-Technica") else b for b in MAKERS}
MAKER.update({"total": "Total", "jadever": "Jadever", "ingco": "Ingco", "workpro": "Workpro", "makita": "Makita", "dewalt": "DeWalt", "milwaukee": "Milwaukee", "emtop": "Emtop", "stanley": "Stanley", "crown": "Crown", "casio": "Casio", "karaca": "Karaca", "luxor": "Luxor", "artline": "Artline", "lego": "LEGO", "barbie": "Barbie", "hot wheels": "Hot Wheels", "nerf": "Nerf", "play-doh": "Play-Doh", "clementoni": "Clementoni", "hape": "Hape", "funko": "Funko", "playmobil": "Playmobil", "our generation": "Our Generation", "staedtler": "Staedtler", "faber-castell": "Faber-Castell", "faber castell": "Faber-Castell", "crayola": "Crayola", "maped": "Maped", "bazic": "Bazic", "pilot": "Pilot", "stabilo": "Stabilo", "leitz": "Leitz", "jansport": "JanSport", "eastpak": "Eastpak", "herschel": "Herschel", "kipling": "Kipling", "samsonite": "Samsonite", "chicco": "Chicco", "philips avent": "Philips Avent", "avent": "Philips Avent", "tommee tippee": "Tommee Tippee", "joie": "Joie", "cybex": "Cybex", "graco": "Graco", "maybelline": "Maybelline", "flormar": "Flormar", "topface": "Topface", "golden rose": "Golden Rose", "bioderma": "Bioderma", "la roche-posay": "La Roche-Posay", "la roche posay": "La Roche-Posay", "vichy": "Vichy", "cerave": "CeraVe", "eucerin": "Eucerin", "garnier": "Garnier", "pyrex": "Pyrex", "contigo": "Contigo", "hydro flask": "Hydro Flask", "berlinger haus": "Berlinger Haus", "intex": "Intex", "adidas": "Adidas", "al baik": "Albaik", "albaik": "Albaik", "soundcore": "Anker", "solix": "Anker", "redmi": "Xiaomi", "poco": "Xiaomi", "delonghi": "De'Longhi", "steelseries": "SteelSeries",
              "western digital": "Western Digital", "cooler master": "Cooler Master", "homeelectric": "Home Electric", "g guard": "G-Guard", "tp link": "TP-Link",
              "سامسونج": "Samsung", "سامسونغ": "Samsung", "شاومي": "Xiaomi", "هواوي": "Huawei", "سوني": "Sony", "أنكر": "Anker", "انكر": "Anker", "سوليكس": "Anker", "آبل": "Apple", "ابل": "Apple",
              "ال جي": "LG", "إل جي": "LG", "تي سي إيل": "TCL", "تي سي ال": "TCL", "هايسنس": "Hisense", "فيليبس": "Philips", "براون": "Braun", "كرابس": "Krups", "تيفال": "Tefal", "تفال": "Tefal", "نينجا": "Ninja",
              "دايسون": "Dyson", "بوش": "Bosch", "كونتي": "Conti", "ديلونجي": "De'Longhi", "كينوود": "Kenwood", "مولينكس": "Moulinex", "سيكوتك": "Cecotec", "يوفيسا": "Ufesa", "إيكوفلو": "EcoFlow",
              "إيكوفاكس": "Ecovacs", "كوداك": "Kodak", "يسيدو": "Yesido", "يوجرين": "Ugreen", "مك دودو": "Mcdodo", "لينييس": "Lenyes", "بيلكن": "Belkin", "بلكن": "Belkin", "بروميت": "Promate", "جوي روم": "Joyroom",
              "باسوس": "Baseus", "باناسونيك": "Panasonic", "شارب": "Sharp", "هافيت": "Havit", "أرييتي": "Ariete", "ريماكس": "Remax", "شارك": "Shark", "باورولوجي": "Powerology", "جيباس": "Geepas", "غورينجي": "Gorenje",
              "جورينجي": "Gorenje", "ماكيتا": "Makita", "هوفر": "Hoover", "فريجيدير": "Frigidaire", "هاير": "Haier", "توشيبا": "Toshiba", "هيتاشي": "Hitachi", "ميديا": "Midea", "أرزوم": "Arzum", "كاندي": "Candy",
              "ويرلبول": "Whirlpool", "بيكو": "Beko", "إلكترولوكس": "Electrolux", "هوم إلكتريك": "Home Electric", "هوم إليكتريك": "Home Electric", "أولسن مارك": "Olsenmark", "بيبي ليس": "BaByliss", "لوجيتك": "Logitech",
              "لوجيتيك": "Logitech", "لينوفو": "Lenovo", "أسوس": "Asus", "ديل": "Dell", "دي جي آي": "DJI", "ووتر بلس": "WaterPlus", "روبوروك": "Roborock", "دريمي": "Dreame", "أمازفيت": "Amazfit", "سكاي وورث": "Skyworth", "la germania": "La Germania", "magic chef": "Magic Chef", "insta": "Insta360", "كارشر": "Karcher", "سيكوتيك": "Cecotec", "ريمكس": "Remax", "جيماري": "Jmary", "أيس فاست": "Acefast", "ايس فاست": "Acefast", "تي سي إل": "TCL", "vivo mobile": "Vivo"})
# names of devices: they tell the maker only when the product is that device, not a case or cable for it
DEVICE = {"iphone": "Apple", "ipad": "Apple", "macbook": "Apple", "imac": "Apple", "airpods": "Apple", "airtag": "Apple", "apple watch": "Apple", "magsafe": "Apple", "galaxy": "Samsung", "pixel": "Google",
          "chromecast": "Google", "playstation": "Sony", "ps5": "Sony", "ps4": "Sony", "dualsense": "Sony", "xbox": "Microsoft", "surface": "Microsoft", "deebot": "Ecovacs", "آيفون": "Apple", "ايفون": "Apple", "آيباد": "Apple", "جالاكسي": "Samsung", "بلايستيشن": "Sony"}
_rx = lambda d: re.compile(r"(?<![\w'])(?:" + "|".join(sorted(map(re.escape, d), key=len, reverse=True)) + r")(?![\w])", re.I)
MAKER_RX, DEVICE_RX = _rx(MAKER), _rx(DEVICE)
FOR = re.compile(r"\bfor\b|\bcompatible\b|\bfits\b| لجهاز | لهاتف | لهواتف | لساعة | لسماعات | متوافق| لـ ?| لآيفون| لايفون", re.I)


def vendor_brand(o):
    """The brand the shop itself gives, when it is really a brand: it is written in the title and is not the shop's own name."""
    v = re.sub(r"\s+", " ", o.get("vendor") or "").strip()
    if not 2 < len(v) < 26 or v.lower() == o["store"].lower() or not re.search(rf"(?<!\w){re.escape(v)}(?!\w)", o["title"], re.I):
        return ""
    return BRAND_CASE.setdefault(re.sub(r"\W", "", v.lower()), v if not v.isupper() or len(v) < 5 else v.title())


BRAND_CASE = {}


def shown_brand(title, category):
    head = FOR.split(title, maxsplit=1)[0]
    m = MAKER_RX.search(head)
    if m:
        return MAKER[m[0].lower()]
    if category != "Accessories":
        m = DEVICE_RX.search(head)
        if m:
            return DEVICE[m[0].lower()]
    # "… from Anker" at the end of a title
    m = re.search(r"(?:\bby|\bfrom|من)\s+([^|,،]{2,20})$", title)
    m = m and MAKER_RX.search(m[1])
    return MAKER[m[0].lower()] if m else ""


# ---------------------------------------------------------------- 3. grouping
def esim_only(t):
    """US phones without a SIM slot are a cheaper, different version. 'SIM + eSIM' is the normal one."""
    if re.search(r"e-?sim only|us(?:a)? version", t, re.I):
        return True
    return bool(re.search(r"e-?sim", t, re.I)) and not re.search(r"physical|nano|dual|(?<!e)(?<!e-)\bsim\b|\+", t, re.I)


# names of one company that stores use for the same product
FAMILY = {"Eufy": "Anker", "Tapo": "TP-Link", "Mercusys": "TP-Link", "Harman": "JBL", "Beats": "Apple", "Black Shark": "Xiaomi", "HyperX": "HP", "Kingston": "HP", "Shark": "Ninja",
          "Hoover": "Candy", "Haier": "Candy", "Meta": "Meta", "Oculus": "Meta", "Nubia": "ZTE", "Sapphire": "AMD", "Moulinex": "Tefal", "Rowenta": "Tefal", "Krups": "Tefal", "Dreame": "Xiaomi", "Roborock": "Xiaomi"}
SERIES = re.compile(r"(?<![a-z])(tune|live|quantum|endurance|wave|vibe|jr)(?=[\s\d])", re.I)  # JBL Tune 780NC is not JBL Live 780NC


UNIT = {"ml": 1, "l": 1000, "cl": 10, "g": 1, "gr": 1, "gm": 1, "kg": 1000, "mm": 1, "cm": 10, "m": 1000, "pcs": 1, "pc": 1, "piece": 1, "pieces": 1, "sheets": 1, "oz": 1, "inch": 1, "v": 1, "w": 1, "ah": 1, "nm": 1}
KIND_OF_UNIT = {"ml": "vol", "l": "vol", "cl": "vol", "g": "wt", "gr": "wt", "gm": "wt", "kg": "wt", "mm": "len", "cm": "len", "m": "len", "pcs": "n", "pc": "n", "piece": "n", "pieces": "n", "sheets": "sh", "oz": "oz", "inch": "in", "v": "v", "w": "w", "ah": "ah", "nm": "nm"}


def sizes(t, v):
    """'Sauvage EDP 100ml' -> {('vol', 100)}. Two listings that both give a size of the same sort must give the same one."""
    out = collections.defaultdict(set)
    for n, u in re.findall(r"(\d+(?:[.,]\d+)?)\s*(ml|cl|l|kg|gr|gm|g|mm|cm|m|pcs|pc|pieces|piece|sheets|oz|inch|ah|nm|v|w)\b", f"{t} {v}".lower().translate(DIGITS)):
        out[KIND_OF_UNIT[u]].add(round(float(n.replace(",", ".")) * UNIT[u], 2))
    return tuple(sorted((k, tuple(sorted(x))) for k, x in out.items()))


FILLER = set("""the a an and of for with by in to from on new original set jordan women woman men man ladies unisex her him ladies's women's men's pour femme homme spray perfume fragrance natural
offer jo shop size color colour total""".split())


def name_key(t, v, vendor):
    """The words of a name in any order: 'Armani Si EDP 50ml' = 'Si by Armani Eau de Parfum - 50 ML'. Only equal sets match."""
    t = f"{t} {v}".lower().translate(DIGITS)
    t = re.sub(r"eau de parfum|\be\.?d\.?p\b", " edp ", t)
    t = re.sub(r"eau de toilette|\be\.?d\.?t\b", " edt ", t)
    t = re.sub(r"(\d)\s*(ml|g|gr|kg|l|cm|mm|pcs|pc|pieces|w|v)\b", r"\1\2 ", t).replace("&", " ").replace("'", "").replace("’", "")
    w = {x for x in re.findall(r"[a-z0-9\u0600-\u06ff.]+", t.replace(". ", " ")) if x not in FILLER and x != "."}
    # too short or without a brand = could be anything ("hammer 500g")
    return " ".join(sorted(w)) if len(w) >= 4 and sum(len(x) > 2 and not x[0].isdigit() for x in w) >= 3 else ""


def facts(r):
    t, v = r["title"], r.get("variant", "")
    f = {"kind": r["kind"], "brand": brand_of(t)}
    # accessories: the size/model they fit is not their own model number
    f["title_codes"] = codes(t) | codes(v)
    f["codes"] = f["title_codes"] | codes(r.get("sku", ""))
    f["gb"], f["ram"], f["inch"] = storage(t, v), rams(t, v), inches(t, v)
    f["used"] = bool(USED.search(t + " " + v))
    f["esim"] = r["kind"] == "phone" and esim_only(f"{t} / {v}")
    f["phone"], f["five"] = phone_name(t) if r["kind"] == "phone" else ("", "")
    f["station"] = station_name(t) if r["kind"] == "powerstation" else ""
    if SA and f["brand"] == "Google" and r["kind"] not in ("phone", "watch", "earbuds"):
        f["brand"] = ""  # "Smart TV with Google Play"
    m = shown_brand(t, CATEGORY.get(r["kind"], ""))
    if SA and m == "Google" and r["kind"] not in ("phone", "watch", "earbuds"):
        m = ""
    f["maker"] = FAMILY.get(m, m)
    f["series"] = {x.lower() for x in SERIES.findall(t)} if r["kind"] in ("headphones", "earbuds", "speaker") else set()
    f["bundle"] = bool(re.search(r"\bbundle\b|\bcombo\b(?!.*(?:creator|fly more|keyboard|mouse|gimbal))|study kit", t, re.I))
    f["short"] = short_codes(t) if r["kind"] in SHORT else set()
    f["ean"] = eans(r)
    f["cam"] = photo.name(r["kind"], t, v) if r["kind"] in photo.SECTION else cctv.name(r["kind"], t, v) if r["kind"] in cctv.SECTION else ac_line(f"{t} {v}") if r["kind"] == "ac" else heater_line(f"{t} {v}") if r["kind"] == "geyser" else (name_line(f"{t} {v}", r["price_jod"]) or audio_line(f"{t} {v}", r["price_jod"])) if r["kind"] in NAMED else ""
    f["mah"] = mah(t + " " + v) if r["kind"] == "powerbank" else set()
    f["extra"] = r["kind"] in EXTRA
    f["size"] = sizes(t, v) if f["extra"] else ()
    f["name"] = name_key(t, v, r.get("vendor", "")) if f["extra"] else full_name(r["kind"], t, v)
    if r["kind"] == "lego":  # the set number is on every box
        f["codes"] |= {"LEGO" + n for n in re.findall(r"(?<![\d-])(\d{5})(?![\d-])(?! ?p)", t + " " + r.get("sku", ""))}
    return f


def hi_lo(a, b):
    lo, hi = sorted((a["price_jod"], b["price_jod"]))
    return hi / lo if lo > 0 else 99


MSI = re.compile(r"\b(\d{3}[A-Z]{1,5}) ([EX]\d{2}[A-Z]*)\b", re.I)
BARE = re.compile(r"tool only|bare ?tool|bare unit|without (?:a )?batter|no batter|solo\b|بدون بطاري|بلا بطاري", re.I)


def mah(t):
    t = t.lower().translate(DIGITS).replace(",", "")
    return {int(n) for n in re.findall(r"(\d{4,6})\s*(?:mah|مللي|ملي)", t)} | {int(n) * 1000 for n in re.findall(r"\b(\d{1,2})k\b", t)}


def latin(r):
    return {w for w in re.findall(r"[a-z]{4,}", r["title"].lower())}


def one_two(r):
    return frozenset(re.findall(r"\b(?:single|double)\b", r["title"].lower())) or None if re.search(r"\b(?:single|double)\b", r["title"], re.I) else ""


def sa_same(fa, fb):
    """The makers' numbers in the shops' own fields agree, or one title only names the series (U9000H in UA98U9000HUXSA)."""
    if any(same_code(x, y) for x in fa["codes"] for y in fb["codes"] if min(len(x), len(y)) >= 7):
        return True
    return any(min(len(x), len(y)) >= 5 and (x in y or y in x) for x in fa["title_codes"] for y in fb["title_codes"])


CPU = re.compile(r"\b(?:(i[3579])(?![a-z0-9])|(i[3579])-?\d{4,5}|core (?:ultra )?([3579])(?![0-9])|ultra ([3579])(?![0-9])|ryzen(?: ai)? ?([3579])(?![0-9]))", re.I)


def cpus(title):
    """The processor family a laptop title names: i5, i7, core 3, ultra 7, ryzen 5."""
    out = set()
    for m in CPU.finditer(title):
        t = m[0].lower()
        out.add((m[1] or m[2]).lower() if (m[1] or m[2]) else ("ultra" if "ultra" in t else "ryzen" if "ryzen" in t else "core") + (m[3] or m[4] or m[5]))
    return out


def can_merge(a, b):
    """Hard stops. a and b are listings (dicts with 'f')."""
    fa, fb = a["f"], b["f"]
    if fa["kind"] == "laptop" or fb["kind"] == "laptop":  # one model number covers many set-ups: the processor and memory must agree
        x, y = cpus(a["title"]), cpus(b["title"])
        if x and y and not x & y or not ram_ok(a, b):
            return False
    if fa["extra"] and fb["extra"]:
        lo, hi = sorted((a["price_jod"], b["price_jod"]))
        if lo <= 0 or fa["kind"] != fb["kind"]:
            return False
        makers = fa["maker"] and fb["maker"] and fa["maker"] != fb["maker"]
        if fa["ean"] & fb["ean"]:  # a shop sometimes types the barcode of another product: then the names have nothing in common
            wa, wb = latin(a), latin(b)
            return hi / lo <= 2.5 and not makers and (not wa or not wb or bool(wa & wb))
        if hi / lo > ((1.35 if "bambu" in a["title"].lower() else 2) if fa["kind"] == "printer3d" else 1.8):
            return False
        x, y = dict(fa["size"]), dict(fb["size"])
        if any(not set(x[k]) & set(y[k]) for k in x.keys() & y.keys()):
            return False
        # TAGLI211156 comes without a battery, TAGLI2111561 with one: a digit more is another product
        near = lambda p, q: p == q or (same_code(p, q) and not max(p, q, key=len)[min(len(p), len(q)):].isdigit())
        if fa["title_codes"] and fb["title_codes"] and not any(near(p, q) for p in fa["title_codes"] for q in fb["title_codes"]):
            return False
        # the same check with the shop's own codes: TIWLI2045 has two batteries, TIWLI20455 has one
        if not fa["codes"] & fb["codes"] and any(p != q and same_code(p, q) and not near(p, q) for p in fa["codes"] for q in fb["codes"]):
            return False
        if CATEGORY[fa["kind"]] == "Tools & hardware" and hi / lo > 1.12 and bool(BARE.search(a["title"])) != bool(BARE.search(b["title"])):
            return False
        if one_two(a) != one_two(b):
            return False
        return not makers
    if fa["kind"] != fb["kind"] or fa["used"] != fb["used"] or fa["esim"] != fb["esim"]:
        return False
    if fa["brand"] and fb["brand"] and fa["brand"] != fb["brand"]:
        return False
    if fa["maker"] and fb["maker"] and fa["maker"] != fb["maker"]:
        return False
    if fa["series"] and fb["series"] and not fa["series"] & fb["series"]:
        return False
    if fa["bundle"] != fb["bundle"] and hi_lo(a, b) > 1.15:
        return False
    lo, hi = sorted((a["price_jod"], b["price_jod"]))
    if lo <= 0 or hi / lo > MAX_RATIO:
        return False
    if fa["mah"] and fb["mah"] and not fa["mah"] & fb["mah"]:
        return False
    if fa["kind"] == "powerstation" and hi / lo > 1.7:  # versions (DC, X) are often left out of the title
        return False
    if fa["gb"] and fb["gb"] and fa["gb"] != fb["gb"]:
        return False
    if fa["inch"] and fb["inch"] and min(abs(x - y) for x in fa["inch"] for y in fb["inch"]) > 1:
        return False
    # both titles name a model number and none agree -> different models
    if fa["title_codes"] and fb["title_codes"] and not any(same_code(x, y) for x in fa["title_codes"] for y in fb["title_codes"]) and not (SA and sa_same(fa, fb)):
        return False
    # MSI monitors: "MAG 274QPF E20" and "MAG 274QPF X30MV" are different screens
    ga, gb_ = MSI.search(a["title"]), MSI.search(b["title"])
    if ga and gb_ and ga[1].upper() == gb_[1].upper() and ga[2].upper() != gb_[2].upper():
        return False
    if bool(re.search(r"\bapex\b", a["title"], re.I)) != bool(re.search(r"\bapex\b", b["title"], re.I)) and hi / lo > 1.2:
        return False
    if fa["cam"] and fb["cam"] and (fa["cam"] != fb["cam"] or hi / lo > (1.75 if fa["kind"] in NAMED else 1.5)):
        return False
    if CATEGORY[fa["kind"]] == photo.NAME and fa["kind"] in ("camera", "actioncam", "drone") and bool(fa["cam"]) != bool(fb["cam"]) and hi / lo > 1.15:
        return False  # one of the two is probably a kit or bundle
    if fa["station"] and fb["station"] and fa["station"] != fb["station"]:
        return False
    # "PB92" and "PB94" are different products even if a store reused a number
    if fa["short"] and fb["short"]:
        A, B = (re.sub(r"\W", "", x["title"].upper()) for x in (a, b))
        if not any(x.replace("-", "") in B for x in fa["short"]) and not any(x.replace("-", "") in A for x in fb["short"]):
            return False
    return True


MODEL_WORDS = {"pro", "max", "ultra", "plus", "mini", "lite", "fe", "slim", "se", "active", "neo", "fold", "flip"}
STRICT = {"phone", "watch", "tablet", "earbuds", "headphones", "speaker", "console", "powerbank", "robotvac"}


def model_words(t):
    t = t.lower().split("|")[0]
    t = re.sub(r"\bfor\b.*", "", t).replace("+", " plus ")
    return {w for w in re.findall(r"[a-z]+", t) if w in MODEL_WORDS}


def words_ok(a, b):
    """'Watch 5' and 'Watch 5 Lite' differ even if a store reused the model number."""
    return a["f"]["kind"] not in STRICT or model_words(a["title"]) == model_words(b["title"])


def ram_ok(a, b):
    return not a["f"]["ram"] or not b["f"]["ram"] or bool(a["f"]["ram"] & b["f"]["ram"])


def collapse(rows):
    """One store: same page + same price + same storage/size (or same model number and price) = one listing."""
    out = {}
    for r in rows:
        f = r["f"]
        key = (r["store"], r["url"].split("?")[0], r["price_jod"], f["gb"], tuple(sorted(f["inch"])), tuple(sorted(f["codes"])) if f["kind"] in ("tv", "fridge") or SA and r["store"] == "Apple" else "")
        o = out.get(key)
        if o is None:
            out[key] = r
        else:
            o["f"]["codes"] |= f["codes"]
            o["f"]["ean"] |= f["ean"]
            if r["in_stock"] and not o["in_stock"]:
                r["f"]["codes"], r["f"]["ean"] = o["f"]["codes"], o["f"]["ean"]
                out[key] = r
    # one page with several prices (sizes, colours): the name must say which one it is
    n = collections.Counter((r["store"], r["url"].split("?")[0]) for r in out.values())
    for r in out.values():
        r["several"] = n[(r["store"], r["url"].split("?")[0])] > 1
    return list(out.values())


def group(rows):
    rows = collapse(rows)
    # a code used by many different listings in one store (chips, series names) identifies nothing
    seen = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in rows:
        for c in r["f"]["codes"]:
            seen[c][r["store"]].add((re.sub(r"\W+", "", r["title"].lower())[:40], r["price_jod"]))
    weak = {c for c, s in seen.items() if any(len({p for _, p in v}) > 3 for v in s.values())}
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    members = {i: [i] for i in range(len(rows))}

    def union(i, j):
        a, b = find(i), find(j)
        if a == b:
            return
        if all(can_merge(rows[x], rows[y]) for x in members[a] for y in members[b]):
            parent[b] = a
            members[a] += members.pop(b)

    if SA:  # Saudi stores give the maker's own barcode and full model number: exactly the same one is the same product
        by = collections.defaultdict(list)
        for i, r in enumerate(rows):
            e = re.sub(r"\D", "", r.get("gtin") or "").lstrip("0")
            if 8 <= len(e) <= 14:
                by["G" + e].append(i)
            m = re.sub(r"[^A-Z0-9]", "", re.split(r"[./( ]", (r.get("sku") or "").upper().strip())[0])
            if len(m) >= 6 and re.search("[A-Z]", m) and re.search(r"\d", m):
                by["M" + m].append(i)
        for idx in by.values():
            for x in idx:
                for y in idx:
                    a, b = find(x), find(y)
                    fa, fb = rows[x]["f"], rows[y]["f"]
                    if x < y and a != b and rows[x]["store"] != rows[y]["store"] and hi_lo(rows[x], rows[y]) <= 1.75 and not (fa["gb"] and fb["gb"] and fa["gb"] != fb["gb"]):
                        parent[b] = a
                        members[a] += members.pop(b)

    # a) same model number
    by = collections.defaultdict(list)
    for i, r in enumerate(rows):
        for c in r["f"]["codes"] - weak:
            by[c].append(i)
    keys = sorted(by)
    for n, c in enumerate(keys):
        idx, near = list(by[c]), {}
        for d in keys[n + 1:n + (40 if SA else 8)]:       # regional suffixes sort right after the short code
            if not d.startswith(c):
                break
            if same_code(c, d):
                idx += by[d]
                if SA:
                    near[d] = 1.12 if SA_COLOUR.match(d[len(c):]) else 1.5
        for x in range(len(idx)):
            for y in range(x + 1, len(idx)):
                if SA and near and hi_lo(rows[idx[x]], rows[idx[y]]) > min([v for k, v in near.items() if (k in rows[idx[x]]["f"]["codes"]) != (k in rows[idx[y]]["f"]["codes"])] or [9]):
                    continue
                if ram_ok(rows[idx[x]], rows[idx[y]]) and (words_ok(rows[idx[x]], rows[idx[y]]) or SA and len(c) >= 7 and rows[idx[x]]["f"]["kind"] in ("tablet", "watch")):
                    union(idx[x], idx[y])
    # a2) same barcode, or exactly the same words in the name
    for what in ("ean", "name"):
        by = collections.defaultdict(list)
        for i, r in enumerate(rows):
            for c in (r["f"]["ean"] if what == "ean" else [r["f"]["name"]] if r["f"]["name"] else []):
                by[c].append(i)
        for idx in by.values():
            if len(idx) > 40:
                continue
            for x in range(len(idx)):
                for y in range(x + 1, len(idx)):
                    if rows[idx[x]]["store"] != rows[idx[y]]["store"] and (what == "ean" or rows[idx[x]]["f"]["extra"] or hi_lo(rows[idx[x]], rows[idx[y]]) <= 1.3):
                        union(idx[x], idx[y])
    # b) phones: brand + model name + storage
    ph = collections.defaultdict(list)
    for i, r in enumerate(rows):
        f = r["f"]
        if f["phone"] and f["gb"]:
            ph[(f["brand"], f["phone"], f["gb"], f["used"])].append(i)
    for idx in ph.values():
        for x in range(len(idx)):
            for y in range(x + 1, len(idx)):
                a, b = rows[idx[x]], rows[idx[y]]
                # 4G and 5G versions exist side by side; merge only when both say the same
                if a["f"]["five"] == b["f"]["five"] and ram_ok(a, b):
                    pa, pb = parent_codes(a), parent_codes(b)
                    if not (pa and pb and not (pa & pb)):
                        union(idx[x], idx[y])
    # c) power stations: brand + model name; skipped if one store has that name at two prices (unclear which one it is)
    ps = collections.defaultdict(list)
    for i, r in enumerate(rows):
        if r["f"]["station"]:
            ps[(r["f"]["brand"], r["f"]["station"])].append(i)
        elif r["f"]["cam"]:  # cameras and lenses the same way
            ps[(r["kind"], r["f"]["cam"])].append(i)
    for idx in ps.values():
        per = collections.defaultdict(set)
        for i in idx:
            per[rows[i]["store"]].add(rows[i]["price_jod"])
        # a marketplace has the same unit from several sellers, each with a price: the cheapest one is shown
        idx = [i for i in idx if len(per[rows[i]["store"]]) == 1 or rows[i]["kind"] in NAMED or rows[i]["store"] == "Arabi E-Mart" and rows[i]["kind"] in ("ac", "geyser")]  # speakers: often one colour is on sale
        for x in range(len(idx)):
            for y in range(x + 1, len(idx)):
                if rows[idx[x]]["kind"] not in NAMED or hi_lo(rows[idx[x]], rows[idx[y]]) <= 1.75:
                    union(idx[x], idx[y])
    groups = collections.defaultdict(list)
    for i in range(len(rows)):
        groups[find(i)].append(rows[i])
    return list(groups.values())


def parent_codes(r):
    """Phone series codes like SM-A276B -> A276; different ones are different phones."""
    return {m.group(1) for c in r["f"]["codes"] for m in [re.match(r"SM([A-Z]\d{3})", c)] if m}


# ---------------------------------------------------------------- 4. website files
def show_name(offers):
    """Shortest title that still names the product, English first; adds the variant when it matters."""
    def rank(o):
        t = o["title"]
        arabic = len(re.findall(r"[\u0600-\u06ff]", t)) > len(t) * .3
        return (arabic, len(t) < 18, abs(len(t) - 55))
    model = next((o["f"]["cam"] for o in offers if o.get("f") and o["kind"] in NAMED and o["f"]["cam"]), "").replace("wireless case", "").split()[1:]
    if model:  # "JBL Portable Speaker Bluetooth, 25Watts" is the Flip 7: use a name that says so
        offers = [o for o in offers if all(re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![0-9])", o["title"].lower()) for w in model)] or offers
    o = min(offers, key=rank)
    v, t = o.get("variant", ""), re.sub(r"\s+", " ", o["title"]).strip()
    if v and (o.get("several") or gb(v) or re.search(r"\d+\s*(?:\"|in|inch)", v)) and v.lower() not in t.lower():
        t = f"{t} ({v})"
    return t


SLUGS = {"Phones": "phones", "Laptops": "laptops", "TV & audio": "tv-audio", "Home appliances": "appliances", "Power stations": "power-stations", "Gaming": "gaming",
         "Tablets & watches": "tablets-watches", "Accessories": "accessories", "Tools & hardware": "tools", "Stationery & school": "stationery", "Toys & games": "toys",
         "Baby": "baby", "Perfume & beauty": "beauty", "Kitchen & dining": "kitchen", "Sports & outdoors": "sports", "Bags & luggage": "bags", "Car accessories": "car", "3D printing": "3d-printing", "Cameras": "cameras", "Security & CCTV": "security"}
AR_NORM = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "ـ": None, **{chr(c): None for c in range(0x64B, 0x653)}})


def write_site(d, meta, items, offers, hist, dump, drops, shops, full):
    """Many small files, so a phone loads only what the visitor opens:
      top.json       front page     c-<section>.json  one section     deals.json  best offers
      p/ab.json      products whose id starts with "ab": store prices and price history
      w/<xx>.json    words starting with these two letters -> which sections have them (for the search)"""
    shutil.rmtree(d, ignore_errors=True)
    (d / "p").mkdir(parents=True)
    (d / "w").mkdir()
    order = list(SLUGS.values())
    by, kinds, top, words = collections.defaultdict(list), {}, {}, collections.defaultdict(lambda: collections.Counter())
    for p in items:
        s = SLUGS[p["c"]]
        by[s].append(p)
        kinds[p["t"]] = s
        text = f"{p['n']} {p['b']} {p['c']} {p.get('m') or ''}".lower().translate(AR_NORM)
        for w in {w for t in text.split() for w in [t, *re.split(r"[^0-9a-z\u0600-\u06ff]+", t)] if len(w) > 1}:
            words[w][order.index(s)] += 1
    live = [p for p in items if p["x"]]
    deals = sorted((p for p in live if p["d"] > 0), key=lambda p: (not p["g"], -(p["k"] > 1), -p["d"]))
    # the front page shows deals from several sections, not twenty televisions
    front, per = [], collections.Counter()
    for p in deals:
        if p["k"] > 1 and per[p["t"]] < 2 and per[p["c"]] < 3 and p["g"]:
            per[p["t"]] += 1
            per[p["c"]] += 1
            front.append(p)
        if len(front) == 20:
            break
    (d / "drops.json").write_text(dump(drops[:1000]), encoding="utf-8")
    wed = wedding.build(items, offers, hist)
    (d / "newlyweds.json").write_text(dump(wed), encoding="utf-8")
    rows = [r for g in wed for r in g["items"]]
    meta["wed"] = [len(rows), round(sum(r["p"]["p"] for r in rows), 2), round(sum(r["hi"] for r in rows), 2)]
    meta["stores"] = write_stores(d, shops, items, full, dump)
    few, per = [], collections.Counter()  # some of this week's price drops on the front page, not all from one section
    for p in drops:
        if p["g"] and per[p["t"]] < 3:
            per[p["t"]] += 1
            few.append(p)
        if len(few) == 16:
            break
    top = {p["i"]: p for p in front}
    ads = set(re.findall(r'"(\w{10})"', re.search(r"const AD=\[(.*?)\]", pathlib.Path("site/index.html").read_text(encoding="utf-8"))[1]))
    for s, v in by.items():
        top.update({p["i"]: p for p in v if p["i"] in ads})  # shown first on the front page
        best = sorted((p for p in v if p["x"]), key=lambda p: (not p["g"], -p["k"], -p["d"]))
        per, n = collections.Counter(), 0
        for p in best:
            if per[p["t"]] < 5 or s == "phones":
                per[p["t"]] += 1
                n += 1
                top[p["i"]] = p
            if n == 16:
                break
        (d / f"c-{s}.json").write_text(dump(v), encoding="utf-8")
        # the first two pages of a big section, in the page's own order, so it opens at once while the rest is still loading
        if len(v) > 1500:
            (d / f"f-{s}.json").write_text(dump(sorted(v, key=lambda p: (-bool(p["x"]), -bool(p["g"]), -(p["k"] > 1), -p["d"], -p["k"]))[:96]), encoding="utf-8")
    (d / "deals.json").write_text(dump(deals[:1500]), encoding="utf-8")
    (d / "top.json").write_text(dump({**meta, "total": len(items), "cats": {s: len(by[s]) for s in order if by[s]}, "order": order, "kinds": kinds,
                                      "deals": [p["i"] for p in front], "cut": few, "items": list(top.values())}), encoding="utf-8")
    files = collections.defaultdict(dict)
    for p in items:
        files[p["i"][:2]][p["i"]] = [p, offers[p["i"]], hist.get(p["i"], [])]
    for k, v in files.items():
        (d / "p" / f"{k}.json").write_text(dump(v), encoding="utf-8")
    files = collections.defaultdict(dict)
    for w, c in words.items():
        files["-".join(f"{ord(x):x}" for x in w[:2])][w] = [[k, n] for k, n in c.items()]
    for k, v in files.items():
        (d / "w" / f"{k}.json").write_text(dump(v), encoding="utf-8")


PHONE_FIRST = re.compile(r"^[^A-Za-z]*(?:(?:new|apple|samsung|xiaomi|google|smartphone|mobile|phone|the)\W+)*(iphone(?: ?(?:\d|se\b|air|duo|x))|galaxy[ -](?:s\d|a\d|m\d|z\b|note)|redmi (?:note )?[a-z]?\d|poco [a-z]\d|pixel \d)", re.I)
NOT_PHONE = re.compile(r"(?<!with )\b(?:cases?|covers?|protect\w*|cables?|charg(?:er|ers)|chargers? |straps?|holders?|mounts?|lens(?:es)?|film|glass|replacement|spare|lcd|flex|housing|skins?|stickers?|buds|earbuds|watch|tab|tablet|pad|adapter|power ?bank|headphones?|airpods|compatible|fits|magsafe wallet|gimbal|kit|toy|sound ?bar|speaker|s ?pen|stylus|projector)\b|كفر|لاصق|حماية|شاحن|كيبل|جراب", re.I)
PC_FAN = re.compile(r"\b(?:120|140|360|240) ?mm\b.*\b(?:fans?|argb|rgb|pwm)\b|\bcase fans?\b|\b(?:argb|pwm)\b.*\bfans?\b|\bfans?\b.*\b(?:argb|pwm)\b|\bcooling pad\b|\buni fan\b|\bmasterfan\b|\bsickleflow\b", re.I)
CLOTHES_IRON = re.compile(r"steam|garment|clothes|ironing|travel iron|dry iron|\d ?w(?:att)?s?\b|soleplate|philips|braun|tefal|kenwood|بخار|مكوا|كوي|كواية|واط", re.I)


WARM = re.compile(r"geyser|water ?heater|keizer|electric boiler|كيزر|قيزر|جيزر|سخان (?:ماء|مياه|كهرباء|كهربائي|فوري|شمسي)|سخانات مياه|solar (?:water )?heater", re.I)
PUMP = re.compile(r"\bheat ?pumps?\b|مضخ(?:ة|ات) حراري|هيت بمب|\behs\b.*(?:r290|r32|mono|split)", re.I)


def warm(kind, title, price):
    """Water heaters (geysers) and heat pumps for the house have their own sections; a 1.7 litre "water heater" is a kettle."""
    t = title.lower().translate(DIGITS)
    if PUMP.search(t) and price >= 600 and not re.search(r"dry|wash|laundry|نشاف|مجفف|غسال", t):
        return "heatpump"
    if WARM.search(t) and kind in ("", "water", "heater", "kettle", "fan", "cooker", "hardware", "plumbing", "air", "pump", "electrical", "kitchentool") and not re.search(r"pump|مضخة|switch|thermostat|\begg|كبسة|تركيب كيزر|لحام|مكتبي|valve|element|spare|cable|timer|fish|aquarium", t):
        l = re.search(r"(\d+(?:\.\d+)?)\s*-?(?:l\b|lt|lit|لتر)", t)
        if (l and float(l[1]) >= 10 and price >= 30) or (not l and price >= 57 and not re.search(r"kettle|كاتيل|غلاي|ariete|smeg|kenwood|delonghi|gorenje", t)):
            return "geyser"
        if kind in ("water", "heater", "") and price < 90 and (not l or float(l[1]) < 5) and re.search(r"kettle|glass|1\.\d ?l|2200|conti|braun|philips|panasonic|لتر|steel|1500|electric", t):
            return "kettle"
    return kind


AC_LINE = [("gree", r"clivia|pular|fairy|charmo|lomo|amber|i-?shine|t-?fresh"), ("midea", r"eco ?master|breezeless|all ?easy(?: pro)?|xtreme(?: protech)?|genti|mission|oasis"),
           ("aux", r"q ?plus|q ?pro|c-?pro|c[uxac]\b|apa|premium gold"), ("comfee", r"xpert(?: pro)?|plus"), ("nesma", r"wall|nesma")]


def ac_line(title):
    """Air conditioners often have no model number in the name: 'Gree Clivia 1 ton' and 'مكيف Gree Clivia انفرتر 1 طن' are the same unit."""
    t = title.lower().translate(DIGITS)
    ton = re.search(r"(\d(?:\.\d)?)\s*-?\s*(?:tons?\b|t\b|طن)", t)
    if not ton:
        return ""
    for brand, rx in AC_LINE:
        m = re.search(rf"\b{brand}\b.*?\b({rx})", t)
        if m:
            return f"{brand} {re.sub(r'[^a-z0-9]', '', m[1])} {float(ton[1]):g}" + (" black" if re.search(r"black|أسود|اسود", t) else "")
    return ""


FILL = {"the", "with", "and", "for", "new", "original", "by", "a", "an", "in", "of", "to", "box", "color", "colour", "edition", "from", "up", "black", "white", "silver", "blue", "gold", "red", "pink", "grey", "gray", "green", "beige", "purple", "yellow", "orange", "brown", "cream"}


def full_name(kind, title, variant=""):
    """Electronics without a model number: exactly the same name in two shops ("Ufesa Sonora 2-in-1 Vacuum Cleaner with Mopping ... 500W").
    Phones, tablets, laptops and watches are left out: the name often hides the storage or the size."""
    if kind in ("phone", "tablet", "laptop", "watch", "console", "case", "protector", "charger", "cable", "adapter", "storage", "part", "pc"):
        return ""
    t = f"{title} {variant or ''}".lower().translate(DIGITS).replace("&amp;", "&")
    w = {x for x in re.findall(r"[a-z0-9]+(?:\.\d+)?", t) if x not in FILL}
    if len(w) < 4 or len("".join(w)) < 18 or len(re.findall(r"[\u0600-\u06ff]", t)) > 6:
        return ""
    return "=" + " ".join(sorted(w))


FAKE = re.compile(r"\b(?:for|fits?|compatible|copy|style|like|yesido|joyroom|wiwu|green ?lion|case for|cover|skin|strap|tips?|hook|charging case only|used|refurb\w*|renewed|open ?box|left|right|single|replacement)\b(?!.*\bapple\b.*\bfor iphone)|مستعمل|تقليد|كفر|غطاء", re.I)


def name_line(title, price):
    """Well-known products the shops write without a model number: AirPods, Galaxy Buds, Nintendo Switch 2."""
    t = re.sub(r"\s+", " ", title.lower().translate(DIGITS))
    head = re.split(r"[|,–]| - |\bwith\b", t.replace("with active noise", "active noise"), maxsplit=1)[0]
    if FAKE.search(head):
        return ""
    if re.search(r"air ?pods", head):
        if re.search(r"\bmax\s*\(?2(?:nd)?\b", head): return "airpods max 2" if price >= 380 else ""
        if price < 95 or re.search(r"\bmax\b", head): return ""
        if re.search(r"air ?pods\s*\(?5(?:th)?\b", head):
            return "airpods 5 wireless case" if re.search(r"wireless charging|magsafe", t) else "airpods 5" if price < 148 else ""
        if re.search(r"pro (?:\()?(?:3|3rd|third)\b", head): return "airpods pro 3" if price >= 180 else ""
        if re.search(r"pro.{0,14}(?:\b2\b|\b2nd|second)", head):
            return "airpods pro 2" + (" lightning" if "lightning" in t else "") if price >= 130 else ""
        if re.search(r"air ?pods\s*\(?4(?:th)?\b", head):
            plain = re.search(r"without|non[ -]?anc|no anc|not anc", t)
            anc = not plain and re.search(r"\banc\b|\bnc\b|noise", t)
            return ("airpods 4 anc" if price >= 115 else "") if anc else "airpods 4"
        return ""
    m = re.search(r"galaxy buds ?(core|live|fe|\d)\b ?(pro|fe)?", head)
    if m and price >= 40:
        return f"galaxy buds {m[1]} {m[2] or ''}".strip()
    if re.search(r"nintendo switch 2\b", head) and price >= 300 and not re.search(r"bundle|mario|pok[eé]mon|zelda|donkey|edition|\bgame\b(?! console)|\+", t):
        return "nintendo switch 2"
    return ""


ROMAN = {"ii": "2", "iii": "3", "iv": "4", "v": "5"}
NAMED = {"earbuds", "headphones", "console", "speaker", "robotvac", "tracker"}  # sections where name_line decides


def audio_line(title, price):
    """JBL and Marshall speakers and headphones, Tapo robot vacuums, fitness bands: the name is the model."""
    t = re.sub(r"[^a-z0-9.\u0600-\u06ff ]+", " ", re.sub(r"wi-?fi", "wifi", title.lower().translate(DIGITS)))
    t = re.sub(r"\s+", " ", t)
    if re.search(r"\b(?:case|cover|strap|stand|replacement|used|refurb\w*|compatible)\b", t.split(" with ")[0]) and not re.search(r"charging case", t):
        return ""
    if "jbl" in t:
        m = re.search(r"party ?box (encore|on the go|club|stage|ultimate|\d{3,4})(?: (essential|\d{3,4}|\d))?(?: (\d)\b)?", t)
        if m: return "jbl partybox " + " ".join(x for x in m.groups() if x)
        m = re.search(r"\b(go|clip|flip|charge|xtreme|boombox|grip)\b ?(essential)? ?(\d)?(?!\d)( wifi)?", t)
        if m and (m[2] or m[3] or m[1] == "grip"): return "jbl " + " ".join(x.strip() for x in m.groups() if x)
        m = re.search(r"\b(tune|wave|live|vibe) (buds|beam|flex) ?(\d)?(?!\d)( pro)?", t)
        if m: return "jbl " + " ".join(x.strip() for x in m.groups() if x)
        return ""
    m = re.search(r"\bmarshall\b.*?\b(acton|stanmore|woburn|emberton|willen|middleton|kilburn|tufton|major|monitor|minor|motif)\b ?(iii|ii|iv|v|\d)?\b ?(a ?n ?c)?", t)
    if m: return f"marshall {m[1]} {ROMAN.get(m[2], m[2] or 1)}" + (" anc" if m[3] else "")
    m = re.search(r"\btapo\b.*?\b(rv\d{2}c?)\b ?(max)? ?(pro)? ?(plus)?", t)
    if m: return "tapo " + " ".join(x for x in m.groups() if x)
    m = re.search(r"\b(huawei|xiaomi|mi|redmi|honor|samsung galaxy)\b(?: smart)? (band|fit) ?(\d{1,2})\b ?(pro|active|nfc)?", t)
    if m and price < 130: return f"{m[1].replace('xiaomi', 'mi')} {m[2]} {m[3]} {m[4] or ''}".strip()
    return ""


def heater_line(title):
    """'ARISTON ... 80L - PRO 1 R 80 H 2K' and 'Ariston 80L Boiler (PRO 1 R 80 H 2K)' are the same water heater."""
    t = title.lower().translate(DIGITS)
    l = re.search(r"(\d{2,3})\s*-?(?:l\b|lt|lit|لتر)", t)
    line = "lydos" if re.search(r"lydos|ليدوس", t) else "eco" if re.search(r"\beco\b|ايكو", t) else "r" if re.search(r"\bpro ?1? ?r\b", t) else ""
    if not l or not line or not re.search(r"ariston|اريستون|أريستون", t):
        return ""
    return f"ariston {line} {l[1]}" + (" h" if re.search(r"\b\d{2,3} ?h\b|horizontal|[أا]فقي", t) else "")


def correct(kind, title, cat, price):
    return warm(_correct(kind, title, cat, price), title, price)


def _correct(kind, title, cat, price):
    """Last check of the section, for the mistakes seen in the audit of 23 Dec 2026."""
    t = title.lower()
    if SA:  # Saudi audit of 27 Dec: accessories and dispensers filed as phones, laptops, TVs and washers
        if re.search(r"water dispenser|برادة (?:ماء|مياه|مي)", t): return "water"
        if kind == "phone" and re.search(r"^amazingthing\b|^boya\b|whoop|magsafe battery|gaming kit|smartphone (?:video|audio) accessor|smartphone fitness accessor", t): return "charger" if "battery" in t else "case"
        if kind == "laptop" and re.search(r"\bdock(?:ing)?\b", t) and not re.search(r"\bcore\b|ryzen|i[3579]-", t): return "pc"
        if kind == "laptop" and re.search(r"^ram\b|\bsodimm\b|\bdram\b|valueram", t) and not re.search(r"laptop acer|celeron|i[3579]-|ryzen", t): return "pc"
        if kind == "laptop" and re.search(r"\btumi\b|crossbody|laptop carrier", t): return "bag"
        if kind == "tv" and re.search(r"tv (?:land )?(?:table|unit|stand)\b|movable stand|magnetic frame|backlight", t): return "mount"
        if kind in ("tablet", "watch") and re.search(r"zikr|smoke detector", t): return "tracker" if "zikr" in t else "security"
    if kind in ("monitor", "laptop") and re.search(r"\bls03[a-z]|\bframe\b.*ls03", t): return "tv"   # Samsung The Frame is a TV, whatever a shop calls it
    if kind == "laptop" and re.search(r"freesync|\bcurved\b|\b(?:165|180|240|280) ?hz\b.*display ?port|\baoc\b", t) and not re.search(r"laptop|notebook|ideapad|\bcore\b|ryzen|\brtx", t): return "monitor"
    if kind in ("earbuds", "headphones") and re.search(r"\b(?:wall|stand|table|box|exhaust) fan\b|\bfan\b.*(?:blades|speeds)|مروحة", t):
        return "fan"
    if kind in ("earbuds", "headphones") and re.search(r"jbl|جي بي إل", t) and re.search(r"\b(?:flip|clip|charge|xtreme) ?\d\b|\bgo (?:essential|\d)\b|boombox|party ?box|\bgrip\b", t): return "speaker"  # "سماعة" is both
    if kind == "watch" and price < 130 and re.search(r"\b(?:huawei|xiaomi|mi|redmi|honor)\b(?: smart)? band ?\d|smart ?band \d", t) and not re.search(r"strap|for (?:huawei|xiaomi|mi)", t): return "tracker"
    if kind == "case":
        if price >= 90 and re.search(r"\b(?:apple|galaxy) watch\b", t): return "watch"
        if price >= 40 and re.search(r"spinner|cabin|samsonite|suitcase|luggage|trolley", t): return "luggage"
    if kind == "cookware" and re.search(r"مقلاة (?:\S+ )?(?:ال)?هوائية|air ?fryer", t): return "airfryer"
    if kind == "cookware" and re.search(r"plant pot|flower ?pot|storage box|planter", t): return "garden"
    if kind == "kettle" and re.search(r"\bweber\b|\bgrill\b|charcoal|bbq", t): return "grill"
    if kind == "heater" and re.search(r"\bhose\b", t): return "plumbing"
    if kind == "tableware" and re.search(r"suction cup", t): return "handtool"
    if kind == "dryer" and re.search(r"goblet|glasses|\bset \d", t) and price < 60: return "tableware"
    if kind not in ("phone", "case", "protector") and price >= 60:
        m = PHONE_FIRST.search(title)
        if m and price >= (190 if "iphone" in m[0].lower() else 60 if re.search(r"\d ?gb", t) else 150) and not NOT_PHONE.search(re.split(r"\bwith\b|\+|\|| – | - ", title, maxsplit=1)[0]):
            return "phone"
    if kind == "phone":
        if re.search(r"vivo ?book|laptop", t): return "laptop"
        if re.search(r"intercom|انتركوم", t): return "security"
        if re.search(r"ear ?buds?\b|open clip", t): return "earbuds"
        if re.search(r"\bchoice\b.*\bwatch\b", t): return "watch"
    if kind == "iron":
        if re.search(r"solder|لحام", t): return "welding"
        if re.search(r"padlock|\block\b|قفل", t) and "steam" not in t: return "lock"
        if re.search(r"cup brush", t): return "bits"
        if re.search(r"burners?\b|gas (?:cooker|oven|hob)|شعلات", t): return "cooker"
        if not CLOTHES_IRON.search(title) or re.search(r"\bchain\b|scraper|shears|\bwire\b|\bcast iron\b|\bnails?\b|\bsaw\b|\bdrill", t):
            x = sections.kind_ext(title, "", "tools")
            return x if x != "iron" else "hardware"
    if kind in ("fan", "controller", "monitor") and PC_FAN.search(title):
        return "pc"
    if kind == "controller" and re.search(r"led (?:light )?strip|light strip|fog machine|gaming lamp", t):
        return "electrical"
    if kind == "hood" and re.search(r"suction cup|زجاجة", t):
        return "bottle" if "زجاجة" in t else "handtool"
    if kind == "shaver" and re.search(r"toothbrush (?:cup|holder)", t): return "plumbing"
    if kind == "coffee" and re.search(r"cup set|cups? (?:&|and) saucer|\bmugs?\b", t) and not re.search(r"machine|maker", t): return "tableware"
    if kind == "monitor":
        if re.search(r"tommee|chicco|movement|motorola.*baby|baby", t) and not re.search(r"security|ezviz", t): return "babygear"
        if re.search(r"studio monitor|powered monitor", t): return "speaker"
        if re.search(r"on-camera|field monitor|multi camera|selfie screen|\bimou\b", t): return "camera"
    if kind in sections.SECTION and sections.SECTION[kind] in sections.SOFT and not re.search(r"\btoys?\b|play|pretend|funko|lego|doll|kids|baby|\by\+|\d-\dy", t):
        if sections.TOOL_BRAND.search(title) and re.search(r"drill|grinder|\bsaw\b|wrench|screwdriver|pliers", t):
            return sections.kind_ext(title, "", "tools") or kind
        e = kind_of(title, "")  # a mixer, vacuum or cable sold in a toy shop
        if e in sections.HOME_KINDS and re.search(r"\d{3,4} ?w(?:att)?s?\b|cordless|bissell|cuisinart|daewoo", t) or e in ("cable", "charger") and re.search(r"xiaomi|anker|ugreen|usb-c", t):
            return e
        if re.search(r"\bkipling\b.*\b(?:tote|bag|backpack)", t): return "bag"
    return kind


def main(csv_path, out="site/list.json"):
    with open(csv_path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["price_jod"] and r["store"] not in OFF]
    # Action Market writes 5 JOD on the pages of sold-out products: not a price. And no laptop costs less than 50 JOD anywhere.
    def fake(r):
        p = float(r["price_jod"])
        sold = str(r.get("in_stock")).lower() not in ("true", "1", "yes")
        return r["store"] == "Action Market" and p == 5 and sold or p < 50 and cpus(r["title"]) and re.search(r"laptop|notebook|macbook", r["title"], re.I)
    rows = [r for r in rows if not fake(r)]
    total, keep = len(rows), []
    for r in rows:
        r["price_jod"] = float(r["price_jod"])
        r["old_price_jod"] = float(r["old_price_jod"]) if r.get("old_price_jod") else None
        r["in_stock"] = str(r.get("in_stock")).lower() in ("true", "1", "yes")
        e = kind_of(r["title"], r.get("category", ""))
        e = refine(e, r["title"], r.get("category", ""), r["price_jod"])
        r["e"] = e
        shop = SHOP.get(r["store"], "")
        if shop == "3d":
            r["title"] = sections.tidy_3d(r["title"])
        r["kind"] = sections.three_d(r["title"], r.get("category", ""), r["price_jod"], shop == "3d") or sections.decide(r["title"], r.get("category", ""), shop, e)
        if r.get("category", "").startswith("IKEA:"):
            what = r["category"][5:].strip()
            fitted = re.search(r"\bfronts?\b|\bcab(?:inet)?\b|\bf b-in\b|\bcover|^(?!air purifier).*filter$|handle|rack|shade|pedestal|frame w |shel(?:f|ves)|bracket|\bkit for\b|separator|pipe|plinth|\blid$|^table", what, re.I)
            r["kind"] = "" if fitted else next((k for k, rx in IKEA_KIND if rx.search(what)), "")
        if r["store"] == "HUNA":  # files its photo lights as "Canon Godox SL60", "Canon DJI RS 4"
            r["title"] = photo.NOT_CANON.sub("", r["title"])
        r["used_cat"] = r.get("category", "")
    agree(rows)
    for r in rows:
        if r["kind"] and not r["used_cat"].startswith("IKEA:") and not r["kind"].endswith("3d"):
            r["kind"] = correct(r["kind"], r["title"], r["used_cat"], r["price_jod"])
        elif not r["kind"] and WARM.search(r["title"]):
            r["kind"] = warm("", r["title"], r["price_jod"])
        shop = SHOP.get(r["store"], "")
        if (not shop or r["kind"] == "camera") and not r["used_cat"].startswith("IKEA:"):
            p = photo.photo(r["title"], r["used_cat"], r["price_jod"], r["store"], r["kind"])
            r["kind"] = "" if p == "none" else p or (photo.rest(r["title"], r["used_cat"]) if r["kind"] == "camera" else r["kind"])
        if shop in ("", "tools") and r["kind"] not in photo.SECTION and not r["used_cat"].startswith("IKEA:"):
            p = cctv.secure(r["title"], r["used_cat"], r["price_jod"], r["kind"], r["store"])
            r["kind"] = "" if p == "none" else p or r["kind"]
        r["kind"] = sections.no_beauty(r["kind"], r["title"], r["used_cat"], r["e"])
    if SA:
        sa_agree(rows)
    for r in rows:
        if r["kind"] and r["price_jod"] > 0 and r["title"] != "Devices & Accessories":
            r["f"] = facts(r)
            keep.append(r)

    STORES = ALL_STORES
    today = datetime.date.today()
    site = pathlib.Path(out).parent
    site.mkdir(parents=True, exist_ok=True)
    hist_path = site / "history.json"
    try:
        history = json.loads(hist_path.read_text(encoding="utf-8"))
    except Exception:
        history = {}

    working = {r["store"] for r in keep}  # only stores that really gave prices today
    shops = [s for s in STORES if s["name"] in working]
    order = {s["name"]: n for n, s in enumerate(shops)}
    items, offers_by_id, new_hist, full = [], {}, {}, {}
    groups = group(keep)
    if SA:
        for r in {id(o): o for g in groups for o in g}.values():
            for k in ('price_jod', 'old_price_jod'):
                r[k] = round(r[k] * RATE, 2) if r[k] else r[k]
    by_code = {}  # model number -> a picture
    for r in keep:
        if r.get("image") and not CLOSED.search(r["image"]) and not LATER.search(r["image"]):
            for c in r["f"]["title_codes"]:
                if len(c) >= 6 and re.search(r"\d", c) and re.search(r"[A-Z]", c):
                    by_code.setdefault((r["kind"], c), r["image"])
    ids = assign_ids(groups, pathlib.Path(csv_path).parent / "ids.json.gz", today)
    for g, pid in zip(groups, ids):
        # one line per store: its cheapest in-stock listing
        per = {}
        for o in sorted(g, key=lambda o: (not o["in_stock"], o["price_jod"])):
            per.setdefault(o["store"], o)
        offers = sorted(per.values(), key=lambda o: (not o["in_stock"], o["price_jod"]))
        live = [o for o in offers if o["in_stock"]]
        best = (live or offers)[0]
        name = show_name(offers)
        img = small_image(shown_image([*offers, *g], by_code, best["kind"]))
        old = best["old_price_jod"] if best["old_price_jod"] and best["old_price_jod"] > best["price_jod"] else None
        prices = [o["price_jod"] for o in live]
        gap = round(max(prices) - min(prices), 2) if len(prices) > 1 else 0
        own = round(old - best["price_jod"], 2) if old else 0
        if not live and len(offers) == 1:  # sold out in the only store that has it: nobody can buy it, keep only its history
            continue
        found = sorted({c for o in g for c in o["f"]["codes"]}, key=len)
        cat = CATEGORY[best["kind"]]
        votes = collections.Counter(b for b in (shown_brand(o["title"], cat) or vendor_brand(o) for o in offers) if b)
        items.append({"i": pid, "n": name, "b": votes.most_common(1)[0][0] if votes else "",
                      "c": CATEGORY[best["kind"]], "p": best["price_jod"], "s": best["store"], "o": old, "g": img,
                      "k": len(live) or len(offers), "x": bool(live), "d": max(gap, own), "m": " ".join(found[:4]),
                      # for the filters: type, storage in GB, screen inches, stores
                      "t": best["kind"], "w": sorted({order[o["store"]] for o in (live or offers)})})
        size = next((o["f"]["gb"] for o in offers if o["f"]["gb"]), 0)
        inch = next((min(o["f"]["inch"]) for o in offers if o["f"]["inch"]), 0)
        if size and best["kind"] in ("phone", "tablet", "laptop", "storage", "console"):
            items[-1]["gb"] = size
        if inch and best["kind"] in ("tv", "monitor"):
            items[-1]["z"] = inch
        offers_by_id[pid] = [[o["store"], o["price_jod"], o["old_price_jod"], o["in_stock"], o["url"],
                              o.get("note") or ("1-year warranty, not the official agent's" if "كفالة سنة" in (o.get("variant") or "") else "")]
                             for o in offers]
        full[pid] = offers
        # price history: store the lowest in-stock price only when it changes
        h = history.get(pid, [])
        if live:
            day = today.strftime("%Y%m%d")
            if not h or h[-1][1] != best["price_jod"]:
                if h and h[-1][0] == day:
                    h[-1][1] = best["price_jod"]
                else:
                    h.append([day, best["price_jod"]])
        if h:
            new_hist[pid] = h[-120:]
    # keep the history of products missing today (sold out, or their store failed tonight).
    # The date is that of the last price CHANGE, so a steady price can be old: keep it well over a year.
    for pid, h in history.items():
        if pid not in new_hist and h and (today - datetime.datetime.strptime(h[-1][0], "%Y%m%d").date()).days < 540:
            new_hist[pid] = h

    # every matched price of today, for the archive (archive.py) and the market reports (report.py)
    names = {p["i"]: p for p in items}
    with open(pathlib.Path(csv_path).parent / "matched.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "brand", "category", "kind", "model", "store", "price", "old", "stock", "title", "sku", "url"])
        for pid, offers in full.items():
            p = names[pid]
            for o in offers:
                title = f'{o["title"]} {o["variant"]}'.strip()
                w.writerow([pid, p["n"], p["b"], p["c"], o["kind"], p["m"], o["store"], o["price_jod"], o["old_price_jod"] or "",
                            int(o["in_stock"]), title, o["sku"], o["url"]])

    items.sort(key=lambda p: (not p["g"], -p["k"], -p["d"]))
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    meta = {"updated": today.isoformat(), "stores": [{"name": s["name"], "note": s.get("note", "")} for s in shops]}
    # everything together, for the Google pages, the weekly email and the reports (not sent to visitors)
    work = pathlib.Path(csv_path).parent
    (work / "list.json").write_text(dump({**meta, "items": items}), encoding="utf-8")
    (work / "offers.json").write_text(dump({"offers": offers_by_id, "history": {p["i"]: new_hist.get(p["i"], []) for p in items}}), encoding="utf-8")
    drops = price_drops(items, full, remember(full, work, today), new_hist, today)
    (work / "drops.json").write_text(dump(drops), encoding="utf-8")
    meta["drops"] = len(drops)
    write_site(site / "d", meta, items, offers_by_id, new_hist, dump, drops, shops, full)
    hist_path.write_text(dump(new_hist), encoding="utf-8")
    multi = sum(1 for v in offers_by_id.values() if len(v) > 1)
    print(f"{total} prices, {len(keep)} kept -> {len(items)} products ({multi} found in 2+ stores), "
          f"{len(working)} stores")


def store_slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def shift(day, n):
    return (datetime.datetime.strptime(day, "%Y%m%d") + datetime.timedelta(days=n)).strftime("%Y%m%d")


def remember(full, work, today):
    """What every store page asked in the last 8 days: {page: [[day, price], ...]}, only changes.
    The first time it starts from yesterday's raw prices, if the workflow put them in data/prev-DATE.csv.gz."""
    path, day = work / "seen.json.gz", today.strftime("%Y%m%d")
    try:
        seen = json.loads(gzip.decompress(path.read_bytes()))
    except (OSError, ValueError):
        seen = {}
        for f in sorted(work.glob("prev-*.csv.gz"))[-1:]:
            was = re.sub(r"\D", "", f.name)[:8]
            with gzip.open(f, "rt", encoding="utf-8", newline="") as i:
                for r in csv.DictReader(i):
                    if was < day and r.get("url") and r["price_jod"] and str(r.get("in_stock")).lower() in ("true", "1", "yes"):
                        seen[r["url"]] = [[was, float(r["price_jod"])]]
    new, start = {}, shift(day, -7)
    for offers in full.values():
        for o in offers:
            u = o["url"]
            h = [x for x in seen.get(u, []) if x[0] < day]
            if o["in_stock"] and (not h or h[-1][1] != o["price_jod"]):
                h = h + [[day, o["price_jod"]]]
            if h:  # keep the price that was in force when the week started, and every change since
                old = [x for x in h if x[0] <= start]
                new[u] = old[-1:] + [x for x in h if x[0] > start]
    for u, h in seen.items():  # a page we could not read tonight keeps its memory
        if u not in new and h and h[-1][0] >= shift(day, -30):
            new[u] = h
    path.write_bytes(gzip.compress(json.dumps(new, separators=(",", ":")).encode(), 6))
    return new


def price_drops(items, full, seen, hist, today):
    """Real price cuts of the last 7 days. The cheapest price in Jordan must be lower than at any time in that week, and the
    same page of the same store must have cut its own price: a new cheap store or a new match is not a price drop."""
    day = today.strftime("%Y%m%d")
    start, out = shift(day, -7), []

    def before(h):  # the price when the week started, if today's price is lower than every earlier one
        h = [x for x in h if x[0] <= start][-1:] + [x for x in h if x[0] > start]
        return (h[0][1], h[-1][0]) if len(h) > 1 and h[-1][1] < min(x[1] for x in h[:-1]) else None

    for p in items:
        if not p["x"]:
            continue
        best = next(o for o in full[p["i"]] if o["in_stock"])
        a, b = before(seen.get(best["url"], [])), before(hist.get(p["i"], []))
        if not a or not b:
            continue
        was, now = min(a[0], b[0]), p["p"]
        if was - now >= max(1, was * .03) and now >= was * .35:  # more than 65% off is nearly always a typing mistake
            out.append({**p, "q": was, "d": round(was - now, 2), "o": None})
    out.sort(key=lambda p: (-p["d"], p["i"]))
    return out


def write_stores(d, shops, items, full, dump):
    """One small file per store: its own prices, first where it is the cheapest in Jordan."""
    (d / "s").mkdir(exist_ok=True)
    by = collections.defaultdict(list)
    for p in items:
        for o in full[p["i"]]:
            if o["in_stock"]:
                by[o["store"]].append((p, o))
    info = []
    for s in shops:
        rows, wins, cats = by[s["name"]], 0, collections.Counter()
        out = []
        for p, o in rows:
            cats[p["c"]] += 1
            win = p["k"] > 1 and o["price_jod"] <= p["p"]
            wins += win
            old = o["old_price_jod"] if o["old_price_jod"] and o["old_price_jod"] > o["price_jod"] else None
            q = {**p, "p": o["price_jod"], "o": old, "s": s["name"]}
            if win:
                q["win"] = 1
            elif p["k"] > 1:
                q["at"] = [p["s"], p["p"]]  # cheaper somewhere else, and we say so
            out.append(q)
        out.sort(key=lambda q: (-q.get("win", 0), not q["g"], -q["d"] if q.get("win") else 0, -q["k"], -(q["o"] or q["p"]) + q["p"], q["i"]))
        slug = store_slug(s["name"])
        u = re.match(r"https?://[^/]+", s["base"])
        if "talabat" in s["base"] or "ikea" in s["base"]:
            u = [s["base"]]
        (d / "s" / f"{slug}.json").write_text(dump({"n": len(rows), "wins": wins, "cats": cats.most_common(6), "url": u[0] if u else "", "items": out[:600]}), encoding="utf-8")
        info.append({"name": s["name"], "note": s.get("note", ""), "slug": slug, "n": len(rows)})
    assert len({x["slug"] for x in info}) == len(info)
    return info


def assign_ids(groups, path, today):
    """Give every product the id it had before, found through its store pages.

    Without this, a product's id could change when a store joins, leaves or fails for a night,
    and its price history and shared links would be lost. File: {store page: [id, last seen]}.
    """
    try:
        last = json.loads(gzip.decompress(path.read_bytes()))
    except (OSError, ValueError):
        last = {}
    pages = lambda g: {f'{o["store"]}|{o["url"].split("?")[0]}|{o["f"]["gb"]}|{min(o["f"]["inch"], default=0)}|{int(o["f"].get("esim", False))}' for o in g}
    keys, ids, used = [pages(g) for g in groups], [None] * len(groups), set()
    votes = []
    for n, ks in enumerate(keys):
        for pid, c in collections.Counter(last[k][0] for k in ks if k in last).items():
            votes.append((-c, -len(ks), n, pid))
    for _, _, n, pid in sorted(votes):  # the group with most of the old pages keeps the id
        if ids[n] is None and pid not in used:
            ids[n] = pid
            used.add(pid)
    taken = used | {v[0] for v in last.values()}
    for n, g in enumerate(groups):
        if ids[n] is None:
            pid = stable_id(g)
            while pid in taken:  # never two products on one page
                pid = hashlib.sha1((pid + g[0]["url"] + str(n)).encode()).hexdigest()[:10]
            ids[n] = pid
            taken.add(pid)
    day = today.isoformat()
    old = (today - datetime.timedelta(days=540)).isoformat()
    new = {k: v for k, v in last.items() if v[1] > old}
    for ks, pid in zip(keys, ids):
        for k in ks:
            new[k] = [pid, day]
    path.write_bytes(gzip.compress(json.dumps(new, ensure_ascii=False, separators=(",", ":")).encode(), 6))
    return ids


def stable_id(g):
    """Same product -> same id every day, so price history and shared links keep working."""
    cs = sorted({c for o in g for c in o["f"]["title_codes"] or o["f"]["codes"]}, key=lambda c: (len(c), c))
    f = g[0]["f"]
    if f["phone"] and f["gb"]:
        key = ["phone", f["phone"], str(f["gb"]), f["five"], str(min((min(o["f"]["ram"]) for o in g if o["f"]["ram"]), default=0))] + (["esim"] if f["esim"] else []) + (["used"] if f["used"] else [])
    elif cs:
        key = [f["kind"], cs[0], str(f["gb"])]
    else:
        o = min(g, key=lambda o: (o["store"], o["url"], o.get("variant", "")))
        key = [o["store"], o["url"].split("?")[0], str(f["gb"]), str(sorted(f["inch"]))]
    return hashlib.sha1("|".join(key).encode()).hexdigest()[:10]


# picture files that do not open, or only say "no picture"
CLOSED = re.compile(r"mediatekjo\.com|^https?://[^/]+https?:|placeholder", re.I)
LATER = re.compile(r"clean-acabes-gcp")  # these did not always open: used when no other shop has a picture


def shown_image(offers, by_code, kind):
    """A picture that opens: from any shop that sells it, or of exactly the same model number."""
    good = [o["image"] for o in offers if o.get("image") and not CLOSED.search(o["image"])]
    u = next((x for x in good if not LATER.search(x)), "")
    if not u:
        u = next((by_code[(kind, c)] for o in offers for c in sorted(o["f"]["title_codes"], key=len, reverse=True) if (kind, c) in by_code), "")
    return u or next(iter(good), "")


def small_image(url):
    """Ask Shopify's image server for a 400px version (much lighter on phones)."""
    if "cdn.shopify.com" in url or "/cdn/shop/" in url:
        return url + ("&" if "?" in url else "?") + "width=400"
    return url


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else sorted(pathlib.Path("data").glob("prices-*.csv"))[-1]
    main(src, *(sys.argv[2:3]))
