# -*- coding: utf-8 -*-
"""不启动 GUI，只验 Controller._agent_try 的接管/回填/失败分支。"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))

import agent_bridge
import main
from memory import MemoryStore

mem = MemoryStore(os.path.join(tempfile.mkdtemp(), "m.db"))
mem.add_message("user", "我对芒果过敏，别给我推荐芒果")
reg = agent_bridge.build_registry(mem)


class Fake:
    agent_registry = reg
    agent_gate = agent_bridge.PermissionGate()
    panel = None

    def __init__(self, text):
        self._agent_ctx = {"text": text, "rounds": 0}
        self.final = None
        self.pending = None

    def _finish_reply(self, content, source=""):
        self.final = content

    def _agent_answer(self, clean, observation):
        self.pending = (clean, observation)


f = Fake("我芒果过敏吗")
took = main.Controller._agent_try(
    f, '我查下。<tool name="memory_search">{"query": "芒果"}</tool>')
assert took is True
assert f.final is None
clean, obs = f.pending
assert clean == "我查下。"
assert "芒果" in obs and "【工具结果】" in obs
print("agent_chat_flow_ok", "tool_round", "observation", len(obs))

# 第二轮（rounds=1）不再接管，交给 _finish_reply 正常显示
f2 = Fake("现在几点")
f2._agent_ctx["rounds"] = 1
assert main.Controller._agent_try(f2, '<tool name="time_now">{}</tool>') is False

# 未知工具：不把标签甩给用户，走“没查成”的兜底
f3 = Fake("删库")
assert main.Controller._agent_try(f3, '<tool name="drop_table">{}</tool>') is True
assert f3.final and "没查成" in f3.final

# 普通回答：不接管
f4 = Fake("你好")
assert main.Controller._agent_try(f4, "在呢，鱼片。") is False
print("agent_chat_flow_ok", "no_tool_passthrough", "unknown_tool_fallback")


# 回填：不再启动真线程，只验交给 ChatWorker 的消息顺序
class _Sig:
    def connect(self, *_a, **_k):
        pass


class DummyWorker:
    captured = []

    def __init__(self, **kw):
        DummyWorker.captured.append(kw)
        self.reply_ready = _Sig()
        self.failed = _Sig()

    def start(self):
        pass


class Flow:
    _agent_ctx = {"text": "我芒果过敏吗", "rounds": 0}
    config = {"llm_on": False}
    panel = None

    class _Mem:
        def recent(self, n=6):
            return [{"role": "user", "content": "我芒果过敏吗"}]

    memory = _Mem()

    class _Fb:
        def start_thinking(self, *_a):
            pass

    feedback = _Fb()

    def active_profile(self):
        return {"api_key": "k", "endpoint": "e", "model": "m"}

    def _system_text(self, *_a, **_k):
        return "SYS"

    def _preflight_block(self, *_a, **_k):
        return ""

    def _finish_reply(self, *_a, **_k):
        pass

    def _on_ai_reply(self, *_a):
        pass

    def _on_ai_failed(self, *_a):
        pass


orig = main.ChatWorker
main.ChatWorker = DummyWorker
try:
    flow = Flow()
    main.Controller._agent_answer(flow, "我查下。", "【工具结果】memory_search => 芒果过敏")
finally:
    main.ChatWorker = orig
kw = DummyWorker.captured[-1]
assert kw["history"][-1]["role"] == "assistant"
assert "【工具结果】" in kw["user_text"] and "不要再输出工具标签" in kw["user_text"]
assert flow._agent_ctx["rounds"] == 1
print("agent_chat_flow_ok", "followup_message_order", "rounds=1")

