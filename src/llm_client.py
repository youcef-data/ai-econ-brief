from __future__ import annotations

import os
from typing import Optional

import requests


def summarize_with_llm(
    text: str,
    lang: str = "en",
    max_sentences: int = 3,
    timeout: float = 10.0,
) -> Optional[str]:
    """Optionally summarize an economic report via Gemini or OpenAI API.

    Returns ``None`` cleanly when no API key is configured or if the API request fails.
    """
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    language_name = "French" if lang == "fr" else "English"
    prompt = (
        f"Summarize the following economic report in {max_sentences} crisp bullet points "
        f"in {language_name}, highlighting key numeric indicators and monetary policy implications:\n\n"
        f"{text}"
    )

    if gemini_key:
        try:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.0-flash:generateContent?key={gemini_key}"
            )
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            resp = requests.post(url, json=payload, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts and "text" in parts[0]:
                    return str(parts[0]["text"]).strip()
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
            return None

    if openai_key:
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {openai_key}"}
            payload = {
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            }
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            choices = data.get("choices", [])
            if choices:
                return str(choices[0]["message"]["content"]).strip()
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
            return None

    return None
