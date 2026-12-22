"""Assignment 3: recent-only vs semantic vs summarized recall after a topic change.

    python compare_recall.py      (only Ollama must be running)

Uses a fixed fictional conversation in memory, so the lab database is not touched.
Results go to the screen and to results_assignment3.md.
"""
import time

from llm import chat, cosine, embed

HISTORY = [
    ("Where is order A101?", "Your order A101 has shipped. Expect it in two days."),
    ("It is a birthday gift, the party is on Friday.", "Thanks, I noted that the party is on Friday."),
    ("Can I return an unopened item?", "Yes, within 30 days of delivery. Staff review all refunds."),
    ("How long does standard shipping take?", "Standard shipping takes three to five business days."),
    ("What if something arrives damaged?", "Keep the packaging and request a staff inspection."),
]
# (question after the topic change, one of these words shows that the fact was kept)
QUESTIONS = [
    ("Back to my order A101: when did you say it would arrive?", ["two days", "2 days"]),
    ("Which day is the birthday party?", ["friday"]),
    ("What did you just tell me to do with the packaging?", ["keep"]),
]


def text(turns):
    return "\n".join(f"Customer: {q}\nReply: {a}" for q, a in turns)


def recent(question):
    return text(HISTORY[-1:])


def semantic(question):
    q = embed(question)
    return text([max(zip(HISTORY, VECTORS), key=lambda p: cosine(q, p[1]))[0]])


def summarized(question):
    return chat("Summarize this conversation in at most 60 words. Keep order numbers, dates and "
                "promises.", text(HISTORY))


def contains(value, words):
    return any(w in value.lower() for w in words)


VECTORS = [embed(text([t])) for t in HISTORY]
chat("Reply with OK.", "Hello")  # load the model first, so the first timing is fair

lines = ["| Method | Question | Recall (s) | Answer (s) | Fact in memory | Fact in answer | Answer |",
         "|---|---|---|---|---|---|---|"]
for method in (recent, semantic, summarized):
    for question, words in QUESTIONS:
        t0 = time.time()
        memory = method(question)
        t1 = time.time()
        answer = chat("Answer in one sentence using only this memory. If the answer is not in it, "
                      f"say you do not know.\n<memory>\n{memory}\n</memory>", question)
        t2 = time.time()
        lines.append(f"| {method.__name__} | {question} | {t1 - t0:.2f} | {t2 - t1:.2f} "
                     f"| {'yes' if contains(memory, words) else 'no'} "
                     f"| {'yes' if contains(answer, words) else 'no'} "
                     f"| {answer.replace('|', '/').replace(chr(10), ' ')} |")
        print(lines[-1], flush=True)
with open("results_assignment3.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("Saved in results_assignment3.md")
