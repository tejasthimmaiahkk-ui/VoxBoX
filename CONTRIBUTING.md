# Contributing

## Workflow

1. Create a branch from `main`: `feature/<short-name>` or `fix/<short-name>`.
2. Make the change with tests (see below).
3. Run the checks:
   ```bash
   cd android && ./gradlew :app:testDebugUnitTest :app:assembleDebug
   cd server  && npm test
   ```
4. Try it on a phone for anything that touches capture, the camera or the UI.
5. Commit, push and open a pull request against `main`. Describe what changed, why, and how it was
   verified (unit tests, device, field trial).

`main` is deployed: a push to `main` rebuilds the proxy on Render. Check `/health` after merging.

## Commit messages

Conventional-commit prefixes, imperative mood, explain the reason in the body:

```
fix: stop losing speech at chunk boundaries

Chunks were cut on a fixed 20 s timer, so a word spanning the cut was transcribed as two
fragments. Chunks now overlap by 2 s and the repeat is trimmed word by word.
```

Prefixes in use: `feat`, `fix`, `docs`, `test`, `build`, `chore`, `refactor`.

## Code style

**Kotlin / Android**
- Official Kotlin style (Android Studio default formatter), 4-space indent, trailing commas.
- Package by feature (`audio/`, `board/`, `session/` …), not by layer.
- Keep decision logic in plain Kotlin classes with no Android types, so it can be unit-tested.
- Compose: stateless composables take state and callbacks; view models own state.
- Comments explain *why* a rule exists (often the field trial that caused it), not what the code does.
- Never update evidence rows (`transcript_segments`, `visual_evidence`); only the generated note block
  changes.

**Node / proxy**
- Standard library only — no runtime dependencies. ES modules, `node:test` for tests.
- Every new route: strict input validation (reject unknown keys), a JSON schema for model output,
  and an entry in `server/openapi.yaml`.
- Tests inject a fake `fetchImpl`; nothing in a test may call the real provider.

**Docs**
- Markdown in `docs/`; keep [docs/README.md](docs/README.md) as the index.
- Update [CHANGELOG.md](CHANGELOG.md) under *Unreleased* for user-visible changes.

## Tests

- A bug found on a device gets a failing test first, using the real values from the log where possible.
- Add Android unit tests under `android/app/src/test/java/me/thimmaiah/voxbox/<package>/`.
- Add proxy tests to `server/test/server.test.mjs` (routes) or `server/test/intelligence.test.mjs`
  (note post-processing).

## Secrets

Never commit API keys, client tokens, keystores or `.env` files. See [SECURITY.md](SECURITY.md).
