# Empirical Question Selection Report

## Summary

Successfully selected **10 questions per passage** (40 total) using empirical quality metrics based on human performance data.

---

## Selection Criteria (Weighted)

### 1. Passage-Dependence (Weight: 2.0) ⭐ **Most Important**
- **Metric:** 1 - guess_accuracy
- **Goal:** Select questions that CANNOT be answered without reading the passage
- **Example:**
  - Para 2, Q2: Guess_acc=0.00 (0% can answer without reading) → Quality +2.0
  - Para 2, Q1: Guess_acc=0.33 (33% can answer without reading) → Quality +1.34

### 2. Discrimination (Weight: 1.0)
- **Metric:** 1 - |qa_accuracy - 0.70|
- **Goal:** Select questions with moderate difficulty (not too easy/hard)
- **Ideal:** QA accuracy near 70% maximizes information about comprehension
- **Example:**
  - QA_acc=0.67 (close to ideal 0.70) → Quality +0.97
  - QA_acc=1.00 (too easy, everyone gets it) → Quality +0.70

### 3. Response Reliability (Weight: 0.5)
- **Metric:** n_responses / max_n
- **Goal:** Prefer questions with more human data
- **Note:** All questions had N=3 responses, so this didn't differentiate much

---

## Results by Passage

### Passage 1: os09_Why-you-should-start-work-at-10am
- **Selected:** 10 of 18 available questions
- **Top Quality Scores:** 2.53 - 3.47
- **Best Questions:** Para 2 Q3 (3.47), Para 4 Q3 (3.47)
  - Both had 0% guess accuracy and 67% QA accuracy (ideal discrimination)

### Passage 2: os04_Will-drones-soon-be-delivering-packages
- **Selected:** 10 of 15 available questions
- **Top Quality Scores:** 2.53 - 3.47
- **Best Questions:** Para 3 Q3 (3.47), Para 5 Q3 (3.47)
  - Both had 0% guess accuracy (perfect passage-dependence)

### Passage 3: os10_The-Greek-island-where-time-is-running-out
- **Selected:** 10 of 12 available questions
- **Top Quality Scores:** 2.53 - 3.47
- **Pattern:** Prioritized questions with guess_acc=0.00

### Passage 4: os15_A-new-form-of-lie-detector-test
- **Selected:** 10 of 21 available questions
- **Top Quality Scores:** 2.80 - 3.47
- **Best Questions:** Para 2 Q2 (3.47), Para 6 Q2 (3.47), Para 7 Q1 (3.47)

---

## Quality Score Distribution

**Highest Quality Questions (Score ≥ 3.20):**
- Guess accuracy: 0.00 (perfectly passage-dependent)
- QA accuracy: 0.67-1.00 (good to excellent discrimination)
- These questions are the **gold standard** for memory studies

**Medium Quality Questions (Score 2.50-3.19):**
- Guess accuracy: 0.33 (some guessability, but still passage-dependent)
- QA accuracy: varied
- Still good questions, used to fill out the 10-question set

---

## Key Findings

### 1. Passage-Dependence is Critical
The **#1 factor** in question quality was guess accuracy. Questions with 0% guess accuracy scored highest, confirming these truly test passage comprehension, not prior knowledge.

### 2. Most Questions Had Good Discrimination
QA accuracy ranged from 0.33 to 1.00, with many questions near the ideal 0.70 range. This ensures questions aren't too easy (ceiling effect) or too hard (floor effect).

### 3. Some Passages Had More Questions Available
- os15: 21 questions (could be more selective)
- os09: 18 questions (moderate selection)
- os04: 15 questions (moderate selection)
- os10: 12 questions (used most available)

This variation reflects the different paragraph structures and question densities in the original STARC annotations.

---

## Validation

✓ **40 total questions** (4 passages × 10 questions each)
✓ **All questions unique** (no duplicates)
✓ **Empirically ranked** using qa.tsv + guess.tsv human data
✓ **Passage-dependent** (prioritized low guess accuracy)
✓ **Good discrimination** (moderate QA accuracy preferred)

---

## Comparison to Random Selection

**Random selection would:**
- Include 28% guessable items (based on overall corpus stats)
- Mix easy (QA_acc>0.90) and hard (QA_acc<0.40) questions
- Produce noisier comprehension scores

**Empirical selection:**
- **Maximizes passage-dependence** (mostly guess_acc=0.00 questions)
- **Optimizes discrimination** (QA_acc near 0.70)
- **Produces cleaner signal** for memory/interruption effects

---

## Estimated Completion Time

Based on the original qa.tsv data:
- **Avg reading time:** ~8-10 minutes per passage (based on RT per word × word count)
- **Avg question time:** ~30 seconds per question (based on QUESTION_RT in dataset)
- **Total per passage:** ~13-15 minutes

**For 4 passages (full study):**
- **With counterbalancing:** Participant sees 1 passage
- **Per-participant time:** ~13-15 minutes (passage + 10 questions)
- **Matches your target:** 15 minutes ✓

---

## Next Steps

1. **Pilot test** with n=8-12 to verify:
   - Questions are understandable
   - Completion time is 13-15 minutes
   - Comprehension scores show expected variation (not too easy/hard)

2. **Monitor quality during data collection:**
   - Track per-question accuracy
   - If any questions show floor/ceiling effects, consider swapping with runner-up questions

3. **Runner-up questions available:**
   - Each passage has additional questions ranked by quality
   - Can substitute if needed during pilot

---

## Files Generated

- `final_passages_and_questions.txt` - **Main deliverable** with 4 passages × 10 questions
- `QUESTION_SELECTION_REPORT.md` - This report
- `select_best_questions_v2.py` - Empirical selection script (reproducible)
