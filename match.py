"""Step 2: group the same product across stores, and write the website's data file.

  python match.py data/prices-2026-12-21.csv     -> site/products.json

How matching works (rules, no AI needed to start):
  1. Clean each title: lowercase, drop colours and filler words ("5G", "smartphone", "official"...).
  2. Find the brand ("iPhone" -> Apple, "Galaxy" -> Samsung, "Redmi" -> Xiaomi...).
  3. Two titles are the same product only if ALL of these are equal:
       brand, storage (128GB...), RAM, model numbers (16, S25, 65T6D...),
       model words (Pro, Max, Ultra, Plus, FE...) and accessory words (case, charger...).
     So "iPhone 16" never matches "iPhone 16 Pro", and a phone never matches its case.
  4. The remaining words must overlap at least 60%.
Anything uncertain stays as its own product, so a wrong merge is unlikely; a missed merge
just means the product shows once per store until the rules (or AI matching) improve.
"""
import csv
import json
import re
import sys
import datetime
import pathlib

COLOURS = set("""black white blue silver gray grey gold green pink purple red yellow orange
midnight starlight graphite cream violet lavender mint navy titanium natural desert
ultramarine teal beige bronze copper rose jet""".split())
FILLER = set("""5g 4g lte smartphone smart phone mobile new official warranty dual sim with and
the for - | / + inch in edition version global international original genuine agent ksa""".split())
MODEL_WORDS = {"pro", "max", "ultra", "plus", "mini", "lite", "fe", "slim", "air", "edge", "neo", "note", "fold", "flip", "se"}
ACCESSORY = {"case", "cover", "protector", "glass", "screen", "charger", "cable", "adapter", "strap",
             "band", "holder", "stand", "skin", "pen", "pencil", "keyboard", "mouse", "earbuds",
             "headphones", "powerbank", "bank"}
BRANDS = {
    "apple": "Apple", "iphone": "Apple", "ipad": "Apple", "macbook": "Apple", "airpods": "Apple", "imac": "Apple",
    "samsung": "Samsung", "galaxy": "Samsung", "xiaomi": "Xiaomi", "redmi": "Xiaomi", "poco": "Xiaomi",
    "honor": "Honor", "huawei": "Huawei", "oppo": "Oppo", "vivo": "Vivo", "realme": "Realme",
    "tecno": "Tecno", "infinix": "Infinix", "nokia": "Nokia", "motorola": "Motorola", "moto": "Motorola",
    "google": "Google", "pixel": "Google", "oneplus": "OnePlus", "hp": "HP", "dell": "Dell",
    "lenovo": "Lenovo", "asus": "Asus", "acer": "Acer", "msi": "MSI", "lg": "LG", "sony": "Sony",
    "playstation": "Sony", "ps5": "Sony", "xbox": "Microsoft", "nintendo": "Nintendo", "tcl": "TCL",
    "hisense": "Hisense", "jbl": "JBL", "anker": "Anker", "soundcore": "Anker", "kingston": "Kingston",
    "sandisk": "SanDisk", "logitech": "Logitech", "canon": "Canon", "nikon": "Nikon", "dji": "DJI",
}
SPEC = r"\d+(?:\.\d+)?(hz|in|w|mah|mp|mm|cm|l|kg|rpm|fps|k|v|m|ms)"
DROP_FROM_TOKENS ={"apple", "samsung", "xiaomi"}  # brand names themselves add nothing to matching


def parse(title):
    t = title.lower()
    t = re.sub(r"(\d+)\s*(gb|tb)\b", r"\1\2", t)            # "128 GB" -> "128gb"
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(?:\"|”|''|-?inch)", r"\1in", t)  # 55" -> 55in
    if re.search(r"\d+gb\s*(?:of\s*)?ram", t):        # "12GB RAM"
        ram = set(re.findall(r"(\d+gb)\s*(?:of\s*)?ram", t))
        t = re.sub(r"\d+gb\s*(?:of\s*)?ram", " ", t)
    else:                                              # "RAM 12GB"
        ram = set(re.findall(r"ram\s*(\d+gb)", t))
        t = re.sub(r"ram\s*\d+gb", " ", t)
    words = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", t)
    brand =next((BRANDS[w] for w in words if w in BRANDS), "")
    storage = {w for w in words if re.fullmatch(r"\d+(gb|tb)", w)}
    keep = [w for w in words if w not in COLOURS and w not in FILLER and w not in DROP_FROM_TOKENS
            and w not in storage]
    # model numbers (16, s25, 55p8l); specs like 144hz, 55in, 20w count as words, not model numbers
    nums = {w for w in keep if re.search(r"\d", w) and not re.fullmatch(SPEC, w)}
    model = {w for w in keep if w in MODEL_WORDS}
    acc = {w for w in keep if w in ACCESSORY}
    return {"brand": brand, "storage": storage, "ram": ram, "nums": nums,
            "model": model, "acc": acc, "words": set(keep)}


def same(a, b):
    for k in ("brand", "storage", "nums", "model", "acc"):
        if a[k] != b[k]:
            return False
    if a["ram"] and b["ram"] and a["ram"] != b["ram"]:
        return False
    if not a["nums"]:  # no model number at all: too risky to merge
        return False
    inter, union = len(a["words"] & b["words"]), len(a["words"] | b["words"])
    return union and inter / union >= 0.6


def group(rows):
    groups = []
    for r in rows:
        p = parse(r["title"] + " " + r.get("variant", ""))
        for g in groups:
            if same(g["key"], p) and r["store"] not in {o["store"] for o in g["offers"]}:
                g["offers"].append(r)
                break
        else:
            groups.append({"key": p, "offers": [r]})
    return groups


CATS = [  # first match wins; checked against the cleaned title
    ("Home appliances", {"fridge", "refrigerator", "freezer", "washer", "washing", "dryer", "dishwasher",
                         "oven", "microwave", "cooker", "stove", "hob", "blender", "kettle", "mixer", "fryer",
                         "toaster", "juicer", "grinder", "coffee", "espresso", "vacuum", "iron", "steamer",
                         "heater", "conditioner", "dehumidifier", "purifier", "straightener", "shaver",
                         "trimmer", "epilator", "dispenser", "chopper", "sandwich", "grill"}),
    ("Accessories", ACCESSORY | {"case", "earphones", "airtag", "tracker", "ssd", "hdd", "memory", "microsd", "usb", "hub", "router", "extender", "switch"}),
    ("Tablets & watches", {"ipad", "tab", "tablet", "watch", "band"}),
    ("Phones", {"iphone", "galaxy", "redmi", "poco", "pixel", "honor", "tecno", "infinix", "oppo", "vivo", "realme", "nokia", "moto"}),
    ("Laptops", {"macbook", "laptop", "notebook", "ideapad", "thinkpad", "vivobook", "zenbook", "pavilion", "inspiron", "monitor", "imac"}),
    ("Gaming", {"playstation", "ps5", "ps4", "xbox", "nintendo", "controller", "gaming", "dualsense"}),
    ("TV & audio", {"tv", "qled", "oled", "speaker", "soundbar", "airpods", "headphones", "earbuds", "buds", "flip", "jbl"}),
]


def category(words):
    for name, keys in CATS:
        if words & keys or (name == "Tablets & watches" and any(w.startswith(("watch", "ipad")) for w in words)):
            return name
    return "Other"


def main(csv_path, out="site/list.json"):
    with open(csv_path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["price_jod"]]
    for r in rows:
        r["price_jod"] = float(r["price_jod"])
        r["old_price_jod"] = float(r["old_price_jod"]) if r.get("old_price_jod") else None
        r["in_stock"] = str(r.get("in_stock")).lower() in ("true", "1", "yes")

    from stores import STORES
    today = datetime.date.today()
    site = pathlib.Path(out).parent
    site.mkdir(parents=True, exist_ok=True)
    hist_path = site / "history.json"
    try:
        history = json.loads(hist_path.read_text(encoding="utf-8"))
    except Exception:
        history = {}

    items, offers_by_id = [], {}
    for g in group(rows):
        offers = sorted(g["offers"], key=lambda o: (not o["in_stock"], o["price_jod"]))
        live = [o for o in offers if o["in_stock"]]
        best = (live or offers)[0]
        pid = stable_id(g["key"])
        name = min((o["title"] for o in offers), key=len)
        img = small_image(next((o.get("image") for o in offers if o.get("image")), ""))
        old = best["old_price_jod"] if best["old_price_jod"] and best["old_price_jod"] > best["price_jod"] else None
        prices = [o["price_jod"] for o in live]
        gap = round(max(prices) - min(prices), 2) if len(prices) > 1 else 0
        own = round(old - best["price_jod"], 2) if old else 0
        items.append({"i": pid, "n": name, "b": g["key"]["brand"],
                      "c": category(g["key"]["words"] | g["key"]["acc"]),
                      "p": best["price_jod"], "s": best["store"], "o": old, "g": img,
                      "k": len(offers), "x": bool(live), "d": max(gap, own)})
        offers_by_id[pid] = [[o["store"], o["price_jod"], o["old_price_jod"], o["in_stock"], o["url"], o.get("note", "")]
                             for o in offers]
        # price history: store the lowest in-stock price only when it changes
        if live:
            h = history.setdefault(pid, [])
            day = today.strftime("%Y%m%d")
            if not h or h[-1][1] != best["price_jod"]:
                if h and h[-1][0] == day:
                    h[-1][1] = best["price_jod"]
                else:
                    h.append([day, best["price_jod"]])
            history[pid] = h[-120:]

    items.sort(key=lambda p: (-p["k"], -p["d"]))
    meta = {"updated": today.isoformat(),
            "stores": [{"name": s["name"], "note": s.get("note", "")} for s in STORES if s.get("status") != "off"]}
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    (site / "list.json").write_text(dump({**meta, "items": items}), encoding="utf-8")
    # split offers and history into 16 small files (by first letter of id) so phones load fast
    for ch in "0123456789abcdef":
        (site / f"offers-{ch}.json").write_text(dump({k: v for k, v in offers_by_id.items() if k[0] == ch}), encoding="utf-8")
        (site / f"history-{ch}.json").write_text(dump({k: v for k, v in history.items() if k[0] == ch}), encoding="utf-8")
    hist_path.write_text(dump(history), encoding="utf-8")
    multi = sum(1 for p in items if p["k"] > 1)
    print(f"{len(rows)} prices -> {len(items)} products ({multi} found in 2+ stores) -> {site}/list.json")


def stable_id(key):
    """Same product -> same id every day, so price history lines up."""
    import hashlib
    parts = [key["brand"], " ".join(sorted(key["storage"])), " ".join(sorted(key["ram"])),
             " ".join(sorted(key["nums"])), " ".join(sorted(key["model"])), " ".join(sorted(key["acc"])),
             " ".join(sorted(key["words"]))]
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:10]


def small_image(url):
    """Ask Shopify's image server for a 400px version (much lighter on phones)."""
    if "cdn.shopify.com" in url or "/cdn/shop/" in url:
        return url + ("&" if "?" in url else "?") + "width=400"
    return url


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else sorted(pathlib.Path("data").glob("prices-*.csv"))[-1]
    main(src, *(sys.argv[2:3]))
