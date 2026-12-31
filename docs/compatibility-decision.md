# EHE Android Lite — compatibility decision

Updated: 2026-12-31

## Confirmed target

- CPU: Intel Pentium Dual-Core T3200, 2 cores, 2.00 GHz.
- Installed OS: Windows 10 32-bit (System Type: x86-based PC).
- Installed RAM: 4 GB (browser estimate reported about 2 GB).
- Graphics: Mobile Intel 4 Series integrated graphics.
- Browser diagnostics: WebAssembly, Web Workers, WebGL 2, IndexedDB, File API and secure context available; SIMD and SharedArrayBuffer unavailable.

The processor is Intel 64-capable, but the installed Windows environment is 32-bit. The browser's SIMD and SharedArrayBuffer capabilities were reported unavailable. The runtime must therefore not depend on SIMD or shared-memory threads.

## Runtime decision and proof

NekoDroid was selected for the first real APK proof because it is a Rust/WebAssembly ARMv7 emulator with a constrained Dalvik HLE APK runner and an MIT license.

Pinned upstream revision:
`d91dcebae4fbf806c3b94245cea39004fbbf9b72`

The pinned NekoDroid build is deployed under:
https://ehessan-elabdalla.github.io/EHE-Android-Lite/nekodroid/

A known-good `counter.apk` fixture was deployed from the pinned upstream repository. On the target Windows 10 32-bit PC, the user loaded and launched the APK in the browser, saw its Arabic counter interface, and confirmed that the increment and reset controls worked.

This is a genuine APK execution proof for that fixture. It is not evidence that arbitrary Android applications are supported.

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

Expand compatibility incrementally, using real APKs and preserving the known-good counter fixture:

1. Establish repeatable regression checks for APK parsing, launch and interaction.
2. Test a second small APK with a different UI/API profile before claiming broader compatibility.
3. Add support only for specific missing Dalvik opcodes or Android framework APIs revealed by reproducible test failures.
4. Add diagnostics that show the exact APK parsing or runtime failure rather than a generic load error.
5. Measure browser memory and responsiveness on the target machine; do not assume that a larger APK will fit.

No paid service, paid fallback, subscription, or unexpected credit use is permitted.
