# services/document_search.py
# Phase 6: Pure Python TF-IDF-based retrieval for "Ask Civic AI", restricted to bills
# and civic processes. Runs entirely on the fixed document set in
# data/documents.py — no external API calls, fully deterministic.

import math
import re
from data.documents import (
    DOCUMENT_CHUNKS,
    CIVIC_SCOPE_KEYWORDS,
    OUT_OF_SCOPE_MESSAGE,
    NO_CONFIDENT_MATCH_MESSAGE,
)
from services.deepseek import query_deepseek

ASK_CIVIC_AI_SYSTEM_PROMPT = (
    "You are CivicLens AI, a helpful assistant on Kenyan bills, legislation, and civic processes.\n"
    "Your responses must be restricted ONLY to questions about bills, legislation, Parliament, voting records, "
    "public participation, or civic processes. If the user asks about anything else (e.g., general knowledge, sports, "
    "programming, recipes, general translation, or casual chat), you must politely refuse to answer, explaining your scope.\n\n"
    "If relevant context is provided, ground your answer in the provided context as much as possible. Keep your response "
    "concise, clear, and easy to understand for a general citizen. Do not use markdown other than bold text or bullet points. "
    "Do not make up facts or references."
)

# Standard English stop words (excluding "bill")
_CUSTOM_STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", "as", "at",
    "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can", "can't", "cannot",
    "could", "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few",
    "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll",
    "he's", "her", "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll",
    "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more", "most",
    "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our",
    "ours", "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll", "she's", "should",
    "shouldn't", "so", "some", "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
    "then", "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're",
    "we've", "were", "weren't", "what", "what's", "when", "when's", "where", "where's", "which", "while", "who",
    "who's", "whom", "why", "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're",
    "you've", "your", "yours", "yourself", "yourselves"
}

class SimpleTfidfVectorizer:
    def __init__(self, stop_words=None):
        self.stop_words = set(stop_words) if stop_words else set()
        self.vocabulary_ = {}
        self.idf_ = {}
        
    def _tokenize(self, text):
        words = re.findall(r'\b\w+\b', text.lower())
        return [w for w in words if w not in self.stop_words]
        
    def fit_transform(self, raw_documents):
        tokenized_docs = [self._tokenize(doc) for doc in raw_documents]
        
        vocab = set()
        for doc in tokenized_docs:
            vocab.update(doc)
        self.vocabulary_ = {word: idx for idx, word in enumerate(sorted(vocab))}
        
        num_docs = len(raw_documents)
        doc_counts = {word: 0 for word in self.vocabulary_}
        for doc in tokenized_docs:
            unique_words = set(doc)
            for word in unique_words:
                if word in doc_counts:
                    doc_counts[word] += 1
                    
        for word, df in doc_counts.items():
            self.idf_[word] = math.log((1 + num_docs) / (1 + df)) + 1
            
        return self.transform(raw_documents)
        
    def transform(self, raw_documents):
        vectors = []
        for doc in raw_documents:
            tokens = self._tokenize(doc)
            tf = {}
            for t in tokens:
                if t in self.vocabulary_:
                    tf[t] = tf.get(t, 0) + 1
                    
            vector = [0.0] * len(self.vocabulary_)
            for term, count in tf.items():
                idx = self.vocabulary_[term]
                vector[idx] = count * self.idf_[term]
                
            sq_sum = sum(v ** 2 for v in vector)
            if sq_sum > 0:
                l2_norm = math.sqrt(sq_sum)
                vector = [v / l2_norm for v in vector]
                
            vectors.append(vector)
        return vectors

# ---- Fit once, at import time. ----
_chunk_texts = [chunk["text"] for chunk in DOCUMENT_CHUNKS]
_vectorizer = SimpleTfidfVectorizer(stop_words=_CUSTOM_STOP_WORDS)
_chunk_vectors = _vectorizer.fit_transform(_chunk_texts)

SIMILARITY_THRESHOLD = 0.15


def is_in_scope(question: str) -> bool:
    """Cheap keyword check, run before any vector math."""
    lowered = question.lower()
    return any(keyword in lowered for keyword in CIVIC_SCOPE_KEYWORDS)


def search_documents(question: str) -> dict:
    """
    Returns a dict with either:
      {"answer": <matched chunk text or LLM response>, "source": <source>, "clause": <clause>}
    or, when out of scope / no confident match:
      {"answer": <fallback message>, "source": None}
    """
    if not is_in_scope(question):
        return {"answer": OUT_OF_SCOPE_MESSAGE, "source": None}

    question_vector = _vectorizer.transform([question])[0]
    
    similarities = []
    for chunk_vector in _chunk_vectors:
        sim = sum(q * c for q, c in zip(question_vector, chunk_vector))
        similarities.append(sim)

    best_score = max(similarities)
    best_index = similarities.index(best_score)

    has_context_match = best_score >= SIMILARITY_THRESHOLD
    best_chunk = DOCUMENT_CHUNKS[best_index] if has_context_match else None

    # Prepare DeepSeek prompts
    if best_chunk:
        context = best_chunk["text"]
        user_prompt = f"Context from official documents:\n{context}\n\nQuestion:\n{question}"
    else:
        user_prompt = f"Question:\n{question}"

    # Try querying DeepSeek
    llm_response = query_deepseek(ASK_CIVIC_AI_SYSTEM_PROMPT, user_prompt)
    if llm_response:
        if best_chunk:
            return {
                "answer": llm_response,
                "source": best_chunk["source"],
                "clause": best_chunk["clause"]
            }
        else:
            return {
                "answer": llm_response,
                "source": None
            }

    # Fallback to pure TF-IDF response
    if best_chunk:
        return {
            "answer": best_chunk["text"],
            "source": best_chunk["source"],
            "clause": best_chunk["clause"],
        }
    else:
        return {"answer": NO_CONFIDENT_MATCH_MESSAGE, "source": None}

