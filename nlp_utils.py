import re
import nltk
from nltk.tokenize import sent_tokenize
from langdetect import detect, LangDetectException

# Download once
nltk.download("punkt")



def clean_text(text):
    # Remove non-UTF artifacts
    text = text.encode("ascii", errors="ignore").decode()

      # 🔥 FIX BROKEN OCR WORDS (bo x → box, hu ndred → hundred)
    text = re.sub(r"(\w)\s+(\w)", r"\1\2", text)

    # Normalize quotes
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')

    # Fix broken spacing around apostrophes
    text = re.sub(r"\s+'", "'", text)
    text = re.sub(r"'\s+", "'", text)

    # Remove junk symbols but KEEP sentence punctuation
    text = re.sub(r"[^a-zA-Z0-9\s\.\,\?\!\'\-]", " ", text)

    # Collapse repeated punctuation
    text = re.sub(r"([.!?]){2,}", r"\1", text)

    # Remove repeated short junk tokens
    text = re.sub(r"\b(\w{1,3})\b(\s+\1){2,}", r"\1", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()




def detect_language(text):
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"

def chunk_text(text, max_words=900, overlap=100):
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
