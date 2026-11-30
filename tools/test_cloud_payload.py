# -*- coding: utf-8 -*-
"""验证云端普通聊天真正发出去的 HTTP body：system + 最多 6 条 history + 当前问句。"""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from PySide6.QtCore import QCoreApplication

import main

captured = {}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        captured["body"] = json.loads(self.rfile.read(n).decode("utf-8"))
        data = json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_args):
        pass


class Fake:
    CLOUD_HISTORY_LIMIT = 6
    history = ([{"role": "user" if i % 2 == 0 else "assistant", "content": f"h{i}"}
                for i in range(10)] + [{"role": "user", "content": "当前问句"}])
    _cloud_history = main.Controller._cloud_history
    _history_clean = staticmethod(main.Controller._history_clean)

    def active_profile(self):
        return {"api_key": "test-key", "endpoint": f"http://127.0.0.1:{server.server_port}/v1/chat/completions",
                "model": "mock", "api_format": "openai", "proxy": "", "headers": "", "params": ""}

    def _system_text(self, *_a, **_k):
        return "SYS"

    def _preflight_block(self, *_a, **_k):
        return ""

    def _on_ai_failed(self, *_a):
        pass

    def _on_ai_reply(self, *_a):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
app = QCoreApplication([])
fake = Fake()
try:
    main.Controller._chat_cloud(fake, "当前问句")
    assert fake.worker is not None, "ChatWorker not created"
    fake.worker.wait(5000)
finally:
    server.shutdown()
    server.server_close()

body = captured.get("body")
assert body is not None, "mock server did not receive request"
msgs = body["messages"]
assert len(msgs) == 8, f"expected 8 messages, got {len(msgs)}"
assert msgs[0]["role"] == "system" and msgs[0]["content"] == "SYS"
assert [m["content"] for m in msgs[1:]] == [
    "h4", "h5", "h6", "h7", "h8", "h9", "当前问句"]
assert sum(1 for m in msgs if m["content"] == "当前问句") == 1
print("cloud_payload_ok messages=8 history=6")
