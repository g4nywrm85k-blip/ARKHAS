import os,re,sys,requests,subprocess
H={"User-Agent":"HabibiDealsPriceBot/0.2 (+contact: habibi.deals11@gmail.com)"}
def text(h): return re.sub(r"\s+"," ",re.sub(r"<(script|style).*?</\1>|<[^>]+>"," ",h,flags=re.S))
for d,ps in (("jarirstore.com",["/pages/contact-us","/pages/about-us","/pages/contact"]),("nasertech.com",["/pages/contact-us","/pages/contact"]),("ammarmobile.com",["/contact","/index.php?route=information/contact","/contact-us"]),("www.platinum-jo.com",["/contact-us","/about-us","/contact"]),("alaryanmobile.com",["/contact-us/","/contact/"])):
    for p in ps:
        try:
            r=requests.get("https://"+d+p,headers=H,timeout=30)
            if r.ok:
                t=text(r.text); print(d,p,[t[max(0,m.start()-80):m.end()+60] for m in list(re.finditer(r"Amman|عمان|عمّان|إربد|Irbid",t))[:3]]); break
        except Exception as e: print(d,e)
sys.stdout.flush()
new=["Yellow Store","Al-Aryan Mobile","Al Mohanad Tech","Pro4Card","Abulawi","Jarir Store Jordan","BMS","NaserTech","Macfront","Platinum","Compu Jordan","GDS","CSE","White Angel","Midas","Ammar Mobile"]
os.environ["MINUTES"]="4"
subprocess.run([sys.executable,"-u","run.py",*new])
