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
