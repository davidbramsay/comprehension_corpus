#!/usr/bin/env python3
"""
select_best_questions.py

Empirically select the best N questions per passage based on:
1. Passage-dependence: low guess accuracy (can't answer without reading)
2. Discrimination: moderate qa accuracy (not too easy/hard, ideally 0.5-0.8)
3. Reliability: sufficient response count

Output: Same passages but with exactly N questions each.
"""

from __future__ import annotations
import re
import sys
from pathlib import Path
import pandas as pd

# ------------------------------- CONFIG ------------------------------------
SELECTED_PASSAGES = [
    "os09_Why-you-should-start-work-at-10am",
    "os04_Will-drones-soon-be-delivering-packages-to-your-doorstep",
    "os10_The-Greek-island-where-time-is-running-out",
    "os15_A-new-form-of-lie-detector-test",
]

QA_TSV = "data/onestop-qa/human_experiments/prolific/qa.tsv"
GUESS_TSV = "data/onestop-qa/human_experiments/prolific/guess.tsv"
ARTICLES_DIR = "data/onestop-qa/annotations/annotated_articles"
OUT_FILE = "final_passages_and_questions.txt"
LEVEL = "Adv"
N_QUESTIONS = 10  # Questions per passage

# Scoring weights for question selection
WEIGHT_PASSAGE_DEPENDENCE = 2.0  # Low guess accuracy = good
WEIGHT_DISCRIMINATION = 1.0      # Moderate qa accuracy = good
WEIGHT_RESPONSE_COUNT = 0.5      # More responses = good

# Ideal ranges
IDEAL_QA_ACCURACY = 0.70  # Questions with accuracy near this are most discriminating
MAX_GUESS_ACCURACY = 0.50  # Questions above this are too guessable
# ---------------------------------------------------------------------------

ANNOTATION_RE = re.compile(r'</?[AD]\d+>')
ITEM_RE = re.compile(r"^os(\d+)_(\d+)_(\d+)_(\w+)$")


def score_row(answer_response) -> float | None:
    """Return 1.0 if correct, 0.0 if incorrect."""
    try:
        return 1.0 if int(float(answer_response)) == 0 else 0.0
    except (ValueError, TypeError):
        return None


def extract_article_text(filepath: Path, level: str) -> str:
    """Extract clean text at the specified reading level."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    level_lines = []
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith(f"{level}:"):
            text = line[len(level)+1:].strip()
            text = ANNOTATION_RE.sub('', text)
            text = re.sub(r'\s+', ' ', text).strip()
            if text:
                level_lines.append(text)

    return ' '.join(level_lines)


def extract_questions_from_file(filepath: Path) -> list:
    """Extract questions and answers from annotated article file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    questions = []
    lines = content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('Q:') or line.startswith('Q1:') or line.startswith('Q2:'):
            q_text = line.split(':', 1)[1].strip() if ':' in line else line
            answers = []
            j = i + 1
            while j < len(lines) and len(answers) < 4:
                ans_line = lines[j].strip()
                if ans_line.startswith('a:'):
                    answers.append(('a', ans_line[2:].strip()))
                elif ans_line.startswith('b:'):
                    answers.append(('b', ans_line[2:].strip()))
                elif ans_line.startswith('c:'):
                    answers.append(('c', ans_line[2:].strip()))
                elif ans_line.startswith('d:'):
                    answers.append(('d', ans_line[2:].strip()))
                elif ans_line.startswith('Q:') or ans_line.startswith('Q1:') or ans_line.startswith('Q2:') or ans_line.startswith('#'):
                    break
                j += 1

            if answers:
                questions.append({
                    'question': q_text,
                    'answers': answers,
                })
            i = j
        else:
            i += 1

    return questions


def compute_question_quality(qa_df, guess_df, level='Adv'):
    """
    Compute quality metrics for each question item.

    Returns DataFrame with:
    - item_id
    - qa_accuracy (with passage)
    - guess_accuracy (without passage)
    - n_responses
    - quality_score (higher = better)
    """
    # Process qa.tsv
    qa_df = qa_df[qa_df["source"] == "Onestop"].copy()
    parsed = qa_df["item_id"].str.extract(ITEM_RE)
    parsed.columns = ["article", "para_num", "q_num", "level"]
    qa_df = pd.concat([qa_df, parsed], axis=1)
    qa_df = qa_df.dropna(subset=["article"])

    if level:
        qa_df = qa_df[qa_df["level"] == level].copy()

    qa_df["correct"] = qa_df["answer_response"].apply(score_row)
    qa_df = qa_df.dropna(subset=["correct"])

    # Aggregate per item
    qa_agg = (qa_df.groupby("item_id")
              .agg(qa_accuracy=("correct", "mean"),
                   n_responses=("correct", "count"))
              .reset_index())

    # Process guess.tsv
    guess_df = guess_df[guess_df["source"] == "Onestop"].copy()
    guess_df["correct"] = guess_df["answer_response"].apply(score_row)
    guess_df = guess_df.dropna(subset=["correct"])

    guess_agg = (guess_df.groupby("item_id")
                 .agg(guess_accuracy=("correct", "mean"),
                      n_guess_responses=("correct", "count"))
                 .reset_index())

    # Merge
    merged = qa_agg.merge(guess_agg, on="item_id", how="left")
    merged["guess_accuracy"] = merged["guess_accuracy"].fillna(0.25)  # Default to chance if no guess data

    # Compute quality score
    # 1. Passage-dependence: reward LOW guess accuracy
    merged["passage_dependence"] = 1.0 - merged["guess_accuracy"]

    # 2. Discrimination: reward qa_accuracy near IDEAL (not too easy/hard)
    merged["discrimination"] = 1.0 - abs(merged["qa_accuracy"] - IDEAL_QA_ACCURACY)

    # 3. Response count: normalize to 0-1
    max_n = merged["n_responses"].max()
    merged["response_reliability"] = merged["n_responses"] / max_n if max_n > 0 else 0

    # Overall quality score (higher = better)
    merged["quality_score"] = (
        WEIGHT_PASSAGE_DEPENDENCE * merged["passage_dependence"] +
        WEIGHT_DISCRIMINATION * merged["discrimination"] +
        WEIGHT_RESPONSE_COUNT * merged["response_reliability"]
    )

    return merged


def select_best_questions_for_article(article_num: int, all_questions: list,
                                       quality_df: pd.DataFrame, n: int) -> list:
    """
    Select the best N questions for an article based on quality scores.

    Returns list of question indices (0-based) to keep.
    """
    # Filter quality_df to this article
    article_items = quality_df[quality_df["item_id"].str.startswith(f"os{article_num}_")].copy()

    # Parse question number from item_id (os<article>_<para>_<question>_<level>)
    article_items["q_num"] = article_items["item_id"].str.extract(r"_(\d+)_\w+$")[0].astype(int)

    # Sort by quality score (descending)
    article_items = article_items.sort_values("quality_score", ascending=False)

    # Select top N
    selected_q_nums = article_items.head(n)["q_num"].tolist()

    # Map to 0-based indices in the questions list
    # Questions are numbered 1, 2, 3... in the file
    selected_indices = [q_num - 1 for q_num in selected_q_nums if q_num - 1 < len(all_questions)]

    # If we don't have enough questions with quality data, add more by index
    if len(selected_indices) < n:
        all_indices = set(range(len(all_questions)))
        remaining = list(all_indices - set(selected_indices))
        selected_indices.extend(remaining[:n - len(selected_indices)])

    return sorted(selected_indices[:n])


def main():
    # Load data
    print("Loading qa.tsv and guess.tsv...")
    qa_df = pd.read_csv(QA_TSV, sep="\t", dtype=str)
    guess_df = pd.read_csv(GUESS_TSV, sep="\t", dtype=str)

    # Compute question quality
    print("Computing question quality scores...\n")
    quality_df = compute_question_quality(qa_df, guess_df, LEVEL)

    # Generate output
    output = []
    output.append("=" * 80)
    output.append("FINAL SELECTED PASSAGES AND QUESTIONS")
    output.append("=" * 80)
    output.append("")
    output.append(f"Reading Level: Advanced")
    output.append(f"Questions per passage: {N_QUESTIONS} (empirically selected)")
    output.append("")
    output.append("Question Selection Criteria:")
    output.append("  1. Passage-dependence: Low guess accuracy (can't answer without reading)")
    output.append(f"  2. Discrimination: QA accuracy near {IDEAL_QA_ACCURACY} (not too easy/hard)")
    output.append("  3. Reliability: Sufficient response count")
    output.append("")

    for passage_id in SELECTED_PASSAGES:
        # Parse article number and title
        match = re.match(r'^os(\d+)_(.+)$', passage_id)
        if not match:
            continue
        article_num = int(match.group(1))
        title = match.group(2)

        print(f"Processing {passage_id}...")

        output.append("=" * 80)
        output.append(f"PASSAGE: {passage_id}")
        output.append(f"Title: {title.replace('-', ' ')}")
        output.append("=" * 80)
        output.append("")

        # Load article file
        article_file = Path(ARTICLES_DIR) / f"{title}.txt"
        if not article_file.exists():
            for f in Path(ARTICLES_DIR).glob("*.txt"):
                if f.stem.replace(' ', '-').replace("'", "") == title.replace("'", ""):
                    article_file = f
                    break

        if not article_file.exists():
            output.append(f"[Article file not found: {title}]")
            output.append("")
            continue

        # Extract full text
        text = extract_article_text(article_file, LEVEL)
        output.append("--- FULL PASSAGE TEXT (Advanced Level) ---")
        output.append("")
        words = text.split()
        line = ""
        for word in words:
            if len(line) + len(word) + 1 <= 80:
                line += word + " "
            else:
                output.append(line.strip())
                line = word + " "
        if line:
            output.append(line.strip())
        output.append("")

        # Extract all questions
        all_questions = extract_questions_from_file(article_file)

        # Select best N questions
        selected_indices = select_best_questions_for_article(
            article_num, all_questions, quality_df, N_QUESTIONS
        )

        selected_questions = [all_questions[i] for i in selected_indices if i < len(all_questions)]

        # Display quality info
        article_quality = quality_df[quality_df["item_id"].str.startswith(f"os{article_num:02d}_")].copy()
        if not article_quality.empty:
            output.append(f"--- QUESTION SELECTION (selected {len(selected_questions)} of {len(all_questions)} available) ---")
            output.append("")
            article_quality["q_num"] = article_quality["item_id"].str.extract(r"_(\d+)_\w+$")[0].astype(int)
            article_quality_sorted = article_quality.sort_values("quality_score", ascending=False)

            for _, row in article_quality_sorted.head(N_QUESTIONS).iterrows():
                q_num = row["q_num"]
                output.append(
                    f"  Q{q_num}: QA_acc={row['qa_accuracy']:.2f}, "
                    f"Guess_acc={row['guess_accuracy']:.2f}, "
                    f"N={row['n_responses']:.0f}, "
                    f"Quality={row['quality_score']:.2f}"
                )
            output.append("")

        output.append("--- COMPREHENSION QUESTIONS ---")
        output.append("")
        for i, q in enumerate(selected_questions, 1):
            output.append(f"Question {i}: {q['question']}")
            for letter, ans_text in q['answers']:
                output.append(f"  {letter}) {ans_text}")
                if letter == 'a':
                    output.append(f"     [CORRECT ANSWER per STARC schema]")
            output.append("")

        output.append("")

    # Write output
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output))

    print(f"\n✓ Wrote passages and questions -> {OUT_FILE}")
    print(f"✓ {N_QUESTIONS} questions per passage (empirically selected)")
    print(f"✓ Total passages: {len(SELECTED_PASSAGES)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
