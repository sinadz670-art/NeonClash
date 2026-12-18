# Android verification · REFORGED 1.1.0

Built 18 December 2026 with the existing neonclash-build Linux container, cached SDK 36, NDK 28c, Python-for-Android, Python 3.14.2 and Kivy 2.3.1. Run the existing Windows build script with Docker Desktop running. The stage allowlist copies the original game only. A first shell invocation stopped before Buildozer because a script had Windows line endings. Restoring LF fixed it. One Gradle assembly succeeded.

| APK field | Observed value |
| --- | --- |
| Artifact | dist/neonclash-1.1.0-arm64-v8a-debug.apk |
| Size | 31,129,865 bytes |
| Package | games.aftergrid.neonclash |
| Version name and code | 1.1.0 / 102410100 |
| Minimum / target | 24 / 36 |
| ABI | arm64-v8a only |
| Permissions | INTERNET and VIBRATE |
| APK SHA-256 | bd3796200d4836bf611783088f69a86beed4072804c6cf79bde687746b379953 |
| Debug certificate SHA-256 | 185a315402f092f62ad282bb34fa0e8eb45538d29387ef590272573f7d298605 |

apksigner verified APK Signature Scheme v2. Both preserved original builds reported the same certificate and package, with codes 102410000 and 102410001. An in-place update over those builds is expected. A differently signed install is incompatible. The debug key remains in the existing build environment and is excluded from delivery. This is a local debug build.

aapt read the packaged manifest. zipalign checked both standard 4-byte alignment and -P 16 4. unzip -tq and Python ZIP CRC checks passed. tools.verify_apk compared all 86 assets byte for byte, checked game bytecode, the Python bundle and ARM64 ELF headers. No custom edition paths appeared in the private payload. Android API 36 uses INTERNET for LAN sockets under default settings. Reassess local network access before targeting 37. See [Android local network permissions](https://developer.android.com/privacy-and-security/local-network-permission).

No device appeared in adb devices -l. Installation, platform runtime and 16 KiB hardware behavior remain unverified. The dedicated build container was stopped after verification. No other containers were running. No Windows, WSL or Docker configuration was changed.

---

# Android build report · 1.0.1

Built on 16 December 2026, Tehran time, on Windows using Docker Desktop and its WSL2 Linux engine. The Ubuntu 24.04 container used the native Linux filesystem at /game. The source was mounted read-only, with a separate writable output mount for dist. No release signing identity was supplied. The artifact is a development APK signed by the local Android Debug key.

| Field | Verified result |
| --- | --- |
| File | dist/neonclash-1.0.1-arm64-v8a-debug.apk |
| Size | 25,907,277 bytes, 24.71 MiB |
| SHA-256 | `a519726500cfa7810a6a669e8fbea7370b634d0c9b32256e21660698ea10c9e2` |
| Package | games.aftergrid.neonclash |
| Version | 1.0.1, code 102410001 |
| Activity | org.kivy.android.PythonActivity |
| Architecture | arm64-v8a |
| Android SDK | Minimum 24, target and compile 36 |
| Display | Landscape, fullscreen theme, OpenGL ES 2.0 |
| Manifest permissions | android.permission.INTERNET and android.permission.VIBRATE |
| Signing | APK Signature Scheme v2, one Android Debug signer |
| Device verification | No ADB devices, configured AVD or installed emulator found. No installation or Android launch performed. |

## In-place upgrade checks

Both APKs report package games.aftergrid.neonclash and one v2 Android Debug signer. The signing certificate SHA-256 is `185a315402f092f62ad282bb34fa0e8eb45538d29387ef590272573f7d298605`. Version code increased from 102410000 to 102410001. The original 1.0.0 APK is retained with SHA-256 `0d9fa1ee59cc80f6489d1e840f2fd9341c2c2d65e318da2114a712e7747042cc`. These checks support installing over that debug build. An on-device upgrade remains untested.

Both language JSON files, the Vazirmatn fonts and license, and three Python wheels are in assets/private.tar. The game handles language selection itself. Android resource locale listings do not enumerate these Python catalogs. The Python bundle includes unicodedata and configparser. Isolated desktop CPython loaded the extracted 1.0.1 bytecode and local wheel sources with site packages disabled, selected both languages, and shaped a Persian menu label.

The generated manifest disables Android backup. The game uses private app storage. INTERNET is used for local sockets and VIBRATE for optional hit feedback. As documented by [Android Developers](https://developer.android.com/privacy-and-security/local-network-permission), enforcement of ACCESS_LOCAL_NETWORK begins with Android 17 for apps targeting API 37 or newer. This API 36 build does not request it. Raising the target requires reviewing that permission and adding its runtime request. Android 16 opt-in restrictions or network policy may still deny access.

## Rebuild on Windows

Start Docker Desktop in Linux container mode using WSL2. Run from the project root.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\build-android.ps1
.\.venv\Scripts\python.exe -m tools.verify_apk
Get-FileHash .\dist\neonclash-1.0.1-arm64-v8a-debug.apk -Algorithm SHA256
```

The PowerShell command was run successfully against the prepared container. The Python verification utility requires only the standard library. The first build downloads SDK and compiler packages, accepts SDK package licenses, and needs several GB of disk space. The script uses an isolated container named neonclash-build and reuses its cached SDK, NDK, native distribution, Gradle cache and debug key. It starts a stopped container if necessary. If the checkout moves, use a different build container name in the wrapper or restore the original path. A new debug key will not update a previous APK signed with another key. No signing secret is in the project or archive.

Linux users with the same preinstalled SDK packages, NDK and Buildozer in an active Python environment can use `bash tools/android.sh`. The Linux script stages the source in the Linux home cache by default. SDK auto-update is disabled in the spec. tools/setup.sh and tools/sdk.sh provision the dedicated Ubuntu build container only.

## Toolchain and verification

- Desktop Python 3.14.4 and Kivy 2.3.2. Android Python 3.14.2, Kivy 2.3.1 and PyJNIus 1.7.0 from pinned [python-for-android](https://github.com/kivy/python-for-android/tree/58d21141f17c889bf8585f5665921d72028f8831) recipes. The two Kivy pins follow Windows wheel and Android recipe availability.
- Buildozer 1.6.0, Cython 0.29.37 in the packaging environment, OpenJDK 17, NDK r28c, Android command-line tools 13114758, Build Tools 36.0.0 with 35.0.0 also installed, Android Gradle Plugin 8.11.0 and Gradle 8.14.3.
- The first native build reached a wheel compatibility error during pure Python dependency installation. The host-side pip stage rejected a target-only wheel. The build now constrains charset-normalizer to 3.4.2 and chardet to 5.2.0. The stale temporary pip environment was recreated and the cached native build was reused. The final script completed successfully. Binary reproducibility across fresh Gradle, pip and signing environments has not been established.
- apksigner verify, zipalign -c 4, aapt dump badging and unzip -tq all passed on the final build. The Python verifier also checked ELF identifiers for SDL2, Python and the entry library, Python module inclusion, the private data archive, 84 asset files byte-for-byte against the checkout and the SHA-256 digest. All permissions were verified from the packaged manifest. No installed permissions were inspected.
- Debug builds are suitable for local testing. Release signing, physical multitouch, cutouts, audio focus, startup, thermal behavior and two-phone Wi-Fi or hotspot operation remain unverified.

