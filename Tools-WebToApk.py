#!/usr/bin/env python3

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

APP_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = APP_DIR / "android-template"


def log(msg):
    print(f"[+] {msg}")


def error(msg):
    print(f"[!] {msg}")


def command_exists(command):
    return shutil.which(command) is not None


def valid_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def valid_package(package):
    pattern = r"^[a-zA-Z_][a-zA-Z0-9_]*(\.[a-zA-Z_][a-zA-Z0-9_]*)+$"
    return re.match(pattern, package) is not None


def package_to_path(package):
    return package.replace(".", "/")


def java_escape(text):
    return text.replace("\\", "\\\\").replace('"', '\\"')


def create_template():
    """
    Membuat Android WebView template secara otomatis.
    """

    log("Membuat android-template...")

    if TEMPLATE_DIR.exists():
        shutil.rmtree(TEMPLATE_DIR)

    app_dir = TEMPLATE_DIR / "app"
    main_dir = app_dir / "src" / "main"
    java_dir = main_dir / "java"

    app_dir.mkdir(parents=True, exist_ok=True)
    main_dir.mkdir(parents=True, exist_ok=True)

    settings_gradle = """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "WebToApk"
include(":app")
"""

    root_gradle = """plugins {
    id 'com.android.application' version '8.6.1' apply false
}
"""

    app_gradle = """plugins {
    id 'com.android.application'
}

android {
    namespace "__PACKAGE__"
    compileSdk 35

    defaultConfig {
        applicationId "__PACKAGE__"
        minSdk 23
        targetSdk 35
        versionCode 1
        versionName "1.0"
    }

    buildTypes {
        release {
            minifyEnabled false
            proguardFiles getDefaultProguardFile(
                'proguard-android-optimize.txt'
            ), 'proguard-rules.pro'
        }
    }
}
    
dependencies {
    implementation 'androidx.appcompat:appcompat:1.7.0'
    implementation 'androidx.webkit:webkit:1.12.1'
}
"""

    manifest = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />

    <application
        android:allowBackup="true"
        android:label="__APP_NAME__"
        android:supportsRtl="true"
        android:theme="@style/AppTheme"
        android:usesCleartextTraffic="false">

        <activity
            android:name=".MainActivity"
            android:exported="true">

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

        </activity>

    </application>

</manifest>
"""

    styles_dir = main_dir / "res" / "values"
    styles_dir.mkdir(parents=True, exist_ok=True)

    styles_xml = """<?xml version="1.0" encoding="utf-8"?>
<resources>

    <style name="AppTheme"
        parent="android:style/Theme.Material.Light.NoActionBar">

        <item name="android:fontFamily">sans</item>
        <item name="android:windowActionModeOverlay">true</item>
        <item name="android:colorAccent">#6750A4</item>

    </style>

</resources>
"""

    proguard = """# WebToApk default ProGuard configuration
"""

    (TEMPLATE_DIR / "settings.gradle").write_text(
        settings_gradle,
        encoding="utf-8"
    )

    (TEMPLATE_DIR / "build.gradle").write_text(
        root_gradle,
        encoding="utf-8"
    )

    (app_dir / "build.gradle").write_text(
        app_gradle,
        encoding="utf-8"
    )

    (app_dir / "proguard-rules.pro").write_text(
        proguard,
        encoding="utf-8"
    )

    (main_dir / "AndroidManifest.xml").write_text(
        manifest,
        encoding="utf-8"
    )

    (styles_dir / "styles.xml").write_text(
        styles_xml,
        encoding="utf-8"
    )

    log("Template Android berhasil dibuat.")


def create_activity(
    project_dir,
    package,
    url,
    fullscreen
):
    package_path = package_to_path(package)

    java_dir = (
        project_dir
        / "app"
        / "src"
        / "main"
        / "java"
        / package_path
    )

    java_dir.mkdir(parents=True, exist_ok=True)

    fullscreen_code = ""

    if fullscreen:
        fullscreen_code = """
        getWindow().setFlags(
                WindowManager.LayoutParams.FLAG_FULLSCREEN,
                WindowManager.LayoutParams.FLAG_FULLSCREEN
        );
"""

    activity = f"""package {package};

import android.annotation.SuppressLint;
import android.app.Activity;
import android.os.Bundle;
import android.view.WindowManager;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {{

    private WebView webView;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);

        {fullscreen_code}

        webView = new WebView(this);

        WebSettings settings = webView.getSettings();

        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);

        webView.setWebViewClient(new WebViewClient());

        webView.loadUrl("{java_escape(url)}");

        setContentView(webView);
    }}

    @Override
    public void onBackPressed() {{
        if (webView != null && webView.canGoBack()) {{
            webView.goBack();
        }} else {{
            super.onBackPressed();
        }}
    }}
}}
"""

    activity_file = java_dir / "MainActivity.java"
    activity_file.write_text(activity, encoding="utf-8")


def create_project(
    url,
    app_name,
    package,
    output,
    fullscreen
):
    if output.exists():
        log(f"Menghapus output lama: {output}")
        shutil.rmtree(output)

    log("Menyalin Android template...")

    shutil.copytree(TEMPLATE_DIR, output)

    app_gradle = output / "app" / "build.gradle"
    text = app_gradle.read_text(encoding="utf-8")
    text = text.replace("__PACKAGE__", package)
    app_gradle.write_text(text, encoding="utf-8")

    manifest = (
        output
        / "app"
        / "src"
        / "main"
        / "AndroidManifest.xml"
    )

    text = manifest.read_text(encoding="utf-8")
    text = text.replace("__APP_NAME__", app_name)
    manifest.write_text(text, encoding="utf-8")

    create_activity(
        output,
        package,
        url,
        fullscreen
    )

    log("Project Android berhasil dibuat.")


def check_environment():
    print()
    print("=== Pemeriksaan Environment ===")

    missing = []

    if not command_exists("java"):
        missing.append("java")

    if not command_exists("gradle"):
        missing.append("gradle")

    if missing:
        error("Program berikut belum tersedia:")
        for item in missing:
            print(f"  - {item}")

        print()
        print("Install Java dan Gradle sesuai environment Android/Termux kamu.")
        return False

    log("Java ditemukan.")
    log("Gradle ditemukan.")

    return True


def build_apk(project_dir):
    print()
    log("Memulai proses build APK...")

    gradlew = project_dir / "gradlew"

    if gradlew.exists():
        if os.name != "nt":
            gradlew.chmod(gradlew.stat().st_mode | 0o111)

        command = [str(gradlew), "assembleDebug"]

    else:
        command = [
            "gradle",
            "assembleDebug"
        ]

    try:
        subprocess.run(
            command,
            cwd=project_dir,
            check=True
        )
    except subprocess.CalledProcessError as exc:
        error(f"Build gagal dengan exit code {exc.returncode}")
        return None

    apk = (
        project_dir
        / "app"
        / "build"
        / "outputs"
        / "apk"
        / "debug"
        / "app-debug.apk"
    )

    if apk.exists():
        log("APK berhasil dibuat!")
        return apk

    error("Gradle selesai tetapi APK tidak ditemukan.")
    return None


def interactive():
    print()
    print("=" * 55)
    print("        Tools-WebToApk")
    print("        Web Website -> Android WebView APK")
    print("=" * 55)
    print()

    url = input(
        "URL website [https://example.com]: "
    ).strip()

    if not url:
        url = "https://example.com"

    if not valid_url(url):
        error("URL tidak valid.")
        return

    name = input(
        "Nama aplikasi [My Web App]: "
    ).strip()

    if not name:
        name = "My Web App"

    package = input(
        "Package name [com.tools.webtoapk.app]: "
    ).strip()

    if not package:
        package = "com.tools.webtoapk.app"

    if not valid_package(package):
        error("Package name tidak valid.")
        print(
            "Contoh: com.tools.bioforge.app"
        )
        return

    output_name = input(
        "Folder output [WebToApkBuild]: "
    ).strip()

    if not output_name:
        output_name = "WebToApkBuild"

    output = APP_DIR / output_name

    fullscreen_input = input(
        "Fullscreen? y/N [N]: "
    ).strip().lower()

    fullscreen = fullscreen_input == "y"

    build_input = input(
        "Build APK sekarang? Y/n [Y]: "
    ).strip().lower()

    should_build = build_input != "n"

    print()
    print("--- Konfigurasi ---")
    print(f"URL       : {url}")
    print(f"Nama      : {name}")
    print(f"Package   : {package}")
    print(f"Output    : {output}")
    print(f"Fullscreen: {fullscreen}")
    print()

    create_template()

    create_project(
        url,
        name,
        package,
        output,
        fullscreen
    )

    print()
    log(f"Project tersedia di:")
    print(output)

    if should_build:
        if not check_environment():
            return

        apk = build_apk(output)

        if apk:
            print()
            print("=" * 55)
            print("BUILD BERHASIL")
            print("=" * 55)
            print(f"APK: {apk}")
            print()
        else:
            print()
            error("APK belum berhasil dibuat.")
            print(
                "Project Android tetap tersimpan sehingga "
                "kamu bisa memperbaiki environment dan build lagi."
            )


def main():
    try:
        interactive()
    except KeyboardInterrupt:
        print("\n\nDibatalkan.")
    except Exception as exc:
        print()
        error("Terjadi error:")
        print(exc)


if __name__ == "__main__":
    main()
