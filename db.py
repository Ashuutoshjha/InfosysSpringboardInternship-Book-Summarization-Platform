import psycopg2

# ---------- DB CONNECTION ----------
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="book_summarizer",
        user="postgres",
        password="Djha@9831680712",
        port=5432
    )

# ---------- CREATE TABLES ----------
def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    # Users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        username VARCHAR(100) UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role VARCHAR(20) DEFAULT 'user'
    )
    """)

    # Books
    cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        author TEXT,
        tags TEXT,
        raw_text TEXT NOT NULL,
        uploaded_by VARCHAR(100),
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Book chunks
    cur.execute("""
    CREATE TABLE IF NOT EXISTS book_chunks (
        id SERIAL PRIMARY KEY,
        book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
        chunk_text TEXT
    )
    """)

    # Summaries
    cur.execute("""
    CREATE TABLE IF NOT EXISTS summaries (
        id SERIAL PRIMARY KEY,
        book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
        summary_text TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Access logs
    cur.execute("""
    CREATE TABLE IF NOT EXISTS access_logs (
        id SERIAL PRIMARY KEY,
        username VARCHAR(100),
        action TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    cur.close()
    conn.close()

# ---------- READ ----------
def get_books_by_user(username):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, title, author, upload_date
        FROM books
        WHERE uploaded_by = %s
        ORDER BY upload_date DESC
        """,
        (username,)
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# ---------- DELETE ----------
def delete_book(book_id, username):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        DELETE FROM books
        WHERE id = %s AND uploaded_by = %s
        """,
        (book_id, username)
    )

    conn.commit()
    cur.close()
    conn.close()

# ---------- UPDATE ----------
def update_book(book_id, title, author, username):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE books
        SET title = %s, author = %s
        WHERE id = %s AND uploaded_by = %s
        """,
        (title, author, book_id, username)
    )

    conn.commit()
    cur.close()
    conn.close()

# ---------- SEARCH ----------
def search_books(username, query):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, title, author, upload_date
        FROM books
        WHERE uploaded_by = %s
        AND (
            LOWER(title) LIKE %s
            OR LOWER(COALESCE(author, '')) LIKE %s
        )
        ORDER BY upload_date DESC
        """,
        (username, f"%{query.lower()}%", f"%{query.lower()}%")
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows
def get_chunks_by_book_id(book_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT chunk_text FROM book_chunks WHERE book_id = %s ORDER BY id",
        (book_id,)
    )
    chunks = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return chunks

