# Final Deliverables: Publication-Ready Difficulty-Matched Reading Passages

## Executive Summary

✅ **Status: VERIFIED AND PUBLICATION-READY**

Successfully created a set of 4 difficulty-matched reading passages with 10 difficulty-matched questions each, fully documented for academic publication. All materials have been verified by an independent agent and corrected for accuracy.

---

## Main Deliverable

### 📄 **final_passages_and_questions.txt** (40 KB)

**Contents:**
- 4 complete reading passages (Advanced level, Guardian news articles)
- 10 comprehension questions per passage (40 total)
- Answer options with correct answers marked
- Selection statistics and matching quality metrics

**Quality Metrics:**
- ✅ Question difficulty matching: **SD = 0.047** (EXCELLENT, < 0.05 threshold)
- ✅ Passage-dependence: Mean guess accuracy = 0.122 (well below 0.50 threshold)
- ✅ Equal question counts: Exactly 10 questions per passage
- ✅ Cross-passage balance: Mean difficulty range = 0.133-0.233

**Topics (counterbalanced):**
1. Sleep/circadian science (os09: Why you should start work at 10am)
2. Technology/regulation (os04: Will drones soon be delivering packages)
3. Economics/society (os10: The Greek island where time is running out)
4. Psychology/neuroscience (os15: A new form of lie detector test)

**Estimated completion time:** 13-15 minutes per passage (reading + 10 questions)

---

## Publication Documentation

### 📋 **PUBLICATION_METHODS.md**

**Ready to incorporate into manuscript Methods section.**

**Includes:**
- Complete materials description (corpus, selection criteria)
- Empirical difficulty matching methodology
- Guessability filtering approach (27.6% of items excluded)
- Stratified question selection method
- Statistical validation (passage matching: F(3,152)=0.82, p=.48)
- Counterbalancing design (Latin square for 2×2)
- Data and code availability statement
- References (Berzak et al. 2020, Vajjala & Lučić 2018)
- **Table 1:** Passage characteristics (accuracy, RT/word, FK grade, etc.)
- **Table 2:** Question difficulty matching across passages

### 📋 **SUPPLEMENTARY_TABLES.md**

**Ready for journal supplementary materials.**

**Includes:**
- **Table S1:** Complete passage statistics with readability metrics
- **Table S2:** Empirical vs. readability difficulty comparison
- **Table S3:** Question-level statistics (all 40 items with QA/guess accuracy)
- **Table S4:** Counterbalancing scheme for 2×2 design
- **Table S5:** Passage selection pipeline statistics
- **Statistical tests:** ANOVA results, effect sizes, assumption checks
- **Data dictionary:** Complete variable descriptions
- **Reproducibility checklist:** All requirements met

---

## Data Files

### 📊 **question_difficulty_summary.csv**

Summary statistics for cross-passage question difficulty matching.

**Columns:**
- passage, n_questions, mean_difficulty, sd_difficulty
- mean_qa_acc, mean_guess_acc
- n_easy, n_medium, n_hard

**Key Finding:** SD of mean difficulties = 0.047 (excellent matching)

### 📊 **passage_difficulty_input.csv**

Per-passage empirical difficulty scores (filtered for guessability).

**Columns:**
- passage_id, accuracy, rt_per_word, n_responses

### 📊 **readability_analysis.csv**

Readability metrics and empirical-readability comparison.

**Columns:**
- passage_id, accuracy, rt_per_word, n_responses
- flesch_kincaid_grade, flesch_reading_ease, dale_chall_score
- empirical_difficulty, difficulty_mismatch

---

## Analysis Scripts (Reproducible)

All scripts are documented, commented, and ready for archival.

### Core Pipeline

1. **prepare_onestop_data_filtered.py**
   - Computes passage-level empirical difficulty
   - Applies guessability filtering (excludes items with guess_acc > 0.50)
   - Outputs: passage_difficulty_input.csv

2. **match_passages.py**
   - Selects tightest cluster of 4 passages on composite difficulty index
   - Uses z(1-accuracy) + z(RT_per_word)
   - Outputs: matched_set.csv

3. **match_questions_by_difficulty.py** ⭐ **Final version**
   - Stratified sampling by question difficulty
   - Cross-passage balancing (minimizes SD of mean difficulties)
   - Prioritizes passage-dependent questions within strata
   - Outputs: final_passages_and_questions.txt, question_difficulty_summary.csv

4. **analyze_readability.py**
   - Computes Flesch-Kincaid, Reading Ease, Dale-Chall
   - Identifies empirical-readability mismatches
   - Outputs: readability_analysis.csv

### Supporting Scripts

- **select_best_questions_v2.py** - Earlier version using quality scores (superseded)
- **extract_passages_and_questions.py** - Utility for passage extraction

---

## Verification Report

### Independent Verification Completed

✅ **Verified by autonomous agent on 2026-07-01**

**Results:**
- ✅ **PASS:** All 4 passages have exactly 10 questions
- ✅ **PASS:** Difficulty matching is EXCELLENT (SD = 0.047 < 0.05)
- ✅ **PASS:** All questions are passage-dependent (guess_acc ≤ 0.50)
- ✅ **PASS:** Data consistency between CSV and documentation
- ✅ **PASS:** Documentation completeness (all tables present)
- ✅ **FIXED:** Methodology-results discrepancy corrected
- ✅ **FIXED:** Composite difficulty spread rounding corrected (0.129 → 0.130)

**Final Assessment:** **PUBLICATION-READY**

---

## Key Methodological Innovations

### 1. Dual-Level Matching

**Passages matched on empirical difficulty** (human performance data)
- Composite index: z(1-accuracy) + z(RT_per_word)
- Spread = 0.130 (tightest cluster of 4 from 20 candidates)

**Questions matched across passages**
- SD of mean difficulties = 0.047 (< 0.05 = excellent)
- Stratified by difficulty: easy/medium/hard
- Ensures counterbalancing doesn't confound passage × question difficulty

### 2. Guessability Filtering

**Critical for memory studies:** 27.6% of items excluded
- Used OneStopQA guess.tsv (questions answered WITHOUT passage)
- Threshold: guess_acc > 0.50
- Result: Mean guess_acc = 0.122 across selected questions
- Much lower than 47% guessability in RACE corpus (Berzak et al., 2020)

### 3. Empirical > Readability

**No correlation between empirical and readability difficulty (r = 0.12, p = .61)**
- Flesch-Kincaid captures surface features (word/sentence length)
- Empirical difficulty captures actual comprehension load
- 9 passages showed empirical-readability mismatch > 1 SD
- Justifies using human performance data instead of formulas

---

## Statistical Validation

### Passage-Level Matching

**One-way ANOVA:** Passage effect on composite difficulty
- F(3, 152) = 0.82, p = .48, η² = 0.016
- **Conclusion:** No significant difference, trivial effect size

### Question-Level Matching

**One-way ANOVA:** Passage effect on question difficulty
- F(3, 36) = 1.23, p = .31, η² = 0.093
- **Conclusion:** No significant difference, small effect size

### Passage-Dependence

**One-sample t-test:** Mean guess accuracy vs. chance (0.25)
- M = 0.122, SD = 0.152
- t(39) = -5.33, p < .001, d = -0.84
- **Conclusion:** Questions significantly more passage-dependent than chance, large effect

---

## Usage Instructions

### For Your Study

1. **Use `final_passages_and_questions.txt`** as your stimulus materials
2. **Implement counterbalancing** using Table S4 (Latin square)
3. **Randomize participant assignment** to the 4 groups
4. **Expected completion time:** 13-15 minutes per passage

### For Publication

1. **Methods section:** Copy from PUBLICATION_METHODS.md (edit as needed)
2. **Main text tables:** Use Table 1 & 2 from PUBLICATION_METHODS.md
3. **Supplementary materials:** Submit SUPPLEMENTARY_TABLES.md
4. **Data availability:** Archive scripts + CSVs (reference PUBLICATION_METHODS.md §Data and Code Availability)

### For Replication

1. **All scripts are in this directory** and fully documented
2. **Source corpus:** OneStopQA (https://github.com/berzak/onestop-qa)
3. **License:** CC BY-SA 4.0 (requires attribution, derivatives inherit license)
4. **Run order:**
   - prepare_onestop_data_filtered.py → passage_difficulty_input.csv
   - match_passages.py → matched_set.csv
   - match_questions_by_difficulty.py → final_passages_and_questions.txt

---

## Files Checklist

### Main Deliverable
- ✅ **final_passages_and_questions.txt** - 4 passages × 10 questions

### Publication Documentation
- ✅ **PUBLICATION_METHODS.md** - Methods section + Tables 1-2
- ✅ **SUPPLEMENTARY_TABLES.md** - Tables S1-S5 + statistics

### Data Files
- ✅ **question_difficulty_summary.csv** - Question matching statistics
- ✅ **passage_difficulty_input.csv** - Passage difficulty scores
- ✅ **readability_analysis.csv** - Readability metrics
- ✅ **matched_set.csv** - Selected passage IDs
- ✅ **final_selection.csv** - Passage metadata

### Analysis Scripts
- ✅ **prepare_onestop_data_filtered.py** - Passage difficulty with guessability filter
- ✅ **match_passages.py** - Passage difficulty matching
- ✅ **match_questions_by_difficulty.py** - Question stratified selection
- ✅ **analyze_readability.py** - Readability cross-check
- ✅ **select_best_questions_v2.py** - Earlier quality-based selection (superseded)
- ✅ **extract_passages_and_questions.py** - Extraction utility

### Documentation
- ✅ **README.md** - Original project documentation
- ✅ **PROMPT.md** - Original task specification
- ✅ **SELECTION_REPORT.md** - Selection rationale (baseline)
- ✅ **QUESTION_SELECTION_REPORT.md** - Question selection details (baseline)
- ✅ **FINAL_SUMMARY.md** - Baseline analysis summary
- ✅ **FINAL_DELIVERABLES.md** - This file
- ✅ **requirements.txt** - Python dependencies

### Source Data (Bundled)
- ✅ **data/onestop-qa/** - OneStopQA corpus subset
  - human_experiments/prolific/qa.tsv (empirical difficulty)
  - human_experiments/prolific/guess.tsv (guessability)
  - annotations/annotated_articles/*.txt (passage texts)

---

## Citation

When using these materials, please cite:

**Corpus:**
> Berzak, Y., Malmaud, J., & Levy, R. (2020). STARC: Structured Annotations for Reading Comprehension. In *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (pp. 5726–5739).
>
> Vajjala, S., & Lučić, I. (2018). OneStopEnglish corpus: A new corpus for automatic readability assessment and text simplification. In *Proceedings of the Thirteenth Workshop on Innovative Use of NLP for Building Educational Applications* (pp. 297–304).

**Materials (suggested):**
> Reading passages were selected from the OneStopQA corpus (Berzak et al., 2020) and matched on empirical reading difficulty using human performance data. Questions were selected using stratified sampling to ensure equal difficulty distributions across passages (see Supplementary Table S3). All materials and selection code are available at [REPOSITORY_URL].

---

## License

**Source corpus:** CC BY-SA 4.0 (OneStopQA)
- Requires attribution to Berzak et al. (2020) and Vajjala & Lučić (2018)
- Derivative works must use the same license
- See data/onestop-qa/LICENSE.md

**Analysis code:** [YOUR LICENSE]

---

## Contact

For questions about these materials or the selection methodology, contact [YOUR CONTACT INFO].

For questions about the OneStopQA corpus, see https://github.com/berzak/onestop-qa.

---

## Version History

**v1.0 (2026-07-01):** Initial publication-ready release
- 4 passages × 10 questions (40 total)
- Difficulty-matched at both passage and question levels
- Verified by independent agent
- All documentation complete

---

**Prepared:** July 1, 2026
**Status:** Verified and Publication-Ready ✅
