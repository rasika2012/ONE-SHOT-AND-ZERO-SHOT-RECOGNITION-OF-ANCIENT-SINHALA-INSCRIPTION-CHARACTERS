# Theme D: OCR-free document models, VLM OCR evaluation, multimodal in-context learning, hybrid retrieval + VLM pipelines, closed-API reproducibility

Compiled 2026-12-28. Every entry was checked against its arXiv abstract page (title, authors, date pulled from page metadata). Venues are given only where the arXiv page states them (in comments); otherwise the arXiv preprint is cited. PDFs are in `papers/D_vlm_ocr/`. BibTeX: `themes/D_vlm_ocr.bib` (keys in brackets).

Excluded after checking: *"Visible Yet Unreadable: A Systematic Blind Spot of VLMs Across Writing Systems"* (arXiv:2509.06996). arXiv administrators withdrew it for a policy violation, so do not cite it.

---

## D1. OCR-free and end-to-end document / vision-language models

### [li2021trocr] TrOCR
**IEEE:** M. Li *et al.*, "TrOCR: Transformer-based optical character recognition with pre-trained models," arXiv:2109.10282, 2021.
**Link:** https://arxiv.org/abs/2109.10282 | **PDF:** Li2021_TrOCR.pdf
**Summary:** TrOCR is an encoder-decoder OCR model with no CNN. It pairs a pre-trained ViT/BEiT image encoder with a pre-trained RoBERTa-style text decoder. It is pre-trained on large synthetic printed and handwritten text-line data and fine-tuned on benchmarks such as IAM and SROIE. At the time it beat CNN+RNN+CTC pipelines.
**Relevance:** This is the standard "pre-trained transformer recogniser" baseline. You could fine-tune it on isolated ancient Sinhala glyphs, but it needs a tokenizer that covers Sinhala.
**Limitation:** It works on text lines with a Latin-centric vocabulary, needs a lot of supervised data, and does no one-shot or open-set recognition.

### [kim2022donut] Donut
**IEEE:** G. Kim *et al.*, "OCR-free document understanding transformer," in *Proc. ECCV*, 2022, arXiv:2111.15664.
**Link:** https://arxiv.org/abs/2111.15664 | **PDF:** Kim2021_Donut_OCR_free_Document_Understanding.pdf
**Summary:** Donut maps document images straight to structured text with a Swin encoder and a BART decoder. There is no external OCR stage. It is pre-trained on synthetic documents (SynthDoG, which supports several languages) and does well on classification, information extraction and DocVQA.
**Relevance:** It is the founding OCR-free paradigm, and its synthetic-data generator is a model for rendering synthetic Sinhala glyph data.
**Limitation:** It is built for page-level documents, not single degraded glyphs, and needs fine-tuning for each task.

### [lee2023pix2struct] Pix2Struct
**IEEE:** K. Lee *et al.*, "Pix2Struct: Screenshot parsing as pretraining for visual language understanding," in *Proc. ICML*, 2023, arXiv:2210.03347.
**Link:** https://arxiv.org/abs/2210.03347 | **PDF:** Lee2022_Pix2Struct.pdf
**Summary:** Pix2Struct is pre-trained by parsing masked web-page screenshots into simplified HTML. It uses variable-resolution input, and one checkpoint transfers to documents, UIs, charts and illustrations.
**Relevance:** It shows that variable resolution and aspect ratio matter for reading text. This bears on how inscription crops are resized before they go to a VLM.
**Limitation:** Pre-training is English-web-centric, and it does not evaluate rare scripts.

### [blecher2023nougat] Nougat
**IEEE:** L. Blecher, G. Cucurull, T. Scialom, and R. Stojnic, "Nougat: Neural optical understanding for academic documents," arXiv:2308.13418, 2023.
**Link:** https://arxiv.org/abs/2308.13418 | **PDF:** Blecher2023_Nougat.pdf
**Summary:** Nougat is a Donut-style transformer that turns scientific PDF pages into markup, including LaTeX maths. It is trained on arXiv/PMC page-source pairs and documents failure modes such as repetition loops.
**Relevance:** It is an example of a domain-specialised OCR-free model. Its hallucination and repetition analysis carries over to generative VLM recognisers.
**Limitation:** It covers a narrow domain (academic, mainly Latin script) and has no character-level classification.

### [xiao2023florence2] Florence-2
**IEEE:** B. Xiao *et al.*, "Florence-2: Advancing a unified representation for a variety of vision tasks," arXiv:2311.06242, 2023.
**Link:** https://arxiv.org/abs/2311.06242 | **PDF:** Xiao2023_Florence2.pdf
**Summary:** Florence-2 is a small (0.23B/0.77B) sequence-to-sequence vision foundation model trained on FLD-5B (5.4B annotations). It handles captioning, detection, grounding and OCR (including OCR with regions) through text prompts.
**Relevance:** It is a cheap open baseline for OCR and region detection, and its encoder can serve as a feature extractor.
**Limitation:** Its OCR is mostly English. It does not support Sinhala or ancient scripts out of the box.

### [wei2024got] GOT-OCR 2.0
**IEEE:** H. Wei *et al.*, "General OCR theory: Towards OCR-2.0 via a unified end-to-end model," arXiv:2409.01704, 2024.
**Link:** https://arxiv.org/abs/2409.01704 | **PDF:** Wei2024_GOT_OCR2_General_OCR_Theory.pdf
**Summary:** GOT is a 580M end-to-end OCR model (high-compression encoder plus long-context decoder). It reads plain text, formatted documents, sheet music, formulas, charts and geometric shapes, with interactive region-level OCR.
**Relevance:** It is a strong open specialist OCR baseline, and Nayana-OCR later LoRA-adapted it to new Indic scripts.
**Limitation:** It mainly covers English and Chinese. Using it on unseen scripts needs fine-tuning.

### [poznanski2025olmocr] olmOCR
**IEEE:** J. Poznanski *et al.*, "olmOCR: Unlocking trillions of tokens in PDFs with vision language models," arXiv:2502.18443, 2025.
**Link:** https://arxiv.org/abs/2502.18443 | **PDF:** Poznanski2025_olmOCR.pdf
**Summary:** olmOCR is a fine-tuned 7B VLM (built on Qwen2-VL) that linearises PDFs into clean text. It notes that GPT-4o costs more than 6,240 USD per million pages, while the open model is far cheaper.
**Relevance:** It makes the cost and openness case for an open VLM over closed APIs, and shows that fine-tuning an open VLM beats prompting it.
**Limitation:** It targets modern digital and scanned PDFs, not historical scripts.

### [wang2024qwen2vl] Qwen2-VL
**IEEE:** P. Wang *et al.*, "Qwen2-VL: Enhancing vision-language model's perception of the world at any resolution," arXiv:2409.12191, 2024.
**Link:** https://arxiv.org/abs/2409.12191 | **PDF:** Wang2024_Qwen2_VL.pdf
**Summary:** Qwen2-VL adds naive dynamic resolution (images become a variable number of tokens) and multimodal rotary position embeddings (M-RoPE). Model sizes are 2B, 7B and 72B, with strong multilingual OCR.
**Relevance:** It is a primary open-weight candidate for the VLM arm, and it accepts several images in one prompt, which in-context exemplars need.
**Limitation:** It does not report Sinhala, and there is little evidence of real multi-image in-context learning (ICL).

### [bai2025qwen25vl] Qwen2.5-VL
**IEEE:** S. Bai *et al.*, "Qwen2.5-VL technical report," arXiv:2502.13923, 2025.
**Link:** https://arxiv.org/abs/2502.13923 | **PDF:** Bai2025_Qwen2_5_VL_Technical_Report.pdf
**Summary:** Qwen2.5-VL (3B/7B/72B) adds a native-resolution ViT with window attention, stronger document parsing, grounding, and agent abilities. The authors report results close to GPT-4o on document and OCR benchmarks.
**Relevance:** This is the recommended open model. AncientDoc found Qwen2.5 strong on ancient-document OCR, and CHURRO and a Sri Lankan Brahmi hobby project both build on Qwen2.5-VL.
**Limitation:** Script coverage is not reported for each language, and decoding is non-deterministic unless greedy decoding is set.

### [chen2023internvl] InternVL
**IEEE:** Z. Chen *et al.*, "InternVL: Scaling up vision foundation models and aligning for generic visual-linguistic tasks," arXiv:2312.14238, 2023.
**Link:** https://arxiv.org/abs/2312.14238 | **PDF:** Chen2023_InternVL.pdf
**Summary:** InternVL scales a 6B vision encoder (InternViT) and aligns it progressively with an LLM. It is competitive on zero-shot classification, retrieval and multimodal dialogue.
**Relevance:** It is a second open VLM family, and InternViT is an alternative frozen feature backbone alongside DINOv2/CLIP.
**Limitation:** The paper is the base 2023 version. Later InternVL2.5/3 reports should be checked for current numbers.

### [beyer2024paligemma] PaliGemma
**IEEE:** L. Beyer *et al.*, "PaliGemma: A versatile 3B VLM for transfer," arXiv:2407.07726, 2024.
**Link:** https://arxiv.org/abs/2407.07726 | **PDF:** Beyer2024_PaliGemma.pdf
**Summary:** PaliGemma is a 3B VLM (SigLIP plus Gemma-2B) designed to be fine-tuned. The paper reports transfer across about 40 tasks, including OCR-heavy ones, and pre-training is multilingual.
**Relevance:** It is the best small open model to fine-tune as a "VLM specialist" contrast, and SigLIP features can also be benchmarked.
**Limitation:** It is weak zero-shot by design and needs task-specific transfer.

### [liu2023llava] LLaVA
**IEEE:** H. Liu, C. Li, Q. Wu, and Y. J. Lee, "Visual instruction tuning," in *Proc. NeurIPS*, 2023, arXiv:2304.08485.
**Link:** https://arxiv.org/abs/2304.08485 | **PDF:** Liu2023_LLaVA_Visual_Instruction_Tuning.pdf
**Summary:** LLaVA connects a CLIP ViT to an LLM through a projection layer and trains on GPT-4-generated visual instruction data. It is the template for most open VLMs.
**Relevance:** It is the architectural background for explaining why VLMs inherit CLIP's blind spots on rare glyphs (see D3).
**Limitation:** Its OCR is weak at low resolution, and it was not trained on multi-image ICL.

---

## D2. Benchmarks and evaluations of VLM OCR: low-resource, Indic/Sinhala, handwriting, historical, ancient scripts

### [liu2023ocrbench] OCRBench: hidden mystery of OCR in LMMs
**IEEE:** Y. Liu *et al.*, "OCRBench: On the hidden mystery of OCR in large multimodal models," arXiv:2305.07895, 2023.
**Link:** https://arxiv.org/abs/2305.07895 | **PDF:** Liu2023_OCRBench_Hidden_Mystery_OCR_LMMs.pdf
**Summary:** This is a systematic zero-shot OCR evaluation of LMMs (GPT-4V, Gemini and others) across text recognition, scene-text VQA, document VQA, key information extraction and handwritten maths. LMMs did well on common words but struggled with handwriting, multilingual text, non-semantic character strings and maths.
**Relevance:** It is the core citation for VLMs relying on language priors rather than glyph perception. Isolated ancient characters are a non-semantic input.
**Limitation:** It is mostly English and Chinese, with no historical scripts.

### [fu2024ocrbenchv2] OCRBench v2
**IEEE:** L. Fu *et al.*, "OCRBench v2: An improved benchmark for evaluating large multimodal models on visual text localization and reasoning," arXiv:2501.00321, 2024.
**Link:** https://arxiv.org/abs/2501.00321 | **PDF:** Fu2024_OCRBench_v2.pdf
**Summary:** OCRBench v2 has 10k human-verified QA pairs across 31 scenarios plus a private test set. Most LMMs score below 50/100. The listed weaknesses include "less frequently encountered text recognition" and fine-grained perception.
**Relevance:** It is direct evidence that rare text and fine-grained perception are systematic VLM weaknesses, which motivates the hypothesis.
**Limitation:** It is bilingual (English/Chinese) only.

### [yang2024ccocr] CC-OCR
**IEEE:** Z. Yang *et al.*, "CC-OCR: A comprehensive and challenging OCR benchmark for evaluating large multimodal models in literacy," arXiv:2412.02210, 2024.
**Link:** https://arxiv.org/abs/2412.02210 | **PDF:** Yang2024_CC_OCR.pdf
**Summary:** CC-OCR has four tracks (multi-scene, multilingual, document parsing, key information extraction), 39 subsets and 7,058 images. It evaluates nine LMMs, and API models are pinned to dated versions (e.g., GPT-4o-2024-08-06, Gemini-1.5-Pro-002, Claude-3.5-Sonnet-20241022). It reports problems with grounding, multi-orientation and repetition hallucination.
**Relevance:** It includes a multilingual track and shows good practice in pinning versions, which the thesis protocol should copy.
**Limitation:** Its multilingual track covers mostly major languages, with no Sinhala.

### [jayatilleke2025zeroshot] Zero-shot OCR for Sinhala and Tamil
**IEEE:** N. Jayatilleke and N. de Silva, "Zero-shot OCR accuracy of low-resourced languages: A comparative analysis on Sinhala and Tamil," in *Proc. RANLP*, 2025, arXiv:2507.18264.
**Link:** https://arxiv.org/abs/2507.18264 | **PDF:** Jayatilleke2025_Zero_shot_OCR_Sinhala_Tamil.pdf
**Summary:** The paper compares six engines zero-shot (Cloud Vision, Surya, Document AI, Tesseract, Subasa, EasyOCR) using five metrics. Surya was best for Sinhala (WER 2.61%) and Document AI best for Tamil (CER 0.78%). It also introduces a synthetic Tamil benchmark.
**Relevance:** It is the closest Sri Lankan, Sinhala-specific zero-shot OCR study and sets the modern-print baseline. Ancient inscriptions are a much harder, out-of-distribution case.
**Limitation:** It covers modern printed text and OCR engines only, with no generative VLMs (GPT/Claude/Gemini) and no inscriptions.

### [faraz2025indicvisionbench] IndicVisionBench
**IEEE:** A. Faraz *et al.*, "IndicVisionBench: Benchmarking cultural and multilingual understanding in VLMs," arXiv:2511.04727, 2025.
**Link:** https://arxiv.org/abs/2511.04727 | **PDF:** Faraz2025_IndicVisionBench.pdf
**Summary:** IndicVisionBench covers English and 10 Indian languages across OCR, multimodal translation and VQA, with about 5k images and 37k QA pairs. It evaluates 8 closed and open VLMs and finds large gaps on Indic scripts, with some scripts (e.g., Malayalam, Odia) consistently low.
**Relevance:** It is the best evidence on VLM OCR for Brahmic-family scripts near Sinhala, and shows that performance varies widely between scripts.
**Limitation:** Sinhala is not included, and the data is modern.

### [humphries2024unlocking] Unlocking the Archives
**IEEE:** M. Humphries *et al.*, "Unlocking the archives: Using large language models to transcribe handwritten historical documents," arXiv:2411.03340, 2024.
**Link:** https://arxiv.org/abs/2411.03340 | **PDF:** Humphries2024_Unlocking_the_Archives_LLM_HTR.pdf
**Summary:** The authors tested commercial multimodal LLMs (OpenAI, Anthropic, Google) on 18th/19th-century English handwriting, getting CER 5.7–7%, which beats Transkribus. An LLM correction pass reached CER 1.8%. They release the tool Transcription Pearl.
**Relevance:** It is a positive result for closed VLMs on historical material, and a "VLM as corrector/re-ranker" pattern similar to the proposed hybrid.
**Limitation:** It covers English only, where the language prior helps a great deal. That prior is missing for isolated ancient glyphs.

### [crosilla2025benchmarking] Benchmarking LLMs for HTR
**IEEE:** G. Crosilla, L. Klic, and G. Colavizza, "Benchmarking large language models for handwritten text recognition," arXiv:2503.15195, 2025.
**Link:** https://arxiv.org/abs/2503.15195 | **PDF:** Crosilla2025_Benchmarking_LLMs_HTR.pdf
**Summary:** The study compares proprietary and open MLLMs with Transkribus on modern and historical English, French, German and Italian handwriting. Claude 3.5 Sonnet was best zero-shot. Results favour English, neither approach is consistently better on historical data, and self-correction is weak.
**Relevance:** It shows a bias toward pre-training languages and a lack of self-correction, which supports using an external specialist rather than VLM self-refinement.
**Limitation:** It covers European Latin-script languages only.

### [semnani2025churro] CHURRO
**IEEE:** S. J. Semnani, H. Zhang, X. He, M. Tekgürler, and M. S. Lam, "CHURRO: Making history readable with an open-weight large vision-language model for high-accuracy, low-cost historical text recognition," in *Proc. EMNLP*, 2025, arXiv:2509.19768.
**Link:** https://arxiv.org/abs/2509.19768 | **PDF:** Semnani2025_CHURRO_Historical_Text_Recognition.pdf
**Summary:** CHURRO is a 3B open VLM trained on CHURRO-DS (155 corpora, 99,491 pages, 46 language clusters, 22 centuries). It reaches 82.3% (printed) and 70.1% (handwritten) normalised Levenshtein similarity, beating Gemini 2.5 Pro by 1.4 and 6.5 points while being 15.5 times cheaper.
**Relevance:** A small specialised open model beats frontier closed VLMs on historical text. This is the page-level analogue of the thesis's "small specialist vs VLM" question.
**Limitation:** It works at page level and needs large supervised data. South Asian epigraphy is apparently not covered.

### [yu2025ancientdoc] AncientDoc
**IEEE:** H. Yu *et al.*, "Benchmarking vision-language models on Chinese ancient documents: From OCR to knowledge reasoning," arXiv:2509.09731, 2025.
**Link:** https://arxiv.org/abs/2509.09731 | **PDF:** Yu2025_AncientDoc_Chinese_Ancient_Documents.pdf
**Summary:** AncientDoc has five tasks (page OCR, translation, three QA types) over about 3,000 pages from 14 document types. It evaluates mainstream VLMs, using an LLM judge aligned with human scoring.
**Relevance:** It is an evaluation design template for ancient-script VLM benchmarks, with metrics plus LLM-judge scoring.
**Limitation:** It covers Chinese only, where the training data is far larger than for Sinhala.

### [chen2025obibench] OBI-Bench
**IEEE:** Z. Chen, T. Chen, W. Zhang, and G. Zhai, "OBI-Bench: Can LMMs aid in study of ancient script on oracle bones?," in *Proc. ICLR*, 2025, arXiv:2412.01175.
**Link:** https://arxiv.org/abs/2412.01175 | **PDF:** Chen2024_OBI_Bench.pdf
**Summary:** OBI-Bench has 5,523 images over five tasks (recognition, rejoining, classification, retrieval, deciphering) and evaluates 6 proprietary and 17 open LMMs. GPT-4o, Gemini 1.5 Pro and Qwen-VL-Max remain far from public-level humans at fine-grained perception, but are near untrained humans at deciphering.
**Relevance:** It is the closest analogue, an ancient-script character benchmark with cropped single characters and retrieval. Its finding that VLMs are poor at fine-grained glyph perception is the main prior for the RQ.
**Limitation:** It covers oracle bone script (Chinese). There is no one-shot metric-learning baseline compared at the same protocol.

### [cheng2026ancientbench] Ancient-Bench
**IEEE:** H. Cheng *et al.*, "Ancient-Bench: A comprehensive multi-millennial, multi-medium, and multi-script benchmark for ancient Chinese artifact text recognition," in *Proc. EMNLP*, 2026, arXiv:2608.27169.
**Link:** https://arxiv.org/abs/2608.27169 | **PDF:** Cheng2026_Ancient_Bench.pdf
**Summary:** Ancient-Bench has 2,700 images covering 3,000 years, nine artifact media (including stone and bronze) and seven script forms. Both general VLMs and OCR specialists leave the task "fundamentally unsolved", with persistent errors on variant characters and special symbols, and hallucination.
**Relevance:** It is very recent evidence that inscription-type media remain unsolved for VLMs. Its hallucination findings support constraining VLM output (e.g., choosing from a shortlist).
**Limitation:** It covers Chinese only.

### [lee2026readrewrite] Do VLMs Read or Rewrite?
**IEEE:** G. G. Lee, K. E. Ak, J. Mohta, Y. Xu, and D. Dimitriadis, "Do VLMs read or rewrite? On transcription faithfulness in vision-language models," arXiv:2607.21617, 2026.
**Link:** https://arxiv.org/abs/2607.21617 | **PDF:** Lee2026_Do_VLMs_Read_or_Rewrite.pdf
**Summary:** The FaithC4 benchmark (1,455 pages in English, Chinese and Korean) perturbs text by scrambling and substituting visually similar characters. General VLMs "rewrite" toward plausible text, with WER worsening by up to 6.9 points. OCR-specialised VLMs degrade by 0.1–3.4 points and traditional OCR by less than 0.8.
**Relevance:** VLMs push rare or ambiguous glyphs toward frequent ones. This is a predicted failure mode on ancient Sinhala variants and argues for specialist-first hybrids.
**Limitation:** It uses synthetic perturbation of modern scripts.

### [khalane2026inscriptionocr] InscriptionOCR (Ashokan Brahmi)
**IEEE:** J. S. Khalane, A. Ali, V. N. Prabhakar, and S. Raman, "InscriptionOCR: A dataset and method for understanding inscriptions," arXiv:2610.09439, 2026.
**Link:** https://arxiv.org/abs/2610.09439 | **PDF:** Khalane2026_InscriptionOCR_Brahmi.pdf
**Summary:** This is an end-to-end pipeline for Ashokan Brahmi stone inscriptions: restoration, character OCR, transliteration, and Prakrit-to-English translation. It introduces a Brahmi OCR dataset of more than 200k characters.
**Relevance:** Brahmi is the ancestor of early Sinhala inscription script, which makes this the closest-script dataset and pipeline. It could support pre-training or cross-script transfer experiments.
**Limitation:** It is supervised and closed-set, with no VLM zero-shot comparison (based on the abstract).

---

## D3. Multimodal in-context learning and VLM failure on rare or fine-grained visual concepts

### [alayrac2022flamingo] Flamingo
**IEEE:** J.-B. Alayrac *et al.*, "Flamingo: A visual language model for few-shot learning," in *Proc. NeurIPS*, 2022, arXiv:2204.14198.
**Link:** https://arxiv.org/abs/2204.14198 | **PDF:** Alayrac2022_Flamingo.pdf
**Summary:** Flamingo uses a frozen LLM with gated cross-attention over interleaved image and text sequences. It introduced few-shot in-context visual learning: prompting with a few (image, label) pairs and no weight updates.
**Relevance:** This is the founding reference for the few-shot in-context arm of the RQ.
**Limitation:** It was evaluated mostly on VQA and captioning, and its classification ICL gains were modest.

### [zong2025vlicl] VL-ICL Bench
**IEEE:** Y. Zong, O. Bohdal, and T. Hospedales, "VL-ICL Bench: The devil in the details of multimodal in-context learning," in *Proc. ICLR*, 2025, arXiv:2403.13164.
**Link:** https://arxiv.org/abs/2403.13164 | **PDF:** Zong2024_VL_ICL_Bench.pdf
**Summary:** VL-ICL Bench argues that VQA and captioning do not test ICL. It proposes tasks such as fast concept binding and few-shot classification with novel labels. Many VLMs barely improve with more shots, and even GPT-4V finds the tasks hard.
**Relevance:** Its "fast open-ended MiniImageNet"-style tasks with arbitrary labels are the closest ICL analogue to one-shot glyph recognition, so use them to design label tokens.
**Limitation:** It uses synthetic or natural-image tasks, not scripts.

### [jiang2024manyshot] Many-shot multimodal ICL
**IEEE:** Y. Jiang, J. Irvin, J. H. Wang, M. A. Chaudhry, J. H. Chen, and A. Y. Ng, "Many-shot in-context learning in multimodal foundation models," arXiv:2405.09798, 2024.
**Link:** https://arxiv.org/abs/2405.09798 | **PDF:** Jiang2024_Many_Shot_ICL_Multimodal.pdf
**Summary:** The authors benchmarked GPT-4o and Gemini 1.5 Pro on 14 datasets, scaling from few-shot to about 2,000 demonstrations. Many-shot ICL brings large gains, and Gemini improves log-linearly. Open models (Llama 3.2-Vision) did not benefit from demonstrations. Batching several queries per call reduces cost.
**Relevance:** It is the key design reference. The thesis should report a k-shot curve, expect closed models to gain more than open ones, and consider batched queries.
**Limitation:** It covers natural, medical and remote-sensing images, not scripts. API costs are high.

### [zhang2024whyvlms] Why VLMs are bad at image classification
**IEEE:** Y. Zhang *et al.*, "Why are visually-grounded language models bad at image classification?," in *Proc. NeurIPS*, 2024, arXiv:2405.18415.
**Link:** https://arxiv.org/abs/2405.18415 | **PDF:** Zhang2024_Why_VLMs_Bad_at_Image_Classification.pdf
**Summary:** GPT-4V and LLaVA badly underperform CLIP on ImageNet-style classification. The cause is data: class exposure frequency during training predicts accuracy, and the information is in the latent space but cannot be decoded without enough data.
**Relevance:** This is the theoretical basis for predicting poor zero-shot VLM accuracy on ancient Sinhala glyphs, which are close to zero-frequency classes. It also justifies including a CLIP/DINOv2 linear or kNN baseline.
**Limitation:** It studies natural-image classes.

### [kim2024finer] Finer
**IEEE:** J. Kim and H. Ji, "Finer: Investigating and enhancing fine-grained visual concept recognition in large vision language models," in *Proc. EMNLP*, 2024, arXiv:2402.16315.
**Link:** https://arxiv.org/abs/2402.16315 | **PDF:** Kim2024_Finer_Fine_Grained_LVLM.pdf
**Summary:** LVLMs (LLaVA-1.5, InstructBLIP, GPT-4V) degrade sharply on fine-grained categorisation, e.g., a 65.58 EM drop on Stanford Dogs. The authors attribute this to a modality gap between textual and visual knowledge and propose an attribute-centric benchmark.
**Relevance:** Ancient-character discrimination is fine-grained (small stroke differences). Attribute-style prompting, describing strokes before choosing, is a possible prompt variant.
**Limitation:** It studies natural fine-grained classes.

### [parashar2024neglected] Neglected Tails
**IEEE:** S. Parashar *et al.*, "The neglected tails in vision-language models," arXiv:2401.12425, 2024.
**Link:** https://arxiv.org/abs/2401.12425 | **PDF:** Parashar2024_Neglected_Tails_VLMs.pdf
**Summary:** The authors use LLMs to estimate how often concepts appear in pre-training data (LAION). Accuracy on long-tail concepts collapses for CLIP and also for GPT-4V. They propose retrieval-augmented few-shot prompting (REAL) as a fix.
**Relevance:** It links rarity to failure, and its retrieval-augmented fix supports a retrieval or shortlist-based hybrid.
**Limitation:** It covers natural concepts only.

### [rahmanzadehgervi2024blind] VLMs are Blind
**IEEE:** P. Rahmanzadehgervi, L. Bolton, M. R. Taesiri, and A. T. Nguyen, "Vision language models are blind: Failing to translate detailed visual features into words," arXiv:2407.06581, 2024.
**Link:** https://arxiv.org/abs/2407.06581 | **PDF:** Rahmanzadehgervi2024_VLMs_are_Blind.pdf
**Summary:** BlindTest has 7 trivial low-level tasks, such as overlapping circles, line crossings, and identifying a circled letter. Four frontier VLMs average 58.07% (Claude 3.5 Sonnet is best at 77.84%), and they fail when primitives overlap or sit close together.
**Relevance:** Ancient glyphs are distinguished by exactly these small geometric details (dots, loops, stroke junctions). This predicts VLM confusion between similar characters.
**Limitation:** It uses synthetic geometry, not real text.

---

## D4. Hybrid retrieval + VLM re-ranking and "specialist + LLM" pipelines

### [liu2024rar] RAR
**IEEE:** Z. Liu *et al.*, "RAR: Retrieving and ranking augmented MLLMs for visual recognition," arXiv:2403.13805, 2024.
**Link:** https://arxiv.org/abs/2403.13805 | **PDF:** Liu2024_RAR_Retrieving_and_Ranking_MLLMs.pdf
**Summary:** RAR builds a CLIP-based multimodal memory, retrieves the top-k candidate categories (k=5 in their setup), and has an MLLM rank them. It improves fine-grained (5 datasets) and few-shot (11 datasets) recognition, and addresses MLLMs degrading as the number of categories grows.
**Relevance:** This is the most direct precedent for the thesis hybrid (Siamese shortlist top-k, then VLM re-rank). The thesis can replace CLIP with the one-shot Siamese embedding and test whether re-ranking helps when the VLM has no prior knowledge of the class.
**Limitation:** It assumes the MLLM has useful class knowledge, which is likely missing for ancient Sinhala glyphs. That makes testing it here a real contribution.

### [zhang2026obradix] Component-grounded VLM agent for oracle bone script
**IEEE:** J. Zhang *et al.*, "Specializing large models for oracle bone script interpretation via component-grounded multimodal knowledge augmentation," arXiv:2604.06711, 2026.
**Link:** https://arxiv.org/abs/2604.06711 | **PDF:** Zhang2026_OB_Radix_Component_Grounded_OBS.pdf
**Summary:** The framework uses a VLM for visual grounding and an LLM agent for component identification, graph-based knowledge retrieval and relational inference. It introduces OB-Radix (1,022 characters, 1,853 component images, 478 components).
**Relevance:** It is a specialist + retrieval + LLM pipeline for an ancient script. Its component-level knowledge idea could be adapted to Sinhala vowel signs and diacritics (pili).
**Limitation:** It targets decipherment and interpretation, not closed-set one-shot accuracy, and relies on expert annotation.

### [chen2026obigcot] OBI-GCoT
**IEEE:** Z. Chen, W. Hua, T. Chen, W. Zhang, and G. Zhai, "Advancing multimodal large language models for oracle bone inscription interpretation via grounded chain-of-thought," arXiv:2612.07018, 2026 (accepted to AAAI 2027 per arXiv).
**Link:** https://arxiv.org/abs/2612.07018 | **PDF:** Chen2026_OBI_GCoT_Grounded_CoT.pdf
**Summary:** OBI-GCoT is a grounded chain-of-thought dataset of 17,491 rubbings and more than 181k character-level annotations, with boxes and reading order. It is used to instruction-tune MLLMs for step-wise grounded interpretation.
**Relevance:** It shows the direction the field is taking: VLMs on ancient scripts need character-level grounding and fine-tuning, and zero-shot prompting is not enough.
**Limitation:** It is very recent and Chinese-only. Note that the arXiv record is dated 2026-12-04 and may change.

---

## D5. Reproducibility with closed API models

### [chen2023chatgptdrift] ChatGPT behaviour drift
**IEEE:** L. Chen, M. Zaharia, and J. Zou, "How is ChatGPT's behavior changing over time?," arXiv:2307.09009, 2023.
**Link:** https://arxiv.org/abs/2307.09009 | **PDF:** Chen2023_ChatGPT_Behavior_Changing_Over_Time.pdf
**Summary:** The authors compared the March and June 2023 snapshots of GPT-3.5 and GPT-4 and found large behaviour changes over a few months on maths, code, sensitive questions and instruction following.
**Relevance:** It justifies pinning dated model snapshots, recording query dates, and archiving raw responses.
**Limitation:** It is text-only. Vision-model drift is undocumented but likely.

### [atil2024nondeterminism] Non-determinism of "deterministic" LLM settings
**IEEE:** B. Atil *et al.*, "Non-determinism of 'deterministic' LLM settings," arXiv:2408.04667, 2024.
**Link:** https://arxiv.org/abs/2408.04667 | **PDF:** Atil2024_Non_Determinism_Deterministic_LLM.pdf
**Summary:** The authors ran five LLMs at temperature 0, 10 times each, on 8 tasks in zero-shot and few-shot settings. Accuracy varied by up to 15% between runs, with a best-to-worst gap of up to 70%. No model was consistently repeatable.
**Relevance:** It means the thesis must run repeated API trials (at least 3–5 runs) and report mean ± std or confidence intervals, not single runs.
**Limitation:** It is text-only. VLM non-determinism is not measured.

---

## Synthesis and gap

1. **VLMs read frequent text well and rare glyphs poorly.** OCR benchmarks show strong VLM OCR on high-resource scripts but persistent failures on infrequent text, fine-grained perception and non-semantic strings [liu2023ocrbench], [fu2024ocrbenchv2], [yang2024ccocr]. The cause is data frequency [zhang2024whyvlms], [parashar2024neglected], plus weak low-level geometric perception [rahmanzadehgervi2024blind] and a fine-grained modality gap [kim2024finer]. VLMs also rewrite unusual characters toward plausible ones [lee2026readrewrite].
2. **Historical text: VLMs succeed where a language prior exists and fall behind specialists where it does not.** Results are positive for English handwriting [humphries2024unlocking], mixed for European HTR [crosilla2025benchmarking], and a small specialist beats Gemini 2.5 Pro at page level [semnani2025churro]. Ancient Chinese benchmarks call the problem unsolved [yu2025ancientdoc], [cheng2026ancientbench], and oracle-bone fine-grained perception is far below human level [chen2025obibench].
3. **Sinhala and Brahmi: almost no VLM evidence.** The only Sinhala zero-shot study covers modern print with OCR engines [jayatilleke2025zeroshot]. Indic VLM benchmarks exclude Sinhala and show large differences between scripts [faraz2025indicvisionbench]. Brahmi work is supervised and closed-set [khalane2026inscriptionocr].
4. **Multimodal ICL is fragile and model-dependent.** Gains are small for many open models [zong2025vlicl], while closed long-context models scale with shots and open ones may not [jiang2024manyshot].
5. **Retrieval + MLLM ranking works when the MLLM knows the classes** [liu2024rar], [parashar2024neglected]. Domain-specialised agents are appearing for oracle bones [zhang2026obradix], [chen2026obigcot].

**Gap.** No published study compares, under one protocol, (a) a one-shot metric-learning specialist, (b) frozen DINOv2/CLIP features, (c) closed and open VLMs zero-shot and in-context, and (d) a specialist-shortlist + VLM re-rank hybrid, on any South Asian ancient script. In particular, no one has tested whether RAR-style re-ranking still helps when the VLM has essentially no prior knowledge of the classes. Ancient Sinhala inscriptions are a clean test of that question.

## Recommendations for the VLM experiment

**Models**
- **Closed:** one current model each from GPT, Claude and Gemini, pinned to a dated snapshot ID (follow the version pinning in [yang2024ccocr]). Gemini is a priority because it led on historical and Indic OCR [semnani2025churro], [faraz2025indicvisionbench] and scaled best with many shots [jiang2024manyshot].
- **Open:** Qwen2.5-VL-7B (and 72B if compute allows) [bai2025qwen25vl], plus InternVL [chen2023internvl] as a second family. Optionally, LoRA-fine-tune PaliGemma or Qwen2.5-VL-3B as a "specialised VLM" upper bound [beyer2024paligemma], [semnani2025churro].
- **Specialist OCR reference:** GOT-OCR 2.0 or Surya, as in [wei2024got] and [jayatilleke2025zeroshot].

**Task framing: closed-set multiple choice, not free-form transcription.** Free generation invites rewriting and hallucination [lee2026readrewrite], [cheng2026ancientbench], and VLMs degrade as the label set grows [liu2024rar].
- Give each class an arbitrary but stable label (e.g., class ID plus Unicode/transliteration), which is the VL-ICL "novel label binding" setting [zong2025vlicl].
- Ask for JSON output `{label, confidence}`.
- Run a separate ablation that gives the modern Sinhala Unicode equivalent as the label, to measure how much the language prior helps.

**Conditions**
1. **Zero-shot:** the image plus a list of candidate labels.
2. **One-shot in-context:** one reference image per class (the same support set the Siamese model gets), presented as a gallery. For N classes larger than the context window allows, use N-way episodes (e.g., 5- and 20-way), matching the metric-learning episodes.
3. **k-shot curve:** k ∈ {1, 2, 4, 8} for the classes in the episode [jiang2024manyshot].
4. **Hybrid:** the Siamese model returns its top-k (k ∈ {3, 5, 10}); the VLM sees the query and the k support exemplars and picks one [liu2024rar]. Report oracle top-k recall so that shortlist errors are separated from re-ranker errors.
5. **Optional prompt variant:** describe strokes and attributes first, then choose [kim2024finer].

**Reproducibility** [chen2023chatgptdrift], [atil2024nondeterminism]
- Set temperature to 0 or greedy where supported, and fix seeds for open models.
- Run each closed-model condition 3–5 times and report mean ± std and 95% bootstrap confidence intervals.
- Log the model ID, API date, prompt hash, image preprocessing (resolution matters [lee2023pix2struct], [wang2024qwen2vl]), token counts and cost.
- Archive the raw JSON responses and release prompts and episode splits.
- Shuffle candidate order and randomise exemplar positions to control position bias.
- Run open-weight models locally as the reproducible anchor, since closed results may not be replicable later.

**Metrics:** top-1 and top-5 accuracy per episode, macro-F1 over classes, a confusion analysis of visually similar character pairs, the gain from the hybrid over Siamese alone, and cost and latency per 1,000 queries (cf. [poznanski2025olmocr], [semnani2025churro]).

## Not verified / not included
- Gumma et al., ICCCNT 2025, "Performance analysis of multimodal LLMs for Indic script recognition" (EasyChair listing seen in search only; not opened). **UNVERIFIED.**
- Nayana-OCR (ACL LM4UC 2025 workshop, aclanthology 2025.lm4uc-1.11; title and authors not confirmed). **UNVERIFIED.**
- GitHub project "sri-lankan-inscription-vlm" (Qwen2.5-VL-3B LoRA on Early Brahmi). This is a non-peer-reviewed repository and its accuracy is self-reported. Mentioned for awareness only.
- Venues for TrOCR, Nougat, Florence-2, InternVL, OCRBench and Chen et al. 2023 are not stated on their arXiv pages and were not checked, so they are cited as arXiv preprints. Check the published versions before final submission.
