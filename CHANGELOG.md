# 更新日志

只记录「用户能感知的变化」与对应的实测结果；内部重构不单独列。

## 2026-12-20：v3.4.3-test 刷新（内置摸头手势壳）

- GitHub Pre-release [`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test) 资产刷新（v315 重打包）：生产安装包 `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` 12,083,608 B / SHA256 `2192789683cf9f2e6d36a457c06b931120e58ce5331ee6865219cf1d01370942`；便携包 `whale3d-maid-v218-dev.zip` 11,686,517 B / SHA256 `d4613d2d3cbd35a6c11c7b6498d7970bd2fb389119bf5b97ac00c66d70414fb5`；dev 安装包 `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe` 12,083,613 B / SHA256 `95b53f02df5003c0723d8435475ea3095263cf43d654c160b65967fbf09a86ef`；安装包未签名。
- 包内更新：`whale3d.exe` 换为 v315 壳（含 v293 摸头手势、v308 ARKit Blink 修复 `40d99ca`、v311 空投排队修复 `2dd7810` 与 v315 可选 Toon 描边开关 `62b8cdf`，3,615,011 B / SHA256 `ccb1277e…3f928c6`），`wg3d.dll` 保持 v0.153.0（`df7b1004…5d4b0dfb`）；资产 `whale_girl.wgm` 仍为 v218 canonical（3,763,265 B / `0ef77d6a…e52975`）。
- v309 重打包冒烟：生产包与 dev 包均静默安装/卸载 exit 0、卸载键移除；安装后 exe/dll/wgm 哈希逐项一致；生产包安装副本真实可见窗口托盘 E2E `BLINK_FIX_OK`（12/12，虹膜蓝像素 `eye_cyan` 基线 24→Blink 0→Open 22→Auto 24，动画/隐藏显示/退出通过）；GitHub Release 资产 digest 与本地实算一致；证据 `build/route_b/v309_release_refresh/`。
- 实测：新包静默安装 exit 0 → 包内 headless 0 号机位 vs `v218_0.png` diff>30=0 px / maxabs=1 → 安装副本真实可见窗口点击 `(210,60)`：`Head(proximity)` → `triggered` → `RightArm ready target=(-0.201,1.697,0.050)` → `finger chains 4/4 ready` → `Dynamics release`，`no usable=0` → 静默卸载 exit 0、卸载键移除；dev 包安装/卸载与壳哈希一致。
- 可见窗口 soak：adult v218 600 s 真实桌面窗口 + 每 20 s 一次 OS 鼠标摸头共 30 次，`pick/triggered/RightArm/fingers 4/4/release` 均 30、`no usable=0`；fps 中位 27.8（末 29.0），稳态 RSS 174.7→175.1 MB、句柄 379→367，窗口响应/可见 40/40，正常退出 exit 0。chibi v47 干净复跑 300 s、15 次点击逐次 15/15 成功，`UpperArm.R ready / finger frame unavailable` 各 15、`no usable=0`，fps 中位 30.0、稳态 RSS 111.6→111.4 MB；证据 `build/route_b/v295_visible_soak/soak_summary.json`、`build/route_b/v297_chibi_soak_clean/chibi_soak_summary.json`。
- 可见窗口漫步/拖拽：`WHALE3D_WANDER=1` 下从 x=1420 走到右缘折返（峰值 1496/1500），身体拖动 `(-140,-90)` 窗口精确跟随且按住 1.2 s 漂移 0，松开后恢复漫步；拖拽 body 不触发摸头，漫步中快速点脸仍触发右臂+四指摸头 1/1，`no usable=0`，exit 0；证据 `build/route_b/v298_wander_drag/wander_drag_summary.json`。
- chibi v47 真实可见窗口补齐：漫步 x 1420→右缘 1500 折返（采样 1176–1500），行进中点击面部 `(210,100)` 触发摸头 1/1（`UpperArm.R ready=1 / finger frame unavailable=1 / no usable=0`）并继续行走 `-84 px`；静止身体 `(210,220)` 命中 `Chest kind=body` 不触发摸头，拖动 `(-140,-90)` 精确跟随、按住 1.2 s 漂移 `(0,0)`，exit 0；证据 `build/route_b/v300_chibi_wander/chibi_wander_summary.json`、`build/route_b/v301_chibi_drag_static/chibi_drag_static_summary.json`。
- 真实可见窗口空投落地：`WHALE3D_DROPIN=1` 下成人 v218 与 chibi v47 均从屏幕上方 `y=-580` 自由落体 1010 px 回到 `y=430`，落地 impact 2340/2297 px/s，触发 `squash impulse=1.00 fx=on`，落地后窗口位置稳定、点击头部摸头 1/1（`no usable=0`），exit 0；证据 `build/route_b/v302_dropin/dropin_*_summary.json`。
- 真实可见窗口托盘菜单：右键身体打开原生菜单并逐项选择——`让她走走` on（x 1420→右缘 1500 折返 1418）/ off（`dx=0`）；`空投下来` 从 `y=-580` 落 1010 px 回 `y=430`，落地后摸头 1/1；`设置…` 弹出 `鲸鱼娘 · 设置` 窗口并可关闭恢复；`退出` exit 0、无残留；证据 `build/route_b/v303_tray_menu/tray_menu_summary.json`。
- 真实可见窗口 UDP 情绪链：向 `127.0.0.1:47842` 发送 happy/neutral×3/sad/surprised 均被 `Emotion:` 应用（surprised 未被白名单忽略，睁眼抓帧 eye_white 73 vs 中性 55），surprised+`speaking=true level=0.8` 同时口型 `mouth=0.76`、抓帧大张嘴（mouth_red 61 vs 中性 8）；非法 `bogus` 被 `Emotion ignored` 拒绝，exit 0；证据 `build/route_b/v304_emotion_udp/emotion_udp_summary.json`、`emo_face_zoom.png`。
- 真实可见窗口 UDP 形态切换：`--form2=chibi` 下仅 `form` 包被丢弃；`neutral+form=chibi` 切到 0.72x chibi（全帧差 68,226 px），`surprised / surprise / shock / shocked` 四种写法均被接受，`form=adult` 切回成人（与初始差 11,108 px）；`form=dragon` 记录 `Form ignored`，exit 0；证据 `build/route_b/v305_emotion_form/emotion_form_summary.json`、`form_contact_sheet.png`。
- 真实可见窗口 UDP 高级字段：单个 UDP 包携带 `gaze/lean/performance`，日志逐项回显 `gaze=(0.60,0.30)@0.90 lean=(0.40,-0.20)@0.80 perf=1.50x/1.40/1.70/0.50/1.30x/0.80x`，抓帧可见头倾/侧身；`viseme` 的 `aa/ou/ee` 三个口型均生效（口部红像素 50/15/60，中性 8），抓帧圆张/小圆/宽张可辨；`card=expression/pat ttl=1500ms` 输出 `Sprite card: expression/pat ttl=1500ms` 并在窗口右下角显示 2D 摸头卡片，TTL 后消失；exit 0，证据 `build/route_b/v306_emotion_extras/emotion_extras_summary.json`、`extras_face_zoom.png`、`extras_contact_sheet.png`。
- 真实可见窗口托盘子菜单：表情 `Auto/Open/Blink/Smile` 与动画 `walk/idle` 均通过原生子菜单逐项命中（`face=` 与 `clip=` 状态切换、`smile` 抓帧笑口 mouth_red 67 vs 基线 14）；「隐藏窗口」使窗口不可见且进程存活，真实左键点击托盘图标后恢复可见并精确回到原位，退出 exit 0；证据 `build/route_b/v307_tray_submenus/tray_submenus_summary.json`、`tray2_menu_face.png`、`tray2_menu_clip.png`。已知缺口：成人 v218（ARKit）的 `Blink` 仅改状态名 `face=blink`，实际未闭眼（eye_white 49 vs 基线 49），已在 v308 修复（见下条）。
- 真实可见窗口 ARKit Blink 修复（v308）：壳层 `face_mode.h` 以 `setMorph("EyeBlinkLeft/Right", 1.0)` 锁定闭眼、切其他表情清空覆盖（私有仓 `40d99ca`，`whale3d.exe` 3,615,011 B / SHA256 `c86e9f7d…242afecf`，`wg3d.dll` 仍 0.153.0）。成人 v218 实收：托盘表情子菜单 `BLINK_FIX_OK`（12 项全 true，虹膜蓝像素 `eye_cyan` 27→0，Open/Auto 回 25）、真实设置窗选 Blink `SETTINGS_BLINK_OK`（`eye_cyan=0`，改选 Open 后 25）、`WHALE3D_FACE=blink` 启动 `eye_cyan=0`，均 exit 0、无残留；证据 `build/route_b/v308_blink_fix/`。
- chibi v47 真实可见窗口托盘/设置复验（v310）：托盘 `CHIBI_TRAY_OK`（12/12）——表情 Smile/Blink/Open/Auto 与动画 walk/idle 子菜单逐项命中（Atlas 脸纯白 `eye_white` 基线 32 → Blink 0 闭眼 → Open 38 恢复，Smile 34 睁眼），隐藏窗口进程存活、真实左键点击托盘图标恢复可见且窗口回原位，退出 exit 0；设置窗选 Blink 应用后 `eye_pupil` 14→5、改选 Open 后 32（`CHIBI_SETTINGS_OK` 8/8）；证据 `build/route_b/v310_chibi_tray/`、`face_zoom.png`。
- 空投二次请求与 v312 重打包：修复托盘「空投下来」在首次下落途中再次点击被落地清零吞掉的缺陷（`DropInState` 启动时消费请求、落地保留 pending，私有仓 `2dd7810`）；真实可见窗口 `DROPIN_QUEUE_OK`（成人 v218，`WHALE3D_DROPIN_GRAVITY=700`）：首次 `1015` 后 1.128 s 尚未落地时再触发 `1015`，日志顺序 `1015 → from → 1015 → landed/squash → from → landed/squash`，两次 from/landed/squash、最终 rect 回 `[1420,430,1840,1050]`、exit 0；证据 `build/route_b/v311_dropin_queue/`。v312 重打安装包（生产包 `417f5c6f…91fe` 12,078,290 B、dev 包 `f66d077b…933c` 12,078,295 B、便携包 `597c3f85…9f67` 11,685,201 B），安装副本 `BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK` 双回归通过、静默安装/卸载与卸载键清理 exit 0，GitHub 5 资产 digest 与本地一致；证据 `build/route_b/v312_release_refresh/`。
- chibi v47 漫步中真实拖拽闭环（v313）：`WHALE3D_WANDER_SPEED=24` 放慢漫步，真实 OS 鼠标在移动窗口上拖拽身体 `(210,220)` 命中 `Chest kind=body`，位移 `(-140,-90)` 精确、按住 1.0 s 漂移 `(0,0)`、松开恢复行走 `+33 px`；行走中点击 `(210,100)` 命中 `Head(proximity)` 触发摸头（`UpperArm.R ready target=(0.182,1.544,0.085)`、`finger frame unavailable`），`no usable=0`，exit 0 无残留；补足 v299 测试时序遗留，证据 `build/route_b/v313_chibi_wander_drag/`。
- chibi v47 下落抓取取消 + 双空投排队组合回归（v314）：真实托盘 1015 首次下落，0.86 s 时真实左键抓身体 `(210,220)` 命中 `Chest kind=body` → `drop: cancelled, the pet is in hand`（抓后 `landed=0/squash=0`）；松手后连续两次托盘 1015（第二次在下落中）→ `from=3 / landed=2 / squash=2 / cancelled=1`、`final_rect == post_drag_rect`，exit 0 无残留，证据 `build/route_b/v314_chibi_drag_dropin/`。
- Toon 描边开关壳层 A/B 与 v315 重打包：壳源码新增 `WHALE3D_TOON_OUTLINE_PX=<0..4>` 可选屏幕空间描边（默认 0 关闭，私有仓 `62b8cdf`），真实可见窗口四档抓帧（`std` / `toon0` / `toon_px1` / `toon_px2`）确认默认 2-band Toon 无 outline pass、亮色干净；1–2 px 描边在发丝/围裙带/荷叶边内侧出现明显粗黑边与锯齿，发布默认保持无描边。新包生产/dev 安装包与便携 zip 已重打，生产包静默安装/卸载 exit 0、安装副本壳哈希一致并启动确认 `Release toon: bands=2 shadow=0.10 rim=0.20 outlinePx=0.00 faceLift=0.95`，证据 `build/route_b/v315_toon_outline/`。
- v315 安装包安装副本双回归（v316）：生产包静默安装 exit 0，安装副本 `whale3d.exe` `CCB1277E…F928C6` / `wg3d.dll` `DF7B1004…0BDFB` / `whale_girl.wgm` `0EF77D6A…D52975` 逐项一致；真实可见窗口 `installed_blink_e2e.py` 输出 `BLINK_FIX_OK`（12/12：表情子菜单、闭眼视觉、动画 walk/idle、隐藏/托盘恢复、退出）与 `installed_dropin_queue_e2e.py` 输出 `DROPIN_QUEUE_OK`（二次空投排队、rect 复原）均 exit 0 无残留；卸载 exit 0、目录移除，证据 `build/route_b/v316_installed_v315/`。
- 已知限制不变：安装包未签名；拇指 6 骨零权重；运行侧仅摸头手势（右臂 + 四指 IK）接入，其他手势/双手互动未接；详见 [`docs/release-3.4.3-maid-v218.md`](docs/release-3.4.3-maid-v218.md)。

## 2026-12-19：v3.4.3-test 3D 女仆预发布

- GitHub Pre-release [`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test) 公开：资产基线 `v218`（`relaxedhands`），安装包 `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` 12,093,143 B / SHA256 `2915d341f9a8ffa0aba1c1ed7e98aeb326fc01e3be936a864bfd62aec5e3fe59`，另附 `.sha256` 与便携包 `whale3d-maid-v218-dev.zip`；安装包未签名。
- 观感与内容：女仆 3D 角色、双手 24 根手指骨预旋放松微卷手势、壳层亮色 2-band Toon（无描边，`WHALE3D_TOON=0` 可退回 Standard）、UDP 四情绪（happy/surprised/sad/neutral）实收、口型 RMS、36 条物理弹簧；硬约束 `15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs / 119661 tris` 未变。
- 验收：候选包静默安装→包内 headless 抓帧与基准 `v218_0.png` diff>30=0 px→静默卸载 exit 0；headless 1200 帧 idle 518.7 fps / walk 563.1 fps、RSS 约 195 MB；尾×裙动态新增交叉 0/120；强拖拽扫描尾×衣片恒 55、独立新增 0。
- 已知限制：未签名；前侧长发束与衣片有模型自带静态贴合；身体大角度急摆穿模定量、运行侧 8 链手指 IK/手势接入、拇指 6 骨零权重尚未闭环；详见 [`docs/release-3.4.3-maid-v218.md`](docs/release-3.4.3-maid-v218.md)。
- 发布后公开审计：匿名 API/发布页可达，release 正文无本地/私有路径，zip 匿名下载 SHA256 与 GitHub digest 一致。

## 2026-12-11：v3.1.3 ASR 安装包

- 本地 Whisper 默认从 small 切到 **base**：同一段 8 秒现场录音 base 1.15 秒、small 3.43 秒，文本一致；1.3 秒短句 base 输出「大肥鱼。」，small 幻觉成「看前期怎么样。」。small 仍可用 `WHALE_ASR_MODEL=small` 显式开启。
- 新增 `WhaleGirlPet.exe --mic-selftest`：真实 PortAudio 采集 + 置顶提示窗，不读现成 wav。安装版实测 3.05 秒、RMS 0.0608、识别「大肥鱼,你觉得今天天气怎么样?」、conf 0.857、ASR 1687 ms。
- 安装器升到 **3.1.3**，只带 base（145,217,532 B），不再带 486 MB small；`dist\WhaleGirlPet-Setup-3.1.3.exe` **276,507,001 B**。
- 静默安装 `build\install-test-asr-311`：exit 0，646,967,510 B / 802 文件；安装版 `--asr-selftest` conf 0.894、1733 ms。

## 2026-12-07：桌宠 30 fps 帧节流修复

- `3d/main.cpp` 的帧循环此前在 `SDL_GL_SwapWindow()` 之后才取 `now`，33 ms 睡眠叠加在约 16.7 ms 交换等待之后，桌宠长期停在 20–23 fps。
- 改为在循环开头取 `frameStart`，末尾用 `SDL_GetTicks() - frameStart` 计算 elapsed；交换等待进入 33 ms 预算。
- 同一资产 A/B：修复前 22.4–22.9 fps，修复后 29.8–30.6 fps；30 秒生产进程平均 30.04 fps。PresentMon display 平均 29.83 fps，显示间隔 >50 ms 为 3.7%。
- 详见 `docs/pet-frame-pacing-2026-12-07.md`；只改应用层帧循环，不改 `WhaleGirl3DEngine`。

## 2026-12-03：引擎边界与许可证

- `main` 改为 MIT 历史归档分支：删除 `3d/model.cpp`、`model.h`、`3d/third_party/ozz-animation-master`、3D 应用层源码与 `3d/build*.ps1`，README 不再教源码构建；预编译包从 Releases 下载。提交 `e4eebea`。
- 新版本（`feat/v3.3-observe` 及后续 Release）改为 PolyForm Noncommercial 1.0.0：允许学习/修改/非商业内部部署/非营利生态扩展，禁止收费 SaaS、售卖源码、收费产品与增值服务。旧 `v3.2.0-sprite` 及更早版本保留 MIT，见 `LICENSE-MIT` / `LICENSE-SCOPE.md`。
- 私有引擎仓库补 `LICENSE` 与 `THIRD_PARTY_NOTICES.txt`；公开 DLL 边界检查仍 `ok: true`。
- 安装器开始打包 `LICENSE-SCOPE.md`、`LICENSE-MIT`、`ASSET-NOTICE.md`、`THIRD_PARTY_NOTICES.txt`。
- v3.4 公开 Morph API：`setMorph` / `clearMorph` / `clearMorphs` / `hasMorph` / `morphWeight` / `morphNameCount` / `morphName` / `applyExpression` / `expressionName`，覆盖 65 个语义 target；预设 neutral/happy/sad/angry/surprised/relaxed/wink/sleepy/thinking/blink。私有引擎 `fe29b02`（v3.4 + P0-C 第二批合并），公开 DLL 3,463,302 B，SHA256 `6D2B156E...6ED1A3E7`；自动断言全 PASS，420×620 脸部对照见 `build/perf/v34c_expr_contact.png`。
- P0-C 第二批：cooked `.wgm` 的 no-context shutdown 已由 `test_swap_semantics` 覆盖；context rebuild 前后 pass 数断言为 `before=2 after=2 calls=24`；`RenderDevice` 拷贝改为 binding-only，不复制 readback PBO 名字。
- 桌宠身体接上私有动态引擎：`3d/main.cpp` 用 `DynamicsBody` 把左键点击、窗口拖动、边界软碰撞映射到 `whale` 根节点；私有引擎 `0b07128`，新 DLL 3,541,849 B，SHA256 `2E1FD255...ADC4B9`，公开头新增 `dynamics.h`。`3d/tools/test_dynamics_consumer.py --frames 60` PASS：baseline/impulse 同尺寸 420×620，差异 3,177 像素，`squash 1.0000 -> 0.9927`；实际窗口拖动记录到 `x=-0.0463` 的惯性位移。`whale_girl.wgm` 没有独立尾骨，尾鳍/胸鳍链本次不接，避免伪造骨骼映射。
- 边界弹簧真正可压：`setTarget` 的 clamp 从 bounds 同值放宽到 `±0.34/±0.27`，`setBounds` 仍是 `±0.22/±0.18`。`test_dynamics_consumer.py --frames 60` 增加第三路 `WHALE3D_TEST_BOUNDS=1`：目标 `(-0.34, 0.26)`，180 帧后 body 停在 `(-0.2200, 0.1684)`，x 正好 `minX`，y 受浮力平衡距 `maxY` 约 0.012；与 baseline 差异 34,332 像素。
- 拖动位移累积：`DragTarget` 用 0.90 泄漏积分窗口位移，不再只用单帧 delta；持续拖动时 target 能到 `±0.34/±0.27`，身体压到 `±0.22/±0.18` 边界，窗停后约 1 s 回中。第四路 `WHALE3D_TEST_DRAG=1` 模拟 6 px/帧左移，180 帧后 target `x=0.240`、body `x=0.2043`；`test_headless_smoke.py --frames 60` PASS。
- v3.3.0 可见冒烟（PID 292，420×620，2 小时）于 03:16 正常结束：无 crash/GL error，WorkingSet 从 55.4 MB 降到 52.3 MB，日志末行 `fixed-step ticks=426333 elapsed=7105.55`；这是可见冒烟通过，不等于 24h 长稳通过。

## v3.3.0-observe（2026-11-30，本地候选，未发布）

3D 身体从"给通用 VRoid 换皮"换成 humanforge 真人比例资产，并逐条消掉"侧面站不住"的硬伤。四条线各自闭环、各自提交，仓库已于 2026-11-30 转为 public，代码在 `origin/feat/v3.3-observe`；但**没有 tag、没有 Release、没有跑 24 h 浸泡**。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 资产替换 | `humanforge@0.8.1`（CC0）：`body.glb` 14,517 顶点 / 52 根 Mixamo 骨；代理发 `hair-long01`（3,314 顶点 + 1024² RGBA）、`eyebrows-eyebrow006`、`eyes-high-poly`。构建链固定 portable Blender 4.5.10 headless（系统 python 无 bpy） | VRM **3,117,976 B**、SHA256 `E488B91916F18152398EE111A6289AF76107A48A888D3835E41561F1A1BC5BA7`（第 11 行裙摆重绑后的最终提交态）；GLB 3,111,252 B；65 joints / 114 morph targets；合同 `pass=true` |
| 2 表情线 | `setFace` 新增 `joy`/`happy` 分支（原来直接不认，笑只靠皮肤微动）；`EXPR_LOCALIZE` + 局部锚点窗把形变限制在口周；`_glb_patch_hairstyle.py` 给 `Lips` 写 `baseColorFactor [0.66,0.40,0.39]`（原来嘴唇采样同一张皮肤图，笑时不变色） | `MouthSmileLeft` 509 顶点 / 中位 **1.95 mm** → 377 顶点 / **14.1 mm**；0° 像素差 joy **285** / sad **263** / angry **264**；四行矩阵 `docs/route-b-face-matrix-hair.png`（open/joy/sad/angry × −30/0/+30） |
| 3 后脑发壳 | 单点 `body.ray_cast` 只命中 358/3168 bins，180° 从头冠到后颈是空的；改为 `CAP_SAMPLE=verts` 顶点分箱（1258 hits / 857 bins）+ 后颈切线 `CAP_BACK_Z` + 按深度给厚度（前额 3 mm、耳后 12 mm） | 180° 从冠到后颈覆盖，无露头皮；`HAIR_BACK_FILL` 三次补片全败，默认 0 |
| 4 眼（球壳眼睑 + 虹膜） | 新增 `build_eye_lids.py`：R=11.6 mm 球壳眼睑带、超椭圆眼缝、6 mm 裙边；虹膜 `IRIS_K=1.42` / `PUPIL_K=1.18`；眨眼改成沿球面滑动（上 −15 mm / 下 +8 mm）；`Sclera` 写死 `baseColorFactor [1.00,0.955,0.945]`、`roughnessFactor 0.34`（原来巩膜采样邻近皮肤，渲染成灰珠子） | 闭眼不再露白线；虹膜白圈 2 mm → **<1 mm**；眼球不再"乒乓球外凸"（外凸不是球太大，是整个球轮廓露出来） |
| 5 弹簧链（转绿 CI 时发现） | 生成的 VRM 把 `VRMC_springBone.springs[].joints` 写成 0.x 的「对象数组」（`{"node":8,"hitRadius":…}`），VRM 1.0 要的是「节点索引数组 + 弹簧级参数」。cook 与引擎加载器都按 1.0 校验，所以日志长期是 `Model springs: 0 chains`——头发弹簧其实**从来没生效**。改成 1.0 schema（3 条链 `hairBack`/`pigL`/`pigR`，stiffness 1.3/0.95/0.95，drag 0.42/0.3/0.3） | 引擎日志 `Model springs: 3 chains, vrm=1, enabled=1`；`cook_assets.py` errors=0（`model=ok cards=18 warnings=2`）、`verify_content.py` ok=True |
| 6 胸衣重做 | 原 `ClothBodice` 是"没贴身的硬壳"：z=1.31 中缝处皮肤前缘 y=−0.104、胸衣前缘 −0.093，**比胸还靠里 11 mm**，侧视腋下外翻成鳍。九次后处理（夹紧、躯干参考径向拉、body 面抬升、掩膜、按距离删面、斜面 bisect、射线重算、shrinkwrap、高度场）全败后，改为量截面 + 数学 loft：z 0.995–1.330 每 5 mm 切片取半宽/前缘/后缘，40 档沿 z 平滑，96θ×18 行椭圆带，前侧 12 mm 鼓包补偿，贴肤 6 mm，向内 Solidify 2 mm | 3,456 顶点 / 3,456 面；90° 侧视鳍消失、无波纹；背面 Workbench 单物体校核已完全包住；正面两上角剩皮肤楔形为腋窝凹（见 `docs/1c-route-b-rebuild-spec.md` §十四） |
| 6 引擎表现 | 只替换几何/材质，不动 shader 与骨骼链 | 420×620、本机 GTX 1060 上 **28.5–29.7 fps**（与上一版同档）；`WHALE3D_CAM_YAW/RADIUS/HEAD`、`WHALE3D_FACE`、`WHALE3D_MORPH_TRACE` 抓帧链路不变 |
| 7 宿主收口 | 此前两个进程没有主人：Qt 侧从不拉起 `whale3d.exe`，3D 侧自己注册托盘/菜单/设置页，同时跑就是两个形象、两个托盘图标，杀掉一个另一个留孤儿。新增 `app/pet3d_host.py`（定位 exe、带 `WHALE3D_HOSTED=1` 拉起、2 s 巡检、退避重启上限 3 次、退出收尸、缺失即降级 2D）与 `3d/shell_ui.cpp` 宿主模式（跳过托盘注册与 `TaskbarCreated` 重建，保留子类化与点击穿透）。宿主模式暂为可选 `WHALE3D_PET=hosted` | 拉起后 `job=true`、日志 `ShellUi: hosted mode, tray suppressed (parent owns tray)` 且无 `Tray icon ready`；`stop()` 后 0 进程；`taskkill /F` 杀宿主后 0 进程（Job Object 生效）；直接双击 exe 仍打印 `Tray icon ready`（未回退） |
| 8 运行资产口径 | 引擎自 step 26.1 起 cooked-only，只加载 `assets/models/whale_girl.wgm`，仓库里却只有 `.vrm`/`.glb` 且 `*.wgm` 被本地忽略——用 CI 产物在干净目录启动直接 `exit 1`（`Cooked load failed (assets/models/whale_girl.wgm)`）。而 CI 的烟雾跑带 `--no-render`，正好跳过模型加载，所以一直是绿的。改用 `whale3d-cook.exe` 从当前 VRM 重 cook 并入库，打包补 `.wgm`，加两道闸门（stage 与 ZIP 都校验 `WGM1` 魔数与 ≥1 MB） | 新容器 **7,248,784 B**、55,126 三角形（旧容器 46,010，缺胸衣重做的 3,456 面）/ 61 joints / 114 morph；启动 `Cooked model loaded ...` + `Model loaded ...`，28.6–29.9 fps；胸衣正面水平上缘与两腋窝凹在新容器里可见（`build/route_b_visual/wgm_front.png`） |
| 9 发丝真的动起来 | 上一行最初写的"弹簧链未进容器"是错的：容器里 3 条链都在，日志字符串是 `Spring bones:`。真正的问题是三层叠加——① VRM 解析只取 `joints[0]`/`joints[1]`，三骨链被截成两骨；② 只旋转根骨、中段与尖端不动，看起来像硬棍；③ 全身发丝顶点只蒙皮到 Head/Spine，压根没绑 `HairBack*`/`Pig*`。引擎改为按父链取整条链、按骨分摊弯曲、cooked 也认 `WHALE3D_SPRING`，并用脚本把 2,722 个发丝顶点按高度重绑到三条链（0.045 m 分左右，头顶留 Head） | `Spring chain hairBack: HairBack1 HairBack2 HairBack3`（pigL/pigR 同）；`WHALE3D_SPRING_TRACE` 下尖端世界坐标随相位移动 **≤4.6 cm**（amp 0.30）；默认 0.10 rad 时同进程两帧差 0.029（SPRING=0 时 0.000）；静息位与旧资产像素差 0.0003（权重不改变静止外形） |
| 10 拖拽与呼吸 | 拖动窗口原来是"贴纸平移"：只有发丝链反应，躯干是刚体。改为 hips 按每帧窗口位移平滑倾斜（0.0032 rad/px 横向、0.0024 纵向，钳到 0.12/0.09 rad，松手自动回正）。待机呼吸偏移本来就走 self 槽位，但 0.012 rad 在 420×620 下是亚像素；提到 0.018/0.026/0.010 rad（spine/chest/head） | 拖拽（关弹簧隔离）帧差 **1.354**、松手回落 **0.000**；呼吸 1.6 s 帧差 **0.174**（旧幅度 0.000）；UDP 凝视 `--gaze-x 0.9 --gaze-weight 1` 帧差 **0.63**，证姿态偏移链路是活的 |
| 11 裙摆绑链 | 布裙原来只蒙皮到 Hips/Spine/Spine1，整块跟胯走。`build/_skirt_rig.py` 在 Hips 下加一条 4 关节中央链 `Skirt1..4`（y 1.02 → 0.60，z −0.02），追加到 skin（61→65 joints）并注册第 4 条 spring（stiffness 0.7 / drag 0.55 / gravity 0.18），把 `ClothSkirt` 低于 1.00 的 320 个顶点按高度重绑到链上（未动顶点仍留原权重）。围裙不绑：测试幅度下会整体翻到脸上。引擎 `initSprings` 给 `skirt` 单独振幅 0.08 rad（裙长 0.42 m，同角度摆幅是发丝的 3 倍） | cook `Springs mapped: 4/4 chains`、`65 joints`；静息位 4 根新骨的 world×IBM 平移残差 **0.000**（`build/_check_joints.py`）；amp 0.16 时 A/B 帧差 front **0.413** / side **0.873**，侧视裙摆向后张开、无撕裂/穿腿；正式 0.08 下 `spring[3] tipPos` 随相位移动、`fps 25.7–28.4` |
| 12 只读工具接线 | 骨架 `agentic_runtime` 此前没接聊天。新增 `app/agent_bridge.py`：注册 5 个只读工具（`time_now`、`memory_search`、`memory_facts`、`security_posture`、`security_cards`），系统提示按 `<tool name="...">{json}</tool>` 格式要求模型调用；`_finish_reply` 先过 `_agent_try`，执行结果以 `【工具结果】` 回填后再问一次模型（`rounds` 只回填一轮），未知/失败工具走「没查成」兜底，不把标签甩给用户。写工具仍未注册，权限门一律拒绝。解析兼容实测中模型写歪的三种形式：`tool name="x"{...}`（漏尖括号）、`<time_now></time_now>`（零参）、`<memory_search>{...}</memory_search>`（省 `tool name=`） | `agent_bridge_ok 7 tools_prompt 1 hit`；真实 `MemoryStore` 写入「我对芒果过敏」后 `memory_search` 命中；坏 JSON 原样保留、未知工具 `tool_error`、写工具 `permission_denied`；`agent_chat_flow_ok tool_round/no_tool_passthrough/unknown_tool_fallback`（离线，未启动 GUI）。真实 GLM-4-flash 两轮直连：问时间 → `<time_now></time_now>` → 工具返回 15:46 周一 → 最终「现在下午三点四十六分，是周一哦」；问过敏 → `<memory_search>{"query":"过敏"}</memory_search>` → 命中「我对芒果过敏，上次吃了起疹子」→ 最终「你对芒果过敏，吃了会起疹子」。真机窗口复核：问「现在几点了？」正确回 16:42 周一；问「我住在哪里？」库里没有这条，回答「真的不记得」不再编地址。真机发现 glm-4-flash 不会主动写工具标签，已补 `preflight()` 事实注入、历史去重与旧自答剔除 |

| 13 3D 测试安装器 | `installer/build_3d_installers.ps1` 新增 `3.3.0-observe` 包项，用 CI `46384981423` 的 ZIP 作 payload，AppId 隔离为 `WhaleGirlPet3D-Test-Observe`；测试构建默认目录改为 `%LOCALAPPDATA%\{AppId}`，不再落到真实 `F:\WhaleGirlPetApp` | Setup **7,041,236 B** / SHA256 `108A644FC82B2EC572FC088BAC07ADAD0D5CB50E73FECD48E4AEC5F4C6AE135D`；静默安装 exit 0，安装目录 `whale3d.exe` **1,379,840 B** / `56B42DD3...E99BD`、`whale_girl.wgm` **7,249,597 B** / `A6CFF46C...4CDDD`，与 payload 逐字节一致；真实安装时间戳前后不变；`--headless --frames=60 --no-render` exit 0 且 `Content manifest: verified package hashes`；同 payload 真实启动 28.6–29.5 fps、`Springs mapped: 4/4 chains`、`65 joints`、55,126 三角形；卸载 exit 0、注册表键删除、payload 清空。证据 `docs/installer-regression-v3.3-observe/` |

| 14 覆盖升级 | 独立 AppId `WhaleGirlPet3D-Test-Upgrade` 先装 3.2.0-sprite，再不传 `/DIR` 覆盖安装 3.3.0-observe，验证安装器能通过已有 AppId 认出旧目录而不是落到测试默认的 LocalAppData | 3.2 安装 exit 0（`whale3d.exe` 1,370,112 B / `3.2.0.0`）；3.3 覆盖 exit 0，同目录升级为 `whale3d.exe` 1,379,840 B / `3.3.0.0` / `56B42DD3...E99BD`、`whale_girl.wgm` 7,249,597 B / `A6CFF46C...4CDDD`，注册表版本 `3.3.0`；headless 60 帧 exit 0、`Content manifest: verified package hashes`；真实启动 `Springs mapped: 4/4 chains`、65 joints、55,126 三角形、26.2–28.9 fps；卸载 exit 0、键删除、payload 清空；真实 `F:\WhaleGirlPetApp` 全程保持 3.2.0.0 / 时间戳不变。证据 `docs/upgrade-regression-v3.2-to-v3.3/` |

边界：只在本机分支验证，未发 Release。3D 测试安装器已打包并回归；Python/Agent 不在这个安装包里。仍存在——眼缝与巩膜交界的暗环（像眼线）、闭眼褶的细亮线、无睫毛；额头正上方刘海卡边缘的深色横条；脸颊小暗斑；白围裙 2–3 个针孔点；胯部顶出约 4 px。胸衣上缘现在是**水平直线**，与原设计的宽弧领不同，恢复弧线需要"上缘贴体曲线 + 局部补面"。白围裙仍是硬片、没绑裙摆链。只读工具已在真实聊天窗口跑过：时间正确、记忆查空不编；双击开面板/单击摸头/拖拽位移也已实测。面板最小化期间到达的回复气泡，恢复后补画仍待复验。

## v3.2.0-sprite（2026-11-27，本地候选，未发布）

把 2D 表情/动作卡面真正接进 3D 渲染循环；24 小时浸泡由任务计划程序独立运行，结束前不把这一版标为长稳通过。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 卡面接线 | `3d/sprite.h/.cpp` 新增屏幕空间卡面层；`3d/main.cpp` 初始化、UDP `card`/`card_ttl_ms` 接线、每帧 `update/draw`、窗口 region 扩展 | 日志 `Sprite layer: ready (...\assets\2d_bridge)`；真实 `AssetBridge.action('wave', 2600)` → `source=P_2D card=action/wave`；`expression/happy` 与 `action/wave` 可见 |
| 2 三个渲染问题 | 修 UV 子矩形缺失（`uUvRect`）、模型遗留 culling（绘制前后保存/恢复）、`stb_image` 与 GL 纹理原点导致的上下颠倒 | 强制 alpha 帧从整张图集小卡网格变为单卡；纯红 quad 证明位置正确；卡面正向、右下角约 127×220 |
| 3 图集与协议 | `assets/2d_bridge/atlas.png` 1024×512、17 张 1x 卡；`manifest.json`；`check_2d_atlas.py`、`check_2d_manifest.py`、`emotion_bus_probe.cpp`、`test_protocol_fuzz.py` | 图集 QA 17/17：`max_alpha_mae=0.0`、`max_rgb_mae=0.005`、`max_coverage_delta=0.0`；manifest 17 卡、0 error、0 warning；协议 fuzz 通过 |
| 4 包与安装器 | `WhaleGirlPet.spec` datas 补 `assets/2d_bridge`；CI 的 ZIP 打包补复制；版本断言 `3.2.0.0`；生成 sprite 便携包与安装器 | exe 1,377,792 B，SHA256 `3B2BE72FE1823FF2BBDA2884A218EE538F19871A2641BC06FBFF056910E3635C`；ZIP 3,187,948 B，SHA256 `BF310AB7D82342463FAEA2CEB7408F64024FB7C9A51B7654F0F440666F5928BE`；安装器 4,791,434 B，SHA256 `510D182B7358E6A1601B085244D70F23724A236C6857D4FEF28AA4AD803E6C96`；静默安装/启动/卸载 exit 0 |
| 5 CI | 代码提交 `5f49dcb` 接 sprite；GitHub Actions 3D 构建 | run `45946695091` success；docs run `45947183087` success；CI ZIP 3,188,249 B，内部 exe 1,378,304 B，含 `assets/2d_bridge` |
| 6 24 小时浸泡 | 旧 agent-session 轮 8h26m 被外部终止；改用 Windows 任务计划程序 `WhaleGirlSoak24hSprite`，标签 `soak_24h_sprite_task` | 2026-11-27 13:51:03 启动，预计 2026-11-28 13:51:03 结束；当前 `status=running`，截至 15:40:35 共 **220 样本**、`healthy=true`；这是中段证据，**不是 24h 结论** |

边界：17 张卡只对 `expression/happy`、`action/wave` 做了 3D 可见验收，其余完成图集级/清单级离线 QA；卡面点击穿透尚未用真实坐标采样；2D PyInstaller 冻结包尚未打包后启动回归；安装器未上传 Release。sprite 是屏幕空间装饰，不替换 3D 骨骼/材质，也不进入点击命中区。发布前 gate 见 `docs/release-3.2.0-sprite.md`。

## v3.2.0-dev（2026-11-26 / 11-27，未发布）

3D 路线进入 v3.2.x 的第一小步：本机情绪参数总线打通 `emotion → face`，认知层仍未进入渲染进程。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 情绪总线 | 新增 `3d/emotion_bus.h/.cpp`，UDP 仅绑 `127.0.0.1:47832`；`WHALE3D_EMOTION_PORT` 可改端口 | `Emotion bus: udp://127.0.0.1:47832`；`{"emotion":"happy","intensity":0.8}` → `face=smile` |
| 2 注入与验收 | 新增 `3d/tools/send_emotion.py` 和 `3d/tools/emotion_accept.py`；后者启动、注入、截图 | 日志 `Emotion: happy intensity=0.80 source=acceptance face=smile`；`docs/_3d_emotion_neutral.png` 与 `_happy.png` 多次运行全窗 RGB 平均差 0.626–0.674 |
| 3 文案 | README / docs / 2D 可见字符串把“番茄钟”统一为“定时任务”；旧语音别名暂时保留 | README 中“番茄钟”计数 0；`app` 仅剩两条兼容别名；`py_compile` exit 0 |
| 4 体积与元数据 | 只新增系统 `ws2_32.dll` 依赖，不新增运行时 DLL；新增 `3d/whale3d.rc` 版本资源，产品名/版本与安装器一致 | step 1 exe 1,315,840 → 1,321,472 B（+5,632 B，其中 1,024 B 为版本资源）；`ProductName=WhaleGirlPet`、`ProductVersion=3.1.0.0`；未重打 3.1.0 ZIP/安装器 |
| 5 脸部交叉淡化 | shader 同时采 A/B 两帧并 `mix`；`setFace`/`toggleSmile` 走 0.16 s 过渡，自动眨眼仍瞬时；GL 增加 `glUniform1f` | dev exe **1,322,496 B**，SHA256 `5139593C63050D63572B4663763290274422975176923204B26D285C0C1EF769`；neutral→60 ms **0.121**、60 ms→happy **0.407**、neutral→happy **0.516**；截图 `_3d_emotion_crossfade.png` |
| 6 Python 侧标签与仲裁 | 新增 `app/emotion_bridge.py`：`P_USER(3) / P_LLM(2) / P_AUTO(1)` 固定优先级 + TTL；用户显式情绪、回复隐藏标签/词表、`EmotionState` 自动提示三路；`main.py` 在聊天发送/回复/情绪衰减处接入，`_polish_reply` 移除隐藏标签 | `tools/test_emotion_bridge.py` 6/6 通过；3.1.1 exe 实测 `Emotion: happy intensity=0.90 source=P_USER face=smile`、`Emotion: sad intensity=0.65 source=P_LLM face=open`；只改 Python，不改 3D exe |
| 7 TTS 播放保持 | `AudioManager` 新增 `speechStarted / speechFinished`，只在 TTS `speech=True` 路径触发；`main.py` 接到 `EmotionBridge.tts_active()`，播放时把最近一条 `P_LLM` 延到 30 s，结束/打断恢复 4 s TTL；`_on_speech_finished()` 额外 4.3 s 后补 `P_AUTO`，避免脸停在最后一句 | `tools/test_emotion_bridge.py` 7/7 通过；0.5 s WAV `play_file=True started=1 finished=1`；**真实 Edge TTS 11.544 s**：`speechStarted/Finished` 各 1 次，播放中段 `P_LLM ttl=30.0`，结束后 `P_AUTO`；3D 日志两次 `Emotion: happy intensity=0.90 source=P_LLM face=smile`；截图 `docs/_3d_tts_sync_app_mid.png`、`_app_after.png` |
| 8 2D 链路稳定性 | `audio_manager` 音频解码加 64 块上限、invalid buffer 立即退出；`main.py` 联网学习改用 `_WebRelearnBridge` 信号回主线程；`panel.append_chat` 隐藏时只进 pending、`refresh_panel` 合并同一轮刷新；`panel._tab_ambient` 改为切页懒加载天气，`shutdown_workers()` 退出时 quit/wait/terminate 天气/新闻/VL/迁移线程 | FakeDecoder 死循环测试调用 1 次退出；`build/test_panel_pending.py` 隐藏 61 条不增加、show 后 63 条；`tools/_perf_panel.py` open_panel 0.74 s / refresh 0.01 s；**Qt 退出 `0xC0000409` 根因已定位并修复**：`WeatherWorker` QThread 在面板构造时提前启动；`render_check` / `smoke_test` / 天气页退出均 exit 0 |
| 9 安全资料落地（P0） | `security_posture()` 扩到 UAC / RDP / SMBv1 / RemoteRegistry / Guest / 自动播放 / Office 宏 / Office 受保护视图 / WSH / 事件日志；`build_report()` 把 Guest 启用、自动播放未关、Office“启用所有宏”、Office 受保护视图关闭、WSH 未禁用、Security 日志过小/循环覆盖并入 issues；Security 无权限只出 info，不伪造大小；安全页展示 WSH、Office 受保护视图、System/Application 日志；`guard_core` 新增 H016/H017/H018 | `tools/test_guard_core.py` 21 条规则：`fw_off.cmd→H017`、`log_clear.ps1→H016`、`uac_off.cmd→H018`，`clean.ps1` 0 条；真机 `UAC=开/consent=5`、`SMBv1=未安装`、`RemoteRegistry=4`、`Guest=已禁用`、`自动播放=未显式关闭`、`WSH=可用/未显式禁用`、`Office=未安装`、`System/Application=20MB Circular`；`Security` 日志非管理员读不到，界面提示权限；综合评分 `62/100` |
| 10 防守知识并入安全管家（P2，P3 取消） | `app/security_cards.py` 保留 14 张防守知识卡（UAC/RDP/SMBv1/Guest/自动播放/Office 宏+受保护视图/WSH/日志/木马/Rootkit/注入/Kali/DDoS/钓鱼）；安全页删除“安全知识卡”“学习路线”两个独立入口，体检结果末尾直接带出 2 张命中卡；`security_learning.py`、学习路线索引和独立弹窗已移除；卡里只有信号+防护+依据，无工具命令/payload | `tools/test_security_cards.py` 14 张字段完整、无 `sqlmap/msfconsole/meterpreter/mimikatz/nc -e/bash -i/hping3/loic`；安全页测试断言出现“安全管家·相关防守知识”，不再出现旧入口；原 `tools/test_security_learning.py` 已随模块删除 |
| 11 Agentic 薄层（v3.3.x 骨架，未接聊天） | `app/agentic_runtime.py` 新增懒加载注册表/权限门/有限步循环；`app/agentic_tools.py` 把安全体检、防守知识注册成只读工具；不引入 LangChain/AutoGen，不预加载全部工具 | `tools/test_agentic_runtime.py` 通过：`describe` 不加载、read/write/dangerous 三态、`max_steps` 停止；`tools/test_agentic_tools.py` 通过：注册后 `security_cards`/`secscan` 不在 `sys.modules`，调用后才加载；本轮未接聊天主流程 |
| 12 intensity 包络（3D） | 协议新增 `curve.attack_ms/release_ms`（缺省 180/420 ms）；`emotionCurrent` 按 `dt/duration` 线性逼近；脸由 neutral 帧 0 与 smile 帧 2 按强度混合；`send_emotion.py` 支持曲线参数；新增 `WHALE3D_EMOTION_TRACE` 验收采样 | `tools/test_emotion_bridge.py` 8/8 通过；真实窗口 27.2 fps：0→0.8 约 182 ms、0.8→0 约 353 ms；全窗 RGB 差 neutral→60 ms **0.117**、60 ms→happy **0.414**、neutral→happy **0.521**；dev exe **1,324,544 B**，SHA256 `5D909D8B2F82BB65AF8966F623C0BFEFA18E86DF07D5F300D8E828DE24345119`；截图 `_3d_emotion_release.png` / `_after.png` |
| 13 gaze / body lean + 正常动画长跑（3D） | `emotion_bus` 增加可选 `gaze/lean` 嵌套字段（x/y、weight 夹紧，缺省回正）；`model` 在采样后、世界矩阵前改 `head/neck/spine/chest` 局部四元数，ozz 与 self 两路径都接；新增 `pose_accept.py`，`send_emotion.py` 增加 `--gaze-*` / `--lean-*`；新增 `emotion_longrun.py` 测正常 idle + 自动眨眼 | 90 秒长跑 alive，动画帧差 **0.284**，RSS 67.5 MB 稳定，CPU 33.4–36.9%，FPS 25.4–28.9（平均 27.76）；pose 全窗 RGB 差 neutral→gaze **0.948**、neutral→lean **1.600**、neutral→reset **0.641**；self 路径 **0.809 / 1.336 / 0.648**；骨骼日志 `head=5 neck=4 spine=2 chest=3`；dev exe **1,331,712 B**，SHA256 `A2FE019740E65D182AA2B3E79B9EB364259544AFB7ED02783472E2F28DA43792`；截图 `_3d_pose_*.png`、`_3d_longrun_*.png` |
| 14 防守知识转规则（安全管家） | 新增 `app/security_rules.py`：14 张 `security_cards.py` 知识卡逐张映射为 `KR-*` 规则（`card/title/level/weight/why/mode`）；9 条自动规则读 UAC/RDP/SMBv1/Guest/自动播放/Office/WSH/Security 日志/启动项与可疑进程，5 条证据依赖卡（Rootkit/注入/Kali/DDoS/钓鱼）标为人工核对；`secscan.build_report()` 的 posture issue 改由规则生成，issue 带 `rule/card`，报告新增 `knowledge_rules`；安全页显示“知识规则 14 条（自动 9 / 人工核对 5），命中 N 条”，命中项带 `[规则 KR-...]` | `tools/test_security_rules.py` 14/14 映射、良好姿态 0 命中、恶化姿态命中 9 条、人工 5 条保留；真机报告命中的 `KR-RDP-01 / KR-AUTOPLAY-01 / KR-WSH-01`，综合评分仍 **62/100**；`tools/test_security_cards.py` 14 卡/`rdp+office` 命中、`tools/test_security_posture.py` 通过、`tools/test_guard_core.py` 21 规则通过；离屏安全页 2001 字符，出现“知识规则”；真机截图 `docs/_security_rules_ui_win.png`（900×1100） |
| 15 ASR 单句输入（v3.2 最后一项） | 新增 `app/asr_service.py`：默认关闭、按钮/热键显式 `arm_once()` 后只开一次 SAPI `VoiceWorker`，结束自动关闭；`main.voice_listen()` 改走服务，结果仍由 `_on_voice()` 接住；`voice_cmd.recognize(min_conf=0.30)` 拦截静音/噪声低置信度假词，`text="" / reason="low_conf"`；`asr_service` 结果只走文本/情绪桥，不直接碰 3D | `tools/test_asr.py` 通过：默认关闭不创建 worker；SAPI 合成“打开面板”识别回“打开面板”（conf 0.377）；静音失败 `no_speech` 且无文本；噪声“阿丽阿娜”（conf 0.16）被低置信度门槛拦截；`build/test_asr_ui.py` 启动 off、成功文本进 chat、失败不产文本、手动触发 arm 一次；`3d/tools/asr_accept.py` 识别“别难过小一个”（conf 0.494）→ `P_USER happy 0.9`，3D 全窗 RGB 差 **0.527**（3.2.0.0 重建后复测），截图 `docs/_3d_asr_neutral.png`、`_3d_asr_happy.png` |
| 16 gaze/lean 平滑 + reset 残差归因 | `3d/model.cpp` 增加 gaze/lean 目标与 `*Current` 两套值，`updatePose(dt)` 用 180 ms attack / 420 ms release 线性逼近；应用层改用 current；新增 `WHALE3D_POSE_TRACE`。`pose_accept.py` 默认 `WHALE3D_SPRING=0` 隔离头发/尾巴次级弹簧，增加 60/120/200 ms 与 3 s 采样 | `WHALE3D_SPRING=0`（3.2.0.0 重建后复测）：neutral→gaze 60 ms **0.176** / 满值 **0.712**，lean 基线→lean 60 ms **0.314** / 满值 **1.160**，lean→release 120/200 ms **0.637 / 1.091**，neutral→reset **0.000**、3 s **0.000**、reset→reset 3 s **0.000**。默认弹簧下 reset 约 **0.4–0.8**（随弹簧相位变化；本轮 spring-on **0.413 / 0.707**，另次 **0.817 / 0.572**），但 `PoseTrace` 六个 current 全 0；对照证明残差来自 SpringBone 正弦相位，不是姿态层。dev exe **1,332,224 B**，SHA256 `AF46843D36A802049ED9ABEE90598E2875D604936B4759359A626741CB4D9D6A`（3.2.0.0 资源）；运行时负载 **7,069,035 B** |
| 17 10 分钟 3D 浸泡 | `emotion_longrun.py` 默认时长从 90 s 扩到 600 s，20 s 一轮 happy+gaze → lean → 空包回正，每 10 s 采 RSS/CPU，中段/结束截图；保留 `WHALE3D_LONGRUN_SECONDS` 覆盖 | `duration_s=600`、`alive_after_soak=True`；动画帧差 **0.284**；RSS 起 **67.6 MB** / 止 **67.8 MB**（全样本 67.2–67.9）；CPU 平均 **35.4%** / 峰值 **38.5%**；FPS **19.7 / 28.9 / 27.68**；截图 `docs/_3d_longrun_10m_mid.png`、`_3d_longrun_final.png`；这是 bounded soak，不是 24 小时结论 |
| 18 v3.2.0-dev 打包 | `3d/whale3d.rc` 版本资源升到 `3.2.0.0` 并重建 exe；用当前 exe 重打便携 ZIP；`installer/whale3d.iss` 以 `AppVersion=3.2.0`、`BuildSuffix=-dev` 编译测试安装包 | exe **1,332,224 B**，`FileVersion/ProductVersion=3.2.0.0`，SHA256 `AF46843D36A802049ED9ABEE90598E2875D604936B4759359A626741CB4D9D6A`；ZIP **2,814,755 B**（SHA256 `FDEFE4EAB2A17805664E4AE8DAE16CA3ADE28252D1A53650A067F564D9717B0C`），解压到干净临时目录启动，日志 `Model springs: 4 chains, vrm=1`、`Hit mask ready: 420x620 center_alpha=255`、`fps=26.5`、exit 0；安装包 **4,424,684 B**（SHA256 `7E859016691F0816AAD5A605C4035C37E9CF9D05653EF30C183F575874A8E5FF`）；安装器在临时目录完成全新安装/启动/卸载，并完成 3.1.2→3.2.0 覆盖升级/启动/卸载（各退出码 0，启动验收通过）；未动现有 3.1.2 安装 |
边界：三帧图集已能平滑交叉淡化，`intensity` 已有幅度和 attack/release 时间曲线，并用真实窗口 trace 验证；gaze/body lean 已作为可选姿态层接进 head/neck/spine/chest，但只是“转头”不是独立转眼，并已有 180/420 ms 平滑/回正包络；ASR 只做显式一次录音的单句 SAPI 输入，默认关闭，不是连续监听/流式识别，也没有音素级口型同步；`min_conf=0.30` 是本机短句实测门槛，换麦克风/环境需复测。10 分钟 bounded soak 覆盖单一 idle + 自动眨眼 + 周期姿态，不等于 24 小时浸泡。**本轮没有为了“继续”硬开新的 3D 功能**。3.2.0-dev 便携 ZIP 与测试安装包已生成并上传为 pre-release；安装器已完成临时目录全新安装/启动/卸载，并在临时目录完成 3.1.2→3.2.0 覆盖升级/启动/卸载；未动现有 3.1.2 安装。安全侧 P3 独立“学习路线”已取消；P2 的 14 张卡已转成 14 条规则，其中 9 条自动、5 条证据依赖卡保留人工核对，不把“没看到”写成“没问题”。Agentic 薄层只是骨架，未接聊天主流程，权限弹窗/持久化 trace 都没有。细节见 `docs/security-library-integration.md`、`docs/3d-emotion-bus.md`、`docs/v3.2-next.md`、`docs/agentic-v3.3.md`。

## v3.1.2（2026-11-27）

安装器可见名称与默认目录修正：应用统一叫“鲸鱼娘”，不再在安装器、窗口标题、托盘和设置页显示“3D”；默认安装目录从 C 盘改为 `F:\WhaleGirlPetApp`。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 应用名 | `installer/whale3d.iss` 的 `AppName / AppVerName / DefaultGroupName / UninstallDisplayName / SetupWindowTitle / VersionInfoDescription` 全部改为“鲸鱼娘”；3D 窗口标题从 `WhaleGirl 3D Placeholder` 改为 `鲸鱼娘`；托盘提示和设置页标题同步去掉“3D” | 安装器标题 `安装鲸鱼娘 3.1.2`；主窗口标题 `鲸鱼娘`；首屏不再出现“3D 主版” |
| 2 默认目录 | `GetPreferredDir()` 改为：已有 3D 安装时优先用其 `InstallLocation`；否则有旧版 2D 时用旧版目录；否则 F 盘存在时默认 `F:\WhaleGirlPetApp`；只有没有 F 盘才回退 `%LOCALAPPDATA%\WhaleGirlPet3D`。`DisableDirPage=no` 保留，目录页仍可改 | GUI 目录页实测路径框 `F:\WhaleGirlPetApp`，不是 C 盘；`Browse` 可用；已有 3D 自定义目录的隔离安装测试 exit 0 |
| 3 安装包命名 | 安装器输出改为 `WhaleGirlPet-Setup-{#AppVersion}.exe`，不再带 `-3D-` | 本次产物 `WhaleGirlPet-Setup-3.1.2.exe` |
| 4 CI | `.github/workflows/3d-build.yml` 版本校验改为 `3.1.2.0`，新增 FileDescription 不得含 `3D` 的断言，artifact 改为 `whale3d-v3.1.2-ci` | run `45861666963` 通过（53 秒）；CI exe 1,323,520 B，subsystem 2，ProductVersion `3.1.2.0` |
| 5 资产 | 用 CI artifact 的 exe/ZIP 重打 3.1.2 安装包 | exe SHA256 `F67F2E00EB1C12CF63A44CEB8A1ADBBD7C61166A6BD4E0D8102A315123E00E84`；ZIP 2,809,199 B / `A98008C569A4A5686FA136EA091C0D1EAB4B338058B6D97D23433EE6EB8273C3`；安装包 4,418,364 B / `96B1377F31220C5B603A2D4E8976491385B0D23FD27BF14F80AA70D898BFA699` |
| 6 安装链路修复（同日重建） | 新增 `GetExisting3DDir()`，优先读取 `WhaleGirlPet3D_is1` 的 `InstallLocation`；修复 `MigrateLegacy()` 的 `GetDateTimeString(..., '', '')` 导致的 Inno `Type Mismatch`；`Existing3D` 为真时跳过旧 2D 迁移检查 | 伪造已有 3D 目录静默安装 exit 0，`whale3d.exe` 落在已有目录；伪造旧 2D 最小目录迁移 exit 0；**真实 `F:\WhaleGirlPetApp` 18.673 GB → 18.501 GB 升级 exit 0**：`PrepareToInstall` 判定 legacy=1，`MigrateLegacy exit=0`，`whale3d.exe` 落盘，旧 `_internal`/`WhaleGirlPet.exe`/旧键移除，新键 `WhaleGirlPet3D_is1` 建立，`config.json`/`accounts.json`/`memory.db`/`knowledge.db`/`tts_cache` 原样保留；安装包 4,418,739 B / `5aece5a333a0af8b5d357f32ff1e10f4438614f976911e8ae81e68e124d0a3d2`；已替换线上 v3.1.2 Release，远端下载 SHA256 一致 |

边界：本轮只改安装器、窗口标题和发布包，不改渲染/动画功能。真实 18.673 GB 数据迁移已在本机执行通过，数据保留、旧 2D 程序与旧卸载登记移除；其他机器的真实数据未逐一实跑。安装包未签名；SignPath 申请当时在审核，后于 2026-11-27 未通过。

## v3.1.1（2026-11-26）

3D 发布链路修复：GUI subsystem、安装位置选择、旧版 2D 迁移、最小 3D CI。这个版本不改变渲染/动画功能，只把已能跑的 3D 壳变成可安装、可升级、可复现构建的包。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 终端框 | `3d/build.ps1` 明确加 `-mwindows`，把 PE subsystem 从 3 改为 2；`3d/main.cpp` 把运行日志写到 exe 同目录 `whale3d.log`，可用 `WHALE3D_LOG` 覆盖 | exe 1,323,520 B，SHA256 `CCCA98BB05BB40332DF80A3BFD0E11AEF71D926DFB60C0432C5C210218C832E0`；subsystem **2**；ProductVersion/FileVersion `3.1.1.0`；验收日志 `fps=26.5 update_us=8.23`，无额外控制台窗口 |
| 2 安装位置 | `installer/whale3d.iss` 恢复 `DisableDirPage=no`；`DefaultDirName={code:GetPreferredDir}`；检测到旧版 2D 时默认旧版目录，否则 `%LOCALAPPDATA%\WhaleGirlPet3D`；新增 `UsePreviousAppDir=no`，避免被上一次 3.1.0 的目录覆盖 | GUI 目检通过：安装向导显示 “Select Destination Location”，路径框默认 `F:\WhaleGirlPetApp`，Browse 可用；首屏显示旧版 2D 迁移提示 |
| 3 旧版 2D 升级 | 3.0.27 的卸载器 `InitializeUninstall()` 调用 `ExtractTemporaryFile()`，Inno 直接报 `Internal error: Cannot call ExtractTemporaryFile function during Uninstall.`，退出码 1；因此不再调用旧卸载器，改由 `installer/art/migrate_legacy.ps1` 迁移：先把 `config.json / accounts.json / memory.db / knowledge.db / accounts / voices / tts_cache / workspace / reports / quarantine / scripts / models / runtime / updates / ollama_library.json` 移到临时备份，删除 `_internal`、`WhaleGirlPet.exe`、`unins000.*`、旧快捷方式和旧卸载登记，再把数据移回原目录 | 在 `F:\WhaleGirlPetApp_migration_test` 的等价副本上实测：exit 0，data 全部保留，`_internal` / `WhaleGirlPet.exe` / 旧卸载键全部移除；真实 `F:\WhaleGirlPetApp` 未执行迁移，仍保留原数据 |
| 4 3D CI | 新增 `.github/workflows/3d-build.yml`：windows-latest，下载 w64devkit 2.11.0 + SDL3 3.4.20，调用 `3d/build.ps1`，校验 PE subsystem=2 和版本 `3.1.1.0`，打包 `whale3d-whale-girl-v3-ci.zip` 并上传 artifact | GitHub Actions 首次运行 `45854256592` 通过（53 秒），artifact exe 1,323,520 B、subsystem 2、ProductVersion `3.1.1.0`；release 使用的 exe 就来自这个 artifact |
| 5 包 | `3d/whale3d-whale-girl-v3.zip` 只保留 exe、SDL3.dll、README、第三方声明、VRM/GLB/atlas、placeholder 和 pet.ico | ZIP 2,809,167 B，SHA256 `4DB8C1D5884C069363C4F7F0B8BCE8DDA73D44D3D85242B18F687D6A6CA9794E` |
| 6 安装包 | 用 v3 ZIP 重打 `WhaleGirlPet-3D-Setup-3.1.1.exe`；安装器内含迁移脚本与新版向导美术 | 4,419,862 B，SHA256 `96FD16551759B8E493FABCBBE638ACA4F8B3292B40DCDE2B6F181C8EB078897C`；未签名；未做真实 2D 数据的完整升级实跑 |

边界：旧版 2D 的卸载器是**已安装产物**，无法在不重装老版本的情况下修好；v3.1.1 选择“迁移”而不是“调用旧卸载器”。如果安装器在迁移过程中被强制结束，备份目录 `WhaleGirlPetApp_userdata_<timestamp>` 会留在旧目录，脚本下次运行时可人工恢复。正式发布前仍建议先备份 `F:\WhaleGirlPetApp`。

## v3.1.0（2026-11-26）

3D 第一层“身体”落地：默认角色从 GLB 切到最小 VRM 1.0，加入 4 条两骨 SpringBone；ASR/LLM/TTS 尚未接入。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 VRM 角色格式 | `3d/tools/make_whale_girl_vrm.py` 从 `whale_girl.glb` 生成 `whale_girl.vrm`；`menu/model` 默认为 `.vrm`，失败回退 `.glb` 再回退 placeholder | `whale_girl.vrm` 351,708 B；`Model loaded: whale_girl.vrm`；19 humanoid bones + 4 条 spring 链 |
| 2 SpringBone 求解 | `model.cpp` 解析 VRM 1.0 / VRM 0.x / 命名链；每帧半隐式角弹簧；root 旋转 + tip 相对跟随；窗口位移 `setMotionInput` 作为惯性输入 | `Model springs: 4 chains, vrm=1`；`update_us` 稳态 8–9 µs；`WHALE3D_SPRING=0` 可 A/B 关闭 |
| 3 视觉验收 | `3d/spring_accept.py` 冻结基础 clip，分别跑 spring on/off 各抓 3 帧并逐像素对比 | 平均 RGB 差 0.797 / 0.765 / 1.523；第 2 帧头发区差 14.3、尾巴区差 96.7；截图 `docs/_3d_spring_on_*.png` / `_off_*.png` |
| 4 设置与默认路径 | 设置页模型项改为 `鲸鱼娘 v1 (VRM)`；默认加载 `.vrm`；in-place cache 对新路径仍生效 | 切 placeholder 首次 4–8 ms；切回 `.vrm` 0 ms；同一 PID、无子进程、exit 0 |
| 5 包与体积 | 新包 `whale3d-whale-girl-v2.zip`；exe 增加 13,312 B | exe 1,315,840 B；运行负载 7,052,651 B；ZIP 2,803,800 B，SHA256 `C76621D1856F092F859D9A97BE0DE64E70C56D3988E0DD6BD4F721D3422B871E` |
| 6 回归 | 真实鼠标点击穿透、托盘、in-place 换模沿用 v3.0.28 路径 | 透明角 underlay `BN_CLICKED id=1 count=1`；中心拖拽 `(1200,300)-(1620,920)` → `(1235,325)-(1655,945)`；私有字节 97,837,056 → 98,078,720 四轮不增长 |
| 7 Windows 安装器 | 新增 `installer/whale3d.iss` 与 `build_3d_installers.ps1`，从 v2 包构建 Inno Setup 安装包；默认装到 `%LOCALAPPDATA%\WhaleGirlPet3D`，无需管理员 | `WhaleGirlPet-3D-Setup-3.1.0.exe` 3,951,977 B，SHA256 `33A49BFD1335F105F7BF2B674EE74C6E29FBA1D29C660AFC7984F45500A2A88E`；静默安装/启动/卸载 exit 0，启动日志 4 chains / vrm=1 |

> 2026-11-27 修复重发：v3.1.0 Release 资产已替换为 GUI subsystem 的 `3.1.0.0` exe、2,805,751 B 便携包和 4,417,521 B 安装器；上面第 7 行是原包历史值，不再对应当前下载。修复包详情见 [`docs/release-v3.1.0-repaired.md`](docs/release-v3.1.0-repaired.md)。

## v3.0.28（2026-11-26）

3D 核心壳三项可用性收口；本次 Release 附 `whale3d-whale-girl-v1.zip`，2D 安装包不重建。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 真实鼠标点击穿透 | `3d/real_mouse_accept.py` 用 `SetCursorPos` + `mouse_event`，修正旧 ctypes WndProc 的 `LPARAM` 截断和 `FillRect` 调错库 | 透明角落 underlay `BN_CLICKED id=1 count=1`；角色中心拖拽 `(1200,300)-(1620,920)` → `(1235,325)-(1655,945)`；pet exit 0 |
| 2 Win11 托盘固定 | `ShellUi::promoteTrayIcon` 按 `ExecutablePath` 匹配 `NotifyIconSettings` 并写 `IsPromoted=1` | 实际路径 key `674768749172540869`；Explorer 重启后 `(1611,0)-(1643,48)` 精确裁剪为蓝发鲸鱼娘图标 |
| 3 真正 in-place 换模 | `Model` 内部 `Impl` cache；切换只改 active 指针，不隐藏窗口、不重启进程、不启 helper | 首次 placeholder 4ms、缓存命中 0ms；四轮后私有字节 98,201,600 B 不增长；同一 PID、无子进程、exit 0 |
| 4 包与文档 | 新包 `whale3d-whale-girl-v1.zip`；README 和 `docs/3d-transition.md` 同步 | ZIP 2,727,089 B，SHA256 `9EB9CCAAA1B42D5CFA440E77FFB4E331A0746F6EF35A07D0843B47CE712BE461`；包内 exe 1,302,528 B，SHA256 `53F6113B...B6D0478` |
| 5 路线声明 | 放弃 2D 主线，主线转向 3D；2D 源码/素材/历史 Release 保留归档 | `DECLARATION.md` 随版本生效 |
| 6 Windows 安装器 | 同一脚本改用 v1 包构建 3.0.28 安装包；与 3.1.0 共用 AppId/目录，后装覆盖升级 | `WhaleGirlPet-3D-Setup-3.0.28.exe` 3,946,164 B，SHA256 `C8A5ED41030A3037AACC88CF3E22E0260762F958D5ECCA8C44211A72067FDB9B`；静默安装/启动/卸载 exit 0，加载 `whale_girl.glb` |

## v3.0.27（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 本地模型状态 | 抽出 `panel.local_llm_status_text()`，未加载但有文件统一显示「可启动（没有加载）」；没装仍提示不影响使用 | 三档文案检查通过 |
| 2 完工富江脸 | `_finish_task()` 不再调 `set_expression("happy")`，完工只出 L2 气泡/音效，底脸保持 `finish_state()` 的 idle 富江脸 | 完工调用 finish_state 1 次、0 次 happy |
| 3 反馈分级 | 新增 `app/feedback.py`：L0 静默 / L1 只表情 / L2 表情+气泡+音效 / L3 高优先级强反馈；聊天回复、完工、连接失败接入 | verify_v327 19/19 |
| 4 泊松节流 | `PoissonGate` 按事件 key 做 `1-exp(-rate*dt/60)` 抽样 + min_gap；自主表情 8/min、45s，讨要 1.2/min、180s，用户/物理可 force | force/rate=0/min_gap/放行四路径通过 |
| 5 thinking 占位 | 聊天发出后 700ms 才进占位；P_LLM 好奇脸 + 1.2° 侧倾 + 「让我想一下…」；回复/失败/用户接管收回 | 进入/收回/不抢用户动作通过 |
| 6 回归 | v3.0.26 / v3.0.25 / v3.0.24 验收脚本 | 26/26、24/24、26/26 |

## v3.0.26（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 背包自动取食 | 新增独立 `_auto_use_bag()`：启动后 2.2s 和每次 care tick 都查背包；饥饿/口渴 <55 时按缺口挑食物，150s 冷却，打工中不打断；自动吃给 priority 1，静音也出声 | 饿选米饭、渴选柠檬水；安装版连吃冰淇淋/布丁直到背包 0，`auto_eat.log` 有记录 |
| 2 裙摆/尾巴分层 | 新增 `tools/make_secondary_layers.py`，按颜色门+多边形抠出 default/JK 的裙摆、尾巴 alpha 层，生成 1x/2x 与 `layers.json` | 两套皮肤 1x/2x 层尺寸与原图一致 |
| 3 Verlet spring | 新增 `app/secondary.py`：半隐式欧拉 + 子步长；裙摆用「腰固定、下摆剪切」、尾巴绕根旋转；窗口位移/镜像当惯性输入，步态回退整图 | 横向位移 12px 驱动裙摆 5.63°、尾巴 9.28°；角度有限幅 |
| 4 运行接线 | `PetWindow` 换肤/表情/睡眠/动作/缩放同步重载层；1.2 倍以上自动切 2x 层；静止保留完整底图，层只叠可动区，不挖洞露白缝 | offscreen JK 465×690 出帧；1.4x 层 566×1024 |
| 5 配置持久化 | `_save_timer` 改为单次 600ms 合并写盘，另加独立 60s 周期自动保存；修掉“运行中只改内存、退出才落盘”的旧问题 | config.json 600ms 后落盘；养成/情绪字段正确 |
| 6 回归 | v3.0.25 与 v3.0.24 验收脚本全过 | v3.0.26 26/26；v3.0.25 24/24；v3.0.24 26/26 |

## v3.0.25（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 API/本地路由 | 新增 `llm_prefer_local`（默认 False）；`llm_on` 只表示允许本地兜底；有 API 默认 API、无 API 本地兜底；API 失败单向切一次本地 | 5 种路由组合通过；当前配置 `has_api=True` 路由为 cloud |
| 2 打工二级页 | 养成主页只留三个入口；打工任务收进 `QStackedWidget` 二级页，带「← 返回养成」；`open_task_page()` 直达二级页 | stack 2 页；默认 0、去打工 1、返回 0 |
| 3 养成衰减 | 饱食 0.30→0.12/分钟（100→0 约 14h）；水分比例 0.60→0.55；离线仍最多补 6h | 连续 8h：饱食 42.4、水分 68.3；离线 8h 只结算 6h（56.8） |
| 4 归零讨要 | `critical_need(8)` 独立触发；渴了优先饮品/水果、饿了优先管饱的；背包按需求挑；面板开着只冒泡；冷却 180s | both/hungry/thirsty 识别；口渴背包选柠檬水，水分 0→30 |
| 5 表情脸补丁 | 新增 6 张羽化脸补丁（angry/happy/idle/pat/shy/walk），只换脸不换身体；默认女仆 + JK 皮肤生效；sleep/eat/curious/sleepy 保留整图姿势 | happy 267×512 身体不变、有嘴块；JK 283×512 只换脸；sleep 303×512 整图 |
| 6 伪口型 | TTS 播放用 `QAudioDecoder` 解 24ms RMS 包络并缓存 `.env.json`；嘴部小块纵向 1.0→1.32 缩放 | 真实播放 153 个包络点，最大口型强度 1.00 |

## v3.0.24（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 动作导演 | 新增 `app/director.py`：15 张 Action 卡 + `Director.submit` 五档仲裁（物理 100 / 用户 90 / LLM 70 / 自主 50 / 待机 30） | 26/26 全过 |
| 2 最短占用 | min_hold 默认 120ms，hop 180ms、tumble 300ms；同级不抢 | 26ms 时用户动作被拒，170ms 后接管 |
| 3 冷却去重 | 自主来源同动作 6–8s 冷却；用户直点绕过 | 自主重播被拒、用户连点成功 |
| 4 物理锁 | tumble 100 级不可打断；拖拽期间一切动作被拒，松手释放 | 摔跤中 hop 被拒；拖拽锁/释放通过 |
| 5 then 接力 | 播完 A 自动接 B，不再走 Timeline 队列，统一按 50 级再仲裁 | brawl 2.6s 后自动接 look |
| 6 调用收口 | 用户菜单/托盘/喂食 90，随机表演 50；打工持续态 70；自主调度在用户/LLM 动作期间跳过 | 真实窗口接线通过 |

## v3.0.23（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 安装/卸载重做 | 安装页左立绘右提问 + 路径；安装中只留立绘和「安装中…」；卸载加带立绘确认与「是否保留数据」，两帧眼泪动画 | ISCC 编译通过；向导日志检查点全过 |
| 2 启动屏缩半 | 380×580 → **190×290** | 41.8fps、p95 24.8ms、单帧 0.16ms |
| 3 模型页配色 | API 卡片改跟随主题调色板 | 深色截图与面板一致 |
| 4 API 草稿保护 | 输入即存 `api_draft`，refresh/自动更新不覆盖，保存后才清 | 改值→refresh 原值仍在 |
| 5 打工并入养成 | 删独立打工页，任务列表嵌进养成页 | 12 页 |
| 6 面板不置顶 | 去 `WindowStaysOnTopHint` | 标志检查为 0 |
| 7 聊天贴底 | 切页/载入历史后多次贴底 | 4526/4526 |
| 8 聊天出声 | `tts_on` 默认 True、阈值 60→180、回复 `priority=1` | 调用链验证；未做听感验收 |
| 9 天气资讯 | 天气字改主题色；分类按钮 92×32；加「国际」；条数 6→12 铺满 | 截图 7 分类、文字清晰 |
| 10 侧栏顺序 | 按 12 项指定顺序重排 | 顺序断言通过 |
| 11 走路腿变形 | 小角度屈膝 + 左右脚交替上提 + 起伏同步步态 | 4 相位出帧对照 |
| 12 长裙黑洞 | 腿部近黑像素透明化 + alpha 1px 模糊 | 放大裁图无黑洞 |

## v3.0.22（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 立绘统一 | 以默认皮肤为基准重绘 6 套脸，服装姿势不变；9 套皮肤各加闭眼睡颜差分（含萝莉），睡觉换图、醒来还原 | 前后对照 `docs/faces_before_after.png`；睡颜切换 27/27；@2x 28 张 |
| 2 果冻回弹 | `jelly_scale()` 阻尼正弦，换装/换形态以脚底为轴缩放回弹 | 峰值 5.2%，体积偏差 0.00267；9/9 |
| 3 面板启动 | 真凶是同步健康检查 + fsync（不是页面构建）；健康检查加缓存并延后、保存合并 600ms、去掉重复 refresh | 构造 3906→**519ms**，refresh 2056→**537ms**，二次 9–12ms |
| 4 迁移续传 | 新增 `app/migrate.py`：逐文件原子写、已复制即跳过、后台线程 + 进度 + 停止 | 120MB 40% 中断后续传只补 70MB，哈希一致；7/7 |
| 5 更新下载修复 | 同名 sha 匹配 + `api.github.com` 资产通道 + Range 断点续传 + 失败保留断点 + 安装器没起来不退 app | 38MB→62.2MB 续传完成，sha 通过 |
| 6 实时监控/自动隔离 | 实时监控默认开；命中 ≥40 分自动进隔离区（可恢复） | 隔离 24/24；真机端到端 |
| 7 EICAR 20 轮 | 稳定性默认轮次 10→20 | 20/20 |
| 8 启动屏 | 精确计时器，重拍 | 32.0→41.7fps，p95 24.7ms，单帧 0.23ms |
| 9 关于页滚动 | 关于页包滚动区；安全页加 Defender 授权提示 | 430×700 滚动 bar 可见，range 42 |
| 10 CI 引擎断言 | 构建前后都卡 `runtime\dafeiyu\dafeiyu-server.exe`，缺了直接失败 | 两处断言 |

未做项（多 Windows 版本、真实换卡、真实 11.8GB 迁移、30 分钟整段、1 小时整段）在 `docs/releases/v3.0.22.md` 里单独列明，不冒充完成。

## v3.0.21（2026-11-26）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 代码审计 | 新增 `tools/security_audit.py` 静态扫 57 个模块；修 4 个真问题：更新器没校验就装 exe、`pending_cleanup.json` 可借桌宠权限删任意目录、账号 slug 可穿越、配置写入非原子；maker 的代码黑名单补 AST 拦截 | 修复回归 29/29；`__import__("o"+"s").system("calc")` 这类拼装写法实测被拦 |
| 2 流畅度 | 新增 `tools/perf_bench.py`（idle/walk/run/tumble 多轮，出 p50/p95） | high p50 **12.23ms** / p95 19.16；mid 10.11/16.64；low 6.30/10.68 |
| 3 无独显优化 | 骨骼渲染三档 `high/mid/low`（网格 8×20 / 8×16 / 6×12），`app/perf.py` 自动判定（远程桌面或无独显→low，有独显→high），帧间隔 low 40ms / 其余 33ms | low 比 high 省 **48%**；本机（GTX1060）自动判 high、帧间隔 33ms |
| 4 规则引擎升级 | 规则 JSON 支持 `all_of` 多条件、`size_gt/lt`、`ext`，非法条件丢弃不崩；内置规则 16→**18**（加 AV-DROPPER、AV-RANSOM-SCRIPT） | 回归 13/13 |
| 5 进入速度匹配 | 动作切换用三次 Hermite 混合：起点速度=旧动作速度、终点速度=新动作速度；默认 `mix` 0.15→**0.30**，队列衔接 0.12→0.25 | crab→hop 速度突变 **15.20→1.14 px/帧（−92%）**，切换位移 16.46→0.71px |
| 6 隔离区 + 实时监控 | 新增 `app/quarantine.py`（复制→核哈希→再删原文件，可恢复，永不自动删）与 `app/realtime.py`（下载/临时/启动目录 2 秒轮询）；面板加「隔离选中 / 打开隔离区」，托盘加「实时监控新落地文件」 | 单元 24/24；单次快照 0.2ms；真机点击端到端通过（文件真的进了隔离区并可恢复） |
| 7 EICAR 稳定化 | 判定抽成 `eicar_verdict()`：自家命中、系统锁内容、系统直接删除，三种都算检出；其它错误不算通过 | **10 轮 10/10** + 分支覆盖 6/6；p50 9.0ms；本轮 10 轮都没被 Defender 拦，此前「被拦」路径由分支测试兜住 |
| 8 真机目检 | 真实窗口 + QTest 真实点击（不是离屏） | 15/15；顺手修三处 UI 缺陷：侧栏与当前页不同步、对象列长路径被压成「C...」、深色标题糊在分割线里 |

## v3.0.20（2026-11-25）

- 安全管家补上 SHA256 黑白名单查杀：黑名单命中直判高危 45 分，白名单直接放过且优先于黑名单；名单放 `<数据目录>/hashes/`，改完即生效（按 mtime 缓存）。面板加「哈希名单」按钮。
- 新增 EICAR 双层自测（面板「自测扫描能力」）：规则层纯内存认出标准串 + 端到端落盘扫描 + 无害对照零误报；被 Defender 锁住读不了时记 `blocked=system`，同样算检出。实测 18/18，自测 47.8ms。
- 扫描遇到「文件在但读不开」不再静默跳过，报告标 READ-BLOCK（内容被安全软件拦截）。
- 动画引擎补 Spine 三件机制：`play(clip, mix=0.15)` 交叉淡入（smoothstep 权重）、`queue()` 排队、`time_scale` 变速；`pose_now()` 改回本帧已混合姿态。实测 crab→hop 切换位移 16.46→2.94px（−82%），速度突变只降 27%（0.15s 窗口压不住爆发动作的速度，已记录局限）。
- 修 bug：单次动作排队的收尾帧事件会被切换重置吞掉（hop 最后一次 `land` 丢失）。
- `do_action(key, duration_ms, then="", mix=0.15)` 支持链式动作。

## v3.0.19（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 真实首帧探针 | 新增 `tools/first_frame.py`：Win32 `EnumWindows` 找可见窗口（onefile 连父/子进程一起查）+ `ImageGrab` 算灰度 std（>8 算画出来了） | onedir 三次 0.64/0.59/0.78（中位 **0.64s**） vs onefile 3.82/3.72/3.72（中位 **3.72s**），省约 3.1s |
| 2 音频（做不通） | 新增 `tools/probe_audio.py` 试三种写法 | `input_audio` 对象 200 但模型答「无法处理音频」；`audio_url` 400；字符串 500。引擎日志：`init_audio: experimental stage` → 音频没被编码 |
| 3 图片上限澄清 | 新增 `tools/probe_image_limit.py`（默认 / max-tokens 8192 / 16384 三组参数 × 5 尺寸） | `--image-max-tokens` 不影响成败；512~1280px 全过（data url 28~99KB）；卡的是**请求体 ~100KB**（156KB 那次失败） |
| 4 读字能力边界 | 同图 5 档分辨率都读不出 `EdgeOne Makers` | 回答是「0 0 0…」「方块符号」→ 4B 视觉不是 OCR，读字应走专门 OCR |
| 5 清晰度可调 | `vision.py` 的 `capture_screen/to_data_url/vision_message` 加 `max_side`；新增 `config["vision_max_side"]`（默认 512） | 512 看图 4~5s；本次实验 768→21.8s（长输出条件下） |
| 6 版本 3.0.19 | `paths.APP_VERSION` + iss 六处 + 标题「首帧实测 + 视觉可调」 | 六处 3.0.19 |

## v3.0.18（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 onedir 打包 | spec 改 `exclude_binaries=True` + `COLLECT`；iss `[Files]` 递归整个 `dist\WhaleGirlPet\`；CI portable 铺目录；build.ps1 `--onedir` | exe 4.4MB + 目录 147.6MB |
| 2 启动 | 不再解包到 `%TEMP%` | 内存到 75%峰值 **4.55s → 0.76s**（约 6 倍） |
| 3 常驻内存 | 引导进程消失 | RSS **170MB(2+1) → 83MB(1)**，省 87MB |
| 4 本地视觉 | 新增 `app/vision.py`（截屏→缩 512→JPEG q80→data URL）+ `act_look_screen` + 托盘「看看我屏幕上是什么」 | 看图 ok，1.7~10s |
| 5 mmproj 接入 | `ServerManager.mmproj_for()` + `--mmproj ... -mmdev none`；模型同目录自动匹配 | `/v1/models` 的 input_modalities：`['text']` → **`['text','image','audio','video']`** |
| 6 权重补齐 | `mmproj-gemma4-e2b-f16.gguf` 940.0MB（985,654,080 字节，ModelScope 29.8MB/s 下完），runtime 与数据目录各一份 | 加载 4.7s |
| 7 修 4 个实测坑 | PNG 原图 400 → 全转 JPEG；960px(156KB) 400 → 上限 512px(48KB)；`image_url` 必须对象（字符串写法 500）；`vision_message` 返回整条 message 不能塞进 content | `tools/probe_vision.py` A/B/D ok、C 500 |
| 8 后端一致性 | 带图/切角色时 `_force_local` 锁定自带引擎（Ollama 的 `/api/chat` 用 images 字段）；`active_role` 让重启沿用角色 | 修掉"重启后图片发给 4B 文本模型"导致的 400 |
| 9 视觉能力边界 | 能判断场景（网页/文档/界面），读不出界面小字 | `docs/api_card_v315_on.png` 未读出标题文字 |
| 10 版本 3.0.18 | `paths.APP_VERSION` + iss 六处 + 标题「onedir + 本地视觉」 | 六处 3.0.18 |

## v3.0.17（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 三档模型分工 | `ServerManager` 新增 `role_model(role)` / `ensure_role(role)`：已在跑目标模型就不重启；否则停掉再起；可用内存 < 体积×1.15 不切、写 `fallback_note` 照常用现有模型。`LocalChatWorker(role=)`，`_chat_plain` 按代码意图选档，技能路由固定 `tool` | `tools/test_model_roles.py` 20/20 |
| 2 切换代价（真机） | brain 起 5.8s/单轮 1.3s；brain→tool 6.7B **23.6s**/单轮 6.5s；回 brain 6.9s/1.6s（ctx 4096，串行 dispatch） | `tools/live_roles.py` 三段切换+三次对话全 ok |
| 3 误触发防护 | `CODE_HINTS` 收紧：去掉「异常/bug/脚本」，留「报错/traceback/这段代码/代码/函数/编译/正则/写个脚本/重构/单元测试/pandas/numpy/SQL」；走 tool 先出气泡"要等十几二十秒" | 5 个判定用例（含"最近有点异常"→非代码） |
| 4 多模态的硬事实 | `runtime\models` 下 `*mmproj*` 数量 = 0 → `gemma4-e2b-it.gguf` 只能跑纯文本；它 3269.1MB 比 brain 的 2525.9MB 还大 743MB。`fast` 默认留空 | 目录扫描 + 体积实测 |
| 5 包体瘦身 | spec 删 `tkinter` hiddenimport、删 `collect_all('tabulate')`、`excludes` 加 numpy/pandas/scipy/matplotlib/PIL/pytest/tkinter、`optimize=2`；build.ps1 同步 | exe 69.4 → **64.0 MB**（−7.8%） |
| 6 启动与内存 | onefile 解包变快 | 解包+主进程起 4.26 → **2.10s**；常驻 RSS 171 → 175MB（噪声内） |
| 7 外部建议核实 | `vlln/whale-girl` 真实存在但属 DSH 插件/桌面壳，"WhaleGirlPet 项目家族"不成立；只借"引擎/渲染分离"思想，项目已是该形状 | `docs/model_roles_v317.md` §6 |
| 8 版本 3.0.17 | `paths.APP_VERSION` + iss 六处 + 标题「三档模型分工」 | 六处 3.0.17 |

## v3.0.16（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 三层记忆 | 新增 `app/memory_tiers.py`：Core（常驻 420 字进 system prompt）/ Recall（复用 2-gram+时间衰减检索）/ Archival（新表冷存）；组合在既有 MemoryStore 上，不迁移数据 | `tools/test_memory_tiers.py` 8/8 |
| 2 衰减与归档 | 半衰期 45 天，**按"距上次衰减的天数"增量乘**（记 `last_decay`，首次跳过）；权重<0.2 且 60 天未动 → 归档 | 200 天一次衰减 factor=0.0459，归档 1 条；紧接着再调 skipped=True |
| 3 重复压缩 | 两条事实 2-gram Jaccard ≥0.6 合并，保留权重高/内容长者，权重相加封顶 3.0 | 合并 1 条，facts 减少 1 |
| 4 议程（主动性） | `agenda()` 挑「要/想/待/记得/下次/明天/还没/欠」的条目；自主行动 chatter 分支 50% 概率先说它 | 议程返回「明天要交房租」 |
| 5 事实抽取扩面（关键修复） | 真机两个库 64 条消息 **0 条事实**。`extract_facts` 从 5 条模式补到 9 条（叫X/习惯/计划/宠物），并加过滤：含 `?？吗/要是/如果/假如/你会/你能/你想` 不记；尾部语气词与"吃/喝/玩"前缀剥除 | `tools/test_extract_facts.py` 15/15（10 该记 + 5 不该记） |
| 6 注入去重 | `core()` 负责 facts，`context_block` 改传 n_facts=0 只给相关旧对话 | facts=0 时返回空串，不重复 |
| 7 版本 3.0.16 | `paths.APP_VERSION`、iss 六处 + 标题 | 六处 3.0.16 |

## v3.0.15（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 「联网后端管理」→「模型 API 接入」 | 照参考图重做成深色卡片：标题+状态点 / 名称 / API 地址 / 格式药丸（OpenAI·Anthropic·Gemini）/ 查看填写规则 / API Key+眼睛 / 高级设置折叠 / 模型列表+添加 / 获取模型列表+测试连接+粉色保存；上半是已接入列表（状态点+名称+已连接徽标+模型名+使用·编辑·断开） | 离屏截图 `docs/settings_v315.png`、`docs/api_card_v315_on.png`；`hasattr(panel,"cb_profiles")==False` |
| 2 三协议真实接入 | 新增 `app/api_access.py`：URL 补全、认证头、body 结构、回复解析、模型列表、填写规则三家分开；`ChatWorker` 按 `api_format` 走对应协议 | 协议层 21 项通过；端到端 5/5（openai「你好呀」/ anthropic「我是 Claude」/ gemini「我是 Gemini」） |
| 3 高级设置真生效 | 代理走 `ProxyHandler`；自定义请求头 `add_header`；参数覆盖 `body.update`；JSON 不合法则忽略并提示 | 服务端收到 `X-Title`、body 含 `top_p:0.9` |
| 4 状态三态与交互 | 未连接（灰）/ 已配置未验证（黄）/ 已连接（绿）；药丸互斥、眼睛切明文、断开清 Key 保留其余字段 | 单测：互斥 {openai:F,anthropic:F,gemini:T}、echoMode Normal、保存写回 `connected=True`、断开后 key="" |
| 5 旧配置兼容 | 读取时 `setdefault` 补 `api_format=models=[]`；`save_ai_settings`/`test_ai_connection` 改读卡片 | 旧四字段档在设置页正常显示为「已配置·未验证」 |
| 6 版本 3.0.15 | `paths.APP_VERSION`、iss 六处 + iss 标题改为「模型 API 接入」 | 六处 3.0.15；`py_compile` 5 个文件通过 |

## v3.0.14（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 托盘菜单去重 | 删掉 v2.9.7 留下的「设置…」(`act_theme_goto`)，只留带图标的「设置」（直达控制面板） | `app/main.py` 2 增 4 删；桌宠右键菜单的「设置…」是另一入口，保留 |
| 2 聊天文清理 | 新增 `Controller._polish_reply()`，在 `_finish_reply` 第一道：去角色前缀/代码块/markdown/链接/整句复读，压空行、修残标点、短回复拉平换行；气泡·记录·TTS 共用一份 | `tools/test_polish.py` 六类脏文本 6/6 通过 |
| 3 资讯分类按钮归位 | 六个分类按钮从横排一行改为资讯框左侧竖排（78×26，「资讯分类」标签在顶），资讯框吃掉剩余宽高 | 离屏核对：按钮 x 全 16，资讯框 x=102 宽 642，截图 `docs/ambient_v314.png` |
| 4 天气字看清 | 温度 30→34px/700，描述 14→17px/600，明细与今日 12→14px 色 #555→#3d3d47，来源 11→12px；资讯正文 13px + 1.5 倍行距 | 样式表逐项核对；离屏截图见上 |
| 5 模型三档方案 | 新建 `docs/model_roles_v314.md`：Brain（Qwen3-4B 常驻）/ Tool（temp 0.1、180 tokens、JSON）/ Fast（本地无 vision → 云端）；指出单引擎不能三模型常驻、附件当前没真传图 | 评估稿，未改代码；下一版三步已列 |
| 6 版本 3.0.14 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.14；`py_compile` main/panel/paths 通过 |

## v3.0.13（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 骨骼引擎四件套 | 新增 `app/skeletal.py`：`Skeleton`（9 根骨树，角度相对父骨）/ `Skin`（8×20 顶点 + 1–3 骨权重，LBS 形变）/ `Clip`（每骨一条角度关键帧，复用 v3.0.11 缓动）/ `Player`（播放·循环·事件去重） | 5 条剪辑全部跑通，出帧见 `docs/skeletal_v313.png` |
| 2 骨架与蒙皮 | 骨：root→spine→head、root→thigh→shin→foot（左右各一）；权重按高度分区：腿（大腿/小腿/脚三段过渡）、头颈（head/spine 过渡）、其余归 spine | 走路腿有抬腿相屈膝与支撑相伸直；鞋保持水平 |
| 3 动作库 | `walk` 0.78s / `run` 0.52s（循环），`hop` 2.04s / `tumble` 2.2s（单次含事件），`breath` 3.6s（待机呼吸） | 采样角度与预期一致（walk 抬腿 22°、run 40°、hop 落地缓冲 40°） |
| 4 脚部补偿 | 没写 foot 轨道的剪辑自动补偿 `-0.6×(thigh+shin)`，限幅 ±25° | 修前 40° 屈膝时鞋被甩到腿侧；修后鞋基本水平 |
| 5 网格细纹修复 | 顶点位移 <0.8px 吸附不动；三角形绘制关抗锯齿（0.18px 外扩消缝） | 帧图上全身横纹消失；render 23.6ms → **10.5ms**（96fps 上限） |
| 6 接入桌宠 | `walk`/`run` 优先走骨骼引擎，可回退网格腿或条带；桌宠行为页加「骨骼引擎动画」开关（`config["skeletal"]`） | 真窗口三方案逐帧对比 `docs/rig_walk_compare.png`；面板开关开→True/关→False 写回配置 |
| 7 引用声明 | 新增 `docs/THIRD_PARTY.md` + README「第三方与参考」：Godot（MIT）、Inochi2D（BSD-2）为设计参考，代码自写未复制；Spine Runtime 因许可未采用 | 两处文档已落地 |
| 8 版本 3.0.13 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.13 |

## v3.0.12（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 拆部件方案否决 | 试按解剖比例把立绘切成矩形块再旋转：膝处必然断口、裙摆下沿被整块带出、旋转留下空洞 | 对比图 `docs/rig_proto_legs.png`；结论：没有分层素材就没法拆部件 |
| 2 网格蒙皮骨骼 | 新增 `app/rig.py`：整张立绘铺 8×20 顶点网格，髋→膝两级骨骼驱动顶点，三角形仿射贴图 + 目标裁剪 + 角度缓存；枢轴全部用相对比例，换皮肤/形态/表情无需重新量 | `Rig.frame()` 10.6ms；整帧（tick+整窗）16.0ms，30fps 有余量 |
| 3 走路真屈膝 | `walk`/`run`/`trot` 改用骨骼出帧，两腿绕髋、绕膝交替；`crab`/`hop` 仍走旧条带 | 逐帧抓 8 帧对比（`docs/rig_walk_compare.png`）：新方案腿有抬腿相屈膝、支撑相伸直，旧方案是整段横移 |
| 4 两处正确性修复 | ①仿射矩阵把"基向量系数"误当矩阵元素 → 放射状撕裂；②裁剪设在变换之前被二次变换 → 碎块。改为解矩阵元素 + 先变换后裁剪 | 修复后皮肤连续、无断口 |
| 5 开关与回退 | 桌宠行为页加「走路真屈膝」（`config["rig_mesh"]`，默认开）；关掉回退旧 warp | 面板冒烟：7 个开关、开→True/关→False 写回配置、`refresh()` 回填含新键 |
| 6 已知限制 | 只有腿；脚无 IK（抬腿会离地/轻微穿地）；>40° 屈膝有拉伸；大缩放下可见网格细纹；裙摆不随腿摆 | 写进 release 文档，不假装是完整 Live2D |
| 7 版本 3.0.12 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.12 |

## v3.0.11（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 关键帧引擎 | 新增 `app/anim_engine.py`：缓动（linear/in/out/sine/back/bounce/elastic）× 轨道关键帧 × 姿态（bob/rot/sx/sy/alpha/dx/dy/flip）× 动作片段 × 事件点，另有时间轴负责播放/推进/停播 | 8 个动作全部定义并跑通；采样曲线见 release 文档表 |
| 2 8 个动作迁移 | crab / floatstep / trot / look / eatrice / tumble / brawl / hop 从 `_tick` 的手写公式改为动作片段驱动；循环动作记 `loop`，单次动作播完交回状态机 | hop 起跳 -91.6px、落地 -2.7px、三跳 2.04s；tumble 峰值 bob -25.9 / rot 22°、落地 sy 0.755 压扁 |
| 3 落地反馈 | 动作内埋事件点（`land` / `recover`），桌宠收到 `land` 播 `step` 音效并补一帧下沉；事件用已触发集合去重，循环回卷时清空 | 首轮 bug：事件每帧重复触发（tumble/hop 各几十条）→ 修 `_fired` 后 tumble 2 条、hop 3 条 |
| 4 flip 通道 | 朝向改为独立通道；动作没写 flip 轨道时返回 None，不再强行清掉皮肤/形态的镜像状态 | look 动作 flip 右→左→右正常扫视；crab 保持原朝向交替 |
| 5 接线 | `pet_window`：`set_state`/`finish_state` 停播、`do_action` 起播、`_tick` 推进并在末尾用姿态覆盖旧公式、新增 `_on_anim_event` | 真 PetWindow 冒烟：hop 2.31s 回 idle 且停播；tumble 走完落地压扁再回正；关开关回退旧公式 bob=-14.0 |
| 6 设置开关 | 桌宠行为页新增「动作用关键帧动画引擎」（默认开，配置键 `anim_timeline`） | 关掉后 `tl.playing=False`，旧公式生效 |
| 7 验收帧图 | 新增 `tools/test_anim_engine.py`（数值采样 + 8×6 帧图）与 `tools/test_pet_timeline.py`（状态机集成），帧图落 `docs/anim_v311_preview.png` | 离屏渲染需手动装字体（否则标签方块）；无 QApplication 构造 QPixmap 会崩（exit 0xC0000409），已修 |
| 8 版本 3.0.11 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.11 |

## v3.0.10（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 天气卡片 | 「天气资讯」页新增「现在天气」：温度大字 + 城市·天气 + 体感/湿度/风/降水/空气 + 今日高低温 + 数据源与更新时间；新增 `ambient.WeatherWorker`（后台拉取） | 郑州实测 16°、晴、湿度 33%、空气优、今日 3~21°、来源「中国天气网 更新 20:18」 |
| 2 资讯框撑满 | 去掉 `txt_news` 的 86px 上限，改 `stretch=1` 顶到页面底部；`_wrap_prefs(fill=True)` 不留底部空白 | 560px 页高时资讯框 323px（原 86），底边贴到页面底部 |
| 3 安全管家核心 | 新增 `app/guard_core.py`：纯 Python PE 解析（节区熵/可写可执行段/入口点异常/签名目录/时间戳）+ 迷你规则引擎（正则/字符串/十六进制 × file/path/cmdline × 权重）+ 持久化审计（Run/RunOnce、启动文件夹、计划任务、服务、IFEO）+ 进程命令行审计 | 真机 244 文件 / 132 进程，4.8s 扫完，0 高危；样本目录 6 条线索（H001 38 分、H010 30 分…）合计 68 分「高」 |
| 4 误报收敛 | 排除 node_modules/site-packages/.git 等开发目录；`.js/.json` 豁免 base64 规则；勒索规则改为勒索信特征（不再匹配普通 `.crypt`）；进程只看主程序路径；系统/Program Files 命令豁免 | 首轮扫描误报 11 条 64 分（Firefox/pnpm 被当成勒索）→ 修正后 4 分「提示」，仅 1 条 info |
| 5 只报不杀 | 报告只给线索与理由，不删除/不隔离；`mode` 字段明写「只读研判」 | 报告 markdown 末尾固定声明处置边界 |
| 6 Defender 交接 | `defender_scan()` 调 `MpCmdRun.exe -Scan -ScanType 3 -File`，可疑文件逐个深扫；没有可疑文件时改用快速全盘扫描 | 单文件实测返回 `Scan finished. … found no threats.`（returncode 0） |
| 7 报告落盘 | 每次扫描写 `<数据目录>/reports/guard_<时间>.md` + `.json`，面板可导出、可打开目录 | 实测生成 md/json 各一份 |
| 8 面板接线 | 安全页拆两块：上只读体检、下安全管家（扫描/交 Defender/导出/开目录 + 结果表格 等级/对象/原因/规则 + 进度行） | offscreen 冒烟：表格 6 行 4 列、进度行「60% · 已解析 120/244」、Defender 回调正常 |
| 9 版本 3.0.10 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.10 |

## v3.0.9（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 请求串行调度 | `ServerManager.dispatch()` 统一入口：同一时刻只放一个推理请求（引擎只有 1 个 slot），其余排队；聊天/指令解析两路并发不再互相抢 slot 卡到超时 | 两路并发：A 1.0s 答「你好」、B 2.1s 答「再见」，总 2.1s（纯串行，无一失败） |
| 2 模型自动降级 | `candidates()` 按「用户指定 → 内置首选 → 其余按体积升序」排序，同一份权重（体积差 <5MB）不重复当候选；一个模型加载失败自动换下一个 | 故意放一个坏 gguf：`_bad.gguf 加载时进程退出` → 自动改用 `qwen35-4b-Q4_K_M.gguf`，7.2s 起来 |
| 3 端口自适应 | 启动前探测配置端口，被占用就顺延找空闲端口，`port_auto` 记状态 | 先占住 8099 再启动：自动改用 8085，health 通过 |
| 4 失败自愈 | 进程活着但 `/health` 不通（显卡上下文被回收、端口被抢）也判为不可用，重启一轮再答 | kill 引擎进程后 `health=False` → 自动重启并答「重启」，8.1s |
| 5 Ollama 预检 | `ollama_runtime_ok()` 零成本检查 `lib\ollama\llama-server.exe` 是否存在（60s 缓存）；缺失就判定 Ollama 不可用，「自动」不再每次都白打一次 500 | 本机：alive=True 但运行库缺失 → 自动直接走自带引擎，状态行提示「Ollama：运行库缺失，已自动跳过」 |
| 6 去掉「只用 Ollama」 | 模型页后端下拉只剩「自动」「只用自带引擎」两项；老配置里的 `ollama` 一律按自动处理并写回 `auto` | offscreen 冒烟：下拉停在 auto，配置已归一为 auto |
| 7 状态可视化 | 模型页新增调度状态行：当前模型、端口（是否自动换过）、是否正在推理、降级说明、上次错误、Ollama 状态 | 状态行实测输出全部字段 |
| 8 版本 3.0.9 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.9 |

## v3.0.8（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 Ollama 官方库 | 新增 `ollama_hub.library()/tags()/manifest()`：抓 ollama.com/library 名单（12h 缓存）、查 registry manifest 拿权重 blob 直链、下载即标准 GGUF（复用断点续传） | 库页抓到 272 个模型；`qwen3.5:4b` manifest 2525.9MB、blob 头 `GGUF`；0.8b tag 774.2MB；不写 tag 时列 8 个可选 tag |
| 2 本机 Ollama 导入 | `local_installs()/import_all()` 读 `OLLAMA_MODELS` 的 manifests → 复制 model blob 为 `<name>-<tag>.gguf`；`(name,tag)` 去重、已在模型目录同名则跳过；后台线程 | 本机实测：导入 gemma4-e2b-latest（3269MB）+ qwen3.5-4b（2526MB），deepseek 已存在跳过；共复制 6.08GB |
| 3 三模型落地 | 三个 Ollama 模型均可用自带引擎直接跑 | `qwen3.5-4b.gguf`：backend=dafeiyu_cpp、加载 4.6s、问「你好」答「你好」 |
| 4 后端下拉 | 模型页新增「本地推理后端」：自动 / 只用自带引擎 / 只用 Ollama，写入 `llm_backend` 并停引擎 | offscreen 冒烟：5 个新面板方法齐全 |
| 5 下载落地路径 | `_on_dl_done` 改存绝对路径，避免同名模型切错 | — |
| 6 版本 3.0.8 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.8 |

## v3.0.7（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 模型扫不到 | `local_llm.scan_models()` 改为扫多目录（程序 runtime\models、数据目录 runtime\models / models / workspace / workspace\models、用户自定义目录），递归 2 层，按 GGUF 魔数识别、排除 <1MB 占位文件、同名同体积去重 | 本机扫出 6 个（原只有 4 个且重复计 10 条）；默认 qwen35；833MB 模型加载 6.2s、health/对话均通 |
| 2 模型页 | 列表标注所在目录、悬停显示全部搜索目录、新增「添加模型文件夹」按钮、下载落地改数据目录（Program Files 可写） | offscreen 冒烟：19 条渲染正常，`_add_model_dir` 存在 |
| 3 Ollama 假活 | 实测本机 Ollama 0.40.16 的 `llama-server.exe` 缺失，`/api/tags` 正常但生成 500；`backend` 改为「ollama 坏过就退 dafeiyu_cpp」，4xx/5xx 一律记病因并回退，进程内不再重试 | 强制 ollama 的配置：500 → 自动回退 → 17.5s 后答出「你好」，backend 变为 dafeiyu_cpp |
| 4 Ollama 可见化 | 模型页新增「Ollama 里的模型」段（3 个，可一键切）+「检查 Ollama 能否真正生成」按钮 | 自检实测文案：`✘ Ollama 自己坏了：找不到 llama-server.exe（HTTP 500）…` |
| 5 联网搜索 | 从只抓 Bing 改成 Bing → 百度 → 360 链式兜底 + 标题去重 + `html.unescape` 解实体 | Bing 10 条 0.4s；百度 9 条；360 7 条；DDG 本机超时未启用；「郑州 明天 天气」Bing4+百度1=5 条 2.2s |
| 6 浏览器 | 原来硬编码 Tabbit 一条路径；改为 ①注册表默认浏览器 ②App Paths 12 个家族 ③常见安装路径，按家族给开窗参数 | 本机探测到 Edge(chromium)、Tabbit(chromium)，首选默认浏览器 |
| 7 版本 3.0.7 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.7、零残留 3.0.6 |

## v3.0.6（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 启动浮层卡住 | `splash.py` 的 `_tick` 里淡入那行每帧把 `_fade` 重置回 1.0，与淡出每帧减 0.075 互相抵消，`_fade` 恒为 0.925、永远进不了关闭分支。改为淡入加 `not self._done` 条件 | 修复前 1/3/6/9 秒 `_fade` 均 0.925；修复后 `_fade` 递减到 −0.05、`closing=True`、`IsWindowVisible=0` |
| 2 启动浮层兜底 | 15s 硬超时 `_hard_close`、Win32 `ShowWindow(SW_HIDE)` 直隐藏、`step2/step4` try/finally、`runtime\startup.log` 时间线 | 探针 tick 222 次 0 异常，关闭路径走通 |
| 3 资源管理器不定时刷新 | `begin_run` 默认不建 `IconLayout`，仅 `allow_icon_scatter=True` 才用 `LVM_SETITEMPOSITION` 挪真实图标；面板「桌宠行为」新增开关，默认关 | 机制：20s 抽签 → run 权重 10% → 撞 3 个图标 → 2.6s 复位，每次重排一次资源管理器 |
| 4 版本 3.0.6 | `paths.APP_VERSION`、iss 六处同步 | 六处 3.0.6、零残留 3.0.5 |

## v3.0.5（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 说明补全 | 正文补上引擎 4.5GB 的构成核实（`2525.9MB MEM_MAPPED qwen35-4b-Q4_K_M.gguf` + `2348MB 私有提交`），并把「怎么用这条结论」写清 | 功能同 3.0.4，无代码改动 |
| 2 版本 3.0.5 | `paths.APP_VERSION`、iss 五处同步 | 本地包打出来核对 |

## v3.0.5（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 无功能改动 | 与 3.0.4 代码一致，仅版本号 + 文档：把「引擎 4.5GB 构成」的核实结论写进 Release 正文（v3.0.4 正文发布时还没核实完） | `paths.APP_VERSION` 与 iss 六处同步 3.0.5 |
| 2 正文补齐 | 新增 `docs/releases/v3.0.5.md`：孤儿进程清理、空闲卸载、`-np 1`、映射段 2525.9MB / 私有提交 2348MB 的实证表 | — |

## v3.0.4（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 孤儿推理进程 | 实测一个残留 `dafeiyu-server` 从 02:47 活到 17:15，独占 2388.6MB。新增 `app/proc_guard.py`（Windows Job Object + KILL_ON_JOB_CLOSE），子进程随父进程一起死 | 父进程 `os._exit(1)` 后 2 秒子进程消失 |
| 2 启动清残留 | `local_llm.kill_stray_servers()` 在启动时杀掉上次留下的推理进程（tasklist 用 OEM 编码解析，中文系统不乱码） | 实测杀掉 1 个 |
| 3 空闲自动卸载 | 引擎闲置超 `llm_idle_unload_min`（默认 20 分钟）自动 stop；0 = 从不卸载 | `should_unload(20)=True` → stop 后引擎 0MB |
| 4 面板设置项 | 自定义模型页新增「空闲自动卸载 __ 分钟」QSpinBox（0–240，0 显示"从不卸载"），改动即存 | 截图 `v304-model-page.png`，值 20 分钟 |
| 5 引擎单 slot | 启动参数加 `-np 1`（4 slot 白占 KV） | RSS 4647.6 → 4492.4MB |
| 6 聊天历史 | 改为 deque 流式读，只留最近 240 条在内存 | 编译通过，面板加载正常 |
| 7 portable 带引擎 | CI 打 portable 时把 `runtime/dafeiyu` 一起打进 zip | workflow 已改，待 CI 验证 |
| 8 内存构成核实 | 用 `VirtualQueryEx` + `GetMappedFileNameW` 遍历引擎地址空间：`2525.9MB MEM_MAPPED qwen35-4b-Q4_K_M.gguf`；`EmptyWorkingSet` 后私有提交 2348MB 不变 | 见 `tools/mem_big_regions.py` |
| 版本 3.0.4 | `paths.APP_VERSION`、iss 五处同步 | — |

## v3.0.3（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 安装向导文案 | 第 4 问「要不要顺手装个本地模型」原来写「约 3–4GB」，与实际可选模型（1.0 / 2.3 / 4.4 / 5.8GB）不符；改为「装完自动下，约 1–4.5GB；先不装也行，之后在设置里补」，默认仍是先不装 | iss 编译通过 |
| 2 模型仓库只显示一行 | `lst_repo` 只设了最大高度 112，布局又把它压到一行；改为最小高度 168、最大 220，现在一次可见 3 行，双击即可下载 | 实测 `repo_h=192`，可见 Qwen3-4B 已装 / DeepSeek-1.5B 可下 / ★DeepSeek-7B 可下 |
| 3 自定义模型页可滚动 | 新增 `_scrollable()`，把该页包进 QScrollArea（透明底、无边框），内容超出窗口时滚动而不是压扁控件 | 截图 `assets\_matting\v3\v32-model-page2.png` 右侧出现滚动条，控件未被切 |
| 4 状态文案 | 没装模型时从「未找到模型或推理程序」改为「还没装本地模型（不影响使用，聊天走云端或台词）」 | 同截图 |
| 5 安装→首启下载链路确认 | 选「要，装一个」→ 写 `want_local_model.flag` → `Controller.__init__` 调 `_check_install_model_flag()` → 4 秒后 `_auto_get_local_model()` 按硬件挑模型下载 | 代码链路核对，无断点 |
| 版本 3.0.3 | `paths.APP_VERSION`、iss 五处同步 | — |

## v3.0.2（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 引擎入库 | Release 安装包比本地少 22MB 的根因是 `runtime/` 整个被忽略，CI 拿不到 `runtime/dafeiyu` 的推理引擎。改为把该目录（62.9MB / 52 个文件，最大单文件 10.9MB）纳入仓库，`runtime/models`、`runtime/_dl`、日志、配置备份继续排除 | `git status` 暂存 53 项（52 引擎文件 + .gitignore），无模型/日志混入 |
| 2 安装包补回离线能力 | CI 的 Inno 步骤能取到 `Source: "..\runtime\dafeiyu\*"`，装完自带引擎，只差 `.gguf` 模型 | 待 CI 产出后核对安装包体积应从 70.8MB 升到约 93MB |
| 3 无引擎时的降级行为已确认 | 单独放 exe 到空目录（等价线上安装结果）实测：进程存活 13 秒、桌宠正常显示；`local_llm.available()` 为 False 时跳过本地模型，聊天走云端 API 或内置台词，不崩不卡 | ALIVE_NO_RUNTIME=True |
| 版本 3.0.2 | `paths.APP_VERSION`、iss 五处同步 | — |

## v3.0.1（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 启动画面改成「纯人物在动」 | 用户明确：要学 Windows 开机动画那种「图标自己在动」，不要任何背景板。于是 ① 删掉 PyInstaller 原生启动图（Tk 窗口只能显示不透明方块图，做不出透明背景）；② 重写 `splash.py`：420→380×580 透明浮层，只画大肥鱼本人，无渐变/光晕/涟漪/气泡/文字/地面投影，靠呼吸（纵 ±3.2%、横 ∓1.8%）、浮沉（±9px）、漂移（±8px）、倾身（±1.8°）让她活着；③ 只保留 default 一套立绘，取消三帧轮播（另两帧是不同服装，切换像换装） | 四帧质心 (183,294)→(191,302)→(191,288)→(175,269)，包围盒同步变化，证明是动画不是静图；截图 `v31-splash-t03/t09/t18/t28.png` 背景全透明 |
| 2 玩具改一次性消耗 | `play_toy()` 先 `take_from_bag` 扣一个，玩完即消失；语音会报剩余数量（「这一个玩坏了，背包还剩 N 个」） | 连玩两次：2→1→空，第三次返回 False 并提示再买 |
| 3 首启新人礼包 | `state.apply_welcome_gift()`：饱食/水分/心情低于 70 抬到 70，只升不降；靠存档里的 `gift_v3` 标记只发一次，之后再饿到 0 不会偷偷复活；`main` 在 pet 建好后立刻落盘 | 0/0/14 → 70/70/70；带标记再以 0/0/5 载入仍是 0/0/5 |
| 版本 3.0.1 | `paths.APP_VERSION`、iss 五处同步 | — |

## v3.0.0（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 启动画面重做 | 两张图一起改：① `assets/ui/splash_native.png`（exe 冷启动时 PyInstaller 那张静态图，由 `tools/make_splash_native.py` 用 QPainter 重绘 420×620：中央亮蓝光团 + 右上斜光柱 + 左上冷光 + 四圈涟漪 + 28 颗上浮气泡 + 脚下水波 + 上下压暗）；② `splash.py` 的 Qt 启动窗口同风格重写（多层径向渐变、呼吸光晕、错相位涟漪、16 气泡、外缘 alpha 归 0 融进桌面）。两张都保留人物立绘，背景不再是纯色块 | 实拍 `assets\_matting\v3\v3-splash.png` 与 `assets\ui\splash_native.png`（420×620，258 KB） |
| 2 托盘去剪贴板 | 删除「搜索剪贴板内容（读取前先问你）」项，`ask_search_clipboard()` 保留但无入口 | 托盘菜单项清点 |
| 3 隐藏桌宠去重 | 删掉单独的「隐藏桌宠」，只留「显示 / 隐藏桌宠（Alt+Shift+F）」一项 | 同上 |
| 4 陪我聊聊天合并 | 右键菜单删掉「陪我聊聊天」，统一走「设置 → 聊天」页（侧栏第 4 项） | 右键菜单项清点 |
| 5 设置窗口可缩放 | `resize(660,820)` + `setMinimumSize(520,560)` + 右下角 QSizeGrip 抓手，`resizeEvent` 贴角 | 实测 `resize(520,620)` 后 size = 520×620，截图 `v3-panel-small.png` |
| 6 名字框只在编辑时出现 | 平时只显示「名字：大肥鱼」+「修改」按钮；点修改才露出输入框与保存键，保存后收起只留名字 | 截图 `v3-panel-status.png` / `v3-panel-status-edit.png` |
| 7 饱食/水分/心情重做 | 饱食 `0.30/分钟`（约 5.5 小时 100→0），睡着折算 35%；水分严格按「比饱食低 40%」= 饱食的 60%；心情只在「25 分钟无互动」后开始掉（`0.30/分钟`），睡觉暂停；取消「低饱食连带掉心情」 | 脚本验证 init 70 → 1 小时后饱食 52、水分 54.2（比值 60%）；参数取自 MiroPets（halo）、Dilder 设计文档、拓麻歌子社区实测、QQ 宠物（打工消耗高于空挂） |
| 8 动作分级消耗 | 新增 `ACTION_DRAIN` 表：走路 1.2/0.7、跑步 4.0/2.4、跳舞 2.4/1.4、蹦跳 0.6/0.35、被捏 0.3/0.2、看书 3.0/1.8、满屏跑 6.0/3.6、摸鱼 1.0/0.6、清理 5.0/3.0、擦桌面 4.0/2.4、做家务 6.0/3.6、玩耍 3.0/1.8（饱食/水分） | `do_action` 与 `start_task` 均已接入 |
| 9 亲密度系统 | 抚摸 1.0（日上限 40）、聊天 1.0（20）、喂食 1.0（6）、喜好食物 2.0（4）、玩耍 3.0（3）、买玩具 5.0（1）、喝水 0.5（4）；超上限只按两折；分级：80 挚友 / 60 亲密 / 40 朋友 / 20 熟悉 / 0 陌生 | 玩一次玩具 78 → 81；依据同第 7 条搜索（心动小镇好感度机制：抚摸少量 / 喂食中等 / 喜好食物大量 / 玩耍中等至大量） |
| 10 玩具货架 | 新增毛线球 24 金币、逗猫棒 30、泡泡机 36、小黄鸭泳圈 42，背包里点「陪她玩」触发玩耍动作+加心情亲密，玩具不消耗 | 截图 `v3-shop-toys2.png`、`v3-bag-toys.png` |
| 11 打工动作真实化 | 五个工种各自持续表演：看书（前倾点头+书）、摸鱼（慢晃+泡泡）、清理（左右大幅摆+扫帚帚头）、擦桌面（高频画圈+抹布）、做家务（抱箱前移+纸箱），道具用 QPainter 纯代码画，不再 4.2 秒后回 idle 空转 | 五张实拍 `v3-pet-work_*.png` |
| 12 定时任务合并 | 番茄钟并入「日常提醒」（专注计时 25/45/60/停止 + 喝水/久坐/音效三勾选），删除独立番茄钟分组；「定时任务」列表与「昨天使用情况」改为可伸缩，铺满整页无底部空白 | 截图 `v3-panel-remind.png` |
| 13 聊天卡顿与双发 | 双发：`panel.send_chat()` 不再自己 append，统一由 `main.send_chat(text, attach, show)` 挂气泡；卡顿：`_system_text()` 里同步联网段（urllib 15s 超时阻塞主线程）删除，改走已有异步线程 | 清屏后发一条：USER_BUBBLES = 1 |
| 14 历史重复清理 | `load_chat_history` 对相邻同角色同文本同附件去重（清掉旧版双发留下的成对记录） | 重载后无成对重复 |
| 15 气泡换行修复 | 气泡宽度上限按可用宽度算并给 QLabel 设最大宽度，行高用 `heightForWidth` 手动兜底；清屏与货架切换先 `setParent(None)` 再 `deleteLater`，不再出现两个气泡/按钮叠在一起 | 长句实拍 `v3-chat-long.png`，多行完整不裁切 |
| 版本 3.0.0 | `paths.APP_VERSION`、iss 五处同步 | — |

## v2.9.10（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 关于与更新页改版 | 按用户给的参考布局重排：顶部 64×64 头像 + 「鲸鱼娘桌宠」+ 版本 + 一句话；下面两组分区 | 离屏实拍 `assets\_matting\v299-about.png`（706×914） |
| 2 「源码与下载」组 | GitHub 仓库、版本发布页、问题反馈三行，每行带说明与「打开」按钮，走系统浏览器 | 三个链接指向 `github.com/cnbprd/WhaleGirlPet` 及其 `/releases`、`/issues` |
| 3 下载二维码 | 新增 `assets\ui\repo_qr.png`（398×398，白底圆角、深码），指向 releases 页；页内 132×132 展示 + 手机扫一扫说明 | 由 `tools\_make_about_assets.py` 用 qrcode 生成，实拍清晰可扫 |
| 4 顶部头像素材 | 从 `pet_flat.ico` 取最大帧、裁掉透明边、补成正方形再缩到 256，存 `assets\ui\about_logo.png` | 248×248 → 256×256，96,226 字节 |
| 5 去掉群与教程 | 不做 QQ 群、使用教程、加入社区、已满员群折叠；只留仓库、发布页、反馈与二维码 | 页面元素清点无群/教程/社区字样 |
| 6 「帮助与维护」组 | 检查更新 + 清单地址 + 看诊断日志（优先 `dafeiyu-server.log`，没有就开数据目录）+ 打开数据目录 + 软件信息（程序目录/数据目录/本地引擎） | 按钮信号已接；日志路径按运行目录解析 |
| 7 依赖 | `.venv` 新增 `qrcode`（仅生成素材用，运行时不依赖，二维码是静态 png） | `import qrcode` 通过 |
| 版本 2.9.10 | `paths.APP_VERSION`、iss 五处同步 | — |

## v2.9.9（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 1 设置拆成左侧独立页 | 设置页内部的五个子标签取消，关于与更新 / 储存位置 / 语音唤醒 / 天气资讯 / 桌宠行为直接成为侧栏页；`_tab_prefs` 拆成 `_tab_about`、`_tab_store`、`_tab_wake`、`_tab_ambient`、`_tab_pet_behavior`，删掉 `QTabWidget` 与子页包装 | 侧栏 9 页 → 13 页，安装版实拍 `assets\_matting\v299-installed-panel.png`（722×953） |
| 2 面板与托盘改名 | 窗口标题「控制面板」→「设置」；托盘 QAction 同步改「设置」 | 实拍窗口标题栏显示「设置」 |
| 3 图标统一大肥鱼 | `assets\ui\pet_flat.ico` 恢复为透明 Q 版七档 ico（16/24/32/48/64/128/256），面板标题栏加 22×22 `pet_head_256.png` 小头像 | 头像单元格像素检测 149 种颜色、最亮 (245,213,197) |
| 4 启动即崩的括号 | `panel.py:50` `setWindowIcon` 调用少了右括号（压缩前遗留），补齐并加 `icon.isNull()` 守卫 | 源码可正常 import、打包后正常启动 |
| 5 睡觉蹲坐 | `sleep` 分支改为蹲坐打盹：`sy=0.72`、`sx=1.06`、头顶下沉、慢呼吸、头 18 秒歪一次 | 四帧对比 `assets\_matting\v299-sleep-sheet.png` |
| 6 动作不再换衣 | 非默认皮肤不套动作帧，靠程序化动作表演 | 汉服下立绘不变、默认皮肤仍用帧 |
| 7 右键菜单精简 | 托盘/右键删掉「语音说一句（Ctrl+Alt+V）」「今天天气」「说条科技新闻」「换天气城市…」，功能迁进「语音唤醒」「天气资讯」页 | 菜单项清点只剩常用项 |
| 8 硬件探测缓存 | `hwinfo.snapshot()` 打开面板被调 9 次、每次起 `nvidia-smi` 子进程 60~70ms；加 `_CREATE_NO_WINDOW` 与 90 秒缓存 | open_panel 3.9s → 1.84s |
| 9 子进程禁窗 | `hwinfo`、`secscan._run_ps()`、`suspect_processes()` 三处 `subprocess.run` 补 `creationflags=0x08000000` | 点安全体检不再闪黑框 |
| 10 麦克风检测缓存 | `voice_cmd.has_microphone()` 每次 0.4~0.5s、一次刷新查两次；加 `_MIC_TTL=300` 缓存 | 刷新耗时 0.84s → 0.12s |
| 11 Ollama 请求去重 | `local_llm._http_json` 一次打开被调 12 次；加 `_HTTP_CACHE` + `_HTTP_TTL=4.0` | 累计 0.68s 降到 2~3 次请求 |
| 12 主题不重复套 | `apply_theme()` 每次全量 `setStyleSheet`（130 控件、0.29s）；记住 `_theme_mode`，同主题直接返回 | 二次打开不再花这 0.29s |
| 13 性能实测 | 源码 open_panel 3.9s → 1.84s → 1.54s；`refresh()` 0.84s → 0.01s | 安装版冷启首开 1.89s、热开 0.31s；10 秒 CPU 0.36s（单核 3.6%）、内存 119MB |
| 版本 2.9.9 | `paths.APP_VERSION`、iss 五处、面板右上角同步 | `dist\WhaleGirlPet-Setup-2.9.9.exe`（86,684,968 字节） |

## v2.9.8（2026-11-25）

用户 8 条反馈，逐条落地：

| 项 | 改动 | 实测 |
|---|---|---|
| 1 番茄钟/提醒并入定时任务 | 侧栏 10 页 → 9 页：`_tab_remind` 改成合并页（番茄钟 + 日常提醒 + 定时任务 + 昨天使用情况），页名统一「定时任务」；`panel_v2.build_schedule` 供合并页复用，旧 `tab_schedule` 保留兼容 | 实拍 `assets\_matting\v297-panel-02-定时任务.png`，四块内容一屏放得下 |
| 2 本地大模型补模型仓库与建议 | 「本地大模型」组新增「模型仓库」列表：★ = 按本机配置推荐，列出名称、体积、已装/可下/仅仓库；双击或「下载选中的」直接走 `ctl.download_model` | 实拍 `v297-panel-06-自定义模型.png`：Qwen3-4B 已装、DeepSeek-1.5B 可下、★DeepSeek-7B 可下，推荐理由在下方 |
| 3 迁移后自动删旧文件 | `_migrate_store` 复制完逐项删旧；被数据库/缓存占用的写 `%APPDATA%\WhaleGirlPet\pending_cleanup.json`，`paths.cleanup_pending()` 在下次启动（数据库打开前）再清一次，清完删标记 | 代码路径完整；**没在用户真实数据上执行迁移**（避免动 11.8GB 模型目录与记忆库） |
| 4 去掉金币到账语音 | 删掉每分钟自动 +2 金币的 `coin_timer` 与「叮——又攒了一点金币」气泡/音效；金币只从打工结算来 | 自检 `has_coin_timer=False`；顺带堵住一小时白送 120 金币的通胀口子 |
| 5 做动作不再换衣服 | 动作帧只有默认女仆那一套：换装/萝莉形态下 `do_action` 不再套帧，保留当前立绘，靠 `_tick` 的摆臂/跳/转表演；默认皮肤仍用帧 | 自检：汉服下 `hanfu_base_unchanged=True`、默认装 `default_uses_sprite=True` |
| 6 睡觉要有变化 | `sleep` 分支从「透明度 0.85 站着不动」改成压暗到 0.70 + 慢呼吸（0.9Hz）+ 缓慢歪头打盹（±7°）；睡觉前先收掉正在播的动作 | 自检：`sleep_state=sleep`、`sleep_alpha=0.7`、`sleep_rot=2.9` |
| 7 设置拆成四个模块 | 「设置」页内改子标签：关于与更新 / 储存位置 / 语音唤醒 / 天气资讯 / 桌宠行为（v2.9.7 的桌宠行为保留成第五页）。关于页补「软件信息」：程序目录、数据目录、本地引擎、源码仓库；天气资讯加六类资讯按钮 + 文本框 | 五个子页实拍 `v298-prefs-0..4`；点「体育」实抓 6 条标题（田秉毅任国羽主教练 / 林丹谈羽毛球…） |
| 8 空的设置面板补上名字 | 设置页顶部加「设置」大标题；右键与托盘入口文案统一改成「设置…」（原「桌宠行为设置…」「主题（在设置里改）」） | 实拍 `v298-prefs-0-关于与更新.png`：顶部「设置」两字与五个子标签 |
| 版本 2.9.8 | `paths.APP_VERSION`、面板右上角、安装包文件名同步 | `dist\WhaleGirlPet-Setup-2.9.8.exe` |

## v2.9.7（2026-11-25）

本轮是用户 14 条改造清单的落地。基准来自用户原话，逐条对账见下表。

| 项 | 改动 | 实测 |
|---|---|---|
| 1 每次更新及时进 git | 新增 `tools\release.ps1`：一条命令完成「版本号校验 → PyInstaller 打包 → Inno 编译安装包 → `git add -A`/commit/push origin main → 打印 CI 地址」；`-Bump` 可自动末位 +1，`-SkipBuild` 只推代码 | 本轮用它发布 v2.9.7（提交与 CI 结果见仓库 Releases） |
| 2 换装后「白眼」 | 逐张目检 8 套皮肤：`blackgown` / `blackgreen` / `blackred` 三套原图眼睛只有眼白、没有瞳孔；已重绘黑瞳（黑红款保留红瞳），原图备份在 `assets\_matting\v297\backup_*.png` | 对比图 `assets\_matting\v297\skins_all.png`（修后）与 `backup_blackred.png`（修前）；其余五套为闭眼设计，不是缺陷 |
| 3 llama → dafeiyu | 运行目录 20 个可执行入口早已是 `dafeiyu-*`；本轮续改：`runtime\llama-server.log`→`dafeiyu-server.log`、`runtime\_dl\llama-cpu.zip`→`dafeiyu-cpu.zip`、`test_offline_llama.py`→`test_offline_dafeiyu.py`（内部改为 `dafeiyu_cpp`）、`build.ps1` 注释、`README.md`/`PROJECT.md` 的引擎名 | **10 个 `llama-*.dll` 保留**：临时副本里改成 `dafeiyu-*.dll` 后 `dafeiyu-server.exe --version` 返回 `0xC0000135`（STATUS_DLL_NOT_FOUND），Windows 导入表写死名字，改了本地模型就起不来。`bench_ollama.py` 测的是 Ollama（另一款软件），未改名 |
| 4 桌宠行为集中到设置 | 设置页新增「桌宠行为」组：碎碎念、点击音效、始终置顶、跟随鼠标、换装、大小、形态、主题 八项一屏；音色仍在「音频库」 | 实拍 `assets\_matting\v297-panel-04-设置.png`：八项全在，无裁切 |
| 5 动作/投喂撤出面板 | 养成页删掉动作按钮与四格零食，只留「背包 / 零食商城 / 去打工」三个入口；动作由 `care_timer` 每 60 秒判断，12~20 分钟偶发一次「现在想做哪个？」两选项气泡（12 秒不选自己随机来一个），也能语音下指令 | 实拍 `v297-panel-00-养成.png`、`v297-win-ask.png`（挥挥手 / 跳个舞 + 「不理我过一会儿自己随便来一个」） |
| 6 背包 | `state.bag` + `buy()`/`eat()`/`add_to_bag()`；饿了吃、从背包拿、投喂时不饿就存进背包；背包实体窗口点一下即吃 | 逻辑自检 5 项全 PASS：买一份进背包、扣钱、从背包吃、空包不再凭空吃、旧 `feed` 接口兼容 |
| 7 零食商城 | 新增 `app\snacks.py`：主食/肉鱼/甜点/饮品/水果/高档/新品 七类，价格硬约束 4~45 金币；「联网补货」抓新零食并记 `shop_refreshed_at`；语音「零食商城/买零食」直接呼出；入口挂在打工页底部 | 实拍 `v297-win-shop.png`（金币 120、白米饭 12、面包 7、饭团 12、泡面 15）；自检 20 项物品价格全部落在 4~45。定价基准：打工单次 5~15 金币（学习听课 15、清理 14、家务 12），最贵零食约三四次打工 |
| 8 打工语音 + 10 秒 | 「去打工/打工」→ 随机 3 个活，气泡给选项，`timeout_ms=10_000`，不点就自己随机开工；状态栏里也有「去打工」 | 代码路径 + 状态栏实拍；10 秒超时未实跑（逻辑与动作气泡同一套） |
| 9 可显现状态栏 | 饥饿/口渴/心情差/金币低于 20% 任一命中 → 大气泡状态栏：四项数值 + 打工 / 投喂 / 喝水；40 秒不理自动收起，同一需求 10 分钟冷却 | 实拍 `v297-win-status.png`（饱食 30 触发，三按钮齐全） |
| 10 按本机配置装最搭模型 | `app\hardware.py`：读显卡/显存/内存/CPU 线程，`best()` 给出推荐与理由；面板「按本机配置重新推荐」 | 实拍 `v297-panel-06-自定义模型.png`：GTX 1060 6GB / 31.9GB / 8 线程 → 推荐 DeepSeek-R1-Distill-7B（Q4） |
| 11 换硬件提醒换模型 | 启动 30 秒查一次、之后每小时一次；`diff()` 比对显存/内存/线程，有变化就在气泡里说「硬件变了：显存 6.0→12.0，我重新配成 X」 | 自检：6→12GB 被识别为「显存(GB)：6.0 → 12.0」；无变化不报 |
| 12 换硬件自动适配 | 检测到变化即写 `llm_model_recommend`、更新 `llm_model_file`，没下载就提示去「自定义模型」下载 | 同上；未在真实换卡场景验证 |
| 13 做小软件 | 新增 `app\maker.py`：语音或聊天说「做个小软件/小工具/写个脚本」→ 本地模型出代码 → 抽 ```python 块 → 静态风险检查（shell=True、os.system、格式化、删注册表、关机、反弹连接等 10 类）→ 存到 数据目录\scripts → 用户点「运行」才执行，20 秒超时、输出截断 | 自检 PASS：`os.system('del /f C:\\*')` 被判「直接调 shell」；普通 `os.path.expanduser` 脚本放行；代码块抽取正常 |
| 14 主题迁进设置 | 主题下拉并入「设置 → 桌宠行为」，切换即 `set_theme` + `apply_theme`，托盘主题子菜单保留 | 设置页实拍可见「主题 深色」下拉 |
| 版本 2.9.7 | `paths.APP_VERSION`、面板右上角、安装包文件名同步 | `dist\WhaleGirlPet.exe` 与 `dist\WhaleGirlPet-Setup-2.9.7.exe` |

## v2.9.6（2026-11-25）

本轮是用户 16 条改造清单 + 3 个补充项的落地。

| 项 | 改动 | 实测 |
|---|---|---|
| 托盘图标换成大肥鱼 | 新增 `assets/ui/pet_flat.ico`（透明底 Q 版，16–256 七种尺寸）；`main.py:_build_tray` 图标优先取它，托盘菜单「打开控制面板」也用同一张；窗口图标同步 | 启动后托盘正常显示、菜单项带图；图标文件 140,034 字节 |
| 养成页名字锁定 | 名字输入框平时 `setReadOnly(True)`，后面加「修改」「保存」两个按钮；点修改才解锁、保存才写库并锁回去；`refresh()` 加了编辑态守卫，不会把正在输的字冲掉 | 面板实拍 `assets\_matting\v296-panel-00-养成.png`：输入框可用、修改亮、保存灰 |
| 设置→自定义模型 + 新建设置页 | 原「设置」页改名「自定义模型」（留联网后端管理、自主行动、本地大模型）；另建真正的「设置」页，放关于与更新、储存位置、语音唤醒、天气资讯模块、聊天入口 | 面板实拍 `v296-panel-04-设置.png` / `v296-panel-06-自定义模型.png`，五块内容一屏放得下 |
| 定时→定时任务 | 侧栏文案与页标题统一成「定时任务」 | 实拍 `v296-panel-09-定时任务.png` |
| 语音人格→音频库 | 页名改「音频库」，顶部说明写明「换音色只换语气和口音，不动她的性格」；原「设置」页的「音频设置（本地导入）」整组迁入 | 实拍 `v296-panel-05-音频库.png`，音量/跟随系统/动作音效/导入按钮都在 |
| 性格只从聊天长 | `emotion.apply_text()`：按夸奖、凶人、撒娇想念、示弱倾诉四类线索，极小幅改情绪与性格（示弱会让她温柔 +0.7）；面板养成页只读展示「只从你们的聊天里慢慢长出来，不能手动改」 | 面板实拍首行「性格：黏人（只从你们的聊天里…）」；`py_compile` 通过 |
| 储存位置可改并整体迁移 | `paths.default_data_dir()` / `data_dir()`：数据根目录由 `%APPDATA%\WhaleGirlPet\data_root.txt` 指向，用户可迁到任意盘；设置页提供「浏览…」「迁移到这里」「打开数据目录」「迁回默认位置」，迁移做整目录复制（`shutil.copytree`），确认后重启生效 | 设置页实拍显示当前目录；迁移与改回只走文件复制，未在用户数据上实际执行 |
| 语音唤醒（改唤醒词） | 「语音说一句」按钮迁到新设置页；新增唤醒词输入框，逗号分隔最多 6 个，存 `config["wake_words_extra"]`；`wake_words()` 把它并入候选（仍自动带「你好，X」） | 设置页实拍显示「现在的叫法：大肥鱼（可再加自己的）」 |
| 天气资讯模块 | 天气开关、城市（「保存」→ `set_weather_city` 重置坐标缓存）、科技新闻开关、「现在试一条」全部收进设置页 | 实拍里城市读到当前配置「郑州」 |
| 聊天入口合并 | 右键「陪我聊聊天」与设置页「打开聊天」都落到同一个聊天页；`_goto_chat()` 同时聚焦输入框 | 实拍设置页底部一行说明 + 按钮 |
| 剪贴板先授权 | 托盘去掉「用 Tabbit 搜索剪贴板」，改为「搜索剪贴板内容（读取前先问你）」→ `ask_search_clipboard()` 弹授权框，选「同意，去搜」才读剪贴板，读完不留存 | 实拍 `assets\_matting\v296-clip-ask.png`：弹框「读取剪贴板 / 要用我剪贴板里的内容去搜一下吗？」+「同意，去搜」「不用了」；点「不用了」后校验 `search_in_browser` 调用次数 = **0**（没读剪贴板） |
| 答不上来先联网学 | `_finish_reply` 命中「不知道/查不到/没联网…」时触发 `_web_relearn`：后台线程抓 Bing 结果 → 拼进 system 提示 → 让模型用自己话重答；prompt 明确「不许整段照抄、不许列链接和来源清单」；查不到就老实说查不到 | 静态链路完整；**未联网跑真实问答验证** |
| 启动屏原生图 | `WhaleGirlPet.spec` 用 `Splash` 对象（`splash_native.png` 360×500 深色渐变卡），并把 `splash_obj.binaries` 一起塞进 EXE——Tcl 9 的 `tcl90.dll`/`tcl9tk90.dll` 不显式带上，bootloader 会报 `SPLASH: could not find requirement tcl90.dll` 并弹错 | 首版就踩了这个错（`boot_0.png` 拍到 Error 框）；补 dll 后实拍 `boot_1.png`：解压期显示深色启动卡，程序起来后自动让位给透明自绘屏 |
| 启动屏间距微调 | `splash.py` 的脚底线 402→380、点环 +26→+22、文字基线 +52→+80，人物/点环/文字不再挤在一起 | 代码改动；未重新实拍自绘屏 |
| 安装向导加第四问 | 新增「要不要顺手装个本地模型？」页（要，装一个 / 先不装）；选「要」时在 `ssPostInstall` 写 `{app}\want_local_model.flag`，程序首次启动读到标记就自动下 Qwen3-4B（下完删标记） | 实拍四页全过：`w296_p1.png`…`w296_p4c.png`；第四页副标题两次压缩才在单行放得下 |
| 安装向导右上角图彻底去掉 | `WizardSmallImageFile` 改用全透明 `art\small_blank.png` | 实拍第一页右上角既无大肥鱼也无白方块 |
| 选盘自动建目录 | 「浏览…选盘」只选到盘根（`D:\`）时自动拼 `WhaleGirlPetApp` 并 `ForceDirectories` 建好 | 代码沿用上一轮实现，本轮未改 |
| 安装 30 分钟无操作自动关 | `art\idle_close.ps1` 看门狗：系统空闲 ≥1800 秒就结束安装窗口；开始装文件后靠 `installing.flag` 立即退出，绝不杀正在安装的进程 | 编译通过；**未等满 30 分钟实测** |
| 更新每小时提醒 | 手动点「检查更新」发现新版本后开 `QTimer` 60 分钟提醒一次（托盘 + 气泡），下载完成即停；更新对话框 30 分钟无人处理自动关闭 | 代码路径完整；**未实跑一小时** |
| 清掉 dist 历史包 | 删除 2.6.0–2.9.3 全部历史安装包/portable/source/sha256 与 `dist\runtime` 副本（根目录 `runtime` 原样保留） | dist 16,934.1 MB → 143 MB；剩 `WhaleGirlPet.exe` + `WhaleGirlPet-Setup-2.9.5.exe`，之后又产出 2.9.6 安装包 |
| 版本号 2.9.6 | `paths.APP_VERSION`、iss 的 AppVersion/AppVerName/UninstallDisplayName/OutputBaseFilename/标题同步 | 面板右上角显示 `v2.9.6`；产物 `dist\WhaleGirlPet-Setup-2.9.6.exe`（86,800,952 字节） |

## v2.9.5（2026-11-25）

| 项 | 改动 | 实测 |
|---|---|---|
| 启动加载动画 | 新增 `app/splash.py`：无边框浮层画圆角卡片——鲸鱼娘立绘轻微上下浮动、标题「鲸鱼娘加载中」+ 三个呼吸点、细进度条、右下角版本号；`main()` 改为先显示它，Controller 分三步初始化（读取配置 → 加载形象与语音 → 露出桌宠），最短驻留 2 秒再淡出 | 真实桌面连拍：约 0.6 秒出现「鲸鱼娘加载中 v2.9.5 / 正在叫醒鲸鱼娘…」，约 1.3 秒开始淡出时桌宠已就位；截图 `assets\_matting\boot_1.png`、`boot_4.png` |
| 启动不再弹更新框 | 自动检查更新从 6 秒延到 20 秒，避开启动屏；`silent` 检查发现新版本时**不再弹 QMessageBox**，改发一条托盘通知，并把 `pending_update` 记进配置，装不装由用户在面板里决定 | `_on_update_result` 的 silent 分支只调 `tray.showMessage`；手动点「检查更新」仍保留对话框 |
| 对话气泡式安装向导 | 重写 `installer/whale_pet.iss`：禁用欢迎/选择目录/任务/准备四页，改成三张自定页——左侧白色气泡提问、右侧大肥鱼立绘、气泡内两个选项按钮。位置页选「就用默认位置」或「我自己挑一个」（复用被隐藏的浏览按钮，取消则原地不动）；桌面快捷方式由 `WantDesktopIcon` 控制；装完是否立刻启动由 `WantWake` 在 `ssPostInstall` 决定 | 真实运行安装包逐页点击：612×471 窗口，三页按钮都能推进到安装进度；日志 `runtime\setup_log3.txt` 记录 Installing 与用户取消回滚 |
| 右上角图标去掉圆底 | 新增 `installer/art/small.png`（Q 版鲸鱼娘、透明底），并设 `WizardSmallImageFile`，替换 Inno 由 `SetupIconFile` 派生出的圆形徽章 | 实拍：右上角只剩 Q 版角色，无圆形背景 |
| 安装页图片加载修正 | `TBitmapImage.Bitmap.LoadFromFile` 只认 BMP，直接读 PNG 会抛 `Bitmap image is not valid`；改用 `TPngImage` 加载后 `Bitmap.Assign` | 首版运行即在 `InitializeWizard` 报错（`runtime\setup_log.txt`）；改后三页立绘/气泡正常渲染 |
| 版本号 2.9.5 | `app/paths.py` 与 `installer/whale_pet.iss`（AppVersion / AppVerName / UninstallDisplayName / OutputBaseFilename）同步到 2.9.5，README 当前版本同步 | 编译产物 `dist\WhaleGirlPet-Setup-2.9.5.exe`；窗口标题 `Setup: 鲸鱼娘桌宠 2.9.5` |

## v2.9.4（2026-11-24）

| 项 | 改动 | 实测 |
|---|---|---|
| 项目迁到 F 盘 | 全部资料（含 15.57GB `runtime` 与模型库）从 `C:\Users\yangmengke\Doubao\chats\2026-11-23\new-chat\whale-girl-pet` 搬到 `F:\WhaleGirlPet`，用 robocopy 先复制不删源 | 源 1224 文件 17.03GB；目标 1302 文件 32.60GB（多出的 78 个全在 `dist\runtime`，是 F 盘原有的打包副本）。按目录核对：runtime 78/78、assets 598/598、app 40/40、tools 140/140、build 14/14 一致；`paths.runtime_dir()` 解析为 `F:\WhaleGirlPet\runtime` |
| 面板去掉「音频库」页 | 侧栏不再挂 `panel_v2.tab_audio`（动作音效/音量设置仍在「设置」页） | 侧栏 12→10 项，列表里没有「音频库」（`test_v294.py`） |
| 面板去掉「记忆知识」页 | 记忆与知识库不在面板展示；托盘新增「打开数据目录（记忆 / 知识库 / 音色缓存）」，直接打开 `accounts\default` 本地查看 | 托盘菜单出现该项；`refresh()` 里记忆段加了 `hasattr` 守卫，不再每次刷新抛异常 |
| 模型库分「已安装 / 内置」两段 | 原先只按内置目录罗列、已下载的只在行尾追加「已下载 X MB」。改为列表顶部独立「■ 已安装模型（N 个，可直接用）」分区，扫 `runtime/models/*.gguf`，非内置的自定义 gguf 也列出来；下面才是「■ 内置模型（一键下载）」 | 已安装 4 条 = 本地 4 个 gguf；分区标题顺序断言通过（`test_v294.py`） |
| 模型联网添加 | 模型库页新增输入框：贴 `.gguf` 直链或 hf-mirror 仓库页 → `model_dl.resolve_gguf_url` 解析（仓库页走 `/api/models` 挑 Q4 非 mmproj 的 gguf）→ 下载到 `runtime/models`，下完自动进「已安装」 | `hf-mirror.com/Qwen/Qwen3-4B-GGUF` → 解析出 `Qwen3-4B-Q4_K_M.gguf`；`…/x.gguf?download=true` 也能取对文件名；只接受 http(s) 与 `.gguf`，已存在不重复下 |
| 音色联网添加 + 试听 | 「语音人格」页新增音色实验台：后台线程拉微软音色库（中文排最前）→ 选音色 → 「试听选中」按当前音高/语速/音量合成播放 → 满意点「存为我的音色」写进 `config["custom_voices"]`，并与 8 个内置人格并列在人格下拉里 | 存库、下拉出现、切换生效、参数（pitch 5 / rate 3）随人格带走，5 条断言全过（`test_v294.py`） |
| 音色优化指令 | 新增 `voice_tweak.parse`：把「尖一点 / 沉一点 / 慢一点 / 快 20% / 音高 20 / 音量 60 / 默认」解析成 音高/语速/音量 三个值，逐条给出数值解释；听不懂时不动参数并提示怎么写指令 | 8 条指令逐条断言命中；「尖一点，慢 10%，音量 70」→ 滑块 (8,-10,70) |
| 修：Edge TTS 的 volume 不生效 | 同一句分别用 100% / 70% / 40% 合成，返回 mp3 字节数完全一致（23616 三次相同），确认 Edge 端音量参数对这档输出无可见影响；改为**播放端**控制：`audio_manager.play_file(path, priority, volume)` 用 `QAudioOutput.setVolume`，并延续「跟系统音量」开关 | `play_file(vol=40)` → `output.volume()==0.400`；不传 volume → 0.800（按全局音频设置 80%）；47kHz 音频正常出声 |
| 自定义音色能真的用起来 | `persona` 增加 `register_custom()` / `has()`，`get()`/`persona_index()` 合并自定义音色；`set_persona` 与 `voice_profile` 取值改走 `pers.get()`（原先写死查 `PERSONAS`，自定义音色会被拒） | `pers.get("mine_zh_CN_XiaoyiNeural")` 能读到 voice/rate/pitch |
| 项目自包含（环境进项目） | 新建项目内 `.venv`（Python 3.14.7），按 `requirements.txt` 装 PySide6 6.12.0 / edge-tts 7.3.1 / psutil 7.2.2 / pycaw 20260927，不再依赖 C 盘 chats 下的旧环境；`.gitignore` 补 `.venv/` | `.venv` 665 MB；用它跑 `test_v294.py` → ALL PASS；项目总计 33.25 GB |
| 一键启动 | 新增 `启动鲸鱼娘.bat`（pythonw 静默启动）与 `启动-查看日志.bat`（带控制台看报错） | 两个脚本按相对路径定位 `.venv`，找不到时打印建环境命令 |
| 交接文档 | 新增 `PROJECT.md`：目录地图、启动方式、面板 10 页现状、音色/模型添加步骤、数据目录、6 条已踩过的坑、测试索引、待办与迁移核对记录 | 供项目内新会话直接读，解决"新窗口看不到上次对话"的问题 |
| 版本号 2.9.4 + CI 自适配 | `app/paths.py` 的 `APP_VERSION` 与 `installer/whale_pet.iss` 四处同步到 2.9.4；CI 改为从 `paths.py` 读版本号、文件名不再写死，Release 不存在时自动 `gh release create` | 推送后 run `45435329913` 成功；Release `v2.9.4` 自动创建，6 个资产（Setup 67.29MB / portable 65.47MB / source 5.41MB + 3 个 sha256） |
| 旧副本清理 | 删除 C 盘 `whale-girl-pet`（17.03 GB）与旧 `.venv`（839 MB），删前核对「C 盘独有文件 = 0」；同时结束了占用 C 盘 dafeiyu DLL 的残留探测进程 | `C:` 剩余 798.5 → 816.0 GB（释放约 17.5 GB）；空目录壳被句柄占用暂留，重启后可 `rmdir` |
| 真实桌面目检 | 真实（非离屏）打开面板核对两页，发现音色实验台滑块右侧说明文字贴边；把提示缩短为「低 ← → 高」等三则 | 截图中文渲染正常、右上角显示 `v2.9.4`；改后滑块宽度变大、不再贴边（`assets\_matting\real-model.png` / `real-voice2.png`） |

## v2.9.3（2026-11-24）

| 项 | 改动 | 实测 |
|---|---|---|
| 修：右键托盘图标把桌宠藏了 | `tray.activated` 原先不分按键原因一律 `toggle_visibility`，右键弹菜单前先触发了一次隐藏；改为只有左键 `Trigger` 才切换 | 直接调用 `_on_tray_activated(Context)` 后 `pet.isVisible()==True`；`Trigger` 则变 False |
| 静音模式 | `_speak()` 增加 `mute_idle`：`priority=0`（闲聊、天气、新闻、自主台词）只出气泡不出声，对话回复与投喂/拍拍照常发声 | priority0 调用 TTS 次数 0；priority2 为 1；关掉静音后 priority0 恢复发声 |
| 切换类动作静默 | `SILENT_ACTIONS={"change"}`，换装动作不再播「等我换件衣服……」 | `on_action("change")` 触发 TTS 次数 0 |
| 面板改 macOS 风格 | 顶部横排标签换成左侧 `QListWidget` 侧边栏（138px）+ 右侧 `QStackedWidget`；侧栏胶囊选中态、顶部标题栏与版本号 | 侧栏 12 项、宽 138px、点选能切页；浅色与深色两套截图生成 |
| 面板数值条重做 | 原先写死 `#333` + `█░` 字符，深色主题下糊成一片；改为按主题取色的富文本色块条，低值数字标红，深色轨道提亮 | 浅色/深色放大截图各一张，文字与轨道均可辨 |
| 修：摔一跤把立绘转成横躺 | `tumble` 的 `rot` 原先是 `62 + 298*u`（一路到 360°），整张立绘在屏幕上横着躺（录屏 f_052）；限到 22° 以内的失衡摆动，保留腾空与落地压扁 | 逐帧采样 rot 峰值 22.0°、sy 最低 0.71、结束回到 idle（`test_tumble.py` ALL PASS） |
| 立绘统一（第一批） | 新增 `docs/CHARACTER.md` 作为身份母版规范；`default` / `longmaid` / `hanfu` / `sleep` 按母版重绘并替换，旧图备份在 `assets/_raw/backup_20261124` | 四张均 512 高、`alpha_min=0`，脸与母版一致 |
| 去底工具修正 | PIL 13 的 `ImageDraw.floodfill` 实测不生效（`thresh` 与种子值不匹配时静默不改像素），改为「逐行游程 + 并查集」自实现，并自动识别黑底/白底 | 黑底图透明占比 50.9%，被裙摆包围的白围裙未误伤 |
| 接外部浏览器 | 托盘新增「用 Tabbit 搜索剪贴板」：取剪贴板文本 → `QProcess.startDetached` 拉起本机 Tabbit 打开 Bing 搜索；没装则退回默认浏览器 | 探测到 `D:\Tabbit Browser\Application\Tabbit Browser.exe`；拦截调用核对 exe 路径与 URL 编码；空剪贴板不启动并给提示（`test_v293b.py` ALL PASS） |
| 开源文档 | 重写 README、新增 LICENSE（MIT + 角色二创声明）、本日志、`docs/ARCHITECTURE.md`、`docs/FEATURES.md`、`requirements.txt` | — |
| 版本号 | `paths.py`、`installer/whale_pet.iss` 四处升到 2.9.3 | — |
| 修：睡眠表情脸不一致 + 尺寸跳大 | 录屏 f_07 暴露出 `sleep.png` 是另一张圆脸、且坐姿图按图高缩放后比站姿大一整圈（窗口 466→339）。用母版脸重绘（尖耳/额前蓝宝石/闭眼眼线一致），去底后把人物重排为画布高度的 62% | 新图 303×512、`alpha_min=0`、透明 63.4%；窗口 `339×485`，与 default `314×485`、longmaid `329×485` 同量级（`test_flash.py` 无异常采样） |
| 修：双屏下桌宠"凭空消失" | `_clamp_to_screen` 原先把 `_pad` 加到右边界（上限 `scr.right()+pad`），双屏时窗口能被推到副屏；`follow` 分支也完全没有边界。改为「至少 65% 窗口留在主屏」，follow 每帧也走一次 clamp | 主屏 1920×1032 + 副屏 1440×900；推到屏外后回收，主屏内保留 65.0%；左/下边界与正常位置均不动（`test_clamp.py` ALL PASS） |
| 发布通道 | github.com 网页上传始终塞不进文件（`input#releases-upload` 是 1×1 的 `sr-only`，注入与拖放均无效），改为 GitHub Actions 在 runner 上打包并 `gh release upload` | 首次运行 9 步全绿，Release 挂上 6 个资产；CI 产物不含 `runtime/dafeiyu`，故 Setup 67.47MB < 本地 89.55MB |

### 做到一半 / 待办

- 各皮肤立绘的「脸不一致」需要统一重绘（生成批次不同），本轮未动素材。
- 果冻过渡动画（形态/换装/动作切换的插值回弹）仍未实现。
- Release v2.9.3 资产已改由 GitHub Actions 构建并上传（Setup 67.47MB / portable 65.64MB / source 5.58MB + 三个 sha256）；本地浏览器上传通道仍不通，不要再试网页拖放。

## v2.9.2（2026-11-24）

| 项 | 改动 | 实测 |
|---|---|---|
| 真人音色提炼 | `app/voice_profile.py`：B 站两段真人配音做 40ms 帧基频统计，用 Edge TTS 实测曲线反查 pitch，得 `jingjing` 363.6Hz / `linluo` 285.7Hz | 反查四组偏差 −3.3/−1.3/−0.3/+4.1 Hz；端到端 372.1Hz 对 363.6Hz 差 8.5Hz |
| 主题三档 | `app/theme.py` + `assets/ui/theme_light.qss`；托盘「主题」子菜单 | 系统浅色 → auto 解析 light；浅色下数值条清晰可读 |
| 语音唤醒词 | `wake_words()` / `_match_wake_word()`：`大肥鱼`、`你好，大肥鱼`、`你好，<角色名>` | 「今天天气怎么样」不误拦 |
| 托盘菜单合并 | 右键菜单的面板/隐藏/退出移入托盘 | 菜单项实测顺序正确 |
| 形态切换静默 | `on_form_change` 去掉语音 | 源码无 `_speak` |
| 去蒙版 + 活动余量 | 默认 `alpha_mask=False` 走真透明；`PAD_RATIO=0.18` 外扩窗口并做 pad 补偿 | 窗口 606×931 / 立绘 360×685，起跳与翻滚不裁头 |
| 发布 | Release v2.9.2 上线 4 个资产（安装包 89.56MB / portable 74.12MB / 源码 27.73MB / sha256） | `_pick_assets()` 正确挑到 Setup 与校验文件 |

## v2.9.1

- 去方形边界（`setMask` 方案，后因锯齿与裁边在 2.9.2 弃用）
- 联网更新重写：`api.github.com` latest + 分块下载 + SHA256
- 开机静默检查更新

## v2.9.0

- 天气播报（三源级联）、科技新闻、全屏自动躲避（DWM 可见边框判定）、拔电省电、右键入口

## v2.8.0

- 语音优先级抢断、自主行动权重池、夜间休息池、频繁戳抗议、脚底对齐

## v2.7.0

- 动作音效跟随语音人格（8 人格 × 20 动作共 160 条）、绿茶人格按参考视频重做

## v2.6.0 及更早

- 养成 / 打工 / 番茄钟 / 记忆知识 / 安全体检 / 多账号 / 素材与立绘多轮重做
