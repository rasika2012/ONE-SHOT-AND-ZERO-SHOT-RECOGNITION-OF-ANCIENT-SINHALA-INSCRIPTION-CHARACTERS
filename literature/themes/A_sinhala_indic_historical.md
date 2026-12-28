# Theme A: Sinhala inscriptions, Indic historical scripts and ancient-script recognition

Compiled 2026-12-28. Every entry below was checked against a live URL, DOI or arXiv record during the search (metadata from the publisher's page, Crossref, arXiv or the PDF itself). PDFs are in `papers/A_sinhala_indic_historical/`. Where a summary relies only on the abstract, that is stated. "OA (download blocked)" means the paper is open access, but the publisher's bot protection stopped the scripted download. Fetch it in a browser.

Count: 23 papers. 17 are from 2022–2026, 3 are pre-2022 or undated scholarly works, and 3 are datasets or theses. Palaeography sources are listed at the end.

---

## A1. Sinhala inscriptions and epigraphy

### 1. Ruwanmini et al. 2023 — Sinhala inscription OCR (UoM/UCSC group)
- **Citation:** S. Ruwanmini, K. Dias, C. Niluckshini, and T. Nandasara, "Sinhala inscription character recognition model using deep learning technologies," *Int. J. Advances in ICT for Emerging Regions (ICTer)*, vol. 16, no. 1, pp. 1–11, 2023.
- **Year:** 2023 · **DOI:** 10.4038/icter.v16i1.7239 · **PDF:** Ruwanmini2023_Sinhala_Inscription_Character_Recognition_DL.pdf
- **Summary:** Builds an OCR module and a GIS site map for ancient Sinhala inscription characters from the 10th–12th c. AD, using estampage images from Anuradhapura. It compares template matching, an ANN and a CNN. The CNN works best: 95% on the test split and 90.25% on cleaned images, but only 45.12% on real (uncleaned) inscription images, against 34% for the ANN. The authors say about 100 samples per character would be needed, but collected only about 850 images in total for the commonest characters.
- **Relevance:** This is the direct predecessor and the closest baseline for the thesis. Its data-starvation finding (about 100 images per class needed, far fewer available) is the main motivation for one-shot metric learning.
- **Gap:** Closed-set classifier. The drop from 95% to 45% on real images shows poor robustness. It covers one period only, has no few-shot or zero-shot evaluation and no public dataset.

### 2. Heenkenda & Fernando 2023 — Chronological attribution of Sinhalese inscriptions
- **Citation:** H. M. S. C. R. Heenkenda and T. G. I. Fernando, "Chronological attribution of Sinhalese inscriptions using deep learning approaches," *J. Natn. Sci. Foundation Sri Lanka*, vol. 51, no. 3, pp. 437–448, 2023.
- **Year:** 2023 · **DOI:** 10.4038/jnsfsr.v51i3.11200 · **PDF:** Heenkenda2023_Chronological_Attribution_Sinhalese_Inscriptions.pdf
- **Summary:** Sorts 500 whole-inscription images (3rd c. BC to the present) into 5 palaeographic eras: Early Brahmi, Late Brahmi, Transitional Brahmi, Medieval Sinhala and Modern Sinhala. It compares a custom CNN with Inception-v3, VGG-19 and ResNet-50. Accuracies were 70.66%, 85.94%, 57.44% and 58.77%, so Inception-v3 was best.
- **Relevance:** Defines the era taxonomy the thesis can use to split character classes by period. It also shows that transfer learning from ImageNet helps on tiny Sinhala epigraphy datasets.
- **Gap:** Predicts the era, not the character. The dataset is small (500 images) and has not been released.

### 3. Surasinghe & Thanikasalam 2024 — Period prediction from Sinhala epigraphic letters
- **Citation:** P. Surasinghe and K. Thanikasalam, "A period prediction system for Sinhala epigraphical scripts using ensemble CNNs and attention modules," *ECTI Trans. Computer and Information Technology*, vol. 18, no. 4, pp. 555–567, 2024.
- **Year:** 2024 · **DOI:** 10.37936/ecti-cit.2024184.256931 · **PDF:** Surasinghe2024_Period_Prediction_Sinhala_Epigraphical_Scripts.pdf
- **Summary:** Builds a dataset of 7,012 letter images cut from estampages of Sri Lankan inscriptions. An ensemble CNN with attention modules predicts the era of single letters (93.88% average accuracy) and of whole estampages (under 30 s each). It also handles letters from the transition between two eras.
- **Relevance:** At about 7k letters, this is the largest letter-level Sinhala epigraphy image set reported. Its era labels could serve as a domain-shift split, for example training on Medieval and testing on Transitional Brahmi.
- **Gap:** Labels are eras, not character identities. Availability of the dataset is not stated in the abstract.

### 4. Heenkenda & Fernando 2025 — YOLOv5 detection of Sinhalese inscriptions
- **Citation:** H. M. S. C. R. Heenkenda and T. G. I. Fernando, "Automated detection and recognition of Sinhalese inscriptions using YOLOv5," *KDU J. Multidisciplinary Studies*, vol. 7, no. 2, pp. 116–124, 2025.
- **Year:** 2025 · **DOI:** 10.4038/kjms.v7i2.210 (CC BY 4.0, via Sri Lanka Journals Online) · **PDF:** no copy downloaded (OA, not fetched)
- **Summary:** Detects and recognises word tokens in Sinhalese inscription images with YOLOv5, trained on a curated set of 300 tokenised images. Reports about 90% average accuracy, with precision, recall and F1 (taken from the abstract).
- **Relevance:** A recent detection baseline that could serve as the localisation front end before one-shot classification.
- **Gap:** Very small data (300 images) and a closed vocabulary. It does not generalise to unseen glyphs.

### 5. Surasinghe & Thanikasalam 2026 — BrahmiGAN for Early Brahmi letters (Sri Lanka)
- **Citation:** P. Surasinghe and K. Thanikasalam, "A novel GAN-transformer framework for early Brahmi script generation and recognition," *Engineering and Applied Science Research*, vol. 53, no. 2, pp. 112–126, 2026.
- **Year:** 2026 · **DOI:** 10.64960/easr.2026.261416 · **PDF:** Surasinghe2026_BrahmiGAN_Early_Brahmi_Generation_Recognition.pdf
- **Summary:** Takes 888 real Early Brahmi letter samples from 73 Sri Lankan inscriptions and uses BrahmiGAN to generate 21,195 synthetic letters (92.15% approval from experts). An ensemble of Pyramid Vision Transformer and Swin Transformer reaches 96.06% when trained on synthetic plus real images. The synthetic dataset is public at Zenodo record 14961074.
- **Relevance:** This is the strongest current Sri Lankan baseline and a public Early Brahmi dataset the thesis could reuse. Generative augmentation is the main alternative to metric learning for the low-data problem, so it is a natural comparison.
- **Gap:** Still closed-set supervised. The GAN needs hundreds of real samples per class and cannot produce a class it has never seen. A one-shot approach fills exactly that gap.

### 6. Karunarathne 2022 — Handwritten Sinhala character recognition (MSc, UoM)
- **Citation:** M. L. Karunarathne, "Handwritten Sinhala character recognition using deep learning," M.Sc. thesis, Univ. of Moratuwa, Sri Lanka, 2022.
- **Year:** 2022 · **URL:** http://dl.lib.uom.lk/handle/123/20311 · **PDF:** no copy downloaded
- **Summary:** Proposes a deep neural network approach for the 60-character Sinhala alphabet. It notes that about 25–30 studies on handwritten Sinhala recognition have appeared since 1990 and that the problem is still largely unsolved because many characters look alike and have heavy curves. (Specific accuracy figures were not captured, since only the abstract was read.)
- **Relevance:** Earlier UoM MSc work on modern handwritten Sinhala, useful as a modern-script source domain.
- **Gap:** Modern handwriting only, closed-set.
- **Note:** A *separate* Karunarathne et al. paper on neural-network recognition of ancient Sinhala inscriptions is cited in the Sinhala NLP survey arXiv:1906.02358. It was not retrieved and its details are **UNVERIFIED**.

## A1b. Sinhala OCR (modern) and datasets

### 7. Jayatilleke & de Silva 2025 — Zero-shot OCR on Sinhala and Tamil
- **Citation:** N. Jayatilleke and N. de Silva, "Zero-shot OCR accuracy of low-resourced languages: A comparative analysis on Sinhala and Tamil," in *Proc. RANLP*, 2025. arXiv:2507.18264.
- **Year:** 2025 · **Link:** https://arxiv.org/abs/2507.18264 · **PDF:** Jayatilleke2025_Zero_Shot_OCR_Sinhala_Tamil.pdf
- **Summary:** Benchmarks six OCR engines zero-shot: Cloud Vision, Surya, Document AI, Tesseract, Subasa and EasyOCR. Surya is best for Sinhala (WER 2.61%) and Document AI best for Tamil (CER 0.78%). It also introduces a synthetic Tamil benchmark.
- **Relevance:** Shows that large pretrained OCR systems handle printed modern Sinhala. That gives a "foundation-model zero-shot" reference point, against which the thesis can show that the same systems fail on ancient glyphs.
- **Gap:** Printed, synthetic, modern text only.

### 8. Dilhara & Jayatilleke 2026 — Cross-temporal Sinhala OCR with VLMs
- **Citation:** A. Dilhara and N. Jayatilleke, "Cross-temporal Sinhala OCR: Page-level adaptation and diachronic analysis," in *Proc. 12th Moratuwa Engineering Research Conf. (MERCon)*, 2026. arXiv:2606.29378.
- **Year:** 2026 · **Link:** https://arxiv.org/abs/2606.29378 · **PDF:** Dilhara2026_Cross_Temporal_Sinhala_OCR.pdf
- **Summary:** Releases sinhala-ocr-lk-acts-1010, 1,010 real page images of Sri Lankan legislative acts (1981–89 and 2000–19). It fine-tunes three VLM-based OCR models (DeepSeek-OCR V1/V2 and LightOnOCR-2-1B) with QLoRA. LightOnOCR-2-1B reaches 1.05% CER, against 8.84% for Surya and 10.69% for Tesseract v5.
- **Relevance:** The most recent VLM fine-tuning work on Sinhala, a direct precedent for the thesis's VLM benchmark arm. Its "diachronic" angle (document age) parallels script evolution.
- **Gap:** 20th–21st century print only, nothing epigraphic.

### 9. Gunathilaka et al. 2024 — SinOCR and SinFUND datasets
- **Citation:** K. Gunathilaka, D. Hewagama, S. Pushpakumara, and T. Ambegoda, "SinOCR and SinFUND – Sinhala OCR and form understanding datasets," IEEE DataPort, 2024. doi: 10.21227/hhez-0r18.
- **Year:** 2024 · **Link:** https://ieee-dataport.org/documents/sinocr-and-sinfund · **PDF:** n/a (dataset, CC BY 4.0)
- **Summary:** 100,000 printed-text images in 200 Sinhala fonts plus 1,135 handwritten images, described as the largest public Sinhala OCR dataset.
- **Relevance:** A large *modern* Sinhala source domain for pretraining a Siamese embedding before one-shot transfer to inscriptions.
- **Gap:** Modern script only, with no historical glyph forms.

## A2. Brahmi, Tamil, Grantha and Devanagari historical recognition

### 10. Agrawal et al. 2024 — CNN OCR for Ashokan Brahmi
- **Citation:** Y. Agrawal, S. Balasubramanian, R. Meena, R. Alam, H. Malviya, and R. P, "Optical character recognition using convolutional neural networks for Ashokan Brahmi inscriptions," arXiv:2501.01981, 2024.
- **Year:** 2024 · **Link:** https://arxiv.org/abs/2501.01981 · **PDF:** Agrawal2024_OCR_CNN_Ashokan_Brahmi.pdf
- **Summary:** Uses transfer learning with LeNet, VGG-16 and MobileNet on Ashokan Brahmi characters, with augmentation plus line and character segmentation. MobileNet is best (95.94% validation accuracy).
- **Relevance:** A CNN baseline on a script closely related to Early Sinhala Brahmi.
- **Gap:** Closed-set, validation accuracy only, not peer reviewed.

### 11. Khalane et al. 2026 — InscriptionOCR (Ashokan Brahmi)
- **Citation:** J. S. Khalane, A. Ali, V. N. Prabhakar, and S. Raman, "InscriptionOCR: A dataset and method for understanding inscriptions," arXiv:2610.09439, 2026.
- **Year:** 2026 · **Link:** https://arxiv.org/abs/2610.09439 · **PDF:** Khalane2026_InscriptionOCR_Dataset_Method.pdf
- **Summary:** An end-to-end pipeline for stone-inscription photos: restoration, Brahmi OCR, transliteration to Roman script, then Prakrit-to-English NMT. It releases more than 200,000 Brahmi character images in about 600 classes, plus a Prakrit–English corpus of over 2,000 sentence pairs.
- **Relevance:** The largest public Brahmi character dataset. It is a strong candidate for *pretraining* a metric embedding or for cross-script transfer to Sri Lankan Brahmi.
- **Gap:** Indian Ashokan Brahmi, not Sinhala. Few-shot evaluation is not reported in the abstract.

### 12. Murugan & Visalakshi 2024 — DR-LIFT for 3rd-century Tamil inscriptions
- **Citation:** B. Murugan and P. Visalakshi, "Ancient Tamil inscription recognition using detect, recognize and labelling, interpreter framework of text method," *Heritage Science*, vol. 12, Art. no. 430, 2024.
- **Year:** 2024 · **DOI:** 10.1186/s40494-024-01522-9 · **PDF:** no copy downloaded (OA, download blocked)
- **Summary:** DR-LIFT detects curved and looped strokes, recognises characters with context, and labels sentences with a Neural Graph Machine, on 3rd-century Tamil(-Brahmi) inscriptions. It reports 99% recognition accuracy and a 98.8% recognition rate (from the abstract).
- **Relevance:** Tamil-Brahmi is a sister of Sri Lankan Early Brahmi. This is a peer-reviewed inscription pipeline from the region.
- **Gap:** The near-perfect accuracy on a private dataset is hard to compare. Closed-set.

### 13. Velmathi et al. 2024 — Tamil temple-inscription OCR (Brihadeeswarar)
- **Citation:** G. Velmathi, M. Shangavelan, D. Harish, and M. S. Krithikshun, "Image based character recognition, documentation system to decode inscription from temple," arXiv:2405.17449, 2024.
- **Year:** 2024 · **Link:** https://arxiv.org/abs/2405.17449 · **PDF:** Velmathi2024_Tamil_Temple_Inscription_OCR.pdf
- **Summary:** Fine-tunes Tesseract on 10th-century Tamil inscriptions from the Brihadeeswarar Temple walls, with preprocessing and box editing.
- **Relevance:** Shows the classical-OCR fine-tuning route for medieval South Asian epigraphy, a weak baseline.
- **Gap:** Student capstone project with a limited evaluation.

### 14. Yohoshiva & Challa 2024 — GHCR Grantha dataset
- **Citation:** B. Yohoshiva and N. P. Challa, "GHCR—A dataset for Grantha handwritten character recognition," *Data in Brief*, vol. 56, Art. no. 110783, 2024.
- **Year:** 2024 · **DOI:** 10.1016/j.dib.2024.110783 · **PDF:** no copy downloaded (OA on PMC as PMC11381429, download blocked)
- **Summary:** 5,852 handwritten images of 44 Grantha classes (10 numerals and 34 vowels), 133 samples per class, released as images and CSV.
- **Relevance:** Grantha influenced the Transitional Brahmi-to-Sinhala shift (see Fernando, palaeography list). It is a possible auxiliary source domain.
- **Gap:** Modern handwriting of a historical script, not inscriptions.

### 15. Jindal & Ghosh 2023 — Optimised CNN for ancient Grantha documents
- **Citation:** A. Jindal and R. Ghosh, "An optimized CNN system to recognize handwritten characters in ancient documents in Grantha script," *Int. J. Information Technology*, vol. 15, no. 4, pp. 1975–1983, 2023.
- **Year:** 2023 · **DOI:** 10.1007/s41870-023-01247-1 · **PDF:** no OA PDF
- **Summary:** An optimised CNN OCR for handwritten characters in ancient Grantha documents, reporting 99.30% character accuracy (figure from an abstract snippet; the full text was not read).
- **Relevance:** A historical Indic-script CNN baseline.
- **Gap:** Paywalled. Closed-set. Numbers come from the abstract only.

### 16. Babu et al. 2023 — Temple inscriptions in Devanagari
- **Citation:** B. S. Babu, S. Shetty, A. Agarwal, S. L. Sreerama, V. K. Bhustali, and S. Sanjana, "Temple inscriptions recognition and transliteration in Devanagari script," in *Proc. 2nd Int. Conf. ViTECoN*, 2023, pp. 1–6.
- **Year:** 2023 · **DOI:** 10.1109/ViTECoN58111.2023.10157277 · **PDF:** no OA PDF
- **Summary:** Recognises temple-inscription characters and transliterates them into Devanagari. Only the bibliographic metadata was verified. The abstract and results were not accessible, so no numbers are quoted.
- **Relevance:** Shows that inscription-to-modern-script transliteration is a common goal in Indic epigraphy.
- **Gap:** Not checked beyond the metadata. Cite with care.

## A3. Ancient-script recognition elsewhere (deep learning)

### 17. Assael et al. 2022 — Ithaca (ancient Greek inscriptions)
- **Citation:** Y. Assael, T. Sommerschield, B. Shillingford, M. Bordbar, J. Pavlopoulos, M. Chatzipanagiotou, I. Androutsopoulos, J. Prag, and N. de Freitas, "Restoring and attributing ancient texts using deep neural networks," *Nature*, vol. 603, no. 7900, pp. 280–283, 2022.
- **Year:** 2022 · **DOI:** 10.1038/s41586-022-04448-z · **PDF:** no copy downloaded (OA, PMC8907065, download blocked)
- **Summary:** A transformer trained on 178,551 PHI Greek inscription transcriptions that jointly restores text, attributes geography and dates inscriptions. It reaches 62% restoration accuracy, 71% geographic accuracy and dating within 30 years. Historians improve from 25% to 72% when they use Ithaca.
- **Relevance:** The landmark paper for AI in epigraphy and a framing citation for human-AI collaboration.
- **Gap:** Works on *transcribed text*, not glyph images. It assumes the characters have already been read.

### 18. Assael et al. 2025 — Aeneas (Latin inscriptions, multimodal)
- **Citation:** Y. Assael, T. Sommerschield, A. Cooley, B. Shillingford, J. Pavlopoulos, P. Suresh, B. Herms, J. Grayston, B. Maynard, N. Dietrich, R. Wulgaert, J. Prag, A. Mullen, and S. Mohamed, "Contextualizing ancient texts with generative neural networks," *Nature*, vol. 645, no. 8079, pp. 141–147, 2025.
- **Year:** 2025 · **DOI:** 10.1038/s41586-025-09292-5 · **PDF:** no copy downloaded (OA, PMC12408360, download blocked)
- **Summary:** A generative multimodal (text plus image) model trained on the Latin Epigraphic Dataset (more than 176k inscriptions). It retrieves parallels, restores gaps of unknown length, and attributes date and province. Historians rated its parallels a useful starting point in 90% of cases. Dating error is about 13 years and province attribution is 72% across 62 provinces (per the DeepMind and publisher summaries).
- **Relevance:** The most recent state of the art. Its retrieval-by-embedding of "parallels" is conceptually close to metric-learning retrieval of glyph templates.
- **Gap:** Latin with large data. It relies on transcriptions and does not recognise individual glyphs.

### 19. Wang et al. 2022 — Few-shot Siamese recognition across Chinese script evolution
- **Citation:** M. Wang, Y. Cai, L. Gao, R. Feng, Q. Jiao, X. Ma, and Y. Jia, "Study on the evolution of Chinese characters based on few-shot learning: From oracle bone inscriptions to regular script," *PLOS ONE*, vol. 17, no. 8, Art. no. e0272974, 2022.
- **Year:** 2022 · **DOI:** 10.1371/journal.pone.0272974 · **PDF:** Wang2022_Chinese_Character_Evolution_Few_Shot_Siamese.pdf
- **Summary:** Builds a dataset across oracle bone, bronze, seal, clerical and regular scripts and uses few-shot Siamese networks to match characters across evolutionary stages. VGG16 with a Siamese network is best (F1 83.3%, accuracy 82.67%).
- **Relevance:** **The closest methodological analogue to the thesis.** It uses Siamese metric learning to link glyph forms across script evolution, which is exactly the "one-shot from evolution-chart templates" idea, applied to Chinese.
- **Gap:** Chinese only, with a VGG16 backbone and no foundation-model (DINOv2/CLIP) or VLM comparison.

### 20. Li et al. 2024 — Survey of oracle character recognition
- **Citation:** J. Li, X. Chi, Q. Wang, D. Wang, K. Huang, Y. Liu, and C.-L. Liu, "A comprehensive survey of oracle character recognition: Challenges, benchmarks, and beyond," arXiv:2411.11354, 2024.
- **Year:** 2024 · **Link:** https://arxiv.org/abs/2411.11354 · **PDF:** Li2024_Survey_Oracle_Character_Recognition.pdf
- **Summary:** Reviews the challenges of oracle-bone recognition (long-tail classes, degraded rubbings, variant forms), benchmark datasets, methods (including few-shot, cross-domain and generative approaches) and related tasks.
- **Relevance:** The oracle-bone community is the most mature on few-shot ancient-glyph recognition. Use it for related-work structure and benchmark design.
- **Gap:** Chinese-specific.

### 21. Williams et al. 2023 — DeepScribe (Elamite cuneiform)
- **Citation:** E. C. Williams, G. Su, S. R. Schloen, M. C. Prosser, S. Paulus, and S. Krishnan, "DeepScribe: Localization and classification of Elamite cuneiform signs via deep learning," arXiv:2306.01268, 2023 (accepted to *ACM J. Computing and Cultural Heritage*).
- **Year:** 2023 · **Link:** https://arxiv.org/abs/2306.01268 · **PDF:** Williams2023_DeepScribe_Elamite_Cuneiform.pdf
- **Summary:** Uses about 5,000 Persepolis tablet images with 100k sign boxes. RetinaNet detection reaches mAP 0.78 and ResNet sign classification reaches top-5 accuracy 0.89. The end-to-end top-5 accuracy is 0.80. Signs are also grouped into morphological clusters.
- **Relevance:** A detect-then-classify template for an inscription pipeline. The morphological clustering is analogous to embedding-space analysis.
- **Gap:** Data-rich. Not a few-shot setting.

### 22. Fuentes-Jimenez et al. 2025 — Metric learning for Egyptian hieroglyphs (OCR-PT-CT)
- **Citation:** D. Fuentes-Jimenez, D. Pizarro, Á. Hernández, A. Bartoli, C. G. Méndez, L. de Diego-Otón, S. Palazuelos-Cagigas, and C. G. Zamacona, "The OCR-PT-CT project: Semi-automatic recognition of ancient Egyptian hieroglyphs based on metric learning," arXiv:2512.24197, 2025.
- **Year:** 2025 · **Link:** https://arxiv.org/abs/2512.24197 · **PDF:** FuentesJimenez2025_OCR_PT_CT_Hieroglyphs_Metric_Learning.pdf
- **Summary:** Recognises hieroglyphs in Coffin Texts and Pyramid Texts and maps them to Gardiner codes. A MobileNet classifier on 140 classes reaches 93.87% but struggles with rare classes. Deep metric learning reaches 97.70% and handles new or data-poor signs, so it was adopted as the default classifier.
- **Relevance:** **Direct evidence that metric learning beats a softmax CNN on long-tail ancient glyphs and extends to new signs.** This is the thesis hypothesis, shown for another script.
- **Gap:** Egyptian. Preprint. No comparison with foundation models.

### 23. Diao et al. 2025 — Review of ancient-script image recognition
- **Citation:** X. Diao, R. Bo, Y. Xiao, L. Shi, Z. Zhou, H. Xu, C. Li, X. Tang, M. Poesio, C. M. John, and D. Shi, "Ancient script image recognition and processing: A review," arXiv:2506.19208, 2025.
- **Year:** 2025 · **Link:** https://arxiv.org/abs/2506.19208 · **PDF:** Diao2025_Ancient_Script_Image_Recognition_Review.pdf
- **Summary:** A cross-script survey covering Egyptian hieroglyphs, oracle bone and Greek. It organises methods by script, then reviews shared challenges (imbalance, degradation) and solutions, including few-shot and noise-robust learning.
- **Relevance:** The best umbrella citation for positioning Sinhala epigraphy within ancient-script recognition.
- **Gap:** Sinhala and South Asian scripts appear to be under-represented (check the full text).

---

## Synthesis and gap

Sri Lankan work on inscriptions is real but small and fragmented. Ruwanmini et al. (2023) recognise characters from one period with a CNN that drops to about 45% on real estampages. Heenkenda & Fernando (2023, 2025) and Surasinghe & Thanikasalam (2024) predict *eras* or detect words. Surasinghe & Thanikasalam (2026) reach 96% on Early Brahmi only after generating more than 21k synthetic letters with a GAN. Every one of these is a closed-set supervised classifier trained on a few hundred to a few thousand private images. None tests recognition of characters or variant forms absent from training, and none evaluates foundation features (DINOv2/CLIP) or VLMs on Sinhala epigraphy. Modern Sinhala OCR has moved quickly to large pretrained OCR and VLM models (Jayatilleke 2025; Dilhara 2026), but only on printed 20th-century text. Outside Sri Lanka, the closest evidence comes from Chinese and Egyptian work: Siamese and metric-learning models link glyphs across script evolution (Wang 2022) and handle long-tail or new signs better than softmax CNNs (Fuentes-Jimenez 2025). Large Brahmi sets now exist for pretraining (Khalane 2026, about 200k images; BrahmiGAN on Zenodo). **The gap is a systematic one-shot/zero-shot benchmark for ancient Sinhala characters across eras.** It would compare Siamese metric learning, CNN baselines, frozen DINOv2/CLIP embeddings and VLMs, including the setting where the only "support" image is a glyph from a published palaeography chart.

## Evolution-chart and palaeography sources found (for "one-shot from chart templates")
1. **P. E. E. Fernando**, "Palaeographical development of the Brahmi script in Ceylon from 3rd century B.C. to 7th century A.D.," *University of Ceylon Review*, pp. ~282–301 (year **not verified**; the PDF does not show it on the pages read). PDF: FernandoPEE_Palaeographical_Development_Brahmi_Ceylon.pdf (Univ. of Peradeniya repository: https://ir.lib.pdn.ac.lk/bitstreams/dd7c6d5d-3c0d-42f2-a92b-ee6e98a1a0a2/download). It traces letter forms, Asokan and South Indian comparisons, and Pallava-Grantha influence during the transition to Sinhala, and refers to a chart by C. W. Nicholas.
2. **S. Paranavitana**, *Inscriptions of Ceylon, Vol. I: Containing cave inscriptions from 3rd century B.C. to 1st century A.C. and other inscriptions in the early Brāhmī script*, Colombo: Dept. of Archaeology, 1970. It has cxxix + 136 pp. and 130 pp. of plates (CiNii NCID BA34806507, https://ci.nii.ac.jp/ncid/BA34806507). No OA scan found. That the plates or introduction contain a script chart is likely but **not verified**.
3. **Epigraphia Zeylanica, Vol. 4** (1934–41), ed. S. Paranavitana, Zenodo doi:10.5281/zenodo.1340674 (150 MB PDF; the scripted download got HTTP 403, so get it in a browser). A search snippet says the plates include a table of Sinhalese script from the 4th to 9th centuries (**not verified** in the PDF).
4. **Epigraphia Zeylanica, Vol. 1** (1904–12), ed. D. M. de Z. Wickremasinghe, Zenodo doi:10.5281/zenodo.1327580. Also on Noolaham: https://www.noolaham.org/wiki/index.php/Epigraphia_Zeylanica_1
5. **Epigraphia Zeylanica, Vol. 3** (1928–33), eds. D. M. de Z. Wickremasinghe and H. W. Codrington, Zenodo doi:10.5281/zenodo.1552827.
6. Public glyph data usable as templates or source domains: BrahmiGAN synthetic Early Brahmi letters (Zenodo record 14961074, from paper 5) and the InscriptionOCR Brahmi dataset (paper 11).

## Unverified or excluded
- Karunarathne et al., neural-network recognition of ancient Sinhala inscriptions (cited in arXiv:1906.02358): not retrieved, **UNVERIFIED**.
- Ruwanmini et al. 2016, inscription OCR+GIS architecture (mentioned in search results): not retrieved, so excluded.
- A Kannada stone-inscription deep-learning paper and an IEEE Access 2023 Tamil "Lion optimisation" paper came up in searches but their metadata was not confirmed, so both were excluded.
- No Sinhala palm-leaf (ola) character recognition dataset or paper was found. This is a gap.
