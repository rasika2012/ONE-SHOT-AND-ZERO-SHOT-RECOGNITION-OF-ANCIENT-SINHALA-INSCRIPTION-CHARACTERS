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
const KB='db_review_boxes_v1';let BX={};try{BX=JSON.parse(localStorage.getItem(KB)||'{}')}catch(e){}
function saveB(){try{localStorage.setItem(KB,JSON.stringify(BX))}catch(e){}}
function csv(){let s='id,status,adj_x,adj_y,adj_w,adj_h\n';cells.forEach(c=>{const b=BX[c.dataset.id];
 s+=c.dataset.id+','+(S[c.dataset.id]||'unreviewed')+','+(b?b.map(v=>v.toFixed(5)).join(','):',,,')+'\n'});return s}
function show(){const o=document.getElementById('out');o.style.display='block';const t=document.getElementById('ta');t.value=csv();t.select()}
function exp(){try{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.download='db_review.csv';document.body.appendChild(a);a.click();a.remove()}catch(e){show()}}
paint();
"""

PANEL_JS = r"""
const pimg=document.getElementById('pimg'),hl=document.getElementById('hl'),zoom=document.getElementById('zoom'),
      zbox=document.getElementById('zbox'),info=document.getElementById('pvinfo');
let pinned=null,cur=null,Z=null;   // Z = current zoom mapping {iw,ih,ox,oy}
function boxOf(c){return BX[c.dataset.id]||c.dataset.rel.split(',').map(Number)}
function aspect(){return pimg.naturalWidth?pimg.naturalHeight/pimg.naturalWidth:0.5}
function placeBox(r){
 hl.style.left=(r[0]*100)+'%';hl.style.top=(r[1]*100)+'%';hl.style.width=(r[2]*100)+'%';hl.style.height=(r[3]*100)+'%';hl.style.display='block';
 if(Z){zbox.style.left=(Z.ox+r[0]*Z.iw)+'px';zbox.style.top=(Z.oy+r[1]*Z.ih)+'px';zbox.style.width=(r[2]*Z.iw)+'px';zbox.style.height=(r[3]*Z.ih)+'px';zbox.style.display='block'}}
function showCtx(c,keepView){cur=c;const r=boxOf(c);
 if(pimg.getAttribute('src')!==c.dataset.full)pimg.src=c.dataset.full;
 if(!keepView){ // zoom: ~5 character widths of context, centred on the ORIGINAL box (so redrawing doesn't jump)
  const o=c.dataset.rel.split(',').map(Number);
  const zw=zoom.clientWidth||420,zh=zoom.clientHeight||300,span=Math.max(o[2]*5,o[3]*2.2*zw/zh);
  const iw=zw/span,ih=iw*aspect(),cx=o[0]+o[2]/2,cy=o[1]+o[3]/2;
  Z={iw:iw,ih:ih,ox:zw/2-cx*iw,oy:zh/2-cy*ih};
  zoom.style.backgroundImage='url("'+c.dataset.full+'")';zoom.style.backgroundSize=iw+'px '+ih+'px';
  zoom.style.backgroundPosition=Z.ox+'px '+Z.oy+'px';}
 placeBox(r);
 info.textContent=c.dataset.info+(BX[c.dataset.id]?'  · box adjusted':'')+(pinned===c?'  · pinned':'');}
function refreshThumb(c){ // show the adjusted crop with CSS (works from file://, no canvas)
 const r=boxOf(c),img=c.querySelector('img'),im=new Image();
 im.onload=()=>{const W=im.naturalWidth,H=im.naturalHeight,th=70,k=th/(r[3]*H),tw=Math.max(8,r[2]*W*k);
  let d=c.querySelector('.adjthumb');if(!d){d=document.createElement('div');d.className='adjthumb';img.after(d)}
  d.style.width=tw+'px';d.style.height=th+'px';d.style.backgroundImage='url("'+c.dataset.full+'")';
  d.style.backgroundSize=(W*k)+'px '+(H*k)+'px';d.style.backgroundPosition=(-r[0]*W*k)+'px '+(-r[1]*H*k)+'px';
  img.style.display='none';d.onclick=()=>img.click()};
 im.src=c.dataset.full}
pimg.onload=()=>{if(cur)showCtx(cur)};
cells.forEach(c=>{c.addEventListener('mouseenter',()=>{if(!pinned)showCtx(c)});
 c.querySelector('img').addEventListener('click',()=>{document.querySelectorAll('.c.pin').forEach(x=>x.classList.remove('pin'));
  if(pinned===c){pinned=null}else{pinned=c;c.classList.add('pin')}showCtx(c)});
 if(BX[c.dataset.id]){c.classList.add('adj');refreshThumb(c)}});
// Draw a new box on the zoom view (drag). Applies to the pinned crop (or the one last hovered).
let drag=null;
function rel(e){const b=zoom.getBoundingClientRect();return[(e.clientX-b.left-Z.ox)/Z.iw,(e.clientY-b.top-Z.oy)/Z.ih]}
zoom.addEventListener('mousedown',e=>{if(!cur||!Z)return;e.preventDefault();if(!pinned){pinned=cur;cur.classList.add('pin')}drag=rel(e)});
window.addEventListener('mousemove',e=>{if(!drag)return;const p=rel(e);
 placeBox([Math.min(drag[0],p[0]),Math.min(drag[1],p[1]),Math.abs(p[0]-drag[0]),Math.abs(p[1]-drag[1])])});
window.addEventListener('mouseup',e=>{if(!drag)return;const p=rel(e);
 const r=[Math.max(0,Math.min(drag[0],p[0])),Math.max(0,Math.min(drag[1],p[1])),Math.abs(p[0]-drag[0]),Math.abs(p[1]-drag[1])];drag=null;
 if(r[2]*Z.iw<6||r[3]*Z.ih<6){showCtx(cur,true);return}   // ignore accidental clicks
 BX[cur.dataset.id]=r;saveB();cur.classList.add('adj');
 if(!S[cur.dataset.id]){S[cur.dataset.id]='ok';save();paint()}   // adjusting a box implies the label is right
 refreshThumb(cur);showCtx(cur,true)});
document.getElementById('resetbox').onclick=()=>{if(!cur)return;delete BX[cur.dataset.id];saveB();cur.classList.remove('adj');
 const d=cur.querySelector('.adjthumb');if(d)d.remove();cur.querySelector('img').style.display='';showCtx(cur,true)};
"""

CSS = """
body{font-family:system-ui,sans-serif;margin:16px}
#main{margin-right:44vw}
#pv{position:fixed;top:12px;right:12px;width:42vw;bottom:12px;overflow:auto;background:#fafafa;border:1px solid #ccc;border-radius:8px;padding:8px;z-index:3}
#pvinfo{font-size:14px;font-weight:600;margin-bottom:6px}
#zoom{width:100%;height:300px;background:#666 no-repeat;border:1px solid #999;margin-bottom:4px;position:relative;overflow:hidden;cursor:crosshair;user-select:none}
#zbox{position:absolute;outline:3px solid #f03e3e;display:none;pointer-events:none}
#zhelp{font-size:12px;color:#555;margin-bottom:8px}#resetbox{font-size:12px;margin-left:6px}
.c.adj{outline:2px dashed #1c7ed6}
.adjthumb{margin:auto;background-repeat:no-repeat;background-color:#999;cursor:zoom-in}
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
                         f"<img src='{html.escape(r['path'])}' data-orig='{html.escape(r['path'])}' loading=lazy>"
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
            "<div id=zoom><div id=zbox></div></div>"
            "<div id=zhelp>To fix a box: <b>click-drag on the zoom view</b> to draw the correct box (it is saved, the crop updates, and it is marked ✓). "
            "<button id=resetbox>Reset box</button></div>"
            "<div id=wrap><img id=pimg alt=''><div id=hl></div></div></div>"
            "<script>" + JS + PANEL_JS + "</script>")
    (out / "review.html").write_text(page, encoding="utf-8")
    print(f"{len(rows)} candidates from {len(parts)} inscriptions -> {out / 'review.html'}")


if __name__ == "__main__":
    main()
