"""The Saudi edition of site/index.html: same page, Saudi words, riyals.  python saudi_page.py <data folder> <output folder> [pictures.json]
With pictures.json it makes the private preview: few files, pictures inside, nothing loaded from other sites."""
import json, pathlib, re, shutil, sys
WORDS = [("Jordanian", "Saudi"), ("in Jordan", "in Saudi Arabia"), ("the Jordan", "the Saudi"), ("across stores in Jordan", "across stores in Saudi Arabia"), ("بالأردن", "بالسعودية"), ("الأردنية", "السعودية"),
         ("أردنية", "سعودية"), ("الأردن", "السعودية"), ("JOD", "SAR"), ("بالدينار", "بالريال"), ("دينار", "ريال"), ("د.أ", "ر.س"), ("ar-JO-u-nu-latn", "ar-SA-u-ca-gregory-nu-latn"),
         ("hd-saved", "hd-saved-sa"), ("wed-off", "wed-off-sa")]


def page(t):
    for a, b in WORDS:
        t = t.replace(a, b)
    t = re.sub(r"const AD=\[.*?\];", "const AD=[];", t)
    t = re.sub(r"const SOON=\[.*?\]\];", "const SOON=[];", t)
    return t


def preview(t, src, out, pics):
    t = re.sub(r"<iframe.*?</iframe>", "", t)
    for i in ("weekly", "contact"):
        t = re.sub(rf'(<section class="[^"]*" id="{i}")', r"\1 hidden", t)
        t = re.sub(rf'<a href="#{i}" data-t>.*?</a>', "", t)
    t = t.replace('<a href="#newlyweds" data-t>Newlyweds</a>', "").replace('<a class="sellb" href="#sell" data-t>Own a store? Add it here</a>', "")
    t = re.sub(r'<div class="wrap" style="margin-top:12px"><a href="#sell".*?</div>', "", t)
    t = re.sub(r'<script src="habib\.js[^>]*></script>', "", t)
    t = re.sub(r'<link rel="(?:manifest|canonical|icon|apple-touch-icon|preload)[^>]*>|<meta property="og:[^>]*>|<meta name="description"[^>]*>', "", t)
    t = re.sub(r"<title>.*?</title>", "<title>Habibi Deals Saudi preview</title>", t)
    t = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="Price comparison website for electronics, home appliances, tools and toys in Saudi Arabia, in Arabic and English, shown as a preview. Shoppers search a product, browse sections and open a product page with every store\'s price in riyals, cheapest first. Bright yellow, black and orange, like PriceRunner or idealo.">', t)
    shim = """<script>
// preview only: many small files are packed into fewer ones, and pictures come with the page
{const real=window.fetch.bind(window),packs={},pack=u=>packs[u]||(packs[u]=real(u).then(r=>r.json()));
window.fetch=(u,o)=>{const m=/^d\\/([pw])\\/([^/?]+)\\.json/.exec(u);if(!m)return u.startsWith("d/top.json")?Promise.all([real(u,o),pack("d/pics.json").then(x=>{window.PICS=x},()=>{})]).then(x=>x[0]):real(u.split("?")[0],o);
  return pack(m[1]==="p"?`d/p-${m[2][0]}.json`:"d/w.json").then(x=>x[m[2]]?new Response(JSON.stringify(x[m[2]])):new Response("",{status:404}))}}
</script>"""
    t = t.replace("<header", shim + "\n<header", 1)
    a = "const u=safe(p.g),s=u&&!big?small(u):u,"
    assert t.count(a) == 1
    t = t.replace(a, 'const u=(window.PICS||{})[p.i]||"",s=u,')
    d = out / "d"
    d.mkdir(parents=True)
    P, W = {}, {}
    for f in (src / "p").glob("*.json"):
        P.setdefault(f.stem[0], {})[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    for f in (src / "w").glob("*.json"):
        W[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    dump = lambda p, o: p.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for k, v in P.items():
        dump(d / f"p-{k}.json", v)
    dump(d / "w.json", W)
    shutil.copy(pics, d / "pics.json")
    shutil.copytree(src / "s", d / "s")
    for f in src.glob("*.json"):
        shutil.copy(f, d / f.name)
    return t


if __name__ == "__main__":
    src, out = map(pathlib.Path, sys.argv[1:3])
    shutil.rmtree(out, ignore_errors=True)
    t = page(pathlib.Path("site/index.html").read_text(encoding="utf-8"))
    if len(sys.argv) > 3:
        t = preview(t, src, out, sys.argv[3])
    else:
        out.mkdir(parents=True)
    (out / "index.html").write_text(t, encoding="utf-8")
    left = sorted(set(re.findall(r".{0,30}(?:Jordan|JOD|أردن|دينار).{0,30}", t)))
    print("still says Jordan:", left)
