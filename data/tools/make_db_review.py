"""Build a fast review page for reading-aligned character candidates.

Input : data/annotations/db_aligned_project.json  (from align_readings.py)
Output: data/processed/db_candidates/crops/*.png
        data/processed/db_candidates/candidates.csv
        data/processed/db_candidates/review.html   (open by double-click)

On the page each crop shows the letter the published reading assigns to it. Press ✓ if the
crop shows that character (one character, reasonably boxed), ✗ otherwise. "✓ rest of line"
speeds things up. Progress is saved in the browser. "Download CSV" or "Show CSV (copy)" gives
the decisions; then run accept_db_review.py to turn accepted crops into the dataset.
"""
import csv
import html
import json
import re
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

JS = r"""
const K='db_review_v1';let S={};try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
const cells=[...document.querySelectorAll('.c')];
function save(){try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}}
function paint(){let ok=0,bad=0;cells.forEach(c=>{const v=S[c.dataset.id];c.classList.toggle('ok',v==='ok');c.classList.toggle('bad',v==='bad');if(v==='ok')ok++;if(v==='bad')bad++});
document.getElementById('n').textContent=' ✓ '+ok+'   ✗ '+bad+'   unreviewed '+(cells.length-ok-bad)+' / '+cells.length}
cells.forEach(c=>c.querySelectorAll('button').forEach(b=>b.onclick=()=>{const id=c.dataset.id,v=b.dataset.v;if(S[id]===v)delete S[id];else S[id]=v;save();paint()}));
document.querySelectorAll('.rowok').forEach(b=>b.onclick=()=>{b.closest('.line').querySelectorAll('.c').forEach(c=>{if(!S[c.dataset.id])S[c.dataset.id]='ok'});save();paint()});
function csv(){let s='id,status\n';cells.forEach(c=>{s+=c.dataset.id+','+(S[c.dataset.id]||'unreviewed')+'\n'});return s}
function show(){const o=document.getElementById('out');o.style.display='block';const t=document.getElementById('ta');t.value=csv();t.select()}
function exp(){try{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.download='db_review.csv';document.body.appendChild(a);a.click();a.remove()}catch(e){show()}}
paint();
"""

PANEL_JS = r"""
const pimg=document.getElementById('pimg'),hl=document.getElementById('hl'),zoom=document.getElementById('zoom'),info=document.getElementById('pvinfo');
let pinned=null;
function showCtx(c){const r=c.dataset.rel.split(',').map(Number);
 if(pimg.getAttribute('src')!==c.dataset.full)pimg.src=c.dataset.full;
 hl.style.left=(r[0]*100)+'%';hl.style.top=(r[1]*100)+'%';hl.style.width=(r[2]*100)+'%';hl.style.height=(r[3]*100)+'%';hl.style.display='block';
 // zoom: about 5 character widths of context, centred on the box
 const zw=zoom.clientWidth||420,zh=zoom.clientHeight||200,span=Math.max(r[2]*5,r[3]*2.2*zw/zh);
 const scale=zw/(span);const cx=r[0]+r[2]/2,cy=r[1]+r[3]/2;
 zoom.style.backgroundImage='url("'+c.dataset.full+'")';
 const iw=scale,ih=scale*(pimg.naturalHeight&&pimg.naturalWidth?pimg.naturalHeight/pimg.naturalWidth:0.5);
 zoom.style.backgroundSize=iw+'px '+ih+'px';
 zoom.style.backgroundPosition=(zw/2-cx*iw)+'px '+(zh/2-cy*ih)+'px';
 zoom.style.setProperty('--bw',(r[2]*iw)+'px');zoom.style.setProperty('--bh',(r[3]*ih)+'px');
 info.textContent=c.dataset.info+(pinned===c?'  (pinned: click again to unpin)':'');}
pimg.onload=()=>{if(pinned)showCtx(pinned)};
cells.forEach(c=>{c.addEventListener('mouseenter',()=>{if(!pinned)showCtx(c)});
 c.querySelector('img').addEventListener('click',()=>{document.querySelectorAll('.c.pin').forEach(x=>x.classList.remove('pin'));
  if(pinned===c){pinned=null}else{pinned=c;c.classList.add('pin')}showCtx(c)})});
"""

CSS = """
body{font-family:system-ui,sans-serif;margin:16px}
#main{margin-right:44vw}
#pv{position:fixed;top:12px;right:12px;width:42vw;bottom:12px;overflow:auto;background:#fafafa;border:1px solid #ccc;border-radius:8px;padding:8px;z-index:3}
#pvinfo{font-size:14px;font-weight:600;margin-bottom:6px}
#zoom{width:100%;height:200px;background:#666 no-repeat;border:1px solid #999;margin-bottom:8px;position:relative}
#zoom::after{content:'';position:absolute;left:50%;top:50%;width:var(--bw,0);height:var(--bh,0);transform:translate(-50%,-50%);outline:3px solid #f03e3e}
#wrap{position:relative;display:inline-block;width:100%}#pimg{width:100%;display:block}
#hl{position:absolute;outline:3px solid #f03e3e;box-shadow:0 0 0 2000px rgba(0,0,0,.18);display:none;pointer-events:none}
.c.pin{box-shadow:0 0 0 3px #1c7ed6}
.c img{cursor:zoom-in}
#bar{position:sticky;top:0;background:#fff;padding:8px 0;z-index:2;border-bottom:1px solid #ddd}
#bar button{font-size:14px;padding:6px 12px;margin-right:6px}
textarea{width:100%;height:200px;font-family:monospace}
.rec{margin:18px 0;padding:8px;border:1px solid #ddd;border-radius:6px}
.rec h3{margin:2px 0 6px;font-size:15px}.line{margin:8px 0}.rd{font-size:13px;color:#444;margin-bottom:4px}
.c{display:inline-block;margin:3px;padding:3px;border:2px solid #eee;border-radius:6px;text-align:center;vertical-align:top}
.c img{height:70px;display:block;margin:auto;background:#999}.lab{font-size:20px;font-weight:600}
.c.ok{border-color:#2b8a3e;background:#d3f9d8}.c.bad{border-color:#c92a2a;background:#ffc9c9}
.c button{font-size:13px;padding:1px 8px;margin:2px 1px;cursor:pointer}.rowok{font-size:12px;margin-left:8px}
"""


def main():
    proj = json.load(open(ROOT / "annotations" / "db_aligned_project.json", encoding="utf-8"))
    recs = {json.loads(l)["image_files"][0] if json.loads(l).get("image_files") else None: json.loads(l)
            for l in open(ROOT / "raw" / "inscriptions_lk" / "records.jsonl", encoding="utf-8") if l.strip()}
    out = ROOT / "processed" / "db_candidates"
    (out / "crops").mkdir(parents=True, exist_ok=True)
    rows, parts = [], []
    for m in proj["_via_img_metadata"].values():
        fa = m["file_attributes"]
        rec = recs.get(m["filename"], {})
        im = Image.open(ROOT / "raw" / "inscriptions_lk" / "images" / m["filename"]).convert("L")
        # resized copy of the full estampage for the context panel
        (out / "full").mkdir(exist_ok=True)
        full_fn = "full/" + re.sub(r"[^A-Za-z0-9_.-]+", "_", Path(m["filename"]).stem) + ".jpg"
        fim = im.copy()
        fim.thumbnail((1600, 1600))
        fim.save(out / full_fn, quality=88)
        IW, IH = im.width, im.height
        lines = {}
        for g in m["regions"]:
            ra, s = g["region_attributes"], g["shape_attributes"]
            mm = re.match(r"reading L(\d+)#(\d+): (\S+)", ra.get("note", ""))
            if not (ra.get("letter") and mm):
                continue
            li, k, txt = int(mm.group(1)), int(mm.group(2)), mm.group(3)
            cid = f"{fa['inscription_id']}_L{li}_{k:02d}"
            pad = int(0.06 * max(s["width"], s["height"]))
            box = (max(0, s["x"] - pad), max(0, s["y"] - pad), min(im.width, s["x"] + s["width"] + pad),
                   min(im.height, s["y"] + s["height"] + pad))
            fn = f"{cid}.png"
            im.crop(box).save(out / "crops" / fn)
            row = dict(id=cid, path=f"crops/{fn}", **{"class": ra["letter"]}, modifier=ra["modifier"], text=txt,
                       era=fa["era"], source_inscription=fa["inscription_id"], restored=int("[restored]" in ra["note"]),
                       image=m["filename"], bbox=";".join(map(str, box)),
                       full=full_fn, rel=",".join(f"{v:.4f}" for v in (s["x"] / IW, s["y"] / IH, s["width"] / IW, s["height"] / IH)))
            rows.append(row)
            lines.setdefault(li, []).append(row)
        if not lines:
            continue
        tl = rec.get("translit_lines", [])
        h = [f"<div class=rec><h3>{html.escape(fa['inscription_id'])} · {html.escape(fa['era'])} · "
             f"{html.escape(fa.get('source', ''))} · {html.escape(fa.get('date_text', ''))}</h3>"]
        for li in sorted(lines):
            rd = html.escape(tl[li - 1]) if li - 1 < len(tl) else ""
            h.append(f"<div class=line><div class=rd>Line {li}: {rd} <button class=rowok>✓ rest of line</button></div>")
            for r in sorted(lines[li], key=lambda r: r["id"]):
                mark = " *" if r["restored"] else ""
                h.append(f"<div class=c data-id='{html.escape(r['id'])}' data-full='{html.escape(r['full'])}' data-rel='{r['rel']}' "
                         f"data-info='{html.escape(fa['inscription_id'])} · line {li} · {html.escape(r['text'])}'>"
                         f"<img src='{html.escape(r['path'])}' loading=lazy>"
                         f"<div class=lab>{html.escape(r['text'])}{mark}</div><button data-v=ok>✓</button><button data-v=bad>✗</button></div>")
            h.append("</div>")
        h.append("</div>")
        parts.append("".join(h))
    with open(out / "candidates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    page = ("<!doctype html><meta charset=utf-8><title>Reading-aligned candidates review</title><style>" + CSS + "</style>"
            "<div id=bar><b>Review reading-aligned characters</b>: ✓ if the crop shows the letter written under it "
            "(one character, reasonably boxed); ✗ otherwise. * = letter restored by the editor (be strict). "
            "<br><button onclick=exp()>Download CSV</button><button onclick=show()>Show CSV (copy)</button><span id=n></span>"
            "<div id=out style=display:none><p>Copy and paste into a file or a message:</p><textarea id=ta></textarea></div></div>"
            + "<div id=main>" + "".join(parts) + "</div>"
            "<div id=pv><div id=pvinfo>Hover over or click a crop to see it on the full estampage</div>"
            "<div id=zoom></div><div id=wrap><img id=pimg alt=''><div id=hl></div></div></div>"
            "<script>" + JS + PANEL_JS + "</script>")
    (out / "review.html").write_text(page, encoding="utf-8")
    print(f"{len(rows)} candidates from {len(parts)} inscriptions -> {out / 'review.html'}")


if __name__ == "__main__":
    main()
