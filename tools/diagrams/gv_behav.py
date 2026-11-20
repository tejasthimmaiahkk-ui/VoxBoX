"""Print versions of the behavioural and algorithm diagrams."""
from gv import *  # noqa: F401,F403


def act(n, t, f=BLUE, s=BLUE_S, sub=None):
    return f'{n} [fillcolor="{f}", color="{s}", label={lbl(t, sub)}];'


def dec(n, t, sub=None):
    return f'{n} [shape=diamond, fillcolor="{AMBER}", color="{AMBER_S}", margin="0.02,0.02", label={lbl(t, sub)}];'


def note(n, title, text, stroke=GREY_S, fill="#FAFBFD", width=None):
    w = f' WIDTH="{width}"' if width else ""
    body = "<BR ALIGN='LEFT'/>".join(esc(x) for x in text.split("\n")) + "<BR ALIGN='LEFT'/>"
    body = body.replace("ALIGN='LEFT'", 'ALIGN="LEFT"')
    return (f'{n} [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="1" COLOR="{stroke}" BGCOLOR="{fill}" '
            f'CELLSPACING="0" CELLPADDING="7"><TR><TD ALIGN="LEFT"{w}><B>{esc(title)}</B></TD></TR>'
            f'<TR><TD ALIGN="LEFT"{w}><FONT POINT-SIZE="11">{body}</FONT></TD></TR></TABLE>>];')


START = 'start [shape=circle, style=filled, fillcolor="#1C202A", width=0.22, fixedsize=true, label=""];'
END = 'end [shape=doublecircle, style=filled, fillcolor="#1C202A", width=0.18, fixedsize=true, label=""];'


def activity():
    return render("activity-frame", f'''
  graph [ranksep=0.28, nodesep=0.35];
  {START}
  {act("grab", "Take a frame (every 2 s)", GREY, GREY_S)}
  {act("down", "Area-average to a 64 × 64 luminance grid")}
  {act("comp", "Subtract the global exposure shift;\\nallow a 3 × 3 shake per cell")}
  {act("score", "Score = larger of whole-grid change\\nand 0.6 × busiest 8 × 8 tile")}
  {dec("d1", "score ≥\\nthreshold?")}
  {act("discard", "Discard", GREY, GREY_S, "no call is spent")}
  {act("hold", "Hold frame as 'awaiting settle'", VIOLET, VIOLET_S)}
  {dec("d2", "next frame\\nstill moving?", "settling ≥ 0.45 × score")}
  {dec("d3", "moving for\\n5 samples?")}
  {act("replace", "Replace the held frame", VIOLET, VIOLET_S, "a person is crossing the board")}
  {dec("d4", "sharp\\nenough?", "≥ 0.55 × last sharpness")}
  {act("wait", "Wait for a sharper frame", VIOLET, VIOLET_S, "at most 4 samples")}
  {act("fp", "Compute perceptual fingerprint", GREEN, GREEN_S)}
  {dec("d5", "seen this\\nboard before?")}
  {act("dup", "Drop as duplicate", GREY, GREY_S)}
  {act("up", "Black out faces, then upload\\nfor extraction", RED, RED_S)}
  {END}
  start -> grab -> down -> comp -> score -> d1;
  d1 -> discard [label="no"]; d1 -> hold [label="yes"];
  hold -> d2;
  d2 -> d3 [label="yes"]; d3 -> replace [label="no"]; d3 -> fp [label="yes: moving content,\\ntake the latest"];
  d2 -> d4 [label="no"];
  d4 -> wait [label="no"]; d4 -> fp [label="yes"];
  fp -> d5; d5 -> dup [label="yes"]; d5 -> up [label="no"];
  up -> end; discard -> end [style=invis]; dup -> end;
  {{rank=same; d1; discard}} {{rank=same; d3; d4}} {{rank=same; replace; wait}} {{rank=same; d5; dup}}
''')


def state():
    def st(n, t, lines, f, s):
        rows = "<BR ALIGN=\"LEFT\"/>".join(esc(x) for x in lines) + '<BR ALIGN="LEFT"/>'
        return (f'{n} [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="1" STYLE="rounded" COLOR="{s}" BGCOLOR="{f}" '
                f'CELLSPACING="0" CELLPADDING="5"><TR><TD><B>{t}</B></TD></TR><HR/><TR><TD ALIGN="LEFT">'
                f'<FONT POINT-SIZE="10.5">{rows}</FONT></TD></TR></TABLE>>];')
    return render("state-session", f'''
  graph [ranksep=0.45, nodesep=0.5];
  {START}
  {st("prep", "PREPARING", ["entry / create note row", "entry / create living block", "do / request permissions", "revision = 0"], VIOLET, VIOLET_S)}
  {st("run", "RUNNING", ["do / record audio", "do / sample camera", "do / adapt sampling", "do / append deltas"], GREEN, GREEN_S)}
  {st("deg", "DEGRADED", ["entry / retain WAV", "do / warn the student", "do / keep recording"], AMBER, AMBER_S)}
  {st("fin", "FINALISING", ["entry / flush queue", "do / verification pass", "do / attach findings", "exit / stop camera"], BLUE, BLUE_S)}
  {st("done", "COMPLETE", ["entry / stoppedAt = now", "note becomes readable", "assets retained"], TEAL, TEAL_S)}
  {st("ab", "ABANDONED", ["entry / retain evidence", "note kept, marked partial"], RED, RED_S)}
  {END}
  start -> prep;
  prep -> run [label="permissions granted"];
  run -> run [label="tuning changed /\\npersist interval,\\nthreshold"];
  run -> deg [label="network or\\nquota failure"];
  deg -> run [label="recovered"];
  run -> fin [label="stop pressed"];
  fin -> done [label="all work flushed"];
  fin -> ab [label="verification\\ncannot run"];
  deg -> ab [label="process killed /\\nstorage exhausted"];
  done -> end; ab -> end;
''')


def lifecycle():
    stages = [("Empty", "note row and one living block exist", GREY, GREY_S),
              ("Living", "block is extended on every accepted delta", GREEN, GREEN_S),
              ("Verified", "findings attached as review flags", BLUE, BLUE_S),
              ("Curated", "student resolves flags, edits, tags, files", VIOLET, VIOLET_S),
              ("Exported", "Markdown + assets leave as a ZIP", TEAL, TEAL_S)]
    nodes = "\n  ".join(f's{i} [fillcolor="{f}", color="{s}", label={lbl(t, d)}];' for i, (t, d, f, s) in enumerate(stages))
    inv = note("inv", "Invariants held at every stage",
               "1. Transcript segments and visual evidence are written before any AI call\n"
               "    and are never updated afterwards.\n"
               "2. The AI may only append to the one block named by the capture session.\n"
               "3. Every append carries the SHA-256 of the content it was built against;\n"
               "    a mismatch discards the delta rather than merging it.\n"
               "4. A review flag shows both readings, and neither action rewrites the evidence.\n"
               "5. Deleting a note removes its blocks, sessions, segments, evidence and\n"
               "    assets in one transaction, so nothing is orphaned.")
    return render("note-lifecycle", f'''
  graph [ranksep=0.35];
  {nodes}
  {inv}
  s0 -> s1 [label="press record"];
  s1 -> s1 [label="accepted delta\\n(0 .. n times)"];
  s1 -> s2 [label="press stop"];
  s2 -> s3 [label="student action"];
  s3 -> s4 [label="share sheet"];
  s4 -> inv [style=invis];
''')


def framechange():
    comp = note("comp", "The computation, in full",
                "grid      = 64 × 64 area-averaged luminance of the frame\n"
                "shift     = mean(current − baseline)                       global exposure change\n"
                "changed[i] = 1 if |current[i] − baseline[i] − shift| > pixelThreshold\n"
                "               (best match within a 3 × 3 neighbourhood, so a small shake is ignored)\n"
                "score     = max( mean(changed), 0.6 × busiest 8 × 8 tile )\n"
                "keep      = score ≥ changeThreshold  AND  settled(next frame)\n"
                "settled(f) = compareLuma(held, f).score < 0.45 × score")
    defect = note("defect", "The defect this replaced",
                  "settled(f) originally tested an absolute constant of 0.035. A 218-line\n"
                  "field log showed a phone held still in front of a static board scoring\n"
                  "0.09 to 0.17 from hand tremor alone, so the gate never opened and no frame\n"
                  "was captured in three classroom trials. Every unit test passed, because\n"
                  "the tests fed synthetic frames with no tremor in them.", RED_S, RED)
    why = note("why", "Why a ratio is the right shape",
               "A person walking across the board and a lecturer writing a new line give the\n"
               "same first signal: a large score. They differ in what happens next: writing\n"
               "settles, a person keeps moving. Testing the settling score against a fraction\n"
               "of the triggering score needs no tuning per room, phone or lighting.\n"
               "Field result, 11 August 2026: 3 kept, 9 skipped in 92 seconds.", GREEN_S, GREEN)
    return render("algo-framechange", f'''
  graph [ranksep=0.3, nodesep=0.3];
  base [fillcolor="{GREY}", color="{GREY_S}", label={lbl("Baseline", "last accepted board")}];
  cur [fillcolor="{BLUE}", color="{BLUE_S}", label={lbl("Current frame", "64 × 64 grid")}];
  cells [fillcolor="{RED}", color="{RED_S}", label={lbl("Cells over threshold", "score = fraction that moved")}];
  {{rank=same; base; cur}}
  base -> cells [label="compare"]; cur -> cells;
  {comp}
  {defect}
  {why}
  cells -> comp [style=invis]; comp -> defect [style=invis]; defect -> why [style=invis];
''')


def adaptive():
    mapping = (f'<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" COLOR="{GREY_S}">'
               f'<TR><TD BGCOLOR="{GREY}"><B>Measured pace</B></TD><TD BGCOLOR="{GREY}"><B>Camera interval</B></TD>'
               f'<TD BGCOLOR="{GREY}"><B>Change threshold</B></TD><TD BGCOLOR="{GREY}"><B>Effect</B></TD></TR>'
               '<TR><TD>below 90 wpm</TD><TD>base × 1.6</TD><TD>base × 1.25</TD><TD>look less often</TD></TR>'
               '<TR><TD>90 to 150 wpm</TD><TD>base</TD><TD>base</TD><TD>leave it alone</TD></TR>'
               '<TR><TD>above 150 wpm</TD><TD>base × 0.6</TD><TD>base × 0.8</TD><TD>look more often</TD></TR>'
               '<TR><TD COLSPAN="4"><FONT POINT-SIZE="10.5">clamped to 2 to 30 s and 0.02 to 0.40; '
               'moving a slider by hand resets the base</FONT></TD></TR></TABLE>')
    bug = note("bug", "The bug: compounding",
               "The first version divided the current interval by the pace factor, so each\n"
               "suggestion compounded on the last. A device run, within four minutes:\n"
               "    t = 0:00   8.0 s   0.080\n"
               "    t = 1:20   4.8 s   0.064\n"
               "    t = 2:40   2.9 s   0.051\n"
               "    t = 4:00   2.0 s (clamped)   0.041", RED_S, RED)
    fix = note("fix", "The fix: anchor, do not accumulate",
               "suggest() multiplies the base values (as the session started, or as the\n"
               "student last set them), never the current ones. Two identical measurements\n"
               "give identical settings, and the loop returns to the base when the pace does.", GREEN_S, GREEN)
    return render("algo-adaptive", f'''
  graph [ranksep=0.3, nodesep=0.3];
  t [fillcolor="{TEAL}", color="{TEAL_S}", label={lbl("Transcript arrives", "text + duration of the chunk")}];
  o [label={lbl("observe(text, ms)", "words per minute for this chunk")}];
  w [label={lbl("Rolling window", "last 5 chunks, median")}];
  s [fillcolor="{GREEN}", color="{GREEN_S}", label={lbl("suggest(base…)", "returns interval + threshold")}];
  t -> o -> w -> s;
  s -> t [label="applied to the running\\nsession, then measured again", constraint=false];
  map [shape=plaintext, style="", margin=0, fontsize=11, label=<{mapping}>];
  {bug}
  {fix}
  s -> map [style=invis]; map -> bug [style=invis]; bug -> fix [style=invis];
''')


def overlap():
    def band(n, text, sub, f, s):
        return f'{n} [fillcolor="{f}", color="{s}", label={lbl(text, sub)}];'
    why = note("why", "Why word-level and not character-level",
               "The two transcriptions of the overlapping audio rarely match exactly:\n"
               "punctuation, casing and filler words differ. trimRepeatedPrefix compares\n"
               "lower-cased words and needs a run of at least three to call it an overlap,\n"
               "so 'so, so, so' or a restated phrase is not removed by mistake.")
    spk = note("spk", "Per-chunk dominant speaker",
               "A chunk gets one speaker label only when one voice holds at least 58% of\n"
               "the voiced time and leads the next by 15 points; otherwise it is AMBIGUOUS.\n"
               "    A 71%  B 22%  C 7%    →  A\n"
               "    A 49%  B 45%            →  AMBIGUOUS\n"
               "No voiceprint is stored and no name is attached.")
    return render("algo-overlap", f'''
  graph [ranksep=0.3, nodesep=0.25];
  subgraph cluster_a {{ label=<<B>Without overlap: the seam eats a word</B>>; style="rounded,dashed"; color="{RED_S}";
    {band("a1", '"…the derivative of a prod"', "chunk 1, 0 to 20 s", RED, RED_S)}
    {band("a2", '"uct is given by…"', "chunk 2, 20 to 40 s", RED, RED_S)}
    {{rank=same; a1; a2}}
  }}
  subgraph cluster_b {{ label=<<B>With a 2 s overlap and word-level trimming</B>>; style="rounded,dashed"; color="{GREEN_S}";
    {band("b1", '"…the derivative of a product is"', "chunk 1, 0 to 20 s", GREEN, GREEN_S)}
    {band("b2", '"of a product is given by…"', "chunk 2, 18 to 40 s", GREEN, GREEN_S)}
    {{rank=same; b1; b2}}
    {band("b3", '"…the derivative of a product is given by…"', "joined: no word lost, none doubled", BLUE, BLUE_S)}
    b1 -> b3; b2 -> b3 [label="trimRepeatedPrefix"];
  }}
  a1 -> b1 [style=invis];
  {why}
  {spk}
  b3 -> why [style=invis]; why -> spk [style=invis];
''')


def delta():
    sent = (f'<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" COLOR="{GREY_S}">'
            f'<TR><TD BGCOLOR="{GREEN}" COLSPAN="2"><B>Sent with every request</B></TD><TD BGCOLOR="{RED}"><B>Never sent</B></TD></TR>'
            '<TR><TD>Syllabus extract</TD><TD>at most 4,000 characters</TD><TD>the whole note</TD></TR>'
            '<TR><TD>Note outline</TD><TD>headings, at most 4,000</TD><TD>previous evidence</TD></TR>'
            '<TR><TD>Recent Markdown</TD><TD>tail, at most 6,000</TD><TD>any student identifier</TD></TR>'
            '<TR><TD>New evidence</TD><TD>this chunk only</TD><TD></TD></TR>'
            '<TR><TD>baseHash, revision</TD><TD>SHA-256, integer</TD><TD></TD></TR></TABLE>')
    steps = [("1. Read state", "rev = 7, hash = 4f2a…", BLUE, BLUE_S), ("2. Build request", "bounded context + hash + rev", BLUE, BLUE_S),
             ("3. Call the proxy", "schema-validated response only", VIOLET, VIOLET_S), ("4. Ground the delta", "overlap ratio ≥ 0.25", AMBER, AMBER_S),
             ("5. Re-read state", "still rev = 7?", AMBER, AMBER_S), ("6. Append + bump", "rev becomes 8, one transaction", GREEN, GREEN_S)]
    nodes = "\n  ".join(f's{i} [fillcolor="{f}", color="{s}", label={lbl(t, d)}];' for i, (t, d, f, s) in enumerate(steps))
    cost = note("cost", "Cost, measured",
                "Request size stays near 14,000 characters however long the lecture runs.\n"
                "Re-sending the whole note instead grows every call; at 50 minutes the\n"
                "bounded form is about 17 times cheaper per call.")
    why = note("why", "Why optimistic and not locking",
               "The audio and board pipelines can append to the same note at once. A lock\n"
               "would stall the camera behind a slow transcription; an optimistic check costs\n"
               "one read, and the loser rebuilds against the new state. The SHA-256 catches an\n"
               "edit that changed the text without changing the revision count.")
    return render("algo-delta", f'''
  graph [ranksep=0.28, nodesep=0.3];
  sent [shape=plaintext, style="", margin=0, fontsize=11, label=<{sent}>];
  {nodes}
  sent -> s0 [style=invis];
  s0 -> s1 -> s2 -> s3 -> s4 -> s5;
  s3 -> s0 [label="ratio below the floor:\\ndiscard, keep the evidence", constraint=false, color="{RED_S}", fontcolor="{RED_S}"];
  s4 -> s1 [label="revision moved:\\nrebuild against new state", constraint=false, color="{RED_S}", fontcolor="{RED_S}"];
  {cost}
  {why}
  s5 -> cost [style=invis]; cost -> why [style=invis];
''')


def grounding():
    why = note("why", "Why 0.25 and not higher",
               "A faithful note adds words the lecturer never said: connectives, headings,\n"
               "'therefore'. Across the four field trials honest deltas scored 0.34 to 0.71\n"
               "and the two invented sections 0.08 and 0.11. The 120-character minimum stops\n"
               "a one-line delta passing on coincidence.")
    inc = note("inc", "The incident that produced this guard",
               "In the third classroom trial the note gained a section headed 'Applications\n"
               "in Industry' with four confident paragraphs. The lecturer never said it; the\n"
               "transcript for that window was a two-minute silence while a diagram was drawn.\n"
               "The prompt already forbade adding material. An instruction changes the\n"
               "probability of an output; only a check on the output changes what reaches\n"
               "the student.", RED_S, RED)
    return render("algo-grounding", f'''
  graph [ranksep=0.3, nodesep=0.35];
  d [fillcolor="{VIOLET}", color="{VIOLET_S}", label={lbl("Delta returned", "the Markdown the model wants to append")}];
  c [label={lbl("Extract content words", "drop stop words, lower-case, stem lightly")}];
  e [label={lbl("Extract evidence words", "same treatment, transcript + board text")}];
  r [fillcolor="{AMBER}", color="{AMBER_S}", label={lbl("Overlap ratio", "|delta ∩ evidence| / |delta|")}];
  q [shape=diamond, fillcolor="{AMBER}", color="{AMBER_S}", label={lbl("ratio ≥ 0.25 and\\ndelta ≥ 120 chars?")}];
  ok [fillcolor="{GREEN}", color="{GREEN_S}", label={lbl("Accept and append", "the delta becomes part of the note")}];
  no [fillcolor="{RED}", color="{RED_S}", label={lbl("Discard the delta", "evidence is kept; the next chunk retries")}];
  d -> c; e -> r; c -> r; r -> q;
  {{rank=same; c; e}}
  q -> ok [label="pass"]; q -> no [label="fail"];
  {{rank=same; ok; no}}
  {why}
  {inc}
  ok -> why [style=invis]; why -> inc [style=invis];
''')


if __name__ == "__main__":
    import sys
    want = sys.argv[1:]
    for fn in (activity, state, lifecycle, framechange, adaptive, overlap, delta, grounding):
        if not want or fn.__name__ in want:
            fn()
