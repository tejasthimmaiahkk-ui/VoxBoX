"""Print versions of the three diagrams that stay in the Pillow toolkit: the sequence diagram,
the test-strategy figure and the timeline. Canvases are 1,000 px wide, which Word prints at the
7.1 in text width, so 1 px is about 0.51 pt and 17 px text prints at about 8.7 pt."""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "diagrams", "print")
# Full-resolution save (4x supersampled canvas kept as is): about 560 dpi at the printed width.
os.environ["VOXBOX_DIAGRAM_HIRES_DIR"] = OUT
from dsl import Canvas, P, SS  # noqa: E402
T = 17      # message text
TS = 15.5   # small notes
L = (90, 98, 112)


def sequence():
    W, H = 1000, 1290
    c = Canvas(W, H)
    lanes = [("Student", P.grey, P.grey_s), ("LiveSession\nScreen", P.violet, P.violet_s),
             ("Capture\nSession\nController", P.green, P.green_s), ("Frame\nChange\nDetector", P.red, P.red_s),
             ("NoteDelta\nAssembler", P.green, P.green_s), ("AiClient", P.violet, P.violet_s),
             ("Proxy +\nprovider", P.amber, P.amber_s), ("Note\nRepository", P.blue, P.blue_s)]
    xs = [62 + i * 125 for i in range(len(lanes))]
    top, bottom = 10, H - 20
    for (name, f, s), x in zip(lanes, xs):
        c.rect(x - 58, top, 116, 76, fill=f, stroke=s, radius=5, width=1.4)
        c.text(x, top + 38, name, size=16, bold=True, anchor="cm", spacing=1.15)
        c.line([(x, top + 76), (x, bottom)], color=(180, 187, 200), width=1.2, dash=(7, 6))
    X = dict(zip(["stu", "scr", "ctl", "fcd", "asm", "cli", "prx", "rep"], xs))

    def act(k, y, h):
        c.rect(X[k] - 7, y, 14, h, fill=(232, 236, 244), stroke=(150, 158, 172), width=1.0)

    def msg(a, b, y, label, ret=False):
        x1, x2 = X[a], X[b]
        c.arrow([(x1 + (7 if x2 > x1 else -7), y), (x2 + (-7 if x2 > x1 else 7), y)], color=L, width=1.4,
                dash=(7, 5) if ret else None, hollow=ret)
        lx = min(x1, x2) + 10
        c.text(lx, y - 8, label, size=T, anchor="lb", color=(40, 46, 58))

    def note(x, y, s, w=None):
        c.text(x, y, s, size=TS, color=P.muted, anchor="lt", max_w=w)

    def frame(x, y, w, h, tag, text):
        c.rect(x, y, w, h, fill=(250, 251, 254), stroke=(170, 178, 192), radius=4, width=1.2)
        tw = c.measure(tag, 15, True) + 16
        c.poly([(x, y), (x + tw, y), (x + tw, y + 24), (x, y + 24)], fill=(226, 231, 240), stroke=(170, 178, 192), width=1.1)
        c.text(x + 8, y + 3, tag, size=15, bold=True, color=P.muted)
        c.text(x + 14, y + 32, text, size=TS, color=(50, 56, 68), max_w=w - 28)

    act("scr", 120, 1110); act("ctl", 160, 1040); act("fcd", 270, 80)
    act("asm", 560, 420); act("cli", 640, 250); act("prx", 690, 150); act("rep", 1000, 110)

    msg("stu", "scr", 135, "tap Start")
    msg("scr", "ctl", 185, "start(BOARD, DETAILED)")
    note(X["ctl"] + 14, 196, "session row created, revision = 0")
    msg("ctl", "fcd", 285, "evaluate(frame)")
    msg("fcd", "ctl", 335, "Decision(keep, score 0.31)", ret=True)
    note(X["ctl"] + 14, 346, "settle test: settling < 0.45 × score")

    frame(X["ctl"] - 40, 390, X["rep"] - X["ctl"] + 30, 130, "loop",
          "every 20 s of audio, with 2 s carried into the next chunk: transcribe, trim the repeated "
          "words, find the dominant speaker, store the segment; then adapt the camera interval and threshold "
          "from the speaking pace.")

    msg("ctl", "asm", 575, "buildRequest(transcript, board, syllabus)")
    note(X["asm"] + 14, 586, "context capped: 4k syllabus, 4k outline, 6k recent")
    msg("asm", "cli", 655, "compose(request, hash, rev)")
    msg("cli", "prx", 705, "POST /v1/notes/*")
    note(X["prx"] - 110, 716, "bearer, rate limit, budget")
    msg("prx", "cli", 785, "delta (schema-validated)", ret=True)
    note(X["prx"] - 175, 796, "grounding guard: ratio ≥ 0.25")
    msg("cli", "asm", 865, "Delta(markdown, flags)", ret=True)

    frame(X["asm"] - 40, 890, X["rep"] - X["asm"] + 100, 80, "alt",
          "[revision unchanged] apply   /   [revision moved] discard and rebuild")
    msg("asm", "rep", 1015, "appendBlock(delta, revision)")
    msg("rep", "asm", 1065, "revision + 1", ret=True)
    msg("asm", "ctl", 1115, "applied", ret=True)
    msg("ctl", "scr", 1165, "state: rev n, kept / skipped", ret=True)
    msg("scr", "stu", 1225, "note updates on screen", ret=True)
    c.save(os.path.join(OUT, "sequence-live.png"))


def testing(device=3, backend=66, android=169):
    W = 1000
    c = Canvas(W, 1180)
    y = 10
    total = device + backend + android
    y += c.text(40, y, f"{total} automated tests. The algorithms carry the risk, so they carry the tests; "
                       "the UI is checked on a real device rather than mocked.", size=19, max_w=W - 80) + 26
    tiers = [("Device / instrumentation", f"{device} tests", (235, 235, 235), 420),
             ("Backend (node:test)", f"{backend} tests", (212, 212, 212), 680),
             ("Android unit (JUnit4 + Compose)", f"{android} tests", (245, 245, 245), 940)]
    th = 96
    prev = 220
    for name, count, fill, wbot in tiers:
        cx = W / 2
        c.poly([(cx - prev / 2, y), (cx + prev / 2, y), (cx + wbot / 2, y + th), (cx - wbot / 2, y + th)],
               fill=fill, stroke=(40, 40, 40), width=1.6)
        c.text(cx, y + 22, name, size=21, bold=True, anchor="ct")
        c.text(cx, y + 54, count, size=20, anchor="ct")
        prev = wbot
        y += th
    y += 24
    for d in ["Device: navigation graph reachable, permissions honoured, release build reaches the proxy.",
              "Backend: auth, rate limit, budget, schema rejection, grounding ratio, fact check, formatting.",
              "Unit: the algorithms, Room migrations, Markdown parser, tags, flag parser, repositories."]:
        y += c.text(40, y, d, size=18, max_w=W - 80) + 6
    y += 22

    def panel(x, yy, w, title, items):
        y0 = yy
        yy += 16
        yy += c.text(x + 18, yy, title, size=20, bold=True) + 12
        for t, d in items:
            yy += c.text(x + 18, yy, t, size=18, bold=True) + 2
            yy += c.text(x + 18, yy, d, size=17, max_w=w - 36) + 12
        c.rect(x, y0, w, yy - y0 + 6, stroke=(40, 40, 40), width=1.6, radius=4)
        return yy
    misses = [("Settle gate never opened", "Tests fed synthetic frames with no hand tremor."),
              ("Rename and delete did nothing", "The dialogs compiled, but nothing was drawn."),
              ("Six settings pages crashed", "A negative padding compiles and throws at runtime."),
              ("Empty delta rejected on both sides", "A valid 'nothing to add' was treated as failure.")]
    adds = [("Field-derived fixtures", "FrameChangeDetectorTest replays the real 218-line log."),
            ("A device smoke suite", "Three instrumentation tests walk the navigation graph."),
            ("Property-style seam tests", "TranscriptOverlapTest tries a seam at every word."),
            ("An honest status register", "docs/PROJECT_STATUS.md lists what is untested in the field.")]
    cw = (W - 100) / 2
    b1 = panel(40, y, cw, "What the tests did not catch", misses)
    b2 = panel(60 + cw, y, cw, "What was added because of them", adds)
    c.h = max(b1, b2) + 20
    c.img = c.img.crop((0, 0, int(W * SS), int(c.h * SS)))
    c.save(os.path.join(OUT, "testing.png"))


def timeline():
    W, H = 1000, 1240
    c = Canvas(W, H)
    rows = [("Requirements and scope", 0, 1.5, P.violet, P.violet_s, "done"),
            ("Room schema and migrations", 0.5, 2, P.blue, P.blue_s, "done"),
            ("Audio capture pipeline", 1.5, 2, P.teal, P.teal_s, "done"),
            ("Camera and frame filter", 2, 2.5, P.teal, P.teal_s, "done"),
            ("Proxy: auth, limits, schema", 3, 2, P.amber, P.amber_s, "done"),
            ("Append-only delta protocol", 4, 2.5, P.green, P.green_s, "done"),
            ("Field trial 1: Markdown, chunk loss", 5.4, 0.3, P.red, P.red_s, "trial"),
            ("Markdown renderer and export", 5.7, 1.8, P.blue, P.blue_s, "done"),
            ("Folders, rename, delete", 6.2, 1.3, P.blue, P.blue_s, "done"),
            ("UI redesign, 16 destinations", 7, 2, P.violet, P.violet_s, "done"),
            ("Field trial 2: nothing captured", 8.4, 0.3, P.red, P.red_s, "trial"),
            ("Temporary diagnostic log", 8.6, 0.8, P.red, P.red_s, "done"),
            ("Field trial 3: 218-line log", 9.2, 0.3, P.red, P.red_s, "trial"),
            ("Settle gate, adaptive sampling", 9.4, 1.4, P.green, P.green_s, "done"),
            ("Grounding guard", 9.8, 1, P.amber, P.amber_s, "done"),
            ("Field trial 4: 3 kept, 9 skipped", 10.7, 0.3, P.red, P.red_s, "trial"),
            ("Report, diagrams, deck", 10.4, 1.6, P.grey, P.grey_s, "done"),
            ("Labelled corpus and scorer", 12, 1.5, P.grey, P.grey_s, "future"),
            ("Diagram structure recognition", 12, 2, P.grey, P.grey_s, "future"),
            ("Offline queueing", 12.5, 1.5, P.grey, P.grey_s, "future")]
    x0, wk, n = 360, 39, 16
    y0 = 20
    for i in range(n):
        c.rect(x0 + i * wk, y0, wk, 34, fill=(240, 242, 246) if i < 12 else (250, 250, 252), stroke=(200, 205, 214), width=1)
        c.text(x0 + i * wk + wk / 2, y0 + 17, str(i + 1), size=16, bold=True, anchor="cm", color=P.ink if i < 12 else P.muted)
    c.text(x0 - 12, y0 + 17, "Week", size=16, bold=True, anchor="rm")
    rh = 40
    y = y0 + 50
    for name, s, d, f, st, kind in rows:
        col = P.red_s if kind == "trial" else (P.muted if kind == "future" else P.ink)
        c.text(x0 - 12, y + rh / 2, name, size=16.5, bold=(kind == "trial"), anchor="rm", color=col)
        c.line([(x0, y + rh), (x0 + n * wk, y + rh)], color=(232, 235, 240), width=1)
        bx, bw = x0 + s * wk, max(d * wk, 12)
        if kind == "trial":
            cx, cy = bx + 6, y + rh / 2
            c.poly([(cx, cy - 11), (cx + 11, cy), (cx, cy + 11), (cx - 11, cy)], fill=P.red_s, stroke=P.red_s)
        elif kind == "future":
            c.rect(bx, y + 9, bw, rh - 18, fill=P.white, stroke=P.grey_s, width=1.4, radius=4)
        else:
            c.rect(bx, y + 9, bw, rh - 18, fill=f, stroke=st, width=1.4, radius=4)
        y += rh
    tx = x0 + 12 * wk
    c.line([(tx, y0), (tx, y)], color=P.red_s, width=2, dash=(7, 5))
    c.text(tx + 6, y0 + 40, "today\n11 Aug 2026", size=15, bold=True, color=P.red_s, spacing=1.1)
    y += 30
    y += c.text(40, y, "What the trials cost, and what they bought", size=19, bold=True) + 12
    trials = [("Trial 1", "Raw ## and $$ markers; speech lost at chunk seams; export did nothing.",
               "Markdown renderer, 2 s overlap, share sheet."),
              ("Trial 2", "A whole lecture produced zero board captures; every unit test passed.",
               "The temporary diagnostic log."),
              ("Trial 3", "218 log lines: the settle gate rejected every frame; the pace tracker compounded.",
               "Relative settle ratio; baseline-anchored suggestions."),
              ("Trial 4", "3 frames kept, 9 skipped in 92 seconds: the first accepted captures.",
               "Confirms the fix.")]
    for t, what, bought in trials:
        c.text(40, y, t, size=17, bold=True, color=P.red_s)
        h1 = c.text(130, y, what, size=17, max_w=500)
        h2 = c.text(650, y, bought, size=17, max_w=320, color=(40, 90, 50))
        y += max(h1, h2) + 12
    c.h = y + 10
    c.img = c.img.crop((0, 0, int(W * SS), int(c.h * SS)))
    c.save(os.path.join(OUT, "timeline.png"))


if __name__ == "__main__":
    sequence(); testing(); timeline()
