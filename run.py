"""Run every store bot and save today's prices.

  python run.py            -> all stores, full run
  python run.py --test     -> all stores, prints first 3 products of each (use this first)
  python run.py Xmart Cart -> only the stores you name

Output:
  data/prices-YYYY-MM-DD.csv   all prices found today
  data/health-YYYY-MM-DD.txt   which stores worked, which broke (send this as your daily alert)
"""
import csv
import json
import re
import sys
import datetime
import pathlib
import traceback
from concurrent.futures import ThreadPoolExecutor

from stores import STORES
import details
from bots import BOTS, PAGES

MIN_PRODUCTS = 5  # fewer than this = treat the store as broken and alert

FIELDS = ["store", "title", "variant", "sku", "price_jod", "old_price_jod",
          "in_stock", "url", "image", "category", "note", "scraped_at", "vendor", "gtin"]


def alert(health, today):
    """Compare with the last good count of each store (data/good.json) and say in plain words what is wrong."""
    path = pathlib.Path("data/good.json")
    good = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    bad = []
    for line in health:
        m = re.match(r"(OK|LOW|FAIL)\s+(.+?): (?:(\d+) products)?(.*)", line, re.S)
        state, name, n, why = m[1], m[2], int(m[3] or 0), m[4].strip()[:160]
        last = good.get(name)
        if state == "FAIL":
            bad.append(f"{name}: could not be read ({why}). Last good day: {last[0] if last else 'never'}")
        elif state == "LOW" or (last and n < last[1] * 0.6):
            bad.append(f"{name}: only {n} products, normally {last[1] if last else 'more'}")
        else:
            good[name] = [today, n]
    path.write_text(json.dumps(good, ensure_ascii=False), encoding="utf-8")
    return f"{today}\n" + ("PROBLEM\n" + "\n".join(bad) if bad else "ALL GOOD") + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    test = "--test" in sys.argv
    stores = [s for s in STORES if s.get("status") != "off" and (not args or s["name"] in args)]

    today = datetime.date.today().isoformat()
    now = datetime.datetime.now().isoformat(timespec="seconds")
    out = pathlib.Path("data")
    out.mkdir(exist_ok=True)

    all_rows, health = [], []

    def read(s):
        try:
            return BOTS[s["bot"]](s), None
        except Exception as e:
            return getattr(e, "rows", None), e  # a store that stopped halfway still gives its prices of the last 2 days

    # all stores at the same time; each store still gets one slow request after the other
    with ThreadPoolExecutor(len(stores) or 1) as pool:
        results = list(pool.map(read, stores))
    PAGES.save()
    details.save()
    for s, (got, error) in zip(stores, results):
        try:
            if error and not got:
                raise error
            rows = [r for r in got if r["price_jod"]]
            ok = len(rows) >= (1 if s.get("small") else MIN_PRODUCTS)
            health.append(f"FAIL {s['name']}: stopped halfway, still showing {len(rows)} prices from the last 2 days; {error.__class__.__name__}: {error}" if error
                          else f"{'OK  ' if ok else 'LOW '} {s['name']}: {len(rows)} products")
            for r in rows:
                r["scraped_at"] = now
                r["note"] = r.get("note") or s.get("note", "")
            all_rows += rows
            if test:
                print(f"\n== {s['name']} ({len(rows)} products)")
                for r in rows[:3]:
                    print(f"   {r['price_jod']:>10.3f} JOD  {r['title'][:70]}")
        except Exception as e:
            health.append(f"FAIL {s['name']}: {e.__class__.__name__}: {e}")
            if test:
                traceback.print_exc()

    if not test:
        with open(out / f"prices-{today}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(all_rows)
        (out / f"health-{today}.txt").write_text("\n".join(health) + "\n", encoding="utf-8")
        (out / "alert.txt").write_text(alert(health, today), encoding="utf-8")

    print("\n" + "\n".join(health))
    print(f"\nTotal: {len(all_rows)} prices from {len(stores)} stores")


if __name__ == "__main__":
    main()
