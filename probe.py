import os,sys,csv,glob,collections,run,match,sections
os.environ["MINUTES"]="24"
sys.argv=["run.py","PRINTie 3D","MikroElectron"]
try: run.main()
except SystemExit as e: print("ZZ exit",e)
for f in glob.glob("data/prices-*.csv"):
    R=list(csv.DictReader(open(f)))
    for s in ("PRINTie 3D","MikroElectron"):
        v=[r for r in R if r["store"]==s]; print("ZZ ST",s,len(v),"stock",sum(str(r["in_stock"]).lower() in("true","1") for r in v),"img",sum(bool(r["image"]) for r in v))
        for r in v: print("ZZ  ",sections.three_d(r["title"],r["category"],float(r["price_jod"]),True),"|",r["title"][:75],"|",r["price_jod"],r["in_stock"],r["category"][:30])
