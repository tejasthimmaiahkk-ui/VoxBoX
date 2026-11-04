// IA 2 project screening deck: the department's required sections, in order, in 12 slides.
// Introduction, Objectives, ER Diagram, DFD, Module Description (working code), Conclusion,
// Future Enhancements.
//
// The deck starts bright and ends dark. Slides 1-6 (problem and design) use the light theme and
// the app's Light-mode screenshots; slides 7-12 (the working system) use the dark theme and the
// app's Dark-mode screenshots. Run: animate.ps1 -Deck <output> -Feature 7:3896 — a reveal through
// black marks the switch at slide 7, and every other slide fades.
const pptxgen = require("pptxgenjs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT = path.join(ROOT, "outputs", "VoxBox_IA2_Screening.pptx");
const img = (p) => path.join(ROOT, p);

const H = "Cambria";
const B = "Calibri";
const MONO = "Courier New";

// One palette per half: the same hues (board green, teal, amber) with lightness inverted.
const LIGHT = {
  dark: false, bg: "FFFFFF", title: "12352F", text: "1B2B28", muted: "5B6E69",
  card: "EEF4F2", cardText: "1B2B28", hilite: "DCEBE6", hiliteText: "12352F",
  accent: "2F8F7E", tag: "2F8F7E", warm: "B36F12", badge: "12352F", badgeText: "FFFFFF",
  codeBg: "F2F6F5", codeText: "1B2B28", frame: "DCEBE6",
};
const DARK = {
  dark: true, bg: "12352F", title: "FFFFFF", text: "E6F0ED", muted: "A9C3BC",
  card: "1E4D44", cardText: "E6F0ED", hilite: "0E2925", hiliteText: "FFFFFF",
  accent: "7FD1BE", tag: "E8A33D", warm: "E8A33D", badge: "E8A33D", badgeText: "12352F",
  codeBg: "0B1F1B", codeText: "D7E8E3", frame: "0E2925",
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "VoxBox — IA 2 Project Screening";
pres.author = "Thimmaiah K K";
pres.theme = { headFontFace: H, bodyFontFace: B };

function slide(T) {
  const s = pres.addSlide();
  s.background = { color: T.bg };
  return s;
}
// The title is always the first shape on a slide: animate.ps1 keeps it static.
function title(s, T, text) {
  s.addText(text, { x: 0.5, y: 0.5, w: 9, h: 0.65, fontFace: H, fontSize: 28, bold: true, color: T.title, margin: 0, isTextBox: true });
}
function tag(s, T, text) {
  s.addText(text.toUpperCase(), { x: 0.5, y: 0.22, w: 7, h: 0.3, fontFace: B, fontSize: 11, bold: true, charSpacing: 3, color: T.tag, margin: 0, isTextBox: true });
}
function card(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.1, fill: { color: fill }, line: { color: fill },
    shadow: { type: "outer", color: "000000", opacity: 0.14, blur: 6, offset: 2, angle: 90 },
  });
}
function badge(s, T, x, y, label, size = 0.45) {
  s.addShape(pres.shapes.OVAL, { x, y, w: size, h: size, fill: { color: T.badge }, line: { color: T.badge } });
  s.addText(label, { x, y, w: size, h: size, fontFace: H, fontSize: 15, bold: true, color: T.badgeText, align: "center", valign: "middle", margin: 0, isTextBox: true });
}
function bullets(s, T, items, opts) {
  s.addText(
    items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 8 } })),
    { fontFace: B, fontSize: 15, color: T.text, valign: "top", margin: 0.05, isTextBox: true, ...opts },
  );
}
function caption(s, T, x, y, w, text) {
  s.addText(text, { x, y, w, h: 0.3, fontFace: B, fontSize: 11, italic: true, color: T.muted, align: "center", margin: 0, isTextBox: true });
}
function phone(s, T, file, x, y, h, cap) {
  const w = h * 720 / 1640;
  s.addImage({ path: img(file), x, y, w, h, altText: cap });
  caption(s, T, x - 0.6, y + h + 0.05, w + 1.2, cap);
}
function code(s, T, x, y, w, h, file, lines) {
  card(s, x, y, w, h, T.codeBg);
  s.addText(file, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: 0.3, fontFace: B, fontSize: 11, italic: true, color: T.warm, margin: 0, isTextBox: true });
  s.addText(lines.join("\n"), { x: x + 0.2, y: y + 0.45, w: w - 0.4, h: h - 0.6, fontFace: MONO, fontSize: 11, color: T.codeText, valign: "top", margin: 0, isTextBox: true });
}
function grid(s, T, items, { cols, top, numbered = false, hiliteIndex = -1 }) {
  const cardW = cols === 3 ? 2.85 : 4.4;
  const stepX = cols === 3 ? 3.05 : 4.6;
  const cardH = 1.75;
  items.forEach(([h, b], i) => {
    const x = 0.5 + (i % cols) * stepX;
    const y = top + Math.floor(i / cols) * 1.95;
    const hi = i === hiliteIndex;
    card(s, x, y, cardW, cardH, hi ? T.hilite : T.card);
    const hx = numbered ? x + 0.8 : x + 0.2;
    if (numbered) badge(s, T, x + 0.2, y + 0.2, String(i + 1));
    s.addText(h, { x: hx, y: y + 0.2, w: cardW - (hx - x) - 0.15, h: 0.45, fontFace: H, fontSize: cols === 3 ? 15 : 17, bold: true, color: hi ? T.warm : (T.dark ? T.warm : T.accent), valign: "middle", margin: 0, isTextBox: true });
    s.addText(b, { x: x + 0.2, y: y + 0.78, w: cardW - 0.4, h: cardH - 0.88, fontFace: B, fontSize: 13, color: hi ? T.hiliteText : T.cardText, valign: "top", margin: 0, isTextBox: true });
  });
}
function diagramSlide(T, section, heading, file, aspect, cap, notes) {
  const s = slide(T);
  title(s, T, heading);
  tag(s, T, section);
  const maxW = 9, maxH = 3.7;
  let w = maxW, h = w / aspect;
  if (h > maxH) { h = maxH; w = h * aspect; }
  card(s, (10 - w) / 2 - 0.1, 1.3, w + 0.2, h + 0.2, "FFFFFF");
  s.addImage({ path: img(file), x: (10 - w) / 2, y: 1.4, w, h, altText: heading });
  s.addText(cap, { x: 0.5, y: 5.1, w: 9, h: 0.35, fontFace: B, fontSize: 12, italic: true, color: T.muted, align: "center", margin: 0, isTextBox: true });
  s.addNotes(notes);
}

// ============================ LIGHT HALF: the problem and the design ============================

// 1 — Title
{
  const T = LIGHT;
  const s = slide(T);
  s.addText("VoxBox", { x: 0.6, y: 1.15, w: 6.8, h: 1.1, fontFace: H, fontSize: 58, bold: true, color: T.title, margin: 0, isTextBox: true });
  s.addText("IA 2 PROJECT SCREENING", { x: 0.6, y: 0.7, w: 6, h: 0.35, fontFace: B, fontSize: 13, bold: true, charSpacing: 3, color: T.accent, margin: 0, isTextBox: true });
  s.addText("An Intelligent Multimodal System for Continuous Lecture Note Generation Using Voice and Visual Content", {
    x: 0.6, y: 2.3, w: 6.8, h: 0.9, fontFace: B, fontSize: 17, italic: true, color: T.muted, margin: 0, isTextBox: true,
  });
  s.addText([
    { text: "Thimmaiah K K", options: { bold: true, breakLine: true } },
    { text: "V Semester BCA  ·  Guide: Jyothiba Salunkhe, Assistant Professor", options: { breakLine: true } },
    { text: "Department of Computer Applications, St. Francis College, Koramangala" },
  ], { x: 0.6, y: 3.75, w: 6.9, h: 1.0, fontFace: B, fontSize: 13, color: T.text, margin: 0, isTextBox: true });
  card(s, 7.7, 0.38, 2.2, 4.86, T.card);
  s.addImage({ path: img("docs/screenshots/light-live-board.png"), x: 7.82, y: 0.5, w: 1.96, h: 4.46, altText: "VoxBox live session in Light mode" });
  s.addNotes("VoxBox is an Android app that listens to a lecture and watches the board, and writes structured notes while the lecture is still going.");
}

// 2 — Introduction
{
  const T = LIGHT;
  const s = slide(T);
  title(s, T, "A lecture has two channels — notes catch only one");
  tag(s, T, "1 · Introduction");
  bullets(s, T, [
    "The explanation is spoken; definitions, equations and diagrams are on the board.",
    "Writing notes splits a student's attention, and recordings are rarely replayed.",
    "Existing tools capture one channel: recorders keep speech, photos keep the board, AI summaries hide where a statement came from.",
  ], { x: 0.5, y: 1.35, w: 5.6, h: 2.4 });
  card(s, 0.5, 3.85, 5.6, 1.25, T.hilite);
  s.addText([
    { text: "VoxBox ", options: { bold: true, color: T.warm } },
    { text: "captures speech and board together on a phone and writes structured, evidence-traceable notes during the lecture.", options: { color: T.hiliteText } },
  ], { x: 0.7, y: 3.85, w: 5.2, h: 1.25, fontFace: B, fontSize: 15, valign: "middle", margin: 0, isTextBox: true });
  phone(s, T, "docs/screenshots/light-home.png", 6.9, 1.2, 3.9, "Home: Voice or Board capture");
  s.addNotes("Stack: Kotlin and Jetpack Compose, CameraX, AudioRecord, Room database; a Node.js proxy on Render forwards to AI models through OpenRouter.");
}

// 3 — Objectives
{
  const T = LIGHT;
  const s = slide(T);
  title(s, T, "Objectives");
  tag(s, T, "2 · Objectives");
  grid(s, T, [
    ["Continuous capture", "Record speech and board for the whole lecture without losing words at chunk boundaries."],
    ["Live structured notes", "Headings, definitions, equations, examples and diagrams — written while the lecture runs."],
    ["Traceable to evidence", "Every statement can be traced to the transcript or board frame; nothing is invented."],
    ["Real classroom conditions", "Work through noise, uneven speaking pace, movement and a poor network."],
    ["No repetition", "Merge topics the lecturer explains more than once into a single heading."],
    ["Private and economical", "Keep data on the phone, send only what changed, keep AI keys off the device."],
  ], { cols: 3, top: 1.35, numbered: true });
  s.addNotes("These map one-to-one to the modules: capture, note generation, evidence store, robustness features, consolidation, and the proxy.");
}

// 4-6 — ER and DFD, from the high-resolution renders so they stay sharp when zoomed
diagramSlide(LIGHT, "3 · ER Diagram", "Entity-Relationship diagram (Room database)", "docs/diagrams/hires/fig-er-diagram.png", 1780 / 1000,
  "notes · note_blocks · capture_sessions · transcript_segments · visual_evidence · note_assets · folders · syllabi",
  "notes and note_blocks hold what the student reads. capture_sessions is the hub of a live session; transcript_segments and visual_evidence are the evidence, written before any AI step and never rewritten. note_assets holds diagram crops; block_provenance links each block to its evidence.");
diagramSlide(LIGHT, "4 · Data Flow Diagram", "DFD Level 0 — context diagram", "docs/diagrams/hires/fig-context-dfd.png", 1240 / 720,
  "One process, two external actors and two external services; only the project's own proxy holds the AI credential.",
  "The student configures and starts sessions; the lecturer is a passive source through the microphone and camera; the AI provider is reached only through the proxy; notes are exported to a sharing target.");
diagramSlide(LIGHT, "4 · Data Flow Diagram", "DFD Level 1 — processes and data stores", "docs/diagrams/hires/fig-dfd-l1.png", 1560 / 940,
  "Configure → Capture audio / Filter frames → Understand → Compose note delta → Verify → Read and export",
  "Audio is captured at natural pauses; frames are filtered on the phone; only changed frames and transcripts reach the AI; the note is composed as append-only deltas, verified, then read and exported.");

// ============================ DARK HALF: the working system ============================

// 7 — Module overview: the switch, revealed through black by animate.ps1
{
  const T = DARK;
  const s = slide(T);
  title(s, T, "Six modules");
  tag(s, T, "5 · Module Description");
  grid(s, T, [
    ["Audio capture", "AudioRecord, pause-aware chunking, adaptive noise gate, recovery WAV."],
    ["Board capture", "CameraX, on-device change detection, OCR, diagram crops on Capture now."],
    ["Note generation", "Transcription, append-only note deltas, offline-safe retry queue."],
    ["Evidence store", "Room database: transcripts, frames, revisions — never rewritten."],
    ["Reader & library", "Markdown, equations, built-in diagrams, folders, Obsidian export."],
    ["Backend proxy", "Node.js on Render: token, rate limits, schema checks, model fallback."],
  ], { cols: 3, top: 1.35, hiliteIndex: 2 });
  s.addNotes("From here the deck is the working system. The next three slides show the code behind the audio, note generation and reader modules; the demo shows them running.");
}

// 8 — Audio module + code
{
  const T = DARK;
  const s = slide(T);
  title(s, T, "Audio capture: knowing speech from noise");
  tag(s, T, "5 · Module Description");
  bullets(s, T, [
    "16 kHz mono audio, split into 20 ms frames.",
    "Each frame is compared with the room's own noise floor; speech must be about 2× louder.",
    "Chunks are cut at the first natural pause after 16 s (28 s at most), with a 2 s overlap.",
    "Near-silent chunks are never sent — no cost, no lost content.",
  ], { x: 0.5, y: 1.35, w: 4.1, h: 3.9, fontSize: 14 });
  code(s, T, 4.85, 1.35, 4.65, 3.85, "audio/PcmAudioChunkRecorder.kt", [
    "private fun classifyFrame() {",
    "  val rms = frameRms(frame, frameBytes)",
    "  noiseFloor = when {",
    "    noiseFloor < 0 -> rms",
    "    rms < noiseFloor ->",
    "      noiseFloor * 0.7 + rms * 0.3",
    "    else ->",
    "      noiseFloor * 0.999 + rms * 0.001",
    "  }",
    "  if (rms > maxOf(noiseFloor * 2.0, 12.0)) {",
    "    voicedBytes += frameBytes",
    "    quietRunBytes = 0",
    "  } else quietRunBytes += frameBytes",
    "}",
  ]);
  s.addNotes("The floor falls fast to quiet and rises slowly, so a fan or background music does not drag it up to the lecturer's level. A fixed loudness threshold failed in the field test.");
}

// 9 — Note generation + code
{
  const T = DARK;
  const s = slide(T);
  title(s, T, "Note generation: nothing lost on a poor network");
  tag(s, T, "5 · Module Description");
  code(s, T, 0.5, 1.3, 5.1, 2.85, "session/CaptureSessionViewModel.kt (abridged)", [
    "while (true) {",
    "  try { return block() }",
    "  catch (e: Exception) {",
    "    if (!retryable(e) || !mayKeepWaiting())",
    "      throw e",
    "    // wait 0.75 s, 2 s, 4 s … up to 30 s",
    "    delay(offlineBackoffMs(attempt++))",
    "    networkMonitor.awaitOnline(::mayKeepWaiting)",
    "  }",
    "}",
  ]);
  bullets(s, T, [
    "Each chunk is saved before upload and deleted only after a valid AI note update.",
    "Append-only updates are checked against the note's revision and hash; repeated topics merge at Stop.",
  ], { x: 0.5, y: 4.3, w: 5.1, h: 1.1, fontSize: 13 });
  phone(s, T, "docs/screenshots/dark-live-board.png", 6.85, 1.1, 4.0, "Live session in Dark mode");
  s.addNotes("Audio is one ordered queue, so after an outage the note resumes in lecture order. Permanent failures such as an exhausted budget stop immediately instead of retrying.");
}

// 10 — Reader + built-in diagrams + code
{
  const T = DARK;
  const s = slide(T);
  title(s, T, "Reader: notes with built-in diagrams");
  tag(s, T, "5 · Module Description");
  card(s, 0.5, 1.35, 4.4, 3.3, T.frame);
  s.addImage({ path: path.join(__dirname, "diagram_crop.png"), x: 0.65, y: 1.5, w: 4.1, h: 3.07, altText: "Live note with a built-in flow diagram" });
  caption(s, T, 0.5, 4.75, 4.4, "Live note recorded on the phone");
  code(s, T, 5.15, 1.35, 4.35, 1.9, "reader/Markdown.kt", [
    "val diagram = if (language == \"mermaid\")",
    "  parseDiagram(source) else null",
    "blocks += if (diagram != null)",
    "  MdBlock.Diagram(diagram, source)",
    "else MdBlock.Code(source, isMath = false)",
  ]);
  bullets(s, T, [
    "The AI writes a small Mermaid flowchart or chart; the app draws it natively.",
    "Notes render headings, tables and equations, and export to Obsidian.",
  ], { x: 5.15, y: 3.45, w: 4.35, h: 1.8, fontSize: 13 });
  s.addNotes("For a process the AI must include a flowchart; for numbers it may add a chart. Unsupported diagrams fall back to code. Complex figures stay as board photos.");
}

// 11 — Conclusion
{
  const T = DARK;
  const s = slide(T);
  title(s, T, "Conclusion");
  tag(s, T, "6 · Conclusion");
  const stats = [["≈80%", "of lecture points captured in the live re-run (from 40% in run 1)"], ["145 + 47", "Android and backend tests passing"], ["Live", "on a hosted server, tested on an Android 16 phone"]];
  stats.forEach(([n, l], i) => {
    const x = 0.5 + i * 3.05;
    card(s, x, 1.35, 2.85, 1.75, T.card);
    s.addText(n, { x: x + 0.2, y: 1.45, w: 2.45, h: 0.8, fontFace: H, fontSize: 36, bold: true, color: T.accent, margin: 0, isTextBox: true });
    s.addText(l, { x: x + 0.2, y: 2.25, w: 2.45, h: 0.8, fontFace: B, fontSize: 13, color: T.cardText, valign: "top", margin: 0, isTextBox: true });
  });
  card(s, 0.5, 3.35, 9, 1.75, T.hilite);
  s.addText([
    { text: "VoxBox works end to end: ", options: { bold: true, color: T.warm } },
    { text: "it captures speech and board, keeps the evidence, writes structured notes live, survives noise and network loss, and draws simple diagrams itself. It claims only what its evidence supports.", options: { color: T.hiliteText } },
  ], { x: 0.8, y: 3.35, w: 8.4, h: 1.75, fontFace: B, fontSize: 16, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Tested against a real lecture video with noise, movement, rotation and a network outage, using the video's captions as ground truth.");
}

// 12 — Future enhancements
{
  const T = DARK;
  const s = slide(T);
  title(s, T, "Future enhancements");
  tag(s, T, "7 · Future Enhancements");
  grid(s, T, [
    ["90% coverage", "A second pass over the full transcript at the end of a session to recover missed facts."],
    ["Automatic board framing", "Detect the board or projector and follow it without the student aiming the phone."],
    ["Offline transcription", "On-device speech recognition as a fallback for long outages."],
    ["Lecturer tracking", "Follow the lecturer's voice across the whole session, not chunk by chunk."],
  ], { cols: 2, top: 1.35, numbered: true });
  s.addNotes("Then: thank you, and move to the live demo.");
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote " + f));
