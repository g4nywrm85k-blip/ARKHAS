"""Instagram stories, 1080 x 1920: "Deal of the day". Key content stays out of Instagram's own top and bottom bars.

  python tools/stories.py OUT_FOLDER            -> all stories
  python tools/stories.py OUT_FOLDER 2026-12-26 -> one day
Before a story goes out: check the prices in the newest data, correct them here if they changed, and draw it again.
"""
import datetime, pathlib, sys
from playwright.sync_api import sync_playwright

Y, O, K, W = "#ffd23f", "#ff5a1f", "#141109", "#fffbea"
MONTH = {12: "كانون الأول", 1: "كانون الثاني"}
HEART = "M0 42 C-14 30 -50 8 -50 -18 C-50 -36 -37 -46 -24 -46 C-12 -46 -4 -39 0 -30 C4 -39 12 -46 24 -46 C37 -46 50 -36 50 -18 C50 8 14 30 0 42Z"
# f = main colour of the drawing, g = second, h = accent
ART = {
 "vacuum": lambda f, g, h: f'<ellipse cx="400" cy="400" rx="330" ry="34" fill="{f}" opacity=".18"/><path d="M90 300 a310 170 0 0 1 620 0 v40 a310 80 0 0 1 -620 0z" fill="{f}"/><ellipse cx="400" cy="262" rx="250" ry="108" fill="{g}"/><circle cx="400" cy="236" r="58" fill="{h}"/><circle cx="400" cy="236" r="26" fill="{f}"/><rect x="250" y="350" width="300" height="22" rx="11" fill="{h}"/>',
 "speaker": lambda f, g, h: f'<path d="M300 40 V6 h200 v34" fill="none" stroke="{f}" stroke-width="22"/><rect x="230" y="40" width="340" height="400" rx="44" fill="{f}"/><circle cx="400" cy="150" r="76" fill="{h}"/><circle cx="400" cy="150" r="42" fill="{f}"/><circle cx="400" cy="318" r="98" fill="{g}"/><circle cx="400" cy="318" r="54" fill="{f}"/><path d="M150 160 q-46 80 0 160 M96 120 q-76 120 0 240 M650 160 q46 80 0 160 M704 120 q76 120 0 240" fill="none" stroke="{h}" stroke-width="22" stroke-linecap="round"/>',
 "airfryer": lambda f, g, h: f'<path d="M210 120 a110 110 0 0 1 110 -110 h160 a110 110 0 0 1 110 110 v250 a60 60 0 0 1 -60 60 h-260 a60 60 0 0 1 -60 -60z" fill="{f}"/><rect x="300" y="60" width="200" height="86" rx="20" fill="{g}"/><circle cx="352" cy="103" r="18" fill="{h}"/><rect x="392" y="92" width="80" height="22" rx="11" fill="{f}"/><rect x="246" y="196" width="308" height="190" rx="26" fill="none" stroke="{g}" stroke-width="12"/><rect x="340" y="262" width="120" height="50" rx="25" fill="{h}"/>',
 "dolphin": lambda f, g, h: f'<path d="M110 300 C150 130 330 40 520 100 C600 126 650 180 690 206 C660 226 610 222 574 226 C520 300 420 318 330 300 C250 286 190 300 150 360 C140 400 100 420 60 410 C90 380 96 350 88 322 C60 316 36 290 30 256 C64 262 92 276 110 300Z" fill="{f}"/><path d="M340 84 C350 30 400 6 440 4 C424 40 430 70 452 92Z" fill="{f}"/><path d="M400 296 C400 350 370 380 336 392 C340 350 336 326 326 300Z" fill="{f}"/><circle cx="560" cy="158" r="12" fill="{g}"/><path d="M574 226 C540 214 500 214 470 226 C420 250 380 262 330 262" fill="none" stroke="{g}" stroke-width="10"/><path d="M20 440 q48 -34 96 0 t96 0 t96 0 t96 0 t96 0 t96 0 t96 0 t96 0" fill="none" stroke="{h}" stroke-width="18" stroke-linecap="round"/>',
 "straightener": lambda f, g, h: f'<g transform="rotate(-14 400 230)"><path d="M90 190 L640 120 a24 24 0 0 1 6 48 L120 250z" fill="{f}"/><path d="M90 268 L640 338 a24 24 0 0 0 6 -48 L120 208z" fill="{f}"/><rect x="380" y="138" width="230" height="26" rx="10" transform="rotate(-7 495 150)" fill="{h}"/><rect x="380" y="294" width="230" height="26" rx="10" transform="rotate(7 495 307)" fill="{h}"/><circle cx="118" cy="229" r="34" fill="{g}"/></g><path d="M690 90 q-22 -30 0 -60 M740 110 q-22 -30 0 -60" fill="none" stroke="{h}" stroke-width="16" stroke-linecap="round"/>',
 "saw": lambda f, g, h: f'<rect x="130" y="392" width="540" height="44" rx="14" fill="{f}"/><path d="M400 392 a150 150 0 0 1 0 -300" fill="none"/><circle cx="400" cy="250" r="148" fill="{h}"/>' + "".join(f'<path d="M388 104 L412 104 L400 78Z" transform="rotate({a} 400 250)" fill="{h}"/>' for a in range(0, 360, 20)) + f'<circle cx="400" cy="250" r="34" fill="{f}"/><path d="M236 250 a164 164 0 0 1 328 0 h-60 a104 104 0 0 0 -208 0z" fill="{f}"/><path d="M520 130 L640 40 a26 26 0 0 1 34 40 L560 180z" fill="{f}"/>',
 "perfume": lambda f, g, h: f'<rect x="340" y="6" width="120" height="86" rx="14" fill="{f}"/><rect x="364" y="92" width="72" height="36" fill="{h}"/><rect x="240" y="128" width="320" height="312" rx="40" fill="{f}"/><rect x="272" y="226" width="256" height="182" rx="20" fill="{h}"/><rect x="322" y="286" width="156" height="60" rx="12" fill="{g}"/><circle cx="610" cy="40" r="12" fill="{h}"/><circle cx="650" cy="16" r="9" fill="{h}"/><circle cx="654" cy="62" r="9" fill="{h}"/><circle cx="700" cy="38" r="8" fill="{h}"/>',
}
# date: background, drawing, headline, name in English, [cheapest stores], price, highest price
DEALS = {
 "2026-12-24": (Y, "vacuum", "مكنسة روبوت<br>لبيتك", "ECOVACS Deebot DLX34 robot vacuum", "SmartBuy", 249, 399),
 "2026-12-25": (K, "speaker", "سماعة حفلات<br>للجمعة", "JBL PartyBox 520 speaker", "iGeek", 539, 789),
 "2026-12-26": (O, "airfryer", "قلاية هوائية<br>7.2 لتر", "Philips 3000 Series air fryer · NA342/09", "Smart Touch", 179, 254),
 "2026-12-27": (Y, "dolphin", "هدية<br>لولادك", "LEGO Creator Beautiful Dolphins · 31385", "Kenzi", 55, 75),
 "2026-12-28": (K, "straightener", "مملّس شعر<br>بالبخار", "BaByliss ST395SDE steam straightener", "Xmart", 79, 120),
 "2026-12-29": (O, "saw", "منشار زوايا<br>1800 واط", "WORKPRO 10-inch miter saw · WP480201", "Bashiti Stores", 112.5, 150),
 "2026-12-30": (Y, "perfume", "عطر رجالي<br>50 مل", "Dolce & Gabbana The One EDT 50 ml", "Beauty Box", 77, 96),
}
n = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.2f}"


def html(day, d):
    bg, art, head, name, shop, low, high = d
    dark = bg == K
    ink = W if dark else K
    pal = (W, K, O) if dark else (K, Y if bg == Y else O, W if bg == O else O)
    badge, bink = (O, K) if bg != O else (Y, K)
    box, boxink = (Y, K) if dark else (K, Y)
    t = datetime.date.fromisoformat(day)
    logo = f'<svg viewBox="70 70 940 940" style="width:92px;height:92px;border-radius:50%;background:{Y if bg != Y else W}"><path d="M728 252 L352 828" stroke="{K}" stroke-width="104" stroke-linecap="round"/><path d="{HEART}" transform="translate(352 392) rotate(-8) scale(3.1)" fill="{O}"/><path d="{HEART}" transform="translate(732 708) rotate(-8) scale(3.1)" fill="{O}"/></svg>'
    return f'''<html lang="ar"><meta charset="utf-8"><style>body{{margin:0}}*{{box-sizing:border-box}}</style>
<div dir="rtl" style="width:1080px;height:1920px;background:{bg};color:{ink};font-family:Rubik,sans-serif;padding:230px 80px 330px;display:flex;flex-direction:column;justify-content:space-between">
<div style="display:flex;justify-content:space-between;align-items:center"><div style="background:{badge};color:{bink};font-weight:900;font-size:50px;border-radius:999px;padding:14px 38px;transform:rotate(3deg)">عرض اليوم</div><div dir="ltr" style="display:flex;align-items:center;gap:16px;font-size:46px;font-weight:900">{logo}<span>Habibi Deals</span></div></div>
<div><h1 style="margin:0 0 14px;font-size:122px;line-height:1.1;font-weight:900">{head}</h1><div dir="ltr" style="font-size:38px;font-weight:500;text-align:right">{name}</div></div>
<div style="position:relative;height:460px"><svg viewBox="0 0 800 460" style="position:absolute;right:0;top:0;width:800px;height:460px">{ART[art](*pal)}</svg>
<div style="position:absolute;left:-14px;top:-30px;width:270px;height:270px;border-radius:50%;background:{badge};color:{bink};transform:rotate(-8deg);display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.05;font-weight:900;border:10px solid {bg}"><span style="font-size:46px">وفّر</span><span style="font-size:{104 if len(n(high-low)) < 5 else 76}px">{n(high - low)}</span><span style="font-size:42px">دينار</span></div></div>
<div><div style="display:flex;justify-content:space-between;align-items:center;border-radius:24px;background:{box};color:{boxink};font-weight:900;padding:30px 36px;font-size:62px"><span dir="ltr">{shop}</span><span>{n(low)} دينار</span></div>
<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:4px solid {ink};font-weight:700;padding:18px 36px;font-size:46px"><span>متجر ثاني</span><span>{n(high)} دينار</span></div></div>
<div style="font-size:36px;line-height:1.45;font-weight:500"><b style="font-weight:900">كل الأسعار على habibideal.com، والرابط بالبايو.</b><br>السعر يوم {t.day} {MONTH[t.month]}، وممكن يتغيّر.</div>
</div></html>'''


def main():
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    font = pathlib.Path("/opt/frame-emulator/run/type-w8wikgoq/emulator-fonts/rubik-wght-normal.ttf.woff2")
    import base64
    face = f"<style>@font-face{{font-family:Rubik;src:url(data:font/woff2;base64,{base64.b64encode(font.read_bytes()).decode()});font-weight:300 900}}</style>" if font.exists() else \
        '<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@500;700;900&display=swap" rel="stylesheet">'
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920})
        for day, d in DEALS.items():
            if len(sys.argv) > 2 and day != sys.argv[2]:
                continue
            g.set_content(face + html(day, d)); g.evaluate("document.fonts.ready"); g.wait_for_timeout(300)
            assert g.evaluate("document.documentElement.scrollHeight") <= 1920 and g.evaluate("document.documentElement.scrollWidth") <= 1080, day
            g.screenshot(path=str(out / f"story-{day}.png")); print(day)
        b.close()


if __name__ == "__main__":
    main()
