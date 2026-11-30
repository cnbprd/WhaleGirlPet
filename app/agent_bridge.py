# -*- coding: utf-8 -*-
"""把模型输出里的工具标签解析成 ToolCall，交给权限门执行，再把观察结果拼回去。

只承认识别度高的只读工具：时间、记忆检索、安全体检。写操作仍然没有注册，
所以即便模型编出一个 `memory_add_fact` 也只会得到 unknown tool，不会落库。

约定给模型的格式（写在系统提示里）：

    <tool name="memory_search">{"query": "生日"}</tool>

一轮最多执行 2 步；结果以 `【工具结果】` 段落回填，由上层再问一次模型。
"""
import json
import re
from datetime import datetime

from agentic_runtime import READ, AgentLoop, PermissionGate, ToolCall, ToolRegistry, ToolSpec

TAG_RE = re.compile(r"(?:<\s*)?tool\s+name=[\"']([A-Za-z_][A-Za-z0-9_]*)[\"']\s*>?(.*?)(?:</tool>|\n|$)",
                    re.S | re.M)
BARE_RE = re.compile(r"^[ \t]*([a-z_][a-z0-9_]*)[ \t]*(\{.*\})[ \t]*$", re.M)
# 实测模型还会把名字和 JSON 拆成两行：`time_now\n{"time": "now"}`
BARE_NL_RE = re.compile(r"^[ \t]*([a-z_][a-z0-9_]*)[ \t]*\r?\n[ \t]*(\{.*\})[ \t]*$", re.M)
# 零参工具：模型会写成 `<time_now></time_now>` 或 `<time_now/>`
ZERO_RE = re.compile(r"<\s*([a-z_][a-z0-9_]*)\s*(?:/>|>\s*</\1\s*>)", re.M)
# 带参但省掉 `tool name=`：`<memory_search>{"query":"x"}</memory_search>`
NAMED_TAG_RE = re.compile(r"<\s*([a-z_][a-z0-9_]*)\s*>(.*?)</\s*\1\s*>", re.S)
MAX_OBS = 600


def _time_now(**_):
    now = datetime.now()
    week = "一二三四五六日"[now.weekday()]
    return {"local": now.strftime("%Y-%m-%d %H:%M"), "weekday": f"周{week}"}


def _memory_search(memory):
    def handler(query: str = "", k: int = 4, **_):
        if memory is None:
            return []
        return memory.search(query, k=max(1, min(8, int(k or 4))))
    return handler


def _memory_facts(memory):
    def handler(n: int = 10, **_):
        if memory is None:
            return []
        return memory.facts(n=max(1, min(20, int(n or 10))))
    return handler


def _load_posture():
    import secscan

    def handler(**_):
        return secscan.security_posture()
    return handler


def _load_cards():
    import security_cards

    def handler(**_):
        return security_cards.all_cards()
    return handler


def build_registry(memory=None) -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(ToolSpec("time_now", lambda: _time_now, READ,
                          "当前本地日期、时间与星期"))
    reg.register(ToolSpec("memory_search", lambda: _memory_search(memory), READ,
                          "按关键词检索过去聊天，参数 query，可选 k"))
    reg.register(ToolSpec("memory_facts", lambda: _memory_facts(memory), READ,
                          "读取已记住的长期事实，参数可选 n"))
    reg.register(ToolSpec("security_posture", _load_posture, READ,
                          "只读检查 UAC/远程面/Guest/自动播放/Office/日志"))
    reg.register(ToolSpec("security_cards", _load_cards, READ,
                          "返回安全管家用的防守知识卡"))
    return reg


def tool_prompt(registry: ToolRegistry) -> str:
    lines = ["你可以按需调用只读工具，先拿事实再回答。工具："]
    for t in registry.describe():
        lines.append(f"- {t['name']}：{t['description']}")
    lines.append(
        "需要工具时，只输出这一种格式（尖括号不能省）："
        "<tool name=\"memory_search\">{\"query\":\"关键词\"}</tool>。"
        "问到过去聊天、记住的事、当前时间时，必须先调用对应工具，"
        "不要说自己无法访问，也不要凭印象编。"
        "系统会把结果回给你，再让你用 1-3 句口语回答。"
        "不需要工具就直接回答；不要只写工具名，不要编造工具名，也不要伪造工具结果。")
    return "\n".join(lines)


def _parse_body(body: str):
    try:
        args = json.loads((body or "").strip())
    except ValueError:
        return None
    return args if isinstance(args, dict) else None


def parse_tool_calls(text: str, known=None):
    """返回 (去掉标签的正文, [ToolCall])。

    容忍模型少写尖括号（实测 glm-4-flash 会输出 `tool name="x"{...}`），
    也接受整行 `time_now {...}`，但后者要求名字确实在已知工具里，避免误吃正文。
    JSON 不合法的片段按普通文字保留。
    """
    raw = text or ""
    calls, spans = [], []
    for m in TAG_RE.finditer(raw):
        args = _parse_body(m.group(2))
        if args is None:
            continue
        calls.append(ToolCall(name=m.group(1), args=args, purpose="model"))
        spans.append(m.span())
    if known:
        names = set(known)
        for pattern in (BARE_RE, BARE_NL_RE):
            for m in pattern.finditer(raw):
                if any(a <= m.start() < b for a, b in spans):
                    continue
                name = m.group(1)
                if name not in names:
                    continue
                args = _parse_body(m.group(2))
                if args is None:
                    continue
                calls.append(ToolCall(name=name, args=args, purpose="model"))
                spans.append(m.span())
        for m in ZERO_RE.finditer(raw):
            if any(a <= m.start() < b for a, b in spans):
                continue
            name = m.group(1)
            if name not in names:
                continue
            calls.append(ToolCall(name=name, args={}, purpose="model"))
            spans.append(m.span())
        for m in NAMED_TAG_RE.finditer(raw):
            if any(a <= m.start() < b for a, b in spans):
                continue
            name = m.group(1)
            if name not in names:
                continue
            args = _parse_body(m.group(2))
            if args is None:
                continue
            calls.append(ToolCall(name=name, args=args, purpose="model"))
            spans.append(m.span())
    clean = raw
    for a, b in sorted(spans, reverse=True):
        clean = clean[:a] + clean[b:]
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    return clean, calls


def render_observation(result) -> str:
    chunks = []
    for step in result.trace:
        name = step.get("name", "?")
        if step.get("ok"):
            body = json.dumps(step.get("result"), ensure_ascii=False, default=str)
            chunks.append(f"{name} => {body[:MAX_OBS]}")
        else:
            chunks.append(f"{name} 失败：{step.get('reason', '')}")
    tail = {"no_more_tools": "结束", "max_steps": "达到步数上限",
            "permission_denied": "权限拒绝", "tool_error": "工具异常"}.get(result.stopped, result.stopped)
    return "【工具结果】" + "；".join(chunks) + f"（{tail}）"


def run_text(text: str, registry: ToolRegistry, gate: PermissionGate, max_steps: int = 2):
    """解析一段模型输出并执行其中的工具；没有标签时原样返回、不调工具。"""
    clean, calls = parse_tool_calls(text, known=registry.names())
    pending = list(calls)

    def next_call(_trace):
        return pending.pop(0) if pending else None

    loop = AgentLoop(registry, gate, max_steps=max_steps)
    result = loop.run(next_call)
    return clean, result
