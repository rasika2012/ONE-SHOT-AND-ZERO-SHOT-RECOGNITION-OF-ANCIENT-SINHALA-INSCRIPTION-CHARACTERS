"""Align published transliterations (db.inscriptions.lk) with detected character boxes.

For each record:
  1. boxes  = detect_char_boxes_v2.detect(image, mode="crop")  (line index + reading order)
  2. reading lines -> aksharas (translit.aksharas)
  3. choose the detected lines that correspond to the reading lines (the L lines with most boxes,
     kept in top-to-bottom order)
  4. per line, monotone DP alignment of boxes (by x) to aksharas: cost = position error
     (box centre vs expected akshara position, in character widths) + small template term;
     unmatched box / akshara cost GAP
  5. quality = matched aksharas / all aksharas, and mean position error; records above the
     threshold go into a VIA project with letter+modifier pre-filled FROM THE READING, flagged
     uncertain=yes. The annotator checks each box (the reading is authoritative; the risk is
     misalignment) and unticks 'uncertain' when correct. via_to_crops.py skips uncertain boxes.

Usage (code venv, from data/tools):
  python align_readings.py --out ../annotations/db_aligned_project.json [--min-quality 0.6] [--preview DIR]
"""
import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent / "code" / "src"))
sys.path.insert(0, str(ROOT.parent / "code" / "scripts"))
from detect_char_boxes_v2 import detect  # noqa: E402
from make_via_project import project as EMPTY  # noqa: E402
from translit import aksharas  # noqa: E402

GAP = 1.2


def align_line(xs, cw, n, x0, x1, sim=None, lam=0.5):
    """Monotone alignment of m boxes (centres xs, sorted) to n aksharas evenly spread on [x0, x1].
    Returns list of (box_idx, akshara_idx)."""
    m = len(xs)
    if m == 0 or n == 0:
        return []
    exp = [x0 + (k + 0.5) * (x1 - x0) / n for k in range(n)]
    D = np.full((m + 1, n + 1), np.inf)
    B = np.zeros((m + 1, n + 1), dtype=int)
    D[0, :] = np.arange(n + 1) * GAP
    D[:, 0] = np.arange(m + 1) * GAP
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            c = abs(xs[i - 1] - exp[j - 1]) / cw
            if sim is not None:
                c += lam * (1 - sim[i - 1][j - 1])
            opts = (D[i - 1, j - 1] + c, D[i - 1, j] + GAP, D[i, j - 1] + GAP)
            k = int(np.argmin(opts))
            D[i, j], B[i, j] = opts[k], k
    pairs, i, j = [], m, n
    while i > 0 and j > 0:
        if B[i, j] == 0:
            pairs.append((i - 1, j - 1)); i, j = i - 1, j - 1
        elif B[i, j] == 1:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def process(rec, img_dir):
    if not rec.get("image_files") or not rec.get("translit_lines"):
        return None
    lines = [aksharas(l) for l in rec["translit_lines"]]
    lines = [l for l in lines if l]
    if not lines:
        return None
    path = img_dir / rec["image_files"][0]
    boxes, (W, H), info = detect(path, mode="crop")
    if not boxes:
        return None
    by_line = {}
    for b in boxes:
        by_line.setdefault(b[4], []).append(b)
    L = len(lines)
    chosen = sorted(sorted(by_line, key=lambda k: -len(by_line[k]))[:L])
    if len(chosen) < L:
        return {"rec": rec, "path": path, "quality": 0.0, "regions": [], "info": info, "n_aks": sum(map(len, lines))}
    cw = info["char_w"]
    regions, matched, errs = [], 0, []
    for li, (lk, aks) in enumerate(zip(chosen, lines)):
        bs = sorted(by_line[lk], key=lambda b: b[0])
        xs = [(b[0] + b[2]) / 2 for b in bs]
        x0, x1 = min(b[0] for b in bs), max(b[2] for b in bs)
        pairs = align_line(xs, cw, len(aks), x0, x1)
        got = {bi: aj for bi, aj in pairs}
        for bi, b in enumerate(bs):
            ra = {"letter": "", "modifier": "none", "degradation": "2", "uncertain": {"yes": True}, "note": ""}
            if bi in got:
                a = aks[got[bi]]
                ra.update(letter=a["letter"], modifier=a["modifier"],
                          note=f"reading L{li + 1}#{got[bi] + 1}: {a['text']}" + (" [restored]" if a["uncertain"] else ""))
                exp = x0 + (got[bi] + 0.5) * (x1 - x0) / len(aks)
                errs.append(abs(xs[bi] - exp) / cw)
                matched += 1
            else:
                ra["note"] = "unmatched box"
            regions.append({"shape_attributes": {"name": "rect", "x": int(b[0]), "y": int(b[1]),
                                                 "width": int(b[2] - b[0]), "height": int(b[3] - b[1])},
                            "region_attributes": ra})
    n_aks = sum(map(len, lines))
    q = matched / n_aks if n_aks else 0.0
    return {"rec": rec, "path": path, "quality": q, "pos_err": float(np.mean(errs)) if errs else None,
            "regions": regions, "info": info, "n_aks": n_aks, "n_boxes": len(boxes)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default=str(ROOT / "raw" / "inscriptions_lk" / "records.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "annotations" / "db_aligned_project.json"))
    ap.add_argument("--min-quality", type=float, default=0.6)
    ap.add_argument("--max-pos-err", type=float, default=0.6)
    ap.add_argument("--preview", default="")
    ap.add_argument("--only", default="", help="comma-separated record numbers/ids for testing")
    a = ap.parse_args()
    img_dir = Path(a.records).parent / "images"
    recs = [json.loads(l) for l in open(a.records, encoding="utf-8") if l.strip()]
    if a.only:
        want = set(a.only.split(","))
        recs = [r for r in recs if str(r.get("number")) in want or str(r["id"]) in want]
    proj = copy.deepcopy(EMPTY)
    proj["_via_settings"]["core"]["default_filepath"] = "../../raw/inscriptions_lk/images/"
    kept, stats = 0, []
    for r in recs:
        try:
            res = process(r, img_dir)
        except Exception as e:  # unreadable image etc.
            print(f"#{r.get('number')} ({r['id']}): error {e}")
            continue
        if not res:
            continue
        ok = res["quality"] >= a.min_quality and (res["pos_err"] or 9) <= a.max_pos_err
        stats.append((r["id"], r.get("number"), res["quality"], res.get("pos_err"), res["n_aks"], res.get("n_boxes"), ok))
        if a.preview:
            Path(a.preview).mkdir(parents=True, exist_ok=True)
            im = Image.open(res["path"]).convert("RGB")
            d = ImageDraw.Draw(im)
            for reg in res["regions"]:
                s, ra = reg["shape_attributes"], reg["region_attributes"]
                col = (0, 170, 0) if ra["letter"] else (220, 0, 0)
                d.rectangle((s["x"], s["y"], s["x"] + s["width"], s["y"] + s["height"]), outline=col, width=3)
                if ra["letter"]:
                    d.text((s["x"] + 3, s["y"] + 2), ra["note"].split(": ")[-1].split(" ")[0], fill=(255, 230, 0))
            im.save(Path(a.preview) / f"{r['id']}_q{res['quality']:.2f}.png")
        if not ok:
            continue
        era = "E1" if (r.get("script") or "").startswith("Early") else "E2"
        fn = r["image_files"][0]
        key = f"{fn}-1"
        proj["_via_img_metadata"][key] = {"filename": fn, "size": -1, "regions": res["regions"],
                                          "file_attributes": {"inscription_id": f"ILK-{r['id']}" + (f"-No{r['number']}" if r.get("number") else ""),
                                                              "era": era, "source": (r.get("publication") or "") + f"; {r.get('site') or ''}",
                                                              "date_text": r.get("period") or ""}}
        proj["_via_image_id_list"].append(key)
        kept += 1
    json.dump(proj, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    qs = [s[2] for s in stats]
    print(f"processed {len(stats)} records; kept {kept} (quality >= {a.min_quality}, pos_err <= {a.max_pos_err}); "
          f"median quality {np.median(qs) if qs else 0:.2f}")
    print(f"pre-filled boxes in kept records: {sum(1 for m in proj['_via_img_metadata'].values() for g in m['regions'] if g['region_attributes']['letter'])}")
    json.dump([dict(id=s[0], number=s[1], quality=s[2], pos_err=s[3], n_aksharas=s[4], n_boxes=s[5], kept=s[6]) for s in stats],
              open(Path(a.out).with_suffix(".stats.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
