"""Turn reviewed reading-aligned candidates into dataset rows.

Usage: python accept_db_review.py <db_review.csv> [--out ../processed/crops_db.csv]
Keeps only candidates marked 'ok'. Output columns match via_to_crops.py
(path,class,era,source_inscription,degradation,modifier,uncertain,plate,bbox) plus `text`
and `restored`, with paths relative to data/processed/. Also prints the acceptance rate,
which is worth reporting in Ch. 4 as the precision of the automatic alignment.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("review_csv")
    ap.add_argument("--out", default=str(ROOT / "processed" / "crops_db.csv"))
    a = ap.parse_args()
    cand = {r["id"]: r for r in csv.DictReader(open(ROOT / "processed" / "db_candidates" / "candidates.csv", encoding="utf-8"))}
    dec, adj = {}, {}
    for r in csv.DictReader(open(a.review_csv, encoding="utf-8")):
        dec[r["id"]] = r["status"]
        if r.get("adj_w"):
            adj[r["id"]] = [float(r[k]) for k in ("adj_x", "adj_y", "adj_w", "adj_h")]
    adj_dir = ROOT / "processed" / "db_candidates" / "crops_adjusted"
    adj_dir.mkdir(exist_ok=True)
    st = Counter(dec.values())
    rows = []
    for cid, s in dec.items():
        if s != "ok" or cid not in cand:
            continue
        c = cand[cid]
        path, bbox = "db_candidates/" + c["path"], c["bbox"]
        if cid in adj:  # re-cut the manually adjusted box from the ORIGINAL full-resolution image
            im = Image.open(ROOT / "raw" / "inscriptions_lk" / "images" / c["image"]).convert("L")
            x, y, w, h = adj[cid]
            box = (int(x * im.width), int(y * im.height), int((x + w) * im.width), int((y + h) * im.height))
            im.crop(box).save(adj_dir / f"{cid}.png")
            path, bbox = f"db_candidates/crops_adjusted/{cid}.png", ";".join(map(str, box))
        rows.append(dict(path=path, **{"class": c["class"]}, era=c["era"],
                         source_inscription=c["source_inscription"], degradation="", modifier=c["modifier"],
                         uncertain=0, plate=c["image"], bbox=bbox, text=c["text"], restored=c["restored"],
                         adjusted=int(cid in adj)))
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "class", "era", "source_inscription", "degradation", "modifier",
                                          "uncertain", "plate", "bbox", "text", "restored", "adjusted"])
        w.writeheader()
        w.writerows(rows)
    reviewed = st.get("ok", 0) + st.get("bad", 0)
    print(f"decisions: {dict(st)}; alignment precision on reviewed = {st.get('ok', 0) / reviewed:.1%}" if reviewed else "no decisions")
    print(f"boxes adjusted by hand: {sum(r['adjusted'] for r in rows)}")
    print(f"wrote {len(rows)} accepted crops -> {a.out}; classes: {len(Counter(r['class'] for r in rows))}")


if __name__ == "__main__":
    main()
