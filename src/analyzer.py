from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

from src.extractor import extract_economic_indicators
from src.language import detect_language
from src.llm_client import summarize_with_llm
from src.sentiment import PolicyStanceResult, analyze_policy_stance
from src.summarizer import extractive_summarize


@dataclass(frozen=True)
class EconomicBrief:
    language: str
    word_count: int
    summary_sentences: List[str]
    llm_summary: Optional[str]
    engine_used: str
    policy_stance: PolicyStanceResult
    indicators: Dict[str, List[str]]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "language": self.language,
            "word_count": self.word_count,
            "engine_used": self.engine_used,
            "summary_sentences": self.summary_sentences,
            "llm_summary": self.llm_summary,
            "policy_stance": asdict(self.policy_stance),
            "indicators": self.indicators,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    def to_markdown(self) -> str:
        if self.language == "fr":
            lines = [
                "# Synthèse économique IA",
                "",
                f"- **Langue détectée :** Français (`fr`)",
                f"- **Nombre de mots :** {self.word_count}",
                f"- **Moteur :** {self.engine_used}",
                f"- **Orientation monétaire :** **{self.policy_stance.label}** (`{self.policy_stance.score:+.3f}`)",
                "",
                "## Résumé clé",
                "",
            ]
            if self.llm_summary:
                lines.append(self.llm_summary)
            else:
                for sent in self.summary_sentences:
                    lines.append(f"- {sent}")
            lines.extend(["", "## Indicateurs extraits", ""])
            lines.append(f"- **Pourcentages :** {', '.join(self.indicators['percentages']) or 'Aucun'}")
            lines.append(f"- **Points de base :** {', '.join(self.indicators['basis_points']) or 'Aucun'}")
            lines.append(f"- **Montants :** {', '.join(self.indicators['currency_amounts']) or 'Aucun'}")
            lines.append(f"- **Périodes :** {', '.join(self.indicators['periods']) or 'Aucune'}")
            lines.append(f"- **Thèmes :** {', '.join(self.indicators['topics']) or 'Aucun'}")
            return "\n".join(lines)

        lines = [
            "# AI Economic Brief",
            "",
            f"- **Detected Language:** English (`en`)",
            f"- **Word Count:** {self.word_count}",
            f"- **Engine:** {self.engine_used}",
            f"- **Policy Stance:** **{self.policy_stance.label}** (`{self.policy_stance.score:+.3f}`)",
            "",
            "## Executive Summary",
            "",
        ]
        if self.llm_summary:
            lines.append(self.llm_summary)
        else:
            for sent in self.summary_sentences:
                lines.append(f"- {sent}")
        lines.extend(["", "## Extracted Indicators", ""])
        lines.append(f"- **Percentages:** {', '.join(self.indicators['percentages']) or 'None'}")
        lines.append(f"- **Basis Points:** {', '.join(self.indicators['basis_points']) or 'None'}")
        lines.append(f"- **Currency Amounts:** {', '.join(self.indicators['currency_amounts']) or 'None'}")
        lines.append(f"- **Periods:** {', '.join(self.indicators['periods']) or 'None'}")
        lines.append(f"- **Topics:** {', '.join(self.indicators['topics']) or 'None'}")
        return "\n".join(lines)


def analyze_report(text: str, max_sentences: int = 3, use_llm: bool = False) -> EconomicBrief:
    """Analyze an English or French economic report into a structured brief."""
    cleaned = text.strip()
    lang = detect_language(cleaned)
    word_count = len(cleaned.split()) if cleaned else 0
    indicators = extract_economic_indicators(cleaned)
    stance = analyze_policy_stance(cleaned, lang=lang)
    summary_sentences = extractive_summarize(cleaned, max_sentences=max_sentences)

    llm_summary: Optional[str] = None
    engine_used = "extractive-tfidf"
    if use_llm and cleaned:
        candidate = summarize_with_llm(cleaned, lang=lang, max_sentences=max_sentences)
        if candidate:
            llm_summary = candidate
            engine_used = "llm-api"

    return EconomicBrief(
        language=lang,
        word_count=word_count,
        summary_sentences=summary_sentences,
        llm_summary=llm_summary,
        engine_used=engine_used,
        policy_stance=stance,
        indicators=indicators,
    )
