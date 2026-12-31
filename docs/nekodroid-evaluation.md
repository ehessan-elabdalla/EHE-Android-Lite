# NekoDroid evaluation

Date: 2026-12-31

## Why it is the first browser-runtime proof candidate

NekoDroid is an MIT-licensed Rust/WebAssembly ARMv7 emulator with a deliberately small Dalvik HLE path. Its documented browser path can load one simple APK fixture (testdata/hello.apk) and run a constrained single-DEX program. This is a much smaller first target than booting a full Android/Linux image.

Upstream:
- Repository: https://github.com/nishal21/NekoDroid
- License: MIT (upstream LICENSE)
- Pinned source revision used for the isolated build workflow: d91dcebae4fbf806c3b94245cea39004fbbf9b72

## Exact current limitations

Upstream documentation explicitly says this is not full Android / ART / AOSP. Current APK HLE limitations include:
- only a single classes.dex;
- no multidex;
- no JNI or native .so libraries;
- no arbitrary Play Store APKs;
- only a small set of Dalvik opcodes and stubbed Android framework calls;
- no full zygote, Binder fidelity or SurfaceFlinger.

The supported fixture is a small hello APK that writes through HLE logging/canvas hooks. It is a proof that the APK/DEX parsing and constrained interpreter path works, not proof that ordinary Android apps will work.

## Hardware fit — hypothesis, not yet measured

NekoDroid's browser build targets wasm32-unknown-unknown. Its current documented path does not advertise a dependency on SIMD or SharedArrayBuffer, so it is a promising candidate for the tested browser where baseline WebAssembly works but SIMD and SharedArrayBuffer are unavailable.

This does not establish runtime performance or compatibility on the user's Pentium T3200 / 4 GB / Windows 10 32-bit device. The Rust/WebAssembly build is performed on GitHub's hosted Linux runner, not on the user's 32-bit Windows installation. The produced WebAssembly still needs to run inside the user's browser and memory limits.

## Isolated build gate

.github/workflows/nekodroid-proof.yml checks out the pinned upstream revision, runs upstream Rust unit tests, builds its WebAssembly/browser bundle, and stores the output as a short-lived GitHub Actions artifact.

This workflow does not copy upstream source into the EHE application, publish the runtime to GitHub Pages, or upload user APKs. It is an isolated compatibility/build check. No integration is approved until the build succeeds, the generated browser bundle is inspected, and the hello APK is run on the target browser.

## Next validation sequence

1. Confirm the pinned upstream tests and WebAssembly build succeed in CI.
2. Inspect generated bundle size and whether the built app requests cross-origin isolation, SharedArrayBuffer, SIMD or other unavailable features.
3. If compatible, publish a separate experimental route with clear limitations and MIT notices.
4. Test the upstream hello APK in the user's browser.
5. Only then decide whether to invest in extending the Dalvik HLE path or evaluate a more complete runtime.

## Alternative: WineDroid

WineDroid also has a browser interpreter and DEX/framework compatibility layer, but is very early and its browser build does not support Android native .so libraries or its desktop Cranelift JIT. Its upstream license is GPL-3.0-only, which imposes source-sharing obligations on distributed modified versions. It remains a secondary candidate rather than the first integration target.
