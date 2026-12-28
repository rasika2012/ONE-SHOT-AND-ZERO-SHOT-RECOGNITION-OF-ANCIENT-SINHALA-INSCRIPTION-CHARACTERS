# Annotation Guide: Ancient Sinhala Character Dataset (v1)

Goal: about 1,500+ labelled character crops from at least 20 inscriptions covering eras E1–E5, by **8 Feb 2027**.
Class list and eras: `data/ERA_AND_CLASSES.md`. Tool: VGG Image Annotator (VIA 2), which runs offline in the browser.

## 1. Set-up (once)
1. Put plate images (scans or PDF page exports, **≥ 300 dpi**, PNG/JPG) in `data/raw/plates/`.
   Name them `<inscriptionID>.png`, e.g. `EZ4-12.png`; use `EZ4-12_a.png`, `EZ4-12_b.png` for multi-part plates.
2. Open `data/tools/via/via.html` in Chrome or Firefox.
3. **Project → Load** → `data/annotations/sinhala_via_project.json` (the attributes are pre-configured).
4. **Add Files** → choose your plate images.
5. **Save often:** **Project → Save** overwrites `data/annotations/sinhala_via_project.json`. Keep a dated copy each week (`..._2027-01-18.json`). The browser does not autosave to disk.

## 2. Inscription IDs and file attributes (once per image)
Fill in the **file attributes** (click the image name, then the attribute panel):

| Field | Rule | Example |
|---|---|---|
| `inscription_id` | Source abbreviation + volume + number. **The same inscription gets the same ID across all its plate images** (it is the leakage-control group) | `EZ4-12`, `EZ1-07`, `IC1-345` |
| `era` | Assign from the published date using the era table (E1–E7). Use `UNK` only if no date is given | `E3` |
| `source` | Volume / page / plate | `EZ vol.4, pl. 12` |
| `date_text` | Date as published | `Mahasena, 276–303 AD` |

Era boundaries: E1 3rd–1st c. BC · E2 1st–3rd c. AD · E3 4th–5th c. AD · E4 6th–7th c. AD · E5 8th–10th c. AD · E6 12th c. · E7 15th c.

## 3. Drawing boxes
- Use the **rectangle** tool. Draw a **tight box around one character**, including all its strokes. VIA pads it automatically on export (8%).
- **One box per character.** Do not box groups of characters.
- If a character carries a **vowel sign or diacritic** (e.g. *kā*, *ki*, *ku*), box the whole syllable, set `letter` to the **base character** (*ka*), and set `modifier` (ā, i, u, …). Main experiments use `modifier = none`; the rest may be added later.
- **Conjuncts / ligatures** (two consonants fused): `letter` = first consonant, `modifier` = `conjunct`.
- Skip characters that are cut off by the plate edge or more than half missing.

## 4. Labels (region attributes)
| Field | Values | Rule |
|---|---|---|
| `letter` | 41 letters (`a … ḷa`), `OTHER`, `UNKNOWN` | Use the published **transliteration/reading** of the inscription as ground truth wherever it exists (EZ and IoC give readings). `UNKNOWN` = unreadable (excluded). `OTHER` = a character not in the list |
| `modifier` | none, ā, i, ī, u, ū, e, o, anusvara, conjunct, other | See §3 |
| `degradation` | 1 clear · 2 worn but legible · 3 heavily damaged but identifiable | Judge from the image itself, not from how readable the published reading is |
| `uncertain` | tick or blank | Tick if the published reading is ambiguous or you could not match the glyph to it. Excluded by default |
| `note` | free text | E.g. "reading follows EZ note 3" |

**Tip:** keep the chart (`data/external/chart_templates/contact_sheet.png` and Nandasara Fig. 10) open beside VIA as a visual reference for each era.

## 5. Quality control
- **Second annotator:** for 10–20% of inscriptions (at least 3, spread across eras), a second person labels the **same images** in a separate copy of the project (`sinhala_via_project_annotatorB.json`) **without seeing the first labels**. Then run:
  `python data/tools/via_agreement.py data/annotations/sinhala_via_project.json data/annotations/sinhala_via_project_annotatorB.json`
  Report Cohen's κ in Ch. 4. Target κ ≥ 0.8. Resolve disagreements and record the decisions in `notes/log.md`.
- **Weekly:** export and check the counts (next section). Aim for at least 5 crops per class per era where possible. Rare classes are expected; the few-shot setting handles them.

## 6. Export to the dataset
```bash
cd data/tools
python via_to_crops.py --project ../annotations/sinhala_via_project.json \
    --images ../raw/plates --out ../processed
```
This produces `data/processed/crops/*.png` and `data/processed/crops.csv` (path, class, era, source_inscription, degradation, modifier, uncertain, plate, bbox), which load directly into the code (`code/README.md`, "Plugging in the Sinhala data"). It also prints counts per era, inscription and class.

## 7. Time budget
About 6–10 s per box, so roughly 3–4 hours of pure labelling for 1,500 boxes. Finding, scanning and matching each plate to its published reading takes longer. **Plan 2–3 sessions per week through January.**

## 8. Licensing reminder
Plates from *Epigraphia Zeylanica* / *Inscriptions of Ceylon* stay in `data/raw/` (gitignored). Do not publish crops until licensing is confirmed (see `literature/MANUAL_DOWNLOADS.md` and the decisions for the supervisor).

*Tooling tested 2026-12-28: the project JSON loads in VIA 2.0.12 in the browser (all attributes and 43 letter options present). Conversion, agreement (κ) and loading into `sinhala_fsl` work end-to-end on synthetic plates.*

## 9. Faster option: the pre-labelled project (recommended)
`data/annotations/prelabelled_project.json` already contains the **11 priority inscriptions (16 plate images)** with **about 3,300 proposed character boxes** (`data/tools/prelabel_plates.py`). The plates load automatically, so there is no need to "Add Files".
1. VIA → **Project → Load** → `prelabelled_project.json`.
2. The plate details (inscription ID, era) are pre-filled. Check them.
3. Each box is a **proposal**. Many are good single characters; some cover 2–3 characters, are fragments, or are junk on worn stone.
   - **Readable single character:** choose the `letter` (from the published reading). Adjust the box edges if needed.
   - **Box covers several characters:** shrink it to one character and draw boxes for the others.
   - **Junk / fragment / unreadable:** **just leave the letter empty.** Unlabelled boxes are dropped automatically on export, so there is no need to delete them.
4. `note` shows `hint: ra 0.82 | i 0.80 | da 0.78`, the closest chart glyphs. **Treat it only as a hint:** it is often wrong (it is biased towards simple shapes such as ra and da). Your label must come from the published reading.
5. Save as usual (**Project → Save**, then move the file back to `data/annotations/`; keep the name `prelabelled_project.json` or your own).

Report this in Ch. 4 as *"model-assisted box proposals with full human labelling and verification; letter suggestions shown as hints only"*.

## 10. Fastest option: review reading-aligned characters (db.inscriptions.lk, E1–E2)
For database records the label comes from the **published reading**: `align_readings.py` detects boxes and aligns them, line by line, with the aksharas of the transliteration. You only confirm each one.
1. Double-click `data/processed/db_candidates/review.html`. Each crop shows the letter the reading assigns to it.
2. **✓** if the crop shows that character (one character, reasonably boxed). **✗** if it is the wrong glyph (misaligned), several glyphs, a fragment, or unreadable. Use "✓ rest of line" when a whole line is right. `*` = letter restored by the editor: be strict.
3. **Download CSV** (or Show CSV and paste it to me), then: `python data/tools/accept_db_review.py ~/Downloads/db_review.csv`, which writes `data/processed/crops_db.csv` (accepted crops only) and prints the alignment precision, worth reporting in Ch. 4.
**Context panel (right):** hover over a crop to see it zoomed (with neighbours) and on the full estampage. Click a crop image to pin it.
**Fixing a box:** if the label is right but the box is off, **click-drag on the zoom view** to draw the correct box. It is saved, the thumbnail updates, the crop is marked ✓, and `accept_db_review.py` re-cuts it from the full-resolution original. "Reset box" undoes it.
Boxes and alignment are automatic and imperfect: expect many ✗ on faint estampages. That is fine; only ✓ crops enter the dataset.
