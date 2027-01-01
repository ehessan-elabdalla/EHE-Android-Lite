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

Inspection of the pinned source shows that NekoDroid already has a partial WebView host:

- `loadUrl`, `loadData`, and `loadDataWithBaseURL` populate an HTML view.
- Local `file:///android_asset/...` content can be read from the APK archive.
- The browser UI renders the HTML view in a sandboxed iframe.
- `getSettings`, JavaScript-enabled setting calls, and basic WebView client setters have partial HLE handling.

However, this is not a complete Android WebView implementation:

- `addJavascriptInterface` records a bridge name/object, but the injected page bridge is currently a Proxy whose methods return `null`; calls do not reach Java methods.
- `evaluateJavascript` currently returns without evaluating the supplied script or invoking its callback.
- WebView navigation callbacks, storage/cookies, permissions, downloads, media, and origin/security behavior are incomplete.
- Android service start/stop/bind operations are mostly no-op HLE paths, so background audio and alarm behavior are not established.

Therefore, the WebView surface itself is not wholly absent; the missing JavaScript bridge and other Android APIs remain blockers for the prayer-times APK. A small regression APK is now being added to validate local HTML rendering and in-page JavaScript independently before implementing the bidirectional bridge.

The APK's single DEX and lack of native libraries are favorable, but they do not compensate for the missing WebView bridge and Android service/receiver/alarm behavior.

## Decision

Do not claim this APK is runnable in the current NekoDroid build. Do not add it to the public Pages fixtures as a supported app.

## Recommended implementation order

1. Build and run the WebView regression APK to verify local HTML rendering and in-page JavaScript.
2. Implement a safe, explicit bidirectional JavaScript bridge and test calls in both directions.
3. Extend browser-backed asset/file access for the app's local HTML and audio files.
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
