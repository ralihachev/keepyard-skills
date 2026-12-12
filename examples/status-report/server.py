"""Fictional service status page and JSON endpoint, no external probes."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os

SERVICES = {"Website": "online", "API": "online", "Worker": "delayed"}


def page():
    rows = "".join(f'<li>{name}<strong class="{state}">{state}</strong></li>'
                   for name, state in SERVICES.items())
    return """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Status report</title>
<style>
 body { font:18px/1.5 system-ui; color:#eef6fa; background:#122333; margin:0 }
 main { width:min(86%,550px); margin:10vh auto }
 h1 { margin:8px 0 24px; letter-spacing:-.04em }
 ul { padding:0; background:#1b3347; border-radius:14px }
 li { display:flex; justify-content:space-between; padding:20px }
 li+li { border-top:1px solid #536474 }
 strong { color:#86efba }
 .delayed { color:#ffcb78 }
 a { color:#b6defb }
</style>
<main><small>SALES / SAMPLE DATA</small><h1>Status report</h1>
<ul>""" + rows + """</ul><p>Fixed sample states. No services are contacted.</p>
<a href="/status.json">View JSON</a></main>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.partition("?")[0]
        if path == "/status.json":
            mime, data = "application/json", json.dumps(SERVICES)
        elif path == "/":
            mime, data = "text/html", page()
        else:
            self.send_error(404)
            return
        body = data.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    address = (os.environ.get("HOST", "0.0.0.0"), int(os.environ.get("PORT", "8080")))
    ThreadingHTTPServer(address, Handler).serve_forever()
