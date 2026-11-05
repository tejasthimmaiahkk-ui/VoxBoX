"""Chen-notation ER diagram and the Level-2 DFD of the audio capture process.

The department asked for the ER diagram in classic Chen notation (entities as rectangles,
attributes as ellipses with keys underlined, relationships as diamonds, double lines for total
participation, an arrow on the "one" side) and for a Level-2 DFD of a core module. Colours follow
the presentation: board green for entities, teal for attributes, amber for relationships.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from dsl import Canvas, P

OUT = "D:/CollegeProject/docs/diagrams"

INK = (27, 43, 40)
MUTED = (91, 110, 105)
ENT_F, ENT_S = (220, 235, 230), (18, 53, 47)
ATT_F, ATT_S = (255, 255, 255), (47, 143, 126)
REL_F, REL_S = (251, 239, 217), (179, 111, 18)
LINE = (60, 74, 70)


def _clip_rect(cx, cy, w, h, tx, ty):
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = min((w / 2) / abs(dx) if dx else math.inf, (h / 2) / abs(dy) if dy else math.inf)
    return cx + dx * t, cy + dy * t


def _clip_diamond(cx, cy, w, h, tx, ty):
    dx, dy = tx - cx, ty - cy
    t = 1 / (abs(dx) / (w / 2) + abs(dy) / (h / 2))
    return cx + dx * t, cy + dy * t


def er_chen():
    c = Canvas(1820, 1080)
    c.text(40, 26, "Entity-Relationship diagram — VoxBox database (Chen notation)", size=16, bold=True, color=INK)
    c.text(40, 52, "Rectangles are entities, ellipses attributes (key underlined), diamonds relationships. "
                   "A double line marks total participation; the arrow points to the \"one\" side.",
           size=9.8, color=MUTED, max_w=1300)

    EW, EH = 196, 60
    DW, DH = 150, 84
    ent = {
        "Folder": (220, 300), "Note": (700, 300), "NoteBlock": (1220, 300),
        "Syllabus": (220, 770), "CaptureSession": (700, 770),
        "TranscriptSegment": (1220, 600), "VisualEvidence": (1220, 910), "NoteAsset": (1640, 910),
    }
    # (name, x, y, one-side entity, many-side entity, many side is total)
    rels = [
        ("contains", 460, 300, "Folder", "Note", False),
        ("has", 960, 300, "Note", "NoteBlock", True),
        ("records", 700, 535, "Note", "CaptureSession", True),
        ("guides", 460, 770, "Syllabus", "CaptureSession", False),
        ("produces", 960, 680, "CaptureSession", "TranscriptSegment", True),
        ("captures", 960, 850, "CaptureSession", "VisualEvidence", True),
        ("yields", 1430, 910, "VisualEvidence", "NoteAsset", True),
    ]
    # (entity, label, is_key, x, y)
    attrs = [
        ("Folder", "folder_id", True, 125, 185), ("Folder", "name", False, 300, 185), ("Folder", "parent_id", False, 220, 420),
        ("Note", "note_id", True, 585, 180), ("Note", "title", False, 700, 128), ("Note", "updated_at", False, 818, 180),
        ("NoteBlock", "block_id", True, 1100, 180), ("NoteBlock", "type", False, 1220, 128),
        ("NoteBlock", "content", False, 1340, 180), ("NoteBlock", "position", False, 1360, 410),
        ("Syllabus", "syllabus_id", True, 125, 885), ("Syllabus", "title", False, 310, 885),
        ("CaptureSession", "session_id", True, 560, 905), ("CaptureSession", "mode", False, 700, 960),
        ("CaptureSession", "status", False, 840, 905),
        ("TranscriptSegment", "segment_id", True, 1080, 510), ("TranscriptSegment", "text", False, 1360, 510),
        ("TranscriptSegment", "speaker_id", False, 1430, 600), ("TranscriptSegment", "start_ms", False, 1365, 690),
        ("VisualEvidence", "evidence_id", True, 1090, 1020), ("VisualEvidence", "fingerprint", False, 1250, 1030),
        ("VisualEvidence", "state", False, 1405, 1020),
        ("NoteAsset", "asset_id", True, 1560, 790), ("NoteAsset", "caption", False, 1735, 800),
        ("NoteAsset", "path", False, 1700, 1020),
    ]

    # Lines first, so shapes drawn afterwards sit cleanly on top of them.
    for e, label, key, ax, ay in attrs:
        ex, ey = ent[e]
        c.line([(ex, ey), (ax, ay)], color=LINE, width=1.2)

    def link(rx, ry, ename, double, arrow):
        ex, ey = ent[ename]
        p1 = _clip_diamond(rx, ry, DW, DH, ex, ey)
        p2 = _clip_rect(ex, ey, EW, EH, rx, ry)
        if double:
            ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
            ox, oy = -math.sin(ang) * 3.2, math.cos(ang) * 3.2
            c.line([(p1[0] + ox, p1[1] + oy), (p2[0] + ox, p2[1] + oy)], color=LINE, width=1.3)
            c.line([(p1[0] - ox, p1[1] - oy), (p2[0] - ox, p2[1] - oy)], color=LINE, width=1.3)
        else:
            c.line([p1, p2], color=LINE, width=1.4)
        if arrow:
            c.head(p2[0], p2[1], math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0])), size=12, color=LINE)

    for name, rx, ry, one, many, total in rels:
        link(rx, ry, one, False, True)
        link(rx, ry, many, total, False)

    for e, label, key, ax, ay in attrs:
        w = c.measure(label, 11) + 40
        c.ellipse(ax - w / 2, ay - 22, w, 44, fill=ATT_F, stroke=ATT_S, width=1.6)
        c.text(ax, ay, label, size=11, color=INK, anchor="cm")
        if key:
            tw = c.measure(label, 11)
            c.line([(ax - tw / 2, ay + 9), (ax + tw / 2, ay + 9)], color=INK, width=1.1)

    for name, (ex, ey) in ent.items():
        c.rect(ex - EW / 2, ey - EH / 2, EW, EH, fill=ENT_F, stroke=ENT_S, width=2)
        c.text(ex, ey, name, size=12.5, bold=True, color=ENT_S, anchor="cm")

    for name, rx, ry, *_ in rels:
        c.poly([(rx, ry - DH / 2), (rx + DW / 2, ry), (rx, ry + DH / 2), (rx - DW / 2, ry)], fill=REL_F, stroke=REL_S, width=1.8)
        c.text(rx, ry, name, size=11.5, bold=True, color=REL_S, anchor="cm")

    # Legend
    lx, ly = 1500, 110
    c.rect(lx, ly, 290, 250, fill=(250, 252, 251), stroke=(206, 222, 217), width=1.1, radius=8)
    c.text(lx + 16, ly + 12, "Legend", size=11, bold=True, color=INK)
    c.rect(lx + 18, ly + 44, 52, 24, fill=ENT_F, stroke=ENT_S, width=1.6)
    c.text(lx + 86, ly + 56, "Entity", size=10, color=INK, anchor="lm")
    c.ellipse(lx + 18, ly + 80, 52, 24, fill=ATT_F, stroke=ATT_S, width=1.4)
    c.text(lx + 86, ly + 92, "Attribute (key underlined)", size=10, color=INK, anchor="lm")
    c.poly([(lx + 44, ly + 114), (lx + 70, ly + 128), (lx + 44, ly + 142), (lx + 18, ly + 128)], fill=REL_F, stroke=REL_S, width=1.4)
    c.text(lx + 86, ly + 128, "Relationship", size=10, color=INK, anchor="lm")
    c.line([(lx + 18, ly + 163), (lx + 70, ly + 163)], color=LINE, width=1.3)
    c.line([(lx + 18, ly + 169), (lx + 70, ly + 169)], color=LINE, width=1.3)
    c.text(lx + 86, ly + 166, "Total participation", size=10, color=INK, anchor="lm")
    c.line([(lx + 18, ly + 204), (lx + 66, ly + 204)], color=LINE, width=1.4)
    c.head(lx + 70, ly + 204, 0, size=11, color=LINE)
    c.text(lx + 86, ly + 204, "Points to the \"one\" side", size=10, color=INK, anchor="lm")
    c.save(os.path.join(OUT, "fig-er-chen.png"))


def dfd_l2():
    c = Canvas(1500, 790)
    c.text(40, 26, "Data-Flow Diagram, Level 2 — process 2.0: Capture and transcribe audio", size=16, bold=True, color=INK)
    c.text(40, 52, "The core module expanded into its six sub-processes. Numbering follows the Level-1 diagram; "
                   "open-ended rectangles are data stores, dashed boxes are processes outside 2.0.",
           size=9.8, color=MUTED, max_w=1400)

    L = (110, 118, 132)

    def proc(x, y, n, name, detail, fill, stroke, w=230, h=104):
        c.rect(x, y, w, h, fill=fill, stroke=stroke, radius=12, width=1.4)
        c.line([(x, y + 24), (x + w, y + 24)], color=stroke, width=1.1)
        c.text(x + 10, y + 6, n, size=9.6, bold=True, mono=True, color=stroke)
        c.text(x + w / 2, y + 26 + (h - 26) / 2, name + "\n" + detail, size=10.4, anchor="cm", color=INK)
        return (x, y, w, h)

    def store(x, y, n, name, w=300):
        h = 48
        c.rect(x, y, w, h, fill=P.grey, stroke=P.grey_s, width=1.2)
        c.line([(x + 40, y), (x + 40, y + h)], color=P.grey_s, width=1.2)
        c.text(x + 20, y + h / 2, n, size=9.6, bold=True, mono=True, color=P.grey_s, anchor="cm")
        c.text(x + 40 + (w - 40) / 2, y + h / 2, name, size=10.4, anchor="cm", color=INK)

    teal, teal_s = (219, 240, 236), (47, 143, 126)
    c.node(40, 150, 150, 70, "Microphone", ["external entity"], fill=P.white, stroke=P.grey_s)
    c.node(1300, 490, 160, 70, "AI proxy", ["/v1/audio/transcribe"], fill=P.amber, stroke=P.amber_s)

    proc(240, 133, "2.1", "Read PCM frames", "16 kHz mono, 20 ms frames", teal, teal_s)
    proc(540, 133, "2.2", "Classify frame", "speech if ≥ 2× noise floor", teal, teal_s)
    proc(840, 133, "2.3", "Cut chunk at pause", "after 16 s · ≤ 28 s · 2 s overlap", teal, teal_s)
    proc(1140, 133, "2.4", "Gate and retain", "skip < 0.4 s speech · save WAV", teal, teal_s)
    proc(1000, 473, "2.5", "Transcribe with retry", "backoff 0.75 s → 30 s, wait online", teal, teal_s)
    proc(600, 473, "2.6", "Trim overlap, store", "drop repeated words at the seam", teal, teal_s)
    store(1100, 330, "D5", "recovery WAVs (private files)", 330)
    store(540, 700, "D2", "transcript_segments", 300)

    # Outside this level: drawn dashed, as the subtitle says.
    c.line([(120, 473), (350, 473), (350, 577), (120, 577), (120, 473)], color=P.grey_s, width=1.3, dash=(7, 5))
    c.text(235, 525, "5.0  Compose\nnote delta", size=10.6, anchor="cm", color=MUTED)

    c.arrow([(190, 185), (240, 185)], color=L, label="PCM", label_size=8.6)
    c.arrow([(470, 185), (540, 185)], color=L, label="frame", label_size=8.6)
    c.arrow([(770, 185), (840, 185)], color=L, label="speech /\nquiet run", label_size=8.6)
    c.arrow([(1070, 185), (1140, 185)], color=L, label="chunk +\nvoicedMs", label_size=8.6)
    c.arrow([(1255, 237), (1255, 330)], color=L, label="WAV", label_size=8.6)
    c.arrow([(1180, 378), (1180, 473)], color=L, label="queued chunk", label_size=8.6)
    c.arrow([(1230, 510), (1300, 510)], color=L, label="WAV", label_size=8.6)
    c.arrow([(1300, 545), (1230, 545)], color=L, label="segments", label_size=8.6, label_side=16)
    c.arrow([(1000, 525), (830, 525)], color=L, label="transcript", label_size=8.6)
    c.arrow([(715, 577), (715, 700)], color=L, label="new segments", label_size=8.6)
    c.arrow([(600, 525), (350, 525)], color=L, label="evidence", label_size=8.6)
    c.arrow([(830, 560), (960, 560), (960, 410), (1100, 410), (1100, 378)], color=L, dash=(6, 4),
            label="delete WAV after\nnote commits", label_size=8.6)
    c.text(1255 + 60, 247, "silent chunk:\nnot sent", size=8.6, color=MUTED)
    c.save(os.path.join(OUT, "fig-dfd-l2.png"))


if __name__ == "__main__":
    er_chen()
    dfd_l2()
