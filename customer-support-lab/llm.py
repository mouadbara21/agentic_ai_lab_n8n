"""Small helpers that talk to the local Ollama server."""
import math
import os

import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
CHAT_MODEL = "qwen3.5:2b"
EMBED_MODEL = "all-minilm"


def embed(text: str) -> list[float]:
    """Return the embedding vector of a text."""
    r = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": text, "truncate": True},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["embeddings"][0]


def chat(system: str, user: str) -> str:
    """One non-streaming chat call. Used only by compare_recall.py."""
    r = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": CHAT_MODEL,
            "stream": False,
            "think": False,
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        },
        timeout=300,
    )
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0
