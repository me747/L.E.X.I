import json
import os
import time
from datetime import datetime

import ollama

from test_cases import BOOK, test_cases

MODELS = ["qwen3:8b"]  # removing "qwen3:4b", to try out Think=False, 4b only supports think mode on
RUNS_PER_CASE = 3
OUT_FILE = "experiments/runs_nothink.jsonl"
PROMPT_VERSION = "v1"

SYSTEM_PROMPT = """You are Lexi, a reading companion that explains words from novels.
You will be given a book, a word, and the sentence the word appears in.
Explain what the word means in that sentence, in ONE short sentence of under 25 words.

Rules:
- Use the sentence and the book's setting to pick the meaning. Do not list every meaning.
- If the word is used figuratively, say so briefly. Otherwise do not mention figurative use.
- If you are not confident what the word means, answer exactly: UNSURE
- No markdown, no lists, no word counts, no preamble."""


def build_user_message(book, word, sentence):
   
    return f"Book: {book}\nWord: {word}\nSentence: {sentence}"


def ask(model, user_message):
    """Each call sends fresh request with system prompt + this one user message, so no chat
    history leaks between cases (that skewed the manual tests) and returns (answer_text, seconds_taken)
    """
    start = time.perf_counter()
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        think=False,      # reasoning comes back in a separate field, so we ignore it
    )
    seconds = round(time.perf_counter() - start, 3)

    answer = response.message.content.strip()
    return answer, seconds


def save_record(record):
# adding one record to output file as a single JSON line
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    for model in MODELS:
        for word, sentence in test_cases:
            for run in range(RUNS_PER_CASE):
                user_message = build_user_message(BOOK, word, sentence)

                try:
                    answer, seconds = ask(model, user_message)
                except Exception as e:                   
                    print(f"FAILED  {model} / {word}: {e}")
                    continue

                record = {
                    "date": datetime.now().isoformat(timespec="seconds"),
                    "model": model,
                    "temperature": "default",
                    "think": False, 
                    "prompt_version": PROMPT_VERSION,
                    "run": run + 1,
                    "book": BOOK,
                    "word": word,
                    "sentence": sentence,
                    "answer": answer,
                    "seconds": seconds,
                    "verdict": "",       # CORRECT / PARTIAL / WRONG: I am going to fill this by hand
                    "notes": "", # this as well
                }
                save_record(record)
                print(f"[{model}] {word}: {answer}  ({seconds}s)")