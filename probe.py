import json,requests,sys,stores,run,bots
h=requests.get("https://esco.jo/en/products/%D8%B4%D9%86%D8%B7%D8%A9-%D8%B9%D8%AF%D8%A9-880-%D8%BA%D8%B1%D8%A7%D9%85-finder-fd39141011/",headers=bots.HEADERS,timeout=30).text
p=bots._ld_products(h)[0]; print("ESCO",json.dumps(p.get("offers"),ensure_ascii=False)[:500])
import re; print("ESCO price text",re.findall(r".{60}(?:JOD|JD|د\.أ|دينار).{30}",re.sub(r"<[^>]+>|\s+"," ",h))[:4])
import os; os.environ["MINUTES"]="4"
sys.argv=["run.py","Anker Jordan","Top Beauty","Kenzi"]; run.main()
