import argparse
import json
import os
import random

from dotenv import load_dotenv
from openai import APIConnectionError
from rich.console import Console

from quizme.llm import ask_question, grade
from quizme.notes import get_notes, load_sections, trim

console = Console(highlight=False)


def show(text, style=None):
    console.print(text, style=style, markup=False)


def score_color(score):
    if score >= 7:
        return "bold green"
    if score >= 4:
        return "bold yellow"
    return "bold red"


def run_quiz(sections, rounds):
    scores = []
    for i in range(rounds):
        title, body = random.choice(sections)
        notes = trim(body)

        with console.status("Thinking of a question..."):
            question = ask_question(title, notes)

        show(f"\n[{i + 1}/{rounds}] {title}", "bold cyan")
        show(question, "bold")
        answer = input("> ")

        if answer.strip().lower() == "q":
            break

        try:
            with console.status("Grading..."):
                result = grade(question, notes, answer)
            score = max(0, min(10, int(result["score"])))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            show("Couldn't grade that one, skipping it.", "red")
            continue

        show(f"\nScore: {score}/10", score_color(score))
        show(f"Got right: {result['correct'] or 'nothing yet'}", "green")
        show(f"Missed: {result['missed'] or 'nothing'}", "yellow")
        show(f"Expected answer: {result['expected']}", "cyan")
        scores.append(score)

    if scores:
        average = sum(scores) / len(scores)
        show(f"\nAverage: {average:.1f}/10", score_color(average))

def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Quiz yourself on your notes.")
    parser.add_argument("notes", nargs="?", default=os.getenv("NOTES_PATH"))
    parser.add_argument("-n", "--rounds", type=int, default=5)
    args = parser.parse_args()

    if not args.notes:
        parser.error("give a notes file, or set NOTES_PATH in .env")

    try:
        sections = load_sections(get_notes(args.notes))
    except FileNotFoundError:
        parser.error("notes file not found")
    if not sections:
        parser.error("no sections found (it looks for ###, #### and ##### headings)")

    try:
        run_quiz(sections, args.rounds)
    except APIConnectionError:
        show("Can't reach Ollama. Is it running?", "red")