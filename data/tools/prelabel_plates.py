"""Pre-annotate plates for VIA: proposed character boxes + suggested letters.

For each plate (with a known era in data/raw/plates_index.csv):
  1. propose size-normalised, line-ordered character boxes (detect_char_boxes_v2.detect, page mode)
  2. crop each box, invert (estampage = white on black), clean, and embed with frozen DINOv2
  3. compare with the reviewed chart templates of the plate's era and its neighbouring eras
  4. leave `letter` EMPTY and put the top-3 template matches in `note` as a hint ("hint: ka 0.71 | ga 0.65 | ...").
     Letters are deliberately NOT pre-filled: suggestions are strongly biased (e.g. 28% 'ra' on the first run)
     and pre-filled labels would invite confirmation bias in the ground truth.
The result is written into a VIA project JSON (a copy, never your main file unless you ask).
Images load automatically from ../../raw/plates/ relative to via.html.

Workflow: label only the boxes you can read (from the published reading). Boxes left without a letter
(junk, fragments, unreadable) are dropped automatically by via_to_crops.py. Fix box edges where needed.

Usage (run from data/tools with the code venv):
  python prelabel_plates.py --ids EZ3-PL14,EZ1-PL18 --out ../annotations/prelabelled_project.json
  python prelabel_plates.py --priority --out ../annotations/prelabelled_project.json
"""
import argparse
import copy
import csv
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent  # data/
sys.path.insert(0, str(ROOT.parent / "code" / "src"))
sys.path.insert(0, str(ROOT.parent / "code" / "scripts"))
from detect_char_boxes_v2 import detect as detect_v2  # noqa: E402
from make_via_project import project as EMPTY_PROJECT  # noqa: E402
from pilot_chart_cross_era import clean_glyph  # noqa: E402
from sinhala_fsl.models.frozen import build_frozen  # noqa: E402
from sinhala_fsl.utils import get_device  # noqa: E402

PRIORITY = ["EZ1-PL18", "EZ1-PL19", "EZ1-PL13", "EZ3-PL13", "EZ3-PL14", "EZ3-PL12", "EZ4-PL13",
            "EZ4-PL16", "EZ3-PL5", "EZ4-PL7", "EZ3-PL17", "EZ3-PL18", "EZ3-PL19"]
ERA_SEQ = ["E1", "E2", "E3", "E4", "E5", "E6", "E7"]
SKIP_FILES = {"EZ3_p234.jpg"}  # duplicate scan


def neighbours(eras):
    out = set()
    for e in eras:
        if e in ERA_SEQ:
            i = ERA_SEQ.index(e)
            out.update(ERA_SEQ[max(0, i - 1): i + 2])
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="")
    ap.add_argument("--priority", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "annotations" / "prelabelled_project.json"))
    ap.add_argument("--base", default=None, help="existing VIA project to add to (default: empty project)")
    ap.add_argument("--model", default="dinov2_s")
    a = ap.parse_args()

    ids = PRIORITY if a.priority else [x.strip() for x in a.ids.split(",") if x.strip()]
    plates = [r for r in csv.DictReader(open(ROOT / "raw" / "plates_index.csv", encoding="utf-8"))
              if r["inscription_id"] in ids and r["file"] not in SKIP_FILES]
    tpl_rows = list(csv.DictReader(open(ROOT / "external" / "chart_templates" / "templates_reviewed.csv", encoding="utf-8")))
    tdir = ROOT / "external" / "chart_templates"

    device = get_device()
    model = build_frozen(a.model, device)
    tpl_imgs = [clean_glyph(Image.open(tdir / r["path"])) for r in tpl_rows]
    tpl_emb = torch.nn.functional.normalize(model.embed(tpl_imgs), dim=1)

    proj = json.load(open(a.base, encoding="utf-8")) if a.base else copy.deepcopy(EMPTY_PROJECT)
    proj["_via_settings"]["core"]["default_filepath"] = "../../raw/plates/"
    total = 0
    for p in plates:
        eras = [e for e in ERA_SEQ if e in p["era"]]
        pool = [i for i, r in enumerate(tpl_rows) if r["era"] in neighbours(eras)]
        boxes, (W, H), info = detect_v2(ROOT / "raw" / "plates" / p["file"], mode="page")
        boxes = [b[:4] for b in boxes]
        im = Image.open(ROOT / "raw" / "plates" / p["file"]).convert("L")
        crops = [clean_glyph(ImageOps.invert(im.crop(tuple(b)))) for b in boxes]
        regions = []
        if crops and pool:
            emb = torch.nn.functional.normalize(model.embed(crops), dim=1)
            sim = emb @ tpl_emb[pool].T  # (boxes, pool)
            for bi, b in enumerate(boxes):
                best = {}
                for j, ti in enumerate(pool):
                    L = tpl_rows[ti]["letter"]
                    s = float(sim[bi, j])
                    best[L] = max(best.get(L, -1), s)
                top = sorted(best.items(), key=lambda kv: -kv[1])[:3]
                regions.append({
                    "shape_attributes": {"name": "rect", "x": int(b[0]), "y": int(b[1]),
                                         "width": int(b[2] - b[0]), "height": int(b[3] - b[1])},
                    "region_attributes": {"letter": "", "modifier": "none", "degradation": "2",
                                          "uncertain": {},
                                          "note": "hint: " + " | ".join(f"{L} {s:.2f}" for L, s in top)}})
        key = f"{p['file']}-1"
        proj["_via_img_metadata"][key] = {
            "filename": p["file"], "size": -1, "regions": regions,
            "file_attributes": {"inscription_id": p["inscription_id"], "era": eras[0] if eras else "UNK",
                                "source": f"EZ vol.{p['volume']} {p['inscription_id'].split('-')[1]}",
                                "date_text": p.get("notes", "")[:120]}}
        if key not in proj["_via_image_id_list"]:
            proj["_via_image_id_list"].append(key)
        total += len(regions)
        print(f"{p['file']} ({p['inscription_id']}, era {p['era']}): {len(regions)} boxes; template pool {len(pool)} glyphs from {neighbours(eras)}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(proj, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"wrote {a.out}: {len(plates)} plates, {total} pre-labelled boxes")


if __name__ == "__main__":
    main()
