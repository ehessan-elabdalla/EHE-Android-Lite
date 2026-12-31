#!/usr/bin/env bash
set -euo pipefail
SDK="\${ANDROID_HOME:-\${ANDROID_SDK_ROOT:-$HOME/.android/sdk}}"
BT="$SDK/build-tools/35.0.0"
ANDROID_JAR="$SDK/platforms/android-35/android.jar"
SRC="nekodroid-src/testapps/counter"
OUT="$RUNNER_TEMP/neko-counter-prefs"
mkdir -p "$OUT/gen" "$OUT/classes" "$OUT/dex"
"$BT/aapt2" compile --dir "$SRC/res" -o "$OUT/resources.zip"
"$BT/aapt2" link -o "$OUT/base.apk" -I "$ANDROID_JAR" \
  --manifest "$SRC/AndroidManifest.xml" --java "$OUT/gen" \
  --min-sdk-version 24 --target-sdk-version 35 "$OUT/resources.zip"
mapfile -t SOURCES < <(find "$SRC/src" "$OUT/gen" -type f -name '*.java' | sort)
javac -nowarn -Xlint:-options --release 8 -classpath "$ANDROID_JAR" \
  -d "$OUT/classes" "\${SOURCES[@]}"
mapfile -t CLASSES < <(find "$OUT/classes" -type f -name '*.class' | sort)
"$BT/d8" --min-api 24 --lib "$ANDROID_JAR" --output "$OUT/dex" "\${CLASSES[@]}"
cp "$OUT/base.apk" nekodroid/counter-prefs.apk
(cd "$OUT/dex" && zip -q -j "$GITHUB_WORKSPACE/nekodroid/counter-prefs.apk" classes.dex)
test -s nekodroid/counter-prefs.apk
echo "Built SharedPreferences test APK: $(stat -c%s nekodroid/counter-prefs.apk) bytes"
