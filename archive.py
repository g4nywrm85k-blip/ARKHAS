"""Keep every day's prices for the market reports. Only changes are written, so years of data stay small.

  python archive.py data/matched.csv ARCHIVE_DIR [YYYY-MM-DD]

ARCHIVE_DIR/
  changes/2026-12.csv  date,id,store,price,old,stock     (stock: 1 in stock, 0 sold out, -1 no longer listed)
  products.csv         id,name,brand,category,first_seen
  days.csv             date,store,prices                 (how many prices each store gave that day)
  state.csv            the latest known price of every product in every store
"""
import collections
import csv
import datetime
import pathlib
import sys


def read(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, fields, rows, mode="w"):
    path.parent.mkdir(parents=True, exist_ok=True)
    head = mode == "w" or not path.exists()
    with open(path, mode, encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields)
        if head:
            w.writeheader()
        w.writerows(rows)


C = ["date", "id", "store", "price", "old", "stock"]


def main(src, arc, day=None):
    arc, day = pathlib.Path(arc), day or datetime.date.today().isoformat()
    today = {(r["id"], r["store"]): r for r in read(pathlib.Path(src))}
    state = {(r["id"], r["store"]): r for r in read(arc / "state.csv")}
    days = read(arc / "days.csv")
    now = collections.Counter(s for _, s in today)
    before = collections.Counter(s for (_, s), r in state.items() if r["stock"] != "-1")

    out = []
    for k, r in today.items():
        s = state.get(k)
        if not s or (s["price"], s["old"], s["stock"]) != (r["price"], r["old"], r["stock"]):
            row = {"date": day, "id": k[0], "store": k[1], "price": r["price"], "old": r["old"], "stock": r["stock"]}
            out.append(row)
            state[k] = row
    for k, s in state.items():
        # a store that failed or gave far fewer prices than usual is a broken bot, not a market event
        if k not in today and s["stock"] != "-1" and now[k[1]] >= 0.6 * before[k[1]]:
            row = {**{c: s.get(c, "") for c in C}, "date": day, "stock": "-1"}
            out.append(row)
            state[k] = row

    products = {r["id"]: r for r in read(arc / "products.csv")}
    for r in today.values():
        first = products.get(r["id"], {}).get("first_seen", day)
        products[r["id"]] = {"id": r["id"], "name": r["name"], "brand": r["brand"], "category": r["category"], "first_seen": first}

    write(arc / "changes" / f"{day[:7]}.csv", C, out, "a")
    write(arc / "state.csv", C, sorted(state.values(), key=lambda r: (r["id"], r["store"])))
    write(arc / "products.csv", ["id", "name", "brand", "category", "first_seen"], sorted(products.values(), key=lambda r: r["id"]))
    days = [d for d in days if d["date"] != day] + [{"date": day, "store": s, "prices": n} for s, n in sorted(now.items())]
    write(arc / "days.csv", ["date", "store", "prices"], days)
    print(f"archive {day}: {len(today)} prices, {len(out)} changes saved")


if __name__ == "__main__":
    main(*sys.argv[1:4])
