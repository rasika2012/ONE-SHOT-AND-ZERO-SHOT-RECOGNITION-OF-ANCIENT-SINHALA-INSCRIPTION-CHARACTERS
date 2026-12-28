"""Give chart-template glyphs unambiguous names and build a manual-review page.

Renames data/external/chart_templates/images/* to
    <NN>_<ascii>__<era>.png      e.g. 23_tta__E2.png  (ṭa, 1st-3rd c. AD)
where NN is the Sinhala alphabet order and <ascii> is a case-insensitive-safe
transliteration (retroflex = doubled letter, ś = sh, ṣ = ssa, long vowels doubled).
Also writes:
    by_letter/<NN>_<sinhala>_<ascii>/<era>.png   (copies, for browsing in Finder)
    review.html     grid (rows = letters, columns = eras); click a glyph to flag it,
                    then "Export CSV" to download your review decisions
    templates.csv   updated with columns order, ascii, path
Run:  python name_chart_templates.py [chart_templates_dir]
"""
import csv
import html
import os
import shutil
import sys
from pathlib import Path

# Sinhala order with ASCII names (unique even on case-insensitive file systems)
ORDER = [
    ("ං", "ṁ", "anusvara"), ("ඃ", "ḥ", "visarga"),
    ("අ", "a", "a"), ("ආ", "ā", "aa"), ("ඇ", "æ", "ae"), ("ඈ", "ǣ", "aee"), ("ඉ", "i", "i"), ("ඊ", "ī", "ii"),
    ("උ", "u", "u"), ("ඌ", "ū", "uu"), ("ඍ", "r̥", "ru"), ("ඎ", "r̥̄", "ruu"), ("ඏ", "l̥", "lu"), ("ඐ", "l̥̄", "luu"),
    ("එ", "e", "e"), ("ඒ", "ē", "ee"), ("ඓ", "ai", "ai"), ("ඔ", "o", "o"), ("ඕ", "ō", "oo"), ("ඖ", "au", "au"),
    ("ක", "ka", "ka"), ("ඛ", "kha", "kha"), ("ග", "ga", "ga"), ("ඝ", "gha", "gha"), ("ඞ", "ṅa", "nga"), ("ඟ", "n̆ga", "nnga_pn"),
    ("ච", "ca", "ca"), ("ඡ", "cha", "cha"), ("ජ", "ja", "ja"), ("ඣ", "jha", "jha"), ("ඤ", "ña", "nya"), ("ඥ", "jña", "jnya"),
    ("ඦ", "n̆ja", "nja_pn"), ("ට", "ṭa", "tta"), ("ඨ", "ṭha", "ttha"), ("ඩ", "ḍa", "dda"), ("ඪ", "ḍha", "ddha"),
    ("ණ", "ṇa", "nna"), ("ඬ", "n̆ḍa", "ndda_pn"), ("ත", "ta", "ta"), ("ථ", "tha", "tha"), ("ද", "da", "da"),
    ("ධ", "dha", "dha"), ("න", "na", "na"), ("ඳ", "n̆da", "nda_pn"), ("ප", "pa", "pa"), ("ඵ", "pha", "pha"),
    ("බ", "ba", "ba"), ("භ", "bha", "bha"), ("ම", "ma", "ma"), ("ඹ", "m̆ba", "mba_pn"), ("ය", "ya", "ya"),
    ("ර", "ra", "ra"), ("ල", "la", "la"), ("ව", "va", "va"), ("ශ", "śa", "sha"), ("ෂ", "ṣa", "ssa"),
    ("ස", "sa", "sa"), ("හ", "ha", "ha"), ("ළ", "ḷa", "lla"), ("ෆ", "fa", "fa"),
]
ERAS = ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "P1737", "P1876", "P1891", "F1996"]
ERA_LABEL = {"E1": "3–1 BC", "E2": "1–3 AD", "E3": "4–5 AD", "E4": "6–7 AD", "E5": "8–10 AD", "E6": "12 AD",
             "E7": "15 AD", "P1737": "1737", "P1876": "1876", "P1891": "1891", "F1996": "1996 font"}


def main(d):
    d = Path(d)
    by_si = {si: (i, tr, asc) for i, (si, tr, asc) in enumerate(ORDER)}
    rows = list(csv.DictReader(open(d / "templates.csv", encoding="utf-8")))
    for r in rows:
        i, tr, asc = by_si[r["letter_si"]]
        assert tr == r["letter"], (tr, r["letter"])
        new = f"images/{i:02d}_{asc}__{r['era']}.png"
        if r["path"] != new:
            os.replace(d / r["path"], d / new)
        r.update(order=i, ascii=asc, path=new)
    fields = ["path", "order", "letter_si", "letter", "ascii", "era", "era_dates", "source_ref", "page"]
    rows.sort(key=lambda r: (int(r["order"]), ERAS.index(r["era"]) if r["era"] in ERAS else 99))
    with open(d / "templates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    # Finder-friendly copies grouped by letter
    bl = d / "by_letter"
    if bl.exists():
        shutil.rmtree(bl)
    for r in rows:
        sub = bl / f"{int(r['order']):02d}_{r['letter_si']}_{r['ascii']}"
        sub.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d / r["path"], sub / f"{r['era']}.png")

    # Review page
    cell = {(r["letter_si"], r["era"]): r for r in rows}
    h = ["<!doctype html><meta charset=utf-8><title>Chart template review</title><style>",
         "body{font-family:system-ui,sans-serif;margin:16px}table{border-collapse:collapse}",
         "td,th{border:1px solid #ccc;padding:3px;text-align:center;vertical-align:middle}",
         "th{background:#f3f3f3;position:sticky;top:0}td.l{font-size:22px;white-space:nowrap;text-align:left}",
         "td.l small{font-size:12px;color:#555}img{height:52px;cursor:pointer;display:block;margin:auto}",
         "td.bad{background:#ffc9c9}td.bad img{outline:3px solid #d00}.src{font-size:10px;color:#777}",
         "#bar{position:sticky;top:0;background:#fff;padding:8px 0;z-index:2}button{font-size:14px;padding:6px 12px}",
         "</style><div id=bar><b>Chart template review</b>: click a glyph to flag it as WRONG (red), click again to unflag. ",
         "Flags are kept in this browser. <button onclick=exp()>Export CSV</button> <span id=n></span></div><table><tr><th>Letter</th>"]
    h += [f"<th>{e}<br><small>{ERA_LABEL[e]}</small></th>" for e in ERAS]
    h.append("</tr>")
    for si, tr, asc in ORDER:
        if not any((si, e) in cell for e in ERAS):
            continue
        h.append(f"<tr><td class=l>{si} <small>{html.escape(tr)} · {asc}</small></td>")
        for e in ERAS:
            r = cell.get((si, e))
            if r:
                fn = html.escape(r["path"])
                src = f"<div class=src>src {html.escape(r['source_ref'])}</div>" if r["source_ref"] else ""
                h.append(f"<td data-f='{fn}' data-l='{html.escape(tr)}' data-e='{e}'><img src='{fn}' title='{html.escape(tr)} {e}'>{src}</td>")
            else:
                h.append("<td></td>")
        h.append("</tr>")
    h.append("""</table><script>
const K='chart_review_flags';let F={};try{F=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
function paint(){document.querySelectorAll('td[data-f]').forEach(td=>td.classList.toggle('bad',!!F[td.dataset.f]));
document.getElementById('n').textContent=Object.keys(F).length+' flagged'}
document.querySelectorAll('td[data-f]').forEach(td=>td.onclick=()=>{const f=td.dataset.f;
if(F[f])delete F[f];else{const c=prompt('Flag '+td.dataset.l+' / '+td.dataset.e+' as wrong. What should it be? (optional note)','');if(c===null)return;F[f]=c||'wrong'}
try{localStorage.setItem(K,JSON.stringify(F))}catch(e){};paint()});
function exp(){let s='path,assigned_letter,era,flag_note\\n';document.querySelectorAll('td[data-f]').forEach(td=>{const f=td.dataset.f;
if(F[f])s+=`${f},${td.dataset.l},${td.dataset.e},"${String(F[f]).replace(/"/g,'""')}"\\n`});
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/csv'}));a.download='chart_review_flags.csv';a.click()}
paint();</script>""")
    (d / "review.html").write_text("".join(h), encoding="utf-8")
    print(f"renamed {len(rows)} glyphs; wrote {bl} and {d/'review.html'}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../external/chart_templates")
