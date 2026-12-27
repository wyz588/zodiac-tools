import json
import os
import re
import ssl
import urllib.request

SOURCE_URL = "https://cauo-11t.kjjlz78a.dev/kj/xam.html"
OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

ITEM_RE = re.compile(r'<li><dt><b>(\d+)</b>期\(开奖时间:([\d-]+)\)</dt><dl>([\s\S]*?)</dl></li>')
BALL_RE = re.compile(r'<div class="ball" data-name="([^"]+)" data-index="(\d+)"><p><span class="\w+">(\d+)</span><b>([^<]+)</b></p></div>')


def fetch_html():
    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return resp.read().decode("utf-8", "ignore")


def parse(html):
    out = []
    for m in ITEM_RE.finditer(html):
        balls = {}
        for b in BALL_RE.finditer(m.group(3)):
            balls[int(b.group(2))] = (int(b.group(3)), b.group(1))
        if len(balls) == 7 and all(i in balls for i in range(7)):
            out.append({
                "period": int(m.group(1)),
                "date": m.group(2),
                "nums": [balls[i][0] for i in range(7)],
                "zodiacs": [balls[i][1] for i in range(7)],
            })
    out.sort(key=lambda r: r["period"])
    return out


def main():
    html = fetch_html()
    rows = parse(html)
    if len(rows) < 100:
        raise SystemExit("Parsed too few records: %d" % len(rows))
    old = json.load(open(OUT_PATH, encoding="utf-8")) if os.path.exists(OUT_PATH) else []
    if old == rows:
        print("No change, latest period = %d, total = %d" % (rows[-1]["period"], len(rows)))
        return
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
    print("Updated: latest period = %d, total = %d" % (rows[-1]["period"], len(rows)))


if __name__ == "__main__":
    main()
