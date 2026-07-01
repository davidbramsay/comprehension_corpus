#!/usr/bin/env python3
"""
select_best_questions_v2.py

Fixed version that properly maps questions from files to item_ids.
Uses the actual paragraph+question structure from the annotated files.
"""

from __future__ import annotations
import re
import sys
from pathlib import Path
import pandas as pd

# ------------------------------- CONFIG ------------------------------------
SELECTED_PASSAGES = [
    ("os09_Why-you-should-start-work-at-10am", 9),
    ("os04_Will-drones-soon-be-delivering-packages-to-your-doorstep", 4),
    ("os10_The-Greek-island-where-time-is-running-out", 10),
    ("os15_A-new-form-of-lie-detector-test", 15),
]

QA_TSV = "data/onestop-qa/human_experiments/prolific/qa.tsv"
GUESS_TSV = "data/onestop-qa/human_experiments/prolific/guess.tsv"
ARTICLES_DIR = "data/onestop-qa/annotations/annotated_articles"
OUT_FILE = "final_passages_and_questions.txt"
LEVEL = "Adv"
N_QUESTIONS = 10  # Questions per passage

# Scoring weights
WEIGHT_PASSAGE_DEPENDENCE = 2.0
WEIGHT_DISCRIMINATION = 1.0
WEIGHT_RESPONSE_COUNT = 0.5

IDEAL_QA_ACCURACY = 0.70
# ---------------------------------------------------------------------------

ANNOTATION_RE = re.compile(r'</?[AD]\d+>')
ITEM_RE = re.compile(r"^os(\d+)_(\d+)_(\d+)_(\w+)$")


def score_row(answer_response) -> float | None:
    try:
        return 1.0 if int(float(answer_response)) == 0 else 0.0
    except (ValueError, TypeError):
        return None


def extract_article_text(filepath: Path, level: str) -> str:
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


def extract_questions_with_context(filepath: Path) -> list:
    """
    Extract questions from file, tracking which paragraph section they're in.
    Returns list of dicts with 'question', 'answers', 'paragraph_section' (estimated).
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    questions = []
    paragraph_num = 0
    question_in_para = 0

    lines = content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Track paragraph boundaries
        if line.startswith('# Paragraph'):
            paragraph_num += 1
            question_in_para = 0

        # Extract question
        if line.startswith('Q:') or line.startswith('Q1:') or line.startswith('Q2:'):
            question_in_para += 1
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
                    'paragraph_num': paragraph_num,
                    'question_in_para': question_in_para,
                    'file_position': len(questions),  # Sequential position in file
                })
            i = j
        else:
            i += 1

    return questions


def compute_question_quality(qa_df, guess_df, level='Adv'):
    """Compute quality metrics for each question item."""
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
    merged["guess_accuracy"] = merged["guess_accuracy"].fillna(0.25)

    # Compute quality score
    merged["passage_dependence"] = 1.0 - merged["guess_accuracy"]
    merged["discrimination"] = 1.0 - abs(merged["qa_accuracy"] - IDEAL_QA_ACCURACY)
    max_n = merged["n_responses"].max()
    merged["response_reliability"] = merged["n_responses"] / max_n if max_n > 0 else 0

    merged["quality_score"] = (
        WEIGHT_PASSAGE_DEPENDENCE * merged["passage_dependence"] +
        WEIGHT_DISCRIMINATION * merged["discrimination"] +
        WEIGHT_RESPONSE_COUNT * merged["response_reliability"]
    )

    return merged


def select_best_questions_for_article(article_num: int, all_questions: list,
                                       quality_df: pd.DataFrame, n: int) -> tuple:
    """
    Select the best N questions for an article.
    Returns: (selected_questions, quality_info)
    """
    # Filter quality_df to this article
    article_items = quality_df[quality_df["item_id"].str.startswith(f"os{article_num}_")].copy()

    # Parse paragraph and question numbers from item_id
    article_items[["para", "q"]] = article_items["item_id"].str.extract(r"_(\d+)_(\d+)_")[
        [0, 1]
    ].astype(int)

    # Build a mapping from (para, q) to quality score
    quality_map = {}
    for _, row in article_items.iterrows():
        key = (row["para"], row["q"])
        if key not in quality_map:
            quality_map[key] = row
        else:
            # If duplicate, keep higher quality
            if row["quality_score"] > quality_map[key]["quality_score"]:
                quality_map[key] = row

    # Score each question in our file based on quality_map
    scored_questions = []
    for q in all_questions:
        key = (q["paragraph_num"], q["question_in_para"])
        if key in quality_map:
            scored_questions.append({
                'question': q,
                'quality': quality_map[key],
            })
        else:
            # Question not in quality data - assign low score
            scored_questions.append({
                'question': q,
                'quality': None,
            })

    # Sort by quality score (None goes to end)
    scored_questions.sort(
        key=lambda x: x['quality']['quality_score'] if x['quality'] is not None else -1,
        reverse=True
    )

    # Select top N
    selected = scored_questions[:n]

    return (
        [s['question'] for s in selected],
        [s['quality'] for s in selected if s['quality'] is not None]
    )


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

    for passage_id, article_num in SELECTED_PASSAGES:
        title = passage_id.replace(f"os{article_num:02d}_", "")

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

        # Extract questions with context
        all_questions = extract_questions_with_context(article_file)

        # Select best N
        selected_questions, quality_info = select_best_questions_for_article(
            article_num, all_questions, quality_df, N_QUESTIONS
        )

        # Display selection info
        output.append(f"--- QUESTION SELECTION (selected {len(selected_questions)} of {len(all_questions)} available) ---")
        output.append("")
        if quality_info:
            output.append("Top questions by quality score:")
            for qi in quality_info[:10]:
                output.append(
                    f"  Para {int(qi['para'])}, Q{int(qi['q'])}: "
                    f"QA_acc={qi['qa_accuracy']:.2f}, "
                    f"Guess_acc={qi['guess_accuracy']:.2f}, "
                    f"N={qi['n_responses']:.0f}, "
                    f"Quality={qi['quality_score']:.2f}"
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
