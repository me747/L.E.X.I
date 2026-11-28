import db
import lookup
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

class WordIn(BaseModel):
    word: str
    book: str
    sentence: str | None = None

class SynsetUpdate(BaseModel):
    word: str
    book: str
    definition: str
    pos: str | None = None # allowing for None, since if the llm answers, then the response doesn't come with a pos
    synset: str | None = None
    source: str = "wordnet_picked"

@app.on_event("startup")
def startup():
    db.init_db()


@app.post("/words")
def add_word(body: WordIn):

    word = lookup.normalize(body.word)
    book = lookup.normalize_title(body.book)
    if not word or not book:
        raise HTTPException(
            status_code=400,
            detail="Word & Book title can't be blank."
        )
    
    exists_in = db.get_word(word, book)

    if exists_in is not None:
        row = db.log_word(
            word,
            book,
            exists_in["definition"],
            exists_in["pos"]
        )
    
    else:
        result = lookup.lookup(word) 

        definition = result["definition"] if result is not None else None
        pos =  result["pos"] if result is not None else None

        row = db.log_word(word, book, definition, pos)

    if body.sentence is not None:
        sentence = body.sentence.strip()

        if sentence:
            db.add_sentence(word, book, sentence)

    return row

@app.get("/words")
def get_words(book: str|None = None):
    if book is not None:
        book = lookup.normalize_title(book)
        if book == "":
            book = None
    return db.list_words(book)

@app.get("/senses")
def list_senses(word: str):
    word = lookup.normalize(word)

    if not word:
        raise HTTPException(
            status_code=400,
            detail="Word can't be blank.")

    return lookup.all_senses(word)
    
@app.delete("/words") # added after first-ever run
def remove_word(word:str , book: str):
    word = lookup.normalize(word)
    book = lookup.normalize_title(book)

    if not db.delete_word(word, book):
        raise HTTPException(status_code=404, detail="Word not found")
    return {"deleted": True}

@app.patch("/words/sense")
def update_synset(body: SynsetUpdate):
    body.word = lookup.normalize(body.word)
    body.book = lookup.normalize_title(body.book)

    if not body.word or not body.book:
        raise HTTPException(status_code=400,
                            detail= "Word & Book title can't be blank.")

    result = db.set_sense(body.word, body.book, body.definition, body.pos, body.synset, body.source)

    if not result:
        raise HTTPException(status_code=404, detail="Word not found")

    return db.get_word(body.word, body.book)


app.mount("/", StaticFiles(directory="static", html=True), name="static")




