# Prayer Times v26.60 APK compatibility assessment

Date: 2027-01-01

## Scope and privacy

The user supplied `prayer-times-v26.60.apk` for local static inspection. The APK itself was not uploaded to GitHub or any third-party service. The repository contains only this assessment and a reusable dependency-free preflight script.

## Archive findings

- File size: 4,179,609 bytes (about 4.18 MB).
- One DEX file: `classes.dex`.
- No native `.so` libraries.
- 18 files under `assets/`, including the app HTML files and audio assets.
- The APK archive includes `assets/prayer-times.html` and `assets/prayer-times-lite.html`.

## Android API signals found in DEX strings

The static DEX scan detected references associated with:

- `android.webkit.WebView`, `addJavascriptInterface`, and `evaluateJavascript`.
- Android services and service start/stop operations.
- Broadcast receivers and boot events.
- `AlarmManager` and exact-alarm scheduling.
- `MediaPlayer` audio playback.
- `SpeechRecognizer`.
- `LocationManager`.
- `DownloadManager`.

These are string-level indicators, not proof that every code path is executed. This scan does not fully decode the binary manifest or prove behavior.

## Comparison with the pinned NekoDroid runtime

The current pinned NekoDroid framework maps a WebView class to a generic view kind, but its framework implementation does not provide the app-facing WebView methods detected in this APK, including `loadUrl`, `addJavascriptInterface`, or `evaluateJavascript`. Service start/stop/bind operations are currently handled as no-op return values in the framework dispatch path. This is a direct compatibility blocker for the app's native shell.

The APK's single DEX and lack of native libraries are favorable, but they do not compensate for the missing WebView bridge and Android service/receiver/alarm behavior.

## Decision

Do not claim this APK is runnable in the current NekoDroid build. Do not add it to the public Pages fixtures as a supported app.

## Recommended implementation order

1. Add a WebView host surface with URL and HTML loading, back navigation, and a safe, explicit JavaScript bridge contract.
2. Add a small WebView regression APK that loads local HTML and calls one JavaScript bridge method in each direction.
3. Add browser-backed asset/file access needed by the app's local HTML and audio files.
4. Add foreground-service and audio playback support with explicit lifecycle behavior.
5. Add receiver/alarm scheduling only after the preceding layers have regression tests.
6. Treat location, microphone/speech, downloads, and notifications as separate permission-gated features; never silently grant them.

No paid service or remote APK processing is required for this work.

## Reproducing the static scan

Run:

```bash
python3 scripts/apk-preflight.py path/to/application.apk
```

The tool is a conservative triage aid only. A successful scan is not an execution or compatibility guarantee.
