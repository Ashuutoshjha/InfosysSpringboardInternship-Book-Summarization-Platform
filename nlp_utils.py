import re
import nltk
from nltk.tokenize import sent_tokenize

# Download once
nltk.download("punkt")

def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    return text

def chunk_text(text, max_words=600, overlap=100):
    sentences = sent_tokenize(text)
    chunks = []

    current_chunk = []
    current_length = 0

    for sentence in sentences:
        word_count = len(sentence.split())

        if current_length + word_count <= max_words:
            current_chunk.append(sentence)
            current_length += word_count
        else:
            chunks.append(" ".join(current_chunk))

            # overlap handling
            overlap_words = " ".join(current_chunk).split()[-overlap:]
            current_chunk = [" ".join(overlap_words), sentence]
            current_length = len(overlap_words) + word_count

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks
from db import get_connection

def save_chunks_to_db(book_id, chunks):
    conn = get_connection()
    cur = conn.cursor()

    for chunk in chunks:
        cur.execute(
            """
            INSERT INTO book_chunks (book_id, chunk_text)
            VALUES (%s, %s)
            """,
            (book_id, chunk)
        )

    conn.commit()
    cur.close()
    conn.close()
