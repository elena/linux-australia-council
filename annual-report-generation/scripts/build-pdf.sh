#!/bin/bash
# Build the annual report PDF from numbered Markdown and PDF files.
#
# Files in 2026/ are processed in numeric-prefix order:
#   - *.md  → rendered to PDF via Pandoc + Typst (with report-style.typ)
#   - *.pdf → included as-is
# All sections are then merged into a single PDF.
#
# Naming convention: NN-name.ext (zero-padded two-digit prefix).
# Example: 61-sponsor-logos.pdf will be inserted between 60- and 90- sections.

set -eu

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

SRC_DIR="2026"
OUTPUT="reports/year-$(basename "$SRC_DIR")-Annual-Report.pdf"

STYLE="${SRC_DIR}/report-style.typ"

TEMP_DIR=".build"
rm -rf "$TEMP_DIR"
mkdir -p "$TEMP_DIR"
trap "rm -rf '$TEMP_DIR'" EXIT

# Build the cover page
if [ -f "${SRC_DIR}/00-cover.typ" ]; then
  typst compile --root . --font-path assets/fonts "${SRC_DIR}/00-cover.typ" "${SRC_DIR}/00-cover.pdf"
fi

# Collect numbered files with their numeric prefix, sort by prefix
for f in "${SRC_DIR}"/[0-9]*.md "${SRC_DIR}"/[0-9]*.pdf; do
  [ -e "$f" ] || continue
  num=$(basename "$f" | grep -oE '^[0-9]+')
  printf '%s\t%s\n' "$num" "$f"
done | sort -n | cut -f2- > "$TEMP_DIR/files.txt"

if [ ! -s "$TEMP_DIR/files.txt" ]; then
  echo "Error: no numbered files found in $SRC_DIR" >&2
  exit 1
fi

pdfs=()
count=0
while IFS= read -r file; do
  count=$((count + 1))
  base=$(basename "$file")
  name="${base%.*}"
  ext="${base##*.}"
  out=$(printf '%s/%03d-%s.pdf' "$TEMP_DIR" "$count" "$name")

  case "$ext" in
    md)
      echo "  [$count] Rendering $base"
      pandoc "$file" -o "$TEMP_DIR/$name.typ"
      cat "$STYLE" "$TEMP_DIR/$name.typ" > "$TEMP_DIR/$name-styled.typ"
      typst compile --root . --font-path assets/fonts "$TEMP_DIR/$name-styled.typ" "$out"
      ;;
    pdf)
      echo "  [$count] Including $base"
      cp "$file" "$out"
      ;;
  esac
  pdfs+=("$out")
done < "$TEMP_DIR/files.txt"

pdfunite "${pdfs[@]}" "$OUTPUT"
echo "Created $OUTPUT ($count sections)"
