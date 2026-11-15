package me.thimmaiah.voxbox.session

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class SyllabusSourceTest {
    @Test
    fun pdfPhotoAndTextSyllabiAreRecognised() {
        assertEquals(SyllabusSource.PDF, syllabusSourceFor("BCA Sem 5.pdf", null))
        assertEquals(SyllabusSource.PDF, syllabusSourceFor("download", "application/pdf"))
        assertEquals(SyllabusSource.IMAGE, syllabusSourceFor("IMG_2041.jpg", "image/jpeg"))
        assertEquals(SyllabusSource.TEXT, syllabusSourceFor("syllabus.md", "application/octet-stream"))
        assertEquals(SyllabusSource.TEXT, syllabusSourceFor("units", "text/plain"))
        assertNull(syllabusSourceFor("deck.pptx", "application/vnd.ms-powerpoint"))
    }
}
