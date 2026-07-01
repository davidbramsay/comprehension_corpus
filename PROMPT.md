# Claude Code brief: difficulty-matched passage selection for an interruption/memory reading study

## Context
I'm building a human-subjects reading study on **task interruption and memory**.
Participants read a coherent multi-paragraph passage, get interrupted partway
through, then answer ~10 comprehension questions, with a re-reading phase on
resumption. I need a **difficulty-matched set of 4 reading passages** (different
topics, equal difficulty) so I can counterbalance them across interface /
interruption conditions without passage difficulty confounding the results.

This folder already contains a working two-stage pipeline and the bundled
OneStopQA data. Read `README.md` first — it documents the datasets, the method,
and the rationale in full. Then do the tasks below.

## What's here
- `prepare_onestop_data.py` — parses `data/onestop-qa/human_experiments/prolific/qa.tsv`,
  scores comprehension correctness, computes per-article empirical difficulty
  (accuracy + reading-time-per-word), writes `passage_difficulty_input.csv`.
- `prepare_onestop_eyetracking.py` — the upgrade loader (task 5): reads the
  OneStop eye-tracking `ia_Paragraph.csv` and writes the same table over 30
  articles with true per-word reading times. Has `--peek` and `--selftest`.
- `match_passages.py` — builds a difficulty index and selects the closest-
  matched set of 4 passages (plus runner-up sets and a 2-D alternative), writes
  `matched_set.csv`.
- `data/onestop-qa/` — bundled subset of github.com/berzak/onestop-qa.

## Tasks

1. **Run and verify the baseline.**
   - `pip install -r requirements.txt`, then run `prepare_onestop_data.py` and
     `match_passages.py`.
   - Confirm the sanity check: mean human accuracy across articles should be
     ~0.80. If it's ~0.25, the correctness scoring is mis-mapped — stop and
     report before proceeding.
   - Show me the matched set of 4 and the runner-up sets.

2. **Filter guessable items (passage-independence).**
   - Use `data/onestop-qa/human_experiments/prolific/guess.tsv` (same questions
     answered *without* the passage) to compute per-item no-passage accuracy.
   - Drop items that are guessed correctly above a threshold you justify (state
     it), then re-aggregate difficulty on the remaining, genuinely passage-
     dependent items. This matters because my DV is memory for the text.
   - Report how many items were dropped and whether the matched set changes.

3. **Add a readability cross-check.**
   - Compute `textstat` metrics (Flesch-Kincaid Grade, Flesch Reading Ease,
     Dale-Chall) on each candidate article's full text (concatenate its
     paragraphs from the `paragraph` column or the annotated article files in
     `data/onestop-qa/annotations/annotated_articles/`).
   - Report these alongside the empirical difficulty so I can see whether the
     empirically-matched set is also readability-matched. Flag any passage where
     the two disagree sharply.

4. **Produce the final selection + counterbalancing plan.**
   - Recommend the final 4 passages with a short rationale (empirical accuracy,
     reading time, readability, guessability all considered).
   - Give me a concrete counterbalancing scheme for a design with 2 interface
     conditions × interrupted/control, so each passage appears equally often in
     each cell across participants. Output it as a table.
   - Save everything to a clear `final_selection.csv` and a short
     `SELECTION_REPORT.md`.

5. **Switch to the eye-tracking data (30 articles, true reading times).**
   This is wanted, not optional. `prepare_onestop_eyetracking.py` already
   targets the real OneStop `ia_Paragraph.csv` schema and writes the same
   `passage_difficulty_input.csv` the matcher reads.
   - Download the release with the official downloader (README §6, STEP 0):
     clone github.com/lacclab/OneStop-Eye-Movements and run
     `python download_data_files.py --mode ordinary --extract -o data/OneStop`.
   - Run `prepare_onestop_eyetracking.py --peek <ia_Paragraph.csv>` first to
     confirm the columns match the aliases in the script; if a column name has
     drifted, add the alias (don't guess silently).
   - `prepare_onestop_eyetracking.py --selftest` should pass before you trust a
     real run.
   - Build the 30-article difficulty table, re-run the matcher, and **compare
     the eye-tracking matched set of 4 to the qa.tsv one** — note whether the
     selection is stable across the two data sources (a good robustness signal)
     or shifts (and why).
   - Redo tasks 2–4 (guessability filter, readability cross-check, final
     selection + counterbalancing) on the eye-tracking-based table so the final
     deliverable rests on the higher-fidelity data.

## Constraints
- Keep the two-stage structure: corpus-specific prep separate from generic
  matching.
- Don't hard-code magic column names without checking them against the actual
  files first.
- Explain any methodological choice you make (thresholds, weights) in comments
  and in `SELECTION_REPORT.md`.
- Match at the **article** level (the study needs multi-paragraph passages), and
  hold reading level fixed within the matched set unless I say otherwise.
