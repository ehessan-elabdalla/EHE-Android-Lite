from pathlib import Path

root = Path("nekodroid-src")
lib = root / "src/lib.rs"
src = lib.read_text(encoding="utf-8")
marker = "fn apk_act(f: impl FnOnce(&mut apkrt::Session) -> Result<(), String>) -> String {"
assert src.count(marker) == 1
bridge = r'''
/// Invoke a one-String-argument method exposed by Android WebView's JavaScript interface.
#[wasm_bindgen]
pub fn apk_webview_call(bridge_name: &str, method: &str, argument: &str) -> String {
    APK_RT.with(|cell| {
        let mut borrow = cell.borrow_mut();
        let Some(rt) = borrow.as_mut() else { return String::new(); };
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
        if target == 0 { return String::new(); }
        let key_string = format!("{method}(Ljava/lang/String;)Ljava/lang/String;");
        let key_void = format!("{method}(Ljava/lang/String;)V");
        let key_no_args = format!("{method}()V");
        let arg = rt.vm.heap.new_str(argument);
        let result = if rt.vm.has_app_method(target, &key_string) {
            rt.vm.call_virtual(target, &key_string, &[arg])
        } else if rt.vm.has_app_method(target, &key_void) {
            rt.vm.call_virtual(target, &key_void, &[arg])
        } else if rt.vm.has_app_method(target, &key_no_args) {
            rt.vm.call_virtual(target, &key_no_args, &[])
        } else {
            rt.vm.fw.log('W', "WebView", &format!("Bridge method not found: {method}"));
            return String::new();
        };
        match result {
            Ok(value) => rt.vm.heap.str(value as u32).map(|s| s.to_string()).unwrap_or_default(),
            Err(flow) => {
                let message = apkrt::native::fatal_from(&mut rt.vm, flow);
                rt.vm.fw.log('E', "WebView", &message);
                String::new()
            }
        }
    })
}

'''
src = src.replace(marker, bridge + marker, 1)
lib.write_text(src, encoding="utf-8")

widgets = root / "src/apkrt/widgets.rs"
src = widgets.read_text(encoding="utf-8")
old = '''        let script = format!(
            "<script id=\\"neko-bridge\\">window[{bridge:?}]=new Proxy({{}},{{get:function(){{return function(){{return null}}}}}});</script>"
        );'''
new = '''        let script = format!(
            r#"<script id="neko-bridge">
            (function(){{
              const bridgeName = {bridge:?};
              let sequence = 0;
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
              }});
            }})();
            </script>"#
        );'''
assert src.count(old) == 1, "page_shell bridge stub changed"
src = src.replace(old, new, 1)
widgets.write_text(src, encoding="utf-8")

ts = root / "src/main.ts"
src = ts.read_text(encoding="utf-8")
assert "  apk_files,\n" in src
src = src.replace("  apk_files,\n", "  apk_files,\n  apk_webview_call,\n", 1)
needle = "    await init();\n    init_emulator(128);"
handler = '''    await init();
    window.addEventListener('message', (event: MessageEvent) => {
      const data = event.data as { type?: string; id?: number; bridge?: string; method?: string; argument?: string; view?: number; result?: string } | null;
      if (event.origin !== window.location.origin || !data || data.type !== 'neko-bridge-call') return;
      if (!Number.isSafeInteger(data.id) || typeof data.bridge !== 'string' ||
          typeof data.method !== 'string' || typeof data.argument !== 'string') return;
      const result = apk_webview_call(data.bridge, data.method, data.argument);
      (event.source as WindowProxy | null)?.postMessage({
        type: 'neko-bridge-result', id: data.id, result
      }, event.origin);
    });
    init_emulator(128);'''
assert src.count(needle) == 1
src = src.replace(needle, handler, 1)
ts.write_text(src, encoding="utf-8")
print("Patched WebView JavaScript-to-Java bridge.")
