"""Photos, key points, model number, model year and warranty for product pages.

  note()                 the store bots call it while they read a shop (no extra visits)
  save()                 keeps what was read in data/details.json.gz
  python details.py site writes site/d/x/<id[:2]>.json for every product

Only what a store states itself is shown. Anything missing is left out and the page says to ask the store.
"""
import collections
import csv
import gzip
import json
import pathlib
import re
import sys

from bs4 import BeautifulSoup

FILE = pathlib.Path("data/details.json.gz")
NEW = {}

# selling talk, delivery, shop names and prices are never a key point
NOT_A_POINT = re.compile(r"http|www\.|@|\bjod?\b|\bjd\b|دينار|price|سعر|order|buy|shop|store|deliver|shipping|cash|install?ment|whatsapp|call us|our |discover|collection|available|click|subscribe|return|refund|"
                         r"اطلب|متجر|محل|توصيل|شحن|دفع|أقساط|اقساط|واتساب|اتصل|اشتر|تسوق|تصفح|متوفر|لدى|فرع|جوسيل|كفالة|ضمان|warranty|guarantee", re.I)
YEAR = re.compile(r"\b(202[3-7])\s*(?:model|edition|version|release)|(?:model year|release year|model|موديل|سنة الصنع|سنة الإصدار|إصدار)\s*[:\-]?\s*(202[3-7])\b", re.I)
TITLE_YEAR = re.compile(r"(?:\(|,\s*)(202[3-7])\)?\s*$")
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
WORDS = {"one": 1, "two": 2, "three": 3, "five": 5, "ten": 10}
WARRANTY = [re.compile(x, re.I) for x in (
    r"\b(\d{1,2}|one|two|three|five|ten)[\s\-]*(years?|yrs?|months?)(?:['’]s?)?[\s\-]*(?:of\s+)?(?:\w+\s+){0,2}?(?:warranty|guarantee)",
    r"(?:warranty|guarantee)\s*(?:period)?\s*[:\-]?\s*(\d{1,2}|one|two|three|five|ten)[\s\-]*(years?|yrs?|months?)",
    r"(?:كفالة|ضمان)[^.\n،,|]{0,30}?(\d{1,2})\s*(سنوات|سنين|سنة|عام|أعوام|شهر|أشهر|شهور)",
    r"(?:كفالة|ضمان)[^.\n،,|]{0,30}?()(سنتين|سنتان|عامين)",
    r"(?:كفالة|ضمان)\s*(?:لمدة\s*)?()(سنة|عام)\b",
)]
PART = re.compile(r"compressor|motor|كمبرسر|ضاغط|ماتور|محرك", re.I)


def warranty(text):
    """The first warranty a listing states, as [number, "y" or "m", "compressor"/"motor"/""], or None."""
    text = text.translate(AR_DIGITS)
    for rx in WARRANTY:
        m = rx.search(text)
        if not m:
            continue
        n, unit = m[1].lower(), m[2].lower()
        n = WORDS.get(n) or (int(n) if n else (2 if unit in ("سنتين", "سنتان", "عامين") else 1))
        unit = "m" if unit.startswith("month") or unit in ("شهر", "أشهر", "شهور") else "y"
        if not 0 < n <= (60 if unit == "m" else 25):
            continue
        around = text[max(0, m.start() - 40):m.end() + 40]
        part = PART.search(around)
        part = "" if not part else ("motor" if re.search("motor|ماتور|محرك", part[0], re.I) else "compressor")
        return [n, unit, part]
    return None


def points(soup):
    """Short spec lines: table rows and list items that carry a fact."""
    out, seen = [], set()
    for el in soup.find_all(["tr", "li"]):
        if el.name == "li" and el.find(["ul", "ol"]):
            continue
        if el.name == "tr":
            cells = [c.get_text(" ", strip=True) for c in el.find_all(["td", "th"])]
            if len(cells) != 2 or not all(cells):
                continue
            s = f"{cells[0].rstrip(' :')}: {cells[1]}"
        else:
            s = el.get_text(" ", strip=True)
        s = re.sub(r"\s+", " ", s).strip(" •-–*✓✔.؛;،,")
        k = s.lower()
        if not 4 <= len(s) <= 70 or k in seen or NOT_A_POINT.search(s):
            continue
        if re.match(r"(brand|model|العلامة|الماركة|رقم الموديل|الموديل|الخاصية|sku|barcode|باركود)\b", k):
            continue
        if not (re.search(r"\d", s) or ":" in s):  # a slogan has neither
            continue
        seen.add(k)
        out.append(s)
    return out[:6]


# table header rows and a shop's own shipping times are not facts about the product
HEADER = re.compile(r":\s*(details?|value|التفاصيل|القيمة|تفاصيل)\s*$|^(czas wysy|المواصفة\s*:|attribute\s*:)", re.I)
# a size, power or duration is not a model number
MEASURE = re.compile(r"\d+(months?|days?|hours?|years?|k|w|v|a|l|g|m|lm|lumens?|gb|tb|mah|ml|mm|cm|inch(es)?|hz|khz|mhz|ghz|mbps|gbps|rpm|btu|kg|pcs|pieces|watts?|ton|ports?|cups?|lit(er|re)s?|seater)")


def clean(points_):
    """Drop header rows and repeats; fewer than two real points is not worth showing."""
    out = [s for s in dict.fromkeys(points_) if not HEADER.search(s)]
    return out if len(out) >= 2 else []


def key(url):
    """A shop page without the size/colour choice. Other parts after "?" can name the product itself, so they stay."""
    return re.sub(r"\?variant=[^&]*$", "", url or "")


def note(url, title, html, images):
    """Keep what one store page says. Never lets a bad page stop the price reading."""
    try:
        soup = BeautifulSoup(html or "", "html.parser")
        for x in soup(["style", "script", "iframe"]):
            x.decompose()
        text = soup.get_text("\n", strip=True)
        d = {}
        imgs = [(i.get("src") or "", f'{i.get("alt") or ""} {i.get("src") or ""}') for i in images or [] if str(i.get("src") or "").startswith("https://")]
        if imgs:
            d["i"] = [s for s, _ in imgs[:8]]
        if points(soup):
            d["p"] = points(soup)
        y = TITLE_YEAR.search(title or "") or YEAR.search(f"{title}\n{text}")
        if y:
            d["y"] = next(g for g in y.groups() if g)
        w = warranty(title or "") or warranty(text)
        if w:
            d["w"] = w
        if d:
            NEW[key(url)] = d
    except Exception as e:  # details are extra; prices matter more
        print("details not read", url, repr(e)[:100], flush=True)


def load():
    try:
        with gzip.open(FILE, "rt", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save():
    """A store not read today keeps what we knew about it."""
    if not NEW:
        return
    try:
        all_ = load()
        all_.update(NEW)
        FILE.parent.mkdir(exist_ok=True)
        with gzip.open(FILE, "wt", encoding="utf-8") as f:
            json.dump(all_, f, ensure_ascii=False, separators=(",", ":"))
        print(f"details kept for {len(all_)} shop pages, {len(NEW)} read now", flush=True)
    except Exception as e:  # the prices must still be saved
        print("details not saved", repr(e)[:200], flush=True)


def code(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def model_number(rows):
    """A maker's code that at least two stores write, the same way. One store's own stock code is not a model number."""
    said = collections.defaultdict(dict)  # code -> store -> as written
    for r in rows:
        for word in re.split(r"[\s,;()\[\]|+]+", f'{r["title"]} {r["sku"]}'):
            word = word.strip(".:-_/\"'")
            c = code(word)
            if (len(c) < 5 or not re.search(r"[a-z]", c) or not re.search(r"\d", c) or re.fullmatch(r"a\d{4}", c)  # Apple's A numbers: stores mix them up
                    or re.search(r"[^\x00-\x7f]", word) or MEASURE.fullmatch(c) or re.fullmatch(r"(?i)([a-z]{4,}-){2,}\d+", word) or re.fullmatch(r"\d+(\.\d+)?(gb|tb|mah|ml|mm|cm|inch|hz|rpm|btu|kg|pcs|years?|watt|ton)|(\d+x)+\d+", c)
                    or re.fullmatch(r"(iphone|galaxy|ipad|redmi|wifi|usb|type)\w{0,4}", c)):
                continue
            said[c].setdefault(r["store"], word.upper())
    best = max(said.items(), key=lambda kv: (len(kv[1]), len(kv[0])), default=None)
    if not best or len(best[1]) < 2:
        return ""
    return collections.Counter(best[1].values()).most_common(1)[0][0]


def codes_in(text):
    """Words that look like a maker's code."""
    out = set()
    for word in re.split(r"[\s,;()\[\]|+]+", text):
        c = code(word)
        if (len(c) >= 6 and re.search(r"[a-z]", c) and re.search(r"\d{2}", c) and not re.search(r"[^\x00-\x7f]", word)
                and not re.fullmatch(r"a\d{4}|\d+(gb|tb|mah|ml|mm|cm|inch|hz|rpm|btu|kg|watt)|(iphone|galaxy|ipad|redmi)\w*", c)):
            out.add(c)
    return out


def photo_name(src):
    return code(re.sub(r"\.\w{3,4}$", "", src.split("?")[0].rsplit("/", 1)[-1]))


def sure_photos(model, rows, found):
    """Only photos we can check without looking: the file is named after this product's code,
    or two different stores use the very same named file for it. Everything else is left out."""
    codes = codes_in(" ".join(f'{r["title"]} {r["sku"]}' for r in rows))
    if model:
        codes |= {c for c in [code(re.split(r"[./]", model)[0])] if len(c) >= 6}
    at = collections.defaultdict(set)
    for r, x in found:
        for src in x.get("i", []):
            at[photo_name(src)].add(r["store"])
    out, names = [], set()
    for r, x in found:
        for src in x.get("i", []):
            n = photo_name(src)
            same = len(at[n]) > 1 and len(n) >= 14 and not re.match(r"(image|img|whatsapp|screenshot|untitled|download|photo|picture|product|whitebackground|default|placeholder|noimage)", n)
            if n not in names and (same or any(c in n for c in codes)):
                names.add(n)
                out.append(src)
    return out


def build(site="site"):
    seen = load()
    products = collections.defaultdict(list)
    with open("data/matched.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            products[r["id"]].append(r)
    # one photo on products of different brands is a placeholder or a mistake
    brands = collections.defaultdict(set)
    for rows in products.values():
        for r in rows:
            for src in seen.get(key(r["url"]), {}).get("i", []):
                brands[photo_name(src)].add(rows[0]["brand"])
    # one shop page for several products (sizes) may describe only one of them
    shared = collections.Counter(u for rows in products.values() for u in {key(r["url"]) for r in rows})
    out = collections.defaultdict(dict)
    count = collections.Counter()
    for pid, rows in products.items():
        found = [(r, seen[key(r["url"])]) for r in rows if key(r["url"]) in seen]
        d = {}
        m = model_number(rows)
        if m:
            d["m"] = m
        imgs = [s for s in sure_photos(m, rows, found) if len(brands[photo_name(s)]) < 2]
        if imgs:
            d["i"] = imgs[:4]
        lists = [clean(x.get("p", [])) for r, x in found if shared[key(r["url"])] == 1]
        lists = [p for p in lists if p]
        if lists:
            d["p"] = max(lists, key=lambda p: (len(p), sum(bool(re.search(r"\d", s)) for s in p)))
        years = collections.Counter(x["y"] for _, x in found if x.get("y"))
        if len(years) == 1:  # stores that disagree: better to say ask
            d["y"] = next(iter(years))
        w = {r["store"]: x["w"] for r, x in found if x.get("w")}
        for r in rows:  # some stores put the warranty in the name or size only
            if r["store"] not in w and warranty(r["title"]):
                w[r["store"]] = warranty(r["title"])
        if w:
            d["w"] = w
        if d:
            out[pid[:2]][pid] = d
        count.update(["all"] + list(d))
    folder = pathlib.Path(site) / "d" / "x"
    folder.mkdir(parents=True, exist_ok=True)
    for k, v in out.items():
        (folder / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("details:", dict(count), flush=True)


if __name__ == "__main__":
    build(*sys.argv[1:])
