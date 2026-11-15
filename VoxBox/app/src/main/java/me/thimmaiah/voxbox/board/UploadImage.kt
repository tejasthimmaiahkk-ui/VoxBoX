package me.thimmaiah.voxbox.board

import android.graphics.Bitmap
import java.io.ByteArrayOutputStream

/** Longest edge sent to the vision model. It reads well below this; the full frame stays on the phone. */
private const val UPLOAD_MAX_EDGE = 1_600

/**
 * Shrinks a camera frame before upload, upright.
 *
 * Phone frames were sent as captured: about 2 MB each, 2.7 MB as base64, over a classroom mobile
 * connection, and board extraction timed out at 45 s on a live device run. A 1,600 px JPEG is about
 * an eighth of that. Diagram regions come back as fractions of the image, and DiagramCropper cuts
 * them from the full-resolution original after applying the same EXIF rotation, so crop quality is
 * unchanged. Any decoding problem falls back to the original bytes.
 */
internal fun prepareFrameForUpload(jpegBytes: ByteArray): ByteArray = runCatching {
    val upright = decodeOcrBitmap(jpegBytes)
    try {
        val longest = maxOf(upright.width, upright.height)
        val scaled = if (longest > UPLOAD_MAX_EDGE) {
            val factor = UPLOAD_MAX_EDGE.toFloat() / longest
            Bitmap.createScaledBitmap(upright, (upright.width * factor).toInt().coerceAtLeast(1), (upright.height * factor).toInt().coerceAtLeast(1), true)
        } else {
            upright
        }
        try {
            ByteArrayOutputStream().use { out ->
                scaled.compress(Bitmap.CompressFormat.JPEG, 85, out)
                out.toByteArray()
            }.takeIf { it.size in 1 until jpegBytes.size } ?: jpegBytes
        } finally {
            if (scaled !== upright) scaled.recycle()
        }
    } finally {
        upright.recycle()
    }
}.getOrDefault(jpegBytes)
