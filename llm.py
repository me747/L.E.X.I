import ollama

MODEL = "qwen3:8b"
SYSTEM_PROMPT = """You are Lexi, a reading companion that explains words from novels.
You will be given a book, a word, and, optionally, the sentence the word appears in.
Explain what the word means in that sentence, in ONE short sentence of under 25 words.

Rules:
- Use the sentence and the book's setting to pick the meaning. Do not list every meaning.
- If no sentence is given, give the most likely meaning of the word in this book's setting.
- If the word is used figuratively, say so briefly. Otherwise do not mention figurative use.
- If you are not confident what the word means, answer exactly: UNSURE
- Do not guess when the word is unfamiliar.
- No markdown, no lists, no word counts, no preamble.
- Define the word only; don't describe the scene.
"""
CONTEXT_SIZE = 2048
PROMPT_VERSION = "v2"

def explain(book, word, sentence = None):

    user_message = f"Book: {book}\nWord: {word}"
    if sentence:
        user_message = f"Book: {book}\nWord: {word}\nSentence: {sentence}"

    response = ollama.chat(
        model = MODEL,
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        think=False,
        options= {"num_ctx": CONTEXT_SIZE}
    )

    answer = response.message.content.strip()

    return answer

if __name__ == "__main__":

       test_words = [("a game of thrones", "lichyard", "first keep was an ancient lichyard"),
        ("a game of thrones", "fareye", "peering through maester luwin's bronze fareye while perched on Hodor's shoulders"),
        ("a game of thrones", "bailey", None)
        ]

       for book, word, sentence in test_words:
            answer = explain(book, word, sentence)
            print(f"\n{word}: {answer}")

 