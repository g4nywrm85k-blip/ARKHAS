import requests,re,urllib.robotparser as rp
from bots import HEADERS
t=requests.get('https://www.jarir.com/robots.txt',headers=HEADERS,timeout=30).text; print(len(t)); print(t[:6500])
p=rp.RobotFileParser(); p.parse(t.splitlines()); print('US',p.can_fetch(HEADERS['User-Agent'],'https://www.jarir.com/sa-en/x-1.html'))
