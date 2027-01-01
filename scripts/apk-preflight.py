#!/usr/bin/env python3
"""Dependency-free static compatibility preflight for APK files."""
from __future__ import annotations
import argparse
import re
import sys
import zipfile
from pathlib import Path

def dex_strings(data: bytes) -> set[str]:
    # Conservative printable-string scan; not a complete DEX parser.
    return {m.group().decode("ascii", "ignore") for m in re.finditer(rb"[\x20-\x7e]{4,}", data)}

def inspect(path: Path) -> int:
    try:
        with zipfile.ZipFile(path) as apk:
            names = apk.namelist()
            dex_files = sorted(n for n in names if re.fullmatch(r"classes(?:\d+)?\.dex", n))
            native = sorted(n for n in names if n.startswith("lib/") and n.endswith(".so"))
            assets = sorted(n for n in names if n.startswith("assets/"))
            all_strings: set[str] = set()
            for dex in dex_files:
                all_strings.update(dex_strings(apk.read(dex)))
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"ERROR: cannot read APK: {exc}", file=sys.stderr)
        return 2

    groups = {
        "WebView / JavaScript bridge": ("Landroid/webkit/WebView;", "addJavascriptInterface", "evaluateJavascript"),
        "background services": ("Landroid/app/Service;", "startService", "startForegroundService"),
        "receivers / boot events": ("Landroid/content/BroadcastReceiver;", "BOOT_COMPLETED", "registerReceiver"),
        "alarms / exact scheduling": ("Landroid/app/AlarmManager;", "setExact", "setExactAndAllowWhileIdle"),
        "audio playback": ("Landroid/media/MediaPlayer;", "MediaPlayer", "playAudioNow"),
        "speech recognition": ("Landroid/speech/SpeechRecognizer;", "createSpeechRecognizer"),
        "location": ("Landroid/location/LocationManager;", "getLastKnownLocation"),
        "file / download access": ("Landroid/app/DownloadManager;", "ACTION_DOWNLOAD_COMPLETE"),
    }
    print(f"APK: {path.name}")
    print(f"Size: {path.stat().st_size} bytes")
    print(f"DEX files ({len(dex_files)}): {', '.join(dex_files) if dex_files else 'none'}")
    print(f"Native libraries ({len(native)}): {', '.join(native) if native else 'none'}")
    print(f"Assets: {len(assets)}")
    print("Feature signals (DEX string scan; presence is not proof of reachability):")
    for label, markers in groups.items():
        found = [m for m in markers if m in all_strings]
        print(f"- {label}: {'DETECTED (' + ', '.join(found) + ')' if found else 'not detected'}")
    print("Important: this preflight does not execute the APK or decode all manifest/resource metadata.")
    return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    raise SystemExit(inspect(args.apk))
