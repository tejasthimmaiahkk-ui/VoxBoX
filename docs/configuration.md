# Configuration

## Proxy (environment variables)

The proxy reads only environment variables; it does not load `.env` files. On Render they are set
in the dashboard (secrets) or in `render.yaml` (non-secret values).

### Required in live mode

| Variable | Description |
| --- | --- |
| `OPENROUTER_API_KEY` | Provider key. Server only — never in Git, Gradle files or the APK. |
| `VOXBOX_CLIENT_TOKEN` | Bearer token the app must send. At least 24 characters, no whitespace. Generate with `openssl rand -base64 32`. In live mode the proxy refuses pipeline calls without it. |

### Server

| Variable | Default | Description |
| --- | --- | --- |
| `PORT` | `8787` | Listening port (Render injects its own). |
| `HOST` | `127.0.0.1` | Bind address. Use `0.0.0.0` in containers. |
| `MOCK_AI` | unset | `1` returns deterministic mock output for every pipeline; no provider calls. |
| `MOCK_VISION` | unset | Older alias of `MOCK_AI`. |
| `VOXBOX_REQUEST_LOG` | on | `off` disables the one-line-per-request log (route, status, duration). |

### Limits

| Variable | Default | Description |
| --- | --- | --- |
| `VOXBOX_RATE_LIMIT_MAX` | `60` | Requests per window per caller. |
| `VOXBOX_RATE_LIMIT_WINDOW_MS` | `60000` | Rate-limit window. |
| `VOXBOX_DAILY_REQUEST_BUDGET` | `1500` | Hard daily cap on provider-backed requests (in memory, per instance). |

Fixed in code: 14 MiB per request, 8 MiB per image, 10 MiB per audio chunk; note context capped at
4 000 (syllabus) + 4 000 (outline) + 6 000 (recent Markdown) characters.

### Models

| Variable | Default | Used for |
| --- | --- | --- |
| `VOXBOX_TRANSCRIPTION_MODEL` | `google/gemini-3.1-flash-lite` | Audio transcription with speaker labels |
| `VOXBOX_VISION_MODEL` | `google/gemini-2.5-flash-lite` | Board extraction |
| `VOXBOX_NOTE_MODEL` | `google/gemini-2.5-flash-lite` | Note deltas, consolidation |
| `VOXBOX_FALLBACK_MODEL` | `google/gemini-3.1-flash-lite` | Retry model when the note model is rate-limited |
| `VOXBOX_VERIFY_MODEL` | `google/gemini-3.1-flash-lite` | Live fact check and end-of-session verification |
| `VOXBOX_DIAGRAM_MATCH_MODEL` | `google/gemini-2.5-flash` | Comparing a diagram crop with reference candidates |
| `VOXBOX_LIVE_FACT_CHECK` | on | `off` skips the live fact-check pass |

`GET /health` reports the models actually in use, which is the quickest way to confirm a change.

## Android build (Gradle properties or environment variables)

Each value can be passed as `-P<NAME>=…` on the Gradle command line, set in
`~/.gradle/gradle.properties`, or exported as an environment variable. Do **not** put the token in
the project's `gradle.properties`, which is committed.

| Name | Debug | Release |
| --- | --- | --- |
| `VOXBOX_API_BASE_URL` | ignored — always `http://127.0.0.1:8787` (via `adb reverse`) | **Required.** Absolute HTTPS URL, no credentials. |
| `VOXBOX_CLIENT_TOKEN` | optional (a local proxy without a token accepts calls) | **Required.** Must equal the proxy's token. |

Both are compiled into `BuildConfig`. Release builds fail fast with a clear message if either is
missing or malformed (`validateVoxBoxReleaseClientToken`, `validateVoxBoxReleaseApiBaseUrl`).

### Build facts

| Item | Value |
| --- | --- |
| Application ID | `me.thimmaiah.voxbox` |
| minSdk / targetSdk / compileSdk | 26 / 36 / 36 |
| Java target | 11 |
| Kotlin | 2.2.10, Compose BOM 2026.02.01 |
| Signing | Release is signed with the local debug keystore for coursework demos only — never publish it. |

## In-app settings

Stored with DataStore (`data/SettingsRepository.kt`) and changeable on the phone:

| Setting | Default | Where |
| --- | --- | --- |
| Board capture interval | 2 s (range 2–30 s) | Capture setup and the live tuning panel |
| Change threshold | 8% (range 2–30%) | Capture setup and the live tuning panel |
| Note policy | Runnable notes | Capture setup |
| Note detail | Concise (Concise / Standard / Detailed) | Capture setup |
| Auto headings | on | Settings ▸ Notes |
| Theme / accent | System / Blue | Settings ▸ Appearance |
| Reading size, serif, focus mode | 1 / off / off | Settings ▸ Appearance |
| Keep raw frames | off | Settings ▸ Privacy & storage |
| Keep screen awake while capturing | on | Settings ▸ Privacy & storage |
| Export format / include review flags | Markdown + assets ZIP / on | Settings ▸ Export defaults |

Values set on the capture screen apply to that session only and are not written back as defaults.
