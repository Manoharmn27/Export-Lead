#!/usr/bin/env python3
"""Build a print-ready copy of the v8.1 visual architecture: all tabs expanded,
scroll clipping removed, and an appendix listing every stage and every node."""
import io, re

SRC = "docs/INVICTUS_2D_ARCH_v8.1.html"
OUT = "docs/INVICTUS_2D_ARCH_v8.1_visual_print.html"

s = io.open(SRC, encoding="utf-8").read()

PRINT_CSS = """
  <style id="print-patch">
    @page { size: A3 landscape; margin: 8mm; }
    body { padding: 0 !important; background: #070b14 !important;
             -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      .tabs-bar, .export-bar, .scenario-box, .header .export-btn { display: none !important; }
      .hidden { display: flex !important; }
      .scroll-x { overflow: visible !important; }
      .pipeline-wrap { min-width: 0 !important; }
      #view-pipeline, #view-topology, #view-corrections, #view-build { page-break-before: always; }
      #view-pipeline { page-break-before: auto; }
      .stage-card, .card, .panel-box, .zone { break-inside: avoid; }
      .container { max-width: none !important; }
    .appendix-grid { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
  </style>
"""

APPENDIX_JS = """
  <script>
    document.addEventListener("DOMContentLoaded", function () {
      var c = document.querySelector(".container");

      var stageCards = STAGES.map(function (s) {
        return '<div class="panel-box" style="min-width:0;">' +
          '<div class="mono" style="font-size:10.5px;color:#38bdf8;font-weight:700;">STAGE ' + s.step + ' \\u2022 ' + s.zone + '</div>' +
          '<div style="font-size:14px;font-weight:700;color:#f8fafc;margin:3px 0 2px;">' + s.title + '</div>' +
          '<div class="mono" style="font-size:11px;color:#a78bfa;margin-bottom:7px;">' + s.owner + '</div>' +
          '<p style="margin:0 0 8px;font-size:11.5px;color:#cbd5e1;line-height:1.45;">' + s.desc + '</p>' +
          '<div style="font-size:11px;color:#34d399;font-weight:700;margin-bottom:5px;">OUT: ' + s.output + '</div>' +
          '<div style="font-size:11px;color:#fde68a;background:rgba(251,191,36,.07);border:1px solid rgba(251,191,36,.28);border-radius:7px;padding:6px 8px;">Fails closed: ' + s.fail + '</div>' +
          '</div>';
      }).join("");

      var secA = document.createElement("div");
      secA.className = "card";
      secA.style.pageBreakBefore = "always";
      secA.innerHTML =
        '<div class="panel-label">Appendix A \\u2014 the nine stages, with the condition that stops each one</div>' +
        '<div class="appendix-grid" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;">' + stageCards + '</div>';
      c.appendChild(secA);

      var nodeCards = Object.keys(TOPO_NODES).map(function (k) {
        var n = TOPO_NODES[k];
        return '<div class="panel-box" style="min-width:0;">' +
          '<div style="font-size:13px;font-weight:700;color:#f8fafc;">' + n.title + '</div>' +
          '<div class="mono" style="font-size:10.5px;color:#38bdf8;margin:2px 0 6px;">' + n.zone + ' \\u2022 ' + n.owner + '</div>' +
          '<ul style="margin:0;padding-left:15px;font-size:11px;color:#cbd5e1;line-height:1.45;">' +
            n.items.map(function (i) { return '<li style="margin-bottom:4px;">' + i + '</li>'; }).join("") +
          '</ul></div>';
      }).join("");

      var secB = document.createElement("div");
      secB.className = "card";
      secB.style.pageBreakBefore = "always";
      secB.innerHTML =
        '<div class="panel-label">Appendix B \\u2014 the seven nodes and the orchestrator</div>' +
        '<div class="appendix-grid" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;">' + nodeCards + '</div>';
      c.appendChild(secB);

      var foot = document.createElement("div");
      foot.className = "card";
      foot.style.borderColor = "rgba(148,163,184,.3)";
      foot.innerHTML = '<div style="font-size:10.5px;color:#64748b;line-height:1.5;">' +
        'Document control \\u2014 v8.1 draft for Node 0. Circulate with governance/OD_REGISTER.md or every OD reference here is unresolvable (OD-46). ' +
        'Epistemic tags: CODEX, RATIFIED-PHASE1, PROPOSAL, ASSUMPTION, UNVERIFIED-REGULATORY. ' +
        'Limits are set in Regulation (EC) 396/2005; Regulation (EU) 2019/1793 is an increased-checks list and sets none of them (C-7). ' +
        'No threshold, fee, percentage or currency figure appears in this document; all of them live in the signed rule pack.</div>';
      c.appendChild(foot);
    });
  </script>
"""

s = s.replace("</head>", PRINT_CSS + "</head>", 1)
s = s.replace("</body>", APPENDIX_JS + "\n</body>", 1)

io.open(OUT, "w", encoding="utf-8", newline="").write(s)
print("wrote", OUT, len(s), "bytes")
