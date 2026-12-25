from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.analyzer import analyze_report

EXAMPLES_DIR = Path(__file__).resolve().parent / "examples"
SAMPLE_FILES = {
    "Bank of Canada Statement (EN)": EXAMPLES_DIR / "boc_statement_en.txt",
    "Rapport économique canadien (FR)": EXAMPLES_DIR / "rapport_economique_fr.txt",
    "Ottawa-Gatineau Labor Market (EN)": EXAMPLES_DIR / "ottawa_labor_market_en.txt",
}

st.set_page_config(page_title="AI Econ Brief", page_icon="🧠", layout="wide")


def main() -> None:
    st.title("🧠 AI Econ Brief — Bilingual Economic Report Analyzer")
    st.caption(
        "Paste any English or French economic report to extract quantitative indicators, "
        "estimate monetary policy stance (Hawkish / Dovish), and generate an instant brief."
    )

    with st.sidebar:
        st.header("Options")
        sample_choice = st.selectbox(
            "Load sample report / Exemple",
            options=["(Custom text)"] + list(SAMPLE_FILES.keys()),
        )
        max_sentences = st.slider("Summary length (sentences)", min_value=1, max_value=5, value=3)
        use_llm = st.checkbox(
            "Use LLM API if configured (GEMINI_API_KEY / OPENAI_API_KEY)",
            value=False,
        )

    default_text = ""
    if sample_choice != "(Custom text)":
        default_text = SAMPLE_FILES[sample_choice].read_text(encoding="utf-8")
    else:
        default_text = SAMPLE_FILES["Bank of Canada Statement (EN)"].read_text(encoding="utf-8")

    text = st.text_area("Economic report text / Texte du rapport", value=default_text, height=240)

    if st.button("Analyze Report / Analyser", type="primary") or text.strip():
        brief = analyze_report(text, max_sentences=max_sentences, use_llm=use_llm)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Language / Langue", "Français" if brief.language == "fr" else "English")
        c2.metric("Policy Stance", brief.policy_stance.label, f"{brief.policy_stance.score:+.2f}")
        c3.metric("Percentages Found", len(brief.indicators["percentages"]))
        c4.metric("Word Count", brief.word_count)

        # Visual gauge (-1 Dovish to +1 Hawkish)
        normalized = (brief.policy_stance.score + 1.0) / 2.0
        st.progress(normalized, text=f"Dovish (-1.0)  ←  {brief.policy_stance.score:+.2f}  →  Hawkish (+1.0)")

        col_left, col_right = st.columns([3, 2])
        with col_left:
            st.subheader("Executive Summary / Résumé")
            if brief.llm_summary:
                st.markdown(brief.llm_summary)
            else:
                for sent in brief.summary_sentences:
                    st.markdown(f"- {sent}")

            st.caption(f"Engine: `{brief.engine_used}`")

        with col_right:
            st.subheader("Extracted Indicators")
            st.write("**Percentages:**", ", ".join(brief.indicators["percentages"]) or "—")
            st.write("**Basis Points:**", ", ".join(brief.indicators["basis_points"]) or "—")
            st.write("**Currency Amounts:**", ", ".join(brief.indicators["currency_amounts"]) or "—")
            st.write("**Periods:**", ", ".join(brief.indicators["periods"]) or "—")
            st.write("**Topics:**", ", ".join(brief.indicators["topics"]) or "—")

        with st.expander("Export Markdown / JSON"):
            st.download_button(
                "Download Markdown",
                data=brief.to_markdown(),
                file_name="economic_brief.md",
                mime="text/markdown",
            )
            st.download_button(
                "Download JSON",
                data=brief.to_json(),
                file_name="economic_brief.json",
                mime="application/json",
            )


if __name__ == "__main__":
    main()
