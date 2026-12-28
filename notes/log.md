# Research Log

## 2026-12-28
- Restarted research after ~1 year gap. Reviewed 2025 proposal; wrote PLAN.md (critique + updated RQs, methodology, timeline). Set up workspace folders and CLAUDE.md.
- Next: confirm deadline with faculty, meet supervisor, inventory existing 2025 materials.

## 2026-12-28 (cont.)
- Reframed toward one-/zero-shot: added RQ5 (VLM zero/few-shot + SNN→VLM hybrid) and RQ6 (one-shot from evolution-chart/font templates); experiments E7–E8.
- Literature review first pass: 4 themes, 123 verified refs, 104 OA PDFs. Synthesis in literature/README.md; to-fetch/verify list in literature/MANUAL_DOWNLOADS.md.
- New useful datasets found: InscriptionOCR Brahmi (~200k), BrahmiGAN (Zenodo). Era scheme: Heenkenda & Fernando 2023 (5 eras).

## 2026-12-28 (cont.) — Thesis Ch 1–3 first drafts
- thesis/main.tex skeleton (generic report class; swap for UoM template). Ch1 Introduction (~3.2k words), Ch2 Background (~6.4k prose + 38 equations), Ch3 Literature Review (~7.8k prose, 19-row comparison table, gaps→RQ1–RQ6).
- All cite keys validated against references.bib (131 entries); table numbers cross-checked against theme notes; removed duplicate roman2026script; added Gonzalez&Woods, ITU-R BT.601, ImageNet (Deng 2009, Russakovsky 2015), Fawcett 2006.
- Remaining \todo: Ch1 ×1 (source for epigraphist scarcity); Ch2 ×4 (script history dating, media, Brahmi-abugida citation, EZ vol.4 / IoC vol.I script tables). Not yet compiled (no LaTeX locally → Overleaf).

## 2026-12-28 (cont.) — Switched to UoM thesis template
- Extracted UoM_Thesis_Template.zip → thesis/_template_original/; thesis/main.tex now uses uomthesis.cls (UoMdraft, IEEEdoi), with title/degree/supervisor/keywords, provisional abstract, acknowledgement. Old generic main kept as thesis/_generic_main_backup.tex.
- Narrowed Ch3 longtable to fit 14.5 cm text width. Installed tectonic (brew) for local builds.

## 2026-12-28 (cont.) — Deadlines received
- Intent to Graduate 31 Jan 2027; Initial thesis 30 Apr; Final 30 Jun; supplication end Jul. Timeline in PLAN §6 rewritten to 17 weeks with scope guard.

## 2026-12-28 (cont.) — Code pipeline
- code/ sinhala_fsl package; 28 tests pass. Omniglot 5w1s 100 ep: NCC 48.89±1.95, ResNet-18 79.49±1.98, DINOv2-S 79.97±1.97 (experiments/E1_baselines_omniglot).
- Supervisor pack prepared (supervisor_pack/, gitignored).

## 2026-12-28 (cont.) — Annotation tooling + E8 pilot
- VIA 2.0.12 + pre-configured project (data/annotations/sinhala_via_project.json), via_to_crops.py, via_agreement.py, ANNOTATION_GUIDE.md; tested end-to-end (synthetic) and project loads in browser.
- E8 pilot (chart-only cross-era one-shot, all-way ~26-36 letters, chance ~3-4%): adjacent eras 33-54% top-1 (e.g. E2->E1 46-54%, E4->E5 33-47%); distant eras and modern font->ancient near chance (3-16%). Frozen features do not bridge script evolution -> era-matched templates + learned invariance needed. Results: experiments/E8_pilot_chart_cross_era/.

## 2026-12-28 (cont.) — Plates
- EZ Vols 1-4 from Noolaham; 136 plates extracted (data/raw/plates), captions read -> plates_index.csv (121 inscription IDs). 12 chart-source inscriptions found (incl. Periyankulama E1 on EZ1-PL13b). Labelling order in data/LABELLING_PLAN.md.

## 2026-12-28 (cont.) — db.inscriptions.lk
- Author chose to download all 1,534 records now (private, polite, research-only; delete if IAHS declines); permission email being sent. Size-normalised detector v2 + akshara splitter committed.
- Permission email to IAHS (info@inscriptions.lk) SENT by the author 2026-12-28. Awaiting reply.
