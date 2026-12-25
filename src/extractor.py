from __future__ import annotations

import re
from typing import Dict, List

PERCENT_PATTERN = re.compile(r"(?<!\w)[+-]?\d+(?:[.,]\d+)?\s?%")
BPS_PATTERN = re.compile(
    r"\b\d+(?:[.,]\d+)?\s?(?:bps|basis points?|points? de base)\b",
    re.IGNORECASE,
)
CURRENCY_PATTERN = re.compile(
    r"(?:"
    r"(?:CA?\$|US\$|\$|CAD\s?|USD\s?)\s?\d+(?:[.,]\d+)?\s*(?:billion|million|trillion|milliards?|millions?|B|M|T)?\b"
    r"|"
    r"\b\d+(?:[.,]\d+)?\s*(?:billion|million|trillion|milliards?|millions?)\s*(?:CAD|USD|dollars?|\$)?"
    r"|"
    r"\b\d+(?:[.,]\d+)?\s*(?:M\$|G\$|B\$|Md\$)"
    r")",
    re.IGNORECASE,
)
PERIOD_PATTERN = re.compile(
    r"\b(?:(?:Q[1-4]|T[1-4])\s?20\d{2}|20\d{2})\b",
    re.IGNORECASE,
)

TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "Inflation": [
        "inflation", "cpi", "ipc", "consumer price", "prix à la consommation", "deflation", "disinflation", "désinflation"
    ],
    "Monetary Policy": [
        "interest rate", "policy rate", "taux directeur", "bank of canada", "banque du canada",
        "central bank", "banque centrale", "monetary policy", "politique monétaire",
        "rate cut", "rate hike", "cut rates", "hike rates", "baisse des taux", "hausse des taux",
        "bps", "basis point", "point de base", "points de base",
    ],
    "Labor Market": [
        "unemployment", "chômage", "employment", "emploi", "jobs", "wages", "salaires", "labor market", "marché du travail"
    ],
    "GDP & Growth": [
        "gdp", "pib", "growth", "croissance", "recession", "récession", "output", "productivity", "productivité"
    ],
    "Housing": [
        "housing", "logement", "mortgage", "hypothèque", "real estate", "immobilier", "shelter", "loyer", "rent"
    ],
    "Trade & FX": [
        "export", "import", "trade", "commerce", "tariff", "tarif", "exchange rate", "taux de change", "cad", "dollar"
    ],
}


def _dedupe_preserve_order(items: List[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for item in items:
        cleaned = " ".join(item.strip().split())
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def extract_economic_indicators(text: str) -> Dict[str, List[str]]:
    """Extract percentages, basis points, currency amounts, dates/quarters, and topics."""
    if not text or not text.strip():
        return {
            "percentages": [],
            "basis_points": [],
            "currency_amounts": [],
            "periods": [],
            "topics": [],
        }

    percentages = _dedupe_preserve_order(PERCENT_PATTERN.findall(text))
    basis_points = _dedupe_preserve_order(BPS_PATTERN.findall(text))
    currency_raw = CURRENCY_PATTERN.findall(text)
    currency_amounts = _dedupe_preserve_order(
        [c for c in currency_raw if any(ch.isdigit() for ch in c) and any(sym in c.lower() for sym in ("$", "cad", "usd", "dollar", "million", "billion", "trillion", "milliard", "m$", "g$", "b$"))]
    )
    periods = _dedupe_preserve_order(PERIOD_PATTERN.findall(text))

    lowered = text.lower()
    topics: List[str] = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(kw in lowered for kw in keywords):
            topics.append(topic)

    return {
        "percentages": percentages,
        "basis_points": basis_points,
        "currency_amounts": currency_amounts,
        "periods": periods,
        "topics": topics,
    }
