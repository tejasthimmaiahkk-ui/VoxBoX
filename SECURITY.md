# Security

## Secrets

| Secret | Lives in | Never in |
| --- | --- | --- |
| `OPENROUTER_API_KEY` (provider key) | Proxy environment only (Render secret store, or a local terminal session) | Git, Gradle files, Android resources, the APK, screenshots, chat logs |
| `VOXBOX_CLIENT_TOKEN` | Render secret store; passed to Gradle at build time (`-P` or environment) | Git, committed `gradle.properties` |
| Release keystore | Not used yet — release builds are signed with the debug keystore for demos only | — |

`.gitignore` excludes `.env*`, `secrets.properties`, `*.jks`, `*.keystore` and `local.properties`.
If a secret is ever committed, treat it as leaked: rotate it first, then clean the history.

## Threat model

Three trust boundaries: the **phone**, the **proxy**, and the **provider**.

| At | Threat | Control |
| --- | --- | --- |
| Phone | APK decompiled, client token extracted | The token works only against the proxy; the rate limit and daily budget bound the damage; rotation is one environment variable plus a rebuild. |
| Phone | Another app reads audio or images | All files are in app-private storage; nothing is written to shared media. |
| Phone | A classmate's face is uploaded | Faces are detected and blacked out on the phone before upload; if detection fails, the frame is not sent. |
| Phone | Diagnostic log leaks lecture content | Only short prefixes are logged, locally; the log is temporary and is to be removed before release. |
| Proxy | Unauthenticated caller drains the budget | Bearer token checked in constant time before any provider call; per-minute rate limit; daily cap. |
| Proxy | Model returns prose or malformed data | Strict JSON-schema validation; failure is a `502`, never forwarded. |
| Proxy | Model invents content | Grounding guard discards deltas the evidence does not support; fact check flags or corrects errors. |
| Provider | Lecture audio retained by a third party | Not mitigated technically. Disclosed in onboarding and the consent step; no student identity is sent. |

TLS is terminated by the hosting platform. The debug build uses cleartext HTTP only over the USB
loopback (`adb reverse`); release builds require an HTTPS base URL.

## Reporting a problem

This is a student project. Report security issues privately to the maintainer through the GitHub
repository's security advisories rather than in a public issue.
