"""Print versions of the structural diagrams: context, DFDs, architecture, components,
deployment, trust boundaries, ER (Chen), class, navigation and use cases."""
from gv import *  # noqa: F401,F403


def store(name, num, text):
    return (f'{name} [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="0" CELLBORDER="1" '
            f'CELLSPACING="0" CELLPADDING="5" COLOR="{GREY_S}" BGCOLOR="{GREY}"><TR>'
            f'<TD SIDES="TBL"><B>{num}</B></TD><TD SIDES="TB">{esc(text)}</TD></TR></TABLE>>];')


def ext(name, text, sub=None, fill=WHITE, stroke=GREY_S):
    return f'{name} [shape=box, style="filled", fillcolor="{fill}", color="{stroke}", label={lbl(text, sub)}];'


def proc(name, num, text, fill, stroke):
    return f'{name} [fillcolor="{fill}", color="{stroke}", label={lbl(text, num=num)}];'


def context():
    return render("context-dfd", f'''
  {ext("stu", "Student", "external entity", GREY)}
  {ext("lec", "Lecturer / board", "external entity (passive)", GREY)}
  vox [shape=circle, fillcolor="{BLUE}", color="{BLUE_S}", penwidth=1.6, width=1.9, fixedsize=true,
       label=<<B>VoxBox</B><BR/><FONT POINT-SIZE="10.5">process 0</FONT>>];
  {ext("prov", "AI provider", "via the VoxBox proxy", AMBER, AMBER_S)}
  {ext("shr", "Sharing target", "mail, chat, storage", GREY)}
  {{rank=same; stu; lec}}
  {{rank=same; prov; shr}}
  stu -> vox [label="syllabus, settings,\\nstart / stop, edits"];
  vox -> stu [label="live note, flags,\\nstorage state"];
  lec -> vox [label="speech,\\nboard writing"];
  vox -> prov [label="audio chunk, board frame,\\nbounded note context"];
  prov -> vox [label="transcript, extraction,\\nMarkdown delta"];
  vox -> shr [label="exported note\\n+ assets"];
''')


def dfd1():
    return render("dfd-l1", f'''
  graph [ranksep=0.5, nodesep=0.3];
  {ext("stu", "Student")} {ext("mic", "Microphone")} {ext("cam", "Camera")}
  {ext("ai", "AI proxy", fill=AMBER, stroke=AMBER_S)} {ext("share", "Share sheet")}
  {proc("p1", "1.0", "Configure session", VIOLET, VIOLET_S)}
  {proc("p2", "2.0", "Capture audio\\nat pauses", TEAL, TEAL_S)}
  {proc("p3", "3.0", "Filter board\\nframes", RED, RED_S)}
  {proc("p4", "4.0", "Understand\\nspeech + board", BLUE, BLUE_S)}
  {proc("p5", "5.0", "Compose\\nnote delta", GREEN, GREEN_S)}
  {proc("p6", "6.0", "Verify\\nand flag", AMBER, AMBER_S)}
  {proc("p7", "7.0", "Read and\\nexport", VIOLET, VIOLET_S)}
  {store("d1", "D1", "syllabi")} {store("d2", "D2", "transcript_segments")}
  {store("d3", "D3", "visual_evidence")} {store("d4", "D4", "notes / note_blocks")}
  {{rank=same; stu; mic; cam}}
  {{rank=same; p1; p2; p3}}
  stu -> p1 [label="settings"];  mic -> p2 [label="PCM"];  cam -> p3 [label="frames"];
  p1 -> d1 [label="parsed"];
  d1 -> p4 [label="topics"];
  p2 -> p4 [label="chunk +\\n2 s overlap"];
  p3 -> p4 [label="accepted\\nframe"];
  p2 -> d2 [label="raw text"];
  p3 -> d3 [label="crop"];
  p4 -> p5 [label="evidence"];
  p5 -> ai [label="bounded\\ncontext + hash"];
  ai -> p5 [label="delta"];
  p5 -> d4 [label="append if\\nrevision matches"];
  d4 -> p6 [label="on stop"];
  d2 -> p6 [label="compare"];
  p6 -> p7 [label="review flags"];
  d4 -> p7 [label="blocks + assets"];
  p7 -> share [label="ZIP"];
''')


def dfd2():
    return render("dfd-l2", f'''
  graph [ranksep=0.45];
  {ext("mic", "Microphone", "external entity")}
  {ext("ai", "AI proxy", "/v1/audio/transcribe", AMBER, AMBER_S)}
  {proc("s1", "2.1", "Read PCM frames\\n16 kHz mono, 20 ms frames", TEAL, TEAL_S)}
  {proc("s2", "2.2", "Classify frame\\nspeech if ≥ 2× noise floor", TEAL, TEAL_S)}
  {proc("s3", "2.3", "Cut chunk at pause\\nafter 16 s, at most 28 s, 2 s overlap", TEAL, TEAL_S)}
  {proc("s4", "2.4", "Gate and retain\\nskip < 0.4 s of speech, save WAV", TEAL, TEAL_S)}
  {proc("s5", "2.5", "Transcribe with retry\\nback-off 0.75 s to 30 s, wait for network", TEAL, TEAL_S)}
  {proc("s6", "2.6", "Trim overlap, store\\ndrop repeated words at the seam", TEAL, TEAL_S)}
  {store("d5", "D5", "recovery WAVs (private files)")}
  {store("d2", "D2", "transcript_segments")}
  p5 [style="dashed,rounded", fillcolor=white, color="{GREY_S}", label=<<FONT POINT-SIZE="10.5">5.0</FONT><BR/>Compose note delta<BR/><FONT POINT-SIZE="10.5">(outside 2.0)</FONT>>];
  quiet [shape=plaintext, style="", label="silent chunk:\\nnot sent", fontsize=10.5, fontcolor="#505868"];
  mic -> s1 [label="PCM"];
  s1 -> s2 [label="frame"];
  s2 -> s3 [label="speech /\\nquiet run"];
  s3 -> s4 [label="chunk + voicedMs"];
  s4 -> quiet [style=dotted, arrowhead=none];
  s4 -> d5 [label="WAV"];
  d5 -> s5 [label="queued chunk"];
  s5 -> ai [label="WAV"];
  ai -> s5 [label="segments"];
  s5 -> s6 [label="transcript"];
  s6 -> d2 [label="new segments"];
  s6 -> p5 [label="evidence"];
  p5 -> d5 [style=dashed, label="delete WAV after\\nthe note commits", constraint=false];
  {{rank=same; s5; ai}}
''')


def layer(name, title, fill, stroke, items, cols):
    rows, row = [], []
    for i, (t, s) in enumerate(items):
        row.append(f'<TD BGCOLOR="white" COLOR="{stroke}" CELLPADDING="5"><B>{esc(t)}</B><BR/>'
                   f'<FONT POINT-SIZE="10.5">{esc(s)}</FONT></TD>')
        if len(row) == cols:
            rows.append("<TR>" + "".join(row) + "</TR>"); row = []
    if row:
        rows.append("<TR>" + "".join(row) + "</TR>")
    return (f'{name} [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="1" COLOR="{stroke}" '
            f'BGCOLOR="{fill}" CELLBORDER="1" CELLSPACING="6" CELLPADDING="4">'
            f'<TR><TD COLSPAN="{cols}" BORDER="0" ALIGN="LEFT"><B>{esc(title)}</B></TD></TR>'
            + "".join(rows) + '</TABLE>>];')


def architecture():
    return render("architecture", f'''
  graph [ranksep=0.32, nodesep=0.25];
  edge [arrowsize=0.8, penwidth=1.3];
  {layer("pres", "Presentation: Jetpack Compose, Material 3", VIOLET, VIOLET_S,
         [("HomeScreen", "note list, resume"), ("CaptureSetupScreen", "mode, syllabus"),
          ("LiveSessionScreen", "timer, tuning, preview"), ("NoteReaderScreen", "Markdown, flags"),
          ("LibraryScreen", "folders, rename"), ("SettingsScreen", "six sub-pages")], 3)}
  {layer("coord", "Coordination: ViewModels and session controller", BLUE, BLUE_S,
         [("CaptureSessionController", "owns the running session"), ("NoteViewModel", "reader and editor state"),
          ("LibraryViewModel", "folders and filing"), ("SettingsViewModel", "DataStore projection")], 4)}
  {layer("dom", "Domain: the project's own algorithms", GREEN, GREEN_S,
         [("FrameChangeDetector", "64 × 64 luminance, settle test"), ("SpeechPaceTracker", "pace to interval + threshold"),
          ("TranscriptOverlap", "word-level seam repair"), ("SpeakerAggregator", "per-chunk dominant voice"),
          ("NoteDeltaAssembler", "append-only, hash bound"), ("ReviewFlagParser", "evidence vs claim")], 3)}
  {layer("data", "Data: Room, DataStore, files", TEAL, TEAL_S,
         [("VoxBoxDatabase", "Room tables and migrations"), ("NoteRepository", "transactional appends"),
          ("SettingsRepository", "DataStore preferences"), ("AssetStore", "scoped private files")], 4)}
  {layer("proxy", "Hosted proxy: Node 22, no dependencies", AMBER, AMBER_S,
         [("Bearer auth", "constant-time compare"), ("Rate + budget", "per minute, per day"),
          ("Schema enforcement", "strict json_schema"), ("Grounding guard", "delta vs evidence")], 4)}
  {layer("third", "Third party: model provider", GREY, GREY_S,
         [("Transcription", "audio to text + timing"), ("Vision extraction", "board text, equations"),
          ("Note composition", "Markdown delta")], 3)}
  pres -> coord; coord -> dom; dom -> data;
  data -> proxy [label="  HTTPS, bearer token in the client;\\n  the provider key is never in the APK"];
  proxy -> third [label="  OpenAI-compatible chat/completions"];
''')


def comp(name, title, sub, items, fill, stroke):
    body = "<BR/>".join(esc(i) for i in items)
    return (f'{name} [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="1" COLOR="{stroke}" BGCOLOR="{fill}" '
            f'CELLBORDER="0" CELLSPACING="0" CELLPADDING="5">'
            f'<TR><TD><FONT POINT-SIZE="10.5">«component»</FONT><BR/><B>{esc(title)}</B></TD></TR>'
            f'<TR><TD ALIGN="LEFT" BALIGN="LEFT"><FONT POINT-SIZE="10.5">{body}</FONT></TD></TR>'
            f'<TR><TD><FONT POINT-SIZE="10.5"><I>{esc(sub)}</I></FONT></TD></TR></TABLE>>];')


def component():
    return render("component", f'''
  graph [ranksep=0.55, nodesep=0.45];
  {comp("ui", "ui", "16 screens", ["navigation graph", "theme and primitives", "Markdown renderer"], VIOLET, VIOLET_S)}
  {comp("cap", "capture", "audio + camera", ["PcmAudioChunkRecorder", "FrameChangeDetector", "SpeechPaceTracker"], TEAL, TEAL_S)}
  {comp("notes", "notes", "Room + repository", ["VoxBoxDatabase", "NoteRepository", "migrations"], BLUE, BLUE_S)}
  {comp("ai", "ai", "client", ["AiClient", "delta assembler", "retry and back-off"], GREEN, GREEN_S)}
  {comp("dbg", "debug", "temporary", ["ring buffer, 500 lines", "export to share sheet"], RED, RED_S)}
  {comp("proxy", "proxy", "Node 22", ["auth and rate limit", "schema enforcement", "grounding guard", "budget accounting"], AMBER, AMBER_S)}
  {comp("prov", "provider", "third party", ["transcription", "vision", "composition"], GREY, GREY_S)}
  edge [style=dashed, arrowhead=vee];
  ui -> notes [label="«use»
NoteRepository"];
  ui -> ai [label="«use»
AiClient"];
  cap -> ai [label="«use»
AiClient"];
  ai -> notes [label="persists"];
  ai -> proxy [label="POST /v1/notes/*
HTTPS + bearer"];
  proxy -> prov [label="server key"];
  ui -> dbg [style=invis];
''')


def deployment():
    def node3(name, title, stereo, arts, fill, stroke):
        cells = [f'<TD BGCOLOR="white" COLOR="{stroke}" BORDER="1"><B>{esc(a)}</B><BR/>'
                 f'<FONT POINT-SIZE="10.5">{esc(s)}</FONT></TD>' for a, s in arts]
        rows = "".join("<TR>" + "".join(cells[i:i + 2]) + "</TR>" for i in range(0, len(cells), 2))
        return (f'{name} [shape=box3d, style=filled, fillcolor="{fill}", color="{stroke}", margin=0.1, '
                f'label=<<TABLE BORDER="0" CELLSPACING="5" CELLPADDING="5"><TR><TD COLSPAN="2"><FONT POINT-SIZE="10.5">«{stereo}»</FONT>'
                f'<BR/><B>{esc(title)}</B></TD></TR>{rows}</TABLE>>];')
    return render("deployment", f'''
  graph [ranksep=0.45];
  {node3("phone", "Android phone", "device", [("VoxBox.apk", "minSdk 26, target 36, Kotlin 2.2"),
         ("voxbox-notes.db", "SQLite via Room"), ("settings.preferences_pb", "DataStore"),
         ("files/assets/<noteId>/", "board crops, retained WAV")], BLUE, BLUE_S)}
  {node3("render", "Render web service", "container", [("server.mjs", "Node 22, zero dependencies"),
         ("Docker image", "node:22-alpine, non-root"), ("Environment", "OPENROUTER_API_KEY, VOXBOX_CLIENT_TOKEN"),
         ("In-memory counters", "rate window, daily budget")], AMBER, AMBER_S)}
  {node3("or", "OpenRouter", "external", [("Transcription model", "audio in, text out"),
         ("Vision model", "image in, structure out"), ("Text model", "context in, delta out")], GREY, GREY_S)}
  phone -> render [dir=both, label="  HTTPS / TLS 1.3\\n  Bearer <client token>"];
  render -> or [dir=both, label="  HTTPS\\n  Bearer <provider key>"];
''')


def security():
    def box(title, items, fill, stroke):
        cells = [f'<TD BGCOLOR="{f}" COLOR="{s}" BORDER="1" WIDTH="140"><B>{esc(t)}</B><BR/>'
                 f'<FONT POINT-SIZE="10.5">{esc(d).replace(chr(10), "<BR/>")}</FONT></TD>' for t, d, f, s in items]
        rows = "".join("<TR>" + "".join(cells[i:i + 3]) + "</TR>" for i in range(0, len(cells), 3))
        return (f'<TABLE BORDER="1" STYLE="dashed" COLOR="{GREY_S}" CELLSPACING="5" CELLPADDING="5">'
                f'<TR><TD BORDER="0" COLSPAN="3" ALIGN="LEFT"><B>{esc(title)}</B></TD></TR>{rows}</TABLE>')
    a = box("Boundary A: the phone", [("Microphone and camera", "runtime permission, revocable", BLUE, BLUE_S),
            ("Private app storage", "no external write, no MediaStore", BLUE, BLUE_S),
            ("Client token in APK", "extractable, accepted risk", RED, RED_S),
            ("Debug log (temporary)", "prefix only, 60 chars, no upload", AMBER, AMBER_S),
            ("Faces blacked out", "on the phone, before any upload", GREEN, GREEN_S)], None, None)
    b = box("Boundary B: the proxy", [("Bearer check", "constant-time comparison", GREEN, GREEN_S),
            ("Rate limit and budget", "per-minute window, daily cap", GREEN, GREEN_S),
            ("Schema enforcement", "strict json_schema", GREEN, GREEN_S),
            ("Provider key", "environment only, rotatable", GREEN, GREEN_S)], None, None)
    c = box("Boundary C: the provider", [("Model inference", "third-party retention policy", GREY, GREY_S),
            ("No account linkage", "no student identity is sent", GREY, GREY_S),
            ("Residual risk", "lecture audio leaves the phone;\ndisclosed, consent is the student's".replace("\n", " "), RED, RED_S)], None, None)
    threats = [("A", "APK is decompiled and the client token lifted", "Token works only on the proxy; rate limit and budget bound the loss"),
               ("A", "Another app reads captured audio or crops", "All files are app-private; nothing goes to shared media"),
               ("A", "Diagnostic log leaks lecture content", "Only a 60-character prefix is logged; the log is local and compiled out of release"),
               ("A", "A classmate's face is uploaded", "On-device face detection blacks out faces; if it fails, the frame is not sent"),
               ("B", "Unauthenticated caller drains the budget", "Bearer token required before any provider call"),
               ("B", "Model returns prose where structure is required", "Response rejected unless it matches the JSON schema"),
               ("B", "Model invents content not in the evidence", "Grounding guard discards the delta below the floor"),
               ("C", "Provider retains lecture audio", "Not mitigated; disclosed in the consent screen")]
    trows = "".join(f'<TR><TD>{x}</TD><TD ALIGN="LEFT">{esc(t)}</TD><TD ALIGN="LEFT">{esc(cn)}</TD></TR>' for x, t, cn in threats)
    table = (f'<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" COLOR="{GREY_S}">'
             f'<TR><TD BGCOLOR="{GREY}"><B>At</B></TD><TD BGCOLOR="{GREY}"><B>Threat considered</B></TD>'
             f'<TD BGCOLOR="{GREY}"><B>Control in place</B></TD></TR>{trows}</TABLE>')
    return render("security", f'''
  graph [ranksep=0.4, nodesep=0.3];
  node [shape=plaintext, style="", margin=0, fontsize=10.5];
  A [label=<{a}>]; B [label=<{b}>]; C [label=<{c}>];
  T [label=<{table}>];
  A -> B [label="  HTTPS"]; B -> C [label="  HTTPS"];
  C -> T [style=invis];
''')


def er_chen():
    ents = ["Folder", "Note", "NoteBlock", "Syllabus", "CaptureSession", "TranscriptSegment", "VisualEvidence", "NoteAsset"]
    rels = [("contains", "Folder", "Note", False), ("has", "Note", "NoteBlock", True),
            ("records", "Note", "CaptureSession", True), ("guides", "Syllabus", "CaptureSession", False),
            ("produces", "CaptureSession", "TranscriptSegment", True), ("captures", "CaptureSession", "VisualEvidence", True),
            ("yields", "VisualEvidence", "NoteAsset", True)]
    attrs = {"Folder": [("folder_id", 1), ("name", 0), ("parent_id", 0)],
             "Note": [("note_id", 1), ("title", 0), ("updated_at", 0)],
             "NoteBlock": [("block_id", 1), ("type", 0), ("content", 0), ("position", 0)],
             "Syllabus": [("syllabus_id", 1), ("title", 0)],
             "CaptureSession": [("session_id", 1), ("mode", 0), ("status", 0)],
             "TranscriptSegment": [("segment_id", 1), ("text", 0), ("speaker_id", 0), ("start_ms", 0)],
             "VisualEvidence": [("evidence_id", 1), ("fingerprint", 0), ("state", 0)],
             "NoteAsset": [("asset_id", 1), ("caption", 0), ("path", 0)]}
    lines = [f'graph [ranksep=0.35, nodesep=0.18];',
             f'node [shape=box, style=filled, fillcolor="{TEAL}", color="{TEAL_S}", penwidth=1.4, fontsize=12];',
             f'edge [arrowhead=none];']
    for e in ents:
        lines.append(f'{e} [label=<<B>{e}</B>>];')
    for r, a, b, total in rels:
        lines.append(f'r_{r} [shape=diamond, fillcolor="{AMBER}", color="{AMBER_S}", label=<<I>{r}</I>>, margin="0.02,0.02", fontsize=11];')
        lines.append(f'{a} -> r_{r} [dir=forward, arrowhead=normal, arrowtail=none, dir=back, arrowsize=0.7];')
        lines.append(f'r_{r} -> {b} [{"color=" + chr(34) + "#485060:white:#485060" + chr(34) if total else ""}];')
    for e, al in attrs.items():
        for n, key in al:
            nm = f'a_{e}_{n}'
            lab = f'<<U>{n}</U>>' if key else f'"{n}"'
            lines.append(f'{nm} [shape=ellipse, style=filled, fillcolor=white, color="{GREY_S}", fontsize=10.5, '
                         f'margin="0.04,0.02", label={lab}];')
            lines.append(f'{e} -> {nm} [color="{GREY_S}"];')
    return render("er-chen", "\n  ".join(lines), engine="dot")


def cls(name, title, stereo, attrs, ops, fill, stroke):
    st = f'<FONT POINT-SIZE="10.5">«{esc(stereo)}»</FONT><BR/>' if stereo else ""
    a = "<BR/>".join(esc(x) for x in attrs) or " "
    o = "<BR/>".join(esc(x) for x in ops) or " "
    return (f'{name} [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="1" COLOR="{stroke}" BGCOLOR="{fill}" '
            f'CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">'
            f'<TR><TD>{st}<B>{esc(title)}</B></TD></TR>'
            f'<TR><TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="white"><FONT POINT-SIZE="10.5">{a}</FONT></TD></TR>'
            f'<TR><TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="white"><FONT POINT-SIZE="10.5">{o}</FONT></TD></TR></TABLE>>];')


def class_diagram():
    return render("class", f'''
  graph [ranksep=0.5, nodesep=0.3];
  {cls("ctl", "CaptureSessionController", "singleton", ["- session: SessionEntity", "- revision: Long", "- queue: ArrayDeque<Chunk>"],
       ["+ start(mode, policy): SessionId", "+ captureNow()", "+ retune(interval, threshold)", "+ stop(): NoteId"], BLUE, BLUE_S)}
  {cls("rec", "PcmAudioChunkRecorder", "", ["- sampleRate = 16000", "- overlapMs = 2000"], ["+ start(): Flow<Chunk>", "+ stop()"], TEAL, TEAL_S)}
  {cls("fcd", "FrameChangeDetector", "", ["- baseline: 64 × 64 luminance", "- settleRatio = 0.45"],
       ["+ evaluate(jpeg, t): Decision", "+ forceNextCapture()"], RED, RED_S)}
  {cls("spt", "SpeechPaceTracker", "", ["- window: last 5 chunks"], ["+ observe(text, ms): Int", "+ suggest(...): Suggestion?"], TEAL, TEAL_S)}
  {cls("asm", "NoteDeltaAssembler", "", ["- maxContextChars: Int", "- baseHash: String"],
       ["+ buildRequest(evidence): Request", "+ apply(delta, rev): Result"], GREEN, GREEN_S)}
  {cls("cli", "AiClient", "interface", [], ["+ transcribe(chunk): Transcript", "+ extractBoard(jpeg): Board",
       "+ compose(request): Delta", "+ verify(note): Findings"], VIOLET, VIOLET_S)}
  {cls("repo", "NoteRepository", "", ["- db: VoxBoxDatabase"], ["+ appendBlock(...): Long", "+ addAsset(...)",
       "+ rename(id, title)", "+ delete(id)", "+ move(id, folderId)"], BLUE, BLUE_S)}
  {cls("db", "VoxBoxDatabase", "RoomDatabase", [], ["+ noteDao()", "+ sessionDao()", "+ assetDao()"], BLUE, BLUE_S)}
  {cls("ovl", "TranscriptOverlap", "object", ["- MIN_WORDS = 3"], ["+ trimRepeatedPrefix(a, b)"], TEAL, TEAL_S)}
  {cls("agg", "SpeakerAggregator", "object", ["- DOMINANT = 0.58", "- MARGIN = 0.15"], ["+ dominant(segs): SpeakerId?"], TEAL, TEAL_S)}
  {cls("rfp", "ReviewFlagParser", "object", [], ["+ parse(md): List<ReviewFlag>", "+ strip(md): String"], AMBER, AMBER_S)}
  graph [nodesep=0.22, ranksep=0.55];
  {{rank=same; ctl; cli}}
  {{rank=same; rec; fcd; spt}}
  {{rank=same; asm; repo; rfp}}
  {{rank=same; ovl; agg; db}}
  rec -> asm [style=invis]; asm -> ovl [style=invis]; fcd -> repo [style=invis]; spt -> rfp [style=invis]; repo -> db [style=invis];
  edge [arrowtail=diamond, dir=back];
  ctl -> rec [label="records"]; ctl -> fcd [label="filters frames"]; ctl -> spt [label="adapts from"];
  ctl -> asm [label="composes", constraint=false];
  edge [arrowtail=none, dir=forward, style=dashed, arrowhead=vee];
  ctl -> cli [label="calls"]; asm -> repo [label="persists via"]; repo -> db [label="«use»"];
  rec -> ovl [label="«use»", constraint=false]; rec -> agg [label="«use»", constraint=false]; cli -> rfp [label="findings
parsed by", constraint=false];
''')


def navigation():
    def scr(n, t, s, f, st):
        return f'{n} [fillcolor="{f}", color="{st}", label={lbl(t, s)}];'
    subs = ["Unrecovered audio", "Connection & models", "Appearance", "Export defaults", "Privacy & storage", "About & evidence", "Debug log (temporary)"]
    rows = "".join(f'<TR><TD ALIGN="LEFT" BGCOLOR="white" COLOR="{AMBER_S}">{esc(x)}</TD></TR>' for x in subs)
    sub_nodes = (f'subs [shape=plaintext, style="", margin=0, label=<<TABLE BORDER="1" COLOR="{AMBER_S}" BGCOLOR="{AMBER}" '
                 f'CELLSPACING="3" CELLPADDING="3"><TR><TD><B>Settings sub-pages</B></TD></TR>{rows}</TABLE>>];')
    sub_edges = "set -> subs;"
    return render("navigation", f'''
  graph [ranksep=0.4, nodesep=0.3];
  {scr("onb", "Onboarding", "first launch only", GREY, GREY_S)}
  {scr("home", "Home", "resume, recent notes", VIOLET, VIOLET_S)}
  {scr("setup", "Capture setup", "mode, syllabus, policy", TEAL, TEAL_S)}
  {scr("live", "Live session", "timer, preview, tuning", TEAL, TEAL_S)}
  {scr("lib", "Library", "folders, tags, search", BLUE, BLUE_S)}
  {scr("reader", "Note reader", "Markdown, flags, assets", BLUE, BLUE_S)}
  {scr("editor", "Note editor", "formatting, tags", BLUE, BLUE_S)}
  {scr("set", "Settings", "grouped sub-pages", AMBER, AMBER_S)}
  {scr("fold", "Folder browser", "nested, breadcrumb", BLUE, BLUE_S)}
  {scr("lightbox", "Asset lightbox", "pinch and slider zoom", BLUE, BLUE_S)}
  {scr("summ", "Session summary", "kept, skipped, cost", TEAL, TEAL_S)}
  {scr("share", "Share sheet", "system, ZIP + Markdown", GREY, GREY_S)}
  {sub_nodes}
  onb -> home [label="accepted"];
  home -> setup; home -> lib; home -> set;
  setup -> live [label="start"]; live -> summ;
  live -> reader [style=dashed, label="finish:\\nback stack cleared"];
  lib -> fold; lib -> reader [label="open"];
  reader -> editor [label="edit"]; reader -> lightbox; reader -> share [label="export"];
  {sub_edges}
''')


def usecase():
    def uc(n, t, s, f, st):
        lab = f'<<B>{esc(t)}</B>' + (f'<BR/><FONT POINT-SIZE="10.5">{esc(s)}</FONT>' if s else '') + '>'
        return f'{n} [shape=ellipse, fillcolor="{f}", color="{st}", style=filled, label={lab}, margin="0.05,0.02"];'
    def actor(n, t, s):
        return (f'{n} [shape=plaintext, style="", label=<<TABLE BORDER="0" CELLPADDING="1"><TR><TD><FONT POINT-SIZE="22">&#x1F9CD;</FONT>'
                f'</TD></TR><TR><TD><B>{esc(t)}</B></TD></TR><TR><TD><FONT POINT-SIZE="10.5">{esc(s)}</FONT></TD></TR></TABLE>>];')
    groups = [
        ("Preparation", VIOLET, VIOLET_S, [("syl", "Import syllabus", "PDF, image or text"), ("mode", "Choose capture mode", "audio or board"),
                                         ("pol", "Set note policy", "concise or detailed")]),
        ("Capture", TEAL, TEAL_S, [("run", "Run a live session", ""), ("manual", "Capture a frame now", "manual override"),
                                  ("tune", "Tune while running", "interval, sensitivity"), ("recover", "Recover retained audio", "after a failure")]),
        ("Automatic behaviour", GREEN, GREEN_S, [("trans", "Transcribe speech", ""), ("detect", "Detect board change", "on device"),
                                               ("extract", "Extract board content", "text, equations"), ("append", "Append note delta", "revision guarded"),
                                               ("adapt", "Adapt sampling rate", "from speech pace"), ("verify", "Verify against evidence", "fact check")]),
        ("After the lecture", AMBER, AMBER_S, [("read", "Read the note", "rendered Markdown"), ("flag", "Resolve a review flag", ""),
                                              ("folder", "Organise and tag", "folders, revise by tag"), ("rename", "Rename or delete", "confirmed"),
                                              ("export", "Export and share", "ZIP with assets")]),
    ]
    out = []
    for i, (g, f, st, ucs) in enumerate(groups):
        out.append(f'subgraph cluster_{i} {{ label=<<B>{g}</B>>; style="rounded,dashed"; color="{st}"; fontsize=12;')
        out.extend("  " + uc(n, t, s, f, st) for n, t, s in ucs)
        out.append("}")
    return render("usecase", f'''
  graph [rankdir=LR, ranksep=0.5, nodesep=0.12];
  {actor("stu", "Student", "primary actor")}
  {actor("lec", "Lecturer", "passive source")}
  {actor("proxy", "AI proxy", "supporting actor")}
  {chr(10).join(out)}
  {{rank=same; stu; lec}}
  {{rank=same; syl; mode; pol; run; manual; tune; recover}}
  {{rank=same; trans; detect; extract; append; adapt; verify; read; flag; folder; rename; export}}
  stu -> run [style=invis]; run -> trans [style=invis]; trans -> proxy [style=invis];
  edge [arrowhead=none, constraint=false];
  stu -> syl; stu -> mode; stu -> pol; stu -> run; stu -> read; stu -> folder; stu -> rename; stu -> flag;
  lec -> run [style=dashed];
  edge [style=dashed, arrowhead=vee, fontsize=10.5];
  run -> trans [label="«include»"]; run -> detect [label="«include»"]; detect -> extract [label="«include»"];
  extract -> append [label="«include»"]; trans -> append [label="«include»"]; run -> adapt [label="«include»"];
  verify -> run [label="«extend»"]; verify -> flag [label="«include»"];
  manual -> run [label="«extend»"]; tune -> run [label="«extend»"]; recover -> run [label="«extend»"];
  export -> read [label="«extend»"];
  edge [style=solid, arrowhead=none];
  trans -> proxy; extract -> proxy; append -> proxy; verify -> proxy;
''')


if __name__ == "__main__":
    import sys
    want = sys.argv[1:]
    for fn in (context, dfd1, dfd2, architecture, component, deployment, security, er_chen, class_diagram, navigation, usecase):
        if not want or fn.__name__ in want:
            fn()
