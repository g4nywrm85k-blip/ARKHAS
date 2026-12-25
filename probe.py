import re,time,requests,json
from bots import HEADERS
def g(u,**p):
    r=requests.get(u,params=p,headers=HEADERS,timeout=60);time.sleep(1.5);return r
t=g("https://arabiemart.com/jo-en").text
print(sorted(set(re.findall(r'(?:href="|\\"|")([^"\\]*?/?(?:category|c|collection|categories)/[^"\\]+)',t)))[:120])
print("NEXT",("__NEXT_DATA__" in t),("self.__next_f" in t),len(t))
t=g("https://arabiemart.com/jo-ar/category/evouchers").text
m=re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>',t,re.S)
if m:
    d=json.loads(m[1])
    def w(x,p="",n=0):
        if n>7:return
        if isinstance(x,dict):
            for k,v in x.items():
                if isinstance(v,(dict,list)):print(p+"/"+k,type(v).__name__,len(v));w(v,p+"/"+k,n+1)
                elif n<7:print(p+"/"+k,str(v)[:90])
        elif x:w(x[0],p+"[0]",n+1)
    w(d)
else:
    i=t.find('price');print(t[max(0,i-1500):i+1500])
