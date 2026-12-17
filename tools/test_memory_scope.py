# -*- coding: utf-8 -*-
"""F2 记忆注入范围：只取与当前问题相关的事实；云端 core 不带 blocks/notes。"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))

from memory import MemoryStore  # noqa: E402
from memory_tiers import MemoryTiers  # noqa: E402

bad = 0


def check(name, got, want):
    global bad
    ok = got == want
    print(("[ok]  " if ok else "[BAD] ") + f"{name}: {got}" + ("" if ok else f"  (want {want})"))
    if not ok:
        bad += 1


tmp = tempfile.mkdtemp(prefix="whale_scope_")
store = MemoryStore(os.path.join(tmp, "memory.db"))
tiers = MemoryTiers(store)
store.add_fact("所在地", "郑州")
store.add_fact("银行卡", "尾号1234")  # 测试用假数据，验证不会被无关问题带出
store.add_fact("用户名", "鱼片")
store.add_fact("宠物", "团子")
store.add_fact("喜好", "冰美式")
store.add_note("上一件：测试笔记")
tiers.set_block("当前在意", "测试块")

check("住哪只取所在地", [f["key"] for f in store.facts_for("我住哪", 3)], ["所在地"])
check("n=0 不注入", store.facts_for("我住哪", 0), [])
check("名字命中用户名", [f["key"] for f in store.facts_for("我叫什么", 3)], ["用户名"])
check("团子命中宠物", [f["key"] for f in store.facts_for("团子", 3)], ["宠物"])
check("无关问题不注入事实", store.facts_for("你好", 3), [])

cloud_core = tiers.core(budget=420, n_facts=3, query="我住哪",
                        include_blocks=False, include_notes=False)
check("云端 core 含郑州", "郑州" in cloud_core, True)
check("云端 core 不含银行卡", "银行卡" not in cloud_core, True)
check("云端 core 不含测试块", "测试块" not in cloud_core, True)
check("云端 core 不含测试笔记", "测试笔记" not in cloud_core, True)

local_core = tiers.core(budget=420, n_facts=8, query="", include_blocks=True, include_notes=True)
check("本地 core 保留 blocks/notes", ("测试块" in local_core and "测试笔记" in local_core), True)

print("\n%d 项失败" % bad)
sys.exit(1 if bad else 0)
