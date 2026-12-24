"""The "Buy all" button of the newlywed list. Runs after match.py.

We sell nothing, so there is no single checkout. Instead: find the fewest Shopify stores that together have the whole list in stock,
and give the page what it needs to open each store with the cart already filled (a normal Shopify link: /cart/<variant>:1,<variant>:1).
Every price is read again from the store's own product page first; an item that is sold out or changed price is left out.
If anything here fails, the list stays as it was, without the button.

  site/d/newlyweds.json: each item gets "b": {store: [price, variant id]}
  site/d/buyall.json:    [[store, address], ...] the stores to use, in order
"""
import itertools
import json
import pathlib
import re
import time
from urllib.parse import urlsplit

import requests

from bots import HEADERS, PAUSE
from stores import STORES

SITE = pathlib.Path("site/d")
SHOPS = {s["name"]: s["base"] for s in STORES if s["bot"] == "shopify" and s["status"] == "ready"}
MOST = 5  # more stores than this is not "buy all" any more


def plan(rows, names):
    """The fewest stores that cover the most items; between equals, the cheapest total."""
    best = None
    for k in range(1, MOST + 1):
        for c in itertools.combinations(sorted(names), k):
            got = [min(r[s] for s in c if s in r) for r in rows if any(s in r for s in c)]
            key = (-len(got), k, sum(got))
            if best is None or key < best[0]:
                best = (key, c)
    return best[1] if best else ()


def variant(url, price):
    """Id of the variant that costs this much and is in stock, from the store itself. None = leave it out."""
    p = urlsplit(url)
    r = requests.get(f"{p.scheme}://{p.netloc}{p.path}.js", headers=HEADERS, timeout=40)
    time.sleep(PAUSE)
    if not r.ok:
        return None
    want = re.search(r"variant=(\d+)", p.query)
    ok = [v for v in r.json()["variants"] if v["available"] and abs(v["price"] / 100 - price) < .02 and (not want or str(v["id"]) == want[1])]
    return ok[0]["id"] if ok else None


def main():
    path = SITE / "newlyweds.json"
    groups = json.loads(path.read_text(encoding="utf-8"))
    items = [r for g in groups for r in g["items"]]
    offers = []
    for r in items:
        pid = r["p"]["i"]
        o = json.loads((SITE / "p" / f"{pid[:2]}.json").read_text(encoding="utf-8"))[pid][1]
        offers.append({x[0]: (x[1], x[4]) for x in o if x[3] and x[0] in SHOPS})
        r["b"] = {}
    done, chosen = {}, ()
    for _ in range(3):  # a store that turns out to be sold out can change which stores are best
        rows = [{s: p for s, (p, u) in o.items() if done.get((n, s), True) is not None} for n, o in enumerate(offers)]
        chosen = plan(rows, {s for r in rows for s in r})
        todo = [(n, s) for n, r in enumerate(rows) for s in r if s in chosen and (n, s) not in done]
        for n, s in todo:
            try:
                done[(n, s)] = variant(offers[n][s][1], offers[n][s][0])
            except (requests.RequestException, ValueError, KeyError):
                done[(n, s)] = None
        if all(done[k] for k in todo):
            break
    for n, r in enumerate(items):
        r["b"] = {s: [offers[n][s][0], done[(n, s)]] for s in chosen if s in offers[n] and done.get((n, s))}
    have = [r for r in items if r["b"]]
    if len(have) < len(items) * .7:
        print("buy all: only", len(have), "of", len(items), "- button left out")
        return
    path.write_text(json.dumps(groups, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (SITE / "buyall.json").write_text(json.dumps([[s, SHOPS[s]] for s in chosen], ensure_ascii=False), encoding="utf-8")
    print("buy all:", len(have), "of", len(items), "items at", ", ".join(chosen), round(sum(min(x[0] for x in r["b"].values()) for r in have), 2), "JOD")
    print("left out:", [(items[n]["en"], s) for (n, s), v in done.items() if not v])


if __name__ == "__main__":
    main()
