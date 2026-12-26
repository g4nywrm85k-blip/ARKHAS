import json,requests,io,base64
from PIL import Image
from bots import HEADERS
for i,u in json.load(open('pics.json')).items():
    try:
        r=requests.get(u,headers=HEADERS,timeout=40); im=Image.open(io.BytesIO(r.content)).convert('RGBA'); bg=Image.new('RGB',im.size,'white'); bg.paste(im,mask=im.split()[3]); bg.thumbnail((360,360)); b=io.BytesIO(); bg.save(b,'JPEG',quality=88); print('PIC',i,base64.b64encode(b.getvalue()).decode())
    except Exception as e: print('BAD',i,repr(e)[:150])
