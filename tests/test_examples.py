"""Exercise the examples and validate client settings without any accounts."""
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
APPS = ROOT / "examples"
HOST = "127.0.0.1"


def fetch(port, path):
    conn = http.client.HTTPConnection(HOST, port, timeout=3)
    try:
        conn.request("GET", path)
        response = conn.getresponse()
        return response.status, response.read().decode()
    finally:
        conn.close()


@contextmanager
def serve(directory, *cmd):
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        cmd, cwd=APPS / directory, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        env={**os.environ, "HOST": HOST, "PORT": str(port)},
    )
    try:
        deadline = time.monotonic() + 8
        while True:
            if process.poll() is not None:
                raise RuntimeError(process.stderr.read().decode())
            try:
                fetch(port, "/")
                break
            except ConnectionRefusedError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.05)
        yield port
    finally:
        if process.poll() is None:
            process.terminate()
        try:
            process.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()


class Examples(unittest.TestCase):
    def test_board(self):
        html = (APPS / "dispatch-board/index.html").read_text()
        self.assertEqual(re.findall(r'data-orders="(\d+)"', html), ["3", "5"])
        js = re.search(r"<script>(.*?)</script>", html, re.S)[1]
        subprocess.run(["node", "--check", "-"], input=js, text=True, check=True)

    def test_quotes(self):
        with serve("quote-calculator", "node", "server.js") as port:
            for path, price in (("/", "480"), ("/?hours=1", "60"), ("/?hours=1000", "60000")):
                status, page = fetch(port, path)
                self.assertEqual(status, 200)
                self.assertIn(f"Total €{price}</output>", page)
            for value in ("0", "-1", "1.5", "1001", "invalid"):
                self.assertEqual(fetch(port, "/?hours=" + value)[0], 400)
            self.assertEqual(fetch(port, "/missing")[0], 404)

    def test_report(self):
        with serve("status-report", sys.executable, "-B", "server.py") as port:
            status, body = fetch(port, "/status.json")
            self.assertEqual(status, 200)
            services = json.loads(body)
            self.assertEqual(services, {"Website": "online", "API": "online", "Worker": "delayed"})
            status, page = fetch(port, "/")
            self.assertEqual(status, 200)
            for service, state in services.items():
                self.assertIn(service, page)
                self.assertIn(state, page)
            self.assertEqual(fetch(port, "/missing")[0], 404)

    def test_clients(self):
        stdio = {"command": "keepyard", "args": ["mcp"]}
        self.assertEqual(json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["keepyard"], stdio)
        self.assertEqual(tomllib.loads((ROOT / "codex.toml").read_text())["mcp_servers"]["keepyard"], stdio)
        plugin = ROOT / ".claude-plugin"
        manifest = json.loads((plugin / "plugin.json").read_text())
        entry = json.loads((plugin / "marketplace.json").read_text())["plugins"][0]
        self.assertEqual(entry["source"], "./")
        for key in ("name", "version"):
            self.assertEqual(entry[key], manifest[key])
        self.assertTrue((ROOT / "skills/deploy-to-keepyard/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
