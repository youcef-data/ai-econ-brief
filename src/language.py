from __future__ import annotations

import re

EN_STOPWORDS = {
    "the", "and", "of", "to", "in", "that", "is", "for", "with", "as",
    "by", "from", "at", "on", "be", "has", "have", "will", "this", "are",
    "rate", "inflation", "bank", "growth", "economy", "policy", "remain",
}

FR_STOPWORDS = {
    "le", "la", "les", "de", "des", "du", "et", "en", "un", "une",
    "est", "sont", "pour", "dans", "par", "sur", "avec", "que", "qui",
    "taux", "banque", "croissance", "économie", "politique", "prix", "au", "aux",
}

FR_ACCENT_PATTERN = re.compile(r"[àâäéèêëîïôöùûüçœæ]")
WORD_PATTERN = re.compile(r"[A-Za-zÀ-ÿ]+")


def detect_language(text: str) -> str:
    """Detect whether economic text is primarily English ('en') or French ('fr')."""
    if not text or not text.strip():
        return "en"

    lowered = text.lower()
    words = WORD_PATTERN.findall(lowered)
    if not words:
        return "en"

    en_score = sum(1 for w in words if w in EN_STOPWORDS)
    fr_score = sum(1 for w in words if w in FR_STOPWORDS)
    accent_count = len(FR_ACCENT_PATTERN.findall(lowered))
    fr_score += accent_count * 1.5

    return "fr" if fr_score > en_score else "en"
