import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="## 验证口径\n"
add="## 验证口径\n\n- 一键校验（只读）：`pwsh -File F:\\WhaleGirlPet\\docs\\patches\\verify_patch_chain.ps1`（可加 `-BaseRepo <私有仓路径>`）；自动核对补丁/合集 SHA256、临时目录合集与逐条应用结果一致、私有仓 `main.cpp` 未改动及 `git apply --check`。v287 实测输出 `VERIFY OK`。\n"
if "verify_patch_chain.ps1" not in s:
    s=s.replace(old,add,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
