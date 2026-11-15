package me.thimmaiah.voxbox.notes

/** One tagged piece of a note, ready to read on its own when revising. */
data class TaggedSection(
    /** "IMP" for an exam-importance callout, otherwise the #tag as written (without '#'). */
    val tag: String,
    val noteId: String,
    val noteTitle: String,
    /** The nearest heading above the section, so a section makes sense out of its note. */
    val context: String,
    val markdown: String,
)

const val IMP_TAG = "IMP"

/** `#tag` in prose: not a heading marker, not part of a word, URL or colour code. */
private val TAG_PATTERN = Regex("(?<![\\w#&/])#(?![0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\\b)([A-Za-z][\\w-]{1,40})")

/** All tags written in a piece of Markdown, outside code and maths. */
fun tagsIn(markdown: String): List<String> =
    TAG_PATTERN.findAll(stripCodeAndMath(markdown)).map { it.groupValues[1] }.distinct().toList()

private fun stripCodeAndMath(text: String): String = text
    .replace(Regex("```[\\s\\S]*?```"), " ")
    .replace(Regex("\\$\\$[\\s\\S]*?\\$\\$"), " ")
    .replace(Regex("`[^`]*`"), " ")
    .replace(Regex("\\$[^$\\n]*\\$"), " ")

/**
 * Finds what a student marked for revision in one note: every IMP callout the lecturer's cues
 * produced (or the student added), and every block carrying a #tag. Sections are whole blocks —
 * a callout, a paragraph or a list — so each reads on its own in the cross-note revision view.
 */
fun extractTaggedSections(noteId: String, noteTitle: String, markdown: String): List<TaggedSection> {
    val out = mutableListOf<TaggedSection>()
    val lines = markdown.replace("\r\n", "\n").split('\n')
    var heading = ""
    var index = 0
    var fenced = false
    while (index < lines.size) {
        val line = lines[index]
        val trimmed = line.trim()
        if (trimmed.startsWith("```") || trimmed.startsWith("~~~")) {
            fenced = !fenced
            index++
            continue
        }
        if (fenced || trimmed.isEmpty()) {
            index++
            continue
        }
        val headingMatch = Regex("^#{1,6}\\s+(.*)$").matchEntire(trimmed)
        if (headingMatch != null) {
            heading = headingMatch.groupValues[1].trim()
            // A tag on a heading tags the whole section under it.
            val tags = tagsIn(heading)
            if (tags.isNotEmpty()) {
                val body = mutableListOf(line)
                var cursor = index + 1
                while (cursor < lines.size && !Regex("^#{1,6}\\s").containsMatchIn(lines[cursor].trim()) &&
                    lines[cursor].trim() != "---"
                ) {
                    body += lines[cursor]
                    cursor++
                }
                tags.forEach { tag -> out += TaggedSection(tag, noteId, noteTitle, heading, body.joinToString("\n").trim()) }
                index = cursor
                continue
            }
            index++
            continue
        }
        // Collect one block: a run of quote lines, or a run of non-blank lines.
        val quote = trimmed.startsWith(">")
        val block = mutableListOf<String>()
        while (index < lines.size) {
            val current = lines[index].trim()
            if (current.isEmpty() || Regex("^#{1,6}\\s").containsMatchIn(current)) break
            if (quote != current.startsWith(">")) break
            block += lines[index]
            index++
        }
        val text = block.joinToString("\n")
        val tags = mutableListOf<String>()
        if (quote && Regex("^>\\s*\\[!important]", RegexOption.IGNORE_CASE).containsMatchIn(block.first().trim())) {
            tags += IMP_TAG
        }
        tags += tagsIn(text)
        tags.distinct().forEach { tag -> out += TaggedSection(tag, noteId, noteTitle, heading, text.trim()) }
    }
    return out
}

/** Tags with their counts, IMP first, then most used. */
fun tagSummary(sections: List<TaggedSection>): List<Pair<String, Int>> =
    sections.groupingBy { it.tag.lowercase() }.eachCount().entries
        .map { (key, count) -> (sections.first { it.tag.lowercase() == key }.tag) to count }
        .sortedWith(compareByDescending<Pair<String, Int>> { it.first == IMP_TAG }.thenByDescending { it.second }.thenBy { it.first.lowercase() })
