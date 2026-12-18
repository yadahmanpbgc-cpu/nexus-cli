
#!/usr/bin/env python3

from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from datetime import datetime
from html import escape

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"

MODULES = {
    "PHANTOM BLUE": "phantom.py",
    "GHOSTPRINT": "ghostprint.py",
    "SENTINEL": "sentinel.py",
    "ORACLE": "oracle.py",
    "CORTEX": "cortex.py",
    "AEGIS": "aegis.py",
    "OVERWATCH": "overwatch.py"
}

def dashboard():

    files = sorted(
        (p for p in REPORTS.glob("*")
         if p.is_file()),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    ready = sum(
        (ROOT / f).is_file()
        for f in MODULES.values()
    )

    aegis = sum(
        p.name.startswith("aegis-")
        for p in files
    )

    rows = ""

    for name, filename in MODULES.items():
        exists = (ROOT / filename).is_file()
        status = "PRESENT" if exists else "MISSING"
        color = "#00ffaa" if exists else "#ff5555"

        rows += (
            f"<tr><td>{name}</td>"
            f"<td style='color:{color}'>"
            f"{status}</td></tr>"
        )

    report_rows = ""

    for p in files[:20]:
        report_rows += (
            f"<tr><td>{escape(p.name)}</td>"
            f"<td>{p.stat().st_size} bytes</td></tr>"
        )

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="10">
<meta name="viewport"
      content="width=device-width, initial-scale=1">
<title>NEXUS TITAN V8.0</title>
<style>
body {{
    background: #081119;
    color: #dce7ee;
    font-family: monospace;
    padding: 25px;
}}
h1, h2 {{ color: #00ffaa; }}
.grid {{
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(160px, 1fr));
    gap: 15px;
}}
.card {{
    background: #14232e;
    border: 1px solid #294b56;
    border-radius: 10px;
    padding: 20px;
}}
.number {{
    font-size: 36px;
    color: #00ffaa;
}}
table {{
    width: 100%;
    border-collapse: collapse;
}}
td {{
    padding: 12px;
    border-bottom: 1px solid #294b56;
    overflow-wrap: anywhere;
}}
</style>
</head>
<body>

<h1>NEXUS V8.0 TITAN</h1>
<p>LOCAL SECURITY OPERATIONS CENTER</p>
<p>Updated: {datetime.now().isoformat(timespec="seconds")}</p>

<div class="grid">
    <div class="card">
        MODULE FILES
        <div class="number">{ready}/7</div>
    </div>
    <div class="card">
        SECURITY REPORTS
        <div class="number">{len(files)}</div>
    </div>
    <div class="card">
        AI SCAN REPORTS
        <div class="number">{aegis}</div>
    </div>
</div>

<h2>MODULE INVENTORY</h2>
<div class="card">
<table>{rows}</table>
</div>

<h2>RECENT SECURITY REPORTS</h2>
<div class="card">
<table>{report_rows}</table>
</div>

<p>Auto-refresh: 10 seconds</p>
<p>File presence does not establish module health.</p>
<p>Authorized defensive laboratory use only.</p>

</body>
</html>
"""

class TitanHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path != "/":
            self.send_error(404)
            return

        content = dashboard().encode("utf-8")

        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )
        self.send_header(
            "Content-Length", str(len(content))
        )
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

if __name__ == "__main__":

    server = HTTPServer(
        ("127.0.0.1", 9090),
        TitanHandler
    )

    print("NEXUS V8.0 TITAN ONLINE")
    print("http://127.0.0.1:9090")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nTITAN OFFLINE")
    finally:
        server.server_close()
