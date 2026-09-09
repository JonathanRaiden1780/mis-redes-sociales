---
name: react-native-expo-builds
description: "Build RN + Expo apps locally, handle pnpm/EAS conflicts."
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [react-native, expo, android, apk, build, eas, pnpm, mobile]
platforms: [linux, macos, windows]
triggers:
  - build react native apk
  - generate expo apk
  - expo prebuild android
  - eas build failing
  - react native android build
  - expo run android
  - pnpm expo build error
  - android sdk setup react native
  - expo config --json failed
  - create apk from expo
---

# React Native + Expo Builds

Build React Native + Expo applications locally and via EAS cloud. This skill covers the full build pipeline: prebuild, Android SDK setup, local Gradle builds, and EAS cloud builds — with specific workarounds for the pnpm + EAS CLI conflict.

## When to Use

- User wants to generate an APK from a React Native + Expo project
- User reports `eas build` failing with `expo config --json exited with non-zero code: 1`
- User needs to set up Android SDK for local builds
- User has pnpm-installed Expo project and build commands fail silently
- User wants to test the app on a physical device or emulator

## Critical: pnpm + EAS CLI Conflict

The most common build failure in pnpm-managed Expo projects is EAS CLI's inability to execute `expo config --json`. EAS CLI uses `spawnAsync` to run the Expo CLI binary, but pnpm's nested `node_modules` structure means `@expo/cli` is not at the expected path.

### Symptom

```
eas build --platform android --profile preview
Error: /path/to/project/node_modules/.pnpm/expo@.../node_modules/expo/bin/cli config --json exited with non-zero code: 1
```

The command works when run directly (`npx expo config --json`) but fails when EAS spawns it.

### Root Cause

pnpm stores packages in `node_modules/.pnpm/<pkg>-<hash>/node_modules/`. The `@expo/cli` package is at:
```
node_modules/.pnpm/expo@<version>/node_modules/@expo/cli
```

But EAS CLI spawns the binary without setting `NODE_PATH`, so Node cannot resolve `@expo/cli` from the project root.

### Fix 1: Local Build with NODE_PATH (Recommended)

Build locally using Gradle directly, bypassing EAS CLI:

```bash
# 1. Run prebuild to generate android/ directory
npx expo prebuild --platform android

# 2. Create local.properties with SDK path
echo "sdk.dir=$ANDROID_HOME" > android/local.properties

# 3. Build with NODE_PATH pointing to pnpm's @expo/cli
NODE_PATH=node_modules/.pnpm/expo@<version>/node_modules ./gradlew assembleDebug --no-daemon
```

To find the exact expo version path:
```bash
ls node_modules/.pnpm/ | grep "^expo@"
```

### Fix 2: Create Symlink for @expo/cli

```bash
mkdir -p node_modules/@expo
ln -sf ../.pnpm/expo@<version>/node_modules/@expo/cli node_modules/@expo/cli
```

This makes `@expo/cli` resolvable from the project root for any tool that spawns Node.

### Fix 3: Use npm Instead of pnpm (Last Resort)

If EAS cloud build is required and local build isn't viable:
```bash
npm install
eas build --platform android --profile preview
```

## Local Android Build Pipeline

### Prerequisites

1. **Android SDK** — typically at `~/Android/Sdk` or `$ANDROID_HOME`
2. **Java 17** — required by React Native 0.80+
3. **Platforms** — `android-34` minimum, `android-35+` recommended
4. **Build Tools** — `34.0.0` or newer

### Environment Setup

```bash
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin
```

### Build Steps

```bash
# 1. Generate native Android project
npx expo prebuild --platform android

# 2. Configure SDK path
echo "sdk.dir=$ANDROID_HOME" > android/local.properties

# 3. Build debug APK
cd android
NODE_PATH=$(ls -d ../node_modules/.pnpm/expo@*/node_modules | head -1) ./gradlew assembleDebug --no-daemon
```

### Output APK

```
android/app/build/outputs/apk/debug/app-debug.apk
```

Typical size: 150-250 MB for React Native with native modules.

### Install on Device

```bash
# Via ADB (USB debugging enabled)
adb install android/app/build/outputs/apk/debug/app-debug.apk

# Or copy to device and install manually
cp app-debug.apk ~/Downloads/
```

## EAS Cloud Build

### Configuration (eas.json)

```json
{
  "build": {
    "preview": {
      "distribution": "internal",
      "android": {
        "buildType": "apk"
      }
    },
    "production": {
      "autoIncrement": true
    }
  }
}
```

### Build Command

```bash
eas build --platform android --profile preview
```

### Requirements

- EAS CLI logged in: `eas login`
- Valid `EXPO_PUBLIC_*` environment variables configured
- No pnpm conflicts (see Fix 1-3 above)

## Android SDK Setup (Linux)

### Install Android Studio

Download from https://developer.android.studio and extract to `~/android-studio`.

### SDK Components

After installation, use SDK Manager to install:
- Android SDK Platform (API 34+)
- Build-Tools (34.0.0+)
- Platform-Tools
- Emulator (if testing without device)

### Verify Installation

```bash
ls $ANDROID_HOME/platforms/     # Should show android-34, etc.
ls $ANDROID_HOME/build-tools/   # Should show 34.0.0, etc.
java -version                   # Should be 17+
```

## Troubleshooting

### "No Android connected device found"

The `expo run:android` command requires either:
- A physical device with USB debugging enabled
- A running emulator

To build without a device, use `./gradlew assembleDebug` directly.

### "expo config --json exited with non-zero code: 1"

See pnpm + EAS CLI conflict section above. Use local Gradle build with `NODE_PATH`.

### Build fails with Gradle errors

```bash
# Clean and rebuild
./gradlew clean
./gradlew assembleDebug --no-daemon
```

### APK too large

React Native debug APKs are inherently large (150+ MB). For production, use App Bundles (.aab) which are smaller and optimized per device.

## Session Example (FinanzeasyReact, 2026-09)

User requested APK generation. EAS cloud build failed silently due to pnpm + EAS CLI conflict. Solution:

1. Ran `npx expo prebuild --platform android` to generate native project
2. Created `android/local.properties` with `sdk.dir=/home/jonathanh/Android/Sdk`
3. Built with `NODE_PATH=node_modules/.pnpm/expo@54.0.37_.../node_modules ./gradlew assembleDebug --no-daemon`
4. APK generated at `android/app/build/outputs/apk/debug/app-debug.apk` (194 MB)
5. Copied to `~/Downloads/FinanzeasyReact-debug.apk` for easy access

Total build time: ~7 minutes for first build (subsequent builds are faster with Gradle cache).
