import json,re,time,requests
from bots import HEADERS
for s,t,v,p,u,k in json.load(open('tools/charge.json')):
    b=u.split('?')[0]; r=requests.get(b+'.js',headers=HEADERS,timeout=30); print(s,p,b,r.status_code)
    if r.ok: print('  ',[(x['title'],x['price']/100,x['available']) for x in r.json()['variants']])
    time.sleep(2)
