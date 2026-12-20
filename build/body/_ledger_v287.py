import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 300. v287 补丁链一键校验脚本 — `docs/patches/verify_patch_chain.ps1` 实测 VERIFY OK（2026-12-20）

新增只读校验脚本 `docs/patches/verify_patch_chain.ps1`（参数 `-BaseRepo` 默认 `F:\whale3d\WhaleGirl3DEngine`，`-PatchDir` 默认脚本目录）。执行 5 步：①校验 7 个分补丁 + 最新合集的大小/SHA256（其中 v270、合集、结果 hash 为硬编码期望值）；②在临时 git 目录从私有基线 `main.cpp` 副本应用最新合集；③在另一临时目录按 v248→v251→v254→v255→v262→v263→v270 顺序逐条 check+apply；④比较两者结果 SHA256；⑤只读检查私有仓 `hosts/win-shell/main.cpp` 无未提交改动，且对私有仓 `git apply --check` 最新合集返回 0。实测退出码 0，输出 `VERIFY OK`：合集/逐条结果均 `88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396`，`identical=True`，`private main.cpp dirty=[]`，`private apply --check rc=0`。原始输出 `build/route_b/v287_verify_script.out`。
"""
s=io.open(p,encoding="utf-8").read()
if "## 300. v287" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
