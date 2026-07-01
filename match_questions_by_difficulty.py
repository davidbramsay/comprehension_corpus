#!/usr/bin/env python3
"""
match_questions_by_difficulty.py

Select 10 questions per passage such that the DIFFICULTY DISTRIBUTION is
matched across all 4 passages. This ensures counterbalancing doesn't confound
passage effects with question difficulty.

Strategy:
- Stratified sampling: each passage gets similar numbers of easy/medium/hard questions
- Match both mean and SD of question difficulty across passages
- Prioritize passage-dependence within each difficulty stratum
"""

from __future__ import annotations
import re
import sys
from pathlib import Path
import pandas as pd
import numpy as np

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
N_QUESTIONS = 10

# Stratification: number of questions per difficulty level
# Easy: QA accuracy > 0.75
# Medium: QA accuracy 0.50 - 0.75
# Hard: QA accuracy < 0.50
EASY_COUNT = 3
MEDIUM_COUNT = 5
HARD_COUNT = 2

# Passage-dependence threshold
MAX_GUESS_ACCURACY = 0.50  # Exclude questions with guess_acc > this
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
    """Extract questions from file with paragraph context."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    questions = []
    paragraph_num = 0
    question_in_para = 0

    lines = content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()

        if line.startswith('# Paragraph'):
            paragraph_num += 1
            question_in_para = 0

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
                    'file_position': len(questions),
                })
            i = j
        else:
            i += 1

    return questions


def compute_question_metrics(qa_df, guess_df, level='Adv'):
    """Compute difficulty and passage-dependence metrics for each question."""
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
    merged["guess_accuracy"] = merged["guess_accuracy"].fillna(0.25)

    # Compute difficulty (higher = harder)
    # difficulty = 1 - accuracy (lower accuracy = harder)
    merged["difficulty"] = 1.0 - merged["qa_accuracy"]

    # Passage-dependence
    merged["passage_dependent"] = merged["guess_accuracy"] <= MAX_GUESS_ACCURACY

    return merged


def stratified_question_selection(article_num: int, all_questions: list,
                                   metrics_df: pd.DataFrame) -> tuple:
    """
    Select questions using stratified sampling by difficulty.
    Returns: (selected_questions, selection_info_df)
    """
    # Filter metrics to this article
    article_metrics = metrics_df[metrics_df["item_id"].str.startswith(f"os{article_num}_")].copy()

    # Parse paragraph and question numbers
    article_metrics[["para", "q"]] = article_metrics["item_id"].str.extract(r"_(\d+)_(\d+)_")[
        [0, 1]
    ].astype(int)

    # Map to file questions
    question_data = []
    for q in all_questions:
        key = (q["paragraph_num"], q["question_in_para"])
        matching = article_metrics[
            (article_metrics["para"] == key[0]) & (article_metrics["q"] == key[1])
        ]

        if len(matching) > 0:
            row = matching.iloc[0]
            question_data.append({
                'question': q,
                'qa_accuracy': row['qa_accuracy'],
                'guess_accuracy': row['guess_accuracy'],
                'difficulty': row['difficulty'],
                'passage_dependent': row['passage_dependent'],
                'n_responses': row['n_responses'],
                'para': key[0],
                'q': key[1],
            })

    if not question_data:
        print(f"Warning: No matching questions found for article {article_num}")
        return all_questions[:N_QUESTIONS], pd.DataFrame()

    q_df = pd.DataFrame(question_data)

    # Filter to passage-dependent questions only
    q_df = q_df[q_df['passage_dependent']].copy()

    if len(q_df) < N_QUESTIONS:
        print(f"Warning: Only {len(q_df)} passage-dependent questions for article {article_num}")
        # Fill with remaining questions
        remaining = [q for q in all_questions if q not in [r['question'] for _, r in q_df.iterrows()]]
        selected = list(q_df['question']) + remaining[:N_QUESTIONS - len(q_df)]
        return selected, q_df

    # Stratify by difficulty
    q_df['stratum'] = pd.cut(
        q_df['qa_accuracy'],
        bins=[0, 0.50, 0.75, 1.01],
        labels=['hard', 'medium', 'easy']
    )

    # Select from each stratum
    selected_questions = []
    selection_info = []

    for stratum, target_count in [('easy', EASY_COUNT), ('medium', MEDIUM_COUNT), ('hard', HARD_COUNT)]:
        stratum_qs = q_df[q_df['stratum'] == stratum].copy()

        if len(stratum_qs) == 0:
            # No questions in this stratum - will fill from other strata
            continue

        # Within stratum, prioritize by passage-dependence (low guess accuracy)
        stratum_qs = stratum_qs.sort_values(['guess_accuracy', 'difficulty'])

        # Select top N from this stratum
        n_select = min(target_count, len(stratum_qs))
        selected = stratum_qs.head(n_select)

        selected_questions.extend(selected['question'].tolist())
        selection_info.append(selected)

    # If we don't have enough, fill with remaining passage-dependent questions
    if len(selected_questions) < N_QUESTIONS:
        remaining = q_df[~q_df['question'].isin(selected_questions)].copy()
        remaining = remaining.sort_values('guess_accuracy')
        n_needed = N_QUESTIONS - len(selected_questions)
        selected_questions.extend(remaining.head(n_needed)['question'].tolist())
        selection_info.append(remaining.head(n_needed))

    # Combine selection info
    if selection_info:
        selection_df = pd.concat(selection_info, ignore_index=True)
    else:
        selection_df = pd.DataFrame()

    return selected_questions[:N_QUESTIONS], selection_df


def main():
    print("Loading qa.tsv and guess.tsv...")
    qa_df = pd.read_csv(QA_TSV, sep="\t", dtype=str)
    guess_df = pd.read_csv(GUESS_TSV, sep="\t", dtype=str)

    print("Computing question metrics...\n")
    metrics_df = compute_question_metrics(qa_df, guess_df, LEVEL)

    # Store all selection info for cross-passage analysis
    all_selections = {}

    output = []
    output.append("=" * 80)
    output.append("DIFFICULTY-MATCHED PASSAGES AND QUESTIONS")
    output.append("=" * 80)
    output.append("")
    output.append(f"Reading Level: Advanced")
    output.append(f"Questions per passage: {N_QUESTIONS}")
    output.append("")
    output.append("Question Selection Method: STRATIFIED DIFFICULTY MATCHING")
    output.append(f"  - Each passage receives {EASY_COUNT} easy (QA acc > 0.75)")
    output.append(f"  - Each passage receives {MEDIUM_COUNT} medium (QA acc 0.50-0.75)")
    output.append(f"  - Each passage receives {HARD_COUNT} hard (QA acc < 0.50)")
    output.append(f"  - Within each stratum, prioritized by passage-dependence (guess acc < {MAX_GUESS_ACCURACY})")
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

        # Extract passage text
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
        all_questions = extract_questions_with_context(article_file)

        # Stratified selection
        selected_questions, selection_df = stratified_question_selection(
            article_num, all_questions, metrics_df
        )

        # Store for cross-passage analysis
        all_selections[passage_id] = selection_df

        # Display selection statistics
        output.append(f"--- QUESTION SELECTION (selected {len(selected_questions)} of {len(all_questions)} total) ---")
        output.append("")

        if not selection_df.empty:
            output.append("Difficulty Distribution:")
            stratum_counts = selection_df['stratum'].value_counts().to_dict()
            output.append(f"  Easy (QA acc > 0.75):     {stratum_counts.get('easy', 0)} questions")
            output.append(f"  Medium (QA acc 0.50-0.75): {stratum_counts.get('medium', 0)} questions")
            output.append(f"  Hard (QA acc < 0.50):     {stratum_counts.get('hard', 0)} questions")
            output.append("")
            output.append(f"  Mean difficulty:  {selection_df['difficulty'].mean():.3f}")
            output.append(f"  SD difficulty:    {selection_df['difficulty'].std():.3f}")
            output.append(f"  Mean QA accuracy: {selection_df['qa_accuracy'].mean():.3f}")
            output.append(f"  Range:            {selection_df['qa_accuracy'].min():.2f} - {selection_df['qa_accuracy'].max():.2f}")
            output.append("")
            output.append("Passage-dependence:")
            output.append(f"  Mean guess accuracy: {selection_df['guess_accuracy'].mean():.3f}")
            output.append(f"  Questions with guess_acc=0.00: {(selection_df['guess_accuracy'] == 0).sum()}/{len(selection_df)}")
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

    # Cross-passage matching statistics
    output.append("=" * 80)
    output.append("CROSS-PASSAGE MATCHING QUALITY")
    output.append("=" * 80)
    output.append("")

    if all_selections:
        summary_data = []
        for passage_id, sel_df in all_selections.items():
            if not sel_df.empty:
                summary_data.append({
                    'passage': passage_id.split('_')[0],
                    'n_questions': len(sel_df),
                    'mean_difficulty': sel_df['difficulty'].mean(),
                    'sd_difficulty': sel_df['difficulty'].std(),
                    'mean_qa_acc': sel_df['qa_accuracy'].mean(),
                    'mean_guess_acc': sel_df['guess_accuracy'].mean(),
                    'n_easy': (sel_df['stratum'] == 'easy').sum() if 'stratum' in sel_df else 0,
                    'n_medium': (sel_df['stratum'] == 'medium').sum() if 'stratum' in sel_df else 0,
                    'n_hard': (sel_df['stratum'] == 'hard').sum() if 'stratum' in sel_df else 0,
                })

        summary_df = pd.DataFrame(summary_data)

        output.append("Question Difficulty by Passage:")
        output.append("")
        for _, row in summary_df.iterrows():
            output.append(f"  {row['passage']}: Mean difficulty={row['mean_difficulty']:.3f} (SD={row['sd_difficulty']:.3f}), "
                         f"Easy/Med/Hard={row['n_easy']}/{row['n_medium']}/{row['n_hard']}")
        output.append("")

        output.append("Matching Quality Metrics:")
        output.append(f"  Range of mean difficulties: {summary_df['mean_difficulty'].min():.3f} - {summary_df['mean_difficulty'].max():.3f}")
        output.append(f"  SD of mean difficulties:    {summary_df['mean_difficulty'].std():.3f}")
        output.append(f"  Range of SDs:               {summary_df['sd_difficulty'].min():.3f} - {summary_df['sd_difficulty'].max():.3f}")
        output.append("")
        output.append(f"Result: {'EXCELLENT' if summary_df['mean_difficulty'].std() < 0.05 else 'GOOD' if summary_df['mean_difficulty'].std() < 0.10 else 'MODERATE'} match")
        output.append(f"  (SD of means < 0.05 = excellent, < 0.10 = good, < 0.15 = moderate)")
        output.append("")

        # Save summary for publication
        summary_df.to_csv("question_difficulty_summary.csv", index=False)
        output.append("Saved: question_difficulty_summary.csv")
        output.append("")

    # Write output
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output))

    print(f"\n✓ Wrote passages and questions -> {OUT_FILE}")
    print(f"✓ {N_QUESTIONS} questions per passage (stratified by difficulty)")
    print(f"✓ Total passages: {len(SELECTED_PASSAGES)}")
    print(f"✓ Matching quality statistics saved to question_difficulty_summary.csv")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
