"""Market reports from the price archive.

  python report.py ARCHIVE_DIR              -> writes the reports that are due today
                                               (weekly on Sunday for Sun-Sat, monthly on the 1st)
                                               and always refreshes README.md: the last 30 days, plus links to all reports
  python report.py ARCHIVE_DIR FROM TO      -> any period, dates as YYYY-MM-DD

Writes ARCHIVE_DIR/reports/<name>.md (to read) and <name>-prices.csv (the numbers behind it).
"""
import collections
import csv
import datetime
import math
import pathlib
import statistics
import sys

from archive import read

D = datetime.date


def replay(arc, start, end):
    """Prices known on the morning of `start`, on `end`, and the changes in between."""
    a, b, changes = {}, {}, []
    for f in sorted((arc / "changes").glob("*.csv")):
        for r in read(f):
            if r["date"] > end:
                continue
            k, v = (r["id"], r["store"]), (float(r["price"]), int(r["stock"]))
            if r["date"] <= start:
                a[k] = v
            elif k in b:
                changes.append((r["date"], k, b[k], v))
            b[k] = v
    return a, b, changes


def pct(x):
    return f"{x * 100:+.1f}%"


def money(x):
    return f"{x:,.0f}" if x == int(x) else f"{x:,.2f}"


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                     ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows])


def build(arc, start, end, name, title, live=False):
    arc = pathlib.Path(arc)
    P = {r["id"]: r for r in read(arc / "products.csv")}
    days = sorted({r["date"] for r in read(arc / "days.csv") if start <= r["date"] <= end})
    if len(days) < (1 if live else 2):
        print(f"{name}: needs at least 2 days of prices, has {len(days)}")
        return
    first, last = days[0], days[-1]
    a, b, changes = replay(arc, first, last)
    cat = lambda pid: P.get(pid, {}).get("category", "Other")
    label = lambda pid: P.get(pid, {}).get("name", pid)[:80]

    # 1. price movement: the same product in the same store, in stock on both days
    same = {k: (a[k][0], b[k][0]) for k in a if k in b and a[k][1] == 1 and b[k][1] == 1 and a[k][0] > 0 and b[k][0] > 0
            and 1 / 3 < b[k][0] / a[k][0] < 3}  # beyond that it is a typing mistake or another product
    by_cat = collections.defaultdict(list)
    for (pid, s), (x, y) in same.items():
        by_cat[cat(pid)].append((x, y))
        by_cat["All"].append((x, y))
    move = []
    for c, v in sorted(by_cat.items(), key=lambda t: (t[0] != "All", -len(t[1]))):
        idx = math.exp(statistics.fmean(math.log(y / x) for x, y in v)) - 1
        move.append([c, len(v), pct(idx), sum(y < x for x, y in v), sum(y > x for x, y in v)])

    # 2. stores: how often each is the cheapest, for products sold in 2+ stores today
    offers = collections.defaultdict(dict)
    for (pid, s), (p, st) in b.items():
        if st == 1:
            offers[pid][s] = p
    multi = {pid: v for pid, v in offers.items() if len(v) > 1}
    shared, wins, over = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for v in multi.values():
        lo = min(v.values())
        for s, p in v.items():
            shared[s] += 1
            wins[s] += p == lo
            over[s].append(p / lo - 1)
    listed, instock = collections.Counter(), collections.Counter()
    for (pid, s), (p, st) in b.items():
        if st >= 0:
            listed[s] += 1
            instock[s] += st
    stores = [[s, listed[s], f"{instock[s] / listed[s]:.0%}", shared[s], f"{wins[s] / shared[s]:.0%}" if shared[s] else "-",
               pct(statistics.fmean(over[s])) if over[s] else "-"] for s in sorted(listed, key=lambda s: -(wins[s] / shared[s] if shared[s] else -1))]

    # 3. single products
    drops = sorted((k for k in same if same[k][1] < same[k][0]), key=lambda k: same[k][1] - same[k][0])[:15]
    ups = sorted((k for k in same if same[k][1] > same[k][0]), key=lambda k: same[k][0] - same[k][1])[:15]
    gaps = sorted(multi, key=lambda i: min(multi[i].values()) - max(multi[i].values()))[:15]
    new = [i for i, r in P.items() if first < r["first_seen"] <= last]
    avg_gap = statistics.fmean(max(v.values()) - min(v.values()) for v in multi.values()) if multi else 0

    missing = [f"{s}" for s in listed if len({r['date'] for r in read(arc / 'days.csv') if r['store'] == s and first <= r['date'] <= last}) < len(days)]
    md = [f"# {title}", "", f"Jordan electronics and home appliances. Prices from {first} to {last} ({len(days)} days), {len(listed)} stores.", "",
          "## Main numbers", "",
          f"- Products followed: **{len(offers):,}** in stock, **{len(multi):,}** sold in 2 or more stores",
          f"- Average price change: **{move[0][2] if move else '-'}** ({move[0][3] if move else 0:,} prices went down, {move[0][4] if move else 0:,} went up)",
          f"- Average gap between the cheapest and most expensive store for the same product: **{money(round(avg_gap, 2))} JOD**",
          f"- New products: **{len(new):,}**", "",
          "## Price change by section", "", table(["Section", "Prices compared", "Average change", "Went down", "Went up"], move), "",
          "## Stores", "", table(["Store", "Products", "In stock", "Shared with other stores", "Cheapest", "Above cheapest, average"], stores), "",
          "## Biggest price drops", "", table(["Product", "Store", "Before", "Now"], [[label(i), s, money(same[i, s][0]), money(same[i, s][1])] for i, s in drops]) if drops else "None", "",
          "## Biggest price rises", "", table(["Product", "Store", "Before", "Now"], [[label(i), s, money(same[i, s][0]), money(same[i, s][1])] for i, s in ups]) if ups else "None", "",
          "## Biggest gaps between stores", "", table(["Product", "Cheapest", "Most expensive", "Gap"],
                [[label(i), f"{min(multi[i], key=multi[i].get)} {money(min(multi[i].values()))}", f"{max(multi[i], key=multi[i].get)} {money(max(multi[i].values()))}",
                  money(round(max(multi[i].values()) - min(multi[i].values()), 2))] for i in gaps]) if gaps else "None", "",
          "## How to read this", "",
          "These are listed prices from store websites, not sales. The change compares the same product in the same store. A product matched wrongly between stores can still appear in the gaps list."]
    if missing:
        md.append(f"Some days are missing for: {', '.join(sorted(missing))}.")
    if live:
        md[2] += " This page refreshes every morning."
        if len(days) == 1:
            md[2] += " **First day of saving: price changes start to show from tomorrow.**"
        old = sorted((arc / "reports").glob("*.md"), reverse=True)
        md += ["", "## All reports", ""] + ([f"- [{f.stem}](reports/{f.name})" for f in old] or ["The first weekly report comes on Sunday, the first monthly report on the 1st of the month."])
        (arc / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"live report: {len(days)} days, {len(multi)} shared products")
        return
    out = arc / "reports"
    out.mkdir(exist_ok=True)
    (out / f"{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(out / f"{name}-prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "product", "brand", "section", "store", "price_start", "price_end", "in_stock_end"])
        for k in sorted(b):
            if b[k][1] >= 0:
                r = P.get(k[0], {})
                w.writerow([k[0], r.get("name", ""), r.get("brand", ""), r.get("category", ""), k[1], a[k][0] if k in a else "", b[k][0], b[k][1]])
    print(f"wrote {name}: {len(days)} days, {len(multi)} shared products")


def main(arc, start=None, end=None):
    if start:
        return build(arc, start, end, f"{start}_{end}", f"Market report {start} to {end}")
    t = D.today()
    if t.weekday() == 6:  # Sunday: the week that ended yesterday
        s, e = t - datetime.timedelta(days=7), t - datetime.timedelta(days=1)
        build(arc, s.isoformat(), e.isoformat(), f"weekly-{e}", f"Weekly market report, {s:%d %b} to {e:%d %b %Y}")
    if t.day == 1:
        e = t - datetime.timedelta(days=1)
        build(arc, e.replace(day=1).isoformat(), e.isoformat(), f"monthly-{e:%Y-%m}", f"Monthly market report, {e:%B %Y}")
    build(arc, (t - datetime.timedelta(days=30)).isoformat(), t.isoformat(), "live", "Habibi Deals: Jordan market report", live=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
