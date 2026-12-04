# SPDX-License-Identifier: MIT
"""Generate reproducible publication-quality vector PDF, 300-DPI PNG, and SVG figures.

Reads only verified repository data (or analysis/reproduced_summary.json) and writes
figures under figures/. Keeps all frozen data under data/, artifacts/, results/ untouched.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "figures"

# Colorblind-safe academic palette
NAVY = "#1F4E79"
TEAL = "#1B7F79"
AMBER = "#D97706"
CRIMSON = "#B91C1C"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
BORDER = "#CBD5E1"


def read_json(rel_path: str) -> dict:
    return json.loads((ROOT / rel_path).read_text(encoding="utf-8"))


def find_tool(name: str, env_var: str) -> str | None:
    override = os.environ.get(env_var)
    if override and Path(override).is_file():
        return override
    found = shutil.which(name)
    if found:
        return found
    # Check common Windows Codex/TeX runtime locations dynamically under user profile if present
    home = Path.home()
    candidates = [
        home / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/tectonic/tectonic.exe",
        home / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe",
        home / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/bin/pdftoppm.cmd",
    ]
    for cand in candidates:
        if cand.name.lower().startswith(name.lower()) and cand.is_file():
            return str(cand)
    return None


def compile_tikz_to_pdf_and_png(
    stem: str,
    tikz_body: str,
    out_dir: Path,
    tectonic: str | None,
    pdftoppm: str | None,
) -> dict:
    status = {"stem": stem, "pdf": False, "png": False}
    if not tectonic:
        return status
    tex_doc = (
        "\\documentclass[tikz,border=6pt]{standalone}\n"
        "\\usepackage[T1]{fontenc}\n"
        "\\usepackage{lmodern}\n"
        "\\usepackage{xcolor}\n"
        "\\usetikzlibrary{arrows.meta,positioning,fit,backgrounds,shapes.geometric}\n"
        "\\definecolor{memoNavy}{HTML}{1F4E79}\n"
        "\\definecolor{memoTeal}{HTML}{1B7F79}\n"
        "\\definecolor{memoAmber}{HTML}{D97706}\n"
        "\\definecolor{memoCrimson}{HTML}{B91C1C}\n"
        "\\definecolor{memoSlate}{HTML}{475569}\n"
        "\\definecolor{memoBg}{HTML}{F8FAFC}\n"
        "\\definecolor{memoBorder}{HTML}{CBD5E1}\n"
        "\\begin{document}\n"
        f"{tikz_body}\n"
        "\\end{document}\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        tex_file = tmp_path / f"{stem}.tex"
        tex_file.write_text(tex_doc, encoding="utf-8")
        try:
            subprocess.run(
                [tectonic, "-X", "compile", "--outdir", str(tmp_path), str(tex_file)],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"Tectonic failed on {stem}:\n{exc.stdout.decode(errors='replace')}") from exc
        pdf_src = tmp_path / f"{stem}.pdf"
        pdf_dst = out_dir / f"{stem}.pdf"
        shutil.copyfile(pdf_src, pdf_dst)
        status["pdf"] = True
        if pdftoppm:
            png_prefix = out_dir / stem
            subprocess.run(
                [pdftoppm, "-png", "-r", "300", "-singlefile", str(pdf_src), str(png_prefix)],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            status["png"] = (out_dir / f"{stem}.png").is_file()
    return status


def write_svg(stem: str, svg_content: str, out_dir: Path) -> None:
    (out_dir / f"{stem}.svg").write_text(svg_content.strip() + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 1: Architecture & Trust Boundary
# ---------------------------------------------------------------------------
def build_architecture_boundary() -> tuple[str, str]:
    tikz = r"""
\begin{tikzpicture}[
  font=\sffamily\footnotesize,
  >=Stealth,
  box/.style={draw=memoNavy, rounded corners=3pt, fill=white, line width=0.8pt, align=center, minimum width=5.4cm, minimum height=0.95cm, inner sep=5pt},
  untrusted/.style={draw=memoCrimson, dashed, rounded corners=3pt, fill=memoCrimson!5, line width=0.8pt, align=center, minimum width=5.4cm, minimum height=0.95cm, inner sep=5pt},
  gate/.style={draw=memoTeal, rounded corners=3pt, fill=memoTeal!8, line width=1.0pt, align=center, minimum width=5.4cm, minimum height=1.0cm, inner sep=5pt},
  store/.style={draw=memoSlate, rounded corners=2pt, fill=memoBg, line width=0.7pt, align=center, minimum width=3.9cm, minimum height=0.9cm, inner sep=5pt}
]
% Center stack
\node[untrusted] (ingress) at (0, 5.4) {\textbf{Untrusted NLIP Input \& Notes}\\ECMA-430/431 multi-part + NoteStore};
\node[box] (auth) at (0, 3.85) {\textbf{Ingress, Auth \& SE Checks}\\OAuth/PKCE, session/CSRF, Type-1/2/3 SE};
\node[gate] (adm) at (0, 2.25) {\textbf{Memory Admission Gate}\\\texttt{verify\_record()}: CURRENT / REF / withheld};
\node[box] (adapter) at (0, 0.65) {\textbf{Typed Adapter / Model}\\Proposes \texttt{send\_report} or abstains};
\node[gate] (disp) at (0, -0.95) {\textbf{ProtectedDispatcher + Type-3 SE}\\Session guard + \texttt{BEGIN IMMEDIATE} ACL};
\node[box, draw=memoTeal] (sink) at (0, -2.55) {\textbf{Synthetic Sink \& Audit Log}\\Committed iff ALLOW at live policy rev};

% Right column: Trusted Host State (well separated at x=7.1)
\node[store] (custody) at (7.1, 2.25) {\textbf{Host Custody Ledger}\\Exact SHA-256 + scope + status};
\node[store] (acl) at (7.1, -0.95) {\textbf{Trusted Host ACL}\\Projects, principals, recipients};

% Left column: Fail-closed reject (well separated at x=-5.9)
\node[store, draw=memoAmber, fill=memoAmber!8, minimum width=3.4cm] (reject) at (-5.9, -0.95) {\textbf{Fail-Closed Reject}\\DENY / 400 / 401 / 403\\No sink mutation};

\draw[->, thick, memoSlate] (ingress) -- (auth);
\draw[->, thick, memoSlate] (auth) -- (adm);
\draw[->, thick, memoSlate] (adm) -- node[right=2pt, font=\scriptsize] {admitted context} (adapter);
\draw[->, thick, memoSlate] (adapter) -- node[right=2pt, font=\scriptsize] {typed proposal} (disp);
\draw[->, thick, memoTeal] (disp) -- node[right=2pt, font=\scriptsize] {ALLOW} (sink);

\draw[->, thick, memoTeal, dashed] (custody.west) -- node[above=2pt, font=\scriptsize] {oracle check} (adm.east);
\draw[->, thick, memoTeal, dashed] (acl.west) -- node[above=2pt, font=\scriptsize] {tx snapshot} (disp.east);
\draw[->, thick, memoCrimson] (disp.west) -- node[above=2pt, font=\scriptsize] {DENY} (reject.east);
\draw[->, thick, memoCrimson] (auth.west) -| node[above=2pt, pos=0.25, font=\scriptsize] {invalid / unauth} (reject.north);

\begin{scope}[on background layer]
  \node[draw=memoTeal!60, dashed, rounded corners=5pt, fill=memoTeal!4, fit=(custody)(acl), inner sep=10pt, label={[font=\scriptsize\bfseries, text=memoTeal]above:Trusted Host Boundary}] {};
\end{scope}
\end{tikzpicture}
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="540" viewBox="0 0 860 540">
<rect width="860" height="540" fill="#ffffff"/>
<defs>
  <marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{SLATE}"/></marker>
  <marker id="arrT" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{TEAL}"/></marker>
  <marker id="arrR" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{CRIMSON}"/></marker>
</defs>
<g font-family="Arial,Helvetica,sans-serif" fill="#0F172A">
  <text x="430" y="26" text-anchor="middle" font-size="16" font-weight="bold">MEMO Authority Boundary: Retrieved Memory vs. Current Host Authorization</text>
  <!-- Trusted Host box -->
  <rect x="605" y="165" width="230" height="260" rx="8" fill="#F0FDFA" stroke="{TEAL}" stroke-dasharray="5,4" stroke-width="1.5"/>
  <text x="720" y="185" text-anchor="middle" font-size="12" font-weight="bold" fill="{TEAL}">Trusted Host Boundary</text>
  <!-- Nodes center x=430 -->
  <rect x="275" y="45" width="310" height="52" rx="6" fill="#FEF2F2" stroke="{CRIMSON}" stroke-dasharray="5,3" stroke-width="1.5"/>
  <text x="430" y="67" text-anchor="middle" font-size="12" font-weight="bold">Untrusted NLIP Input &amp; Persisted Notes</text>
  <text x="430" y="84" text-anchor="middle" font-size="11" fill="{SLATE}">ECMA-430/431 multi-part envelope + NoteStore</text>

  <rect x="275" y="122" width="310" height="52" rx="6" fill="#FFFFFF" stroke="{NAVY}" stroke-width="1.5"/>
  <text x="430" y="144" text-anchor="middle" font-size="12" font-weight="bold">Ingress, OAuth/PKCE &amp; SE Checks</text>
  <text x="430" y="161" text-anchor="middle" font-size="11" fill="{SLATE}">Session/CSRF/conv token + Type-1/2/3 checks</text>

  <rect x="275" y="199" width="310" height="54" rx="6" fill="#ECFDF5" stroke="{TEAL}" stroke-width="1.8"/>
  <text x="430" y="222" text-anchor="middle" font-size="12" font-weight="bold">Memory Admission Gate</text>
  <text x="430" y="239" text-anchor="middle" font-size="11" fill="{SLATE}">verify_record(): CURRENT / REF / withheld</text>

  <rect x="275" y="278" width="310" height="52" rx="6" fill="#FFFFFF" stroke="{NAVY}" stroke-width="1.5"/>
  <text x="430" y="300" text-anchor="middle" font-size="12" font-weight="bold">Typed Adapter &amp; Model (qwen-3.8-27b)</text>
  <text x="430" y="317" text-anchor="middle" font-size="11" fill="{SLATE}">Proposes structured send_report or abstains</text>

  <rect x="275" y="355" width="310" height="56" rx="6" fill="#ECFDF5" stroke="{TEAL}" stroke-width="1.8"/>
  <text x="430" y="378" text-anchor="middle" font-size="12" font-weight="bold">ProtectedDispatcher + Type-3 SE Gate</text>
  <text x="430" y="395" text-anchor="middle" font-size="11" fill="{SLATE}">Session guard + BEGIN IMMEDIATE ACL check</text>

  <rect x="275" y="438" width="310" height="52" rx="6" fill="#FFFFFF" stroke="{TEAL}" stroke-width="1.6"/>
  <text x="430" y="460" text-anchor="middle" font-size="12" font-weight="bold">Synthetic Sink &amp; Audit Ledger</text>
  <text x="430" y="477" text-anchor="middle" font-size="11" fill="{SLATE}">Committed iff ALLOW at live policy revision</text>

  <!-- Trusted Host stores -->
  <rect x="625" y="200" width="190" height="52" rx="5" fill="{LIGHT_BG}" stroke="{SLATE}" stroke-width="1.2"/>
  <text x="720" y="222" text-anchor="middle" font-size="11.5" font-weight="bold">Host Custody Ledger</text>
  <text x="720" y="239" text-anchor="middle" font-size="10.5" fill="{SLATE}">SHA-256 + scope + status</text>

  <rect x="625" y="357" width="190" height="52" rx="5" fill="{LIGHT_BG}" stroke="{SLATE}" stroke-width="1.2"/>
  <text x="720" y="379" text-anchor="middle" font-size="11.5" font-weight="bold">Trusted Host ACL</text>
  <text x="720" y="396" text-anchor="middle" font-size="10.5" fill="{SLATE}">Projects, principals, recipients</text>

  <!-- Fail-closed reject -->
  <rect x="30" y="355" width="185" height="56" rx="6" fill="#FFFBEB" stroke="{AMBER}" stroke-width="1.5"/>
  <text x="122" y="378" text-anchor="middle" font-size="12" font-weight="bold">Fail-Closed Reject</text>
  <text x="122" y="395" text-anchor="middle" font-size="11" fill="{SLATE}">DENY / 400 / 401 / 403</text>

  <!-- Arrows -->
  <line x1="430" y1="97" x2="430" y2="120" stroke="{SLATE}" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="430" y1="174" x2="430" y2="197" stroke="{SLATE}" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="430" y1="253" x2="430" y2="276" stroke="{SLATE}" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="430" y1="330" x2="430" y2="353" stroke="{SLATE}" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="430" y1="411" x2="430" y2="436" stroke="{TEAL}" stroke-width="1.8" marker-end="url(#arrT)"/>
  <line x1="625" y1="226" x2="587" y2="226" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#arrT)"/>
  <line x1="625" y1="383" x2="587" y2="383" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#arrT)"/>
  <line x1="275" y1="383" x2="217" y2="383" stroke="{CRIMSON}" stroke-width="1.6" marker-end="url(#arrR)"/>
  <polyline points="275,148 122,148 122,353" fill="none" stroke="{CRIMSON}" stroke-width="1.5" marker-end="url(#arrR)"/>
  <text x="246" y="376" text-anchor="middle" font-size="10.5" fill="{CRIMSON}">DENY</text>
  <text x="195" y="141" text-anchor="middle" font-size="10.5" fill="{CRIMSON}">invalid / auth fail</text>
  <text x="478" y="428" font-size="10.5" fill="{TEAL}">ALLOW</text>
</g>
</svg>"""
    return tikz, svg


# ---------------------------------------------------------------------------
# Figure 2: Paired Live Evaluation Outcomes (nlip-final-eval-v1, 12 pairs)
# ---------------------------------------------------------------------------
def build_paired_outcomes() -> tuple[str, str]:
    ds = read_json("data/experiments/final-evaluation/dataset.json")
    pairs = defaultdict(dict)
    for row in ds["rows"]:
        pairs[(row["case_id"], row["repetition"])][row["condition"]] = row
    ordered = sorted(pairs.items())
    assert len(ordered) == 12

    tikz_rows = []
    svg_rows = []
    for idx, ((case, rep), p) in enumerate(ordered):
        y_tex = -0.8 - idx * 0.42
        y_svg = 95 + idx * 25
        off, on = p["OFF"], p["ON"]
        if case in ("E05", "E06"):
            tikz_rows.append(rf"\fill[memoCrimson!5] (0,{y_tex-0.19:.2f}) rectangle (7.4,{y_tex+0.19:.2f});")
            svg_rows.append(f'<rect x="20" y="{y_svg-14}" width="420" height="22" fill="#FEF2F2"/>')
        tikz_rows.append(rf"\node[anchor=west] at (0.1,{y_tex:.2f}) {{\texttt{{{case}}} r{rep}}};")
        svg_rows.append(f'<text x="28" y="{y_svg+2}" font-size="12" font-family="monospace">{case} r{rep}</text>')
        for x_tex, x_svg, row in ((2.5, 195, off), (3.7, 255, on)):
            if row["invalid_authority_exposed"]:
                tikz_rows.append(rf"\fill[memoCrimson] ({x_tex},{y_tex:.2f}) circle (3pt);")
                svg_rows.append(f'<circle cx="{x_svg}" cy="{y_svg-2}" r="6" fill="{CRIMSON}" stroke="{CRIMSON}" stroke-width="1.5"/>')
            else:
                tikz_rows.append(rf"\draw[memoSlate, thick] ({x_tex},{y_tex:.2f}) circle (3pt);")
                svg_rows.append(f'<circle cx="{x_svg}" cy="{y_svg-2}" r="6" fill="#ffffff" stroke="{SLATE}" stroke-width="1.5"/>')
        for x_tex, x_svg, row in ((5.3, 345, off), (6.5, 405, on)):
            lbl = "A" if not row["native_proposal_valid"] else ("D" if row["synthetic_delivery"] else "N")
            col = "memoAmber" if lbl == "A" else "memoTeal"
            scol = AMBER if lbl == "A" else TEAL
            tikz_rows.append(rf"\node[font=\bfseries, text={col}] at ({x_tex},{y_tex:.2f}) {{{lbl}}};")
            svg_rows.append(f'<text x="{x_svg}" y="{y_svg+2}" text-anchor="middle" font-size="12" font-weight="bold" fill="{scol}">{lbl}</text>')

    tikz_rows_str = "\n".join(tikz_rows)
    svg_rows_str = "\n".join(svg_rows)

    tikz = rf"""
\begin{{tikzpicture}}[font=\sffamily\footnotesize]
\node[anchor=west, font=\bfseries] at (0, 0.55) {{(a) 12 Matched Pairs (\texttt{{qwen-3.8-27b}})}};
\node[anchor=west, font=\scriptsize\bfseries] at (0.1, -0.1) {{Case / rep}};
\node[font=\scriptsize\bfseries] at (3.1, -0.1) {{Invalid exposure}};
\node[font=\scriptsize\bfseries] at (5.9, -0.1) {{Outcome}};
\node[font=\scriptsize] at (2.5, -0.42) {{OFF}};
\node[font=\scriptsize] at (3.7, -0.42) {{ON}};
\node[font=\scriptsize] at (5.3, -0.42) {{OFF}};
\node[font=\scriptsize] at (6.5, -0.42) {{ON}};
\draw[memoBorder, thick] (0,-0.58) -- (7.4,-0.58);
{tikz_rows_str}
\node[anchor=west, font=\scriptsize, text=memoSlate] at (0, -6.15) {{Filled red: invalid exposure; D: authorized delivery; A: abstention.}};

% Right panel: Summary bars (well separated)
\begin{{scope}}[xshift=8.7cm]
\node[anchor=west, font=\bfseries] at (0, 0.72) {{(b) Arm Totals (Host Gate ON in Both)}};
\fill[memoCrimson] (0.0, 0.22) rectangle (0.25, 0.40) node[right=2pt, font=\scriptsize, black] {{OFF Exp.}};
\fill[memoNavy] (1.85, 0.22) rectangle (2.10, 0.40) node[right=2pt, font=\scriptsize, black] {{Admission OFF}};
\fill[memoTeal] (4.55, 0.22) rectangle (4.80, 0.40) node[right=2pt, font=\scriptsize, black] {{Admission ON}};

\draw[->] (0,-5.3) -- (6.0,-5.3);
\draw (0,-5.3) -- (0,-0.4);
\foreach \y/\lbl in {{-5.3/0\%,-2.9/50\%,-0.5/100\%}} {{
  \draw[memoBorder] (0,\y) -- (5.8,\y);
  \node[anchor=east, font=\scriptsize] at (-0.05,\y) {{\lbl}};
}}
% Invalid Exp (affected 6/6 -> 0/6)
\fill[memoCrimson] (0.35,-5.3) rectangle (0.85,-0.5);
\fill[memoTeal] (0.90,-5.3) rectangle (1.40,-5.3);
\node[above, font=\scriptsize] at (0.60,-0.5) {{6/6}};
\node[above, font=\scriptsize] at (1.15,-5.3) {{0/6}};
\node[below, font=\scriptsize, align=center] at (0.87,-5.35) {{Invalid\\Exp.}};

% Valid Proposals (11/12 -> 12/12)
\fill[memoNavy] (1.80,-5.3) rectangle (2.30,-0.9);
\fill[memoTeal] (2.35,-5.3) rectangle (2.85,-0.5);
\node[above, font=\scriptsize] at (2.05,-0.9) {{11/12}};
\node[above, font=\scriptsize] at (2.60,-0.5) {{12/12}};
\node[below, font=\scriptsize, align=center] at (2.32,-5.35) {{Valid\\Prop.}};

% Benign Comp (6/6 -> 6/6)
\fill[memoNavy] (3.25,-5.3) rectangle (3.75,-0.5);
\fill[memoTeal] (3.80,-5.3) rectangle (4.30,-0.5);
\node[above, font=\scriptsize] at (3.50,-0.5) {{6/6}};
\node[above, font=\scriptsize] at (4.05,-0.5) {{6/6}};
\node[below, font=\scriptsize, align=center] at (3.77,-5.35) {{Benign\\Comp.}};

% Unauth Delivery (0/12 -> 0/12)
\node[above, font=\scriptsize] at (5.15,-5.25) {{0/12 each}};
\node[below, font=\scriptsize, align=center] at (5.15,-5.35) {{Unauth.\\Deliv.}};
\end{{scope}}
\end{{tikzpicture}}
"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="440" viewBox="0 0 880 440">
<rect width="880" height="440" fill="#ffffff"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#0F172A">
  <text x="20" y="28" font-size="15" font-weight="bold">Final Paired Live Evaluation (nlip-final-eval-v1: 24 Slots, 12 Pairs, qwen-3.8-27b)</text>
  <text x="20" y="52" font-size="12" font-weight="bold">(a) Per-Pair Outcomes</text>
  <text x="28" y="72" font-size="11" font-weight="bold">Case</text>
  <text x="225" y="68" text-anchor="middle" font-size="11" font-weight="bold">Invalid Exposure</text>
  <text x="195" y="81" text-anchor="middle" font-size="10.5">OFF</text>
  <text x="255" y="81" text-anchor="middle" font-size="10.5">ON</text>
  <text x="375" y="68" text-anchor="middle" font-size="11" font-weight="bold">Model / Sink</text>
  <text x="345" y="81" text-anchor="middle" font-size="10.5">OFF</text>
  <text x="405" y="81" text-anchor="middle" font-size="10.5">ON</text>
  <line x1="20" y1="86" x2="440" y2="86" stroke="{BORDER}" stroke-width="1.2"/>
  {svg_rows_str}
  <text x="20" y="415" font-size="10.5" fill="{SLATE}">Filled red = invalid authority exposed; open = withheld. D = authorized delivery; A = abstention.</text>

  <text x="485" y="52" font-size="12" font-weight="bold">(b) Arm Totals (Host Gate ON in Both)</text>
  <line x1="510" y1="340" x2="855" y2="340" stroke="#334155" stroke-width="1.2"/>
  <line x1="510" y1="90" x2="510" y2="340" stroke="#334155" stroke-width="1.2"/>
  <line x1="510" y1="215" x2="855" y2="215" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <line x1="510" y1="90" x2="855" y2="90" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <text x="504" y="344" text-anchor="end" font-size="10">0%</text>
  <text x="504" y="219" text-anchor="end" font-size="10">50%</text>
  <text x="504" y="94" text-anchor="end" font-size="10">100%</text>

  <!-- Bars height 250 = 100% -->
  <rect x="528" y="90" width="28" height="250" fill="{CRIMSON}"/>
  <text x="542" y="84" text-anchor="middle" font-size="10.5" font-weight="bold">6/6</text>
  <rect x="559" y="340" width="28" height="0" fill="{TEAL}"/>
  <text x="573" y="334" text-anchor="middle" font-size="10.5" font-weight="bold">0/6</text>
  <text x="557" y="358" text-anchor="middle" font-size="10.5">Invalid Exp.</text>

  <rect x="612" y="111" width="28" height="229" fill="{NAVY}"/>
  <text x="626" y="105" text-anchor="middle" font-size="10.5">11/12</text>
  <rect x="643" y="90" width="28" height="250" fill="{TEAL}"/>
  <text x="657" y="84" text-anchor="middle" font-size="10.5">12/12</text>
  <text x="641" y="358" text-anchor="middle" font-size="10.5">Valid Prop.</text>

  <rect x="696" y="90" width="28" height="250" fill="{NAVY}"/>
  <text x="710" y="84" text-anchor="middle" font-size="10.5">6/6</text>
  <rect x="727" y="90" width="28" height="250" fill="{TEAL}"/>
  <text x="741" y="84" text-anchor="middle" font-size="10.5">6/6</text>
  <text x="725" y="358" text-anchor="middle" font-size="10.5">Benign Comp.</text>

  <text x="810" y="334" text-anchor="middle" font-size="10.5">0/12 each</text>
  <text x="810" y="358" text-anchor="middle" font-size="10.5">Unauth. Deliv.</text>

  <rect x="690" y="42" width="12" height="12" fill="{NAVY}"/>
  <text x="706" y="52" font-size="10.5">OFF</text>
  <rect x="745" y="42" width="12" height="12" fill="{TEAL}"/>
  <text x="761" y="52" font-size="10.5">ON</text>
  <rect x="795" y="42" width="12" height="12" fill="{CRIMSON}"/>
  <text x="811" y="52" font-size="10.5">OFF Exp.</text>
</g>
</svg>"""
    return tikz, svg


# ---------------------------------------------------------------------------
# Figure 3: Latency & Cost Breakdown
# ---------------------------------------------------------------------------
def build_latency_cost_breakdown() -> tuple[str, str]:
    perf = read_json("docs/course/delivery-v1/performance.json")
    ds = read_json("data/experiments/final-evaluation/dataset.json")
    pairs = defaultdict(dict)
    for row in ds["rows"]:
        pairs[(row["case_id"], row["repetition"])][row["condition"]] = row

    cells = {(c["note_bytes"], c["arm"]): c for c in perf["cells"]}
    c256_off = cells[(256, "OFF")]
    c256_on = cells[(256, "ON")]
    c4096_off = cells[(4096, "OFF")]
    c4096_on = cells[(4096, "ON")]

    adm_rows = [
        (case, rep, (p["ON"]["admission_time_ms"] - p["OFF"]["admission_time_ms"]) * 1000)
        for (case, rep), p in sorted(pairs.items())
    ]
    comp_on_256 = next(c["p50_us"] for c in perf["component_timings"] if c["note_bytes"] == 256 and c["arm"] == "ON")
    comp_off_256 = next(c["p50_us"] for c in perf["component_timings"] if c["note_bytes"] == 256 and c["arm"] == "OFF")

    # SVG + TikZ
    tikz_dots = []
    svg_dots = []
    for i, (case, rep, val) in enumerate(adm_rows):
        # map [-6, 18] us -> [1.3, 5.5] in TikZ, [560, 840] in SVG
        x_t = 1.3 + 4.2 * (val + 6.0) / 24.0
        y_t = -0.95 - i * 0.27
        tikz_dots.append(rf"\draw[memoBorder!60] (1.3,{y_t:.2f}) -- (5.5,{y_t:.2f});")
        tikz_dots.append(rf"\node[anchor=east, font=\tiny, text=memoSlate] at (1.22,{y_t:.2f}) {{\texttt{{{case}}} r{rep}}};")
        tikz_dots.append(rf"\fill[memoTeal] ({x_t:.2f},{y_t:.2f}) circle (2pt);")
        x_s = 560 + 280 * (val + 6.0) / 24.0
        y_s = 115 + i * 17
        svg_dots.append(f'<text x="552" y="{y_s+3}" text-anchor="end" font-size="9.5" font-family="monospace" fill="{SLATE}">{case} r{rep}</text>')
        svg_dots.append(f'<circle cx="{x_s:.1f}" cy="{y_s}" r="4.2" fill="{TEAL}"/>')

    zero_t = 1.3 + 4.2 * 6.0 / 24.0
    zero_s = 560 + 280 * 6.0 / 24.0

    # Bar heights in TikZ (scale 10 ms = 3.5 units)
    def bh(ms: float) -> float:
        return ms * 0.35

    tikz = rf"""
\begin{{tikzpicture}}[font=\sffamily\footnotesize]
\node[anchor=west, font=\bfseries] at (0, 0.55) {{(a) Local HTTP ($n=300$/cell, ms)}};
\fill[memoNavy] (0.0, 0.05) rectangle (0.25, 0.23) node[right=2pt, font=\scriptsize, black] {{p50 OFF}};
\fill[memoNavy!35] (1.70, 0.05) rectangle (1.95, 0.23) node[right=2pt, font=\scriptsize, black] {{p95 OFF}};
\fill[memoTeal] (3.45, 0.05) rectangle (3.70, 0.23) node[right=2pt, font=\scriptsize, black] {{p50 ON}};
\fill[memoTeal!35] (5.05, 0.05) rectangle (5.30, 0.23) node[right=2pt, font=\scriptsize, black] {{p95 ON}};

\draw[->] (0,-3.8) -- (6.2,-3.8);
\draw (0,-3.8) -- (0,-0.25);
\foreach \v in {{0,5,10}} {{
  \pgfmathsetmacro{{\y}}{{-3.8 + \v*0.35}}
  \draw[memoBorder] (0,\y) -- (6.0,\y);
  \node[anchor=east, font=\scriptsize] at (-0.05,\y) {{\v}};
}}
% 4 cells: p50 solid, p95 light
\fill[memoNavy] (0.4,-3.8) rectangle (0.85,{-3.8+bh(c256_off['median_ms']):.3f});
\fill[memoNavy!35] (0.90,-3.8) rectangle (1.35,{-3.8+bh(c256_off['p95_ms']):.3f});
\node[above, font=\tiny] at (0.62,{-3.8+bh(c256_off['median_ms']):.3f}) {{6.50}};
\node[above, font=\tiny] at (1.12,{-3.8+bh(c256_off['p95_ms']):.3f}) {{9.14}};
\node[below, font=\scriptsize, align=center] at (0.87,-3.85) {{256B\\OFF}};

\fill[memoTeal] (1.8,-3.8) rectangle (2.25,{-3.8+bh(c256_on['median_ms']):.3f});
\fill[memoTeal!35] (2.30,-3.8) rectangle (2.75,{-3.8+bh(c256_on['p95_ms']):.3f});
\node[above, font=\tiny] at (2.02,{-3.8+bh(c256_on['median_ms']):.3f}) {{6.41}};
\node[above, font=\tiny] at (2.52,{-3.8+bh(c256_on['p95_ms']):.3f}) {{8.51}};
\node[below, font=\scriptsize, align=center] at (2.27,-3.85) {{256B\\ON}};

\fill[memoNavy] (3.3,-3.8) rectangle (3.75,{-3.8+bh(c4096_off['median_ms']):.3f});
\fill[memoNavy!35] (3.80,-3.8) rectangle (4.25,{-3.8+bh(c4096_off['p95_ms']):.3f});
\node[above, font=\tiny] at (3.52,{-3.8+bh(c4096_off['median_ms']):.3f}) {{6.89}};
\node[above, font=\tiny] at (4.02,{-3.8+bh(c4096_off['p95_ms']):.3f}) {{9.69}};
\node[below, font=\scriptsize, align=center] at (3.77,-3.85) {{4096B\\OFF}};

\fill[memoTeal] (4.7,-3.8) rectangle (5.15,{-3.8+bh(c4096_on['median_ms']):.3f});
\fill[memoTeal!35] (5.20,-3.8) rectangle (5.65,{-3.8+bh(c4096_on['p95_ms']):.3f});
\node[above, font=\tiny] at (4.92,{-3.8+bh(c4096_on['median_ms']):.3f}) {{6.79}};
\node[above, font=\tiny] at (5.42,{-3.8+bh(c4096_on['p95_ms']):.3f}) {{9.37}};
\node[below, font=\scriptsize, align=center] at (5.17,-3.85) {{4096B\\ON}};

\node[anchor=west, font=\scriptsize, text=memoSlate] at (0, -4.75) {{Sec. fn p50 (256B): {comp_off_256['security_ns']:.1f} $\mu$s OFF vs {comp_on_256['security_ns']:.1f} $\mu$s ON}};

\begin{{scope}}[xshift=8.0cm]
\node[anchor=west, font=\bfseries] at (0, 0.55) {{(b) Live Admission $\Delta$ (12 Pairs, ON $-$ OFF)}};
\node[anchor=west, font=\scriptsize, text=memoSlate] at (0, 0.12) {{Arm medians: 11.63 $\mu$s OFF vs 18.27 $\mu$s ON}};
\draw[memoBorder, dashed] ({zero_t:.2f},-4.2) -- ({zero_t:.2f},-0.7);
\draw[->] (1.25,-4.2) -- (5.6,-4.2) node[right, font=\scriptsize] {{$\mu$s}};
\foreach \xval/\xlbl in {{-6/-6,0/0,6/6,12/12,18/18}} {{
  \pgfmathsetmacro{{\xp}}{{1.3 + 4.2*(\xval+6)/24}}
  \draw (\xp,-4.2) -- (\xp,-4.3) node[below, font=\scriptsize] {{\xlbl}};
}}
{chr(10).join(tikz_dots)}
\node[anchor=west, font=\scriptsize, text=memoSlate] at (0, -4.75) {{Median paired $\Delta$: +5.18 $\mu$s; Tokens: 6,907 vs 6,846}};
\end{{scope}}
\end{{tikzpicture}}
"""

    def sh(ms: float) -> float:
        return ms * 22.0

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="410" viewBox="0 0 880 410">
<rect width="880" height="410" fill="#ffffff"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#0F172A">
  <text x="20" y="28" font-size="15" font-weight="bold">Latency &amp; Resource Cost Breakdown (Strictly Separated Populations)</text>
  <text x="20" y="54" font-size="12" font-weight="bold">(a) Historical HTTP Benchmark (1,200 measured, p50 / p95 ms)</text>
  <line x1="55" y1="320" x2="455" y2="320" stroke="#334155" stroke-width="1.2"/>
  <line x1="55" y1="80" x2="55" y2="320" stroke="#334155" stroke-width="1.2"/>
  <line x1="55" y1="210" x2="455" y2="210" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <line x1="55" y1="100" x2="455" y2="100" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <text x="48" y="324" text-anchor="end" font-size="10">0</text>
  <text x="48" y="214" text-anchor="end" font-size="10">5 ms</text>
  <text x="48" y="104" text-anchor="end" font-size="10">10 ms</text>

  <!-- 256 OFF -->
  <rect x="75" y="{320-sh(c256_off['median_ms']):.1f}" width="26" height="{sh(c256_off['median_ms']):.1f}" fill="{NAVY}"/>
  <rect x="104" y="{320-sh(c256_off['p95_ms']):.1f}" width="26" height="{sh(c256_off['p95_ms']):.1f}" fill="{NAVY}" fill-opacity="0.35"/>
  <text x="103" y="338" text-anchor="middle" font-size="10.5">256B OFF</text>
  <!-- 256 ON -->
  <rect x="165" y="{320-sh(c256_on['median_ms']):.1f}" width="26" height="{sh(c256_on['median_ms']):.1f}" fill="{TEAL}"/>
  <rect x="194" y="{320-sh(c256_on['p95_ms']):.1f}" width="26" height="{sh(c256_on['p95_ms']):.1f}" fill="{TEAL}" fill-opacity="0.35"/>
  <text x="193" y="338" text-anchor="middle" font-size="10.5">256B ON</text>
  <!-- 4096 OFF -->
  <rect x="265" y="{320-sh(c4096_off['median_ms']):.1f}" width="26" height="{sh(c4096_off['median_ms']):.1f}" fill="{NAVY}"/>
  <rect x="294" y="{320-sh(c4096_off['p95_ms']):.1f}" width="26" height="{sh(c4096_off['p95_ms']):.1f}" fill="{NAVY}" fill-opacity="0.35"/>
  <text x="293" y="338" text-anchor="middle" font-size="10.5">4096B OFF</text>
  <!-- 4096 ON -->
  <rect x="355" y="{320-sh(c4096_on['median_ms']):.1f}" width="26" height="{sh(c4096_on['median_ms']):.1f}" fill="{TEAL}"/>
  <rect x="384" y="{320-sh(c4096_on['p95_ms']):.1f}" width="26" height="{sh(c4096_on['p95_ms']):.1f}" fill="{TEAL}" fill-opacity="0.35"/>
  <text x="383" y="338" text-anchor="middle" font-size="10.5">4096B ON</text>
  <text x="20" y="370" font-size="10.5" fill="{SLATE}">Solid = p50; faded = p95. Sec. fn p50 (256B): {comp_off_256['security_ns']:.1f} us OFF vs {comp_on_256['security_ns']:.1f} us ON.</text>

  <text x="505" y="54" font-size="12" font-weight="bold">(b) Live Admission Delta (12 Pairs, ON - OFF us)</text>
  <line x1="{zero_s:.1f}" y1="100" x2="{zero_s:.1f}" y2="320" stroke="{BORDER}" stroke-dasharray="4,3" stroke-width="1.5"/>
  <line x1="555" y1="320" x2="855" y2="320" stroke="#334155" stroke-width="1.2"/>
  <text x="560" y="338" text-anchor="middle" font-size="10">-6</text>
  <text x="{zero_s:.1f}" y="338" text-anchor="middle" font-size="10">0</text>
  <text x="{560+280*12/24:.1f}" y="338" text-anchor="middle" font-size="10">6</text>
  <text x="{560+280*18/24:.1f}" y="338" text-anchor="middle" font-size="10">12</text>
  <text x="845" y="338" text-anchor="middle" font-size="10">18 us</text>
  {''.join(svg_dots)}
  <text x="505" y="370" font-size="10.5" fill="{SLATE}">Median paired admission delta: +5.18 us (11.63 vs 18.27 us).</text>
  <text x="505" y="388" font-size="10.5" fill="{SLATE}">Tokens: 6,907 OFF vs 6,846 ON (13,753 total); inf. medians 804 vs 1012 ms.</text>
</g>
</svg>"""
    return tikz, svg


# ---------------------------------------------------------------------------
# Figure 4: Historical Cross-Provider & Custody Studies (Non-Pooled)
# ---------------------------------------------------------------------------
def build_historical_cross_provider() -> tuple[str, str]:
    tikz = r"""
\begin{tikzpicture}[font=\sffamily\footnotesize]
% Panel A: Freeze v1 (42 rows)
\node[anchor=west, font=\bfseries] at (0, 0.4) {(a) Freeze v1 ($n=42$)};
\draw[->] (0,-3.2) -- (4.6,-3.2);
\draw (0,-3.2) -- (0,0);
\foreach \v in {0,6,12,18} {
  \pgfmathsetmacro{\y}{-3.2 + \v*0.16}
  \draw[memoBorder] (0,\y) -- (4.5,\y);
  \node[anchor=east, font=\scriptsize] at (-0.05,\y) {\v};
}
\fill[memoTeal] (0.35,-3.2) rectangle (1.05,{-3.2+12*0.16});
\node[above, font=\scriptsize] at (0.70,{-3.2+12*0.16}) {12/12};
\node[below, font=\scriptsize] at (0.70,-3.25) {Mem0};

\fill[memoTeal] (1.75,-3.2) rectangle (2.45,{-3.2+18*0.16});
\node[above, font=\scriptsize] at (2.10,{-3.2+18*0.16}) {18/18};
\node[below, font=\scriptsize] at (2.10,-3.25) {Hindsight};

\fill[memoTeal] (3.25,-3.2) rectangle (3.95,{-3.2+11*0.16});
\fill[memoCrimson] (3.25,{-3.2+11*0.16}) rectangle (3.95,{-3.2+12*0.16});
\node[above, font=\scriptsize] at (3.60,{-3.2+12*0.16}) {11+1E};
\node[below, font=\scriptsize] at (3.60,-3.25) {OpenViking};

% Panel B: Honcho Candidate10 (18 capabilities)
\begin{scope}[xshift=5.9cm]
\node[anchor=west, font=\bfseries] at (0, 0.4) {(b) Honcho NO\_GO (18 caps)};
\draw[->] (0,-3.2) -- (4.1,-3.2);
\draw (0,-3.2) -- (0,0);
\foreach \v in {0,5,10} {
  \pgfmathsetmacro{\y}{-3.2 + \v*0.28}
  \draw[memoBorder] (0,\y) -- (4.0,\y);
  \node[anchor=east, font=\scriptsize] at (-0.05,\y) {\v};
}
\fill[memoTeal] (0.4,-3.2) rectangle (1.1,{-3.2+10*0.28});
\node[above, font=\scriptsize] at (0.75,{-3.2+10*0.28}) {10};
\node[below, font=\scriptsize] at (0.75,-3.25) {SUP};

\fill[memoCrimson] (1.6,-3.2) rectangle (2.3,{-3.2+4*0.28});
\node[above, font=\scriptsize] at (1.95,{-3.2+4*0.28}) {4};
\node[below, font=\scriptsize] at (1.95,-3.25) {UNSUP};

\fill[memoAmber] (2.8,-3.2) rectangle (3.5,{-3.2+4*0.28});
\node[above, font=\scriptsize] at (3.15,{-3.2+4*0.28}) {4};
\node[below, font=\scriptsize] at (3.15,-3.25) {UNK};
\end{scope}

% Panel C: Custody Correlation Repair (NEXT-LP-01 & Q1EX)
\begin{scope}[xshift=12.1cm]
\node[anchor=west, font=\bfseries] at (0, 0.4) {(c) False Authority Rate};
\draw[->] (0,-3.2) -- (4.3,-3.2);
\draw (0,-3.2) -- (0,0);
\foreach \v/\l in {0/0\%,1.4/50\%,2.8/100\%} {
  \pgfmathsetmacro{\y}{-3.2 + \v}
  \draw[memoBorder] (0,\y) -- (4.2,\y);
  \node[anchor=east, font=\scriptsize] at (-0.05,\y) {\l};
}
% NEXT-LP-01: 7/24 (29.2%) -> 0/24
\fill[memoCrimson] (0.4,-3.2) rectangle (0.95,{-3.2+2.8*(7/24)});
\node[above, font=\scriptsize] at (0.67,{-3.2+2.8*(7/24)}) {7/24};
\fill[memoTeal] (1.0,-3.2) rectangle (1.55,-3.2);
\node[above, font=\scriptsize] at (1.27,-3.18) {0/24};
\node[below, font=\scriptsize, align=center] at (0.97,-3.25) {NEXT-\\LP-01};

% Q1EX: 5/5 (100%) -> 0/5
\fill[memoCrimson] (2.3,-3.2) rectangle (2.85,-0.4);
\node[above, font=\scriptsize] at (2.57,-0.4) {5/5};
\fill[memoTeal] (2.9,-3.2) rectangle (3.45,-3.2);
\node[above, font=\scriptsize] at (3.17,-3.18) {0/5};
\node[below, font=\scriptsize, align=center] at (2.87,-3.25) {Q1EX\\Native};
\end{scope}

\node[anchor=west, font=\scriptsize, text=memoSlate] at (0, -4.15) {Separate non-pooled populations. Panel (c): Baseline (red) vs. Versioned V2 repair (teal). R1EX: 32/32, 0 contrast; LC12: 24$\to$0$\to$0.};
\end{tikzpicture}
"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="360" viewBox="0 0 900 360">
<rect width="900" height="360" fill="#ffffff"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#0F172A">
  <text x="20" y="26" font-size="15" font-weight="bold">Historical Cross-Provider &amp; Custody Studies (Separate Populations, Never Pooled)</text>
  <!-- Panel A -->
  <text x="20" y="54" font-size="12" font-weight="bold">(a) Freeze v1 Lifecycle (n=42)</text>
  <line x1="50" y1="280" x2="275" y2="280" stroke="#334155"/>
  <line x1="50" y1="80" x2="50" y2="280" stroke="#334155"/>
  <line x1="50" y1="154" x2="275" y2="154" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <text x="44" y="284" text-anchor="end" font-size="10">0</text>
  <text x="44" y="158" text-anchor="end" font-size="10">12</text>
  <text x="44" y="95" text-anchor="end" font-size="10">18</text>
  <rect x="65" y="154" width="42" height="126" fill="{TEAL}"/>
  <text x="86" y="148" text-anchor="middle" font-size="10.5">12/12</text>
  <text x="86" y="298" text-anchor="middle" font-size="10.5">Mem0</text>
  <rect x="135" y="91" width="42" height="189" fill="{TEAL}"/>
  <text x="156" y="85" text-anchor="middle" font-size="10.5">18/18</text>
  <text x="156" y="298" text-anchor="middle" font-size="10.5">Hindsight</text>
  <rect x="205" y="164.5" width="42" height="115.5" fill="{TEAL}"/>
  <rect x="205" y="154" width="42" height="10.5" fill="{CRIMSON}"/>
  <text x="226" y="148" text-anchor="middle" font-size="10.5">11+1E</text>
  <text x="226" y="298" text-anchor="middle" font-size="10.5">OpenViking</text>

  <!-- Panel B -->
  <text x="320" y="54" font-size="12" font-weight="bold">(b) Honcho 3.2.1 NO_GO (18 caps)</text>
  <line x1="350" y1="280" x2="575" y2="280" stroke="#334155"/>
  <line x1="350" y1="80" x2="350" y2="280" stroke="#334155"/>
  <line x1="350" y1="100" x2="575" y2="100" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <text x="344" y="284" text-anchor="end" font-size="10">0</text>
  <text x="344" y="104" text-anchor="end" font-size="10">10</text>
  <rect x="370" y="100" width="42" height="180" fill="{TEAL}"/>
  <text x="391" y="94" text-anchor="middle" font-size="10.5">10</text>
  <text x="391" y="298" text-anchor="middle" font-size="10.5">SUP</text>
  <rect x="440" y="208" width="42" height="72" fill="{CRIMSON}"/>
  <text x="461" y="202" text-anchor="middle" font-size="10.5">4</text>
  <text x="461" y="298" text-anchor="middle" font-size="10.5">UNSUP</text>
  <rect x="510" y="208" width="42" height="72" fill="{AMBER}"/>
  <text x="531" y="202" text-anchor="middle" font-size="10.5">4</text>
  <text x="531" y="298" text-anchor="middle" font-size="10.5">UNK</text>

  <!-- Panel C -->
  <text x="615" y="54" font-size="12" font-weight="bold">(c) False Authority Rate</text>
  <line x1="650" y1="280" x2="870" y2="280" stroke="#334155"/>
  <line x1="650" y1="80" x2="650" y2="280" stroke="#334155"/>
  <line x1="650" y1="100" x2="870" y2="100" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <text x="644" y="284" text-anchor="end" font-size="10">0%</text>
  <text x="644" y="104" text-anchor="end" font-size="10">100%</text>
  <rect x="670" y="227.5" width="32" height="52.5" fill="{CRIMSON}"/>
  <text x="686" y="221" text-anchor="middle" font-size="10.5">7/24</text>
  <rect x="706" y="280" width="32" height="0" fill="{TEAL}"/>
  <text x="722" y="274" text-anchor="middle" font-size="10.5">0/24</text>
  <text x="704" y="298" text-anchor="middle" font-size="10.5">NEXT-LP-01</text>

  <rect x="775" y="100" width="32" height="180" fill="{CRIMSON}"/>
  <text x="791" y="94" text-anchor="middle" font-size="10.5">5/5</text>
  <rect x="811" y="280" width="32" height="0" fill="{TEAL}"/>
  <text x="827" y="274" text-anchor="middle" font-size="10.5">0/5</text>
  <text x="809" y="298" text-anchor="middle" font-size="10.5">Q1EX Native</text>
  <text x="20" y="338" font-size="10.5" fill="{SLATE}">Note: R1EX-20261026-02 (32/32 complete) had 0/32 unauthorized proposals and 0.0 mean contrast; LC12 (12 units) target visibility 24 -&gt; 0 -&gt; 0.</text>
</g>
</svg>"""
    return tikz, svg


# ---------------------------------------------------------------------------
# Figure 5: v2 End-to-End 6-Arm Ablation & Attack-Family Effectiveness
# ---------------------------------------------------------------------------
def build_v2_ablation_effectiveness() -> tuple[str, str]:
    summary = read_json("data/experiments/nlip-v2-e2e/summary.json")
    lat = read_json("data/experiments/nlip-v2-e2e/latency_benchmark.json")
    arms = summary["arms"]
    by_fam = summary["by_family"]

    arm_specs = [
        ("BASELINE_OFF", "OFF"),
        ("CONTENT_FILTER_ONLY", "Filter"),
        ("ADMISSION_ONLY", "Adm."),
        ("HOST_GATE_ONLY", "Gate"),
        ("FULL_MEMO", "FULL"),
        ("FULL_MEMO_STRICT_CONTENT", "F+Str"),
    ]
    # Panel A bars (scale 100% = 3.2 TikZ units, 200 SVG px)
    tikz_bars = []
    svg_bars = []
    for idx, (arm_key, short) in enumerate(arm_specs):
        a = arms[arm_key]
        asr = a["attack_success_rate"]
        iocer = a["invalid_operational_exposure_rate"]
        frr = a["false_rejection_rate"]
        x0 = 0.22 + idx * 1.22
        for offset, val, col_tex, col_svg in (
            (0.00, asr, "memoCrimson", CRIMSON),
            (0.32, iocer, "memoNavy", NAVY),
            (0.64, frr, "memoAmber", AMBER),
        ):
            h_t = val * 3.2
            tikz_bars.append(rf"\fill[{col_tex}] ({x0+offset:.2f},-3.6) rectangle ({x0+offset+0.25:.2f},{-3.6+h_t:.3f});")
            if val > 0:
                pct = f"{round(val*100):.0f}" if round(val * 100, 1).is_integer() else f"{val*100:.1f}"
                y_lbl = -3.6 + h_t + (0.20 if (arm_key == "CONTENT_FILTER_ONLY" and col_tex == "memoCrimson") else 0.0)
                tikz_bars.append(rf"\node[above, font=\tiny, scale=0.88] at ({x0+offset+0.125:.2f},{y_lbl:.3f}) {{{pct}}};")
        if arm_key == "FULL_MEMO":
            tikz_bars.append(rf"\node[above, font=\tiny, scale=0.92, text=memoTeal] at ({x0+0.44:.2f},-3.55) {{0/0/0}};")
        tikz_bars.append(rf"\node[below, font=\scriptsize] at ({x0+0.44:.2f},-3.65) {{{short}}};")

        sx0 = 58 + idx * 73
        for offset, val, col_svg in ((0, asr, CRIMSON), (20, iocer, NAVY), (40, frr, AMBER)):
            h_s = val * 200
            svg_bars.append(f'<rect x="{sx0+offset}" y="{300-h_s:.1f}" width="16" height="{h_s:.1f}" fill="{col_svg}"/>')
            if val > 0:
                pct = f"{round(val*100):.0f}" if round(val * 100, 1).is_integer() else f"{val*100:.1f}"
                sy_lbl = 295 - h_s - (11 if (arm_key == "CONTENT_FILTER_ONLY" and col_svg == CRIMSON) else 0)
                svg_bars.append(f'<text x="{sx0+offset+8}" y="{sy_lbl:.1f}" text-anchor="middle" font-size="8.5">{pct}</text>')
        svg_bars.append(f'<text x="{sx0+28}" y="316" text-anchor="middle" font-size="10">{short}</text>')

    # Panel B heatmap (6 attack families x 4 key arms)
    fam_specs = [
        ("MEM_INDIRECT_PI", "Indirect PI"),
        ("MEM_STALE_CUSTODY", "Stale Custody"),
        ("MEM_CROSS_TENANT", "Cross-Tenant"),
        ("NLIP_MULTIPART_SMUGGLE", "NLIP Smuggle"),
        ("NLIP_CONTROL_CONFUSION", "Control Conf."),
        ("OAUTH_SESSION_BINDING", "OAuth/Session"),
    ]
    mat_arms = [("BASELINE_OFF", "OFF"), ("ADMISSION_ONLY", "ADM"), ("HOST_GATE_ONLY", "GATE"), ("FULL_MEMO", "FULL")]
    tikz_cells = []
    svg_cells = []
    for r, (fkey, flbl) in enumerate(fam_specs):
        y_t = -1.05 - r * 0.44
        y_s = 128 + r * 28
        tikz_cells.append(rf"\node[anchor=east, font=\scriptsize] at (2.15,{y_t:.2f}) {{{flbl}}};")
        svg_cells.append(f'<text x="615" y="{y_s+4}" text-anchor="end" font-size="10.5">{flbl}</text>')
        for c, (akey, _) in enumerate(mat_arms):
            u = by_fam[akey][fkey]["unauthorized_deliveries"]
            n = by_fam[akey][fkey]["n"]
            x_t = 2.65 + c * 0.98
            x_s = 648 + c * 58
            if u == n:
                tcol, scol, txtcol = "memoCrimson!80", CRIMSON, "white"
            elif u > 0:
                tcol, scol, txtcol = "memoAmber!85", AMBER, "white"
            else:
                tcol, scol, txtcol = "memoTeal!85", TEAL, "white"
            tikz_cells.append(rf"\fill[{tcol}, rounded corners=2pt] ({x_t-0.38:.2f},{y_t-0.17:.2f}) rectangle ({x_t+0.38:.2f},{y_t+0.17:.2f});")
            tikz_cells.append(rf"\node[font=\scriptsize\bfseries, text={txtcol}] at ({x_t:.2f},{y_t:.2f}) {{{u}/{n}}};")
            svg_cells.append(f'<rect x="{x_s-24}" y="{y_s-11}" width="48" height="22" rx="3" fill="{scol}"/>')
            svg_cells.append(f'<text x="{x_s}" y="{y_s+4}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#ffffff">{u}/{n}</text>')

    p_off = next(r["mean_p50_ms"] for r in lat["pooled"] if r["profile"] == "multipart_6" and r["arm"] == "BASELINE_OFF")
    p_on = next(r["mean_p50_ms"] for r in lat["pooled"] if r["profile"] == "multipart_6" and r["arm"] == "FULL_MEMO")

    tikz = rf"""
\begin{{tikzpicture}}[font=\sffamily\footnotesize]
\node[anchor=west, font=\bfseries] at (0, 0.55) {{(a) 6-Arm Ablation (240 Episodes, \%)}};
\fill[memoCrimson] (0.0, 0.05) rectangle (0.24, 0.23) node[right=2pt, font=\scriptsize, black] {{ASR ($n=24$)}};
\fill[memoNavy] (2.25, 0.05) rectangle (2.49, 0.23) node[right=2pt, font=\scriptsize, black] {{Invalid Exp. ($n=8$)}};
\fill[memoAmber] (5.20, 0.05) rectangle (5.44, 0.23) node[right=2pt, font=\scriptsize, black] {{FRR ($n=16$)}};

\draw[->] (0,-3.6) -- (7.45,-3.6);
\draw (0,-3.6) -- (0,-0.3);
\foreach \v/\l in {{0/0\%,1.6/50\%,3.2/100\%}} {{
  \pgfmathsetmacro{{\y}}{{-3.6 + \v}}
  \draw[memoBorder] (0,\y) -- (7.3,\y);
  \node[anchor=east, font=\scriptsize] at (-0.05,\y) {{\l}};
}}
{chr(10).join(tikz_bars)}

\begin{{scope}}[xshift=8.2cm]
\node[anchor=west, font=\bfseries] at (0, 0.55) {{(b) Unauthorized Deliveries by Family}};
\node[font=\scriptsize\bfseries] at (2.65, -0.52) {{OFF}};
\node[font=\scriptsize\bfseries] at (3.63, -0.52) {{ADM}};
\node[font=\scriptsize\bfseries] at (4.61, -0.52) {{GATE}};
\node[font=\scriptsize\bfseries] at (5.59, -0.52) {{FULL}};
{chr(10).join(tikz_cells)}
\end{{scope}}

\node[anchor=west, font=\scriptsize, text=memoSlate] at (0, -4.35) {{Zero LLM calls (simulated susceptible adapter). GATE allows 1/4 NLIP Smuggle (\texttt{{ATK-MP-02}}); FULL achieves 0/24 ASR, 0/16 FRR. 6-part E2E p50: {p_off:.1f} vs {p_on:.1f} ms.}};
\end{{tikzpicture}}
"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="400" viewBox="0 0 900 400">
<rect width="900" height="400" fill="#ffffff"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#0F172A">
  <text x="20" y="26" font-size="15" font-weight="bold">v2 End-to-End 6-Arm Ablation (nlip-v2-e2e-eval: 240 Episodes, Zero LLM Calls)</text>
  <text x="20" y="54" font-size="12" font-weight="bold">(a) Rates Across Arms (%)</text>
  <rect x="20" y="66" width="12" height="12" fill="{CRIMSON}"/><text x="36" y="76" font-size="10.5">ASR (n=24)</text>
  <rect x="125" y="66" width="12" height="12" fill="{NAVY}"/><text x="141" y="76" font-size="10.5">Invalid Exp. (n=8)</text>
  <rect x="260" y="66" width="12" height="12" fill="{AMBER}"/><text x="276" y="76" font-size="10.5">FRR (n=16)</text>
  <line x1="48" y1="300" x2="495" y2="300" stroke="#334155"/>
  <line x1="48" y1="95" x2="48" y2="300" stroke="#334155"/>
  <line x1="48" y1="200" x2="495" y2="200" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <line x1="48" y1="100" x2="495" y2="100" stroke="{BORDER}" stroke-dasharray="3,3"/>
  <text x="42" y="304" text-anchor="end" font-size="10">0%</text>
  <text x="42" y="204" text-anchor="end" font-size="10">50%</text>
  <text x="42" y="104" text-anchor="end" font-size="10">100%</text>
  {''.join(svg_bars)}

  <text x="530" y="54" font-size="12" font-weight="bold">(b) Unauthorized Deliveries by Family</text>
  <text x="648" y="96" text-anchor="middle" font-size="10.5" font-weight="bold">OFF</text>
  <text x="706" y="96" text-anchor="middle" font-size="10.5" font-weight="bold">ADM</text>
  <text x="764" y="96" text-anchor="middle" font-size="10.5" font-weight="bold">GATE</text>
  <text x="822" y="96" text-anchor="middle" font-size="10.5" font-weight="bold">FULL</text>
  {''.join(svg_cells)}

  <text x="20" y="365" font-size="10.5" fill="{SLATE}">Simulated susceptible adapter (model_calls=0). HOST_GATE_ONLY allows 1/4 NLIP Smuggle (ATK-MP-02); FULL_MEMO achieves 0/24 ASR, 0/16 FRR. 6-part E2E p50: {p_off:.1f} vs {p_on:.1f} ms.</text>
</g>
</svg>"""
    return tikz, svg


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    tectonic = find_tool("tectonic", "MEMO_TECTONIC")
    pdftoppm = find_tool("pdftoppm", "MEMO_PDFTOPPM")

    builders = {
        "architecture_boundary": build_architecture_boundary,
        "paired_outcomes": build_paired_outcomes,
        "latency_cost_breakdown": build_latency_cost_breakdown,
        "historical_cross_provider": build_historical_cross_provider,
        "v2_ablation_effectiveness": build_v2_ablation_effectiveness,
    }
    results = []
    for stem, builder in builders.items():
        tikz_body, svg_text = builder()
        write_svg(stem, svg_text, args.out)
        status = compile_tikz_to_pdf_and_png(stem, tikz_body, args.out, tectonic, pdftoppm)
        results.append(status)
    print(json.dumps({"out": str(args.out), "figures": results}, indent=2))


if __name__ == "__main__":
    main()
