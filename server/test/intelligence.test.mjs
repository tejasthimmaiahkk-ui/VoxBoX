import test from "node:test";
import assert from "node:assert/strict";
import {
  applyFactCheck,
  detectExamCues,
  ensureImpCallout,
  searchCommonsDiagrams,
  withoutKnowledgeCallouts,
} from "../intelligence.mjs";
import { groundingRatio } from "../server.mjs";

const seg = (id, text) => ({ id, speakerId: "A", startMs: 0, endMs: 1_000, text });

test("exam cues: marks, exam phrasing and code-mixed forms are detected", () => {
  const cues = detectExamCues([
    seg("s1", "This derivation will come for 5 marks, so write it properly."),
    seg("s2", "Very important for the exam: the three laws of motion."),
    seg("s3", "Note this down, the formula for kinetic energy."),
    seg("s4", "Ye topic important hai, exam mein zaroor aayega."),
    seg("s5", "So the cell divides into two daughter cells."),
  ]);
  assert.deepEqual(cues.map((cue) => cue.evidenceId), ["s1", "s2", "s3", "s4"]);
  assert.equal(cues[0].marks, 5);
  assert.equal(detectExamCues([seg("x", "It can be asked for ten marks question")])[0].marks, 10);
});

test("exam cues: negated importance is not a cue", () => {
  assert.equal(detectExamCues([seg("n1", "This part is not important for the exam, just background.")]).length, 0);
  assert.equal(detectExamCues([seg("n2", "This won't come in the exam.")]).length, 0);
});

test("IMP fallback wraps the first topic when the model ignored a cue", () => {
  const cues = [{ evidenceId: "s1", phrase: "5 marks", marks: 5 }];
  const out = ensureImpCallout("## Newton's second law\n- $F = ma$\n\n---\n\n## Next", cues);
  assert.match(out, /^> \[!important\] IMP · 5 marks\n> ## Newton's second law\n> - \$F = ma\$/);
  assert.match(out, /---\n\n## Next$/);
  // Already marked, or no cue: untouched.
  const marked = "> [!important] IMP\n> x";
  assert.equal(ensureImpCallout(marked, []), marked);
  // Marks the model dropped are restored from the detected cue.
  assert.equal(ensureImpCallout(marked, cues), "> [!important] IMP · 5 marks\n> x");
  assert.equal(ensureImpCallout("plain", []), "plain");
  // A diagram must never be wrapped into a quote.
  const fenced = "```mermaid\nflowchart TD\n A-->B\n```";
  assert.equal(ensureImpCallout(fenced, cues), fenced);
});

test("AI clarification and correction callouts do not count against evidence grounding", () => {
  const request = { transcriptSegments: [seg("s1", "Photosynthesis makes glucose using sunlight, water and carbon dioxide in chloroplasts")], boardEvidence: null };
  const delta = "Photosynthesis makes glucose from sunlight, water and carbon dioxide inside chloroplasts.\n\n" +
    "> [!tip] AI clarification\n> Thylakoid membranes host light-dependent reactions; stroma hosts Calvin cycle fixation producing triose phosphates.";
  assert.ok(withoutKnowledgeCallouts(delta).includes("Photosynthesis"));
  assert.ok(!withoutKnowledgeCallouts(delta).includes("Thylakoid"));
  assert.ok(groundingRatio(delta, request) > 0.6);
});

test("fact check: confident findings become labelled callouts; weak ones are ignored", () => {
  const { markdown, accepted } = applyFactCheck("- The speed of light is $3 \\times 10^5$ m/s.", [
    { claim: "The speed of light is 3 × 10^5 m/s", correct: "about 3 × 10^8 m/s", explanation: "c ≈ 299,792,458 m/s.", confidence: 0.95 },
    { claim: "something vague", correct: "maybe", explanation: "", confidence: 0.4 },
  ]);
  assert.equal(accepted.length, 1);
  assert.match(markdown, /> \[!warning\] Fact check\n> - \*\*Said:\*\* The speed of light is 3 × 10\^5 m\/s\n> - \*\*Correct:\*\* about 3 × 10\^8 m\/s/);
  assert.ok(markdown.startsWith("- The speed of light"), "the lecturer's claim is kept");
});

test("fact check: a correction the note model already made is not duplicated", () => {
  const note = "- Water boils at 90 °C.\n\n> [!warning] Correction\n> At sea level water boils at 100 °C.";
  const { accepted } = applyFactCheck(note, [
    { claim: "Water boils at 90 °C", correct: "At sea level water boils at 100 °C", explanation: "", confidence: 0.9 },
  ]);
  assert.equal(accepted.length, 0);
});

test("commons search maps API pages to attributed candidates", async () => {
  let seenUrl = "";
  let seenAgent = "";
  const fetchImpl = async (url, init) => {
    seenUrl = String(url);
    seenAgent = init.headers["User-Agent"];
    return new Response(JSON.stringify({
      query: { pages: {
        "2": { index: 2, title: "File:Neuron.svg", imageinfo: [{ thumburl: "https://upload.wikimedia.org/a.png", descriptionurl: "https://commons.wikimedia.org/wiki/File:Neuron.svg",
          extmetadata: { Artist: { value: "<a href='x'>Jane Doe</a>" }, LicenseShortName: { value: "CC BY-SA 4.0" }, LicenseUrl: { value: "https://creativecommons.org/licenses/by-sa/4.0" } } }] },
        "1": { index: 1, title: "File:Other.png", imageinfo: [{ thumburl: "https://upload.wikimedia.org/b.png", extmetadata: {} }] },
      } },
    }), { status: 200, headers: { "content-type": "application/json" } });
  };
  const found = await searchCommonsDiagrams("neuron structure", { fetchImpl });
  assert.match(seenUrl, /gsrsearch=neuron\+structure/);
  assert.ok(!/@/.test(seenAgent), "no personal contact details in the user agent");
  assert.equal(found.length, 2);
  assert.equal(found[0].title, "Other.png");
  assert.equal(found[1].author, "Jane Doe");
  assert.equal(found[1].license, "CC BY-SA 4.0");
});

test("callout bodies written without '>' are folded into the callout", async () => {
  const { normalizeCallouts } = await import("../intelligence.mjs");
  const out = normalizeCallouts("> [!important] IMP · 5 marks\n**Newton**\n$$F=ma$$\n\nAfter.\n\n> [!tip] AI clarification\nMomentum is p = mv.\n\n---\nNext");
  assert.equal(out, "> [!important] IMP · 5 marks\n> **Newton**\n> $$F=ma$$\n\nAfter.\n\n> [!tip] AI clarification\n> Momentum is p = mv.\n\n---\nNext");
  const fence = "> [!important] IMP\n```mermaid\nflowchart TD\n```";
  assert.equal(normalizeCallouts(fence), fence);
});

test("LaTeX commands mangled by JSON escapes are restored", async () => {
  const { repairLatexEscapes } = await import("../intelligence.mjs");
  assert.equal(repairLatexEscapes("$a \times b$, $\frac{1}{2}$, $\u0008eta$, $\rho$"), "$a \times b$, $\frac{1}{2}$, $\beta$, $\rho$");
  assert.equal(repairLatexEscapes("line\r\nnext\tA"), "line\r\nnext\tA");
});

test("diagram match guard: the model must confirm the figure, in English, sharing real labels", async () => {
  const { acceptMatch, isForeignEdition } = await import("../intelligence.mjs");
  const captured = ["7 Application", "6 Presentation", "5 Session", "4 Transport", "3 Network"];
  const good = { bestIndex: 1, confidence: 0.9, candidates: [
    { index: 0, sameFigure: false, labelLanguage: "English", labels: [] },
    { index: 1, sameFigure: true, labelLanguage: "English", labels: ["Application", "Presentation", "Session", "Transport", "Network", "Physical"] },
  ] };
  assert.equal(acceptMatch(good, captured, 2).index, 1);
  // Live failure this guards: 0.95 confidence for an Arabic diagram of a different concept.
  const arabic = { bestIndex: 0, confidence: 0.95, candidates: [{ index: 0, sameFigure: true, labelLanguage: "Arabic", labels: ["طبقة"] }] };
  assert.equal(acceptMatch(arabic, captured, 1).index, -1);
  const unrelated = { bestIndex: 0, confidence: 0.9, candidates: [{ index: 0, sameFigure: true, labelLanguage: "English", labels: ["Router", "Switch"] }] };
  assert.equal(acceptMatch(unrelated, captured, 1).index, -1);
  const unconfirmed = { bestIndex: 0, confidence: 0.9, candidates: [{ index: 0, sameFigure: false, labelLanguage: "English", labels: ["Application", "Session"] }] };
  assert.equal(acceptMatch(unconfirmed, captured, 1).index, -1);
  assert.equal(acceptMatch({ ...good, confidence: 0.5 }, captured, 2).index, -1);
  assert.ok(isForeignEdition("Osi-model-jb-cz.svg"));
  assert.ok(isForeignEdition("OSI correspondence between layers-ar.svg"));
  assert.ok(!isForeignEdition("OSI Model.jpg"));
  assert.ok(!isForeignEdition("Osi-model-jb.svg"));
});

test("IMP markers without a cue in this request are unwrapped back into plain notes", async () => {
  const { stripUnflaggedImp } = await import("../intelligence.mjs");
  const delta = "> [!important] IMP\n> **Newton's third law**\n> Equal and opposite reaction.\n\nNext.";
  assert.equal(stripUnflaggedImp(delta, []), "**Newton's third law**\nEqual and opposite reaction.\n\nNext.");
  assert.equal(stripUnflaggedImp(delta, [{ evidenceId: "s", phrase: "5 marks", marks: 5 }]), delta);
});

test("hedged explanations are detected for an AI clarification", async () => {
  const { detectVagueSegments } = await import("../intelligence.mjs");
  assert.deepEqual(detectVagueSegments([
    seg("v1", "Momentum is basically you know that thing which the moving body has, mass and velocity together, that kind of thing."),
    seg("v2", "Force equals mass times acceleration."),
    seg("v3", "We will see it later."),
  ]), ["v1", "v3"]);
});

test("a correction already in the recent note is not flagged again", () => {
  const recent = "> [!warning] Fact check\n> **Said:** The SI unit of force is the joule.\n> **Correct:** The SI unit of force is the newton.";
  const { accepted } = applyFactCheck("- Unit of force: joule.", [
    { claim: "Unit of force: joule", correct: "The SI unit of force is the newton.", explanation: "", confidence: 0.95 },
  ], recent);
  assert.equal(accepted.length, 0);
});

test("callout tidy: IMP header normalised, unearned clarifications dropped, adjacent callouts separated", async () => {
  const { tidyCallouts } = await import("../intelligence.mjs");
  const cues = [{ evidenceId: "a", phrase: "very important", marks: null }];
  const delta = "> [!important] IMP · very important\n> F = ma\n> [!tip] AI clarification\n> Third law means...\n\nText.";
  assert.equal(tidyCallouts(delta, { cues, vagueIds: [] }), "> [!important] IMP\n> F = ma\n\nText.");
  assert.equal(
    tidyCallouts(delta, { cues, vagueIds: ["v1"] }),
    "> [!important] IMP\n> F = ma\n\n> [!tip] AI clarification\n> Third law means...\n\nText.",
  );
});

test("a very confident direct fix is applied to the note, with the original kept beside it", () => {
  const delta = "- $x' · x' · x' = x$\n- other";
  const { markdown, accepted, autoCorrected } = applyFactCheck(delta, [{
    claim: "x' . x' . x' = x", correct: "x^1 · x^1 · x^1 = x^3", explanation: "Add the exponents.", confidence: 0.96,
    notesText: "$x' · x' · x' = x$", replacement: "$x^1 · x^1 · x^1 = x^3$",
  }]);
  assert.equal(accepted.length, 0);
  assert.equal(autoCorrected.length, 1);
  assert.ok(markdown.startsWith("- $x^1 · x^1 · x^1 = x^3$\n- other"));
  assert.match(markdown, /> \[!note\] Auto-corrected by AI · 96% confident\n> - \*\*Was:\*\* \$x' ·/);
});

test("a confident finding that is not a clean substitution stays a review warning", () => {
  const { markdown, autoCorrected, accepted } = applyFactCheck("- X/5 - 2 = X/2", [{
    claim: "X/5 - 2 = X/2", correct: "This is not an identity.", explanation: "", confidence: 0.95, notesText: "", replacement: "",
  }]);
  assert.equal(autoCorrected.length, 0);
  assert.equal(accepted.length, 1);
  assert.match(markdown, /\[!warning\] Fact check/);
});

test("a delta that rewrites the note from its title is cut back to what is new", async () => {
  const { dedupeDelta } = await import("../intelligence.mjs");
  const recent = "## Basic Algebra\n\n* $a + a = 2a$\n* $a - a = 0$";
  const delta = "# Live note 27\n\n## Basic Algebra\n\n* $a + a = 2a$\n* $a - a = 0$\n* $x^5 \div x^2 = x^3$";
  assert.equal(
    dedupeDelta(delta, { title: "Live note 27", recentMarkdown: recent, outlineMarkdown: "## Basic Algebra" }),
    "## Basic Algebra\n\n* $x^5 \div x^2 = x^3$",
  );
});

test("a worked solution from a silent board is kept; an invented topic is still rejected", () => {
  const request = { transcriptSegments: [], boardEvidence: { summary: "Solving a linear equation", visibleText: ["x + 9 = 12", "x = 12 - 9", "x = 3"], equations: ["x + 9 = 12", "x = 3"], concepts: [], diagramCaptions: [] } };
  const worked = "## Solving a linear equation\n\nTo solve $x + 9 = 12$, subtract 9 from both sides to isolate the variable:\n\n1. $x + 9 - 9 = 12 - 9$\n2. $x = 3$";
  const invented = "## Photosynthesis\n\nChlorophyll in the chloroplasts absorbs sunlight and converts carbon dioxide and water into glucose.";
  assert.ok(groundingRatio(worked, request) > 0.5);
  assert.equal(groundingRatio(invented, request), 0);
});

test("house style: headings, spacing and dividers are enforced", async () => {
  const { formatNoteMarkdown } = await import("../intelligence.mjs");
  const messy = "# Algebra\n**Adding like terms:**\n$x + x = 2x$\nText right after.\n- a\n- b\n## Exponents\n$$\nx^2 x^3 = x^5\n$$\nDone.";
  assert.equal(
    formatNoteMarkdown(messy),
    "## Algebra\n\n### Adding like terms\n\n$x + x = 2x$\nText right after.\n\n- a\n- b\n\n---\n\n## Exponents\n\n$$\nx^2 x^3 = x^5\n$$\n\nDone.",
  );
  // Auto headings off: bold lines stay bold.
  assert.match(formatNoteMarkdown("**Adding like terms:**\ntext", { autoHeadings: false }), /^\*\*Adding like terms:\*\*/);
  // A delta that opens a new topic after earlier notes starts with a divider.
  assert.ok(formatNoteMarkdown("## Next topic\ntext", { continuesNote: true }).startsWith("---\n\n## Next topic"));
  // Fenced blocks are untouched.
  assert.equal(formatNoteMarkdown("```mermaid\nflowchart TD\n# not a heading\n```"), "```mermaid\nflowchart TD\n# not a heading\n```");
});
