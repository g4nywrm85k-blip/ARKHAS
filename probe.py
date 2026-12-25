from lib_sa import *
import urllib.robotparser as RP
UA='HabibiDealsPriceBot'
S={'Lulu':'https://gcc.luluhypermarket.com/en-sa/','Tamkeen':'https://tamkeenstores.com.sa/en','Abdul Wahed':'https://www.abdulwahed.com/','SACO':'https://www.saco.sa/en/','Hnak':'https://hnak.com/','Infiniarc':'https://infiniarc.com/','Alsaif Gallery':'https://alsaifgallery.com/','Samsung':'https://www.samsung.com/sa_en/','Xiaomi':'https://www.mi.com/sa/','IKEA':'https://www.ikea.com/sa/en/'}
def one(n,h):
    o=[]; P=lambda *a:o.append(' '.join(str(x) for x in a)[:900])
    b='/'.join(h.split('/')[:3]); P('=====',n)
    r=g(b+'/robots.txt'); t=r.text if r is not None else ''
    P('robots',r.status_code if r is not None else None,'names price sites:',re.findall(r'(?i)user-agent:\s*(price\S*|shopzilla|nextag|shopbot|pricena\S*|kanbkam\S*)',t))
    rp=RP.RobotFileParser(); rp.parse(t.splitlines() if '<html' not in t[:500].lower() else [])
    i=t.find('User-agent: *'); P(t[max(i,0):max(i,0)+900].replace('\n',' | '))
    M=re.findall(r'(?im)^sitemap:\s*(\S+)',t) or [b+'/sitemap.xml']; U=[]
    for m in M[:3]:
        L=locs(m); P('MAP',m,len(L),L[:2],L[-1:])
        for x in [x for x in L if '.xml' in x and not re.search('blog|cms|image|store-loc',x)][:12]:
            K=locs(x); P('  SUB',x,len(K),K[1:2]); U+=K
            for y in [y for y in K if '.xml' in y][:4]: Z=locs(y); P('    SUB',y,len(Z),Z[1:2]); U+=Z
        U+=[x for x in L if '.xml' not in x]
    r=g(h)
    if r is not None:
        K=sorted(set(html.unescape(k) for k in re.findall(r'href="([^"#]+)"',r.text))); P('HOME',r.status_code,r.url,len(r.text),'links',len(K))
        pl=[k for k in K if re.search(r'/p/|/product|-p-|\.html|/dp/|/buy/',k)]; P('  prodlinks',len(pl),pl[:6]); U=[(k if k.startswith('http') else b+k) for k in pl[:3]]+U
    j=g(b+'/products.json?limit=5'); 
    try: P('shopify',j.status_code,len(j.json()['products']))
    except Exception: P('shopify no')
    C=[u for u in U if '.xml' not in u and re.search(r'/p/|/product|-p-|\.html|/dp/|/buy/|/[a-z0-9-]{25,}/?$',u)]
    P('candidates',len(C)); random.shuffle(C)
    for u in C[:4]:
        ok=rp.can_fetch(UA,u); r=g(u) if ok else None
        if r is None: P('  X',u,'allowed',ok); continue
        try: q=row(n,u,r.text)
        except Exception as e: q=repr(e)
        P('  PAGE',r.status_code,len(r.text),u,'|',{k:q[k] for k in ('title','price','cur','stock','mpn','gtin','brand')} if isinstance(q,dict) else q)
        if not q: P('     title',re.findall(r'<title>(.*?)</title>',r.text)[:1],[r.text[max(0,k.start()-50):k.start()+70] for k in list(re.finditer(r'(?i)(SAR|"price"|gtin|barcode)',r.text))[:4]])
        time.sleep(1.5)
    return '\n'.join(o)
with T(10) as X: F=[X.submit(one,n,h) for n,h in S.items()]
for f,n in zip(F,S):
    try: print(f.result())
    except Exception as e: print('=====',n,'FAILED',repr(e))
