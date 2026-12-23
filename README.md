# Habibi Deals: daily prices in Jordan

Website: https://habibideal.com (domain at Porkbun). Every night at 3:00 Amman time GitHub collects prices from 34 stores,
groups the same product and updates the site by itself.

```
stores.py       the list of stores (switch one off with "status": "off")
bots.py         how each kind of store website is read
run.py          collects prices       -> data/prices-DATE.csv, health-DATE.txt, alert.txt (what broke)
sections.py     what is a tool, toy, perfume... (everything that is not electronics)
match.py        groups products       -> site/list.json, offers-*.json, history-*.json
seo.py          pages for Google     -> site/ar/, site/en/, site/sitemap.xml
site/index.html the website itself (Arabic and English)
archive.py, report.py   long-term archive and market reports (not connected yet: need a private place)
weekly_email.py builds the weekly deals email
.github/workflows/daily.yml   the nightly update
```

## What is remembered between nights ("data" branch)
| File | What |
|---|---|
| history.json.gz | price history of every product |
| ids.json.gz | which product each store page belongs to, so history and shared links never break |
| pages.json.gz | what each product page said last time |
| good.json, alert.txt | last good count of each store, and tonight's problems |
| prices-DATE.csv.gz | raw prices, last 40 days |

## Run it on a computer
```
pip install -r requirements.txt
python -m playwright install chromium
python run.py --test Xmart Cart         # try some stores, saves nothing
MINUTES=5 python run.py && python match.py
cd site && python -m http.server 8000   # open http://localhost:8000
```

## Put it on a new GitHub account from the backup
1. New repository, upload this folder. Settings > Pages > Source: **GitHub Actions**, custom domain habibideal.com.
2. Create a branch called `data` with the files of the backup's data folder.
3. Actions > "Daily prices" > **Run workflow**.

## Stores
Xmart, Cart, SmartBuy, Jafar Shop, iGeek, Haider Murad, Smart Touch, IKEA, Straps JO, DNA, Cellbay, eStore, Ward Mobile, iService, PC Circle, WeTechJo, YouCam, New Vision, Homeplug, Garmin Jordan, City Center, GTS, MIDTeks, Oriental Store, Eagle Computer, Ayyad PC, The Professional, Abu Tawileh, Newton, Action Market, Bashiti Hardware, Bashiti Depot, Bashiti Stores, Amman Hardware, Safari Hardware, Al Mashreq, Istiklal Library, Samir & Ghassan, Shalati, Kenzi, The Outfit, Bambini JO, HUNA, Zananiri, Beauty Box, Taj Class, Skinior, Top Beauty, Health Boutique, Brothers Sport, Baraka Sports, Anker Jordan, Leaders Center, Orange, Samsung, Talabat Mart.

Off: Darwish, Zain, Carrefour, Ubuy.

## How matching works
The same maker model number (UA65M70HAUXTW), or for phones the same model name + storage + RAM, joins stores.
If unsure, products stay separate. See the top of `match.py`.

## Not built yet
- Price alerts (the button is there; sending needs an email or WhatsApp setup)
- Click counter: ready in `site/index.html` (`COUNTER`), needs the free GoatCounter account code
