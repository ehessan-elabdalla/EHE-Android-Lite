# EHE Android Lite — compatibility decision

Updated: 2026-12-31

## Confirmed target

- CPU: Intel Pentium Dual-Core T3200, 2 cores, 2.00 GHz.
- Installed OS: Windows 10 32-bit (System Type: x86-based PC).
- Installed RAM: 4 GB (browser estimate reported about 2 GB).
- Graphics: Mobile Intel 4 Series integrated graphics.
- Browser diagnostics: WebAssembly, Web Workers, WebGL 2, IndexedDB, File API and secure context available; SIMD and SharedArrayBuffer unavailable.

The runtime must not depend on SIMD or shared-memory threads.

## Runtime decision and execution evidence

NekoDroid was selected for the first real APK proof because it is a Rust/WebAssembly ARMv7 emulator with a constrained Dalvik HLE APK runner and an MIT license.

Pinned upstream revision:
`d91dcebae4fbf806c3b94245cea39004fbbf9b72`

Deployed runtime:
https://ehessan-elabdalla.github.io/EHE-Android-Lite/nekodroid/

Two APK fixtures have been manually loaded and launched in the browser on the target Windows 10 32-bit PC:

1. `counter.apk`: the Arabic counter interface appeared; increment and reset controls worked. The user typed "Ahmed", pressed Greet, and the app displayed "Hello, Ahmed!". The Open stats screen opened and displayed statistics; Back returned to the main screen with the name and greeting still visible.
2. `world.apk`: the World Notes interface appeared with "Hello from AndroidX". Pressing Tap changed the visible text to "tapped". Stubbed AndroidX methods were logged, including ViewCompat window-insets handling, EdgeToEdge.enable and Fragment lifecycle callbacks. The tested screen and Tap interaction still worked, but full API/lifecycle behavior is not verified.

### Full-reload persistence test

A dedicated `counter-prefs.apk` fixture was added to test the browser persistence bridge. After the latest fix, the user confirmed that the entered name appears again after a full browser reload and relaunch. The counter value and double-mode setting had also been observed surviving reload in the preceding test. This confirms persistence for the tested fixture and values in the tested browser profile; it does not yet prove complete Android filesystem or app-data compatibility for arbitrary APKs.

The text watcher required the `afterTextChanged` callback because the pinned NekoDroid text-dispatch path invokes that callback. The fixture now commits the name preference there, and the browser input bridge exports the updated preferences to IndexedDB.

## Current compatibility boundary

NekoDroid is a constrained Dalvik HLE runner, not full ART/AOSP. Current documented limitations include:

- arbitrary Play Store APKs are not generally supported;
- multidex and JNI/native `.so` libraries are not supported;
- Android framework coverage is partial and includes stubbed APIs;
- zygote, Binder fidelity, full SurfaceFlinger and ART JIT/AOT are absent.

The runtime can execute only APKs whose DEX instructions, manifest structure, entry points and framework calls fit the implemented subset. Larger apps and apps using native libraries, Google Play services, complex background services or unsupported Android APIs may fail.

## Other candidates

### TinyDroid
TinyDroid has a WebAssembly build, but its PolyForm Noncommercial 1.0.0 license has conditions that make integration into a public EHE product risky without written clarification. It is not bundled.

### WasmDroid
WasmDroid has a permissive MIT license, but its Android system image and resource expectations are too large for the target machine. It is not selected for this hardware.

## Next engineering milestone

1. Inspect NekoDroid's storage implementation and identify whether Android files/preferences are backed by browser-persistent storage.
2. Build a dedicated persistence fixture that writes a value, reloads the page, relaunches, and reads it back.
3. Only then add or claim persistent app storage.
4. Continue testing lifecycle behavior and framework/API coverage from reproducible APK failures.
5. Measure memory use and responsiveness before attempting larger APKs.

No paid service, paid fallback, subscription, or unexpected credit use is permitted.
