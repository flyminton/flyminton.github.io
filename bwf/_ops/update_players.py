#!/usr/bin/env python3
# Generator halaman Players/Entries generik dari sportnet.vn untuk semua turnamen ber-ev.
# Endpoint: https://sportnet.vn/bwf/internationalResource/<tmtId>/entries?division=MS|WS|MD|WD|XD&hl=EN
# Pakai: python3 update_players.py [REFRESH]   (REFRESH=1 utk fetch ulang, default pakai cache)
import json, re, html, os, datetime, subprocess

BASE = os.environ.get("BWF_BASE") or os.path.dirname(os.path.abspath(__file__))
GEN = datetime.datetime.now().strftime("%d %b %Y %H:%M WIB")
REFRESH = os.environ.get("SN_REFRESH") == "1"

# nama turnamen per ev dari data.js
data = open(f"{BASE}/data.js").read()
NAMES = {}
for m in re.finditer(r'ev:(\d+)', data):
    ev = m.group(1)
    seg = data[max(0, m.start()-300):m.start()]
    nm = re.findall(r'n:"([^"]+)"', seg)
    if nm:
        NAMES[ev] = nm[-1]

def fetch(ev):
    cache = f"{BASE}/.sportnet_entries_{ev}.json"
    if os.path.exists(cache) and not REFRESH:
        return json.load(open(cache))
    secs = {}
    for d in ("MS", "WS", "MD", "WD", "XD"):
        url = f"https://sportnet.vn/bwf/internationalResource/{ev}/entries?division={d}&hl=EN"
        r = subprocess.run(["curl", "-sL", "-m", "30", "-A", "Mozilla/5.0", url],
                           capture_output=True, text=True)
        try:
            secs[d] = json.loads(r.stdout)
        except Exception:
            secs[d] = {"ok": False, "html": ""}
    json.dump(secs, open(cache, "w"))
    return secs

def parse(hs):
    out = {}
    for cap in re.findall(r'<caption>([^<]+)</caption>', hs):
        seg = hs.split(f'<caption>{cap}</caption>')[1].split('</table>')[0]
        ents = []
        for row in re.findall(r'<tr data-entry>.*?</tr>', seg, re.S):
            names = re.findall(r'intl-person-name">([^<]+)<', row)
            flags = re.findall(r'alt="([A-Z]{3})"', row)
            tds = re.findall(r'<td>([^<]*)</td>', row)
            rank = tds[1] if len(tds) > 1 else ""
            pts = tds[2].replace(",", "") if len(tds) > 2 else ""
            w = re.search(r'intl-award-years">(\d{4})', row)
            ents.append({"names": names, "flag": flags[0] if flags else "",
                         "rank": rank, "points": pts, "winner": w.group(1) if w else None})
        out[cap] = ents
    return out

CUPURL = "https://img.bwfbadminton.com/image/upload/t_flags_small/v2/assets/flag-circle-svg-custom/{}.png"
def flag(c):
    return f'<img class="pflag" src="{CUPURL.format(c)}" alt="{c}">' if c else ""

def row(e):
    parts = " / ".join(html.escape(n.title()) for n in e["names"]) or "-"
    cups = f'<span class="cup">🏆 {e["winner"]}</span>' if e["winner"] else ""
    return f'''<div class="prow"><div class="prank">{e["rank"] or "?"}</div>
<div class="pmain">{flag(e["flag"])}<div class="pnm">{parts}{cups}</div></div>
<div class="pctry">{e["flag"]}</div>
<div class="pnum"><div><b>{e["points"] or "-"}</b><small>points</small></div></div></div>'''

DIVS = {"MS": "Tunggal Putra", "WS": "Tunggal Putri", "MD": "Ganda Putra",
        "WD": "Ganda Putri", "XD": "Ganda Campuran"}

PAGE = '''<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — Players / Entries</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap" rel="stylesheet">
<style>
body{font-family:'DM Sans',system-ui,sans-serif;background:#121212;color:#fff;margin:0;-webkit-font-smoothing:antialiased}
.wrap{max-width:760px;margin:0 auto;padding:24px 16px 48px}
a.back{display:inline-block;background:#1f1f1f;color:#fff;border:1px solid #4d4d4d;border-radius:500px;padding:9px 18px;font-weight:700;font-size:13px;text-decoration:none;margin-bottom:20px}
.dd{position:relative;margin:0 0 16px;width:fit-content;max-width:100%}
.dd-btn{display:flex;align-items:center;gap:12px;background:#1f1f1f;color:#fff;border:1px solid #4d4d4d;border-radius:10px;padding:11px 16px;font:700 14px 'DM Sans',sans-serif;cursor:pointer;min-width:200px;justify-content:space-between}
.dd-btn .arw{color:#b3b3b3;font-size:11px}
.dd-menu{position:absolute;top:calc(100% + 6px);left:0;background:#26262b;border:1px solid #4d4d4d;border-radius:12px;min-width:280px;display:none;z-index:40;box-shadow:rgba(0,0,0,.5) 0 8px 24px;overflow:hidden}
.dd.open .dd-menu{display:block}
.dd-item{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:15px 18px;font:500 15px 'DM Sans',sans-serif;color:#fff;cursor:pointer;border-top:1px solid #3a3a3e}
.dd-item:first-child{border-top:none}
.dd-item:hover{background:#2f2f34}
.dd-item .radio{width:18px;height:18px;border:2px solid #b3b3b3;border-radius:50%;flex-shrink:0}
.dd-item.on{color:#1ed760}
.dd-item.on .radio{border-color:#1ed760;background:radial-gradient(circle,#1ed760 38%,transparent 44%)}
.prow{display:flex;align-items:center;gap:12px;background:#181818;border-radius:8px;padding:12px 14px;margin-bottom:8px;transition:background .2s}
.prow:hover{background:#1f1f1f}
.prank{font-weight:700;font-size:1.05rem;min-width:28px;color:#1ed760}
.pmain{flex:1;min-width:0;display:flex;align-items:center;gap:10px}
.pflag{width:26px;height:26px;border-radius:50%;flex-shrink:0}
.pnm{font-weight:700;font-size:.95rem;line-height:1.25}
.pctry{font-size:.75rem;color:#b3b3b3;font-weight:500;text-align:right;min-width:34px;letter-spacing:.5px}
.cup{display:inline-block;background:#1ed76022;color:#1ed760;border-radius:6px;padding:1px 7px;font-size:.68rem;font-weight:700;margin-left:6px}
.pnum b{display:block;font-size:.85rem;color:#fff}
.pnum small{font-size:.6rem;color:#b3b3b3;font-weight:500}
h2.sec{font-size:.95rem;margin:6px 0 10px;color:#fff;font-weight:700}
.empty{background:#181818;border:1px dashed #4d4d4d;border-radius:8px;padding:14px;color:#b3b3b3;font-weight:500;font-size:.85rem;line-height:1.5}
.foot{margin-top:26px;font-size:.75rem;color:#b3b3b3;border-top:1px solid #242424;padding-top:12px}
</style></head><body><div class="wrap">
<a class="back" href="/bwf/">← Kembali ke jadwal</a>
{body}
<div class="foot">Sumber: data entries resmi BWF · Diambil {gen}</div>
</div></body></html>'''

def build(ev):
    secs = fetch(ev)
    counts, body = {}, []
    total = 0
    for d in ("MS", "WS", "MD", "WD", "XD"):
        p = parse(secs[d].get("html", "")) if secs[d].get("ok") else {}
        md = p.get("Main Draw", [])
        counts[d] = len(md)
        total += len(md)
        hid = "hidden" if d != "MS" else ""
        inner = f'<h2 class="sec">{DIVS[d]} — Main Draw ({len(md)})</h2>' + "".join(row(e) for e in md)
        for cap, label in (("Reserve", "Reserve"), ("Withdrawn", "Withdrawn")):
            if p.get(cap):
                inner += f'<h2 class="sec" style="margin-top:20px">{label} ({len(p[cap])})</h2>' + "".join(row(e) for e in p[cap])
        if not counts[d]:
            inner += '<div class="empty">Entries untuk turnamen ini belum dipublikasikan BWF — muncul otomatis di sini saat tersedia (biasanya 2–4 minggu sebelum event).</div>'
        body.append(f'<div id="sec-{d.lower()}" class="secwrap" {hid}>{inner}</div>')
    title = NAMES.get(ev, f"Tournament {ev}")
    bodyhtml = '''<div class="dd" id="pdd" style="position:relative">
<button class="dd-btn" onclick="event.stopPropagation();this.parentNode.classList.toggle('open')"><span id="pcur"></span><span class="arw">\u25bc</span></button>
<div class="dd-menu" id="pmenu"></div>
</div>

''' + "\n".join(body)
    bodyhtml += "\n" + """<script>
const LBL={"MS":"Tunggal Putra","WS":"Tunggal Putri","MD":"Ganda Putra","WD":"Ganda Putri","XD":"Ganda Campuran"};
function buildP(){
 const menu=document.getElementById("pmenu"); menu.innerHTML="";
 for(const d of ["MS","WS","MD","WD","XD"]){
  const it=document.createElement("div");
  it.className="dd-item"; it.dataset.d=d;
  it.innerHTML=d+" "+LBL[d]+'<span class="radio"></span>';
  it.onclick=()=>{sw(d);document.getElementById("pdd").classList.remove("open");document.getElementById("pcur").textContent=d+" "+LBL[d];buildP();};
  menu.appendChild(it);
 }
}
function sw(id){
 document.querySelectorAll(".secwrap").forEach(s=>s.hidden = s.id !== "sec-"+id.toLowerCase());
 document.querySelectorAll(".dd-item").forEach(i=>i.classList.toggle("on", i.dataset.d===id));
}
document.addEventListener("click",e=>{if(!e.target.closest(".dd"))document.querySelectorAll(".dd.open").forEach(x=>x.classList.remove("open"))});
buildP();
sw("MS");
document.getElementById("pcur").textContent="MS "+LBL.MS;
</script>"""
    out = (PAGE.replace("{title}", html.escape(title)).replace("{body}", bodyhtml)
               .replace("{gen}", GEN))
    os.makedirs(f"{BASE}/t/{ev}/players", exist_ok=True)
    open(f"{BASE}/t/{ev}/players/index.html", "w").write(out)
    return total, counts

if __name__ == "__main__":
    evs = sorted(NAMES)
    for ev in evs:
        total, c = build(ev)
        print(f"{ev} {NAMES.get(ev,'?')[:34]:36s} total={total:4d} MS {c['MS']} WS {c['WS']} MD {c['MD']} WD {c['WD']} XD {c['XD']}")
