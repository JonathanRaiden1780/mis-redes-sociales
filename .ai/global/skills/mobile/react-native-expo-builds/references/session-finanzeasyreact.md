# Session Example: FinanzeasyReact APK Generation (2026-09)

## Context

User has a React Native 0.81 + Expo 54 project managed with pnpm. Wanted to generate an APK locally. Android Studio is installed at `/home/jonathanh/Descargas/android-studio-quail3-linux (2)/android-studio` with SDK at `~/Android/Sdk`.

## Problem

EAS cloud build failed silently with:
```
Error: /home/jonathanh/proyectos/FinanzeasyReact/node_modules/.pnpm/expo@54.0.37_...@expo/bin/cli config --json exited with non-zero code: 1
```

The command `npx expo config --json` worked directly but failed when EAS CLI spawned it via `spawnAsync`.

## Diagnosis

1. **pnpm's nested structure**: `@expo/cli` lives at `node_modules/.pnpm/expo@<version>/node_modules/@expo/cli`, not at `node_modules/@expo/cli`
2. **EAS CLI spawns without NODE_PATH**: When EAS invokes `expo config --json`, Node cannot resolve `@expo/cli` from the project root
3. **No stderr/output**: The failure produces no visible error, making it hard to diagnose

## Solution: Local Gradle Build

Since EAS cloud build was blocked by the pnpm conflict, used local Gradle build:

### Step 1: Prebuild
```bash
cd /home/jonathanh/proyectos/FinanzeasyReact
npx expo prebuild --platform android
```

This generates the `android/` directory with native project files.

### Step 2: Configure SDK Path
```bash
echo "sdk.dir=/home/jonathanh/Android/Sdk" > android/local.properties
```

### Step 3: Build with NODE_PATH
```bash
cd android
NODE_PATH=node_modules/.pnpm/expo@54.0.37_@babel+core@8.0.1_react-native@0.81.5_@babel+core@8.0.1_@types+react@19.1._ab98fd894849ce6dab3b9cd6aee1dd74/node_modules ./gradlew assembleDebug --no-daemon
```

### Step 4: Locate APK
```
android/app/build/outputs/apk/debug/app-debug.apk
```

Size: 194 MB (React Native with native modules).

### Step 5: Copy for Easy Access
```bash
cp app-debug.apk ~/Downloads/FinanzeasyReact-debug.apk
```

## Build Time

First build: ~7 minutes (Gradle downloads dependencies, compiles native code, bundles JS).
Subsequent builds: much faster with Gradle cache.

## Verification

```bash
pnpm run lint   # 0 errors, 170 warnings (pre-existing)
pnpm run test   # 12 suites, 103 tests passed
```

## Key Takeaway

When EAS CLI fails with `expo config --json exited with non-zero code: 1` on pnpm projects, bypass EAS entirely and build locally with Gradle + NODE_PATH. This is faster and more reliable than debugging EAS CLI's spawn issues.
