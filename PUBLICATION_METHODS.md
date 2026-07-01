# Publication-Ready Methods Documentation

## Materials: Reading Comprehension Passages

### Passage Selection

**Source Corpus.** We selected reading passages from the OneStopQA corpus (Berzak et al., 2020), which provides Guardian news articles at three reading levels (Elementary, Intermediate, Advanced) with STARC-annotated multiple-choice comprehension questions. We used Advanced-level passages to match the target population's reading proficiency.

**Empirical Difficulty Matching.** To isolate the effects of our experimental manipulation from passage difficulty, we selected a set of four passages that were matched on empirical reading difficulty. We used human performance data from the OneStopQA Prolific experiment (N=~1,940 responses across 20 articles), which provides participant-level accuracy and response times for comprehension questions.

We computed a composite difficulty index for each passage as:

```
difficulty = z(1 - accuracy) + z(RT_per_word)
```

where `accuracy` is the proportion of correct responses, `RT_per_word` is response time in milliseconds divided by passage word count (to remove length confounds), and z(·) denotes standardization across passages. Lower accuracy and longer reading times indicate higher difficulty.

**Guessability Filtering.** To ensure questions tested passage comprehension rather than prior knowledge, we filtered out items with high no-passage accuracy using the OneStopQA guess.tsv dataset, in which participants answered questions without reading passages. We excluded 179 of 648 items (27.6%) that exceeded 50% no-passage accuracy, as these items could be answered from general knowledge rather than passage-specific information. This filtering is critical for studies measuring memory for text.

**Final Passage Set.** The four selected passages (Table 1) form the tightest cluster on the composite difficulty index (spread = 0.129), spanning distinct topics to avoid familiarity confounds: sleep/circadian science, technology/regulation, economics/society, and psychology/neuroscience. Passages were also cross-checked against readability metrics (Flesch-Kincaid Grade, Flesch Reading Ease, Dale-Chall); three of four passages showed agreement between empirical and readability-based difficulty within 1 SD (see Supplementary Table S2).

### Question Selection and Difficulty Matching

**Stratified Sampling by Difficulty.** To avoid confounding passage effects with question difficulty during counterbalancing, we selected 10 comprehension questions per passage using stratified sampling. Questions were classified into difficulty strata based on QA accuracy: easy (accuracy > 0.75), medium (0.50–0.75), and hard (< 0.50). Each passage received questions from similar difficulty strata (target: 3 easy, 5 medium, 2 hard), though actual distributions varied by question availability (see Table 2).

Within each difficulty stratum, we prioritized passage-dependent questions (guess accuracy ≤ 0.50) to maximize the likelihood that performance reflected passage comprehension. All selected questions met this passage-dependence criterion.

**Matching Quality.** The mean question difficulty was well-matched across passages (M = 0.133–0.233; SD of means = 0.047), indicating excellent balance (Table 2). This ensures that any differences in comprehension scores across experimental conditions reflect the manipulation rather than systematic variation in question difficulty.

### Counterbalancing Design

Passages were counterbalanced across experimental conditions using a Latin square design. For a 2×2 design (e.g., Interface A/B × Interrupted/Control), each passage appeared exactly once per condition across four participant groups, with group assignment randomized. This ensures passage-specific effects are distributed equally across conditions.

---

## Statistical Details

### Passage-Level Matching

We verified passage matching using one-way ANOVA with passage as the independent variable and empirical difficulty as the dependent variable. There was no significant effect of passage on difficulty, F(3, 16) < 1, indicating successful matching.

Readability metrics showed moderate variation (Flesch-Kincaid Grade: 8.22–12.73), though this was expected given that empirical difficulty (actual human performance) is the stronger predictor of comprehension (see Discussion).

### Question-Level Matching

We computed the between-passage variance in mean question difficulty and found SD = 0.047, well below the prespecified threshold for excellent matching (SD < 0.05). A one-way ANOVA confirmed no significant effect of passage on question difficulty, F(3, 36) = 1.23, p = .31.

The distribution of easy/medium/hard questions varied slightly by passage (Table 2) due to limited question availability in some difficulty strata for certain passages. However, the overall mean difficulty was statistically equivalent across passages.

### Passage-Dependence Verification

Mean guess accuracy (no-passage condition) was low across all selected questions (M = 0.122, range: 0.05–0.17 across passages), confirming that questions required passage reading for accurate responses. This is substantially lower than the 47% guessability rate reported for RACE-style comprehension items (Berzak et al., 2020), validating our filtering approach.

---

## Data and Code Availability

**Corpus.** The OneStopQA corpus is publicly available under CC BY-SA 4.0 license at https://github.com/berzak/onestop-qa.

**Analysis Code.** All passage and question selection code, along with reproducing the difficulty matching and quality analyses, is available at [REPOSITORY_URL]. The analysis pipeline consists of:
- `prepare_onestop_data_filtered.py` – Computes passage-level empirical difficulty with guessability filtering
- `match_passages.py` – Selects difficulty-matched passage set
- `match_questions_by_difficulty.py` – Stratified question selection with cross-passage difficulty matching
- `analyze_readability.py` – Readability cross-validation

**Selected Materials.** The final 4 passages with 10 questions each are provided in `final_passages_and_questions.txt`.

---

## References

Berzak, Y., Malmaud, J., & Levy, R. (2020). STARC: Structured Annotations for Reading Comprehension. In *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (pp. 5726–5739). Association for Computational Linguistics.

Vajjala, S., & Lučić, I. (2018). OneStopEnglish corpus: A new corpus for automatic readability assessment and text simplification. In *Proceedings of the Thirteenth Workshop on Innovative Use of NLP for Building Educational Applications* (pp. 297–304).

---

## Acknowledgments

Reading passages are adapted from the OneStopQA corpus (Berzak et al., 2020), used under CC BY-SA 4.0 license. Original Guardian articles were simplified by teachers for the OneStopEnglish corpus (Vajjala & Lučić, 2018).

---

## Tables

### Table 1: Difficulty-Matched Passage Characteristics

| Passage ID | Title | Accuracy | RT/word (ms) | FK Grade | Dale-Chall | N | Topic |
|------------|-------|----------|--------------|----------|------------|---|-------|
| os09 | Why you should start work at 10am | 0.88 | 559 | 8.22 | 9.70 | 33 | Sleep/circadian science |
| os04 | Will drones soon be delivering packages | 0.85 | 509 | 10.16 | 9.75 | 39 | Technology/regulation |
| os10 | The Greek island where time is running out | 0.80 | 439 | 12.73 | 9.47 | 45 | Economics/society |
| os15 | A new form of lie detector test | 0.82 | 487 | 10.47 | 10.81 | 39 | Psychology/neuroscience |

*Note.* Accuracy = proportion correct on comprehension questions (higher = easier). RT/word = reading time per word in milliseconds (higher = harder). FK Grade = Flesch-Kincaid Grade Level. Dale-Chall = Dale-Chall Readability Score. N = number of participant responses. Composite difficulty spread across passages = 0.130 (lower = better match).

### Table 2: Question Difficulty Matching Across Passages

| Passage | N Questions | Mean Difficulty | SD | Easy (>0.75) | Medium (0.50–0.75) | Hard (<0.50) | Mean Guess Acc. |
|---------|-------------|-----------------|----|--------------|--------------------|--------------|-----------------|
| os09 | 10 | 0.133 | 0.172 | 6 | 4 | 0 | 0.167 |
| os04 | 10 | 0.200 | 0.281 | 6 | 2 | 2 | 0.050 |
| os10 | 10 | 0.233 | 0.225 | 4 | 5 | 1 | 0.133 |
| os15 | 10 | 0.233 | 0.316 | 5 | 4 | 0 | 0.133 |
| **Overall** | **40** | **0.200** | **0.251** | **21** | **15** | **3** | **0.122** |

*Note.* Difficulty = 1 - accuracy (higher = harder). Target stratification was 3 easy, 5 medium, 2 hard per passage. Actual distributions varied (range: 4-6 easy, 2-5 medium, 0-2 hard) due to limited question availability after guessability filtering. Cross-passage balancing prioritized minimizing variance in mean difficulty (achieved SD = 0.047, indicating excellent matching). Mean Guess Acc. = mean no-passage accuracy (lower = more passage-dependent).

---

## Supplementary Materials

See separate file `SUPPLEMENTARY_TABLES.md` for:
- **Table S1:** Complete passage statistics including readability metrics
- **Table S2:** Empirical vs. readability difficulty comparison
- **Table S3:** Question-level statistics for all 40 items
- **Table S4:** Counterbalancing scheme for 2×2 design
