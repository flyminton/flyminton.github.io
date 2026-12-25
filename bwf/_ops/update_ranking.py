#!/usr/bin/env python3
# Generator halaman BWF World Ranking (/ranking/) dari tournamentsoftware.com (id=55260).
# Sektor: 472 MS, 473 WS, 474 MD, 475 WD, 476 XD. Statis, tanpa proxy — aman di GitHub Pages.
# Juga fetch detail tiap pemain (poin per turnamen) -> ranking/players/<pid>.json.
import re, html, json, os, time, urllib.request, urllib.parse, http.cookiejar

BASE = os.environ.get("BWF_BASE") or os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
CATS = {"MS": 472, "WS": 473, "MD": 474, "WD": 475, "XD": 476}
LBL = {"MS": "MS Tunggal Putra", "WS": "WS Tunggal Putri", "MD": "MD Ganda Putra",
       "WD": "WD Ganda Putri", "XD": "XD Ganda Campuran"}
# nama blok kategori di halaman pemain -> kode sektor
CATNAME = {"Men's Singles": "MS", "Women's Singles": "WS", "Men's Doubles": "MD",
           "Women's Doubles": "WD", "Mixed Doubles": "XD"}
# ISO3 -> [bendera, nama negara]
COUNTRY = {
 "DEN": ["🇩🇰","Denmark"],"THA": ["🇹🇭","Thailand"],"CAN": ["🇨🇦","Kanada"],"FRA": ["🇫🇷","Prancis"],
 "TPE": ["🇹🇼","Chinese Taipei"],"INA": ["🇮🇩","Indonesia"],"IND": ["🇮🇳","India"],"JPN": ["🇯🇵","Jepang"],
 "CHN": ["🇨🇳","China"],"KOR": ["🇰🇷","Korea"],"MAS": ["🇲🇾","Malaysia"],"SGP": ["🇸🇬","Singapura"],
 "HKG": ["🇭🇰","Hong Kong"],"ENG": ["🏴󠁧󠁢󠁥󠁮󠁧󠁿","Inggris"],"GER": ["🇩🇪","Jerman"],"USA": ["🇺🇸","Amerika"],
 "ESP": ["🇪🇸","Spanyol"],"TUR": ["🇹🇷","Turki"],"SCO": ["🏴󠁧󠁢󠁳󠁣󠁴󠁿","Skotlandia"],"ISR": ["🇮🇱","Israel"],
 "BUL": ["🇧🇬","Bulgaria"],"UKR": ["🇺🇦","Ukraina"],"NED": ["🇳🇱","Belanda"],"SUI": ["🇨🇭","Swiss"],
 "POL": ["🇵🇱","Polandia"],"ITA": ["🇮🇹","Italia"],"BEL": ["🇧🇪","Belgia"],"BRA": ["🇧🇷","Brasil"],
 "AUS": ["🇦🇺","Australia"],"NZL": ["🇳🇿","Selandia Baru"],"VIE": ["🇻🇳","Vietnam"],"PHI": ["🇵🇭","Filipina"],
 "MAC": ["🇲🇴","Makau"],"UAE": ["🇦🇪","UEA"],"EGY": ["🇪🇬","Mesir"],"NGR": ["🇳🇬","Nigeria"],
 "MEX": ["🇲🇽","Meksiko"],"PER": ["🇵🇪","Peru"],"COL": ["🇨🇴","Kolombia"],"CHI": ["🇨🇱","Chili"],
 "ARG": ["🇦🇷","Argentina"],"ISL": ["🇮🇸","Islandia"],"NOR": ["🇳🇴","Norwegia"],"SWE": ["🇸🇪","Swedia"],
 "FIN": ["🇫🇮","Finlandia"],"EST": ["🇪🇪","Estonia"],"LAT": ["🇱🇻","Latvia"],"LTU": ["🇱🇹","Lituania"],
 "CZE": ["🇨🇿","Ceko"],"SVK": ["🇸🇰","Slovakia"],"SVN": ["🇸🇮","Slovenia"],"CRO": ["🇭🇷","Kroasia"],
 "AUT": ["🇦🇹","Austria"],"IRL": ["🇮🇪","Irlandia"],"LUX": ["🇱🇺","Luksemburg"],"GUA": ["🇬🇹","Guatemala"],
 "PAK": ["🇵🇰","Pakistan"],"SRI": ["🇱🇰","Sri Lanka"],"NEP": ["🇳🇵","Nepal"],"MDV": ["🇲🇻","Maladewa"],
 "KAZ": ["🇰🇿","Kazakhstan"],"MGL": ["🇲🇳","Mongolia"],"RSA": ["🇿🇦","Afrika Selatan"],"MRI": ["🇲🇺","Mauritius"],
 "UZB": ["🇺🇿","Uzbekistan"],"SYR": ["🇸🇾","Suriah"],"QAT": ["🇶🇦","Qatar"],"KUW": ["🇰🇼","Kuwait"],
 "BHR": ["🇧🇭","Bahrain"],"OMA": ["🇴🇲","Oman"],"JAM": ["🇯🇲","Jamaika"],"TRI": ["🇹🇹","Trinidad"],
 "GUY": ["🇬🇾","Guyana"],"PAN": ["🇵🇦","Panama"],"CRC": ["🇨🇷","Kosta Rika"],"CUB": ["🇨🇺","Kuba"],
 "DOM": ["🇩🇴","Rep. Dominika"],"HAI": ["🇭🇹","Haiti"],"SUR": ["🇸🇷","Suriname"],"FIJ": ["🇫🇯","Fiji"],
 "TAN": ["🇹🇿","Tanzania"],"UGA": ["🇺🇬","Uganda"],"ZAM": ["🇿🇲","Zambia"],"CMR": ["🇨🇲","Kamerun"],
 "BEN": ["🇧🇯","Benin"],"GHA": ["🇬🇭","Ghana"],"SEN": ["🇸🇳","Senegal"],"ALG": ["🇩🇿","Aljazair"],
 "MAR": ["🇲🇦","Maroko"],"TUN": ["🇹🇳","Tunisia"],"MYA": ["🇲🇲","Myanmar"],"CAM": ["🇰🇭","Kamboja"],
 "LAO": ["🇱🇦","Laos"],"BRU": ["🇧🇳","Brunei"],"PRK": ["🇰🇵","Korea Utara"],"IRN": ["🇮🇷","Iran"],
 "IRQ": ["🇮🇶","Irak"],"JOR": ["🇯🇴","Yordania"],"LBN": ["🇱🇧","Libanon"],"FJI": ["🇫🇯","Fiji"],
}

def new_session():
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def get_ranking(op, cat):
    op.open(urllib.request.Request(
        "https://www.tournamentsoftware.com/cookiewall/Save",
        data=urllib.parse.urlencode({"CookiePurposes": "2"}).encode(),
        headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"},
    ), timeout=30)
    return op.open(urllib.request.Request(
        f"https://www.tournamentsoftware.com/ranking/category.aspx?id=55260&category={cat}&ps=100",
        headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "replace")

def get_player(op, pid):
    return op.open(urllib.request.Request(
        f"https://www.tournamentsoftware.com/ranking/player.aspx?id=55260&player={pid}",
        headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "replace")

def parse(h):
    out = []
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S):
        cells = [re.sub(r'<[^>]+>', '', c).replace('&nbsp;', ' ').strip()
                 for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row, re.S)]
        if len(cells) >= 8 and cells[0].isdigit():
            names = re.findall(r'player\.aspx\?[^"]*">([^<]+)</a>', row)
            pids = re.findall(r'player\.aspx\?id=\d+&player=(\d+)', row)
            ccs = re.findall(r'<span class="printonly flag">\[([A-Z]{3})\] ?</span>', row)
            pm = re.search(r'rankingpoints">\s*([\d,.]+)', row)
            players = []
            for i, nm in enumerate(names):
                cc = ccs[i] if i < len(ccs) else (ccs[0] if ccs else "")
                players.append({"cc": cc, "name": re.sub(r'\s+', ' ', nm).strip().title(),
                                "pid": pids[i] if i < len(pids) else (pids[0] if pids else "")})
            if not players and pids:
                players = [{"cc": ccs[0] if ccs else "", "name": "", "pid": pids[0]}]
            out.append({"rank": int(cells[0]), "players": players,
                        "points": pm.group(1).replace(",", "") if pm else ""})
    dm = re.search(r'<option[^>]*selected[^>]*>(\d+/\d+/\d+)</option>', h) or \
         re.search(r'<option[^>]*>(\d+/\d+/\d+)</option>', h)
    return out, (dm.group(1) if dm else "")

def parse_player(h):
    """-> [{cat, rank, points, tour:[{t,ev,wk,res,pts}]}]"""
    blocks, cur = [], None
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S)
    for row in rows:
        cells = [re.sub(r'<[^>]+>', '', c).replace('&nbsp;', ' ').strip()
                 for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row, re.S)]
        if not cells:
            continue
        if cells[0] == "Tournament":
            cur = cur or {}
            cur.setdefault("tour", [])
            continue
        if cells[0] == "Category":
            cur = {}
            blocks.append(cur)
            continue
        if cur is not None and "tour" in cur:
            if len(cells) >= 5 and cells[0] and cells[1] in ("MS","WS","MD","WD","XD",""):
                cur["tour"].append({"t": cells[0], "ev": cells[1], "wk": cells[2],
                                    "res": cells[3], "pts": cells[4].replace(",", "")})
                continue
        if cur is not None and "cat" not in cur and len(cells) >= 5 and cells[0] in CATNAME:
            cur["cat"] = cells[0]
            cur["rank"] = next((c for c in cells[1:] if c.isdigit()), "")
            cur["points"] = cells[-1] if cells[-1].isdigit() else ""
    return [b for b in blocks if b.get("cat")]

def main():
    op = new_session()
    data, rdate = {}, ""
    for k, cat in CATS.items():
        rows, rdate = parse(get_ranking(op, cat))
        data[k] = rows
        print(k, len(rows), "baris")

    # detail pemain (unik)
    pids = {}
    for k, rows in data.items():
        for r in rows:
            for p in r["players"]:
                if p.get("pid"):
                    pids.setdefault(p["pid"], p["name"])
    print("pemain unik:", len(pids))
    os.makedirs(f"{BASE}/ranking/players", exist_ok=True)
    for i, (pid, nm) in enumerate(sorted(pids.items())):
        try:
            blocks = parse_player(get_player(op, pid))
            json.dump({"name": nm, "blocks": blocks},
                      open(f"{BASE}/ranking/players/{pid}.json", "w"), ensure_ascii=False)
        except Exception as e:
            print("gagal", pid, e)
        if i % 25 == 0:
            print(" ", i, "selesai")
        time.sleep(0.15)

    cache = {"date": rdate, "data": data}
    json.dump(cache, open(f"{BASE}/.ranking_cache.json", "w"))
    rows_js = json.dumps(cache, ensure_ascii=False)
    page = open(f"{BASE}/_ranking_template.html").read().replace("__DATA__", rows_js)
    open(f"{BASE}/ranking/index.html", "w").write(page)
    print("tanggal ranking:", rdate, "-> ranking/index.html + players/*.json")

if __name__ == "__main__":
    main()
