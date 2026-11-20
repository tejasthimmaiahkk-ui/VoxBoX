# Guide's report review — diagnosis and fix plan (not yet applied)

**STATUS 13 Nov 2026: ALL ITEMS APPLIED.** Result is `VoxBox_Project_Report.docx` (+ `.pdf`), 99 pages, rendered and checked in Word. Script: scratchpad `fix_report.py`. Only open item: whether to replace the 1981-2014 references (ask the guide).

File: `D:\CollegeProject\VoxBox_Project_Report.docx` (edited by the user on 13 Nov — patch it, do NOT regenerate with `tools/report-college/build_report.py`).
Backup taken before any change: `VoxBox_Project_Report.BEFORE-GUIDE-FIX-*.docx`. **No fix has been applied yet.**

Structure: 3 sections in `word/document.xml` — (1) cover/title/certificate, (2) prelims, lower-roman, footer rId16, (3) body, arabic, footer rId60. All existing headers/footers are empty or a bare PAGE field. Text width = 10490 twips (A4, left 850, right 567).

## 1. Header/footer
Create `word/header4.xml` (centred, 10 pt TNR, bottom border: "VoxBox: An Intelligent Multimodal System for Continuous Lecture Note Generation Using Voice and Visual Content") and `word/footer6.xml` (top border, "Department of BCA" left, right tab at 10490, PAGE field). Add rels + `[Content_Types].xml` overrides; point sections 2 and 3 at them (default header + footer). Raise top/bottom margin to ~1134, header/footer distance ~454. Leave section 1 (cover/certificate) without header/footer.

## 2. Highlighted / red text on title + certificate pages
9 `<w:highlight>` and 33 red `<w:color>` (FF0000/C00000…), all in paragraphs 0–81 (template placeholders the student filled in). Remove both → black.

## 3. "Keep the result together" (tables split across pages)
All 76 tables ≤ 19 rows. For every table: `<w:cantSplit/>` in each `trPr` (before the existing `<w:jc>`), `<w:keepNext/>` in every cell paragraph (captions come *after* tables, so this also keeps caption attached), `<w:tblHeader/>` on shaded first rows. Add keepNext to paragraphs containing `<w:drawing>`.

## 4. "Why too much space" — Sl No / # / ID column too wide
Root cause: the generator gave every table **equal column widths** (e.g. Table 1.3 `#|Criterion|Outcome` = 3496 each; Tables 2.2–2.5 `ID|Requirement|Pri.|Verification` = ¼ each). Recompute widths from content (short columns like #/ID/Pri. sized to their text, rest proportional to mean cell length, ≥ longest word), set `tblW` 10488 dxa, `tblLayout fixed`, update `gridCol` and every `tcW`. Skip the 1-row image layout tables (17–22, 51–59). No gridSpan/vMerge exist.

## 5. Words far apart
`VBBody` (all body text) and `Caption` styles are `jc="both"` (justified). Table cells are NOT justified. Gaps come from justified lines with long unbreakable tokens (URLs, class names) — also crushed table columns (fixed by §4). Fix: add `<w:doNotExpandShiftReturn/>` to settings compat, left-align reference entries, then render via Word and left-align any remaining body paragraph with visibly stretched lines.

## 6. References "not proper"
15 APA-style entries (paras 2943–2957) but **none is cited anywhere in the body**, and §1.6.7 falsely says they are "grouped by the part of the system each informed". Fix:
- Reference paragraphs: hanging indent 720, left aligned.
- Four "Android Developers. (2026)" entries need 2026a–d (a AudioRecord, b CameraX overview, c Handle configuration changes, d Save data… Room); italicise web-page titles (also Mermaid, OpenRouter).
- Add in-text citations (all anchors verified unique in document.xml):
  - "while also understanding both." → (Kiewra, 1985; Mueller & Oppenheimer, 2014)
  - "the speech carries meaning." → (Mayer, 2009)
  - "rotation handling and zoom persistence" → after "rotation handling" (Android Developers, 2026c)
  - "on clear single-speaker audio." → (Radford et al., 2023)
  - "documents and boards, and they do this well" → "boards (Smith, 2007), and…"
  - "in distributed version control," → (Kung & Robinson, 1981)
  - "is widely documented and is not a novel observation" → after "documented" (Ji et al., 2023)
  - "as speech or non-speech" → (Sohn et al., 1999)
  - "The floor follows the quietest recent frames quickly" → "…, a simplified form of minimum-statistics noise estimation (Martin, 2001),"
  - "writes a fenced Mermaid block" → (Mermaid, 2026)
  - "OpenRouter account with access" → (OpenRouter, 2026)
  - Table 1.8 cells "Room 2.7" (2026d), "CameraX 1.6" (2026b), "AudioRecord" (2026a — appears twice in doc, scope to Table 1.8)
  - Replace "Full citations appear in the References, grouped by the part of the system each informed." with "Each source is cited in APA style where it informed a mechanism; full entries appear in the References."
- Do not cite in the Abstract (paras 257–258). Escape `&` as `&amp;`. Keep pPr/trPr child order schema-valid.
- Open question for the user: this guide earlier rejected old papers (2004) on the review paper; the report cites 1981–2014 foundational works. Ask before replacing.

## 7. Verify
Open in Word via COM (pattern in `tools/report-college/finish_report.ps1`): update fields + TOC/lists twice, save, export PDF, check header fits one line, no split tables, no stretched lines, page count.
