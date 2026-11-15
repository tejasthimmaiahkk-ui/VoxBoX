package me.thimmaiah.voxbox.audio

import kotlin.math.PI
import kotlin.math.sin
import org.junit.Assert.assertTrue
import org.junit.Test

class HighPassFilterTest {
    private fun tone(hz: Double, seconds: Double = 1.0, amplitude: Int = 8_000): ByteArray {
        val samples = (16_000 * seconds).toInt()
        val bytes = ByteArray(samples * 2)
        for (i in 0 until samples) {
            val value = (amplitude * sin(2 * PI * hz * i / 16_000)).toInt()
            bytes[2 * i] = (value and 0xFF).toByte()
            bytes[2 * i + 1] = (value shr 8 and 0xFF).toByte()
        }
        return bytes
    }

    private fun rmsAfterSettling(pcm: ByteArray): Double = frameRms(pcm.copyOfRange(pcm.size / 2, pcm.size), pcm.size / 2)

    @Test
    fun fanHumIsRemovedAndSpeechBandPasses() {
        val hum = tone(50.0)
        val voice = tone(1_000.0)
        val humBefore = rmsAfterSettling(hum)
        val voiceBefore = rmsAfterSettling(voice)
        HighPassFilter(16_000).process(hum)
        HighPassFilter(16_000).process(voice)
        assertTrue("50 Hz should drop by over 12 dB", rmsAfterSettling(hum) < humBefore / 4)
        assertTrue("1 kHz should be nearly untouched", rmsAfterSettling(voice) > voiceBefore * 0.95)
    }

    @Test
    fun filteringInPiecesEqualsFilteringAtOnce() {
        val whole = tone(300.0, seconds = 0.2)
        val pieces = whole.copyOf()
        HighPassFilter(16_000).process(whole)
        val filter = HighPassFilter(16_000)
        filter.process(pieces, 0, 1_000)
        filter.process(pieces, 1_000, pieces.size - 1_000)
        assertTrue(whole.contentEquals(pieces))
    }

    @Test
    fun snrIsMeasuredFromPeakOverFloor() {
        assertTrue(chunkSnrDb(1_000, 100)!! in 19.9..20.1)
        assertTrue(chunkSnrDb(0, 100) == null)
    }
}
