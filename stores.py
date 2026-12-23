"""Store list for the Arkhas price bots.

status:
  "ready" = the data format was checked on the live site
  "test"  = run `python run.py --test` once and check the output
"""

STORES = [
    # Shopify stores: public product feed (all three checked)
    {"name": "Xmart", "bot": "shopify", "base": "https://www.xmart.jo", "status": "ready"},
    {"name": "Cart", "bot": "shopify", "base": "https://cart.jo", "status": "ready"},
    {"name": "SmartBuy", "bot": "shopify", "base": "https://smartbuy-me.com", "status": "ready"},

    # WooCommerce: store API (checked; lang=en gives English names)
    {"name": "Leaders Center", "bot": "woocommerce", "base": "https://leaders.jo", "status": "ready"},

    # nopCommerce: category pages
    {"name": "Zain", "bot": "nopcommerce", "base": "https://eshop.jo.zain.com",
     "pages": ["/en/mobile-phones", "/en/best-seller"], "status": "test"},
    {"name": "Orange", "bot": "browser", "base": "https://eshop.orange.jo",
     "pages": ["/en/mobile-phone"], "status": "test"},

    # Browser bot: opens the page like Chrome and reads every product card that shows a price.
    # No store-specific selectors needed; only the page addresses.
    {"name": "Samsung", "bot": "browser", "base": "https://shop.samsung.com/jo",
     "pages": ["/smartphones/all-smartphones/"], "status": "test"},
    # Carrefour: carrefourjordan.com no longer resolves (checked 2026-12-23). Off until a new address is found.
    {"name": "Carrefour", "bot": "browser", "base": "https://www.carrefourjordan.com",
     "pages": ["/mafjor/en/c/NFJOR4000000"], "status": "off"},
    {"name": "Talabat Mart", "bot": "browser", "base": "https://www.talabat.com",
     "pages": ["/jordan/talabat-mart/electronics/mobiles-accessories"], "status": "test"},
    {"name": "Ubuy", "bot": "browser", "base": "https://www.ubuy.com.jo",
     "pages": ["/en/category/mobiles-tablets"], "status": "test",
     "note": "+ shipping & customs at checkout"},
]
