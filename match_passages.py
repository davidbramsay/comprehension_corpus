#!/usr/bin/env python3
"""
match_passages.py

Rank OneStopQA / OneStop passages by EMPIRICAL difficulty (from human data)
and pull the closest difficulty-matched SET OF 4 passages.

Difficulty is defined from real reader behavior, not a readability formula:
    - lower mean comprehension accuracy  -> harder
    - higher mean reading-time-per-word  -> harder
These are z-scored and combined into a single difficulty index. The script
then finds the set of 4 passages whose difficulty indices are closest
together (minimum spread), which is what you want for assigning matched
passages across your interface / interruption conditions.

------------------------------------------------------------------------------
DATA YOU NEED (from the OneStop eye-tracking release, github.com/lacclab/
OneStop-Eye-Movements, Berzak et al. 2025):

  1) A comprehension responses table (long format), one row per
     participant x question, with at minimum:
        - a passage identifier (article or paragraph id)
        - correctness of the answer (1/0 or True/False)

  2) (Optional but recommended) a reading-times table, one row per
     participant x passage (or x paragraph), with:
        - the same passage identifier
        - total reading time for that passage (any time unit)
        - OR per-word reading time already computed

  3) A passage word-count lookup (id -> n_words) so reading time can be
     normalized per word. If you don't have it, the script can derive it
     from the passage text files, or you can skip RT normalization.

Map YOUR column names in the CONFIG block below. Then set DEMO = False.
Until then, DEMO = True fabricates plausible data so you can watch it run.
------------------------------------------------------------------------------
"""

from __future__ import annotations
import itertools
import sys
import numpy as np
import pandas as pd

# =============================== CONFIG =====================================

DEMO = False  # DEMO fabricates data; False reads the real aggregated CSV below

# Primary input: the per-passage table written by prepare_onestop_data.py
AGGREGATED_CSV = "passage_difficulty_input.csv"

# ---- File paths (used only for the raw-table path, when AGGREGATED_CSV is None) ----
RESPONSES_CSV = "onestop_comprehension_responses.csv"
READING_CSV   = "onestop_reading_times.csv"          # set to None to skip RT
WORDCOUNT_CSV = "onestop_passage_wordcounts.csv"     # set to None to skip RT norm

# ---- Column-name mapping: EDIT to match your files ----
# Responses table
COL_PASSAGE_ID   = "article_id"     # passage identifier (article- or paragraph-level)
COL_CORRECT      = "is_correct"     # 1/0 or True/False per question
# Reading-times table
COL_RT_PASSAGE   = "article_id"     # passage id in the reading-times table
COL_RT_TIME      = "reading_time"   # total reading time per passage per participant
# Word-count table
COL_WC_PASSAGE   = "article_id"
COL_WC_WORDS     = "n_words"

# ---- Difficulty index weighting ----
# Composite = W_ACC * z(1 - accuracy) + W_RT * z(reading_time_per_word)
# Set W_RT = 0.0 to match on accuracy alone (e.g., if you lack reading times).
W_ACC = 1.0
W_RT  = 1.0

# ---- Matching ----
SET_SIZE = 4          # pull the closest-matched set of this many passages
MIN_RESPONSES = 15    # drop passages with fewer than this many scored answers
                      # (unstable accuracy estimates); lower for small pilots
TOP_ALTERNATIVES = 5  # how many runner-up matched sets to also print

# ============================================================================


# ----------------------------- DATA LOADING --------------------------------

def load_real() -> pd.DataFrame:
    """Load and aggregate real OneStop data to one row per passage."""
    resp = pd.read_csv(RESPONSES_CSV)
    resp[COL_CORRECT] = resp[COL_CORRECT].astype(float)

    agg = (resp.groupby(COL_PASSAGE_ID)[COL_CORRECT]
                .agg(accuracy="mean", n_responses="count")
                .reset_index()
                .rename(columns={COL_PASSAGE_ID: "passage_id"}))

    if READING_CSV:
        rt = pd.read_csv(READING_CSV)
        rt_agg = (rt.groupby(COL_RT_PASSAGE)[COL_RT_TIME]
                    .mean()
                    .reset_index()
                    .rename(columns={COL_RT_PASSAGE: "passage_id",
                                     COL_RT_TIME: "reading_time"}))
        agg = agg.merge(rt_agg, on="passage_id", how="left")

        if WORDCOUNT_CSV:
            wc = pd.read_csv(WORDCOUNT_CSV).rename(
                columns={COL_WC_PASSAGE: "passage_id", COL_WC_WORDS: "n_words"})
            agg = agg.merge(wc[["passage_id", "n_words"]], on="passage_id", how="left")
            agg["rt_per_word"] = agg["reading_time"] / agg["n_words"]
        else:
            # No word counts: use raw reading time (WARNING: confounded by length)
            agg["rt_per_word"] = agg["reading_time"]
    else:
        agg["rt_per_word"] = np.nan

    return agg


def load_aggregated() -> pd.DataFrame:
    """Load the per-passage table written by prepare_onestop_data.py.

    Expected columns: passage_id, accuracy, rt_per_word, n_responses.
    This is the normal path for OneStop data — prepare_onestop_data.py does
    the corpus-specific parsing/scoring, this script does the matching.
    """
    df = pd.read_csv(AGGREGATED_CSV)
    required = {"passage_id", "accuracy", "n_responses"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{AGGREGATED_CSV} is missing columns: {missing}")
    if "rt_per_word" not in df.columns:
        df["rt_per_word"] = np.nan
    return df


def load_demo(n_passages: int = 30, seed: int = 7) -> pd.DataFrame:
    """Fabricate plausible per-passage stats so the script runs out of the box."""
    rng = np.random.default_rng(seed)
    # latent difficulty per passage
    latent = rng.normal(0, 1, n_passages)
    accuracy = np.clip(0.80 - 0.12 * latent + rng.normal(0, 0.03, n_passages), 0.3, 0.99)
    rt_per_word = np.clip(0.24 + 0.05 * latent + rng.normal(0, 0.02, n_passages), 0.1, 0.6)
    n_responses = rng.integers(40, 120, n_passages)
    return pd.DataFrame({
        "passage_id": [f"article_{i:02d}" for i in range(n_passages)],
        "accuracy": accuracy,
        "n_responses": n_responses,
        "rt_per_word": rt_per_word,
    })


# --------------------------- DIFFICULTY INDEX ------------------------------

def zscore(x: pd.Series) -> pd.Series:
    x = x.astype(float)
    sd = x.std(ddof=0)
    return (x - x.mean()) / sd if sd > 0 else x * 0.0


def compute_difficulty(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["n_responses"] >= MIN_RESPONSES].copy()

    # harder = low accuracy  -> z(1 - accuracy);  harder = slow -> z(rt_per_word)
    df["z_acc"] = zscore(1.0 - df["accuracy"])
    have_rt = df["rt_per_word"].notna().all() and W_RT > 0
    df["z_rt"] = zscore(df["rt_per_word"]) if have_rt else 0.0

    w_rt = W_RT if have_rt else 0.0
    denom = (W_ACC + w_rt) or 1.0
    df["difficulty"] = (W_ACC * df["z_acc"] + w_rt * df["z_rt"]) / denom

    return df.sort_values("difficulty").reset_index(drop=True)


# ----------------------------- MATCHING ------------------------------------

def tightest_set_scalar(df: pd.DataFrame, k: int):
    """
    Closest-matched set of k on the 1-D difficulty index.
    Since values are sorted, the min-spread window of k contiguous passages
    is the exact minimum-range solution. Returns (best_rows, spread).
    """
    vals = df["difficulty"].to_numpy()
    n = len(vals)
    if n < k:
        raise ValueError(f"Only {n} passages after filtering; need >= {k}.")
    best_i, best_spread = 0, np.inf
    for i in range(n - k + 1):
        spread = vals[i + k - 1] - vals[i]
        if spread < best_spread:
            best_spread, best_i = spread, i
    return df.iloc[best_i:best_i + k].copy(), best_spread


def tightest_set_multivariate(df: pd.DataFrame, k: int, max_n: int = 60):
    """
    Optional richer match: keep accuracy and reading-time as separate axes
    and minimize the max pairwise distance within the set (a compact cluster
    in 2-D). Brute force over combinations; only runs when n is small enough.
    Returns (best_rows, max_pairwise_dist) or (None, None) if skipped.
    """
    if not df["rt_per_word"].notna().all() or W_RT <= 0:
        return None, None
    n = len(df)
    if n > max_n:
        return None, None
    feats = np.column_stack([zscore(1 - df["accuracy"]).to_numpy(),
                             zscore(df["rt_per_word"]).to_numpy()])
    idx = list(range(n))
    best_combo, best_cost = None, np.inf
    for combo in itertools.combinations(idx, k):
        pts = feats[list(combo)]
        # max pairwise Euclidean distance within the candidate set
        d = 0.0
        for a in range(k):
            for b in range(a + 1, k):
                d = max(d, np.linalg.norm(pts[a] - pts[b]))
        if d < best_cost:
            best_cost, best_combo = d, combo
    return df.iloc[list(best_combo)].copy(), best_cost


def all_windows_ranked(df: pd.DataFrame, k: int, top: int):
    """Rank the contiguous k-windows by spread so you can see runners-up."""
    vals = df["difficulty"].to_numpy()
    rows = []
    for i in range(len(vals) - k + 1):
        rows.append((i, vals[i + k - 1] - vals[i]))
    rows.sort(key=lambda r: r[1])
    return rows[:top]


# ------------------------------- REPORT ------------------------------------

def show(df_set: pd.DataFrame, label: str, spread=None):
    print(f"\n=== {label} ===")
    if spread is not None:
        print(f"spread on difficulty index: {spread:.4f}")
    cols = ["passage_id", "accuracy", "rt_per_word", "n_responses", "difficulty"]
    cols = [c for c in cols if c in df_set.columns]
    with pd.option_context("display.float_format", lambda v: f"{v:,.4f}"):
        print(df_set[cols].to_string(index=False))


def main():
    if DEMO:
        df = load_demo()
        print("*** RUNNING IN DEMO MODE with synthetic data. "
              "Set DEMO = False to use real OneStop data. ***")
    elif AGGREGATED_CSV:
        df = load_aggregated()
    else:
        df = load_real()

    df = compute_difficulty(df)
    print(f"\n{len(df)} passages passed filtering (>= {MIN_RESPONSES} responses).")

    best, spread = tightest_set_scalar(df, SET_SIZE)
    show(best, f"Closest difficulty-matched set of {SET_SIZE} (composite index)", spread)

    print("\nRunner-up matched sets (by index spread):")
    for rank, (i, sp) in enumerate(all_windows_ranked(df, SET_SIZE, TOP_ALTERNATIVES), 1):
        ids = ", ".join(df.iloc[i:i + SET_SIZE]["passage_id"].tolist())
        print(f"  {rank}. spread={sp:.4f}  ->  {ids}")

    mv_set, mv_cost = tightest_set_multivariate(df, SET_SIZE)
    if mv_set is not None:
        show(mv_set,
             f"Alternative set of {SET_SIZE} (2-D match: accuracy + reading time)",
             None)
        print(f"max pairwise distance within set: {mv_cost:.4f}")
        print("Use this version if you want accuracy AND reading time each held "
              "close, rather than a single blended index.")

    # Save the primary matched set
    out = "matched_set.csv"
    best.to_csv(out, index=False)
    print(f"\nSaved primary matched set -> {out}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
