"""Graphviz helpers for the print versions of the report diagrams.

The first diagrams were drawn with Pillow on 1,200-1,800 px canvases with 8-11 px text, which
printed at about 3 pt once Word scaled them to the page. These are laid out by Graphviz at their
real printed size instead: font sizes below are points on paper, and every diagram is checked to
fit the text width (7.1 in) so Word never has to shrink it.
"""
import os
import re
import shutil
import subprocess

DOT = shutil.which("dot") or r"C:\Program Files\Graphviz\bin\dot.exe"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "diagrams", "print")
FONT = "Times New Roman,"
MAX_W_IN = 7.1   # text width of the report page
MAX_H_IN = 9.2   # leaves room for the caption

# Fills that stay distinguishable in greyscale print.
BLUE, BLUE_S = "#DEE8F8", "#3460B0"
GREEN, GREEN_S = "#DFF0E2", "#2E7A40"
AMBER, AMBER_S = "#FCEED6", "#A86C14"
RED, RED_S = "#FAE2E2", "#A83434"
GREY, GREY_S = "#EEF0F4", "#78808E"
VIOLET, VIOLET_S = "#E9E4F8", "#624EB0"
TEAL, TEAL_S = "#DBF0F0", "#1E767A"
WHITE = "#FFFFFF"
INK = "#1C202A"

HEAD = f'''
  graph [fontname="{FONT}", fontsize=13, pad="0.15", nodesep=0.35, ranksep=0.45, bgcolor="white",
         newrank=true, splines=spline];
  node  [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="{BLUE}",
         color="{BLUE_S}", penwidth=1.2, margin="0.12,0.06", fontcolor="{INK}"];
  edge  [fontname="{FONT}", fontsize=10.5, color="#485060", arrowsize=0.7, penwidth=1.1, fontcolor="#30343C"];
'''


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def lbl(title, sub=None, num=None, size=12, sub_size=10.5):
    """HTML label: optional number, bold title, smaller subtitle lines."""
    # Labels written inside DOT f-strings carry a literal backslash-n; treat it as a line break.
    title = title.replace("\\n", "\n")
    sub = sub.replace("\\n", "\n") if sub else sub
    rows = []
    if num:
        rows.append(f'<FONT POINT-SIZE="{sub_size}">{esc(num)}</FONT>')
    rows.append(f'<B>{esc(title)}</B>'.replace("\n", "<BR/>"))
    if sub:
        for ln in sub.split("\n"):
            rows.append(f'<FONT POINT-SIZE="{sub_size}">{esc(ln)}</FONT>')
    return "<" + "<BR/>".join(rows) + ">"


def render(name, body, engine="dot", max_w=MAX_W_IN, max_h=MAX_H_IN):
    """Renders `digraph { HEAD + body }` to docs/diagrams/print/<name>.png at 300 dpi and
    returns (width_in, height_in, scale). scale < 1 means Graphviz had to shrink it to fit."""
    os.makedirs(OUT, exist_ok=True)
    src = "digraph G {\n" + HEAD + body + "\n}\n"
    dot_path = os.path.join(OUT, name + ".dot")
    with open(dot_path, "w", encoding="utf-8") as f:
        f.write(src)
    # Natural size first, so we know whether anything had to shrink.
    svg = subprocess.run([DOT, "-K" + engine, "-Tsvg"], input=src.encode("utf-8"),
                         capture_output=True, check=True).stdout.decode("utf-8")
    m = re.search(r'<svg width="([\d.]+)pt" height="([\d.]+)pt"', svg)
    w_in, h_in = float(m.group(1)) / 72, float(m.group(2)) / 72
    scale = min(1.0, max_w / w_in, max_h / h_in)
    sized = src.replace("digraph G {", f'digraph G {{\n  graph [size="{max_w},{max_h}", dpi=300];', 1)
    subprocess.run([DOT, "-K" + engine, "-Tpng", "-o", os.path.join(OUT, name + ".png")],
                   input=sized.encode("utf-8"), check=True)
    print(f"{name:28s} {w_in:5.2f} x {h_in:5.2f} in  scale {scale:.2f}  smallest text {10.5 * scale:.1f} pt")
    return w_in * scale, h_in * scale, scale
