"""The Security & CCTV section (Majeed, 24 Dec 2026): home and shop security cameras, recorders, doorbells and intercoms, smart locks, alarms.

They used to sit under "Accessories". secure() runs after photo.photo() and moves a listing here when its title, or the shop's own
category, clearly says so. Webcams, dash cams, photo cameras, robot vacuums, monitors and hard drives stay where they are."""
import re

NAME = "Security & CCTV"
SECTION = {k: NAME for k in ("seccam", "camkit", "recorder", "doorbell", "smartlock", "alarm", "access", "secgear")}

rx = lambda p: re.compile(p, re.I)
BRAND = rx(r"\btapo\b|تابو|\bezviz\b|إيزفيز|ايزفيز|\bimou\b|إيمو|ايمو|\beufy ?(?:cam|security)?|يوفي|hikvision|هيكفيجن|\bdahua\b|داهوا|\buni ?view\b|\bvigi\b|reolink|\barlo\b|\bhilook\b|\btiandy\b|gamblix|\bwizsense\b|\bhdcvi\b")
CAT = rx(r"security camera|surveillance|wi-?fi camera|كاميرات مراقبة|مسجلات|ومراقبة|video recorder|^cameras$|smart security|\bnvr\b|\bdvr\b|intercomm|network &amp; ups.*camera|^camera, network")
OUT = rx(r"web ?cam|ويب ?كام|dash ?cam|dash camera|car camera|داش ?كام|للسيارات|rear ?view|reverse camera|vacuum|\bmop\b|robo ?vac|\brobot\b|home ?vac|\bclean\b|مكنسة|\bscale\b|ميزان|\bmonitors?\b(?!ing)|\blcd\b|\bips\b|hard (?:drive|disk)|\bhdd\b|\bssd\b|surveillance (?:drive|internal)|skyhawk|wd purple|flash (?:drive|memory)|micro ?sd|memory card|\bsd card|"
         r"\bbags?\b|pouch|\bwallet|clutch|organi[sz]er|backpack|purse|handbag|حقيبة|شنطة|خزنة|\bsafe\b(?= -)|electronic steel safe|trash|\bbins?\b|air conditioner|cooker|gas heater|play kitchen|melissa|ميليسا|latitude|thinkpad|redragon|key ?board|tenkeyless|logitech|live! cam|action 4k|camera head|electronic safe|accsoon|\bmouse\b|sd/tf|multi-?(?:card|function card)|card reader|poe passthrough|light bulb|\bbulb\b(?!.*camera)|led strip|light strip|night light|\bplug\b|\bsocket\b|smart ?track|\btracker\b|mirror|مرآة|dress up|\btoys?\b|لعبة|باو باترول|playmobil|\blego\b|ساعة|خاتم|\bwatch\b|\bring\b(?= )(?=.*(?:titanium|size|ceramic))|\bbreast|\bpump\b|\bpet\b|\bgloves?\b|\bvest\b|\bboots?\b|\bshoes?\b|\bgoggles\b|headset|hollyland|solidcom|synco|fill light|osmo|\bdji\b|go ?pro|insta ?360|iphone|galaxy|laptop|\btelevision|tablet|"
         r"blanket|baby (?:monitor|cam)|راوتر|\brouter\b|flood ?light(?!.*cam)|garden|تشيس|power bank|wheelchair|endoscope|thermal imager|inspection|conference|\bpowerconf|alarm clock|منبه|\bpaint|temperature|humidity|smart (?:button|switch|dimmer)|thermostat|water leak|رطوبة|حرارة|smoke machine|toothbrush")
RECORDER = rx(r"\bnvr\d*|\bdvr\d*|\bxvr\d*|video recorder|مسجل (?:فيديو|شبك|رقم)|\bhome ?base\b|هوم ?بيس|homebase|recording station")
BELL = rx(r"door ?bell|door ?phone|video intercom|intercom (?:kit|system|monitor|station)|indoor station|جرس (?:ال)?باب|أجراس|انتركوم|انتركم|إنتركوم|\bchime\b|door station")
BELLCAT = rx(r"intercomm|أجراس أبواب")
LOCK = rx(r"smart (?:door )?(?:lock|locker\b)|smart .{0,24}\block\b|fingerprint .{0,20}lock|digital (?:door )?lock|video smart lock|keyless|قفل (?:باب )?(?:ذكي|رقمي|ببصمة)|القفل الذكي|(?:eufy|ezviz|tapo|aqara|yale|xiaomi|philips|igloohome).{0,40}\b(?:smart|door|deadbolt|fingerprint) ?.{0,14}lock")
ACCESS = rx(r"access control|face recognition|exit button|magnetic lock(?! comb)|electric (?:strike|lock)|turnstile|time attendance|biometric|تحكم بالدخول|بصمة (?:دوام|وجه)")
ALARM = rx(r"alarm (?:system|kit|hub|panel|control)|burglar|\bsiren\b|motion sensor|(?:door|window|entry|contact) sensor|smoke (?:alarm|detector|sensor)|gas (?:alarm|detector|leak)|carbon monoxide|co alarm|security system|sensor kit|glass break|panic button|حساس حركة|حساس دخان|كاشف (?:دخان|غاز)|جهاز إنذار|نظام إنذار|صافرة")
CAMERA = rx(r"\bcam(?:era)?s?\b|كاميرا|كاميرات|solo ?cam|eufy ?cam|floodlight|\bptz\b|\bdome\b|\bbullet\b|\bturret\b|eyeball")
SAYS = rx(r"security|surveillance|cctv|\bip (?:cam|camera)\b|network camera|wi-?fi (?:indoor |outdoor |home |smart |security )*cam|(?:smart|home|indoor|outdoor|ptz|dome|bullet|turret|eyeball|cloud) (?:home |security |wi-?fi |wireless |battery |360 )*cam|\bcam\b.*(?:night vision|2k|3k|1080p|pan)|مراقبة|كاميرا (?:أمان|امان|للامان|للأمان|شبكي|شبكة|ذكية|المراقبة|داخلية|خارجية)|شبكية|للمراقبة|night vision")
KIT = rx(r"\b(?:\d ?[- ]?cam(?:era)?s?|\d ?\+ ?\d|\d ?(?:x|pcs|pack))\b.*\b(?:kit|system|set|pack)\b|\b(?:kit|system|set)\b.*\b(?:\d ?[- ]?cam(?:era)?s?\b|\d ?\+ ?\d\b)|(?:nvr|dvr|cctv|security camera|poe) (?:system |camera )?(?:kit|set|bundle)|نظام كاميرات|طقم كاميرات")
GEAR = rx(r"solar (?:charging )?panel|solar charger|لوح.{0,10} ?شمسي|لوحة.{0,14}شمسية|شاحن|\bmount\b(?!ed|ing? camera)|\bbracket|junction box|\bbalun|power (?:adapter|supply)|\bcables?\b|\bbatter(?:y|ies) pack|\badapter\b|\bcover\b|\bskin\b|\bstand\b|\bconnectors?\b|\bbnc\b|حامل|قاعدة تثبيت|محول|كيبل|كابل|علبة توصيل")
FOR = re.compile(r"\bfor\b|\bcompatible\b| لكاميرا| لـ ", re.I)
CORDED = rx(r"with (?:built-?in )?solar panel(?!.*for)|built-?in (?:solar|battery)|magnetic mount|حامل مغناطيسي|all-in-one solar|camera (?:with|\+|&|w/)|cam.*(?:with|\+|&|\bw/) .*(?:panel|battery|mount|adapter|cover|stand)|كاميرا.*(?:مع|تعمل)")


def secure(title, cat, price, kind, store=""):
    """The type inside this section, "none" for a listing that must not be shown, or "" to leave it where it is."""
    if OUT.search(title) or kind in ("robotvac", "vacuum", "storage", "phone", "laptop", "tablet", "tv", "baby", "watch", "case", "protector", "camera", "actioncam", "lens", "drone", "lock", "toy", "safety", "projector"):
        # "lock" is a normal door lock; a smart one is still ours
        if not (kind in ("lock", "camera", "safety", "tv") and not OUT.search(title)):
            return ""
    head = FOR.split(title, maxsplit=1)[0]
    head = head if len(head) > 7 else title
    brand, ours = bool(BRAND.search(title)), bool(CAT.search(cat))
    k = ""
    if LOCK.search(title) and not re.search(r"padlock|bike|luggage|bracket", title, re.I):
        k = "smartlock"
    elif RECORDER.search(head) and not re.search(r"solo ?cam", head, re.I):
        k = "camkit" if KIT.search(title) and CAMERA.search(title) else "recorder"
    elif BELL.search(head) and not re.search(r"\bhub\b|playmat", head, re.I) or BELLCAT.search(cat) and not CAMERA.search(head):
        k = "doorbell"
    elif GEAR.search(head) and (brand or ours or SAYS.search(title)) and (CAMERA.search(title) or brand and ours or re.search(r"balun|solar", title, re.I)) and not CORDED.search(title) and not (KIT.search(title)):
        k = "secgear"
    elif CAMERA.search(head) and (brand or ours or SAYS.search(title)) and not (kind in ("mic", "speaker", "headphones", "monitor", "network") and not brand):
        k = "camkit" if KIT.search(title) else "seccam"
    elif ACCESS.search(head) and not re.search(r"square|measuring|\bswitch\b", title, re.I):
        k = "access"
    elif ALARM.search(head) and not re.search(r"\bcar\b|motorcycle|bicycle|\blights?\b|\blamp\b|ضوء|إضاءة|calibrator", title, re.I):
        k = "alarm"
    if k and (price == 5 and store == "Action Market" or k in ("seccam", "camkit", "recorder", "smartlock") and price < 9):
        return "none"  # a camera for 5 JOD is a shop's placeholder, not a price
    return k


# ---------------------------------------------------------------- the same camera in several shops
MP = rx(r"(?<![\d.+])(\d{1,2})\s?(?:mp\b|ميجا ?بكسل|ميجا\b|megapixel)")
RES = ((rx(r"\b1080p?\b|\bfull hd\b|\bfhd\b"), "2"), (rx(r"\b4k\b"), "8"))
TAPO = rx(r"\b((?:tc|c|d|h|t|dl)\d{2,3}[a-z]{0,2}\d?)\b")
EZVIZ = rx(r"\b(?:cs-?|cam-ezviz-)?((?:c|h|e|eb|el|cb|bc|db|dp|cp|hp|ty|lc|bm|bw|l|dl|w)\s?\d{1,2}[a-z]{0,2}\d?)(?:\s?(pro|plus|max|dual|mix|lite|mini|2k\+?))?\b")
IMOU = rx(r"\b(ranger|cruiser|bullet|rex|versa|turret|cell|looc|a1|knight|cube|cue|dome|aov|vdp\d|db\d+\w*)[\s.]*(mini|dual|triple|sc|se|z|iq|rc|pro|lite|go|vt|\d[a-z]?)?(?:[\s.]*(pro|dual|triple|\d[a-z]?))?\b")
EUFY = rx(r"\b((?:s|c|e|l|p)\d{2,3}[a-z]?)\b")
SETS = rx(r"\b(\d ?\+ ?\d|\d ?- ?(?:cam|pack)|\d ?(?:pack|pcs|cams?|cameras))\b")


def name(kind, title, variant=""):
    """'TP-Link Tapo C210 Pan/Tilt Home Security Wi-Fi Camera' -> 'tapo c210'. "" when the title leaves something open:
    a wrong comparison is worse than none."""
    low = re.sub(r"\s+", " ", f"{title} {variant}").lower().replace("–", "-").replace("إيمو", "imou").replace("تابو", " tapo ").replace("يوفي", "eufy").replace("إيزفيز", "ezviz")
    if kind in ("secgear", "access") or re.search(r"\bused\b|refurb|open ?box|مستعمل", low):
        return ""
    s = SETS.search(low)
    pack = " " + re.sub(r"[^\d+]", "", s[1]) if s else ""
    if re.search(r"\bkit\b|solar panel|bundle", low):
        pack += " kit"
    mp = {str(int(x)) for x in MP.findall(low)} or {v for p, v in RES if p.search(low)}
    if len(mp) > 1:
        return ""
    m = mp.pop() if mp else "?"
    if re.search(r"\btapo\b", low):
        x = {a for a in TAPO.findall(low)}
        return f"tapo {x.pop()}{pack}" if len(x) == 1 else ""
    if "ezviz" in low and m != "?":
        x = {re.sub(r"\s", "", "".join(a)) for a in EZVIZ.findall(re.sub(r"\b(?:e27|e14|ip\d\d|h\.?26\d)\b|\d+ ?mp|\b[234]k\b", " ", low))}
        return f"ezviz {x.pop()} {m}{pack}" if len(x) == 1 else ""
    if "imou" in low and m != "?":
        x = [y for y in IMOU.findall(re.sub(r"\b[234]k\b|\d+ ?(?:mp|ميجا)", " ", low))]
        x = {" ".join(z for z in y if z) for y in x}
        return f"imou {x.pop()} {m}{pack}" if len(x) == 1 else ""
    if "eufy" in low:
        x = {a for a in EUFY.findall(low)}
        what = next((w for w in ("solo ?cam", "indoor", "floodlight", "bullet", "4g") if re.search(w, low)), "") if kind == "seccam" else ""
        return f"eufy {x.pop()} {what}{pack}" if len(x) == 1 else ""
    return ""
