# Habibi Deals: daily electronics prices in Jordan

Every night: collect prices from 10 official stores -> group the same product -> update the website.

```
run.py    collects prices      -> data/prices-DATE.csv, data/health-DATE.txt
match.py  groups products      -> site/list.json
site/     the website (index.html reads list.json)
```

## Test on your computer
```
pip install -r requirements.txt
python -m playwright install chromium
python run.py --test        # first 3 products + count for each store
python run.py               # full run
python match.py             # build site/list.json
cd site && python -m http.server 8000   # open http://localhost:8000
```
Send the `--test` output back for any store marked LOW or FAIL.

## Run it automatically (free, on GitHub)
1. Create a GitHub account and a new repository, and upload this folder.
2. Settings > Pages > Source: **GitHub Actions**.
3. Actions tab > "Daily prices" > **Run workflow** (first run by hand).
It then runs every night at 3:00 Amman time and the site updates itself.
The site address will be `https://YOUR-NAME.github.io/REPO-NAME/` until you connect your own domain.

## Store status
| Store | Bot | Checked on live site |
|---|---|---|
| Xmart, Cart, SmartBuy | Shopify feed | yes |
| Leaders Center | WooCommerce API | yes |
| Orange | browser bot | yes |
| Talabat Mart | browser bot | yes |
| Samsung | own bot (samsung.com/levant) | see latest run |
| Zain | page reader | no: connection from GitHub times out |
| Ubuy | browser bot | no: site returns errors |
| Carrefour | off | address no longer exists |

## How matching works
Only electronics and home appliances are kept. The same maker model number (UA65M70HAUXTW), or for
phones the same model name + storage + RAM, joins stores. See the top of `match.py`.

## Not built yet
- Price alerts (the button is there; sending needs WhatsApp/email setup)
- Click tracking for store commissions
