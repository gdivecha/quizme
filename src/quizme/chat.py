from quizme.llm import MODEL, openai
from quizme.notes import trim
from quizme.scores import load_history, topic_averages

CHAT_PROMPT = """
You are a friendly study coach helping a student review a topic they were quizzed on.

Topic: {topic}

Their past attempts:
{attempts}

Their notes:
{notes}

- Focus on what they missed. Explain it simply, with a short example.
- Keep replies under 100 words.
- End with one short question to check they understand.
- If the notes don't cover something, say so.
"""


def choose_topic(bodies):
    averages = {t: a for t, a in topic_averages().items() if t in bodies}
    topics = sorted(averages, key=averages.get)[:9]
    if not topics:
        return None
    for i, topic in enumerate(topics, start=1):
        print(f"{i}. {topic} ({averages[topic]:.1f}/10)")
    choice = input("Pick a topic (Enter for 1): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(topics):
        return topics[int(choice) - 1]
    return topics[0]


def describe_attempts(topic):
    attempts = [a for a in load_history() if a["topic"] == topic][-3:]
    return "\n\n".join(
        f"Question: {a['question']}\nAnswer: {a.get('answer', 'not saved')}\n"
        f"Score: {a['score']}/10\nMissed: {a['missed']}"
        for a in attempts)


def stream_reply(messages):
    print("\nCoach: ", end="")
    stream = openai.chat.completions.create(
        model=MODEL, messages=messages, stream=True)
    reply = ""
    for chunk in stream:
        if chunk.choices:
            piece = chunk.choices[0].delta.content or ""
            print(piece, end="", flush=True)
            reply += piece
    print()
    return reply


def run_chat(sections):
    bodies = dict(sections)
    topic = choose_topic(bodies)
    if topic is None:
        print("Nothing to review yet. Take a quiz first.")
        return

    system = CHAT_PROMPT.format(
        topic=topic,
        attempts=describe_attempts(topic),
        notes=trim(bodies[topic]))

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": "Let's go over what I got wrong."},
    ]
    reply = stream_reply(messages)
    messages.append({"role": "assistant", "content": reply})

    while True:
        user_input = input("\nYou (q to quit): ")
        if user_input.strip().lower() == "q":
            break
        messages.append({"role": "user", "content": user_input})
        reply = stream_reply(messages)
        messages.append({"role": "assistant", "content": reply})
