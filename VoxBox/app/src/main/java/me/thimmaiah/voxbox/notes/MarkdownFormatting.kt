package me.thimmaiah.voxbox.notes

/** Text plus selection, independent of Compose so every action can be unit-tested. */
data class EditState(val text: String, val start: Int, val end: Int = start) {
    init {
        require(start in 0..text.length && end in start..text.length)
    }
}

/** Every formatting action the note editor's toolbar offers. */
enum class FormatAction(val label: String) {
    HEADING("Heading"),
    SUBHEADING("Subheading"),
    BOLD("Bold"),
    ITALIC("Italic"),
    HIGHLIGHT("Highlight"),
    MATH("Math"),
    BULLET("Bullets"),
    NUMBERED("Numbered"),
    QUOTE("Quote"),
    DIVIDER("Divider"),
    IMPORTANT("IMP"),
    BOX_BLUE("Blue box"),
    BOX_GREEN("Green box"),
    BOX_AMBER("Amber box"),
    BOX_RED("Red box"),
    TAG("Tag"),
    PLAIN("Plain text"),
}

private val LINE_PREFIX = Regex("^(#{1,6}\\s+|[-*+]\\s+|\\d+[.)]\\s+|>\\s?(\\[![A-Za-z]+][^\\n]*)?)")

/** Applies one toolbar action to the selection, or to the lines it touches. */
fun applyFormat(state: EditState, action: FormatAction): EditState = when (action) {
    FormatAction.HEADING -> setLinePrefix(state, "## ")
    FormatAction.SUBHEADING -> setLinePrefix(state, "### ")
    FormatAction.BULLET -> setLinePrefix(state, "- ")
    FormatAction.NUMBERED -> setLinePrefix(state, "1. ", numbered = true)
    FormatAction.QUOTE -> setLinePrefix(state, "> ")
    FormatAction.PLAIN -> setLinePrefix(state, "")
    FormatAction.BOLD -> wrap(state, "**", "**", "bold text")
    FormatAction.ITALIC -> wrap(state, "*", "*", "italic text")
    FormatAction.HIGHLIGHT -> wrap(state, "==", "==", "highlighted text")
    FormatAction.MATH -> wrap(state, "$", "$", "x^2")
    FormatAction.DIVIDER -> insertBlock(state, "---")
    FormatAction.IMPORTANT -> boxLines(state, "> [!important] IMP")
    FormatAction.BOX_BLUE -> boxLines(state, "> [!info] Note")
    FormatAction.BOX_GREEN -> boxLines(state, "> [!tip] Tip")
    FormatAction.BOX_AMBER -> boxLines(state, "> [!warning] Remember")
    FormatAction.BOX_RED -> boxLines(state, "> [!danger] Careful")
    FormatAction.TAG -> insertTag(state)
}

/** Start and end of the full lines the selection touches. */
private fun lineRange(text: String, start: Int, end: Int): IntRange {
    val from = text.lastIndexOf('\n', (start - 1).coerceAtLeast(-1)).let { if (start == 0) 0 else it + 1 }
    val endAt = if (end > start && end > 0 && text[end - 1] == '\n') end - 1 else end
    val to = text.indexOf('\n', endAt).let { if (it < 0) text.length else it }
    return from until to
}

private fun setLinePrefix(state: EditState, prefix: String, numbered: Boolean = false): EditState {
    val range = lineRange(state.text, state.start, state.end)
    val lines = state.text.substring(range.first, range.last + 1).split('\n')
    // Pressing the same button again removes it, like any editor.
    val alreadyApplied = prefix.isNotEmpty() && lines.filter { it.isNotBlank() }.all {
        if (numbered) Regex("^\\d+[.)]\\s+").containsMatchIn(it) else it.startsWith(prefix)
    }
    var n = 0
    val rewritten = lines.joinToString("\n") { line ->
        if (line.isBlank()) return@joinToString line
        val bare = line.replace(LINE_PREFIX, "")
        when {
            alreadyApplied -> bare
            numbered -> "${++n}. $bare"
            else -> prefix + bare
        }
    }
    val text = state.text.substring(0, range.first) + rewritten + state.text.substring(range.last + 1)
    return EditState(text, range.first, range.first + rewritten.length)
}

private fun wrap(state: EditState, open: String, close: String, placeholder: String): EditState {
    val selected = state.text.substring(state.start, state.end)
    // Already wrapped: unwrap.
    if (selected.length >= open.length + close.length && selected.startsWith(open) && selected.endsWith(close)) {
        val inner = selected.substring(open.length, selected.length - close.length)
        val text = state.text.substring(0, state.start) + inner + state.text.substring(state.end)
        return EditState(text, state.start, state.start + inner.length)
    }
    val body = selected.ifEmpty { placeholder }
    val text = state.text.substring(0, state.start) + open + body + close + state.text.substring(state.end)
    return EditState(text, state.start + open.length, state.start + open.length + body.length)
}

private fun insertBlock(state: EditState, block: String): EditState {
    val before = state.text.substring(0, state.start).trimEnd('\n')
    val after = state.text.substring(state.end).trimStart('\n')
    val head = if (before.isEmpty()) "" else "$before\n\n"
    val text = head + block + if (after.isEmpty()) "\n" else "\n\n$after"
    val caret = head.length + block.length + 1
    return EditState(text, caret.coerceAtMost(text.length))
}

/** Puts the selected lines (or a new empty line) inside a callout box. */
private fun boxLines(state: EditState, header: String): EditState {
    var range = lineRange(state.text, state.start, state.end)
    // Inside an existing box: take the whole box, so changing its colour replaces its header.
    if (state.text.substring(range.first, range.last + 1).trimStart().startsWith(">")) {
        var first = range.first
        while (first > 0) {
            val previousStart = state.text.lastIndexOf('\n', first - 2).let { if (it < 0) 0 else it + 1 }
            if (!state.text.substring(previousStart, first - 1).trimStart().startsWith(">")) break
            first = previousStart
        }
        range = first..range.last
    }
    val selected = state.text.substring(range.first, range.last + 1)
    val body = selected.split('\n').filterNot { it.trim().startsWith("> [!") }.joinToString("\n") { line ->
        val bare = line.replace(Regex("^>\\s?(\\[![A-Za-z]+][^\\n]*)?"), "")
        if (bare.isBlank()) ">" else "> $bare"
    }.lines().filterNot { it.trim().startsWith("> [!") }.joinToString("\n")
    val block = if (selected.isBlank()) "$header\n> " else "$header\n$body"
    val before = state.text.substring(0, range.first).trimEnd('\n')
    val after = state.text.substring(range.last + 1).trimStart('\n')
    val head = if (before.isEmpty()) "" else "$before\n\n"
    val text = head + block + if (after.isEmpty()) "" else "\n\n$after"
    val caret = head.length + block.length
    return EditState(text, caret)
}

private fun insertTag(state: EditState): EditState {
    val selected = state.text.substring(state.start, state.end).trim()
    val tag = "#" + selected.ifEmpty { "tag" }.replace(Regex("\\s+"), "-").removePrefix("#")
    val needsSpace = state.start > 0 && !state.text[state.start - 1].isWhitespace()
    val inserted = (if (needsSpace) " " else "") + tag
    val text = state.text.substring(0, state.start) + inserted + state.text.substring(state.end)
    val tagStart = state.start + inserted.length - tag.length + 1
    return EditState(text, tagStart, state.start + inserted.length)
}
