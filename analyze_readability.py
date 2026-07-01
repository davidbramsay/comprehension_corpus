#!/usr/bin/env python3
"""
analyze_readability.py

Compute readability metrics (Flesch-Kincaid Grade, Flesch Reading Ease,
Dale-Chall) for each article and cross-check against empirical difficulty.

This helps verify whether the empirically-matched set is also readability-
matched, and flags passages where the two signals disagree sharply.
"""

from __future__ import annotations
import re
import sys
from pathlib import Path
import pandas as pd
import textstat

# ------------------------------- CONFIG ------------------------------------
ARTICLES_DIR = "data/onestop-qa/annotations/annotated_articles"
DIFFICULTY_CSV = "passage_difficulty_input.csv"
OUT_CSV = "readability_analysis.csv"
LEVEL = "Adv"  # Extract this reading level from the multi-level files
# ---------------------------------------------------------------------------

# STARC annotation pattern: <A1>, <D2>, etc.
ANNOTATION_RE = re.compile(r'</?[AD]\d+>')


def extract_article_text(filepath: Path, level: str) -> str:
    """
    Extract clean text at the specified reading level from a STARC-annotated
    article file.

    The files have sections like:
        Adv: <A1>This is advanced text</A1> more text.
        Int: <A1>This is intermediate text</A1> more text.
        Ele: <A1>This is elementary text</A1> more text.
        Q: question text
        a: answer text
        ...

    We extract lines starting with "Adv:" / "Int:" / "Ele:" (based on `level`),
    strip STARC tags, concatenate them, and return the clean passage text.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract lines for the target level
    level_lines = []
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith(f"{level}:"):
            # Remove the "Adv:" / "Int:" / "Ele:" prefix
            text = line[len(level)+1:].strip()
            # Remove STARC annotation tags
            text = ANNOTATION_RE.sub('', text)
            # Clean up extra whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            if text:
                level_lines.append(text)

    return ' '.join(level_lines)


def compute_readability(text: str) -> dict:
    """Compute Flesch-Kincaid Grade, Flesch Reading Ease, and Dale-Chall."""
    return {
        'flesch_kincaid_grade': textstat.flesch_kincaid_grade(text),
        'flesch_reading_ease': textstat.flesch_reading_ease(text),
        'dale_chall_score': textstat.dale_chall_readability_score(text),
    }


def main():
    # Load empirical difficulty
    difficulty = pd.read_csv(DIFFICULTY_CSV)

    # Parse article titles from passage_id (format: "os01_Article-Title")
    difficulty['article_num'] = difficulty['passage_id'].str.extract(r'^os(\d+)_')[0].astype(int)
    difficulty['article_title'] = difficulty['passage_id'].str.replace(r'^os\d+_', '', regex=True)

    # Compute readability for each article
    readability_rows = []
    articles_dir = Path(ARTICLES_DIR)

    for _, row in difficulty.iterrows():
        title = row['article_title']
        # Match article file (handle potential naming variations)
        article_file = articles_dir / f"{title}.txt"

        if not article_file.exists():
            print(f"Warning: article file not found for {title}")
            readability_rows.append({
                'passage_id': row['passage_id'],
                'flesch_kincaid_grade': None,
                'flesch_reading_ease': None,
                'dale_chall_score': None,
            })
            continue

        # Extract text and compute readability
        text = extract_article_text(article_file, LEVEL)
        if not text:
            print(f"Warning: no text extracted for {title} at level {LEVEL}")
            readability_rows.append({
                'passage_id': row['passage_id'],
                'flesch_kincaid_grade': None,
                'flesch_reading_ease': None,
                'dale_chall_score': None,
            })
            continue

        metrics = compute_readability(text)
        readability_rows.append({
            'passage_id': row['passage_id'],
            **metrics
        })

    readability_df = pd.DataFrame(readability_rows)

    # Merge with empirical difficulty
    result = difficulty.merge(readability_df, on='passage_id')

    # Add standardized scores for comparison
    for col in ['accuracy', 'rt_per_word', 'flesch_kincaid_grade',
                'flesch_reading_ease', 'dale_chall_score']:
        if col in result.columns and result[col].notna().any():
            mean = result[col].mean()
            std = result[col].std()
            result[f'z_{col}'] = (result[col] - mean) / std if std > 0 else 0

    # Compute composite empirical difficulty (as in match_passages.py)
    # difficulty = z(1-accuracy) + z(rt_per_word)
    result['z_inv_accuracy'] = -result['z_accuracy']  # lower accuracy = harder
    result['empirical_difficulty'] = result['z_inv_accuracy'] + result['z_rt_per_word']

    # Flag disagreements: empirical vs readability
    # Use FK grade as primary readability signal (higher grade = harder)
    if 'z_flesch_kincaid_grade' in result.columns:
        result['difficulty_mismatch'] = abs(
            result['empirical_difficulty'] - result['z_flesch_kincaid_grade']
        )

    # Select and order columns
    output_cols = [
        'passage_id', 'accuracy', 'rt_per_word', 'n_responses',
        'flesch_kincaid_grade', 'flesch_reading_ease', 'dale_chall_score',
        'empirical_difficulty', 'difficulty_mismatch'
    ]
    result_out = result[[c for c in output_cols if c in result.columns]]

    # Save and display
    result_out.to_csv(OUT_CSV, index=False)
    print(f"Wrote readability analysis -> {OUT_CSV}\n")

    with pd.option_context("display.float_format", lambda v: f"{v:,.2f}",
                           "display.max_colwidth", 50,
                           "display.width", 200):
        print(result_out.to_string(index=False))

    # Highlight sharp disagreements (z-score difference > 1.0)
    if 'difficulty_mismatch' in result_out.columns:
        print("\n=== Sharp disagreements (empirical vs readability) ===")
        mismatches = result_out[result_out['difficulty_mismatch'] > 1.0].copy()
        if len(mismatches) > 0:
            print(mismatches[['passage_id', 'empirical_difficulty',
                              'flesch_kincaid_grade', 'difficulty_mismatch']].to_string(index=False))
        else:
            print("No sharp disagreements found (all within 1 SD).")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
