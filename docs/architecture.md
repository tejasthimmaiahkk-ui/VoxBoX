# Architecture

VoxBox has three parts: an Android app that captures and stores evidence, a small proxy that owns
the AI credentials and enforces the rules, and a third-party model provider (OpenRouter).

![Layered architecture](diagrams/print/architecture.png)

## 1. Design principles

1. **Evidence before interpretation.** Raw transcript segments and board frames are written to the
   phone's database *before* any model is called, and nothing a model returns may overwrite them.
2. **The phone does the cheap work.** An on-device filter drops roughly 90% of camera frames before
   upload; silent audio chunks are never sent.
3. **The model may only append.** Live note updates are deltas appended to one block, guarded by a
   revision number and a content hash.
4. **A validator, not a prompt, is the guarantee.** Every model response is checked against a strict
   JSON schema and, for notes, against the evidence it claims to summarise.
5. **The provider key never leaves the server.** The app authenticates to the proxy with a separate,
   rotatable client token.

## 2. Components

| Layer | Where | Responsibilities |
| --- | --- | --- |
| Presentation | `android/.../home, session, reader, library, settings, onboarding, ui` | Jetpack Compose screens, navigation, theming |
| Coordination | `CaptureSessionViewModel`, `NoteLibraryViewModel` | Owns a running session, sequences capture → upload → commit |
| Domain | `audio/`, `board/`, `reader/` parsers | Chunking, VAD, frame-change detection, overlap repair, pace tracking, Markdown model |
| Data | `notes/` (Room), `data/` (DataStore), app-private files | Notes, blocks, evidence, assets, settings |
| Network client | `network/`, `Http*Client` classes | Authenticated HTTPS calls, retry with back-off, failure classification |
| Proxy | `server/server.mjs`, `server/intelligence.mjs` | Auth, rate limit, budget, schema enforcement, grounding, fact check, formatting |
| Provider | OpenRouter | Speech-to-text, vision, text models |

Component, deployment and class diagrams: [`diagrams/print/component.png`](diagrams/print/component.png),
[`deployment.png`](diagrams/print/deployment.png), [`class.png`](diagrams/print/class.png).

## 3. Data flow of a live session

![Level-1 data flow](diagrams/print/dfd-l1.png)

1. **Configure.** The student picks Voice or Board mode, a note policy and optionally a syllabus
   (`CaptureSetupScreen`). A capture session row and one "living" Markdown block are created.
2. **Audio.** `PcmAudioChunkRecorder` reads 16 kHz mono PCM, high-pass filters it, classifies
   20 ms frames against an adaptive noise floor, and cuts a chunk at the first natural pause after
   ~16 s (hard limit ~28 s), carrying 2 s of overlap into the next chunk. Chunks with under 0.4 s of
   speech are not sent. A recovery WAV is saved before upload.
3. **Board.** Every 2 s the camera takes a frame. `FrameChangeDetector` compares a 64 × 64
   luminance grid with the last accepted board, waits for the scene to settle, rejects blurred
   frames, and drops duplicates by perceptual fingerprint. Accepted frames have faces blacked out by
   `PrivacyMasker` and are downscaled before upload.
4. **Understand.** The proxy transcribes audio (`/v1/audio/transcribe`) and reads the board
   (`/v1/board/extract`). `TranscriptOverlap` removes words repeated at the chunk seam.
5. **Compose.** `IncrementalNoteContextBuilder` sends a bounded context (≤ 4 k syllabus, ≤ 4 k
   outline, ≤ 6 k recent Markdown, plus the new evidence, the revision and a SHA-256 of the note) to
   `/v1/notes/refine`. The proxy validates the delta, applies the grounding guard, marks IMP
   sections, runs the live fact check and normalises formatting.
6. **Commit.** `CaptureSessionDao.applyGeneratedMarkdownUpdate` appends the delta in one Room
   transaction only if the revision is unchanged; otherwise the request is rebuilt.
7. **Finish.** On Stop the queue is flushed, `/v1/notes/consolidate` merges repeated topics, and
   `/v1/notes/verify` attaches review flags.

Sequence diagram: [`diagrams/print/sequence-live.png`](diagrams/print/sequence-live.png).

## 4. Key algorithms

| Algorithm | Class | Idea |
| --- | --- | --- |
| Pause-aware chunking | `PcmAudioChunkRecorder` | Cut at the first long-enough quiet run after a soft target; the noise floor falls fast and rises slowly. |
| Frame-change detection | `FrameChangeDetector` | Exposure-compensated 64 × 64 grid, 3 × 3 shake tolerance, max of whole-grid and busiest-tile change, relative settle test (`settling < 0.45 × score`), blur gate, moving-content cap. |
| Adaptive sampling | `SpeechPaceTracker` | Words per minute over the last 5 chunks scale the base interval and threshold; never compounds. |
| Overlap repair | `TranscriptOverlap` | Remove the longest word run (≥ 3 words) that ends the previous chunk and starts the next. |
| Dominant speaker | `DominantSpeakerTracker` | One label per chunk only when a voice has ≥ 58% of voiced time and a 15-point lead. |
| Append-only delta | `GeneratedMarkdownRevision`, `CaptureSessionDao` | Optimistic revision check plus content hash; loser rebuilds. |
| Grounding guard | `server/server.mjs` | Content-word overlap of delta vs evidence ≥ 0.25 (0.15 for board-only) and ≥ 120 characters. |

Diagrams for each: `docs/diagrams/print/algo-*.png`.

## 5. Data model

Room database `voxbox-notes.db` (schema version 2), ten tables:

| Table | Holds |
| --- | --- |
| `notes` | Note title, timestamps |
| `note_blocks` | Ordered content blocks (Markdown, paragraph, …) of a note |
| `folders`, `note_locations` | Nested folders and which note lives where |
| `syllabi` | Imported syllabus text |
| `capture_sessions` | One recording: mode, status, revision, last patch id, generated block |
| `transcript_segments` | Raw transcript with speaker and timing — never updated after insert |
| `visual_evidence` | Board frames and extraction results — never updated after insert |
| `note_assets` | Diagram crops and reference figures stored as app-private files |
| `block_provenance` | Which session and evidence produced a block |

ER diagram: [`diagrams/print/er-chen.png`](diagrams/print/er-chen.png). Migrations live in
`NoteDatabaseMigrations.kt`.

## 6. Security model

See [../SECURITY.md](../SECURITY.md) and the trust-boundary diagram
[`diagrams/print/security.png`](diagrams/print/security.png). In short: three boundaries (phone,
proxy, provider); the client token is extractable from the APK by design, so its blast radius is
bounded by the proxy's rate limit and daily budget and it can be rotated without touching the
provider key.

## 7. Session lifecycle

Two layers of state:

- **Persisted** (`capture_sessions.status`): `RUNNING` → `STOPPED`. Written before the screen changes,
  so a killed process leaves an honest record and the note stays readable.
- **On screen** (`LiveCaptureStage` in `CaptureSessionViewModel`):
  `SETUP → STARTING → RUNNING → STOPPING → STOPPED`, or `ERROR` from any stage. On Stop the camera is
  released at once; queued audio is flushed (up to 90 s), then consolidation and verification run.

Board evidence rows move through `VisualEvidenceState`: `PENDING → PROCESSING → PROCESSED`, or
`FAILED` / `DISCARDED`.

The report's conceptual state machine ([`diagrams/print/state-session.png`](diagrams/print/state-session.png))
names the same behaviour in user terms (preparing, running, degraded while offline, finalising).
