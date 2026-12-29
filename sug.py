"""Words for the search box: python sug.py site  ->  site/d/sug.json (T, B) and site/d/sugp.json (P)
T: kinds of products   [kind, section, how many]
B: brand + kind        [brand, kind, how many]
P: products to suggest [id, name, picture, price, kind, brand, section name, how many shops]"""
import collections
import json
import pathlib
import re
import sys

d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "site") / "d"
kinds, brands, prods = {}, collections.Counter(), []
words = collections.Counter()  # every word in the product names, for spelling
for f in sorted(d.glob("c-*.json")):
    for p in json.loads(f.read_text(encoding="utf-8")):
        text = re.sub("[أإآ]", "ا", (p["n"] + " " + (p.get("b") or "")).lower()).replace("ة", "ه").replace("ى", "ي")
        words.update(w for w in re.split("[^a-z\u0621-\u064a]+", re.sub("[\u064b-\u0652ـ]", "", text)) if 3 <= len(w) <= 18)
        if not p.get("t") or not p.get("x"):
            continue
        k = kinds.setdefault(p["t"], collections.Counter())
        k[f.stem[2:]] += 1
        if p.get("b") and p["b"].lower() not in ("generic", "other", "no brand", "unbranded"):
            brands[(p["b"], p["t"])] += 1
        prods.append(p)
T = sorted(([k, c.most_common(1)[0][0], sum(c.values())] for k, c in kinds.items()), key=lambda x: -x[2])
B = [[b, k, n] for (b, k), n in brands.most_common(3500) if n >= 3]
# the products most shops sell, plus a few of every brand and kind, so rare words find something too
prods.sort(key=lambda p: (-p["k"], -bool(p.get("g")), -p.get("d", 0)))
P, per = [], collections.Counter()
for p in prods:
    key = (p.get("b"), p["t"])
    if len(P) < 5000 and (p["k"] > 1 and per[key] < 18 or per[key] < 2 and (p.get("b") and brands[key] >= 3)):
        per[key] += 1
        n = p["n"] if len(p["n"]) <= 84 else re.sub(r"\s+\S*$", "", p["n"][:84]) + "…"
        P.append([p["i"], n, p.get("g") or "", p["p"], p["t"], p.get("b") or "", p["c"], p["k"]])
w = lambda n, x: (d / n).write_text(json.dumps(x, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("search suggestions: kinds", len(T), "brands", len(B), "products", len(P), (w("sug.json", {"T": T, "B": B}) + w("sugp.json", P)) // 1024, "KB")

print("spelling words:", w("words.json", [[x, n] for x, n in words.most_common() if n >= 3]) // 1024, "KB")

# the Instagram products travel inside the first file, so their cards need no extra downloads
try:
    ids = re.findall(r'"([0-9a-f]{10})"', re.search(r"^const AD=\[(.*?)\];", (d.parent / "index.html").read_text(encoding="utf-8"), re.M).group(1))
    top = json.loads((d / "top.json").read_text(encoding="utf-8"))
    top["ad"] = {}
    for i in ids:
        f = d / "p" / f"{i[:2]}.json"
        v = json.loads(f.read_text(encoding="utf-8")).get(i) if f.exists() else None
        if v:
            top["ad"][i] = v
    (d / "top.json").write_text(json.dumps(top, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
except (OSError, AttributeError, ValueError) as e:
    print("ad cards not packed:", e)
