"""Polite, resumable download of db.inscriptions.lk records for private research use.

Terms of use (decided by the author, 2026-12-28): the site is "All rights reserved". This copy is
for private, non-commercial research only, pending written permission from IAHS (request sent to
info@inscriptions.lk). Do not redistribute. Delete if permission is declined. Output stays in
data/raw/ (gitignored).

Behaviour: 1 request every 8-12 s (randomised; slowed after the site became slow on 2026-12-28), a single connection, resumable (skips
records/images already saved), stops on repeated errors or HTTP 429/403.

Output (data/raw/inscriptions_lk/):
  html/<id>.html             raw page (re-parse later without re-downloading)
  images/<file>.jpg          estampage image(s)
  records.jsonl              one JSON per record: id, number, site, period, script, language,
                             publication, translit_lines[], translation, footnotes, images[]
  ids.json                   record ids found from the search listing

Usage: python fetch_inscriptions_lk.py [--out ../raw/inscriptions_lk] [--limit N]
"""
import argparse
import html as H
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://db.inscriptions.lk"
UA = "Mozilla/5.0 (academic research; slow single-connection download)"


FAILS = {"timeouts": 0}


def get(url, binary=False, tries=3):
    for k in range(tries):
        try:
            safe_url = urllib.parse.quote(url, safe=":/?&=%#")  # file names may contain spaces
            req = urllib.request.Request(safe_url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 403 and binary:
                print(f"HTTP 403 on image {url}: file forbidden on server, skipping", flush=True)
                return None
            if e.code in (403, 429, 503):
                print(f"HTTP {e.code} on {url}: stopping politely. Resume later.", flush=True)
                sys.exit(2)
            if e.code == 404:
                return None
            time.sleep(10 * (k + 1))
        except Exception as e:  # network hiccup / timeout
            print(f"retry {k + 1} for {url}: {e}", flush=True)
            FAILS["timeouts"] += 1
            if FAILS["timeouts"] >= 6:
                print("Site not responding (6 failures): stopping politely. Resume later.", flush=True)
                sys.exit(3)
            time.sleep(30 * (k + 1))
    FAILS["timeouts"] = max(0, FAILS["timeouts"] - 1)
    return None


def pause():
    time.sleep(random.uniform(8.0, 12.0))


def text(fragment):
    fragment = re.sub(r"<(br|/p|/li|/div)[^>]*>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return "\n".join(l.strip() for l in H.unescape(fragment).splitlines() if l.strip())


def parse(rid, page):
    rec = {"id": rid}
    m = re.search(r"<title>\s*Inscription\s*#\s*([^<\s-]+)", page)
    rec["number"] = m.group(1) if m else None
    for key, pane in (("translit", "pane-trlit"), ("translation", "pane-trlan"), ("footnotes", "pane-notes")):
        m = re.search(r'id="%s".*?<div class="iahs-inscription-prose[^"]*"[^>]*>(.*?)</div>\s*</div>' % pane, page, re.S)
        frag = m.group(1) if m else ""
        if key == "translit":
            items = re.findall(r"<li[^>]*>(.*?)</li>", frag, re.S)
            rec["translit_lines"] = [text(i) for i in items] if items else text(frag).splitlines()
        else:
            rec[key] = text(frag)
    body = text(re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S))
    for label in ("Publication", "Site", "Period", "Language", "Script"):
        m = re.search(r"\n%s\n([^\n]+)" % label, "\n" + body.split("Information", 1)[-1])
        rec[label.lower()] = m.group(1).strip() if m else None
    rec["images"] = sorted(set(re.findall(r'(?:src|href|data-src)="(https://db\.inscriptions\.lk/public/uploads/estampage/[^"]+)"', page)))
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "raw" / "inscriptions_lk"))
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "html").mkdir(parents=True, exist_ok=True)
    (out / "images").mkdir(exist_ok=True)

    ids_path = out / "ids.json"
    if ids_path.exists():
        ids = json.load(open(ids_path))
    else:
        ids, page_no = [], 1
        while True:
            pg = get(f"{BASE}/search?per_page=100&page={page_no}")
            pause()
            found = [int(x) for x in re.findall(r"/inscription/(\d+)", pg or "")]
            new = [x for x in dict.fromkeys(found) if x not in ids]
            print(f"listing page {page_no}: {len(new)} new ids", flush=True)
            if not new:
                break
            ids += new
            page_no += 1
            if page_no > 60:
                break
        json.dump(ids, open(ids_path, "w"))
    print(f"{len(ids)} record ids", flush=True)

    done = set()
    rec_path = out / "records.jsonl"
    if rec_path.exists():
        done = {json.loads(l)["id"] for l in open(rec_path, encoding="utf-8") if l.strip()}
    # Repair pass: re-download images missing from records saved earlier
    if rec_path.exists():
        recs = [json.loads(l) for l in open(rec_path, encoding="utf-8") if l.strip()]
        changed = False
        for r in recs:
            if len(r.get("image_files", [])) < len(r.get("images", [])):
                local = []
                for url in r["images"]:
                    fn = out / "images" / url.rsplit("/", 1)[-1]
                    if not fn.exists():
                        data = get(url, binary=True)
                        pause()
                        if data:
                            fn.write_bytes(data)
                    if fn.exists():
                        local.append(fn.name)
                r["image_files"] = local
                changed = True
        if changed:
            with open(rec_path, "w", encoding="utf-8") as fo:
                for r in recs:
                    fo.write(json.dumps(r, ensure_ascii=False) + "\n")
            print("repaired missing images in earlier records", flush=True)
    todo = [i for i in ids if i not in done]
    if a.limit:
        todo = todo[: a.limit]
    t0 = time.time()
    with open(rec_path, "a", encoding="utf-8") as fo:
        for n, rid in enumerate(todo, 1):
            hp = out / "html" / f"{rid}.html"
            if hp.exists():
                page = hp.read_text(encoding="utf-8")
            else:
                page = get(f"{BASE}/inscription/{rid}")
                pause()
                if page is None:
                    print(f"{rid}: not found", flush=True)
                    continue
                hp.write_text(page, encoding="utf-8")
            rec = parse(rid, page)
            local = []
            for url in rec["images"]:
                fn = out / "images" / url.rsplit("/", 1)[-1]
                if not fn.exists():
                    data = get(url, binary=True)
                    pause()
                    if data:
                        fn.write_bytes(data)
                if fn.exists():
                    local.append(fn.name)
            rec["image_files"] = local
            fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fo.flush()
            if n % 25 == 0 or n == len(todo):
                el = time.time() - t0
                print(f"{n}/{len(todo)} records ({el / 60:.0f} min; ~{el / n * (len(todo) - n) / 60:.0f} min left)", flush=True)


if __name__ == "__main__":
    main()
