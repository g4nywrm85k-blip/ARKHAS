"""The Saudi edition's data files, made with the same matching as Jordan's:  python saudi_site.py prices-sa-DATE.csv.gz [more-*.csv.gz ...] <folder>
match.py's limits (a phone under 45 is no phone...) are in dinars, so prices go in as dinars and come out as riyals again."""
import csv, gzip, pathlib, re, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent)]
import stores
RATE = 5.29  # riyals in a dinar; both are tied to the dollar. Used only to sort products, never shown
INFO = {  # name: (address, section in match.py, note)
    "eXtra": ("https://www.extra.com/en-sa", ""), "Jarir": ("https://www.jarir.com/sa-en", ""), "Almanea": ("https://www.almanea.sa/en", ""), "Alkhunaizan": ("https://www.alkhunaizan.sa/en", ""),
    "Tamkeen": ("https://tamkeenstores.com.sa/en", ""), "SACO": ("https://www.saco.sa/en", ""), "Alsaif Gallery": ("https://alsaifgallery.com/en", ""), "Hnak": ("https://hnak.com/en", ""),
    "Redsea": ("https://redsea.com/en", ""), "BH Store": ("https://bhstore.com.sa/en", ""), "Abdul Wahed": ("https://www.abdulwahed.com/en", ""), "Apple": ("https://www.apple.com/sa", ""),
    "Sony World": ("https://sonyworld.sa", ""), "Infiniarc": ("https://www.infiniarc.com", ""), "Zagzoog": ("https://zagzoog.com", ""), "Samsung": ("https://www.samsung.com/sa_en", ""), "Zamil AC": ("https://zamilac.com", ""),
    "Mumzworld": ("https://www.mumzworld.com/sa-en", ""), "Decathlon": ("https://decathlon.com.sa/en", "sports"), "Samsonite": ("https://samsonite.com.sa", "")}


def rows(files):
    seen = {}
    for f in files:
        with gzip.open(f, "rt", encoding="utf-8", newline="") as i:
            for r in csv.DictReader(i):
                p = float(r["price"] or 0)
                if r["cur"] != "SAR" or p <= 0 or r["store"] not in INFO:
                    continue
                old = float(r["old"] or 0)
                title = re.sub(r"\s*- Jarir Bookstore KSA$", "", r["title"], flags=re.I).strip()
                title = re.sub(r"\bcovers? up to\b", "up to", title, flags=re.I)  # an air purifier's room size is not a cover
                path = " ".join(r["url"].split("/")[4:-1]) if r["store"] == "eXtra" else r.get("cat") or ""
                path = re.sub(r"Default Category,?", "", path)
                if re.search(r"\bA/?C\b|air.?condition", title, re.I) and re.search(r"btu|\bton|\bTR\b", title, re.I):
                    path = "air conditioner"  # the Saudi way to write it: "Zamil - Window AC - 18,000 BTU"
                if r["store"] == "Samsonite":
                    path = "backpack" if re.search("backpack", title, re.I) else "luggage suitcase"  # its names say only "Samsonite ZENPOD"
                seen.setdefault((r["store"], r["url"], r["sku"]), {
                    "store": r["store"], "title": title, "variant": "", "sku": r["sku"] or r["mpn"], "price_jod": p / RATE,
                    "old_price_jod": old / RATE if old > p else "", "in_stock": r["stock"] in ("InStock", "LimitedAvailability"), "url": r["url"], "image": r["image"],
                    "category": re.sub(r"[-/>|,]+", " ", path), "note": "", "vendor": r["brand"], "gtin": r["gtin"]})
    return list(seen.values())


def sar(v):
    return round(v * RATE, 2) if v else v


def main(files, out):
    stores.STORES[:] = [{"name": n, "base": b, "status": "ready", **({"section": s} if s else {})} for n, (b, s) in INFO.items()]
    import match
    out = pathlib.Path(out)
    work = out.parent / (out.name + "-work")
    work.mkdir(parents=True, exist_ok=True)
    R = rows(files)
    with open(work / "prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(R[0])); w.writeheader(); w.writerows(R)
    write = match.write_site

    def riyals(d, meta, items, offers, hist, dump, drops, shops, full):
        offers = {k: [[o[0], sar(o[1]), sar(o[2]), *o[3:]] for o in v] for k, v in offers.items()}
        done = set()
        for v in full.values():
            for o in v:
                if id(o) not in done:
                    done.add(id(o)); o["price_jod"], o["old_price_jod"] = sar(o["price_jod"]), sar(o["old_price_jod"])
        for p in [*items, *drops]:
            p["p"], p["o"] = sar(p["p"]), sar(p["o"])
            if "q" in p:
                p["q"] = sar(p["q"]); p["d"] = round(p["q"] - p["p"], 2)
            else:
                live = [o[1] for o in offers[p["i"]] if o[3]]
                p["d"] = round(max(max(live) - min(live) if len(live) > 1 else 0, p["o"] - p["p"] if p["o"] else 0), 2)
        write(d, meta, items, offers, {k: [[a, sar(b)] for a, b in h] for k, h in hist.items()}, dump, drops, shops, full)

    match.write_site = riyals
    match.main(str(work / "prices.csv"), str(out / "list.json"))


if __name__ == "__main__":
    main(sys.argv[1:-1], sys.argv[-1])
