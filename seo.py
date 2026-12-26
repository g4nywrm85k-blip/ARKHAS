"""Step 3: pages Google can read. The main site is one page, so Google could only ever list the front page.

  python seo.py      -> site/ar/..., site/en/..., site/sitemap.xml

  /ar/p/<id>/ and /en/p/<id>/        a product sold by 2+ stores: every price, cheapest first
  /ar/<type>/ and /ar/<type>/<brand>/  "phones", "phones/samsung": the products of one type (and brand)
Same prices as the main site, written fresh every night. Product ids stay the same, so the addresses do too.
"""
import collections
import datetime
import html
import json
import pathlib
import re
import shutil
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

ROOT = "https://habibideal.com"
SITE = pathlib.Path("site")
MIN_BRAND = 12  # a brand gets its own page only when there is enough on it
MAX_LIST = 60
MAX_PAGES = 12000
E = lambda v: html.escape(str(v or ""), quote=True)
# the small copy of a picture that the shop itself offers; the same list is in index.html (SMALL)
SMALL = {"media.action.jo": (r"(media\.action\.jo/)(?!cdn-cgi)", r"\1cdn-cgi/image/w=300,f=webp,q=70,fit=cover/"), "images.gts.jo": (r"-1000x700(\.\w+)$", r"-550x400\1"),
         "os-jo.com": (r"-1200x1200(\.\w+)$", r"-400x400\1"), "www.shalati.com": (r"-1200x1200(\.\w+)$", r"-520x520\1"), "www.ikea.com": (r"_s5\.", "_s4."),
         "media.ayyadpc.com": (r"(?i)\.(png|jpe?g|webp)$", "-640w.webp"), "newtonstores.com": ("image_1920", "image_512"), "lh3.googleusercontent.com": ("=s1000$", "=s400"),
         "files.cdn-files-a.com": ("/normal_", "/400_"), "static.s123-cdn-static-d.com": ("/normal_", "/400_"),
         **{h: (r"^(?!.*-\d+x\d+\.\w+$)(.*?)(?:-scaled)?(\.\w+)$", rf"\1-{n}x{n}\2") for h, n in
            {"iservicejo.com": 300, "www.youcamjor.com": 430, "wetechjo.com": 300, "pccircle.com": 600, "theoutfit.me": 600, "bashitidepot.com": 600}.items()}}


def small(u):
    r = SMALL.get(urlsplit(u or "").netloc)
    return re.sub(r[0], r[1], u, count=1, flags=re.A) if r else u


def names():
    """English and Arabic names of the product types, from the main page so they are written only once."""
    s = (SITE / "index.html").read_text(encoding="utf-8")
    ar = dict(re.findall(r'"((?:[^"\\]|\\.)*)":"((?:[^"\\]|\\.)*)"', s[s.index("const AR={"):s.index("const RTL=")]))
    kn = dict(re.findall(r'(\w+):"([^"]+)"', s[s.index("const KN={"):s.index("const gbName=")]))
    return ar, kn


def jd(v, ar):
    v = float(v)
    n = f"{v:,.0f}" if v == int(v) else f"{v:,.2f}"
    return f"{n} دينار" if ar else f"{n} JOD"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def short(s, n=62):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" -–,|/(&+")


def out(u):
    """Store link that says the visitor came from us, as on the main site."""
    p = urlsplit(u)
    if p.scheme != "https":
        return ""
    q = parse_qsl(p.query, keep_blank_values=True) + [("utm_source", "habibideal"), ("utm_medium", "price_comparison")]
    return urlunsplit((p.scheme, p.netloc, quote(p.path, safe="/%:@!$&'()*+,;=~-._"), urlencode(q), ""))


def stores_word(n, ar):
    if not ar:
        return f"{n} store" + ("s" if n > 1 else "")
    return "متجر واحد" if n == 1 else "متجرين" if n == 2 else f"{n} متاجر" if n <= 10 else f"{n} متجر"


CSS = """:root{--y:#ffd23f;--o:#d9430c;--k:#141109;--bg:#fffbea;--card:#fff;--mut:#6b6350;--line:#eadfb8}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--k);font:16px/1.55 Rubik,system-ui,sans-serif}a{color:inherit}
:focus-visible{outline:3px solid var(--o);outline-offset:2px}
.w{max-width:960px;margin:0 auto;padding:0 max(4vw,16px)}header{background:var(--k);color:#fff}header .w{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;padding-block:12px}
.logo{display:flex;align-items:center;gap:8px;font-weight:900;font-size:21px;text-decoration:none}.logo img{width:36px;height:36px;border-radius:9px}
header form{flex:1 1 240px;display:flex;border-radius:12px;overflow:hidden;background:#fff}header input{flex:1;min-width:0;border:0;padding:0 14px;min-height:44px;font:inherit}header button{border:0;background:var(--y);font:inherit;font-weight:800;padding:0 16px}
.lg{padding:10px;font-weight:700}main.w{padding-block:18px 40px}nav.b{font-size:14px;color:var(--mut);margin-bottom:14px}nav.b a{padding:6px 0;display:inline-block}
h1{font-size:clamp(23px,4.4vw,34px);font-weight:900;line-height:1.2;margin:0 0 10px;text-wrap:balance}h2{font-size:22px;font-weight:900;margin:32px 0 12px}
.top{display:grid;grid-template-columns:minmax(0,240px) minmax(0,1fr);gap:22px;align-items:start}.ph{background:#fff;border:2px solid var(--k);border-radius:16px;padding:10px;aspect-ratio:1}.ph img{width:100%;height:100%;object-fit:contain}
.big{font-size:40px;font-weight:900;line-height:1.1}.btn{display:inline-block;background:var(--o);color:#fff;font-weight:800;text-decoration:none;border-radius:12px;padding:12px 20px;margin-top:12px}
table{width:100%;border-collapse:collapse;background:#fff;border:2px solid var(--k)}th,td{padding:11px 10px;border-bottom:1px solid var(--line);text-align:start}th{font-size:14px;color:var(--mut)}td.p{font-weight:900;white-space:nowrap}
.m{color:var(--mut);font-size:14px}ul.g{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:10px}
.g a{display:flex;gap:12px;align-items:center;height:100%;background:#fff;border:2px solid var(--k);border-radius:14px;padding:10px;text-decoration:none}.g img{width:62px;height:62px;object-fit:contain;flex:none}.g span{min-width:0}.g b{display:block;font-size:15px;line-height:1.3;font-weight:600;unicode-bidi:plaintext;overflow-wrap:anywhere}.g strong{font-size:18px}
.t{display:flex;flex-wrap:wrap;gap:8px}.t a{border:2px solid var(--k);border-radius:99px;padding:8px 14px;background:#fff;text-decoration:none;font-weight:600}
footer{background:var(--k);color:#fff;padding:22px 0;font-size:14px}@media(max-width:560px){.top{grid-template-columns:1fr}.ph{max-width:220px}td,th{padding:10px 7px}}"""


def page(path, ar, title, desc, body, ld, img=""):
    lang, other = ("ar", "en") if ar else ("en", "ar")
    url = f"{ROOT}/{lang}/{path}"
    doc = f"""<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if ar else 'ltr'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="ar" href="{ROOT}/ar/{path}"><link rel="alternate" hreflang="en" href="{ROOT}/en/{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{E(img or ROOT + '/logo.png')}">
<link rel="icon" type="image/svg+xml" href="/logo.svg"><link rel="apple-touch-icon" href="/app-180.png"><link rel="manifest" href="/app.webmanifest"><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;600;800;900&display=swap" rel="stylesheet"><link rel="stylesheet" href="/pages.css">
<script>try{{localStorage.setItem("hd-lang","{lang}")}}catch(e){{}}</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script></head><body>
<header><div class="w"><a class="logo" href="/"><img src="/logo.svg" alt="">Habibi Deals</a><form action="/"><input name="q" type="search" aria-label="{'ابحث عن منتج' if ar else 'Search products'}" placeholder="{'ابحث عن أي منتج' if ar else 'Search any product'}"><button>{'بحث' if ar else 'Search'}</button></form><a class="lg" href="/{other}/{path}" hreflang="{other}" lang="{other}">{'English' if ar else 'عربي'}</a></div></header>
<main class="w">{body}</main>
<footer><div class="w">{'الأسعار من مواقع المتاجر وبتتحدث كل يوم. تأكد من السعر النهائي عند المتجر قبل ما تشتري.' if ar else 'Prices come from store websites and update every day. Check the final price at the store before you buy.'}<br>{'منعدّ الزيارات ومنستخدم Microsoft Clarity لنشوف كيف بتنستعمل الصفحات، بدون كوكيز وبدون ما نعرف مين إنت.' if ar else 'We count visits and use Microsoft Clarity to see how pages are used, without cookies and never who you are.'}</div></footer>
<script>if(/habibideal\\.com$/.test(location.hostname)){{window.clarity=window.clarity||function(){{(window.clarity.q=window.clarity.q||[]).push(arguments)}};var c=document.createElement("script");c.async=1;c.src="https://www.clarity.ms/tag/zz6s0udvft";document.head.appendChild(c)}}</script><script src="/habib.js?13" defer></script></body></html>"""
    f = SITE / lang / path / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8")


def crumbs(ar, trail):
    lang = "ar" if ar else "en"
    trail = [("كل الأقسام" if ar else "All categories", "")] + trail
    h = '<nav class="b">' + " › ".join(f'<a href="/{lang}/{p}">{E(n)}</a>' for n, p in trail) + "</nav>"
    ld = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{ROOT}/{lang}/{p}"} for i, (n, p) in enumerate(trail)]}
    return h, ld


def main():
    data = json.loads(pathlib.Path("data/list.json").read_text(encoding="utf-8"))
    items, updated = data["items"], data["updated"]
    more = json.loads(pathlib.Path("data/offers.json").read_text(encoding="utf-8"))
    offers, hist = more["offers"], more["history"]
    AR, KN = names()
    AR["Storage"] = "وحدات تخزين"  # on the main page the same word is the filter for GB
    for lang in ("ar", "en"):
        shutil.rmtree(SITE / lang, ignore_errors=True)
    (SITE / "pages.css").write_text(CSS, encoding="utf-8")
    d = datetime.date.fromisoformat(updated)
    has = {p["i"] for p in items if p["x"] and len(offers.get(p["i"], [])) > 1}
    # Google reads a new site slowly, and the whole site must stay under 1 GB: the most compared products get a page
    if len(has) > MAX_PAGES:
        has = {p["i"] for p in sorted((p for p in items if p["i"] in has), key=lambda p: (-p["k"], -p["d"], p["i"]))[:MAX_PAGES]}
    of = collections.defaultdict(list)
    for p in items:
        if p["x"] and p["t"] in KN:
            of[p["t"]].append(p)
    brands = {k: {b: [p for p in v if p["b"] == b] for b, n in collections.Counter(p["b"] for p in v if slug(p["b"])).most_common() if n >= MIN_BRAND} for k, v in of.items()}
    kslug = {k: slug(KN[k].replace("&", "and")) for k in of}
    assert len(set(kslug.values())) == len(kslug)
    urls = []

    def card(p, ar):
        lang = "ar" if ar else "en"
        href = f"/{lang}/p/{p['i']}/" if p["i"] in has else f"/#p-{p['i']}"
        im = f'<img src="{E(small(p["g"]))}" data-u="{E(p["g"])}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="if(this.dataset.u){{this.src=this.dataset.u;delete this.dataset.u}}else this.remove()">' if (p["g"] or "").startswith("https://") else ""
        return f'<li><a href="{href}">{im}<span><b>{E(short(p["n"], 90))}</b><strong>{jd(p["p"], ar)}</strong> <span class="m">{"عند" if ar else "at"} <bdi>{E(p["s"])}</bdi>{" · " + stores_word(p["k"], ar) if p["k"] > 1 else ""}</span></span></a></li>'

    rank = lambda v: sorted(v, key=lambda p: (-p["k"], -p["d"], p["i"]))
    for k in of:
        for b, v in [("", of[k])] + list(brands[k].items()):
            v = rank(v)
            path = f"{kslug[k]}/" + (f"{slug(b)}/" if b else "")
            low = min(p["p"] for p in v)
            for ar in (True, False):
                kn = AR.get(KN[k], KN[k]) if ar else KN[k]
                nm = f"{kn} {b}".strip() if ar else f"{b} {kn}".strip() if b else kn
                h1 = f"أسعار {nm} في الأردن" if ar else f"{nm} prices in Jordan"
                sh = {p["s"] for p in v}
                intro = (f"{len(v):,} منتج، الأسعار من {jd(low, ar)}. منقارن المتاجر الأردنية كل يوم ومنعرضلك الأرخص." if ar
                         else f"{len(v):,} products, from {jd(low, ar)}. We compare stores in Jordan every day and show the cheapest.")
                bc, ld = crumbs(ar, [(kn, f"{kslug[k]}/")] + ([(b, path)] if b else []))
                body = f"{bc}<h1>{E(h1)}</h1><p>{E(intro)} <span class=\"m\">{'آخر تحديث' if ar else 'Updated'} {updated}</span></p>"
                if not b and brands[k]:
                    body += f'<div class="t">' + "".join(f'<a href="/{"ar" if ar else "en"}/{kslug[k]}/{slug(x)}/">{E(x)}</a>' for x in list(brands[k])[:30]) + "</div><br>"
                body += '<ul class="g">' + "".join(card(p, ar) for p in v[:MAX_LIST]) + "</ul>"
                page(path, ar, f"{h1} | " + ("حبيبي ديلز" if ar else "Habibi Deals"), f"{h1}: {intro}", body, {"@context": "https://schema.org", "@graph": [ld]})
            urls.append((path, updated))

    near = {(k, b): rank([p for p in v if p["i"] in has]) for k in of for b, v in [("", of[k])] + list(brands[k].items())}
    for p in items:
        i = p["i"]
        if i not in has or p["t"] not in KN:
            continue
        os = offers[i]
        live = [o for o in os if o[3]]
        lo, hi = live[0][1], max(o[1] for o in live)
        k, b, path = p["t"], p["b"], f"p/{i}/"
        name, sname = p["n"], short(p["n"])
        img = p["g"] if (p["g"] or "").startswith("https://") else ""
        h = hist.get(i, [])
        rel = [x for x in near.get((k, b)) or near[(k, "")] if x["i"] != i][:5]
        for ar in (True, False):
            kn = AR.get(KN[k], KN[k]) if ar else KN[k]
            trail = [(kn, f"{kslug[k]}/")] + ([(b, f"{kslug[k]}/{slug(b)}/")] if b in brands[k] else [])
            bc, ld = crumbs(ar, trail + [(sname, path)])
            shop = live[0][0]
            title = f"سعر {sname} في الأردن" if ar else f"{sname} price in Jordan"
            desc = (f"أرخص سعر {jd(lo, ar)} عند {shop}. قارن السعر عند {stores_word(len(os), ar)} في الأردن، بتحديث يومي." if ar
                    else f"Cheapest: {jd(lo, ar)} at {shop}. Compare the price at {stores_word(len(os), ar)} in Jordan, updated daily.")
            rows = "".join(f'<tr><td><bdi>{E(o[0])}</bdi>{"<div class=m>" + E(AR.get(o[5], o[5]) if ar else o[5]) + "</div>" if o[5] else ""}</td><td class="p">{jd(o[1], ar)}</td><td>{("متوفر" if ar else "In stock") if o[3] else ("غير متوفر" if ar else "Out of stock")}</td><td><a href="{E(out(o[4]))}" rel="noopener nofollow" target="_blank">{"للمتجر" if ar else "Go to store"}</a></td></tr>' for o in os)
            save = ""
            if hi > lo:
                save = f"<p>{'الفرق بين أرخص وأغلى متجر' if ar else 'Difference between the cheapest and the most expensive store'}: <b>{jd(round(hi - lo, 2), ar)}</b></p>"
            past = ""
            if len(h) > 1:
                m = min(h, key=lambda x: x[1])
                past = f"<p class=m>{'أقل سعر سجلناه' if ar else 'Lowest price we have seen'}: {jd(m[1], ar)} ({m[0][:4]}-{m[0][4:6]}-{m[0][6:]})</p>"
            body = f"""{bc}<h1>{E(f"سعر {name} في الأردن" if ar else f"{name} price in Jordan")}</h1>
<div class="top">{f'<div class="ph"><img src="{E(img)}" alt="{E(name)}" referrerpolicy="no-referrer" onerror="this.parentNode.remove()"></div>' if img else ''}<div><div class="m">{'أرخص سعر اليوم' if ar else 'Cheapest today'}</div><div class="big">{jd(lo, ar)}</div><div>{'عند' if ar else 'at'} <b><bdi>{E(shop)}</bdi></b> · {stores_word(len(os), ar)}</div>{save}{past}<a class="btn" href="{E(out(live[0][4]))}" rel="noopener nofollow" target="_blank">{'اشتري من' if ar else 'Buy at'} <bdi>{E(shop)}</bdi></a><p><a href="/#p-{i}">{'شوف رسم تاريخ السعر' if ar else 'See the price history chart'}</a></p></div></div>
<h2>{'الأسعار في متاجر الأردن' if ar else 'Prices at stores in Jordan'}</h2><table><thead><tr><th>{'المتجر' if ar else 'Store'}</th><th>{'السعر' if ar else 'Price'}</th><th>{'التوفر' if ar else 'Stock'}</th><th></th></tr></thead><tbody>{rows}</tbody></table><p class="m">{'آخر تحديث' if ar else 'Updated'} {updated}</p>"""
            if rel:
                body += f"<h2>{'منتجات مشابهة' if ar else 'Similar products'}</h2><ul class=\"g\">" + "".join(card(x, ar) for x in rel) + "</ul>"
            product = {"@type": "Product", "name": name, "offers": {"@type": "AggregateOffer", "priceCurrency": "JOD", "lowPrice": lo, "highPrice": hi, "offerCount": len(live), "availability": "https://schema.org/InStock"}}
            if img:
                product["image"] = img
            if b:
                product["brand"] = {"@type": "Brand", "name": b}
            page(path, ar, title, desc, body, {"@context": "https://schema.org", "@graph": [product, ld]}, img)
        last = h[-1][0] if h else ""
        urls.append((path, f"{last[:4]}-{last[4:6]}-{last[6:]}" if len(last) == 8 else updated))

    # a page per store, the list of stores, and this week's price drops
    top = json.loads((SITE / "d" / "top.json").read_text(encoding="utf-8"))
    drops = json.loads(pathlib.Path("data/drops.json").read_text(encoding="utf-8"))
    shops = [s for s in top["stores"] if s["n"]]
    said = json.loads((SITE / "reviews.json").read_text(encoding="utf-8"))
    for s in shops:
        m = json.loads((SITE / "d" / "s" / f"{s['slug']}.json").read_text(encoding="utf-8"))
        for ar in (True, False):
            h1 = f"أسعار {s['name']} في الأردن" if ar else f"{s['name']} prices in Jordan"
            intro = (f"{m['n']:,} منتج متوفر" + (f"، منها {m['wins']:,} بأرخص سعر من بين المتاجر اللي منقارنها" if m["wins"] else "") + ". منقارن أسعاره مع باقي المتاجر كل يوم." if ar
                     else f"{m['n']:,} products in stock" + (f", {m['wins']:,} of them cheaper or equal to every other store we compare" if m["wins"] else "") + ". We compare its prices with other stores every day.")
            bc, ld = crumbs(ar, [("المتاجر" if ar else "Stores", "stores/"), (s["name"], f"stores/{s['slug']}/")])
            body = f'{bc}<h1>{E(h1)}</h1><p>{E(intro)}</p><p><a class="btn" href="/#s-{s["slug"]}">{"كل منتجات المتجر والتقييمات" if ar else "All its products and reviews"}</a></p>'
            body += "".join(f'<p><b>{x["r"]}/5</b> {E(x["t"])} <span class="m">{E(x["n"])}, {E(x["d"])}</span></p>' for x in said.get(s["slug"], [])[:10])
            body += '<ul class="g">' + "".join(card(p, ar) for p in m["items"][:MAX_LIST]) + "</ul>"
            page(f"stores/{s['slug']}/", ar, f"{h1} | " + ("حبيبي ديلز" if ar else "Habibi Deals"), f"{h1}: {intro}", body, {"@context": "https://schema.org", "@graph": [ld]})
        urls.append((f"stores/{s['slug']}/", updated))
    for ar in (True, False):
        lang = "ar" if ar else "en"
        h1 = "المتاجر اللي منقارنها في الأردن" if ar else "Stores we compare in Jordan"
        intro = f"{len(shops)} متجر أردني، والأسعار بتتحدث كل يوم." if ar else f"{len(shops)} stores in Jordan, with prices updated every day."
        bc, ld = crumbs(ar, [("المتاجر" if ar else "Stores", "stores/")])
        body = f"{bc}<h1>{h1}</h1><p>{intro}</p><div class=\"t\">" + "".join(f'<a href="/{lang}/stores/{s["slug"]}/"><bdi>{E(s["name"])}</bdi></a>' for s in shops) + f'</div><p><a class="btn" href="/#sell">{"أضف متجرك" if ar else "Add your store"}</a></p>'
        page("stores/", ar, f"{h1} | " + ("حبيبي ديلز" if ar else "Habibi Deals"), f"{h1}. {intro}", body, {"@context": "https://schema.org", "@graph": [ld]})
        h1 = "لقطات الأسبوع في الأردن" if ar else "Price drops this week in Jordan"
        intro = "منقارن سعر كل متجر مع سعره قبل أسبوع. هاي المنتجات نزل سعرها فعلاً." if ar else "We compare each store's price with its own price a week ago. These products really got cheaper."
        bc, ld = crumbs(ar, [("لقطات الأسبوع" if ar else "Price drops", "price-drops/")])
        rows = "".join(f'<li><a href="/#p-{p["i"]}">' + (f'<img src="{E(small(p["g"]))}" data-u="{E(p["g"])}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="if(this.dataset.u){{this.src=this.dataset.u;delete this.dataset.u}}else this.remove()">' if (p["g"] or "").startswith("https://") else "") + f'<span><b>{E(short(p["n"], 90))}</b><strong>{jd(p["p"], ar)}</strong> <s class="m">{jd(p["q"], ar)}</s> <span class="m">{"عند" if ar else "at"} <bdi>{E(p["s"])}</bdi></span></span></a></li>' for p in drops[:120])
        body = f"{bc}<h1>{h1}</h1><p>{intro}</p>" + (f'<ul class="g">{rows}</ul>' if rows else f"<p>{'ما في نزول كبير حالياً. ارجع بكرا.' if ar else 'No big drops right now. Check back tomorrow.'}</p>")
        page("price-drops/", ar, f"{h1} | " + ("حبيبي ديلز" if ar else "Habibi Deals"), f"{h1}. {intro}", body, {"@context": "https://schema.org", "@graph": [ld]})
        wed = json.loads((SITE / "d" / "newlyweds.json").read_text(encoding="utf-8"))
        rows = [r for g in wed for r in g["items"]]
        if rows:
            lo, hi = (round(sum(x)) for x in (((r["p"]["p"]) for r in rows), ((r["hi"]) for r in rows)))
            h1 = "قائمة العرسان: أجهزة البيت الجديد بأرخص سعر في الأردن" if ar else "Newlywed home list: every appliance at the cheapest price in Jordan"
            intro = f"{len(rows)} غرض للبيت الجديد. من أرخص المتاجر {lo:,} دينار، ومن أغلاها {hi:,} دينار. الأسعار بتتحدث كل يوم." if ar else f"{len(rows)} things for the new home: {lo:,} JOD at the cheapest stores, {hi:,} JOD at the most expensive. Prices are updated every day."
            bc, ld = crumbs(ar, [("قائمة العرسان" if ar else "Newlywed list", "newlyweds/")])
            body = f'{bc}<h1>{h1}</h1><p>{intro}</p><p><a class="btn" href="/#newlyweds">{"افتح القائمة واختار اللي بدك إياه" if ar else "Open the list and pick what you need"}</a></p>'
            for g in wed:
                body += f'<h2>{E(g["ar"] if ar else g["en"])}</h2><ul class="g">' + "".join(card(r["p"], ar) for r in g["items"]) + "</ul>"
            page("newlyweds/", ar, f"{h1} | " + ("حبيبي ديلز" if ar else "Habibi Deals"), intro, body, {"@context": "https://schema.org", "@graph": [ld]})
    urls += [("stores/", updated), ("price-drops/", updated), ("newlyweds/", updated)]

    for ar in (True, False):
        lang = "ar" if ar else "en"
        order = sorted(of, key=lambda k: -len(of[k]))
        h1 = "مقارنة الأسعار في الأردن" if ar else "Compare prices in Jordan"
        intro = f"منقارن {len(items):,} منتج من {len(data['stores'])} متجر أردني كل يوم." if ar else f"We compare {len(items):,} products from {len(data['stores'])} stores in Jordan every day."
        body = f"<h1>{h1}</h1><p>{intro}</p>" + f'<div class="t"><a href="/{lang}/price-drops/">{"لقطات الأسبوع" if ar else "Price drops this week"}</a><a href="/{lang}/stores/">{"المتاجر" if ar else "Stores"}</a></div>'
        body += "<h2>" + ("الأقسام" if ar else "Categories") + '</h2><div class="t">' + "".join(f'<a href="/{lang}/{kslug[k]}/">{E(AR.get(KN[k], KN[k]) if ar else KN[k])}</a>' for k in order) + "</div>"
        body += "<h2>" + ("أكثر المنتجات مقارنة" if ar else "Most compared products") + '</h2><ul class="g">' + "".join(card(p, ar) for p in rank([p for p in items if p["i"] in has])[:60]) + "</ul>"
        page("", ar, f"{h1} | " + ("حبيبي ديلز" if ar else "Habibi Deals"), f"{h1}. {intro}", body, {"@context": "https://schema.org", "@graph": [crumbs(ar, [])[1]]})
    urls.append(("", updated))
    alt = lambda p: "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{ROOT}/{l}/{p}"/>' for l in ("ar", "en"))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
           f"<url><loc>{ROOT}/</loc><lastmod>{updated}</lastmod></url>"]
    xml += [f"<url><loc>{ROOT}/{l}/{p}</loc><lastmod>{m}</lastmod>{alt(p)}</url>" for p, m in urls for l in ("ar", "en")]
    assert len(xml) < 50000  # Google's limit for one sitemap
    (SITE / "sitemap.xml").write_text("\n".join(xml) + "\n</urlset>\n", encoding="utf-8")
    print(f"{len(urls) * 2} pages for Google: {len(has)} products and {len(urls) - len(has)} lists, in Arabic and English")


if __name__ == "__main__":
    main()
