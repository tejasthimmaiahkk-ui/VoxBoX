package me.thimmaiah.voxbox.board

import java.util.Base64
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL
import java.nio.charset.StandardCharsets
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.put
import me.thimmaiah.voxbox.network.applyVoxBoxClientAuth
import me.thimmaiah.voxbox.network.validatedVoxBoxUrl
import me.thimmaiah.voxbox.network.voxBoxApiEndpoint

private const val MAX_DIAGRAM_RESPONSE_BYTES = 4 * 1024 * 1024

/** An openly licensed reference figure found to match a damaged capture, with its attribution. */
data class ReferenceDiagram(
    val imageBytes: ByteArray,
    val mimeType: String,
    val title: String,
    val sourceUrl: String,
    val author: String,
    val license: String,
    val matchConfidence: Double,
)

/** The proxy's verdict on one cropped board diagram. */
data class DiagramCheck(
    /** clear, unclear, cut_off, wrong or not_a_diagram. */
    val quality: String,
    val issues: String,
    val canonicalName: String,
    val reference: ReferenceDiagram?,
)

fun interface DiagramVerificationClient {
    suspend fun verify(jpegBytes: ByteArray, caption: String, context: String): DiagramCheck
}

/**
 * Asks the proxy to judge a cropped diagram and, if it is cut off, unclear or wrong, to find a
 * matching openly licensed reference figure. Best effort by design: the caller treats any failure
 * as "no check", because the captured crop is already in the note and must never be lost to this.
 */
class HttpDiagramVerificationClient(
    endpoint: String = voxBoxApiEndpoint("/v1/diagrams/verify"),
    private val connectTimeoutMillis: Int = 8_000,
    private val readTimeoutMillis: Int = 75_000,
    private val connectionFactory: (URL) -> HttpURLConnection = { url -> url.openConnection() as HttpURLConnection },
) : DiagramVerificationClient {
    private val endpointUrl = validatedVoxBoxUrl(endpoint)
    private val json = Json { ignoreUnknownKeys = true }

    override suspend fun verify(jpegBytes: ByteArray, caption: String, context: String): DiagramCheck =
        withContext(Dispatchers.IO) {
            require(jpegBytes.isNotEmpty())
            me.thimmaiah.voxbox.network.SentLog.image(jpegBytes, "diagram")
            val body = buildJsonObject {
                put("imageBase64", Base64.getEncoder().encodeToString(jpegBytes))
                put("mimeType", "image/jpeg")
                put("caption", caption.take(300))
                put("context", context.take(1_500))
            }.toString().toByteArray(StandardCharsets.UTF_8)
            val connection = connectionFactory(endpointUrl)
            try {
                connection.requestMethod = "POST"
                connection.connectTimeout = connectTimeoutMillis
                connection.readTimeout = readTimeoutMillis
                connection.doOutput = true
                connection.useCaches = false
                connection.instanceFollowRedirects = false
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8")
                connection.setRequestProperty("Accept", "application/json")
                connection.applyVoxBoxClientAuth()
                connection.setFixedLengthStreamingMode(body.size)
                connection.outputStream.use { it.write(body) }
                val status = connection.responseCode
                if (status !in 200..299) throw IOException("Diagram check returned HTTP $status.")
                parseDiagramCheck(connection.inputStream.use(::readLimited), json)
            } catch (error: CancellationException) {
                throw error
            } finally {
                connection.disconnect()
            }
        }
}

internal fun parseDiagramCheck(body: String, json: Json = Json { ignoreUnknownKeys = true }): DiagramCheck {
    val root = json.parseToJsonElement(body).jsonObject
    fun JsonObject.text(key: String) = this[key]?.jsonPrimitive?.contentOrNull.orEmpty()
    val reference = (root["reference"] as? JsonObject)?.let { ref ->
        val mime = ref.text("mimeType")
        val bytes = runCatching { Base64.getMimeDecoder().decode(ref.text("imageBase64")) }.getOrNull()
        if (bytes == null || bytes.isEmpty() || mime !in setOf("image/png", "image/jpeg", "image/webp")) {
            null
        } else {
            ReferenceDiagram(
                imageBytes = bytes,
                mimeType = mime,
                title = ref.text("title").take(200),
                sourceUrl = ref.text("sourceUrl").take(400),
                author = ref.text("author").take(200),
                license = ref.text("license").take(80),
                matchConfidence = ref["matchConfidence"]?.jsonPrimitive?.doubleOrNull ?: 0.0,
            )
        }
    }
    return DiagramCheck(
        quality = root.text("quality").ifBlank { "clear" },
        issues = root.text("issues").take(500),
        canonicalName = root.text("canonicalName").take(200),
        reference = reference,
    )
}

/** Markdown appended under a captured diagram once it has been checked. Exposed for tests. */
internal fun diagramCheckMarkdown(check: DiagramCheck, referencePath: String?): String {
    val problem = when (check.quality) {
        "cut_off" -> "cut off"
        "unclear" -> "unclear"
        "wrong" -> "possibly wrong"
        else -> return ""
    }
    val name = check.canonicalName.ifBlank { "diagram" }
    val lines = mutableListOf(
        "> [!info] Diagram check · $problem",
        "> ${check.issues.ifBlank { "The captured $name is $problem." }.replace('\n', ' ')}",
    )
    val reference = check.reference
    if (reference == null || referencePath == null) {
        lines += "> No matching openly licensed reference figure was found; compare with your textbook."
        return lines.joinToString("\n")
    }
    lines += "> A matching reference figure is shown below; the board capture above is kept as evidence."
    val safeTitle = name.replace("[", "(").replace("]", ")")
    val license = reference.license.ifBlank { "see source" }
    // Plain text, not a Markdown link: the in-app reader shows link syntax literally, and the source
    // must stay readable wherever the note is opened.
    val credit = buildString {
        append("*Reference: ${reference.title} by ${reference.author.ifBlank { "unknown author" }}, $license, Wikimedia Commons")
        if (reference.sourceUrl.startsWith("https://")) append(" (${reference.sourceUrl.removePrefix("https://")})")
        append(". Matched by AI to the board capture.*")
    }
    return lines.joinToString("\n") + "\n\n![Reference: $safeTitle]($referencePath)\n\n$credit"
}

private fun readLimited(input: InputStream): String {
    val output = ByteArrayOutputStream()
    val buffer = ByteArray(16 * 1024)
    var total = 0
    while (true) {
        val count = input.read(buffer)
        if (count < 0) break
        total += count
        if (total > MAX_DIAGRAM_RESPONSE_BYTES) throw IOException("Diagram check response is too large.")
        output.write(buffer, 0, count)
    }
    return output.toString(StandardCharsets.UTF_8.name())
}
