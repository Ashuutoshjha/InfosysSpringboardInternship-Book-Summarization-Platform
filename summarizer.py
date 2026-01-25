import streamlit as st
from transformers import pipeline

# ======================================================
# LOAD MODEL ONCE (CACHED FOR PERFORMANCE)
# ======================================================
@st.cache_resource
def load_model():
    return pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6"
    )

summarizer = load_model()

# ======================================================
# SUMMARIZE A SINGLE CHUNK
# ======================================================
def summarize_chunk(text, max_length=120, min_length=40):
    """
    Summarizes a single cleaned text chunk.
    DistilBART is NOT instruction-tuned,
    so the input must be plain text only.
    """

    if not text or len(text.split()) < 30:
        return ""

    result = summarizer(
        text,
        max_length=max_length,
        min_length=min_length,
        do_sample=False,
        truncation=True
    )

    return result[0]["summary_text"]


# ======================================================
# ADAPTIVE CHUNK SUMMARIZATION (FAST + SAFE)
# ======================================================
def summarize_chunks(chunks, max_length=120, min_length=40):
    """
    1. Summarize each chunk independently
    2. Combine summaries
    3. Run second-pass summarization ONLY if safe
       (prevents long CPU delays)
    """

    chunk_summaries = []

    for chunk in chunks:
        summary = summarize_chunk(
            chunk,
            max_length=max_length,
            min_length=min_length
        )
        if summary:
            chunk_summaries.append(summary)

    combined_summary = " ".join(chunk_summaries)

    # ⚡ PERFORMANCE OPTIMIZATION
    # Skip second pass if summary is already large
    if len(combined_summary.split()) > 800:
        return combined_summary.strip()

    # 🔥 FINAL COHERENCE PASS
    final_summary = summarize_chunk(
        combined_summary,
        max_length=max_length,
        min_length=min_length
    )

    return final_summary.strip()

def fast_summarize(text, max_length=150, min_length=80):
    """
    FAST MODE summarization (≤10 seconds on CPU)
    """

    if not text or len(text.split()) < 50:
        return ""

    words = text.split()

    # 🔥 SMART INPUT LIMIT (HEAD + TAIL)
    if len(words) > 1200:
        head = words[:800]
        tail = words[-400:]
        text = " ".join(head + tail)

    result = summarizer(
        text,
        max_length=max_length,
        min_length=min_length,
        do_sample=False,
        truncation=True
    )

    return result[0]["summary_text"]

