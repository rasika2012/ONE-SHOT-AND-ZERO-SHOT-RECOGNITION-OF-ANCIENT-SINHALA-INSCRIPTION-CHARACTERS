# Theme B: Siamese networks, metric learning and few-shot / zero-shot learning for characters and glyphs

Compiled 2026-12-28 for the MSc thesis on one-shot / zero-shot recognition of ancient Sinhala inscription characters.
Each entry was checked against a real arXiv record, DOI (Crossref) or publisher page. Results quoted below come from the abstract or full text of the paper; results that could not be read are not stated.
PDF folder: `/Users/admin/Desktop/10x Research/literature/papers/B_siamese_fewshot/`

**Count:** 29 papers (7 foundations, 6 few-shot methods, 16 character/glyph applications). 27 open-access PDFs were downloaded and checked (`%PDF` header). Two are open access but the server refused automated download (noted per entry).

---

## 1. Foundations: Siamese networks and metric learning

### [B1] Bromley et al., 1993. Siamese signature verification
J. Bromley, I. Guyon, Y. LeCun, E. Säckinger, and R. Shah, "Signature verification using a 'Siamese' time delay neural network," in *Advances in Neural Information Processing Systems 6 (NIPS 1993)*, 1993, pp. 737–744.
- Link: https://proceedings.neurips.cc/paper/1993/hash/288cc0ff022877bd3df94bc9360b9c5d-Abstract.html
- PDF: `Bromley1993_Siamese_Signature_Verification.pdf`
- Summary: Introduces the "Siamese" architecture: two identical sub-networks with shared weights. Each maps an online (pen-tablet) signature to a feature vector, and the two vectors are compared with a distance. Verification compares a new signature with the signer's stored template, and anything beyond a distance threshold is rejected as a forgery. The aim is to learn a similarity function rather than a fixed set of classes.
- Relevance: This is where the thesis idea starts. A Sinhala inscription glyph is compared with a reference template, and the decision comes from a learned distance instead of a softmax over fixed classes.
- Limitation: Small 1990s time-delay network on 1-D pen trajectories, not images. The data and training are very different from degraded stone inscriptions.

### [B2] Hadsell, Chopra & LeCun, 2006. Contrastive loss
R. Hadsell, S. Chopra, and Y. LeCun, "Dimensionality reduction by learning an invariant mapping," in *Proc. IEEE CVPR*, vol. 2, 2006, pp. 1735–1742.
- DOI: 10.1109/CVPR.2006.100
- PDF: `Hadsell2006_Dimensionality_Reduction_Invariant_Mapping.pdf` (author copy, yann.lecun.com)
- Summary: Introduces DrLIM and the margin-based **contrastive loss**. Similar pairs are pulled together; dissimilar pairs are pushed apart until they are at least a margin m away. Demonstrated on MNIST and NORB, where the learned mapping is invariant to transformations (e.g. lighting and pose).
- Relevance: This is the standard pairwise loss for a Siamese glyph matcher. Elaraby et al. [B21] found it beat binary cross-entropy for handwritten characters.
- Limitation: Only one pair is compared at a time, so training needs careful mining of hard negatives. Results depend strongly on the margin.

### [B3] Koch, Zemel & Salakhutdinov, 2015. Siamese nets for one-shot recognition
G. Koch, R. Zemel, and R. Salakhutdinov, "Siamese neural networks for one-shot image recognition," in *ICML Deep Learning Workshop*, Lille, France, 2015.
- Link: https://www.cs.cmu.edu/~rsalakhu/papers/oneshot1.pdf
- PDF: `Koch2015_Siamese_OneShot_Image_Recognition.pdf`
- Summary: A convolutional Siamese network is trained to verify whether two Omniglot characters are the same (weighted L1 distance followed by a sigmoid, with cross-entropy loss). It is then used without retraining for N-way one-shot classification of alphabets never seen in training. It reaches **92.0%** on 20-way one-shot Omniglot, against 95.2% for Hierarchical Bayesian Program Learning (HBPL).
- Relevance: This is the template the thesis follows most directly: train a verifier on a set of characters, then recognise new glyphs from one exemplar each. Omniglot is also the best public stand-in for a small, unfamiliar script.
- Limitation: Workshop paper. Clean, centred handwritten strokes with no degradation. The pair-based training loss has since been outperformed by proxy and margin losses ([B6], [B7]).

### [B4] Lake, Salakhutdinov & Tenenbaum, 2015. Omniglot and Bayesian Program Learning
B. M. Lake, R. Salakhutdinov, and J. B. Tenenbaum, "Human-level concept learning through probabilistic program induction," *Science*, vol. 350, no. 6266, pp. 1332–1338, Dec. 2015.
- DOI: 10.1126/science.aab3050
- PDF: `Lake2015_Human_Level_Concept_Learning.pdf` (author copy hosted at cs.cmu.edu)
- Summary: Introduces the Omniglot benchmark (handwritten characters from 50 alphabets) and Bayesian Program Learning (BPL), which models a character as a probabilistic program made of strokes. On 20-way one-shot classification, BPL's error rate is **3.3%**, against **4.5%** for people and **13.5%** for a deep convnet.
- Relevance: This defines the one-shot character recognition task and the standard 20-way one-shot protocol. It also argues that stroke structure (compositionality) matters, which suits Sinhala glyphs built from shared strokes and diacritics.
- Limitation: BPL needs stroke-trajectory data and is expensive to run. Omniglot has no stone texture, erosion or carving noise.

### [B5] Schroff, Kalenichenko & Philbin, 2015. FaceNet / triplet loss
F. Schroff, D. Kalenichenko, and J. Philbin, "FaceNet: A unified embedding for face recognition and clustering," in *Proc. IEEE CVPR*, 2015, pp. 815–823.
- DOI: 10.1109/CVPR.2015.7298682 | arXiv: 1503.03832
- PDF: `Schroff2015_FaceNet.pdf`
- Summary: Learns a 128-dimensional L2-normalised embedding with the **triplet loss**: the anchor must be closer to the positive than to the negative by a margin. Uses online semi-hard negative mining. Reaches **99.63%** on LFW and 95.12% on YouTube Faces DB.
- Relevance: The triplet loss with semi-hard mining is the main alternative to contrastive loss for a glyph-embedding model. The embedding then supports nearest-neighbour recognition of classes not seen in training.
- Limitation: Trained on hundreds of millions of face images. Triplet training is sensitive to how triplets are mined and to batch composition, and may be unstable with very few classes.

### [B6] Deng et al., 2019. ArcFace
J. Deng, J. Guo, N. Xue, and S. Zafeiriou, "ArcFace: Additive angular margin loss for deep face recognition," in *Proc. IEEE/CVF CVPR*, 2019, pp. 4685–4694.
- DOI: 10.1109/CVPR.2019.00482 | arXiv: 1801.07698 (extended version in IEEE TPAMI, DOI 10.1109/TPAMI.2021.3087709)
- PDF: `Deng2019_ArcFace.pdf` (arXiv v4, the extended version)
- Summary: Adds an angular margin to a normalised softmax (cosine) classifier, so each class has a learned proxy on the hypersphere. Features become more compact within a class and better separated between classes. No pair or triplet mining is needed. State of the art on many face verification benchmarks at the time.
- Relevance: ArcFace-style proxy losses are a strong, stable choice for training a glyph embedding on the seen Sinhala classes. New classes are then recognised by cosine distance to one-shot templates.
- Limitation: Needs enough samples per seen class to learn the proxies. The margin and scale hyper-parameters need tuning, and the paper's evidence comes from faces.

### [B7] Musgrave, Belongie & Lim, 2020. A metric learning reality check
K. Musgrave, S. Belongie, and S.-N. Lim, "A metric learning reality check," in *Proc. ECCV*, 2020, pp. 681–699.
- arXiv: 2003.08505
- PDF: `Musgrave2020_Metric_Learning_Reality_Check.pdf`
- Summary: Re-runs many deep metric learning losses (contrastive, triplet, ArcFace, ProxyNCA, multi-similarity, etc.) under controlled conditions: same backbone, same embedding size, tuning on a validation set, and better accuracy metrics (MAP@R). It finds the literature's comparisons unfair and shows the improvements since 2006–2015 shrink to small gains once the comparison is fair.
- Relevance: This is central to the thesis's benchmarking chapter. Use a fixed backbone and validation-based tuning, report MAP@R / precision@1 with confidence intervals, and keep the classic contrastive and triplet baselines.
- Limitation: Only image-retrieval benchmarks (CUB, Cars, SOP). It does not look at few-shot episodes or character data.

---

## 2. Few-shot learning methods

### [B8] Vinyals et al., 2016. Matching Networks
O. Vinyals, C. Blundell, T. Lillicrap, K. Kavukcuoglu, and D. Wierstra, "Matching networks for one shot learning," in *Advances in NeurIPS 29*, 2016, pp. 3630–3638.
- arXiv: 1606.04080
- PDF: `Vinyals2016_Matching_Networks.pdf`
- Summary: An attention-weighted nearest-neighbour classifier over a support set, with full-context embeddings. Introduces **episodic training**, where each training batch is shaped like an N-way K-shot test task. Also introduces the miniImageNet benchmark. Reports results on Omniglot and miniImageNet, including 93.8% on 20-way 1-shot Omniglot (as cited in the Prototypical Networks table [B9]).
- Relevance: The N-way K-shot episode protocol is how the thesis should evaluate its one-shot results.
- Limitation: The full-context embedding (an LSTM) adds complexity for little gain. Later work [B12][B13] shows that simpler baselines match it.

### [B9] Snell, Swersky & Zemel, 2017. Prototypical Networks
J. Snell, K. Swersky, and R. Zemel, "Prototypical networks for few-shot learning," in *Advances in NeurIPS 30*, 2017, pp. 4077–4087.
- arXiv: 1703.05175
- PDF: `Snell2017_Prototypical_Networks.pdf`
- Summary: Each class is represented by the mean embedding of its support examples (the prototype), and a query is classified by its squared Euclidean distance to each prototype. Omniglot results: 98.8% for 5-way 1-shot and 96.0% for 20-way 1-shot. The paper also shows a zero-shot variant in which prototypes come from class metadata.
- Relevance: With one shot, the prototype is just the template, so this is the natural one-shot classifier for Sinhala glyphs. The zero-shot variant connects to the thesis's font-template / zero-shot setting.
- Limitation: The mean is a poor class summary when the support set has outliers or degraded samples. Liu et al. [B20] address this with a "cumulative class prototype".

### [B10] Sung et al., 2018. Relation Networks
F. Sung, Y. Yang, L. Zhang, T. Xiang, P. H. S. Torr, and T. M. Hospedales, "Learning to compare: Relation network for few-shot learning," in *Proc. IEEE/CVF CVPR*, 2018, pp. 1199–1208.
- DOI: 10.1109/CVPR.2018.00131 | arXiv: 1711.06025
- PDF: `Sung2018_Relation_Network.pdf`
- Summary: Learns the comparison metric itself: a small CNN "relation module" scores pairs of concatenated query and support features. Trained episodically. Strong results on Omniglot and miniImageNet, and also applied to zero-shot learning.
- Relevance: A learned non-linear metric is an alternative to fixed L2 or cosine distance. It is a sensible ablation for the Siamese head.
- Limitation: The extra parameters can overfit when there are few training classes. The learned metric is less interpretable than a fixed distance.

### [B11] Finn, Abbeel & Levine, 2017. MAML
C. Finn, P. Abbeel, and S. Levine, "Model-agnostic meta-learning for fast adaptation of deep networks," in *Proc. ICML*, PMLR vol. 70, 2017, pp. 1126–1135.
- arXiv: 1703.03400
- PDF: `Finn2017_MAML.pdf`
- Summary: Meta-learns an initialisation from which a few gradient steps on a new task's support set give good performance. Model-agnostic, with results on Omniglot and miniImageNet as well as regression and reinforcement learning.
- Relevance: This is the optimisation-based family of few-shot methods. It is useful as a contrasting baseline and for the related-work taxonomy, but probably not the main method.
- Limitation: Second-order gradients make training costly and unstable. [B12] and [B13] show it is matched by simpler pretrain-then-fine-tune baselines.

### [B12] Chen et al., 2019. A closer look at few-shot classification
W.-Y. Chen, Y.-C. Liu, Z. Kira, Y.-C. F. Wang, and J.-B. Huang, "A closer look at few-shot classification," in *Proc. ICLR*, 2019.
- arXiv: 1904.04232
- PDF: `Chen2019_Closer_Look_FewShot.pdf`
- Summary: Compares few-shot methods under the same conditions. A simple baseline (pre-train, then fine-tune a linear head) and Baseline++ (a cosine classifier) are competitive with meta-learning, especially with deeper backbones. Introduces cross-domain evaluation, where base and novel classes come from different domains, and shows that complex meta-learners degrade under domain shift.
- Relevance: Sinhala inscriptions are a strong domain shift away from any pre-training data (modern handwriting, ImageNet). The thesis should include a Baseline++ / cosine-classifier baseline and report cross-domain results.
- Limitation: Natural images only (CUB, miniImageNet), plus one character experiment (Omniglot to EMNIST).

### [B13] Tian et al., 2020. Rethinking few-shot: a good embedding is all you need?
Y. Tian, Y. Wang, D. Krishnan, J. B. Tenenbaum, and P. Isola, "Rethinking few-shot image classification: A good embedding is all you need?," in *Proc. ECCV*, 2020.
- arXiv: 2003.11539
- PDF: `Tian2020_Rethinking_FewShot_Good_Embedding.pdf`
- Summary: A supervised or self-supervised embedding trained on all meta-training classes, followed by a linear classifier (logistic regression), outperforms state-of-the-art meta-learning on miniImageNet, tieredImageNet, CIFAR-FS and FC100. Self-distillation adds a further gain.
- Relevance: This justifies the thesis comparing frozen foundation-model features (DINOv2/CLIP) with a linear or nearest-neighbour head against a trained Siamese embedding. Embedding quality is the main factor in few-shot accuracy.
- Limitation: Natural-image benchmarks. It does not show whether generic features transfer to rare scripts.

---

## 3. Applications to characters, glyphs and historical scripts

### [B14] Li et al., 2020. Deep template matching for offline HCCR *(already in proposal)*
Z. Li, Y. Xiao, Q. Wu, M. Jin, and H. Lu, "Deep template matching for offline handwritten Chinese character recognition," *The Journal of Engineering*, vol. 2020, no. 4, pp. 120–124, 2020.
- DOI: 10.1049/joe.2019.0895 (open access) | arXiv preprint: 1811.06347 (2018, author list differs slightly: Li, Jin, Wu, Lu)
- PDF: `Li2020_Deep_Template_Matching_HCCR.pdf` (arXiv preprint)
- Summary: A Siamese network scores the similarity between a handwritten Chinese character and a printed **template** image, trained as binary classification. Pairing images with templates generates many training pairs. On ICDAR-2013 offline HCCR, the model generalises to character classes absent from training. Experiments vary the number of training classes and the sampling ratio.
- Relevance: This is the closest precedent for using rendered font templates as the one-shot support set for unseen Sinhala characters.
- Limitation: Short paper. Modern handwriting, not historical documents, and only a binary cross-entropy pair loss (no margin-based losses).

### [B15] Shaffi & Hajamohideen, 2021. Few-shot Tamil HCR with deep Siamese CNN
N. Shaffi and F. Hajamohideen, "Few-shot learning for Tamil handwritten character recognition using deep Siamese convolutional neural network," in *Applied Intelligence and Informatics (AII 2021)*, Communications in Computer and Information Science, Springer, 2021, pp. 204–215.
- DOI: 10.1007/978-3-030-82269-9_16
- PDF: no OA PDF
- Summary: Applies a deep Siamese CNN to few-shot recognition of Tamil handwritten characters. The authors also built the uTHCD Tamil database (156 classes, IEEE Access 2021). Bibliographic details verified via Crossref; the full text (results) could not be read.
- Relevance: The nearest regional neighbour to Sinhala: a South Indian Brahmi-derived script with similar curved, compound glyphs.
- Limitation: Paywalled, so results were not verified. Modern handwriting, not inscriptions.

### [B16] Cao et al., 2020. Zero-shot HCCR with hierarchical decomposition embedding
Z. Cao, J. Lu, S. Cui, and C. Zhang, "Zero-shot handwritten Chinese character recognition with hierarchical decomposition embedding," *Pattern Recognition*, vol. 107, art. 107488, Nov. 2020.
- DOI: 10.1016/j.patcog.2020.107488
- PDF: no OA PDF
- Summary: Encodes each character's radical/structure decomposition tree into a semantic vector (HDE). Images are mapped into that space and matched against embeddings, so characters never seen in training can be recognised. Reported as competitive in the standard setting and much better than prior methods in the zero-shot setting (abstract).
- Relevance: Shows zero-shot recognition through a compositional description. Sinhala glyphs can be described the same way, as a base consonant plus vowel diacritics (pili).
- Limitation: Needs a curated decomposition dictionary. Results quoted from the abstract only (paywalled).

### [B17] Chen, Li & Xue, 2021. Zero-shot CCR with stroke-level decomposition
J. Chen, B. Li, and X. Xue, "Zero-shot Chinese character recognition with stroke-level decomposition," in *Proc. IJCAI*, 2021, pp. 615–621.
- DOI: 10.24963/ijcai.2021/85 | arXiv: 2106.11613
- PDF: `Chen2021_ZeroShot_CCR_Stroke_Decomposition.pdf`
- Summary: Each character is decomposed into a sequence of five basic stroke types, which have no zero-shot gap. An encoder-decoder predicts the stroke sequence, and a matching step resolves the one-to-many mapping from stroke sequence to character by comparing against candidate character features. Evaluated on handwritten (HWDB/ICDAR2013), printed artistic and scene characters, outperforming prior methods in both character and radical zero-shot settings.
- Relevance: Decomposing into primitives that every character shares fits Sinhala's stroke and diacritic structure. The matching step is itself a metric-learning component.
- Limitation: Stroke-order annotations exist for Chinese but not for ancient Sinhala.

### [B18] Zeng et al., 2022. STAR: stroke- and radical-level zero-shot CCR
J. Zeng, R. Xu, Y. Wu, H. Li, and J. Lu, "STAR: Zero-shot Chinese character recognition with stroke- and radical-level decompositions," arXiv:2210.08490, 2022.
- arXiv: 2210.08490
- PDF: `Zeng2022_STAR_ZeroShot_CCR.pdf`
- Summary: Two encoder-decoder branches predict stroke and radical encodings, with a similarity loss that keeps the two branches consistent. At inference, a stroke screening module handles clear-cut cases and a feature matching module handles confusable ones. Outperforms prior methods on handwritten, printed artistic and street-view datasets, in both character and radical zero-shot settings.
- Relevance: Shows that combining decomposition levels with feature matching helps the confusable cases, the same problem posed by visually similar Sinhala letters.
- Limitation: arXiv preprint (the peer-reviewed venue was not verified). Relies on Chinese decomposition resources.

### [B19] Wang et al., 2022. Chinese character evolution via few-shot Siamese learning (oracle bone to regular script)
M. Wang, Y. Cai, L. Gao, R. Feng, Q. Jiao, X. Ma, and Y. Jia, "Study on the evolution of Chinese characters based on few-shot learning: From oracle bone inscriptions to regular script," *PLoS ONE*, vol. 17, no. 8, e0272974, 2022.
- DOI: 10.1371/journal.pone.0272974
- PDF: `Wang2022_Chinese_Character_Evolution_FewShot.pdf`
- Summary: Builds a dataset of characters across five script periods (oracle bone, bronze, seal, clerical/official, regular). Compares VGG16, ResNet and AlexNet as Siamese backbones for few-shot matching across periods. Best result: **F1 83.3%** and **accuracy 82.67%** (VGG16 Siamese).
- Relevance: The closest analogue to the thesis. Ancient inscribed characters are matched with a Siamese network, including matching across script eras (cf. matching ancient Brahmi-derived Sinhala forms to modern Sinhala).
- Limitation: Small dataset. Older backbones only; no comparison with metric losses or foundation models.

### [B20] Liu et al., 2022. One-shot ancient character recognition with Siamese similarity network
X. Liu, W. Gao, R. Li, Y. Xiong, X. Tang, and S. Chen, "One shot ancient character recognition with siamese similarity network," *Scientific Reports*, vol. 12, art. 14820, 2022.
- DOI: 10.1038/s41598-022-18986-z | PMC: PMC9436983
- PDF: open access at Nature/PMC, but automated download was refused (HTML returned). Read online.
- Summary: A Siamese similarity network for one-shot recognition of ancient (Chinese) characters, built to handle scarce data, class imbalance, varied glyph forms and open-set conditions. Contributions: a multi-scale fusion backbone, a new **soft similarity contrastive loss** to reduce overfitting, a **cumulative class prototype** to correct the bias of mean prototypes, and the ability to **reject unknown classes**. Reported to beat standard deep learning and classic one-shot methods.
- Relevance: Very strong match: ancient characters, one-shot recognition, a Siamese design with a contrastive-style loss, and open-set rejection, which matters for inscriptions that may contain characters not in the reference set.
- Limitation: Chinese ancient scripts only. No comparison against modern self-supervised foundation features.

### [B21] Elaraby, Barakat & Rezk, 2023. Novel Siamese network for few/zero-shot HCR *(already in proposal)*
N. Elaraby, S. Barakat, and A. Rezk, "A novel Siamese network for few/zero-shot handwritten character recognition tasks," *Computers, Materials & Continua*, vol. 74, no. 1, pp. 1837–1854, 2023.
- DOI: 10.32604/cmc.2023.032288
- PDF: `Elaraby2023_Siamese_FewZeroShot_HCR.pdf`
- Summary: A Siamese network whose twin branches are a pre-trained AlexNet (transfer learning), trained with **contrastive loss** instead of binary cross-entropy. On Chars74K (EnglishHnd), it reaches **85.6%** few-shot and **82%** zero-shot accuracy. Contrastive loss beat BCE (85.6% vs 83.3%), and the network beat traditional Siamese CNNs trained from scratch.
- Relevance: Directly supports the thesis's design choices (pre-trained backbone plus contrastive loss) and its few-shot/zero-shot split.
- Limitation: Latin characters only. AlexNet is an old backbone. Here "zero-shot" means unseen classes matched against reference samples, not semantic attributes.

### [B22] Zhao et al., 2022. FFD Augmentor: few-shot oracle character recognition from scratch
X. Zhao, S. Liu, Y. Wang, and Y. Fu, "FFD Augmentor: Towards few-shot oracle character recognition from scratch," in *Computer Vision – ACCV 2022*, LNCS vol. 13845, Springer, 2023, pp. 37–53.
- DOI: 10.1007/978-3-031-26348-4_3 | CVF open access: https://openaccess.thecvf.com/content/ACCV2022/html/Zhao_FFD_Augmentor_Towards_Few-Shot_Oracle_Character_Recognition_from_Scratch_ACCV_2022_paper.html
- PDF: open access on the CVF site, but automated download failed. Read online.
- Summary: Free-form deformation (FFD) augmentation that randomly warps oracle-bone glyphs. This lets few-shot models be trained from scratch on oracle characters, without a large related base dataset, and still beat models pre-trained on large datasets (abstract). Code is public (GitHub Hide-A-Pumpkin/FFDAugmentor).
- Relevance: Inscription-specific augmentation (warping that imitates carving and erosion variation) for a script with very few examples per class. Directly reusable for Sinhala.
- Limitation: Oracle-bone script only. Detailed numbers were not checked here.

### [B23] Liu et al., 2023. Open-set text recognition via label-to-prototype learning
C. Liu, C. Yang, H.-B. Qin, X. Zhu, C.-L. Liu, and X.-C. Yin, "Towards open-set text recognition via label-to-prototype learning," *Pattern Recognition*, 2023, DOI 10.1016/j.patcog.2022.109109 (DOI from a secondary index; volume not verified).
- arXiv: 2203.05179
- PDF: `Liu2023_OpenSet_Text_Label_to_Prototype.pdf`
- Summary: Defines open-set text recognition: spotting and recognising novel characters without retraining, with discovery of new characters in historical documents given as a motivation. A label-to-prototype function maps **font-rendered glyph templates** to class prototypes for seen and unseen characters, and an open-set predictor accepts or rejects samples. Evaluated on zero-shot, closed-set and open-set settings (Chinese/Japanese).
- Relevance: Strong precedent for building prototypes from rendered Unicode Sinhala fonts and for rejecting unknown glyphs.
- Limitation: Scene and document text, not inscriptions. Line-level recognition is more than the thesis needs.

### [B24] Gui et al., 2023. Zero-shot training-data generation with DDPM for HCCR
D. Gui, K. Chen, H. Ding, and Q. Huo, "Zero-shot generation of training data with denoising diffusion probabilistic model for handwritten Chinese character recognition," in *Document Analysis and Recognition – ICDAR 2023*, LNCS, Springer, 2023 (DOI 10.1007/978-3-031-41679-8_20; ICDAR venue inferred from the LNCS DOI).
- arXiv: 2305.15660
- PDF: `Gui2023_ZeroShot_Diffusion_HCCR.pdf`
- Summary: A diffusion model (DDPM), trained on handwritten samples of a subset of characters, converts **font-rendered glyphs** into realistic handwritten-style samples of unseen categories. Synthetic plus real data then trains a full-vocabulary recogniser. Evaluated on CASIA-HWDB (3,755 classes).
- Relevance: An alternative way to handle unseen characters: generate data from font templates instead of metric matching. A useful contrast or future-work direction for Sinhala.
- Limitation: Needs a sizeable handwritten training subset to learn the style mapping. Generative cost is high.

### [B25] Zhang et al., 2024. HierCode: hierarchical codebook for zero-shot Chinese text recognition
Y. Zhang, Y. Zhu, D. Peng, P. Zhang, Z. Yang, Z. Yang, C. Yao, and L. Jin, "HierCode: A lightweight hierarchical codebook for zero-shot Chinese text recognition," *Pattern Recognition*, 2024.
- DOI: 10.1016/j.patcog.2024.110963 | arXiv: 2403.13761
- PDF: `Zhang2024_HierCode_ZeroShot_Chinese.pdf`
- Summary: Replaces one-hot labels with multi-hot hierarchical binary-tree codes built from radicals and structures, with prototype learning. Out-of-vocabulary characters are recognised by similarity between visual features and codes. Evaluated on handwritten, scene, document, web and **ancient** text, with state-of-the-art zero-shot results and few parameters.
- Relevance: Shows that prototype/code similarity works for ancient text and scales to large character sets. A Sinhala analogue could encode consonant plus diacritic structure.
- Limitation: Built for Chinese radical hierarchies, and is a line-level text recogniser.

### [B26] Ahamed et al., 2024. Few-shot learning for Bangla handwritten characters (SynergiProtoNet)
M. Ahamed, R. B. Kabir, T. T. Dipto, M. A. Mushabbir, S. Ahmed, and M. H. Kabir, "Performance analysis of few-shot learning approaches for Bangla handwritten character and digit recognition," in *Proc. 6th Int. Conf. Sustainable Technologies for Industry 5.0 (STI)*, Dhaka, 2024.
- DOI: 10.1109/STI64222.2024.10951048 | arXiv: 2506.00447
- PDF: `Ahamed2024_FewShot_Bangla_Handwritten.pdf`
- Summary: Benchmarks few-shot methods on Bangla handwritten characters and digits (episodic training, 5-way for characters and 3-way for digits), using CMATERdb-family data. Proposes SynergiProtoNet, a hybrid prototypical network that combines clustering with a stronger embedding.
- Relevance: A recent prototypical-network benchmark on an Indic, Brahmi-derived script related to Sinhala. Useful as an evaluation template.
- Limitation: Small conference paper on modern handwriting, with a narrow N-way setting.

### [B27] Luo et al., 2026. Entropy-aware structural alignment for zero-shot HCCR
Q. Luo, T. Zeng, F. Li, H. Liu, R. Mao, and C. Kong, "Entropy-aware structural alignment for zero-shot handwritten Chinese character recognition," arXiv:2602.03913, 2026.
- arXiv: 2602.03913
- PDF: `Luo2026_Entropy_Aware_ZeroShot_HCCR.pdf`
- Summary: Zero-shot HCCR through radical semantics. An information-entropy prior up-weights discriminative radicals, a dual-view radical tree captures structure, and Top-K semantic feature fusion supports decoding. Builds on CLIP-style visual-semantic alignment.
- Relevance: The latest (2026) radical/visual-semantic zero-shot method, linking metric matching to vision-language alignment, which is one of the thesis's benchmark families.
- Limitation: Preprint, not yet peer-reviewed. Chinese-specific radical resources.

### [B28] Roman & Meyer, 2026. Contrastive-to-self-supervised script similarity learning
C. Roman and P. Meyer, "Contrastive-to-self-supervised: A two-stage framework for script similarity learning," arXiv:2603.06180, 2026.
- arXiv: 2603.06180
- PDF: `Roman2026_Contrastive_Script_Similarity.pdf`
- Summary: A teacher encoder is trained with contrastive loss on labelled invented alphabets (Omniglot). A student is then distilled onto historically attested scripts without labels, giving embeddings that hold up under glyph deformation. Evaluated by **20-way 1-shot** glyph retrieval and by script-level similarity ranking (NDCG@10) on Omniglot and a new Unicode-script dataset.
- Relevance: A very recent contrastive glyph-embedding method for historical scripts, with an evaluation protocol (20-way 1-shot retrieval) the thesis can copy. The Unicode dataset may include Sinhala and other Brahmic scripts.
- Limitation: Preprint. Clean rendered glyphs, not photographs of inscriptions.

### [B29] Souibgui et al., 2020/21. Few-shot approach for historical ciphered manuscript recognition
M. A. Souibgui, A. Fornés, Y. Kessentini, and C. Tudor, "A few-shot learning approach for historical ciphered manuscript recognition," in *Proc. 25th Int. Conf. Pattern Recognition (ICPR 2020)*, Milan, Italy, Jan. 2021.
- arXiv: 2009.12577
- PDF: `Souibgui2020_FewShot_Ciphered_Manuscript.pdf`
- Summary: Historical cipher manuscripts use a different invented alphabet in each document and have little annotation. Few-shot object detection finds the symbols of a given alphabet in a line image (from a few exemplars), and a decoding step turns similarity scores into a transcription. Trained on synthetic data, it handles unseen alphabets, and with a few labelled pages it beats unsupervised and supervised handwritten text recognition (HTR) baselines.
- Relevance: Historical-document precedent for exemplar-driven (one/few-shot) symbol recognition with unseen alphabets, and for synthetic pre-training. Its detect-then-match pipeline suits unsegmented inscription lines.
- Limitation: Pen-written ciphers on paper, not carved stone. Solves detection as well as recognition.

---

## Synthesis & gap

The foundations converge on one recipe: learn an embedding in which distance reflects glyph identity ([B1]–[B3], [B5], [B6]), then recognise new classes by comparing them with one or a few exemplars ([B8]–[B10]). Benchmark re-examinations ([B7], [B12], [B13]) show that the **quality of the embedding and fair evaluation matter more than the choice of loss or meta-learner**. Simple pre-trained embeddings with cosine or nearest-prototype heads are hard to beat, and complex meta-learners such as MAML [B11] fall behind under domain shift.

The character literature splits into two routes:
- **Exemplar/template matching.** Siamese networks or prototypes compare a query with printed templates or a few handwritten samples: [B14], [B15], [B19]–[B21], [B23], [B26], [B28].
- **Compositional zero-shot.** Radicals, strokes or codes describe characters never seen in training: [B16]–[B18], [B25], [B27]. Generating training data from font templates [B24] is a third option.

Work on ancient scripts ([B19], [B20], [B22]) shows Siamese/few-shot methods work on oracle-bone and seal scripts, but uses small datasets and old backbones. None of it compares against modern self-supervised (DINOv2) or vision-language (CLIP/VLM) features.

**Gap:** No published work applies metric or few-shot learning to **Sinhala or other Brahmi-derived inscription characters**. Tamil [B15] and Bangla [B26] cover modern handwriting only. No study of any ancient script compares a trained Siamese embedding fairly (in the [B7] sense) with frozen foundation-model features and VLMs under one N-way K-shot protocol that includes cross-domain and open-set conditions. The thesis fills this gap.

## Recommendation: loss and evaluation protocol

**Loss.**
- Train the main Siamese/embedding model with a **margin-based metric loss on a pre-trained backbone**. The default should be the **contrastive loss** [B2], which beat BCE for few-shot HCR in [B21] and is the basis of [B20] and [B28].
- Compare it with **triplet loss using semi-hard mining** [B5] and an **ArcFace-style angular-margin proxy loss** [B6], which is often the strongest and most stable option when each seen class has several samples.
- Keep Koch-style BCE [B3] as the historical baseline.
- Following [B7], use the same backbone, embedding size and tuning budget for every loss, tune on a validation split of *seen* classes, and report several random seeds.

**Few-shot evaluation protocol.**
- Split Sinhala character classes into disjoint **base (seen) and novel (unseen) classes**.
- Evaluate on **episodic N-way K-shot tasks**: 5-way and 20-way, 1-shot and 5-shot. Use at least 600 randomly sampled episodes and report mean accuracy with 95% confidence intervals [B8], [B9], [B12].
- Classify each query by nearest prototype (cosine or L2) [B9]. Report precision@1 / MAP@R for retrieval [B7].
- Add three settings:
  1. **Template one-shot / zero-shot:** the support image is a rendered Unicode Sinhala font glyph, not an inscription sample [B14], [B23].
  2. **Cross-domain:** pre-train on Omniglot or modern Sinhala handwriting, then test on inscriptions [B12].
  3. **Open-set rejection** of unknown glyphs [B20], [B23].
- Run the same episodes with frozen DINOv2/CLIP features plus a nearest-prototype or linear head as the "good embedding" baseline [B13]. Pretrain-then-fine-tune Baseline++ [B12] should be the CNN baseline.
