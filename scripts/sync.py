import csv, io, json, os, sys, urllib.request

API = os.environ["API_URL"]
KEY = os.environ["PUSH_KEY"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def table(n):
    text = get("https://loto-life.net/datasets/numbers%d.csv" % n).decode("cp932", errors="replace")
    m = {}
    for c in csv.reader(io.StringIO(text)):
        if len(c) >= 3 and c[0].strip().isdigit():
            v = c[2].strip().zfill(n)
            if len(v) == n and v.isdigit():
                m[int(c[0])] = (c[1].strip(), v)
    return m


a, b = table(3), table(4)
rows = [[k, a[k][0], a[k][1], b[k][1]] for k in sorted(a) if k in b][-60:]
if not rows:
    sys.exit("データを読み取れませんでした")
print("取得:", len(rows), "件 / 最新", rows[-1])
body = json.dumps({"a": "push", "key": KEY, "rows": rows}).encode()
req = urllib.request.Request(API, data=body, headers={"Content-Type": "text/plain;charset=utf-8"})
res = json.loads(urllib.request.urlopen(req, timeout=120).read())
print("GASの応答:", res)
if res.get("err"):
    sys.exit(res["err"])
