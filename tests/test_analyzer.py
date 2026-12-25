from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.analyzer import analyze_report
from src.extractor import extract_economic_indicators
from src.language import detect_language
from src.sentiment import analyze_policy_stance
from src.summarizer import extractive_summarize

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = PROJECT_ROOT / "examples"


def test_detect_language_english_and_french() -> None:
    en_text = "The Bank of Canada expects inflation to return to the 2% target in 2025."
    fr_text = "La Banque du Canada prévoit un ralentissement de l'inflation et une croissance modérée."
    assert detect_language(en_text) == "en"
    assert detect_language(fr_text) == "fr"
    assert detect_language("") == "en"


def test_extract_economic_indicators_formats() -> None:
    text = (
        "In Q3 2024, inflation stood at 2.4%, the bank cut rates by 50 bps, "
        "and announced $2.5 billion in housing support alongside 500 M$ CAD."
    )
    ind = extract_economic_indicators(text)
    assert "2.4%" in ind["percentages"]
    assert any("50 bps" in b.lower() for b in ind["basis_points"])
    assert any("2.5 billion" in c.lower() for c in ind["currency_amounts"])
    assert "Q3 2024" in ind["periods"]
    assert "Inflation" in ind["topics"]
    assert "Monetary Policy" in ind["topics"]
    assert "Housing" in ind["topics"]


def test_policy_stance_hawkish_vs_dovish_en() -> None:
    hawkish = (
        "Persistent inflation and overheating demand raise upside risks, requiring "
        "tightening and another rate hike to remain restrictive and vigilant."
    )
    dovish = (
        "Slowing growth, cooling labor demand, and disinflation support easing "
        "with further rate cuts to mitigate downside risks."
    )
    res_h = analyze_policy_stance(hawkish, lang="en")
    res_d = analyze_policy_stance(dovish, lang="en")
    assert res_h.score > 0.2
    assert res_h.label == "Hawkish"
    assert res_d.score < -0.2
    assert res_d.label == "Dovish"


def test_policy_stance_hawkish_vs_dovish_fr() -> None:
    hawkish_fr = (
        "Une inflation persistante et des pressions à la hausse justifient un resserrement "
        "et une politique restrictive afin d'éviter la surchauffe."
    )
    dovish_fr = (
        "Le ralentissement économique et la désinflation favorisent une baisse des taux "
        "et un assouplissement pour soutenir la croissance."
    )
    res_h = analyze_policy_stance(hawkish_fr, lang="fr")
    res_d = analyze_policy_stance(dovish_fr, lang="fr")
    assert res_h.score > 0.2
    assert "Restrictif" in res_h.label
    assert res_d.score < -0.2
    assert "Accommodant" in res_d.label


def test_extractive_summarizer_edge_cases() -> None:
    assert extractive_summarize("", max_sentences=3) == []
    assert extractive_summarize("One short sentence.", max_sentences=3) == ["One short sentence."]
    assert extractive_summarize("One. Two.", max_sentences=0) == []

    long_text = (
        "The Bank of Canada reduced its policy rate by 25 bps to 3.75%. "
        "Inflation cooled to 1.9% in Q4 2024. "
        "The weather in Ottawa was sunny on Tuesday. "
        "GDP growth is projected at 2.1% in 2025. "
        "Housing demand is gradually recovering as mortgage rates decline."
    )
    summary = extractive_summarize(long_text, max_sentences=2)
    assert len(summary) == 2
    assert all(isinstance(s, str) and len(s) > 0 for s in summary)


def test_analyze_report_serialization() -> None:
    text = (EXAMPLES_DIR / "boc_statement_en.txt").read_text(encoding="utf-8")
    brief = analyze_report(text, max_sentences=3, use_llm=False)
    assert brief.language == "en"
    assert brief.engine_used == "extractive-tfidf"
    data = json.loads(brief.to_json())
    assert data["word_count"] > 50
    md = brief.to_markdown()
    assert "# AI Economic Brief" in md
    assert "## Executive Summary" in md


@pytest.mark.parametrize(
    "sample_name,expected_lang",
    [
        ("boc_statement_en.txt", "en"),
        ("rapport_economique_fr.txt", "fr"),
        ("ottawa_labor_market_en.txt", "en"),
    ],
)
def test_cli_end_to_end_on_examples(sample_name: str, expected_lang: str) -> None:
    sample_path = EXAMPLES_DIR / sample_name
    proc = subprocess.run(
        [sys.executable, "-m", "src.cli", "--input", str(sample_path), "--format", "json"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert payload["language"] == expected_lang
    assert len(payload["summary_sentences"]) >= 1
    assert len(payload["indicators"]["percentages"]) >= 1


def test_streamlit_app_smoke() -> None:
    at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.metric) == 4
