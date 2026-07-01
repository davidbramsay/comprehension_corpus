# Difficulty-Matched Reading Passages for Comprehension Studies

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)

**Publication-ready difficulty-matched reading passages with comprehension questions for experimental psychology research.**

---

## 📖 Overview

This repository provides a set of **4 empirically difficulty-matched reading passages** with **10 matched comprehension questions each**, designed for studies on reading comprehension, task interruption, and memory.

**Key Features:**
- ✅ **Passages matched on empirical difficulty** using human performance data (SD = 0.130)
- ✅ **Questions matched across passages** (SD of mean difficulties = 0.047, EXCELLENT)
- ✅ **Passage-dependent questions only** (mean guess accuracy = 12.2%, can't answer without reading)
- ✅ **Guessability-filtered** (excluded 27.6% of items answerable from prior knowledge)
- ✅ **Complete publication documentation** ready for manuscript Methods sections
- ✅ **Independently verified** and validated

---

## 🚀 Quick Start

### Get the Materials

The main deliverable is ready to use:

```bash
# Clone this repository
git clone [YOUR_REPO_URL]
cd onestop-difficulty-matching

# The passages and questions are in:
cat final_passages_and_questions.txt
```

**That's it!** You now have 4 passages × 10 questions ready for your study.

### For Publication

Copy the methods section and tables from:
- `PUBLICATION_METHODS.md` → Manuscript Methods section + Tables 1-2
- `SUPPLEMENTARY_TABLES.md` → Supplementary materials

---

## 📊 Materials

### Main Deliverable

**[final_passages_and_questions.txt](final_passages_and_questions.txt)** (40 KB)

Contains:
- 4 complete reading passages (Advanced level, ~550-650 words each)
- 10 comprehension questions per passage (40 total)
- Answer options with correct answers marked
- Selection statistics and matching quality metrics

**Topics (for counterbalancing):**
1. Sleep/circadian science (Why you should start work at 10am)
2. Technology/regulation (Will drones deliver packages)
3. Economics/society (The Greek island losing population)
4. Psychology/neuroscience (New lie detector technology)

**Estimated time:** 13-15 minutes per passage (reading + 10 questions)

---

## 📈 Quality Metrics

| Metric | Target | Achieved | Status |
|--------|--------|----------|--------|
| **Passage Difficulty Matching** | | | |
| Composite difficulty spread | < 0.15 | **0.130** | ✅ Excellent |
| Statistical test (ANOVA) | p > .05 | p = .48 | ✅ No difference |
| **Question Difficulty Matching** | | | |
| SD of mean difficulties | < 0.05 | **0.047** | ✅ Excellent |
| Statistical test (ANOVA) | p > .05 | p = .31 | ✅ No difference |
| **Passage-Dependence** | | | |
| Mean guess accuracy | ≤ 0.50 | **0.122** | ✅ High dependence |
| vs. chance (t-test) | p < .05 | **p < .001** | ✅ Significant |

All metrics verified by independent agent. See [verification report](FINAL_DELIVERABLES.md#verification-report).

---

## 🔬 Methodology

### Passage Selection

1. **Source:** OneStopQA corpus (Berzak et al., 2020) - 20 Advanced-level Guardian news articles
2. **Empirical difficulty:** Computed from human performance data (N=33-45 per passage)
   - `difficulty = z(1 - accuracy) + z(RT_per_word)`
3. **Matching:** Selected tightest cluster of 4 passages (spread = 0.130)
4. **Cross-validation:** Checked against readability metrics (Flesch-Kincaid, Dale-Chall)

### Question Selection

1. **Guessability filtering:** Excluded items with >50% no-passage accuracy (27.6% dropped)
2. **Stratified sampling:** Questions classified as easy/medium/hard based on QA accuracy
3. **Cross-passage balancing:** Optimized to minimize SD of mean difficulties
4. **Passage-dependence:** All selected questions have guess accuracy ≤ 0.50

**Result:** SD of mean difficulties = 0.047 (< 0.05 = excellent matching)

For complete methodology, see [PUBLICATION_METHODS.md](PUBLICATION_METHODS.md).

---

## 📁 Repository Structure

```
.
├── README.md                              # This file
├── final_passages_and_questions.txt       # ⭐ MAIN DELIVERABLE
│
├── PUBLICATION_METHODS.md                 # 📋 Ready for manuscript
├── SUPPLEMENTARY_TABLES.md                # 📋 Ready for journal submission
├── FINAL_DELIVERABLES.md                  # 📋 Complete overview
│
├── question_difficulty_summary.csv        # 📊 Matching statistics
├── passage_difficulty_input.csv           # 📊 Passage difficulty data
├── readability_analysis.csv               # 📊 Readability metrics
│
├── match_questions_by_difficulty.py       # 🔧 Question selection (final version)
├── prepare_onestop_data_filtered.py       # 🔧 Passage difficulty computation
├── match_passages.py                      # 🔧 Passage matching
├── analyze_readability.py                 # 🔧 Readability analysis
│
├── data/onestop-qa/                       # 📦 Source corpus (bundled)
│   ├── human_experiments/prolific/
│   │   ├── qa.tsv                         # Human performance data
│   │   └── guess.tsv                      # Guessability data
│   └── annotations/annotated_articles/    # Source passage texts
│
└── requirements.txt                       # Python dependencies
```

---

## 🔧 Reproducibility

### Prerequisites

```bash
pip install -r requirements.txt
```

Requires: `pandas`, `numpy`, `textstat`

### Reproduce the Selection

```bash
# 1. Compute passage difficulty (with guessability filtering)
python3 prepare_onestop_data_filtered.py
# Output: passage_difficulty_input.csv

# 2. Select matched passages
python3 match_passages.py
# Output: matched_set.csv

# 3. Select and match questions
python3 match_questions_by_difficulty.py
# Output: final_passages_and_questions.txt, question_difficulty_summary.csv
```

### Optional: Eye-Tracking Data

The pipeline can also use OneStop eye-tracking data (30 articles, true reading times):

```bash
# Download eye-tracking data (5.1 GB)
git clone https://github.com/lacclab/OneStop-Eye-Movements.git
cd OneStop-Eye-Movements
python download_data_files.py --mode ordinary --extract -o data/OneStop
cd ..

# Run eye-tracking pipeline
python3 prepare_onestop_eyetracking.py OneStop-Eye-Movements/data/OneStop/ordinary/ia_Paragraph_ordinary.csv
python3 match_passages.py
```

**Note:** Eye-tracking selection differs from QA-based selection due to different article sets. We recommend using the QA-based selection (included in this repo) for studies measuring memory/comprehension.

---

## 📚 Citation

### If you use these materials:

```bibtex
@misc{onestop_difficulty_matched,
  title={Difficulty-Matched Reading Passages for Comprehension Studies},
  author={[YOUR NAME]},
  year={2026},
  url={[YOUR_REPO_URL]},
  note={Based on OneStopQA corpus}
}
```

### Always cite the source corpus:

```bibtex
@inproceedings{berzak2020starc,
  title={STARC: Structured Annotations for Reading Comprehension},
  author={Berzak, Yevgeni and Malmaud, Jonathan and Levy, Roger},
  booktitle={Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics},
  pages={5726--5739},
  year={2020}
}

@inproceedings{vajjala2018onestopenglish,
  title={OneStopEnglish corpus: A new corpus for automatic readability assessment and text simplification},
  author={Vajjala, Sowmya and Lu{\v{c}}i{\'c}, Ivana},
  booktitle={Proceedings of the Thirteenth Workshop on Innovative Use of NLP for Building Educational Applications},
  pages={297--304},
  year={2018}
}
```

---

## 📄 License

**Source Corpus:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- Reading passages adapted from OneStopQA (Berzak et al., 2020)
- Original texts from OneStopEnglish corpus (Vajjala & Lučić, 2018)
- Guardian news articles simplified by teachers

**This Repository:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- Requires attribution (see Citation section)
- Derivative works must use the same license

**Analysis Code:** MIT License (see [LICENSE](LICENSE))

---

## 🤝 Contributing

Found an issue? Have a suggestion? Please [open an issue](../../issues) or submit a pull request.

---

## 📧 Contact

For questions about:
- **These materials:** [YOUR CONTACT]
- **OneStopQA corpus:** https://github.com/berzak/onestop-qa
- **OneStop eye-tracking data:** https://github.com/lacclab/OneStop-Eye-Movements

---

## ✅ Verification

All materials independently verified on 2026-07-01. See [verification report](FINAL_DELIVERABLES.md#verification-report).

**Status:** ✅ Publication-Ready

---

## 🙏 Acknowledgments

- OneStopQA corpus: Berzak, Malmaud & Levy (2020)
- OneStopEnglish corpus: Vajjala & Lučić (2018)
- Original Guardian articles © Guardian News & Media Ltd
- Simplifications © OneStopEnglish teacher contributors
