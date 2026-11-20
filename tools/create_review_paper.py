"""Build the CONFLUENCE-2026 research/review paper as a Word document.

Every figure in this paper is traceable to a project record:
  New/docs/TEST_RESULTS.md, New/docs/KNOWN_LIMITATIONS.md, New/docs/BOARD_PIPELINE.md,
  New/docs/PROXY_CONTRACT.md, New/server/finalization.mjs and the New/app sources.
Every surveyed paper (all 2022-2025) was checked against its publisher, Crossref or
arXiv record on 8 October 2026. Do not add a row or a number that cannot be traced the
same way. Citations and references follow APA 7th edition (author-date).

Conference rules applied: Times New Roman, 12 pt body, 1.5 line spacing, .docx,
title / author / affiliation / corresponding e-mail, presenting author underlined,
200-250 word abstract, 4-5 keywords, at most 12 pages. Tables and captions use
the conventional smaller sizes (10 pt and 11 pt).
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "VoxBox_CONFLUENCE_2026_Research_Review_Paper_Revised.docx"
FIG1 = ROOT / "outputs" / "paper-figures" / "figure1_architecture.png"
FIG2 = ROOT / "outputs" / "paper-figures" / "figure2_device.png"

FONT = "Times New Roman"
BLACK = RGBColor(0, 0, 0)
TEXT_WIDTH_IN = 6.27  # A4 with 1 in margins

REF_SPACING = 1.0  # APA hanging indent; single-spaced to stay within 12 pages

TITLE = ("An Intelligent Multimodal System for Continuous Lecture Note Generation "
         "Using Voice and Visual Content")


# ----------------------------------------------------------------- helpers
def set_run_font(run, size=None, bold=None, italic=None, underline=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(attr), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if underline is not None:
        run.underline = underline
    run.font.color.rgb = BLACK


def style_fonts(style, size, bold=False, italic=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = BLACK
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in list(fonts.attrib):
        if "Theme" in attr or "theme" in attr:
            del fonts.attrib[attr]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(attr), FONT)


def add_runs(paragraph, text, size=12):
    """Add text with **bold** and *italic* inline markup."""
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            set_run_font(paragraph.add_run(part[2:-2]), size=size, bold=True)
        elif part.startswith("*"):
            set_run_font(paragraph.add_run(part[1:-1]), size=size, italic=True)
        else:
            set_run_font(paragraph.add_run(part), size=size)
    return paragraph


def para(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = keep_next
    return add_runs(p, text)


def heading(doc, text, level=1):
    h = doc.add_heading(level=level)
    add_runs(h, text)
    return h


def labelled(doc, label, text, indent=0.5):
    """Hanging-indent item such as 'RQ1  How can ...'."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = p.paragraph_format
    fmt.left_indent = Inches(indent)
    fmt.first_line_indent = Inches(-indent)
    fmt.space_after = Pt(3)
    fmt.tab_stops.add_tab_stop(Inches(indent))
    set_run_font(p.add_run(label + "\t"), bold=True)
    add_runs(p, text)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    return add_runs(p, text)


def caption(doc, label, text, before=6, after=8, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt = p.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = 1.0
    fmt.keep_with_next = keep_next
    set_run_font(p.add_run(label + " "), size=11, bold=True)
    set_run_font(p.add_run(text), size=11)
    return p


def figure(doc, path, width_in, label, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width_in))
    caption(doc, label, text, before=4, after=10)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def table_borders(table, color="000000", size="4"):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def table_layout(table, widths_in):
    tbl_pr = table._tbl.tblPr
    total = int(sum(widths_in) * 1440)
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    margins = OxmlElement("w:tblCellMar")
    for side, val in (("top", 45), ("bottom", 45), ("left", 85), ("right", 85)):
        el = OxmlElement("w:" + side)
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        margins.append(el)
    tbl_pr.append(margins)
    grid = table._tbl.tblGrid
    for col, w in zip(grid.findall(qn("w:gridCol")), widths_in):
        col.set(qn("w:w"), str(int(w * 1440)))


def cell_text(cell, text, width_in, size=10, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.width = Inches(width_in)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    lines = text.split("\n")
    cell.text = ""
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.alignment = align
        fmt = p.paragraph_format
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(0)
        fmt.line_spacing = 1.0
        if bold:
            set_run_font(p.add_run(line), size=size, bold=True)
        else:
            add_runs(p, line, size=size)


def row_flags(row, header=False, allow_split=False):
    tr_pr = row._tr.get_or_add_trPr()
    if not allow_split:
        tr_pr.append(OxmlElement("w:cantSplit"))
    if header:
        th = OxmlElement("w:tblHeader")
        tr_pr.append(th)


def data_table(doc, headers, rows, widths, center_cols=(), groups=None, allow_split=False):
    """rows: list of tuples; groups: {row_index: 'group label'} inserted before that row."""
    groups = groups or {}
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table_layout(table, widths)
    table_borders(table)
    for i, h in enumerate(headers):
        c = table.rows[0].cells[i]
        cell_text(c, h, widths[i], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        shade(c, "D9D9D9")
    row_flags(table.rows[0], header=True)
    for r_i, values in enumerate(rows):
        if r_i in groups:
            g = table.add_row()
            merged = g.cells[0].merge(g.cells[-1])
            cell_text(merged, "*" + groups[r_i] + "*", sum(widths), bold=False)
            for run in merged.paragraphs[0].runs:
                run.bold = True
            shade(merged, "F2F2F2")
            row_flags(g)
            # keep the group label on the same page as its first row
            merged.paragraphs[0].paragraph_format.keep_with_next = True
        row = table.add_row()
        for c_i, value in enumerate(values):
            align = WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            cell_text(row.cells[c_i], value, widths[c_i], align=align)
        row_flags(row, allow_split=allow_split)
    after = doc.add_paragraph()
    after.paragraph_format.space_after = Pt(2)
    after.paragraph_format.line_spacing = 1.0
    return table


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_font(run, size=10)
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), kind)
            run._element.append(fld)
        else:
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = text
            run._element.append(instr)


def word_count(text):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,%×/-]*", re.sub(r"\*", "", text)))


# ----------------------------------------------------------------- content
ABSTRACT = (
    "Students attending a lecture must follow two channels at once: the lecturer's spoken "
    "explanation and the visual material on the board or screen, such as slides, equations and "
    "diagrams. Voice recorders and transcription tools capture speech but ignore the board, while "
    "photographs preserve the board but lose the explanation that gives it meaning. This paper "
    "presents VoxBox, an Android application that generates structured study notes from both "
    "channels while preserving the original lecture evidence for later review. A Voice mode serves "
    "discussion-led sessions, and a Live Board mode pairs continuous audio capture with periodic "
    "CameraX frames. Audio is recorded in bounded 20-second chunks and retained on the device until "
    "transcription succeeds. Before any frame leaves the phone, a local visual gate and on-device "
    "optical character recognition classify it as a duplicate, a continuation or a new scene, so "
    "that only finalised board segments reach the remote extraction service. Transcripts and board "
    "images are stored separately from the AI-generated notes and are never rewritten; notes are "
    "produced through revision-guarded Markdown, bounded syllabus context and an authenticated "
    "backend proxy, with provenance linking each statement to its source. A survey of sixteen recent "
    "studies (2022\u20132025) identifies the gaps that the design addresses. In a two-minute device session, "
    "18 frames were captured, 15 rejected as duplicates and 2 merged as continuations, leaving one "
    "representative image and no board extraction request. The current build passes all 193 "
    "automated tests. Classroom-scale evaluation of accuracy and endurance remains future work."
)

KEYWORDS = ("Multimodal lecture notes; automatic speech recognition; optical character recognition; "
            "evidence preservation; responsible educational technology")

LIT_HEADERS = ["Sl. No.", "Paper Name", "Authors", "Method Used", "Key Gaps & Limitations"]
LIT_WIDTHS = [0.36, 1.62, 1.04, 1.61, 1.64]
LIT_GROUPS = {
    0: "A. Note-taking and lecture understanding",
    4: "B. Speech recognition",
    9: "C. Visual text and mathematics recognition",
    13: "D. Grounded and verifiable text generation",
}
# Authors: every name up to four, otherwise the first three and "et al." (APA list in References).
# All sixteen studies were published 2022-2025 (professor's review, 8 Oct 2026).
LIT_ROWS = [
    ("1",
     "Typed Versus Handwritten Lecture Notes and College Student Achievement: A Meta-Analysis\n"
     "*Educational Psychology Review*",
     "Flanigan, A. E., Wheeler, J., Colliot, T., et al. (2024)",
     "Meta-analysis of 24 studies from 21 articles comparing typed and handwritten lecture notes "
     "among college students.",
     "Handwritten notes were linked to higher achievement (g = 0.248) although typing produced more "
     "notes (g = 0.919). Covers manual note-taking only; AI-generated notes are not studied."),
    ("2",
     "Lecture Presentations Multimodal Dataset: Towards Understanding Multimodality in Educational "
     "Videos\n*IEEE/CVF ICCV*",
     "Lee, D. W., Ahuja, C., Liang, P. P., et al. (2023)",
     "180+ hours of lecture video and 9,000+ slides aligned with speech; benchmarks cross-modal "
     "retrieval and proposes the PolyViLT transformer.",
     "Authors report weak slide–speech alignment, novel visual media, technical language and long "
     "sequences as open challenges; slide videos, not live boards."),
    ("3",
     "M3AV: A Multimodal, Multigenre, and Multipurpose Audio-Visual Academic Lecture Dataset\n*ACL*",
     "Chen, Z., Liu, H., Yu, W., et al. (2024)",
     "About 367 hours of academic lecture video with human-annotated slide text and speech; "
     "benchmarks contextual ASR, speech synthesis, and slide and script generation.",
     "Recorded presentations with projected slides rather than handwritten classroom boards; a "
     "dataset and benchmark, not an end-to-end note system."),
    ("4",
     "NoTeeline: Supporting Real-Time, Personalized Notetaking with LLM-Enhanced Micronotes\n"
     "*ACM IUI*",
     "Huq, F., Samee, A., Lin, D. C.-E., et al. (2025)",
     "An LLM expands short user-written micronotes into full notes in the user's style while a "
     "video plays; within-subjects study (n = 12).",
     "93.2% factual correctness still leaves errors to catch; small sample and pre-recorded videos; "
     "the student must keep writing micronotes during the lecture."),
    ("5",
     "Robust Speech Recognition via Large-Scale Weak Supervision\n*ICML*",
     "Radford, A., Kim, J. W., Xu, T., et al. (2023)",
     "Encoder–decoder Transformer (Whisper) trained on 680,000 hours of weakly supervised audio; "
     "long recordings are decoded sequentially in 30 s windows.",
     "Authors report long-form failures: repeat loops, missed words at segment edges and "
     "hallucinated text. Audio only; no speaker attribution."),
    ("6",
     "WhisperX: Time-Accurate Speech Transcription of Long-Form Audio\n*Interspeech*",
     "Bain, M., Huh, J., Han, T., & Zisserman, A. (2023)",
     "Voice-activity cut-and-merge into ~30 s chunks, batched Whisper inference and forced phoneme "
     "alignment for word-level timestamps.",
     "Needs extra VAD and language-specific alignment models; batch GPU processing of complete "
     "recordings, not live mobile capture."),
    ("7",
     "Turning Whisper into Real-Time Transcription System\n*IJCNLP-AACL System Demonstrations*",
     "Macháček, D., Dabre, R., & Bojar, O. (2023)",
     "A local-agreement policy with self-adaptive latency turns Whisper into a streaming "
     "transcriber; about 3.3 s latency on long-form speech, shown at a live conference.",
     "Optimises the latency of a rolling transcript; adds no board content, note structure or "
     "speaker identity."),
    ("8",
     "Careless Whisper: Speech-to-Text Hallucination Harms\n*ACM FAccT*",
     "Koenecke, A., Choi, A. S. G., Mei, K. X., et al. (2024)",
     "Audit of Whisper output on 13,140 AphasiaBank segments; hallucinations identified and "
     "categorised by type of harm.",
     "1.4% of transcriptions contained hallucinations, 38% of them harmful, more often with long "
     "pauses; diagnoses the problem without a mitigation pipeline."),
    ("9",
     "SlideSpeech: A Large Scale Slide-Enriched Audio-Visual Corpus\n*IEEE ICASSP*",
     "Wang, H., Yu, F., Shi, X., et al. (2024)",
     "1,705 conference videos (1,000+ hours, 473 transcribed) with synchronised slides; slide "
     "keywords serve as context for speech recognition.",
     "Slide text is used only as recognition context; projected slides in recorded talks, not "
     "handwritten boards; no note generation."),
    ("10",
     "TrOCR: Transformer-Based Optical Character Recognition with Pre-trained Models\n*AAAI*",
     "Li, M., Lv, T., Chen, J., et al. (2023)",
     "Pre-trained image-Transformer encoder and text-Transformer decoder, fine-tuned for printed, "
     "handwritten and scene text.",
     "Recognises cropped text lines, so a separate detector is needed; costly for continuous "
     "on-phone use; no layout or equation structure."),
    ("11",
     "CoMER: Modeling Coverage for Transformer-Based Handwritten Mathematical Expression "
     "Recognition\n*ECCV*",
     "Zhao, W., & Gao, L. (2022)",
     "Transformer decoder with coverage attention (attention refinement, self- and cross-coverage) "
     "for handwritten mathematical expressions.",
     "Expression recognition rate of about 59–63% on CROHME benchmarks; isolated expressions, "
     "not full camera-captured boards."),
    ("12",
     "Nougat: Neural Optical Understanding for Academic Documents\n*ICLR*",
     "Blecher, L., Cucurull Preixens, G., Scialom, T., & Stojnic, R. (2024)",
     "Visual Transformer that converts images of scientific document pages into markup, including "
     "mathematical expressions.",
     "Designed for digital academic documents; handwriting, camera perspective and glare on "
     "classroom boards are not addressed."),
    ("13",
     "OCRBench: On the Hidden Mystery of OCR in Large Multimodal Models\n"
     "*Science China Information Sciences*",
     "Liu, Y., Li, Z., Huang, M., et al. (2024)",
     "Benchmark of 29 datasets evaluating large multimodal models such as GPT-4V and Gemini on text "
     "recognition, VQA, information extraction and handwritten mathematics.",
     "Finds clear weaknesses on handwritten text, non-semantic text and mathematical expressions, "
     "which are typical board content."),
    ("14",
     "FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation\n"
     "*EMNLP*",
     "Min, S., Krishna, K., Lyu, X., et al. (2023)",
     "Splits generated text into atomic facts and measures the share supported by a knowledge "
     "source, using human and automated evaluation.",
     "ChatGPT reached only 58% on biographies; facts are checked against an external source, not "
     "against the input a note was generated from."),
    ("15",
     "Enabling Large Language Models to Generate Text with Citations\n*EMNLP*",
     "Gao, T., Yen, H., Yu, J., & Chen, D. (2023)",
     "Benchmark (ALCE) in which LLM systems retrieve evidence and answer with citations, scored "
     "for fluency, correctness and citation quality.",
     "Even the best models lacked complete citation support about half the time on ELI5; question "
     "answering rather than lecture notes."),
    ("16",
     "Retrieval-Augmented Generation for Large Language Models: A Survey\n*arXiv preprint*",
     "Gao, Y., Xiong, Y., Gao, X., et al. (2024)",
     "Survey of naive, advanced and modular RAG, covering retrieval, generation, augmentation and "
     "evaluation methods.",
     "Retrieval mitigates but does not eliminate hallucination; retrieved text is reference "
     "knowledge, not evidence of what a lecturer said."),
]

FRAME_ROWS = [
    ("Duplicate", "Unchanged board, exposure flicker or a small pointer movement",
     "Discard the redundant image after persistence and keep the clearer representative; no remote "
     "request."),
    ("Continuation", "A word, bullet or equation line is added",
     "Merge the new text into the open segment; defer the remote request."),
    ("New scene", "Slide change or erased board",
     "Finalise the open segment for extraction and start a new one."),
    ("Non-text change", "A diagram grows without new text",
     "Keep the frame in the open segment as a diagram candidate."),
    ("Uncertain", "Large visual change with little readable text",
     "Hold one further frame; unresolved frames are retained for review."),
]

RESULT_ROWS = [
    ("Automated tests",
     "115/115 Android unit, 66/66 backend and 12/12 on-device instrumentation tests pass (193/193).",
     "Classroom accuracy."),
    ("Audio capture",
     "20 s chunks transcribed in order; final partial chunk drained at stop; recovery files cleared "
     "after success.",
     "Word error rate (transcription used the mock)."),
    ("Board filtering (device)",
     "Two-minute session: 18 frames captured, 15 duplicates skipped, 2 continuations merged, "
     "0 extraction requests, 1 representative image kept.",
     "Performance on changing boards; the scene was largely static."),
    ("Board filtering (replay)",
     "30 synthetic captures over 3 topics: 9 local OCR passes, 3 segments; 6 of 9 extraction "
     "requests avoided (66.67%).",
     "Monetary cost or real error rates."),
    ("Camera zoom",
     "3.53× held across 18 captures and 75 s; an automated test held 2.0× for 60 s and "
     "across activity recreation.",
     "Behaviour on other phone models."),
    ("Export",
     "ZIP of UTF-8 Markdown with YAML front matter, relative asset paths and separate evidence "
     "sections.",
     "Import into an external vault (not re-tested)."),
]

EVAL_ROWS = [
    ("Speech", "Quiet and noisy rooms, competing speakers, long silences, short final chunks",
     "Word error rate, timestamp error, diarisation error rate, final-chunk preservation"),
    ("Board", "Static frames, progressive reveals, equations, diagrams, exposure shifts, erasures, "
     "slide changes",
     "Duplicate-rejection precision, new-scene recall, OCR and equation accuracy, diagram-region "
     "IoU, requests avoided"),
    ("Note quality", "Reference concept lists linked to evidence identifiers",
     "Concept coverage, duplicate-concept rate, unsupported-statement rate, correction precision"),
    ("Resources", "30- to 60-minute sessions on stated hardware",
     "Latency, network requests, storage growth, battery and thermal behaviour"),
    ("Usability", "Task-based study with students",
     "Task completion, correction time, accessibility (large text, TalkBack), export validity"),
]

# APA 7th edition, alphabetical by first author. Each entry carries the in-text form that
# check_citations() must find in the body or in Table 1 (author column ends with the year).
ACCESSED = "Retrieved October 6, 2026, from "
REFERENCES = [
    (r"Android Developers, n\.d\.-a",
     "Android Developers. (n.d.-a). *AudioRecord* [API reference]. " + ACCESSED +
     "https://developer.android.com/reference/android/media/AudioRecord"),
    (r"Android Developers, n\.d\.-b",
     "Android Developers. (n.d.-b). *CameraX overview*. " + ACCESSED +
     "https://developer.android.com/media/camera/camerax"),
    (r"Android Developers, n\.d\.-c",
     "Android Developers. (n.d.-c). *Save data in a local database using Room*. " + ACCESSED +
     "https://developer.android.com/training/data-storage/room"),
    (r"Android Developers, n\.d\.-d",
     "Android Developers. (n.d.-d). *SpeechRecognizer* [API reference]. " + ACCESSED +
     "https://developer.android.com/reference/android/speech/SpeechRecognizer"),
    (r"Bain, M\.[^()]*\(2023\)",
     "Bain, M., Huh, J., Han, T., & Zisserman, A. (2023). WhisperX: Time-accurate speech "
     "transcription of long-form audio. In *Proceedings of Interspeech 2023* (pp. 4489–4493). "
     "International Speech Communication Association. https://doi.org/10.21437/Interspeech.2023-78"),
    (r"Blecher, L\.[^()]*\(2024\)",
     "Blecher, L., Cucurull Preixens, G., Scialom, T., & Stojnic, R. (2024). Nougat: Neural optical "
     "understanding for academic documents. In *Proceedings of the Twelfth International Conference "
     "on Learning Representations (ICLR 2024)*. https://proceedings.iclr.cc/paper_files/paper/2024/"
     "hash/a39a9aceda771cded859ae7560530e09-Abstract-Conference.html"),
    (r"Chen et al\., 2024",
     "Chen, Z., Liu, H., Yu, W., Sun, G., Liu, H., Wu, J., Zhang, C., Wang, Y., & Wang, Y. (2024). "
     "M3AV: A multimodal, multigenre, and multipurpose audio-visual academic lecture dataset. In "
     "*Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics "
     "(Volume 1: Long Papers)* (pp. 9041–9060). Association for Computational Linguistics. "
     "https://doi.org/10.18653/v1/2024.acl-long.489"),
    (r"Flanigan et al\., 2024",
     "Flanigan, A. E., Wheeler, J., Colliot, T., Lu, J., & Kiewra, K. A. (2024). Typed versus "
     "handwritten lecture notes and college student achievement: A meta-analysis. *Educational "
     "Psychology Review, 36*(3), Article 78. https://doi.org/10.1007/s10648-024-09914-w"),
    (r"T\. Gao et al\., 2023",
     "Gao, T., Yen, H., Yu, J., & Chen, D. (2023). Enabling large language models to generate text "
     "with citations. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language "
     "Processing* (pp. 6465–6488). Association for Computational Linguistics. "
     "https://doi.org/10.18653/v1/2023.emnlp-main.398"),
    (r"Y\. Gao et al\., 2024",
     "Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., Dai, Y., Sun, J., Wang, M., & Wang, H. "
     "(2024). *Retrieval-augmented generation for large language models: A survey* "
     "(arXiv:2312.10997). arXiv. https://doi.org/10.48550/arXiv.2312.10997"),
    (r"Google for Developers, n\.d\.",
     "Google for Developers. (n.d.). *ML Kit text recognition v2*. " + ACCESSED +
     "https://developers.google.com/ml-kit/vision/text-recognition/v2"),
    (r"Huq et al\., 2025",
     "Huq, F., Samee, A., Lin, D. C.-E., Tang, A. X., & Bigham, J. P. (2025). NoTeeline: Supporting "
     "real-time, personalized notetaking with LLM-enhanced micronotes. In *Proceedings of the 30th "
     "International Conference on Intelligent User Interfaces* (pp. 1064–1081). Association for "
     "Computing Machinery. https://doi.org/10.1145/3708359.3712086"),
    (r"Koenecke et al\., 2024",
     "Koenecke, A., Choi, A. S. G., Mei, K. X., Schellmann, H., & Sloane, M. (2024). Careless "
     "Whisper: Speech-to-text hallucination harms. In *Proceedings of the 2024 ACM Conference on "
     "Fairness, Accountability, and Transparency* (pp. 1672–1681). Association for Computing "
     "Machinery. https://doi.org/10.1145/3630106.3658996"),
    (r"Lee et al\., 2023",
     "Lee, D. W., Ahuja, C., Liang, P. P., Natu, S., & Morency, L.-P. (2023). Lecture presentations "
     "multimodal dataset: Towards understanding multimodality in educational videos. In "
     "*Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)* "
     "(pp. 20030–20041). IEEE. https://doi.org/10.1109/ICCV51070.2023.01838"),
    (r"Li, M\.[^()]*\(2023\)",
     "Li, M., Lv, T., Chen, J., Cui, L., Lu, Y., Florencio, D., Zhang, C., Li, Z., & Wei, F. (2023). "
     "TrOCR: Transformer-based optical character recognition with pre-trained models. *Proceedings "
     "of the AAAI Conference on Artificial Intelligence, 37*(11), 13094–13102. "
     "https://doi.org/10.1609/aaai.v37i11.26538"),
    (r"Liu et al\., 2024",
     "Liu, Y., Li, Z., Huang, M., Yang, B., Yu, W., Li, C., Yin, X.-C., Liu, C.-L., Jin, L., & Bai, X. "
     "(2024). OCRBench: On the hidden mystery of OCR in large multimodal models. *Science China "
     "Information Sciences, 67*(12), Article 220102. https://doi.org/10.1007/s11432-024-4235-6"),
    (r"Macháček et al\., 2023",
     "Macháček, D., Dabre, R., & Bojar, O. (2023). Turning Whisper into real-time "
     "transcription system. In *Proceedings of the 13th International Joint Conference on Natural "
     "Language Processing and the 3rd Conference of the Asia-Pacific Chapter of the Association for "
     "Computational Linguistics: System Demonstrations* (pp. 17–24). Association for "
     "Computational Linguistics. https://doi.org/10.18653/v1/2023.ijcnlp-demo.3"),
    (r"Min et al\., 2023",
     "Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W.-t., Koh, P. W., Iyyer, M., Zettlemoyer, L., & "
     "Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long "
     "form text generation. In *Proceedings of the 2023 Conference on Empirical Methods in Natural "
     "Language Processing* (pp. 12076–12100). Association for Computational Linguistics. "
     "https://doi.org/10.18653/v1/2023.emnlp-main.741"),
    (r"Radford et al\., 2023",
     "Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., & Sutskever, I. (2023). Robust "
     "speech recognition via large-scale weak supervision. In *Proceedings of the 40th International "
     "Conference on Machine Learning* (Vol. 202, pp. 28492–28518). PMLR. "
     "https://proceedings.mlr.press/v202/radford23a.html"),
    (r"Wang et al\., 2024",
     "Wang, H., Yu, F., Shi, X., Wang, Y., Zhang, S., & Li, M. (2024). SlideSpeech: A large scale "
     "slide-enriched audio-visual corpus. In *ICASSP 2024 – 2024 IEEE International Conference "
     "on Acoustics, Speech and Signal Processing* (pp. 11076–11080). IEEE. "
     "https://doi.org/10.1109/ICASSP48485.2024.10448079"),
    (r"Zhao (&|and) Gao,? \(?2022",
     "Zhao, W., & Gao, L. (2022). CoMER: Modeling coverage for transformer-based handwritten "
     "mathematical expression recognition. In S. Avidan, G. Brostow, M. Cissé, G. M. Farinella, "
     "& T. Hassner (Eds.), *Computer vision – ECCV 2022* (Lecture Notes in Computer Science, "
     "Vol. 13688, pp. 392–408). Springer. https://doi.org/10.1007/978-3-031-19815-1_23"),
]


# ----------------------------------------------------------------- document
def configure(doc):
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.PORTRAIT
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    for side in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, side, Inches(1))
    sec.header_distance = Inches(0.5)
    sec.footer_distance = Inches(0.5)

    normal = doc.styles["Normal"]
    style_fonts(normal, 12)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.widow_control = True

    for name, size, before, after in (("Heading 1", 12, 10, 4), ("Heading 2", 12, 6, 2)):
        st = doc.styles[name]
        style_fonts(st, size, bold=True, italic=False)
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    lb = doc.styles["List Bullet"]
    style_fonts(lb, 12)
    lb.paragraph_format.line_spacing = 1.5
    page_number_footer(sec)


def front_matter(doc):
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.paragraph_format.line_spacing = 1.15
    t.paragraph_format.space_after = Pt(14)
    set_run_font(t.add_run(TITLE), size=16, bold=True)

    def centred(text, after=0, **kw):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.15
        set_run_font(p.add_run(text), size=12, **kw)
        return p

    centred("Thimmaiah K K", after=2, bold=True, underline=True)
    centred("Bachelor of Computer Applications (BCA)", italic=True)
    centred("St. Francis Degree College, Koramangala, Bengaluru", italic=True)
    centred("Affiliated to Bangalore University, Karnataka, India", italic=True)
    p = centred("Corresponding author: ", after=18)
    r = p.add_run("[corresponding author e-mail]")
    set_run_font(r, size=12)
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW

    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.space_after = Pt(4)
    set_run_font(h.add_run("Abstract"), size=12, bold=True)
    para(doc, ABSTRACT)
    k = doc.add_paragraph()
    k.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    k.paragraph_format.space_after = Pt(12)
    set_run_font(k.add_run("Keywords: "), bold=True, italic=True)
    set_run_font(k.add_run(KEYWORDS), italic=True)


def body(doc):
    heading(doc, "1. INTRODUCTION")
    para(doc,
         "Lecture content reaches students through two channels at once: speech carries reasoning and "
         "worked explanation, while the board or slide carries definitions, equations and diagrams. "
         "Recording both by hand divides a student's attention, and a recent meta-analysis found that "
         "handwritten notes are linked to higher achievement even though typing captures more "
         "content (Flanigan et al., 2024). "
         "Existing digital aids cover only one channel. Voice recorders and transcription services "
         "ignore the board, while photographs preserve the board but lose the explanation that gives "
         "it meaning.")
    para(doc,
         "This paper presents VoxBox, an Android application that generates structured study notes "
         "from both channels during a lecture. Its defining principle is *evidence preservation*: the "
         "raw transcript and board images are stored before any AI interpretation, are never "
         "rewritten, and remain available whenever a generated statement is in doubt. The paper makes "
         "three contributions:", keep_next=True)
    bullet(doc, "a structured survey of sixteen recent studies (2022\u20132025) on lecture analysis, "
                "speech recognition, "
                "optical character recognition (OCR) and grounded text generation (Section 2);")
    bullet(doc, "an evidence-preserving architecture whose on-device board-filtering pipeline "
                "classifies every frame before any remote request is made (Section 4); and")
    bullet(doc, "device-level results reported with explicit claim boundaries, together with an "
                "evaluation protocol for the measurements still outstanding (Sections 5–7).")

    heading(doc, "2. LITERATURE SURVEY")
    para(doc,
         "The survey covers four strands of work on which a multimodal lecture-note system depends: "
         "(A) note-taking and lecture content analysis, (B) speech recognition and diarisation, "
         "(C) visual text recognition and frame comparison, and (D) faithful, grounded generation. "
         "All sixteen studies were published between 2022 and 2025 and were selected for their "
         "relevance to a stage of the VoxBox pipeline. Table 1 summarises each study by its method and by the gaps that "
         "matter for continuous lecture note generation.", keep_next=True)
    caption(doc, "Table 1.", "Literature survey of related work", before=6, after=4, keep_next=True)
    data_table(doc, LIT_HEADERS, LIT_ROWS, LIT_WIDTHS, center_cols=(0,), groups=LIT_GROUPS,
               allow_split=True)

    heading(doc, "2.1 Synthesis of the Survey", level=2)
    para(doc,
         "Three observations follow from Table 1. First, recent lecture datasets and note-taking "
         "tools (Chen et al., 2024; Huq et al., 2025; Lee et al., 2023) work with recorded "
         "presentations and projected slides; none captures a live classroom from a student's phone, "
         "where speech and a handwritten board change continuously. Second, the components are strong "
         "but fallible: recognisers hallucinate during pauses and miss words at segment edges "
         "(Koenecke et al., 2024; Radford et al., 2023), streaming needs careful boundary handling "
         "(Mach\u00e1\u010dek et al., 2023), slide text can aid recognition (Wang et al., 2024), and "
         "both specialised recognisers and multimodal models remain weak on handwriting and "
         "mathematics (Liu et al., 2024; Zhao & Gao, 2022). Third, LLM output contains unsupported "
         "statements even when it cites sources (T. Gao et al., 2023; Min et al., 2023), and retrieved "
         "context improves factuality without establishing what was said (Y. Gao et al., 2024). The "
         "design implication is to trust no single stage: retain evidence between stages, run "
         "deterministic work locally and keep remote output traceable to its evidence.")

    heading(doc, "3. RESEARCH GAP AND OBJECTIVES")
    para(doc,
         "Transcript-centred tools miss board equations and diagrams, camera-centred tools miss the "
         "reasoning spoken while the board changes, and summarisation-centred tools obscure whether a "
         "statement came from speech, the board or the model. None of the surveyed systems combines "
         "live, two-channel capture on a mobile device with an auditable separation between evidence "
         "and generated notes. This work therefore asks:", keep_next=True)
    labelled(doc, "RQ1", "How can speech and board evidence be captured together on a phone without "
                         "losing final partial speech or sending redundant frames?")
    labelled(doc, "RQ2", "How can notes be restructured freely while the underlying evidence remains "
                         "intact and traceable?")
    labelled(doc, "RQ3", "Which privacy, provenance and recovery controls must be in place before "
                         "AI-generated notes can be trusted?")
    labelled(doc, "RQ4", "Which measurements are required before accuracy, reliability or cost claims "
                         "can be made?")
    para(doc,
         "The objective is an Android lecture companion that answers RQ1–RQ3 through its "
         "architecture and RQ4 through an evaluation protocol, producing portable Markdown notes "
         "backed by auditable evidence.")

    heading(doc, "4. METHODOLOGY AND SYSTEM ARCHITECTURE")
    para(doc,
         "The work follows a design-science method: problem identification, technology review, "
         "artefact construction, device verification and an evaluation protocol for unmeasured "
         "claims. Figure 1 shows the architecture. The user chooses a subject, a mode (Voice or Live "
         "Board) and a note policy, and capture runs only while the application is in the foreground. "
         "Independent workers handle audio, local frames and remote extraction, so camera load cannot "
         "delay ordered speech. The phone owns all durable state; a hosted proxy mediates every model "
         "call and alone holds the provider credentials.")
    figure(doc, FIG1, 5.6, "Figure 1.",
           "System architecture of VoxBox: independent capture workers, a local evidence store, a "
           "revision-guarded note layer and an authenticated proxy boundary")

    heading(doc, "4.1 Audio Evidence Pipeline", level=2)
    para(doc,
         "Audio is recorded with the AudioRecord API (Android Developers, n.d.-a) as 16 kHz mono PCM "
         "in 20-second chunks; the platform SpeechRecognizer was rejected because its documentation "
         "advises against continuous recognition on battery and bandwidth grounds (Android Developers, "
         "n.d.-d). Each chunk is saved privately as a WAV file before upload, and consecutive chunks "
         "overlap slightly so that words at a boundary are not lost (Mach\u00e1\u010dek et al., 2023; "
         "Radford et al., 2023). Stopping drains the final partial chunk instead of discarding it. "
         "Transcripts are stored in a Room database (Android Developers, n.d.-c) as immutable, "
         "timestamped segments, and a WAV file is deleted only after its transcript has been "
         "persisted; if transcription fails, the file is retained for recovery. Speaker labels are "
         "assigned per chunk, so they serve only as a local indication of the dominant speaker and "
         "never as an identity.")

    heading(doc, "4.2 Live Board Filtering Pipeline", level=2)
    para(doc,
         "Live Board mode adds periodic frame capture through CameraX (Android Developers, n.d.-b). "
         "A board changes one word or equation line at a time, so instead of sending every frame to "
         "a vision model, each frame passes through three on-device stages:", keep_next=True)
    labelled(doc, "(a)", "**Visual gate.** A 64 × 64 luminance sample is compared with the "
                         "baseline using exposure-compensated novelty, changed-pixel fraction, edge "
                         "statistics and a 64-bit difference hash, rejecting flicker, sensor noise and "
                         "pointer movement without OCR.", indent=0.4)
    labelled(doc, "(b)", "**On-device OCR.** Surviving frames are read by bundled ML Kit text "
                         "recognition (Google for Developers, n.d.) and compared with the open segment "
                         "by token, edit-distance and line-containment similarity.", indent=0.4)
    labelled(doc, "(c)", "**Segment state machine.** Each frame is classified as in Table 2; only a "
                         "finalised segment, represented by its best frame, is sent for remote "
                         "extraction of text, equations and diagram regions.", indent=0.4)
    caption(doc, "Table 2.", "Frame classification and local action", before=8, after=4, keep_next=True)
    data_table(doc, ["Classification", "Typical board event", "Local action"], FRAME_ROWS,
               [1.35, 2.05, 2.87])
    para(doc,
         "The representative frame is chosen by a heuristic score of sharpness, exposure, obstruction, "
         "completeness, OCR length and diagram visibility. A segment is flushed on a new scene, on stop "
         "or manual capture, at a maximum age (180 s by default) or capacity, or by recovery after "
         "process death; checkpointing lets an interrupted session resume without replaying frames.")

    heading(doc, "4.3 Note Generation and Provenance", level=2)
    para(doc,
         "Three note policies are offered. *Verbatim* formats timestamped speech and board text "
         "without AI rewriting. *Evidence strict* rewrites conservatively, adds no claims from the "
         "syllabus or general knowledge and flags uncertain gaps. *Study enhanced*, the default, is "
         "instructed to merge repeated explanations, reconcile speech with board text, repair "
         "fragments and omit unrelated conversation, recording every change as provenance.")
    para(doc,
         "During capture, live sections are composed locally and marked as unrefined. After "
         "stop-and-drain, one finalisation request sends the complete evidence graph (transcripts, "
         "board segments, ranked syllabus excerpts and the existing note) to the proxy, which returns "
         "a rewritten note with each section labelled as captured, normalised, corrected or "
         "AI-supplemented. Corrections rank transcript\u2013board agreement above repeated lecture "
         "context and the syllabus, and each records the original and proposed wording, a reason, a "
         "confidence value and its evidence. Contradictions become review flags, and syllabus text is "
         "never presented as something the lecturer said (Y. Gao et al., 2024). Every write, from the "
         "model or the user, commits only if its base revision and hash match the current note, so "
         "stale responses are rejected.")

    heading(doc, "5. IMPLEMENTATION AND RESULTS")
    para(doc,
         "The re-architected build was verified on a Redmi 2411DRN47I running Android 16 (Figure 2) "
         "against a loopback mock proxy with the provider transport disabled. No billable request was "
         "made, and no claim about provider accuracy or note quality is drawn from these runs. "
         "Table 3 pairs each result with what it does not establish.")
    # Table before figure: the table can break between rows and fill the page; the figure cannot.
    caption(doc, "Table 3.", "Implementation results and claim boundaries", before=4, after=4,
            keep_next=True)
    data_table(doc, ["Area", "Observed result", "Not established"], RESULT_ROWS,
               [1.3, 3.25, 1.72])
    para(doc,
         "The mock returns one fixed sample per audio chunk, so repetition removal, gap filling and "
         "correction remain unverified. An earlier prototype connected to a live provider did "
         "transcribe real speech with timestamps and speaker labels in field trials, confirming "
         "feasibility but not accuracy.")
    figure(doc, FIG2, 4.3, "Figure 2.",
           "VoxBox on a physical device (Android 16): the library, a Live Board session with its "
           "diagnostics panel, and the reviewed note")

    heading(doc, "6. PRIVACY, SECURITY AND RESPONSIBLE USE")
    para(doc,
         "Each session is started and stopped by the user, runs only in the foreground and requests "
         "only the permissions its mode needs when capture begins; users remain responsible for "
         "consent before recording a class. Provider credentials never enter the application: the "
         "HTTPS proxy requires a bearer token, enforces size, rate and budget limits, rejects requests "
         "outside a strict schema and writes no submitted media, syllabi or notes to disk. The client "
         "token in the APK is extractable, so its risk is bounded by these limits rather than by "
         "secrecy. Speaker labels are never used to identify people, which would require "
         "consent-aware enrolment, and generated notes are presented as revision aids whose evidence "
         "remains open to inspection.")

    heading(doc, "7. EVALUATION PLAN")
    para(doc,
         "Accuracy claims require a labelled corpus fixed before any tuning (Table 4). Each run will "
         "record the device, build, model configuration and network condition, and results will be "
         "reported with sample sizes and uncertainty. Three baselines frame the results: voice-only "
         "against multimodal capture (concept coverage), uploading every changed frame against local "
         "filtering (requests avoided versus changes missed), and direct summarisation against "
         "evidence-linked generation (unsupported statements and review effort).")
    caption(doc, "Table 4.", "Planned evaluation dimensions and metrics", before=6, after=4,
            keep_next=True)
    data_table(doc, ["Dimension", "Test material", "Metrics"], EVAL_ROWS, [1.2, 2.45, 2.62])

    heading(doc, "8. DISCUSSION AND LIMITATIONS")
    para(doc,
         "The main strength of VoxBox is that notes form one layer of an evidence system rather than "
         "its only output: a doubtful sentence can be traced to its transcript segment or board frame, "
         "and a failed request leaves its media in place for reprocessing. Local filtering also ties "
         "session cost to the number of distinct board states rather than to lecture length. "
         "The main limitation is that accuracy is unmeasured. Every component has documented failure "
         "modes (Table 1), and verification so far used a mock provider on a single phone model. "
         "Further limitations are carried by design: OCR covers Latin script only; syllabus import "
         "accepts UTF-8 text and Markdown only; diagrams are cropped but not interpreted; very long "
         "lectures are rejected rather than consolidated; and no 30-minute endurance, battery, thermal "
         "or process-death test has yet been run. Results from one classroom, subject or device may "
         "not generalise.")

    heading(doc, "9. CONCLUSION AND FUTURE WORK")
    para(doc,
         "VoxBox generates continuous lecture notes from voice and visual content while preserving the "
         "evidence they derive from. The survey showed that the required components exist but are "
         "individually fallible, and that recent lecture systems work with recorded presentations "
         "rather than live classrooms. VoxBox responds with visible capture, recoverable audio chunks, "
         "on-device board filtering, immutable evidence, revision-guarded generation and a "
         "credential-isolating proxy; it passes all 193 automated tests, and a device session "
         "eliminated redundant board frames before any remote request.")
    para(doc,
         "Future work will proceed in order of evidential value: a live-provider session with speech "
         "and a changing board; a labelled corpus and scorer for Table 4; endurance and recovery "
         "testing; and only then handwriting and equation recognition, long-lecture consolidation and "
         "consent-aware speaker identification, so that the system claims only what its evidence "
         "supports.")

    heading(doc, "REFERENCES")
    for _, ref in REFERENCES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt = p.paragraph_format
        fmt.left_indent = Inches(0.5)
        fmt.first_line_indent = Inches(-0.5)
        fmt.line_spacing = REF_SPACING
        fmt.space_after = Pt(2)
        add_runs(p, ref)


def check_citations(doc):
    """APA check: every reference is cited in the text or Table 1, and the list is alphabetical."""
    chunks = []
    for el in doc.element.body.iterchildren():
        if el.tag in (qn("w:p"), qn("w:tbl")):
            chunks.append("".join(t.text or "" for t in el.iter(qn("w:t"))))
    text = "\n".join(chunks[: -len(REFERENCES)])
    uncited = [ref[:40] for key, ref in REFERENCES if not re.search(key, text)]
    keys = [ref.split("(")[0].lower() for _, ref in REFERENCES]
    in_order = keys == sorted(keys)
    numeric = re.findall(r"\[\d+\]", text)
    return uncited, in_order, numeric


def main():
    doc = Document()
    configure(doc)
    front_matter(doc)
    body(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    uncited, in_order, numeric = check_citations(doc)
    print("saved", OUT)
    print("abstract words:", word_count(ABSTRACT))
    print("uncited references:", uncited or "none")
    print("reference list alphabetical:", in_order)
    print("leftover numeric citations:", numeric or "none")


if __name__ == "__main__":
    main()
