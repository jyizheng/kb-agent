"""Simple TF-IDF based knowledge base retrieval."""
from __future__ import annotations
import os
import threading
from dataclasses import dataclass
from typing import List
from django.conf import settings
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

_lock = threading.Lock()
_kb_loaded = False
_snippets: List[str] = []
_vectorizer: TfidfVectorizer | None = None
_matrix = None


def _load_kb():
    global _kb_loaded, _snippets, _vectorizer, _matrix
    if _kb_loaded:
        return
    with _lock:
        if _kb_loaded:
            return
        path = settings.KB_PATH
        if not os.path.exists(path):
            _snippets.clear()
            _kb_loaded = True
            return
        with open(path, 'r', encoding='utf-8') as f:
            raw = f.read().strip()
        parts = [p.strip() for p in raw.split('\n\n') if p.strip()]
        _snippets = parts
        if parts:
            # Use character n-grams to better support Chinese (word tokenization not provided)
            _vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(1, 2)).fit(parts)
            _matrix = _vectorizer.transform(parts)
        _kb_loaded = True


from dataclasses import dataclass


@dataclass
class RetrievalResult:
    snippets: List[str]
    scores: List[float]

    @property
    def confidence(self) -> float:
        return self.scores[0] if self.scores else 0.0


def retrieve(query: str, top_k: int = 3) -> 'RetrievalResult':
    _load_kb()
    if not _snippets or not query.strip() or _vectorizer is None:
        return RetrievalResult([], [])
    q_vec = _vectorizer.transform([query])
    sims = cosine_similarity(q_vec, _matrix).flatten()
    ranked_idx = sims.argsort()[::-1]
    snippets: List[str] = []
    scores: List[float] = []
    for idx in ranked_idx[:top_k]:
        snippets.append(_snippets[idx])
        scores.append(float(sims[idx]))
    return RetrievalResult(snippets, scores)