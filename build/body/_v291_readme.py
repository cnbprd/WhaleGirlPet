import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="## 待授权后才能做（真实私有仓）\n"
new="## 待授权后才能做（真实私有仓）\n\n完整命令、期望日志与回滚步骤见 `INTEGRATION_RUNBOOK.md`。\n\n"
if "INTEGRATION_RUNBOOK.md" not in s:
    assert old in s
    s=s.replace(old,new,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme linked")
else: print("already")
