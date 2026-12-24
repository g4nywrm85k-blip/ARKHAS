# One sitemap read and ONE product page, with our normal named reader. No retries.
import re, time, requests
H = {"User-Agent": "HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
get = lambda u: requests.get(u, headers=H, timeout=60)
r = get("https://www.dumyah.com/robots.txt"); print("robots", r.status_code, r.text[:1500])
url = re.findall(r"(?im)^sitemap:\s*(\S+)", r.text) or ["https://www.dumyah.com/sitemap.xml"]
page = None; nxt = url[0]
for _ in range(3):
    time.sleep(3); s = get(nxt); L = re.findall(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]\s]+)", s.text); print("sitemap", nxt, s.status_code, len(L), L[:3])
    if not L: break
    if "<sitemapindex" in s.text: nxt = next((u for u in L if "product" in u), L[0]); continue
    page = L[len(L)//2]; break
if page:
    time.sleep(3); p = get(page); print("PAGE", page, p.status_code, len(p.text), re.findall(r"<title>(.*?)</title>", p.text, re.S)[:1], "price in page:", bool(re.search(r'"price"|JOD|دينار', p.text)))
