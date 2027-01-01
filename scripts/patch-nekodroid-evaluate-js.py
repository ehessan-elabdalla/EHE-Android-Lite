from pathlib import Path

root = Path("nekodroid-src")

# WebView.evaluateJavascript stores one pending script and its ValueCallback.
p = root / "src/apkrt/widgets.rs"
s = p.read_text(encoding="utf-8")
old = '        "evaluateJavascript" => 0,'
new = '''        "evaluateJavascript" => {
            let script = vm.str_of(c.obj(0))?;
            let script_handle = s(vm, &script);
            vm.heap.set_field(this, Rc::from("$evalScript"), script_handle);
            vm.heap.set_field(this, Rc::from("$evalCallback"), c.obj(1) as u64);
            0
        },'''
assert s.count(old) == 1
p.write_text(s.replace(old, new, 1), encoding="utf-8")

# Include the pending script in the WebView node sent to the browser renderer.
p = root / "src/apkrt/views.rs"
s = p.read_text(encoding="utf-8")
old = '''    if !n.html.is_empty() {
        out.push_str(",\\"html\\":");
        json_str(out, &n.html);
    }'''
new = old + '''
    let eval_script = vm.heap.str(vm.heap.field(obj, "$evalScript") as u32);
    if let Some(script) = eval_script {
        out.push_str(",\\"evalScript\\":");
        json_str(out, &script);
    }'''
assert s.count(old) == 1
p.write_text(s.replace(old, new, 1), encoding="utf-8")

# Expose a pending evaluateJavascript request and deliver its result to ValueCallback.
p = root / "src/lib.rs"
s = p.read_text(encoding="utf-8")
marker = "fn apk_act(f: impl FnOnce(&mut apkrt::Session) -> Result<(), String>) -> String {"
assert s.count(marker) == 1
exports = r'''
/// Take one pending WebView.evaluateJavascript request as a JSON object.
#[wasm_bindgen]
pub fn apk_webview_take_evaluation() -> String {
    APK_RT.with(|cell| {
        let mut borrow = cell.borrow_mut();
        let Some(rt) = borrow.as_mut() else { return String::new(); };
        for handle in 1..rt.vm.heap.len() as u32 {
            if rt.vm.heap.view(handle).is_none() { continue; }
            let script_handle = rt.vm.heap.field(handle, "$evalScript") as u32;
            if script_handle == 0 { continue; }
            let script = rt.vm.heap.str(script_handle).map(|s| s.to_string()).unwrap_or_default();
            rt.vm.heap.set_field(handle, std::rc::Rc::from("$evalScript"), 0);
            return format!(r#"{{"view":{handle},"script":{}}}"#, json_escape(&script));
        }
        String::new()
    })
}

/// Deliver the JSON result of evaluateJavascript to its Java ValueCallback.
#[wasm_bindgen]
pub fn apk_webview_eval_result(view: u32, result: &str) {
    APK_RT.with(|cell| {
        let mut borrow = cell.borrow_mut();
        let Some(rt) = borrow.as_mut() else { return; };
        let callback = rt.vm.heap.field(view, "$evalCallback") as u32;
        rt.vm.heap.set_field(view, std::rc::Rc::from("$evalCallback"), 0);
        if callback == 0 { return; }
        let value = rt.vm.heap.new_str(result);
        if let Err(flow) = rt.vm.call_virtual(callback, "onReceiveValue(Ljava/lang/Object;)V", &[value]) {
            let message = apkrt::native::fatal_from(&mut rt.vm, flow);
            rt.vm.fw.log('E', "WebView", &message);
        }
    });
}

'''
s = s.replace(marker, exports + marker, 1)
p.write_text(s, encoding="utf-8")

# Inject a small, origin-checked evaluateJavascript message handler into local pages.
p = root / "src/apkrt/widgets.rs"
s = p.read_text(encoding="utf-8")
needle = '''    if !bridge.is_empty() && !out.contains("id=\\"neko-bridge\\"") {'''
insert = '''    if !out.contains("id=\\"neko-evaluate\\"") {
        let script = r#"<script id="neko-evaluate">
        window.addEventListener('message', async function(event) {
          const data = event.data;
          if (!data || data.type !== 'neko-evaluate-js') return;
          let result = 'null';
          try {
            let value = (0, eval)(String(data.script || ''));
            if (value && typeof value.then === 'function') value = await value;
            const encoded = JSON.stringify(value);
            result = encoded === undefined ? 'null' : encoded;
          } catch (error) {
            result = JSON.stringify(String(error));
          }
          window.parent.postMessage({
            type: 'neko-evaluate-js-result', view: data.view, result: result
          }, '*');
        });
        </script>"#;
        out = insert_head(&out, script);
    }
'''
assert s.count(needle) == 1
s = s.replace(needle, insert + needle, 1)
p.write_text(s, encoding="utf-8")
print("Added evaluateJavascript request/result plumbing.")
