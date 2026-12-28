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

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("review_csv")
    ap.add_argument("--out", default=str(ROOT / "processed" / "crops_db.csv"))
    a = ap.parse_args()
    cand = {r["id"]: r for r in csv.DictReader(open(ROOT / "processed" / "db_candidates" / "candidates.csv", encoding="utf-8"))}
    dec = {r["id"]: r["status"] for r in csv.DictReader(open(a.review_csv, encoding="utf-8"))}
    st = Counter(dec.values())
    rows = []
    for cid, s in dec.items():
        if s != "ok" or cid not in cand:
            continue
        c = cand[cid]
        rows.append(dict(path="db_candidates/" + c["path"], **{"class": c["class"]}, era=c["era"],
                         source_inscription=c["source_inscription"], degradation="", modifier=c["modifier"],
                         uncertain=0, plate=c["image"], bbox=c["bbox"], text=c["text"], restored=c["restored"]))
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "class", "era", "source_inscription", "degradation", "modifier",
                                          "uncertain", "plate", "bbox", "text", "restored"])
        w.writeheader()
        w.writerows(rows)
    reviewed = st.get("ok", 0) + st.get("bad", 0)
    print(f"decisions: {dict(st)}; alignment precision on reviewed = {st.get('ok', 0) / reviewed:.1%}" if reviewed else "no decisions")
    print(f"wrote {len(rows)} accepted crops -> {a.out}; classes: {len(Counter(r['class'] for r in rows))}")


if __name__ == "__main__":
    main()
