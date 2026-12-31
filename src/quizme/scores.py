import json
import random
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path.home() / ".quizme" / "history.json"

def load_history():
    if not HISTORY_FILE.exists():
        return []
    return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))

def save_attempt(title, question, answer, score, missed):
    history = load_history()
    history.append({
        "date": datetime.now().isoformat(timespec="seconds"),
        "topic": title,
        "question": question,
        "score": score,
        "missed": missed,
    })
    HISTORY_FILE.parent.mkdir(exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")

def topic_averages():
    scores = {}
    for attempt in load_history():
        scores.setdefault(attempt["topic"], []).append(attempt["score"])
    return {topic: sum(s[-3:]) / len(s[-3:]) for topic, s in scores.items()}

def weakest_topics(count=3):
    averages = topic_averages()
    weak = [(topic, avg) for topic, avg in averages.items() if avg < 7]
    return sorted(weak, key=lambda pair: pair[1])[:count]

def pick_section(sections):
    averages = topic_averages()
    weights = [11 - averages.get(title, 3) for title, _ in sections]
    return random.choices(sections, weights=weights)[0]

def clear_history():
    HISTORY_FILE.unlink(missing_ok=True)
