package me.thimmaiah.voxbox.reader

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class DiagramLinkTest {

    @Test
    fun findsEveryImageLinkWithItsCaption() {
        val markdown = """
            Some prose.

            ![Tangent graph](note-assets/n1/a.jpg)

            More prose.

            ![](note-assets/n1/b.png)
        """.trimIndent()

        val links = findDiagramLinks(markdown)

        assertEquals(2, links.size)
        assertEquals("Tangent graph", links[0].alt)
        assertEquals("note-assets/n1/a.jpg", links[0].path)
        assertEquals("", links[1].alt)
    }

    @Test
    fun proseSurvivesWithoutTheLinkSyntax() {
        val markdown = "Before.\n\n![Graph](note-assets/a.jpg)\n\nAfter."

        val prose = withoutDiagramLinks(markdown)

        assertTrue(prose.contains("Before."))
        assertTrue(prose.contains("After."))
        assertTrue(!prose.contains("note-assets"))
        assertTrue(!prose.contains("!["))
    }

    // Note text is model output, and a path is the one part of it that could reach outside the
    // app's own storage. These are the cases that must never resolve.

    @Test
    fun aPathEscapingPrivateStorageIsRejected() {
        val root = File("/data/data/app/files")

        assertNull(resolveAsset(root, "../../../etc/passwd"))
        assertNull(resolveAsset(root, "note-assets/../../secrets.txt"))
        assertNull(resolveAsset(root, "/etc/passwd"))
        assertNull(resolveAsset(root, "content://media/external/1"))
        assertNull(resolveAsset(root, "   "))
    }

    @Test
    fun anOrdinaryRelativeAssetPathResolvesUnderPrivateStorage() {
        val root = File("/data/data/app/files")

        val resolved = resolveAsset(root, "./note-assets/n1/a.jpg")

        assertTrue(resolved!!.path.replace('\\', '/').endsWith("files/note-assets/n1/a.jpg"))
    }

    @Test
    fun picturesStayInReadingOrderAndCalloutsStaySeparate() {
        val markdown = "> [!important] IMP\n> F = ma\n\n> [!warning] Fact check\n> x\n\n![Board](note-assets/a.jpg)\n\n" +
            "> [!info] Diagram check · cut off\n> missing layers\n\n![Reference: OSI](note-assets/a-reference.png)\n\nCredit."
        val segments = splitAroundDiagramLinks(markdown)

        assertEquals(5, segments.size)
        assertTrue((segments[0] as NoteSegment.Prose).markdown.contains("\n\n> [!warning]"))
        assertEquals("note-assets/a.jpg", (segments[1] as NoteSegment.Picture).link.path)
        assertTrue((segments[2] as NoteSegment.Prose).markdown.startsWith("> [!info] Diagram check"))
        assertEquals("note-assets/a-reference.png", (segments[3] as NoteSegment.Picture).link.path)
        assertEquals("Credit.", (segments[4] as NoteSegment.Prose).markdown)
    }
}
