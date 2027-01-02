"""The four bots. Each returns a list of rows:
{store, title, variant, sku, price_jod, old_price_jod, in_stock, url, category}
"""
import datetime
import gzip
import json
import os
import pathlib
import re
import threading
import time
import zlib
import requests
from urllib.parse import urlencode
from bs4 import BeautifulSoup

import details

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
def _shop_page(store, path, page):
    for go in range(4):  # big shops answer slowly now and then
        try:
            r = requests.get(f"{store['base']}{store.get('lang', '')}{path}", params={"limit": 250, "page": page}, headers=HEADERS, timeout=60)
            if r.status_code not in (429, 430, 500, 502, 503, 504):
                return r
        except requests.RequestException:
            if go == 3:
                raise
        time.sleep(20 * (go + 1))
    return r


# read these sections first when a shop has more products than its list shows
FIRST = re.compile(r"مكيف|تكييف|تبريد|تدفئ|كيزر|سخان|صوب|ثلاج|غسال|جلاي|شاش|تلفزيون|جوال|موبايل|هاتف|لابتوب|كمبيوتر|سماع|كاميرا|الكترون|إلكترون|كهربائي|أجهزة|اجهزة|مكنس|قلاي|قهو|خلاط|مايكرو|فرن"
                   r"|air.?con|\ba-c\b|\bac\b|heat|cool|keizer|kaiser|fridge|refriger|wash|dish|\btv|televis|phone|mobile|tablet|laptop|computer|electronic|appliance|vacuum|fryer|coffee|blender|microwave|oven|camera|gaming|speaker|watch|power", re.I)


def _shop_products(store):
    """Every product once. Shopify's list stops at page 100 (25,000 products); the rest of a bigger shop is read section by section."""
    seen, page = set(), 1
    while True:
        r = _shop_page(store, "/products.json", page)
        if r.status_code == 400:
            break
        r.raise_for_status()
        products = r.json().get("products", [])
        if not products:
            return
        for p in products:
            if p.get("id") not in seen:
                seen.add(p.get("id"))
                yield p
        page += 1
        time.sleep(PAUSE)
    cols, left, first = [], store.get("more", 450), len(seen)
    try:
        for n in range(1, 20):
            c = _shop_page(store, "/collections.json", n).json().get("collections", [])
            time.sleep(PAUSE)
            if not c:
                break
            cols += c
        cols = {c.get("products_count"): c for c in reversed(cols) if c.get("products_count")}.values()  # the same section often exists two or three times
        big = sorted((c for c in cols if c["products_count"] > 20000), key=lambda c: -c["products_count"])[:2]
        rest = sorted((c for c in cols if c not in big), key=lambda c: (not FIRST.search(f"{c.get('handle')} {c.get('title')}"), -c["products_count"]))
        for c in [*(x for x in rest if FIRST.search(f"{x.get('handle')} {x.get('title')}")), *big, *(x for x in rest if not FIRST.search(f"{x.get('handle')} {x.get('title')}"))]:
            old, page = 0, 1
            while left > 0 and page <= 100:
                r, left = _shop_page(store, f"/collections/{c['handle']}/products.json", page), left - 1
                time.sleep(PAUSE)
                products = r.json().get("products", []) if r.status_code == 200 else []
                new = [p for p in products if p.get("id") not in seen]
                for p in new:
                    seen.add(p.get("id"))
                    yield p
                old = old + 1 if len(new) < 12 else 0
                if len(products) < 250 or old >= (6 if c in big else 2):  # nothing new here
                    break
                page += 1
            if left <= 0:
                break
    except (requests.RequestException, ValueError) as e:  # what we have is still good
        print("sections not finished", store["name"], e, flush=True)
    print(f"{store['name']}: {first} products in the list, {len(seen) - first} more from its sections, {left} pages left", flush=True)


def shopify(store):
    rows = []
    for p in _shop_products(store):
        if store.get("skip") and re.search(store["skip"], p.get("product_type") or "", re.I):  # novels and so on: we have no place for them
            continue
        many = len(p.get("variants", [])) > 1
        details.note(f"{store['base']}/products/{p.get('handle')}", p.get("title", ""), p.get("body_html"), p.get("images"))
        for v in p.get("variants", []):
            if store.get("max_price") and (_num(v.get("price")) or 0) > store["max_price"]:  # an obvious typing mistake in the shop
                continue
            if store.get("stock_only") and not v.get("available"):
                continue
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
                "category": p.get("product_type", "") or (", ".join(p.get("tags") or [])[:200] if store.get("section") or store.get("tags") else ""),
                "vendor": p.get("vendor") or "",
                "image": (p.get("images") or [{}])[0].get("src", ""),
            })
    return rows


# ---------- WooCommerce (Leaders Center) ----------
def woocommerce(store):
    rows, page, waits = [], 1, 0
    if store.get("sizes"):  # one model sold in several sizes, each with its own price (AUX: 1, 1.5 and 2 ton)
        one = {**store, "sizes": None}
        whole, part = woocommerce(one), woocommerce({**one, "ask": {"type": "variation"}})
        many = {x["url"].split("?")[0] for x in part}
        rows = [x for x in whole if x["url"].split("?")[0] not in many] + part
        for x in rows:
            x["title"] = store["sizes"].format(name=x["title"], size=x["variant"]).replace("  ", " ").strip()
            x["variant"] = ""
        return rows
    while True:
        r = requests.get(f"{store['base']}/wp-json/wc/store/v1/products",
                         params={"per_page": 100, "page": page, "lang": "en", **store.get("ask", {})}, headers=HEADERS, timeout=30)
        if r.status_code == 400:  # past the last page
            break
        if r.status_code == 429 and waits < 5:  # the store asks us to slow down: wait as long as it says
            waits += 1
            time.sleep(min(int(r.headers.get("Retry-After") or 60) if (r.headers.get("Retry-After") or "60").isdigit() else 60, 300))
            continue
        r.raise_for_status()
        items = r.json()
        if not items:
            break
        for p in items:
            pr = p.get("prices", {})
            div = 10 ** int(pr.get("currency_minor_unit", 3))
            price = int(pr["price"]) / div if pr.get("price") else None
            old = int(pr["regular_price"]) / div if pr.get("regular_price") else None
            details.note(p.get("permalink", ""), BeautifulSoup(p.get("name", ""), "html.parser").get_text().strip(),
                         f'{p.get("short_description") or ""} {p.get("description") or ""}', p.get("images"))
            rows.append({
                "store": store["name"],
                "title": BeautifulSoup(p.get("name", ""), "html.parser").get_text().strip(),
                "variant": str(p.get("variation") or "").split(":")[-1].strip() if store.get("ask") else "",
                "sku": p.get("sku", ""),
                "price_jod": price,
                "old_price_jod": old if old and price and old > price else None,
                "in_stock": bool(p.get("is_in_stock", True)),
                "url": p.get("permalink", ""),
                "category": ", ".join(c.get("name", "") for c in p.get("categories", [])),
                "image": (p.get("images") or [{}])[0].get("src", ""),
            })
        page += 1
        time.sleep(store.get("pause", PAUSE))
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
              img: im ? (im.currentSrc || im.src || '') : '', oos: /out of stock|notify me/i.test(el.innerText),
              was: (el.innerText.match(/([\d,]+(?:\.\d+)?)\s*(?:JD|JOD)\s*Save/i) || [])[1] || '',
              code: (el.innerText.match(/^\s*Use\s+"([A-Z0-9]{4,20})"/m) || [])[1] || ''});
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
            try:  # the cookie bar covers "View more": say no to the optional ones
                pg.locator("#truste-consent-required").first.click(timeout=2500)
            except Exception:
                pass
            cards = {}
            for n in range(12):
                pg.mouse.wheel(0, 1200 if n < 4 else 3000)
                pg.wait_for_timeout(800)
                for c in pg.evaluate(SAMSUNG_JS):  # before each click: the page drops some cards when it loads more
                    cards.setdefault(c["sku"], c)
                if n < 4:  # first look at everything that is already there
                    continue
                more = pg.get_by_role("button", name="View more").first
                try:
                    if more.is_visible():
                        more.click(timeout=2000)
                        pg.wait_for_timeout(2500)
                except Exception:
                    pass
            for c in pg.evaluate(SAMSUNG_JS):
                cards.setdefault(c["sku"], c)
            for c in cards.values():
                if c["sku"] in seen or not _num(c["price"]) or re.match(r"DB\d\d-", c["sku"]):  # DB..: spare parts
                    continue
                seen.add(c["sku"])
                rows.append({"store": store["name"], "title": "Samsung " + c["title"].replace('\\"', '"'), "variant": c["size"], "sku": c["sku"],
                             "price_jod": _num(c["price"]), "old_price_jod": _num(c["was"]) if c["was"] else None, "in_stock": not c["oos"], "url": c["href"],
                             "note": f"Code {c['code']}" if c["code"] else "",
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


class Pages:
    """What each product page said last time, kept between nights (data/pages.json.gz).

    In-stock products are read again every night. Sold-out ones and pages that are not products are read about once a week,
    so we do not load thousands of dead pages from a store every night.
    """
    def __init__(self, path="data/pages.json.gz"):
        self.path, self.lock, self.today = pathlib.Path(path), threading.Lock(), datetime.date.today()
        try:
            self.d = json.loads(gzip.decompress(self.path.read_bytes()))
        except (OSError, ValueError):
            self.d = {}

    def age(self, url):
        e = self.d.get(url)
        return (self.today - datetime.date.fromisoformat(e[0])).days if e else None

    def due(self, url):
        n = self.age(url)
        if n is None or n < 0:
            return True
        e = self.d[url]
        live = bool(e[1] and e[1]["in_stock"] and e[1]["price_jod"])
        return n >= 1 if live else n >= 5 + zlib.crc32(url.encode()) % 5

    def put(self, url, row):
        with self.lock:
            self.d[url] = [self.today.isoformat(), row]

    def save(self):
        old = [u for u in self.d if self.age(u) > 30]
        for u in old:
            del self.d[u]
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_bytes(gzip.compress(json.dumps(self.d, ensure_ascii=False, separators=(",", ":")).encode(), 6))


PAGES = Pages()


def _sitemap_urls(store):
    todo, urls, read = list(store.get("sitemaps") or [store["base"] + "/sitemap.xml"]), {}, 0  # a dict keeps the store's order: newest first
    while todo and read < 40:
        r = requests.get(todo.pop(0), headers=HEADERS, timeout=60)
        r.raise_for_status()
        read += 1
        locs = [u.replace("&amp;", "&") for u in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]\s]+)", r.text)]
        if "<sitemapindex" in r.text:
            todo += [u for u in locs if re.search(store.get("child", "."), u)]
        else:
            urls.update(dict.fromkeys(u for u in locs if re.search(store["product"], u)))
    return urls


def _page_row(store, page, html):
    """One product page -> one row, or None if the page is not a product with a price in JOD."""
    found = _ld_products(html)
    if found:
        p = found[0]  # the page's own product comes first; related products are ignored
        offer = p.get("offers") or {}
        offer = offer[0] if isinstance(offer, list) and offer else offer
        offer = offer if isinstance(offer, dict) else {}
        img = p.get("image") or ""
        img = img[0] if isinstance(img, list) and img else img
        img = (img.get("url") or img.get("contentUrl") or "") if isinstance(img, dict) else img
        price = _num(offer.get("price") or offer.get("lowPrice")) if offer.get("priceCurrency", "JOD") == "JOD" else None
        name, sku, cat = (p.get("alternateName") or p.get("name", "")) if store.get("alt") else p.get("name", ""), p.get("mpn") or p.get("model") or p.get("sku") or "", p.get("category") or ""
        sku = sku.get("name", "") if isinstance(sku, dict) else sku
        pics = p.get("image") or []
        pics = [i.get("url") or i.get("contentUrl") if isinstance(i, dict) else i for i in (pics if isinstance(pics, list) else [pics])]
        details.note(page, str(name), str(p.get("description") or ""), [{"src": i.replace(" ", "%20")} for i in pics if isinstance(i, str)])
        gone = re.search(r"outofstock|soldout|discontinued", str(offer.get("availability", "")), re.I)
    else:  # older shops write the same facts as itemprop="..." (Newton)
        s = BeautifulSoup(html, "html.parser")
        val = lambda k: (lambda e: (e.get("content") or e.get_text(" ", strip=True)) if e else "")(s.select_one(f'[itemprop="{k}"]'))
        if store.get("plain"):  # no data in the page at all: headline and the price as written (Garmin)
            h, box = s.select_one("h1"), s.select_one("main") or s
            text = box.get_text(" ", strip=True)
            now = re.search(r"Current price is:\s*JOD\s*([\d,.]+)", text) or re.search(r"JOD\s*([\d,.]+)", text)
            if not h or not now:
                return None
            pic = s.select_one('meta[property="og:image"]')
            title, b = h.get_text(" ", strip=True), store.get("prefix", "")
            old = re.match(r"JOD\s*[\d,.]+\s*JOD\s*([\d,.]+)", text[now.start():])  # "JOD 199.00JOD 239.00": price, then the old one
            if store.get("near") == "both":  # the stock label sits just before or after the price
                text = text[max(0, now.start() - 200):now.start() + 200]
            else:
                text = text[now.start():now.start() + 200] if store.get("near") else text  # the rest of the page shows other products
            return {"store": store["name"], "title": f"{b} " + re.sub(rf"^{b}\s+", "", title, flags=re.I) if b else title, "variant": "",
                    "sku": page.rstrip("/").split("/")[-1] if b else "", "price_jod": _num(now[1]), "old_price_jod": _num(old[1]) if old and store.get("near") == "both" else None,
                    "in_stock": not re.search(r"out of stock", text, re.I), "url": page, "category": " ".join(page.split("/")[3:-1]).replace("-", " ") if store.get("urlcat") else store.get("category", ""), "image": pic["content"] if pic else ""}
        if val("priceCurrency") != "JOD":
            return None
        name, price, img, sku, cat = val("name"), _num(val("price")), val("image"), "", ""
        gone = re.search(r"out of stock", s.get_text(" "), re.I)
    if not price or not name:
        return None
    price = round(price, 2)
    if store.get("kind_from_og"):  # "Xiaomi G20 Lite" alone says no type; the page's Arabic headline does
        og = BeautifulSoup(html, "html.parser").select_one('meta[property="og:title"]')
        words = " ".join(re.findall(r"[\u0600-\u06ff]+", og.get("content", "").split("|")[0])) if og else ""
        if words and not re.search(r"[\u0600-\u06ff]", str(name)):
            name = f"{name} {words}"
    if store.get("cut"):  # "PLA filament 1kg | 3D, Printing, Black": search words after the name
        name = str(name).split(store["cut"])[0]
    if store.get("only") and not re.search(store["only"], str(name), re.I):  # the other products are looked at again only every week or so
        return None
    if not cat and store.get("urlcat"):  # the address says the section: /en/calculators-1065/casio-...
        cat = " ".join(page.split("/")[4:-1]).replace("-", " ")
    ean = str((found[0].get("gtin13") or found[0].get("gtin") or "") if found else "")
    return {"store": store["name"], "title": BeautifulSoup(str(name), "html.parser").get_text().strip(),
            "gtin": ean if re.fullmatch(r"\d{12,14}", ean) else "", "vendor": (lambda b: (b.get("name") if isinstance(b, dict) else b) or "")(found[0].get("brand")) if found and not store.get("own_brand") else "",
            "variant": BeautifulSoup(str(found[0].get("name", "")), "html.parser").get_text().strip() if store.get("alt") and found[0].get("alternateName") else "", "sku": "" if store.get("own_brand") else str(sku).strip(), "price_jod": price, "old_price_jod": None, "in_stock": not gone,
            "url": page, "category": BeautifulSoup(str(cat), "html.parser").get_text() if isinstance(cat, str) else "",
            "image": ((store["base"] + img) if str(img).startswith("/") else str(img)).replace(" ", "%20")}


def sitemap(store):
    urls = list(_sitemap_urls(store))
    # slow shops with thousands of pages are filled in over a few nights
    end = time.time() + float(os.environ.get("MINUTES") or 150) * 60
    # first what was in stock, then pages never read, then old sold-out ones: if time runs out, the least useful is left
    def rank(u):
        e = PAGES.d.get(u)
        return 1 if e is None else 0 if e[1] and e[1]["in_stock"] else 2
    def plain(u):  # read before we took the type from the Arabic headline
        e = PAGES.d.get(u)
        return bool(store.get("kind_from_og") and e and e[1] and not re.search(r"[\u0600-\u06ff]", e[1]["title"]))
    def lost(u):  # "listed" shops: a page the shop still lists but that showed no product last time is tried again the next time, not a week later
        e = PAGES.d.get(u)
        return bool(store.get("listed") and e and e[1] is None)
    due, errors, reached = sorted([u for u in urls if PAGES.due(u) or plain(u) or lost(u)], key=rank), 0, 0
    empty, fine = {}, 0  # "listed" shops: pages without a product tonight, and pages with one
    busy, stopped = 0, None  # busy: how many times in a row the store said "too much right now"
    for u in due:
        if time.time() > end:
            break
        if len(empty) > 100 and len(empty) > fine:  # not a few removed products, the shop itself is broken: keep what we know and report it
            stopped = RuntimeError(f"{len(empty)} listed pages show no product, {fine} do; answers {sorted(set(empty.values()))}")
            break
        page = re.sub(*store["swap"], u) if store.get("swap") else u
        try:
            h = requests.get(page, headers=HEADERS, timeout=30)
            if h.status_code in (404, 410):
                if store.get("listed"):
                    empty[u] = h.status_code
                    time.sleep(store.get("pause", 0.6))
                    continue
                PAGES.put(u, None)
                continue
            busy = busy + 1 if h.status_code in (429, 503) else 0
            h.raise_for_status()
        except requests.RequestException as e:
            errors += 1
            if busy >= 8 or (errors > 25 and errors > reached):  # the store is down or refuses us: leave it alone until tomorrow
                stopped = e
                break
            if errors > 200:
                break
            if busy >= 3:  # not one bad page, the store needs a rest: wait as long as it says, or longer every time
                ask = h.headers.get("Retry-After") or ""
                time.sleep(min(int(ask) if ask.isdigit() else 60 * (busy - 2), 300))
            elif busy:
                time.sleep(store.get("pause", 0.6))
            continue
        reached += 1
        row = _page_row(store, page, h.content.decode("utf-8", "replace"))
        if store.get("listed") and not row:
            empty[u] = h.status_code
        else:
            PAGES.put(u, row)
            fine += 1
        time.sleep(store.get("pause", 0.6))
    if not stopped:
        for u in empty:
            PAGES.put(u, None)
    print(f"   {store['name']}: {len(urls)} pages listed, {reached} read, {errors} errors", flush=True)
    out = []
    for u in urls:
        e = PAGES.d.get(u)
        # a price we could not check again for 3 days is not shown; sold-out rows may be older
        if e and e[1] and (PAGES.age(u) <= 2 or not e[1]["in_stock"]):
            out.append({**e[1], "store": store["name"]})
    if stopped:
        stopped.rows = out  # run.py still shows these and reports the problem
        raise stopped
    return out


# ---------- shops where the category pages already show name, price and picture (Kenzi, Samir & Ghassan) ----------
TAB = {}


def _open(store, url):
    """One page in one browser that says who we are. If the shop's check does not let us in, we stop: no second way around it."""
    from playwright.sync_api import TimeoutError as Slow, sync_playwright
    if store["name"] not in TAB:
        play = sync_playwright().start()
        TAB[store["name"]] = play, play.chromium.launch()
        TAB[store["name"]] += (TAB[store["name"]][1].new_page(user_agent=HEADERS["User-Agent"], locale="en-US"),)
    pg = TAB[store["name"]][2]
    for wait in (60, 180, 0):  # one slow page must not lose the whole shop: rest, then ask again, twice at most
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=90000)
            break
        except Slow:
            if not wait:
                raise
            time.sleep(wait)
    for _ in range(15):
        if "one moment" not in (pg.title() or "").lower():
            break
        pg.wait_for_timeout(2000)
    else:
        raise RuntimeError(f"{store['name']}: its site asks our reader to verify and does not let it in")
    pg.wait_for_load_state("domcontentloaded")
    return pg.content()


def _shut(store):
    if store["name"] in TAB:
        play, b, _ = TAB.pop(store["name"])
        b.close()
        play.stop()


def cards(store):
    try:
        return _cards(store)
    finally:
        _shut(store)


def _plain(t):
    """Rokon Baghdad's names come from page addresses: "Trisa Water Heater 2200W 1 7L A Plus Plus Black 7640306326904"."""
    t = re.sub(r"\bA((?: Plus){1,4})\b", lambda m: "A" + "+" * m[1].count("Plus"), t)
    t = re.sub(r"\b(\d{1,2}) (\d) ?L\b", r"\1.\2L", t)
    size = re.search(r"([\d.]+) ?L\b", t)
    if re.search(r"\bWater Heater\b", t) and not (size and float(size[1]) >= 8):
        t = t.replace("Water Heater", "Electric Kettle")
    # an air conditioner with no size and no model says nothing to a shopper
    return "" if re.fullmatch(r"\w+ Air Conditioner(?: A\+*)?(?: (?:Black|White|Gold|Silver|Gr[ae]y))?(?: \d{5,})?", t, re.I) else t


def _cards(store):
    out, base = {}, store["base"]
    for start in store["pages"]:
        for n in range(1, 400):
            step = store.get("step")  # some shops count products (?start=12), not pages
            ask = ({"start": (n - 1) * step} if n > 1 else {}) if step else {"limit": 100, "page": n}
            if store.get("browser"):  # the shop agreed, and its pages open with a short check that needs a real browser
                html = _open(store, base + start + ("?" + urlencode(ask) if ask else ""))
                for wait in (60, 180) if n == 1 else ():  # a whole section is hardly ever empty: the shop had a hiccup, look again later
                    if BeautifulSoup(html, "html.parser").select_one(store["card"]):
                        break
                    time.sleep(wait)
                    html = _open(store, base + start)
                else:
                    if n == 1 and not BeautifulSoup(html, "html.parser").select_one(store["card"]):
                        print("EMPTY SECTION", store["name"], start, flush=True)
            else:
                r = requests.get(base + start, params=ask, headers=HEADERS, timeout=90)
                r.raise_for_status()
                html = r.text
            s, new = BeautifulSoup(html, "html.parser"), 0
            for c in s.select(store["card"]):
                a, pr = c.select_one(store["name_at"]), c.select_one(store["price_at"])
                a = a if a is None or a.name == "a" else a.find_parent("a")
                if not a or not a.get("href") or not pr:
                    continue
                url = a["href"].split("?")[0]
                url = url if url.startswith("http") else base + url
                if url in out:
                    continue
                name = a.get("title") or a.get_text(" ", strip=True)
                if store.get("tidy") and not (name := _plain(name)):
                    new += 1
                    continue
                now = pr.select_one(store.get("now_at", ".price-new")) or pr
                was = pr.select_one(store.get("was_at", ".price-old"))
                price, old, text = _num(now.get_text(" ", strip=True)), _num(was.get_text(" ", strip=True)) if was else None, c.get_text(" ", strip=True)
                i = next((x for x in c.select("img") if re.search(store.get("img", r"/image/"), x.get("data-src") or x.get("src") or "")), None)
                new += 1
                out[url] = {"store": store["name"], "title": name, "variant": "", "sku": "", "price_jod": price,
                            "gtin": code.get_text(strip=True) if (code := store.get("code_at") and c.select_one(store["code_at"])) else "",
                            "old_price_jod": old if old and price and old > price else None,
                            "in_stock": not re.search(r"out of stock|sold out|available:\s*(?:0\b|out)", text, re.I), "url": url,
                            "image": (i.get("data-src") or i.get("src")) if i else "",
                            "category": ("" if step else " ".join(url.split("/")[4:-1]).replace("-", " ")) or start.replace("/index.php", "").strip("/").replace("-", " ")}
            time.sleep(store.get("pause", PAUSE))
            if not new:
                break
    return list(out.values())


# ---------- IKEA Jordan ----------
# The list the IKEA site itself loads on its category pages (its robots.txt allows everyone).
def ikea(store):
    rows, seen, start, step = [], set(), 0, 500
    while start < 20000:
        r = requests.get("https://sik.search.blue.cdtapps.com/jo/en/product-list-page/more-products",
                         params={"category": "products", "start": start, "end": start + step}, headers=HEADERS, timeout=90)
        r.raise_for_status()
        window = (r.json().get("moreProducts") or {}).get("productWindow") or []
        if not window:
            break
        for p in window:
            for v in [p] + ((p.get("gprDescription") or {}).get("variants") or []):
                sp, url = v.get("salesPrice") or {}, v.get("pipUrl") or ""
                price = _num(sp.get("numeral")) or _num(v.get("priceNumeral"))
                if not price or not url or url in seen or sp.get("currencyCode", "JOD") != "JOD":
                    continue
                seen.add(url)
                prev = sp.get("previous") or {}
                old = _num(prev.get("numeral") or (str(prev.get("wholeNumber", "")) + "." + str(prev.get("decimals") or "0") if prev.get("wholeNumber") else ""))
                kind = v.get("typeName") or p.get("typeName") or ""
                alt = " ".join(x for x in [v.get("name") or p.get("name"), kind, v.get("itemMeasureReferenceText") or p.get("itemMeasureReferenceText")] if x)
                colour = ", ".join(c.get("name", "") for c in (v.get("colors") or [])[:2]) if v is p else ""
                rows.append({"store": store["name"], "title": f"IKEA {alt}" + (f", {colour}" if colour else ""), "variant": "",
                             "sku": str(v.get("itemNo") or v.get("id") or ""), "price_jod": price, "old_price_jod": old if old and old > price else None,
                             "in_stock": v.get("onlineSellable", True) is not False, "url": url, "category": f"IKEA: {kind}",
                             "image": v.get("mainImageUrl") or v.get("imageUrl") or ""})
        start += step
        time.sleep(PAUSE)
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


# ---------- Izzat Marji, the Gree agent: each product page lists its sizes and colours with price and stock ----------
def marji(store):
    rows = []
    for u in _sitemap_urls(store):
        r = requests.get(u, headers=HEADERS, timeout=30)
        r.raise_for_status()
        s = BeautifulSoup(r.text, "html.parser")
        h, tag, box = s.select_one("h1"), s.select_one("#priceCurrent"), s.select_one("#product-variants")
        if not h or not tag:
            continue
        name = re.sub(r"\s+", " ", h.get_text(" ", strip=True)).replace(" — ", " - ").replace("Wall-Mounted AC - with Artificial Intelligence Technology", "AI Inverter Split Air Conditioner").replace("Wall-Mounted AC – Intelligent Comfort, Year-Round Efficiency", "Inverter Split Air Conditioner")
        opt = {int(b["data-option-id"]): (b["data-option-value"], "swatch" in (b.get("class") or [])) for b in s.select("[data-option-id][data-option-value]")}
        pic = s.select_one("#mainProductImage")
        base = {"store": store["name"], "sku": "", "url": u, "category": "air conditioners" if re.search(r"\bAC\b", name) else "", "variant": ""}
        best = {}  # one row for each size: the colours cost the same, and one in stock is enough
        for v in json.loads(box.string or "[]") if box and box.string else []:
            size = " ".join(opt[i][0] for i in v["optionIds"] if i in opt and not opt[i][1])
            row = {**base, "title": (name if not size or size.lower() in name.lower() else f"{name}, {size}"), "price_jod": _num(v["finalPrice"]),
                   "old_price_jod": _num(v.get("comparePrice")) if (v.get("comparePrice") or 0) > v["finalPrice"] else None, "in_stock": (v.get("stock") or 0) > 0,
                   "image": store["base"] + v["imagePath"] if v.get("imagePath") else ""}
            if size not in best or (row["in_stock"], -row["price_jod"]) > (best[size]["in_stock"], -best[size]["price_jod"]):
                best[size] = row
        if not best:
            old = _num(tag.get("data-old-price"))
            now = _num(tag.get("data-base-price"))
            best[""] = {**base, "title": name, "price_jod": now, "old_price_jod": old if old and now and old > now else None,
                        "in_stock": not re.search(r"out of stock", s.get_text(" "), re.I), "image": store["base"] + pic["src"] if pic and pic.get("src", "").startswith("/") else ""}
        rows += best.values()
        time.sleep(store.get("pause", PAUSE))
    return rows


def emart(store):
    """Arabi E-Mart, Arab Bank's marketplace: every section page carries its 24 products as data."""
    out, missed = {}, []
    for sec in store["pages"]:
        n, last = 0, 1
        while n < last:
            d, pages = {}, None
            for go in range(4):
                try:
                    r = requests.get(f"{store['base']}/jo-en/category/{sec}", params={"page": n} if n else {}, headers=HEADERS, timeout=60)
                    if r.status_code < 429:
                        r.raise_for_status()
                        m = re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S)
                        d = (json.loads(m[1]).get("props") or {}).get("pageProps") or {} if m else {}
                        pages = (d.get("slugs") or {}).get("pagination")
                        if pages is not None:
                            pages = pages.get("totalPages") or 0
                            break  # without it the shop sent an unfinished page: ask again
                except requests.HTTPError:
                    raise
                except requests.RequestException:
                    if go == 3:
                        raise
                if go < 3:
                    time.sleep(20 * (go + 1))
            r.raise_for_status()
            if pages is None:
                missed.append(f"{sec} page {n + 1}")
                if len(missed) > 10:
                    break
            else:
                last = min(pages, 700)
            for p in d.get("products") or []:
                if p.get("productStatus") != "PUBLISHED" or p.get("currency") != "JOD" or p.get("productType") != "PHYSICAL" or p.get("productVariantId") in out:
                    continue
                now, was = _num(p.get("price")), _num(p.get("originalPrice"))
                out[p["productVariantId"]] = {"store": store["name"], "title": re.sub(r"\s+", " ", p.get("productLabel") or "").strip(), "variant": "", "sku": str(p.get("sku") or ""), "price_jod": now,
                                              "old_price_jod": was if was and now and was > now else None, "in_stock": (p.get("quantity") or 0) > 0,
                                              "url": f"{store['base']}/jo-en/product/{p['productLinkRewrite']}/{p['merchantId']}", "category": p.get("categoryLabel") or "",
                                              "vendor": p.get("brandLabel") or "", "image": (p.get("imageUrl") or [""])[0]}
            n += 1
            time.sleep(store.get("pause", PAUSE))
        if len(missed) > 10:
            break
    # a page or two missing is fine; a whole section or many pages is worth an alert
    if len(missed) > 10 or any(x.endswith(" page 1") for x in missed):
        e = RuntimeError("pages came back empty: " + ", ".join(missed[:5]))
        e.rows = list(out.values())
        raise e
    return list(out.values())


def solar(store):
    """Al Najm Al Thaqib: solar water heaters. Its prices are what you pay after the 50% government support, so the name says so."""
    rows = []
    for u in _sitemap_urls(store):
        r = requests.get(u, headers=HEADERS, timeout=30)
        r.raise_for_status()
        s = BeautifulSoup(r.text, "html.parser")
        t = re.sub(r"\s+", " ", s.get_text(" ", strip=True))
        litre, tubes, price, pic = re.search(r"السعة (\d+) لتر", t), re.search(r"(\d+) أنبوب", t), re.search(r'"price":\s*"?(\d+(?:\.\d+)?)', r.text), s.select_one('meta[property="og:image"]')
        if not litre or not price:
            continue
        help_ = "50%" in r.text and "الدعم" in r.text
        rows.append({"store": store["name"], "title": f"سخان شمسي {litre[1]} لتر" + (f" {tubes[1]} أنبوب" if tubes else "") + (" بضغط عالي" if "pressurized" in u else "") + "، شامل التركيب" + (" (السعر بعد دعم 50%)" if help_ else ""),
                     "variant": "", "sku": "", "price_jod": _num(price[1]), "old_price_jod": None, "in_stock": True, "url": u, "category": "solar water heaters", "image": re.sub(r"^https?://[^/]+(?=https?://)", "", pic.get("content", "")) if pic else ""})
        time.sleep(PAUSE)
    return rows


def by_hand(store):
    """Prices somebody looked up on the shop's website (hand/<name>.tsv). Shown with their date, and only for 7 days, unless the store is marked "keep"."""
    lines = [l for l in (pathlib.Path(__file__).parent / store["file"]).read_text(encoding="utf-8").splitlines() if l and l[0] != "#"]
    day = datetime.date.fromisoformat(lines[0].strip())
    if not store.get("keep") and (datetime.date.today() - day).days > 7:
        raise RuntimeError(f"the prices looked up by hand on {day} are over a week old")
    rows = []
    for price, old, cat, url, title in (l.split("\t") for l in lines[1:]):
        rows.append({"store": store["name"], "title": title, "variant": "", "sku": "", "price_jod": float(price), "old_price_jod": float(old) if old else None,
                     "in_stock": True, "url": url, "image": store.get("logo", ""), "category": cat, "note": f"Checked {day}"})
    return rows


BOTS = {"marji": marji, "emart": emart, "solar": solar, "by_hand": by_hand, "cards": cards, "ikea": ikea, "magento": magento, "sitemap": sitemap, "samsung": samsung, "shopify": shopify, "woocommerce": woocommerce, "nopcommerce": nopcommerce, "browser": browser}
