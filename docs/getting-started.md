# Getting started

This guide takes a fresh machine to VoxBox running on a phone, with notes generated through a proxy
on your own computer.

## 1. Install the tools

| Tool | Notes |
| --- | --- |
| Android Studio 2026.1 or newer | Bundles the JDK used by Gradle. Install the **Android SDK Platform 36** and **Platform-Tools** from the SDK Manager. |
| Node.js 20+ | Only needed to run the proxy locally. Check with `node --version`. |
| Git | To clone the repository. |
| An Android phone (Android 8.0 / API 26 or newer) | An emulator works for the UI, but camera and microphone capture need a real device. |

Gradle 9.4.1 and the Android Gradle Plugin 9.2.1 are downloaded automatically by the wrapper on the
first sync; you do not install them separately.

## 2. Get the code

```bash
git clone https://github.com/tejasthimmaiahkk-ui/VoxBoX.git
cd VoxBoX
```

## 3. Open the Android project

1. Start Android Studio and choose **File ▸ Open**.
2. Select the **`android/`** folder. Opening the repository root instead gives a project with no
   run configuration, because the Gradle build lives in `android/`.
3. Trust the project when asked, then wait for **Gradle sync** to finish (the first sync downloads
   dependencies and can take several minutes).
4. Android Studio writes `android/local.properties` with your SDK path. This file is machine-specific
   and is ignored by Git.

## 4. Prepare the phone

1. On the phone: **Settings ▸ About phone**, tap **Build number** seven times to enable developer
   options.
2. **Settings ▸ Developer options ▸ USB debugging** on.
3. Connect the USB cable. When the phone shows **Allow USB debugging?**, tick *Always allow from this
   computer* and tap **Allow**.
4. Check the connection:

   ```bash
   adb devices
   ```

   The phone must be listed as `device`. `unauthorized` means the prompt on the phone has not been
   accepted yet.

## 5. Start the proxy on your computer

The debug build sends every request to `http://127.0.0.1:8787` on the phone, which `adb reverse`
forwards to your computer.

```bash
cd server
npm start                       # listens on 127.0.0.1:8787
```

Choose a mode before starting it:

| Mode | Set | Result |
| --- | --- | --- |
| Mock (free, deterministic) | `MOCK_AI=1` | Fixed transcripts and notes; good for UI work and demos without a network. |
| Live | `OPENROUTER_API_KEY=<key>` (and optionally `VOXBOX_CLIENT_TOKEN`) | Real transcription, board reading and notes. Billed by OpenRouter. |

PowerShell example (the key stays in this terminal session only):

```powershell
$env:OPENROUTER_API_KEY = "<your key>"
npm start
```

Then forward the port to the phone:

```bash
adb reverse tcp:8787 tcp:8787
```

`adb reverse` is reset whenever the phone is unplugged; run it again after reconnecting.

## 6. Run the app

In Android Studio select the **app** configuration and your phone in the device menu, then press
**Run ▶** (Shift+F10). The first launch shows onboarding and asks for microphone and camera
permission.

To check the connection, open **Settings ▸ Connection & models**: it reads the proxy's `/health`
endpoint and shows the mode and models that are actually running.

## 7. Command-line equivalents

```bash
cd android
./gradlew :app:assembleDebug                 # build app/build/outputs/apk/debug/app-debug.apk
./gradlew :app:installDebug                  # build and install on the connected phone
./gradlew :app:testDebugUnitTest             # JVM unit tests
adb shell am start -n me.thimmaiah.voxbox/.MainActivity
```

On Windows use `gradlew.bat`, or `./gradlew` from Git Bash.

## 8. Using the hosted proxy instead

To run against the deployed proxy on Render rather than your computer, build the **release**
variant with the proxy URL and client token; see [deployment.md](deployment.md#build-a-release-apk).

## Next steps

- [User guide](user-guide.md): what each screen does.
- [Architecture](architecture.md): how the pieces fit together.
- [Troubleshooting](troubleshooting.md): if something above did not work.
