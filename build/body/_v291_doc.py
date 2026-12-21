import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="v287 实测输出 `VERIFY OK`。"
add=old+"\n- 回滚校验（v291）：在临时副本 `git apply -R` 最新合集返回 0，`main.cpp` 恢复为私有基线 SHA256 `94A02BEAE793644CA25F0C803B550705A8720E90F6416AF511FC2C5E095825B4`（`restored_exact=True`）。"
if "回滚校验（v291）" not in s:
    s=s.replace(old,add,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
