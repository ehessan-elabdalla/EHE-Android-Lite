from pathlib import Path
import re

root = Path("nekodroid-src")

# Replace the one-String bridge with a synchronous, typed, multi-argument dispatcher.
lib = root / "src/lib.rs"
src = lib.read_text(encoding="utf-8")
pattern = r"/// Invoke a one-String-argument method exposed by Android WebView's JavaScript interface\.\n.*?\n(?=fn apk_act\()"
replacement = r'''
/// Decode one encodeURIComponent component without requiring another crate.
fn neko_decode_component(input: &str) -> String {
    let bytes = input.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'%' && i + 2 < bytes.len() {
            if let Ok(hex) = u8::from_str_radix(&input[i + 1..i + 3], 16) {
                out.push(hex);
                i += 3;
                continue;
            }
        }
        out.push(bytes[i]);
        i += 1;
    }
    String::from_utf8_lossy(&out).into_owned()
}

/// Synchronously invoke a JavaScript-interface method with String/int/boolean arguments.
/// args is a pipe-separated sequence: S<encoded-string>, I<number>, Z<0|1>.
/// Return values are tagged S<string>, Z<boolean>, or V<void>.
#[wasm_bindgen]
pub fn apk_webview_call(bridge_name: &str, method: &str, args_encoded: &str) -> String {
    APK_RT.with(|cell| {
        let mut borrow = cell.borrow_mut();
        let Some(rt) = borrow.as_mut() else { return "V".to_string(); };
        let mut target = 0u32;
        for handle in 1..rt.vm.heap.len() as u32 {
            let Some(view) = rt.vm.heap.view(handle) else { continue; };
            if view.html.is_empty() { continue; }
            let name_handle = rt.vm.heap.field(handle, "$jsName") as u32;
            if rt.vm.heap.str(name_handle).as_deref() == Some(bridge_name) {
                target = rt.vm.heap.field(handle, "$jsObj") as u32;
                if target != 0 { break; }
            }
        }
        if target == 0 { return "V".to_string(); }

        let mut values: Vec<(char, String)> = Vec::new();
        if !args_encoded.is_empty() {
            for item in args_encoded.split('|') {
                let Some(tag) = item.chars().next() else { continue; };
                let raw = &item[tag.len_utf8()..];
                if !matches!(tag, 'S' | 'I' | 'Z') { return "V".to_string(); }
                values.push((tag, if tag == 'S' { neko_decode_component(raw) } else { raw.to_string() }));
            }
        }

        let mut params = String::new();
        let mut args: Vec<u32> = Vec::new();
        for (tag, value) in values {
            match tag {
                'S' => {
                    params.push_str("Ljava/lang/String;");
                    args.push(rt.vm.heap.new_str(&value));
                }
                'I' => {
                    params.push('I');
                    let Ok(number) = value.parse::<i32>() else { return "V".to_string(); };
                    args.push(number as u32);
                }
                'Z' => {
                    params.push('Z');
                    args.push(if value == "1" || value == "true" { 1 } else { 0 });
                }
                _ => return "V".to_string(),
            }
        }

        let key_string = format!("{method}({params})Ljava/lang/String;");
        let key_boolean = format!("{method}({params})Z");
        let key_void = format!("{method}({params})V");
        let (key, return_kind) = if rt.vm.has_app_method(target, &key_string) {
            (key_string, 'S')
        } else if rt.vm.has_app_method(target, &key_boolean) {
            (key_boolean, 'Z')
        } else if rt.vm.has_app_method(target, &key_void) {
            (key_void, 'V')
        } else {
            rt.vm.fw.log('W', "WebView", &format!("Bridge method not found: {method}({params})"));
            return "V".to_string();
        };

        match rt.vm.call_virtual(target, &key, &args) {
            Ok(value) => match return_kind {
                'S' => {
                    let result = rt.vm.heap.str(value as u32).map(|s| s.to_string()).unwrap_or_default();
                    format!("S{result}")
                }
                'Z' => if value != 0 { "Ztrue".to_string() } else { "Zfalse".to_string() },
                _ => "V".to_string(),
            },
            Err(flow) => {
                let message = apkrt::native::fatal_from(&mut rt.vm, flow);
                rt.vm.fw.log('E', "WebView", &message);
                "V".to_string()
            }
        }
    })
}

'''
src, count = re.subn(pattern, replacement, src, count=1, flags=re.S)
assert count == 1, "could not locate previous WebView bridge export"
lib.write_text(src, encoding="utf-8")

# Make the iframe proxy call the parent synchronously so Java methods that return
# String/boolean keep Android WebView's synchronous JavaScript-interface semantics.
widgets = root / "src/apkrt/widgets.rs"
src = widgets.read_text(encoding="utf-8")
old = r'''              let sequence = 0;
              const pending = new Map();
              window.addEventListener('message', function(event){{
                const data = event.data;
                if (!data || data.type !== 'neko-bridge-result' || !pending.has(data.id)) return;
                const done = pending.get(data.id);
                pending.delete(data.id);
                done(data.result);
              }});
              window[bridgeName] = new Proxy({{}}, {{
                get: function(_target, method){{
                  if (typeof method !== 'string') return undefined;
                  return function(value){{
                    return new Promise(function(resolve){{
                      const id = ++sequence;
                      pending.set(id, resolve);
                      window.parent.postMessage({{
                        type:'neko-bridge-call', id:id, bridge:bridgeName,
                        method:method, argument:String(value == null ? '' : value)
                      }}, '*');
                    }});
                  }};
                }}
              }});'''
new = r'''              function encodeArg(value) {{
                if (typeof value === 'boolean') return 'Z' + (value ? '1' : '0');
                if (typeof value === 'number' && Number.isInteger(value)) return 'I' + String(value);
                return 'S' + encodeURIComponent(value == null ? '' : String(value));
              }}
              window[bridgeName] = new Proxy({{}}, {{
                get: function(_target, method){{
                  if (typeof method !== 'string') return undefined;
                  return function(...args){{
                    const call = window.parent && window.parent.__nekoBridgeCall;
                    if (typeof call !== 'function') throw new Error('Native WebView bridge unavailable');
                    const raw = call(bridgeName, method, args.map(encodeArg).join('|'));
                    if (typeof raw !== 'string' || raw.length === 0) return undefined;
                    if (raw[0] === 'S') return raw.slice(1);
                    if (raw[0] === 'Z') return raw.slice(1) === 'true';
                    return undefined;
                  }};
                }}
              }});'''
assert src.count(old) == 1, "could not locate injected bridge proxy"
src = src.replace(old, new, 1)
widgets.write_text(src, encoding="utf-8")

# Expose the synchronous WASM dispatcher to the same-origin WebView iframe.
ts = root / "src/main.ts"
src = ts.read_text(encoding="utf-8")
needle = "    await init();\n"
assert src.count(needle) == 1
expose = """    await init();
    (window as Window & { __nekoBridgeCall?: (bridge: string, method: string, args: string) => string }).__nekoBridgeCall =
      (bridge: string, method: string, args: string) => {
        const result = apk_webview_call(bridge, method, args);
        // evaluateJavascript may be requested inside the Java bridge call itself.
        // Dispatch it immediately to the originating WebView iframe; waiting for
        // a separate bridge postMessage would deadlock because the bridge is sync.
        const pendingRaw = apk_webview_take_evaluation();
        if (pendingRaw) {
          try {
            const pending = JSON.parse(pendingRaw) as { view: number; script: string };
            document.querySelectorAll<HTMLIFrameElement>('iframe.apk-web').forEach((frame) => {
              frame.contentWindow?.postMessage({
                type: 'neko-evaluate-js', view: pending.view, script: pending.script
              }, window.location.origin);
            });
          } catch (error) {
            console.error('Invalid evaluateJavascript request:', error);
          }
        }
        return result;
      };
"""
src = src.replace(needle, expose, 1)
ts.write_text(src, encoding="utf-8")
print("Added synchronous typed WebView bridge: multiple String/int/boolean arguments and String/boolean/void results.")
