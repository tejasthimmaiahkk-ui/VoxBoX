# Proxy API

The VoxBox proxy is a small HTTP service (`server/server.mjs`). The full machine-readable contract
is [`server/openapi.yaml`](../server/openapi.yaml) (OpenAPI 3.1); this page is the human summary.

- **Base URL:** `http://127.0.0.1:8787` locally; the Render URL in production (HTTPS).
- **Format:** JSON request and response bodies, at most 14 MiB per request.
- **Auth:** every `/v1/*` route requires `Authorization: Bearer <VOXBOX_CLIENT_TOKEN>`.
  `GET /health` is open so uptime checks can reach it.
- **Strictness:** unknown request fields are rejected (`400`), and every model response is validated
  against a strict JSON schema before it is returned.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Mode (`live` / `mock`), model routing, retention policy and today's budget use |
| POST | `/v1/audio/transcribe` | Transcribe one audio chunk with speaker labels and timings |
| POST | `/v1/board/extract` | Read one board frame: text, equations, concepts, diagram regions |
| POST | `/v1/notes/refine` | Turn new evidence into a note delta (append) or a full patch |
| POST | `/v1/notes/consolidate` | End of session: merge topics the lecturer repeated |
| POST | `/v1/notes/verify` | End of session: check formulas, concepts and units; return findings |
| POST | `/v1/diagrams/verify` | Judge a diagram crop and look for an openly licensed reference figure |

### `GET /health`

```json
{
  "status": "ok",
  "mode": "live",
  "models": { "vision": "google/gemini-2.5-flash-lite", "notes": "google/gemini-2.5-flash-lite",
              "transcription": "google/gemini-3.1-flash-lite" },
  "retention": "...",
  "budget": { "day": "2026-11-20", "used": 12, "limit": 1500 }
}
```

### `POST /v1/audio/transcribe`

Request: `audioBase64`, `mimeType` (e.g. `audio/wav`), `sessionId`, `chunkId`, `offsetMs`.
Response: `segments[]` of `{ id, speakerId, startMs, endMs, text }`, plus `text`, `durationMs` and
`source`. The model is told the room may be noisy and to mark unintelligible speech `[inaudible]`
rather than guess.

### `POST /v1/board/extract`

Request: `imageBase64` (JPEG, faces already masked by the app), `mimeType`.
Response: `title`, `summary`, `visibleText`, `concepts[]`, `equations[]`, `diagramRegions[]`
(normalised `{left, top, width, height, caption}`), and a confidence value.

### `POST /v1/notes/refine`

The core live-notes call. Request fields include `requestId`, `sessionId`, `baseRevision`, `mode`,
`notePolicy`, the new `transcriptSegments` / `boardEvidence`, optional `syllabusExcerpts`, and — for
delta mode — a bounded `noteContext` (`title`, `outlineMarkdown`, `recentMarkdown`,
`contentSha256`). Optional `autoHeadings` (default `true`).

Response: `requestId`, `sessionId`, `baseRevision`, `nextRevision`, `title`, `updateMode`, then
either `markdownDelta` (append) or `markdown` (full patch), `corrections[]` — review flags of the
form `{ captured, suggested, reason, severity, evidenceIds }` — `consumedEvidenceIds[]`,
`warnings[]` and `source`. Auto-corrected facts and fact-check warnings arrive inside the Markdown
as labelled callouts.

Server-side checks before a delta is returned:

1. Schema validation of the model output.
2. **Grounding guard:** content-word overlap with the evidence ≥ 0.25 (0.15 for board-only
   evidence) and ≥ 120 characters, otherwise the delta is discarded.
3. IMP markers only where the lecturer flagged importance; duplicate content removed.
4. Live fact check with a second model; confident, direct errors are auto-corrected and labelled,
   the rest become review warnings (`VOXBOX_LIVE_FACT_CHECK=off` disables it).
5. Formatting normalised (headings, spacing, dividers).

Replays with the same `sessionId` + `requestId` return the cached response (≈ 10 minutes, up to 128
entries), so a retried request never double-appends.

### `POST /v1/notes/consolidate`

Request: `sessionId`, `requestId`, `noteMarkdown` (≤ 60 000 chars), optional `subjectHint`.
Response: `markdown`, `mergedTopics[]`, `warnings[]`. Rejected (`502`) if the result is empty,
under 35% of the input length, or drops a diagram link.

### `POST /v1/notes/verify`

Request: `sessionId`, `requestId`, `noteMarkdown`. Response: `findings[]` of
`{ claim, issue, suggestion, kind, severity, confidence }`, `checkedFormulas`, `checkedConcepts`,
`warnings`.

### `POST /v1/diagrams/verify`

Request: `imageBase64`, `mimeType`, optional caption and context. Response: `quality`
(`clear | unclear | cut_off | wrong | not_a_diagram`), `issues`, `canonicalName`, `description`,
and, when a match is accepted, a `reference` with the image, title, author, licence and source URL
from Wikipedia / Wikimedia Commons. The original crop is never replaced.

## Errors

Every error has the shape:

```json
{ "error": { "code": "rate_limited", "message": "Too many requests. Retry in 12 second(s).",
             "retryable": true, "retryAfterSeconds": 12 } }
```

| Status | Code (examples) | Meaning |
| --- | --- | --- |
| 400 | `invalid_request`, `invalid_json`, `invalid_image`, `invalid_audio`, `invalid_mime_type` | Body failed validation (unknown field, wrong type, too long, undecodable media) |
| 401 | `unauthorized` | Missing or wrong client token |
| 404 | `not_found` | Unknown route |
| 413 | `request_too_large` | Body over 14 MiB, image over 8 MiB or audio over 10 MiB |
| 415 | `unsupported_media_type` | MIME type not accepted |
| 429 | `rate_limited` | Per-minute limit hit; `retryAfterSeconds` says when to retry |
| 502 | `invalid_upstream_response` | Model output failed a schema or content check |
| 503 | `provider_not_configured`, `provider_unavailable`, `daily_budget_exhausted` | No provider key, provider down, or today's budget is spent |

The app maps these to user-facing states in `network/VoxBoxServiceFailure.kt`; the operations
runbook explains each one: [server/OPERATIONS.md §9](../server/OPERATIONS.md).

## Try it

```bash
curl http://127.0.0.1:8787/health
curl -X POST http://127.0.0.1:8787/v1/notes/verify \
     -H "Authorization: Bearer $VOXBOX_CLIENT_TOKEN" -H "Content-Type: application/json" \
     -d '{"sessionId":"s1","requestId":"r1","noteMarkdown":"## Test\n- 2 + 2 = 5"}'
```
