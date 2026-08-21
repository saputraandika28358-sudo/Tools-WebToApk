#!/usr/bin/env python3
"""
Tools-WebToApk v2
Real Android WebView project generator + optional Gradle build.
No fake APK generation: the APK is produced by Gradle/Android SDK.
"""
import argparse, os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "android-template"

def die(msg, code=1):
    print(f"[ERROR] {msg}")
    sys.exit(code)

def ask(prompt, default=""):
    value = input(f"{prompt}" + (f" [{default}]" if default else "") + ": ").strip()
    return value or default

def valid_url(value):
    value = value.strip()
    if not re.match(r"^https?://", value, re.I):
        value = "https://" + value
    p = urlparse(value)
    if not p.netloc:
        die("URL tidak valid.")
    return value

def valid_package(value):
    return bool(re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*(\.[a-zA-Z_][a-zA-Z0-9_]*)+$", value))

def java_quote(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")

def xml_quote(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;"))

def find_cmd(name):
    return shutil.which(name)

def find_sdk():
    env = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    candidates = [Path(env)] if env else []
    candidates += [
        Path.home() / "Android/Sdk",
        Path.home() / "android-sdk",
        Path("/data/data/com.termux/files/home/android-sdk"),
    ]
    for p in candidates:
        if p and p.exists():
            return p
    return None

def make_project(url, name, package, output, fullscreen=False):
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(TEMPLATE, output)

    # Move Java package directory.
    old_java = output / "app/src/main/java/com/tools/webtoapk/MainActivity.java"
    new_java = output / "app/src/main/java" / Path(*package.split(".")) / "MainActivity.java"
    new_java.parent.mkdir(parents=True, exist_ok=True)

    java = old_java.read_text(encoding="utf-8")
    java = java.replace("__PACKAGE__", package)
    java = java.replace("__URL__", java_quote(url))
    java = java.replace("__APP_NAME__", java_quote(name))
    java = java.replace("__FULLSCREEN__", "true" if fullscreen else "false")
    old_java.unlink()
    new_java.write_text(java, encoding="utf-8")

    manifest = (output / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    manifest = manifest.replace("__PACKAGE__", package)
    manifest = manifest.replace("__APP_NAME__", xml_quote(name))
    (output / "app/src/main/AndroidManifest.xml").write_text(manifest, encoding="utf-8")

    gradle = (output / "app/build.gradle").read_text(encoding="utf-8")
    gradle = gradle.replace("__PACKAGE__", package)
    (output / "app/build.gradle").write_text(gradle, encoding="utf-8")

    return output

def build_project(project, sdk):
    gradle = find_cmd("gradle")
    if not gradle:
        print("[WARN] Gradle tidak ditemukan di PATH.")
        print("       Project sudah dibuat, tetapi APK belum dibuild.")
        return False

    env = os.environ.copy()
    env["ANDROID_HOME"] = str(sdk)
    env["ANDROID_SDK_ROOT"] = str(sdk)

    print("[INFO] Gradle build dimulai...")
    result = subprocess.run(
        [gradle, "--no-daemon", "assembleDebug"],
        cwd=project, env=env
    )
    apk = project / "app/build/outputs/apk/debug/app-debug.apk"

    if result.returncode != 0:
        print("[ERROR] Gradle gagal.")
        return False
    if not apk.exists():
        print("[ERROR] Gradle selesai tetapi APK tidak ditemukan.")
        return False

    print(f"[SUCCESS] APK nyata berhasil dibuat:")
    print(apk)
    return True

def interactive():
    print("=" * 54)
    print("        Tools-WebToApk v2 - REAL APK BUILDER")
    print("=" * 54)
    url = valid_url(ask("URL website", "https://example.com"))
    name = ask("Nama aplikasi", "My Web App")
    package = ask("Package name", "com.tools.webtoapk.app")
    if not valid_package(package):
        die("Package tidak valid. Contoh: com.example.myapp")
    output = Path(ask("Folder output", "WebToApkBuild")).resolve()
    fullscreen = ask("Fullscreen? y/N", "N").lower() == "y"
    build = ask("Build APK sekarang? Y/n", "Y").lower() != "n"

    make_project(url, name, package, output, fullscreen)
    print(f"[OK] Project dibuat di: {output}")

    if build:
        sdk = find_sdk()
        if not sdk:
            print("[WARN] Android SDK tidak ditemukan.")
            print("[INFO] Set ANDROID_HOME/ANDROID_SDK_ROOT lalu build ulang.")
        else:
            build_project(output, sdk)

def main():
    ap = argparse.ArgumentParser(description="Tools-WebToApk v2 real Android WebView builder")
    ap.add_argument("url", nargs="?", help="URL website")
    ap.add_argument("-n", "--name", default="WebToApkApp")
    ap.add_argument("-p", "--package", default="com.tools.webtoapk.app")
    ap.add_argument("-o", "--output", default="WebToApkBuild")
    ap.add_argument("--fullscreen", action="store_true")
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--interactive", action="store_true")
    args = ap.parse_args()

    if args.interactive or not args.url:
        interactive()
        return

    url = valid_url(args.url)
    if not valid_package(args.package):
        die("Package harus seperti com.example.app")

    output = Path(args.output).resolve()
    make_project(url, args.name, args.package, output, args.fullscreen)
    print(f"[OK] Android project dibuat: {output}")

    if args.no_build:
        print("[INFO] --no-build: APK tidak dibuild.")
        return

    sdk = find_sdk()
    if not sdk:
        print("[WARN] Android SDK tidak ditemukan; project tetap tersimpan.")
        print("[INFO] Set ANDROID_HOME/ANDROID_SDK_ROOT untuk melakukan build.")
        return

    build_project(output, sdk)

if __name__ == "__main__":
    main()
