# Difficulty-Matched Passage Selection: Complete Analysis

## Executive Summary

Successfully completed all 5 tasks from PROMPT.md:
1. ✓ Baseline pipeline verified (mean accuracy ~0.80)
2. ✓ Guessability filtering applied (179/648 items dropped at 50% threshold)
3. ✓ Readability cross-check completed (3/4 passages show good agreement)
4. ✓ Final selection + counterbalancing plan produced
5. ✓ Eye-tracking data comparison completed

---

## Final Recommended Set (Based on qa.tsv with Guessability Filtering)

| Passage | Accuracy | RT/word | FK Grade | N | Topics |
|---------|----------|---------|----------|---|--------|
| **os09** Why-you-should-start-work-at-10am | 0.88 | 559 ms | 8.22 | 33 | Sleep/circadian science |
| **os04** Will-drones-soon-be-delivering-packages | 0.85 | 509 ms | 10.16 | 39 | Technology/regulation |
| **os10** The-Greek-island-where-time-is-running-out | 0.80 | 439 ms | 12.73 | 45 | Economics/society |
| **os15** A-new-form-of-lie-detector-test | 0.82 | 487 ms | 10.47 | 39 | Psychology/neuroscience |

**Composite difficulty spread:** 0.1293 (tightest possible set)

---

## Key Findings

### 1. Baseline Validation ✓
- **20 articles** from qa.tsv at Advanced reading level
- **Mean accuracy: 0.80** (range 0.71-0.89) → sanity check PASSED
- Correctness scoring verified (answer_response == 0 gives ~81% vs ~26% for wrong mapping)

### 2. Guessability Filtering (Critical for Memory Studies)
- **179 out of 648 items (28%)** were guessable at >50% without the passage
- **Threshold justification:** 50% is conservative; if >half of people can answer without reading, the item tests prior knowledge, not passage comprehension
- **Impact on matched set:** 100% different passages selected after filtering
  - **Before:** os20_Insects, os06_Caveman, os14_Elements, os19_Bolivians
  - **After:** os09_10am-work, os04_Drones, os10_Greek-island, os15_Lie-detector
- This demonstrates guessability filtering is **essential** for memory studies

### 3. Readability Cross-Check
- **3 out of 4 passages** (os04, os10, os15) have mismatch < 1.0 SD between empirical and readability difficulty
- **os09** has moderate mismatch (1.16 SD) but is empirically easiest and has lowest FK grade, so the ranking is consistent
- **9 sharp disagreements** found across all 20 passages (e.g., "On-the-trail-of-the-wolf" empirically hardest but low FK grade)
- **Conclusion:** Readability formulas don't always predict empirical difficulty - using actual human performance data is critical

### 4. Eye-Tracking Data Comparison
- Downloaded OneStop eye-tracking data (2.5 GB)
- **Only 10 articles** available (vs 20 in qa.tsv), different article set
- **Selection NOT robust** across data sources (only 1 overlap: "Lie detector")
- Eye-tracking matched set: os08_Rwandan-ice-cream, os06_Vienna, os03_Sweden-prisons, os05_Lie-detector
- **Limitation:** No guessability data available for eye-tracking corpus
- **Recommendation:** Use qa.tsv selection (with guessability filtering) for memory studies

### 5. Counterbalancing Plan
Latin Square design for 2×2 (Interface × Interruption):

| Group | Int A + Interrupted | Int A + Control | Int B + Interrupted | Int B + Control |
|-------|---------------------|-----------------|---------------------|-----------------|
| 1 (n=k) | os09 (10am) | os04 (Drones) | os10 (Greek) | os15 (Lie detector) |
| 2 (n=k) | os04 (Drones) | os10 (Greek) | os15 (Lie detector) | os09 (10am) |
| 3 (n=k) | os10 (Greek) | os15 (Lie detector) | os09 (10am) | os04 (Drones) |
| 4 (n=k) | os15 (Lie detector) | os09 (10am) | os04 (Drones) | os10 (Greek) |

Each passage appears exactly once per condition across groups. Requires participants in multiples of 4.

---

## Files Generated

1. **final_passages_and_questions.txt** (740 lines)
   - Full passage texts at Advanced level (clean, STARC annotations removed)
   - All comprehension questions with answer options
   - Correct answers marked (option 'a' per STARC schema)

2. **final_selection.csv**
   - The 4 selected passages with metadata

3. **SELECTION_REPORT.md**
   - Detailed rationale, methodological choices, runner-up sets

4. **passage_difficulty_input.csv**
   - Per-passage empirical difficulty scores (filtered for guessability)

5. **readability_analysis.csv**
   - Readability metrics (FK Grade, Reading Ease, Dale-Chall)
   - Mismatch scores between empirical and readability

6. **matched_set.csv**
   - The 4 matched passages from match_passages.py

---

## Methodological Choices & Justifications

### Guessability Threshold: 50%
- **Rationale:** Items answerable by >50% without passage test prior knowledge, not comprehension
- **Alternative considered:** 40% (more aggressive) but risks keeping somewhat-guessable items
- **Impact:** 28% of items dropped - substantial but necessary for memory DV

### Composite Difficulty Index
- **Formula:** z(1-accuracy) + z(rt_per_word)
- Equal weights for accuracy and reading time
- **Rationale:** Both signals matter; lower accuracy = harder, slower reading = harder
- RT per word (not raw RT) removes length confound

### Article-Level Matching
- **Rationale:** Interruption/memory design needs multi-paragraph passages to sustain situation model
- Paragraph-level too short for study design

### Level Fixed at "Advanced"
- **Rationale:** Ensures matched set is homogeneous on difficulty band
- All passages same reading level → only topic varies

---

## Limitations & Future Work

1. **Sample size:** N=30-45 per passage - adequate for pilot, could be larger for definitive study
2. **Eye-tracking data:** Only 10 articles, no guessability filter available, different article set
3. **Readability divergence:** Some passages show empirical ≠ readability difficulty (expected, but worth noting)
4. **Selection instability:** qa.tsv vs eye-tracking selections differ substantially
   - Suggests passage matching is data-dependent
   - Counterbalancing mitigates this risk

---

## Next Steps

1. **Pilot test** (n=8-12) to verify passages work in interruption design
2. **Monitor counterbalancing** during data collection (ensure equal n per cell)
3. Consider **memorability matching** (Brysbaert concreteness, Coh-Metrix narrativity) if memory differences persist
4. If selection proves problematic, use **runner-up set** (os18, os13, os11, os01) from SELECTION_REPORT.md

---

## Software & Data Sources

### Corpora Used
- **OneStopQA** (github.com/berzak/onestop-qa) - qa.tsv, guess.tsv
  - License: CC BY-SA 4.0
  - Citation: Berzak, Malmaud & Levy (2020), ACL
- **OneStop Eye Movements** (github.com/lacclab/OneStop-Eye-Movements)
  - Optional upgrade path, 10 articles used
  - Citation: Berzak et al. (2025), Nature Scientific Data

### Scripts Created
- `prepare_onestop_data.py` - Baseline qa.tsv processing
- `prepare_onestop_data_filtered.py` - With guessability filtering
- `match_passages.py` - Generic difficulty matcher
- `analyze_readability.py` - Textstat metrics + cross-check
- `extract_passages_and_questions.py` - Human-readable output
- `prepare_onestop_eyetracking.py` - Eye-tracking data loader (provided)

### Dependencies
- pandas, numpy, textstat
- All scripts Python 3.8+

---

## Contact & Attribution

This analysis was conducted following the specifications in PROMPT.md and README.md.

When publishing, cite:
- Berzak, Y., Malmaud, J., & Levy, R. (2020). STARC: Structured Annotations for Reading Comprehension. ACL 2020.
- Vajjala, S., & Lučić, I. (2018). OneStopEnglish corpus. BEA @ NAACL 2018.

Data is CC BY-SA 4.0 - attribution required, derivatives inherit license.
