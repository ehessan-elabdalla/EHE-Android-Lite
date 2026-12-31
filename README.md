# EHE Android Lite

A browser-based Android compatibility laboratory for low-resource PCs. It currently bundles a pinned NekoDroid WebAssembly build and can run a narrow class of APKs through its Dalvik HLE compatibility layer.

> **Current status:** Two small APK fixtures have been manually loaded and launched in the browser: `counter.apk` and `world.apk`. The counter controls, text input, greeting response, statistics screen navigation and Back navigation worked. The World Notes AndroidX-based UI appeared and its Tap button changed the displayed text to "tapped". This is a limited compatibility proof, not a full Android emulator or support for arbitrary APKs.

## Goals
- Run in a browser without installing a desktop emulator.
- Prioritize low memory use and graceful failure on older PCs.
- Keep APK processing local in the browser; do not silently upload APKs.
- Use free/open-source components and avoid paid fallbacks or unexpected charges.
- Expand APK compatibility through measured, reproducible tests.

## Current runtime
The deployed runtime is NekoDroid, pinned to upstream revision `d91dcebae4fbf806c3b94245cea39004fbbf9b72` and built as WebAssembly for GitHub Pages.

- Demo: https://ehessan-elabdalla.github.io/EHE-Android-Lite/nekodroid/
- Test APK: https://ehessan-elabdalla.github.io/EHE-Android-Lite/nekodroid/counter.apk
- AndroidX test APK: https://ehessan-elabdalla.github.io/EHE-Android-Lite/nekodroid/world.apk

### Manually confirmed on the target PC
- `counter.apk`: loaded and launched; Arabic UI appeared; increment and reset controls worked.
- `counter.apk` text input: typed "Ahmed" into the name field and pressed Greet; the app displayed "Hello, Ahmed!". This confirms the tested text-entry path and response.
- `counter.apk` navigation: opened the Open stats screen, which displayed count and other statistics, then pressed Back and returned to the main counter screen. The name "Ahmed" and greeting "Hello, Ahmed!" remained visible after returning. This verifies the tested forward/back navigation path and that this UI state survived that screen transition.
- `world.apk`: loaded and launched; the World Notes UI appeared with a "Hello from AndroidX" label and a Tap control. Pressing Tap changed the visible text to "tapped", confirming a working click handler and UI update.
- During the World Notes run, the runtime logged stubbed calls including `ViewCompat.setOnApplyWindowInsetsListener`, `EdgeToEdge.enable`, and Fragment lifecycle callbacks. These warnings did not prevent this test screen or its tested Tap interaction from working. They do not prove those APIs are fully implemented or that every interaction/lifecycle path works.

NekoDroid is a constrained Dalvik HLE runner, not a complete Android operating system. It runs selected APKs without booting full AOSP/ART.

## Known limitations
- No general support for arbitrary Play Store APKs.
- No multidex support guarantee.
- No JNI or native `.so` library execution.
- No Google Play Services, Binder-complete Android framework, zygote, ART JIT/AOT, or full SurfaceFlinger.
- Only a limited subset of Dalvik opcodes and Android framework APIs is implemented.
- APKs that depend on unsupported framework calls, native code, complex services, or modern Android platform behavior may fail or render incompletely.

Two small fixtures working does not establish compatibility with ordinary production apps. Each new compatibility class must be tested with a real APK and documented.

## Hardware target
Initial target: Windows 10 32-bit, Intel Pentium Dual-Core T3200 (2 cores, 2.00 GHz), 4 GB installed RAM and legacy Intel integrated graphics. The browser reported WebAssembly, Web Workers, WebGL 2, IndexedDB, File API and HTTPS as available, while SIMD and SharedArrayBuffer were unavailable.

Both small test APKs have run on this machine. Performance and memory headroom for larger APKs remain unverified. The project should retain conservative memory use and avoid requiring SIMD or shared-memory threads.

See [the compatibility decision](docs/compatibility-decision.md) for the target assessment and next engineering priorities.

## Build and deployment
GitHub Actions builds the pinned NekoDroid source and deploys it to GitHub Pages. The workflow copies the `counter.apk` and `world.apk` fixtures into the published `nekodroid/` directory.

Workflows:
- `.github/workflows/pages.yml`
- `.github/workflows/nekodroid-proof.yml`

## Roadmap
1. Keep both known-good fixtures as regression references.
2. Test basic data persistence across app reloads.
3. Test additional navigation and lifecycle behavior.
4. Improve framework/API coverage based on reproducible failures.
5. Measure memory use and responsiveness on the 32-bit Windows target before attempting larger APKs.
6. Add a clear compatibility report and APK diagnostics to the UI.

## Privacy and cost
APK files selected by the user are processed in the browser; the project does not intentionally upload them to a server. No paid runtime fallback, paid API, subscription or credit-based service is part of this project.
