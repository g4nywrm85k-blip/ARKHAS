import requests,re,concurrent.futures as cf
H={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
C={"Yellow Store":["yellowstorejo.com","yellow-store.jo","yellowstore.jo","yellowstore-jo.com"],
"Platinum":["platinum.jo","platinumstorejo.com","platinum-jo.com","platinumstore.jo"],
"Al-Aryan Mobile":["alaryanmobile.com","alaryan.jo","aryanmobile.com","alaryanmobile.jo"],
"Jarir Jordan":["jarirjordan.com","jarir.jo","jarirstore.jo","jarirstore.com"],
"Ammar Mobile":["ammarmobile.com","ammarmobile.jo","ammar-mobile.com"],
"BMS MENA":["bmsmena.com","bms-mena.com","bms.jo"],
"Hawaii Telecom":["hawaiitelecom.jo","hawaii.jo","hawaiitelecom.com","hawaiijo.com"],
"Al-Mohanad Tech":["almohanadtech.com","mohanadtech.com","al-mohanad.com","almohanad.jo"],
"Nasertech":["nasertech.jo","nasertech.com","nasertechjo.com"],
"Smart Tablets":["smarttablets.jo","smart-tablets.com","smarttabletsjo.com"],
"Al-Samman":["alsammancomputer.com","samman.jo","alsamman.jo","samman-computer.com"],
"APEX":["apex.jo","apexjo.com","apexjordan.com","apex-jo.com"],
"Compu Jordan":["compujordan.com"],
"GDS":["gds.jo"],
"Gamers JO":["gamers.jo","gamers-jo.com","gamersjo.com"],
"CSE Jordan":["cse.jo"],
"Macfront":["macfront.jo","macfront.com","macfrontjo.com"],
"White Angel":["whiteangel.jo","whiteangelcomputer.com","white-angel.com","whiteangeljo.com"],
"Midas":["midascomputers.jo","midas.jo","midascomputercenter.com","mcc-jo.com"],
"Pro4Card":["pro4card.com","pro4card.jo"],
"Abulawi":["abulawi.com","abulawi.jo","abuluwi.com","abulawistores.com"],
"Number One":["numberonestore.com","numberone.jo","n1store-jo.com","numberonestore.jo"],
"Aladdin":["aladdinstore.jo","aladdinstorejo.com","aladdin.jo"],
"Al-Ruwwad":["alruwwad.com","alruwad.jo","ruwwad.jo","alruwwad.jo"],
"Gameak":["gameak.com","gameak.jo"]}
def get(u):
    try:
        r=requests.get(u,headers=H,timeout=25); return r
    except Exception as e: return type(e).__name__
def one(d):
    r=get("https://"+d+"/")
    if isinstance(r,str): return f"{d} err {r}"
    t=r.text
    title=" ".join(re.findall(r"<title[^>]*>(.*?)</title>",t,re.S)[:1]).strip()[:90]
    plat=[n for n,k in (("shopify","cdn.shopify"),("woo","woocommerce"),("opencart","catalog/view"),("salla","salla."),("zid","zid.store"),("magento","Magento"),("nop","nopCommerce")) if k in t]
    rob=get("https://"+d+"/robots.txt"); rb=""
    if not isinstance(rob,str) and rob.ok: rb="disallow-all" if re.search(r"(?mi)^user-agent:\s*\*[^\S\n]*\n(?:(?!user-agent).*\n)*?disallow:\s*/\s*$",rob.text) else "robots ok"
    return f"{d} {r.status_code} {r.url[:60]} len={len(t)} JOD={len(re.findall(r'JOD|JD|د\.أ|د\.ا|دينار',t))} {plat} {rb} | {title}"
with cf.ThreadPoolExecutor(12) as ex:
    res={(n,d):ex.submit(one,d) for n,l in C.items() for d in l}
    for (n,d),f in res.items():
        s=f.result()
        if " err " not in s: print(n,"::",s)
    for n in C:
        if all(" err " in res[(n,d)].result() for d in C[n]): print(n,":: NO ADDRESS FOUND")
