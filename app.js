(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  // Minimal valid WASM module: function returns v128.const (SIMD).
  const simdModule = new Uint8Array([
    0x00,0x61,0x73,0x6d,0x01,0x00,0x00,0x00,
    0x01,0x05,0x01,0x60,0x00,0x01,0x7b,
    0x03,0x02,0x01,0x00,
    0x0a,0x16,0x01,0x14,0x00,0xfd,0x0c,
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x0b
  ]);
  const checks = [
    ["WebAssembly", () => typeof WebAssembly === "object", "أساسي لتشغيل محرك WASM"],
    ["WebAssembly SIMD", () => { try { return typeof WebAssembly === "object" && WebAssembly.validate(simdModule); } catch (_) { return false; } }, "تسريع اختياري؛ عدم توفره لا يمنع تشغيل WASM الأساسي"],
    ["Web Workers", () => typeof Worker !== "undefined", "لتنفيذ المهام بعيداً عن واجهة المستخدم"],
    ["WebGL 2", () => { const c=document.createElement("canvas"); return !!c.getContext("webgl2"); }, "مهم للرسوميات؛ توفره لا يضمن سرعة البطاقة"],
    ["IndexedDB", () => "indexedDB" in window, "للتخزين المحلي"],
    ["File API", () => typeof File !== "undefined" && typeof FileReader !== "undefined", "لقراءة APK محلياً"],
    ["SharedArrayBuffer", () => typeof SharedArrayBuffer !== "undefined" && window.crossOriginIsolated === true, "مطلوب لبعض أوضاع تعدد الخيوط فقط؛ ليس شرطاً لتشغيل WASM الأساسي"],
    ["Secure context", () => window.isSecureContext, "HTTPS أو localhost مطلوب لبعض الميزات"]
  ];
  function runChecks() {
    const root=$("#checks");
    root.innerHTML="";
    checks.forEach(([name,test,description]) => {
      let ok=false;
      try { ok=!!test(); } catch (_) { ok=false; }
      const card=document.createElement("article");
      card.className="check-card";
      const dot=document.createElement("span"); dot.className="dot "+(ok?"good":"bad");
      const body=document.createElement("div");
      const title=document.createElement("b"); title.textContent=name;
      const p=document.createElement("p"); p.textContent=(ok?"متاح — ":"غير متاح — ")+description;
      body.append(title,p); card.append(dot,body); root.append(card);
    });
    const memory = navigator.deviceMemory ? navigator.deviceMemory+" GB تقريباً (تقدير المتصفح)" : "غير متاح من هذا المتصفح";
    const cores = navigator.hardwareConcurrency ? navigator.hardwareConcurrency+" نواة منطقية (تقرير المتصفح)" : "غير متاح";
    const info=document.createElement("article"); info.className="check-card";
    const dot=document.createElement("span"); dot.className="dot pending";
    const body=document.createElement("div"); const title=document.createElement("b"); title.textContent="معلومات الجهاز التي يتيحها المتصفح";
    const p=document.createElement("p"); p.textContent="الذاكرة: "+memory+" · المعالجات: "+cores+". لا يمكن استنتاج 32/64-bit النظام بدقة من JavaScript.";
    body.append(title,p); info.append(dot,body); root.append(info);
    $("#checked-at").textContent="آخر فحص: "+new Date().toLocaleTimeString("ar");
  }
  $("#check-btn").addEventListener("click",runChecks);

  $("#wasm-test-btn").addEventListener("click", async () => {
    const output=$("#wasm-test-result");
    const button=$("#wasm-test-btn");
    button.disabled=true;
    output.textContent="جارٍ اختبار WebAssembly الأساسي والذاكرة المحدودة...";
    const started=performance.now();
    try {
      // Minimal baseline WebAssembly module: exported main() returns 42.
      // It deliberately uses no SIMD, threads, imports or shared memory.
      const bytes=new Uint8Array([
        0x00,0x61,0x73,0x6d,0x01,0x00,0x00,0x00,
        0x01,0x05,0x01,0x60,0x00,0x01,0x7f,
        0x03,0x02,0x01,0x00,
        0x07,0x08,0x01,0x04,0x6d,0x61,0x69,0x6e,0x00,0x00,
        0x0a,0x06,0x01,0x04,0x00,0x41,0x2a,0x0b
      ]);
      const result=await WebAssembly.instantiate(bytes);
      const answer=result.instance.exports.main();
      if(answer!==42) throw new Error("نتيجة تنفيذ الوحدة غير متوقعة");
      const memory=new WebAssembly.Memory({initial:16,maximum:64});
      const view=new Uint8Array(memory.buffer);
      for(let i=0;i<view.length;i+=4096) view[i]=(i/4096)&255;
      const memoryOk=memory.buffer.byteLength===1024*1024 && view[4096]===1;
      let checksum=0;
      for(let i=0;i<100000;i++) checksum+=result.instance.exports.main();
      const elapsed=(performance.now()-started).toFixed(1);
      output.textContent="نجح اختبار WebAssembly الأساسي. تنفيذ الدالة: "+answer+"؛ الذاكرة الابتدائية: 1 MB؛ الحد الأقصى المسموح: 4 MB؛ اختبار الذاكرة: "+(memoryOk?"ناجح":"غير ناجح")+"؛ 100 ألف استدعاء: "+elapsed+" ms؛ checksum: "+checksum+". هذا يثبت تشغيل WASM الأساسي فقط، ولا يثبت تشغيل Android أو APK.";
    } catch(error) {
      output.textContent="فشل اختبار WebAssembly الأساسي: "+(error && error.message ? error.message : String(error));
    } finally {
      button.disabled=false;
    }
  });
  $("#apk-file").addEventListener("change", async (event) => {
    const file=event.target.files && event.target.files[0];
    const output=$("#apk-result");
    if(!file){ output.textContent="لم يتم اختيار ملف."; return; }
    const size=(file.size/1024/1024).toFixed(2);
    if(!file.name.toLowerCase().endsWith(".apk")) {
      output.textContent="الملف المحدد ليس بامتداد APK.";
      return;
    }
    try {
      const header=new Uint8Array(await file.slice(0,4).arrayBuffer());
      const zip=header.length===4 && header[0]===0x50 && header[1]===0x4b && header[2]===0x03 && header[3]===0x04;
      output.textContent="الاسم: "+file.name+" · الحجم: "+size+" MB · ترويسة ZIP: "+(zip?"تبدو صحيحة":"غير مطابقة لترويسة ZIP المعتادة")+". لم يتم رفع الملف. هذا فحص أولي فقط ولا يعني أن التطبيق قابل للتشغيل.";
    } catch (_) { output.textContent="تعذرت قراءة الملف محلياً."; }
  });
  runChecks();
})();