package me.thimmaiah.voxbox.network

import java.io.File

/**
 * A copy of what the latest capture session sent to the AI: the exact image bytes, and the
 * transcript that came back for its audio. Lets the student check that faces were covered.
 * Kept in app-private storage and wiped when the next session starts.
 */
object SentLog {
    @Volatile
    var dir: File? = null

    /** Faces covered in the frame being processed, shown in its file name. */
    @Volatile
    var facesInFrame = 0

    fun clear() {
        runCatching { dir?.listFiles()?.forEach { it.delete() } }
    }

    fun image(jpegBytes: ByteArray, kind: String) {
        val target = dir ?: return
        runCatching {
            target.mkdirs()
            File(target, "${System.currentTimeMillis()}_${kind}_$facesInFrame.jpg").writeBytes(jpegBytes)
        }
    }

    @Synchronized
    fun transcript(lines: List<String>) {
        val target = dir ?: return
        if (lines.isEmpty()) return
        runCatching {
            target.mkdirs()
            File(target, TRANSCRIPT).appendText(lines.joinToString("\n", postfix = "\n"))
        }
    }

    fun readTranscript(): String =
        runCatching { dir?.let { File(it, TRANSCRIPT).takeIf(File::isFile)?.readText() } }.getOrNull().orEmpty()

    fun images(): List<File> =
        dir?.listFiles()?.filter { it.extension == "jpg" }?.sortedBy { it.name }.orEmpty()

    private const val TRANSCRIPT = "transcript.txt"
}
