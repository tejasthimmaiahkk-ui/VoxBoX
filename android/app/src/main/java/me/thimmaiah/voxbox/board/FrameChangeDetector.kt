package me.thimmaiah.voxbox.board

import android.graphics.BitmapFactory
import java.security.MessageDigest
import kotlin.math.abs
import kotlin.math.max

data class FrameChangeMetrics(
    val score: Double,
    val changedFraction: Double,
    val exposureShift: Double,
    /** Score of the most-changed tile, so a small new formula in one corner is not averaged away. */
    val peakTileScore: Double = 0.0,
)

data class FrameChangeDecision(
    val accepted: Boolean,
    val score: Double,
    val fingerprint: String,
    val reason: String,
    internal val candidateToken: Long? = null,
)

/**
 * Compares a tiny luminance sample instead of uploading every scheduled camera frame.
 * The score compensates for a global exposure shift so projector flicker or auto-exposure
 * is less likely to be mistaken for new board content.
 *
 * A frame that differs from the committed board state is not sent straight away. It has to
 * *settle*: the next sample must look like the one that raised the change. This is what
 * separates new board content from a person. Writing appears and stays, and a projector
 * slide changes and stays, so both settle within one interval and are sent. A teacher
 * walking past changes the frame and then keeps changing it, and the frame returns to the
 * committed state once they leave, so nothing is ever uploaded. The cost is one extra
 * sampling interval of latency; the saving is every frame a moving person would have sent.
 */
class FrameChangeDetector(
    /**
     * 64 x 64 since November 2026 (was 32 x 32). At 32 a line of chalk handwriting was a fraction
     * of one cell and averaged into the board around it; at 64, area-averaged rather than
     * bilinear-scaled, a written line still reaches whole cells. Shake tolerance in [compareLuma]
     * is what keeps the finer grid from mistaking hand tremor for change.
     */
    private val sampleSide: Int = 64,
    private val centeredPixelThreshold: Int = 22,
    /**
     * How still two consecutive samples must be, *relative to* how far the board has moved from
     * its committed state, before the change counts as settled.
     *
     * This was an absolute 0.035 and it was wrong. A field log showed a phone held by hand at a
     * static board producing frame-to-frame differences of 0.09 to 0.17 from shake and sensor
     * noise alone, so "settled" was effectively unreachable: a diagram sat on screen for twenty
     * seconds and nine consecutive frames before it was finally captured. A ratio compares like
     * with like — if the drift between two frames is small next to the change from the baseline,
     * the new content is stable, however noisy the camera is.
     */
    private val settleRatio: Double = 0.45,
) {
    private var lastAcceptedLuma: IntArray? = null
    private var lastAcceptedSharpness: Double? = null
    private var pendingCandidate: PendingFrameCandidate? = null
    private var unsettledLuma: IntArray? = null
    private var unsettledCount = 0
    private var nextCandidateToken = 1L

    fun evaluate(jpegBytes: ByteArray, threshold: Double): FrameChangeDecision {
        require(threshold in 0.0..1.0) { "threshold must be between 0 and 1" }
        val frame = decodeLumaSample(jpegBytes, sampleSide)
        return evaluateSample(frame.luma, threshold, frame.sharpness)
    }

    /**
     * @param sharpness edge strength relative to contrast at a finer resolution than [sample]
     *   (see [relativeSharpness]); null skips the blur gate.
     */
    internal fun evaluateSample(sample: IntArray, threshold: Double, sharpness: Double? = null): FrameChangeDecision {
        require(sample.isNotEmpty())
        require(threshold in 0.0..1.0) { "threshold must be between 0 and 1" }
        val fingerprint = perceptualFingerprint(sample)
        val previous = lastAcceptedLuma
        if (previous == null) {
            return acceptedCandidate(
                sample = sample,
                accepted = true,
                score = 1.0,
                fingerprint = fingerprint,
                reason = "First frame establishes the board baseline.",
                sharpness = sharpness,
            )
        }
        val metrics = compareLuma(previous, sample, centeredPixelThreshold)
        if (metrics.score < threshold) {
            // Back at the committed state. Whatever raised the change has gone away again,
            // which is exactly what a person walking through frame looks like.
            unsettledLuma = null
            unsettledCount = 0
            pendingCandidate = null
            return FrameChangeDecision(
                accepted = false,
                score = metrics.score,
                fingerprint = fingerprint,
                reason = "Frame is similar to the last committed board state.",
            )
        }

        val awaiting = unsettledLuma
        if (awaiting == null) {
            unsettledLuma = sample.copyOf()
            unsettledCount = 1
            pendingCandidate = null
            return FrameChangeDecision(
                accepted = false,
                score = metrics.score,
                fingerprint = fingerprint,
                reason = "Board changed; waiting for the next frame to confirm it has settled.",
            )
        }

        // A scene that never settles and a person crossing the board are the same signal, so no
        // threshold can separate them. Automatic capture stays conservative and rejects both; the
        // manual capture button covers the case where the student can see it matters.
        val settling = compareLuma(awaiting, sample, centeredPixelThreshold)
        // A scene that keeps changing for this many samples is content in motion (an animated
        // explanation, a video lecture, writing that never pauses), not a person walking past, who
        // is gone in two or three. Field test, 15 Nov 2026: an algebra short changed on every 3 s
        // sample and only one frame in a minute was ever captured. Take the latest frame instead.
        if (settling.score >= settleRatio * metrics.score && unsettledCount >= MAX_UNSETTLED_SAMPLES) {
            unsettledLuma = null
            unsettledCount = 0
            return acceptedCandidate(
                sample = sample,
                accepted = true,
                score = metrics.score,
                fingerprint = fingerprint,
                reason = "Scene kept changing; capturing the latest frame so moving content is not lost.",
                sharpness = sharpness,
            )
        }
        if (settling.score >= settleRatio * metrics.score) {
            // Still moving between samples: someone is in front of the board, not new content.
            unsettledLuma = sample.copyOf()
            unsettledCount += 1
            pendingCandidate = null
            return FrameChangeDecision(
                accepted = false,
                score = metrics.score,
                fingerprint = fingerprint,
                reason = "Scene is still moving, so no board state is committed yet.",
            )
        }

        // Settled, but is it readable? A phone that is being moved produces a smeared frame that is
        // still "settled" at grid resolution. Sending it wastes a call on unreadable text and a
        // blurred diagram crop, so wait for the next sharp frame of the same board state.
        val reference = lastAcceptedSharpness
        if (sharpness != null && reference != null && reference > MIN_SHARPNESS_FOR_GATE &&
            sharpness < BLUR_RATIO * reference && unsettledCount < MAX_BLUR_WAITS
        ) {
            unsettledLuma = sample.copyOf()
            unsettledCount += 1
            pendingCandidate = null
            return FrameChangeDecision(
                accepted = false,
                score = metrics.score,
                fingerprint = fingerprint,
                reason = "Board change is blurred (camera moving); waiting for a sharp frame.",
            )
        }

        unsettledLuma = null
        unsettledCount = 0
        return acceptedCandidate(
            sample = sample,
            accepted = true,
            score = metrics.score,
            fingerprint = fingerprint,
            reason = "Settled board change detected.",
            sharpness = sharpness,
        )
    }

    /** Commits the comparison baseline only after extraction and note persistence succeed. */
    fun commit(decision: FrameChangeDecision): Boolean {
        val candidate = pendingCandidate ?: return false
        if (!decision.accepted || decision.candidateToken != candidate.token) return false
        lastAcceptedLuma = candidate.sample
        candidate.sharpness?.let { lastAcceptedSharpness = it }
        pendingCandidate = null
        return true
    }

    /** Leaves the last successful baseline unchanged so a failed frame can be retried. */
    fun discard(decision: FrameChangeDecision) {
        if (decision.candidateToken == pendingCandidate?.token) pendingCandidate = null
    }

    fun reset() {
        lastAcceptedLuma = null
        lastAcceptedSharpness = null
        pendingCandidate = null
        unsettledLuma = null
        unsettledCount = 0
        nextCandidateToken = 1L
    }

    /**
     * Captures the next frame whatever the comparison says.
     *
     * Backs the manual capture button: the filter is a cost control, and when the student can see
     * something worth keeping their judgement outranks it.
     */
    fun forceNextCapture() {
        lastAcceptedLuma = null
        unsettledLuma = null
        unsettledCount = 0
    }

    private fun acceptedCandidate(
        sample: IntArray,
        accepted: Boolean,
        score: Double,
        fingerprint: String,
        reason: String,
        sharpness: Double? = null,
    ): FrameChangeDecision {
        val token = nextCandidateToken++
        pendingCandidate = PendingFrameCandidate(token, sample.copyOf(), sharpness)
        return FrameChangeDecision(
            accepted = accepted,
            score = score,
            fingerprint = fingerprint,
            reason = reason,
            candidateToken = token,
        )
    }
}

private data class PendingFrameCandidate(
    val token: Long,
    val sample: IntArray,
    val sharpness: Double? = null,
)

/** A settled frame whose relative sharpness falls below this share of the baseline's is blurred. */
private const val BLUR_RATIO = 0.55

/** A blank board has no edges to lose; the gate only applies when the baseline had some. */
private const val MIN_SHARPNESS_FOR_GATE = 0.05

/** Never hold a change back forever: after this many blurred frames the next one is taken. */
private const val MAX_BLUR_WAITS = 4

/** Consecutive still-moving samples after which the latest frame is taken anyway. */
private const val MAX_UNSETTLED_SAMPLES = 5

/** Weight of the most-changed tile against the whole-frame score. */
private const val LOCAL_WEIGHT = 0.6

/** Grid side is split into this many tiles per axis for the local score. */
private const val TILES_PER_SIDE = 8

internal fun compareLuma(
    previous: IntArray,
    current: IntArray,
    centeredPixelThreshold: Int = 22,
): FrameChangeMetrics {
    require(previous.isNotEmpty() && previous.size == current.size)
    val previousMean = previous.average()
    val currentMean = current.average()
    val exposureShift = abs(currentMean - previousMean) / 255.0
    val side = squareSide(previous.size)
    val deltas = DoubleArray(previous.size) { index ->
        val direct = abs((current[index] - currentMean) - (previous[index] - previousMean))
        if (side == null || direct < centeredPixelThreshold) {
            direct
        } else {
            // Shake tolerance: a cell only counts as changed if no cell in its 3 x 3 neighbourhood of
            // the other frame matches it, in both directions. Hand tremor shifts an edge by about one
            // cell and is forgiven; new writing has nothing nearby to match and is not.
            maxOf(
                nearestMatch(current, index, currentMean, previous, previousMean, side),
                nearestMatch(previous, index, previousMean, current, currentMean, side),
            )
        }
    }
    var centeredDifference = 0.0
    var changed = 0
    for (delta in deltas) {
        centeredDifference += delta
        if (delta >= centeredPixelThreshold) changed += 1
    }
    val meanCenteredDifference = centeredDifference / previous.size / 255.0
    val changedFraction = changed.toDouble() / previous.size
    // Broad small edits and tight high-contrast writing both contribute to the result.
    val globalScore = 0.65 * meanCenteredDifference + 0.35 * changedFraction
    val peakTile = if (side != null) peakTileScore(deltas, side, centeredPixelThreshold) else 0.0
    val score = maxOf(globalScore, LOCAL_WEIGHT * peakTile).coerceIn(0.0, 1.0)
    return FrameChangeMetrics(
        score = score,
        changedFraction = changedFraction,
        exposureShift = exposureShift,
        peakTileScore = peakTile,
    )
}

private fun squareSide(size: Int): Int? {
    val side = kotlin.math.sqrt(size.toDouble()).toInt()
    return if (side * side == size && side >= TILES_PER_SIDE) side else null
}

private fun nearestMatch(
    from: IntArray,
    index: Int,
    fromMean: Double,
    other: IntArray,
    otherMean: Double,
    side: Int,
): Double {
    val x = index % side
    val y = index / side
    val value = from[index] - fromMean
    var best = Double.MAX_VALUE
    for (dy in -1..1) {
        val ny = y + dy
        if (ny < 0 || ny >= side) continue
        for (dx in -1..1) {
            val nx = x + dx
            if (nx < 0 || nx >= side) continue
            val candidate = abs(value - (other[ny * side + nx] - otherMean))
            if (candidate < best) best = candidate
        }
    }
    return best
}

private fun peakTileScore(deltas: DoubleArray, side: Int, centeredPixelThreshold: Int): Double {
    val tile = side / TILES_PER_SIDE
    // Windows overlap by half a tile, so a formula written across a tile boundary is still seen
    // whole by one window instead of a quarter of it by four.
    val stride = maxOf(1, tile / 2)
    var peak = 0.0
    var top = 0
    while (top + tile <= side) {
        var left = 0
        while (left + tile <= side) {
            var sum = 0.0
            var changed = 0
            for (y in top until top + tile) {
                for (x in left until left + tile) {
                    val delta = deltas[y * side + x]
                    sum += delta
                    if (delta >= centeredPixelThreshold) changed += 1
                }
            }
            val cells = tile * tile
            val score = 0.65 * (sum / cells / 255.0) + 0.35 * (changed.toDouble() / cells)
            if (score > peak) peak = score
            left += stride
        }
        top += stride
    }
    return peak
}

/**
 * Mean absolute Laplacian divided by mean absolute gradient. Motion blur flattens second
 * derivatives faster than first derivatives, so this falls when the camera moves; wiping or fading
 * the board scales both together and leaves it where it was, so an erased board is not mistaken
 * for a blurred one.
 */
internal fun relativeSharpness(luma: IntArray, width: Int, height: Int): Double {
    require(luma.size == width * height && width >= 3 && height >= 3)
    var laplacian = 0.0
    var gradient = 0.0
    for (y in 1 until height - 1) {
        for (x in 1 until width - 1) {
            val i = y * width + x
            val left = luma[i - 1]
            val right = luma[i + 1]
            val up = luma[i - width]
            val down = luma[i + width]
            laplacian += abs(left + right + up + down - 4 * luma[i])
            gradient += abs(right - left) + abs(down - up)
        }
    }
    return if (gradient <= 0.0) 0.0 else laplacian / gradient
}

internal fun perceptualFingerprint(luma: IntArray): String {
    require(luma.isNotEmpty())
    val mean = luma.average()
    val bits = ByteArray((luma.size + 7) / 8)
    luma.forEachIndexed { index, value ->
        if (value >= mean) {
            bits[index / 8] = (bits[index / 8].toInt() or (1 shl (7 - index % 8))).toByte()
        }
    }
    return MessageDigest.getInstance("SHA-256")
        .digest(bits)
        .take(8)
        .joinToString("") { byte -> "%02x".format(byte) }
}

internal class DecodedFrame(val luma: IntArray, val sharpness: Double)

private fun decodeLumaSample(jpegBytes: ByteArray, side: Int): DecodedFrame {
    if (jpegBytes.isEmpty()) throw BoardExtractionException("The captured frame was empty.")
    require(side in 8..128) { "sampleSide must be between 8 and 128" }
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    BitmapFactory.decodeByteArray(jpegBytes, 0, jpegBytes.size, bounds)
    if (bounds.outWidth <= 0 || bounds.outHeight <= 0) {
        throw BoardExtractionException("The captured frame could not be decoded for change detection.")
    }
    var sampleSize = 1
    while (max(bounds.outWidth, bounds.outHeight) / sampleSize > side * 8) sampleSize *= 2
    val decoded = BitmapFactory.decodeByteArray(
        jpegBytes,
        0,
        jpegBytes.size,
        BitmapFactory.Options().apply { inSampleSize = sampleSize },
    ) ?: throw BoardExtractionException("The captured frame could not be decoded for change detection.")
    return try {
        val width = decoded.width
        val height = decoded.height
        val pixels = IntArray(width * height)
        decoded.getPixels(pixels, 0, width, 0, 0, width, height)
        val full = IntArray(pixels.size) { index ->
            val color = pixels[index]
            ((color shr 16 and 0xFF) * 299 + (color shr 8 and 0xFF) * 587 + (color and 0xFF) * 114) / 1_000
        }
        DecodedFrame(
            luma = boxAverage(full, width, height, side),
            // Measured at the decoded resolution (up to 8x the grid), where motion blur is visible.
            sharpness = relativeSharpness(full, width, height),
        )
    } finally {
        decoded.recycle()
    }
}

/**
 * Area-averages a luma image into a side x side grid. Every source pixel contributes to exactly one
 * cell, unlike a bilinear scale-down, which samples a few pixels per cell and lets sensor grain and
 * thin strokes alias in and out between frames.
 */
internal fun boxAverage(luma: IntArray, width: Int, height: Int, side: Int): IntArray {
    require(luma.size == width * height && width > 0 && height > 0 && side > 0)
    val sums = LongArray(side * side)
    val counts = IntArray(side * side)
    for (y in 0 until height) {
        val cy = (y.toLong() * side / height).toInt()
        for (x in 0 until width) {
            val cell = cy * side + (x.toLong() * side / width).toInt()
            sums[cell] += luma[y * width + x]
            counts[cell] += 1
        }
    }
    return IntArray(side * side) { index -> if (counts[index] == 0) 0 else (sums[index] / counts[index]).toInt() }
}
