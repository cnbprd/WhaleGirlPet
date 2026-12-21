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
cloud_reg = agent_bridge.build_registry(mem, cloud=True)


class Fake:
    agent_registry = reg
    agent_gate = agent_bridge.PermissionGate()
    panel = None

    def __init__(self, text):
        self._agent_ctx = {"text": text, "rounds": 0}
        self.final = None
        self.pending = None

    def _agent_registry_for(self, route=""):
        return self.agent_registry

    def _finish_reply(self, content, source=""):
        self.final = content

    def _agent_answer(self, clean, observation, local_only=False):
        self.pending = (clean, observation, local_only)


f = Fake("我芒果过敏吗")
took = main.Controller._agent_try(
    f, '我查下。<tool name="memory_search">{"query": "芒果"}</tool>')
assert took is True
assert f.final is None
clean, obs, local_only = f.pending
assert clean == "我查下。"
assert "芒果" in obs and "【工具结果】" in obs
assert local_only is True
print("agent_chat_flow_ok", "tool_round", "observation", len(obs))

# 云端只拿最小工具集：本机安全/记忆工具连注册表都不进
class CloudFake:
    agent_registry_local = reg
    agent_registry_cloud = cloud_reg
    agent_gate = agent_bridge.PermissionGate()
    panel = None

    def __init__(self, text):
        self._agent_ctx = {"text": text, "rounds": 0}
        self.final = None

    def _agent_route(self):
        return "cloud"

    def _agent_registry_for(self, route=""):
        route = route or self._agent_route()
        return self.agent_registry_cloud if route == "cloud" else self.agent_registry_local

    def _finish_reply(self, content, source=""):
        self.final = content

    def _agent_answer(self, clean, observation, local_only=False):
        raise AssertionError("云端不应该走到 _agent_answer")


cf = CloudFake("电脑安全吗")
assert main.Controller._agent_registry_for(cf, "cloud").names() == [
    "security_cards", "time_now"]
assert main.Controller._agent_registry_for(cf, "local").names() == [
    "memory_facts", "memory_search", "security_cards", "security_posture", "time_now"]
assert main.Controller._agent_try(
    cf, '<tool name="security_posture">{}</tool>') is True
assert cf.final and "没查成" in cf.final
print("agent_chat_flow_ok", "cloud_min_tools", "local_only_denied")

# 本地模型失败时，本机只读工具的结果不能再回落到云端
class FailFlow:
    _agent_ctx = {"text": "看看电脑安全", "rounds": 1, "local_only": True}
    panel = None

    def __init__(self):
        self.calls = []

    def _finish_reply(self, content, source=""):
        self.calls.append(("finish", content))

    def _chat_cloud(self, text):
        self.calls.append(("cloud", text))

    def _on_ai_failed(self, reason):
        self.calls.append(("failed", reason))

ff = FailFlow()
main.Controller._on_local_failed(ff, "timeout")
assert [c[0] for c in ff.calls] == ["finish"]
assert "没有发到云端" in ff.calls[0][1]
print("agent_chat_flow_ok", "local_only_no_cloud_fallback")

# 云端普通聊天只带最近 6 条，不把整段 history 全发出去
class HistFake:
    CLOUD_HISTORY_LIMIT = 6
    history = ([{"role": "user" if i % 2 == 0 else "assistant", "content": f"m{i}"}
                for i in range(10)] + [{"role": "user", "content": "当前"}])

    def _history_clean(self, hist, facts=""):
        return hist

hf = HistFake()
out = main.Controller._cloud_history(hf, "当前", "")
assert len(out) == 6 and out[-1]["content"] == "m9"
print("agent_chat_flow_ok", "cloud_history_6")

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
            return [{"role": "user" if i % 2 == 0 else "assistant",
                     "content": f"h{i}"} for i in range(10)]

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


# 联网学习后的云端复述也不能带全量历史
class WebFlow(Flow):
    history = ([{"role": "user" if i % 2 == 0 else "assistant", "content": f"w{i}"}
                for i in range(10)] + [{"role": "user", "content": "现在几点"}])
    _cloud_history = main.Controller._cloud_history
    _history_clean = staticmethod(main.Controller._history_clean)


DummyWorker.captured.clear()
orig_web = main.ChatWorker
main.ChatWorker = DummyWorker
try:
    wf = WebFlow()
    main.Controller._after_web_relearn(wf, "现在几点", "网页参考内容", "草稿")
finally:
    main.ChatWorker = orig_web
kw = DummyWorker.captured[-1]
assert len(kw["history"]) == 6
assert kw["history"][-1]["content"] == "w9"
assert kw["user_text"] == "现在几点" and "网页参考内容" in kw["system_prompt"]
print("agent_chat_flow_ok", "web_relearn_history_6")


orig = main.ChatWorker
main.ChatWorker = DummyWorker
try:
    flow = Flow()
    main.Controller._agent_answer(flow, "我查下。", "【工具结果】memory_search => 芒果过敏")
finally:
    main.ChatWorker = orig
kw = DummyWorker.captured[-1]
assert kw["history"][-1]["role"] == "assistant"
assert len(kw["history"]) == 6
assert "【工具结果】" in kw["user_text"] and "不要再输出工具标签" in kw["user_text"]
assert flow._agent_ctx["rounds"] == 1
print("agent_chat_flow_ok", "followup_message_order", "rounds=1", "history=6")

