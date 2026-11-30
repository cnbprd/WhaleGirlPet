# -*- coding: utf-8 -*-
"""v3.3 observe: 本地知识库摘录默认不上云，显式 kb_cloud=true 才放行。"""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

import main  # noqa: E402
import persona as pers  # noqa: E402

SECRET = "SECRET_KB_9f3c"


class Tiers:
    def core(self, **kw):
        return "CORE"


class KB:
    def context_block(self, query, k=2):
        return "【本地知识库摘录】" + SECRET


class Mem:
    def context_block(self, *a, **kw):
        return "LOCAL_CTX"


def make(route: str, kb_cloud: bool, kb_on: bool = True):
    obj = object.__new__(main.Controller)
    obj.config = {
        "persona": pers.DEFAULT_PERSONA,
        "memory_on": True,
        "kb_on": kb_on,
        "kb_cloud": kb_cloud,
        "agent_tools": False,
    }
    obj.memory_tiers = Tiers()
    obj.kb = KB()
    obj.memory = Mem()
    obj.get_name = lambda: "鲸鱼娘"
    obj.emotion = SimpleNamespace(to_prompt=lambda: "EMO")
    obj._agent_route = lambda: route
    obj.agent_registry_cloud = None
    obj.agent_registry_local = None
    obj.emotion_bridge = None
    return obj


def text(obj):
    return main.Controller._system_text(obj, "测试知识库")


assert SECRET not in text(make("cloud", False))
print("kb_gate_ok cloud_default_off")

assert SECRET in text(make("local", False))
print("kb_gate_ok local_still_on")

assert SECRET in text(make("cloud", True))
print("kb_gate_ok cloud_explicit_on")

assert SECRET not in text(make("local", False, kb_on=False))
print("kb_gate_ok kb_off")
