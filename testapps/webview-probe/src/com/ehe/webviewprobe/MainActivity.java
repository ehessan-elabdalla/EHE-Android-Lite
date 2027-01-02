package com.ehe.webviewprobe;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebSettings;
import android.webkit.ValueCallback;
import android.widget.LinearLayout;
import android.widget.TextView;

public class MainActivity extends Activity {
    private WebView web;
    private TextView callbackStatus;

    public final class Bridge {
        @JavascriptInterface
        public String echo(String value) {
            return "JAVA:" + value;
        }

        @JavascriptInterface
        public String typedArguments(String label, int count, boolean enabled) {
            return label + "|" + count + "|" + enabled;
        }

        @JavascriptInterface
        public boolean isPositive(int value) {
            return value > 0;
        }

        @JavascriptInterface
        public String callbackFromJava(String callbackName) {
            web.evaluateJavascript("window." + callbackName + "('CALLBACK_OK')", null);
            return "JAVA_METHOD_ENTERED";
        }

        @JavascriptInterface
        public void evaluateFromJava() {
            web.evaluateJavascript(
                "document.getElementById('heading').textContent='Java evaluated JavaScript';" +
                "document.getElementById('status').textContent='Java → JavaScript executed';" +
                "'JS_RESULT_OK';",
                new ValueCallback<String>() {
                    @Override
                    public void onReceiveValue(String value) {
                        callbackStatus.setText("ValueCallback received: " + value);
                    }
                }
            );
        }
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);

        callbackStatus = new TextView(this);
        callbackStatus.setText("ValueCallback: waiting for test");
        root.addView(callbackStatus);

        web = new WebView(this);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        web.addJavascriptInterface(new Bridge(), "EHEBridge");
        String html = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            + "<body style='font-family:sans-serif;padding:20px;background:#f4f7fb'>"
            + "<h2 id='heading'>EHE WebView OK</h2>"
            + "<p id='status'>Local HTML loaded inside Android WebView.</p>"
            + "<button style='display:block;margin:6px 0;padding:8px;font-weight:bold' onclick='runTypedBridge()'>TEST 1: Typed multi-argument bridge</button>"
            + "<button style='display:block;margin:6px 0;padding:8px' onclick=\"document.getElementById('heading').textContent='Callback button clicked';document.getElementById('status').textContent='STAGE 1: BUTTON_CLICKED';try{runCallbackBridge();}catch(e){document.getElementById('status').textContent='CLICK HANDLER ERROR: '+String(e);}\">TEST 2: Java async callback → JavaScript</button>"
            + "<button style='display:block;margin:6px 0' onclick='runBridge()'>Test JavaScript → Java</button>"
            + "<button style='display:block;margin:6px 0' onclick='EHEBridge.evaluateFromJava()'>Test Java → JavaScript + ValueCallback</button>"
            + "<script>function runBridge(){"
            + "try{var value=EHEBridge.echo('bridge works');"
            + "document.getElementById('heading').textContent='Java bridge passed';"
            + "document.getElementById('status').textContent=value;"
            + "}catch(error){document.getElementById('status').textContent='Bridge error: '+error;}}"
            + "function runTypedBridge(){try{"
            + "var value=EHEBridge.typedArguments('Arabic UTF-8 ✓',42,true);"
            + "var positive=EHEBridge.isPositive(7);"
            + "document.getElementById('heading').textContent=(value==='Arabic UTF-8 ✓|42|true' && positive)?'Typed bridge passed':'Typed bridge failed';"
            + "document.getElementById('status').textContent=value+'; boolean='+positive;"
            + "}catch(error){document.getElementById('status').textContent='Typed bridge error: '+error;}}"
            + "function runCallbackBridge(){"
            + "document.getElementById('heading').textContent='Callback test started';"
            + "document.getElementById('status').textContent='STAGE 1: BUTTON_CLICKED';"
            + "try{"
            + "window.onNativeCallback=function(value){"
            + "document.getElementById('heading').textContent=value==='CALLBACK_OK'?'Async callback passed':'Async callback failed';"
            + "document.getElementById('status').textContent='STAGE 3: Java callback returned: '+value;};"
            + "document.getElementById('status').textContent='STAGE 1: BUTTON_CLICKED; calling Java...';"
            + "var queued=EHEBridge.callbackFromJava('onNativeCallback');"
            + "document.getElementById('status').textContent='STAGE 2: JAVA_METHOD_ENTERED ('+queued+'); waiting for callback...';"
            + "}catch(error){document.getElementById('heading').textContent='Callback bridge error';"
            + "document.getElementById('status').textContent='ERROR: '+String(error);}}"

            + "</script></body></html>";
        web.loadData(html, "text/html", "UTF-8");
        root.addView(web, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(root);
    }
}
