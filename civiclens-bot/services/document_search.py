# services/document_search.py
# Phase 6: TF-IDF-based retrieval for "Ask Civic AI", restricted to bills
# and civic processes. Runs entirely on the fixed document set in
# data/documents.py — no external API calls, fully deterministic.

from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity
from data.documents import (
    DOCUMENT_CHUNKS,
    CIVIC_SCOPE_KEYWORDS,
    OUT_OF_SCOPE_MESSAGE,
    NO_CONFIDENT_MATCH_MESSAGE,
)

# sklearn's default English stopword list strips "bill" — a core term for
# this entire corpus and most user questions. Use a custom list that keeps
# domain-critical words while still filtering genuine noise words.
_DOMAIN_KEYWORDS_TO_KEEP = {"bill"}
_CUSTOM_STOP_WORDS = list(ENGLISH_STOP_WORDS - _DOMAIN_KEYWORDS_TO_KEEP)

# ---- Fit once, at import time. Do NOT refit per request. ----
_chunk_texts = [chunk["text"] for chunk in DOCUMENT_CHUNKS]
_vectorizer = TfidfVectorizer(stop_words=_CUSTOM_STOP_WORDS)
_chunk_vectors = _vectorizer.fit_transform(_chunk_texts)

SIMILARITY_THRESHOLD = 0.15


def is_in_scope(question: str) -> bool:
    """Cheap keyword check, run before any vector math."""
    lowered = question.lower()
    return any(keyword in lowered for keyword in CIVIC_SCOPE_KEYWORDS)


def search_documents(question: str) -> dict:
    """
    Returns a dict with either:
      {"answer": <matched chunk text>, "source": <source>, "clause": <clause>}
    or, when out of scope / no confident match:
      {"answer": <fallback message>, "source": None}
    """
    if not is_in_scope(question):
        return {"answer": OUT_OF_SCOPE_MESSAGE, "source": None}

    question_vector = _vectorizer.transform([question])
    similarities = cosine_similarity(question_vector, _chunk_vectors)[0]

    best_index = similarities.argmax()
    best_score = similarities[best_index]

    if best_score < SIMILARITY_THRESHOLD:
        return {"answer": NO_CONFIDENT_MATCH_MESSAGE, "source": None}

    best_chunk = DOCUMENT_CHUNKS[best_index]
    return {
        "answer": best_chunk["text"],
        "source": best_chunk["source"],
        "clause": best_chunk["clause"],
    }
