package me.thimmaiah.voxbox.reader

import androidx.compose.foundation.background
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.Alignment
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import me.thimmaiah.voxbox.ui.theme.LocalVbStatus
import me.thimmaiah.voxbox.ui.theme.VbMono
import me.thimmaiah.voxbox.ui.theme.VbShape

/**
 * Renders parsed Markdown.
 *
 * Replaces showing the source: a note full of `##` and `**` is harder to read than the transcript
 * it was made from, which defeats the point of writing it.
 */
@Composable
fun MarkdownBody(
    markdown: String,
    bodyStyle: TextStyle,
    query: String = "",
    modifier: Modifier = Modifier,
    onEdit: (() -> Unit)? = null,
) {
    val blocks = parseMarkdownBlocks(markdown)
    Column(modifier) {
        blocks.forEach { block -> MarkdownBlock(block, bodyStyle, query, onEdit) }
    }
}

@Composable
private fun MarkdownBlock(
    block: MdBlock,
    bodyStyle: TextStyle,
    query: String,
    onEdit: (() -> Unit)?,
) {
    val status = LocalVbStatus.current
    val tapToEdit = if (onEdit != null) Modifier.clickable(onClick = onEdit) else Modifier

    when (block) {
        is MdBlock.Heading -> {
            Spacer(Modifier.height(if (block.level <= 2) 18.dp else 12.dp))
            Text(
                text = annotate(block.spans, query, MaterialTheme.colorScheme.primary),
                style = when (block.level) {
                    1 -> MaterialTheme.typography.displaySmall
                    2 -> MaterialTheme.typography.titleLarge
                    else -> MaterialTheme.typography.titleMedium
                },
                color = MaterialTheme.colorScheme.onBackground,
                modifier = tapToEdit,
            )
            Spacer(Modifier.height(6.dp))
        }

        is MdBlock.Paragraph -> Text(
            text = annotate(block.spans, query, MaterialTheme.colorScheme.primary),
            style = bodyStyle,
            color = MaterialTheme.colorScheme.onBackground,
            modifier = tapToEdit.padding(vertical = 5.dp),
        )

        is MdBlock.Bullet -> Row(
            modifier = Modifier.padding(
                start = (block.depth * 16).dp,
                top = 3.dp,
                bottom = 3.dp,
            ),
        ) {
            Box(
                Modifier
                    // Aligns the dot with the first text line rather than the block's top edge.
                    .padding(top = with(bodyStyle) { (fontSize.value * 0.62f).dp })
                    .size(5.dp)
                    .clip(VbShape.pill)
                    .background(MaterialTheme.colorScheme.primary),
            )
            Spacer(Modifier.width(10.dp))
            Text(
                text = annotate(block.spans, query, MaterialTheme.colorScheme.primary),
                style = bodyStyle,
                color = MaterialTheme.colorScheme.onBackground,
                modifier = tapToEdit,
            )
        }

        is MdBlock.Numbered -> Row(
            modifier = Modifier.padding(
                start = (block.depth * 16).dp,
                top = 3.dp,
                bottom = 3.dp,
            ),
        ) {
            Text(
                text = "${block.number}.",
                style = bodyStyle.copy(fontWeight = FontWeight.SemiBold),
                color = MaterialTheme.colorScheme.primary,
            )
            Spacer(Modifier.width(8.dp))
            Text(
                text = annotate(block.spans, query, MaterialTheme.colorScheme.primary),
                style = bodyStyle,
                color = MaterialTheme.colorScheme.onBackground,
                modifier = tapToEdit,
            )
        }

        is MdBlock.Quote -> {
            val kind = block.callout?.lowercase()
            if (kind == "important") {
                ImportantCallout(block, bodyStyle, query, onEdit)
                return
            }
            // A callout carries meaning the app depends on: a "note" callout is where an accepted
            // AI suggestion is recorded, and it has to look unlike the lecturer's own words.
            val tone = when (kind) {
                "warning", "caution", "danger", "bug" -> status.review
                "note", "info", "tip", "abstract", "example" -> MaterialTheme.colorScheme.primary
                else -> status.fg3
            }
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(vertical = 8.dp)
                    .clip(VbShape.media)
                    .background(tone.copy(alpha = 0.08f))
                    .padding(12.dp),
            ) {
                Box(
                    Modifier
                        .width(3.dp)
                        .height(with(bodyStyle) { (lineHeight.value * 1.4f).dp })
                        .clip(VbShape.pill)
                        .background(tone),
                )
                Spacer(Modifier.width(10.dp))
                Column {
                    if (block.callout != null) {
                        Text(
                            text = (block.title ?: block.callout).uppercase(),
                            style = MaterialTheme.typography.labelSmall,
                            color = tone,
                        )
                        Spacer(Modifier.height(4.dp))
                    }
                    if (block.callout != null && block.children.isNotEmpty()) {
                        block.children.forEach { child -> MarkdownBlock(child, bodyStyle, query, onEdit) }
                    } else {
                        Text(
                            text = annotate(block.spans, query, MaterialTheme.colorScheme.primary),
                            style = bodyStyle,
                            color = MaterialTheme.colorScheme.onSurface,
                        )
                    }
                }
            }
        }

        is MdBlock.Diagram -> DiagramView(block.spec, bodyStyle, tapToEdit)

        // Never wrapped: a wrapped equation is a wrong equation.
        is MdBlock.Code -> Box(
            Modifier
                .fillMaxWidth()
                .padding(vertical = 8.dp)
                .clip(VbShape.media)
                .background(MaterialTheme.colorScheme.surfaceVariant)
                .horizontalScroll(rememberScrollState())
                .padding(14.dp),
        ) {
            Text(
                text = if (block.isMath) latexToReadable(block.text) else block.text,
                style = if (block.isMath) {
                    bodyStyle.copy(
                        fontFamily = androidx.compose.ui.text.font.FontFamily.Serif,
                        fontStyle = FontStyle.Italic,
                        fontSize = bodyStyle.fontSize * 1.08f,
                    )
                } else {
                    bodyStyle.copy(fontFamily = VbMono, fontSize = bodyStyle.fontSize * 0.92f)
                },
                color = if (block.isMath) {
                    MaterialTheme.colorScheme.primary
                } else {
                    MaterialTheme.colorScheme.onSurface
                },
                softWrap = false,
            )
        }

        is MdBlock.Table -> Column(
            Modifier
                .fillMaxWidth()
                .padding(vertical = 10.dp)
                .clip(VbShape.media)
                .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
                .horizontalScroll(rememberScrollState()),
        ) {
            TableRow(block.header, bodyStyle, query, header = true)
            block.rows.forEach { row ->
                Box(Modifier.fillMaxWidth().height(1.dp).background(status.line))
                TableRow(row, bodyStyle, query, header = false)
            }
        }

        MdBlock.Divider -> Box(
            Modifier
                .fillMaxWidth()
                .padding(vertical = 14.dp)
                .height(1.dp)
                .background(status.line),
        )
    }
}

/** One table row. Columns are fixed-width so cells line up down the table. */
@Composable
private fun TableRow(
    cells: List<List<MdSpan>>,
    bodyStyle: TextStyle,
    query: String,
    header: Boolean,
) {
    Row(Modifier.padding(horizontal = 12.dp, vertical = 8.dp)) {
        cells.forEachIndexed { index, cell ->
            if (index > 0) Spacer(Modifier.width(14.dp))
            Text(
                text = annotate(cell, query, MaterialTheme.colorScheme.primary),
                style = if (header) {
                    bodyStyle.copy(fontWeight = FontWeight.Bold)
                } else {
                    bodyStyle
                },
                color = MaterialTheme.colorScheme.onSurface,
                modifier = Modifier.width(150.dp),
            )
        }
    }
}

/** Turns styled runs into one annotated string, marking find matches as it goes. */
@Composable
private fun annotate(
    spans: List<MdSpan>,
    query: String,
    highlightColor: androidx.compose.ui.graphics.Color,
) = buildAnnotatedString {
    val status = LocalVbStatus.current
    spans.forEach { span ->
        val style = SpanStyle(
            fontWeight = if (span.bold) FontWeight.Bold else null,
            // Maths reads as maths: an italic serif, converted from LaTeX source (see latexToReadable).
            fontFamily = when {
                span.math -> androidx.compose.ui.text.font.FontFamily.Serif
                span.code -> VbMono
                else -> null
            },
            fontStyle = if (span.italic || span.math) FontStyle.Italic else null,
            color = when {
                span.math -> highlightColor
                span.code -> status.fg2
                else -> androidx.compose.ui.graphics.Color.Unspecified
            },
            background = if (span.highlight) {
                highlightColor.copy(alpha = 0.22f)
            } else {
                androidx.compose.ui.graphics.Color.Unspecified
            },
        )
        val shown = if (span.math) latexToReadable(span.text) else span.text
        withStyle(style) {
            if (query.isBlank()) {
                // #tags read as tags, the same ones the Library's revise-by-tag view collects.
                if (span.code || span.math || '#' !in shown) {
                    append(shown)
                } else {
                    var last = 0
                    INLINE_TAG.findAll(shown).forEach { match ->
                        append(shown.substring(last, match.range.first))
                        withStyle(SpanStyle(color = highlightColor, fontWeight = FontWeight.SemiBold)) { append(match.value) }
                        last = match.range.last + 1
                    }
                    append(shown.substring(last))
                }
                return@withStyle
            }
            var index = 0
            while (index < shown.length) {
                val hit = shown.indexOf(query, index, ignoreCase = true)
                if (hit < 0) {
                    append(shown.substring(index))
                    break
                }
                append(shown.substring(index, hit))
                withStyle(SpanStyle(background = highlightColor.copy(alpha = 0.26f))) {
                    append(shown.substring(hit, hit + query.length))
                }
                index = hit + query.length
            }
        }
    }
}


/** Amber, chosen to read as "marked by the teacher" in both themes and to survive greyscale print. */
private val ImpAmber = Color(0xFFF2A33A)
private val ImpInk = Color(0xFF3A2400)

/**
 * A section the lecturer flagged as examinable ("this comes for 5 marks"): a highlighted
 * background and an IMP marker, so it is the first thing a student sees when revising.
 */
@Composable
private fun ImportantCallout(
    block: MdBlock.Quote,
    bodyStyle: TextStyle,
    query: String,
    onEdit: (() -> Unit)?,
) {
    val detail = block.title
        ?.replace(Regex("^IMP\\b\\s*[·:\\-]?\\s*", RegexOption.IGNORE_CASE), "")
        ?.trim()
        .orEmpty()
    Column(
        Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp)
            .clip(VbShape.media)
            .background(ImpAmber.copy(alpha = 0.16f))
            .border(1.5.dp, ImpAmber, VbShape.media)
            .semantics { contentDescription = "Important for the exam" + if (detail.isNotEmpty()) ", $detail" else "" }
            .padding(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                text = "IMP",
                style = MaterialTheme.typography.labelLarge.copy(fontWeight = FontWeight.Black, letterSpacing = 1.sp),
                color = ImpInk,
                modifier = Modifier
                    .clip(VbShape.pill)
                    .background(ImpAmber)
                    .padding(horizontal = 10.dp, vertical = 3.dp),
            )
            if (detail.isNotEmpty()) {
                Spacer(Modifier.width(8.dp))
                Text(
                    text = detail,
                    style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.onBackground,
                )
            }
        }
        Spacer(Modifier.height(6.dp))
        if (block.children.isNotEmpty()) {
            block.children.forEach { child -> MarkdownBlock(child, bodyStyle, query, onEdit) }
        } else {
            Text(
                text = annotate(block.spans, query, MaterialTheme.colorScheme.primary),
                style = bodyStyle,
                color = MaterialTheme.colorScheme.onBackground,
            )
        }
    }
}

private val INLINE_TAG = Regex("(?<![\\w#&/])#(?![0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\\b)[A-Za-z][\\w-]{1,40}")
