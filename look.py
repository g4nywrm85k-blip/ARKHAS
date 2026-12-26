import time, re
import bots
from bs4 import BeautifulSoup
from stores import STORES
s = next(x for x in STORES if x["name"] == "Mediatek")
seen = []
for p in ("backdrops", "backdrop-support", "light-stands", "light-triggers", "bags-backpacks", "batteries-n-grips"):
    try:
        t = time.time()
        if "Mediatek" in bots.TAB and not seen:
            bots.TAB["Mediatek"][2].on("response", lambda r: r.request.resource_type == "document" and print("  LOOK answer", r.status, r.url))
            seen.append(1)
        h = bots._open(s, s["base"] + "/index.php/" + p)
        b = BeautifulSoup(h, "html.parser")
        print("LOOK", p, round(time.time() - t), "s", len(h), "cards", len(b.select(s["card"])), "|", b.title and b.title.get_text(strip=True), "|", bots.TAB["Mediatek"][2].url)
        if not b.select(s["card"]):
            print("LOOK text", re.sub(r"\s+", " ", b.get_text(" "))[:500])
    except Exception as e:
        print("LOOK", p, repr(e)[:300])
    time.sleep(5)
bots._shut(s)
