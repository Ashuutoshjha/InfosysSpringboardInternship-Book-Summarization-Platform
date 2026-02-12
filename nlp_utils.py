# nlp_utils.py

import re
import unicodedata
import nltk
from nltk.tokenize import sent_tokenize
from langdetect import detect, LangDetectException
from db import get_connection


# -------------------------------
# Ensure punkt is available (SAFE)
# -------------------------------
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")


# ------------------------------------
# OCR-safe, encyclopedia-friendly clean
# ------------------------------------
def clean_text(text: str) -> str:
    if not text or not text.strip():
        return ""

    # 1️⃣ Unicode normalization
    text = unicodedata.normalize("NFKC", text)

    # 2️⃣ Fix OCR splits of trailing single letters
    text = re.sub(r'\b([A-Za-z]{2,})\s+([a-z])\b', r'\1\2', text)

    # 3️⃣ Fix OCR splits of common suffixes
    text = re.sub(
        r'\b([A-Za-z]+)\s+(ing|ion|ers|er|ed|ly|es|al|ment)\b',
        r'\1\2',
        text
    )

    # 4️⃣ Common OCR word breaks
    text = re.sub(r'\b(po)\s+(st)\b', r'\1\2', text)
    text = re.sub(r'\b(of)\s+(fice)\b', r'\1\2', text)
    text = re.sub(r'\b(ba)\s+(nk)\b', r'\1\2', text)
    text = re.sub(r'\b(o)\s+(clock)\b', r"\1'clock", text)

    # 5️⃣ Normalize quotes
    text = (
        text.replace("’", "'")
            .replace("‘", "'")
            .replace("“", '"')
            .replace("”", '"')
    )

    # 6️⃣ Fix broken spacing around apostrophes
    text = re.sub(r"\s+'", "'", text)
    text = re.sub(r"'\s+", "'", text)

    # 7️⃣ Remove junk symbols (keep punctuation + newlines)
    text = re.sub(r"[^a-zA-Z0-9\s\.\,\?\!\'\"\-\n]", " ", text)

    # 8️⃣ Collapse repeated punctuation
    text = re.sub(r"([.!?]){2,}", r"\1", text)

    # 9️⃣ Normalize whitespace
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ------------------------------------------------
# Remove Wikipedia-style citation/reference numbers
# ------------------------------------------------
def remove_citation_numbers(text: str) -> str:
    if not text:
        return ""

    # Remove isolated numbers like 12, 34, 105
    text = re.sub(r'\s\d{1,3}\s', ' ', text)

    # Remove leftover standalone numbers
    text = re.sub(r'\b\d{1,3}\b', '', text)

    return " ".join(text.split())


# ------------------------------------
# Restore paragraph structure
# ------------------------------------
def restore_paragraphs(text: str) -> str:
    if not text:
        return ""

    # Convert soft line breaks to spaces, keep real paragraphs
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


# ------------------------
# Language detection
# ------------------------
def detect_language(text: str) -> str:
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"


# -------------------------------------------------
# Paragraph-aware chunking (ORDER PRESERVED)
# -------------------------------------------------
def chunk_text(text: str, max_words: int = 900, overlap_paragraphs: int = 2):
    if not text:
        return []

    paragraphs = text.split("\n\n")
    chunks = []
    current = []

    for para in paragraphs:
        current.append(para)
        word_count = sum(len(p.split()) for p in current)

        if word_count >= max_words:
            chunks.append("\n\n".join(current))
            current = current[-overlap_paragraphs:]

    if current:
        chunks.append("\n\n".join(current))

    return chunks


# -------------------------------------------------
# Fast extractive summary (< 1 second)
# -------------------------------------------------
def fast_extractive_summary(text: str, target_words: int) -> str:
    if not text or not text.strip():
        return "No content available for summarization."

    # Pre-clean spacing artifacts (CRITICAL for fast mode)
    text = fix_spacing_artifacts(text)

    sentences = sent_tokenize(text)
    if not sentences:
        return " ".join(text.split()[:target_words])

    definition = []
    purpose = []
    origin = []
    others = []

    for s in sentences:
        sl = s.lower()

        if any(k in sl for k in [
            "refers to", "is defined as", "electronic commerce", "e-commerce refers"
        ]):
            definition.append(s)

        elif any(k in sl for k in [
            "allow", "enable", "value", "benefit", "save", "saving time"
        ]):
            purpose.append(s)

        elif any(k in sl for k in [
            "coined", "first employed", "enacted", "introduced", "act", "law"
        ]):
            origin.append(s)

        else:
            others.append(s)

    # 🔑 ORDERED assembly
    ordered_sentences = (
        definition +
        purpose +
        origin +
        others
    )

    summary = []
    wc = 0

    for s in ordered_sentences:
        w = len(s.split())
        if wc + w > target_words:
            break
        summary.append(s)
        wc += w

    if not summary:
        return " ".join(text.split()[:target_words])

    return " ".join(summary)


# ------------------------------------
# Fix merged-word artifacts AFTER summary
# ------------------------------------
def fix_spacing_artifacts(text: str) -> str:
    if not text:
        return ""

    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    text = re.sub(r'([a-zA-Z])(\d)', r'\1 \2', text)
    text = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', text)

    return " ".join(text.split())


# ------------------------
# DB persistence
# ------------------------
def save_chunks_to_db(book_id, chunks):
    if not chunks:
        return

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

def order_chunk_summaries(chunk_summaries):
    definition = []
    purpose = []
    origin = []
    others = []

    for cs in chunk_summaries:
        sl = cs.lower()

        if any(k in sl for k in [
            "refers to", "is defined as", "electronic commerce", "e-commerce refers"
        ]):
            definition.append(cs)

        elif any(k in sl for k in [
            "allow", "enable", "value", "benefit", "saving time"
        ]):
            purpose.append(cs)

        elif any(k in sl for k in [
            "coined", "first employed", "enacted", "act", "law"
        ]):
            origin.append(cs)

        else:
            others.append(cs)

    return definition + purpose + origin + others

