package me.thimmaiah.voxbox.notes

import org.junit.Assert.assertEquals
import org.junit.Test

class MarkdownFormattingTest {
    private fun at(text: String, marker: String = "|"): EditState {
        val first = text.indexOf(marker)
        val second = text.indexOf(marker, first + 1)
        val clean = text.replace(marker, "")
        return if (second < 0) EditState(clean, first) else EditState(clean, first, second - 1)
    }

    @Test
    fun headingAppliesToTheLineAndTogglesOff() {
        val once = applyFormat(at("Intro\nNewton|s laws\nEnd"), FormatAction.HEADING)
        assertEquals("Intro\n## Newtons laws\nEnd", once.text)
        assertEquals("Intro\nNewtons laws\nEnd", applyFormat(once, FormatAction.HEADING).text)
        assertEquals("Intro\n### Newtons laws\nEnd", applyFormat(once, FormatAction.SUBHEADING).text)
    }

    @Test
    fun listsReplaceEachOtherAndNumber() {
        val lines = at("|a\n- b\nc|")
        assertEquals("1. a\n2. b\n3. c", applyFormat(lines, FormatAction.NUMBERED).text)
        assertEquals("- a\n- b\n- c", applyFormat(lines, FormatAction.BULLET).text)
        assertEquals("a\nb\nc", applyFormat(at("|## a\n> b\n1. c|"), FormatAction.PLAIN).text)
    }

    @Test
    fun inlineStylesWrapAndUnwrapTheSelection() {
        val bold = applyFormat(at("F = |ma| here"), FormatAction.BOLD)
        assertEquals("F = **ma** here", bold.text)
        assertEquals("F = **ma** here".substring(bold.start, bold.end), "ma")
        assertEquals("x **bold text**", applyFormat(at("x |"), FormatAction.BOLD).text)
        assertEquals("a ==key== b", applyFormat(at("a |key| b"), FormatAction.HIGHLIGHT).text)
        val again = applyFormat(EditState("a **ma** b", 2, 8), FormatAction.BOLD)
        assertEquals("a ma b", again.text)
    }

    @Test
    fun boxesDividersAndTags() {
        assertEquals(
            "Intro\n\n> [!important] IMP\n> Derivation of F = ma\n\nEnd",
            applyFormat(at("Intro\n|Derivation of F = ma|\nEnd"), FormatAction.IMPORTANT).text,
        )
        assertEquals("A\n\n> [!tip] Tip\n> x", applyFormat(at("A\n> [!info] Note\n> |x|"), FormatAction.BOX_GREEN).text)
        assertEquals("A\n\n---\n\nB", applyFormat(at("A\n|\nB"), FormatAction.DIVIDER).text)
        assertEquals("Revise #exam-topic", applyFormat(at("Revise |exam topic|"), FormatAction.TAG).text)
    }
}
