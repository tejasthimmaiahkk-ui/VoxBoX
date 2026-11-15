package me.thimmaiah.voxbox.reader

import org.junit.Assert.assertEquals
import org.junit.Test

class CleanViewTest {
    @Test
    fun reviewDetailsAreHiddenAndLessonContentStays() {
        val note = listOf(
            "## Algebra",
            "",
            "> [!important] IMP · 5 marks",
            "> - x × x = x²",
            "",
            "> [!note] Auto-corrected by AI · 95% confident",
            "> - **Was:** x' · x'",
            "",
            "> [!warning] Fact check",
            "> - **Said:** The answer is 3.",
            "",
            "> [!tip] AI clarification",
            "> Exponents add when bases match.",
            "",
            "![Board](note-assets/a.jpg)",
            "",
            "> [!info] Diagram check · cut off",
            "> missing layers",
            "",
            "Next topic.",
            "",
            "### End-of-session check",
            "> Automated review",
            "- **Formula · warning:** x",
            "  - Issue: y",
        ).joinToString("\n")

        assertEquals(
            listOf(
                "## Algebra",
                "",
                "> [!important] IMP · 5 marks",
                "> - x × x = x²",
                "",
                "> [!tip] AI clarification",
                "> Exponents add when bases match.",
                "",
                "![Board](note-assets/a.jpg)",
                "",
                "Next topic.",
            ).joinToString("\n"),
            cleanNoteMarkdown(note),
        )
    }
}
