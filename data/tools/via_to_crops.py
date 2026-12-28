"""Convert a saved VIA 2 project (JSON) into character crops + crops.csv for the sinhala_fsl code.

Usage:
  python via_to_crops.py --project ../annotations/sinhala_via_project.json \
      --images ../raw/plates --out ../processed [--pad 0.08] [--keep-uncertain]

Writes:
  <out>/crops/<inscription_id>_<nnnn>.png
  <out>/crops.csv  with columns path,class,era,source_inscription,degradation,modifier,uncertain,plate,bbox
Rows with letter UNKNOWN/OTHER or empty are skipped; uncertain rows are skipped unless --keep-uncertain.
Prints a summary per class / era / inscription.
"""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

from PIL import Image


def first_key(d):
    """VIA stores dropdown/radio values as a string, and checkbox values as {option: true}."""
    if isinstance(d, dict):
        ks = [k for k, v in d.items() if v]
        return ks[0] if ks else ""
    return d or ""


def bbox(shape):
    n = shape.get("name")
    if n == "rect":
        return shape["x"], shape["y"], shape["x"] + shape["width"], shape["y"] + shape["height"]
    if n in ("polygon", "polyline"):
        xs, ys = shape["all_points_x"], shape["all_points_y"]
        return min(xs), min(ys), max(xs), max(ys)
    if n in ("circle", "ellipse"):
        rx = shape.get("r", shape.get("rx", 0))
        ry = shape.get("r", shape.get("ry", 0))
        return shape["cx"] - rx, shape["cy"] - ry, shape["cx"] + rx, shape["cy"] + ry
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--images", required=True, help="folder holding the plate images referenced in the project")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pad", type=float, default=0.08, help="padding as a fraction of the box size")
    ap.add_argument("--keep-uncertain", action="store_true")
    a = ap.parse_args()

    proj = json.load(open(a.project, encoding="utf-8"))
    meta = proj.get("_via_img_metadata", proj)  # accept a full project or a bare annotations export
    out = Path(a.out)
    (out / "crops").mkdir(parents=True, exist_ok=True)
    rows, skipped = [], Counter()
    counter = Counter()
    for rec in meta.values():
        fa = rec.get("file_attributes", {})
        ins = (fa.get("inscription_id") or "").strip() or Path(rec["filename"]).stem
        ins_safe = re.sub(r"[^A-Za-z0-9_-]+", "-", ins)
        era = first_key(fa.get("era", ""))
        img_path = Path(a.images) / rec["filename"]
        if not img_path.exists():
            skipped["missing_image"] += len(rec.get("regions", []))
            continue
        im = Image.open(img_path).convert("L")
        for reg in rec.get("regions", []):
            ra = reg.get("region_attributes", {})
            letter = first_key(ra.get("letter", "")).strip()
            if letter in ("", "UNKNOWN", "OTHER"):
                skipped[letter or "no_label"] += 1
                continue
            unc = bool(first_key(ra.get("uncertain", {})))
            if unc and not a.keep_uncertain:
                skipped["uncertain"] += 1
                continue
            bb = bbox(reg.get("shape_attributes", {}))
            if bb is None:
                skipped["bad_shape"] += 1
                continue
            x0, y0, x1, y1 = bb
            px, py = (x1 - x0) * a.pad, (y1 - y0) * a.pad
            box = (max(0, int(x0 - px)), max(0, int(y0 - py)), min(im.width, int(x1 + px)), min(im.height, int(y1 + py)))
            counter[ins_safe] += 1
            fn = f"{ins_safe}_{counter[ins_safe]:04d}.png"
            im.crop(box).save(out / "crops" / fn)
            rows.append(dict(path=f"crops/{fn}", **{"class": letter}, era=era, source_inscription=ins,
                             degradation=first_key(ra.get("degradation", "")),
                             modifier=first_key(ra.get("modifier", "")) or "none",
                             uncertain=int(unc), plate=rec["filename"], bbox=";".join(map(str, box))))
    fields = ["path", "class", "era", "source_inscription", "degradation", "modifier", "uncertain", "plate", "bbox"]
    with open(out / "crops.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} crops to {out/'crops'}; skipped: {dict(skipped)}")
    print("per era:", dict(Counter(r['era'] for r in rows)))
    print("inscriptions:", len(set(r['source_inscription'] for r in rows)))
    cls = Counter(r['class'] for r in rows)
    print(f"classes: {len(cls)}; least frequent:", cls.most_common()[:-11:-1])


if __name__ == "__main__":
    main()
