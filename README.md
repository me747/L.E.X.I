#### L.E.X.I

## What is it? (& story behind):
L.E.X.I (working acronym) started out as simple idea through my first-ever (2nd) read-through of "A song of ice and fire", I was tired of reaching for my phone to constantly look up definitions for words I've never seen before, and the sheer volume of words I didn't know the meaning to, made it near impossible to even recall the words I did learn.
So to justify my 5 years of coursework in CS & AI, I took it upon myself to create a small widget/app for my phone/wearable(if I'd ever be able to afford a wearable) that could use Text-To-Speech to give me working definitions for the words during my reading "endeavors"(seems to be working already). 
Well for that reason obviously, I started working on a basic web-app that would have me pick up my phone everytime I need to look up a new word (wait weren't you trying to avoid that??, uh well "All Roads lead to Rome?" & "Rome wasn't built in a day??", so gotta start somewhere). 

# Current Capabilities:
1. Maintains a single local SQLite DB for logging words per book, that stores unique combinations per book & words, with their meanings, part of speech, how many times I've looked it up, last_looked_up timestamp and optionally the sentence(s) I logged it with.
2. By default it shows WordNet's first sense, if that doesn't fit the current context, I can cycle through the other senses and save the appropriate one.
3. "Ask Lexi" works as a last resort, if WordNet returns nothing or no sense fits, the book, word and sentence go to a local LLM through Ollama (qwen3:8b, thinking off), which is prompted to return a one-sentence definition or `UNSURE` when it isn't confident, and I can then decide to whether save the answer or not. These answers are always labeled as AI-generated and possiblly could be wrong.
4. A separate history page that lists everything logged so far, lets me delete junk entries and tags meanings that came from Lexi(the LLM) instead of WordNet.

# Task per File (for my reference):
1. `lookup.py`: Contains custom func. `lookup()` that uses nlkt's WordNet to pick appropriate synsets (i.e their definitions) and return the first one, and `all_senses()` returns every sense with its synset name, so the page can cycle through them. Along with helper func. that normalize word and book titles.
2. `db.py`: Uses sqlite3 to maintain a db `words` for storing unique combinations per book & words(+ definition, pos, chosen synset, meaning origin, count, timestamps), `sentences` table holds each sentence I logged. Additionally functions to log a new word, return a list of logged words for a specific book and to delete a word, add a sentence, and save a chosen sense.
3. `main.py`: Uses FastAPI through HTTP routes to wire everything through HTTP routes: log/list/delete words, list word senses, save chosen sense and ask Lexi.
4. `static/index.html, history.html, style.css`: I have limited experience, with JavaScript so this is maintained by Claude. 
5. `llm.py`: Talks to Ollama, and uses `explain(book, word, sentence)` to return a one-sentence definition (or `UNSURE`), holds system prompt and model settings.
6. `llm_test.py` and `experiments/`: Used to compare local models on a hand-made set of words from the book, with a column for me to grade each answer.

# Run it:
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install fastapi uvicorn nltk ollama
python -c "import nltk; nltk.download('wordnet')"
uvicorn main:app --reload
```
Then open http://127.0.0.1:8000. "Ask Lexi" needs Ollama running with the model pulled (`ollama pull qwen3:8b`). Everything else works without it.

# Experiments:
I tested `qwen3:4b` and `qwen3:8b` on 22 words from the book (3 runs each). With thinking on, answers took tens of seconds each, which is too slow for a lookup in the middle of a page, so I didn't grade those runs. With `qwen3:8b` and thinking off, answers came back in about 2 seconds, and my hand grading gave 54 correct, 6 partial and 6 wrong out of 66. All the wrong answers were confidently wrong, which is why LLM answers are labeled and never saved automatically.