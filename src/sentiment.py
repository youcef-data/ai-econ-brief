from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

HAWKISH_TERMS = {
    "en": [
        "hike", "hikes", "hiking", "tighten", "tightening", "restrictive", "elevated",
        "persistent inflation", "upside risk", "upside risks", "overheating", "pressures",
        "increase", "raising", "firm", "hawkish", "vigilant", "sticky", "above target",
    ],
    "fr": [
        "hausse", "hausses", "resserrement", "restrictif", "restrictive", "élevée",
        "persistante", "risque à la hausse", "risques à la hausse", "surchauffe",
        "pressions", "vigilance", "vigilant", "relevement", "relèvement", "au-dessus de la cible",
    ],
}

DOVISH_TERMS = {
    "en": [
        "cut", "cuts", "cutting", "ease", "easing", "accommodative", "slowing",
        "moderation", "moderating", "softening", "disinflation", "weakness", "slack",
        "downside risk", "downside risks", "cooling", "dovish", "support growth", "lower",
        "decline", "below target",
    ],
    "fr": [
        "baisse", "baisses", "réduction", "assouplissement", "accommodant", "accommodante",
        "ralentissement", "modération", "désinflation", "faiblesse", "marge de manœuvre",
        "risque à la baisse", "risques à la baisse", "refroidissement", "soutenir",
        "recul", "en dessous de la cible", "détente",
    ],
}


@dataclass(frozen=True)
class PolicyStanceResult:
    score: float
    label: str
    hawkish_matches: List[str]
    dovish_matches: List[str]


def _match_terms(text_lower: str, terms: List[str]) -> List[str]:
    found: List[str] = []
    for term in terms:
        if " " in term:
            if term in text_lower:
                found.append(term)
        else:
            if re.search(rf"\b{re.escape(term)}\b", text_lower):
                found.append(term)
    return found


def analyze_policy_stance(text: str, lang: str = "en") -> PolicyStanceResult:
    """Compute a normalized Hawkish/Dovish policy stance score in [-1.0, +1.0]."""
    language = "fr" if lang == "fr" else "en"
    if not text or not text.strip():
        return PolicyStanceResult(
            score=0.0,
            label="Neutre" if language == "fr" else "Neutral",
            hawkish_matches=[],
            dovish_matches=[],
        )

    lowered = text.lower()
    hawkish = _match_terms(lowered, HAWKISH_TERMS[language])
    dovish = _match_terms(lowered, DOVISH_TERMS[language])

    total = len(hawkish) + len(dovish)
    if total == 0:
        score = 0.0
    else:
        score = (len(hawkish) - len(dovish)) / total

    score = round(float(max(-1.0, min(1.0, score))), 3)

    if language == "fr":
        if score >= 0.2:
            label = "Restrictif (Hawkish)"
        elif score <= -0.2:
            label = "Accommodant (Dovish)"
        else:
            label = "Neutre"
    else:
        if score >= 0.2:
            label = "Hawkish"
        elif score <= -0.2:
            label = "Dovish"
        else:
            label = "Neutral"

    return PolicyStanceResult(
        score=score,
        label=label,
        hawkish_matches=hawkish,
        dovish_matches=dovish,
    )
