package me.thimmaiah.voxbox.settings

import android.graphics.BitmapFactory
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import me.thimmaiah.voxbox.network.SentLog
import me.thimmaiah.voxbox.ui.VbCard
import me.thimmaiah.voxbox.ui.VbEyebrow
import me.thimmaiah.voxbox.ui.theme.VbShape
import me.thimmaiah.voxbox.ui.theme.VbSpace

@Composable
fun SentDataScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val transcript = remember { SentLog.readTranscript() }
    val images = remember { SentLog.images() }
    val saver = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri ->
        if (uri != null) {
            val saved = runCatching {
                context.contentResolver.openOutputStream(uri)!!.use { it.write(transcript.toByteArray()) }
            }.isSuccess
            Toast.makeText(context, if (saved) "Transcript saved" else "Could not save", Toast.LENGTH_SHORT).show()
        }
    }

    VbSubPage(title = "Last sent to AI", onBack = onBack) {
        VbNote(
            "From your latest capture session only. It is replaced when you start a new one. " +
                "Images are shown exactly as they were uploaded, with detected faces blacked out. " +
                "Detection can miss a face, so check the pictures.",
        )
        Spacer(Modifier.height(VbSpace.section))

        VbEyebrow("Transcript of the audio")
        Spacer(Modifier.height(8.dp))
        VbCard(modifier = Modifier.fillMaxWidth()) {
            Text(
                text = transcript.ifBlank { "No speech has been transcribed in this session." },
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface,
            )
        }
        if (transcript.isNotBlank()) {
            Spacer(Modifier.height(VbSpace.gap))
            OutlinedButton(
                onClick = { saver.launch("voxbox-transcript.txt") },
                shape = VbShape.pill,
                modifier = Modifier.fillMaxWidth(),
            ) { Text("Save transcript") }
        }
        Spacer(Modifier.height(VbSpace.section))

        VbEyebrow("Images uploaded · ${images.size}")
        Spacer(Modifier.height(8.dp))
        if (images.isEmpty()) {
            VbNote("No images. Only Board mode sends pictures.")
        }
        images.forEach { file ->
            val bitmap = remember(file.name) { BitmapFactory.decodeFile(file.path)?.asImageBitmap() }
            val parts = file.nameWithoutExtension.split("_")
            val faces = parts.getOrNull(2)?.toIntOrNull() ?: 0
            val label = if (parts.getOrNull(1) == "board") "Board photo" else "Diagram crop"
            if (bitmap != null) {
                Image(
                    bitmap = bitmap,
                    contentDescription = label,
                    contentScale = ContentScale.FillWidth,
                    modifier = Modifier.fillMaxWidth(),
                )
                Text(
                    text = if (label == "Board photo") {
                        "$label · $faces face${if (faces == 1) "" else "s"} covered"
                    } else {
                        label
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onBackground,
                    modifier = Modifier.padding(top = 4.dp, bottom = 16.dp),
                )
            }
        }
    }
}
