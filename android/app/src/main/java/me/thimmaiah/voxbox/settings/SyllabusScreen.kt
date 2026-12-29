package me.thimmaiah.voxbox.settings

import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import me.thimmaiah.voxbox.notes.SyllabusEntity
import me.thimmaiah.voxbox.session.CaptureSessionViewModel
import me.thimmaiah.voxbox.ui.VbCard
import me.thimmaiah.voxbox.ui.VbNavRow

@Composable
fun SyllabusScreen(viewModel: CaptureSessionViewModel, onBack: () -> Unit) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var pending by remember { mutableStateOf<SyllabusEntity?>(null) }

    VbSubPage(title = "Syllabi", onBack = onBack) {
        if (state.syllabi.isEmpty()) {
            VbNote("No syllabus uploaded. You can add one from Session options.")
        } else {
            VbCard(modifier = Modifier.fillMaxWidth()) {
                state.syllabi.forEach { syllabus ->
                    VbNavRow(
                        title = syllabus.title.ifBlank { "Untitled syllabus" },
                        supporting = "Tap to delete",
                        onClick = { pending = syllabus },
                    )
                }
            }
        }
    }

    pending?.let { syllabus ->
        AlertDialog(
            onDismissRequest = { pending = null },
            title = { Text("Delete syllabus?") },
            text = { Text("\"${syllabus.title}\" will be removed from this phone. Your notes are not affected.") },
            confirmButton = {
                TextButton(onClick = { viewModel.deleteSyllabus(syllabus.id); pending = null }) { Text("Delete") }
            },
            dismissButton = { TextButton(onClick = { pending = null }) { Text("Cancel") } },
        )
    }
}
