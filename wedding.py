"""The newlywed home list (#newlyweds): what a couple in Jordan usually buys, one real model for each thing.

Each line is (English, Arabic, model numbers). The first model that is in stock at 2 or more stores tonight is used, so when one
sells out the next one takes its place. If none is left, the line disappears until it is back. Prices and history come from the
normal nightly data: nothing is typed here."""
LIST = [
    ("Big appliances", "الأجهزة الكبيرة", [
        ("Fridge", "ثلاجة", ["RF48A4010B4", "RF48A4010M9", "RT599N4ASU"]),
        ("65-inch TV", "شاشة 65 إنش", ["UA65M70HAUXTW", "UA65M80HAUXTW", "QA65Q7FAAUXTW"]),
        ("Washing machine", "غسالة", ["LF7384M4B", "F4V5TYP0WSBWPEL", "B3WFU51042ESMG"]),
        ("Clothes dryer", "نشافة ملابس", ["TDH8SGT3DX", "B5T68254MG"]),
        ("Gas cooker", "طباخ غاز", ["FK961DGD", "TUS95C81CN"]),
        ("Dishwasher", "جلاية", ["BDFN26460X", "DWFA3Y9N1DX", "BDEN38523XQ"]),
        ("Air conditioner, 1 ton", "مكيف 1 طن", ["TAC12CHSD", "TAC1218CHSD"]),
        ("Freezer", "فريزر", ["RN440FR3FX", "FV356N4ASU", "RN270FR3EIBG"]),
    ]),
    ("Kitchen", "المطبخ", [
        ("Microwave", "ميكروويف", ["MW5532S", "MS3032JAS"]),
        ("Air fryer", "قلاية هوائية", ["NA34209", "AF500ME"]),
        ("Food processor", "محضّرة طعام", ["FP3132BK", "BN650", "FX650B5"]),
        ("Meat mincer", "مفرمة لحمة", ["ME556810", "TENE109838", "KEMG021B"]),
        ("Stand mixer", "عجّانة", ["STM1507S"]),
        ("Blender", "خلّاط", ["LM207125", "BX440B5", "LM2B21"]),
        ("Hand blender", "خلّاط يدوي", ["MXSS40BTZ", "HB600B5"]),
        ("Grill", "شوّاية كهربا", ["HD630190", "HD630770"]),
        ("Turkish coffee machine", "ماكينة قهوة تركية", ["OK0050"]),
        ("Kettle", "غلّاية مي", ["NCK101WTZ", "BHR5927EU", "HD935092"]),
        ("Toaster", "توستر", ["HD258101", "ET125B5"]),
    ]),
    ("Around the house", "للبيت", [
        ("Vacuum cleaner", "مكنسة كهربا", ["ECBL1803CBZ", "ECBL2003CBZ", "CV950F"]),
        ("Steam iron", "مكواية بخار", ["DST501016", "X2150B5"]),
        ("Clothes steamer", "كوي بالبخار", ["STH302016", "STE102046"]),
        ("Water dispenser", "كولر مي", ["YL1740TS", "WDT316"]),
        ("Heater", "دفّاية", ["MH1800", "SNK32"]),
        ("Fan", "مروحة", ["ACP62001", "SF18003"]),
    ]),
    ("Personal care", "العناية الشخصية", [
        ("Hair dryer", "سشوار", ["BRHD425SDE", "BRHD435SDE", "EN8001"]),
        ("Hair straightener", "مملّس شعر", ["ST395SDE", "BHS37503"]),
        ("Shaver", "ماكينة حلاقة", ["S115100"]),
        ("Trimmer", "ماكينة تشذيب", ["MG393015", "MG792215"]),
    ]),
    ("Smart home", "البيت الذكي", [
        ("Soundbar", "ساوند بار", ["SB550"]),
        ("Wi-Fi router", "راوتر واي فاي", ["AX3000T", "MR80X"]),
        ("Video doorbell", "جرس باب بكاميرا", ["T8224311"]),
    ]),
]


def build(items, offers, hist):
    """[{en, ar, items: [{en, ar, p: product, hi: highest price, h: price history}]}] with tonight's prices."""
    by = {}
    for p in items:
        if p["x"]:
            for m in (p.get("m") or "").split():
                by.setdefault(m, []).append(p)
    out = []
    for en, ar, lines in LIST:
        rows = []
        for e, a, codes in lines:
            best = None
            for c in codes:
                best = max((p for p in by.get(c, []) if p["k"] >= 2), key=lambda p: p["k"], default=None)
                if best:
                    break
            if best:
                hi = max(o[1] for o in offers[best["i"]] if o[3])
                rows.append({"en": e, "ar": a, "p": best, "hi": hi, "h": hist.get(best["i"], [])})
        if rows:
            out.append({"en": en, "ar": ar, "items": rows})
    return out
