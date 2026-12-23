#!/usr/bin/env python3
"""Generate the annual report ToC from a build manifest."""

import re
import sys
from pathlib import Path


def read_metadata(text):
    metadata = {}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return metadata
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip().strip("\"'")
    return metadata


def filename_title(path):
    title = re.sub(r"^\d+\s*[- ]?\s*", "", path.stem)
    title = title.replace("_", " ").replace("-", " ")
    title = re.sub(r"\s+", " ", title).strip()
    return title[:1].upper() + title[1:]


def clean_heading(title):
    return title.replace("**", "").replace("`", "").strip()


def markdown_title(path):
    text = path.read_text(encoding="utf-8")
    metadata = read_metadata(text)
    if metadata.get("toc", "").lower() == "false":
        return None
    if metadata.get("toc-title"):
        return metadata["toc-title"]

    headings = []
    for line in text.splitlines():
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if match:
            headings.append((len(match.group(1)), clean_heading(match.group(2))))
    level_one = [title for level, title in headings if level == 1]
    if len(level_one) == 1 and headings and headings[0][0] == 1:
        return metadata.get("title") or level_one[0]
    return filename_title(path)


def typst_escape(title):
    return title.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("#", "\\#")


def toc_row(title, page, separator=False):
    if separator:
        title_cell = f'#text(size: 12pt, weight: "bold")[{typst_escape(title)}]'
        page_cell = f'#text(size: 12pt, weight: "bold")[{page}]'
    else:
        title_cell = typst_escape(title)
        page_cell = page
    return f"  [{title_cell}], [{page_cell}],"


def generate(template_path, manifest_path, output_path):
    entries = []
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        filename, page = line.split("\t", 1)
        path = Path(filename)
        if path.resolve() == template_path.resolve() or path.name == "00-cover.pdf":
            continue
        layout = ""
        if path.suffix.lower() == ".md":
            metadata = read_metadata(path.read_text(encoding="utf-8"))
            layout = metadata.get("layout", "")
            title = markdown_title(path)
            if title is None:
                continue
        elif path.suffix.lower() == ".pdf":
            title = filename_title(path)
        else:
            continue
        entries.append((title, page, layout))

    template = template_path.read_text(encoding="utf-8")
    output = []
    found_placeholder = False
    for line in template.splitlines():
        if line.strip() == "// TOC_ENTRIES":
            found_placeholder = True
            output.extend(toc_row(title, page, layout == "separator") for title, page, layout in entries)
        else:
            output.append(line)
    if not found_placeholder:
        raise SystemExit(f"ToC template has no // TOC_ENTRIES placeholder: {template_path}")
    output_path.write_text("\n".join(output) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) != 4:
        raise SystemExit("Usage: generate-toc.py TEMPLATE MANIFEST OUTPUT")
    generate(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))


if __name__ == "__main__":
    main()
