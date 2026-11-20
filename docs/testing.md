# Testing

The algorithms carry the risk, so they carry most of the tests. The UI is checked on a real device
rather than mocked, and every field failure that the unit tests missed was turned into a new test.

| Suite | Location | Count | Runs |
| --- | --- | --- | --- |
| Android unit (JUnit 4, JVM) | `android/app/src/test/` | 169 tests in 41 classes | `./gradlew :app:testDebugUnitTest` |
| Proxy (node:test) | `server/test/` | 66 tests | `npm test` in `server/` |
| Device / instrumentation | `android/app/src/androidTest/` | 4 tests | `./gradlew :app:connectedDebugAndroidTest` |

Counts as of 20 Nov 2026. All proxy tests use fake transports: they make no network calls and cost
nothing.

## Running the tests

```bash
# Android unit tests (from android/)
./gradlew :app:testDebugUnitTest
# HTML report: android/app/build/reports/tests/testDebugUnitTest/index.html

# One class or method
./gradlew :app:testDebugUnitTest --tests "me.thimmaiah.voxbox.board.FrameChangeDetectorTest"

# Proxy tests (from server/)
npm test

# Device tests (phone connected and authorised)
./gradlew :app:connectedDebugAndroidTest
```

In Android Studio, right-click `app/src/test/java` ▸ **Run 'Tests in voxbox'**, or use the gutter
icons next to a test class.

## What is covered

**Android unit tests** — the parts that decide what is kept and what is sent:

| Area | Test classes |
| --- | --- |
| Audio capture | `AdaptiveChunkingTest` (pause-aware cuts, noise floor, silent-chunk gating), `AudioPipelineTest`, `HighPassFilterTest`, `TranscriptOverlapTest` (a seam at every word boundary), `AudioTranscriptionParserTest`, `RetainedAudioRecoveryTest` |
| Board capture | `FrameChangeDetectorTest` (exposure shift, shake tolerance, settle test with scores replayed from the real 218-line field log, blur gate, moving-content cap, duplicates), `SpeechPaceTrackerTest` (suggestions never compound), `BoardExtractionCoordinatorTest`, `DiagramCropperTest`, `DiagramCheckTest`, `OcrImagePreparationTest`, `HttpBoardExtractionClientTest` |
| Note pipeline | `GeneratedMarkdownRevisionTest` (optimistic revision check, conflicts, replays), `IncrementalNoteContextBuilderTest` (bounded context), `NoteRefinementRequestJsonTest`, `NoteRefinementParserTest`, `NoteVerificationTest`, `CaptureNoteFormattingTest`, `CaptureSessionModelsTest`, `SyllabusImporterTest`, `SyllabusSourceTest` |
| Reader and editor | `MarkdownTest`, `MathTextTest`, `CleanViewTest`, `DiagramLinkTest`, `DiagramParseTest`, `ReviewFlagParserTest`, `RemoveFlagTest`, `MarkdownFormattingTest`, `NoteBlockDisplayTest`, `NoteBlockEditTest` |
| Library and export | `NoteTagsTest`, `NoteSearchTest`, `MarkdownExporterTest`, `BoardNoteMapperTest` |
| Networking | `VoxBoxApiConfigTest`, `VoxBoxServiceFailureTest` (error mapping, retry back-off) |

Room DAOs, migrations and Compose screens are not unit-tested; they are exercised on the device.

**Proxy tests** — `server.test.mjs` and `intelligence.test.mjs`:

- Authentication, rate limit, daily budget, body-size and MIME limits, unknown-field rejection.
- Schema validation of every model response; `502` on malformed output.
- Grounding guard, including the board-only floor and maths-token handling.
- IMP markers, exam-cue detection, clarification and correction rules, fact-check application
  (auto-correct at ≥ 90% confidence, warning otherwise), formatting normalisation, duplicate removal.
- Diagram verification: licence filtering, foreign-edition rejection, match acceptance rules.
- Consolidation safety checks (length floor, diagram links preserved).

**Device tests** — `RedesignNavigationDeviceTest`: every destination composes, every settings
sub-page opens and returns, and capture setup offers its four decisions; plus the template
`ExampleInstrumentedTest` (app context). The connection to a deployed proxy is checked by hand from
**Settings ▸ Connection & models**.

## Field testing

Unit tests cannot reproduce a real classroom: hand tremor, fans, a lecturer walking in front of the
board, a dropped network. Each feature was therefore also run on a phone against a real or recorded
lecture. The procedure, the test-case register and the results are in [TEST_PLAN.md](TEST_PLAN.md)
and Chapter 3 of the report. What has been built and tested but not yet seen working in the field is
listed honestly in [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Writing a new test

- Pure logic belongs in a JVM unit test next to similar ones; keep Android framework types out of
  the class under test so it does not need an emulator.
- A bug found in the field gets a test that reproduces it *before* the fix (use the real numbers
  from the log where possible).
- Proxy tests inject a fake `fetchImpl`; never call the real provider from a test.
