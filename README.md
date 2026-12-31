# EHE Android Lite

A browser-based Android compatibility laboratory designed to evaluate lightweight Android runtimes on low-resource PCs.

> **Current status:** foundation / capability diagnostics only. This project does not yet execute APK files. Selecting an APK is not the same as running it.

## Goals
- Run in a modern browser without installing a desktop emulator.
- Measure browser capabilities before loading a heavy runtime.
- Prioritize low memory use and graceful failure on older PCs.
- Never silently send APK files to a server or paid service.
- Integrate a real Android runtime only after compatibility and licensing review.

## Current prototype
The first milestone provides:
- Arabic-first responsive interface.
- Browser capability checks (WebAssembly, WebGL2, workers, storage and related features).
- Local APK file selection and basic file metadata inspection. The APK stays in the browser.
- Clear status messages that distinguish inspection from execution.

## Hardware target
Initial target: Windows 10, 32-bit PC, 4 GB RAM and legacy integrated graphics. Actual compatibility depends on the browser build and available address space; the prototype reports browser features but cannot reliably infer the operating system's bitness.

## Target hardware assessment

The currently tested target is an Intel Pentium Dual-Core T3200 (2 cores, 2.00 GHz), Windows 10 32-bit, 4 GB installed RAM, legacy Intel integrated graphics, and a browser reporting about 2 GB of device memory. The processor itself supports Intel 64 and older SSE-family instructions, but not modern AVX-class features; the installed 32-bit Windows environment remains a separate constraint.

The browser reports WebAssembly, Web Workers, WebGL 2, IndexedDB, File API and HTTPS as available. Its SIMD and SharedArrayBuffer checks report unavailable. These are optional acceleration/concurrency capabilities, not proof that basic WebAssembly cannot run. The app now labels them as optional.

This target is too constrained for a conventional full Android virtual machine. The next engineering milestone is a controlled browser-runtime proof of concept, not a promise to run arbitrary APKs. Any candidate must be tested without SIMD, without shared-memory threads, within a conservative memory budget, and with an actual sample APK.

See [the compatibility decision](docs/compatibility-decision.md) for the candidate assessment and licensing constraints.

## Runtime research
Candidate runtimes include TinyDroid WebAssembly and WasmDroid. They differ in architecture, memory requirements and licensing. No runtime is bundled at this stage. TinyDroid's non-commercial license needs careful review before any redistribution or integration into a public EHE product; WasmDroid's MIT license is more permissive, but its memory footprint may be unsuitable for this target.

## Run locally
Serve this folder over HTTP (or publish it using GitHub Pages), then open `index.html`. Some browser APIs require a secure context (HTTPS or localhost).

## Roadmap
1. Browser and device capability diagnostics.
2. Benchmark a real WebAssembly runtime on the target browser.
3. Decide runtime based on APK compatibility, memory use and license.
4. Add actual APK installation/execution only when the selected runtime supports it.
5. Add persistence and GitHub Pages deployment.

## Privacy
APK selection is processed locally in the page. This prototype does not upload selected files.
