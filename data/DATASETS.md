# Candidate datasets (surveyed 2026-12-28)

**Key finding:** there is **no public dataset of ancient Sinhala inscription characters** on Hugging Face (or anywhere else we found). The core dataset must be built (`PLAN.md` §4.1), and that is one of the thesis contributions. The datasets below are for **pre-training, transfer, segmentation and comparison**.

## Hugging Face
| Dataset | What it is | License | Use in thesis |
|---|---|---|---|
| `keyfinder08/EpiSAM_Inscriptions_Dataset` | Indic **stone inscriptions**: images, binarised images, **character masks**, line masks (EpiSAM, ICDAR 2025, Sharma et al.) | CC BY-SA 4.0, **gated** (request access) | Character segmentation (crop extraction); pre-training on stone-inscription texture ⭐ |
| `GATE-engine/omniglot`, `dpdl-benchmark/omniglot` | Omniglot, 50 alphabets, 1,623 characters | (check card; original is MIT) | Standard few-shot pre-training and sanity check (RQ3) ⭐ |
| `sarmisarmitha/sinhala-handwritten-ocr-623` | Modern Sinhala handwriting (n<1K) | not stated, so check | Modern-Sinhala source domain (RQ3); check licence first |
| `pathnirvana/sinhala-pali-ocr` (+ `-lines`) | Sinhala/Pali old prints, 1870s–2000s, page + transcription | CC BY 4.0 | Older printed Sinhala glyph forms; VLM test material |
| `avishadilhara/sinhala-ocr-lk-acts-1010` | 1,010 scanned Sinhala legal acts (1980s–2010s) | CC BY 4.0 | Likely the data of Dilhara & Jayatilleke 2026 (in references) |
| `Suchinthana/Sinhala_OCR_Dataset_Synthetic`, `Ransaka/sinhala_synthetic_ocr*` | Synthetic rendered Sinhala text | MIT / check | Font-rendering pipeline reference (RQ6 font templates) |
| `sarvamai/indic-ocr-bench`, `darknight054/indic-mozhi-ocr` | Indic OCR benchmarks | check | Background / VLM comparison only |

Not relevant despite the name: `Nacryos/ancient-scripts-datasets` (linguistic text, not images).

## Elsewhere (from the literature review)
| Dataset | Source | Use |
|---|---|---|
| **BrahmiGAN** Early Brahmi letters (888 real from 73 Sri Lankan inscriptions + 21,195 synthetic) | Zenodo record 14961074 (Surasinghe & Thanikasalam 2026) | **Closest to our domain.** Pre-training, possibly the Early Brahmi era classes ⭐ |
| **InscriptionOCR** Brahmi (~200k images) | Khalane et al. 2026 (check hosting) | Large Brahmi pre-training ⭐ |
| GHCR Grantha dataset | Data in Brief 2024 (PMC11381429) | Related Indic script |
| *Epigraphia Zeylanica* Vols 1–4 (scanned volumes; **downloaded from Noolaham**, `data/raw/sources/`; 136 plates in `data/raw/plates/`) | Noolaham (Zenodo 1327580, 1552827, 1340674 block automated access) | **Raw source plates for building our dataset**, and possible script charts (RQ6) ⭐ |

## Next actions
- [ ] Request access to EpiSAM on Hugging Face (needs an HF account)
- [ ] Download BrahmiGAN from Zenodo and inspect classes and licence
- [ ] Find where InscriptionOCR is hosted (paper / GitHub)
- [ ] Download EZ Vol. 4 in a browser and check the plates for a script table
- [ ] Check the licence of `sinhala-handwritten-ocr-623`

## db.inscriptions.lk (Sri Lanka Inscriptions, IAHS): **best E1–E2 source, permission pending**
- 1,534 inscriptions (Early Brahmi 3rd c. BC–1st c. AD; Late Brahmi 1st–3rd c. AD) from *Inscriptions of Ceylon* Vols I, II.1, II.2 and *Epigraphical Notes*. Each record has an **estampage image + line-by-line transliteration**, period, script, language and site.
- "All rights reserved"; published with the Department of Archaeology's permission. **Do not bulk-download until IAHS grants permission.** Draft request: `supervisor_pack/Email_to_IAHS_inscriptions_lk.txt` (info@inscriptions.lk).
- Prototype (1 record, No. 24): `data/tools/translit.py` splits transliterations into aksharas (e.g. line 1 = 12 aksharas: na ka ma ha ra ji ca la ḍa ha ga ma); box detection gets the line spacing right on these tighter, lighter estampages but needs its stroke threshold tuned before transliteration-to-box alignment.
- **2026-12-28: full private download started at the author's request** (`data/tools/fetch_inscriptions_lk.py`, 1 request every 3–5 s, resumable) into `data/raw/inscriptions_lk/` (gitignored). **Conditions:** research use only, no redistribution, delete if IAHS declines. Permission email sent by the author on 2026-12-28 (to info@inscriptions.lk).
- 2026-12-28 21:50: download PAUSED at 137/1534 records (108 images). Site began timing out (also homepage); one image returns 403. Downloader patched: skip forbidden images, stop after repeated timeouts, pace 8–12 s. Resume later / after IAHS reply.
