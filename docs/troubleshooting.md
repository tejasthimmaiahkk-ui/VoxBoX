# Troubleshooting

## Building and running

| Symptom | Cause | Fix |
| --- | --- | --- |
| Android Studio shows no **app** run configuration | The repository root was opened instead of `android/` | **File ▸ Open** and choose `android/`. |
| `SDK location not found` | `android/local.properties` is missing | Open the project once in Android Studio, or create the file with `sdk.dir=<path to Android SDK>`. |
| Gradle sync fails downloading plugins | No network or a proxy blocks `dl.google.com` / Maven Central | Check the connection; **File ▸ Settings ▸ HTTP Proxy**; then **Sync Project with Gradle Files**. |
| `Unsupported class file major version` / JDK errors | Gradle is using an old JDK | **Settings ▸ Build Tools ▸ Gradle ▸ Gradle JDK** = *Embedded JDK*. |
| `A release client token is required…` | Building release without `VOXBOX_CLIENT_TOKEN` | Pass `-PVOXBOX_CLIENT_TOKEN=…` (see [deployment.md](deployment.md)) or build debug instead. |
| `A release API URL is required…` | Building release without `VOXBOX_API_BASE_URL` | Pass `-PVOXBOX_API_BASE_URL=https://…`. |

## Phone connection

| Symptom | Fix |
| --- | --- |
| `adb devices` shows `unauthorized` | Unlock the phone and accept **Allow USB debugging?** (tick *Always allow*). If no prompt appears: Developer options ▸ *Revoke USB debugging authorisations*, replug. |
| Phone not listed at all | Use a data-capable cable; set USB mode to *File transfer*; install the OEM USB driver on Windows. |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | An APK signed with a different key is installed: `adb uninstall me.thimmaiah.voxbox` (this deletes the notes on the phone — export first). |

## Notes are not being generated

Open **Settings ▸ Connection & models** first; it shows what the app can reach.

| Symptom | Cause | Fix |
| --- | --- | --- |
| Connection fails on the debug build | Proxy not running, or `adb reverse` missing | Start the proxy, then `adb reverse tcp:8787 tcp:8787` (repeat after every replug). |
| `503 provider_not_configured` | Proxy has no `OPENROUTER_API_KEY` | Set the key in the proxy's environment, or use `MOCK_AI=1`. |
| `401 unauthorized` | App token and proxy token differ | Rebuild the app with the proxy's `VOXBOX_CLIENT_TOKEN`. |
| `429 rate_limited` | Too many requests per minute | Wait for `retryAfterSeconds`; raise `VOXBOX_RATE_LIMIT_MAX` if needed. |
| `503 daily_budget_exhausted` | Daily cap reached | Resets at midnight UTC; raise `VOXBOX_DAILY_REQUEST_BUDGET`. |
| First request after idle takes a minute | Render free tier was asleep | Open `/health` a minute before class. |
| A section was not added | The grounding guard rejected text the evidence did not support | Expected behaviour; the evidence is kept and the next chunk retries. |
| Audio queued but never sent | Network down when the session ended | **Settings ▸ Unrecovered audio** ▸ retry. |

## Board capture

| Symptom | Fix |
| --- | --- |
| Few or no frames captured | Hold the phone steadier or use a stand; lower the change threshold in the tuning panel; use **Capture now** for a specific frame. |
| Frames are blurry | Wait for the camera to refocus; clean the lens; frames below the sharpness gate are skipped automatically. |
| Diagram not cropped | Press **Capture now** after the lecturer finishes drawing. |
| Faces visible in an uploaded frame | Should not happen: if face detection fails, the frame is not sent. Please report it with the debug log. |

## Proxy

| Symptom | Fix |
| --- | --- |
| Render serves old code after a push | **Manual Deploy ▸ Clear build cache & deploy**, then check `/health`. |
| `EADDRINUSE :8787` locally | Another proxy is running; stop it or set `PORT`. |
| A model change had no effect | Check `GET /health` → `models`; environment changes need a redeploy on Render. |

More operational fixes: [server/OPERATIONS.md](../server/OPERATIONS.md).
