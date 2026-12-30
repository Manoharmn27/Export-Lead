#!/usr/bin/env python3
"""Markdown to a print-ready PDF, using tools/md2html.py and headless Chrome.

Usage:  python tools/md2pdf.py docs/SOURCE.md docs/OUT.pdf "Document title"

No network, no new dependency. Chrome renders the local HTML file.
"""

from __future__ import annotations

import html
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2html  # noqa: E402

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

# Print fixes on top of the shared template:
#  - long digests and error codes wrap inside a cell instead of running off the page
#  - columns size themselves to their content
#  - a page break never leaves a table row alone at the top of a page
EXTRA_CSS = """
<style>
  td:first-child, th:first-child { white-space: normal; }
  table { table-layout: auto; }
  table code, td code { white-space: normal; overflow-wrap: anywhere; }
  td, th { overflow-wrap: break-word; }
  pre, pre code { white-space: pre-wrap; overflow-wrap: anywhere; word-break: break-word; }
  pre { overflow-x: hidden; }
  h2, h3 { break-after: avoid; }
  table { break-inside: auto; }
  thead { display: table-header-group; }
</style>
"""


def merge_split_lists(body: str) -> str:
    """A numbered list separated by blank lines arrives as many one-item lists.

    Merge them back, so the numbers run 1, 2, 3 instead of restarting.
    """
    return re.sub(r"</ol>\s*<ol>", "", body)


def find_chrome() -> str:
    for path in CHROME_CANDIDATES:
        if pathlib.Path(path).exists():
            return path
    raise SystemExit("Chrome or Edge not found")


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src = pathlib.Path(sys.argv[1])
    pdf = pathlib.Path(sys.argv[2]).resolve()
    title = sys.argv[3] if len(sys.argv) > 3 else "INVICTUS-CORE"

    md = src.read_text(encoding="utf-8")
    body = merge_split_lists(md2html.convert(md))
    page = md2html.TEMPLATE.format(title=html.escape(title), body=body)
    page = page.replace("</head>", EXTRA_CSS + "</head>", 1)

    html_path = pdf.with_suffix(".html")
    html_path.write_text(page, encoding="utf-8", newline="\n")

    pdf.unlink(missing_ok=True)
    subprocess.run(
        [
            find_chrome(),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not pdf.exists():
        raise SystemExit("Chrome wrote no PDF")
    print(f"wrote {pdf} ({pdf.stat().st_size} bytes) and {html_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
