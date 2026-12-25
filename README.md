# AI Econ Brief — Bilingual Economic Report Analyzer / Analyseur IA de rapports économiques

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![NLP & AI](https://img.shields.io/badge/AI-NLP%20%2B%20Optional%20LLM-8A2BE2)](#)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## English

A **bilingual (EN/FR) AI & NLP tool** that analyzes central bank statements, macroeconomic reports, and news articles. It works **100% offline** using a built-in TF-IDF extractive summarizer and bilingual Hawkish/Dovish policy stance engine, with **optional LLM enhancement** (`GEMINI_API_KEY` or `OPENAI_API_KEY`).

### Key Features
- **Automatic Language Detection (EN/FR)** — Adapts summaries, labels, and sentiment lexicons automatically.
- **Structured Indicator Extraction** — Extracts percentages (`3.75%`), basis points (`25 bps` / `50 points de base`), currency figures (`$1.2 billion`, `4,5 milliards CAD`), quarters/years (`Q4 2024`, `T4 2024`), and macro topics.
- **Monetary Policy Stance Scorer** — Normalized score from `-1.0` (Dovish) to `+1.0` (Hawkish) with matched evidence terms.
- **Extractive Summarization + Optional LLM API** — Fast offline TF-IDF + numeric-density ranking, with automatic fallback if no API key is configured.
- **Web App (Streamlit) & CLI** — Export clean Markdown or JSON briefs in seconds.

### Quick Start
```bash
git clone https://github.com/youcef-data/ai-econ-brief.git
cd ai-econ-brief
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Launch the interactive web UI
streamlit run app.py

# Analyze a sample report via CLI
python -m src.cli --input examples/boc_statement_en.txt --format markdown
python -m src.cli --input examples/rapport_economique_fr.txt --format json

# Optional: enable LLM summarization
export GEMINI_API_KEY="your-key-here"
python -m src.cli --input examples/boc_statement_en.txt --use-llm

# Run automated tests
pytest -v
```

---

## Français

Un **outil IA et TAL bilingue (FR/EN)** qui analyse les communiqués de banques centrales, rapports macroéconomiques et articles financiers. Il fonctionne **100 % hors ligne** grâce à un moteur intégré de résumé extractif (TF-IDF) et d'analyse de ton monétaire (*Restrictif / Accommodant*), avec **mode LLM optionnel** (`GEMINI_API_KEY` ou `OPENAI_API_KEY`).

### Fonctionnalités principales
- **Détection automatique FR/EN** — Adapte la synthèse, les libellés et le lexique économique.
- **Extraction d'indicateurs** — Repère pourcentages, points de base, montants monétaires, trimestres/années et thèmes clés (inflation, politique monétaire, emploi, PIB, immobilier, commerce).
- **Score d'orientation monétaire** — Score normalisé entre `-1.0` (Accommodant) et `+1.0` (Restrictif).
- **Interface Streamlit & CLI** — Export immédiat en Markdown ou JSON.

### Lancement rapide
```bash
git clone https://github.com/youcef-data/ai-econ-brief.git
cd ai-econ-brief
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
