"""Run every store bot and save today's prices.

  python run.py            -> all stores, full run
  python run.py --test     -> all stores, prints first 3 products of each (use this first)
  python run.py Xmart Cart -> only the stores you name

Output:
  data/prices-YYYY-MM-DD.csv   all prices found today
  data/health-YYYY-MM-DD.txt   which stores worked, which broke (send this as your daily alert)
"""
import csv
import sys
import datetime
import pathlib
import traceback

from stores import STORES
from bots import BOTS

MIN_PRODUCTS = 5  # fewer than this = treat the store as broken and alert

FIELDS = ["store", "title", "variant", "sku", "price_jod", "old_price_jod",
          "in_stock", "url", "image", "category", "note", "scraped_at"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    test = "--test" in sys.argv
    stores = [s for s in STORES if s.get("status") != "off" and (not args or s["name"] in args)]

    today = datetime.date.today().isoformat()
    now = datetime.datetime.now().isoformat(timespec="seconds")
    out = pathlib.Path("data")
    out.mkdir(exist_ok=True)

    all_rows, health = [], []
    for s in stores:
        try:
            rows = [r for r in BOTS[s["bot"]](s) if r["price_jod"]]
            ok = len(rows) >= MIN_PRODUCTS
            health.append(f"{'OK  ' if ok else 'LOW '} {s['name']}: {len(rows)} products")
            for r in rows:
                r["scraped_at"] = now
                r["note"] = s.get("note", "")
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

    print("\n" + "\n".join(health))
    print(f"\nTotal: {len(all_rows)} prices from {len(stores)} stores")


if __name__ == "__main__":
    main()
