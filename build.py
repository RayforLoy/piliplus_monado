"""Build a signed ARM64 PiliPlus CV10 APK on Windows."""
import argparse
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
VR_PACKAGE = Path("com/example/piliplus/vr")
MIN_APIS = {"android10": 29, "android15": 35}
DEX_API = 24

def run(*args, cwd=None):
    subprocess.run([str(arg) for arg in args], cwd=cwd, check=True)


def build_vr_classes(app, work, sdk, build_tools, apktool):
    platforms = list((sdk / "platforms").glob("android-*/android.jar"))
    if not platforms:
        raise RuntimeError(f"Install an Android SDK platform under {sdk / 'platforms'}")
    android_jar = max(platforms, key=lambda path: tuple(map(int, re.findall(r"\d+", path.parent.name))))
    dependencies = [
        HERE / "deps/stub_classes",
        HERE / "deps/app_classes.jar",
        *sorted((HERE / "deps/tflite").glob("*/classes.jar")),
    ]
    classes = work / "vr-classes"
    classes.mkdir()
    run("javac", "--release", "8", "-encoding", "UTF-8", "-Xlint:-options",
        "-classpath", os.pathsep.join(map(str, [android_jar, *dependencies])),
        "-d", classes, *sorted((HERE / "java" / VR_PACKAGE).glob("*.java")))

    java_jar = work / "vr-classes.jar"
    with zipfile.ZipFile(java_jar, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry in sorted(classes.rglob("*.class")):
            archive.write(entry, entry.relative_to(classes).as_posix())
    dex = work / "vr-dex"
    dex.mkdir()
    classpath = [arg for dependency in dependencies for arg in ("--classpath", dependency)]
    run(build_tools / "d8.bat", "--min-api", DEX_API, "--lib", android_jar,
        *classpath, "--output", dex, java_jar)

    # Apktool assembles the regenerated classes alongside the packed Flutter
    # host and XrBridge. The original VR smali stays in the source distribution.
    dex_archive = work / "vr-classes.apk"
    with zipfile.ZipFile(dex_archive, "w") as archive:
        archive.write(dex / "classes.dex", "classes.dex")
    decoded = work / "vr-decoded"
    run("java", "-jar", apktool, "d", "-r", "-o", decoded, dex_archive)
    for original in (app / "smali" / VR_PACKAGE).glob("*.smali"):
        original.unlink()
    shutil.copytree(decoded / "smali", app / "smali", dirs_exist_ok=True)


def set_min_api(app, min_api):
    metadata = app / "apktool.yml"
    content, count = re.subn(r"(?m)^(  minSdkVersion: )\d+$", rf"\g<1>{min_api}",
                             metadata.read_text(encoding="utf-8"))
    if count != 1:
        raise RuntimeError("Expected one minSdkVersion in apktool.yml")
    metadata.write_text(content, encoding="utf-8")


def verify_arm64_libraries(lib_root, page_size):
    abis = sorted(entry.name for entry in lib_root.iterdir() if entry.is_dir())
    if abis != ["arm64-v8a"]:
        raise RuntimeError(f"Expected only arm64-v8a libraries, found {abis}")
    for library in sorted((lib_root / "arm64-v8a").glob("*.so")):
        elf = library.read_bytes()
        if elf[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", elf, 18)[0] != 183:
            raise RuntimeError(f"{library.name} is not a little-endian AArch64 ELF")
        header_offset = struct.unpack_from("<Q", elf, 32)[0]
        header_size, header_count = struct.unpack_from("<HH", elf, 54)
        has_load_segment = False
        for index in range(header_count):
            offset = header_offset + index * header_size
            segment_type, _, file_offset, address, _, _, _, alignment = struct.unpack_from("<IIQQQQQQ", elf, offset)
            if segment_type != 1:  # PT_LOAD
                continue
            has_load_segment = True
            if alignment < page_size or file_offset % page_size != address % page_size:
                raise RuntimeError(f"{library.name} has a LOAD segment incompatible with {page_size} byte pages")
        if not has_load_segment:
            raise RuntimeError(f"{library.name} has no LOAD segments")


def build(output, work, sdk, profile="android10"):
    shared_keystore = os.getenv("CV10_ANDROID_KEYSTORE")
    key = Path(shared_keystore).resolve() if shared_keystore else Path.home() / ".android/debug.keystore"
    if not key.is_file():
        raise FileNotFoundError(f"Signing keystore not found: {key}")
    password_args = [] if shared_keystore else ["--ks-pass", "pass:android"]
    prefab = HERE / "deps/openxr_aar/prefab/modules"
    app = work / "apktool"
    shutil.copytree(HERE / "apktool", app)
    min_api = MIN_APIS[profile]
    set_min_api(app, min_api)
    ndk = Path(os.getenv("ANDROID_NDK_HOME", sdk / "ndk/28.2.13676358")) / "toolchains/llvm/prebuilt/windows-x86_64/bin"
    arm64 = app / "lib/arm64-v8a"
    loader = arm64 / "libopenxr_loader.so"
    modern = profile == "android15"
    if modern:
        modern_loader = HERE / "deps/openxr_loader_16k"
        shutil.copyfile(modern_loader / loader.name, loader)
        shutil.copyfile(modern_loader / "LICENSE", app / "assets/openxr-loader_LICENSE.txt")
        ndk_cpp = ndk.parent / "sysroot/usr/lib/aarch64-linux-android/libc++_shared.so"
        run(ndk / "llvm-strip.exe", "--strip-unneeded", "-o", arm64 / ndk_cpp.name, ndk_cpp)
    run(ndk / "clang++.exe", f"--target=aarch64-linux-android{min_api}", "-std=c++17", "-shared",
        "-fPIC", "-O2", "-s", "-Wl,--no-undefined,-soname,libp5m-vr.so,-z,max-page-size=16384",
        "-I", prefab / "headers/include", *sorted((HERE / "native").glob("*.cpp")),
        loader, "-llog", "-landroid", "-lEGL", "-lGLESv3", "-ljnigraphics", "-o", arm64 / "libp5m-vr.so")
    verify_arm64_libraries(app / "lib", 16384 if modern else 4096)

    bt = sdk / "build-tools/36.0.0"
    jar = HERE / "tools/apktool.jar"
    build_vr_classes(app, work, sdk, bt, jar)
    frameworks = work / "framework-cache"
    run("java", "-jar", jar, "if", "-p", frameworks, HERE / "tools/framework/1.apk")
    # Keep the original DEX format. Apktool 2.10 generates an invalid DEX 041 header at API 35.
    run("java", "-jar", jar, "b", "--api-level", DEX_API, "-p", frameworks, app, "-o", work / "unsigned.apk")
    run(bt / "zipalign.exe", "-P", "16", "4", work / "unsigned.apk", work / "aligned.apk")
    run(bt / "apksigner.bat", "sign", "--ks", key, *password_args,
        "--ks-key-alias", "androiddebugkey", "--v2-signing-enabled", "true",
        "--v3-signing-enabled", "true", "--v4-signing-enabled", "false",
        "--out", work / "signed.apk", work / "aligned.apk")
    # Include the v2 verification range even when this APK has a newer minimum SDK.
    run(bt / "apksigner.bat", "verify", "--min-sdk-version", "24", "--verbose", work / "signed.apk")
    run(bt / "zipalign.exe", "-c", "-P", "16", "4", work / "signed.apk")
    os.replace(work / "signed.apk", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android-profile", choices=MIN_APIS, default="android10",
                        help="android10: API 29+ on 4 KiB pages. android15: API 35+ on 4 or 16 KiB pages.")
    parser.add_argument("--output", type=Path, default=HERE / "dist/PiliPlus-CV10.apk")
    args = parser.parse_args()
    args.output.parent.mkdir(exist_ok=True, parents=True)
    sdk = os.getenv("ANDROID_HOME") or os.getenv("ANDROID_SDK_ROOT") or Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk"
    with tempfile.TemporaryDirectory(dir=args.output.parent.resolve()) as temp:
        build(args.output.resolve(), Path(temp), Path(sdk), args.android_profile)
    print(args.output.resolve())

