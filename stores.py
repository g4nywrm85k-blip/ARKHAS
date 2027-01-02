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
    # Trust Energy, the EcoFlow agent in Jordan (the shop calls itself EcoFlow Jordan); /en gives the English names
    {"name": "EcoFlow Jordan", "bot": "shopify", "base": "https://www.trustenergy-jo.com/en", "status": "ready"},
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

    # ---- added 2026-12-23. Each one was checked: real shop in Jordan (address, showroom or brand agency), prices in JOD,
    # and its robots.txt allows reading product pages.
    {"name": "IKEA", "bot": "ikea", "base": "https://www.ikea.com/jo", "status": "ready"},
    {"name": "Straps JO", "bot": "shopify", "base": "https://www.strapsjo.com", "status": "ready", "small": True,
     "note": "Independent store, pre-order"},
    {"name": "DNA", "bot": "shopify", "base": "https://dna.jo", "status": "ready"},              # Apple reseller, City Mall
    {"name": "AOT Electronics", "bot": "woocommerce", "base": "https://aot-electronics.com", "status": "ready"},  # Khalda; home appliances, added 2026-12-29
    {"name": "Naya Electronics", "bot": "sitemap", "base": "https://nayaelectronics.com", "product": r"nayaelectronics\.com/product/", "kind_from_og": True, "status": "ready"},  # home appliances, delivers across Jordan; added 2026-12-29
    {"name": "Mamba Gears", "bot": "sitemap", "base": "https://mambagears.com", "product": r"mambagears\.com/(?!profile|orders|checkout)[a-z0-9-]+/[a-z0-9-]+/[a-z0-9-]+$", "plain": True, "near": "both", "urlcat": True, "status": "ready"},  # computers and gear, Amman; added 2026-12-29
    {"name": "Mega Electronics (Aqaba)", "bot": "shopify", "base": "https://megaaqaba.com", "status": "ready"},  # Aqaba, shop since 2009; added 2026-12-28
    {"name": "Cellbay", "bot": "shopify", "base": "https://www.cellbay.jo", "status": "ready"},   # Apple reseller
    {"name": "eStore", "bot": "shopify", "base": "https://estorejo.com", "status": "ready"},      # Apple reseller, Mecca St
    {"name": "Ward Mobile", "bot": "shopify", "base": "https://www.wardmobile.net", "status": "ready"},  # Swefieh
    {"name": "iService", "bot": "woocommerce", "base": "https://iservicejo.com", "status": "ready"},     # Gardens; also used phones
    {"name": "PC Circle", "bot": "woocommerce", "base": "https://pccircle.com", "pause": 8, "status": "ready"},
    {"name": "WeTechJo", "bot": "woocommerce", "base": "https://wetechjo.com", "status": "ready"},
    {"name": "YouCam", "bot": "woocommerce", "base": "https://www.youcamjor.com", "status": "ready"},    # Irbid, cameras
    # Camera shop, Al-Madina Al-Munawara St 114, Amman. Its manager agreed by phone on 2026-12-24 that we show its prices; read slowly, once a day.
    {"name": "Mediatek", "bot": "cards", "base": "https://www.mediatekjo.com", "status": "ready", "browser": True, "pause": 3, "step": 12, "note": "Often about 2 weeks' delivery",
     "pages": ["/index.php/" + x for x in ("mirrorless-cameras", "dslr-cameras", "camcorders", "cine-cameras", "special-cameras", "action-cameras", "lenses", "cine-lenses", "lens-adapters", "gimbal-n-stabilizers",
               "tripods-monopods", "speedlites", "led-panel-light", "led-spot-light", "fresnel-light", "stick-ring-light", "studio-light", "softboxes-umbrellas", "reflectors-diffusers", "backdrops", "backdrop-support",
               "light-stands", "light-triggers", "bags-backpacks", "batteries-n-grips", "filters", "field-monitors", "rigs-grips", "microphones", "sound-recorders", "digital-n-electronics/memory-cards")],
     "card": ".product[class*=productitem_]", "name_at": ".item-title a", "price_at": ".main-price .price", "code_at": ".jshop_code_prod span", "img": r"img_products/"},
    {"name": "New Vision", "bot": "woocommerce", "base": "https://newvision.jo", "status": "ready"},     # LG agent
    {"name": "Homeplug", "bot": "magento", "base": "https://homeplug.jo", "status": "ready",
     "pages": ["/en/shop-by-category/built-in.html", "/en/shop-by-category/freestanding.html", "/en/shop-by-category.html"]},
    {"name": "Garmin Jordan", "bot": "sitemap", "base": "https://garmin.jo", "product": r"garmin\.jo/p/", "plain": True,
     "prefix": "Garmin", "category": "Smart watches", "status": "ready"},  # authorised distributor, 7th Circle
    {"name": "City Center", "bot": "sitemap", "base": "https://citycenter.jo", "product": r"citycenter\.jo/[^/?]{12,}$", "status": "ready"},
    {"name": "GTS", "bot": "sitemap", "base": "https://gts.jo", "product": r"gts\.jo/[^/?]{12,}$", "status": "ready"},
    {"name": "MIDTeks", "bot": "sitemap", "base": "https://midteks.com", "product": r"midteks\.com/[^/?]{12,}$", "status": "ready"},
    {"name": "Oriental Store", "bot": "sitemap", "base": "https://os-jo.com", "product": r"os-jo\.com/[^/?]{12,}$", "status": "ready"},
    {"name": "Eagle Computer", "bot": "sitemap", "base": "https://eagleco.net", "product": r"eagleco\.net/[^/?]{12,}$", "status": "ready"},
    {"name": "Ayyad PC", "bot": "sitemap", "base": "https://ayyadpc.com", "sitemaps": ["https://ayyadpc.com/api/v1/sitemap.xml"],
     "product": r"ayyadpc\.com/product/", "status": "ready"},
    {"name": "The Professional", "bot": "sitemap", "base": "https://www.theprofpc.com", "child": "ecommerce", "product": r"/shop/", "status": "ready"},
    {"name": "Abu Tawileh", "bot": "sitemap", "base": "https://abutawileh.com", "product": r"abutawileh\.com/p/", "status": "ready"},  # Hisense, Conti agent
    {"name": "Newton", "bot": "sitemap", "base": "https://newtonstores.com", "product": r"newtonstores\.com/shop/(?!category|cart)", "status": "ready"},
    # moved to Shopify (seen 2027-01-02). Sold-out variants there carry made-up prices (100 JD iPhones), so only what is in stock is read.
    {"name": "Action Market", "bot": "shopify", "base": "https://action.jo", "lang": "/en", "stock_only": True, "status": "ready"},
    # ---- more than electronics, added 2026-12-23. "section" = what a specialist shop sells; it decides how unclear titles are filed.
    # Tools & hardware
    {"name": "Bashiti Hardware", "bot": "shopify", "base": "https://bashitihardware.com", "section": "tools", "status": "ready"},        # Sweileh, since the 1970s
    {"name": "Bashiti Depot", "bot": "woocommerce", "base": "https://bashitidepot.com", "section": "tools", "status": "ready"},          # Tla' Al Ali
    {"name": "Bashiti Stores", "bot": "shopify", "base": "https://www.bashitistores.com", "lang": "/en", "section": "tools", "status": "ready"},  # Yousef Bashiti & Sons, Bayader and Wehdat
    {"name": "Amman Hardware", "bot": "shopify", "base": "https://www.ammanhardware.com", "lang": "/en", "section": "tools", "status": "ready"},  # online shop of the Bashiti group
    {"name": "Safari Hardware", "bot": "sitemap", "base": "https://www.safarihardware.com", "product": r"/product/", "section": "tools", "status": "ready"},
    {"name": "ESCO", "bot": "sitemap", "base": "https://esco.jo", "sitemaps": ["https://esco.jo/sitemap-products.xml"], "product": r"/en/products/",
     "alt": True, "section": "tools", "status": "off"},  # its pages say price 0: prices only on request (checked 2026-12-23)
    # Stationery and toys
    {"name": "Al Mashreq", "bot": "shopify", "base": "https://www.almashreqjo.com", "section": "stationery", "status": "ready"},
    {"name": "Istiklal Library", "bot": "shopify", "base": "https://istiklallibrary.com", "section": "stationery", "status": "ready"},   # since 1940
    {"name": "Samir & Ghassan", "bot": "cards", "base": "https://samirandghassan.com", "section": "stationery", "status": "ready", "pages": ["/art-supplies"],
     "card": ".product-layout", "name_at": "h4 a", "price_at": ".price"},                                                               # since 1978
    {"name": "Shalati", "bot": "sitemap", "base": "https://www.shalati.com", "sitemaps": ["https://www.shalati.com/sitemap/sitemap.xml"], "child": "products",
     "product": r"/en/", "urlcat": True, "section": "toys", "status": "ready"},
    {"name": "Kenzi", "bot": "cards", "base": "https://www.kenzionline.com", "section": "toys", "status": "ready", "pages": ["/en/toys-834"],
     "card": ".product-card", "name_at": ".product-title", "price_at": ".price-section", "now_at": ".current-price", "was_at": ".old-price"},
    {"name": "The Outfit", "bot": "woocommerce", "base": "https://theoutfit.me", "section": "toys", "status": "ready"},                  # Mecca Street
    # Baby, home and mixed
    {"name": "Bambini JO", "bot": "shopify", "base": "https://www.bambinijo.com", "tags": True, "status": "ready"},
    {"name": "HUNA", "bot": "shopify", "base": "https://shophuna.com", "tags": True, "status": "ready"},                                 # marketplace
    {"name": "Zananiri", "bot": "shopify", "base": "https://www.zananirijo.com", "lang": "/en", "section": "kitchen", "status": "ready"},  # Tefal agent
    # Perfume and beauty: OFF since 24 Dec 2026: not our segment. To bring it back: status "ready" here and sections.no_beauty. Shops selling "Dior" or "Chanel" for 12-60 JOD without saying they are inspired copies are left out on purpose.
    # 3D printing (added 23 Dec 2026). PRINTie 3D: Queen Rania St, since 2012. MikroElectron sells thousands of electronic parts: only its 3D printing products are taken.
    # JOCAM (store.jordan-automation.com) answers our bot with 403, so it is not read.
    {"name": "PRINTie 3D", "bot": "sitemap", "base": "https://printie3d.com", "product": r"printie3d\.com/en/store/[^/?]+$", "section": "3d", "own_brand": True, "status": "ready"},
    {"name": "Amman 3D", "bot": "sitemap", "base": "https://www.amman3d.com", "product": r"amman3d\.com/product-page/", "section": "3d", "own_brand": True, "status": "ready"},   # Al Yasmin
    {"name": "3D I/O", "bot": "magento", "base": "https://store.3dio.io", "section": "3d", "status": "ready", "max_pages": 30,             # Queen Rania St, East of Jordan for 3D Printers
     "pages": ["/3d-printers-more/fdm-printers.html", "/3d-printers-more/resin-printers.html", "/3d-printers-more/3d-scanners.html", "/3d-printers-more/laser-machines.html", "/3d-printers-more/multi-material.html", "/materials/3d-printing-filaments.html", "/materials/3d-printing-resins.html", "/brands/bambu-lab-5.html", "/brands/creality.html", "/brands/elegoo.html", "/brands/fillamentum.html", "/brands/formfutura.html", "/brands/formlabs.html", "/brands/micro-swiss.html", "/brands/prusa.html", "/brands/shining-3d.html", "/brands/ultimaker.html", "/brands/flux.html", "/brands/snapmaker.html"]},
    {"name": "MikroElectron", "bot": "sitemap", "base": "https://mikroelectron.com", "product": r"mikroelectron\.com/product/", "section": "3d", "cut": " | ", "own_brand": True,
     "only": r"\b3d[ -]?(?:print|pen|scan)|filament|\bpla\b|\bpetg\b|\btpu\b|creality|bambu|\bender[- ]?\d|anycubic|elegoo|esun|hot ?end|extruder|\bmk8\b|\be3d\b|nozzle|build plate|heat ?bed|\bpei\b", "status": "ready"},
    # added 23 Dec 2026; both checked: Amman address and phone, prices in JOD, robots.txt allows reading
    {"name": "Brandat", "bot": "shopify", "base": "https://brandatjordan.com", "status": "ready"},                                        # SharkNinja distributor
    {"name": "Brand VIP", "bot": "shopify", "base": "https://www.brandvip.me", "section": "beauty", "status": "off"},                    # Dabouq
    {"name": "Beauty Box", "bot": "shopify", "base": "https://beautyboxjo.com", "section": "beauty", "status": "off"},
    {"name": "Taj Class", "bot": "shopify", "base": "https://tajclass.com", "section": "beauty", "status": "off"},
    {"name": "Skinior", "bot": "sitemap", "base": "https://skinior.com", "product": r"skinior\.com/shop/(?!category|brand)", "section": "beauty", "status": "off"},
    {"name": "Top Beauty", "bot": "sitemap", "base": "https://topbeautyjo.com", "product": r"topbeautyjo\.com/shop/", "plain": True, "near": True, "pause": 4,
     "section": "beauty", "status": "off"},
    {"name": "Health Boutique", "bot": "shopify", "base": "https://healthboutiquejo.com", "section": "beauty", "status": "off"},
    # Air conditioners, heating and appliances (added 25 Dec 2026: prices in JOD, address or phone in Jordan, robots.txt allows reading)
    {"name": "Amman Cart", "bot": "shopify", "base": "https://www.ammancart.com", "skip": r"رواي|\bbooks?\b", "status": "ready"},
    {"name": "Tahboub", "bot": "shopify", "base": "https://tahboubonline.com", "status": "ready"},   # Tahboub Appliances, since 1982: Bosch, Siemens, Whirlpool, Schubert
    {"name": "Arabi E-Mart", "bot": "emart", "base": "https://arabiemart.com", "pages": ["electronics", "home", "Equipments", "kids", "Entertainment", "Cars", "esg"], "pause": 1, "status": "ready"},   # Arab Bank's marketplace, 200+ Jordanian shops
    {"name": "ElectroBuzz", "bot": "shopify", "base": "https://electro-buzz.com", "skip": r"\bbooks?\b", "status": "ready"},
    {"name": "Al Najm Al Thaqib", "bot": "solar", "base": "https://www.alnajmalthaaqib.com", "product": r"/products/tube", "status": "ready", "small": True, "note": "Installation included"},
    {"name": "Izzat Marji", "bot": "marji", "base": "https://store.marji.jo", "product": r"/en/product/", "status": "ready"},   # the Gree agent, King Abdullah II St
    {"name": "AUX Jordan", "bot": "woocommerce", "base": "https://auxjo.com", "sizes": "AUX {name} {size} Inverter Split Air Conditioner", "status": "ready"},  # Kingdom Jewel; price includes installation
    {"name": "Kettaneh", "bot": "sitemap", "base": "https://kettaneh.com.jo", "product": r"/en/categories/commercial-industrial-air-conditioning-solutions/[^/]+/[^/]+$", "own_brand": True, "status": "off"},  # the Midea agent. Let us in once, then answered 403 (25 Dec 2026): off until it agrees
    {"name": "Rokon Baghdad", "bot": "cards", "base": "https://rokonbaghdad-jo.com", "status": "ready", "tidy": True, "card": ".aiz-card-box", "name_at": "h3 a", "price_at": ".fs-14 .fw-700, .text-primary", "now_at": ".fw-700", "was_at": "del", "img": r"/uploads/",
     "pages": ["/en/category/" + x for x in ("air-conditioning-and-heating", "heaters-heating", "large-appliances", "home-appliances", "small-kitchen-appliances", "personal-care", "screen-tvs", "audio-video-devices")]},
    # Sports
    {"name": "Brothers Sport", "bot": "shopify", "base": "https://brotherssportjo.com", "section": "sports", "status": "ready"},
    {"name": "Baraka Sports", "bot": "shopify", "base": "https://www.barakasports.com", "section": "sports", "status": "ready"},         # since 1975
    # added 31 Dec 2026: TV shops with no website, a follower sent their offer posts; prices typed by hand from those posts, links open WhatsApp
    {"name": "Al Muhandis for Screens", "bot": "by_hand", "base": "https://wa.me/962795340945", "file": "hand/almuhandis.tsv", "keep": True, "logo": "https://habibideal.com/logos/almuhandis.png", "status": "ready"},  # المهندس للشاشات
    {"name": "Naza Center", "bot": "by_hand", "base": "https://wa.me/962799940161", "file": "hand/naza.tsv", "status": "off"},  # Tabarbour and Salt
    {"name": "Dumyah", "bot": "by_hand", "base": "https://www.dumyah.com", "file": "hand/dumyah.tsv", "status": "ready"},  # a first set, until it sends a product file
    # Dumyah, 24 Dec 2026: robots.txt and the sitemap (75,686 products) allow us, but category and product pages answer 403 with a check page. Off until they allow HabibiDealsPriceBot.
    # Not added: Dumyah and Bath & Body Works (answer our reader with "forbidden"), ACE (its site is an empty page), Total Tools (no prices shown),
    # V Perfumes, Abu Laila, Blue Moon, Genie (not clear that the perfumes are original), Kanzooz and Abdeen (a handful of products).
    # Not added: OfficeJo, Maysaloon, Umniat, Al Baraka Sooq (block our reader), Markat (robots.txt says no),
    # Catchy and Amman Hardware (no shop address on their site), TechWave and AmmanZone (site down on 2026-12-23).

    # ---- added 26 Dec 2026: shops also listed on another Jordan comparison site; each let our reader in, prices in JOD, robots.txt allows reading
    {"name": "Yellow Store", "bot": "woocommerce", "base": "https://yellowstore.jo", "status": "ready"},        # Irbid, Anker reseller
    {"name": "Al-Aryan Mobile", "bot": "woocommerce", "base": "https://alaryanmobile.com", "status": "ready"},
    {"name": "Al Mohanad Tech", "bot": "woocommerce", "base": "https://almohanadtech.com", "status": "ready"},  # Al Gardens
    {"name": "Pro4Card", "bot": "woocommerce", "base": "https://pro4card.com", "status": "ready"},              # Jabal Al Zohour
    {"name": "Abulawi", "bot": "woocommerce", "base": "https://abulawi.com", "ask": {"lang": None}, "status": "ready"},
    {"name": "Jarir Store Jordan", "bot": "shopify", "base": "https://jarirstore.com", "max_price": 20000, "status": "ready"},  # one webcam is listed there at 74,990
    {"name": "BMS", "bot": "shopify", "base": "https://bmsmena.com", "status": "ready"},                        # Abdoun Square
    {"name": "NaserTech", "bot": "shopify", "base": "https://nasertech.com", "status": "ready"},
    {"name": "Macfront", "bot": "shopify", "base": "https://www.macfront.com", "status": "ready"},
    {"name": "Platinum", "bot": "sitemap", "base": "https://www.platinum-jo.com", "product": r"platinum-jo\.com/items/", "status": "ready"},
    {"name": "Compu Jordan", "bot": "sitemap", "base": "https://compujordan.com", "product": r"compujordan\.com/[^/?]{12,}$", "status": "ready"},  # Gardens
    {"name": "GDS", "bot": "sitemap", "base": "https://gds.jo", "product": r"gds\.jo/[^/?]{12,}$", "status": "ready"},        # Wasfi Al Tal St
    {"name": "CSE", "bot": "sitemap", "base": "https://cse.jo", "product": r"cse\.jo/[^/?]{12,}$", "status": "ready"},        # Al-Waha Circle
    {"name": "White Angel", "bot": "sitemap", "base": "https://whiteangeljo.com", "product": r"whiteangeljo\.com/shop-categories/[^/?]+/?$", "status": "ready"},  # Al Bayader
    {"name": "Midas", "bot": "sitemap", "base": "https://mcc-jo.com", "child": "sitemap_products", "product": r"mcc-jo\.com/(?!sitemap)", "status": "ready"},       # Gardens
    {"name": "Ammar Mobile", "bot": "sitemap", "base": "https://ammarmobile.com", "child": "sitemap-products", "product": r"ammarmobile\.com/[^?]{8,}$", "status": "ready"},
    # Gamers JO shows no prices to a plain reader; Al-Ruwwad answers 403.

    # Golden Connector: exclusive Anker agent ("Anker Jordan"), Mobile Street, 7th Circle
    {"name": "Anker Jordan", "bot": "shopify", "base": "https://www.goldjo.com", "status": "ready"},

    # WooCommerce: store API (checked; lang=en gives English names)
    {"name": "Leaders Center", "bot": "shopify", "base": "https://leaders.jo", "lang": "/en", "status": "ready"},  # new Shopify site, seen 2027-01-02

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
               "/refrigerators/all-refrigerators/", "/washers-and-dryers/all-washers-and-dryers/",
               "/dishwashers/all-dishwashers/", "/air-conditioners/all-air-conditioners/"], "status": "test"},
    # Carrefour: carrefourjordan.com no longer resolves (checked 2026-12-23). Off until a new address is found.
    {"name": "Carrefour", "bot": "browser", "base": "https://www.carrefourjordan.com",
     "pages": ["/mafjor/en/c/NFJOR4000000"], "status": "off"},
    {"name": "Talabat Mart", "bot": "browser", "base": "https://www.talabat.com",
     "pages": ["/jordan/talabat-mart/electronics/mobiles-accessories"], "status": "test"},
    {"name": "Ubuy", "bot": "browser", "base": "https://www.ubuy.com.jo",
     "pages": ["/en/category/mobiles-tablets"], "status": "off",
     "note": "+ shipping & customs at checkout"},
]
