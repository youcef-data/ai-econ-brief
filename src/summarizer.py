from __future__ import annotations

import math
import re
from collections import Counter
from typing import List

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "for", "on", "with", "at", "by",
    "from", "as", "is", "are", "was", "were", "be", "been", "that", "this", "it",
    "has", "have", "will", "would", "can", "could", "also", "more", "than", "into",
    "le", "la", "les", "un", "une", "des", "du", "de", "et", "ou", "en", "dans",
    "pour", "par", "sur", "avec", "est", "sont", "été", "être", "que", "qui", "ce",
    "cette", "ces", "au", "aux", "plus", "mais", "comme", "son", "sa", "ses", "se",
}

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-ÖØ-Þ0-9\"«])")
TOKEN_RE = re.compile(r"[A-Za-zÀ-ÿ]+")
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?%?")


def split_sentences(text: str) -> List[str]:
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return []
    parts = SENTENCE_SPLIT_RE.split(cleaned)
    return [p.strip() for p in parts if p.strip()]


def _tokenize(sentence: str) -> List[str]:
    return [t for t in TOKEN_RE.findall(sentence.lower()) if len(t) > 2 and t not in STOPWORDS]


def extractive_summarize(text: str, max_sentences: int = 3) -> List[str]:
    """Return the top ``max_sentences`` sentences using TF-IDF + position + numeric density."""
    if max_sentences <= 0:
        return []

    sentences = split_sentences(text)
    if len(sentences) <= max_sentences:
        return sentences

    tokenized = [_tokenize(s) for s in sentences]
    n_docs = len(sentences)
    doc_freq: Counter[str] = Counter()
    for tokens in tokenized:
        for tok in set(tokens):
            doc_freq[tok] += 1

    idf = {tok: math.log((1 + n_docs) / (1 + df)) + 1.0 for tok, df in doc_freq.items()}

    scores: List[tuple[int, float]] = []
    for idx, tokens in enumerate(tokenized):
        if not tokens:
            scores.append((idx, 0.0))
            continue

        tf = Counter(tokens)
        tfidf_score = sum((count / len(tokens)) * idf[tok] for tok, count in tf.items())

        # Slight boost for opening/closing thesis sentences and quantitative facts
        position_bonus = 0.25 if idx == 0 else (0.12 if idx == n_docs - 1 else 0.0)
        numeric_hits = len(NUMBER_RE.findall(sentences[idx]))
        numeric_bonus = min(0.35, 0.08 * numeric_hits)

        total_score = tfidf_score + position_bonus + numeric_bonus
        scores.append((idx, total_score))

    top_indices = sorted(
        [idx for idx, _ in sorted(scores, key=lambda pair: pair[1], reverse=True)[:max_sentences]]
    )
    return [sentences[idx] for idx in top_indices]
