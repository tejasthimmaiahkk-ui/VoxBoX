package me.thimmaiah.voxbox.board

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class FrameChangeDetectorTest {
    @Test
    fun identicalFramesHaveNoChange() {
        val frame = IntArray(1_024) { if (it % 8 == 0) 20 else 235 }

        val result = compareLuma(frame, frame.copyOf())

        assertEquals(0.0, result.score, 0.000001)
        assertEquals(0.0, result.changedFraction, 0.000001)
    }

    @Test
    fun globalExposureShiftIsDiscounted() {
        val previous = IntArray(1_024) { if (it % 10 == 0) 40 else 180 }
        val brighter = IntArray(previous.size) { previous[it] + 25 }

        val result = compareLuma(previous, brighter)

        assertTrue(result.exposureShift > 0.09)
        assertTrue(result.score < 0.01)
    }

    @Test
    fun localHighContrastWritingProducesMeaningfulChange() {
        val previous = IntArray(1_024) { 235 }
        val current = previous.copyOf().also { values ->
            for (index in 350 until 550) values[index] = 20
        }

        val result = compareLuma(previous, current)

        assertTrue(result.changedFraction > 0.15)
        assertTrue(result.score > 0.10)
    }

    @Test
    fun fingerprintIsStableAndChangesWithLayout() {
        val first = IntArray(64) { if (it < 32) 10 else 240 }
        val second = IntArray(64) { if (it % 2 == 0) 10 else 240 }

        assertEquals(perceptualFingerprint(first), perceptualFingerprint(first.copyOf()))
        assertTrue(perceptualFingerprint(first) != perceptualFingerprint(second))
        assertEquals(16, perceptualFingerprint(first).length)
    }

    @Test
    fun discardedFirstFrameCanBeEvaluatedAgain() {
        val detector = FrameChangeDetector()
        val sample = IntArray(64) { if (it < 32) 20 else 235 }

        val failed = detector.evaluateSample(sample, threshold = 0.05)
        detector.discard(failed)
        val retry = detector.evaluateSample(sample, threshold = 0.05)

        assertTrue(failed.accepted)
        assertTrue(retry.accepted)
        assertTrue(detector.commit(retry))
        assertTrue(!detector.evaluateSample(sample.copyOf(), threshold = 0.05).accepted)
    }

    @Test
    fun failedChangedFrameDoesNotAdvanceCommittedBaseline() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(64) { 235 }
        val writing = baseline.copyOf().also { values ->
            for (index in 16 until 48) values[index] = 20
        }
        val first = detector.evaluateSample(baseline, threshold = 0.05)
        assertTrue(detector.commit(first))

        // The change has to settle before it is ever offered for upload.
        assertTrue(!detector.evaluateSample(writing, threshold = 0.05).accepted)
        val failedChange = detector.evaluateSample(writing.copyOf(), threshold = 0.05)
        assertTrue(failedChange.accepted)
        detector.discard(failedChange)

        // The baseline is still the blank board, so the same writing is offered again.
        assertTrue(!detector.evaluateSample(writing.copyOf(), threshold = 0.05).accepted)
        val retry = detector.evaluateSample(writing.copyOf(), threshold = 0.05)
        assertTrue(retry.accepted)
        assertEquals(failedChange.fingerprint, retry.fingerprint)
    }

    // --- settle gate: movement in front of the board must never reach the API ---

    /** A person occupying a different part of the frame on each sample. */
    private fun personAt(baseline: IntArray, start: Int): IntArray =
        baseline.copyOf().also { values ->
            for (index in start until minOf(start + 20, values.size)) values[index] = 30
        }

    @Test
    fun writingThatStaysPutIsAcceptedOnTheSecondFrame() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(256) { 235 }
        val writing = baseline.copyOf().also { values ->
            for (index in 60 until 130) values[index] = 20
        }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.05)))

        val first = detector.evaluateSample(writing, threshold = 0.05)
        val second = detector.evaluateSample(writing.copyOf(), threshold = 0.05)

        assertTrue(!first.accepted)
        assertTrue(first.reason.contains("settled"))
        assertTrue(second.accepted)
    }

    @Test
    fun personMovingThroughFrameIsNeverAccepted() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(256) { 235 }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.05)))

        // Walks across the board over four samples, then leaves.
        val walk = listOf(40, 80, 120, 160).map { personAt(baseline, it) }
        walk.forEach { frame ->
            assertTrue(!detector.evaluateSample(frame, threshold = 0.05).accepted)
        }
        val afterLeaving = detector.evaluateSample(baseline.copyOf(), threshold = 0.05)

        assertTrue(!afterLeaving.accepted)
        assertEquals("Frame is similar to the last committed board state.", afterLeaving.reason)
    }

    @Test
    fun writingRevealedAfterSomeoneWalksAwayIsStillCaptured() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(256) { 235 }
        val writing = baseline.copyOf().also { values ->
            for (index in 60 until 130) values[index] = 20
        }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.05)))

        // Someone stands in front of the board while writing, then steps away.
        detector.evaluateSample(personAt(writing, 150), threshold = 0.05)
        detector.evaluateSample(personAt(writing, 190), threshold = 0.05)
        val revealed = detector.evaluateSample(writing.copyOf(), threshold = 0.05)
        val confirmed = detector.evaluateSample(writing.copyOf(), threshold = 0.05)

        assertTrue(!revealed.accepted)
        assertTrue(confirmed.accepted)
        assertTrue(detector.commit(confirmed))
    }

    @Test
    fun projectorSlideChangeSettlesAndIsAccepted() {
        val detector = FrameChangeDetector()
        val slideOne = IntArray(256) { if (it % 3 == 0) 30 else 220 }
        val slideTwo = IntArray(256) { if (it % 5 == 0) 25 else 215 }
        assertTrue(detector.commit(detector.evaluateSample(slideOne, threshold = 0.05)))

        assertTrue(!detector.evaluateSample(slideTwo, threshold = 0.05).accepted)
        val settled = detector.evaluateSample(slideTwo.copyOf(), threshold = 0.05)

        assertTrue(settled.accepted)
    }

    @Test
    fun resetClearsAnUnsettledChange() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(256) { 235 }
        val writing = baseline.copyOf().also { values ->
            for (index in 60 until 130) values[index] = 20
        }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.05)))
        detector.evaluateSample(writing, threshold = 0.05)

        detector.reset()

        // After a reset the next frame is a fresh baseline, not a settled change.
        val afterReset = detector.evaluateSample(writing.copyOf(), threshold = 0.05)
        assertEquals("First frame establishes the board baseline.", afterReset.reason)
    }

    // --- regression: the settle gate held a real diagram for twenty seconds ---
    //
    // A field log (2026-08-11 05:29) showed a board change scoring 0.33 against the baseline and
    // then nine consecutive frames rejected as "still moving" before one was finally accepted.
    // The cause was an absolute settle threshold of 0.035, which handheld camera shake alone
    // exceeds: in the same log a *static* board scored 0.09 to 0.17 against its own baseline.

    /** Adds uniform noise, standing in for handheld shake and sensor grain. */
    private fun noisy(frame: IntArray, amount: Int, seed: Int): IntArray {
        var state = seed
        return IntArray(frame.size) { index ->
            state = state * 1_103_515_245 + 12_345
            val jitter = ((state ushr 16) % (2 * amount + 1)) - amount
            (frame[index] + jitter).coerceIn(0, 255)
        }
    }

    @Test
    fun aStableDiagramIsCapturedDespiteHandheldNoise() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(1_024) { 235 }
        val diagram = baseline.copyOf().also { values ->
            for (index in 200 until 600) values[index] = 25
        }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.21)))

        // The same diagram, seen through a shaking camera on consecutive frames.
        val first = detector.evaluateSample(noisy(diagram, amount = 14, seed = 1), threshold = 0.21)
        val second = detector.evaluateSample(noisy(diagram, amount = 14, seed = 2), threshold = 0.21)

        assertTrue("first frame should start the settle wait", !first.accepted)
        assertTrue("a noisy but unchanged diagram must be accepted on the second frame", second.accepted)
    }

    @Test
    fun aPersonCrossingIsStillRejectedByTheRelativeTest() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(1_024) { 235 }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.21)))

        // Walks across, then leaves: the board returns to what it was.
        detector.evaluateSample(personAt(baseline, 100), threshold = 0.21)
        val afterLeaving = detector.evaluateSample(baseline.copyOf(), threshold = 0.21)

        assertTrue(!afterLeaving.accepted)
        assertEquals("Frame is similar to the last committed board state.", afterLeaving.reason)
    }

    @Test
    fun manualCaptureOverridesTheFilterEntirely() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(1_024) { 235 }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.21)))
        // Identical frame would normally be rejected outright.
        assertTrue(!detector.evaluateSample(baseline.copyOf(), threshold = 0.21).accepted)

        detector.forceNextCapture()

        assertTrue(detector.evaluateSample(baseline.copyOf(), threshold = 0.21).accepted)
    }

    // --- 64 x 64 grid improvements (November 2026) ---

    /** A 64 x 64 board with printed lines of "text" every eight rows. */
    private fun ruledBoard(): IntArray = IntArray(64 * 64) { index ->
        val x = index % 64
        val y = index / 64
        if (y % 8 == 3 && x in 4..59 && x % 5 != 0) 40 else 230
    }

    private fun shifted(frame: IntArray, dx: Int, dy: Int): IntArray = IntArray(frame.size) { index ->
        val x = (index % 64 - dx).coerceIn(0, 63)
        val y = (index / 64 - dy).coerceIn(0, 63)
        frame[y * 64 + x]
    }

    @Test
    fun aOneCellHandShakeIsNotAChange() {
        val board = ruledBoard()
        val result = compareLuma(board, shifted(board, dx = 1, dy = 1))
        assertTrue("shake score was ${result.score}", result.score < 0.03)
    }

    @Test
    fun aSmallFormulaInOneCornerIsNoLongerAveragedAway() {
        val board = ruledBoard()
        val withFormula = board.copyOf().also { values ->
            // An 8 x 8 cell patch: about 1.5 % of the frame, one new equation in a corner.
            for (y in 54 until 62) for (x in 52 until 60) values[y * 64 + x] = 25
        }
        val result = compareLuma(board, withFormula)
        assertTrue("global part alone would be tiny: ${result.changedFraction}", result.changedFraction < 0.02)
        assertTrue("local tile score must lift it over the default threshold, was ${result.score}", result.score > 0.21)

        val detector = FrameChangeDetector()
        assertTrue(detector.commit(detector.evaluateSample(board, threshold = 0.21)))
        assertTrue(!detector.evaluateSample(withFormula, threshold = 0.21).accepted)
        assertTrue(detector.evaluateSample(withFormula.copyOf(), threshold = 0.21).accepted)
    }

    @Test
    fun aBlurredSettledFrameWaitsForASharpOne() {
        val detector = FrameChangeDetector()
        val board = ruledBoard()
        val changed = board.copyOf().also { values -> for (y in 20 until 40) for (x in 10 until 50) values[y * 64 + x] = 30 }
        assertTrue(detector.commit(detector.evaluateSample(board, threshold = 0.21, sharpness = 1.0)))

        assertTrue(!detector.evaluateSample(changed, threshold = 0.21, sharpness = 1.0).accepted)
        val blurred = detector.evaluateSample(changed.copyOf(), threshold = 0.21, sharpness = 0.2)
        assertTrue(!blurred.accepted)
        assertTrue(blurred.reason.contains("blurred"))
        assertTrue(detector.evaluateSample(changed.copyOf(), threshold = 0.21, sharpness = 0.9).accepted)
    }

    @Test
    fun relativeSharpnessFallsWithBlurButNotWithErasing() {
        val side = 64
        val sharp = ruledBoard()
        val blurred = IntArray(sharp.size) { index ->
            val x = index % side
            val y = index / side
            var sum = 0
            var count = 0
            for (dy in -2..2) for (dx in -2..2) {
                val nx = (x + dx).coerceIn(0, side - 1)
                val ny = (y + dy).coerceIn(0, side - 1)
                sum += sharp[ny * side + nx]
                count += 1
            }
            sum / count
        }
        val faint = IntArray(sharp.size) { 230 - (230 - sharp[it]) / 4 }
        val sharpScore = relativeSharpness(sharp, side, side)
        assertTrue(relativeSharpness(blurred, side, side) < 0.55 * sharpScore)
        assertTrue("half-erased writing is not blur", relativeSharpness(faint, side, side) > 0.8 * sharpScore)
    }

    @Test
    fun boxAverageUsesEveryPixel() {
        val image = IntArray(4 * 4) { if (it % 2 == 0) 0 else 200 }
        assertEquals(listOf(100, 100, 100, 100), boxAverage(image, 4, 4, 2).toList())
    }

    @Test
    fun contentThatNeverStopsChangingIsStillCapturedEventually() {
        val detector = FrameChangeDetector()
        val baseline = IntArray(256) { 235 }
        assertTrue(detector.commit(detector.evaluateSample(baseline, threshold = 0.05)))

        val decisions = (0 until 7).map { step ->
            detector.evaluateSample(personAt(baseline, 20 + step * 30), threshold = 0.05)
        }

        // A passer-by (four samples, see personMovingThroughFrameIsNeverAccepted) is still rejected;
        // a sixth consecutive changing sample is taken.
        assertTrue(decisions.take(5).none { it.accepted })
        assertTrue(decisions[5].accepted)
        assertTrue(decisions[5].reason.contains("kept changing"))
    }
}
