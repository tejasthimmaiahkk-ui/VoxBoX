package me.thimmaiah.voxbox.audio

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * Second-order Butterworth high-pass filter applied to little-endian PCM16 in place.
 *
 * Classroom noise is bottom-heavy: ceiling fans, projector fans, air conditioning, traffic rumble,
 * mains hum and the thump of a phone being handled all sit below about 120 Hz, while speech carries
 * its intelligibility from roughly 300 Hz upward. Removing that band before the audio is chunked
 * keeps the adaptive noise floor (and so the voice-activity decision) tracking the lecturer rather
 * than the fan, and gives the transcription model a cleaner signal. The platform NoiseSuppressor,
 * where the device has one, still runs first; this is a cheap, predictable stage on top of it.
 *
 * State carries across calls, so a continuous stream filtered buffer by buffer is identical to the
 * same stream filtered in one piece.
 */
internal class HighPassFilter(sampleRate: Int, cutoffHz: Double = 120.0) {
    private val b0: Double
    private val b1: Double
    private val b2: Double
    private val a1: Double
    private val a2: Double
    private var x1 = 0.0
    private var x2 = 0.0
    private var y1 = 0.0
    private var y2 = 0.0

    init {
        require(sampleRate > 0 && cutoffHz > 0 && cutoffHz < sampleRate / 2.0)
        // RBJ audio-EQ cookbook high-pass, Q = 1/sqrt(2) (Butterworth).
        val w0 = 2 * PI * cutoffHz / sampleRate
        val alpha = sin(w0) / (2 * (1 / sqrt(2.0)))
        val cosW0 = cos(w0)
        val a0 = 1 + alpha
        b0 = (1 + cosW0) / 2 / a0
        b1 = -(1 + cosW0) / a0
        b2 = (1 + cosW0) / 2 / a0
        a1 = -2 * cosW0 / a0
        a2 = (1 - alpha) / a0
    }

    fun process(pcm: ByteArray, offset: Int = 0, count: Int = pcm.size - offset) {
        require(offset >= 0 && count >= 0 && offset + count <= pcm.size)
        var index = offset
        val end = offset + count - 1
        while (index < end) {
            val sample = ((pcm[index + 1].toInt() shl 8) or (pcm[index].toInt() and 0xFF)).toShort().toDouble()
            val output = b0 * sample + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            x2 = x1
            x1 = sample
            y2 = y1
            y1 = output
            val clipped = output.coerceIn(Short.MIN_VALUE.toDouble(), Short.MAX_VALUE.toDouble()).toInt()
            pcm[index] = (clipped and 0xFF).toByte()
            pcm[index + 1] = (clipped shr 8 and 0xFF).toByte()
            index += 2
        }
    }
}

/**
 * Rough speech-to-noise ratio for one chunk, from its loudest 20 ms frame and its adaptive floor.
 * Returns null when the floor is digital silence and the ratio is meaningless.
 */
internal fun chunkSnrDb(peakRms: Int, floorRms: Int): Double? {
    if (peakRms <= 0 || floorRms <= 0) return null
    return 20 * log10(peakRms.toDouble() / floorRms.toDouble())
}

/** Below this, speech barely clears the room: transcription errors climb sharply. */
internal const val NOISY_ROOM_SNR_DB = 12.0
