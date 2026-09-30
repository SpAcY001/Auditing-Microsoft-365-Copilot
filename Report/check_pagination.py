#!/usr/bin/env python3
"""Estimate Word pagination for the built report using real Times New Roman metrics.

Word breaks lines greedily, so measuring actual glyph advances against the template's
6.5in text column gives a close approximation of its line and page counts. Used to
confirm the abstract clears the assignment's 2-page minimum.
"""

from PIL import ImageFont

import build_report as R

FONT_DIR = "/System/Library/Fonts/Supplemental/"
FONTS = {
    "regular": FONT_DIR + "Times New Roman.ttf",
    "bold": FONT_DIR + "Times New Roman Bold.ttf",
    "italic": FONT_DIR + "Times New Roman Italic.ttf",
    "bolditalic": FONT_DIR + "Times New Roman Bold Italic.ttf",
}

SCALE = 100  # measure at 100x requested pt size, then divide, for sub-pt precision
COL_PT = 6.5 * 72          # 6.5in text column
PAGE_PT = 9.0 * 72         # 9in text height (11in less 1in margins)
LINE_FACTOR = 1.150        # Times New Roman ascent+descent+lineGap over em
_cache = {}


def font(style, size_pt):
    key = (style, size_pt)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTS[style], int(size_pt * SCALE))
    return _cache[key]


def width_pt(text, style, size_pt):
    return font(style, size_pt).getlength(text) / SCALE


def wrap_lines(text, style, size_pt, first_indent_pt=0.0):
    """Greedy line count for text in a COL_PT-wide column."""
    words = text.split()
    lines, current, limit = 0, "", COL_PT - first_indent_pt
    for word in words:
        trial = word if not current else current + " " + word
        if width_pt(trial, style, size_pt) <= limit:
            current = trial
        else:
            lines += 1
            current = word
            limit = COL_PT
    if current:
        lines += 1
    return max(lines, 1)


def block_height(text, style, size_pt, multiple=2.0, before=0.0, after=0.0,
                 first_indent_pt=0.0):
    lines = wrap_lines(text, style, size_pt, first_indent_pt)
    return lines * size_pt * LINE_FACTOR * multiple + before + after, lines


def main():
    flow = []  # (label, height_pt)

    flow.append(("title", block_height(R.TITLE, "bold", 14, before=20.0)[0]))
    flow.append(("authors", block_height(R.AUTHORS, "regular", 12)[0]))
    for i, line in enumerate(R.AFFILIATIONS):
        flow.append((f"affil{i+1}", block_height(line, "regular", 10)[0]))
    flow.append(("subtitle", block_height(R.SUBTITLE, "italic", 9)[0]))
    flow.append(("spacer", 10 * LINE_FACTOR * 2.0))

    abstract_start = sum(h for _, h in flow)
    abstract_height = 0.0
    abstract_lines = 0
    for label, text in R.ABSTRACT:
        h, lines = block_height(label + " " + text, "bolditalic", 9)
        abstract_height += h
        abstract_lines += lines
        flow.append((label[:28], h))

    abstract_end = abstract_start + abstract_height

    print(f"column width      : {COL_PT:.0f} pt (6.5 in)")
    print(f"page text height  : {PAGE_PT:.0f} pt (9.0 in)")
    print(f"abstract line ht  : {9 * LINE_FACTOR * 2.0:.2f} pt (9pt, double-spaced)")
    print(f"lines per page    : {PAGE_PT / (9 * LINE_FACTOR * 2.0):.1f}")
    print()
    print(f"title block height: {abstract_start:.1f} pt "
          f"({abstract_start / PAGE_PT:.2f} page)")
    print(f"abstract lines    : {abstract_lines}")
    print(f"abstract height   : {abstract_height:.1f} pt")
    print(f"ABSTRACT PAGES    : {abstract_height / PAGE_PT:.2f}")
    print(f"abstract ends at  : page {abstract_end / PAGE_PT:.2f} of the document")
    print()

    verdict = "PASS" if abstract_height / PAGE_PT >= 2.0 else "SHORT"
    print(f"2-page minimum    : {verdict}")
    if verdict == "SHORT":
        need = 2.0 * PAGE_PT - abstract_height
        per_line = 9 * LINE_FACTOR * 2.0
        print(f"  need ~{need / per_line:.0f} more lines "
              f"(~{need / per_line * 15:.0f} more words)")

    # References tail, for total document length.
    total = abstract_end + 10 * LINE_FACTOR * 2.0 + 20.0
    for entry in R.REFERENCES:
        h, _ = block_height(entry, "regular", 8, after=3.0, first_indent_pt=13.0)
        total += h
    print(f"total document    : {total / PAGE_PT:.2f} pages")


if __name__ == "__main__":
    main()
