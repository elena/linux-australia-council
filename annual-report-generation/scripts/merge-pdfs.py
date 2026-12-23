#!/usr/bin/env python3
"""Merge PDF pages while preserving link annotations."""

import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def main():
    if len(sys.argv) < 3:
        raise SystemExit("Usage: merge-pdfs.py OUTPUT INPUT...")

    output = Path(sys.argv[1])
    writer = PdfWriter()
    for filename in sys.argv[2:]:
        reader = PdfReader(filename)
        for page in reader.pages:
            writer.add_page(page)

    with output.open("wb") as handle:
        writer.write(handle)


if __name__ == "__main__":
    main()
