#!/usr/bin/env bash
# Run only inside the dedicated build container.
set -euo pipefail
base=$HOME/.buildozer/android/platform
mkdir -p "$base/android-sdk" /opt/downloads
cd /opt/downloads
fetch() {
    local name=$1 url=$2 digest=$3
    if ! test -f "$name"; then
        curl --fail --retry 4 -L "$url" -o "$name.tmp"
        echo "$digest  $name.tmp" | sha256sum -c -
        mv "$name.tmp" "$name"
    fi
    echo "$digest  $name" | sha256sum -c -
}
if ! test -x "$base/android-ndk-r28c/ndk-build"; then
    fetch ndk.zip https://dl.google.com/android/repository/android-ndk-r28c-linux.zip dfb20d396df28ca02a8c708314b814a4d961dc9074f9a161932746f815aa552f
    unzip -qo ndk.zip -d "$base"
fi
if ! test -f /opt/p4a/pythonforandroid/toolchain.py; then
    commit=58d21141f17c889bf8585f5665921d72028f8831
    fetch p4a.zip "https://codeload.github.com/kivy/python-for-android/zip/$commit" c24e052dacfad1369616de4e96a60a37a83bf52f75f45387561e1342ed325853
    unzip -qo p4a.zip -d /opt
    ln -sfn "/opt/python-for-android-$commit" /opt/p4a
fi
if ! test -x "$base/android-sdk/tools/bin/sdkmanager"; then
    fetch sdk.zip https://dl.google.com/android/repository/commandlinetools-linux-13114758_latest.zip 7ec965280a073311c339e571cd5de778b9975026cfcbe79f2b1cdcb1e15317ee
    unzip -qo sdk.zip -d "$base/android-sdk"
    mv "$base/android-sdk/cmdline-tools" "$base/android-sdk/tools"
fi
cd "$base/android-sdk"
if ! test -f platforms/android-36/android.jar || ! test -x build-tools/36.0.0/aapt; then
    set +o pipefail
    yes | tools/bin/sdkmanager --sdk_root="$PWD" platform-tools 'platforms;android-36' 'build-tools;36.0.0' 'build-tools;35.0.0'
fi

