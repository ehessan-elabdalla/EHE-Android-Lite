package com.ehe.webviewprobe;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebSettings;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        WebView web = new WebView(this);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        String html = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            + "<body style='font-family:sans-serif;padding:20px;background:#f4f7fb'>"
            + "<h2 id='heading'>EHE WebView OK</h2>"
            + "<p id='status'>Local HTML loaded inside Android WebView.</p>"
            + "<button onclick=\"document.getElementById('status').textContent='JavaScript interaction OK';"
            + "document.getElementById('heading').textContent='WebView test passed';\">Test JavaScript</button>"
            + "</body></html>";
        web.loadData(html, "text/html", "UTF-8");
        setContentView(web);
    }
}
