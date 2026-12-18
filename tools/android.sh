#!/usr/bin/env bash
# Run from a Linux shell with Buildozer active or via tools/build-android.ps1.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
stage=${NEON_STAGE:-$HOME/.cache/neon-clash/game}
out=${NEON_OUT:-$root/dist}
mkdir -p "$stage" "$out"
cp -r "$root"/{buildozer.spec,main.py,neon_clash,assets,THIRD_PARTY_NOTICES.md} "$stage/"
cd "$stage"
if [[ -d /opt/p4a/pythonforandroid ]]; then
    sed -i '/^p4a.branch/i p4a.source_dir = /opt/p4a' buildozer.spec
fi
export PIP_CONSTRAINT="$root/tools/constraint.txt"
buildozer android debug
apk=neonclash-1.1.0-arm64-v8a-debug.apk
sdk=${ANDROIDSDK:-$HOME/.buildozer/android/platform/android-sdk}
tools="$sdk/build-tools/36.0.0"
"$tools/apksigner" verify --verbose --print-certs "bin/$apk"
"$tools/zipalign" -c 4 "bin/$apk"
"$tools/aapt" dump badging "bin/$apk"
unzip -tq "bin/$apk"
cp "bin/$apk" "$out/"
cd "$out"
sha256sum *.apk > android.sha256

