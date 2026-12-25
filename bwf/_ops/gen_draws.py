#!/usr/bin/env python3
# Generator halaman Draws (/t/<ev>/draws/) statis untuk semua turnamen ber-ev.
# Sumber: https://sportnet.vn/bwf/internationalResource/<tmtId>/draws?division=MS|WS|MD|WD|XD&hl=EN
# Data draw baru dipublish BWF ±1 minggu sebelum event — sebelum itu halaman menampilkan catatan.
# Env: SN_REFRESH=1 utk fetch ulang.
import json, re, html, os, datetime, subprocess

BASE = os.environ.get("BWF_BASE") or os.path.dirname(os.path.abspath(__file__))
GEN = datetime.datetime.now().strftime("%d %b %Y %H:%M WIB")
REFRESH = os.environ.get("SN_REFRESH") == "1"

data = open(f"{BASE}/data.js").read()
NAMES = {}
for m in re.finditer(r'ev:(\d+)', data):
    seg = data[max(0, m.start()-300):m.start()]
    nm = re.findall(r'n:"([^"]+)"', seg)
    if nm:
        NAMES[m.group(1)] = nm[-1]

def fetch(ev):
    cache = f"{BASE}/.sportnet_draws_{ev}.json"
    if os.path.exists(cache) and not REFRESH:
        return json.load(open(cache))
    secs = {}
    for d in ("MS", "WS", "MD", "WD", "XD"):
        url = f"https://sportnet.vn/bwf/internationalResource/{ev}/draws?division={d}&hl=EN"
        r = subprocess.run(["curl", "-sL", "-m", "30", "-A", "Mozilla/5.0", url],
                           capture_output=True, text=True)
        try:
            secs[d] = json.loads(r.stdout)
        except Exception:
            secs[d] = {"ok": False, "html": ""}
    json.dump(secs, open(cache, "w"))
    return secs

DIVS = {"MS": "Tunggal Putra", "WS": "Tunggal Putri", "MD": "Ganda Putra",
        "WD": "Ganda Putri", "XD": "Ganda Campuran"}

PAGE = '''<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — Draws</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap" rel="stylesheet">
<style>
body{font-family:'DM Sans',system-ui,sans-serif;background:#121212;color:#fff;margin:0;-webkit-font-smoothing:antialiased}
.wrap{max-width:820px;margin:0 auto;padding:24px 16px 48px}
a.back{display:inline-block;background:#1f1f1f;color:#fff;border:1px solid #4d4d4d;border-radius:500px;padding:9px 18px;font-weight:700;font-size:13px;text-decoration:none;margin-bottom:20px}
.dd{position:relative;margin:0 0 16px;width:fit-content;max-width:100%}
.dd-btn{display:flex;align-items:center;gap:12px;background:#1f1f1f;color:#fff;border:1px solid #4d4d4d;border-radius:10px;padding:11px 16px;font:700 14px 'DM Sans',sans-serif;cursor:pointer;min-width:180px;justify-content:space-between}
.dd-btn .arw{color:#b3b3b3;font-size:11px}
.dd-menu{position:absolute;top:calc(100% + 6px);left:0;background:#26262b;border:1px solid #4d4d4d;border-radius:12px;min-width:260px;display:none;z-index:40;box-shadow:rgba(0,0,0,.5) 0 8px 24px;overflow:hidden}
.dd.open .dd-menu{display:block}
.dd-item{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:15px 18px;font:500 15px 'DM Sans',sans-serif;color:#fff;cursor:pointer;border-top:1px solid #3a3a3e}
.dd-item:first-child{border-top:none}
.dd-item:hover{background:#2f2f34}
.dd-item .radio{width:18px;height:18px;border:2px solid #b3b3b3;border-radius:50%;flex-shrink:0}
.dd-item.on{color:#1ed760}
.dd-item.on .radio{border-color:#1ed760;background:radial-gradient(circle,#1ed760 38%,transparent 44%)}
h2.sec{font-size:.95rem;margin:6px 0 10px;color:#fff;font-weight:700}
.content{min-height:200px}
.content table{width:100%;border-collapse:collapse;background:#181818;border-radius:8px;overflow:hidden;margin-bottom:12px}
.content th{background:#000;color:#b3b3b3;font-size:.7rem;text-transform:uppercase;letter-spacing:1.4px;padding:8px;font-weight:700}
.content td{padding:10px 12px;border-top:1px solid #242424;font-size:.85rem;font-weight:500;color:#fff}
.content a{color:#1ed760;text-decoration:none;font-weight:700}
.empty{background:#181818;border:1px dashed #4d4d4d;border-radius:8px;padding:16px;color:#b3b3b3;font-weight:500;font-size:.85rem;line-height:1.6}
.foot{margin-top:26px;font-size:.75rem;color:#b3b3b3;border-top:1px solid #242424;padding-top:12px}
</style></head><body><div class="wrap">
<a class="back" href="/bwf/">← Kembali ke jadwal</a>
<h2 style="font-size:1.05rem;margin:4px 0 14px">{title} — Draws</h2>
<div class="dd" id="tabs" style="position:relative">
<button class="dd-btn" onclick="event.stopPropagation();this.parentNode.classList.toggle('open')"><span id="dcur"></span><span class="arw">&#9660;</span></button>
<div class="dd-menu" id="dmenu"></div>
</div>
<div class="content" id="content"></div>
<div class="foot">Data draw resmi BWF · Diambil {gen} · Draw baru dipublish ±1 minggu sebelum turnamen dimulai</div>
</div>
<script>
const DATA=DATAPLACEHOLDER;
const DIVSLBL=DIVSPLACEHOLDER;
function sw(id){{
 document.querySelectorAll(".ptab").forEach(b=>b.classList.toggle("on",b.dataset.d===id));
 const c=document.getElementById("content");
 const h=DATA[id];
 c.innerHTML = h && h.trim() ? h : '<div class="empty">Draw untuk sektor ini belum dipublikasikan BWF. Bracket biasanya muncul ±1 minggu sebelum hari pertama turnamen; halaman ini akan terisi saat data tersedia.</div>';
}}
function buildTabs(){
 const menu=document.getElementById("dmenu"); menu.innerHTML="";
 ["MS","WS","MD","WD","XD"].forEach(d=>{
  const it=document.createElement("div");
  it.className="dd-item"; it.dataset.d=d;
  it.innerHTML=d+" "+DIVSLBL[d]+'<span class="radio"></span>';
  it.onclick=()=>{sw(d);document.getElementById("tabs").classList.remove("open");document.getElementById("dcur").textContent=d+" "+DIVSLBL[d];buildTabs();};
  menu.appendChild(it);
 });
 document.getElementById("dcur").textContent="MS "+DIVSLBL.MS;
}
document.addEventListener("click",e=>{if(!e.target.closest(".dd"))document.querySelectorAll(".dd.open").forEach(x=>x.classList.remove("open"))});
buildTabs();
sw("MS");
</script>
</body></html>'''

for ev in sorted(NAMES):
    secs = fetch(ev)
    data = {}
    for d in ("MS", "WS", "MD", "WD", "XD"):
        src = secs[d].get("html", "")
        data[d] = "" if "sn-empty" in src else src
    out = (PAGE.replace("DATAPLACEHOLDER", json.dumps(data))
               .replace("DIVSPLACEHOLDER", json.dumps(DIVS))
               .replace("{title}", html.escape(NAMES[ev]))
               .replace("{gen}", GEN))
    os.makedirs(f"{BASE}/t/{ev}/draws", exist_ok=True)
    open(f"{BASE}/t/{ev}/draws/index.html", "w").write(out)
print("draw pages:", len(NAMES))
