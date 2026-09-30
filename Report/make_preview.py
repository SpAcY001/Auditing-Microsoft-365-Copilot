#!/usr/bin/env python3
"""Render the built .docx as HTML that mirrors the template's page geometry.

Reads the actual document.xml so the preview reflects the built file rather than the
source strings, and draws 9in page boundaries so the abstract's page span can be
checked independently of the metric estimate in check_pagination.py.
"""

import html
import re
import zipfile
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent
DOCX = REPORT_DIR / "Initial_Report_TrackA.docx"
OUT = REPORT_DIR / "preview.html"

SIZE_CLASS = {"28": "t14", "24": "t12", "18": "t9", "16": "t8"}


def paragraphs():
    with zipfile.ZipFile(DOCX) as zf:
        xml = zf.read("word/document.xml").decode("utf-8")
    body = xml.split("<w:body>", 1)[1]
    for block in re.findall(r"<w:p>.*?</w:p>", body, re.S):
        ppr = re.search(r"<w:pPr>(.*?)</w:pPr>", block, re.S)
        ppr = ppr.group(1) if ppr else ""
        runs = []
        for r in re.findall(r"<w:r>.*?</w:r>", block, re.S):
            rpr = re.search(r"<w:rPr>(.*?)</w:rPr>", r, re.S)
            rpr = rpr.group(1) if rpr else ""
            text = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", r, re.S))
            runs.append((rpr, html.unescape(text)))
        yield ppr, runs


def main():
    out = []
    for ppr, runs in paragraphs():
        classes = []
        if 'w:jc w:val="center"' in ppr:
            classes.append("center")
        elif 'w:jc w:val="both"' in ppr:
            classes.append("just")
        if "w:hanging" in ppr:
            classes.append("hang")

        inner = []
        for rpr, text in runs:
            sz = re.search(r'<w:sz w:val="(\d+)"/>', rpr)
            rc = [SIZE_CLASS.get(sz.group(1), "")] if sz else []
            if "<w:b/>" in rpr:
                rc.append("b")
            if "<w:i/>" in rpr:
                rc.append("i")
            if "<w:u " in rpr:
                rc.append("u")
            if "<w:caps/>" in rpr:
                rc.append("caps")
            rc = " ".join(c for c in rc if c)
            inner.append(f'<span class="{rc}">{html.escape(text)}</span>' if rc
                         else html.escape(text))

        body = "".join(inner) or "&nbsp;"
        out.append(f'<p class="{" ".join(classes)}">{body}</p>')

    # Page rules every 9in down the flow, matching 11in paper less 1in margins.
    rules = "".join(
        f'<div class="pagerule" style="top:{9 * i}in"><span>page {i} ends</span></div>'
        for i in range(1, 5))

    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Initial Report preview</title>
<style>
  body {{ margin:0; background:#8a8a8a; font-family:"Times New Roman",Times,serif; }}
  .sheet {{ position:relative; width:6.5in; margin:24px auto; padding:0;
            background:#fff; box-shadow:0 2px 12px rgba(0,0,0,.4); }}
  .inner {{ position:relative; }}
  p {{ font-size:10pt; line-height:2.0; margin:0 0 0 0; }}
  .center {{ text-align:center; }}
  .just {{ text-align:justify; }}
  .hang {{ padding-left:13pt; text-indent:-13pt; margin-bottom:3pt; }}
  .t14 {{ font-size:14pt; }} .t12 {{ font-size:12pt; }}
  .t9  {{ font-size:9pt;  }} .t8  {{ font-size:8pt;  }}
  .b {{ font-weight:bold; }} .i {{ font-style:italic; }}
  .u {{ text-decoration:underline; }} .caps {{ text-transform:uppercase; }}
  .pagerule {{ position:absolute; left:0; right:0; border-top:1.5px dashed #c00; }}
  .pagerule span {{ position:absolute; right:0; top:2px; font:10px sans-serif;
                    color:#c00; background:#fff; padding:0 3px; }}
</style></head>
<body><div class="sheet"><div class="inner">
{rules}
{chr(10).join(out)}
</div></div></body></html>"""

    OUT.write_text(doc, encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"paragraphs rendered: {len(out)}")


if __name__ == "__main__":
    main()
