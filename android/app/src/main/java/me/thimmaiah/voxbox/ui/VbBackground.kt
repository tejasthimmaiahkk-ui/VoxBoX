package me.thimmaiah.voxbox.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.luminance
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.sin

/**
 * The soft, slowly drifting colour behind every screen, which the frosted cards sit on.
 *
 * Drawn as three radial gradients rather than blurred views: it looks blurred, costs three fills a
 * frame, and works on every Android version the app supports (RenderEffect blur needs Android 12).
 * The drift is read inside the draw lambda, so it repaints without recomposing anything.
 */
@Composable
fun Modifier.vbAurora(): Modifier {
    val phase by vbLoop(
        from = 0f,
        to = (2 * PI).toFloat(),
        durationMillis = 24_000,
        easing = androidx.compose.animation.core.LinearEasing,
        restingValue = 0.8f,
        label = "aurora",
    )
    val dark = MaterialTheme.colorScheme.background.luminance() < 0.5f
    val accent = MaterialTheme.colorScheme.primary
    val strength = if (dark) 0.20f else 0.17f
    return drawBehind {
        blob(accent.copy(alpha = strength), 0.15f + 0.12f * cos(phase), 0.12f + 0.07f * sin(phase))
        blob(Color(0xFF6C5CE7).copy(alpha = strength), 0.92f + 0.10f * sin(phase), 0.45f + 0.12f * cos(phase))
        blob(Color(0xFF00B8D9).copy(alpha = strength * 0.85f), 0.25f + 0.15f * sin(phase), 0.90f + 0.06f * cos(phase))
    }
}

private fun DrawScope.blob(color: Color, x: Float, y: Float) {
    val centre = Offset(size.width * x, size.height * y)
    val radius = max(size.width, size.height) * 0.55f
    drawCircle(
        brush = Brush.radialGradient(listOf(color, color.copy(alpha = 0f)), center = centre, radius = radius),
        radius = radius,
        center = centre,
    )
}
