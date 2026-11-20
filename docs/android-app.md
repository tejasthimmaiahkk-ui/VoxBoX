# Android app: source tour

The app is a single-module Android project (`android/app`) written in Kotlin with Jetpack Compose.
Source lives in `app/src/main/java/me/thimmaiah/voxbox/`, organised **by feature** rather than by
layer. This page lists every package and its main files, so a new developer knows where to look.

## Entry points

| File | Role |
| --- | --- |
| `MainActivity.kt` | The only activity. Sets up edge-to-edge Compose and hosts `VoxBoxApp`. Handles rotation itself (no activity recreation). |
| `ui/VoxBoxApp.kt` | App shell: theme, bottom bar, `NavHost`, and wiring of view models. |
| `nav/VoxBoxNav.kt` | Every route. Four are tabs (Home, Capture, Library, Settings); the rest are full screen. |

## Packages

### `audio/` — microphone to transcript
| File | Purpose |
| --- | --- |
| `PcmAudioChunkRecorder.kt` | `AudioRecord` at 16 kHz mono PCM16; `PcmChunkAccumulator` classifies 20 ms frames against an adaptive noise floor and cuts chunks at natural pauses with a 2 s overlap. |
| `HighPassFilter.kt` | 120 Hz second-order Butterworth filter that removes fan and traffic rumble; estimates per-chunk SNR for the noisy-room hint. |
| `HttpAudioTranscriptionClient.kt` | Calls `/v1/audio/transcribe`. |
| `AudioTranscription.kt` | Transcription result types and parser. |
| `TranscriptOverlap.kt` | Removes words repeated at a chunk seam (word-level, ≥ 3-word agreement). |
| `DominantSpeakerTracker.kt` | Picks one speaker label per chunk only when a voice clearly dominates. |

### `board/` — camera to board evidence
| File | Purpose |
| --- | --- |
| `FrameChangeDetector.kt` | Decides whether a frame is new board content: 64 × 64 luminance grid, exposure compensation, shake tolerance, settle test, blur gate, perceptual fingerprint. |
| `SpeechPaceTracker.kt` | Adapts the sampling interval and threshold to speaking pace. |
| `PrivacyMasker.kt` | ML Kit face detection on the phone; paints faces black. Fails closed: no mask, no upload. |
| `UploadImage.kt` | Rotates frames upright and downsizes them to 1 600 px before upload. |
| `HttpBoardExtractionClient.kt`, `MlKitBoardExtractionClient.kt`, `BoardExtractionCoordinator.kt` | Remote extraction via the proxy, on-device OCR fallback, and the coordinator that chooses. |
| `BoardExtraction.kt`, `DiagramCropper.kt` | Merges diagram regions that belong to one drawing and crops them from the full-resolution frame. |
| `HttpDiagramVerificationClient.kt` | Calls `/v1/diagrams/verify` and turns an accepted reference figure into a note asset with its credit. |

### `camera/`
`VbCameraController.kt` — CameraX controller wrapper: zoom that survives the camera reopening, tap
to focus, centre refocus before capture.

### `session/` — a live capture session
| File | Purpose |
| --- | --- |
| `CaptureSessionViewModel.kt` | The orchestrator: starts/stops capture, queues audio and frames, retries with back-off, commits note deltas, runs consolidation and verification on Stop. |
| `CaptureSetupScreen.kt`, `LiveSessionScreen.kt` | The setup form and the live capture screen (always dark; camera preview, living note, tuning panel). |
| `IncrementalNoteContextBuilder.kt` | Builds the bounded context sent with each note request. |
| `HttpNoteRefinementClient.kt`, `NoteRefinementClient.kt` | `/v1/notes/refine` client and request/response models. |
| `HttpNoteConsolidationClient.kt`, `HttpNoteVerificationClient.kt`, `NoteVerificationClient.kt` | End-of-session consolidation and verification. |
| `GeneratedMarkdownRevision.kt` | Decides whether a patch applies, is a replay, or conflicts. |
| `CaptureSessionRepository.kt`, `CaptureSessionModels.kt` | Persistence facade and enums (mode, policy, status, evidence state). |
| `SyllabusImporter.kt` | Reads a syllabus from text, PDF (PdfRenderer + ML Kit OCR) or an image. |

### `notes/` — storage (Room) and library
| File | Purpose |
| --- | --- |
| `NoteDatabase.kt`, `NoteEntities.kt`, `NoteDatabaseMigrations.kt` | Room database `voxbox-notes.db` (version 2, ten tables) and its migrations. |
| `NoteDao.kt`, `CaptureSessionDao.kt`, `LibraryStructureDao.kt` | Queries; `applyGeneratedMarkdownUpdate` is the transactional, revision-guarded append. |
| `NoteRepository.kt`, `LibraryStructureRepository.kt` | Repositories used by view models. |
| `NoteLibraryViewModel.kt` | Library state: folders, search, tags, revise-by-tag. |
| `NoteTags.kt`, `NoteSearch.kt` | Tag extraction (`#IMP` and custom tags) and search. |
| `MarkdownFormatting.kt`, `NoteBlockEdit.kt`, `NoteBlockDisplay.kt`, `NoteBlockMapper.kt`, `BoardNoteMapper.kt` | Editor actions and block mapping. |
| `MarkdownExporter.kt` | Obsidian-ready ZIP export with assets. |

### `reader/` — showing a note
| File | Purpose |
| --- | --- |
| `NoteReaderScreen.kt` | The reader: rendered blocks, inline diagrams, clean-view switch, editor sheet. |
| `Markdown.kt`, `MarkdownRender.kt` | A small Markdown model covering exactly what the pipeline emits, and its Compose renderer (callouts, IMP badges, tags, tables). |
| `MathText.kt` | Renders the LaTeX subset in notes as readable Unicode maths. |
| `Diagrams.kt`, `DiagramView.kt`, `DiagramBlock.kt` | Built-in flowchart/curve diagrams drawn from text, and photographed diagram links. |
| `ReviewFlagParser.kt`, `ReviewFlagCard.kt` | Review flags shown as a decision; the captured text is never rewritten. |
| `CleanView.kt` | Strips review callouts for revision. |

### `network/`
`VoxBoxApiConfig.kt` (base URL and bearer token from `BuildConfig`), `VoxBoxServiceFailure.kt`
(maps proxy errors to retryable / quota / auth / rejected), `NetworkMonitor.kt` (back-off and
waiting for connectivity), `VoxBoxHealth.kt` (reads `/health` for the Connection screen).

### Screens and UI kit
| Package | Contents |
| --- | --- |
| `home/` | Home screen: mode switch, record button, recent notes. |
| `library/` | Folders, notes, search, revise-by-tag chips. |
| `onboarding/` | Three-pane onboarding with permission rationale and consent. |
| `settings/` | Settings hub and sub-pages (connection, appearance, export, privacy, about, audio recovery, debug log). |
| `ui/`, `ui/theme/` | Design system: colours, type, motion, components, icons, bottom bar, share helper. |
| `data/` | `SettingsRepository` (DataStore). |
| `debug/` | `VbDebugLog` — **temporary** diagnostic ring buffer; remove before release ([TEMPORARY_DEBUG_LOG.md](TEMPORARY_DEBUG_LOG.md)). |

## Resources

- `res/drawable`, `res/mipmap-*`: icons (adaptive launcher icon with monochrome layer).
- `res/xml/file_paths.xml`: `FileProvider` paths for export and sharing.

## Conventions

- Logic that can be pure Kotlin is kept free of Android types so it is unit-testable on the JVM.
- Comments explain *why*, often citing the field trial that motivated a rule.
- Evidence tables are insert-only; only the generated note block is ever updated.
- Every network failure is classified before it is shown, so the UI can say what to do.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for style and workflow.
