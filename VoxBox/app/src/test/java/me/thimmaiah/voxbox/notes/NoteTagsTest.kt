package me.thimmaiah.voxbox.notes

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class NoteTagsTest {
    private val note = listOf(
        "## Newton's laws",
        "",
        "> [!important] IMP · 5 marks",
        "> - F = ma",
        "",
        "Inertia keeps a body at rest. #definition",
        "",
        "Plain paragraph with \$x #notatag\$ maths and colour #ff0000.",
        "",
        "## Momentum #formula",
        "- p = mv",
        "- vector quantity",
        "",
        "## Next",
        "Untagged.",
    ).joinToString("\n")

    @Test
    fun impCalloutsAndTagsBecomeSections() {
        val sections = extractTaggedSections("n1", "Physics", note)

        val imp = sections.single { it.tag == IMP_TAG }
        assertEquals("Newton's laws", imp.context)
        assertTrue(imp.markdown.startsWith("> [!important] IMP · 5 marks"))

        val definition = sections.single { it.tag == "definition" }
        assertEquals("Inertia keeps a body at rest. #definition", definition.markdown)

        val formula = sections.single { it.tag == "formula" }
        assertEquals("## Momentum #formula\n- p = mv\n- vector quantity", formula.markdown)

        assertTrue(sections.none { it.tag == "notatag" || it.tag.startsWith("ff") })
    }

    @Test
    fun summaryPutsImpFirst() {
        val sections = extractTaggedSections("a", "A", note) + extractTaggedSections("b", "B", "x #definition")
        assertEquals(listOf("IMP" to 1, "definition" to 2, "formula" to 1), tagSummary(sections))
    }
}
