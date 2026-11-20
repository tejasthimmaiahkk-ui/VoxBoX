# Changelog

All notable changes to VoxBox. Format based on [Keep a Changelog](https://keepachangelog.com/);
the app's `versionName` is 1.0 throughout and the proxy follows its `package.json` version.

## [Unreleased]

### Changed
- Repository reorganised: the Android project moved from `VoxBox/` to `android/`; the report,
  paper and presentations moved to `report/`; development notes moved to `docs/project-history/`.
- New documentation set: README, getting started, user guide, architecture, Android source tour,
  API, configuration, testing, deployment, troubleshooting, CONTRIBUTING, SECURITY.
- `/v1/notes/consolidate` added to the OpenAPI specification.

## 2026-11-15 — Classroom intelligence

### Added
- Exam-importance detection: highlighted **IMP** sections (with marks when stated).
- Live fact check with a second model; confident errors auto-corrected and labelled, others flagged.
- Diagram verification against openly licensed reference figures.
- Syllabus upload (PDF, image, text).
- Noisy-room handling: high-pass filter and SNR hint.
- Note editor with formatting and tags; revise-by-tag across a folder; clean-view toggle.
- On-device face blackout before any frame is uploaded.
- Note formatting rules and an Auto headings setting.

### Changed
- Frame-change detection: 64 × 64 grid, shake tolerance, blur gate, moving-content cap.
- Default board interval 2 s (was 8 s); camera closes immediately on Stop.
- New app icon.

## 2026-10-28 — Reliability

### Added
- Offline-safe evidence queue with back-off and wait-for-network.
- Pause-aware chunking with an adaptive noise floor.
- End-of-session topic consolidation.
- Built-in diagrams drawn from text; fallback note model when rate-limited.

### Fixed
- Zoom reset after the camera reopened; rotation; empty editor for live blocks; regex escapes for
  Android's ICU engine.

## 2026-08-10 — Redesign and first field trials

### Added
- Complete UI redesign: design tokens, settings hub, capture setup, live session, library, reader,
  onboarding.
- Review flags with evidence quotes; nested folders; rename and delete; Markdown rendering; export.
- Temporary diagnostic log for field debugging.

### Fixed
- Speech lost at chunk boundaries (2 s overlap and word-level trimming).
- Invented notes (grounding guard).
- Settle gate that never opened on a hand-held phone (relative settle ratio); compounding adaptive
  sampling.

## 2026-08-04 — Hosted proxy

### Added
- Continuous multimodal capture MVP with the proxy and Room schema v2.
- Proxy authentication, rate limit and daily budget; move from OpenAI to OpenRouter.
- End-of-session note verification; Render deployment and operations runbook.

## 2026-07-19 — Project start

### Added
- Android starter verified on a physical device; native speech capture; Room note blocks.
