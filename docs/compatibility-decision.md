# EHE Android Lite — compatibility decision

Updated: 2026-12-31

## Confirmed target

- CPU: Intel Pentium Dual-Core T3200, 2 cores, 2.00 GHz.
- Installed OS: Windows 10 32-bit (System Type: x86-based PC).
- Installed RAM: 4 GB (browser estimate reported about 2 GB).
- Graphics: Mobile Intel 4 Series integrated graphics.
- Browser diagnostics: WebAssembly, Web Workers, WebGL 2, IndexedDB, File API and secure context available; SIMD and SharedArrayBuffer unavailable.

The T3200 is an Intel 64-capable processor with older SSE-family support, but that does not change the fact that the installed Windows is 32-bit. The browser's SIMD result is a capability result for the browser/runtime on this machine; it must be treated as unavailable for this project. SharedArrayBuffer is also unavailable, so the first proof of concept must not depend on shared-memory threading.

## What this means

1. A normal Android emulator/VM is not a sensible target: the CPU is old, virtualization acceleration is unavailable on this processor, and memory is limited.
2. A browser WebAssembly runtime remains technically possible because baseline WebAssembly works.
3. The runtime must have a non-SIMD build, run without SharedArrayBuffer, avoid large preallocated heaps, and be tested on this exact browser.
4. WebGL 2 availability does not guarantee usable 3D performance on the legacy GPU.
5. Passing browser feature checks does not prove APK compatibility. A real APK launch test is mandatory.

## Candidate decision

### TinyDroid

TinyDroid is the closest architectural match because it is an Android compatibility layer rather than a full virtual machine and it documents a browser/WebAssembly build. However:

- Its browser build is documented as slower and without a JIT.
- Its documented build environment targets Linux x86-64 and recommends at least 8 GB RAM and 5 GB disk for building.
- Its limitations include no 32-bit Android native libraries and no Google Play services.
- Its PolyForm Noncommercial 1.0.0 license allows personal/noncommercial use and individual developers working alone under stated conditions, but requires a paid license if TinyDroid becomes a feature/part of another product or is used by a company.

Decision: do not bundle or publish TinyDroid as an EHE Android Lite feature until the licensing question is resolved in writing. A private technical evaluation may be considered separately, but no upstream code or binary is copied into this repository now.

### WasmDroid

WasmDroid has a more permissive MIT license, but its Android system image and resource expectations are too large for this target. It is not selected for the first proof of concept.

### Legacy x86 Android images / v86

These can provide an old Android environment, but the Android versions are too old for broad modern APK compatibility and emulation performance is likely poor on this CPU. Not selected as the primary route.

## Next milestone

Build a small, independent WebAssembly compatibility test page/module that:

- uses baseline WebAssembly only (no SIMD);
- does not require SharedArrayBuffer or threads;
- starts with a conservative memory ceiling;
- reports startup time and memory allocation success;
- does not upload APKs;
- does not claim to run APKs until an actual Android runtime is integrated and a test APK launches successfully.

Only after that proof succeeds should we choose an Android runtime and add APK installation/execution. No paid service, paid fallback, or unexpected credit use is permitted.
