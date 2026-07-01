#!/usr/bin/env python3
"""
prepare_onestop_data_filtered.py

Enhanced version of prepare_onestop_data.py that filters out guessable items
using the guess.tsv data (questions answered WITHOUT the passage).

INPUTS:
  - data/onestop-qa/human_experiments/prolific/qa.tsv
  - data/onestop-qa/human_experiments/prolific/guess.tsv
OUTPUT: passage_difficulty_input.csv

GUESSABILITY FILTERING:
-----------------------
We compute per-item accuracy on guess.tsv (questions answered WITHOUT reading
the passage). Items with guess accuracy > GUESS_THRESHOLD are dropped because
they can be answered from prior knowledge rather than passage comprehension.

THRESHOLD JUSTIFICATION:
For a memory study, we need comprehension accuracy to reflect processing of
the TEXT, not prior knowledge. The STARC paper reports that OneStopQA items
have much lower guessability than RACE (which has 47% guessable items).

I use GUESS_THRESHOLD = 0.50 (50%): if more than half of people can answer
correctly WITHOUT the passage, the item is not truly passage-dependent. This
is a conservative threshold - items at or below 50% suggest genuine reliance
on the passage. Lower thresholds (e.g., 0.40) would be more aggressive but
risk keeping somewhat guessable items.
"""

from __future__ import annotations
import re
import sys
import pandas as pd

# ------------------------------- CONFIG ------------------------------------
QA_TSV = "data/onestop-qa/human_experiments/prolific/qa.tsv"
GUESS_TSV = "data/onestop-qa/human_experiments/prolific/guess.tsv"
OUT_CSV = "passage_difficulty_input.csv"

# Guessability threshold: drop items with no-passage accuracy > this value
GUESS_THRESHOLD = 0.50  # 50% - see justification above

LEVEL = "Adv"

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
    """Return 1.0 if correct, 0.0 if incorrect, None if unparseable."""
    try:
        return 1.0 if int(float(answer_response)) == 0 else 0.0
    except (ValueError, TypeError):
        return None


def n_words(text) -> int:
    return len(str(text).split())


def main():
    # ============ STEP 1: Compute per-item guessability ============
    print("Loading guess.tsv to compute guessability...\n")
    guess_df = pd.read_csv(GUESS_TSV, sep="\t", dtype=str)
    guess_df = guess_df[guess_df["source"] == "Onestop"].copy()
    guess_df["correct"] = guess_df["answer_response"].apply(score_row)
    guess_df = guess_df.dropna(subset=["correct"])

    # Aggregate to item level
    item_guessability = (guess_df.groupby("item_id")
                         .agg(guess_accuracy=("correct", "mean"),
                              n_guess_responses=("correct", "count"))
                         .reset_index())

    # Identify guessable items
    guessable_items = item_guessability[
        item_guessability["guess_accuracy"] > GUESS_THRESHOLD
    ]["item_id"].tolist()

    print(f"Items with guess accuracy > {GUESS_THRESHOLD}: {len(guessable_items)}")
    print(f"Total items in guess.tsv: {len(item_guessability)}")
    print(f"Filtering out {len(guessable_items)} guessable items.\n")

    # ============ STEP 2: Process qa.tsv with filtering ============
    print("Loading qa.tsv and filtering guessable items...\n")
    df = pd.read_csv(QA_TSV, sep="\t", dtype=str)
    df = df[df["source"] == "Onestop"].copy().reset_index(drop=True)

    # Filter out guessable items BEFORE aggregation
    items_before = len(df["item_id"].unique())
    df = df[~df["item_id"].isin(guessable_items)].copy()
    items_after = len(df["item_id"].unique())

    print(f"Items before filtering: {items_before}")
    print(f"Items after filtering: {items_after}")
    print(f"Items dropped: {items_before - items_after}\n")

    # Parse item_id
    parsed = df["item_id"].str.extract(ITEM_RE)
    parsed.columns = ["article", "para_num", "q_num", "level"]
    df = pd.concat([df, parsed], axis=1)
    df = df.dropna(subset=["article"])
    df["article"] = df["article"].astype(int)

    if LEVEL is not None:
        df = df[df["level"] == LEVEL].copy()
        if df.empty:
            raise ValueError(f"No rows for LEVEL={LEVEL!r}.")

    # Score correctness and compute reading-time-per-word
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
    print(f"Wrote {len(agg)} passages (level={LEVEL}, filtered) -> {OUT_CSV}\n")
    with pd.option_context("display.float_format", lambda v: f"{v:,.4f}",
                           "display.max_colwidth", 60):
        print(agg.to_string(index=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
