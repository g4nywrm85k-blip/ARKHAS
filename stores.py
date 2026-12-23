"""Store list for the Habibi Deals price bots.

status:
  "ready" = the data format was checked on the live site
  "off"   = excluded, not checked or shown
  "test"  = run `python run.py --test` once and check the output
"""

STORES = [
    # Shopify stores: public product feed (all three checked)
    {"name": "Xmart", "bot": "shopify", "base": "https://www.xmart.jo", "status": "ready"},
    {"name": "Cart", "bot": "shopify", "base": "https://cart.jo", "status": "ready"},
    {"name": "SmartBuy", "bot": "shopify", "base": "https://smartbuy-me.com", "status": "ready"},

    {"name": "Jafar Shop", "bot": "shopify", "base": "https://www.jafarshop.com", "status": "ready"},
    {"name": "iGeek", "bot": "shopify", "base": "https://igeekjo.com", "status": "ready"},

    # Product sitemap + schema.org data on each product page
    {"name": "Haider Murad", "bot": "sitemap", "base": "https://hmg.jo",
     "product": r"hmg\.jo/product/", "swap": (r"hmg\.jo/product/", "hmg.jo/en/product/"), "status": "ready"},
    {"name": "Smart Touch", "bot": "sitemap", "base": "https://www.smarttouchjo.com",
     "product": r"/p/\d+", "status": "ready"},
    # Darwish answers our bot with 403 Forbidden (checked 2026-12-23). Off until the store agrees.
    {"name": "Darwish", "bot": "magento", "base": "https://darwishelectronics.jo",
     "pages": ["/en/all-products-0.html"], "status": "off"},
    # JoCell is now called Cart (same store, already above)

    # WooCommerce: store API (checked; lang=en gives English names)
    {"name": "Leaders Center", "bot": "woocommerce", "base": "https://leaders.jo", "status": "ready"},

    # nopCommerce: category pages
    {"name": "Zain", "bot": "nopcommerce", "base": "https://eshop.jo.zain.com",
     "pages": ["/en/mobile-phones", "/en/best-seller"], "status": "off"},
    {"name": "Orange", "bot": "browser", "base": "https://eshop.orange.jo",
     "pages": ["/en/mobile-phone"], "status": "test"},

    # Browser bot: opens the page like Chrome and reads every product card that shows a price.
    # No store-specific selectors needed; only the page addresses.
    # Samsung moved its Jordan shop pages to samsung.com/levant (old address is an empty page, checked 2026-12-23)
    {"name": "Samsung", "bot": "samsung", "base": "https://www.samsung.com/levant",
     "pages": ["/smartphones/all-smartphones/", "/tablets/all-tablets/", "/tvs/all-tvs/",
               "/refrigerators/all-refrigerators/", "/washers-and-dryers/all-washers-and-dryers/"], "status": "test"},
    # Carrefour: carrefourjordan.com no longer resolves (checked 2026-12-23). Off until a new address is found.
    {"name": "Carrefour", "bot": "browser", "base": "https://www.carrefourjordan.com",
     "pages": ["/mafjor/en/c/NFJOR4000000"], "status": "off"},
    {"name": "Talabat Mart", "bot": "browser", "base": "https://www.talabat.com",
     "pages": ["/jordan/talabat-mart/electronics/mobiles-accessories"], "status": "test"},
    {"name": "Ubuy", "bot": "browser", "base": "https://www.ubuy.com.jo",
     "pages": ["/en/category/mobiles-tablets"], "status": "off",
     "note": "+ shipping & customs at checkout"},
]
