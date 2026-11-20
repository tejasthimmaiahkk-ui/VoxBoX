# VoxBox Android app

Android Studio project for the VoxBox app (Kotlin, Jetpack Compose, single `app` module).

```bash
./gradlew :app:assembleDebug          # debug APK -> app/build/outputs/apk/debug/
./gradlew :app:installDebug           # install on the connected phone
./gradlew :app:testDebugUnitTest      # JVM unit tests
./gradlew :app:connectedDebugAndroidTest   # device tests
```

Open **this folder** (`android/`) in Android Studio, not the repository root. The debug build
talks to a proxy on your computer through `adb reverse tcp:8787 tcp:8787`.

- Setup: [../docs/getting-started.md](../docs/getting-started.md)
- Source tour: [../docs/android-app.md](../docs/android-app.md)
- Release builds: [../docs/deployment.md](../docs/deployment.md#build-a-release-apk)
