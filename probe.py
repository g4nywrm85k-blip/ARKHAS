from lib_sa import *
for u,p in [('https://alsaifgallery.com/SA_en/p-26736/lg-wtr17hhg-top-load-washer-17-kg-ai-dd-mpwtr17hhg.html','4099'),('https://alsaifgallery.com/SA_en/p-26746/toshiba-rla1-90mg5ge-gmr-sa-gas-oven-5-burners-125-l-60x90-cm-mp6944271677964.html','price'),('https://alsaifgallery.com/SA_en/p-25603/ariston-hr611ca-built-in-electric-hob-6200-w-4-burners-51-60-4-6-cm.html','price')]:
    r=g(u); t=r.text; print('##',r.status_code,len(t),r.url)
    for k in list(re.finditer(p,t))[:14]: print('   ',repr(t[max(0,k.start()-160):k.start()+160]))
    print([s[:900] for s in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S)][:2]); time.sleep(2)
for u in ['https://www.samsung.com/sa_en/sitemap.xml','https://www.samsung.com/sa_en/smartphones/all-smartphones/']:
    r=g(u); print('##',u,r.status_code if r is not None else None,len(r.text) if r is not None else 0,[x for x in re.findall(r'<loc>(.*?)</loc>',r.text)][:8] if r is not None else '')
