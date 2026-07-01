#!/usr/bin/env python3
"""
extract_passages_and_questions.py

Extract the full passage texts and questions for the final selected passages.
Outputs a human-readable text file with all passages and their questions.
"""

from __future__ import annotations
import re
import sys
from pathlib import Path
import pandas as pd

# Selected passages from the filtered analysis
SELECTED_PASSAGES = [
    "os09_Why-you-should-start-work-at-10am",
    "os04_Will-drones-soon-be-delivering-packages-to-your-doorstep",
    "os10_The-Greek-island-where-time-is-running-out",
    "os15_A-new-form-of-lie-detector-test",
]

QA_TSV = "data/onestop-qa/human_experiments/prolific/qa.tsv"
ARTICLES_DIR = "data/onestop-qa/annotations/annotated_articles"
OUT_FILE = "final_passages_and_questions.txt"
LEVEL = "Adv"

ANNOTATION_RE = re.compile(r'</?[AD]\d+>')
ITEM_RE = re.compile(r"^os(\d+)_(\d+)_(\d+)_(\w+)$")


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


def extract_questions(filepath: Path) -> list:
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
            # Look ahead for answer options (a:, b:, c:, d:)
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


def main():
    # Load qa.tsv to get metadata
    df = pd.read_csv(QA_TSV, sep='\t', dtype=str)
    df = df[df["source"] == "Onestop"].copy()

    # Parse item_id
    parsed = df["item_id"].str.extract(ITEM_RE)
    parsed.columns = ["article", "para_num", "q_num", "level"]
    df = pd.concat([df, parsed], axis=1)
    df = df.dropna(subset=["article"])
    df["article"] = df["article"].astype(int)

    # Filter to selected level
    if LEVEL:
        df = df[df["level"] == LEVEL].copy()

    output = []
    output.append("=" * 80)
    output.append("FINAL SELECTED PASSAGES AND QUESTIONS")
    output.append("=" * 80)
    output.append("")
    output.append("Reading Level: Advanced")
    output.append("Filtered for guessability (removed items with >50% no-passage accuracy)")
    output.append("Matched on empirical difficulty (accuracy + reading time per word)")
    output.append("")

    for passage_id in SELECTED_PASSAGES:
        # Parse article number and title
        match = re.match(r'^os(\d+)_(.+)$', passage_id)
        if not match:
            continue
        article_num = int(match.group(1))
        title = match.group(2)

        output.append("=" * 80)
        output.append(f"PASSAGE: {passage_id}")
        output.append(f"Title: {title.replace('-', ' ')}")
        output.append("=" * 80)
        output.append("")

        # Load article file
        # Handle potential naming issues (apostrophes, etc.)
        article_file = Path(ARTICLES_DIR) / f"{title}.txt"
        if not article_file.exists():
            # Try variations
            alt_title = title.replace('-', ' ')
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
        # Wrap text at 80 characters for readability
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

        # Extract questions
        questions = extract_questions(article_file)
        output.append("--- COMPREHENSION QUESTIONS ---")
        output.append("")
        for i, q in enumerate(questions, 1):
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

    print(f"Wrote passages and questions -> {OUT_FILE}")
    print(f"Total passages: {len(SELECTED_PASSAGES)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
