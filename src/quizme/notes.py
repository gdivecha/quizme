import random
import re
from pathlib import Path

MAX_CHARS = 6000

def get_notes(path):
    return Path(path).read_text(encoding="utf-8")

def load_sections(text):
    parts = re.split(r"^#{3,5} (.+)$", text, flags=re.MULTILINE)
    pairs = zip(parts[1::2], parts[2::2])
    return [(title, body) for title, body in pairs if len(body) > 300]

def trim(body):
    if len(body) <= MAX_CHARS:
        return body
    start = random.randint(0, len(body) - MAX_CHARS)
    return body[start:start + MAX_CHARS]
