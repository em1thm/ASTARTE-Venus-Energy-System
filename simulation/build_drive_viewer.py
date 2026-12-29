"""Build the offline drive comparison from the replay CSV."""
import csv
import json
from pathlib import Path
from drive_windows import LIMITS, CAPACITIES, MODES

ROOT = Path(__file__).resolve().parent


def dataset():
    records = {}
    with (ROOT/'drive_windows.csv').open() as f:
        for row in csv.DictReader(f):
            key = (int(row['loss_day']), int(row['capacity_ah']), float(row['limit_a']), row['mode'])
            records[key] = [int(row['full_days']), int(row['post_requested']),
                            int(row['post_completed']), float(row['post_drive_wh']),
                            float(row['post_drive_slot_heat_wh']), int(row['post_electrical']),
                            int(row['first_missed'] or 0), row['service_by_day']]
    return [[[records[day, cap, limit, mode] for mode in MODES]
             for cap in CAPACITIES for limit in LIMITS] for day in range(1, 61)]


PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ASTARTE · What can one battery keep running?</title>
<style>
*{box-sizing:border-box}
:root{--ink:#1b2827;--rule:#c9cec7;--accent:#253c58;--soft:#e2e7e0;--warning:#a93a16}
body{font:16px/1.42 Arial,sans-serif;color:var(--ink);background:#faf9f4;margin:0;font-variant-numeric:tabular-nums}
main{margin:auto;max-width:980px;padding:30px 40px}
header,footer,.line{display:flex;align-items:center;justify-content:space-between;gap:10px}
header,footer,.meta,output,select{font:12px/1.4 "Courier New",monospace}
header{border-top:3px solid;padding:11px 0;text-transform:uppercase;letter-spacing:.09em}
header strong{color:var(--accent);font-size:15px}
h1{font:normal clamp(30px,4.4vw,45px)/1.08 Georgia,serif;letter-spacing:-.035em;margin:18px 0 10px}
p{margin:0 0 21px;max-width:775px;color:#42504c}
form,.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px}
form{padding:15px 0 18px;border-block:1px solid var(--rule);margin-bottom:26px}
label,.meta,dt{color:#45524c;font-size:13px}
select,input{width:100%;height:32px;margin:6px 0 0;accent-color:var(--accent);color:inherit}
select{background:#faf9f4;border:1px solid #939c94;border-radius:0;font-size:14px;padding:4px}
output{font-size:14px;color:var(--accent);font-weight:bold}
h2{font-size:17px;margin:0 0 4px}
.fig{font:normal 34px Georgia,serif;margin-top:10px}
.fig span{font:14px Arial,sans-serif;color:#52605b}
dl{margin:14px 0 0}
dl div{display:flex;justify-content:space-between;gap:4px;border-top:1px solid var(--rule);padding:6px 0;align-items:baseline}
dd{margin:0;font-size:14px;font-weight:bold}
.matrix{display:grid;gap:3px;grid-template-columns:repeat(15,1fr);margin:10px 0 0}
i{background:var(--soft);aspect-ratio:1}
i.on{background:var(--accent)}
i.bad{background:var(--warning)}
aside{border-left:3px solid var(--accent);padding-left:14px;margin:22px 0;font-size:15px;max-width:840px}
footer{color:#45524c;border-top:1px solid var(--rule);padding-top:11px;flex-wrap:wrap}
button{border:none;border-bottom:1px solid;background:none;color:var(--accent);font:inherit;padding:0;cursor:pointer}
@media(max-width:720px){main{padding:20px}form,.grid{grid-template-columns:1fr;gap:13px}header{font-size:10px}section+section{border-top:2px solid;padding-top:16px}header strong{font-size:12px}.matrix{max-width:380px}h1{margin-top:10px}}
</style>
<main>
<header><strong>ASTARTE</strong><span>Venus rover   /   Power</span></header>
<h1>What can one battery keep running?</h1>
<p>Each square is a mission day. Dark squares have all required loads served. Rust marks a missed load. Change when one battery source fails, then compare three ways to use the remaining source.</p>
<form>
<label><span class="line">First day with one source <output id="value"></output></span><input type="range" min="1" max="60" step="1" value="20" id="day"></label>
<label>Actual cell capacity<select id="cap"><option>16 Ah</option><option>20 Ah</option></select></label>
<label>Current limit per string<select id="lim"><option>1.0 A</option><option>1.3 A</option><option selected>2.0 A</option></select></label>
</form>
<div class="grid" aria-live="polite" id="cards"></div>
<aside id="note"></aside>
<footer><span>60 days · 20 Ah planning assumption · 20% charge floor</span><button type="button" id="reset">Reset settings</button></footer>
</main>
<script>
const data = __DATA__;
const el = id => document.getElementById(id);
const labels=['Full drive','Short drive','Lower power'];
const desc=['75 W × 10 min','75 W × 5 min','37.5 W × 10 min'];
function render(){
  const day=Number(el('day').value);
  el('value').textContent=day;
  const group=data[day-1][3*el('cap').selectedIndex+el('lim').selectedIndex];
  el('cards').innerHTML=group.map(([days,requests,done,wh,heat,cut,first,mask],i)=>{
    const tiles=Array.from(mask,bit=>'<i class="'+(bit==='1'?'on':'bad')+'"></i>').join('');
    return `<section><h2>${labels[i]}</h2><div class="meta">${desc[i]}</div>
    <div class="fig">${days}<span> / 60 service days</span></div>
    <div class="matrix" aria-hidden="true">${tiles}</div>
    <dl><div><dt>First missed day</dt><dd>${first||'None'}</dd></div>
    <div><dt>Drives after loss</dt><dd>${requests?done+' / '+requests:'No request'}</dd></div>
    <div><dt>Electrical rejections</dt><dd>${cut}</dd></div>
    <div><dt>Drive energy</dt><dd>${wh.toFixed(2)} Wh</dd></div>
    <div><dt>Cell heat in drive slots</dt><dd>${heat.toFixed(2)} Wh</dd></div></dl></section>`;
  }).join('');
  el('note').textContent='Drive counts, electrical rejections, energy and cell heat cover the period after source loss. '+
    (group[1][1]===0?'The original schedule has no drive requests left.':
    group[1][5]>0?'A shorter drive still asks for full power at the start. The lower-power option reduces the current.':
    'Short and lower-power drives each request 6.25 Wh of mobility energy. Compare the heat at the two power levels.');
}
document.querySelector('form').addEventListener('input',render);
el('reset').onclick=()=>{document.querySelector('form').reset();render()};
render();
</script>
</html>
"""


if __name__ == '__main__':
    data = json.dumps(dataset(), separators=(',', ':'))
    (ROOT/'drive_viewer.html').write_text(PAGE.replace('__DATA__', data), encoding='utf-8')
