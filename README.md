# Tools-WebToApk v2 😈

**Real Android WebView APK Builder**

Tools-WebToApk v2 membuat project Android native berbasis WebView dari sebuah URL dan dapat menjalankan Gradle untuk menghasilkan APK debug sungguhan.

Tidak ada pembuatan file APK palsu. Jika build berhasil, `app-debug.apk` berasal dari Android Gradle Plugin/Gradle.

## Fitur v2

- URL website.
- Nama aplikasi.
- Custom Android package name.
- Folder output custom.
- Interactive CLI.
- Mode command-line.
- JavaScript.
- DOM Storage.
- WebView navigation.
- Tombol Back Android.
- Swipe refresh.
- Progress bar.
- Error page sederhana.
- External URL handling.
- Fullscreen opsional.
- Android 6.0+ (`minSdk 23`).
- Build APK debug dengan Gradle.
- Tidak membutuhkan package Python tambahan.

## Termux

Update:

```bash
pkg update && pkg upgrade
```

Install dasar:

```bash
pkg install git python openjdk-17
```

Clone:

```bash
git clone https://github.com/saputraandika28358-sudo/Tools-WebToApk.git
cd Tools-WebToApk
```

`requirements.txt` bukan package Termux. Jangan:

```bash
pkg install requirements.txt
```

Gunakan:

```bash
python -m pip install -r requirements.txt
```

Karena project ini memakai standard library, pip tidak wajib.

## Mode interaktif

```bash
python Tools-WebToApk.py --interactive
```

Kamu akan diminta:

```text
URL website
Nama aplikasi
Package name
Folder output
Fullscreen
Build APK
```

## Mode langsung

```bash
python Tools-WebToApk.py https://example.com \
  --name ExampleApp \
  --package com.example.exampleapp
```

Build debug akan menghasilkan:

```text
WebToApkBuild/app/build/outputs/apk/debug/app-debug.apk
```

## Hanya generate project

```bash
python Tools-WebToApk.py https://example.com --no-build
```

## Fullscreen

```bash
python Tools-WebToApk.py https://example.com \
  --name ExampleApp \
  --package com.example.exampleapp \
  --fullscreen
```

## Linux

Install Python 3, JDK 17, Android SDK, Android build-tools dan Gradle sesuai distro.

Kemudian:

```bash
git clone https://github.com/username/Tools-WebToApk.git
cd Tools-WebToApk
python3 Tools-WebToApk.py --interactive
```

## Android SDK

Contoh environment:

```bash
export ANDROID_HOME=$HOME/android-sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME
export PATH=$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin
```

Pastikan SDK, platform dan build-tools yang dibutuhkan sudah terinstall.

## Release APK

Versi ini menghasilkan debug APK untuk pengujian. Untuk distribusi, buat signing key sendiri dan konfigurasi `signingConfigs` untuk release build.

Jangan gunakan website milik orang lain tanpa izin. Kamu bertanggung jawab atas hak cipta, trademark, konten, privacy policy, dan izin website yang dikemas.

## Struktur

```text
Tools-WebToApk/
├── Tools-WebToApk.py
├── requirements.txt
├── README.md
├── run.sh
├── .gitignore
└── android-template/
    ├── build.gradle
    ├── settings.gradle
    └── app/
        ├── build.gradle
        └── src/main/
            ├── AndroidManifest.xml
            ├── java/com/tools/webtoapk/MainActivity.java
            └── res/values/styles.xml
```
