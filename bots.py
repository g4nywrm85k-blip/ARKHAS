"""The four bots. Each returns a list of rows:
{store, title, variant, sku, price_jod, old_price_jod, in_stock, url, category}
"""
import json
import re
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
PAUSE = 1.5  # seconds between requests, to be polite to the stores


def _num(v):
    """Turn '1,169.000 JOD' or '619.000' into 1169.0 / 619.0."""
    if v in (None, ""):
        return None
    m = re.search(r"\d[\d,]*\.?\d*", str(v))
    return float(m.group().replace(",", "")) if m else None


def _img(card, base):
    """First product image inside an HTML card (handles lazy-loaded images)."""
    i = card.select_one("img")
    if not i:
        return ""
    src = i.get("data-lazyloadsrc") or i.get("data-src") or i.get("src") or ""
    return src if src.startswith("http") else (base + src if src.startswith("/") else "")


# ---------- Shopify (Xmart, Cart, SmartBuy) ----------
def shopify(store):
    rows, page = [], 1
    while True:
        r = requests.get(f"{store['base']}/products.json",
                         params={"limit": 250, "page": page}, headers=HEADERS, timeout=30)
        if r.status_code == 400:  # Shopify stops at page 100; keep what we have
            break
        r.raise_for_status()
        products = r.json().get("products", [])
        if not products:
            break
        for p in products:
            many = len(p.get("variants", [])) > 1
            for v in p.get("variants", []):
                rows.append({
                    "store": store["name"],
                    "title": p.get("title", "").strip(),
                    "variant": "" if v.get("title") == "Default Title" else v.get("title", ""),
                    "sku": v.get("sku") or "",
                    "price_jod": _num(v.get("price")),
                    "old_price_jod": _num(v.get("compare_at_price")),
                    "in_stock": bool(v.get("available", True)),
                    # open the page on this exact size/colour, so the shopper sees this price
                    "url": f"{store['base']}/products/{p.get('handle')}" + (f"?variant={v['id']}" if many and v.get("id") else ""),
                    "category": p.get("product_type", ""),
                    "image": (p.get("images") or [{}])[0].get("src", ""),
                })
        page += 1
        time.sleep(PAUSE)
    return rows


# ---------- WooCommerce (Leaders Center) ----------
def woocommerce(store):
    rows, page = [], 1
    while True:
        r = requests.get(f"{store['base']}/wp-json/wc/store/v1/products",
                         params={"per_page": 100, "page": page, "lang": "en"}, headers=HEADERS, timeout=30)
        if r.status_code == 400:  # past the last page
            break
        r.raise_for_status()
        items = r.json()
        if not items:
            break
        for p in items:
            pr = p.get("prices", {})
            div = 10 ** int(pr.get("currency_minor_unit", 3))
            price = int(pr["price"]) / div if pr.get("price") else None
            old = int(pr["regular_price"]) / div if pr.get("regular_price") else None
            rows.append({
                "store": store["name"],
                "title": BeautifulSoup(p.get("name", ""), "html.parser").get_text().strip(),
                "variant": "",
                "sku": p.get("sku", ""),
                "price_jod": price,
                "old_price_jod": old if old and price and old > price else None,
                "in_stock": bool(p.get("is_in_stock", True)),
                "url": p.get("permalink", ""),
                "category": ", ".join(c.get("name", "") for c in p.get("categories", [])),
                "image": (p.get("images") or [{}])[0].get("src", ""),
            })
        page += 1
        time.sleep(PAUSE)
    return rows


# ---------- nopCommerce (Zain, Orange) ----------
NOP_JS = re.compile(
    r'Name:"(?P<name>[^"]{3,200})",(?:(?!Name:")[\s\S]){0,400}?SeName:"(?P<slug>[^"]+)"'
    r'(?:(?!Name:")[\s\S]){0,400}?ProductPrice:\{OldPrice:(?:null|"(?P<old>[^"]*)"),Price:"(?P<price>[^"]+)"')

def nopcommerce(store):
    rows = []
    for path in store["pages"]:
        page = 1
        while True:
            r = requests.get(f"{store['base']}{path}", params={"pagenumber": page, "pagesize": 48},
                             headers=HEADERS, timeout=30)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            cards = soup.select(".product-item")
            if not cards:
                # Zain draws its cards with script; the data sits in the page as JS objects.
                for m in NOP_JS.finditer(r.text):
                    url = f"{store['base']}/en/{m['slug']}"
                    if any(x["url"] == url for x in rows):
                        continue
                    img = re.search(r'ImageUrl:"([^"]+)"', r.text[m.start():m.end() + 1500])
                    rows.append({"store": store["name"], "title": m["name"], "variant": "", "sku": "",
                                 "price_jod": _num(m["price"]), "old_price_jod": _num(m["old"]),
                                 "in_stock": True, "url": url,
                                 "category": path.strip("/").split("/")[-1],
                                 "image": img.group(1) if img else ""})
                break
            new = 0
            for c in cards:
                a = c.select_one(".product-title a")
                price = c.select_one(".actual-price")
                old = c.select_one(".old-price")
                if not (a and price):
                    continue
                url = store["base"] + a.get("href", "")
                if any(x["url"] == url for x in rows):
                    continue
                new += 1
                rows.append({
                    "store": store["name"],
                    "title": a.get_text(strip=True),
                    "variant": "", "sku": "",
                    # Orange also shows a monthly figure; .actual-price is the cash price.
                    "price_jod": _num(price.get_text()),
                    "old_price_jod": _num(old.get_text()) if old else None,
                    "in_stock": "out of stock" not in c.get_text(" ").lower(),
                    "url": url, "category": path.strip("/").split("/")[-1],
                    "image": _img(c, store["base"]),
                })
            if new == 0:
                break
            page += 1
            time.sleep(PAUSE)
    return rows


# ---------- Browser bot (Samsung, Carrefour, Talabat Mart, Ubuy) ----------
# Runs inside the page: for every link, climb up to the smallest box that shows a JOD price,
# then take the longest non-price line as the title. Works without store-specific selectors.
CARD_JS = r"""
() => {
  const re = /(?:JOD|JD|د\.أ|دينار)\s*[\d,]+(?:\.\d+)?|[\d,]+(?:\.\d+)?\s*(?:JOD|JD|د\.أ|دينار)/i;
  const out = [], seen = new Set();
  for (const a of document.querySelectorAll('a[href]')) {
    let el = a, txt = '';
    for (let i = 0; i < 6 && el; i++) { txt = el.innerText || ''; if (re.test(txt)) break; el = el.parentElement; }
    if (!el || !re.test(txt) || txt.length > 700 || seen.has(el)) continue;
    seen.add(el);
    const lines = txt.split('\n').map(s => s.trim()).filter(Boolean);
    const priceLines = lines.filter(l => re.test(l) && !/month|شهر/i.test(l));
    const title = lines.filter(l => !re.test(l) && !/^[\d.,%\s+-]+$/.test(l) && l.length > 6)
                       .sort((x, y) => y.length - x.length)[0];
    const im = el.querySelector('img');
    const img = im ? (im.currentSrc || im.src || im.dataset.src || '') : '';
    if (title && priceLines.length) out.push({title, prices: priceLines, href: a.href, img,
                                              oos: /out of stock|غير متوفر|نفذ/i.test(txt)});
  }
  return out;
}
"""


def browser(store):
    from playwright.sync_api import sync_playwright
    rows = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(user_agent=HEADERS["User-Agent"], locale="en-US")
        for path in store["pages"]:
            pg.goto(store["base"] + path, wait_until="domcontentloaded", timeout=90000)
            pg.wait_for_timeout(6000)  # let prices load
            for _ in range(10):  # scroll to load more cards
                pg.mouse.wheel(0, 4000)
                pg.wait_for_timeout(900)
            for c in pg.evaluate(CARD_JS):
                nums = [n for n in (_num(p) for p in c["prices"]) if n]
                if not nums or any(x["url"] == c["href"] for x in rows):
                    continue
                low, high = min(nums), max(nums)
                rows.append({
                    "store": store["name"], "title": c["title"], "variant": "", "sku": "",
                    "price_jod": low, "old_price_jod": high if high > low else None,
                    "in_stock": not c["oos"], "url": c["href"],
                    "category": path.strip("/").split("/")[-1],
                    "image": c["img"] if c["img"].startswith("http") else "",
                })
            time.sleep(PAUSE)
        b.close()
    return rows


# ---------- Samsung Jordan (samsung.com/levant) ----------
# Each product card has a link named "Galaxy S26 Ultra. SM-S948BZVIMEA", the chosen storage, and "999.00 JD".
SAMSUNG_JS = r"""
() => {
  const nameOf = a => (a.getAttribute('aria-label') || a.title || a.innerText || '').trim();
  const RX = /^(.{4,160}?)[.\s]+([A-Z]{2}[A-Z0-9\-\/]{7,})$/;
  const skuOf = a => (nameOf(a).match(RX) || [])[2];
  const out = [], seen = new Set();
  for (const a of document.querySelectorAll('a')) {
    const m = nameOf(a).match(RX);
    if (!m || seen.has(m[2])) continue;
    let el = a, p = null;
    for (let i = 0; i < 9 && el; i++) {
      // never leave this product's own card: a box naming a second model would give us its neighbour's price
      const skus = new Set([...el.querySelectorAll('a')].map(x => skuOf(x)).filter(Boolean));
      if (skus.size > 1) { p = null; break; }
      p = (el.innerText || '').match(/([\d,]+(?:\.\d+)?)\s*(?:JD|JOD)(?!\s*\/)/);
      if (p) break;
      el = el.parentElement;
    }
    if (!el || !p || (el.innerText || '').length > 2500) continue;
    seen.add(m[2]);
    const size = (el.innerText.match(/(\d+\s*(?:GB|TB))\s*\n?\s*selected/i) || [])[1] || '';
    const im = el.querySelector('img');
    out.push({title: m[1].trim(), sku: m[2], price: p[1], size, href: a.href,
              img: im ? (im.currentSrc || im.src || '') : '', oos: /out of stock|notify me/i.test(el.innerText)});
  }
  return out;
}
"""


def samsung(store):
    from playwright.sync_api import sync_playwright
    rows, seen = [], set()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(user_agent=HEADERS["User-Agent"], locale="en-US")
        for path in store["pages"]:
            try:
                pg.goto(store["base"] + path, wait_until="domcontentloaded", timeout=60000)
            except Exception:
                continue
            pg.wait_for_timeout(7000)
            for _ in range(6):
                pg.mouse.wheel(0, 3000)
                pg.wait_for_timeout(800)
                more = pg.get_by_role("button", name="View more").first
                try:
                    if more.is_visible():
                        more.click(timeout=2000)
                        pg.wait_for_timeout(2500)
                except Exception:
                    pass
            for c in pg.evaluate(SAMSUNG_JS):
                if c["sku"] in seen or not _num(c["price"]):
                    continue
                seen.add(c["sku"])
                rows.append({"store": store["name"], "title": "Samsung " + c["title"].replace('\\"', '"'), "variant": c["size"], "sku": c["sku"],
                             "price_jod": _num(c["price"]), "old_price_jod": None, "in_stock": not c["oos"], "url": c["href"],
                             "category": path.strip("/").split("/")[-1],
                             "image": c["img"] if c["img"].startswith("http") else ""})
            time.sleep(PAUSE)
        b.close()
    return rows


# ---------- Stores with a product sitemap (Haider Murad, Smart Touch) ----------
# The sitemap lists every product page; each page carries its own name, price and stock as schema.org data.
def _ld_products(html):
    out = []
    def walk(x):
        if isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            t = x.get("@type")
            if t == "Product" or (isinstance(t, list) and "Product" in t):
                out.append(x)
            elif "@graph" in x:
                walk(x["@graph"])
            elif "mainEntity" in x:
                walk(x["mainEntity"])
    for s in BeautifulSoup(html, "html.parser").select('script[type="application/ld+json"]'):
        try:
            walk(json.loads(s.string or s.get_text()))
        except ValueError:
            pass
    return out


def sitemap(store):
    r = requests.get(store["base"] + "/sitemap.xml", headers=HEADERS, timeout=60)
    r.raise_for_status()
    urls = sorted({u.strip() for u in re.findall(r"<loc>([^<]+)</loc>", r.text) if re.search(store["product"], u)})
    rows, errors = [], 0
    for u in urls:
        page = re.sub(*store["swap"], u) if store.get("swap") else u
        try:
            h = requests.get(page, headers=HEADERS, timeout=30)
            h.raise_for_status()
        except requests.RequestException:
            errors += 1
            if errors > 25:
                raise
            continue
        found = _ld_products(h.content.decode("utf-8", "replace"))
        if found:
            p = found[0]  # the page's own product comes first; related products are ignored
            offer = p.get("offers") or {}
            offer = offer[0] if isinstance(offer, list) and offer else offer
            img = p.get("image") or ""
            img = img[0] if isinstance(img, list) and img else img
            img = img.get("url", "") if isinstance(img, dict) else img
            cur = offer.get("priceCurrency", "JOD")
            price = _num(offer.get("price") or offer.get("lowPrice")) if cur == "JOD" else None
            rows.append({"store": store["name"], "title": BeautifulSoup(p.get("name", ""), "html.parser").get_text().strip(),
                         "variant": "", "sku": str(p.get("mpn") or p.get("model") or p.get("sku") or ""),
                         "price_jod": price, "old_price_jod": None,
                         "in_stock": "outofstock" not in str(offer.get("availability", "")).lower(),
                         "url": page, "category": str(p.get("category") or ""),
                         "image": (store["base"] + img) if str(img).startswith("/") else img})
        time.sleep(store.get("pause", 0.7))
    return rows


# ---------- Magento (Darwish) ----------
def magento(store):
    rows, seen = [], set()
    for path in store["pages"]:
        page = 1
        while page <= store.get("max_pages", 200):
            r = requests.get(store["base"] + path, params={"p": page}, headers=HEADERS, timeout=60)
            r.raise_for_status()
            new = 0
            main = BeautifulSoup(r.text, "html.parser")
            for c in main.select(".products .product-item, .products .item.product"):
                a = c.select_one("a.product-item-link")
                now = c.select_one('[data-price-type="finalPrice"][data-price-amount]')
                old = c.select_one('[data-price-type="oldPrice"][data-price-amount]')
                if not (a and now) or a.get("href") in seen:
                    continue
                seen.add(a["href"])
                new += 1
                form = c.select_one("[data-product-sku]")
                rows.append({"store": store["name"], "title": a.get_text(" ", strip=True), "variant": "",
                             "sku": form["data-product-sku"] if form else "",
                             "price_jod": _num(now["data-price-amount"]),
                             "old_price_jod": _num(old["data-price-amount"]) if old else None,
                             "in_stock": not c.select_one(".stock.unavailable"),
                             "url": a["href"], "category": path.strip("/").split("/")[-1].replace(".html", "").replace("all-products-0", ""),
                             "image": _img(c, store["base"])})
            if not new:  # past the last page Magento repeats the last one
                break
            page += 1
            time.sleep(PAUSE)
    return rows


BOTS = {"magento": magento, "sitemap": sitemap, "samsung": samsung, "shopify": shopify, "woocommerce": woocommerce, "nopcommerce": nopcommerce, "browser": browser}
