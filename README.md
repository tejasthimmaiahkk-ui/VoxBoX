# VoxBox

**An intelligent multimodal system for continuous lecture note generation using voice and visual content.**

VoxBox is an Android application that listens to a lecture and watches the board at the same time,
and writes structured Markdown notes while the lecture is still in progress. Every line of the note
stays traceable to what was actually said or written: raw transcripts and board captures are kept on
the phone as evidence, and generated text is checked against them before it is accepted.

> Final-year BCA project, St. Francis College, Bengaluru (2026–27).
> Student: Thimmaiah K K · Guide: Mr. Jyothiba Salunkhe, Assistant Professor.

<p align="center">
  <img src="docs/screenshots/light-home.png" width="200" alt="Home screen">
  <img src="docs/screenshots/14-live-board.png" width="200" alt="Live board session">
  <img src="docs/screenshots/17-note-reader.png" width="200" alt="Note reader">
</p>

---

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Testing](#testing)
- [Deployment](#deployment)
- [Documentation](#documentation)
- [Tech stack](#tech-stack)
- [Project status and limitations](#project-status-and-limitations)

## Features

**Capture**
- Continuous audio capture in overlapping chunks, cut at the speaker's natural pauses (adaptive
  noise-floor voice-activity detection, 120 Hz high-pass filter, noisy-room warning).
- Board mode: the camera samples the board every 2 s; an on-device frame-change detector
  (64 × 64 luminance grid, settle test, blur gate) uploads only frames that show new content.
- Diagrams on the board are cropped automatically and kept with the note.
- Faces in a frame are blacked out on the phone before anything is uploaded.
- Optional syllabus upload (PDF, image or text) to guide note structure.

**Notes**
- Append-only note composition with an optimistic revision check, so concurrent audio and board
  updates never overwrite each other.
- Grounding guard on the server: generated text that the evidence does not support is discarded.
- Exam cues ("this is a 5-mark question", "important") become highlighted **IMP** sections.
- Live fact check: confident, clear-cut errors are auto-corrected and marked; anything else is
  flagged for review.
- Board diagrams that are cut off or unclear are matched against openly licensed reference figures.
- End-of-session consolidation merges topics the lecturer repeated.

**Reading and revision**
- Rendered Markdown with LaTeX maths, built-in diagrams, review flags and a clean-view toggle.
- Rich editor: headings, bold, highlights, tags.
- Nested folders, search, and **revise by tag** across all notes in a folder.
- Export as an Obsidian-ready Markdown ZIP with diagram assets.

**Reliability**
- Offline-safe queue: audio is kept on the phone and retried with back-off until the network
  returns; nothing is lost when the connection drops.
- Cost controls: bounded request context, per-minute rate limit and a daily budget on the proxy.

## How it works

```
 ┌───────────────── Android phone ─────────────────┐          ┌──── Render (Docker) ────┐        ┌── OpenRouter ──┐
 │ Microphone ─► chunker ─► transcript segments    │  HTTPS   │  VoxBox proxy (Node 22) │ HTTPS  │ speech, vision │
 │ Camera ─► frame-change filter ─► board frames   │ ───────► │  auth · rate limit ·    │ ─────► │ and text models│
 │ Room DB: notes, evidence, assets                │  bearer  │  schema · grounding ·   │  key   │                │
 │ Compose UI: capture, reader, library, settings  │ ◄─────── │  fact check · budget    │ ◄───── │                │
 └─────────────────────────────────────────────────┘          └─────────────────────────┘        └────────────────┘
```

The provider API key lives only on the proxy. The app holds a client token that is useful for
nothing except calling that proxy. See [docs/architecture.md](docs/architecture.md).

## Repository layout

```
.
├── android/                 Android Studio project (Kotlin, Jetpack Compose)
│   └── app/src/
│       ├── main/java/me/thimmaiah/voxbox/   application source, by feature package
│       ├── test/                            JVM unit tests
│       └── androidTest/                     device (instrumentation) tests
├── server/                  VoxBox proxy (Node.js, no dependencies) + tests + OpenAPI spec
├── docs/                    Developer and user documentation
│   ├── diagrams/            Report diagrams (docs/diagrams/print = print versions)
│   ├── screenshots/         Device screenshots
│   ├── design/              UI redesign resources
│   └── project-history/     Logs, handoffs and review notes from development
├── report/                  Final project report (DOCX/PDF), research paper, presentations
├── tools/                   Diagram, report and deck generators (Python / Node)
├── evidence/                Milestone evidence and field-test outputs
├── Dockerfile               Proxy image (must stay at the root for Render)
└── render.yaml              Render blueprint (must stay at the root)
```

## Quick start

### Prerequisites

| Tool | Version |
| --- | --- |
| Android Studio | 2026.1 or newer (tested with 2026.1.1); uses its bundled JDK |
| Gradle / AGP | 9.4.1 / 9.2.1 (downloaded by the wrapper) |
| Android SDK | API 36 (compile/target), device API 26+ |
| Node.js | 20 or newer (only for running the proxy locally) |
| A physical Android phone | Camera and microphone; USB debugging enabled |

### Run the app from Android Studio

1. **File ▸ Open** and choose the `android/` folder (not the repository root).
2. Wait for Gradle sync to finish. `local.properties` is created by Android Studio with your SDK path.
3. Connect the phone with USB debugging enabled and accept the authorisation prompt on the phone.
4. Select the **app** run configuration and press **Run ▶**.

The debug build talks to a proxy on your computer at `http://127.0.0.1:8787` through
`adb reverse`. Start the proxy (next section) and run:

```bash
adb reverse tcp:8787 tcp:8787
```

### Run the proxy locally

```bash
cd server
npm start
```

With no provider key set, the proxy answers `503 provider_not_configured`. For UI work without
spending credits, run it in mock mode (`MOCK_AI=1`). For real notes, set `OPENROUTER_API_KEY` in the
environment — never in a file. Full steps: [docs/getting-started.md](docs/getting-started.md).

### Build an APK from the command line

```bash
cd android
./gradlew :app:assembleDebug          # app/build/outputs/apk/debug/app-debug.apk
```

Release builds need `VOXBOX_API_BASE_URL` (HTTPS) and `VOXBOX_CLIENT_TOKEN`; see
[docs/deployment.md](docs/deployment.md).

## Configuration

| Where | Name | Purpose |
| --- | --- | --- |
| Proxy env | `OPENROUTER_API_KEY` | Provider key. Server only, never in Git or the APK. |
| Proxy env | `VOXBOX_CLIENT_TOKEN` | Shared secret the app must send as a bearer token. |
| Proxy env | `VOXBOX_RATE_LIMIT_MAX`, `VOXBOX_RATE_LIMIT_WINDOW_MS`, `VOXBOX_DAILY_REQUEST_BUDGET` | Abuse and spend limits. |
| Gradle / env | `VOXBOX_API_BASE_URL` | HTTPS proxy URL for release builds. |
| Gradle / env | `VOXBOX_CLIENT_TOKEN` | Token compiled into the app (must match the proxy). |

All variables, defaults and model overrides: [docs/configuration.md](docs/configuration.md).

## Testing

```bash
cd android && ./gradlew :app:testDebugUnitTest      # Android JVM unit tests
cd server  && npm test                              # proxy tests (no network, no cost)
```

Device tests, field-test procedure and the test register: [docs/testing.md](docs/testing.md).

## Deployment

The proxy runs as a Docker web service on Render, built from the root `Dockerfile` and
`render.yaml`. Secrets are entered in the Render dashboard. Step-by-step guides:
[docs/deployment.md](docs/deployment.md), [server/DEPLOYMENT.md](server/DEPLOYMENT.md) and the
operations runbook [server/OPERATIONS.md](server/OPERATIONS.md).

## Documentation

| Document | What it covers |
| --- | --- |
| [docs/README.md](docs/README.md) | Index of all documentation |
| [docs/getting-started.md](docs/getting-started.md) | Set up, build and run on a phone |
| [docs/user-guide.md](docs/user-guide.md) | Using the app, screen by screen |
| [docs/architecture.md](docs/architecture.md) | System design, data flow, key algorithms |
| [docs/android-app.md](docs/android-app.md) | Source tour of the Android app, package by package |
| [docs/api.md](docs/api.md) | Proxy HTTP API ([OpenAPI spec](server/openapi.yaml)) |
| [docs/configuration.md](docs/configuration.md) | Every setting, environment variable and default |
| [docs/testing.md](docs/testing.md) | Test strategy and how to run each suite |
| [docs/deployment.md](docs/deployment.md) | Hosting the proxy and building release APKs |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Common problems and fixes |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Workflow, coding conventions, commit style |
| [SECURITY.md](SECURITY.md) | Secrets handling and the threat model |
| [CHANGELOG.md](CHANGELOG.md) | Release history |
| [report/](report/) | Final project report and research paper |

## Tech stack

**Android:** Kotlin 2.2, Jetpack Compose (Material 3), CameraX 1.6, AudioRecord, Room 2.7,
DataStore, Navigation Compose, ML Kit (text recognition, face detection), kotlinx.serialization.
**Proxy:** Node.js 22, standard library only, strict JSON-schema validation, Docker.
**AI provider:** OpenRouter (Gemini Flash / Flash-Lite family by default; configurable).

## Project status and limitations

Working end to end on a physical device against the hosted proxy. Known limitations are recorded
honestly in [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) and Chapter 4 of the report. In short:
lecture audio is processed by a third-party model (disclosed in the consent screen), notes are
generated in English, and the temporary diagnostic log is to be removed before any public release
([docs/TEMPORARY_DEBUG_LOG.md](docs/TEMPORARY_DEBUG_LOG.md)).

## Acknowledgements

Thanks to Mr. Jyothiba Salunkhe (project guide), Ms. Sabitha S (Head of the Department) and the
Department of Computer Applications, St. Francis College. Paper presented at Confluence 2026,
BMS College of Commerce and Management.
