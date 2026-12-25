import json,time,requests
from concurrent.futures import ThreadPoolExecutor
from bots import HEADERS
T=json.load(open('tools/small.json'))
def one(h):
    s=requests.Session(); s.headers.update(HEADERS); k=[0,0,0]; bad=[]
    for full,sm in T[h]:
        try: r=s.get(sm,timeout=25); ok=r.status_code==200 and (h=='arabi' or 'image' in r.headers.get('content-type','')) and len(r.content)>300
        except Exception as e: ok=False
        k[0]+=ok; k[1]+=len(r.content)//1024 if ok else 0
        if not ok: bad.append(sm[-90:])
        time.sleep(.5)
    return f'{h}: {k[0]} of {len(T[h])} open, avg {k[1]//max(1,k[0])} KB',bad[:3]
with ThreadPoolExecutor(8) as p:
    for r in p.map(one,T): print(*r,flush=True)
