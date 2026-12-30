#!/usr/bin/env python3
"""Make the two page brief for an outside reviewer, with the two app images on
page two. Standard library only. Chrome prints the local HTML to PDF.

Usage:  python tools/nrg_brief.py docs/NRG_BRIEF_v1.pdf "Invictus-Core"
"""

from __future__ import annotations

import base64
import html
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2pdf  # noqa: E402  (reuse the Chrome finder)

ROOT = HERE.parent
SHOTS = [
    ("out/app_capture.png",
     "The sampler screen on a phone. The phone is paired, the lot is registered "
     "and the plan is fixed before any bag opens."),
    ("out/app_verify.png",
     "The check screen. Every check is listed, with the count of failures. The "
     "file was checked with no network."),
]

STEPS = [
    "The sampler photographs the closed seal of each of three jars on the phone.",
    "The phone makes a fingerprint of each photo. The photo stays on the phone.",
    "The phone signs each record with a key that belongs to that phone. The gate "
    "keeps the public half of that key.",
    "The gate mints one root hash for the sample.",
    "Later the certificate is read twice at the gate, and linked to the same seals.",
    "The last step writes one file with a claim. Anyone can re-check that file "
    "without network access, and the result is a list of checks.",
]

SHOWS = [
    "The page runs in a normal phone browser. No store, no account.",
    "The fingerprint of a photo on the phone matches the same fingerprint made on the "
    "laptop. We compared the two directly.",
    "A signature made on the phone is checked at the gate. A different key is refused.",
    "One sample of turmeric was walked from the seal photo to the checked file, and the "
    "check listed each item with no failures.",
]

LIMITS = [
    "It runs on one laptop and one phone, with our own sample. It is not in a "
    "supply chain.",
    "The rule packs are stand-ins in this copy. A real pack is signed before a lot "
    "is checked.",
    "The time stamp comes from a local key, not a public time authority.",
    "The certificate reaches the gate, but no locked store holds it yet.",
    "The phone keeps its key in the page storage, not in a phone chip.",
    "The gate signs nothing for a real lot, clears no hold and releases no funds.",
]

CSS = """
<style>
  :root { --ink:#16181d; --muted:#5b6270; --rule:#d8dbe2; --accent:#1f3d2b; }
  * { box-sizing: border-box; }
  body { margin:0; background:#fff; color:var(--ink);
         font: 10.5pt/1.55 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
         font-variant-ligatures: no-common-ligatures; }
  .sheet { width:190mm; margin:0 auto; padding:14mm 0 0; }
  .page { break-after: page; }
  .page:last-child { break-after: auto; }
  .tag { font: 600 8.4pt/1.4 "Segoe UI",Arial,sans-serif; letter-spacing:.09em;
         text-transform:uppercase; color:var(--accent); }
  h1 { font-size:21pt; line-height:1.16; margin:.35rem 0 .3rem; }
  .sub { color:var(--muted); font-size:10pt; margin:0 0 .9rem; }
  h2 { font-size:11.5pt; margin:1.15rem 0 .45rem; padding-top:.4rem;
       border-top:1px solid var(--rule); color:var(--accent); }
  p { margin:.45rem 0; }
  ol, ul { margin:.4rem 0 .4rem 1.1rem; padding:0; }
  li { margin:.22rem 0; }
  .lead { font-size:11pt; }
  .shots { display:flex; gap:8mm; justify-content:center; align-items:flex-start;
           margin:.6rem 0 0; }
  figure { margin:0; width:74mm; }
  /* the app banner sits at the top of each phone shot; crop it off */
  .shot { overflow:hidden; width:74mm; border:1px solid var(--rule); border-radius:4px; }
  .shot img { display:block; width:74mm; margin-top:-8mm; }
  figcaption { font: 8.6pt/1.4 "Segoe UI",Arial,sans-serif; color:var(--muted);
               margin-top:.35rem; }
  .foot { margin-top:1rem; padding-top:.5rem; border-top:1px solid var(--rule);
          font: 8.6pt/1.5 "Segoe UI",Arial,sans-serif; color:var(--muted); }
  @page { size:A4; margin:14mm 14mm; }
</style>
"""


def page_one() -> str:
    steps = "".join(f"<li>{html.escape(s)}</li>" for s in STEPS)
    limits = "".join(f"<li>{html.escape(s)}</li>" for s in LIMITS)
    return f"""
<section class="page">
  <p class="tag">Proposal · working copy · 14 Dec 2026</p>
  <h1>Invictus-Core: one record per sample, from the seal to the certificate</h1>
  <p class="sub">Sampler app and gate · brief for review · Manohar MN, Bengaluru</p>

  <p class="lead">We built a working copy of a sample record system. A sampler uses a
  phone. The phone makes the record and signs it. A gate on a laptop checks the
  record and mints one hash for the sample. We would like your review of the method.</p>

  <h2>The problem we are answering</h2>
  <p>A rejected order starts with a gap in the paper. A buyer tests a sample at a
  lab. The result is good, so the buyer orders. Months later the goods reach the EU
  border, and the lab there takes another sample. It finds a residue above the limit,
  or it finds that the certificate does not describe the bags in front of it. The
  container is held, sent back or destroyed. The supplier loses the goods and the
  buyer.</p>
  <p>We think the weak point is not the lab test. It is the link between the goods and
  the certificate. A record made at the bag, hashed and signed on the spot, ties the
  certificate to the bags that were sampled. That link is what this build tests.</p>

  <h2>What happens, in order</h2>
  <ol>{steps}</ol>

  <h2>Limits of this copy</h2>
  <ul>{limits}</ul>

  <p>We can show the build in a short call, and we can run it again on a sample of
  your choice. Ask us which sample type interests you, so the next run uses your case
  and not ours.</p>

  <p class="foot">Invictus-Core · Manohar MN · Bengaluru, India<br>
  The images on page two are screens of this build. They are not a certificate, and
  no authority has accepted this method.</p>
</section>
"""


def page_two() -> str:
    figs = []
    for rel, cap in SHOTS:
        data = base64.b64encode((ROOT / rel).read_bytes()).decode("ascii")
        figs.append(
            '<figure><div class="shot"><img alt="" src="data:image/png;base64,' + data +
            '"></div><figcaption>' + html.escape(cap) + "</figcaption></figure>"
        )
    shows = "".join(f"<li>{html.escape(s)}</li>" for s in SHOWS)
    return (
        '<section class="page"><p class="tag">What the build shows</p>'
        '<h2>What this copy shows today</h2><ul>' + shows + '</ul>' 
        '<h2>Two screens, one sample</h2>'
        '<div class="shots">' + "".join(figs) + "</div>"
        '<p class="foot">Shown at phone size. The left screen is the sampler at work, '
        "after pairing, lot and plan. The right screen is the check, run with no network."
        "</p></section>"
    )


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    pdf = pathlib.Path(sys.argv[1]).resolve()
    title = sys.argv[2] if len(sys.argv) > 2 else "Invictus-Core"

    page = (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(title)}</title>{CSS}</head><body>"
        '<div class="sheet">' + page_one() + page_two() + "</div></body></html>"
    )
    html_path = pdf.with_suffix(".html")
    html_path.write_text(page, encoding="utf-8", newline="\n")

    pdf.unlink(missing_ok=True)
    subprocess.run(
        [md2pdf.find_chrome(), "--headless=new", "--disable-gpu",
         "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html_path.as_uri()],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not pdf.exists():
        raise SystemExit("Chrome wrote no PDF")
    print(f"wrote {pdf} ({pdf.stat().st_size} bytes) and {html_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
