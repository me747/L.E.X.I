# SQLite storage

import sqlite3
from datetime import datetime

DB_PATH = "vocab.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # configures the conn. to return dict-like objects instead of default plain python tuples

    return conn

def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS words (
        word TEXT NOT NULL,
        book TEXT NOT NULL,
        definition TEXT,
        pos TEXT,
        count INTEGER NOT NULL DEFAULT 1,
        created_at DATETIME,
        last_looked_up DATETIME,
        UNIQUE (word, book))
    """)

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

if __name__ == "__main__":

    init_db()

    for i in range(3):
        log_word('portcullis', 'asoiaf', 'heavy, vertically sliding gate used to block the entrance of medieval castle', 'n')


    log_word('portcullis', 'hoO', 'heavy, vertically sliding gate used to block the entrance of medieval castle', 'n')    

    print(list_words('asoiaf'))
    print(list_words('hoO'))

