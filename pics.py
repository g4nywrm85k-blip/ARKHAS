import base64, io, json, os, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import requests
from PIL import Image
from bots import HEADERS
P = json.load(open("pics.json")); by = defaultdict(list)
for i, u in P.items(): by[urlsplit(u).netloc].append((i, u))
def shop(L):
    out, bad = {}, 0
    for i, u in L:
        try:
            r = requests.get(u, headers=HEADERS, timeout=30); r.raise_for_status()
            m = Image.open(io.BytesIO(r.content)).convert("RGBA"); b = Image.new("RGBA", m.size, "white"); b.alpha_composite(m); b = b.convert("RGB"); b.thumbnail((260, 260))
            f = io.BytesIO(); b.save(f, "WEBP", quality=68); out[i] = "data:image/webp;base64," + base64.b64encode(f.getvalue()).decode()
        except Exception as e:
            bad += 1
            if bad == 1: print(u, repr(e)[:150])
            if bad > 8 and not out: break
        time.sleep(.5)
    print(urlsplit(L[0][1]).netloc, len(out), "of", len(L), flush=True); return out
A = {}
with ThreadPoolExecutor(20) as T:
    for o in T.map(shop, by.values()): A.update(o)
os.makedirs("o", exist_ok=True); json.dump(A, open("o/pics.json", "w")); print("pictures", len(A))
