"""Build the weekly deals email from site/list.json (fixed template).

  python weekly_email.py site/list.json out/weekly.html

Sections (always in this order; a section is skipped if it has nothing to show):
  1. Header bar (brand)
  2. Title + date
  3. Deal of the week (one big card)
  4. Top 5 deals
  5. One pick per category (Phones, TVs, Laptops, Home appliances, Gaming)
  6. "See all deals" button
  7. Footer (why you got this, disclaimer, unsubscribe)
"""
import datetime
import html
import json
import pathlib
import sys

BRAND = "Habibi Deals"
SITE = "https://g4nywrm85k-blip.github.io/ARKHAS/"
Y, O, K, BG, MUT = "#ffd23f", "#ff5a1f", "#141109", "#fffbea", "#6b6350"


def jd(v):
    return f"{int(v)} JOD" if float(v).is_integer() else f"{v:.2f} JOD"


def esc(s):
    return html.escape(str(s or ""), quote=True)


def img(p, size):
    if p.get("g", "").startswith("https://"):
        return (f'<img src="{esc(p["g"])}" width="{size}" height="{size}" alt="" '
                f'style="display:block;width:{size}px;height:{size}px;object-fit:contain;background:#fff;border-radius:10px">')
    return (f'<div style="width:{size}px;height:{size}px;background:{Y};border-radius:10px;text-align:center;'
            f'line-height:{size}px;font-weight:bold;color:{K};font-size:{size // 4}px">{esc(p["c"][:1])}</div>')


def save_badge(p):
    return (f'<span style="background:{O};color:#fff;font-size:12px;font-weight:bold;border-radius:10px;'
            f'padding:2px 8px;white-space:nowrap">Save {jd(p["d"])}</span>')


def link(p):
    return f'{SITE}#p-{p["i"]}'


def row(p):
    old = f' <span style="color:{MUT};text-decoration:line-through;font-size:13px">{jd(p["o"])}</span>' if p.get("o") else ""
    return f'''<tr><td style="padding:12px 0;border-bottom:1px solid #eadfb8" width="72">{img(p, 64)}</td>
<td style="padding:12px 10px;border-bottom:1px solid #eadfb8"><a href="{link(p)}" style="color:{K};text-decoration:none;font-size:15px;font-weight:bold">{esc(p["n"])}</a>
<div style="font-size:13px;color:{MUT};margin-top:2px">Cheapest at {esc(p["s"])}{f" · {p['k']} stores" if p["k"] > 1 else ""}</div></td>
<td align="right" style="padding:12px 0;border-bottom:1px solid #eadfb8;white-space:nowrap"><div style="font-size:18px;font-weight:bold">{jd(p["p"])}{old}</div>{save_badge(p)}</td></tr>'''


def build(data):
    items = [p for p in data["items"] if p["x"] and p["d"] > 0]
    # prefer products found in several stores, then the biggest saving
    items.sort(key=lambda p: (p["k"] > 1, p.get("g", "") != "", p["d"]), reverse=True)
    if not items:
        raise SystemExit("No deals in the data, nothing to send.")
    top, rest = items[0], items[1:6]
    picks, used = [], {top["i"]} | {p["i"] for p in rest}
    for cat in ["Phones", "TV & audio", "Laptops", "Home appliances", "Gaming"]:
        p = next((p for p in items if p["c"] == cat and p["i"] not in used), None)
        if p:
            picks.append((cat, p)); used.add(p["i"])

    today = datetime.date.fromisoformat(data["updated"])
    week = f"{(today - datetime.timedelta(days=6)).strftime('%-d %b')} – {today.strftime('%-d %b %Y')}"
    old = f'<span style="color:{MUT};text-decoration:line-through;font-size:16px;margin-left:6px">{jd(top["o"])}</span>' if top.get("o") else ""

    picks_html = "".join(
        f'''<td width="50%" valign="top" style="padding:6px"><a href="{link(p)}" style="display:block;text-decoration:none;color:{K};border:2px solid {K};border-radius:12px;padding:10px">
<div style="font-size:12px;color:{MUT};font-weight:bold">{esc(cat)}</div>{img(p, 56)}
<div style="font-size:14px;font-weight:bold;margin-top:6px">{esc(p["n"])}</div>
<div style="font-size:17px;font-weight:bold;margin-top:4px">{jd(p["p"])}</div><div style="font-size:12px;color:{MUT}">at {esc(p["s"])}</div></a></td>'''
        + ("</tr><tr>" if i % 2 == 1 else "")
        for i, (cat, p) in enumerate(picks))

    return f'''<div style="background:{BG};padding:20px 0;font-family:Arial,Helvetica,sans-serif;color:{K}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:580px;margin:0 auto;background:#fff;border:2px solid {K};border-radius:14px;overflow:hidden">
<tr><td style="background:{K};padding:14px 20px;color:{Y};font-size:22px;font-weight:bold">{BRAND}</td></tr>
<tr><td style="background:{Y};padding:20px">
<div style="font-size:26px;font-weight:bold;line-height:1.15">This week's best deals in Jordan</div>
<div style="font-size:14px;margin-top:6px">{week} · official stores only</div></td></tr>

<tr><td style="padding:20px 20px 6px">
<div style="font-size:13px;font-weight:bold;color:{O};letter-spacing:.3px">DEAL OF THE WEEK</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:8px;border:2px solid {K};border-radius:14px"><tr>
<td width="140" style="padding:12px">{img(top, 120)}</td>
<td style="padding:12px 12px 12px 0"><a href="{link(top)}" style="color:{K};text-decoration:none;font-size:18px;font-weight:bold">{esc(top["n"])}</a>
<div style="font-size:26px;font-weight:bold;margin-top:6px">{jd(top["p"])}{old}</div>
<div style="margin-top:4px">{save_badge(top)}</div>
<div style="font-size:13px;color:{MUT};margin-top:6px">Cheapest at {esc(top["s"])}{f" · compared across {top['k']} stores" if top["k"] > 1 else ""}</div>
<a href="{link(top)}" style="display:inline-block;margin-top:10px;background:{K};color:{Y};text-decoration:none;font-weight:bold;padding:10px 16px;border-radius:10px">See the deal</a></td></tr></table>
</td></tr>

<tr><td style="padding:14px 20px 0"><div style="font-size:18px;font-weight:bold">Top 5 deals</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(row(p) for p in rest)}</table></td></tr>

{f"""<tr><td style="padding:18px 14px 0"><div style="font-size:18px;font-weight:bold;padding:0 6px 6px">Best pick in each category</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{picks_html}</tr></table></td></tr>""" if picks else ""}

<tr><td align="center" style="padding:22px 20px 26px"><a href="{SITE}#deals" style="background:{O};color:#fff;text-decoration:none;font-weight:bold;font-size:16px;padding:14px 28px;border-radius:12px;display:inline-block">See all deals</a></td></tr>
<tr><td style="padding:14px 20px;background:#f5efd6;font-size:12px;color:{MUT};line-height:1.5">
You're getting this because you signed up for {BRAND}'s weekly deals. Prices come from official store websites on {today.strftime('%-d %b %Y')} and can change; always check the final price at the store.<br>
To unsubscribe, reply with "unsubscribe".</td></tr>
</table></div>'''


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "site/list.json"
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "out/weekly.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(json.loads(pathlib.Path(src).read_text(encoding="utf-8"))), encoding="utf-8")
    print(f"wrote {out}")
