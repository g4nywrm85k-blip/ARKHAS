import sys,re,time
sys.path.insert(0,'sa')
from lib_sa import *
b='https://www.mumzworld.com/sa-en/c/toys-learning'
def sk(t): return list(dict.fromkeys(re.findall(r'"sku\\?":\\?"([^"\\]+)',t)))
A=None
for q in ('','?page=2','?page=3','?currentPage=2','?pageNo=2','?prod_magento2_sa_en_products%5Bpage%5D=2'):
    r=g(b+q); t=r.text; S=sk(t); A=A or S; print(q or 'first',r.status_code,len(t)//1024,'skus',len(S),'new',len(set(S)-set(A)),S[:3]); 
    if q=='': 
        print('links',list(dict.fromkeys(re.findall(r'[?&][a-zA-Z_\[\]%0-9]*page[a-zA-Z_\[\]%0-9]*=\d+',t)))[:10]); print('words',[t[max(0,m.start()-60):m.start()+90].replace('\n',' ') for m in list(re.finditer(r'(?i)page_?(?:size|info)|total_pages|current_?page|nbPages|loadMore|load more',t))[:12]])
        print('rel next',re.findall(r'<link[^>]+rel="next"[^>]*>',t))
    if q=='?page=2':
        for m in list(re.finditer(r'"page\\?":',t))[:6]: print('  ',t[max(0,m.start()-160):m.start()+160])
    time.sleep(2)
C=locs('https://www.mumzworld.com/media/sitemaps/sa-en/sitemap_category.xml'); T='toys-learning outdoor baby-activity-gear nursery-bedroom travel-gear feeding-and-nursing diapers bath-and-skin-care health-safety back-to-school household-supplies party-supplies'.split()
L=[c for c in C if any(f'/c/{x}' in c for x in T)]; print('relevant categories',len(L)); 
