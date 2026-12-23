"""The four bots. Each returns a list of rows:
{store, title, variant, sku, price_jod, old_price_jod, in_stock, url, category}
"""
import re
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "ArkhasPriceBot/0.1 (+contact: add-your-email)"}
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
            for v in p.get("variants", []):
                rows.append({
                    "store": store["name"],
                    "title": p.get("title", "").strip(),
                    "variant": "" if v.get("title") == "Default Title" else v.get("title", ""),
                    "sku": v.get("sku") or "",
                    "price_jod": _num(v.get("price")),
                    "old_price_jod": _num(v.get("compare_at_price")),
                    "in_stock": bool(v.get("available", True)),
                    "url": f"{store['base']}/products/{p.get('handle')}",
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


BOTS = {"shopify": shopify, "woocommerce": woocommerce, "nopcommerce": nopcommerce, "browser": browser}
