package me.thimmaiah.voxbox.board

import java.util.Base64
import me.thimmaiah.voxbox.session.insertAfterImage
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DiagramCheckTest {
    private val png = byteArrayOf(0x89.toByte(), 0x50, 0x4E, 0x47, 1, 2, 3)

    @Test
    fun aCutOffDiagramWithAReferenceIsParsedWithItsAttribution() {
        val body = """
            {"quality":"cut_off","issues":"Layers 1 and 2 are outside the crop.","canonicalName":"OSI reference model",
             "reference":{"imageBase64":"${Base64.getEncoder().encodeToString(png)}","mimeType":"image/png",
             "title":"Osi-model-jb.svg","sourceUrl":"https://commons.wikimedia.org/wiki/File:Osi-model-jb.svg",
             "author":"Gorivero","license":"CC BY-SA 3.0","matchConfidence":0.9},"warnings":[],"source":"openrouter"}
        """.trimIndent()
        val check = parseDiagramCheck(body)
        assertEquals("cut_off", check.quality)
        assertEquals(png.toList(), check.reference!!.imageBytes.toList())
        assertEquals("CC BY-SA 3.0", check.reference!!.license)

        val markdown = diagramCheckMarkdown(check, "assets/n1/crop-reference.png")
        assertTrue(markdown.startsWith("> [!info] Diagram check · cut off\n> Layers 1 and 2 are outside the crop."))
        assertTrue(markdown.contains("![Reference: OSI reference model](assets/n1/crop-reference.png)"))
        assertTrue(markdown.contains("Osi-model-jb.svg by Gorivero, CC BY-SA 3.0, Wikimedia Commons (commons.wikimedia.org/wiki/File:Osi-model-jb.svg)"))
    }

    @Test
    fun aClearDiagramAddsNothingAndAnUnsupportedReferenceIsDropped() {
        assertEquals("", diagramCheckMarkdown(parseDiagramCheck("""{"quality":"clear"}"""), null))
        val odd = parseDiagramCheck("""{"quality":"unclear","reference":{"imageBase64":"AAAA","mimeType":"image/svg+xml"}}""")
        assertNull(odd.reference)
        assertTrue(diagramCheckMarkdown(odd, null).contains("No matching openly licensed reference"))
    }

    @Test
    fun theCheckIsPlacedUnderItsOwnCrop() {
        val note = "## Networks\n\n![Board diagram](assets/a.jpg)\n\nMore text.\n\n![Other](assets/b.jpg)"
        val out = insertAfterImage(note, "assets/a.jpg", "> [!info] Diagram check · cut off")
        assertTrue(out.indexOf("Diagram check") in out.indexOf("assets/a.jpg")..out.indexOf("More text."))
        assertTrue(insertAfterImage("x", "missing.jpg", "B").endsWith("B\n"))
    }
}
