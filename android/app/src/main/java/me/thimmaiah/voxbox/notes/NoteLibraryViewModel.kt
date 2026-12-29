package me.thimmaiah.voxbox.notes

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.ExperimentalCoroutinesApi

data class NoteLibraryUiState(
    val notes: List<NoteEntity> = emptyList(),
    val allNotes: List<NoteEntity> = emptyList(),
    val searchQuery: String = "",
    val activeNoteId: String? = null,
    val activeBlocks: List<NoteBlockEntity> = emptyList(),
    val editDraft: NoteBlockEditDraft? = null,
    val exportZipPath: String? = null,
    val exportAssetCount: Int = 0,
    val folders: List<FolderEntity> = emptyList(),
    val noteLocations: List<NoteLocationEntity> = emptyList(),
    val selectedFolderId: String? = null,
    /** Every block of every note, for the cross-note revision view (IMP and #tags). */
    val allBlocks: List<NoteBlockEntity> = emptyList(),
    /** The tag being revised across notes, or null for the normal note list. */
    val selectedTag: String? = null,
    val status: String = "Create a note to save structured speech.",
) {
    val totalNoteCount: Int
        get() = allNotes.size

    /** Subfolders of whatever folder is open. */
    val visibleFolders: List<FolderEntity>
        get() = folders.filter { it.parentId == selectedFolderId }

    /**
     * Notes in the open folder. At the root that means notes filed nowhere, so a note is listed
     * in exactly one place rather than appearing again at the top level after being filed.
     */
    val visibleNotes: List<NoteEntity>
        get() {
            val filedIds = noteLocations.associate { it.noteId to it.folderId }
            val folderId = selectedFolderId
                ?: return notes.filter { filedIds[it.id] == null }
            return notes.filter { filedIds[it.id] == folderId }
        }

    /**
     * IMP and #tag sections from the notes in scope: the open folder and everything below it, or every
     * note at the top level, so a student can revise "everything marked IMP in Physics" at exam time.
     */
    val taggedSections: List<TaggedSection>
        get() {
            val scopeIds: Set<String>? = selectedFolderId?.let { root ->
                val folderIds = mutableSetOf(root)
                var grew = true
                while (grew) {
                    val more = folders.filter { it.parentId in folderIds && it.id !in folderIds }.map { it.id }
                    grew = more.isNotEmpty()
                    folderIds += more
                }
                noteLocations.filter { it.folderId in folderIds }.map { it.noteId }.toSet()
            }
            val titles = allNotes.associate { it.id to it.title }
            return allBlocks
                .filter { scopeIds == null || it.noteId in scopeIds }
                .flatMap { block -> extractTaggedSections(block.noteId, titles[block.noteId].orEmpty(), block.content) }
        }

    /** Root-to-current path, for the breadcrumb. */
    val folderPath: List<FolderEntity>
        get() {
            val byId = folders.associateBy { it.id }
            val path = mutableListOf<FolderEntity>()
            var current = selectedFolderId?.let(byId::get)
            while (current != null) {
                path.add(0, current)
                current = current.parentId?.let(byId::get)
            }
            return path
        }
}

@OptIn(ExperimentalCoroutinesApi::class)
class NoteLibraryViewModel(application: Application) : AndroidViewModel(application) {
    private val database = NoteDatabase.get(application)
    private val repository = RoomNoteRepository(database.noteDao())
    private val sessionRepository = me.thimmaiah.voxbox.session.RoomCaptureSessionRepository(
        database.captureSessionDao(),
    )
    private val libraryRepository = RoomLibraryStructureRepository(database.libraryStructureDao())
    private val markdownExporter = MarkdownExporter(application)
    private val _uiState = MutableStateFlow(NoteLibraryUiState())
    val uiState: StateFlow<NoteLibraryUiState> = _uiState.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observeNotes().collectLatest { notes ->
                _uiState.value = _uiState.value.copy(allNotes = notes)
            }
        }
        viewModelScope.launch {
            database.noteDao().observeAllBlocks().collectLatest { blocks ->
                _uiState.value = _uiState.value.copy(allBlocks = blocks)
            }
        }
        viewModelScope.launch {
            libraryRepository.observeFolders().collectLatest { folders ->
                _uiState.value = _uiState.value.copy(folders = folders)
            }
        }
        viewModelScope.launch {
            libraryRepository.observeNoteLocations().collectLatest { locations ->
                _uiState.value = _uiState.value.copy(noteLocations = locations)
            }
        }
        viewModelScope.launch {
            _uiState
                .map { it.searchQuery }
                .distinctUntilChanged()
                .flatMapLatest { query -> repository.observeNotes(query) }
                .collectLatest { notes ->
                    _uiState.value = _uiState.value.copy(notes = notes)
                }
        }
        viewModelScope.launch {
            _uiState
                .map { it.activeNoteId }
                .distinctUntilChanged()
                .flatMapLatest { noteId ->
                    if (noteId == null) flowOf(emptyList()) else repository.observeBlocks(noteId)
                }
                .collectLatest { blocks ->
                    _uiState.value = _uiState.value.copy(activeBlocks = blocks)
                }
        }
    }

    fun createNote() {
        viewModelScope.launch {
            val note = repository.createNote("Voice note ${_uiState.value.totalNoteCount + 1}")
            activateCreatedNote(
                note = note,
                status = "${note.title} is ready for blocks.",
            )
        }
    }

    fun selectTag(tag: String?) {
        _uiState.value = _uiState.value.copy(selectedTag = tag)
    }

    fun updateSearchQuery(query: String) {
        _uiState.value = _uiState.value.copy(searchQuery = query)
    }

    fun selectFolder(folderId: String?) {
        _uiState.value = _uiState.value.copy(
            selectedFolderId = folderId?.takeIf { id -> _uiState.value.folders.any { it.id == id } },
        )
    }

    /** Creates a folder inside the one currently open, so nesting follows where you are. */
    fun createFolder(name: String, parentId: String?) {
        val clean = name.trim().take(60)
        if (clean.isEmpty()) return
        viewModelScope.launch {
            libraryRepository.createFolder(clean, parentId)
            _uiState.value = _uiState.value.copy(status = "Folder created.")
        }
    }

    fun moveNoteToFolder(noteId: String, folderId: String?) {
        viewModelScope.launch {
            if (folderId == null) {
                libraryRepository.removeNoteFromFolder(noteId)
                _uiState.value = _uiState.value.copy(status = "Moved out of its folder.")
            } else {
                libraryRepository.placeNote(noteId, folderId)
                _uiState.value = _uiState.value.copy(status = "Moved.")
            }
        }
    }

    fun openNote(noteId: String) {
        val note = _uiState.value.allNotes.firstOrNull { it.id == noteId } ?: return
        _uiState.value = _uiState.value.copy(
            activeNoteId = note.id,
            editDraft = null,
            exportZipPath = null,
            status = "Opened ${note.title}. Text and pie-chart blocks can be edited.",
        )
    }

    fun renameNote(noteId: String, title: String) {
        viewModelScope.launch {
            val renamed = repository.renameNote(noteId, title)
            _uiState.value = _uiState.value.copy(
                status = if (renamed) "Renamed." else "That note no longer exists.",
            )
        }
    }

    /**
     * Deletes a note and everything captured with it.
     *
     * Irreversible and not undoable, which is why the UI asks first and names what goes: the
     * transcript behind a lecture cannot be recorded again.
     */
    fun deleteNote(noteId: String) {
        viewModelScope.launch {
            val deleted = repository.deleteNote(noteId)
            _uiState.value = _uiState.value.copy(
                activeNoteId = _uiState.value.activeNoteId?.takeIf { it != noteId },
                status = if (deleted) "Note deleted." else "That note no longer exists.",
            )
        }
    }

    fun exportActiveNote() {
        val noteId = _uiState.value.activeNoteId ?: return
        exportNote(noteId)
    }

    /** Exports any note, whether or not it is the one open in the reader. */
    fun exportNote(noteId: String) {
        val state = _uiState.value
        val note = state.allNotes.firstOrNull { it.id == noteId } ?: return
        _uiState.value = state.copy(status = "Preparing Markdown and diagram assets for export…", exportZipPath = null)
        viewModelScope.launch {
            try {
                val blocks = repository.observeBlocks(note.id).first()
                val assets = sessionRepository.observeAssets(note.id).first()
                val transcript = sessionRepository.transcriptForNote(note.id)
                val export = markdownExporter.export(note, blocks, assets, transcript)
                _uiState.value = _uiState.value.copy(
                    exportZipPath = chosenExportFile(export).absolutePath,
                    exportAssetCount = export.assetCount,
                    status = buildString {
                        append("Export created: refined note")
                        if (export.capturedFile != null) {
                            append(" plus captured evidence (${export.capturedSegmentCount} segments)")
                        }
                        append(", ${export.assetCount} diagram assets.")
                    },
                )
            } catch (error: Exception) {
                _uiState.value = _uiState.value.copy(
                    status = error.message ?: "The note export could not be created.",
                    exportZipPath = null,
                )
            }
        }
    }

    /** The zip, or the single Markdown file when that is the format chosen in Settings. */
    private suspend fun chosenExportFile(export: NoteExport): java.io.File {
        val format = me.thimmaiah.voxbox.data.SettingsRepository(getApplication<Application>()).settings.first().exportFormat
        if (format != me.thimmaiah.voxbox.data.VbExportFormat.MarkdownOnly) return export.zipFile
        val file = export.markdownFile
        // The diagrams are not sent with a lone file, so say so instead of leaving dead links.
        file.writeText(
            file.readText().replace(Regex("!\\[([^\\]]*)]\\(assets/[^)]*\\)")) {
                "> [!warning] Diagram unavailable in this export: ${it.groupValues[1]}"
            },
        )
        return file
    }

    fun consumeExport() {
        _uiState.value = _uiState.value.copy(exportZipPath = null)
    }

    /** Returns false when the block has no editable form, so the caller does not open an empty editor. */
    fun startEditing(block: NoteBlockEntity): Boolean {
        val draft = block.toEditDraftOrNull()
        _uiState.value = if (draft == null) {
            _uiState.value.copy(status = "This saved block cannot be edited yet.")
        } else {
            _uiState.value.copy(editDraft = draft, status = "Editing saved ${block.type.lowercase().replace('_', ' ')}.")
        }
        return draft != null
    }

    fun updateEditDraft(transform: (NoteBlockEditDraft) -> NoteBlockEditDraft) {
        val draft = _uiState.value.editDraft ?: return
        _uiState.value = _uiState.value.copy(editDraft = transform(draft))
    }

    fun cancelEditing() {
        _uiState.value = _uiState.value.copy(editDraft = null, status = "Saved edit discarded.")
    }

    fun saveEditing() {
        val noteId = _uiState.value.activeNoteId ?: return
        val draft = _uiState.value.editDraft ?: return
        when (val validation = draft.validate()) {
            is NoteBlockEditValidation.Invalid -> {
                _uiState.value = _uiState.value.copy(status = validation.reason)
            }
            is NoteBlockEditValidation.Valid -> viewModelScope.launch {
                val saved = repository.updateBlock(noteId, draft.blockId, validation.update)
                _uiState.value = _uiState.value.copy(
                    editDraft = if (saved) null else draft,
                    status = if (saved) "Saved block changes locally." else "Block was not found; changes were not saved.",
                )
            }
        }
    }


    /** Transcript behind a note, so the reader can quote the evidence under a review flag. */
    suspend fun transcriptFor(noteId: String): List<TranscriptSegmentEntity> =
        runCatching { sessionRepository.transcriptForNote(noteId) }.getOrDefault(emptyList())

    /**
     * Dismisses a suggestion and leaves the captured line exactly as it was.
     *
     * Removing only the flag is the entire point: the note keeps what the lecturer actually said,
     * and the disagreement stops asking for a decision that has now been made.
     */
    fun resolveFlagKeepingCapture(blockId: String, suggested: String) {
        val noteId = _uiState.value.activeNoteId ?: return
        val block = _uiState.value.activeBlocks.firstOrNull { it.id == blockId } ?: return
        viewModelScope.launch {
            val updated = removeFlagWithSuggestion(block.content, suggested)
            repository.updateBlock(noteId, blockId, block.updateWithContent(updated))
            _uiState.value = _uiState.value.copy(status = "Kept the captured line. Suggestion dismissed.")
        }
    }

    /**
     * Records the suggestion beside the captured line rather than in place of it.
     *
     * The annotation is explicitly labelled as a suggestion, so a reader months later can still
     * tell which words came from the lecture and which came from a model.
     */
    fun annotateFlag(blockId: String, flag: me.thimmaiah.voxbox.reader.ReviewFlag) {
        val noteId = _uiState.value.activeNoteId ?: return
        val block = _uiState.value.activeBlocks.firstOrNull { it.id == blockId } ?: return
        viewModelScope.launch {
            val withoutFlag = removeFlagWithSuggestion(block.content, flag.suggested)
            val annotated = buildString {
                append(withoutFlag.trimEnd())
                appendLine()
                appendLine()
                appendLine("> [!note] Suggested correction (not spoken)")
                appendLine("> Captured: ${flag.captured}")
                append("> Suggested: ${flag.suggested}")
            }
            repository.updateBlock(noteId, blockId, block.updateWithContent(annotated))
            _uiState.value = _uiState.value.copy(status = "Annotation added beside the captured line.")
        }
    }

    fun saveBoardCapture(
        title: String,
        summary: String,
        visibleText: String,
        concepts: List<String>,
    ) {
        val content = BoardNoteContent(
            title = title,
            summary = summary,
            visibleText = visibleText,
            concepts = concepts,
        )
        val blocks = content.toNoteBlocks()
        viewModelScope.launch {
            val note = repository.createNoteWithBlocks(content.normalizedTitle(), blocks)
            activateCreatedNote(
                note = note,
                status = "Saved ${blocks.size} board-capture blocks locally in ${note.title}.",
            )
        }
    }

    private fun activateCreatedNote(note: NoteEntity, status: String) {
        val current = _uiState.value
        val allNotes = (listOf(note) + current.allNotes.filterNot { it.id == note.id })
            .sortedByDescending(NoteEntity::updatedAt)
        _uiState.value = current.copy(
            notes = allNotes,
            allNotes = allNotes,
            searchQuery = "",
            activeNoteId = note.id,
            editDraft = null,
            status = status,
        )
    }
}

/**
 * Drops one correction from a note's review section, leaving the rest of the section intact.
 *
 * Matching on the suggestion text rather than an index means a resolved flag stays resolved even
 * if the section is rewritten by a later note update that reorders it.
 */
internal fun removeFlagWithSuggestion(markdown: String, suggested: String): String {
    if (suggested.isBlank()) return markdown
    val lines = markdown.lines()
    val keep = mutableListOf<String>()
    var index = 0
    while (index < lines.size) {
        val line = lines[index]
        val isCaptured = line.trimStart().startsWith("- **Captured:**")
        if (!isCaptured) {
            keep += line
            index += 1
            continue
        }
        // Collect this correction: the Captured line plus its indented detail lines.
        val entry = mutableListOf(line)
        var cursor = index + 1
        while (cursor < lines.size && lines[cursor].startsWith("  - **")) {
            entry += lines[cursor]
            cursor += 1
        }
        val matches = entry.any { it.contains("**Suggested:**") && it.contains(suggested) }
        if (!matches) keep += entry
        index = cursor
    }
    return keep.joinToString("\n").replace(Regex("\n{3,}"), "\n\n").trim()
}

/** Rewrites only a block's text, preserving the chart fields a pie-chart block carries. */
internal fun NoteBlockEntity.updateWithContent(content: String) = NoteBlockUpdate(
    content = content,
    chartValue = chartValue,
    accentColor = accentColor,
    label = label,
)
