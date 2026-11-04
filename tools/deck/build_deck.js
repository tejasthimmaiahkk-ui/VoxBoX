// Builds the VoxBox poster presentation: the poster's story, then what the current version adds.
const pptxgen = require("pptxgenjs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT = path.join(ROOT, "outputs", "VoxBox_Presentation.pptx");

// Ink-and-chalkboard palette: deep board green dominates, chalk white text, amber highlight.
const INK = "12352F";      // board green (dominant, dark slides)
const INK2 = "1E4D44";     // card on dark
const PAPER = "FFFFFF";
const MIST = "EEF4F2";     // light card tint
const TEXT = "1B2B28";
const MUTED = "5B6E69";
const AMBER = "E8A33D";    // accent
const TEAL = "2F8F7E";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "VoxBox";
pres.author = "Thimmaiah K K";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

const H = "Cambria";
const B = "Calibri";

function title(slide, text, dark = false) {
  slide.addText(text, {
    x: 0.5, y: 0.3, w: 9, h: 0.7, fontFace: H, fontSize: 30, bold: true,
    color: dark ? PAPER : INK, margin: 0, isTextBox: true,
  });
}

function card(slide, x, y, w, h, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill },
    shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 },
  });
}

function badge(slide, x, y, label, fill = AMBER, color = INK) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: 0.5, h: 0.5, fill: { color: fill }, line: { color: fill } });
  slide.addText(label, {
    x, y, w: 0.5, h: 0.5, fontFace: H, fontSize: 16, bold: true, color, align: "center",
    valign: "middle", margin: 0, isTextBox: true,
  });
}

function bullets(slide, items, opts) {
  slide.addText(
    items.map((t, i) => ({
      text: t,
      options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 8 },
    })),
    { fontFace: B, fontSize: 15, color: TEXT, valign: "top", margin: 0.05, isTextBox: true, ...opts },
  );
}

// 1 — Title ------------------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: INK };
  s.addText("VoxBox", {
    x: 0.6, y: 1.1, w: 8.8, h: 1.2, fontFace: H, fontSize: 60, bold: true, color: PAPER, margin: 0, isTextBox: true,
  });
  s.addText("An Intelligent Multimodal System for Continuous Lecture Note Generation Using Voice and Visual Content", {
    x: 0.6, y: 2.3, w: 8.4, h: 0.9, fontFace: B, fontSize: 18, italic: true, color: "CFE3DD", margin: 0, isTextBox: true,
  });
  s.addText([
    { text: "Thimmaiah K K", options: { bold: true, breakLine: true } },
    { text: "Student, BCA  ·  Guide: Jyothiba Salunkhe, Assistant Professor, BCA", options: { breakLine: true } },
    { text: "St. Francis College, Koramangala, Bengaluru" },
  ], { x: 0.6, y: 3.7, w: 8.4, h: 1.1, fontFace: B, fontSize: 14, color: PAPER, margin: 0, isTextBox: true });
  s.addShape(pres.shapes.OVAL, { x: 8.3, y: 0.55, w: 1.1, h: 1.1, fill: { color: AMBER }, line: { color: AMBER } });
  s.addText("V", { x: 8.3, y: 0.55, w: 1.1, h: 1.1, fontFace: H, fontSize: 40, bold: true, color: INK, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("VoxBox listens to a lecture and watches the board at the same time, and writes structured notes that stay traceable to what was actually said and shown.");
}

// 2 — The problem ------------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "A lecture has two channels");
  s.addText("Reasoning arrives through speech; definitions, equations and diagrams appear on the board. Handwritten notes split attention between them.", {
    x: 0.5, y: 1.05, w: 9, h: 0.6, fontFace: B, fontSize: 15, color: MUTED, margin: 0, isTextBox: true,
  });
  const cols = [
    ["Transcript tools", "Keep the speech, miss board equations and diagrams."],
    ["Camera tools", "Keep the board, miss the spoken reasoning that gives it meaning."],
    ["AI summarisers", "Hide whether a statement came from speech, the board or the model."],
  ];
  cols.forEach(([h, b], i) => {
    const x = 0.5 + i * 3.05;
    card(s, x, 1.95, 2.8, 2.9, MIST);
    badge(s, x + 0.25, 2.2, String(i + 1), INK, PAPER);
    s.addText(h, { x: x + 0.25, y: 2.85, w: 2.35, h: 0.45, fontFace: H, fontSize: 18, bold: true, color: INK, margin: 0, isTextBox: true });
    s.addText(b, { x: x + 0.25, y: 3.35, w: 2.35, h: 1.3, fontFace: B, fontSize: 15, color: TEXT, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("Existing tools cover only one source. Recorders and transcription keep speech, photos keep the board, and summarisers lose provenance.");
}

// 3 — Research gap and questions ---------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Research gap and questions");
  card(s, 0.5, 1.2, 3.6, 3.7, INK);
  s.addText([
    { text: "The gap", options: { bold: true, fontFace: H, fontSize: 20, color: AMBER, breakLine: true } },
    { text: "No surveyed system combines live two-channel capture on a student's phone with an auditable separation between evidence and generated notes.", options: { fontSize: 16, color: PAPER } },
  ], { x: 0.8, y: 1.45, w: 3.0, h: 3.2, fontFace: B, valign: "top", margin: 0, isTextBox: true });
  const rqs = [
    "Capture speech and board together without losing the final partial segment or sending redundant frames?",
    "Restructure notes freely while the evidence stays intact and traceable?",
    "Which privacy, provenance and recovery controls must precede trust in AI notes?",
    "What must be measured before accuracy claims are made?",
  ];
  rqs.forEach((q, i) => {
    const y = 1.2 + i * 0.95;
    badge(s, 4.5, y + 0.1, `Q${i + 1}`);
    s.addText(q, { x: 5.15, y, w: 4.35, h: 0.8, fontFace: B, fontSize: 14, color: TEXT, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addNotes("Four research questions: capture without loss, traceable restructuring, trust controls, and what has to be measured before claiming accuracy.");
}

// 4 — Survey synthesis -------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "What 16 studies (2022–2025) show");
  const stats = [["1.4%", "of recogniser segments hallucinated during pauses"], ["38%", "of those hallucinations were harmful"]];
  stats.forEach(([n, l], i) => {
    const y = 1.2 + i * 1.75;
    card(s, 0.5, y, 3.2, 1.5, MIST);
    s.addText(n, { x: 0.7, y: y + 0.1, w: 2.8, h: 0.8, fontFace: H, fontSize: 44, bold: true, color: TEAL, margin: 0, isTextBox: true });
    s.addText(l, { x: 0.7, y: y + 0.9, w: 2.8, h: 0.5, fontFace: B, fontSize: 12, color: MUTED, margin: 0, isTextBox: true });
  });
  s.addText("Koenecke et al., 2024", { x: 0.5, y: 4.75, w: 3.2, h: 0.3, fontFace: B, fontSize: 10, italic: true, color: MUTED, margin: 0, isTextBox: true });
  bullets(s, [
    "Lecture datasets and note tools work on recorded presentations and slides — none captures a live classroom from a phone.",
    "Recognisers miss words at segment edges (Radford et al., 2023).",
    "OCR and multimodal models stay weak on handwriting and mathematics.",
    "LLM output contains unsupported statements even when citing sources (Min et al., 2023).",
  ], { x: 4.1, y: 1.2, w: 5.4, h: 2.9 });
  card(s, 4.1, 4.15, 5.4, 0.85, INK);
  s.addText("Design lesson: no single stage should be trusted alone.", {
    x: 4.3, y: 4.15, w: 5.0, h: 0.85, fontFace: H, fontSize: 16, bold: true, color: AMBER, valign: "middle", margin: 0, isTextBox: true,
  });
  s.addNotes("Keep evidence between stages, run deterministic work locally, and keep remote output traceable.");
}

// 5 — Contributions ----------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Contributions");
  const items = [
    ["Structured survey", "Sixteen recent studies on lecture analysis, speech recognition, OCR and grounded text generation."],
    ["Evidence-preserving architecture", "An on-device board filter classifies every frame before any remote request is made."],
    ["Claim-bounded results", "Device-level results with explicit limits, plus an evaluation protocol for what is still unmeasured."],
  ];
  items.forEach(([h, b], i) => {
    const y = 1.2 + i * 1.25;
    card(s, 0.5, y, 9, 1.05, i === 1 ? INK : MIST);
    badge(s, 0.75, y + 0.27, String(i + 1), AMBER, INK);
    s.addText(h, { x: 1.45, y: y + 0.1, w: 7.8, h: 0.4, fontFace: H, fontSize: 18, bold: true, color: i === 1 ? PAPER : INK, margin: 0, isTextBox: true });
    s.addText(b, { x: 1.45, y: y + 0.5, w: 7.8, h: 0.45, fontFace: B, fontSize: 14, color: i === 1 ? "CFE3DD" : TEXT, margin: 0, isTextBox: true });
  });
  s.addNotes("Three contributions: the survey, the architecture, and results that state exactly what they do and do not show.");
}

// 6 — Architecture -----------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Architecture: evidence before interpretation");
  s.addImage({ path: path.join(ROOT, "docs/diagrams/fig-architecture.png"), x: 0.5, y: 1.1, w: 4.4, h: 4.12, altText: "VoxBox layered architecture" });
  bullets(s, [
    "Audio: 16 kHz mono PCM in overlapping chunks; final partial chunk drained on Stop; transcripts stored before the WAV is deleted.",
    "Board: CameraX frames pass an on-device visual gate, ML Kit OCR and a segment state machine.",
    "Evidence store: raw transcripts and board frames are never rewritten; revisions are hash-guarded.",
    "HTTPS proxy holds the AI keys, with bearer token, rate and budget limits and strict schemas.",
  ], { x: 5.2, y: 1.15, w: 4.3, h: 4.0, fontSize: 14 });
  s.addNotes("Design-science method: problem, artefact, device verification, evaluation. Capture workers are independent; the note layer only appends revision-checked updates.");
}

// 7 — Frame classification ---------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Every frame is classified on the phone");
  const rows = [
    ["Duplicate", "discard", "D6E4E0"],
    ["Continuation", "merge into open segment", "D6E4E0"],
    ["New scene", "finalise for extraction", AMBER],
    ["Non-text change", "keep as diagram candidate", "D6E4E0"],
    ["Uncertain", "hold one more frame", "D6E4E0"],
  ];
  rows.forEach(([k, v, fill], i) => {
    const x = 0.5 + i * 1.83;
    card(s, x, 1.3, 1.65, 2.4, fill === AMBER ? INK : MIST);
    s.addText(k, { x: x + 0.1, y: 1.45, w: 1.45, h: 0.8, fontFace: H, fontSize: 16, bold: true, color: fill === AMBER ? AMBER : INK, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText("→", { x: x + 0.1, y: 2.25, w: 1.45, h: 0.4, fontFace: B, fontSize: 20, color: fill === AMBER ? PAPER : TEAL, align: "center", margin: 0, isTextBox: true });
    s.addText(v, { x: x + 0.1, y: 2.7, w: 1.45, h: 0.85, fontFace: B, fontSize: 14, color: fill === AMBER ? PAPER : TEXT, align: "center", valign: "top", margin: 0, isTextBox: true });
  });
  s.addText("Only a finalised segment's best frame triggers a remote extraction request.", {
    x: 0.5, y: 4.1, w: 9, h: 0.6, fontFace: H, fontSize: 18, italic: true, color: INK, margin: 0, isTextBox: true,
  });
  s.addNotes("This is why a two-minute board session produced zero extraction requests while still keeping one representative image.");
}

// 8 — Privacy ----------------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Privacy, provenance and responsible use");
  const items = [
    ["Foreground only", "Capture starts when the student starts it; keys live only on the HTTPS proxy."],
    ["Evidence first", "Raw transcripts and board images are stored before AI interpretation and never rewritten."],
    ["Provenance", "Each statement is marked captured, normalised, corrected or AI-supplemented."],
    ["Hints, not identities", "Speaker labels are hints; notes are revision aids with inspectable evidence."],
  ];
  items.forEach(([h, b], i) => {
    const x = 0.5 + (i % 2) * 4.6;
    const y = 1.2 + Math.floor(i / 2) * 1.9;
    card(s, x, y, 4.4, 1.7, MIST);
    s.addText(h, { x: x + 0.3, y: y + 0.2, w: 3.8, h: 0.45, fontFace: H, fontSize: 18, bold: true, color: TEAL, margin: 0, isTextBox: true });
    s.addText(b, { x: x + 0.3, y: y + 0.7, w: 3.8, h: 0.9, fontFace: B, fontSize: 14, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  });
  s.addNotes("The proxy stores no media and no notes; it only forwards requests in memory.");
}

// 9 — Poster-era results -----------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Device results on the poster");
  const stats = [["193/193", "automated tests passed (mock proxy)"], ["18 → 1", "frames kept in a 2-min board session; 0 extraction requests"], ["66.67%", "of extraction requests avoided on replay"]];
  stats.forEach(([n, l], i) => {
    const x = 0.5 + i * 3.05;
    card(s, x, 1.25, 2.8, 2.2, MIST);
    s.addText(n, { x: x + 0.2, y: 1.45, w: 2.4, h: 0.95, fontFace: H, fontSize: 40, bold: true, color: TEAL, margin: 0, isTextBox: true });
    s.addText(l, { x: x + 0.2, y: 2.45, w: 2.4, h: 0.9, fontFace: B, fontSize: 14, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  });
  card(s, 0.5, 3.8, 9, 1.1, INK);
  s.addText("Not established then: word error rate, classroom accuracy, real cost.", {
    x: 0.8, y: 3.8, w: 8.4, h: 1.1, fontFace: H, fontSize: 18, bold: true, color: AMBER, valign: "middle", margin: 0, isTextBox: true,
  });
  s.addNotes("Verified on a Redmi phone running Android 16 with a mock proxy. The open question was accuracy, which the current version measures.");
}

// 10 — Section divider -------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: INK };
  s.addText("Since the poster", { x: 0.6, y: 1.6, w: 8.8, h: 1.0, fontFace: H, fontSize: 48, bold: true, color: PAPER, margin: 0, isTextBox: true });
  s.addText("Tested on a real lecture, hardened for real classrooms", { x: 0.6, y: 2.7, w: 8.8, h: 0.6, fontFace: B, fontSize: 20, italic: true, color: AMBER, margin: 0, isTextBox: true });
  s.addNotes("Everything that follows was added and measured after the poster was made.");
}

// 11 — What's new ------------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "What the current version adds");
  const items = [
    ["Pause-aware chunks", "Audio is cut at the speaker's pauses (16–28 s), not every 20 s."],
    ["Adaptive noise gate", "Speech is judged against the room's own noise floor; silent chunks are skipped."],
    ["Offline-safe queue", "Evidence stays on the phone and is retried until a valid AI response arrives."],
    ["Topic merge at Stop", "Re-explained topics are merged; merges that drop diagrams are rejected."],
    ["Every fact kept", "Wording may be compressed; numbers, names and examples may not."],
    ["Stable capture", "Zoom no longer resets, rotation no longer ends a session, a backup model handles rate limits."],
  ];
  items.forEach(([h, b], i) => {
    const x = 0.5 + (i % 3) * 3.05;
    const y = 1.15 + Math.floor(i / 3) * 2.0;
    card(s, x, y, 2.85, 1.8, MIST);
    badge(s, x + 0.2, y + 0.2, String(i + 1), INK, PAPER);
    s.addText(h, { x: x + 0.8, y: y + 0.2, w: 1.95, h: 0.5, fontFace: H, fontSize: 15, bold: true, color: INK, valign: "middle", margin: 0, isTextBox: true });
    s.addText(b, { x: x + 0.2, y: y + 0.8, w: 2.5, h: 0.95, fontFace: B, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  });
  s.addNotes("Each of these came from a failure seen in the live test: a fixed loudness floor skipped a whole lecture, rotation ended a session, and the concise prompt dropped facts.");
}

// 12 — Live test -------------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Measured against a real lecture");
  s.addChart(pres.charts.BAR, [{ name: "Coverage", labels: ["First full run", "Re-run segment"], values: [40, 75] }], {
    x: 0.5, y: 1.1, w: 4.6, h: 3.9, barDir: "col", chartColors: ["9FB9B2", TEAL],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0"%"', dataLabelFontSize: 14, dataLabelColor: TEXT,
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    valAxisMaxVal: 100, valAxisMinVal: 0, valAxisLabelColor: MUTED, catAxisLabelColor: TEXT, catAxisLabelFontSize: 13,
    valGridLine: { color: "E3ECE9", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Lecture points covered (%)", titleFontSize: 14, titleColor: INK, titleFontFace: "+mj-lt",
  });
  bullets(s, [
    "Crash Course Nuclear Physics (10:24) played from a laptop; captions used as ground truth.",
    "Noise, movement, rotation, zoom and a one-minute network outage during the run.",
    "Re-run segment: 9 of 12 points captured, about 75–80% — at the relaxed bar, short of the 90% target.",
    "Answers RQ4: accuracy is now measured, not assumed.",
  ], { x: 5.4, y: 1.2, w: 4.1, h: 3.8, fontSize: 14 });
  s.addNotes("The first run failed at about 40%. The fixes came from that run: relative speech detection, a prompt that keeps every fact, rotation handling and topic merging.");
}

// 13 — Built-in diagrams -----------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: PAPER };
  title(s, "Built-in diagrams, drawn on the phone");
  bullets(s, [
    "For a process or a trend, the AI writes a small Mermaid flowchart or chart.",
    "The app draws it natively — offline, in the app theme — and Obsidian renders the same text on export.",
    "Confirmed live: parent nucleus → emits alpha particle → daughter nucleus.",
    "Board photos are now taken on Capture now, and pieces of one drawing are joined into a single crop.",
  ], { x: 0.5, y: 1.2, w: 4.7, h: 3.8, fontSize: 15 });
  // Cropped to the note and its diagram; the full screenshot is mostly empty screen.
  card(s, 5.45, 1.25, 4.05, 3.2, INK);
  s.addImage({ path: path.join(__dirname, "diagram_crop.png"), x: 5.6, y: 1.4, w: 3.75, h: 2.81, altText: "Live note with a built-in flow diagram" });
  s.addText("Live note 12, recorded on the device", { x: 5.45, y: 4.55, w: 4.05, h: 0.35, fontFace: B, fontSize: 11, italic: true, color: MUTED, align: "center", margin: 0, isTextBox: true });
  s.addNotes("This screenshot is a live note from the device: the hosted model added the flowchart and the phone drew it.");
}

// 14 — Conclusion ------------------------------------------------------------------------------
{
  const s = pres.addSlide();
  s.background = { color: INK };
  title(s, "Conclusion and next steps", true);
  s.addText("VoxBox keeps the evidence its notes derive from: visible capture, on-device filtering, immutable evidence and revision-guarded generation.", {
    x: 0.5, y: 1.15, w: 9, h: 0.9, fontFace: B, fontSize: 17, color: "CFE3DD", margin: 0, isTextBox: true,
  });
  const next = [["90% coverage", "A second pass over the full transcript"], ["Offline, end to end", "Confirm recovery on the device"], ["Board framing", "Find and follow the board automatically"]];
  next.forEach(([h, b], i) => {
    const x = 0.5 + i * 3.05;
    card(s, x, 2.35, 2.8, 1.5, INK2);
    s.addText(h, { x: x + 0.2, y: 2.5, w: 2.4, h: 0.5, fontFace: H, fontSize: 17, bold: true, color: AMBER, margin: 0, isTextBox: true });
    s.addText(b, { x: x + 0.2, y: 3.05, w: 2.4, h: 0.7, fontFace: B, fontSize: 14, color: PAPER, valign: "top", margin: 0, isTextBox: true });
  });
  s.addText("The system should claim only what its evidence supports.", {
    x: 0.5, y: 4.3, w: 9, h: 0.6, fontFace: H, fontSize: 20, italic: true, bold: true, color: PAPER, margin: 0, isTextBox: true,
  });
  s.addNotes("Close on the principle, then invite questions.");
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote " + f));
