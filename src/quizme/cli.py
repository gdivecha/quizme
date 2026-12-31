import argparse
import json
import os

from dotenv import load_dotenv
from openai import APIConnectionError
from rich.console import Console

from quizme.llm import ask_question, grade
from quizme.notes import get_notes, load_sections, trim
from quizme.scores import clear_history, pick_section, save_attempt, weakest_topics
from quizme.chat import run_chat                          # with the imports

console = Console(highlight=False)

NO_ANSWER = {"", "idk", "i dont know", "dont know", "no idea", "not sure"}


def show(text, style=None):
    console.print(text, style=style, markup=False)


def score_color(score):
    if score >= 7:
        return "bold green"
    if score >= 4:
        return "bold yellow"
    return "bold red"


def is_no_answer(answer):
    cleaned = answer.lower().replace("'", "").replace("’", "").strip(" .!?")
    return cleaned in NO_ANSWER


def run_quiz(sections, rounds):
    scores = []
    for i in range(rounds):
        title, body = pick_section(sections)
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

        # The AI judges whether an answer was given; the code sets the 0.
        if is_no_answer(answer) or not result.get("attempted", True):
            score = 0
            result["correct"] = ""

        show(f"\nScore: {score}/10", score_color(score))
        show(f"Got right: {result['correct'] or 'Nothing yet'}", "green")
        show(f"Missed: {result['missed'] or 'Nothing'}", "yellow")
        show(f"Expected answer: {result['expected']}", "cyan")

        scores.append(score)
        save_attempt(title, question, answer, score, result["missed"])

    if scores:
        average = sum(scores) / len(scores)
        show(f"\nAverage: {average:.1f}/10", score_color(average))

        weak = weakest_topics()
        if weak:
            show("\nWeakest topics:", "bold")
            for topic, avg in weak:
                show(f"  {avg:.1f}/10  {topic}", score_color(avg))


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Quiz yourself on your notes.")
    parser.add_argument("notes", nargs="?", default=os.getenv("NOTES_PATH"))
    parser.add_argument("-n", "--rounds", type=int, default=5)
    parser.add_argument("--chat", action="store_true", help="review topics you were quizzed on")
    parser.add_argument("--reset", action="store_true", help="delete all saved scores")
    args = parser.parse_args()

    if args.reset:
        if input("Delete all saved scores? (y/n) ").strip().lower() == "y":
            clear_history()
            show("History cleared.", "green")
        return

    if not args.notes:
        parser.error("give a notes file, or set NOTES_PATH in .env")

    try:
        sections = load_sections(get_notes(args.notes))
    except FileNotFoundError:
        parser.error("notes file not found")
    if not sections:
        parser.error("no sections found (it looks for ###, #### and ##### headings)")

    try:
        if args.chat:
            run_chat(sections)
        else:
            run_quiz(sections, args.rounds)
    except APIConnectionError:
        show("Can't reach Ollama. Is it running?", "red")
        