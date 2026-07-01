# OneStop Difficulty-Matched Passage Selection

Tooling to select a set of **difficulty-matched reading passages** for a
human-subjects study on **task interruption and memory during reading**. It
ranks OneStopQA articles by *empirical* difficulty (how real readers actually
performed) and pulls the closest-matched set of four, so that any comprehension
difference between experimental conditions reflects the manipulation (interface
/ interruption) rather than one passage simply being harder.

---

## 1. Why this exists (study context)

The target study has participants read a coherent, multi-paragraph passage,
get **interrupted** partway through, and then answer ~10 comprehension
questions — with a re-reading / re-acquaintance phase on resumption. Memory is
a construct of interest (does the interruption degrade the reader's situation
model, and how much reconstruction is needed to recover?).

For a clean comparison across interface / interruption conditions you need
**two-or-more passages that are equal in difficulty but different in content**
(different topics, so there's no carry-over or prior-familiarity confound).
Matching different-topic passages on difficulty is the hard part, and that is
exactly what this tool automates.

Design note: we select **4** passages so conditions can be counterbalanced
(e.g., 2 interfaces × interrupted/control), and we match at the **article**
level, not the paragraph level, because the interruption design needs passages
long enough to build a situation model.

---

## 2. Folder contents

```
onestop-difficulty-matching/
├── README.md                     # this file
├── PROMPT.md                     # copy-paste brief for Claude Code
├── requirements.txt              # pandas, numpy (textstat optional)
├── prepare_onestop_data.py       # corpus-specific: qa.tsv -> per-passage difficulty (20 articles)
├── prepare_onestop_eyetracking.py# UPGRADE: OneStop eye-tracking -> per-passage difficulty (30 articles)
├── match_passages.py             # generic matcher: difficulty index + tightest set of 4
├── passage_difficulty_input.csv  # produced by prepare_onestop_data.py (example included)
├── matched_set.csv               # produced by match_passages.py (example included)
└── data/
    └── onestop-qa/               # bundled subset of github.com/berzak/onestop-qa
        ├── human_experiments/    # qa.tsv, guess.tsv, judge.tsv + README
        ├── annotations/          # STARC-annotated article texts + onestop_qa.zip
        ├── README.md
        └── LICENSE.md
```

---

## 3. The datasets

Three related datasets sit behind this. They are easy to confuse because they
share the "OneStop" name but do different jobs.

### 3a. OneStopEnglish corpus — the source texts
**Repo:** https://github.com/nishkalavallabhi/OneStopEnglishCorpus
**Paper:** Vajjala & Lučić (2018), *OneStopEnglish corpus: A new corpus for
automatic readability assessment and text simplification* (BEA/NAACL).

Guardian news articles, each rewritten by teachers at **three reading levels**
— Elementary, Intermediate, Advanced. Built for readability assessment and
text simplification. **It contains texts only — no comprehension questions.**
The three "levels" are the *same* article at different difficulties
(content-matched, difficulty-varied); they are **not** a way to match two
*different* articles on difficulty. This is the layer you were originally
looking at; it's the raw material, not the questions.

### 3b. OneStopQA — the questions + human response data (WHAT WE USE)
**Repo:** https://github.com/berzak/onestop-qa
**Paper:** Berzak, Malmaud & Levy (2020), *STARC: Structured Annotations for
Reading Comprehension* (ACL).

Takes a subset of the OneStopEnglish Guardian articles and adds
**multiple-choice comprehension questions** under the STARC scheme: each
question has one correct answer plus three *structured* distractors tied to
text spans (a miscomprehension of the critical span, one anchored in a
different span, and one with no textual support). STARC was designed
specifically to fix the "guessable without reading" problem that plagues SAT-
style and RACE items — the paper shows 47% of RACE questions are guessable
without the passage, whereas OneStopQA has a much higher human ceiling. That
**passage-dependence** is essential for a focus/memory study: it means
comprehension accuracy reflects whether the reader actually processed the text.

Crucially, this repo **also ships its own human data** under
`human_experiments/prolific/`:

- **`qa.tsv`** — a Prolific question-answering experiment. Participants read a
  passage + question and choose an answer. ~1,940 OneStopQA responses across
  **20 articles** at all three difficulty levels, 3 participants per item.
  Columns include `RT` (response time, ms), `item_id`
  (`os[article]_[paragraph]_[question]_[level]`), `answer_response`, and the
  passage text (`paragraph`). **This is the empirical difficulty signal we
  use** — it means we don't have to download the large eye-tracking release to
  get started.
- **`guess.tsv`** — the same questions answered *without* the passage. This is
  a ready-made **passage-independence check**: items that are guessed correctly
  at high rates are answerable from prior knowledge and should be dropped from a
  memory study. (Not used by the current scripts; see "Enhancements".)
- **`judge.tsv`** — human judgments of whether each question has a unique
  correct answer (item-quality screening).

**License:** Creative Commons Attribution-ShareAlike 4.0 (attribution required;
derivatives inherit the license).

### 3c. OneStop Eye Movements — the upgrade path (optional)
**Repo:** https://github.com/lacclab/OneStop-Eye-Movements
**Paper:** Berzak et al. (2025), *OneStop: A 360-Participant English Eye
Tracking Dataset with Different Reading Regimes* (Nature Scientific Data).

The large, modern release: **30 articles**, 360 participants, 486 comprehension
questions, and — unlike `qa.tsv` — **separated reading times** (true per-word
reading times rather than combined passage+question response time), plus a
ready-made experimental design (10-article batches, counterbalanced). If you
want cleaner reading-time-based difficulty and more articles to choose from,
use `prepare_onestop_eyetracking.py` (see §6), which reads this release's
`ia_Paragraph.csv` interest-area report. We default the *baseline* to the
bundled `qa.tsv` because it makes the pipeline self-contained and runnable
today, and provide the eye-tracking route as the higher-fidelity upgrade.

Levels here are two, not three: **Advanced** (original Guardian) and
**Elementary** (simplified). The release is fetched from OSF with the repo's
own `download_data_files.py` (see §6, STEP 0).

### Alternative corpus (not used here)
**PoTeC** — https://github.com/DiLi-Lab/PoTeC (OSF: https://osf.io/dn5hp) —
a naturalistic eye-tracking-while-reading corpus with comprehension + text-
independent background questions and longer expository texts. Good option if
you want longer passages than OneStopQA's paragraphs.

---

## 4. What the code does

Two stages, deliberately separated so the corpus-specific logic is isolated
from the generic matching logic.

### `prepare_onestop_data.py` (corpus-specific)
1. Reads `qa.tsv`, keeps only OneStopQA items (drops RACE + practice trials).
2. Parses `item_id` into article / paragraph / question / level.
3. **Scores correctness.** In this file `answer_response` is stored in
   *canonical* option terms and STARC index 0 is the correct answer, so a
   response is correct iff `answer_response == 0`. This is verified: it yields
   ~81% mean human accuracy (the published STARC ceiling); the naive
   alternative of treating `answer_response` as a shuffled display position
   collapses to ~26% (chance), which is how we caught and fixed it.
4. Computes **reading-time-per-word** (`RT / passage_word_count`) to remove the
   confound that longer passages take longer regardless of difficulty.
5. Aggregates to the **article** level, holding reading LEVEL fixed (default
   `Adv`), and writes `passage_difficulty_input.csv` with columns
   `passage_id, accuracy, rt_per_word, n_responses`.

### `match_passages.py` (generic matcher)
1. Loads the per-passage table.
2. Builds a single **difficulty index**: `z(1 − accuracy)` (lower accuracy =
   harder) combined with `z(rt_per_word)` (slower = harder), weighted by
   `W_ACC` / `W_RT`. Set `W_RT = 0` to match on accuracy alone.
3. Finds the **closest-matched set of 4**. Because the index is 1-D, the
   tightest cluster of k is guaranteed to be k *contiguous* passages in the
   sorted list, so it slides a window and takes the minimum spread — an exact,
   not heuristic, minimum-range solution. It also prints runner-up sets.
4. Prints an **alternative 2-D match** that keeps accuracy and reading-time
   each close (minimising max pairwise distance in standardized 2-D space),
   for when you don't want the two signals blended.
5. Writes the chosen four to `matched_set.csv`.

A `DEMO` flag in `match_passages.py` fabricates synthetic data so the matcher
can be validated in isolation.

---

## 5. Why this method

- **Empirical difficulty beats readability formulas.** Flesch-Kincaid and
  friends capture surface features (word and sentence length) but miss
  cohesion, topic familiarity, and conceptual load — all of which move
  comprehension difficulty. Here the difficulty *is* observed human performance
  (accuracy + reading time) on these exact items, so no proxy is needed. The
  piloting is already paid for.
- **Reading-time-per-word, not raw time**, so a long-but-easy passage isn't
  mislabeled hard.
- **Article-level, not paragraph-level**, because the interruption/memory
  design needs a passage long enough to sustain a situation model.
- **Match, then counterbalance.** Matching two different-topic passages is
  inherently fragile (memorability, interest, and prior knowledge are hard to
  equate). Selecting a *tight set of 4* lets you **counterbalance** passage
  across conditions so any residual difficulty difference cancels at the group
  level. Treat the matching as reducing noise, and counterbalancing as the
  actual safeguard.
- **Passage-dependent items (STARC).** For a memory study you need accuracy to
  reflect processing of the text, not prior knowledge — STARC's structured
  distractors and low guessability are why this corpus was chosen over
  SAT/RACE-style items.

---

## 6. How to run

### Baseline route (bundled data, 20 articles, runs immediately)
```bash
pip install -r requirements.txt
python3 prepare_onestop_data.py     # writes passage_difficulty_input.csv
python3 match_passages.py           # writes matched_set.csv, prints the set of 4
```

### Upgrade route (OneStop eye-tracking, 30 articles, true reading times)
Needs a one-time OSF download (network required). The eye-tracking loader
targets the release's real `ia_Paragraph.csv` schema (verified against the
lacclab repo's own analysis code) and writes the *same*
`passage_difficulty_input.csv`, so the matcher is unchanged.

```bash
# 0) get the data with the official downloader
git clone https://github.com/lacclab/OneStop-Eye-Movements.git
cd OneStop-Eye-Movements
pip install requests
python download_data_files.py --mode ordinary --extract -o data/OneStop
cd -

# 1) (optional) verify the schema the loader expects
python3 prepare_onestop_eyetracking.py --peek OneStop-Eye-Movements/data/OneStop/ordinary/ia_Paragraph.csv

# 2) build the difficulty table over 30 articles, then match
python3 prepare_onestop_eyetracking.py OneStop-Eye-Movements/data/OneStop/ordinary/ia_Paragraph.csv
python3 match_passages.py
```
`prepare_onestop_eyetracking.py --selftest` verifies the aggregation logic on
synthetic data without any download.

Sanity check (either route): `accuracy` should be a plausible human ceiling
(~0.75–0.90 per article). If it's ~0.25, correctness scoring is mis-mapped.

Knobs worth knowing:
- `prepare_onestop_data.py: LEVEL` — `"Ele" | "Int" | "Adv"` (or `None` to
  pool). Fix one so every matched passage is the same difficulty band.
- `match_passages.py: W_ACC, W_RT` — weight accuracy vs reading time; set
  `W_RT = 0` to ignore reading time.
- `match_passages.py: SET_SIZE` — size of the matched set (4).
- `match_passages.py: MIN_RESPONSES` — drop passages with too few responses
  for a stable accuracy estimate.

---

## 7. Caveats & enhancements

- **The bundled `qa.tsv` route uses response time on a combined passage+
  question screen**, not pure reading time, so its `rt_per_word` is a rough
  proxy, over 20 articles. The **eye-tracking route
  (`prepare_onestop_eyetracking.py`, §6) removes this limitation** — true
  per-word reading times over 30 articles. Prefer it for anything beyond a
  quick pilot.
- **Modest n per article** (~36–63 responses at a given level) — fine for pilot
  matching, not definitive. More responses = more stable accuracy estimates.
- **Filter guessable items** using `guess.tsv`: compute per-item accuracy
  *without* the passage and drop items answerable from prior knowledge before
  aggregating — important for a memory study.
- **Add a readability signal** (secondary): `textstat` (Flesch-Kincaid, Dale-
  Chall) or Coh-Metrix / Kyle's TAALES-TAACO for cohesion and lexical
  sophistication, blended into the difficulty index or used as a tie-breaker.
- **Match on memorability too**, if memory is the DV: Brysbaert concreteness
  norms and Coh-Metrix narrativity, since two passages equal on reading ease
  can differ in how well they're recalled.

---

## 8. Licensing & citation

OneStopQA text and annotations are **CC BY-SA 4.0**. Attribute and keep
derivatives under the same license. Cite:

- Berzak, Y., Malmaud, J., & Levy, R. (2020). STARC: Structured Annotations for
  Reading Comprehension. *ACL 2020.*
- Vajjala, S., & Lučić, I. (2018). OneStopEnglish corpus. *BEA @ NAACL 2018.*
- Berzak, Y., et al. (2025). OneStop: A 360-Participant English Eye Tracking
  Dataset with Different Reading Regimes. *Nature Scientific Data.* (if you use
  the eye-tracking release)
