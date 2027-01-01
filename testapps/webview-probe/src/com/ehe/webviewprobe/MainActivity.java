package com.ehe.webviewprobe;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebSettings;

public class MainActivity extends Activity {
    public final class Bridge {
        @JavascriptInterface
        public String echo(String value) {
            return "JAVA:" + value;
        }
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        WebView web = new WebView(this);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        web.addJavascriptInterface(new Bridge(), "EHEBridge");
        String html = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            + "<body style='font-family:sans-serif;padding:20px;background:#f4f7fb'>"
            + "<h2 id='heading'>EHE WebView OK</h2>"
            + "<p id='status'>Local HTML loaded inside Android WebView.</p>"
            + "<button id='test' onclick='runBridge()'>Test JavaScript ↔ Java</button>"
            + "<script>function runBridge(){"
            + "document.getElementById('status').textContent='Calling Java...';"
            + "EHEBridge.echo('bridge works').then(function(value){"
            + "document.getElementById('heading').textContent='Java bridge passed';"
            + "document.getElementById('status').textContent=value;"
            + "}).catch(function(error){document.getElementById('status').textContent='Bridge error: '+error;});"
            + "}</script></body></html>";
        web.loadData(html, "text/html", "UTF-8");
        setContentView(web);
    }
}
