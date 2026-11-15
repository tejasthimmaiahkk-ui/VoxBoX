package me.thimmaiah.voxbox.board

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import com.google.android.gms.tasks.Task
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.face.FaceDetection
import com.google.mlkit.vision.face.FaceDetectorOptions
import java.io.ByteArrayOutputStream
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext

/** A frame with every detected face painted black, ready to leave the phone. */
class MaskedFrame(val jpegBytes: ByteArray, val facesMasked: Int)

class PrivacyFilterException(message: String, cause: Throwable? = null) : Exception(message, cause)

/** Longest edge of the masked frame. It is both what is uploaded and what diagram crops are cut from. */
private const val MASKED_MAX_EDGE = 1_600

/**
 * Blacks out faces before a classroom frame is uploaded.
 *
 * Students and the lecturer appear in board photos; they did not agree to have their faces sent to
 * an AI provider. Face detection runs on the phone (the model is bundled, so nothing is sent to do
 * this) and every face is covered with a generous black box. Only faces are hidden, by design: a
 * lecturer standing at the board stays visible, so whatever they are pointing at or holding still
 * reaches the notes. If the filter cannot run, the frame is not sent at all.
 */
class PrivacyMasker {
    private val faceDetector = FaceDetection.getClient(
        FaceDetectorOptions.Builder()
            .setPerformanceMode(FaceDetectorOptions.PERFORMANCE_MODE_ACCURATE)
            .setMinFaceSize(0.03f)
            .build(),
    )

    suspend fun mask(jpegBytes: ByteArray): MaskedFrame = withContext(Dispatchers.Default) {
        val upright = try {
            decodeOcrBitmap(jpegBytes)
        } catch (error: Exception) {
            throw PrivacyFilterException("The frame could not be decoded for the privacy filter.", error)
        }
        val frame = try {
            val longest = maxOf(upright.width, upright.height)
            val scale = if (longest > MASKED_MAX_EDGE) MASKED_MAX_EDGE.toFloat() / longest else 1f
            Bitmap.createScaledBitmap(
                upright,
                (upright.width * scale).toInt().coerceAtLeast(1),
                (upright.height * scale).toInt().coerceAtLeast(1),
                true,
            ).copy(Bitmap.Config.ARGB_8888, true)
        } finally {
            upright.recycle()
        }
        try {
            val image = InputImage.fromBitmap(frame, 0)
            val faces = try {
                faceDetector.process(image).await()
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                throw PrivacyFilterException("Face detection failed; the frame was not sent.", error)
            }

            // Faces: a generous black box, so hair and ears go too.
            val canvas = Canvas(frame)
            val paint = Paint().apply { color = Color.BLACK; style = Paint.Style.FILL }
            faces.forEach { face ->
                val box = face.boundingBox
                val padX = box.width() * 0.35f
                val padY = box.height() * 0.45f
                canvas.drawRect(RectF(box.left - padX, box.top - padY, box.right + padX, box.bottom + padY), paint)
            }

            val bytes = ByteArrayOutputStream().use { out ->
                frame.compress(Bitmap.CompressFormat.JPEG, 88, out)
                out.toByteArray()
            }
            MaskedFrame(bytes, facesMasked = faces.size)
        } finally {
            frame.recycle()
        }
    }

    fun close() {
        faceDetector.close()
    }
}

private suspend fun <T> Task<T>.await(): T = suspendCancellableCoroutine { continuation ->
    addOnSuccessListener { result -> if (continuation.isActive) continuation.resume(result) }
    addOnFailureListener { error -> if (continuation.isActive) continuation.resumeWithException(error) }
    addOnCanceledListener { continuation.cancel(CancellationException("Privacy filter was cancelled.")) }
}
