# 双形态测试安装器（3.3.0-dual-dev）

日期：2026-12-03  
状态：**隔离测试候选**。使用独立 AppId `WhaleGirlPet3D-Test-Dual`，不碰真实 `WhaleGirlPet3D` 安装。  
范围：3D 核心包（`whale3d.exe` + 资产 + SDL3 + 引擎 DLL），不含 Python 应用/Agent。

## 一句话结论

Q 版 WGM 已经能随安装包落到 `assets/models/whale_girl_chibi.wgm`；安装后的 exe 能在成年与 Q 版之间切换，宿主 `find_form2()` 也能在安装目录直接找到 Q 体。基础 `dual-dev` 包只证明“同包可装、可切”；Q 表情已在 `3.3.0-dual-expr-dev` 补到 blink/happy/sad 候选，仍未进生产。

## 输入资产

| 项 | 值 |
|---|---|
| payload ZIP | `3d/whale3d-whale-girl-v3.3-dual-dev.zip`，**8,295,033 B**，SHA256 `509FDD61353823E0D1A2A4A2799BA5C0F6DDFEB66C912D795EEF071F3A53916D` |
| 安装器 | `dist/3d/WhaleGirlPet-Setup-3.3.0-dual-dev.exe`，**8,029,967 B**，SHA256 `42220CD1867178CF329EBAC2D923182CD130FDA9CA360E2B857B62EB67286CF6` |
| 成年 WGM | `assets/models/whale_girl.wgm`，**7,548,477 B**，SHA256 `61BAD078218054EA042468666152F615B4CB1EAA214D1C14B87F70BCE37DB5DE`（v15b 成年资产） |
| Q 版 WGM | `assets/models/whale_girl_chibi.wgm`，**1,423,023 B**，SHA256 `B8BDDCC06536A9E46ABE1BFA6A171AA14993D5D8566D1F5C70A56D790AE9B568` |
| 渲染 exe | `whale3d.exe`，**1,308,160 B**，SHA256 `34408A0B4D41046DCBEE7A7E5F29C1C866AE0A761DE002BA4BCE48BFEE635CED`，动态导入 `wg3d.dll` |
| 引擎 DLL | `wg3d.dll`，**3,468,422 B**，SHA256 `B47B5A88100D57AD61CAFC4390BB63B6AD5BCAAE79DC5FDC41616C28D751D7D0` |

成年资产是当前 24 h 浸泡在跑的 v15b（67,928 tris / 65 joints / 114 morphs），不是旧 `v3.3-observe` ZIP 里的 7,249,597 B 版本。基础 `dual-dev` 包里的 Q 版仍是 17,844 tris / 28 joints / **0 morph targets**；带表情的版本见下节。

## 打包与闸门

1. `3d/build.ps1` 从当前源码构建动态 exe，并复制 `wg3d.dll`。
2. payload 以 `build/perf` 的 v15b 资产为底，替换新 exe，加入 `wg3d.dll` 与 Q WGM，**不带 `passes.json`**（所以这版不画 outline）。
3. `installer/build_3d_installers.ps1` 新增双 WGM 闸门：`WgmGate = 'dual'` 时要求 ZIP 内恰好各有一个 `assets/models/whale_girl.wgm` 和 `assets/models/whale_girl_chibi.wgm`，逐个检查 `WGM1` 魔数、≥1 MiB 与 SHA256；旧的单 WGM 包仍走单文件闸门。

构建命令：

```powershell
pwsh -File 3d\build.ps1 -OutFile build\dual-dev\whale3d.exe
pwsh -File installer\build_3d_installers.ps1 -Only 3.3.0-dual-dev
```

## 实测

- 隔离安装：`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=build\dual-dev\install`，exit **0**；安装目录里 `whale3d.exe`、`wg3d.dll`、两套 WGM 都在，哈希与 payload 一致。
- 安装版 `--headless --frames=60 --no-render`：exit **0**，日志 `Content manifest: verified package hashes`。
- 真实渲染：成年 → `set_form chibi` → Q 版 → `set_form adult`，两次切换都返回 `True`；日志 `Form: second body ready ... (1.30x, y=-0.02, 17844 triangles, 28 joints)`、`Scene: 2 nodes`。
- 宿主查找：`find_form2('...\install\whale3d.exe')` 返回 `...\install\assets\models\whale_girl_chibi.wgm`；`verify_wgm` 返回成年 WGM 校验通过。
- 卸载：`unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`，exit **0**；注册表 `WhaleGirlPet3D-Test-Dual_is1` 已删除。测试后手工清掉测试写入的 `installed-smoke.json` / `whale3d.log` 两个残留文件。

证据：`docs/dual-install-accept/installed_dual_compare.png`、`installed_adult.png`、`installed_chibi.png`、`installed_adult_back.png`、`installed_dual.log`、`installed_smoke.json`。

## Q 表情候选（3.3.0-dual-expr-dev）

在基础双形态包上只替换 Q WGM，加入 11 个 ARKit 命名 shape key：`EyeBlinkLeft/Right`、`EyeSquintLeft/Right`、`CheekSquintLeft/Right`、`MouthSmileLeft/Right`、`MouthFrownLeft/Right`、`MouthClose`。GLB 的 15 个 primitive 各带 11 个 target，cook 后是 **165 morph targets**，不是 11 个全局 morph。

| 项 | 值 |
|---|---|
| payload ZIP | `3d/whale3d-whale-girl-v3.3-dual-expr-dev.zip`，**8,300,688 B**，SHA256 `3FBD2DB57885EB92A2C4C357D228B45DC96757882A15818E333E24F094B162A0` |
| 安装器 | `dist/3d/WhaleGirlPet-Setup-3.3.0-dual-expr-dev.exe`，**8,032,808 B**，SHA256 `15D1B4480DAFE3AD77C9C3BD732F6051EC3368EF77D54B1E39254608C8B9809D` |
| Q WGM | **2,063,641 B**，SHA256 `B6EBDBB64C9631AB4356117DA6842A59E37F9380366B65D80BDB457CDC6DE326`；17,844 tris / 28 joints / 165 morphs |
| Q GLB | **4,014,784 B**，SHA256 `9F81BFA8D86E67D80541F6D674F1E4B910662736A7346CC10B59248FBDFD8D1A`；当前 Blender 再导出，字节哈希随导出运行变化，安装器不校验 |
| Q VRM | **4,016,092 B**，SHA256 `C1DFB433CE95734563C726BEF6DC31A526EEDF043303A5E53D9FA7C0B9701398`；30 nodes；同上 |

实测：

- 隔离安装 exit **0**；安装目录 Q WGM 哈希与 payload 一致；`Content manifest: verified package hashes`。
- 安装版单形态加载 Q WGM：日志 `17844 triangles, 28 joints, 165 morph targets`。
- 双形态窗口：成年 → `set_form chibi` → Q → `set_form adult`，两次切换均 `True`；成年仍是 65 joints / 114 morphs。
- Q 表情四态：neutral、blink（`WHALE3D_BLINK_HOLD=1`）、happy（UDP emotion）、sad（UDP emotion）；眼睛不再飞离头部，blink 闭合、happy 嘴角上扬、sad 嘴角下压。
- 自然 blink 调度：`WHALE3D_FACE=auto` 连续抓 140 帧，约 21 秒内多次 `face=blink`，其中单帧完全闭合；证据 `q_natural_blink.png`。
- GLB 层自检：`3d/tools/check_chibi_expr.py` 确认 15 个 primitive 各 11 个 target、名称一致，最大位移 **0.07568**（阈值 0.25）；旧的世界坐标 bug 会以约 0.72 的位移被这条检查拦住。报告 `chibi_expr_check.json`。对基础 0-morph Q 运行会报 15 个 primitive 0 targets 并 exit 1，符合预期。
- 初步性能 A/B：同一单形态场景，0 morph `update_us_avg=60.55`，165 morph `update_us_avg=103.64`（3 次抓帧、样本 4/6，不是浸泡结论）；约多 43 µs/帧。
- 表情 + 描边组合：在测试 payload 临时放 `passes.json`，抓 happy 无描边 / happy 描边 / sad 描边 / blink 描边；描边后 silhouette 像素 +1.0%，平均亮度 -3.5%，蓝色主导像素保留 97.5%，三种表情形状不变。证据 `docs/qform-accept/q_expr_outline_compare.png`。测试后已移除 `passes.json`，没有重打 outline-on 安装包。
- 证据：`q_expr_compare.png`（1740×698）、`q_natural_blink.png`（1900×416）、`q_expr_outline_compare.png`（1740×742）、`installed_qexpr_compare.png`（1308×698）、`qexpr_installed.json`、`qexpr_installed_*.log`。

边界：这仍是隔离测试候选，没有替换生产 `3d/whale3d.exe`；包里没有 `passes.json`，安装版不画 outline，表情 + 描边只在临时 payload 中验过、没有重打安装包；`WHALE3D_BLINK_HOLD` 只是 QA 入口，自然调度已过 21 秒抓帧但没做长稳；165 targets 的体积/性能取舍未定；`content.json` 仍不哈希 WGM，安装器未签名。GLB/VRM 是 Blender 再导出产物，字节哈希会随导出运行变化，包内只认 WGM `B6EBDB...`。

## 边界与未完成

1. 这版**没有 `passes.json`**，所以安装版仍不画 inverted-hull 描边；要开描边，需把候选 `passes.json` 纳入 payload 并重跑视觉验收。
2. 这不是生产替换：`3d/whale3d.exe` 未动，真实安装未动；24 h v15b 浸泡仍在跑，结束前不改生产。
3. 基础 `dual-dev` 包里的 Q 版仍是 0 morph targets，没有 blink/happy/sad；带表情的 `dual-expr-dev` 已补 165 targets，但仍是隔离候选。
4. `content.json` 仍只哈希 VRM、atlas、sprite manifest，不哈希两套 WGM；宿主只做成年 WGM 的魔数/大小预检，Q 体缺失会静默退回成年单体。
5. 安装器仍未签名。
