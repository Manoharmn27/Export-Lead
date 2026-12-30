#!/usr/bin/env python3
"""Convert one of our internal markdown documents to a self-contained,
print-ready HTML file. Standard library only, no network, no dependencies.

Usage:  python tools/md2html.py docs/SOURCE.md OUT.html "Document title"
"""

import html
import re
import sys

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  :root {{
    --ink: #16181d;
    --muted: #5b6270;
    --rule: #d8dbe2;
    --band: #f5f6f8;
    --accent: #1f3d2b;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 0 0 4rem;
    background: #fff;
    color: var(--ink);
    font: 15px/1.6 "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
    /* Keep text searchable and copyable: no fi/fl ligature glyphs in the PDF. */
    font-variant-ligatures: no-common-ligatures;
  }}
  .sheet {{ max-width: 190mm; margin: 0 auto; padding: 18mm 6mm 0; }}
  h1 {{
    font-size: 26px; line-height: 1.2; margin: 0 0 .6rem;
    letter-spacing: .01em; border-bottom: 3px solid var(--accent); padding-bottom: .6rem;
  }}
  h2 {{
    font-size: 18px; margin: 2.4rem 0 .7rem; padding-top: .5rem;
    border-top: 1px solid var(--rule);
  }}
  h3 {{ font-size: 15.5px; margin: 1.6rem 0 .5rem; color: var(--accent); }}
  p {{ margin: .65rem 0; }}
  strong {{ font-weight: 700; }}
  em {{ font-style: italic; }}
  code {{
    font-family: "Cascadia Mono", Consolas, "SF Mono", Menlo, monospace;
    font-size: 12.5px; background: var(--band); padding: .08em .32em;
    border: 1px solid var(--rule); border-radius: 3px; white-space: nowrap;
  }}
  pre {{
    background: var(--band); border: 1px solid var(--rule); border-radius: 4px;
    padding: .9rem 1rem; overflow-x: auto;
  }}
  pre code {{ background: none; border: 0; padding: 0; white-space: pre; }}
  hr {{ border: 0; border-top: 1px solid var(--rule); margin: 1.8rem 0; }}
  blockquote {{
    margin: 1rem 0; padding: .2rem 0 .2rem 1rem;
    border-left: 3px solid var(--accent); color: #26303a; font-style: italic;
  }}
  table {{
    width: 100%; border-collapse: collapse; margin: 1rem 0 1.4rem;
    font-size: 12.6px; line-height: 1.45;
    font-family: "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  }}
  th, td {{
    border: 1px solid var(--rule); padding: .42rem .55rem;
    text-align: left; vertical-align: top;
  }}
  th {{ background: var(--band); font-weight: 600; }}
  tbody tr:nth-child(even) td {{ background: #fbfbfc; }}
  td code {{ white-space: normal; }}
  /* Decision and change ids are quoted in tickets and signatures; a line break
     inside "C-23" or "D-1" makes the id unusable. First columns hold only
     short labels, so they never need to wrap. */
  td:first-child, th:first-child {{ white-space: nowrap; }}
  ul, ol {{ margin: .6rem 0 .6rem 1.15rem; padding: 0; }}
  li {{ margin: .3rem 0; }}
  @page {{ size: A4; margin: 16mm 14mm; }}
  @media print {{
    body {{ font-size: 10.5pt; }}
    .sheet {{ padding: 0; max-width: none; }}
    h2, h3 {{ break-after: avoid; }}
    table, pre, blockquote {{ break-inside: avoid; }}
    tr {{ break-inside: avoid; }}
  }}
</style>
</head>
<body>
<div class="sheet">
{body}
</div>
</body>
</html>
"""

INLINE_CODE = re.compile(r"`([^`]+)`")


def inline(text: str) -> str:
    """Escape, then apply the inline subset: code spans, bold, italics."""
    out = html.escape(text, quote=False)
    out = INLINE_CODE.sub(lambda m: "<code>" + m.group(1) + "</code>", out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<em>\1</em>", out)
    return out


def cells(row: str):
    parts = row.strip().strip("|").split("|")
    return [c.strip() for c in parts]


def is_separator(row: str) -> bool:
    return bool(re.fullmatch(r"\|[\s:|-]+\|?", row.strip())) and "-" in row


BLOCK_START = re.compile(r"^\s*(([-*]|\d+\.)\s+|#{1,6}\s|>|\||```)")


def is_continuation(lines, i: int) -> bool:
    """True for an indented wrap line inside a list item.

    A list item wrapped over two source lines must stay one item. Without this,
    the second line becomes a paragraph and the next item starts a new list.
    """
    line = lines[i]
    if not line.strip() or not line[:1].isspace():
        return False
    return not BLOCK_START.match(line)


def convert(md: str) -> str:
    lines = md.splitlines()
    out = []
    i = 0
    para: list[str] = []

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para).strip()) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_para()
            fence = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                fence.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(fence), quote=False) + "</code></pre>")
            continue

        if not stripped:
            flush_para()
            i += 1
            continue

        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            flush_para()
            out.append("<hr>")
            i += 1
            continue

        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            flush_para()
            level = len(m.group(1))
            out.append(f"<h{level}>" + inline(m.group(2).strip()) + f"</h{level}>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            flush_para()
            header = cells(stripped)
            i += 2
            body = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                body.append(cells(lines[i].strip()))
                i += 1
            buf = ["<table>", "<thead><tr>"]
            buf += ["<th>" + inline(c) + "</th>" for c in header]
            buf.append("</tr></thead><tbody>")
            for row in body:
                buf.append("<tr>")
                buf.extend("<td>" + inline(c) + "</td>" for c in row)
                buf.append("</tr>")
            buf.append("</tbody></table>")
            out.append("".join(buf))
            continue

        if stripped.startswith(">"):
            flush_para()
            quoted = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quoted.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote>" + inline(" ".join(quoted)) + "</blockquote>")
            continue

        if re.match(r"^[-*]\s+", stripped):
            flush_para()
            items = []
            while i < len(lines):
                mark = re.match(r"^[-*]\s+", lines[i].strip())
                if mark:
                    items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                    i += 1
                elif items and is_continuation(lines, i):
                    items[-1] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            out.append("<ul>" + "".join("<li>" + inline(x) + "</li>" for x in items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            flush_para()
            items = []
            while i < len(lines):
                mark = re.match(r"^\d+\.\s+", lines[i].strip())
                if mark:
                    items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                    i += 1
                elif items and is_continuation(lines, i):
                    items[-1] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            out.append("<ol>" + "".join("<li>" + inline(x) + "</li>" for x in items) + "</ol>")
            continue

        para.append(stripped)
        i += 1

    flush_para()
    return "\n".join(out)


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src, dst = sys.argv[1], sys.argv[2]
    title = sys.argv[3] if len(sys.argv) > 3 else "INVICTUS-CORE"
    with open(src, encoding="utf-8") as fh:
        md = fh.read()
    page = TEMPLATE.format(title=html.escape(title), body=convert(md))
    with open(dst, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    print(f"wrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
