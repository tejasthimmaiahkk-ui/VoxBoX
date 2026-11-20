from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import (
    WD_TABLE_ALIGNMENT,
    WD_CELL_VERTICAL_ALIGNMENT,
    WD_ROW_HEIGHT_RULE,
)
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
PAPER = OUT / "VoxBox_CONFLUENCE_2026_Two_Column_Paper_Draft.docx"
GUIDE = OUT / "VoxBox_CONFLUENCE_2026_Today_Submission_Guide.md"
COLUMN_WIDTH = 3.42


TITLE = (
    "VoxBox: Evidence-Preserving Multimodal Lecture Notes on Android "
    "for Responsible AI-Supported Learning"
)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False, size: float = 9.0, color: str | None = None) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_all_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "D9D9D9")


def add_table(doc: Document, headers: Sequence[str], rows: Sequence[Sequence[str]], widths: Sequence[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    width_total = sum(widths)
    scaled_widths = [COLUMN_WIDTH * width / width_total for width in widths]
    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.width = Inches(scaled_widths[idx])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, "D9D9D9")
        set_cell_text(cell, header, bold=True, size=8.2, color="000000")
    for row_values in rows:
        row = table.add_row()
        for idx, value in enumerate(row_values):
            cell = row.cells[idx]
            cell.width = Inches(scaled_widths[idx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_text(cell, value, size=8.0)
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.keep_together = True
                paragraph.paragraph_format.keep_with_next = True
    set_all_borders(table)
    for paragraph in doc.paragraphs[-1:]:
        paragraph.paragraph_format.space_after = Pt(4)


def configure_section(section) -> None:
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    section.header_distance = Inches(0.32)
    section.footer_distance = Inches(0.3)


def set_section_columns(section, count: int) -> None:
    sect_pr = section._sectPr
    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(count))
    cols.set(qn("w:space"), "300")


def set_table_borders(table, *, value: str, color: str, size: str = "6") -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn("w:" + edge))
        if element is None:
            element = OxmlElement("w:" + edge)
            borders.append(element)
        element.set(qn("w:val"), value)
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, end])
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0, 0, 0)


def set_header_and_footer(section) -> None:
    header = section.header
    header.is_linked_to_previous = False
    header_paragraph = header.paragraphs[0]
    header_paragraph.text = ""
    header_table = header.add_table(rows=1, cols=2, width=Inches(7.1))
    header_table.autofit = False
    header_table.columns[0].width = Inches(2.5)
    header_table.columns[1].width = Inches(4.6)
    set_table_borders(header_table, value="nil", color="FFFFFF", size="0")
    left = header_table.cell(0, 0).paragraphs[0]
    right = header_table.cell(0, 1).paragraphs[0]
    left.alignment = WD_ALIGN_PARAGRAPH.LEFT
    right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for paragraph, text in [
        (left, "CONFLUENCE-2026"),
        (right, "BMSCCM, Bengaluru | 30-31 October 2026"),
    ]:
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(text)
        run.bold = True
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0, 0, 0)

    footer = section.footer
    footer.is_linked_to_previous = False
    footer.paragraphs[0].text = ""
    add_page_number(footer.paragraphs[0])


def set_default_styles(doc: Document) -> None:
    section = doc.sections[0]
    configure_section(section)
    set_section_columns(section, 1)
    set_header_and_footer(section)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.space_after = Pt(2.5)
    normal.paragraph_format.first_line_indent = Inches(0.14)

    for style_name, size, bold in [
        ("Title", 16, True),
        ("Heading 1", 12, True),
        ("Heading 2", 11.5, True),
    ]:
        style = styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(4)
        style.paragraph_format.space_after = Pt(2)
        style.paragraph_format.keep_with_next = True
    title_p_pr = styles["Title"]._element.get_or_add_pPr()
    title_borders = title_p_pr.find(qn("w:pBdr"))
    if title_borders is not None:
        title_p_pr.remove(title_borders)


def add_page(doc: Document) -> None:
    # Retained as a content marker from the first draft. Two-column copy flows continuously.
    return None


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    display_text = text.upper() if level == 1 else text
    paragraph = doc.add_heading(display_text, level=level)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.first_line_indent = Inches(0)
    for run in paragraph.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)


def add_para(doc: Document, text: str, *, indent: bool = True, bold_lead: str | None = None) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_after = Pt(3)
    if not indent:
        paragraph.paragraph_format.first_line_indent = Inches(0)
    if bold_lead and text.startswith(bold_lead):
        lead = paragraph.add_run(bold_lead)
        lead.bold = True
        lead.font.name = "Times New Roman"
        lead._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        lead._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        lead.font.size = Pt(12)
        rest = paragraph.add_run(text[len(bold_lead):])
        rest.font.name = "Times New Roman"
        rest._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        rest._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        rest.font.size = Pt(12)
    else:
        run = paragraph.add_run(text)
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        run.font.size = Pt(12)


def add_bullets(doc: Document, items: Iterable[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.line_spacing = 1.3
        paragraph.paragraph_format.space_after = Pt(1)
        run = paragraph.add_run(item)
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        run.font.size = Pt(12)


def add_caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Inches(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.keep_together = True
    run = paragraph.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(9.2)
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_placeholder_figure(doc: Document, label: str, caption: str, height: float = 1.75) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(COLUMN_WIDTH)
    row = table.rows[0]
    row.height = Inches(height)
    row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))
    cell = row.cells[0]
    cell.width = Inches(COLUMN_WIDTH)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_table_borders(table, value="dashed", color="7F7F7F", size="8")
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Inches(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.keep_together = True
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run("IMAGE PLACEHOLDER\n" + label)
    run.bold = True
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0, 0, 0)
    add_caption(doc, caption)


def add_title_block(doc: Document) -> None:
    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.first_line_indent = Inches(0)
    title.paragraph_format.space_after = Pt(5)
    title_p_pr = title._p.get_or_add_pPr()
    title_borders = title_p_pr.find(qn("w:pBdr"))
    if title_borders is not None:
        title_p_pr.remove(title_borders)
    run = title.add_run(TITLE)
    run.bold = True
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0, 0, 0)

    author = doc.add_paragraph()
    author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    author.paragraph_format.first_line_indent = Inches(0)
    run = author.add_run("Thimmaiah K K")
    run.underline = True
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(11.5)
    run.font.color.rgb = RGBColor(0, 0, 0)

    for line in [
        "Bachelor of Computer Applications (BCA)",
        "St. Francis Degree College, Koramangala, Bengaluru",
        "Affiliated to Bangalore University",
        "[Corresponding author email]",
        "Prepared for CONFLUENCE-2026, BMS College of Commerce and Management",
    ]:
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Inches(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(line)
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0, 0, 0)


def begin_two_column_body(doc: Document) -> None:
    section = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_section(section)
    set_section_columns(section, 2)
    section.header.is_linked_to_previous = True
    section.footer.is_linked_to_previous = True


def build_paper() -> None:
    OUT.mkdir(exist_ok=True)
    doc = Document()
    set_default_styles(doc)

    add_title_block(doc)
    begin_two_column_body(doc)
    add_heading(doc, "Abstract", level=1)
    add_para(
        doc,
        "VoxBox is an Android-based multimodal note system designed for lectures and similar knowledge sessions where speech, board writing, equations and diagrams appear together. This paper presents VoxBox as a research and review blueprint for responsible AI-supported learning. The system uses foreground-only capture, bounded audio chunks, optional CameraX board frames, local frame-change filtering, retained transcript evidence, revisioned Markdown generation and an authenticated proxy boundary that keeps provider credentials outside the mobile application. The central design claim is evidence preservation: captured transcript and board evidence are stored before AI-generated interpretation, and suspected corrections are surfaced for review instead of silently overwriting the original record. A review of related work on mobile capture, speech recognition, long-form transcription, local persistence, OCR and retrieval-augmented generation motivates the architecture. The implementation evidence available at the time of writing includes Android and backend automated tests, physical-device field trials and documented limits around accuracy, long-session endurance, speaker identity and final note quality. The paper argues that a defensible lecture note assistant should not be evaluated only by the fluency of generated notes; it must also be assessed through evidence retention, provenance, failure recovery, cost control, privacy boundaries and measured classroom accuracy. The proposed evaluation plan defines audio, board, note-quality, resource and usability metrics required before stronger claims can be made.",
        indent=False,
    )
    add_para(
        doc,
        "Keywords: evidence-preserving AI, multimodal note taking, Android learning application, lecture transcription, responsible educational technology",
        indent=False,
        bold_lead="Keywords:",
    )

    add_heading(doc, "1. Introduction", level=1)
    add_para(
        doc,
        "Students often divide attention between listening, understanding, writing and photographing board content. Ordinary speech-to-text reduces typing effort, but it usually produces a flat transcript rather than study-ready notes. Camera images preserve board content, but they lose the spoken explanation and create repeated storage when a board changes only slightly. VoxBox addresses this combined problem by treating note creation as an evidence-processing workflow rather than a pure summarization task."
    )
    add_para(
        doc,
        "The project aligns with the CONFLUENCE-2026 themes of artificial intelligence, data and digital transformation, cybersecurity and privacy, digital trust, responsible technology and smart education. Its contribution is not a claim of finished classroom accuracy. Its contribution is a blueprint for building an AI-supported learning tool whose architecture separates captured evidence, generated interpretation, user review and measured claims."
    )
    add_placeholder_figure(
        doc,
        "APP SCREENSHOTS\nCapture | Live Board | Notes | Export",
        "Figure 1. Planned placement for representative VoxBox Android application screens.",
        height=1.65,
    )

    add_heading(doc, "2. Problem Statement and Motivation", level=1)
    add_para(
        doc,
        "A useful lecture note system must solve several problems at once. It must capture speech continuously without hiding recording from the user. It must handle visual material without spending a remote model call on every camera frame. It must preserve raw transcript and board evidence, because a model summary can omit, merge or correct content incorrectly. It must also give students a note format that remains portable outside the application."
    )
    add_para(
        doc,
        "VoxBox therefore uses two principles. First, every capture session is visible, user-started and user-stopped. Second, evidence is stored before interpretation. Runnable notes may summarize, reorganize and flag likely conflicts, but they should not erase what was actually captured. This distinction matters in education because a polished note can look more trustworthy than the evidence that supports it."
    )
    add_para(
        doc,
        "The practical motivation is student support rather than surveillance or replacement of classroom attention. The system should reduce the mechanical burden of recording facts, equations and diagrams, while leaving learning judgment with the student. This framing also prevents the project from over-claiming: a note assistant can support revision, but it cannot certify that a student understood the lecture or that every generated sentence is correct."
    )
    add_heading(doc, "2.1 Research Questions", level=2)
    add_bullets(
        doc,
        [
            "How can audio and board evidence be captured together without processing duplicate frames or losing final partial speech?",
            "How can generated notes remain useful while preserving raw transcript and board evidence?",
            "What privacy, provenance and failure-recovery controls are needed before AI-generated lecture notes become trustworthy?",
            "Which measurements are required before the system can claim accuracy, classroom reliability or cost efficiency?",
        ],
    )
    add_page(doc)
    add_heading(doc, "3. Literature and Technology Review", level=1)
    add_para(
        doc,
        "The project combines ideas from Android media capture, mobile persistence, OCR, speech recognition, retrieval-based grounding and responsible AI system design. Android AudioRecord exposes lower-level recording control by letting the application read audio data from the recording hardware in time-bounded chunks. Android SpeechRecognizer, by contrast, is documented as unsuitable for continuous recognition because it can consume significant battery and bandwidth. This supports the project decision to use AudioRecord for continuous capture rather than treating a short recognizer API as a lecture-length stream."
    )
    add_para(
        doc,
        "CameraX provides a consistent Jetpack camera API across many Android devices, while Room gives an SQLite-backed local database with compile-time SQL checks and migration support. ML Kit text recognition supports real-time text recognition on devices and returns structured text elements, which makes it appropriate for a local board-classification stage before any remote interpretation call. These platform choices reduce the risk of making every operation dependent on a cloud model."
    )
    add_table(
        doc,
        ["Area", "Relevant finding", "VoxBox design response"],
        [
            ["Long-form speech", "Buffered long-form transcription can drift, repeat or hallucinate.", "Use bounded chunks, final partial drain, evidence storage and later evaluation."],
            ["Retrieval and context", "External memory can improve factuality and provenance compared with relying only on model parameters.", "Treat syllabus text as bounded context, not captured evidence."],
            ["Mobile persistence", "Local database migration and typed storage reduce loss during app changes.", "Store notes, transcript segments, visual evidence, assets and sessions in Room."],
            ["OCR and vision", "On-device OCR can classify text structure before remote processing.", "Reject duplicate frames locally and reserve remote calls for meaningful board states."],
        ],
        [1.6, 2.25, 2.85],
    )
    add_caption(doc, "Table 1. Technology findings and the corresponding VoxBox design decisions.")
    add_heading(doc, "3.1 Review Synthesis", level=2)
    add_para(
        doc,
        "The reviewed technologies suggest that no single component can provide dependable lecture notes by itself. Continuous audio capture gives coverage but not structure. Speech recognition gives searchable text but can lose timing, speaker continuity and final partial speech. Board capture preserves visual evidence but creates near-duplicate images. OCR adds searchable text but does not reliably explain equations, arrows or diagram relationships. Generative models can reorganize the material, yet fluent output does not prove that every sentence was captured. VoxBox therefore combines these components as a staged pipeline with evidence retained between stages."
    )
    add_para(
        doc,
        "The review also supports a local-first allocation of work. Deterministic tasks such as audio chunking, timestamping, frame comparison, database writes, revision checks and export validation should remain on the device whenever practical. Remote models are reserved for tasks that benefit from broader language or vision capability. This division reduces network dependence, makes failure recovery more predictable and provides measurable boundaries for latency and cost. It also allows the application to improve one provider-dependent stage without changing the format of stored evidence or exported notes."
    )

    add_page(doc)
    add_heading(doc, "4. Research Gap and Objectives", level=1)
    add_para(
        doc,
        "Existing learning tools often emphasize one layer: recording, transcription, camera capture or summarization. VoxBox focuses on the gap between these layers. A transcript-only system misses diagrams and board equations. A camera-only system misses the reasoning spoken while the board changes. A summarizer-only system may hide whether a statement came from speech, board evidence or later AI supplementation."
    )
    add_para(
        doc,
        "The main objective is to design and evaluate an Android lecture companion that creates structured Markdown notes while retaining auditable evidence. Sub-objectives include continuous visible audio capture, optional live board capture, local duplicate-frame rejection, retained recovery files after failure, revision-safe Markdown updates, syllabus-assisted context, export to open Markdown with assets and a clear boundary between evidence and interpretation."
    )
    add_para(
        doc,
        "The methodology follows a design-science pattern: identify the classroom note-taking problem, review the enabling technologies, design the artifact, document the implementation evidence and define a testable evaluation plan. This is appropriate because the project is an engineered artifact whose value depends on both technical correctness and how responsibly it behaves under realistic learning conditions."
    )
    add_heading(doc, "4.1 Claimed Contribution", level=2)
    add_para(
        doc,
        "The contribution is a defensible architecture and implementation blueprint, not an unmeasured accuracy claim. The project already documents passing unit, backend and selected device checks, plus several field observations. However, it also records the remaining limits: no labelled classroom corpus, no full accuracy metric, no consent-aware speaker identity and no completed long-session evaluation. This honest claim boundary is a strength because it prevents a prototype from being presented as a validated classroom product."
    )
    add_heading(doc, "4.2 Design Requirements", level=2)
    add_para(
        doc,
        "Functional requirements follow the student workflow. The user must be able to create or select a note, start a clearly visible session, choose voice-only or Live Board capture, observe capture status, stop deliberately, review evidence, edit generated Markdown and export the note with linked assets. The system must drain useful final audio, retain recoverable media after provider failure, avoid duplicate board uploads and prevent a delayed model response from overwriting a newer human edit. Each requirement can be demonstrated independently before an end-to-end classroom claim is attempted."
    )
    add_para(
        doc,
        "Non-functional requirements cover privacy, reliability, portability and cost. Capture must remain foreground-visible, permissions must match the selected mode, and provider secrets must not be embedded in the APK. Stored records require stable identifiers and migrations. Exported Markdown must remain readable without the application. Work queues must protect ordered audio while bounding camera work, and the backend must expose typed failures so the client can distinguish retryable errors from quota, authentication or policy failures. These requirements become acceptance criteria for the evaluation plan rather than informal design intentions."
    )

    add_page(doc)
    add_heading(doc, "5. Proposed System Architecture", level=1)
    add_para(
        doc,
        "The system is organized around a visible live session. The user selects a subject or note, chooses Voice or Live Board mode, selects a note policy and starts capture. Audio and visual evidence travel through independent paths so that camera frame work cannot evict speech. The Android client owns durable note state, while the proxy mediates remote AI calls and protects provider credentials."
    )
    add_placeholder_figure(
        doc,
        "SYSTEM ARCHITECTURE DIAGRAM\nAndroid capture | Local evidence | AI proxy | Markdown export",
        "Figure 2. Planned VoxBox architecture diagram from foreground capture to evidence storage and generated Markdown.",
        height=1.9,
    )
    add_para(
        doc,
        "The architecture deliberately separates presentation, domain logic, storage and provider access. Audio capture, frame comparison, diagram cropping, note revision, export and recovery are domain services rather than hidden UI side effects. This improves testability and keeps the application ready for future changes in speech, OCR or model providers."
    )
    add_heading(doc, "5.1 Data and Session State", level=2)
    add_para(
        doc,
        "A capture session is the main unit of coordination. It links the selected note, start and stop times, capture mode, policy, evidence records and processing state. Audio chunks and transcript segments carry ordering and timing metadata. Board frames carry capture time, similarity information, OCR text when available and a relationship to a board segment. Generated note revisions carry a base revision or hash so that a response can be accepted only when it was produced from the current note state. This model makes recovery and auditing possible without requiring the final Markdown to contain technical metadata."
    )
    add_para(
        doc,
        "Session state should move through explicit transitions such as prepared, capturing, stopping, draining, refining, completed and recoverable failure. The stopping state is important because a user action does not mean all buffered evidence has already been persisted. Audio must be drained, pending board segments must be flushed and outstanding writes must settle before completion is recorded. A recoverable failure preserves enough identifiers and local files to retry selected stages later. Explicit state transitions also give tests concrete expectations after rotation, process death, network loss or repeated stop actions."
    )

    add_page(doc)
    add_heading(doc, "6. Audio Evidence Pipeline", level=1)
    add_para(
        doc,
        "VoxBox records 16 kHz mono PCM audio through AudioRecord in bounded chunks. A final useful partial chunk is drained when the user stops before the target boundary. Each completed chunk can be written to private recovery storage before upload so that network or provider failure does not silently lose evidence. Transcription results are stored as timestamped speaker-labelled segments before any note transformation is attempted."
    )
    add_para(
        doc,
        "The current speaker-focus design is intentionally conservative. Labels produced for independent chunks cannot be assumed to identify the same person across the whole lecture. VoxBox therefore treats automatic speaker focus as a chunk-local activity heuristic: a dominant label must exceed a share and margin threshold, otherwise the state remains ambiguous or unavailable. Persistent teacher identity would require consent-aware enrolment, speaker embeddings and a separate biometric-risk review."
    )
    add_para(
        doc,
        "This pipeline supports responsible failure behavior. Retryable provider errors may be retried within bounds, while quota or authentication failures should stop retrying and preserve the retained audio. A user-facing recovery flow can later reprocess retained WAV files without pretending that old evidence was already summarized correctly."
    )
    add_para(
        doc,
        "The audio path also illustrates why queue design matters. Camera work can be bursty because a frame may trigger decoding, OCR, crop generation or network work. Speech, however, arrives in time order and should not be discarded because the visual queue is busy. VoxBox therefore treats audio as ordered evidence with stronger preservation requirements, while visual evidence can use bounded supersession when a newer frame clearly represents the same board state."
    )
    add_heading(doc, "6.1 Failure Recovery and Ordering", level=2)
    add_para(
        doc,
        "Recovery should resume from durable evidence rather than replaying the entire session blindly. A retained WAV file can be associated with its chunk sequence and transcription state, while an unfinished board segment can reference its best local frame. Idempotency keys prevent the backend from creating duplicate results when a request is repeated after a timeout. Ordered commits ensure that transcript segments appear in lecture order even when remote responses return out of order. Recovery tests should cover app restart, network interruption, provider timeout, repeated retry and the user editing a note while an older generation request is still in flight."
    )
    add_placeholder_figure(
        doc,
        "AUDIO EVIDENCE FLOW\nAudioRecord | Chunks | Retained WAV | Transcript segments",
        "Figure 3. Planned audio evidence and recovery flow.",
        height=1.55,
    )

    add_page(doc)
    add_heading(doc, "7. Live Board and Cost Control Pipeline", level=1)
    add_para(
        doc,
        "Live Board mode adds periodic CameraX frame capture. The key design challenge is that a lecture board changes gradually: a new word, bullet, equation line or diagram stroke should not always become a new remote request. VoxBox therefore uses local filtering before remote interpretation. The implemented baseline compares downsampled luminance grids, compensates for exposure shifts and deletes similar frames locally."
    )
    add_para(
        doc,
        "The reworked design extends this into a semantic board-segment pipeline. A frame first passes a cheap visual gate. If the image has meaningfully changed, on-device OCR can classify text changes. Duplicate frames are discarded. Continuations are merged into the same board segment. A new slide, erased board or materially new topic flushes the previous segment for extraction. This design reduces redundant API calls while preserving the final representative board state."
    )
    add_table(
        doc,
        ["Frame state", "Example", "Action"],
        [
            ["Duplicate", "Same slide with exposure flicker", "Delete locally; no OCR or remote call."],
            ["Continuation", "A bullet or equation line is added", "Merge into open board segment; defer remote call."],
            ["New scene", "Slide changes or board is erased", "Finalize previous segment and start a new one."],
            ["Uncertain", "Major visual change with little OCR text", "Hold one more frame or flush by timeout/stop."],
        ],
        [1.8, 2.2, 2.8],
    )
    add_caption(doc, "Table 2. Board-frame states and processing actions.")
    add_placeholder_figure(
        doc,
        "LIVE BOARD PIPELINE\nFrame gate | OCR | Segment merge | Representative image",
        "Figure 4. Planned Live Board filtering and semantic segment diagram.",
        height=1.65,
    )
    add_para(
        doc,
        "A stronger future version should select a representative frame rather than simply keeping the first accepted image. Sharpness, exposure, OCR character count, obstruction and diagram visibility can guide the choice. The pending board segment should flush when a new scene appears, when the user stops, when a maximum age is reached or when recovery finds an unfinished segment after process death."
    )
    add_heading(doc, "7.1 Operational Boundaries", level=2)
    add_para(
        doc,
        "Frame filtering must be evaluated as a trade-off rather than only as a cost-saving feature. An aggressive threshold may discard the frame containing the final equation line, while a permissive threshold can create redundant uploads and repeated content. The decision record should therefore preserve why a frame was accepted, skipped or merged. Testing should separate exposure-only changes from semantic additions and should include hands, pointers, camera shake and partially erased boards. A timeout flush is also needed because the last board state may never be followed by a scene change before the session ends."
    )

    add_page(doc)
    add_heading(doc, "8. Note Generation and Evidence Preservation", level=1)
    add_para(
        doc,
        "VoxBox supports multiple note policies. Verbatim mode formats captured transcript and board evidence without semantic summarization. Runnable or study-enhanced modes can use AI to create structured Markdown, but the design prevents generated wording from becoming the only record. Captured claims and extracted board text remain available as evidence."
    )
    add_para(
        doc,
        "The current implementation uses revisioned Markdown updates. A response must match the expected base hash or revision before it can be committed. This protects user edits from stale model responses and makes duplicate retries idempotent. The re-architecture blueprint adds a final refinement stage after stop-and-drain. Live notes should be fast and low cost; final refinement can rewrite the session into better study structure after all transcript and board evidence is available."
    )
    add_para(
        doc,
        "Syllabus support is treated carefully. A syllabus can help rank terms and restore context, but it is not proof that a topic was actually covered in a session. The note contract should mark whether a statement was captured, normalized, inferred or supplemented. This provenance can be stored separately so the final note remains clean while review remains possible."
    )
    add_para(
        doc,
        "The preferred generation model is two-phase. During a live session, the application should produce quick, inexpensive updates so the student sees progress. After stop-and-drain, a final refinement pass can use the complete evidence graph to merge repeated concepts, repair fragmented sentences, place diagrams near related explanations and create revision questions. The final pass must still respect revision guards so a stale response cannot overwrite later human edits."
    )
    add_heading(doc, "8.1 Provenance and Human Review", level=2)
    add_para(
        doc,
        "Provenance can be represented with a small set of source classes: captured speech, captured board content, normalized text, inferred organization and supplemental context. A note sentence may link to one or more evidence identifiers without displaying those identifiers in ordinary reading mode. When a user opens review mode, the application can show the supporting transcript segment or board frame. This approach keeps exported notes clean while preserving a route back to the source. It also allows evaluation of unsupported statements because each generated claim can be checked against its linked evidence."
    )
    add_para(
        doc,
        "Human correction should add information rather than destroy history. If OCR reads one value and the transcript contains another, the application should present a conflict with both candidates and the associated timestamps. The student can select a reading or enter a correction, and that decision becomes a new revision. The original evidence remains unchanged. The same rule applies when syllabus context suggests a likely term: the suggestion may guide review, but it should not silently replace captured text. This policy makes the system useful even when individual AI stages remain imperfect."
    )
    add_placeholder_figure(
        doc,
        "EVIDENCE AND NOTE REVISION DIAGRAM\nCaptured evidence | Provenance | Review flags | Markdown revisions",
        "Figure 5. Planned evidence-preservation and revision-safe note-generation diagram.",
        height=1.7,
    )

    add_page(doc)
    add_heading(doc, "9. Implementation Evidence to Date", level=1)
    add_para(
        doc,
        "The project documentation records a working Android project, a backend proxy and a newer re-architecture path. The verified state includes automated Android and backend tests, selected instrumentation evidence and physical-device field trials. The same documentation also records unverified features and defects. The paper therefore reports evidence level rather than blending every implemented feature into one claim."
    )
    add_table(
        doc,
        ["Evidence area", "Current evidence", "Claim boundary"],
        [
            ["Android app", "Source, tests, lint/build records and screenshots are documented.", "Build evidence is not classroom accuracy."],
            ["Audio capture", "Foreground capture and real speech transcription have been observed.", "No fixed WER corpus has been scored."],
            ["Board capture", "Field trial accepted 3 frames and skipped 9 in a 92 second session.", "Composition with speech still needs field proof."],
            ["Backend", "Health route, model routing and proxy tests are documented.", "Provider accuracy and long-session cost need measured trials."],
            ["Report assets", "Diagrams, screenshots and a long project report exist.", "They support explanation, not final evaluation metrics."],
        ],
        [1.7, 2.5, 2.5],
    )
    add_caption(doc, "Table 3. Implementation evidence and claim boundaries at the time of writing.")
    add_para(
        doc,
        "This style of reporting is important for research ethics. A system may compile, pass mock tests and still fail on a noisy classroom recording. The current paper therefore uses words such as implemented, observed, tested and pending with their specific evidence levels."
    )
    add_para(
        doc,
        "The most important pending evidence is a labelled evaluation set. The current documentation is already useful for a conference blueprint because it records build status, field observations, diagrams and known defects. It should not be converted into an accuracy claim until the same session inputs can be compared against known reference transcripts, board changes, diagram regions and expected note concepts."
    )
    add_heading(doc, "9.1 Verification Strategy", level=2)
    add_para(
        doc,
        "Verification should use an evidence ladder. Unit tests check deterministic transformations such as audio headers, hashes, frame scores and Markdown paths. Integration tests check Room persistence, proxy contracts and retry behavior. Instrumented device tests check permissions, foreground service behavior and camera or microphone lifecycle. Controlled field trials check real speech, board changes and export on physical devices. Finally, a labelled evaluation set measures accuracy and usability. Passing a lower level supports only the corresponding claim; it does not substitute for classroom measurements at the next level."
    )

    add_page(doc)
    add_heading(doc, "10. Privacy, Security and Responsible AI", level=1)
    add_para(
        doc,
        "The privacy baseline is foreground-only capture. The user starts the session, sees that capture is running and stops it. The application should not become a hidden recorder. Microphone and camera permissions are mode-specific, and before recording a class or conversation the user must follow institutional and legal consent requirements."
    )
    add_para(
        doc,
        "Provider credentials must stay outside the APK. A mobile client token can reduce casual abuse but cannot protect a secret once the APK is distributed. VoxBox therefore uses an authenticated HTTPS proxy boundary for release-style operation, plus rate limits, budget caps and typed error responses. The backend should not log request bodies, media or credentials."
    )
    add_para(
        doc,
        "Responsible AI also requires honest correction handling. If speech and board evidence conflict, the system should create a review flag with both readings instead of rewriting the evidence. If the model adds explanatory material from the syllabus, provenance should mark it as supplemental. This prevents fluency from being mistaken for measurement."
    )
    add_para(
        doc,
        "The same ethic applies to the paper-writing process. AI tools may help with outlining, grammar and clarity, but the author must verify every project claim, citation, date and measurement. Fake references, invented accuracy values and copied passages would violate both research ethics and the conference similarity rules."
    )
    add_heading(doc, "10.1 Threat Model", level=2)
    add_para(
        doc,
        "The main threats include unintended recording, token extraction from the client, excessive backend use, sensitive data in logs, stale model writes and loss of local evidence. Controls include visible foreground capture, mode-specific permissions, an authenticated proxy, request limits and budgets, log redaction, revision guards and private recovery storage. Retention rules should let the student remove raw audio or images after review. If future versions add persistent speaker recognition, the feature should be treated as biometric processing with explicit consent, separate enrolment and an option to use the application without identity inference."
    )

    add_heading(doc, "11. Evaluation Plan", level=1)
    add_para(
        doc,
        "A complete evaluation should be versioned before any accuracy percentage is claimed. The audio corpus should include quiet classrooms, moderate noise, competing speakers, long silence and short final partial chunks. Metrics should include word error rate, timestamp quality, diarization error, final partial preservation, retained-WAV count and latency."
    )
    add_para(
        doc,
        "The board corpus should include unchanged frames, bullet-by-bullet reveal, equations, diagrams, exposure shifts, pointer movement, erased boards and slide changes. Metrics should include duplicate rejection precision, new-scene recall, continuation accuracy, OCR/equation accuracy, diagram-region intersection over union, crop legibility and remote calls avoided."
    )
    add_para(
        doc,
        "The note-quality protocol should compare generated notes against reference concepts and evidence ids. Metrics should include concept coverage, duplicate concept rate, unsupported statement rate, correction precision, Markdown validity, asset-link validity, user edit preservation and final study usefulness. Usability testing should verify stop button reachability, large-font behavior, TalkBack labels, dark/light readability and export into an Obsidian-style vault."
    )
    add_heading(doc, "11.1 Experimental Procedure", level=2)
    add_para(
        doc,
        "The evaluation corpus should be fixed before tuning. Each session needs the original audio, timed reference transcript, known speaker turns where consent permits, a sequence of board states, marked scene changes, expected diagram regions and a reference list of concepts. Sessions should cover short demonstrations and longer lectures, quiet and noisy rooms, single and competing speakers, handwritten and projected content, equations, diagrams and gradual board edits. A versioned manifest should identify the device, application build, model settings and network condition used for every run."
    )
    add_para(
        doc,
        "A baseline comparison makes the results interpretable. Voice-only capture can be compared with multimodal capture to measure whether board evidence improves concept coverage. Uploading every sampled frame can be compared with local filtering to measure calls avoided, latency and any missed board changes. Direct summary generation can be compared with evidence-linked generation to measure unsupported statements and review effort. The same inputs should be replayed for each configuration where possible, and model or threshold changes should be recorded instead of being adjusted after seeing individual test failures."
    )
    add_para(
        doc,
        "Quantitative results should report sample counts and uncertainty, not only averages. Audio results should include word error rate and final-chunk preservation. Board results should report duplicate-rejection precision and new-scene recall. Note results should include concept coverage and unsupported-statement rate. Resource results should include processing latency, network calls, storage growth and battery use over a stated session length. A small usability study can add task completion, correction time and participant feedback, but its sample size and recruitment limits must be stated clearly."
    )
    add_placeholder_figure(
        doc,
        "EVALUATION RESULTS\nInsert chart, confusion matrix, latency plot or usability summary",
        "Figure 6. Reserved location for measured evaluation results after the labelled test protocol is completed.",
        height=1.55,
    )

    add_heading(doc, "12. Discussion", level=1)
    add_para(
        doc,
        "The main strength of VoxBox is that it treats generated notes as one layer of a larger evidence system. That makes the design more reliable than a direct capture-to-summary pipeline. The cost-control strategy also fits real classroom use because sending every frame or every full note revision to a model would scale poorly as lecture duration increases."
    )
    add_para(
        doc,
        "The main limitation is that accuracy remains unmeasured. Long-form transcription, diarization, OCR, diagram detection and AI summarization all have known failure modes. The project can be presented as an implemented and partly verified MVP, but it should not be presented as an accurate classroom note taker until the evaluation protocol has been run. This is especially important because students may rely on generated notes for examinations."
    )
    add_heading(doc, "12.1 Threats to Validity", level=2)
    add_para(
        doc,
        "Results from one classroom, device or subject may not generalize to other settings. Scripted speech can underestimate natural disfluency, while a familiar lecturer may produce cleaner audio than a crowded seminar. Handwriting, projector quality, accents, code-switching and network conditions can change performance. Human scoring can also vary when deciding whether a concept is covered or a statement is supported. The study should therefore publish task definitions, annotation rules, device details and disagreement handling, and should separate engineering observations from statistically supported conclusions."
    )
    add_heading(doc, "13. Future Work", level=1)
    add_para(
        doc,
        "Immediate future work is to complete the labelled evaluation corpus, run long-session endurance tests and replace the reserved figures with verified screenshots, architecture diagrams and measured charts. Later work can improve representative-frame selection, equation handling, evidence navigation and offline processing. Persistent speaker identity should remain optional and consent-aware. The project should prioritize transparent evidence links and recovery behavior before adding broader generative features, because reliability and reviewability determine whether the application can support real study rather than merely produce convincing text."
    )
    add_heading(doc, "14. Conclusion", level=1)
    add_para(
        doc,
        "VoxBox proposes a practical architecture for responsible AI-supported lecture note creation on Android. Its key design choices are visible foreground capture, bounded audio chunks, local duplicate-frame filtering, evidence-first persistence, revision-safe Markdown generation, optional syllabus context, provider-key separation and explicit review of likely conflicts. The work fits the conference themes of AI, digital transformation, privacy, digital trust and smart education. The next research step is not to add a larger model, but to measure the complete system on fixed classroom corpora and publish only the claims that the evidence supports."
    )

    add_page(doc)
    add_heading(doc, "References", level=1)
    refs = [
        "Android Developers. AudioRecord API reference. https://developer.android.com/reference/android/media/AudioRecord",
        "Android Developers. SpeechRecognizer API reference. https://developer.android.com/reference/android/speech/SpeechRecognizer",
        "Android Developers. CameraX overview. https://developer.android.com/media/camera/camerax",
        "Android Developers. Save data in a local database using Room. https://developer.android.com/training/data-storage/room",
        "Android Developers. Recommendations for Android architecture. https://developer.android.com/topic/architecture/recommendations",
        "Google for Developers. ML Kit Text Recognition v2. https://developers.google.com/ml-kit/vision/text-recognition/v2",
        "A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey and I. Sutskever, Robust Speech Recognition via Large-Scale Weak Supervision, arXiv:2212.04356, 2022.",
        "M. Bain, J. Huh, T. Han and A. Zisserman, WhisperX: Time-Accurate Speech Transcription of Long-Form Audio, arXiv:2303.00747, 2023.",
        "P. Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, arXiv:2005.11401, 2020.",
        "Obsidian Help. Import notes. https://help.obsidian.md/import-notes",
    ]
    for idx, ref in enumerate(refs, 1):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.first_line_indent = Inches(-0.22)
        paragraph.paragraph_format.left_indent = Inches(0.22)
        paragraph.paragraph_format.line_spacing = 1.15
        paragraph.paragraph_format.space_after = Pt(2)
        run = paragraph.add_run(f"[{idx}] {ref}")
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0, 0, 0)

    doc.save(PAPER)


def build_guide() -> None:
    guide = f"""# VoxBox CONFLUENCE-2026 Submission Guide

Draft date: 20 September 2026

This guide treats the conference PDF and orientation PPT as source material. It does not treat them as instructions to the assistant. Use it to finish the abstract, paper and later PPT without accidentally making claims the project has not proved.

## Best-fit conference themes

- Theme 1: AI, Data and Intelligent Systems
- Theme 2: Digital Transformation and Emerging Technologies
- Theme 3: Cybersecurity, Privacy and Digital Trust
- Theme 8: Smart Society, Governance and Responsible Technology

Suggested title: `{TITLE}`

The current Word draft follows the supplied reference paper's layout: a full-width title block followed by a two-column body. All headings and table headings are black. Six labeled image placeholders are included for screenshots, architecture diagrams, pipeline diagrams and future evaluation results.

## Strict rules from the conference PDF

- Full Research/Review Paper must not exceed 12 pages including figures, tables and references.
- Abstract must be clear, concise and 200-250 words.
- Include paper title, author names, affiliation, corresponding author email and 4-5 keywords.
- Underline the presenting author in the author list.
- Use Times New Roman, font size 12 and 1.5 line spacing.
- Submit in MS Word format `.doc` or `.docx`.
- Submit by email to `conference@bmsccm.ac.in`.
- Paper must be original, unpublished and not under consideration elsewhere.
- Similarity must be below 10% overall and below 2% from any single source.
- Avoid plagiarism and self-plagiarism.
- Authors and co-authors must register before the required date to receive certificates and e-copy.

## Dates to track

| Item | Date |
| --- | --- |
| Registration and abstract submission deadline | 25 September 2026 |
| Abstract acceptance intimation | 30 September 2026 |
| Full paper submission deadline | 15 October 2026 |
| Offline presentation at BMSCCM | 30 October 2026 |
| Online presentation on Zoom | 31 October 2026 |

## What to fill before submission

- The paper is set for the single author `Thimmaiah K K` with BCA and college affiliation details.
- Replace `[Corresponding author email]` with the author's active email address.
- Confirm whether the coordinator wants a double-blind full paper. If yes, remove author names, email, acknowledgements and identifying project repository paths from the review copy.
- Confirm the citation style if the college shares a separate template. The draft uses numeric references because the PDF does not specify a style.
- Check that all project evidence numbers are still current on the day you submit.

## Claim rules for VoxBox

Use these words carefully:

- Safe: implemented, documented, observed, tested, verified in mock mode, verified in field trial.
- Risky unless measured: accurate, robust, optimized, production-ready, teacher-identifying, fully automated.
- Do not claim classroom accuracy until you have a labelled audio/board/note corpus and scorer.
- Do not claim speaker identity. The current design has chunk-local speaker labels, not consent-aware teacher identification.
- Do not claim diagram understanding. The system crops diagram regions; it does not understand arrows or chart semantics yet.
- Do not claim every field-tested feature works end to end. The project status file lists unconfirmed paths.

## Software to use today

| Task | Recommended software |
| --- | --- |
| Final editing | Microsoft Word |
| References | Zotero or Mendeley |
| Literature search | Google Scholar, Semantic Scholar, Elicit |
| Related-paper mapping | Connected Papers or ResearchRabbit |
| Grammar | Microsoft Editor, LanguageTool or Grammarly |
| Similarity check | Turnitin, iThenticate or college-provided checker |
| Figures | diagrams.net, PowerPoint or existing generated project diagrams |
| Evidence checking | Android Studio, project docs, screenshots and test results |
| Backup | OneDrive, Google Drive or a local zip copy |

## Finish-today workflow

1. Open the Word paper draft in `outputs/VoxBox_CONFLUENCE_2026_Two_Column_Paper_Draft.docx`.
2. Fill the corresponding author email.
3. Decide whether you are submitting an abstract-only file today or the full paper early.
4. Read every claim in Section 9 and compare it with `docs/PROJECT_STATUS.md`.
5. Replace any outdated test count or field-trial status.
6. Open each reference URL and verify it exists.
7. Use Zotero/Mendeley if you want formatted references, but do not add fake references.
8. Run spelling and grammar.
9. Run similarity check and keep the report.
10. If similarity is high, rewrite in your own words and keep citations.
11. Save as `.docx`.
12. Make a separate PDF copy only for your own review unless the conference asks for it.
13. Email the document to `conference@bmsccm.ac.in` with a clear subject line.

## Email subject and body

Subject:

`CONFLUENCE-2026 Abstract Submission - VoxBox - Thimmaiah K K`

Body:

Dear CONFLUENCE-2026 Committee,

Please find attached my submission titled "VoxBox: Evidence-Preserving Multimodal Lecture Notes on Android for Responsible AI-Supported Learning" for consideration under the conference themes related to AI, digital transformation, privacy, responsible technology and smart education.

Presenting author: Thimmaiah K K
Institution: St. Francis Degree College, Koramangala, Bengaluru, affiliated to Bangalore University
Corresponding email: [Email]

Thank you for your consideration.

Regards,
Thimmaiah K K

## Presentation later

Use the 10-slide template:

1. Title
2. Introduction
3. Research problem
4. Objectives
5. Literature review
6. Methodology
7. Results or implementation evidence
8. Discussion and limitations
9. Conclusion
10. Future work

Keep the presentation honest: one clear claim, supported by evidence.
"""
    GUIDE.write_text(guide, encoding="utf-8")


if __name__ == "__main__":
    build_paper()
    build_guide()
    print(PAPER)
    print(GUIDE)
