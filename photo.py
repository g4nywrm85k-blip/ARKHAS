"""The Cameras section (Majeed, 24 Dec 2026): camera bodies, action cameras, lenses, drones, lights, tripods and what belongs to them.

These products used to sit under "Accessories". photo() looks at a listing after the general rules and moves it here when the title
(or, in a camera shop, the shop's own category) clearly says photography. Webcams, security cameras, dash cams and phone parts stay out."""
import re

NAME = "Cameras"
SECTION = {k: NAME for k in ("camera", "actioncam", "lens", "instantcam", "drone", "camlight", "tripod", "gimbal", "cambag", "camgear")}
CAMERA_SHOPS = {"YouCam", "Mediatek"}

I = re.I
rx = lambda p: re.compile(p, I)
# never a photo product, whatever else the title says
OUT = rx(r"web ?cam|security|surveillance|\bcctv\b|\bimou\b|ezviz|hikvision|dahua|\btapo\b|dash ?cam|doorbell|\bbaby\b|\btoys?\b|\bkids?\b|children|كاميرا مراقبة|كاميرات مراقبة|endoscope|borescope|inspection camera|"
         r"\bprotectors?\b.*\b(?:iphone|ip ?1\d|galaxy|samsung|pixel)|\b(?:iphone|galaxy|samsung|pixel|ip ?1\d)\b.*\b(?:lens|camera) (?:protect|guard|glass|film)|lens protector|camera protector|حماية عدس|contact lens|"
         r"toner|cartridge|\bink\b|\bpixma\b|i-?sensys|selphy|maxify|imagerunner|calculator|robot|vacuum|telescope|binocular|microscope|laptop|macbook|\btelevision|\btv\b|projector|glasses|goggles|headlight|"
         r"sigma (?:english|double|premium|ss-|\d+ digital)|gamemax|claro|cosmo ?plast|\bhouse\b|steam iron|copybook|voucher|playstation|dualsense|controller|\bmouse\b|logitech|north face|\bpants\b|cooler|\bnzxt|\blego\b|ليغو|leapfrog|hdcvi|uniview|\bbalun|detector|network camera|\bip camera|\bdome\b|\bbullet\b|\bnvr\b|\bdvr\b|"
         r"كاميرا شبك|شبكية|داهوا|هيكفيجن|\bقبة\b|nebula|prexiso|laser level|video conference|conference cam|thinksmart|intercom|car camera|reverse camera|rear view|baby monitor|ice maker|\bvacuum|air ?tag|hearing|\bmedical|photo booth|camera booth|\bl\.?o\.?l\b|سبرز|glass camera lens|sunglass|keyboard|\bsticker|lens rings?|\brazer\b|gaming chair|screwdriver|solocam|cloud camera|\beufy\b|smart camera|xiaomi.*camera")
SPY = rx(r"security|surveillance|\bcctv\b|\bimou\b|ezviz|hikvision|dahua|\btapo\b|uniview|hdcvi|\bbalun|network camera|\bip camera|\bdome\b|\bbullet\b|\bnvr\b|\bdvr\b|كاميرات? مراقبة|كاميرا شبك|شبكية|داهوا|هيكفيجن|\bقبة\b|dash ?cam|dash camera|doorbell")
WEB = rx(r"web ?cam|streamcam|stream cam|video conference|conference cam|thinksmart|link 2|ويب ?كام|كاميرا ويب")
PHONE_CASE = rx(r"\b(?:case|cover|كفر)\b.*\b(?:iphone|galaxy|samsung|pixel|redmi|honor)\b|\b(?:iphone|galaxy|samsung|pixel|redmi|honor)\b.*\b(?:case|cover|كفر)\b")

BODY = rx(r"\bcanon\b.{0,14}\b(?:eos|powershot|ixus|r\d{1,3}\b|\d{3,4}d\b|\d{1,2}d\b|m50)|\beos (?:r\d*|\d+d|m\d+)|powershot|\bnikon\b.{0,10}\b(?:z ?f?c?\d*|d\d{2,4}|coolpix)\b|coolpix|\bsony\b.{0,16}\b(?:alpha|a\d{4}|a[179][crs]?(?: ?[ivx]+| ?m\d)?|zv-?\w+|fx\d+\w*|rx\d+\w*|ilce\S*|ilme\S*|cyber-?shot)\b|"
          r"\bfujifilm\b.{0,6}\b(?:x-?\w*\d\w*|gfx\w*)\b|\blumix\b|\bolympus\b|\bom system\b|\bleica\b|\bricoh gr|\bhasselblad|\bblackmagic (?:pocket|cinema|pyxis)|mirrorless|\bdslr\b|digital camera|compact camera|camcorder|cinema camera|vlog(?:ging)? camera|كاميرا رقمية|كاميرا احترافية")
ACTION = rx(r"\bgo ?pro\b.{0,12}\b(?:hero|max|lit|mission|\d{1,2}\b)|\bhero ?\d{1,2}\b|\binsta ?360\b.{0,14}\b(?:x\d|one|go ?\d|go ultra|ace|luna)|\bosmo (?:pocket|action|360|nano)|\bdji (?:pocket|action)|action (?:cam|camera)|360 camera|360° (?:action )?camera|akaso|كاميرا (?:أكشن|اكشن|حركة|رياضية)")
INSTANT = rx(r"instax|polaroid|instant (?:camera|film|print camera)|كاميرا فورية|أفلام فورية")
DRONE = rx(r"\bdrones?\b|\bdji (?:mini|air|mavic|neo|flip|avata|inspire|matrice|lito)\b|\bquadcopter|درون")
MM = r"\d{1,3}(?:\.\d)?(?:\s?-\s?\d{2,3})? ?mm"
LENS = rx(rf"^(?!.*(?:macro lens for|phone|mobile)).*(?:\b(?:lens|lenses|عدسة)\b.*(?:{MM}|f/?\d)|{MM}.*\b(?:lens|عدسة)\b|\b(?:rf|rf-s|ef|ef-s|fe|nikkor|sigma|tamron|viltrox|samyang|yongnuo|ttartisan|7artisans|laowa|tokina|sirui|meike|zeiss)\b.{{0,24}}{MM}|{MM}.{{0,12}}\bf/?\d(?:\.\d)?)")
LIGHT = rx(r"\bgodox\b|\bmolus\b|monolight|aputure|\bamaran\b|nanlite|nanlux|profoto|\belinchrom|speed ?light|\bflash (?:for|trigger)|\bsoft ?box|ring ?light|(?:video|studio|photo|photography|key|fill) light|\bled (?:panel|video|tube) light|rgb (?:video|tube|panel|led) light|beauty dish|reflector (?:disc|kit|\d)|light ?stand|photo(?:graphy)? (?:umbrella|backdrop|background)|green screen|chroma key|backdrop|إضاءة تصوير|اضاءة تصوير|رينج لايت")
TRIPOD = rx(r"\btripods?\b|monopod|selfie stick|\bgorilla ?pod|تريبود|ترايبود|عصا سيلفي|حامل ثلاثي")
GIMBAL = rx(r"\bgimbals?\b|stabilizer|\bosmo mobile|\bronin\b|\bdji rs\b|\brs ?\d\b(?=.*(?:dji|combo|pro))|\bzhiyun\b|\bcrane \d|insta360 flow|جيمبال|مانع اهتزاز")
BRAND = rx(r"\bgo ?pro\b(?! ?(?:max )?charger)|insta ?360|\bdji\b|\bosmo\b|\bulanzi\b|small ?rig|\bneewer\b|k&f|manfrotto|\blowepro\b|\btelesin\b|\bfalcam\b|\bpgytech|\bkingma\b|\bsirui\b|\bbenro\b|\btilta\b|\bnisi\b|\bhollyland\b.*(?:monitor|transmi)|\bpeak design|\bcanon\b|\bnikon\b|\bfujifilm\b|\bsony\b.*\b(?:np-f\w+|alpha|a7|zv)|atomos|feelworld")
FORCAM = rx(r"\bcameras?\b|\bdslr\b|mirrorless|\blens(?:es)?\b|\bdrones?\b|photograph|كاميرا|كاميرات|\bgo ?pro\b|insta ?360|\bosmo (?:pocket|action|360|nano)")
GEAR = rx(r"batter(?:y|ies)|charg|\bfilters?\b|\bcage\b|\bmounts?\b|\bstraps?\b|\bcaps?\b|\badapters?\b|remote|housing|\bdive|cleaning|\bgrip\b|\bcase\b|\bcover\b|protect|propeller|\bplate\b|holder|clamp|suction|chest|helmet|floating|\bhood\b|viewfinder|field monitor|on-camera monitor|\bslider\b|بطارية|شاحن|فلتر|حامل|مثبت")
BAG = rx(r"\bback ?pack|\bbags?\b|carrying case|hard case|شنط|حقيبة")
AUDIO = rx(r"microphone|\bmics?\b|\bmic \d|headphone|audio|mixer|speaker|ميكروفون|مايك")
MEMORY = rx(r"\bsd(?:hc|xc)?\b|micro ?sd|memory card|\bcfexpress|compact ?flash|\bssd\b|card reader|flash drive")
PHONEISH = rx(r"\bphones?\b|smart ?phone|mobile|iphone|موبايل|هاتف")
# "bag for camera", "battery for GoPro": the thing is what stands before "for"
NOT_CANON = rx(r"^\s*canon\s+(?=(?:godox|nanlite|aputure|colbor|nicefoto|dji|king ?joy|lowepro|ulanzi|zhiyun|smallrig|sigma|tamron|nikon|sony|ducame|amaran|neewer)\b)")
FOR = rx(r"\bfor\b|\bcompatible\b|\bfits\b| لكاميرا| لـ ")


PHONE = rx(r"\b(?:honor|tecno|infinix|galaxy|redmi|poco|oppo|iphone|vivo|realme|nubia|huawei|nothing|motorola|pixel \d)\b.*(?:display|amoled|oled|mah|\b[45]g\b|gb|charg|camera)")


def from_shop(cat):
    """YouCam files its goods well: its own category decides when the title does not."""
    c = cat.lower().replace("&amp;", "&")
    for k, p in (("actioncam", r"cameras, 360|^360 & action cameras|^action cameras"), ("instantcam", r"instant"), ("camera", r"\bcameras?, (?:mirrorless|dslr|compact)|camcorders|^cameras$|^(?:mirrorless|dslr|cine|special) cameras"), ("drone", r"drone"),
                 ("camgear", r"lens(?:es)? accessor|lens adapter|lenses, video|filters"), ("lens", r"lenses"), ("tripod", r"tripod|monopod|selfie"), ("gimbal", r"gimbal"),
                 ("camlight", r"lighting|studio|flash|reflector|modifier|led |ring light|fresnel|speedlite|softbox|backdrop|light stands|light triggers"), ("cambag", r"bags|carrying"),
                 ("camgear", r"cage|batter|field monitor|rigs|clamps|camera accessories|straps|remote|protection|commercial|monitors|slider|video|chargers|other accessories")):
        if re.search(p, c):
            return k
    return ""


def photo(title, cat, price, store, kind):
    """The type inside the Cameras section, or "" to leave the listing where it is."""
    if store in CAMERA_SHOPS and kind == "monitor":
        return "camgear"
    if OUT.search(title) or PHONE_CASE.search(title) or AUDIO.search(FOR.split(title, maxsplit=1)[0]) or MEMORY.search(title):
        return ""
    if store in CAMERA_SHOPS and price >= 300 and BODY.search(title):
        return "camera"
    if kind in ("keyboard", "mouse", "controller", "pc", "network", "toy", "lego", "toycar", "drill", "skincare", "security", "phone", "laptop", "tablet", "watch", "printer", "console", "tv", "monitor", "powerstation", "powerbank", "earbuds", "headphones", "speaker", "mic") and not (
            kind != "security" and (BODY.search(title) or ACTION.search(title)) and store in CAMERA_SHOPS):
        return ""
    head = FOR.split(title, maxsplit=1)[0]
    head = head if len(head) > 7 else title
    main = re.split(r"\bwith\b|\+| w/|\band\b| مع ", head, maxsplit=1, flags=I)[0]
    main = main if len(main) > 9 else head
    shop = store in CAMERA_SHOPS
    if re.search(r"photo (?:&|and) video lights", cat, I):
        return "camlight"
    if price < 20 and (BODY.search(main) or LENS.search(main)) and not GEAR.search(main) and not BAG.search(main) and not shop:
        return "none"  # a camera for 5 JOD is a shop's placeholder, not a price
    # what it is, from the words before "for" and "with"
    if INSTANT.search(title):
        return "cambag" if BAG.search(main) or re.search(r"\bcase\b", main, I) else "instantcam"
    if LIGHT.search(head) and (shop or not re.search(r"\bcar\b|\bsolar\b|flood|garden|aquarium|mirror|desk lamp|headset", title, I)):
        return "camgear" if re.search(r"batter|charger|bulb", main, I) and not re.search(r"light|flash|strobe", main, I) else "camlight"
    if GIMBAL.search(head) and not ACTION.search(head) and not GEAR.search(main):
        return "gimbal"
    if TRIPOD.search(main) and not (ACTION.search(title) and price >= 200):
        return "tripod"
    extra = bool(GEAR.search(main)) and not re.search(r"\b(?:combo|bundle|kit|edition)\b", title, I)
    if BAG.search(main) and (FORCAM.search(title) or BRAND.search(main)):
        return "cambag"
    if DRONE.search(head) and not extra:
        return "drone" if price >= 60 else ""
    if ACTION.search(head) and not extra and price >= 70:
        return "actioncam"
    if not extra and price >= 60 and BODY.search(main) and not re.match(r"\W*(?:\w+ )?(?:rf|ef|fe|nikkor)\b", main, I):
        return "camera"
    if LENS.search(head) and price >= 45 and not re.search(r"\bfilters?\b|\bhood\b|\bcaps?\b|adapter", main, I):
        return "lens"
    if BODY.search(head) and price >= 120 and not extra:
        return "camera"
    if (FORCAM.search(title) or BRAND.search(head)) and GEAR.search(title) and not PHONEISH.search(head) and (shop or BRAND.search(title) or re.search(r"\b(?:dslr|mirrorless|canon|nikon|sony)\b", title, I)):
        return "camgear"
    if shop:
        k = from_shop(cat)
        if k in ("camera", "actioncam", "lens", "drone") and price < 45:
            return "camgear"
        return k
    if kind == "camera" and re.search(r"camera|كاميرا", main, I) and not PHONEISH.search(f"{title} {cat}") and not PHONE.search(title) and price >= 60:
        return "camera"
    return ""


def rest(title, cat):
    """Old "camera" listings that are not photography."""
    t = f"{title} {cat}"
    if PHONE.search(title) and re.search(r"mobile|smart ?phone|موبايل|هاتف", t, I):
        return "phone"
    return "webcam" if WEB.search(t) else "security" if SPY.search(t) else "part"


# ---------------------------------------------------------------- the same product in several shops
ROMAN = {"ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6"}
num = lambda x: ROMAN.get((x or "").lower(), (x or "").lower())
MARK = r"(?:\s*(?:mark|mk|m)\s*(ii|iii|iv|v|vi|\d)\b|\s+(ii|iii|iv|vi)\b|(ii|iii|iv)\b)?"
CAMS = [rx(p) for p in (
    r"\b(?:canon\s+)?eos[\s-]*(r\d{1,3}|rp|r|m\d{1,3}|\d{1,4}d)\b(\s*v\b)?" + MARK, r"\bcanon\s+(r\d{1,3}|rp|m\d{1,3}|\d{1,4}d)\b(\s*v\b)?" + MARK,
    r"powershot\s*((?:g|sx|v|zoom)\s*\d{1,3})(\s*x\b)?" + MARK, r"\bnikon\s+(z\s?\d{1,2}|z\s?fc?|z\s?r|d\d{1,4})\b()" + MARK,
    r"\bsony\s+(?:alpha\s*)?(?:ilce-?|ilme-?)?(a?\d{4}|a?7c?r?s?|a?[19]|zv-?(?:e\d+|e1|1)f?|fx\d+a?|rx\d+\w*)\b()" + MARK, r"\bfujifilm\s+(x-?[a-z]+\d*|x\d+\w*|gfx\s?\w+)\b()" + MARK)]
ACT = rx(r"\b(hero\s*\d{1,2}|max\s*2?|lit hero|osmo pocket\s*\d|pocket\s*\d|osmo action\s*\d|action\s*\d|osmo 360(?: ii| 2)?|osmo nano|x\d(?: air)?|one (?:x\d?|rs?)|go\s*\d\s*s?|go ultra|ace pro(?:\s*\d)?|luna(?: \w+)?)\b(\s*pro\b)?(\s*black\b)?(\s*(?:mini|session)\b)?")
DRN = rx(r"\bdji\s+(mini|air|mavic|neo|flip|avata|lito)\s*(\d)?\s*([a-z])?\b\s*(pro|se|cine)?")
GIM = rx(r"\b(rs\s*\d(?:\s*mini)?|rsc\s*\d|osmo mobile\s*(?:\d|se)\w*|om\s*\d\w*|flow\s*\d?|crane\s*[\w-]+|weebill\s*\w+|smooth\s*\w+)\b\s*(pro)?")
INS = rx(r"\binstax\s*(mini|square|wide|pal)\s*(evo cinema|evo wide|evo|liplay\+?|link\s*\d?|sq\s?\d+|\d{1,3}\w?)?")
EDITION = rx(r"adventure|creator|essentials?|motorcycle|cycling|diving|\bdive|surf|snow|vlog|starter|travel|sports?|extended power|ultra wide|macro|anamorphic|all.?in.?one|invisible|fly more|rc ?2|\bcine\b|contractor|accessor|bundle|\bkits?\b|tracker|filters?|\bcase\b|\bbag\b|grip|chest|batter(?:y|ies)|(?:32|64|128|256|512) ?gb|\d ?tb|lens|combo|special|leica|action kit|power")
LBRAND = rx(r"\b(sigma|tamron|viltrox|samyang|rokinon|yongnuo|ttartisan|7artisans|laowa|tokina|sirui|meike|zeiss|dzofilm|canon|nikon|nikkor|sony|fujifilm|panasonic)\b")
FOCAL = rx(r"(?<![\d.])(\d{1,3}(?:\.\d)?(?:\s?-\s?\d{2,3})?)\s?mm\b")
APER = rx(r"\b[ft]\s?/?\s?(\d{1,2}(?:\.\d{1,2})?(?:\s?-\s?\d(?:\.\d)?)?)")
MOUNT = [(m, rx(p)) for m, p in (("rfs", r"\brf-?s\b"), ("rf", r"\bcanon rf\b|\brf\b"), ("efs", r"\bef-?s\b"), ("efm", r"\bef-?m\b"), ("ef", r"\bef\b"), ("z", r"\bnikon z\b|\bz(?:-mount| mount| dx)?\b(?=.*\d+ ?mm)|\bfor nikon z"),
                                 ("nf", r"\baf-?[sp]\b|nikon f\b"), ("e", r"\bfe\b|\bsony e\b|e-mount|\be\b(?=.*mm)|for sony"), ("x", r"fuji(?:film)? x|\bxf\b|\bxc\b"), ("l", r"l-mount|\bl mount|for leica l"))]


def name(kind, title, variant=""):
    """'Canon EOS R50 V Mirrorless Camera with RF-S14-30mm' -> 'canon r50 v|14-30'. "" when the title leaves something open:
    a wrong comparison is worse than none."""
    t = re.sub(r"\s+", " ", f"{title} {variant}").replace("α", "a").replace("–", "-").replace("’", "'")
    low = t.lower()
    if kind in ("camera", "lens") and (re.search(r"\+", re.sub(r"\bgroup|\d\+", "", low)) or re.search(r"bundle|combo|accessor|\bbag\b|tripod|\bsd\b|two lens|double|dual lens|twin|used|refurb|مستعمل", low)):
        return ""
    if kind == "camera":
        for x in CAMS:
            m = x.search(t)
            if m:
                g = [y or "" for y in m.groups()]
                brand = "canon" if re.search("canon|eos|powershot", low) else "nikon" if "nikon" in low else "sony" if "sony" in low else "fuji"
                model = re.sub(r"[\s-]", "", g[0].lower())
                model = model if not (brand == "sony" and model[0].isdigit()) else "a" + model
                lens = {re.sub(r"\s", "", f) for f in FOCAL.findall(low)} | {re.sub(r"\s", "", f) for f in re.findall(r"\b(\d{2}-\d{2,3})\b", low)}
                lens = {f for f in lens if "-" in f or float(f) < 400}
                body = bool(re.search(r"body\b", low))
                if "18-55" in lens and re.search(r"\biii\b", low):
                    lens = {"18-55iii"}
                fixed = brand == "canon" and "powershot" in low or re.match(r"rx|zv1|x100", model)
                if fixed and re.search(r"\bkit\b", low):
                    return ""
                if not lens and not body and not fixed or body and lens or len(lens) > 1:
                    return ""
                return f"{brand} {model} {g[1].strip().lower()} {num(''.join(g[2:]))}|{'' if fixed else 'body' if body else lens.pop()}"
        return ""
    if kind == "lens":
        b, f, a = LBRAND.search(low), {re.sub(r"\s", "", x) for x in FOCAL.findall(re.sub(r"\b\d{2} ?mm (?:filter|thread)", "", low))}, APER.search(low)
        mount = next((m for m, x in MOUNT if x.search(low)), "")
        if not b or len(f) != 1 or not a or not mount:
            return ""
        brand = b[1].replace("nikkor", "nikon")
        first = a[1].replace(" ", "").split("-")[0]
        word = {w for w in ("dn", "hsm", "macro", "gm", "art", "contemporary", "vc", "pro", "air", "cine", "vcm", "stm", "usm", "nano", "fisheye", "anamorphic", "epic") if re.search(rf"\b{w}\b", low)}
        ver = re.search(r"\b(ii|iii|iv|g2)\b", low)
        return f"{brand} {mount} {f.pop()} {float(first):g} {num(ver[1]) if ver else ''} {' '.join(sorted(word))}"
    if kind in ("actioncam", "drone", "gimbal"):
        x = {"actioncam": ACT, "drone": DRN, "gimbal": GIM}[kind].search(low)
        maker = re.search(r"go ?pro|insta ?360|dji|osmo|zhiyun", low)
        if not x or not maker or USEDISH.search(low):
            return ""
        model = re.sub(r"[\s-]", "", "".join(y or "" for y in x.groups()).replace("black", ""))
        model = re.sub(r"^osmo(?=pocket|action)", "", model).replace("osmomobile", "om").replace("360ii", "3602")
        text = low[:x.start()] + " " + low[x.end():]
        ed = {re.sub(r"\s", "", w).rstrip("s") for w in EDITION.findall(text[:75])} - {"combo", "bundle", "kit", "lens", "leica", "power"} if kind != "gimbal" else {w for w in ("combo", "tracker", "creator") if w in text}
        if kind == "actioncam" and re.search(r"\bcombo|bundle|\bkit", text) and not ed and not re.search(r"standard|basic", text):
            return ""
        return f"{maker[0].replace(' ', '').replace('osmo', 'dji')} {model} {' '.join(sorted(ed))}"
    if kind == "instantcam":
        x = INS.search(low)
        if not x or not x[2] or re.search(r"\bfilm(?! camera)|sheets?|shots|bundle|\bkit\b|\bset\b|\+|case|bag|album|cartridge|with (?:.* )?\bfilm", low):
            return ""
        return "instax " + re.sub(r"\s", "", x[1] + x[2])
    return ""


USEDISH = rx(r"\bused\b|refurb|open ?box|like new|مستعمل")
