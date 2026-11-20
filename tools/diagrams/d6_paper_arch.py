"""Figure 1 of the CONFLUENCE-2026 review paper: the replacement architecture.

Drawn from New/docs (BOARD_PIPELINE, PROXY_CONTRACT, TEST_RESULTS) and the
New/app source, not from the earlier prototype's layered diagram. Sized for a
6.3 in column so the smallest label still prints at about 6.5 pt.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from dsl import Canvas, P, SS  # noqa: E402

from PIL import Image  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "outputs", "paper-figures")

T, B = 13.0, 11.0  # node title and body sizes
LBL = 10.6         # band label size


def node(c, x, y, w, h, title, body, fill, stroke):
    return c.node(x, y, w, h, title, body, fill=fill, stroke=stroke,
                  title_size=T, body_size=B, radius=4)


def band(c, x, y, w, h, label, stroke):
    c.rect(x, y, w, h, fill=(250, 251, 253), stroke=stroke, width=1.1, radius=6)
    c.text(x + 9, y + 7, label, size=LBL, bold=True, color=stroke)


def build():
    W, H = 760, 612
    c = Canvas(W, H)
    ink = P.line

    # ------------------------------------------------------------ device
    band(c, 6, 6, 532, 600, "ANDROID DEVICE  —  capture, local filtering, storage",
         (60, 66, 80))

    node(c, 20, 30, 504, 44, "Presentation — Jetpack Compose",
         ["Library · Capture · Review · Settings"], P.violet, P.violet_s)

    # capture coordinator with two independent worker lanes
    band(c, 20, 88, 504, 232, "CAPTURE COORDINATOR  —  independent workers", P.blue_s)
    c.text(32, 110, "Audio worker", size=B, color=P.muted)
    a1 = node(c, 32, 126, 146, 58, "AudioRecord", ["16 kHz mono PCM"], P.blue, P.blue_s)
    a2 = node(c, 194, 126, 146, 58, "20 s chunks", ["overlap at boundaries"], P.blue, P.blue_s)
    a3 = node(c, 356, 126, 156, 58, "Private WAV", ["retained before upload"], P.blue, P.blue_s)
    c.arrow([(a1[0] + a1[2], 155), (a2[0], 155)], color=ink)
    c.arrow([(a2[0] + a2[2], 155), (a3[0], 155)], color=ink)

    c.text(32, 198, "Frame worker", size=B, color=P.muted)
    fw, fy, fh, gap = 110, 214, 92, 14
    f1 = node(c, 32, fy, fw, fh, "CameraX", ["JPEG frame at set interval"], P.blue, P.blue_s)
    f2 = node(c, 32 + (fw + gap), fy, fw, fh, "Visual gate",
              ["64×64 luma, edges, dHash"], P.blue, P.blue_s)
    f3 = node(c, 32 + 2 * (fw + gap), fy, fw, fh, "On-device OCR",
              ["ML Kit, text normalised"], P.blue, P.blue_s)
    f4 = node(c, 32 + 3 * (fw + gap), fy, fw + 4, fh, "Segment machine",
              ["classifies each frame"], P.blue, P.blue_s)
    for left, right in ((f1, f2), (f2, f3), (f3, f4)):
        c.arrow([(left[0] + left[2], fy + fh / 2), (right[0], fy + fh / 2)], color=ink)

    # evidence store
    c.arrow([(272, 320), (272, 340)], color=ink)
    c.tag(372, 330, "persisted before interpretation", size=B - 1)
    band(c, 20, 342, 504, 104, "EVIDENCE STORE  —  Room + private files; raw evidence never rewritten",
         P.teal_s)
    chips = ["Raw transcripts", "Board frames", "Board segments", "Checkpoints",
             "Audio recovery", "Revisions"]
    cw, cg = 74, 8
    for i, t in enumerate(chips):
        c.node(32 + i * (cw + cg), 370, cw, 62, t, [], fill=P.teal, stroke=P.teal_s,
               title_size=12, body_size=B, radius=4)

    # note layer: U-shaped flow so no arrow crosses a box
    c.arrow([(272, 446), (272, 466)], color=ink)
    c.tag(352, 456, "evidence graph", size=B - 1)
    band(c, 20, 468, 504, 130, "NOTE LAYER  —  revision-guarded Markdown", P.green_s)
    n1 = node(c, 32, 492, 146, 46, "Live sections", ["provisional, unrefined"], P.green, P.green_s)
    n2 = node(c, 194, 492, 146, 46, "Stop and drain", ["final chunk and segment"], P.green, P.green_s)
    n3 = node(c, 356, 492, 156, 46, "Final refinement", ["one request per session"], P.green, P.green_s)
    g = node(c, 356, 546, 156, 44, "Revision / hash guard", ["stale writes rejected"], P.green, P.green_s)
    r = node(c, 194, 546, 146, 44, "Reviewed note", ["reader, edits, flags"], P.green, P.green_s)
    e = node(c, 32, 546, 146, 44, "Markdown export", ["ZIP with assets"], P.green, P.green_s)
    c.arrow([(n1[0] + n1[2], 515), (n2[0], 515)], color=ink)
    c.arrow([(n2[0] + n2[2], 515), (n3[0], 515)], color=ink)
    c.arrow([(434, 538), (434, 546)], color=ink)
    c.arrow([(g[0], 568), (r[0] + r[2], 568)], color=ink, back=True)
    c.arrow([(r[0], 568), (e[0] + e[2], 568)], color=ink)

    # ------------------------------------------------------------ proxy
    prov = node(c, 552, 6, 202, 62, "Model provider",
                ["transcription, vision, note composition"], P.grey, P.grey_s)
    c.arrow([(653, 104), (653, prov[1] + prov[3])], color=ink, back=True)
    c.tag(653, 86, "key held only by proxy", size=B - 1)

    band(c, 552, 104, 202, 502, "HOSTED PROXY  —  HTTPS", P.amber_s)
    rx, rw = 562, 182
    t1 = node(c, rx, 128, rw, 54, "/v1/audio/transcribe", ["diarised transcript"], P.amber, P.amber_s)
    t2 = node(c, rx, 228, rw, 64, "/v1/board/extract",
              ["finalised segments only", "text, equations, crop regions"], P.amber, P.amber_s)
    node(c, rx, 324, rw, 124, "Server-side controls",
         ["bearer-token authentication", "rate and budget limits", "strict request schemas",
          "typed error classes", "no media or notes stored"], P.white, P.amber_s)
    t3 = node(c, rx, 488, rw, 54, "/v1/notes/finalize", ["rewritten note + provenance"],
              P.amber, P.amber_s)
    node(c, rx, 550, rw, 44, "GET /health", ["mode, models, budget"], P.white, P.amber_s)

    c.arrow([(a3[0] + a3[2], 155), (t1[0], 155)], color=ink, back=True)
    c.arrow([(f4[0] + f4[2], 260), (t2[0], 260)], color=ink, back=True)
    c.arrow([(n3[0] + n3[2], 515), (t3[0], 515)], color=ink, back=True)

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "figure1_architecture.png")
    # Keep the full supersampled raster: the figure is printed at ~360 dpi.
    c.img.save(path, "PNG", dpi=(360, 360))
    print(path, c.img.size)


if __name__ == "__main__":
    build()
