import argparse
import json
import os
import random

from dotenv import load_dotenv
from openai import APIConnectionError

from quizme.llm import ask_question, grade
from quizme.notes import get_notes, load_sections, trim

def run_quiz(sections, rounds):
    scores = []
    for i in range(rounds):
        title, body = random.choice(sections)
        notes = trim(body)
        question = ask_question(title, notes)

        print(f"\n[{i + 1}/{rounds}] {title}\n{question}")
        answer = input("> ")

        if answer.strip().lower() == "q":
            break

        try:
            result = grade(question, notes, answer)
            score = max(0, min(10, int(result["score"])))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            print("Couldn't grade that one, skipping it.")
            continue

        print(f"\nScore: {score}/10")
        print(f"Got right: {result['correct'] or 'nothing yet'}")
        print(f"Missed: {result['missed'] or 'nothing'}")
        print(f"Expected answer: {result['expected']}")
        scores.append(score)

        score = max(0, min(10, int(result["score"])))
        scores.append(score)

    if scores:
        print(f"\nAverage: {sum(scores) / len(scores):.1f}/10")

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
        print("Can't reach Ollama. Is it running?")