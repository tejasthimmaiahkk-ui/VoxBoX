"""Project-management and quality diagrams: navigation map, timeline, testing, cost."""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from dsl import Canvas, P, SS

OUT = "D:/CollegeProject/docs/diagrams"


def title(c, n, t, sub):
    c.text(40, 28, t, size=15, bold=True)
    c.text(40, 51, sub, size=9.6, color=P.muted, max_w=c.w - 80)


# ------------------------------------------------------------- navigation map
def navigation():
    c = Canvas(1420, 990)
    title(c, "7.1", "Screen map and navigation graph",
          "Sixteen destinations. Solid arrows are forward navigation; the dashed arrow is the "
          "one place the back stack is cleared, so a finished session cannot be re-entered.")

    L = (110, 118, 132)

    def scr(x, y, t, s, fill=P.blue, stroke=P.blue_s, w=210, h=68):
        c.node(x, y, w, h, t, [s], fill=fill, stroke=stroke, radius=8, title_size=10.6,
               body_size=8.6)
        return (x, y, w, h)

    scr(80, 120, "Onboarding", "first launch only", P.grey, P.grey_s)
    c.arrow([(185, 188), (185, 230)], color=L, label="accepted", label_size=8.4)
    home = scr(80, 230, "Home", "resume, recent notes", P.violet, P.violet_s)

    scr(380, 120, "Capture setup", "mode, syllabus, policy", P.teal, P.teal_s)
    scr(380, 240, "Live session", "timer, preview, tuning", P.teal, P.teal_s)
    scr(380, 360, "Library", "folders, search, filing", P.blue, P.blue_s)
    scr(380, 480, "Note reader", "Markdown, flags, assets", P.blue, P.blue_s)
    scr(380, 600, "Note editor", "manual correction", P.blue, P.blue_s)
    scr(380, 720, "Settings", "six sub-pages", P.amber, P.amber_s)

    subs = ["Capture defaults", "Connection", "Storage", "Appearance",
            "Privacy and data", "Diagnostics (temporary)"]
    # Connectors first, so the boxes sit on top of them instead of being crossed out.
    for i, s in enumerate(subs):
        c.line([(590, 754), (700 + (i % 2) * 240, 630 + (i // 2) * 90)], color=L, width=1.0)
    for i, s in enumerate(subs):
        fill, stroke = ((P.red, P.red_s) if "Diagnostics" in s else (P.amber, P.amber_s))
        scr(700 + (i % 2) * 240, 600 + (i // 2) * 90, s, "", fill, stroke, w=220, h=60)

    scr(700, 120, "Syllabus picker", "document import", P.teal, P.teal_s, w=220)
    scr(700, 240, "Session summary", "kept, skipped, cost", P.teal, P.teal_s, w=220)
    scr(700, 360, "Folder browser", "nested, breadcrumb", P.blue, P.blue_s, w=220)
    scr(700, 480, "Asset lightbox", "pinch and slider zoom", P.blue, P.blue_s, w=220)
    scr(1030, 480, "Share sheet", "system, ZIP + Markdown", P.grey, P.grey_s, w=220)

    for y in (154, 274, 394, 514, 634, 754):
        c.arrow([(290, 264), (380, y)], color=L, width=1.1)
    c.arrow([(590, 154), (700, 154)], color=L, width=1.1)
    c.arrow([(590, 274), (700, 274)], color=L, width=1.1)
    c.arrow([(590, 394), (700, 394)], color=L, width=1.1)
    c.arrow([(590, 514), (700, 514)], color=L, width=1.1)
    c.arrow([(920, 514), (1030, 514)], color=L, width=1.1)
    c.arrow([(485, 188), (485, 240)], color=L, width=1.1, label="start", label_size=8.4)
    c.arrow([(485, 428), (485, 480)], color=L, width=1.1, label="open", label_size=8.4)
    c.arrow([(485, 548), (485, 600)], color=L, width=1.1, label="edit", label_size=8.4)
    c.arrow([(590, 300), (640, 300), (640, 520), (590, 520)], color=L, width=1.3,
            dash=(6, 4), label="finish: back stack cleared", label_size=8.4)

    c.band(80, 880, 1260, 84, "Two navigation rules that came out of field use")
    c.text(98, 908,
           "1.  Pressing back during a live session does not leave the session. It collapses the "
           "preview instead, because the first field trial lost 11 minutes of a lecture to an "
           "accidental back gesture.\n"
           "2.  Finishing a session pops every capture destination and lands on the note reader. "
           "A finished session is not a place the student can return to, so it is not left on the stack.",
           size=9.2, color=(76, 84, 98))
    c.save(os.path.join(OUT, "fig-navigation.png"))


# -------------------------------------------------------------------- timeline
def timeline():
    c = Canvas(1540, 900)
    title(c, "11.1", "Project timeline",
          "Actual dates, not a plan. Field trials are marked because every one of them changed "
          "the design; the milestones between them are consequences.")

    weeks = ["Wk " + str(i + 1) for i in range(16)]
    x0, y0, cw = 300, 130, 70
    c.rect(x0, y0, cw * 16, 26, fill=(238, 241, 246), stroke=(206, 212, 222), width=1.1)
    c.rect(x0 + cw * 12, y0, cw * 4, 26, fill=(246, 247, 250), stroke=(206, 212, 222),
           width=1.1)
    for i, w in enumerate(weeks):
        c.text(x0 + i * cw + cw / 2, y0 + 7, w, size=9, bold=True, anchor="ct",
               color=(190, 196, 208) if i >= 12 else P.muted)
        if i:
            c.line([(x0 + i * cw, y0), (x0 + i * cw, 700)], color=(232, 236, 242), width=1.0)

    tasks = [
        ("Requirements and scope", 0, 1.5, P.violet, P.violet_s, "done"),
        ("Room schema and migrations", 0.5, 2, P.blue, P.blue_s, "done"),
        ("Audio capture pipeline", 1.5, 2, P.teal, P.teal_s, "done"),
        ("Camera and frame filter", 2, 2.5, P.teal, P.teal_s, "done"),
        ("Proxy: auth, limits, schema", 3, 2, P.amber, P.amber_s, "done"),
        ("Append-only delta protocol", 4, 2.5, P.green, P.green_s, "done"),
        ("Field trial 1  -  markdown, chunk loss", 5.4, 0.3, P.red, P.red_s, "trial"),
        ("Markdown renderer and export", 5.7, 1.8, P.blue, P.blue_s, "done"),
        ("Folders, rename, delete", 6.2, 1.3, P.blue, P.blue_s, "done"),
        ("UI redesign, 16 destinations", 7, 2, P.violet, P.violet_s, "done"),
        ("Field trial 2  -  nothing captured", 8.4, 0.3, P.red, P.red_s, "trial"),
        ("Temporary diagnostic log", 8.6, 0.8, P.red, P.red_s, "done"),
        ("Field trial 3  -  218-line log", 9.2, 0.3, P.red, P.red_s, "trial"),
        ("Settle gate, adaptive sampling", 9.4, 1.4, P.green, P.green_s, "done"),
        ("Grounding guard", 9.8, 1, P.amber, P.amber_s, "done"),
        ("Field trial 4  -  3 kept, 9 skipped", 10.7, 0.3, P.red, P.red_s, "trial"),
        ("Report, diagrams, deck", 10.4, 1.6, P.grey, P.grey_s, "done"),
        ("Labelled corpus and scorer", 12, 1.5, P.grey, P.grey_s, "future"),
        ("Diagram structure recognition", 12, 2, P.grey, P.grey_s, "future"),
        ("Offline queueing", 12.5, 1.5, P.grey, P.grey_s, "future"),
    ]
    y = y0 + 38
    for name, start, dur, fill, stroke, kind in tasks:
        c.text(288, y + 4, name, size=9.2, anchor="rt",
               color=P.red_s if kind == "trial" else
               (P.muted if kind == "future" else P.ink),
               bold=(kind == "trial"))
        bx = x0 + start * cw
        bw = max(dur * cw, 10)
        if kind == "future":
            c.rect(bx, y, bw, 18, fill=(248, 249, 251), stroke=stroke, radius=4, width=1.1)
            c.line([(bx, y), (bx + bw, y), (bx + bw, y + 18), (bx, y + 18), (bx, y)],
                   color=stroke, width=1.1, dash=(4, 3))
        elif kind == "trial":
            c.poly([(bx + bw / 2, y - 2), (bx + bw / 2 + 12, y + 9),
                    (bx + bw / 2, y + 20), (bx + bw / 2 - 12, y + 9)],
                   fill=P.red_s, stroke=P.red_s)
        else:
            c.rect(bx, y, bw, 18, fill=fill, stroke=stroke, radius=4, width=1.1)
        y += 28

    c.line([(x0 + 12 * cw, y0), (x0 + 12 * cw, 700)], color=P.red_s, width=1.6,
           dash=(6, 4))
    c.text(x0 + 12 * cw + 8, y0 + 34, "today\n11 Aug 2026", size=9, bold=True,
           color=P.red_s)

    c.band(80, 740, 1380, 130, "What the trials cost, and what they bought")
    rows = [
        ("Trial 1", "Notes showed raw ## and $$ markers; speech vanished at every chunk seam; "
                    "export did nothing.", "Markdown renderer, 2 s overlap, FileProvider share."),
        ("Trial 2", "A whole lecture produced zero board captures. Every unit test still passed.",
         "The temporary diagnostic log, added specifically to see inside a running session."),
        ("Trial 3", "218 log lines showed the settle gate rejecting every frame, and the pace "
                    "tracker compounding.", "Relative settle ratio; baseline-anchored suggestions."),
        ("Trial 4", "3 frames kept, 9 skipped in 92 seconds - the first accepted captures in "
                    "the project's history.", "Confirms the fix; unblocks the placement work in Chapter 12."),
    ]
    yy = 770
    for a, b, d in rows:
        c.text(98, yy, a, size=9.2, bold=True, color=P.red_s)
        c.text(160, yy, b, size=9.2, color=(76, 84, 98))
        c.text(830, yy, d, size=9.2, color=(70, 78, 94))
        yy += 24
    c.save(os.path.join(OUT, "fig-timeline.png"))


# -------------------------------------------------------------------- testing
# Redrawn for print: a narrow canvas so that, scaled to the page width, body text prints at
# about 7 pt and labels at 9-10 pt; black text and strokes so it survives greyscale printing.
INK2 = (20, 20, 20)
EDGE = (40, 40, 40)


def _finish(c, height):
    """Trim the canvas to the content actually drawn."""
    c.h = height
    c.img = c.img.crop((0, 0, c.img.width, int(height * SS)))


def testing():
    W = 1000
    c = Canvas(W, 1400)
    c.text(40, 28, "Test strategy", size=26, bold=True)
    y = 68 + c.text(40, 68, "180 automated tests. The algorithms carry the risk, so they carry the "
                    "tests; the UI is verified on a real device rather than mocked.",
                    size=16, color=INK2, max_w=W - 80) + 30
    layers = [
        ("Device / instrumentation", "3 tests", (235, 235, 235), 400),
        ("Backend (node:test)", "43 tests", (210, 210, 210), 660),
        ("Android unit (JUnit4 + Compose)", "134 tests", (245, 245, 245), 920),
    ]
    cx, h, gap = W / 2, 96, 8
    for name, count, fill, w in layers:
        top_w = w - 240
        c.poly([(cx - w / 2, y + h), (cx + w / 2, y + h), (cx + top_w / 2, y), (cx - top_w / 2, y)],
               fill=fill, stroke=EDGE, width=2.0)
        c.text(cx, y + 24, name, size=19, bold=True, anchor="ct")
        c.text(cx, y + 54, count, size=18, mono=True, anchor="ct")
        y += h + gap
    y += 18
    for d in ["Device: navigation graph reachable, permissions honoured, release build reaches the proxy.",
              "Backend: auth, rate limit, budget, schema rejection, grounding ratio, error mapping.",
              "Unit: the six algorithms, Room migrations, Markdown parser, flag parser, repositories."]:
        y += c.text(60, y, d, size=15, color=INK2, max_w=W - 120) + 6
    y += 24
    colw = (W - 100) / 2

    def panel(x, title, items):
        yy = y + 18
        yy += c.text(x + 18, yy, title, size=18, bold=True, max_w=colw - 36) + 14
        for t, d in items:
            yy += c.text(x + 18, yy, t, size=15, bold=True, max_w=colw - 36) + 2
            yy += c.text(x + 18, yy, d, size=14, color=INK2, max_w=colw - 36) + 16
        return yy

    misses = [
        ("Settle gate never opened", "Tests fed synthetic frames with no hand tremor; the gate "
         "was two orders of magnitude tighter than reality."),
        ("Rename and delete did nothing", "The dialogs compiled and 109 tests passed, but the "
         "render block sat outside the composable, so nothing drew."),
        ("Six settings pages crashed", "A negative Modifier.padding compiles and throws at "
         "runtime; no unit test instantiates those screens."),
        ("Empty delta rejected on both sides", "Client and server both treated a valid "
         "\"nothing to add\" answer as a failure."),
    ]
    adds = [
        ("Field-derived fixtures", "FrameChangeDetectorTest replays luminance scores from the "
         "real 218-line log, tremor included."),
        ("A device smoke suite", "Three instrumentation tests walk the navigation graph, so an "
         "unreachable screen fails the build."),
        ("Property-style seam tests", "TranscriptOverlapTest generates seams at every word "
         "boundary instead of one hand-picked seam."),
        ("An honest status register", "docs/PROJECT_STATUS.md lists what compiles and is tested "
         "but has never been seen working in the field."),
    ]
    bottom = max(panel(40, "What the tests did not catch", misses),
                 panel(60 + colw, "What was added because of them", adds)) + 4
    c.rect(40, y, colw, bottom - y, stroke=EDGE, width=1.6, radius=6)
    c.rect(60 + colw, y, colw, bottom - y, stroke=EDGE, width=1.6, radius=6)
    _finish(c, bottom + 30)
    c.save(os.path.join(OUT, "fig-testing.png"))


# ----------------------------------------------------------------------- cost
def cost():
    W = 1000
    c = Canvas(W, 1700)
    c.text(40, 28, "Where a lecture's cost actually goes", size=26, bold=True)
    y = 68 + c.text(40, 68, "Measured on the deployed proxy across four trials. The finding that "
                    "changed the design: the bill is input, not output.", size=16, color=INK2,
                    max_w=W - 80) + 30

    top = y
    y += 18
    y += c.text(60, y, "Per 50-minute lecture, share of spend by call type", size=18, bold=True) + 18
    data = [("Transcription", "150 chunks of 20 s", 62, (60, 60, 60)),
            ("Board extraction", "40 accepted frames", 18, (110, 110, 110)),
            ("Note composition", "one per chunk", 17, (150, 150, 150)),
            ("Verification", "once, at the end", 3, (190, 190, 190))]
    bx, bw = 330, 520
    for name, sub, share, col in data:
        w = max(share / 70 * bw, 6)
        c.rect(bx, y, w, 40, fill=col, stroke=EDGE, width=1.4)
        c.text(bx - 16, y + 2, name, size=16, bold=True, anchor="rt")
        c.text(bx - 16, y + 22, sub, size=13, color=INK2, anchor="rt")
        c.text(bx + w + 12, y + 10, "%d%%" % share, size=16, bold=True)
        y += 58
    y += c.text(60, y + 4, "Output tokens are a small minority of every one of these. The dominant "
                "term is what is sent.", size=14, color=INK2, max_w=W - 120) + 22
    c.rect(40, top, W - 80, y - top, stroke=EDGE, width=1.6, radius=6)
    y += 24

    top = y
    y += 18
    y += c.text(60, y, "The measurement that redirected the work", size=18, bold=True) + 12
    for para in ["The first attempt targeted verbosity: a shorter prompt, concise notes, fewer "
                 "words requested. The bill moved by about four per cent.",
                 "Logging request sizes showed why. A composition call at minute forty sent "
                 "about 24,000 characters of context and received about 600 back.",
                 "Bounding the context (4,000 characters of syllabus, 4,000 of outline, 6,000 of "
                 "recent Markdown) held each request at about 14,000 characters and cut the cost "
                 "of a 50-minute lecture by roughly two thirds."]:
        y += c.text(60, y, para, size=14, color=INK2, max_w=W - 120) + 10
    y += 10
    c.rect(40, top, W - 80, y - top, stroke=EDGE, width=1.6, radius=6)
    y += 24

    top = y
    y += 18
    y += c.text(60, y, "Cost controls in place, and what each one bounds", size=18, bold=True) + 14
    ctrls = [
        ("On-device frame filter", "About 450 candidate frames an hour become about 40 uploads.", "~90% of board calls avoided"),
        ("Bounded delta context", "Request size is capped and does not grow with the note.", "flat cost per call"),
        ("Duplicate rejection", "A perceptual fingerprint drops an unchanged board.", "no repeat extraction"),
        ("Per-minute rate limit", "Bursts are refused before any provider call.", "bounds a runaway client"),
        ("Daily budget", "A hard stop on the proxy, counted per day.", "bounds a leaked token"),
        ("Empty-delta acceptance", "A chunk that adds nothing ends cheaply, not as a retry.", "avoids retry storms"),
    ]
    for a, b, d in ctrls:
        h1 = c.text(60, y, a, size=15, bold=True, max_w=240)
        h2 = c.text(315, y, b, size=14, color=INK2, max_w=390)
        h3 = c.text(W - 60, y, d, size=14, bold=True, anchor="rt", max_w=210)
        y += max(h1, h2, h3) + 12
    y += 8
    c.rect(40, top, W - 80, y - top, stroke=EDGE, width=1.6, radius=6)
    _finish(c, y + 30)
    c.save(os.path.join(OUT, "fig-cost.png"))


if __name__ == "__main__":
    navigation(); timeline(); testing(); cost()
