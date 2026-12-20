import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 304. v291 集成 Runbook 与回滚验证 — 合集反向 apply 精确还原私有基线 hash（2026-12-20）

新增 `docs/patches/INTEGRATION_RUNBOOK.md`：汇总基线/应用后 hash（`94A02BEAE793644CA25F0C803B550705A8720E90F6416AF511FC2C5E095825B4` → `88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396`）、预检、授权后备份/应用、`build.ps1` 重编参数、可见窗口 E2E 坐标与日志判据、回滚与发布注意事项。回滚实测：临时副本 `build/route_b/v291_rollback` 先 `git apply` 最新合集（结果 88CA…），再 `git apply -R` 返回 0，恢复后 `main.cpp` SHA256 为 `94A02BEAE793644CA25F0C803B550705A8720E90F6416AF511FC2C5E095825B4`，与私有基线当前 `main.cpp` 完全一致（`restored_exact=True`）；私有仓未被写入。
"""
s=io.open(p,encoding="utf-8").read()
if "## 304. v291" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
