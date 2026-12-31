# EHE Android Lite — compatibility decision

Updated: 2026-12-31

## Confirmed target

- CPU: Intel Pentium Dual-Core T3200, 2 cores, 2.00 GHz.
- Installed OS: Windows 10 32-bit (System Type: x86-based PC).
- Installed RAM: 4 GB (browser estimate reported about 2 GB).
- Graphics: Mobile Intel 4 Series integrated graphics.
- Browser diagnostics: WebAssembly, Web Workers, WebGL 2, IndexedDB, File API and secure context available; SIMD and SharedArrayBuffer unavailable.

The processor is Intel 64-capable, but the installed Windows environment is 32-bit. The browser's SIMD and SharedArrayBuffer capabilities were reported unavailable. The runtime must therefore not depend on SIMD or shared-memory threads.

## Runtime decision and execution evidence

NekoDroid was selected for the first real APK proof because it is a Rust/WebAssembly ARMv7 emulator with a constrained Dalvik HLE APK runner and an MIT license.

Pinned upstream revision:
`d91dcebae4fbf806c3b94245cea39004fbbf9b72`

The pinned NekoDroid build is deployed under:
https://ehessan-elabdalla.github.io/EHE-Android-Lite/nekodroid/

Two APK fixtures from the pinned upstream repository have now been manually loaded and launched in the browser on the target Windows 10 32-bit PC:

1. `counter.apk`: its Arabic counter interface appeared, and the user confirmed that the increment and reset controls worked. The user typed "Ahmed" into the name field, pressed Greet, and the app displayed "Hello, Ahmed!". This verifies the tested text-entry and greeting path. The user opened the Open stats screen, saw count and other statistics, then pressed Back and returned to the main counter screen. The name and greeting remained visible after returning, verifying the tested navigation path and retention of that visible UI state across the screen transition.
2. `world.apk`: its World Notes interface appeared, showing "Hello from AndroidX" and a Tap control. Pressing Tap changed the visible text to "tapped", confirming that this tested click handler and UI update worked. The runtime logged warnings for stubbed AndroidX methods such as ViewCompat window-insets handling, EdgeToEdge.enable, and Fragment lifecycle callbacks. The warnings did not prevent the test screen or the tested interaction. Full behavior of those APIs and all lifecycle paths has not been verified.

This is genuine APK execution evidence for these two fixtures, including a basic text-entry path and one tested forward/back navigation path. It is not evidence that arbitrary Android applications are supported.

## Current compatibility boundary

NekoDroid describes its APK path as a constrained Dalvik HLE runner, not full ART/AOSP. Its documented limitations include:

- arbitrary Play Store APKs are not generally supported;
- multidex and JNI/native `.so` libraries are not supported;
- Android framework coverage is partial and includes stubbed APIs;
- zygote, Binder fidelity, full SurfaceFlinger and ART JIT/AOT are absent.

The runtime can therefore execute only APKs whose DEX instructions, manifest structure, entry points and framework calls fit the implemented subset. Larger apps and apps using native libraries, Google Play services, complex background services or unsupported Android APIs are likely to fail.

## Other candidates

### TinyDroid

TinyDroid is an Android compatibility layer with a WebAssembly build, but its PolyForm Noncommercial 1.0.0 license has conditions that make redistribution or integration into a public EHE product risky without written clarification. It is not bundled.

### WasmDroid

WasmDroid has a permissive MIT license, but its Android system image and resource expectations are too large for the target machine. It is not selected for this hardware.

## Next engineering milestone

Expand compatibility incrementally, using the known-good fixtures:

1. Test whether app data persists across a full browser page reload and APK relaunch.
2. Test additional navigation and lifecycle behavior.
3. Add support only for specific missing Dalvik opcodes or Android framework APIs revealed by reproducible test failures.
4. Add diagnostics that show the exact APK parsing or runtime failure rather than a generic load error.
5. Measure browser memory and responsiveness on the target machine; do not assume that a larger APK will fit.

No paid service, paid fallback, subscription, or unexpected credit use is permitted.
