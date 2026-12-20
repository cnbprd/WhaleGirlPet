# WhaleGirlPet 3D 女仆候选发布说明（3.4.3-maid-v218）

- 构建日期：2026-12-19（2026-12-20 v309 合入 v308 Blink 修复与 v0.153.0 DLL；2026-12-21 v312 合入 v311 空投二次请求排队修复壳；v315 合入可选 Toon 描边环境开关与默认关闭验证；v321 重打包合入 v320 弹簧碰撞体扩展补丁 DLL；v324 重打包合入 v323 肩后双球（v0.156）DLL；v326 重打包合入 v325 加宽肩后球（r0.085→0.092，v0.157）DLL；v327 重打包合入 v325 右肩后球微调（v0.158）DLL；v328 重打包合入 v328 叶片卷发护挡球（v0.159）DLL；v329 重打包合入 v329 右护挡球微调（v0.160）DLL；v330 重打包合入 v330 上卷发护挡球（v0.161）DLL；v331 重打包合入 v331 左上卷发护挡球收紧（v0.162）DLL；v332 重打包合入 v332 下卷发护挡球（v0.163）DLL）
- 版本标识：`3.4.3-maid-v218`
- 资产基线：`whale_girl_b1_maid_v218_relaxedhands`（v218）
- 安装程序 AppId：`WhaleGirlPet3D`（生产 AppId；dev 测试包为 `WhaleGirlPet3D-Test-MaidV218`）
- 状态：**已作为 GitHub Pre-release（tag `v3.4.3-test`，2026-12-19 发布；2026-12-21 刷新资产）公开测试发布**；安装包未签名

## 1. 产物与校验和

| 文件 | 大小 | SHA256 |
|---|---|---|
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` | 12,085,990 B | `904caa67250f6d039748fbcbd62e526d91444a8c795ad47c7c4057a54a948200` |
| `whale3d-maid-v218-dev.zip`（便携包） | 11,903,298 B | `23848d14cee650421fd8210c29b55e17980cf36ee07ef559570dd659e2cf4350` |
| `whale_girl.wgm`（包内 canonical cook） | 3,763,265 B | `0ef77d6a94819b37616c898c04433c5e0d5c8fbb55c33204804ae773d4e52975` |
| `whale3d.exe`（包内壳） | 3,615,011 B | `ccb1277e68402f5f27072dfcb4a433f2fd11c8780ddcaddadd9267b113f928c6`（v315） |
| `wg3d.dll`（包内引擎） | 4,060,010 B | `ab36f7859fcbb4e74c3af1a14b3790a8d83093bc8d52f6abee6751de27b1e0ac`（v332 弹簧碰撞体补丁：v0.163 新增 right-lower-curl 护挡球 r0.036，20 球） |

同目录 `.sha256` 侧车内容与实算一致；安装程序经由 `Get-AuthenticodeSignature` 检查为 `NotSigned`，请先校验哈希再运行：

```powershell
Get-FileHash .\WhaleGirlPet-Setup-3.4.3-maid-v218.exe -Algorithm SHA256
# 应为 904caa67250f6d039748fbcbd62e526d91444a8c795ad47c7c4057a54a948200
```

## 2. 本版内容

- 资产沿用 v218：在 v215 fingerrig 基础上把双手 24 根手指骨预旋 6° / 20° / 14°（累计约 40°，朝掌心内收），自然微卷 rest 手势直接烘进资产；不改顶点、UV、材质槽、关节数、弹簧数、morph 数。
- 资产硬约束保持不变：`meshes=15 prims=31 tris=119661 joints=188 morphs=95`；物理弹簧 36 条；manifest 3680 条。
- 发布观感：壳层 `applyReleaseToon()` 为亮色 2-band Toon（shadow 0.10 / rim 0.20 / faceLift 0.95 / 无描边）；`WHALE3D_TOON=0` 可退回 Standard 对照。
- 认知链与动作沿用既有已验证版本：ASR→LLM→TTS→UDP 情绪总线、口型 RMS、ARKit 表情、8 链手指 IK。
- 运行侧摸头手势：2026-12-20 刷新包合入 v248–v270 壳补丁（私有仓 `d2e71d3`），点击头饰/头部会抬起右臂至头饰左缘、四指 IK 收拢，约 1.5 s 后回落；chibi 回退 `UpperArm.R` 并跳过指骨；`wg3d.dll` 同步为 v0.153.0。v309 重打包合入 v308 ARKit Blink 壳层修复（`40d99ca`，`face_mode.h` 用 EyeBlink morph 覆盖锁定闭眼）；v311 修复空投下落中再次请求被落地清零吞掉的问题（`2dd7810`，`DropInState` 启动时消费请求、落地不再清 pending），v312 重打安装包并完成安装副本 Blink 与空投排队双回归。v321 重打包合入 v320 引擎 DLL：`initSprings()` 解析 VRM collider/groups（直接 VRM 路径）并把 cooked WGM 回退命名球扩为 13 个（Head/Neck/Chest/UpperChest/Spine/左右 Shoulder/Arm/肩饰），发尾推离 UpperChest/发链末端每帧约 10–12 次 push；不改变默认 Toon 外观（idle/gaze A/B 抓帧 RGB 平均差 0.00–0.12）。v324 重打包合入 v323 引擎 DLL（`1bd0b67`）：fallback 命名条目扩至 17 项/实际命中 15 球，在左右上臂局部 `(0,-0.02,-0.04)` 各新增 r0.085 肩后球，发×衣片总交叉静止 885→707、`head_Y±20°/±30°` 1449→1347 / 2239→1958 / 1449→1338 / 1676→1554（更正：此前“新增交叉降 15%–21%”误以旧静止基线 885 相减，按候选自身静止 707 计的转头增量 564→640 实为上升；总交叉数下降成立）。v326 重打包合入 v325 引擎 DLL（`9156c86`）：肩后双球半径 0.085→0.092，全 pairs 总交叉静止 885→490（−44.6%，较 v323 再降 30.7%）、`head_Y±20°/±30°` 为 1347 / 1894 / 1324 / 1554（较 v320 降 7.0%–15.4%）；真实可见窗口 A/B 重复性实验同 DLL 运行间 RGB 平均差 0.06–1.36、跨 DLL 正常配对 0.14–0.20，处于噪声内，目视无异常。v327 重打包合入 v325 引擎 DLL（`f570c3d`）：仅右肩后球由局部 `(0,-0.02,-0.04)` r0.092 微调为 `(0.00964,-0.01356,-0.03953)` r0.088（左肩保持 r0.092），统一用同一离线全 pairs 脚本复算 5 姿态总交叉 488/1353/1896/1335/1548 → 451/1315/1807/1315/1546（每姿态均不高于 r0.092；与旧发布口径 490/1347/1894/1324/1554 的 1–2 对差来自阈值边界取整/脚本口径），最大顶点位移增幅 ≤4.5 mm、平均位移增幅 ≤0.9 mm，属克制发丝位移的收口微调；壳层真实可见窗口 A/B 抓帧目视无异常。v328 重打包合入 v328 引擎 DLL（`b041887`，v0.159）：在左右上臂各新增一枚 r0.034 叶片卷发护挡球（世界中心 `(±0.19,1.33,-0.12)`，局部 `(±0.06436,0.08144,-0.09453)`），实际命中球 15→17；同一离线全 pairs 脚本复算 5 姿态总交叉 451/1315/1807/1315/1546 → 334/1315/1807/1315/1546（静止 −117 对 / −25.9%，四档转头不变），最大顶点位移 3.31/2.97/3.94/1.64/1.19 cm 与 rB 完全持平，均值 0.85/0.77/0.63/0.43/0.35 cm（静止再降 0.3 mm），满足克制发丝位移；真实可见窗口 5 场景 A/B 抓帧目视无异常、启动日志 17 球。v329 重打包合入 v329 引擎 DLL（`6757c0c`，v0.160）：仅将右臂叶片卷发护挡球从世界 `(-0.19,1.33,-0.12)` 微调至 `(-0.19,1.32,-0.13)`（局部 `(-0.07436,0.08144,-0.10453)`，仍 r0.034；左臂 r0.034 不动），针对 v328 残余非对称卷发簇；同一离线全 pairs 脚本复算 5 姿态总交叉 334/1315/1807/1315/1546 → 294/1315/1799/1315/1546（静止 −40 对 / −12.0%，`headY+30` −8 对），最大顶点位移 3.31/2.97/3.94/1.64/1.19 → 3.72/2.97/4.00/1.64/1.19 cm（静止 +4.1 mm、`headY+30` +0.6 mm，单姿态峰值增幅 ≤4.5 mm），均值 0.85/0.77/0.63/0.43/0.35 → 0.87/0.77/0.63/0.43/0.35 cm（静止 +0.2 mm），仍属克制发丝位移；真实可见窗口 5 场景 A/B 抓帧目视无异常、17 球。v330 重打包合入 v330 引擎 DLL（`6a824cc`，v0.161）：左叶片护挡球半径 0.034→0.037、世界中心随 v329 方向移至 `(+0.19, 1.32, -0.12)`（局部 `(0.07436, 0.08144, -0.09453)`），并在左右上臂各新增一枚上卷发护挡球：LeftArm 世界 `(+0.17, 1.40, -0.14)` r0.048（局部 `(-0.005643, 0.061444, -0.114528)`）、RightArm 世界 `(-0.16, 1.40, -0.13)` r0.044（局部 `(0.005643, 0.051444, -0.104528)`）；实际命中 17→19 球。同一离线全 pairs 脚本复算 5 姿态总交叉 294/1315/1799/1315/1546 → 216/1315/1779/1315/1546（静止 −78 对 / −26.5%，`headY+30` −20 对，其余三姿态不变；合计 −98 对）；最大顶点位移 3.72/2.97/4.00/1.64/1.19 → 3.73/2.97/3.68/1.64/1.19 cm（静止 +0.1 mm、`headY+30` −3.2 mm），均值 0.87/0.77/0.63/0.43/0.35 → 0.92/0.77/0.48/0.43/0.35 cm（静止 +0.5 mm、`headY+30` −1.5 mm），均满足单姿态峰值 ≤4.5 mm、均值 ≤0.9 mm 的克制口径；真实可见窗口 5 场景 A/B 抓帧目视无异常、日志 `19 spheres`。v331 重打包合入 v331 引擎 DLL（`988bf2d`，v0.162）：仅把左上卷发护挡球由世界 `(+0.17, 1.40, -0.14)` r0.048 收紧为 `(+0.165, 1.40, -0.11)` r0.052（局部 `(-0.005643, 0.056444, -0.084528)`；其余 18 球不动）；同一离线全 pairs 脚本复算 5 姿态总交叉 216/1315/1779/1315/1546 → 151/1315/1779/1315/1546（静止 −65 对 / −30.1%，四档转头不变；相对 v327 rB 451 基线静止 −300 对 / −66.5%）；最大顶点位移 3.73/2.97/3.68/1.64/1.19 cm 完全持平（静止增幅 0），均值 0.92/0.77/0.48/0.43/0.35 → 0.97/0.77/0.48/0.43/0.35 cm（静止 +0.5 mm，≤0.9 mm 口径）；真实可见窗口 5 场景 A/B 抓帧目视无异常、日志 `19 spheres`。v332 重打包合入 v332 引擎 DLL（`b2ad8aa`，v0.163）：在 RightArm 新增一枚下卷发护挡球，世界中心 `(-0.20, 1.325, -0.12)` r0.036（局部 `(-0.069357, 0.091444, -0.094528)`），其余 19 球不动，实际命中 20 球；同一离线全 pairs 脚本复算 5 姿态总交叉 151/1315/1779/1315/1546 → 129/1315/1779/1315/1546（静止 −22 对 / −14.6%，四档转头不变；相对 v327 rB 451 基线静止 −322 对 / −71.4%），最大顶点位移 3.73/2.97/3.68/1.64/1.19 → 4.07/2.97/3.68/1.64/1.19 cm（静止 +3.4 mm ≤4.5 mm）、均值 0.97/0.77/0.48/0.43/0.35 → 0.98/0.77/0.48/0.43/0.35 cm（静止 +0.1 mm ≤0.9 mm）。

## 3. 已完成验证

| 项 | 结果 | 证据 |
|---|---|---|
| VRM lint | `meshes=15 prims=31 tris=119661 joints=188 morphs=95 \| OK` | 台账节 232 / v227 |
| asset_guard | 扫描 3678 / manifest 3680 / 黑名单 30 / 感知哈希 28 → OK | 台账节 232 / v227 |
| 16 机位差分 vs v215 | TOTAL 1260 px（仅手部相关机位变化，其余 11 机位 0） | 台账节 232，`build/route_b/v218_*` |
| UDP 四情绪实收 | happy / surprised / sad / neutral 全收（48124） | 台账节 232，`v218_udp.log` |
| 性能（60 帧×5，有窗） | idle 66.6–70.9 fps，walk 65.4–74.0 fps，p50 1.27–1.86 ms | 台账节 232，`v218_perf_*.json` |
| 长序列 headless | idle 1200 帧 518.7 fps / RSS 194.9 MB；walk 1200 帧 563.1 fps / RSS 194.8 MB；hitch 1 | 台账节 246 |
| 尾×裙穿模（idle/walk 120 帧） | 动态新增交叉 0/120 | 台账节 234–235，v220/v221 |
| 强拖拽扫描（30–240 px） | 尾×m6p0 恒 55、独立新增 0；发×衣片肩峰值 952–990 后饱和 | 台账节 238–239，v224/v225 |
| 发肩静态接触定位 | 后颈隐藏接触 65 对 + 前侧长发束贴衣 885 对（仅占肩区头发顶点 2.8%）；离线外推 15 mm 仍剩 620+ 对，确认局部推点不可行 | 台账节 240、244，v226/v230 |
| 候选包构建/门禁 | WGM gate 通过（WGM1，哈希见上） | 台账节 247，v233 |
| 候选包端到端冒烟 | 临时目录静默安装 exit 0 → 安装后 wgm/exe 哈希一致 → 包内 headless exit 0、抓帧 vs `v218_0.png` diff>30=0 px / maxabs=1 → 静默卸载 exit 0、生产卸载键已删除 | 台账节 247，`v233_prod_candidate_report.txt` |
| 刷新包端到端冒烟（v294 历史） | 包内壳 `e86551b0…74c7b` / `wg3d.dll` v0.152.0；静默安装 exit 0 → 包内 headless 0 号机位 diff>30=0 px / maxabs=1 → 安装副本真实可见窗口点击 `(210,60)`：`Head(proximity)` → `triggered` → `RightArm ready target=(-0.201,1.697,0.050)` → `finger chains 4/4 ready` → `Dynamics release`，`no usable=0` → 静默卸载 exit 0、卸载键删除 | 台账节 309，`build/route_b/v294_release_refresh/` |
| v309 重打包与安装副本复验 | 包内 `whale3d.exe` `c86e9f7d…242afecf`（v308）与 `wg3d.dll` `df7b1004…5d4b0dfb`（v0.153.0），`whale_girl.wgm` `0ef77d6a…e52975`；生产包静默安装 exit 0、哈希逐项一致 → 安装副本真实托盘 E2E `BLINK_FIX_OK`（12/12，虹膜蓝像素基线 24→Blink 0→Open 22→Auto 24，动画/隐藏显示/退出通过）→ 静默卸载 exit 0、卸载键移除；dev 包静默安装 exit 0、哈希一致、卸载 exit 0 | 台账节 321，`build/route_b/v309_release_refresh/` |
| v312 重打包与安装副本回归 | 包内 `whale3d.exe` `f5eb30d2…949822f`（v311）与 `wg3d.dll` `df7b1004…0adbf`（v0.153.0）；生产包静默安装 exit 0、四项哈希一致 → 安装副本 `installed_blink_e2e.py` 输出 `BLINK_FIX_OK`（12/12）且 `installed_dropin_queue_e2e.py` 输出 `DROPIN_QUEUE_OK`（两次 `1015`、两次 from/landed/squash、rect 回原位、exit 0）→ 卸载 exit 0、卸载键移除；dev 包静默安装 exit 0、哈希一致、卸载 exit 0；GitHub 5 资产 digest 与本地一致 | 台账节 324，`build/route_b/v312_release_refresh/` |
| 可见窗口 10 分钟 soak | 600 s（35952 ticks）真实可见窗口、30 次 OS 鼠标点击 `(210,60)`：`pick/proximity/triggered/RightArm ready/fingers 4/4/release` 均 30，`no usable=0`；fps 中位 27.8（末 29.0），稳态 RSS 174.7→175.1 MB（峰值 175.2），句柄首 379/末 367（峰值 379），窗口响应 40/40、可见 40/40，WM_CLOSE exit 0 | 台账节 310，`build/route_b/v295_visible_soak/soak_summary.json` |
| chibi 可见窗口 soak | 300 s 真实可见窗口、15 次 OS 点击 `(210,100)`：逐次核对 15/15，`pick/triggered/UpperArm.R ready/finger frame unavailable/release` 均 15，`no usable=0`；fps 中位 30.0，稳态 RSS 111.6→111.4 MB，句柄 386→374，响应/可见 20/20，exit 0 | 台账节 311，`build/route_b/v297_chibi_soak_clean/chibi_soak_summary.json` |
| 可见窗口漫步 / 拖拽 | 漫步 88 px/s 右缘折返（x 最高 1496/上限 1500）、拖动 `(-140,-90)` 精确跟随、按住 1.2 s 漂移 `(0,0)`、松开 1.5 s 恢复漫步 `-144 px`；拖拽 body 命中不触发摸头，漫步中快速点脸触发摸头 1/1（右臂+四指 4/4），`no usable=0`，exit 0 | 台账节 312，`build/route_b/v298_wander_drag/wander_drag_summary.json` |
| 可见窗口 chibi 漫步 / 拖拽 | 漫步 x 1420→右缘 1500 折返（采样 1176–1500），行进中点击面部 `(210,100)` 触发摸头 1/1（`UpperArm.R ready=1 / finger frame unavailable=1`）并继续行走 `-84 px`；静止身体 `(210,220)` 命中 `Chest kind=body` 不触发摸头，拖动 `(-140,-90)` 精确跟随、按住 1.2 s 漂移 `(0,0)`，exit 0 | 台账节 313，`build/route_b/v300_chibi_wander/chibi_wander_summary.json`、`build/route_b/v301_chibi_drag_static/chibi_drag_static_summary.json` |
| 可见窗口空投落地 | `WHALE3D_DROPIN=1`：成人/chibi 均从屏幕上方 `y=-580` 自由落体 1010 px 回 `y=430`，轨迹单调加速，落地 `impact=2340/2297 px/s` 并触发 `squash impulse=1.00 fx=on`；落地后窗口 rect 稳定不漂移，点击头部摸头 1/1（`no usable=0`），exit 0 | 台账节 314，`build/route_b/v302_dropin/dropin_adult_summary.json`、`dropin_chibi_summary.json` |
| 可见窗口托盘菜单 | 真实右键打开原生菜单并逐项选择：`让她走走` on（x 1420→右缘 1500 折返 1418）/ off（`dx=0`）；`空投下来` 从 `y=-580` 落 1010 px 回 `y=430`（impact 2253 px/s、squash fx=on）后摸头 1/1；`设置…` 弹出真实设置窗并可关闭恢复；`退出` exit 0、无残留 | 台账节 315，`build/route_b/v303_tray_menu/tray_menu_summary.json` |
| 可见窗口 UDP 情绪链 | 真实 UDP 发送 happy/neutral×3/sad/surprised 均 `Emotion:` 应用成功，surprised 未被白名单忽略且 `speaking=true level=0.8` 同时口型 `mouth=0.76`（抓帧睁眼/张嘴可见）；非法 `bogus` 被 `Emotion ignored` 拒绝，exit 0 | 台账节 316，`build/route_b/v304_emotion_udp/emotion_udp_summary.json` |
| 可见窗口 UDP 形态切换 | `--form2=chibi` 启动：仅 `form` 包被丢弃；`neutral+form=chibi` 切到 0.72x chibi（全帧差 68,226 px），`surprised` 及 `surprise/shock/shocked` 四个写法均被接受，`form=adult` 切回成人（与初始差 11,108 px）；`form=dragon` 记录 `Form ignored`，exit 0 | 台账节 317，`build/route_b/v305_emotion_form/emotion_form_summary.json` |
| 可见窗口 UDP 高级字段 | 一次 UDP 包带 `gaze/lean/performance`：日志 `gaze=(0.60,0.30)@0.90 lean=(0.40,-0.20)@0.80 perf=1.50x/1.40/1.70/0.50/1.30x/0.80x`，抓帧头倾侧身可见；`viseme aa/ou/ee` 三个口型各生效（口部红像素 50/15/60 vs 中性 8），抓帧圆张/小圆/宽张可辨；`card=expression/pat ttl=1500` 输出 `Sprite card: expression/pat ttl=1500ms` 且右下角出现 2D 摸头卡片，TTL 后消失，exit 0 | 台账节 318，`build/route_b/v306_emotion_extras/emotion_extras_summary.json` |
| 可见窗口托盘子菜单与隐藏/显示 | 真实右键+键盘逐项：表情 Auto/Open/Blink/Smile 四项各命中 1 次（`face=smile` 抓帧笑口 mouth_red 67 vs 基线 14）；动画 walk/idle 各命中 1 次（`Tray clip:`/`clip=` 均切换）；隐藏窗口后进程存活，真实左键点击托盘图标恢复可见且 rect 精确回原位；退出 exit 0 | 台账节 319，`build/route_b/v307_tray_submenus/tray_submenus_summary.json` |
| 可见窗口 ARKit Blink 修复（v308） | 壳层 `face_mode.h` 用 `setMorph("EyeBlinkLeft/Right",1.0)` 锁定闭眼、切其他表情释放。真实托盘子菜单 `BLINK_FIX_OK`（12 项检查全 true：Blink 眼虹膜蓝像素 `eye_cyan` 27→0，Open/Auto 回 25）；真实设置窗路径 `SETTINGS_BLINK_OK`（下拉选 Blink 后 `eye_cyan=0`，改选 Open 后 25）；`WHALE3D_FACE=blink` 启动 `eye_cyan=0`；均 exit 0、无残留 | 台账节 320，`build/route_b/v308_blink_fix/` |
| 可见窗口 chibi v47 托盘/设置复验（v310） | chibi 托盘主脚本 `CHIBI_TRAY_OK`（12/12）：表情 Smile/Blink/Open/Auto 与动画 walk/idle 子菜单逐项命中（`face=blink` 抓帧纯白眼像素 `eye_white` 基线 32→0、Open 38 恢复，Smile 34 睁眼），隐藏窗口/托盘左键恢复 rect 回原位、退出 exit 0；设置窗路径 `CHIBI_SETTINGS_OK`（8/8）：选 Blink 应用 `eye_pupil` 14→5，改选 Open 后 32，exit 0 | 台账节 322，`build/route_b/v310_chibi_tray/` |
| 可见窗口 chibi v47 漫步中拖拽（v313） | `WHALE3D_WANDER=1`、`WHALE3D_WANDER_SPEED=24`：x 1421→1489 漫步；真实拖拽身体 `(210,220)` 命中 `Chest kind=body`、位移 `(-140,-90)` 精确、按住 1.0 s 漂移 `(0,0)`（wander 暂停）、松开恢复行走 `+33 px`；行走中点击 `(210,100)` 命中 `Head(proximity)` → `UpperArm.R ready target=(0.182,1.544,0.085)`、`finger frame unavailable`，`no usable=0`、`Dynamics release=2`，exit 0 无残留 | 台账节 325，`build/route_b/v313_chibi_wander_drag/` |
| 可见窗口 chibi v47 下落抓取取消 + 双空投排队（v314） | `WHALE3D_DROPIN_GRAVITY=700`：首次托盘 1015 下落，0.86 s 时真实左键抓身体 `(210,220)` 命中 `Chest kind=body` → `drop: cancelled, the pet is in hand`，抓后 `landed=0/squash=0`；松手后连续两次托盘 1015（第二次在下落中）→ 总 `from=3 / landed=2 / squash=2 / cancelled=1`，`final_rect == post_drag_rect`，exit 0 无残留 | 台账节 326，`build/route_b/v314_chibi_drag_dropin/` |
| Toon 描边开关壳层 A/B（v315） | 当前壳新增 `WHALE3D_TOON_OUTLINE_PX`（0..4，默认 0 关闭），发布默认保持亮色 2-band Toon 无描边；真实可见窗口 v3.4.3-test 安装包 payload 119,661 tris 发布模型四档抓帧：`std`、`toon0`、`toon_px1`、`toon_px2`（误用工作树 67,928 tris 旧模型的 run 归档 `old_67k_model_run/`），日志确认默认 `outlinePx=0.00` 无 outline pass，px1/px2 注册 `builtin outline (toon=1 pixels=1.0/2.0)`；1–2 px 描边在发丝/围裙带/荷叶边内侧产生明显粗黑边与锯齿，判定发布默认保持关闭；安装副本默认启动日志 `Release toon: bands=2 shadow=0.10 rim=0.20 outlinePx=0.00 faceLift=0.95` | 台账节 327，`build/route_b/v315_toon_outline/` |
| v315 安装副本双回归（v316） | 生产包静默安装 exit 0，安装副本 `whale3d.exe` `ccb1277e…f928c6`、`wg3d.dll` `df7b1004…5d4b0dfb`、`whale_girl.wgm` `0ef77d6a…d52975` 一致；安装副本 `installed_blink_e2e.py` `BLINK_FIX_OK`（12/12）与 `installed_dropin_queue_e2e.py` `DROPIN_QUEUE_OK` 双通过、exit 0 无残留；卸载 exit 0 | 台账节 328，`build/route_b/v316_installed_v315/` |
| v321 重打包与安装副本双回归（v320 DLL） | 包内 `wg3d.dll` `96f0da9a…f68b6a`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 13 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；GitHub 5 资产 digest 与本地一致 | 台账节 333，`build/route_b/v321_repack_v320/` |
| v324 重打包与安装副本双回归（v323 DLL） | 包内 `wg3d.dll` `6ff7cf34…28b6`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 15 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 335–336，`build/route_b/v324_release_v323/` |
| v326 重打包与安装副本双回归（v325 DLL） | 包内 `wg3d.dll` `0b3bde4a…1555`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 15 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 337–338，`build/route_b/v326_release_v325/` |
| v327 重打包与安装副本双回归（右肩后球 v0.158 微调 DLL） | 包内 `wg3d.dll` `74cd0208…54c2`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 15 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 339，`build/route_b/v327_shoulder_rb/` |
| v328 重打包与安装副本双回归（叶片卷发护挡球 v0.159 DLL） | 包内 `wg3d.dll` `48badb24…a6b5`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 17 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 340，`build/route_b/v328_leaf_guard/` |
| v329 重打包与安装副本双回归（右护挡球 v0.160 微调 DLL） | 包内 `wg3d.dll` `76e5e802…10e6`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 17 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 341，`build/route_b/v329_right_leaf_asym/` |
| v330 重打包与安装副本双回归（v0.161 上卷发护挡球 DLL） | 包内 `wg3d.dll` `efb35ba9…67c5`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 与本地一致；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 19 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 342，`build/route_b/v330_upper_guards/` |
| v332 重打包与安装副本双回归（v0.163 下卷发护挡球 DLL） | 包内 `wg3d.dll` `ab36f785…e0ac`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975`；安装副本三件与包内一致（DLL/WGM 同工作树）；生产包静默安装 exit 0，安装副本真实日志 `Spring colliders: 20 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 与 `DROPIN_QUEUE_OK` 均通过、exit 0；dev 包安装/卸载 exit 0；两枚 Setup NotSigned；GitHub 5 资产 digest 与本地一致 | 台账节 344，`build/route_b/v332_tight_right/` |

## 4. 已知限制

- 安装包未签名（SignPath 申请被拒），首次运行可能触发 SmartScreen；发布时必须附 SHA256 与手动校验说明。
- 前侧长发束与女仆装前胸/肩线为模型自带贴合（v332 下卷发护挡球 v0.163 后静止 129 对交叉；v331 左上卷发护挡球收紧 v0.162 为 151 对，v330 上卷发护挡球 v0.161 为 216 对，v329 右护挡球微调 v0.160 为 294 对，v328 叶片卷发护挡球 v0.159 为 334 对，v327 右肩后球 v0.158 微调为 451 对，v325 r0.092 为 490 对旧口径、同脚本复算 488 对，v323 r0.085 为 707 对，v320 静态 885 对，约占头发 1.6% 顶点）；正常 idle/walk 不恶化，极端甩窗时存在有限滑动换对（峰值约 +10%），尾×衣片始终零新增。局部外推补丁已被离线模拟否决。
- 身体大角度急摆已有离线 LBS 上界扫描（台账节 254）；引擎内实时大角度急摆仍无逐帧碰撞体定量，且 self 采样路径会跳过 `applyNodeRotationOverrides()`（`usesOzz=0`），需改私有仓引擎后再补测。
- 拇指 6 根骨仍零权重（拇指为 61v 凸起、无独立指管）；运行侧手势已接入摸头（右臂 + 四指 IK），其他手势/双手互动尚未接入。
- 许可口径：公开 `main` 分支为 MIT 历史归档，3D 引擎源码在私有仓、后续版本为 PolyForm Noncommercial；B 类署名/演示素材核准前不入公开仓。

## 5. 发布状态与后续确认

- 已发布：GitHub Pre-release `v3.4.3-test`（https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test），挂载刷新后的生产安装包、`.sha256` 侧车与便携 zip。
- B 类署名/演示素材仍未入公开仓，需人工核准。
- 私有仓壳已接入摸头手势（v293，`d2e71d3`）与 ARKit Blink 壳层修复（v308，`40d99ca`）；引擎 DLL 已合入 v322 发链中段推进（`2481997`）、v323 肩后双球（`1bd0b67`）、v325 半径加宽（`9156c86`）、v327 右肩后球微调（`f570c3d`，镜像 `26d74c9` 已在 main）、v328 叶片卷发护挡球（`b041887`）、v329 右护挡球微调（`6757c0c`）、v330 上卷发护挡球（`6a824cc`）、v331 左上卷发护挡球收紧（`988bf2d`）与 v332 下卷发护挡球（`b2ad8aa`）；细描边、self 采样器节点旋转修复等仍待拍板。
- 当前 `v3.4.3-test` 资产为 v332 重打包（v315 壳 + 护挡球 v0.163 DLL + v218 canonical 资产）；生产包与 dev 包均完成静默安装/卸载与安装副本 Blink/空投排队可见窗口回归。
- 若后续转为正式 Latest 发布，需再次确认版本号、签名状态说明与素材边界。


