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

# Pandoc writes the .typ files into .build. Copy local assets alongside them
# so relative image paths in the Markdown resolve during Typst compilation.
while IFS= read -r -d '' asset; do
  rel="${asset#${SRC_DIR}/}"
  mkdir -p "$TEMP_DIR/$(dirname "$rel")"
  cp "$asset" "$TEMP_DIR/$rel"
done < <(find "$SRC_DIR" -type f ! -name '*.md' ! -name '*.pdf' -print0)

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

TOC_TEMPLATE=""
TOC_BASE=""
while IFS= read -r file; do
  case "$(basename "$file")" in
    *ToC.md|*toc.md|*Toc.md)
      TOC_TEMPLATE="$file"
      TOC_BASE="$(basename "$file")"
      break
      ;;
  esac
done < "$TEMP_DIR/files.txt"
if [ -z "$TOC_TEMPLATE" ]; then
  echo "Error: no ToC template found (expected *ToC.md)" >&2
  exit 1
fi
TOC_INPUT="${TEMP_DIR}/.toc-input.md"
TOC_NEXT="${TEMP_DIR}/.toc-next.md"
TOC_MANIFEST="${TEMP_DIR}/.toc-manifest.tsv"

# Create an initial ToC so its page count can be measured before the first pass.
: > "$TOC_MANIFEST"
while IFS= read -r file; do
  printf '%s\t1\n' "$file" >> "$TOC_MANIFEST"
done < "$TEMP_DIR/files.txt"
python3 ./scripts/generate-toc.py "$TOC_TEMPLATE" "$TOC_MANIFEST" "$TOC_NEXT"
cp "$TOC_NEXT" "$TOC_INPUT"

pass=1
while [ "$pass" -le 6 ]; do
  echo "  ToC pass $pass"
  : > "$TOC_MANIFEST"
  pdfs=()
  count=0
  page_offset=0
  front_matter_pages=0
  while IFS= read -r file; do
    count=$((count + 1))
    base=$(basename "$file")
    name="${base%.*}"
    ext="${base##*.}"
    out=$(printf '%s/%03d-%s.pdf' "$TEMP_DIR" "$count" "$name")
    page_start=$((page_offset + 1 - front_matter_pages))
    printf '%s\t%s\n' "$file" "$page_start" >> "$TOC_MANIFEST"

    case "$ext" in
      md)
        echo "  [$count] Rendering $base"
        layout=$(sed -n 's/^layout:[[:space:]]*//p' "$file" | head -n 1)
        layout=${layout:-default}
        input_file="$file"
        if [ "$base" = "$TOC_BASE" ]; then
          input_file="$TOC_INPUT"
        fi
        pandoc "$input_file" -o "$TEMP_DIR/$name.typ"
        cat "$STYLE" "$TEMP_DIR/$name.typ" > "$TEMP_DIR/$name-styled.typ"
        typst compile --root . --font-path assets/fonts \
          --input "layout=$layout" \
          --input "page-start=$page_start" \
          "$TEMP_DIR/$name-styled.typ" "$out"
        ;;
      pdf)
        echo "  [$count] Including $base"
        cp "$file" "$out"
        ;;
    esac
    pdfs+=("$out")
    pages=$(pdfinfo "$out" | awk '/^Pages:/ {print $2}')
    page_offset=$((page_offset + pages))
    if [ "$base" = "$TOC_BASE" ]; then
      front_matter_pages=$page_offset
    fi
  done < "$TEMP_DIR/files.txt"

  python3 ./scripts/generate-toc.py "$TOC_TEMPLATE" "$TOC_MANIFEST" "$TOC_NEXT"
  if cmp -s "$TOC_INPUT" "$TOC_NEXT"; then
    python3 ./scripts/merge-pdfs.py "$OUTPUT" "${pdfs[@]}"
    echo "Created $OUTPUT ($count sections, $page_offset pages)"
    exit 0
  fi
  cp "$TOC_NEXT" "$TOC_INPUT"
  pass=$((pass + 1))
done

echo "Error: ToC did not stabilize after 6 passes" >&2
exit 1
