from pathlib import Path
import re

rust = Path("nekodroid-src/src/lib.rs")
src = rust.read_text(encoding="utf-8")
marker = "fn apk_act(f: impl FnOnce(&mut apkrt::Session) -> Result<(), String>) -> String {"
assert src.count(marker) == 1
bridge = r'''
fn pref_hex(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes { out.push(HEX[(b >> 4) as usize] as char); out.push(HEX[(b & 15) as usize] as char); }
    out
}
fn pref_unhex(value: &str) -> Option<String> {
    if value.len() % 2 != 0 { return None; }
    let bytes = value.as_bytes();
    let mut out = Vec::with_capacity(bytes.len() / 2);
    for pair in bytes.chunks_exact(2) {
        let digit = |b: u8| -> Option<u8> { match b { b'0'..=b'9' => Some(b-b'0'), b'a'..=b'f' => Some(b-b'a'+10), b'A'..=b'F' => Some(b-b'A'+10), _ => None } };
        out.push((digit(pair[0])? << 4) | digit(pair[1])?);
    }
    String::from_utf8(out).ok()
}
#[wasm_bindgen]
pub fn apk_prefs_export() -> String {
    APK_RT.with(|cell| {
        let borrow = cell.borrow();
        let Some(rt) = borrow.as_ref() else { return String::new(); };
        let mut rows = Vec::new();
        for (file, entries) in &rt.vm.fw.prefs {
            for (key, value) in entries {
                let (kind, data) = match value {
                    apkrt::framework::PrefVal::I(v) => ("i", v.to_string()),
                    apkrt::framework::PrefVal::L(v) => ("l", v.to_string()),
                    apkrt::framework::PrefVal::F(v) => ("f", v.to_bits().to_string()),
                    apkrt::framework::PrefVal::B(v) => ("b", if *v { "1".into() } else { "0".into() }),
                    apkrt::framework::PrefVal::S(v) => ("s", pref_hex(v.as_bytes())),
                };
                rows.push(format!("{}:{}:{}:{}", pref_hex(file.as_bytes()), pref_hex(key.as_bytes()), kind, data));
            }
        }
        rows.sort();
        rows.join("\n")
    })
}
#[wasm_bindgen]
pub fn apk_prefs_import(snapshot: &str) -> bool {
    APK_RT.with(|cell| {
        let mut borrow = cell.borrow_mut();
        let Some(rt) = borrow.as_mut() else { return false; };
        let mut restored = std::collections::HashMap::new();
        for line in snapshot.lines().filter(|line| !line.is_empty()) {
            let mut parts = line.splitn(4, ':');
            let (Some(file_hex), Some(key_hex), Some(kind), Some(data)) = (parts.next(), parts.next(), parts.next(), parts.next()) else { return false; };
            let (Some(file), Some(key)) = (pref_unhex(file_hex), pref_unhex(key_hex)) else { return false; };
            let value = match kind {
                "i" => match data.parse::<i32>() { Ok(v) => apkrt::framework::PrefVal::I(v), Err(_) => return false },
                "l" => match data.parse::<i64>() { Ok(v) => apkrt::framework::PrefVal::L(v), Err(_) => return false },
                "f" => match data.parse::<u32>() { Ok(v) => apkrt::framework::PrefVal::F(f32::from_bits(v)), Err(_) => return false },
                "b" => match data { "1" => apkrt::framework::PrefVal::B(true), "0" => apkrt::framework::PrefVal::B(false), _ => return false },
                "s" => match pref_unhex(data) { Some(v) => apkrt::framework::PrefVal::S(v), None => return false },
                _ => return false,
            };
            restored.entry(file).or_insert_with(Vec::new).push((key, value));
        }
        rt.vm.fw.prefs = restored;
        rt.vm.fw.prefs_dirty = false;
        true
    })
}
'''
src = src.replace(marker, bridge + marker)
rust.write_text(src, encoding="utf-8")

ts = Path("nekodroid-src/src/main.ts")
js = ts.read_text(encoding="utf-8")
assert "  apk_files,\n" in js
js = js.replace("  apk_files,\n", "  apk_files,\n  apk_prefs_export,\n  apk_prefs_import,\n", 1)
helper_marker = "const MAX_UPLOAD_BYTES = 512 * 1024 * 1024;"
assert js.count(helper_marker) == 1
helpers = r'''
const PREFS_DB_NAME = 'ehe-android-lite';
const PREFS_STORE_NAME = 'android-shared-preferences';
let prefsDbPromise: Promise<IDBDatabase> | null = null;
const openPrefsDb = (): Promise<IDBDatabase> => {
  if (prefsDbPromise) return prefsDbPromise;
  prefsDbPromise = new Promise((resolve, reject) => {
    const request = indexedDB.open(PREFS_DB_NAME, 1);
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(PREFS_STORE_NAME)) db.createObjectStore(PREFS_STORE_NAME);
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error ?? new Error('IndexedDB open failed'));
    request.onblocked = () => reject(new Error('IndexedDB upgrade blocked'));
  });
  return prefsDbPromise;
};
const readSavedPrefs = async (packageName: string): Promise<string> => {
  const db = await openPrefsDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(PREFS_STORE_NAME, 'readonly');
    const request = tx.objectStore(PREFS_STORE_NAME).get(packageName);
    request.onsuccess = () => resolve(typeof request.result === 'string' ? request.result : '');
    request.onerror = () => reject(request.error ?? new Error('IndexedDB read failed'));
  });
};
const writeSavedPrefs = async (packageName: string, snapshot: string): Promise<void> => {
  const db = await openPrefsDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(PREFS_STORE_NAME, 'readwrite');
    tx.objectStore(PREFS_STORE_NAME).put(snapshot, packageName);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error ?? new Error('IndexedDB write failed'));
    tx.onabort = () => reject(tx.error ?? new Error('IndexedDB write aborted'));
  });
};
'''
js = js.replace(helper_marker, helper_marker + "\n\n" + helpers, 1)
paint_marker = "    const paint = (raw: string) => {"
assert js.count(paint_marker) == 1
js = js.replace(paint_marker, "    let lastPrefsSnapshot = '';\n\n" + paint_marker, 1)
paint_end = "      syncBim();\n    };\n\n    const refresh ="
assert js.count(paint_end) == 1
paint_replacement = """      syncBim();
    };

    const persistPrefs = async () => {
      try {
        const packageName = (JSON.parse(get_apk_info()) as { package?: string }).package;
        const snapshot = apk_prefs_export();
        if (packageName && snapshot !== lastPrefsSnapshot) {
          await writeSavedPrefs(packageName, snapshot);
          lastPrefsSnapshot = snapshot;
          addLog('SharedPreferences saved locally.', 'success');
        }
      } catch (e) {
        addLog('SharedPreferences save failed: ' + String(e), 'system');
      }
    };

    const refresh ="""
js = js.replace(paint_end, paint_replacement, 1)
refresh_pattern = r"    const refresh = \(fn: \(\) => string\) => \{\s*try \{\s*paint\(fn\(\)\);\s*\} catch \(e\) \{\s*addLog\(`APK event error: \$\{e\}`, 'system'\);\s*\}\s*\};"
refresh_new = """    const refresh = async (fn: () => string) => {
      try {
        paint(fn());
        await persistPrefs();
      } catch (e) {
        addLog(String(e), 'system');
      }
    };"""
js, refresh_count = re.subn(refresh_pattern, refresh_new, js, count=1)
assert refresh_count == 1, "refresh implementation changed"

edit_old = "        input.addEventListener('input', () => apk_input(n.h, input.value));"
edit_new = """        input.addEventListener('input', () => {
          apk_input(n.h, input.value);
          void persistPrefs();
        });"""
assert js.count(edit_old) == 1, "APK text input listener changed"
js = js.replace(edit_old, edit_new, 1)

pattern = r"    const openApk = \(bytes: Uint8Array, name: string\) => \{.*?\n    \};"
replacement = """    const openApk = async (bytes: Uint8Array, name: string) => {
      bim?.stop();
      bim = null;
      assetUrls.forEach((url) => URL.revokeObjectURL(url));
      assetUrls.clear();
      hostedHtml = '';
      hostedPage = '';
      if (!load_apk(bytes)) {
        addLog('Could not read ' + name, 'system');
        return;
      }
      const info = JSON.parse(get_apk_info()) as { package?: string };
      if (info.package) {
        try {
          const saved = await readSavedPrefs(info.package);
          if (saved && !apk_prefs_import(saved)) addLog('Saved SharedPreferences snapshot was invalid.', 'system');
        } catch (e) {
          addLog(String(e), 'system');
        }
      }
      lastPrefsSnapshot = apk_prefs_export();
      addLog(name + ': ' + get_apk_info(), 'info');
      const launched = launch_apk();
      try {
        run_dalvik_batch(1);
      } catch (e) {
        addLog(String(e), 'system');
      }
      paint(apk_ui());
      await persistPrefs();
      addLog(launched ? 'Running ' + name : 'Launch failed for ' + name, launched ? 'success' : 'system');
    };"""
js, count = re.subn(pattern, replacement, js, count=1, flags=re.S)
assert count == 1, "openApk implementation changed"
old_reader = "reader.onload = () => openApk(new Uint8Array(reader.result as ArrayBuffer), file.name);"
assert old_reader in js
js = js.replace(old_reader, "reader.onload = () => { void openApk(new Uint8Array(reader.result as ArrayBuffer), file.name); };", 1)
ts.write_text(js, encoding="utf-8")
print("Added IndexedDB-backed Android SharedPreferences bridge.")
