# Literature Review: Synthesis (compiled 2026-12-28)

**123 verified references** (79 from 2022–2026), **104 open-access PDFs** downloaded.
Each reference was checked against a DOI, an arXiv page or the publisher's page. Nothing comes from memory alone; items not fully checked are flagged below.

| File | Content |
|------|---------|
| `themes/A_sinhala_indic_historical.md` | Sinhala and Brahmi inscriptions, Indic and other ancient scripts, palaeography and evolution-chart sources |
| `themes/B_siamese_fewshot.md` | Siamese and metric-learning foundations, few-shot methods, applications to characters, recommended loss and evaluation protocol |
| `themes/C_backbones_data_eval.md` | ResNet/ViT/DINOv2/CLIP; binarisation, augmentation and synthetic data; leakage, statistics, datasheets |
| `themes/D_vlm_ocr.md` | VLMs and OCR-free models, VLM OCR benchmarks, multimodal in-context learning, retrieval plus re-rank hybrids, reproducibility; full VLM experiment design |
| `review_matrix.md` | Index table of all 123 references |
| `MANUAL_DOWNLOADS.md` | PDFs to fetch by hand, and items to verify before submission |
| `../thesis/references.bib` | Merged, de-duplicated BibTeX |

---

## 1. State of the art by theme

**A. Ancient Sinhala and related scripts.** Work on Sri Lankan inscriptions is real but small and fragmented.
- Ruwanmini et al. (2023) train a CNN that reaches about 95% on clean images but **drops to about 45% on real estampages**. This is your key motivating number.
- Heenkenda & Fernando (2023, 2025) classify the *era* of an inscription (five eras) and detect inscriptions with YOLO.
- BrahmiGAN (Surasinghe & Thanikasalam, 2026) reaches 96% on Early Brahmi, but only after generating more than 21k synthetic letters with a GAN. Its data is public on Zenodo.
- InscriptionOCR (Khalane 2026) provides about 200k Brahmi images, which is usable for pre-training.

All Sri Lankan work uses **closed-set supervised** classifiers on private data. None of it tests unseen characters, foundation-model features or VLMs. Outside Sri Lanka, Siamese and metric models link Chinese glyphs across script evolution (Wang 2022) and beat CNN classifiers on new Egyptian hieroglyph signs (Fuentes-Jimenez 2025).

**B. Siamese and few-shot learning.** The literature converges on one recipe: learn an embedding, then compare a query with exemplars. Re-examinations (Musgrave 2020; Chen 2019; Tian 2020) show that **embedding quality and fair evaluation matter more than the loss or the meta-learner**. Character work follows two routes: exemplar or template matching (printed or font templates: Li 2020, Liu 2022) and compositional zero-shot (radicals or strokes). Ancient-script Siamese work (oracle bone, seal script) uses small data and old backbones.

**C. Backbones and data.** DINOv2 and CLIP are the standard frozen baselines, but 2025–2026 evidence shows they **underperform on text and glyphs**. De Gregorio 2026 used rendered font glyphs as queries and beat zero-shot CLIP and DINOv2 by +0.194 P@1 on cipher manuscripts, which directly supports RQ6. The best practices are leakage-safe splits (Kapoor & Narayanan 2023), 600-episode confidence intervals, McNemar, Friedman and Nemenyi tests (Demšar 2006), Cohen's κ, and a datasheet.

**D. VLMs.**
- VLMs read *frequent* text well and *rare* glyphs poorly. Accuracy tracks how often a class appeared in training (Zhang 2024 "Why VLMs are bad at image classification"; Parashar 2024).
- OBI-Bench (ICLR 2025) shows frontier VLMs fall far short of humans on oracle-bone characters, and a small specialist beat Gemini 2.5 Pro on historical documents (CHURRO 2025).
- Multimodal in-context learning is fragile and depends on the model.
- RAR (2024), where a retriever shortlists candidates and a multimodal LLM re-ranks them, works **when the LLM already knows the classes**.
- The only Sinhala zero-shot study (Jayatilleke 2025) covers modern print with OCR engines, not VLMs.

## 2. The research gap (use this in Chapter 3)

> No published study evaluates **one-shot or zero-shot recognition of ancient Sinhala (or any Brahmi-derived) inscription characters**. More broadly, no study of any South Asian ancient script compares, under **one leakage-safe N-way K-shot protocol**:
> (a) a trained Siamese / metric-learning specialist,
> (b) frozen foundation features (DINOv2/CLIP),
> (c) closed and open VLMs, zero-shot and in-context, and
> (d) a specialist-shortlist + VLM re-rank hybrid.
> No study has tested whether RAR-style re-ranking still helps when the VLM has **no prior knowledge** of the classes. Nor has anyone tested one-shot recognition using only **palaeography-chart or font templates** as support images.

This maps directly onto RQ1–RQ6 in `PLAN.md`.

## 3. Decisions the literature supports

| Decision | Choice | Evidence |
|----------|--------|----------|
| Main loss | Contrastive on a pre-trained backbone; compare triplet (semi-hard), ArcFace and BCE (Koch) on the *same* backbone and tuning budget | Hadsell 2006, Schroff 2015, Deng 2019, Elaraby 2023, Musgrave 2020 |
| Backbones | ResNet-18/50 (Siamese); frozen DINOv2 ViT-S/B and CLIP ViT-B/L as baselines | He 2016, Oquab 2023, Radford 2021 |
| Protocol | Disjoint base and novel classes; 5- and 20-way, 1- and 5-shot; ≥600 episodes with 95% CIs; fixed episode seeds shared by all methods | Snell 2017, Chen 2019 |
| Extra settings | Font/chart-template one-shot; cross-domain (Omniglot, Brahmi datasets, then inscriptions); open-set rejection | Li 2020, Liu 2022, De Gregorio 2026 |
| Pre-training data | Omniglot, **InscriptionOCR Brahmi (about 200k)**, **BrahmiGAN (Zenodo)** | Lake 2015, Khalane 2026, Surasinghe 2026 |
| Period split | Use the Heenkenda & Fernando five-era scheme | Heenkenda 2023 |
| Preprocessing | Grayscale, then CLAHE, then Otsu vs Sauvola; keep a grayscale variant (stone carvings encode strokes as shading). Never flip horizontally | Otsu 1979, Sauvola 2000, Pizer 1987 |
| Augmentation | ±10° rotation, elastic warps, erosion and dilation, Augraphy-style degradation | Augraphy 2023 |
| VLM task | Closed-set multiple choice with stable labels and JSON output, not free transcription. Conditions: zero-shot, 1/2/4/8-shot in-context, hybrid with top-k ∈ {3, 5, 10}. Report oracle top-k recall | Zong 2025, Jiang 2024, Liu 2024 (RAR) |
| VLM models | Closed: one model each from Gemini, GPT and Claude, with pinned snapshot IDs. Open: Qwen2.5-VL-7B and InternVL. Optional: LoRA PaliGemma as a fine-tuned upper bound | Bai 2025, Semnani 2025 |
| Reproducibility | Temperature 0; 3–5 runs per closed-model condition; log model ID, date, prompt hash and cost; archive raw responses; shuffle candidate order | Chen 2023 (drift), Atil 2024 |
| Statistics | McNemar (paired), Wilcoxon, Friedman + Nemenyi with a CD diagram | Dietterich 1998, Demšar 2006 |
| Labels | Double-annotate 10–20% of crops and report Cohen's κ; publish a datasheet | Cohen 1960, Gebru 2021 |

## 4. Suggested Chapter 3 (Literature Review) outline
1. Ancient Sinhala epigraphy and script evolution (palaeography sources, era schemes)
2. Character recognition for Sinhala, Brahmi and Indic scripts (from classical methods to CNNs; the clean-vs-real gap)
3. Deep learning for other ancient scripts (Ithaca/Aeneas, oracle bone, hieroglyphs, cuneiform)
4. Metric learning and Siamese networks
5. Few-shot and zero-shot recognition (ProtoNets; template and compositional approaches)
6. Foundation vision models and self-supervised features
7. Vision-language models for OCR and historical text (benchmarks, rare-concept failure, in-context learning, retrieval + re-rank)
8. Data scarcity, degradation and evaluation practice
9. Comparison table and research gap (Section 2 above)
