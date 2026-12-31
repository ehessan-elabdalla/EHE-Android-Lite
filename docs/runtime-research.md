# Browser Android runtime research

Last reviewed: 2026-12-31

## Decision constraints

Target hardware is Windows 10 32-bit with 4 GB RAM and legacy Intel integrated graphics. A browser may itself be 32-bit. WebAssembly support alone does not prove that a large Android image can be allocated or that an APK can run.

## Candidate A: TinyDroid WebAssembly

- Upstream: https://github.com/zhinea/tinydroid
- Project description says it runs Android 11 apps in a browser and targets very low memory.
- Browser build is WebAssembly and does not have the same JIT performance as native builds.
- Upstream limitations include no 32-bit native APK libraries, Google Play services, camera or Bluetooth; compatibility is not universal.
- License: PolyForm Noncommercial 1.0.0. Upstream includes required copyright and noncommercial notices. Business use requires a paid license. Do not bundle, redistribute or make it part of a commercial EHE offering without written permission and a license review.
- Build requirements are for the build machine, not the end user's laptop; upstream build instructions require a much stronger Linux build environment. CI could be used to compile, but that does not remove the runtime limitations or license obligations.

## Candidate B: WasmDroid

- Upstream: https://github.com/Aditya1404Sal/wasmdroid
- License: MIT.
- Uses a Linux kernel and Android images in WebAssembly; supports modern Android versions and APK installation.
- Upstream describes Android 17 Lite as approximately 1.5 GB for Android alone, at 480p and 4 CPUs. That is not a safe baseline for a 4 GB Windows 32-bit PC/browser.
- This project is a stronger licensing candidate but a weak initial hardware fit.

## Current engineering decision

Do not embed either runtime yet. First publish and run browser diagnostics on the actual target browser. Then run a controlled memory and feature test. If the browser is 32-bit or cannot reserve sufficient WebAssembly memory, stop rather than attempting to load a multi-gigabyte Android image.

TinyDroid is the most promising low-memory technical experiment, but it must remain a clearly separated, noncommercial evaluation until its license is resolved for the intended use. WasmDroid remains an MIT-licensed alternative for higher-memory systems.

## What this project currently does

The EHE prototype checks browser APIs and inspects an APK's ZIP signature locally. It does not parse package metadata, install an APK, boot Android, or execute application code. Those features require a real runtime integration.
