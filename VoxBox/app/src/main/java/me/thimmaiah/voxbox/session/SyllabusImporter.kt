package me.thimmaiah.voxbox.session

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.provider.OpenableColumns
import com.google.android.gms.tasks.Task
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext

data class ImportedSyllabus(
    val title: String,
    val localRelativePath: String,
    val text: String,
    val sha256: String,
)

/** What kind of file a syllabus arrived as. Exposed for tests. */
internal enum class SyllabusSource { TEXT, PDF, IMAGE }

internal fun syllabusSourceFor(displayName: String, mimeType: String?): SyllabusSource? {
    val extension = displayName.substringAfterLast('.', "").lowercase()
    val mime = mimeType.orEmpty().lowercase()
    return when {
        extension in setOf("md", "markdown", "txt") || mime.startsWith("text/") -> SyllabusSource.TEXT
        extension == "pdf" || mime == "application/pdf" -> SyllabusSource.PDF
        extension in setOf("jpg", "jpeg", "png", "webp", "heic") || mime.startsWith("image/") -> SyllabusSource.IMAGE
        else -> null
    }
}

/**
 * Imports a subject syllabus the AI uses as topic context.
 *
 * Universities hand syllabi out as PDFs and students photograph the notice board, so besides
 * Markdown and plain text this reads PDFs (each page rendered and recognised on the device) and
 * photos (recognised on the device). Nothing is uploaded at import time; the extracted text is
 * stored locally and only relevant excerpts accompany later note requests.
 */
class SyllabusImporter(
    private val context: Context,
    private val maxBytes: Int = 750_000,
    private val maxPdfBytes: Int = 20_000_000,
    private val maxPdfPages: Int = 20,
) {
    suspend fun import(uri: Uri): ImportedSyllabus = withContext(Dispatchers.IO) {
        val displayName = queryDisplayName(uri).ifBlank { "Imported syllabus" }
        val source = syllabusSourceFor(displayName, context.contentResolver.getType(uri))
        requireNotNull(source) { "Choose a PDF, a photo, or a Markdown/text syllabus." }
        val text = when (source) {
            SyllabusSource.TEXT -> readText(uri)
            SyllabusSource.PDF -> recognisePdf(uri)
            SyllabusSource.IMAGE -> recogniseImage(uri)
        }.trim()
        require(text.isNotBlank()) {
            if (source == SyllabusSource.TEXT) "The selected syllabus is empty." else "No readable text was found in that file."
        }
        require('\u0000' !in text) { "The selected file does not look like UTF-8 text." }
        val stored = text.toByteArray(Charsets.UTF_8)
        val hash = sha256(stored)
        val directory = File(context.filesDir, "syllabi").apply {
            if (!exists() && !mkdirs()) error("The local syllabus folder could not be created.")
        }
        val target = File(directory, "$hash.md")
        if (!target.exists()) {
            val temporary = File(directory, ".$hash.tmp")
            try {
                FileOutputStream(temporary).use { output ->
                    output.write(stored)
                    output.fd.sync()
                }
                if (!temporary.renameTo(target)) error("The local syllabus copy could not be committed.")
            } catch (error: Exception) {
                temporary.delete()
                throw error
            }
        }
        ImportedSyllabus(
            title = displayName.substringBeforeLast('.').trim().ifBlank { "Imported syllabus" },
            localRelativePath = "syllabi/$hash.md",
            text = text,
            sha256 = hash,
        )
    }

    private fun readText(uri: Uri): String {
        val bytes = readBounded(uri, maxBytes, "The syllabus exceeds ${maxBytes / 1_000} KB.")
        return bytes.toString(Charsets.UTF_8)
    }

    private fun readBounded(uri: Uri, limit: Int, message: String): ByteArray =
        context.contentResolver.openInputStream(uri)?.use { input ->
            val output = java.io.ByteArrayOutputStream()
            val buffer = ByteArray(16 * 1024)
            var total = 0
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                total += count
                require(total <= limit) { message }
                output.write(buffer, 0, count)
            }
            output.toByteArray()
        } ?: error("The selected syllabus could not be opened.")

    private suspend fun recognisePdf(uri: Uri): String {
        val descriptor = context.contentResolver.openFileDescriptor(uri, "r")
            ?: error("The selected PDF could not be opened.")
        require(descriptor.statSize <= 0 || descriptor.statSize <= maxPdfBytes) {
            "The PDF exceeds ${maxPdfBytes / 1_000_000} MB."
        }
        val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
        return try {
            descriptor.use { fd ->
                val renderer = PdfRenderer(fd)
                try {
                    val out = StringBuilder()
                    for (index in 0 until minOf(renderer.pageCount, maxPdfPages)) {
                        val page = renderer.openPage(index)
                        val bitmap = try {
                            // About 1,600 px wide: enough for ML Kit to read 9-point syllabus text.
                            val scale = 1_600f / page.width.coerceAtLeast(1)
                            val width = (page.width * scale).toInt().coerceAtLeast(1)
                            val height = (page.height * scale).toInt().coerceIn(1, 4_000)
                            Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888).also { target ->
                                target.eraseColor(Color.WHITE)
                                page.render(target, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                            }
                        } finally {
                            page.close()
                        }
                        val pageText = try {
                            recognizer.process(InputImage.fromBitmap(bitmap, 0)).awaitResult().text
                        } finally {
                            bitmap.recycle()
                        }
                        if (pageText.isNotBlank()) out.append("## Page ${index + 1}\n\n").append(pageText).append("\n\n")
                    }
                    out.toString()
                } finally {
                    renderer.close()
                }
            }
        } finally {
            recognizer.close()
        }
    }

    private suspend fun recogniseImage(uri: Uri): String {
        val bytes = readBounded(uri, maxPdfBytes, "The image is too large.")
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
        var sample = 1
        while (maxOf(bounds.outWidth, bounds.outHeight) / sample > 2_400) sample *= 2
        val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size, BitmapFactory.Options().apply { inSampleSize = sample })
            ?: error("The selected image could not be decoded.")
        val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
        return try {
            recognizer.process(InputImage.fromBitmap(bitmap, 0)).awaitResult().text
        } finally {
            bitmap.recycle()
            recognizer.close()
        }
    }

    private fun queryDisplayName(uri: Uri): String = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
            ?.use { cursor ->
                if (cursor.moveToFirst()) cursor.getString(0).orEmpty() else ""
            }.orEmpty()
    }.getOrDefault("")
}

private suspend fun <T> Task<T>.awaitResult(): T = suspendCancellableCoroutine { continuation ->
    addOnSuccessListener { result -> if (continuation.isActive) continuation.resume(result) }
    addOnFailureListener { error -> if (continuation.isActive) continuation.resumeWithException(error) }
    addOnCanceledListener { continuation.cancel(CancellationException("Text recognition was cancelled.")) }
}

internal fun sha256(bytes: ByteArray): String = MessageDigest.getInstance("SHA-256")
    .digest(bytes)
    .joinToString("") { byte -> "%02x".format(byte) }
