package me.thimmaiah.voxbox.reader

/**
 * Turns the LaTeX subset that notes contain into readable Unicode maths.
 *
 * Notes store maths as LaTeX because Obsidian renders it, but the in-app reader showed the source:
 * a student revising saw `$a \times a = a^2$` and `\frac{X}{5}` in green code font, which a field test
 * (15 Nov 2026, an algebra lecture) rated unreadable. This is not a typesetter; it covers what
 * lecture notes actually use — operators, relations, Greek, fractions, roots, powers and indices —
 * and leaves anything it does not know as plain text rather than failing.
 */
fun latexToReadable(source: String): String {
    var text = replaceEnvironments(source.trim())
    // Wrappers whose content is plain text.
    text = replaceCommandArgument(text, listOf("text", "mathrm", "mathbf", "mathit", "operatorname", "textbf", "mathsf", "boldsymbol", "vec", "overline", "hat")) { it }
    text = replaceFractions(text)
    text = replaceRoots(text)
    text = text.replace(Regex("\\\\(left|right|big|Big|bigg|Bigg)(?=[()\\[\\]|.{}\\\\])"), "")
        .replace("\\left.", "").replace("\\right.", "")
    text = text.replace(Regex("\\^\\s*\\\\circ"), "°").replace("^{\\circ}", "°")
    SYMBOLS.forEach { (command, symbol) ->
        text = text.replace(Regex("\\\\$command(?![A-Za-z])"), symbol)
    }
    text = text.replace(Regex("\\\\[,;:! ]|\\\\q?quad"), " ").replace("\\{", "\u0001").replace("\\}", "\u0002").replace("\\%", "%")
    text = scripts(text, '^', SUPERSCRIPT)
    text = scripts(text, '_', SUBSCRIPT)
    // Any command left is shown by name, then grouping braces go.
    text = text.replace(Regex("\\\\([A-Za-z]+)"), "$1").replace("{", "").replace("}", "")
    text = text.replace('\u0001', '{').replace('\u0002', '}')
    return text.replace(Regex(" {2,}"), " ").trim()
}

private val ENVIRONMENT = Regex("""\\begin\{([A-Za-z]+\*?)\}(?:\{[lcr|]*\})?(.*?)\\end\{\1\}""", RegexOption.DOT_MATCHES_ALL)

/**
 * Writes `\begin{bmatrix} a & b \\ c & d \end{bmatrix}` as `[a, b ; c, d]` on one line, so the same
 * text works inline and in a display equation. Without this a matrix read as "beginbmatrix … endbmatrix".
 */
private fun replaceEnvironments(source: String): String = ENVIRONMENT.replace(source) { match ->
    val name = match.groupValues[1].removeSuffix("*")
    val rows = match.groupValues[2].split(Regex("""\\\\"""))
        .map { row -> row.split(Regex("""(?<!\\)&""")).map(String::trim) }
        .filter { cells -> cells.any(String::isNotEmpty) }
    val grid = name.endsWith("matrix") || name == "array"
    val body = rows.joinToString(" ; ") { cells -> cells.joinToString(if (grid) ", " else " ").trim() }
    val (open, close) = when (name) {
        "bmatrix", "matrix", "array" -> "[" to "]"
        "pmatrix" -> "(" to ")"
        "vmatrix" -> "|" to "|"
        "Vmatrix" -> "‖" to "‖"
        "Bmatrix", "cases" -> "{ " to " }"
        else -> "" to ""
    }
    // Braces are stripped as grouping further down, so literal ones are escaped here.
    open.replace("{", "\\{") + body + close.replace("}", "\\}")
}

private fun matchingBrace(text: String, open: Int): Int {
    var depth = 0
    for (index in open until text.length) {
        when (text[index]) {
            '{' -> depth++
            '}' -> if (--depth == 0) return index
        }
    }
    return -1
}

/** Reads `{...}` at [start] (or a single character), returning the content and the index after it. */
private fun argumentAt(text: String, start: Int): Pair<String, Int>? {
    var index = start
    while (index < text.length && text[index] == ' ') index++
    if (index >= text.length) return null
    if (text[index] != '{') return text[index].toString() to index + 1
    val close = matchingBrace(text, index)
    if (close < 0) return null
    return text.substring(index + 1, close) to close + 1
}

private fun replaceCommandArgument(text: String, commands: List<String>, transform: (String) -> String): String {
    var out = text
    commands.forEach { command ->
        val token = "\\$command{"
        var at = out.indexOf(token)
        while (at >= 0) {
            val close = matchingBrace(out, at + token.length - 1)
            if (close < 0) break
            out = out.substring(0, at) + transform(out.substring(at + token.length, close)) + out.substring(close + 1)
            at = out.indexOf(token, at)
        }
    }
    return out
}

private fun group(value: String): String {
    val plain = latexToReadable(value)
    return if (plain.length <= 1 || plain.all { it.isLetterOrDigit() || it in "²³¹⁰⁴⁵⁶⁷⁸⁹." }) plain else "($plain)"
}

private fun replaceFractions(text: String): String {
    var out = text
    val pattern = Regex("\\\\[dt]?frac")
    var match = pattern.find(out)
    while (match != null) {
        val numerator = argumentAt(out, match.range.last + 1) ?: break
        val denominator = argumentAt(out, numerator.second) ?: break
        val readable = "${group(numerator.first)}⁄${group(denominator.first)}"
        out = out.substring(0, match.range.first) + readable + out.substring(denominator.second)
        match = pattern.find(out, match.range.first + readable.length)
    }
    return out
}

private fun replaceRoots(text: String): String {
    var out = text
    var at = out.indexOf("\\sqrt")
    while (at >= 0) {
        var cursor = at + 5
        var index = ""
        if (cursor < out.length && out[cursor] == '[') {
            val close = out.indexOf(']', cursor)
            if (close < 0) break
            index = out.substring(cursor + 1, close)
            cursor = close + 1
        }
        val radicand = argumentAt(out, cursor) ?: break
        val prefix = when (index) { "" -> ""; "3" -> ""; else -> index.map { SUPERSCRIPT[it] ?: it }.joinToString("") }
        val root = if (index == "3") "∛" else "$prefix√"
        val readable = root + group(radicand.first)
        out = out.substring(0, at) + readable + out.substring(radicand.second)
        at = out.indexOf("\\sqrt", at + readable.length)
    }
    return out
}

/** Converts `^2`, `^{n+1}`, `_i`, `_{max}` into raised or lowered characters where Unicode has them. */
private fun scripts(text: String, marker: Char, table: Map<Char, Char>): String {
    val out = StringBuilder()
    var index = 0
    while (index < text.length) {
        val c = text[index]
        if (c != marker) {
            out.append(c)
            index++
            continue
        }
        val argument = argumentAt(text, index + 1)
        if (argument == null) {
            out.append(c)
            index++
            continue
        }
        val content = argument.first.trim()
        val mapped = content.map { table[it] }
        if (content.isNotEmpty() && mapped.all { it != null }) {
            out.append(mapped.joinToString(""))
        } else {
            out.append(marker).append(if (content.length == 1) content else "($content)")
        }
        index = argument.second
    }
    return out.toString()
}

private val SUPERSCRIPT = mapOf(
    '0' to '⁰', '1' to '¹', '2' to '²', '3' to '³', '4' to '⁴', '5' to '⁵', '6' to '⁶', '7' to '⁷', '8' to '⁸', '9' to '⁹',
    // Raised signs and brackets are missing from the device serif font (they drew as boxes), so a
    // power such as 1+1+1 is written x^(1+1+1) instead.
    'n' to 'ⁿ', 'i' to 'ⁱ', 'a' to 'ᵃ', 'b' to 'ᵇ',
    'c' to 'ᶜ', 'd' to 'ᵈ', 'e' to 'ᵉ', 'f' to 'ᶠ', 'g' to 'ᵍ', 'h' to 'ʰ', 'j' to 'ʲ', 'k' to 'ᵏ', 'l' to 'ˡ', 'm' to 'ᵐ',
    'o' to 'ᵒ', 'p' to 'ᵖ', 'r' to 'ʳ', 's' to 'ˢ', 't' to 'ᵗ', 'u' to 'ᵘ', 'v' to 'ᵛ', 'w' to 'ʷ', 'x' to 'ˣ', 'y' to 'ʸ',
    'z' to 'ᶻ', 'T' to 'ᵀ', ' ' to ' ',
)

private val SUBSCRIPT = mapOf(
    '0' to '₀', '1' to '₁', '2' to '₂', '3' to '₃', '4' to '₄', '5' to '₅', '6' to '₆', '7' to '₇', '8' to '₈', '9' to '₉',
    'a' to 'ₐ', 'e' to 'ₑ', 'o' to 'ₒ', 'x' to 'ₓ', 'h' to 'ₕ',
    'k' to 'ₖ', 'l' to 'ₗ', 'm' to 'ₘ', 'n' to 'ₙ', 'p' to 'ₚ', 's' to 'ₛ', 't' to 'ₜ', 'i' to 'ᵢ', 'j' to 'ⱼ', 'r' to 'ᵣ',
    'u' to 'ᵤ', 'v' to 'ᵥ',
)

/** Longest names first so `\leq` is not read as `\le` followed by `q`. */
private val SYMBOLS: List<Pair<String, String>> = listOf(
    "times" to "×", "cdot" to "·", "div" to "÷", "pm" to "±", "mp" to "∓", "neq" to "≠", "ne" to "≠",
    "leq" to "≤", "le" to "≤", "geq" to "≥", "ge" to "≥", "approx" to "≈", "equiv" to "≡", "propto" to "∝",
    "infty" to "∞", "rightarrow" to "→", "Rightarrow" to "⇒", "leftarrow" to "←", "Leftarrow" to "⇐",
    "leftrightarrow" to "↔", "Leftrightarrow" to "⇔", "implies" to "⇒", "iff" to "⇔", "to" to "→", "gets" to "←",
    "sum" to "Σ", "prod" to "Π", "int" to "∫", "oint" to "∮", "partial" to "∂", "nabla" to "∇", "degree" to "°",
    "circ" to "∘", "in" to "∈", "notin" to "∉", "subseteq" to "⊆", "subset" to "⊂", "cup" to "∪", "cap" to "∩",
    "forall" to "∀", "exists" to "∃", "angle" to "∠", "perp" to "⊥", "parallel" to "∥", "therefore" to "∴",
    "because" to "∵", "ldots" to "…", "cdots" to "⋯", "dots" to "…", "sim" to "∼", "ll" to "≪", "gg" to "≫",
    "alpha" to "α", "beta" to "β", "gamma" to "γ", "delta" to "δ", "epsilon" to "ε", "varepsilon" to "ε",
    "zeta" to "ζ", "eta" to "η", "theta" to "θ", "vartheta" to "ϑ", "iota" to "ι", "kappa" to "κ", "lambda" to "λ",
    "mu" to "μ", "nu" to "ν", "xi" to "ξ", "pi" to "π", "rho" to "ρ", "sigma" to "σ", "tau" to "τ", "upsilon" to "υ",
    "phi" to "φ", "varphi" to "φ", "chi" to "χ", "psi" to "ψ", "omega" to "ω", "Gamma" to "Γ", "Delta" to "Δ",
    "Theta" to "Θ", "Lambda" to "Λ", "Xi" to "Ξ", "Pi" to "Π", "Sigma" to "Σ", "Phi" to "Φ", "Psi" to "Ψ",
    "Omega" to "Ω", "hbar" to "ħ", "ell" to "ℓ", "log" to "log", "ln" to "ln", "sin" to "sin", "cos" to "cos",
    "tan" to "tan", "lim" to "lim", "max" to "max", "min" to "min", "exp" to "exp",
).sortedByDescending { it.first.length }
