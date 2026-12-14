# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pymupdf4llm",
#     "pymupdf",
# ]
# ///
"""Parse the SIH problem-statement PDFs into clean Markdown for review."""

from __future__ import annotations

import pathlib
import sys

import pymupdf4llm

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "sih"
OUT = ROOT / "parsed"


def main() -> int:
    OUT.mkdir(exist_ok=True)
    pdfs = sorted(SRC.glob("*.pdf"))
    if not pdfs:
        print("No PDFs found", file=sys.stderr)
        return 1

    for pdf in pdfs:
        md = pymupdf4llm.to_markdown(str(pdf))
        # Normalise filename: strip trailing " (1)" and spaces.
        stem = pdf.stem.replace(" (1)", "").strip().replace(" ", "_")
        dest = OUT / f"{stem}.md"
        dest.write_text(md, encoding="utf-8")
        print(f"[ok] {pdf.name} -> {dest.relative_to(ROOT)}  ({len(md):,} chars)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
