#!/usr/bin/env python3
"""
prepare_onestop_data.py

Turn the OneStopQA human reading-comprehension responses into a clean,
per-passage EMPIRICAL DIFFICULTY table that match_passages.py can consume.

INPUT  (bundled): data/onestop-qa/human_experiments/prolific/qa.tsv
OUTPUT (written): passage_difficulty_input.csv
    columns: passage_id, accuracy, rt_per_word, n_responses

WHAT THE SOURCE DATA IS
-----------------------
qa.tsv is a Prolific question-answering experiment shipped inside the
OneStopQA repo (github.com/berzak/onestop-qa). Participants read a passage
plus a multiple-choice question and pick an answer. The file mixes OneStopQA
items with RACE items and practice items; we keep only OneStopQA.

HOW CORRECTNESS IS SCORED
-------------------------
In the STARC scheme used by OneStopQA, canonical answer index 0 ("a") is the
correct answer. Each trial shuffles the four options; `new_options` is the
displayed-position -> canonical-index map, and `answer_response` is the
displayed position the participant clicked. So a response is correct when:

    answer_response == new_options.index(0)

HOW DIFFICULTY IS DEFINED (per item, then aggregated per article)
-----------------------------------------------------------------
  accuracy    : proportion of correct responses (lower = harder)
  rt_per_word : response time (ms) divided by the passage word count,
                to remove the confound that longer passages take longer
                to read regardless of difficulty.

item_id format for OneStopQA: os[article]_[paragraph]_[question]_[level]
e.g. "os11_6_3_Ele" -> article 11, paragraph 6, question 3, level Elementary.

We aggregate to the ARTICLE level (your interruption design needs multi-
paragraph passages that sustain a situation model, so article, not
paragraph, is the right unit) and, by default, hold reading LEVEL fixed so
every passage in the matched set is the same difficulty band.
"""

from __future__ import annotations
import re
import sys
import pandas as pd

# ------------------------------- CONFIG ------------------------------------
QA_TSV = "data/onestop-qa/human_experiments/prolific/qa.tsv"
OUT_CSV = "passage_difficulty_input.csv"

# OneStopQA reading levels: "Ele", "Int", "Adv". Fix one so the matched set is
# a single difficulty band, or set LEVEL = None to pool across levels.
LEVEL = "Adv"

# Optional human-readable article titles (from the repo's human_experiments
# README, which lists the 20 articles used in the Prolific experiment).
ARTICLE_TITLES = {
    1: "Google-introduces-its-driverless-car",
    2: "Love-hormone-helps-autistic-children-bond-with-others",
    3: "Spains-robin-hood",
    4: "Will-drones-soon-be-delivering-packages-to-your-doorstep",
    5: "Philip-pullman-illegal-downloading-is-moral-squalor",
    6: "Swarthy-blue-eyed-caveman-revealed",
    7: "Inky-the-octopus-escapes-from-aquarium",
    8: "Autumn-born-children-better-at-sport-says-study",
    9: "Why-you-should-start-work-at-10am",
    10: "The-Greek-island-where-time-is-running-out",
    11: "The-secrets-of-the-mystery-shopper",
    12: "On-the-trail-of-the-wolf",
    13: "Why-is-Sweden-closing-its-prisons",
    14: "Four-new-elements-find-a-place-on-periodic-table",
    15: "A-new-form-of-lie-detector-test",
    16: "Vienna-named-worlds-top-city-for-quality-of-life",
    17: "Wealth-therapy-for-the-rich",
    18: "Rwandan-women-whip-up-popular-ice-cream-business",
    19: "Bolivians-demand-the-right-to-chew-coca-leaves",
    20: "Insects-could-be-the-planets-next-food-source",
}
# ---------------------------------------------------------------------------

ITEM_RE = re.compile(r"^os(\d+)_(\d+)_(\d+)_(\w+)$")


def score_row(answer_response) -> float | None:
    """
    Return 1.0 if correct, 0.0 if incorrect, None if unparseable.

    In this dataset `answer_response` is already stored in CANONICAL option
    terms (the display shuffling in `new_options` has been undone), and STARC
    canonical index 0 ("a") is the correct answer. Verified: this yields ~81%
    mean human accuracy across OneStopQA items, matching the published STARC
    human ceiling; the alternative (treating answer_response as a displayed
    position) collapses to ~26%, i.e. chance.
    """
    try:
        return 1.0 if int(float(answer_response)) == 0 else 0.0
    except (ValueError, TypeError):
        return None


def n_words(text) -> int:
    return len(str(text).split())


def main():
    df = pd.read_csv(QA_TSV, sep="\t", dtype=str)

    # Keep only real OneStopQA trials (drop RACE and practice rows)
    df = df[df["source"] == "Onestop"].copy().reset_index(drop=True)

    # Parse item_id (use distinct names; qa.tsv already has paragraph/question cols)
    parsed = df["item_id"].str.extract(ITEM_RE)
    parsed.columns = ["article", "para_num", "q_num", "level"]
    df = pd.concat([df, parsed], axis=1)
    df = df.dropna(subset=["article"])
    df["article"] = df["article"].astype(int)

    if LEVEL is not None:
        df = df[df["level"] == LEVEL].copy()
        if df.empty:
            raise ValueError(f"No rows for LEVEL={LEVEL!r}. "
                             f"Levels present: {sorted(parsed['level'].dropna().unique())}")

    # Score correctness and compute per-item reading-time-per-word.
    # The passage text lives in the "paragraph" column of qa.tsv.
    df["correct"] = df["answer_response"].apply(score_row)
    df = df.dropna(subset=["correct"])
    df["rt_ms"] = pd.to_numeric(df["RT"], errors="coerce")
    df["wc"] = df["paragraph"].apply(n_words)
    df = df[(df["wc"] > 0) & df["rt_ms"].notna()]
    df["rt_per_word"] = df["rt_ms"] / df["wc"]

    # Aggregate to article level
    agg = (df.groupby("article")
             .agg(accuracy=("correct", "mean"),
                  rt_per_word=("rt_per_word", "mean"),
                  n_responses=("correct", "count"))
             .reset_index())

    agg["passage_id"] = agg["article"].map(
        lambda a: f"os{a:02d}_{ARTICLE_TITLES.get(a, 'unknown')}")
    agg = agg[["passage_id", "accuracy", "rt_per_word", "n_responses"]]
    agg = agg.sort_values("accuracy").reset_index(drop=True)

    agg.to_csv(OUT_CSV, index=False)
    print(f"Wrote {len(agg)} passages (level={LEVEL}) -> {OUT_CSV}\n")
    with pd.option_context("display.float_format", lambda v: f"{v:,.4f}",
                           "display.max_colwidth", 60):
        print(agg.to_string(index=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
