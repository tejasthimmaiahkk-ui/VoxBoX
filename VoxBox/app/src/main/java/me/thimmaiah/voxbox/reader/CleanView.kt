package me.thimmaiah.voxbox.reader

/** Callouts that are about the note (review and provenance), not part of the lesson. */
private val REVIEW_CALLOUTS = setOf("note", "warning", "caution", "danger", "info", "bug", "question")

/**
 * The note as pure lesson content, for revising.
 *
 * Hides what is there for checking rather than learning: auto-correction notes, fact checks,
 * lecturer-mistake corrections, diagram checks and the end-of-session review. Kept, because they
 * are content: IMP sections, AI clarifications, diagrams and their reference figures. Nothing is
 * removed from the stored note; this only changes what the reader draws.
 */
fun cleanNoteMarkdown(markdown: String): String {
    val out = mutableListOf<String>()
    var skippingCallout = false
    var skippingSection = false
    var sectionLevel = 0
    for (line in markdown.split('\n')) {
        val trimmed = line.trim()
        val heading = Regex("^(#{1,6})\\s+(.*)$").matchEntire(trimmed)
        if (skippingSection) {
            if (heading != null && heading.groupValues[1].length <= sectionLevel) {
                skippingSection = false
            } else {
                continue
            }
        }
        if (heading != null && heading.groupValues[2].trim().equals("End-of-session check", ignoreCase = true)) {
            skippingSection = true
            sectionLevel = heading.groupValues[1].length
            continue
        }
        val callout = Regex("^>\\s*\\[!(\\w+)]").find(trimmed)
        if (callout != null) {
            skippingCallout = callout.groupValues[1].lowercase() in REVIEW_CALLOUTS
            if (skippingCallout) continue
        } else if (skippingCallout) {
            if (trimmed.startsWith(">")) continue
            skippingCallout = false
        }
        out += line
    }
    return out.joinToString("\n").replace(Regex("\n{3,}"), "\n\n").trim()
}
