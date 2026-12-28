package me.thimmaiah.voxbox.session

import me.thimmaiah.voxbox.ui.vbAurora
import androidx.compose.foundation.layout.ColumnScope
import android.content.res.Configuration
import android.os.Handler
import android.os.Looper
import androidx.activity.compose.BackHandler
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.view.CameraController
import androidx.camera.view.LifecycleCameraController
import androidx.camera.view.PreviewView
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.clickable
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Slider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import me.thimmaiah.voxbox.camera.VbCameraController
import me.thimmaiah.voxbox.reader.MarkdownBody
import me.thimmaiah.voxbox.reader.parseNoteForReview
import me.thimmaiah.voxbox.ui.VbPill
import me.thimmaiah.voxbox.ui.VbPrimaryButton
import me.thimmaiah.voxbox.ui.VbSwitch
import me.thimmaiah.voxbox.ui.vbLoop
import me.thimmaiah.voxbox.ui.vbPulse
import me.thimmaiah.voxbox.ui.theme.VbLiveBg
import me.thimmaiah.voxbox.ui.theme.VbLiveFg
import me.thimmaiah.voxbox.ui.theme.VbLiveFg2
import me.thimmaiah.voxbox.ui.theme.VbLiveFgBody
import me.thimmaiah.voxbox.ui.theme.VbLiveLine
import me.thimmaiah.voxbox.ui.theme.VbLiveSf
import me.thimmaiah.voxbox.ui.theme.VbMono
import me.thimmaiah.voxbox.ui.theme.VbRed
import me.thimmaiah.voxbox.ui.theme.VbShape
import me.thimmaiah.voxbox.ui.theme.VbSpace
import java.io.File
import java.util.Locale
import kotlin.math.roundToInt

/**
 * The capture surface, always dark in both themes.
 *
 * A white page behind a photograph of a lecture hall is unreadable, and this screen is looked at
 * sideways for an hour while something else has your attention. It is also the one screen where
 * leaving destroys work, so back is intercepted rather than allowed through.
 */
@Composable
fun LiveSessionScreen(
    viewModel: CaptureSessionViewModel,
    onFinished: (String?) -> Unit,
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var confirmingExit by remember { mutableStateOf(false) }

    BackHandler(enabled = state.isActive) { confirmingExit = true }

    // Hand over to the reader only once the end-of-session check has finished. Leaving as soon
    // as the stage flips meant the check ran against a screen nobody was looking at, and its
    // result appeared later with no explanation of where it came from.
    LaunchedEffect(state.stage, state.verifying) {
        if (state.stage == LiveCaptureStage.STOPPED && !state.verifying) onFinished(state.activeNoteId)
    }

    Box(
        Modifier
            .fillMaxSize()
            .background(VbLiveBg)
            .vbAurora(),
    ) {
        Column(
            Modifier
                .fillMaxSize()
                .statusBarsPadding()
                .padding(horizontal = VbSpace.screenH),
        ) {
            LiveHeader(
                startedAt = state.startedAt,
                revision = state.revision,
                onCollapse = { confirmingExit = true },
            )
            if (state.noisyRoom) {
                Spacer(Modifier.height(8.dp))
                // The pipeline already filters rumble and tells the transcriber to mark drowned words
                // [inaudible]; the one thing software cannot do is move the phone closer.
                Text(
                    text = "Noisy room (${state.roomSnrDb?.let { "%.0f".format(it) } ?: "?"} dB over the noise). " +
                        "Rumble is filtered and unclear words are marked [inaudible]; placing the phone " +
                        "nearer the lecturer helps most.",
                    style = MaterialTheme.typography.bodySmall,
                    color = VbLiveFg2,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(VbShape.media)
                        .background(Color(0x33F2A33A))
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                )
            }
            Spacer(Modifier.height(14.dp))

            // The camera is released the moment Stop is pressed. It used to stay bound through the
            // drain, consolidation and end-of-session check, which kept the camera (and its privacy
            // indicator) on for many seconds after the student asked it to stop.
            val cameraLive = state.stage == LiveCaptureStage.STARTING || state.stage == LiveCaptureStage.RUNNING
            val landscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE

            val input: @Composable ColumnScope.() -> Unit = {
                if (state.mode == CaptureMode.VIDEO && !cameraLive) {
                    Text(
                        text = "Camera off. Finishing the note…",
                        style = MaterialTheme.typography.bodyMedium,
                        color = VbLiveFg2,
                        modifier = Modifier.padding(vertical = 12.dp),
                    )
                } else if (state.mode == CaptureMode.VIDEO) {
                    val controls: @Composable () -> Unit = {
                        Spacer(Modifier.height(10.dp))
                        LiveBoardControls(
                            intervalMs = state.frameIntervalMs,
                            threshold = state.changeThreshold,
                            auto = state.autoSensitivity,
                            wordsPerMinute = state.speechWordsPerMinute,
                            onCaptureNow = viewModel::captureFrameNow,
                            onInterval = viewModel::setFrameIntervalMillis,
                            onThreshold = viewModel::setChangeThreshold,
                            onAuto = viewModel::setAutoSensitivity,
                        )
                    }
                    // Sideways, the preview takes whatever height the controls leave. Upright it is a
                    // square, never taller than about 40% of the screen.
                    val previewModifier = if (landscape) {
                        Modifier.weight(1f).aspectRatio(4f / 3f, matchHeightConstraintsFirst = true)
                    } else {
                        Modifier
                            .fillMaxWidth()
                            .heightIn(max = (LocalConfiguration.current.screenHeightDp * 0.4f).dp)
                            .aspectRatio(1f, matchHeightConstraintsFirst = true)
                    }
                    BoardPreview(
                        accepted = state.acceptedFrames,
                        skipped = state.skippedFrames,
                        intervalMs = state.frameIntervalMs,
                        onFrame = viewModel::onFrameCaptured,
                        modifier = previewModifier.align(Alignment.CenterHorizontally),
                    )
                    controls()
                } else {
                    VoiceMeter()
                }
            }
            val note: @Composable ColumnScope.() -> Unit = {
                LivingNotePanel(
                    markdown = state.generatedMarkdown,
                    transcript = state.transcript,
                    queued = state.pendingEvents,
                    modifier = Modifier.weight(1f),
                )
                Spacer(Modifier.height(12.dp))
                VbPrimaryButton(
                    text = when {
                        state.verifying -> "Checking formulas and concepts…"
                        state.stage == LiveCaptureStage.STOPPING -> "Finishing note…"
                        else -> "Stop and finish note"
                    },
                    onClick = { viewModel.stopSession() },
                    enabled = state.stage == LiveCaptureStage.RUNNING,
                    container = VbRed,
                    content = Color.White,
                    modifier = Modifier
                        .fillMaxWidth()
                        .navigationBarsPadding(),
                )
                Spacer(Modifier.height(10.dp))
            }

            if (landscape) {
                Row(Modifier.weight(1f), horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                    Column(Modifier.weight(0.44f).fillMaxHeight().padding(bottom = 10.dp)) { input() }
                    Column(Modifier.weight(0.56f).fillMaxHeight()) { note() }
                }
            } else {
                input()
                Spacer(Modifier.height(16.dp))
                note()
            }
        }
    }

    if (confirmingExit) {
        AlertDialog(
            onDismissRequest = { confirmingExit = false },
            title = { Text("Stop capturing?") },
            text = {
                Text(
                    "Leaving ends the session. Audio already captured is saved and the note is " +
                        "written before it closes.",
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    confirmingExit = false
                    viewModel.stopSession()
                }) { Text("Stop and finish") }
            },
            dismissButton = {
                TextButton(onClick = { confirmingExit = false }) { Text("Keep capturing") }
            },
        )
    }
}

@Composable
private fun LiveHeader(startedAt: Long?, revision: Long, onCollapse: () -> Unit) {
    // Ticks on its own: the screen only recomposes when session state changes, so a value computed
    // by the caller froze the clock at 00:00 during quiet stretches.
    var elapsedMs by remember { mutableStateOf(0L) }
    LaunchedEffect(startedAt) {
        while (true) {
            elapsedMs = startedAt?.let { System.currentTimeMillis() - it } ?: 0L
            kotlinx.coroutines.delay(1_000)
        }
    }
    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
        Text(
            text = "Collapse",
            style = MaterialTheme.typography.labelLarge,
            color = VbLiveFg2,
            modifier = Modifier
                .clip(VbShape.pill)
                .clickable(onClickLabel = "Stop the session and leave", onClick = onCollapse)
                .padding(vertical = 8.dp),
        )
        Spacer(Modifier.width(12.dp))
        VbPill("Live", VbRed, blinking = true)
        Spacer(Modifier.weight(1f))
        Text(
            text = formatClock(elapsedMs),
            style = MaterialTheme.typography.titleMedium.copy(fontFamily = VbMono),
            color = VbLiveFg,
        )
        Spacer(Modifier.width(10.dp))
        Text(
            text = "rev $revision",
            style = MaterialTheme.typography.bodySmall.copy(fontFamily = VbMono),
            color = VbLiveFg2,
        )
    }
}

@Composable
private fun BoardPreview(
    accepted: Int,
    skipped: Int,
    intervalMs: Long,
    onFrame: (File, Long) -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    // The ratio survives recomposition and configuration changes; the controller re-applies it.
    var savedZoom by rememberSaveable { mutableStateOf(0f) }
    val zoomController = remember { VbCameraController(savedZoom.takeIf { it > 0f }) }
    val cameraController = remember(context) {
        LifecycleCameraController(context).apply {
            cameraSelector = CameraSelector.DEFAULT_BACK_CAMERA
            setEnabledUseCases(CameraController.IMAGE_CAPTURE)
            isTapToFocusEnabled = true
            // Sharper stills (multi-frame noise reduction) are worth the extra half second at a
            // 2 s interval: a blurred board is unreadable however good the model is.
            imageCaptureMode = ImageCapture.CAPTURE_MODE_MAXIMIZE_QUALITY
        }
    }
    var captureInFlight by remember { mutableStateOf(false) }
    val zoom by zoomController.zoom.collectAsStateWithLifecycle()
    var lastZoomAt by remember { mutableStateOf(0L) }
    var readoutFaded by remember { mutableStateOf(true) }

    // Binding and sampling are separate effects on purpose. Keying the camera binding on the
    // interval meant every adaptive-sampling change unbound and rebound the camera, which reopens
    // at 1× and silently threw away the student's zoom on the board.
    DisposableEffect(cameraController, lifecycleOwner) {
        runCatching {
            cameraController.bindToLifecycle(lifecycleOwner)
            zoomController.bind(cameraController, lifecycleOwner)
        }
        onDispose {
            zoomController.unbind()
            cameraController.unbind()
        }
    }
    val currentInterval by rememberUpdatedState(intervalMs)
    val currentOnFrame by rememberUpdatedState(onFrame)
    DisposableEffect(cameraController) {
        val handler = Handler(Looper.getMainLooper())
        var samples = 0
        val sampler = object : Runnable {
            override fun run() {
                if (!captureInFlight) {
                    captureInFlight = true
                    val shoot = {
                        captureFrame(
                            context = context,
                            controller = cameraController,
                            onSaved = { file, at ->
                                captureInFlight = false
                                currentOnFrame(file, at)
                            },
                            onError = { captureInFlight = false },
                        )
                    }
                    // Field test, 15 Nov 2026: every frame of a screen came out out of focus, steady
                    // hands or not. Continuous autofocus had settled on the wrong distance and never
                    // re-tried. Every fourth sample now asks for focus on the centre first.
                    if (samples++ % 4 == 0) focusCentreThen(cameraController, context, shoot) else shoot()
                }
                handler.postDelayed(this, currentInterval)
            }
        }
        handler.postDelayed(sampler, 1_200)
        onDispose { handler.removeCallbacks(sampler) }
    }
    LaunchedEffect(zoom) {
        zoomController.desired?.let { savedZoom = it }
        lastZoomAt = System.currentTimeMillis()
        readoutFaded = false
        kotlinx.coroutines.delay(1_200)
        readoutFaded = true
    }
    val readoutAlpha by animateFloatAsState(
        targetValue = if (readoutFaded) 0.4f else 1f,
        label = "zoom-readout",
    )

    Box(
        modifier
            .clip(RoundedCornerShape(28.dp))
            .background(Color.Black)
            .pointerInput(Unit) {
                detectTransformGestures { _, _, zoomChange, _ -> zoomController.nudge(zoomChange) }
            },
    ) {
        AndroidView(
            factory = { ctx ->
                PreviewView(ctx).apply {
                    implementationMode = PreviewView.ImplementationMode.COMPATIBLE
                    scaleType = PreviewView.ScaleType.FILL_CENTER
                    controller = cameraController
                }
            },
            update = { it.controller = cameraController },
            modifier = Modifier.fillMaxSize(),
        )

        // Framing guide, deliberately faint: it suggests where the board should sit without
        // implying the app only reads inside the rectangle.
        Box(
            Modifier
                .fillMaxSize()
                .padding(16.dp)
                .border(1.dp, Color.White.copy(alpha = 0.20f), RoundedCornerShape(20.dp)),
        )

        ScanBand()

        ZoomSlider(
            fraction = zoomController.fraction(),
            onFraction = zoomController::setFraction,
            modifier = Modifier.align(Alignment.CenterEnd),
        )

        Text(
            text = String.format(Locale.US, "%.1f×", zoom),
            style = MaterialTheme.typography.bodySmall.copy(fontFamily = VbMono),
            color = Color.White,
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .padding(12.dp)
                .graphicsLayer { alpha = readoutAlpha }
                .clip(VbShape.pill)
                .background(Color.Black.copy(alpha = 0.55f))
                .padding(horizontal = 10.dp, vertical = 5.dp),
        )

        Text(
            text = "$accepted kept · $skipped skipped",
            style = MaterialTheme.typography.bodySmall,
            color = Color.White,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(12.dp)
                .clip(VbShape.pill)
                .background(Color.Black.copy(alpha = 0.55f))
                .padding(horizontal = 10.dp, vertical = 5.dp),
        )
    }
}

/** A slow sweep that reads as "watching" without implying continuous upload. */
@Composable
private fun BoxScope.ScanBand() {
    val progress by vbLoop(-0.08f, 1.08f, 3400, restingValue = -0.08f, label = "scan")
    Box(
        Modifier
            .fillMaxWidth()
            .height(120.dp)
            .graphicsLayer { translationY = progress * size.height * 6f }
            .background(
                Brush.verticalGradient(
                    listOf(Color.Transparent, Color.White.copy(alpha = 0.06f), Color.Transparent),
                ),
            ),
    )
}

/**
 * Vertical zoom slider on the preview edge.
 *
 * Hand-built rather than a rotated [androidx.compose.material3.Slider]: rotating a slider 270°
 * leaves its hit box and its accessibility semantics in the original orientation, so it reports
 * the wrong axis to a screen reader and is hard to hit. The visible track is 8.dp inside a 44.dp
 * touch column.
 */
@Composable
private fun ZoomSlider(
    fraction: Float,
    onFraction: (Float) -> Unit,
    modifier: Modifier = Modifier,
) {
    // Measured for real. The thumb used to be positioned against a hardcoded 100.dp scale, so it
    // sat nowhere near the finger and the control looked broken however it was dragged.
    var heightPx by remember { mutableStateOf(1f) }
    val density = LocalDensity.current
    val trackHeightDp = with(density) { heightPx.toDp() }
    val thumbTravel = (trackHeightDp - 30.dp).coerceAtLeast(0.dp)

    fun fractionAt(y: Float) = (1f - (y / heightPx.coerceAtLeast(1f))).coerceIn(0f, 1f)

    Box(
        contentAlignment = Alignment.BottomCenter,
        modifier = modifier
            .padding(end = 6.dp)
            .width(44.dp)
            .fillMaxHeight(0.6f)
            .onSizeChanged { heightPx = it.height.toFloat() }
            .semantics { contentDescription = "Camera zoom" }
            // Tap to jump and drag to sweep. Only drag was handled before, and a drag that began
            // slowly was claimed by the pinch detector on the preview underneath.
            .pointerInput(Unit) {
                detectTapGestures { offset -> onFraction(fractionAt(offset.y)) }
            }
            .pointerInput(Unit) {
                detectDragGestures(
                    onDragStart = { offset -> onFraction(fractionAt(offset.y)) },
                ) { change, _ ->
                    change.consume()
                    onFraction(fractionAt(change.position.y))
                }
            },
    ) {
        Box(
            Modifier
                .width(8.dp)
                .fillMaxHeight()
                .clip(VbShape.pill)
                .background(Color.White.copy(alpha = 0.22f)),
        )
        Box(
            Modifier
                .width(8.dp)
                .fillMaxHeight(fraction.coerceIn(0.02f, 1f))
                .clip(VbShape.pill)
                .background(Color.White.copy(alpha = 0.85f)),
        )
        Box(
            Modifier
                .padding(bottom = thumbTravel * fraction.coerceIn(0f, 1f))
                .size(30.dp)
                .clip(VbShape.pill)
                .background(Color.White),
        )
    }
}

/** Seven bars, staggered. A placeholder for real amplitude, not a fake meter to keep. */
@Composable
private fun VoiceMeter() {
    Row(
        horizontalArrangement = Arrangement.spacedBy(6.dp),
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .height(120.dp)
            .clip(RoundedCornerShape(28.dp))
            .background(VbLiveSf),
    ) {
        Spacer(Modifier.weight(1f))
        repeat(7) { index ->
            val scale by vbPulse(
                from = 0.22f,
                to = 1f,
                durationMillis = 1100,
                restingValue = 0.6f,
                label = "voice-bar-$index",
            )
            Box(
                Modifier
                    .width(8.dp)
                    .height(64.dp)
                    .graphicsLayer { scaleY = scale }
                    .clip(VbShape.pill)
                    .background(VbLiveFg.copy(alpha = 0.55f)),
            )
        }
        Spacer(Modifier.weight(1f))
    }
}

@Composable
private fun LivingNotePanel(
    markdown: String,
    transcript: List<LiveTranscriptLine>,
    queued: Int,
    modifier: Modifier = Modifier,
) {
    val listState = rememberLazyListState()
    Column(
        modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(VbLiveSf)
            .padding(16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                text = "Living note",
                style = MaterialTheme.typography.titleMedium,
                color = VbLiveFg,
                modifier = Modifier.weight(1f),
            )
            VbPill(
                text = if (queued == 0) "up to date" else "$queued queued",
                color = if (queued == 0) VbLiveFg2 else MaterialTheme.colorScheme.primary,
                blinking = queued > 0,
            )
        }
        Spacer(Modifier.height(10.dp))
        LazyColumn(state = listState, modifier = Modifier.weight(1f)) {
            item {
                // Strip the review section: its HTML markers and "Suggested:" lines are for the
                // reader to render as decisions, and shown raw they read as lecture content.
                val parsed = parseNoteForReview(markdown)
                if (parsed.body.isBlank()) {
                    Text(
                        text = "The note starts filling in after the first chunk.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = VbLiveFgBody,
                    )
                } else {
                    MarkdownBody(
                        markdown = parsed.body,
                        bodyStyle = MaterialTheme.typography.bodyMedium.copy(color = VbLiveFgBody),
                    )
                }
                if (parsed.flags.isNotEmpty() || parsed.warnings.isNotEmpty()) {
                    Spacer(Modifier.height(10.dp))
                    Text(
                        text = "${parsed.flags.size + parsed.warnings.size} item(s) to review after the session",
                        style = MaterialTheme.typography.labelSmall,
                        color = VbLiveFg2,
                    )
                }
                Spacer(Modifier.height(14.dp))
                Box(Modifier.fillMaxWidth().height(1.dp).background(VbLiveLine))
                Spacer(Modifier.height(10.dp))
                Text(
                    text = "EVIDENCE",
                    style = MaterialTheme.typography.labelSmall,
                    color = VbLiveFg2,
                )
                Spacer(Modifier.height(8.dp))
            }
            items(transcript.reversed(), key = { it.id }) { line ->
                Row(Modifier.padding(vertical = 5.dp)) {
                    Text(
                        text = formatClock(line.startMs),
                        style = MaterialTheme.typography.bodySmall.copy(fontFamily = VbMono),
                        color = MaterialTheme.colorScheme.primary,
                    )
                    Spacer(Modifier.width(8.dp))
                    Column {
                        Text(
                            text = line.speakerId?.let { "Speaker $it" } ?: "Speaker ?",
                            style = MaterialTheme.typography.labelSmall,
                            color = VbLiveFg2,
                            fontWeight = if (line.primary) FontWeight.Bold else FontWeight.Normal,
                        )
                        Text(
                            text = line.text,
                            style = MaterialTheme.typography.bodySmall,
                            color = VbLiveFgBody,
                        )
                    }
                }
            }
        }
    }
}

private fun formatClock(millis: Long): String {
    val seconds = (millis / 1_000).coerceAtLeast(0)
    return String.format(Locale.US, "%02d:%02d", seconds / 60, seconds % 60)
}

/** One JPEG to the cache. The frame filter decides whether it is ever uploaded. */
/** Focuses on the centre of the frame, then runs [then] (after at most about 1.5 s). */
private fun focusCentreThen(
    controller: LifecycleCameraController,
    context: android.content.Context,
    then: () -> Unit,
) {
    val control = controller.cameraControl
    if (control == null) {
        then()
        return
    }
    var done = false
    val handler = Handler(Looper.getMainLooper())
    val once = {
        if (!done) {
            done = true
            then()
        }
    }
    runCatching {
        val point = androidx.camera.core.SurfaceOrientedMeteringPointFactory(1f, 1f).createPoint(0.5f, 0.5f)
        val action = androidx.camera.core.FocusMeteringAction.Builder(
            point,
            androidx.camera.core.FocusMeteringAction.FLAG_AF or androidx.camera.core.FocusMeteringAction.FLAG_AE,
        ).setAutoCancelDuration(3, java.util.concurrent.TimeUnit.SECONDS).build()
        control.startFocusAndMetering(action).addListener({ once() }, ContextCompat.getMainExecutor(context))
    }.onFailure { once() }
    handler.postDelayed({ once() }, 1_500)
}

private fun captureFrame(
    context: android.content.Context,
    controller: LifecycleCameraController,
    onSaved: (File, Long) -> Unit,
    onError: (String) -> Unit,
) {
    val target = try {
        File.createTempFile("voxbox-live-", ".jpg", context.cacheDir)
    } catch (_: Exception) {
        onError("A temporary frame file could not be created.")
        return
    }
    val capturedAt = System.currentTimeMillis()
    try {
        controller.takePicture(
            ImageCapture.OutputFileOptions.Builder(target).build(),
            ContextCompat.getMainExecutor(context),
            object : ImageCapture.OnImageSavedCallback {
                override fun onImageSaved(result: ImageCapture.OutputFileResults) =
                    onSaved(target, capturedAt)

                override fun onError(exception: ImageCaptureException) {
                    target.delete()
                    onError(exception.message ?: "The frame could not be captured.")
                }
            },
        )
    } catch (error: Exception) {
        target.delete()
        onError(error.message ?: "The frame could not be captured.")
    }
}

/**
 * Sampling controls, available while recording.
 *
 * These used to be setup-only, which meant the one moment you needed them — the speaker has
 * sped up, the slide is dense, they have started writing quickly — was the one moment they were
 * frozen. "Capture now" overrides the change filter outright, because a diagram you can see and
 * the app cannot is not recoverable after the lecture.
 */
@Composable
private fun LiveBoardControls(
    intervalMs: Long,
    threshold: Double,
    auto: Boolean,
    wordsPerMinute: Int,
    onCaptureNow: () -> Unit,
    onInterval: (Long) -> Unit,
    onThreshold: (Double) -> Unit,
    onAuto: (Boolean) -> Unit,
) {
    var open by remember { mutableStateOf(false) }
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(20.dp))
            .background(VbLiveSf)
            .padding(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            VbPrimaryButton(
                text = "Capture now",
                onClick = onCaptureNow,
                height = 44.dp,
                modifier = Modifier.weight(1f),
            )
            Spacer(Modifier.width(10.dp))
            Text(
                text = if (open) "Hide" else "Tune",
                style = MaterialTheme.typography.labelLarge,
                color = VbLiveFg2,
                modifier = Modifier
                    .clip(VbShape.pill)
                    .clickable { open = !open }
                    .padding(horizontal = 14.dp, vertical = 12.dp),
            )
        }
        if (open) {
            Spacer(Modifier.height(10.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = if (auto) {
                        if (wordsPerMinute > 0) "Auto · $wordsPerMinute wpm" else "Auto"
                    } else {
                        "Manual"
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = VbLiveFg2,
                    modifier = Modifier.weight(1f),
                )
                VbSwitch(checked = auto, onCheckedChange = onAuto)
            }
            Spacer(Modifier.height(6.dp))
            Text(
                text = "Every ${intervalMs / 1000}s",
                style = MaterialTheme.typography.bodySmall,
                color = VbLiveFg,
            )
            Slider(
                value = (intervalMs / 1000).toFloat(),
                onValueChange = { onInterval((it.roundToInt() * 1000).toLong()) },
                valueRange = 2f..30f,
                modifier = Modifier.fillMaxWidth(),
            )
            Text(
                text = "${(threshold * 100).roundToInt()}% change to keep a frame",
                style = MaterialTheme.typography.bodySmall,
                color = VbLiveFg,
            )
            Slider(
                value = (threshold * 100).toFloat(),
                onValueChange = { onThreshold(it.roundToInt() / 100.0) },
                valueRange = 2f..30f,
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}
