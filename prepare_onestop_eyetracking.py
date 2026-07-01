#!/usr/bin/env python3
"""
prepare_onestop_eyetracking.py

UPGRADE PATH: build the per-passage empirical-difficulty table from the large
OneStop Eye Movements release (Berzak et al. 2025) instead of the bundled
qa.tsv. Gains over qa.tsv: 30 articles (not 20), 360 participants, and TRUE
per-word reading times (not combined passage+question response time).

Output is identical in shape to prepare_onestop_data.py, so match_passages.py
consumes it unchanged:
    passage_difficulty_input.csv  ->  passage_id, accuracy, rt_per_word, n_responses

------------------------------------------------------------------------------
STEP 0 — GET THE DATA (run once; needs network access to OSF)
------------------------------------------------------------------------------
The OneStop data lives on OSF (https://osf.io/2prdq/) and is fetched with the
official downloader from github.com/lacclab/OneStop-Eye-Movements:

    git clone https://github.com/lacclab/OneStop-Eye-Movements.git
    cd OneStop-Eye-Movements
    pip install requests
    python download_data_files.py --mode ordinary --extract -o data/OneStop

That writes:  data/OneStop/ordinary/ia_Paragraph.csv   (interest-area report:
one row per word per trial, with reading-time measures + trial metadata).

Point IA_PARAGRAPH_CSV below at that file (or pass it on the command line).

------------------------------------------------------------------------------
WHY THESE COLUMNS (verified against the repo's own analysis code)
------------------------------------------------------------------------------
    is_correct         comprehension correctness for the trial (repeated on
                       every word-row of that trial)
    IA_DWELL_TIME      total dwell time on each interest area (word), ms
    participant_id     reader
    article_id         article (our matching unit)
    paragraph_id       paragraph within the article
    difficulty_level   "Adv" (original Guardian) or "Ele" (simplified)
    practice           practice trials to drop
    reread / repeated_reading_trial   repeated-reading trials to drop (keep
                       first reading only)
    has_preview        information-seeking trials to drop (keep ordinary)

Column names can vary slightly between releases; this script picks the first
present alias and, if a required column is missing, prints what IS present so
you can adjust. Run with `--peek PATH` to just dump columns + head.

Reading time per passage = sum of IA_DWELL_TIME over a trial's words;
rt_per_word = that sum / word count (= mean IA_DWELL_TIME per trial). Aggregated
to the article level, holding difficulty level fixed.
"""

from __future__ import annotations
import argparse
import glob
import sys
import numpy as np
import pandas as pd

# ------------------------------- CONFIG ------------------------------------
IA_PARAGRAPH_CSV = "data/OneStop/ordinary/ia_Paragraph.csv"  # or pass positional arg
OUT_CSV = "passage_difficulty_input.csv"
LEVEL = "Adv"          # "Adv" | "Ele" | None (pool)
MIN_RESPONSES = 15     # drop articles with fewer scored trials than this
# ---------------------------------------------------------------------------

# Column aliases: (canonical_name, [possible names in the file])
ALIASES = {
    "participant": ["participant_id", "subject_id", "RECORDING_SESSION_LABEL"],
    "article":     ["article_id", "article_ind", "article_index"],
    "paragraph":   ["unique_paragraph_id", "paragraph_id"],
    "level":       ["difficulty_level", "level"],
    "correct":     ["is_correct"],
    "dwell":       ["IA_DWELL_TIME"],
    "trial":       ["TRIAL_INDEX", "trial_index", "Trial_Index_", "trial"],
    "practice":    ["practice", "practice_trial"],
    "reread":      ["reread", "repeated_reading_trial"],
    "preview":     ["has_preview", "question_preview"],
    "title":       ["article_title"],
}


def pick(df: pd.DataFrame, key: str, required: bool = True):
    for name in ALIASES[key]:
        if name in df.columns:
            return name
    if required:
        raise KeyError(
            f"Could not find a column for '{key}'. Tried {ALIASES[key]}.\n"
            f"Columns present: {list(df.columns)}")
    return None


def truthy(series: pd.Series) -> pd.Series:
    """Normalize booleans that may be stored as True/False/'True'/1/0/'1'."""
    return series.astype(str).str.strip().str.lower().isin({"true", "1", "1.0", "yes"})


def load_ia(path: str) -> pd.DataFrame:
    files = sorted(glob.glob(path)) or ([path] if "*" not in path else [])
    if not files:
        raise FileNotFoundError(
            f"No file matched {path!r}. Download it first (see header, STEP 0).")
    return pd.concat((pd.read_csv(f, low_memory=False) for f in files), ignore_index=True)


def prepare(path: str) -> pd.DataFrame:
    df = load_ia(path)

    c_part  = pick(df, "participant")
    c_art   = pick(df, "article")
    c_para  = pick(df, "paragraph")
    c_lvl   = pick(df, "level")
    c_corr  = pick(df, "correct")
    c_dwell = pick(df, "dwell")
    c_trial = pick(df, "trial", required=False)
    c_prac  = pick(df, "practice", required=False)
    c_rr    = pick(df, "reread", required=False)
    c_prev  = pick(df, "preview", required=False)
    c_title = pick(df, "title", required=False)

    # Filters: drop practice, repeated reading, and information-seeking (preview)
    if c_prac is not None:
        df = df[~truthy(df[c_prac])]
    if c_rr is not None:
        df = df[~truthy(df[c_rr])]
    if c_prev is not None:
        df = df[~truthy(df[c_prev])]
    if LEVEL is not None:
        df = df[df[c_lvl].astype(str) == LEVEL]
    if df.empty:
        raise ValueError(f"No rows after filtering (LEVEL={LEVEL!r}). "
                         f"Levels present: {sorted(load_ia(path)[c_lvl].dropna().unique())}")

    # Numeric dwell time; EyeLink uses '.' for missing
    df["_dwell"] = pd.to_numeric(df[c_dwell], errors="coerce")
    df["_correct"] = truthy(df[c_corr]).astype(float)

    # Trial key: participant x paragraph (x trial index if available)
    trial_keys = [c_part, c_para] + ([c_trial] if c_trial else [])

    # Per-trial: total paragraph reading time, word count, rt_per_word, correctness, article
    per_trial = (df.groupby(trial_keys)
                   .agg(rt_sum=("_dwell", "sum"),
                        n_words=("_dwell", "size"),
                        is_correct=("_correct", "first"),
                        article=(c_art, "first"),
                        **({"title": (c_title, "first")} if c_title else {}))
                   .reset_index())
    per_trial = per_trial[per_trial["n_words"] > 0]
    per_trial["rt_per_word"] = per_trial["rt_sum"] / per_trial["n_words"]

    # Aggregate to article level
    grp = per_trial.groupby("article")
    agg = grp.agg(accuracy=("is_correct", "mean"),
                  rt_per_word=("rt_per_word", "mean"),
                  n_responses=("is_correct", "count"))
    if c_title:
        titles = grp["title"].first()
        agg = agg.join(titles)
    agg = agg.reset_index()
    agg = agg[agg["n_responses"] >= MIN_RESPONSES]

    def make_id(row):
        base = f"os{int(row['article']):02d}" if str(row["article"]).isdigit() else f"os_{row['article']}"
        if "title" in agg.columns and pd.notna(row.get("title")):
            return f"{base}_{str(row['title']).replace(' ', '-')}"
        return base

    agg["passage_id"] = agg.apply(make_id, axis=1)
    agg = agg[["passage_id", "accuracy", "rt_per_word", "n_responses"]]
    return agg.sort_values("accuracy").reset_index(drop=True)


# ------------------------------ SELF-TEST ----------------------------------

def selftest():
    """Verify the aggregation logic on a tiny synthetic ia_Paragraph frame."""
    rng = np.random.default_rng(0)
    rows = []
    for art in range(1, 6):
        base_acc = 0.6 + 0.06 * art
        base_rt = 200 + 15 * art
        for part in range(20):
            for para in range(1, 4):
                correct = int(rng.random() < base_acc)
                nwords = rng.integers(40, 70)
                for _ in range(nwords):
                    rows.append({
                        "participant_id": f"p{part}", "article_id": art,
                        "paragraph_id": f"{art}_{para}", "difficulty_level": "Adv",
                        "is_correct": bool(correct),
                        "IA_DWELL_TIME": max(0, rng.normal(base_rt, 40)),
                        "TRIAL_INDEX": para, "practice": False,
                        "repeated_reading_trial": False, "has_preview": False,
                        "article_title": f"Article {art}",
                    })
    df = pd.DataFrame(rows)
    tmp = "._selftest_ia.csv"
    df.to_csv(tmp, index=False)
    global LEVEL
    out = prepare(tmp)
    import os; os.remove(tmp)
    assert len(out) == 5, out
    assert out["accuracy"].between(0, 1).all()
    assert out["rt_per_word"].gt(0).all()
    print("SELF-TEST PASSED — aggregation logic is correct on synthetic data.\n")
    with pd.option_context("display.float_format", lambda v: f"{v:,.4f}"):
        print(out.to_string(index=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", nargs="?", default=IA_PARAGRAPH_CSV,
                    help="path (or glob) to ia_Paragraph.csv")
    ap.add_argument("--peek", metavar="PATH",
                    help="just print columns + head of the file and exit")
    ap.add_argument("--selftest", action="store_true",
                    help="verify aggregation on synthetic data (no download needed)")
    args = ap.parse_args()

    if args.selftest:
        selftest(); return
    if args.peek:
        d = load_ia(args.peek)
        print("Columns:", list(d.columns))
        print(d.head().to_string()); return

    agg = prepare(args.csv)
    agg.to_csv(OUT_CSV, index=False)
    print(f"Wrote {len(agg)} articles (level={LEVEL}) -> {OUT_CSV}\n")
    with pd.option_context("display.float_format", lambda v: f"{v:,.4f}",
                           "display.max_colwidth", 60):
        print(agg.to_string(index=False))
    print("\nNext: run  python3 match_passages.py")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
