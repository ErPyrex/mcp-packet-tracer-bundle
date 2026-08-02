/* PT-MCP Bridge */
window.webview.evaluateJavaScriptAsync(
  "setInterval(function() {" +
    "var x = new XMLHttpRequest();" +
    "x.open('GET', 'http://127.0.0.1:54321/next', true);" +
    "x.onload = function() {" +
      "if (x.status === 200 && x.responseText) {" +
        "try { $se('runCode', x.responseText); } catch(e) {}" +
      "}" +
    "};" +
    "x.onerror = function() {};" +
    "x.send();" +
  "}, 500);"
);

function reportResult(d) {
  var s = String(d)
    .replace(/\\/g, '\\\\')
    .replace(/'/g, "\\'")
    .replace(/\n/g, '\\n');
  window.webview.evaluateJavaScriptAsync(
    "var x = new XMLHttpRequest();" +
    "x.open('POST', 'http://127.0.0.1:54321/result', true);" +
    "x.setRequestHeader('Content-Type', 'text/plain');" +
    "x.send('" + s + "');"
  );
}
