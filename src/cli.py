from __future__ import annotations

import argparse
from pathlib import Path

from src.analyzer import analyze_report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze and summarize bilingual (EN/FR) economic reports."
    )
    parser.add_argument("--input", type=Path, required=True, help="Path to input .txt file.")
    parser.add_argument(
        "--format",
        dest="fmt",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format.",
    )
    parser.add_argument(
        "--sentences",
        type=int,
        default=3,
        help="Maximum number of summary sentences.",
    )
    parser.add_argument(
        "--use-llm",
        action="store_true",
        help="Try GEMINI_API_KEY / OPENAI_API_KEY if set (falls back to offline engine).",
    )
    parser.add_argument("--output", type=Path, default=None, help="Optional output file path.")
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8")
    brief = analyze_report(text, max_sentences=args.sentences, use_llm=args.use_llm)
    rendered = brief.to_json() if args.fmt == "json" else brief.to_markdown()

    if args.output is not None:
        args.output.write_text(rendered, encoding="utf-8")
        print(f"Saved brief to {args.output}")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
