# SQLite storage

import sqlite3
from datetime import datetime

DB_PATH = "vocab.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # configures the conn. to return dict-like objects instead of default plain python tuples
    conn.execute("PRAGMA foreign_keys = ON") # enable enforcement of foreign key constraints 
    return conn

def init_db(): # added 'synset' and 'source' after deciding for manually selecting appropriate synset and using llm as a fallback
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS words (
        word TEXT NOT NULL,
        book TEXT NOT NULL,
        definition TEXT,
        pos TEXT,
        synset TEXT,
        source TEXT DEFAULT 'wordnet_default', 
        count INTEGER NOT NULL DEFAULT 1,
        created_at DATETIME,
        last_looked_up DATETIME,
        UNIQUE (word, book))
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sentences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        word TEXT NOT NULL,
        book TEXT NOT NULL,
        sentence TEXT NOT NULL, 
        created_at DATETIME, 
        FOREIGN KEY (word, book) REFERENCES words (word, book) ON DELETE CASCADE
        )""") # sent. is only optional at input lvl, not in this table

    existing_cols = {row["name"] for row in conn.execute("PRAGMA table_info(words)")}
    if 'synset' not in existing_cols:
        conn.execute("ALTER TABLE words ADD COLUMN synset TEXT")

    if 'source' not in existing_cols:
        conn.execute("ALTER TABLE words ADD COLUMN source TEXT DEFAULT 'wordnet_default'")
    
    conn.commit()
    conn.close()

def log_word(word, book, definition, pos):
    conn = get_conn()

    now = datetime.now().isoformat(timespec="seconds")

    conn.execute("""
        INSERT INTO words (
            word, book, definition, pos, count,
            created_at, last_looked_up
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(word, book)
        DO UPDATE SET
            count = count + 1,
            last_looked_up = excluded.last_looked_up 
""", (word, book, definition, pos, 1, now, now)
) # excluded refers to the values attempted to insert
  # as of current the UPSERT leaves the stored definition as it is, which is good most of the time, incase the first lookup saved None, then a retry later won't fill in.  
    
    conn.commit()

    cursor = conn.execute("""
                SELECT * 
                FROM words
                WHERE word = ? AND book = ?
                """, (word, book)
                )    
    row  = cursor.fetchone()
    conn.close()

    return dict(row) if row is not None else None

def get_word(word, book):
    conn = get_conn()

    cursor = conn.execute("""
        SELECT *
        FROM words
        WHERE word = ? AND book = ?
""", (word, book)
)

    row = cursor.fetchone()
    conn.close()

    return dict(row) if row is not None else None

def list_words(book):
    conn = get_conn()

    if book is not None:
        cursor = conn.execute("""
                    SELECT *
                    FROM words
                    WHERE book = ?
                    ORDER BY last_looked_up DESC
                    """, (book,)
                    )
    else:
        cursor = conn.execute("""
                    SELECT *
                    FROM words
                    ORDER BY last_looked_up DESC
""")

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows] if rows is not None else None

def delete_word(word, book): # added after first test-run, to delete a junk entry
    conn = get_conn()

    cursor = conn.execute("""
DELETE FROM words 
WHERE word = ? AND book = ?""", (word, book))

    deleted = cursor.rowcount > 0 # rowcount = how many rows DELETED removed

    conn.commit()
    conn.close()

    return deleted

def add_sentence(word, book, sentence):
    conn = get_conn()

    try:  # when INSERT fails, commit and close were getting skipped, and database was getting locked during test runs
        now = datetime.now().isoformat(timespec="seconds")

        conn.execute("""
            INSERT INTO sentences (
            word, book, sentence, created_at
            )
         VALUES (?, ?, ?, ?) """, (word, book, sentence, now))

        conn.commit()
    finally: 
        conn.close()

def set_sense(word, book, definition, pos, synset, source):
    conn = get_conn()

    try:   
        cursor = conn.execute("""
        UPDATE words 
        SET definition = ?,
        pos = ?,
        synset = ?,
        source = ?
        WHERE word = ? AND book = ?
        """, (definition, pos, synset, source, word, book))

       
        updated = cursor.rowcount > 0 # rowcount = how many rows were updated in this case
        
        conn.commit()

        return updated
    
    finally:
        conn.close()



if __name__ == "__main__":

    init_db()

    # for i in range(3):
    #     log_word('portcullis', 'asoiaf', 'heavy, vertically sliding gate used to block the entrance of medieval castle', 'n')


    # log_word('portcullis', 'hoO', 'heavy, vertically sliding gate used to block the entrance of medieval castle', 'n')    

    # print(list_words('asoiaf'))
    # print(list_words('hoO'))

    # log_word("clout", "game of thrones", "a target used in archery", "n")

    # add_sentence("clout", "game of thrones", "a clout on the ear")
    # add_sentence("clout", "game of thrones", "180-yard clout")

    # def show_sentences():
    #     conn = get_conn()
    #     rows = [dict(r) for r in conn.execute("SELECT * FROM sentences")]
    #     conn.close()
    #     return rows 

    # print(show_sentences())

    # try:
    #     add_sentence("nonexistent", "game of thrones", "expected to fail")
    #     print("no error raised?? is this working?")

    # except sqlite3.IntegrityError as e:
    #     print("blocked a word that isn't already in the words table, foreign key check")

    # log_word("clout", "game of thrones", None, None) # log same word again 
    # print(len(show_sentences())) # UPSERT should keep sentences so expected 2 

    # delete_word("clout", "game of thrones")
    # print(show_sentences()) # should be empty because of cascade

    # conn = get_conn()
    # new_cols = [row["name"] for row in conn.execute("PRAGMA table_info(words)")]

    # print(f"columns in table words after update:{new_cols}")

    # result = [dict(r) for r in conn.execute("SELECT * FROM words ORDER BY RANDOM() LIMIT 5")]
    # print(f"rows after update: {result}")

    # conn.close()

    print(get_word("taut", "a game of thrones")) # before updating definition/synset
    result = set_sense("taut", "a game of thrones", "TEST DEFINITION", "adjective", "taut.a.01", "wordnet_picked")

    print(result) # should be True
    print(get_word("taut", "a game of thrones")) # after updating def/synset

    test_word_not_in_db = set_sense("zzzzz", "a game of thrones", "TEST DEFINITION", "adjective", "taut.a.01", "wordnet_picked")
    print(test_word_not_in_db) # should print False

    test_word_in_diff_book = set_sense("taut", "asoiaf", "TEST DEFINITION", "adjective", "taut.a.01", "wordnet_picked")
    print(test_word_in_diff_book) # should print False