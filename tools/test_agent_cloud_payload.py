# -*- coding: utf-8 -*-
"""验证 Agent 回填路径真正发到云端的 HTTP body。

与 test_cloud_payload.py 的普通聊天不同，这里走 Controller._agent_answer：
system 里不能有本地知识库/记忆上下文，facts 最多 3 条，history 最多 6 条。
"""
from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from PySide6.QtCore import QCoreApplication  # noqa: E402
import main  # noqa: E402
import persona as pers  # noqa: E402

captured: dict = {}
SECRET_KB = "SECRET_KB_AGENT_9f3c"
LOCAL_CTX = "LOCAL_CTX_SHOULD_NOT_LEAVE"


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


class Tiers:
    calls: list = []

    def core(self, **kw):
        self.calls.append(kw)
        return "CORE_TEST"


class KB:
    def context_block(self, *_a, **_k):
        return SECRET_KB


class Mem:
    def recent(self, n=6):
        return [{"role": "user" if i % 2 == 0 else "assistant",
                 "content": f"h{i}"} for i in range(10)][-n:]

    def context_block(self, *_a, **_k):
        return LOCAL_CTX


class Feedback:
    def start_thinking(self, *_a):
        pass


class Flow:
    CLOUD_HISTORY_LIMIT = 6
    _agent_ctx = {"text": "我芒果过敏吗", "rounds": 0}
    _system_text = main.Controller._system_text
    config = {
        "persona": pers.DEFAULT_PERSONA,
        "memory_on": True,
        "kb_on": True,
        "kb_cloud": False,
        "agent_tools": False,
        "llm_on": False,
    }
    panel = None
    agent_registry_cloud = None
    agent_registry_local = None
    emotion_bridge = None
    memory_tiers = Tiers()
    kb = KB()
    memory = Mem()
    emotion = SimpleNamespace(to_prompt=lambda: "EMO")
    feedback = Feedback()

    def get_name(self):
        return "鲸鱼娘"

    def _agent_route(self):
        return "cloud"

    def active_profile(self):
        return {"api_key": "test-key",
                "endpoint": f"http://127.0.0.1:{server.server_port}/v1/chat/completions",
                "model": "mock", "api_format": "openai", "proxy": "",
                "headers": "", "params": ""}

    def _preflight_block(self, *_a, **_k):
        return "FACT_TEST"

    def _finish_reply(self, *_a, **_k):
        pass

    def _on_ai_reply(self, *_a):
        pass

    def _on_ai_failed(self, *_a):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
app = QCoreApplication([])
flow = Flow()
try:
    main.Controller._agent_answer(
        flow, "我查下。", "【工具结果】time_now => 2026-11-30 21:00")
    assert flow.worker is not None, "ChatWorker not created"
    flow.worker.wait(8000)
finally:
    server.shutdown()
    server.server_close()

body = captured.get("body")
assert body is not None, "mock server did not receive request"
msgs = body["messages"]
system = msgs[0]["content"]
assert msgs[0]["role"] == "system"
assert "CORE_TEST" in system and "FACT_TEST" in system
assert SECRET_KB not in system, "local KB leaked to cloud"
assert LOCAL_CTX not in system, "local memory context leaked to cloud"
assert len(msgs) == 8, f"expected 8 messages, got {len(msgs)}"
assert msgs[-1]["role"] == "user" and "【工具结果】" in msgs[-1]["content"]
assert msgs[-2]["role"] == "assistant" and msgs[-2]["content"] == "我查下。"
core = flow.memory_tiers.calls[-1]
assert core.get("n_facts") == 3 and core.get("include_blocks") is False
assert core.get("include_notes") is False and core.get("query") == "我芒果过敏吗"
print("agent_cloud_payload_ok messages=8 history=6 facts=3 kb=off")
