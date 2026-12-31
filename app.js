(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const checks = [
    ["WebAssembly", () => typeof WebAssembly === "object", "أساسي لتشغيل محرك WASM"],
    ["WebAssembly SIMD", () => { try { return WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123])); } catch (_) { return false; } }, "قد يحسّن أداء بعض المحركات"],
    ["Web Workers", () => typeof Worker !== "undefined", "لتنفيذ المهام بعيداً عن واجهة المستخدم"],
    ["WebGL 2", () => { const c=document.createElement("canvas"); return !!(c.getContext("webgl2")); }, "مهم للرسوميات؛ قد لا تدعمه البطاقة القديمة"],
    ["IndexedDB", () => "indexedDB" in window, "للتخزين المحلي"],
    ["File API", () => typeof File !== "undefined" && typeof FileReader !== "undefined", "لقراءة APK محلياً"],
    ["SharedArrayBuffer", () => typeof SharedArrayBuffer !== "undefined", "يتطلب غالباً إعدادات عزل أمني خاصة"],
    ["Secure context", () => window.isSecureContext, "HTTPS أو localhost مطلوب لبعض الميزات"]
  ];
  function runChecks() {
    const root=$("#checks");
    root.innerHTML="";
    checks.forEach(([name,test,description]) => {
      let ok=false, detail=description;
      try { ok=!!test(); } catch (_) { ok=false; }
      const card=document.createElement("article");
      card.className="check-card";
      const dot=document.createElement("span"); dot.className="dot "+(ok?"good":"bad");
      const body=document.createElement("div");
      const title=document.createElement("b"); title.textContent=name;
      const p=document.createElement("p"); p.textContent=(ok?"متاح — ":"غير متاح — ")+detail;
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