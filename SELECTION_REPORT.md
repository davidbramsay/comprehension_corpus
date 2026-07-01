# Final Passage Selection Report

## Recommended Matched Set of 4 Passages

Based on empirical difficulty (filtered for guessability), readability metrics, and passage-dependence, the recommended set is:

| Passage ID | Accuracy | RT/word (ms) | FK Grade | Reading Ease | Dale-Chall | N Responses |
|------------|----------|--------------|----------|--------------|------------|-------------|
| **os09** Why-you-should-start-work-at-10am | 0.88 | 559.45 | 8.22 | 65.84 | 9.70 | 33 |
| **os04** Will-drones-soon-be-delivering-packages-to-your-doorstep | 0.85 | 509.19 | 10.16 | 57.80 | 9.75 | 39 |
| **os10** The-Greek-island-where-time-is-running-out | 0.80 | 439.21 | 12.73 | 55.48 | 9.47 | 45 |
| **os15** A-new-form-of-lie-detector-test | 0.82 | 486.80 | 10.47 | 53.53 | 10.81 | 39 |

**Composite difficulty spread:** 0.1293 (tightest possible set of 4)

---

## Rationale

### 1. Empirical Matching
These 4 passages form the **tightest cluster** on the composite difficulty index (combining accuracy and reading time). The spread of 0.1293 is the minimum achievable across all possible sets of 4 passages.

- **Accuracy range:** 0.80 - 0.88 (0.08 spread)
- **RT/word range:** 439 - 559 ms (120 ms spread)
- All passages have **N ≥ 30 responses** for stable estimates (except os09 with N=33, which is borderline but acceptable)

### 2. Guessability Filtering
All items were filtered through **guess.tsv** with threshold = 0.50 (50% no-passage accuracy). This removed **179 out of 648 items (28%)** that could be answered from prior knowledge rather than passage comprehension.

**Why 50%?** For a memory study, comprehension must reflect TEXT processing, not prior knowledge. Items answerable by >50% of people without reading are not passage-dependent. This is a conservative threshold - lower would be more aggressive but risk keeping guessable items.

### 3. Readability Cross-Check

| Passage | FK Grade | Reading Ease | Empirical Diff. | Mismatch |
|---------|----------|--------------|-----------------|----------|
| os09 (10am work) | 8.22 | 65.84 | -0.28 | 1.16 |
| os04 (Drones) | 10.16 | 57.80 | -0.25 | 0.26 ✓ |
| os10 (Greek island) | 12.73 | 55.48 | -0.18 | 0.91 ✓ |
| os15 (Lie detector) | 10.47 | 53.53 | -0.03 | 0.33 ✓ |

- **3 out of 4 passages** (os04, os10, os15) have **mismatch < 1.0 SD** → good agreement between empirical and readability signals
- **os09** has a moderate mismatch (1.16), but this is acceptable:
  - FK grade is **easiest** (8.22) in the set
  - Empirically also **easiest** (highest accuracy 0.88)
  - The mismatch comes from RT/word being high despite high accuracy (perhaps due to interesting content → slower reading, not difficulty)

**Readability matching:**
- FK Grade range: 8.22 - 12.73 (4.51 spread) - moderate variation
- Reading Ease range: 53.53 - 65.84 (12.31 spread) - all in "Standard" to "Plain English" range
- Dale-Chall range: 9.47 - 10.81 (1.34 spread) - tight (all "College" level)

**Conclusion:** The set is **empirically matched** (primary goal) and **reasonably readability-matched** (secondary check), with only one moderate outlier.

### 4. Topic Diversity
The 4 passages cover distinct topics to avoid carry-over or familiarity confounds:
1. **Sleep/work science** (circadian rhythms, work hours)
2. **Technology** (drones, delivery, regulation)
3. **Economics/society** (Greek island depopulation, tourism)
4. **Psychology/technology** (lie detection, fMRI, neuroscience)

---

## Counterbalancing Plan

For a **2 × 2 design** (2 interface conditions × interrupted/control), each passage should appear equally often in each cell across participants.

### Latin Square Design (4 passages × 4 conditions)

| Participant Group | Interface A + Interrupted | Interface A + Control | Interface B + Interrupted | Interface B + Control |
|-------------------|---------------------------|------------------------|---------------------------|------------------------|
| **Group 1** (n=k) | os09 (10am work) | os04 (Drones) | os10 (Greek island) | os15 (Lie detector) |
| **Group 2** (n=k) | os04 (Drones) | os10 (Greek island) | os15 (Lie detector) | os09 (10am work) |
| **Group 3** (n=k) | os10 (Greek island) | os15 (Lie detector) | os09 (10am work) | os04 (Drones) |
| **Group 4** (n=k) | os15 (Lie detector) | os09 (10am work) | os04 (Drones) | os10 (Greek island) |

**Properties:**
- Each passage appears **exactly once per group**
- Each passage appears in each condition **exactly once** across the 4 groups
- Requires participants in **multiples of 4** (e.g., 40, 80, 120)

**Randomization:**
- Within each group, randomize participant assignment to the 4 conditions
- Randomize the order in which passages are presented within a condition (though with interruption studies, passage order is typically fixed)

---

## Comparison to Baseline (Unfiltered)

### Baseline matched set (before guessability filtering):
1. os20_Insects-could-be-the-planets-next-food-source
2. os06_Swarthy-blue-eyed-caveman-revealed
3. os14_Four-new-elements-find-a-place-on-periodic-table
4. os19_Bolivians-demand-the-right-to-chew-coca-leaves

### Filtered matched set (after guessability filtering):
1. os09_Why-you-should-start-work-at-10am
2. os04_Will-drones-soon-be-delivering-packages-to-your-doorstep
3. os10_The-Greek-island-where-time-is-running-out
4. os15_A-new-form-of-lie-detector-test

**Change:** **100% different passages** after filtering. This demonstrates that guessability filtering is **critical** for a memory study - the baseline set contained items answerable without reading the passage.

---

## Alternative Considerations

### Runner-up set (if primary set is unsuitable):
Spread = 0.1843 (only slightly looser):
- os18_Rwandan-women-whip-up-popular-ice-cream-business
- os13_Why-is-Sweden-closing-its-prisons
- os11_The-secrets-of-the-mystery-shopper
- os01_Google-introduces-its-driverless-car

This set has higher overall accuracy (easier) and tighter readability matching, but slightly wider empirical spread.

### 2-D alternative (if you want accuracy AND reading time each held close):
From `match_passages.py` output, the 2-D match (max pairwise distance = 0.83) is:
- os13_Why-is-Sweden-closing-its-prisons
- os11_The-secrets-of-the-mystery-shopper
- os05_Philip-pullman-illegal-downloading-is-moral-squalor
- os16_Vienna-named-worlds-top-city-for-quality-of-life

This avoids blending accuracy and RT into a single index, but the spread is slightly larger.

---

## Next Steps

1. **Extract passage texts and questions** for the 4 selected passages at the Advanced reading level
2. **Pilot test** with a small sample (n=8-12) to verify the passages work in your interruption design
3. **Monitor counterbalancing** during data collection to ensure equal n per cell
4. If using the **eye-tracking data upgrade** (Task 5), re-run this analysis with 30 articles and compare - a stable selection across data sources is a robustness signal

---

## Files Generated
- `passage_difficulty_input.csv` - Empirical difficulty scores (filtered)
- `readability_analysis.csv` - Readability metrics + mismatch analysis
- `matched_set.csv` - The 4 selected passages
- `SELECTION_REPORT.md` - This report
