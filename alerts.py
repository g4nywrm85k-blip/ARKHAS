"""Email price alerts. Signups come from a Tally form; prices from the live site.

No email address is ever written to disk or printed: the repo and its logs are public.
data: state file maps signup id -> last price we emailed about.

  python alerts.py state.json          # dry run, sends nothing
  ALERTS_SEND=1 python alerts.py ...   # really send
Needs TALLY_API_KEY, ALERT_FORM, and for sending BREVO_API_KEY, ALERT_FROM.
Not scheduled yet. Before it goes live: publish the form, verify habibideal.com in Brevo,
add the secrets, set ALERT_FORM in site/index.html, and get the email text approved.
"""
import html, json, os, re, sys, urllib.parse, urllib.request

SITE = "https://habibideal.com/"


def get(url, headers=None, data=None):
    h = {"User-Agent": "HabibiDeals-alerts", **(headers or {})}
    if data is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30) as r:
        return json.load(r)


def signups(form, key):
    page = 1
    while True:
        d = get(f"https://api.tally.so/forms/{form}/submissions?page={page}", {"Authorization": f"Bearer {key}"})
        titles = {q["id"]: (q.get("title") or q.get("type") or "") for q in d.get("questions", [])}
        for s in d.get("submissions", []):
            if not s.get("isCompleted", True):
                continue
            row = {"sid": s["id"], "at": s.get("submittedAt", "")}
            for r in s.get("responses", []):
                a = r.get("answer")
                if isinstance(a, dict):
                    row.update({k.lower(): v for k, v in a.items()})
                else:
                    row[titles.get(r.get("questionId"), "").lower()] = a
            yield row
        if not d.get("hasMore"):
            return
        page += 1


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def due(rows, price_of, state):
    """Latest signup per (email, product) wins; action=stop cancels it."""
    latest = {}
    for r in sorted(rows, key=lambda r: r["at"]):
        email, pid = str(r.get("email", "")).strip().lower(), str(r.get("product", ""))
        if "@" in email and re.fullmatch(r"[0-9a-f]{10}", pid):
            latest[email, pid] = r
    for (email, pid), r in latest.items():
        if r.get("action") == "stop":
            continue
        p = price_of(pid)
        if not p or not p.get("x"):
            continue
        target, start = num(r.get("target")), num(r.get("price"))
        last = state.get(r["sid"])
        hit = p["p"] <= target if target > 0 else 0 < p["p"] < start
        if hit and (last is None or p["p"] < last):
            yield email, pid, r, p, start


def message(pid, r, p, start, form):
    name = html.escape(str(p.get("n") or ""))
    link = f"{SITE}#p-{pid}"
    stop = f"https://tally.so/r/{form}?" + urllib.parse.urlencode({"action": "stop", "product": pid})
    subject = f"نزل السعر: {p.get('n','')[:60]} | {p['p']:g} JOD"
    was = f" (كان {start:g})" if start > p["p"] else ""
    body = (f'<div dir="rtl" style="font-family:Arial;background:#fffbea;color:#15120b;padding:20px">'
            f"<h2>نزل سعر المنتج اللي بتراقبه</h2><p>{name}</p><p><b>{p['p']:g} دينار</b>{was}</p>"
            f'<p><a href="{link}" style="background:#ffd23f;color:#15120b;padding:10px 16px">شوف السعر</a></p>'
            f"<p>The price you're watching went down.</p>"
            f'<p style="font-size:12px"><a href="{stop}">وقف هذا التنبيه / Stop this alert</a></p></div>')
    return subject, body


def main(path):
    form, key = os.environ.get("ALERT_FORM"), os.environ.get("TALLY_API_KEY")
    if not form or not key:
        return print("price alerts not set up yet: nothing to do")
    send = os.environ.get("ALERTS_SEND") == "1"
    try:
        state = json.load(open(path))
    except (OSError, ValueError):
        state = {}
    cache = {}

    def price_of(pid):
        part = pid[:2]
        if part not in cache:
            cache[part] = get(f"{SITE}d/p/{part}.json")
        return (cache[part].get(pid) or [None])[0]

    n = bad = 0
    for email, pid, r, p, start in due(list(signups(form, key)), price_of, state):
        subject, body = message(pid, r, p, start, form)
        if send:
            try:
                get("https://api.brevo.com/v3/smtp/email", {"api-key": os.environ["BREVO_API_KEY"]},
                    {"sender": {"name": "Habibi Deals", "email": os.environ["ALERT_FROM"]},
                     "to": [{"email": email}], "subject": subject, "htmlContent": body})
            except Exception as e:  # keep going; never print the address
                bad += 1
                print("send failed:", type(e).__name__)
                continue
            state[r["sid"]] = p["p"]
        n += 1
    if send:
        json.dump(state, open(path, "w"))
    print(f"{'sent' if send else 'would send'} {n}, failed {bad}")


if __name__ == "__main__":
    main(sys.argv[1])
