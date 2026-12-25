#!/usr/bin/env python3
# Generator halaman BWF World Ranking (/ranking/index.html) dari tournamentsoftware.com (rid=70, id=55260).
# Sektor: 472 MS, 473 WS, 474 MD, 475 WD, 476 XD. Statis, tanpa proxy — aman di GitHub Pages.
import re, html, json, os, urllib.request, urllib.parse, http.cookiejar

BASE = os.environ.get("BWF_BASE") or os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
CATS = {"MS": 472, "WS": 473, "MD": 474, "WD": 475, "XD": 476}
LBL = {"MS": "MS Tunggal Putra", "WS": "WS Tunggal Putri", "MD": "MD Ganda Putra",
       "WD": "WD Ganda Putri", "XD": "XD Ganda Campuran"}

def fetch(path):
    url = "https://www.tournamentsoftware.com" + path
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def new_session():
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    return op

def get_ranking(op, cat):
    # cookie-wall consent dulu
    op.open(urllib.request.Request(
        "https://www.tournamentsoftware.com/cookiewall/Save",
        data=urllib.parse.urlencode({"CookiePurposes": "2"}).encode(),
        headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"},
    ), timeout=30)
    h = op.open(urllib.request.Request(
        f"https://www.tournamentsoftware.com/ranking/category.aspx?id=55260&category={cat}&ps=100",
        headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "replace")
    return h

def parse(h):
    out = []
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S):
        cells = [re.sub(r'<[^>]+>', '', c).replace('&nbsp;', ' ').strip()
                 for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row, re.S)]
        if len(cells) >= 8 and cells[0].isdigit():
            names = re.findall(r'player\.aspx\?[^"]*">([^<]+)</a>', row)
            ccs = re.findall(r'<span class="printonly flag">\[([A-Z]{3})\] ?</span>', row)
            pm = re.search(r'rankingpoints">\s*([\d,.]+)', row)
            n = len(names)
            players = []
            for i, nm in enumerate(names):
                cc = ccs[i] if i < len(ccs) else (ccs[0] if ccs else "")
                players.append({"cc": cc, "name": re.sub(r'\s+', ' ', nm).strip().title()})
            if not players and ccs:
                players = [{"cc": ccs[0], "name": ""}]
            out.append({
                "rank": int(cells[0]),
                "players": players,
                "points": pm.group(1).replace(",", "") if pm else "",
            })
    dm = re.search(r'<option[^>]*selected[^>]*>(\d+/\d+/\d+)</option>', h) or \
         re.search(r'<option[^>]*>(\d+/\d+/\d+)</option>', h)
    return out, (dm.group(1) if dm else "")

def main():
    op = new_session()
    data, rdate = {}, ""
    for k, cat in CATS.items():
        h = get_ranking(op, cat)
        rows, rdate = parse(h)
        data[k] = rows
        print(k, len(rows), "baris")
    cache = {"date": rdate, "data": data}
    json.dump(cache, open(f"{BASE}/.ranking_cache.json", "w"))

    rows_js = json.dumps(cache, ensure_ascii=False)
    page = open(f"{BASE}/_ranking_template.html").read().replace("__DATA__", rows_js)
    os.makedirs(f"{BASE}/ranking", exist_ok=True)
    open(f"{BASE}/ranking/index.html", "w").write(page)
    print("tanggal ranking:", rdate, "-> ranking/index.html")

if __name__ == "__main__":
    main()
