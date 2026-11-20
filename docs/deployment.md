# Deployment

Two things are deployed: the **proxy** (a Docker web service) and the **app** (a release APK
installed on phones). The detailed, step-by-step guides live next to the server code:

- [server/DEPLOYMENT.md](../server/DEPLOYMENT.md): first deployment on Render, Cloud Run or Fly.io.
- [server/OPERATIONS.md](../server/OPERATIONS.md): day-to-day runbook (wake before a demo, rotate
  tokens and keys, change limits or models, read logs, roll back, error codes).

This page is the overview.

## Proxy on Render

The repository root holds everything Render needs:

| File | Purpose |
| --- | --- |
| `Dockerfile` | `node:22-alpine`, copies `server/server.mjs`, `server/intelligence.mjs` and `package.json`, runs as the non-root `node` user. |
| `.dockerignore` | Keeps the Android project, docs, report and evidence out of the build context. |
| `render.yaml` | Blueprint: web service `voxbox-proxy`, Docker runtime, `/health` check, limits, secret placeholders. |

Both files must stay at the root: an existing Render service resolves paths from the repository
root and keeps the build settings it was created with.

**Deploy:** pushing to `main` on GitHub triggers an automatic build and deploy. If Render keeps
serving old code after a push, use **Manual Deploy ▸ Clear build cache & deploy**.

**Secrets:** set `OPENROUTER_API_KEY` and `VOXBOX_CLIENT_TOKEN` in **Render ▸ voxbox-proxy ▸
Environment**. They are declared with `sync: false`, so they never appear in the repository.

**Verify after every deploy:**

```bash
curl https://<your-service>.onrender.com/health          # 200, "mode": "live"
curl -X POST https://<your-service>.onrender.com/v1/notes/verify      # 401: not an open relay
```

Render's free tier sleeps after inactivity; the first request after a sleep takes ~30–60 s. Open
`/health` a minute before a demo.

## Build a release APK

The release build points at the hosted proxy and refuses to build without a valid URL and token.

```bash
cd android
./gradlew :app:assembleRelease \
  -PVOXBOX_API_BASE_URL=https://<your-service>.onrender.com \
  -PVOXBOX_CLIENT_TOKEN=<same token as on Render>
# output: app/build/outputs/apk/release/app-release.apk
```

Install it on a connected phone:

```bash
adb install -r app/build/outputs/apk/release/app-release.apk
```

The release APK is signed with the local **debug keystore** so it can be installed for coursework
demos. It must never be published to a store; a real release needs its own keystore with the
password kept outside version control.

## Rotating credentials

| Credential | When | How |
| --- | --- | --- |
| Client token | Suspected leak, or periodically | New token in Render ▸ Environment, rebuild and reinstall the APK. Old APKs stop working. |
| Provider key | Leak, or it expires | Replace `OPENROUTER_API_KEY` in Render only. No app rebuild needed. |

Full procedures, including emergency steps: [server/OPERATIONS.md §3–5](../server/OPERATIONS.md).

## Local development instead

Switching the app back to a proxy on your own computer means installing the **debug** build and
running `adb reverse tcp:8787 tcp:8787`; see [getting-started.md](getting-started.md).
