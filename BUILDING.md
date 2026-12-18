# Building RootManager

This is a minimal Android application project written in Java.

## Requirements

- JDK 17 (recommended for AGP 8.x)
- Android SDK (compile SDK 34)
- Gradle 8.7+ or Android Studio

## Build from the command line

```bash
# Generate the Gradle wrapper if it is not present
gradle wrapper --gradle-version 8.7

# Build the debug APK
./gradlew assembleDebug
```

The APK is written to:

```
app/build/outputs/apk/debug/app-debug.apk
```

## Install

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

## Using Android Studio

1. Open the repository folder in Android Studio.
2. Let Gradle sync.
3. Select the `app` run configuration and press Run, or use
   **Build > Build Bundle(s) / APK(s) > Build APK(s)**.

## What the app does

- Checks for a `su` binary in common locations.
- Tests whether root access is actually granted.
- Displays basic device information.
- Lets you request root with `su -c id`.
- Runs arbitrary shell commands through `su` and shows the output.
