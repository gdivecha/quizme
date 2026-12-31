# quizme

A command-line study tool that turns your Markdown notes into quizzes, grades your answers with a local LLM, and keeps bringing back the topics you're weakest on.

It runs on [Ollama](https://ollama.com), so your notes stay on your computer and there's no API key or cost.

<!-- Add a demo GIF here: ![Demo](docs/demo.gif) -->

## Features

- **Quiz:** writes questions from your own notes
- **Grading:** shows what you got right, what you missed, and the expected answer
- **Weak topics:** saves every attempt and picks low-scoring topics more often
- **Review chat:** talk through a topic you were quizzed on with a coach that can see your recent attempts

## Setup

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com), with Ollama running.

```bash
ollama pull llama3.2
git clone https://github.com/gdivecha/quizme.git
cd quizme
uv sync
```

## Usage

```bash
uv run quizme path/to/notes.md         # 5 questions
uv run quizme path/to/notes.md -n 10   # 10 questions
uv run quizme path/to/notes.md --chat  # review a topic you were quizzed on
uv run quizme --reset                  # delete all saved scores
```

Type `q` to quit a quiz or chat.

To skip typing the path each time, create a `.env` file in the project folder:

```
NOTES_PATH="/full/path/to/notes.md"
```

Then run `uv run quizme`.

**Notes format:** a Markdown file with `###`, `####` or `#####` headings. Each heading becomes a topic, and sections of 300 characters or fewer are skipped.

## How it works

```mermaid
flowchart LR
    A[Markdown notes] --> B[Split by heading]
    B --> C[Pick a topic,<br/>weakest first]
    C --> D[LLM writes<br/>a question]
    D --> E[You answer]
    E --> F[LLM lists key points,<br/>checks each one]
    F --> G[Code calculates<br/>the score]
    G --> H[(Saved history)]
    H --> C
```

| File | What it does |
|---|---|
| `cli.py` | Commands, quiz loop and terminal output |
| `notes.py` | Reads the notes and splits them into topics |
| `llm.py` | Prompts, question writing and grading |
| `scores.py` | Saved attempts and weak-topic selection |
| `chat.py` | Streaming review chat |

Attempts are saved in `~/.quizme/history.json`.

## Design decisions

**The model never picks the score.** At first, I asked Llama 3.2 for a score out of 10. It gave "idk" a 4, and marked points as missed that were clearly in the answer. Now it lists the key points from the notes, then answers yes or no for each one: did the student say this? The code turns that into a score, so the score and the feedback can't contradict each other.

**The key points are written before the model sees the answer.** When it did both in one call, the "expected" answer sometimes copied the student's wording.

**Replies must match a JSON schema.** This guarantees the structure of a reply, but not that the grade is right.

**Topics are chosen by weighted random.** Each topic's average uses its last 3 attempts, so it comes up less often as you improve.

## Limitations

- Llama 3.2 is a small model, so it can still misjudge an answer or write a weak question. Treat scores as a guide.
- Scores are coarse, because each answer is checked against only a few key points.
- It grades against your notes, so mistakes in the notes carry over.
- Long review chats can outgrow the model's context window.

## Next steps

- [ ] Measure grading accuracy against answers I scored by hand
- [ ] Add tests
- [ ] Answer questions from the notes, with sources (RAG)

## Built with

Python, Ollama (Llama 3.2), the OpenAI Python client and Rich