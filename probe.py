import os,sys,re,requests,bots,csv,glob,run,match,sections,subprocess
os.environ["MINUTES"]="5"
sys.argv=["run.py","PRINTie 3D","Amman 3D"]
try: run.main()
except SystemExit as e: print("ZZ exit",e)
f=glob.glob("data/prices-*.csv")[0]; R=list(csv.DictReader(open(f)))
print("ZZ img",sum(bool(r["image"]) for r in R if r["store"]=="Amman 3D"),[r["image"][:80] for r in R if r["store"]=="Amman 3D"][:1])
for r in R:
    if r["store"]=="Amman 3D": print("ZZ K",sections.three_d(sections.tidy_3d(r["title"]),r["category"],float(r["price_jod"]),True),sections.tidy_3d(r["title"])[:60],r["price_jod"])
open("site/history.json","w").write("{}"); print("ZZ",subprocess.run([sys.executable,"match.py",f,"site/list.json"],capture_output=True,text=True).stdout[-200:])
import json
for p,v in json.load(open("data/offers.json"))["offers"].items():
    if len(v)>1: print("ZZ M",[(o[0],o[1],o[3]) for o in v],v[0][4][-45:])
h=requests.get("https://store.3dio.io/",headers=bots.HEADERS,timeout=30).text
L=sorted(set(re.findall(r'href="(https://store\.3dio\.io/[^"#?]+\.html)"',h))); print("ZZ cats",len(L),L[:45])
for u in [x for x in L if re.search("fdm|resin|filament|printer",x)][:3]:
    q=requests.get(u,headers=bots.HEADERS,timeout=30).text; print("ZZ C",u,q.count("product-item-info"),re.findall(r'data-price-amount="([^"]+)"',q)[:6],[re.sub(r"\s+"," ",x) for x in re.findall(r'product-item-link"[^>]*>(.*?)<',q,re.S)][:6],re.findall(r'(?:JOD|JD|USD|\$)\s?[\d.,]+',q)[:4])
