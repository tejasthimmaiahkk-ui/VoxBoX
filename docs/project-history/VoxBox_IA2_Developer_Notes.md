# VoxBox — Developer Notes for the IA 2 Screening

A one-page technical companion to `VoxBox_IA2_Screening.pptx`: what the system is built with, how
the data is stored, and the algorithms behind each module. The full guide is `developer.md` in the
repository root.

---

## 1. Overall implementation

| Layer | Technology | Responsibility |
|---|---|---|
| UI | Kotlin, Jetpack Compose (Material 3) | Home, Capture setup, Live session, Note reader, Library, Settings; Light and Dark themes |
| Capture | `AudioRecord` (16 kHz mono PCM16), CameraX | Continuous audio; board frames at an adaptive interval |
| Session logic | `CaptureSessionViewModel`, Kotlin coroutines and channels | Orders audio, frames, retries, Stop, merge and verification |
| On-device processing | Pure Kotlin (`audio/`, `board/`, `reader/`), ML Kit OCR fallback | Speech detection, chunking, frame-change detection, Markdown and diagram parsing |
| Storage | Room (SQLite) in app-private storage | Notes, sessions, evidence, assets |
| Backend | Node.js proxy (`server/server.mjs`), hosted on Render | Holds the AI key, token, rate limits, daily budget, strict response checks |
| AI models (via OpenRouter) | Gemini flash-lite family | Transcription, board extraction, note writing, verification, merge |

**Flow:** microphone and camera → on-device filtering → evidence saved locally → transcription or board
extraction through the proxy → note update (append-only, revision-checked) → reader.

---

## 2. Database (Room / SQLite)

| Table | Role | Key relationships |
|---|---|---|
| `folders` | Nested organisation of notes | self-reference `parent_id` |
| `notes` | The note a student reads | contains `note_blocks`, records `capture_sessions` |
| `note_blocks` | Ordered content of a note | belongs to one note (total) |
| `note_locations` | Which folder a note is filed in | note ↔ folder |
| `syllabi` | Imported course vocabulary | guides capture sessions |
| `capture_sessions` | One live recording: mode, status, revision | belongs to one note; produces evidence |
| `transcript_segments` | Speech evidence: text, speaker, timestamps | belongs to one session (total); never rewritten |
| `visual_evidence` | Board-frame evidence: fingerprint, state | belongs to one session (total); never rewritten |
| `note_assets` | Diagram crops saved with a note | yielded by visual evidence |
| `block_provenance` | Which evidence produced which note block | block ↔ evidence |

**Design rules:** evidence is written before any AI step and is never overwritten. Each note update
is accepted only if the note's revision and SHA-256 hash still match. The ER diagram (Chen
notation) and the DFDs (levels 0, 1 and 2) are on slides 4–7.

---

## 3. Core algorithms

### 3.1 Adaptive speech detection and pause-aware chunking — `audio/PcmAudioChunkRecorder.kt`
- Audio is split into **20 ms frames**, and each frame's loudness (RMS) is measured.
- A running **noise floor** follows the room. It drops quickly to quiet levels
  (`0.7·floor + 0.3·rms`) and rises slowly (`0.999·floor + 0.001·rms`, about 20 s), so a fan or
  music does not raise it to the lecturer's level.
- A frame is **speech** if `rms > max(2 × floor, 12)`, that is, about 6 dB above the room.
- After **16 s** of audio, the chunk is cut at the first **360 ms pause**; **28 s** is the hard limit.
  Each chunk repeats the last **2 s** of the previous one.
- Chunks with **under 0.4 s of speech** are not sent, which saves cost without losing content.

### 3.2 On-device frame-change detection — `board/FrameChangeDetector.kt`
- Each frame is shrunk to a **32 × 32 brightness grid**, exposure-compensated, and compared with the
  last saved board.
- A frame is accepted only when the board has **changed and settled**, so a lecturer walking past
  does not count. Similar frames are deleted on the phone and never uploaded.
- Diagram crops are taken only on **Capture now**, and boxes that touch or overlap are merged into
  one crop (`mergeAdjacentRegions`).

### 3.3 Overlap repair — `audio/TranscriptOverlap.kt`
- Because chunks overlap by 2 s, the seam is transcribed twice. The longest matching word run
  (3 or more words) between the previous chunk's end and the new chunk's start is removed.

### 3.4 Offline-safe retry queue — `CaptureSessionViewModel.keepTryingWhileCapturing`
- Audio is processed through **one ordered queue**, so notes are always written in lecture order.
- Retryable failures (timeouts, network, 5xx, 429) wait **0.75 s → 2 s → 4 s → … → 30 s** and wait
  for the network to return. Permanent failures stop at once.
- The recovery WAV is deleted **only after a valid AI note update**. After Stop there is a 90 s grace.

### 3.5 Append-only note updates with optimistic revision — `notes/CaptureSessionDao.kt`
- The phone sends a bounded context (outline, recent text, revision, SHA-256 hash), and the server
  returns **only new text to append**.
- The update commits only if the revision is unchanged. A repeated request is idempotent, and a
  conflicting one is rejected (HTTP 409).

### 3.6 Grounding guard and end-of-session checks — `server/server.mjs`
- Generated sections whose words are not supported by the evidence are **discarded**.
- At Stop, a **merge** pass combines topics the lecturer repeated; it is rejected if it drops a
  diagram or shrinks the note below 35 %. A second model then **verifies** formulas and concepts
  and adds suggestions only.
- If the AI provider rate-limits the note model, the server **falls back** to a second model.

### 3.7 Built-in diagrams — `reader/Diagrams.kt`, `reader/DiagramView.kt`
- For a process, the AI must write a ```` ```mermaid flowchart ```` block; for numeric trends it may
  write an `xychart-beta` block.
- The app parses this small Mermaid subset and draws it natively in Compose. Unsupported diagrams
  are shown as code.

---

## 4. Results to quote

| Measure | Value |
|---|---|
| Live lecture coverage | ≈ 80 % on the re-run segment (from ≈ 40 % in run 1), captions as ground truth |
| Automated tests | 145 Android + 47 backend, all passing |
| Deployment | Hosted proxy on Render; tested on an Android 16 phone |

## 5. Future enhancements
90 % coverage through a second transcript pass · automatic board framing · on-device speech
recognition for long outages · following the lecturer's voice across the whole session.
