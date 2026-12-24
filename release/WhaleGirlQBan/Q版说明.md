# 鲸鱼娘 · Q版形态（当前默认版）

> 依据参考图 `素材库/人物素材/大肥鱼Q版形态.jpg` 程序化建模的全年龄 Q 版 3D 鲸鱼女仆桌宠。
> 成人版模型 `whale_girl.wgm` 保留但不再默认加载。

**启动方式**：双击解压目录里的便携启动脚本 `启动鲸鱼娘.bat`（脚本用 `%~dp0` 定位同目录 `3d\whale3d.exe`，解压到任意盘符/目录均可用；也可直接运行 `3d\whale3d.exe`）；启动约 4 秒后会自动挥手问好一次。

## 分发版（release）

- 目录：`release/WhaleGirlQBan/`，压缩包：`release/WhaleGirlQBan_v1.zip`（压缩后约 9.4 MB，解压后目录约 20 MB）
- 签名状态：**未签名（NotSigned）**，Windows SmartScreen 可能提示“未知发布者 / Windows 已保护你的电脑”；校验值见同目录 `release/WhaleGirlQBan_v1.zip.sha256`，下载后先运行 `Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256` 对比，再选择“更多信息 → 仍要运行”
- 内容：`启动鲸鱼娘.bat`、`3d/whale3d.exe` + `SDL3.dll` + `wg3d.dll` + `assets/models/whale_girl_qban.wgm`、`assets/2d_bridge/`（2D 卡面贴图）、`content.json`（包根内容清单）、`Q版说明.md`、`演示/`（总览海报、启动问好 GIF、动作演示 GIF、尺寸对照）
- 独立启动验收：从发布目录启动日志 `Model loaded: ... (35488 triangles, 28 joints, 408 morph targets)`、`Sprite layer: ready`、`Hit mask ready: 150x220`、`Wave: triggered by greeting`，窗口「鲸鱼娘」、`AboveNormal`，fps 约 30
- 发布版完整回归：`build/qban_v1/_release_e2e.py` 用发布目录的 exe 与默认模型跑 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised），`exit=0`；`wave.log` 含 `Wave: triggered by head pat` 与 `Wave: chain RightArm ready target=(-0.250,0.990,0.081)`，证据在 `build/qban_v1/actions_release/`（含 `actions_sheet.png`、`summary.json`）
- 中文路径：v3.5.83 起已支持；设置/图集改由 `SDL_IOFromFile` / `SDL_LoadFile` 按 UTF-8 转宽字符读取，实测把发布目录放在中文路径下仍 `Sprite layer: ready` 且 `expression/angry` 卡面可见。仍建议纯英文或数字路径，降低第三方工具/旧版备份误判风险

## 当前规格

| 项 | 值 |
|---|---|
| 模型文件 | `3d/assets/models/whale_girl_qban.wgm` |
| 面数 / 关节 / 表情键 | 35,488 tris / 28 joints / 408 morph targets（24 项 ARKit 表情） |
| 模型 SHA256 | `B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D` |
| 壳 | `3d/whale3d.exe`（备份 `3d/whale3d_qban_patched.exe`，v3.5.138 壳：无头诊断输出支持 Unicode 路径；v3.5.139 壳：`--node2=` 场景 JSON 支持 Unicode 路径；v3.5.140 壳：顶部无坠落空间空投不再触发落地冲量；v3.5.141 壳：设置窗模型下拉展开时重扫 `assets/models`；v3.5.142 壳：外部启动模型保留真实路径，设置窗原样应用不再切回 QBan；v3.5.143 壳：外部同名模型优先按全路径选中并标注“（外部）”；v3.5.144 壳：设置窗打开期间自动漫步暂停，关闭后恢复；v3.5.145 壳：设置窗打开期间环境微动作（张望/小开心/晃动）暂停，关闭后恢复；v3.5.146 壳：设置窗打开期间跳过启动 4 秒自动问好且不补发；v3.5.147 壳：设置窗打开期间打盹自动醒计时暂停，关闭后按剩余时间继续；v3.5.148 壳：设置窗打开期间鼠标注视/环境侧看暂停，关闭后恢复；v3.5.149 壳：设置窗打开期间保留已检测到的输入避让状态，关闭回到输入窗口不再漏出环境微动作；v3.5.150 壳：惊讶表情持续期间保持轻微绷直拉伸姿态（竖拉 5%/略收窄 2.4%），neutral 释放后回正；v3.5.151 壳：托盘隐藏桌宠期间暂停自动漫步、环境微动作/环境侧看/鼠标注视，跳过并消费启动问好，重新显示后恢复；v3.5.152 壳：隐藏期间跳过 GL 渲染/回读/交换并把主循环节流到约 10 Hz，显示后恢复 30 fps 渲染；v3.5.153 壳：窗口被最小化（IsIconic）时并入隐藏安静与渲染跳过，托盘一次点击恢复并取消最小化且不抢焦点；v3.5.154 壳：宠物日记跨天收口——日期变化前先快照前一天（保留当日互动计数）并在运行中立即落盘，写日记按日期排序、去重并保留最新 30 天；v3.5.155 壳：跨天日记写入失败时保留待写队列并以 60 秒退避重试，不再逐帧重试刷日志；v3.5.156 壳：任务栏/托盘短暂成为前台时保留输入避让状态，修复从设置窗切回文本编辑器时在 0.35 秒轮询空窗内漏出环境微动作；v3.5.157 壳：任务栏/托盘短暂成为前台且原全屏窗口仍存活时保持全屏自动隐藏，不再把桌宠弹到全屏应用上方；v3.5.158 壳：日记与照顾状态改为临时文件写完再原子替换，写入中途不再出现空/半截文件；v3.5.159 壳：照顾状态读取时清理非有限数与越界整数，异常等级/经验不会再让喂食溢出或写出负等级；v3.5.160 壳：免打扰开关状态改为临时文件写完原子替换，并严格只接受 dnd=0/1，异常/截断文件不会再误判或丢失旧状态；v3.5.161 壳：照顾状态里的 `day=` 只接受真实 YYYY-MM-DD 日期，损坏的日期字符串不会再向宠物日记写入假日期行；v3.5.162 壳：`lastPlay/lastWork/lastPat` 拒绝负数、非有限数或晚于当前时间的异常时间戳并清零，损坏/时钟回拨后的冷却不再永久锁死玩耍、打工与摸头；v3.5.163 壳：照顾状态里的 `day=` 拒绝晚于当天的未来日期，异常时钟或手改产生的未来日期不会再写出未来日记行、在 30 天上限挤掉真实历史；v3.5.164 壳：拖拽松手时把窗口夹回所在显示器工作区（每轴至少保留 40%、最低 96 px 可见），甩到屏幕外沿后不再只剩透明边、托盘也拉不回来；v3.5.165 壳：照顾升级时正确置位 `CareResult::leveled`，喂食/洗澡/玩球/打工/摸头触发升级后输出 `Care: level up -> Lv.N coins=N` 日志；v3.5.167 壳：`WHALE3D_WANDER_SPEED` 超过 2000 或非有限值、`WHALE3D_DROPIN_GRAVITY` 超过 100000 或非有限值时忽略并回退默认（88 px/s、2600），不再让漫步冻结或落地冲量溢出成天文数字；v3.5.168 壳：退出时把窗口位置保存到 `%APPDATA%\WhaleGirlQBan\window_pos.txt`，下次启动恢复并夹回最近显示器工作区，不再每次启动都回到屏幕右下角） |
| 壳 SHA256 | `D9317FD52FCF7CEE532D4666CD95647E40DB5528B5B29372B45CFEC1F547B2A2`（`4,038,716 B`，v3.5.168） |
| 引擎 DLL | `3d/wg3d.dll` 4,072,644 B / SHA-256 `EF7102CF074D07801939D9172E2F4B4A18BAA9F5E217952B3362507B35D54692`（0.168.0，selfSkel 关节旋转 override + v3.5.15 `surprised` 权重 + v3.5.16 尾巴分链惯性增益 `motionGain` + v3.5.80 情绪切换释放 smile + v3.5.81 B 键 blink 清除情绪） |
| 默认窗口 | 150×220（`WHALE3D_WIN_W/H` 可调，96–1200 / 96–1600） |
| 默认动画 | 引擎内置 idle / walk，默认 `WHALE3D_IDLE_POSE=0`（手臂自然下垂） |
| 渲染 | 默认 Toon + 1px 描边（`WHALE3D_TOON=0` 切 Standard；`WHALE3D_TOON_OUTLINE_PX=0` 关描边，1–4 选宽度） |

## 外观要点（对照参考图）

- 蓝发渐变：`HAIR #3f78e6 → HAIR_LIGHT #74bdf8 → HAIR_TIP #7ed6f5`，刘海 3 道浅青高光，深蓝呆毛带浅色钩尖
- 白色荷叶边女仆头饰 + 双侧浅青蝴蝶结；双侧深蓝鲸鳍耳带蓝色描边与白色鳍腹
- 深蓝女仆裙 + 白色围裙（侧边/下摆花边珠、海军蓝腰带 + 4 颗金扣、围裙上的小鲸鱼刺绣）
- 肩部白色荷叶边、领结金扣青宝石、下摆左右金色蝴蝶结 + 金星饰钉、裙摆一圈外露金色滚边
- 4 段渐变鲸鱼尾 + 带浅蓝内纹的双叶尾鳍；深蓝圆头鞋配金扣

## 交互与动作

- 待机呼吸/微摆/周期眨眼；拖拽、空投落地、随机漫步（walk）
- 启动问好：真实启动约 4 秒后自动挥手一次并冒爱心，约 1.8 秒后收势（自动化启动 `WHALE3D_MULTI_INSTANCE=1` 或 `WHALE3D_GREET=0` 不触发）；若前 4 秒内已手动打盹/躺睡，则取消本次自动问好（日志 `Wave: greeting skipped (sleeping)`），不在睡眠中冒爱心或强行唤醒（v3.5.22）；若 4 秒时正处免打扰/输入/全屏低打扰，则取消本次自动问好并记 `Wave: greeting skipped (low-disturb dnd=… typing=… fullscreen=…)`，解除低打扰后也不会补发（v3.5.25）
- 托盘菜单新增「打个招呼」：右键桌宠或托盘图标 → 打个招呼，可随时重播一次挥手 + 爱心（日志 `Greet: requested from the tray` / `Wave: triggered by tray greet`）；睡眠中点它会先醒来、等 0.28 秒坐姿缓出结束再挥手冒爱心（日志 `Greet: deferred (waking)` / `Wave: triggered by tray greet (deferred)`，v3.5.48）；睡眠中或唤醒缓出内点击非头部身体部位，身体点击的 5 颗 Circle 粒子也等到 0.28 秒坐姿缓出结束再冒（日志 `Tap: deferred (waking)` / `Tap: visuals resumed`，v3.5.51）；睡眠中喂食/清洁/玩耍/工作成功后同样先醒来，数值、金币、存档与面板即时结算，粒子/冲量/表情/玩耍挥手等到 0.28 秒坐姿缓出结束再播放（日志 `Care: deferred (waking)` / `Care: visuals resumed`，v3.5.50）；转圈或跳跃进行中点喂食/清洁/玩耍/工作统一忽略（日志 `Care: ignored (busy)`），不扣金币/冷却、不写照顾存档、不冒粒子不改表情，动作结束后再点正常执行（v3.5.52）；启动约 4 秒自动问好若撞上已进行中的照顾临时表情或挥手包络，取消本次问好并分别记 `Wave: greeting skipped (care)` / `Wave: greeting skipped (waving)`，不重置挥手计时、不重复冒爱心（v3.5.53）；转圈或跳跃进行中点非头部身体不再即时冒 5 颗 Circle 粒子，只记 `Tap: ignored (busy)`，动作结束后再点正常（v3.5.54）；托盘双击改回打开设置而非切换显示状态：首次单击造成的可见性翻转会在 `WM_LBUTTONDBLCLK` 时恢复，并吞掉双击尾随的抬起事件（v3.5.55）；打盹中从托盘「表情」子菜单选 Auto/Open/Blink/Smile 不再把睡脸顶开，所选表情会暂存并在醒来后恢复（日志 `Face: deferred while sleeping face=...`，v3.5.56）；清醒时在照顾（喂食/洗澡/陪玩/打工）或环境小开心临时表情生效的 1.6–2.4 秒内改选「表情」，临时表情结束不会再按旧基础表情覆盖掉刚选的 Blink/Open/Smile（v3.5.57）；全屏自动隐藏期间右键托盘（打开菜单再关闭）不再因 `showTrayMenu()` 的 `forceForeground(hwnd_)` 把桌宠自身进程顶成前台而清掉 `fullscreen` 状态、把窗口从自动隐藏里放出来，菜单关闭后前台还给原窗口，退出全屏后仍能恢复显示（v3.5.58）；设置 `WHALE3D_CARE=0` 时照顾功能整体关闭：托盘不再显示「照顾她」子菜单和照顾状态，喂食/洗澡/陪玩/打工/换性格命令被忽略，不加载也不写出 `WHALE3D_CARE_FILE` 存档、不扣数值/不切表情（v3.5.59）；托盘「表情」子菜单与设置窗表情下拉改按用户所选基础表情显示，不再在打盹闭眼或照顾/环境临时表情期间把临时 `blink`/`smile` 当成当前选择；打盹时打开设置直接点「应用」也不会再把基础表情静默改成 Blink，醒来仍恢复原选择（v3.5.60）；`WHALE3D_MULTI_INSTANCE=0` 与其它自动化开关一致按“非 1 即关闭”处理，不再绕过单实例互斥锁，第二次启动会静默退出（v3.5.61）；窗口被拖到工作区顶部以上时点「空投下来」不再先向下闪一帧再弹回，落点已高于常规起落点时原地落地（v3.5.62）；窗口被拖出屏幕左/右边缘后点「让她走走」，不再一帧瞬移到工作区边缘，而是以当前速度走回屏内（v3.5.63）；睡眠中点击头部同样先醒来、等 0.28 秒坐姿缓出结束后再冒爱心并挥手（日志 `Pat: deferred (waking)` / `Wave: triggered by head pat (deferred)`，v3.5.49），摸头数值仍在点击当下结算；设置 `WHALE3D_WAVE=0` 时，睡眠中被点醒/叫醒后的待播放视觉（摸头爱心、照顾粒子与临时表情、身体点击 5 颗 Circle）不再因挥手包络关闭而永久挂起，仍在 0.28 秒坐姿缓出结束后恢复（日志 `Pat: visuals resumed (wave=off)` / `Care: visuals resumed` / `Tap: visuals resumed`，v3.5.64）；空投坠落途中点击头部或身体在落地前不再触发摸头爱心/数值、挥手 IK、身体 5 颗 Circle 或 `pick`（日志 `Pat: ignored (busy)` / `Tap: ignored (busy)`），左键按下仍按原有“接在手里”逻辑取消空投并跟随鼠标，落地后再点恢复正常（v3.5.65）；打盹/躺睡中收到 UDP 情绪包（happy/neutral/surprised 等）不再顶开睡眼或触发惊讶冲量，整包忽略并记 `Emotion ignored (sleeping): ... face=blink`，醒来后新包恢复生效（v3.5.66）；收到 UDP 情绪后再进入打盹/躺睡（或触发喂食/环境小开心临时表情）时，醒来/临时表情到期会回到用户实际选择的基础表情（`Smile`/`Blink`/`Open`），不再被情绪的 `forcedFace=-1` 快照成 `auto` 而丢失（v3.5.67）；清醒时 UDP 情绪回到 0（`neutral` intensity 0.0 经 420ms release 结束）后，壳检测 `emotionIntensity` 从 >0.001 回到 <=0.001，重新套用用户基础表情（若照顾临时表情仍在窗口内则保持 `careFace`），不再停在 Auto 的睁眼/眨眼（日志 `Face: restored ... after emotion release (pref=...)`，v3.5.68）
- 托盘菜单新增「转个圈」：右键桌宠或托盘图标 → 转个圈，约 1.25 秒原地平滑 360° 旋转，带起跳前下蹲、腾空小跳与落地挤压缓冲（`Spin: requested from the tray` / `Spin: start ...` / `Spin: done ...`）；显式托盘触发，免打扰下也可用；旋转、缩放与抬升在渲染世界矩阵上生效，命中掩码同步；旋转中与旋转后均可正常点击/摸头
- 托盘菜单新增「照顾她」子菜单：喂小鱼干 / 洗澡梳毛 / 陪她玩球 / 送贝壳快递·打工，首行实时显示 `Lv.1 饱食80 清洁85 心情80 金币30`（详见下一节）
- 点击头部触发摸头爱心与右手挥手 IK
- UDP 情绪端口 `47832`：`happy / surprised / neutral` 等表情切换（24 项 ARKit morph）；打盹/躺睡中收到 UDP 情绪包时忽略并记 `Emotion ignored (sleeping)`，不改变闭眼睡脸、不触发惊讶冲量，醒来后新包恢复生效（v3.5.66）；UDP 情绪后打盹/照顾临时表情到期恢复的是 `ShellUi::facePref()` 保存的用户基础表情，而非被情绪清成 `auto` 的 `Model::faceMode()`（v3.5.67）；清醒时情绪包以 `neutral` + `intensity: 0.0` 收束后，壳在 `emotionIntensity` 归零时恢复 `ShellUi::facePref()`（照顾临时表情窗口内优先恢复 `careFace`），不再永久退回 Auto（v3.5.68）；照顾/环境临时表情 1.6–2.4 s 窗口到期时，若 UDP 情绪仍生效（`emotionIntensity > 0.001`），不再调用 `applyFaceModeWithBlinkHold` 把情绪清零，而是保留情绪并记 `Face: care expiry kept active emotion`，待情绪收束后再恢复基础表情（v3.5.69）；UDP 情绪已生效时再开始喂食/玩耍等临时表情（或环境 perk），不再立即调用 `applyFaceModeWithBlinkHold` 清掉情绪，而是保留情绪并记 `Face: care entry kept active emotion`，待情绪收束后再恢复基础表情（v3.5.70）；负向 `sad`/`angry` 由 `negativeFaceCurrent` 驱动、不进入 `emotionIntensity`，v3.5.71 起壳用 `emotionFaceActive()`（正向 `emotionIntensity > 0.001` 或 `faceName()` 为 `sad`/`angry`）统一判断情绪活跃，负向情绪释放回 `neutral` 后同样恢复 `ShellUi::facePref()`；`surprised` 只驱动 `morphSurpriseCurrent`、`faceName()` 保持 `open`，v3.5.72 起 `emotionFaceActive()` 同时检查 `Model::emotionName()` 为 `surprised`/`surprise`/`shock`/`shocked`，`neutral` 到达后同样恢复 `ShellUi::facePref()`；`surprised@0` 释放或没有先发情绪时的 `neutral@0` 空包也会经 `Model::applyEmotion()` 清掉 `forcedFace`，v3.5.73 起壳记录最后一个已应用情绪包强度（`surprised` 活跃还要求强度 > 0.001）并在零强度包把 `faceMode()` 清成 `auto` 时同帧重套 `facePref()`/`careFace`
- 默认待机嘴型已烘焙轻微上扬，呈现开口微笑

## 轻养成·照顾她（借鉴经典桌面宠物，全年龄温和版）

参考 2005 年版 QQ 宠物的核心循环（喂食、清洁、心情、成长、打工），但不照搬腾讯的美术、名称与文案，并刻意避开原版“生病/死亡/弹窗提醒”的高压设计：不死亡、不生病、不弹窗、不打扰，状态只静默写入托盘菜单首行、托盘提示文字与日志；每次照顾只给一个轻量反馈（表情 + 粒子 + 小动作）。

| 动作 | 消耗/冷却/门槛 | 效果 | 反馈 |
| --- | --- | --- | --- |
| 喂小鱼干 | 6 金币 | 饱食 +28（上限 100），心情 +6，精力 +2，亲密度 +1，经验 +6 | `smile` 2.4 秒 + 6 颗爱心 |
| 洗澡梳毛 | 3 金币 | 清洁 +35（上限 100），心情 +4，精力 +4，亲密度 +1，经验 +4 | `smile` 2.4 秒 + 9 颗气泡圆粒 |
| 陪她玩球 | 20 秒冷却，精力 ≥ 8 | 心情 +15，饱食 -4，清洁 -2，精力 -10，亲密度 +2，经验 +8 | 挥手 1.4 秒 + 9 颗爱心 |
| 送贝壳快递·打工 | 60 秒冷却，饱食 ≥ 15 且精力 ≥ 15 | 金币 +10，饱食 -8，清洁 -4，心情 -2，精力 -12，经验 +10（不加亲密度） | `open` 2.4 秒 + 5 个圆环 |

- 数值（`F:\whale3d\WhaleGirl3DEngine-0156-build\hosts\win-shell\pet_care.h`，header-only）：初始饱食 80 / 清洁 85 / 心情 80 / 精力 85 / Lv.1 / 金币 30 / 亲密度 10；在线每分钟饱食 -0.25、清洁 -0.12、心情 -0.10、精力 -0.18（比原版 QQ 宠物饥饿/清洁每分钟约 -2 慢约 8 倍，适合忙碌时挂着）；离线最多补 2 小时×20% 衰减；经验满 `等级×50` 升级并奖 15 金币；币不足/冷却中/精力或饱食不足会拒绝并写入日志（不弹窗）；饱食/清洁已满时仍可喂食/洗澡并按需扣币，主属性不再增加，但心情/精力/亲密度/经验照常结算（v3.5.23 实测 `_probe_care_full.py` 后按实现修正文案：旧文案“属性已满会给出明确提示”与实现不符，实际没有满值拒绝）。打盹/躺睡中点照顾动作时，只有成功执行的喂食/洗澡/玩球/打工才会 0.28 秒缓出唤醒（`Nap: off reason=care ... poseOut=blend`）；因冷却/精力/饱食/币不足被拒绝的动作、以及「换个性格」不会唤醒，睡眠姿态保持不变（v3.5.24）。以上表格数值已于 v3.5.22 按 `pet_care.h` 实际实现逐项核对修正（旧表为早期草稿值）。
- 入口：右键桌宠或托盘图标 → 「照顾她」→ 四个动作；子菜单首行就是当前状态；托盘 tooltip 也会追加同一行。
- 存档：真实启动保存到 `%APPDATA%\WhaleGirlQBan\care_state.txt`（60 秒周期保存 + 每次动作后保存 + 退出保存）；下次启动自动读取并按离线衰减折算。`WHALE3D_CARE=0` 可整体关闭（不读写照顾存档、不衰减、摸头不结算；v3.5.59 起托盘隐藏「照顾她」子菜单与照顾状态、忽略所有照顾命令、不冒粒子/不改表情，日志 `Care: ephemeral session state`、`Tray care: disabled`、`Care: disabled (command ignored)`）；`WHALE3D_CARE_FILE=<路径>` 可改存档位置；`WHALE3D_MULTI_INSTANCE=1`（自动化测试用）默认使用临时内存状态，不污染真实存档。日志关键字：`Care: state ... (loaded|new)`、`Care: requested from the tray: feed|clean|play|work`、`Care: feed ok: ...`、`Care: play rejected: cooldown=19.0s`、`Care: level up -> Lv.N`。
- 验证证据：
  - `build/qban_v1/actions/care_behavior.log`：投递菜单命令 1017→1018→1019→1019→1020→1020，记录喂食 `hunger=100 mood=86 coins=24`、清洁 `clean=100 coins=21`、陪玩 `mood=100 exp=18/50`、冷却拒绝 `cooldown=19.0s`、打工 `coins=31 exp=28/50`、冷却拒绝 `cooldown=58.0s`；存档 `care_test_state.txt` 字段完整；抓帧 `hi_care_feed.png` / `hi_care_clean.png` / `hi_care_play.png`（挥手 + 爱心 + 微笑）。
  - `build/qban_v1/_test_care_realmouse.py` / `actions/care_realmouse.log`：真实鼠标右键弹出菜单，枚举到 11 个顶层项与「照顾她」子菜单 6 项（含状态行），键盘右键展开子菜单后真实左键点中「喂小鱼干（6 金币）」，日志 `Care: requested from the tray: feed` → `Care: feed ok: hunger=100 mood=86 coins=24 exp=6/50 intimacy=11`，并写出 `care_realmouse_state.txt`。
  - `build/qban_v1/_test_care_real_launch.py` / `actions/care_real_launch.log`：不带测试环境变量正式启动（150×220），日志 `Care: state C:\Users\yangmengke\AppData\Roaming\WhaleGirlQBan\care_state.txt (new)`，正常关窗后存档存在且数值完整（`hunger=79.991 clean=84.996 mood=79.997 coins=30`）。
  - `action_e2e.py` 8 场景回归仍为 `exit=0`（`build/qban_v1/run_actions_e2e_v38.txt`），轻养成不影响既有动作与表情链路。
  - 满值行为实测（v3.5.23）：`build/qban_v1/_probe_care_full.py` 预置五维全 100、金币 100、亲密度 50，投递 1017→1017→1018，日志 `feed ok` 两次 + `clean ok` 一次，金币 100→94→88→85，经验 6→12→16，亲密度 50→51→52；确认实现没有“属性已满拒绝”，已在 v3.5.23 修正本说明文案（不改 `pet_care.h` 玩法）。

## 轻养成第二阶段（数值驱动情绪 + 低打扰桌面状态机 + 宠物日记）

这轮按“数值状态机让宠物有独立生命感、概率行为让桌面不冷清、AI 只做包装而不破坏养成闭环”的思路，给 Q版壳补了四件事：

- **精力与摸头奖励**：精力初始 85，在线每分钟 -0.18；喂食 +2、洗澡 +4、玩球 -10、打工 -12；精力低于 8 不能玩球、低于 15 不能打工（日志会写明 `too tired`）。真实左键点头部时，除原有挥手 + 9 颗爱心外还会按当前心情给摸头收益：心情 <40 时 +8，40–69 时 +4，≥70 时只 +2；亲密度 +1、经验 +2、冷却 15 秒，重复点会日志提示 `pat rejected: cooldown=...`，不弹窗。
- **四种轻性格**：照顾她 → 换个性格，按「小太阳 → 黏人精 → 淘气包 → 小戏精」循环；子菜单头部第二行实时显示 `小太阳 · 精力85`。性格会改变环境微动作的权重（例如淘气包更多重心晃动、小戏精更多表情、黏人精更爱张望），并写进日记。
- **静默环境状态机**：真实启动时默认开启，每 8–16 秒掷一次骰子，在「张望 glance（鼠标不在窗内也会朝一侧看 2.3 秒）」「小开心 perk（smile 1.6 秒）」「晃一下 sway（很小的 DynamicsBody 冲量）」中选一个；拖拽中、问好/摸头/照顾反馈进行中、落地过程中自动跳过。没有气泡、没有新窗口、没有声音，保持低打扰。`WHALE3D_AMBIENT=0` 关闭，`WHALE3D_AMBIENT=1` 可强制开启；`WHALE3D_AMBIENT_FIRST` / `WHALE3D_AMBIENT_GAP` 可调首触发与间隔（测试用）。自动化默认（`WHALE3D_MULTI_INSTANCE=1` 且未显式设置 `WHALE3D_AMBIENT`）不启用，保证回归帧稳定。日志：`Ambient: glance x=... personality=...` / `Ambient: perk personality=...` / `Ambient: sway dir=... personality=...`。
- **本地宠物日记**：退出时在存档同目录写 `diary.txt`（真实启动为 `%APPDATA%\WhaleGirlQBan\diary.txt`；测试存档 `care_round2_state.txt` 对应 `care_round2_state.txt.diary.txt`；`WHALE3D_DIARY_FILE` 可覆盖）。每天一行，覆盖当天旧行、最多保留 30 天，记录喂食/洗澡/玩球/打工/摸头次数、当天性格与结束时五维数值；未做任何互动的安静日也会留一句“今天安静地陪着主人，没有打扰”。这是确定性本地摘要，不依赖 LLM，后续可直接喂给 Python 侧 LLM 做性格化改写。日志：`Care: diary -> <路径>`。
- **存档升级**：状态文件 `version=2`，新增 `energy / personality / lastPat / day / dayFeed / dayClean / dayPlay / dayWork / dayPat`；旧版 `version=1` 存档可直接读取，缺失字段用新默认值补齐。

验证证据：
- `build/qban_v1/_test_care_round2.py` → `actions/care_round2.log`：预置心情 30、精力 40 的存档后真实左键摸头，日志 `Care: pat ok: mood=38 (+8) exp=2/50 intimacy=11`；立刻再点 → `Care: pat rejected: cooldown=14.0s`；投递菜单命令 1021 两次 → `personality ok: 黏人精 (id=1)`、`personality ok: 淘气包 (id=2)`；随后触发 `Ambient: sway ... personality=淘气包`；退出写出 `care_round2_state.txt.diary.txt`，内容 `2026-12-22 Q版陪伴小结：……摸头1次。性格：淘气包；结束时 Lv.1，饱食80 清洁85 心情38 精力40，亲密度11。`。
- `build/qban_v1/_test_ambient_cover.py` → `actions/ambient_coverage.log`：在默认小太阳性格下覆盖到三类微动作：`Ambient: glance x=-0.69 y=-0.07 personality=小太阳`、`Ambient: perk personality=小太阳`、`Ambient: sway dir=-0.14 personality=小太阳`。
- 真实鼠标右键菜单：`_test_care_realmouse.py` 枚举到「照顾她」子菜单 9 项（状态行、`小太阳 · 精力85`、四动作、分隔线、换个性格），并成功用真实左键点中喂小鱼干，日志 `Care: feed ok: hunger=100 mood=86 energy=87 coins=24 exp=6/50 intimacy=11`。
- 回归：`_test_care_behavior.py` 四动作与冷却拒绝仍通过；`_test_care_real_launch.py` 正式启动写出 `version=2` 状态与 `%APPDATA%\WhaleGirlQBan\diary.txt`；`action_e2e.py` 8 场景 `exit=0`（`build/qban_v1/run_actions_e2e_round2.txt`）。

## 首战核实：surprised 情绪链路审计（实事求是，按实测收口）

针对“认知链发 surprised 被白名单吞掉”的待办，在当前工作区按“先调查再动手”核实，结论是：**本工作区不存在这个白名单缺口，无需改代码；该项已从“待修”改为“已实证通过”**。证据如下：

- 版本核实：当前 Q版外层壳源码与文档中检索 `v66` / `0.97` 无命中（`hosts\win-shell` 检索 0 行）；实际在用的是 `WhaleGirl3DEngine-0156-build` 引擎源码 + Q版壳 + `pet_care.h`。用户提到的 v66 / 0.97 DLL 工程不在本工作区，不能用它的结论替代本地实测。
- 代码核实：`F:\whale3d\WhaleGirl3DEngine-0156-build\src\model.cpp` 第 528–529 行将 `surprised / surprise` 归一为 canonical `surprised`；第 597–604 行写入 `BrowOuterUpLeft/Right`、`BrowInnerUp`、`EyeWideLeft/Right`、`JawOpen`、`MouthFunnel` 等 ARKit 权重；第 2556–2588 行 `Model::applyEmotion` 白名单包含 `surprised` 并设置 `morphSurpriseTarget`。壳侧 `hosts\win-shell\emotion_bus.cpp` 只做 JSON 解析，无情绪白名单过滤；`main.cpp:2120` 直接调用 `target.applyEmotion(emotion.emotion, ...)`。
- 真实 UDP 收包实测：`build/qban_v1/_test_emotion_four_udp.py` 对 450×660 窗口（`WHALE3D_EMOTION_PORT=47933`，`WHALE3D_MULTI_INSTANCE=1`，`WHALE3D_GREET=0`）依次发送 `neutral / happy / sad / surprised` 四包（intensity 0.90, attack 160ms, release 420ms），日志 `build/qban_v1/actions/emotion_four_udp.log` 四包全部出现 `Emotion: <name> ...`，`Emotion ignored` 计数为 0。
- 画面证据：四帧 `actions/emo_udp_{neutral,happy,sad,surprised}.png` 与拼图 `actions/emotion_four_up.png`；相对 neutral 帧的平均像素差（RGB 三通道）为：happy `[3.79, 3.99, 3.59]`、sad `[4.89, 5.25, 4.74]`、surprised `[1.46, 1.74, 2.02]`，四帧画面可区分，surprised 可见张嘴/抬眉变化。（该组数值是打磨前基线；2026-12-22 的 Q版 `surprised` 打磨见下节。）
- 本次实测壳哈希：`3d\whale3d.exe` SHA256 = `DB2EA96BDE650C86E6B26BC47F2CF7DB813C14EE5B30424CAC82DC6DF57FC674`。

按“集中兵力打歼灭战”的要求，这一仗以“实测确认无需改代码”收口，不制造假补丁。下一场主攻建议只选一个：`Q版壳的低打扰规则（前台输入区/全屏应用自动让位 + 免打扰开关）`；Toon 上壳与造型细节排在它之后再逐个攻坚。

## 轻养成第三阶段 · 低打扰规则（正反证据收口）

本阶段只打一个主矛盾：日常桌面下“主动行为不打扰用户，但用户主动交互仍可用”。实现分为三条，全部有正反实测：

- **免打扰开关（托盘，手动优先级最高）**：托盘菜单可勾选「免打扰（静默主动行为）」（命令 ID `1022`，实际语义为静默主动行为而不隐藏窗口）。开启后：环境微动作、自动漫步、光标注视全部暂停，启动问好在 4 秒触发点若处于免打扰则取消本次且不补发（v3.5.25）；**桌宠窗口保持可见、可点击**，用户主动摸头、托盘「打个招呼 / 照顾她」、UDP 显式情绪仍生效。托盘提示追加 `· 免打扰`。状态持久化到 `%APPDATA%\WhaleGirlQBan\dnd_state.txt`（自动化 `WHALE3D_MULTI_INSTANCE=1` 默认不读写，可用 `WHALE3D_DND_FILE` 指向临时文件测试），重启后自动恢复。日志：`LowDisturb: dnd on/off`、`LowDisturb: dnd saved=0/1 path=...`、`LowDisturb: dnd restored=1 path=...`。
- **全屏应用自动让位**：壳每 0.35 秒检测前台窗口（排除自身进程与 `Progman` / `WorkerW` / 任务栏等桌面壳类）；窗口矩形覆盖所属显示器全屏时 `ShellUi::setAutoHidden(true)` 隐藏桌宠，离开全屏后自动恢复，不抢焦点、不重载模型。日志：`LowDisturb: fullscreen=1 class=<类名> pid=<pid>` / `fullscreen=0`。
- **输入状态避让**：对前台线程调用 `GetGUIThreadInfo`，检测到文本光标（caret 矩形非空）时进入 `typing`：暂停环境微动作、自动漫步与光标注视，启动问好若在 4 秒触发点遇到输入状态则取消本次、不延后补发（v3.5.25 前为挂起顺延，会在输入结束/解除免打扰/退出全屏后突然补发问好）；输入结束后下一次环境动作顺延 6 秒。用户显式托盘命令与点击不受影响。日志：`LowDisturb: typing=1 class=... pid=...` / `typing=0`。
- **自动化兼容**：`WHALE3D_MULTI_INSTANCE=1` 默认关闭自动检测，保证回归帧稳定；`WHALE3D_LOWDISTURB=1` 可强制开启（托盘免打扰开关不受此限制）。

**正反实测证据**（`build/qban_v1/_test_low_disturb_v2.py` → `actions/low_disturb_v2_run.txt`、`actions/low_disturb_v2_phase1.log`、`actions/low_disturb_v2_phase2.log`）：

| 场景 | 主动行为计数 | 被动/显式交互 | 结果 |
|---|---|---|---|
| 普通桌面（宠物前台） | `ordinary_ambient=True count=2` | — | 正常触发 |
| 输入窗口前台（typing=1） | `ambient_while_typing=0`（4.2s 观察） | `explicit_tray_greet_during_typing=True`；`typing_keeps_focus=True` | 静默且不抢焦点 |
| 免打扰开启 | `ambient_while_dnd=0`（3.2s 观察） | `passive_click_during_dnd=True`；`explicit_tray_greet_during_dnd=True`；`dnd_keeps_visible=True` | 主动静音，被动可用 |
| 全屏应用前台 | `fs_hidden=True`、`fs_pet_visible=False` | `fs_keeps_focus=True`；`proc_alive=True`；`mem_mb_fs=86.9`；`model_load_count=1`；`fps_lines_delta=3` | 自动隐藏，退出后 `fs_restored=True` |
| 免打扰持久化 | 重启后 `ambient_after_restart_dnd=0`（3.3s） | `restart_visible=True`、`restored_log=True`；关闭后 `restart_ambient_resumed=True` | 重启保留，文件 `dnd=0` 收口 |

- 真实托盘鼠标路径（`build/qban_v1/_test_tray_dnd_realmouse.py` → `actions/tray_dnd_realmouse.log`）：以下为 v3.5.25 历史实测（当时菜单文案为旧名「免打扰（隐藏桌宠）」，现菜单文案已改为「免打扰（静默主动行为）」）：真实右键菜单第 2 项（当时文案「免打扰（隐藏桌宠）」）初始未勾选（截图 `actions/tray_menu_dnd.png`），真实左键点击后 `keeps_visible=True`、`file=dnd=1`、`dnd_on_log=True`；再次右键菜单显示 `checked_after=True`（截图 `actions/tray_menu_dnd_checked.png`），再次点击后 `dnd_off_log=True`、`file_after_off=dnd=0`。
- 回归：`action_e2e.py` 8 场景 `exit=0`（`run_actions_e2e_lowdisturb_v2.txt`）；`_test_care_realmouse.py` 照顾子菜单 9 项与真实喂食 `exit=0`（`actions/care_realmouse_after_lowdisturb_v2.txt`）。
- 本次实测壳哈希：`3d\whale3d.exe` SHA256 = `155026FF790F24E27A0D06D013CCE16D3BA839640897A9694DC7C85F4B1F1CA2`。

## Toon 上壳真实帧对照与发布风格锁定（2026-12-22）

先核实事实：当前壳已在模型加载后调用 `applyReleaseToon()`（`main.cpp` 483–502 行），默认就是 Toon，`WHALE3D_TOON=0` 切 Standard；并不是“Toon 未上壳”。这一仗只做真实桌宠抓帧对照并锁定发布默认风格，不改引擎。

**真实壳对照**（`build/qban_v1/_test_toon_shell_compare.py` → `actions/toon_shell_compare.txt`、`actions/toon_shell_compare.png`；`_test_toon_bg_compare.py` → `actions/toon_shell_bg_compare.png`）：
- 4 组壳实拍：Toon 默认（`outlinePx=0.00`）、Toon + 1px 描边、Standard 对照，间距均为 450×660 与 150×220；日志确认默认带 `Release toon: bands=2 shadow=0.10 rim=0.20 ... faceLift=0.95`，Standard 无该行。
- 默认 Toon 相对 Standard 的像素差：450×660 `mean_abs_luma=5.54`、`changed_gt12_pct=13.31%`；150×220 `mean_abs_luma=5.59`、`changed_gt12_pct=14.06%`；非背景覆盖率 23.4–23.7%，说明 Toon 真实作用于壳画面，不是只写日志。
- 浅底/中蓝底实拍显示：无描边时白围裙、白帽在 `#e8e8e8` 浅底上边缘发虚；1px 描边在深浅底和 150×220 下轮廓更清楚，且 450×660 观感不脏。

**锁定发布默认**：`applyReleaseToon()` 默认 `outlinePixels = 1.0f`（屏幕空间 1px），`WHALE3D_TOON_OUTLINE_PX=0` 可关闭描边、1–4 选宽度；`WHALE3D_TOON=0` 仍切 Standard。只改宿主样式，不改引擎默认值。

**新壳复测**（`build/qban_v1/_test_toon_default_verify.py` → `actions/toon_default_verify.txt`、`actions/toon_default_verify_run.txt`、`actions/toon_default_final.png`）：
- 默认 150×220 与 450×660 日志均为 `outlinePx=1.00`；`WHALE3D_TOON_OUTLINE_PX=0` 日志为 `outlinePx=0.00`；Standard 无 `Release toon` 行；全部 `fps=` 正常。
- 新默认 vs 关闭描边：`mean_abs_luma=2.94`、`changed_gt12_pct=5.40%`；新默认 vs Standard：`mean_abs_luma=5.79`、`changed_gt12_pct=14.18%`，确认默认描边实际生效且与 Standard 区分明显。
- 回归：`action_e2e.py` 8 场景 `exit=0`（`run_actions_e2e_toon_default.txt`）。
- 本次实测壳哈希：`3d\whale3d.exe` SHA256 = `12B4A56FF10933DDBF33186287DD0A838502A60FA5A6012F8ACE50DA7716F55A`。

## 尾/裙逐三角碰撞定量门禁（2026-12-22）

把“关节有界 + 目视”升级为可复算的几何门禁：直接读取发布用 `build/qban_v1/whale_girl_qban.vrm`，按 `src/model.cpp` 的 `applySpringBonesSelf` 同一局部轴旋转数学做刚性蒙皮，再用 BVH 逐三角求交；脚本 `build/qban_v1/audit_tail_skirt.py` 退出码 0 才算通过。证据：`actions/tail_skirt_audit.txt`、`tail_skirt_audit.json`、`tail_skirt_audit_run.txt`、`tail_spring_model_check.txt`、`tail_fallback_colliders.txt`、`tail_spring_runtime_trace.txt`。

- **模型事实**：25,329 顶点 / 35,488 三角；全部顶点单骨权重（`nonzero_per_vert=1`、`sum=1.0`、混合组三角 `0`）。尾巴 `1,392` 三角（tail1 `180`、tail2 `180`、tail3 `1,032`）；裙体（hips 组）`6,992`、腿 `1,240`、躯干 `2,184`、手臂 `1,488`。
- **公式校验**：脚本按引擎 `local = restLocal × partRot`、`partRot = Rx(ax/3) · Rz(az/3)` 重建姿态；与真实壳 `WHALE3D_SPRING_TRACE=1` 日志的 tail3 关节位置逐位吻合：`ax=0.0000,az=0.0027 → (-0.2959,0.3586,-0.2617)`，`ax=0.1183,az=0.1117 → (-0.2975,0.3683,-0.2473)`（含 idle hips roll 0.025）。VRM 静态蒙皮相对原始顶点最大误差 `1e-7 m`。
- **静止基线**：尾-裙交叠 `394` 对三角（84 个尾三角：tail1 `74`、tail2 `10`、tail3 `0`；目标三角 `147`，最大穿入 `0.0641 m`）；这是尾巴根部从裙体内部穿出的固有结构重叠。尾-腿 / 尾-躯干 / 尾-手臂均为 `0` 对；tail3 到裙面最小间距 `0.0789 m`。
- **弹簧包络**：默认 idle 目标幅值 `0.14`，引擎硬钳位 `angleX ±0.3000 rad`、`angleZ ±0.3200 rad`（`model.cpp:3372–3373`）。扫 25 组轴向/对角极限姿态（`ax ∈ {0,±0.14,±0.30} × az ∈ {0,±0.112,±0.32}`）+ 2 组步行摆腿 `±0.45 rad`：
  - 尾-裙交叠 `337–459` 对（相对静止 `394` 最大 `+16.5%`，仍不超过 `1.20×` 门限）；涉及尾三角 `67–99` 个，**tail3 命中始终为 0**；
  - tail3 到裙面最小间距下限 `0.0369 m`（3.69 cm，≥ 3 cm 门限），最大穿入深度 `0.0582–0.0654 m`（相对静止最多 `+0.0013 m`，≤ +5 mm 门限）；
  - 尾-腿 / 尾-躯干 / 尾-手臂所有姿态均 `0` 对；tail3 最小间距分别 `0.1533 / 0.0942 / 0.0467 m`；步行摆腿姿态与静止基线一致。
- **碰撞球核实**：QBan 当前吃 `19 spheres (expanded humanoid fallback)`，但 19 个球全部落在头/颈/胸/脊柱/肩/上臂附近，逐个检查球内含尾顶点数均为 `0`，对尾/裙没有保护作用；真实运行 idle + 5.2 秒真实鼠标拖拽，`WHALE3D_SPRING_COLLIDE_TRACE=1` stderr 只有 `spring colliders: 19 spheres, 3 chains`、无 `pushes` 行（尾部推挤 0 次）。
- **真实壳弹簧轨迹**：多开隔离实例 + 真实鼠标连续拖拽 5.2 秒，`WHALE3D_SPRING_TRACE=1` 采到 9 个 1 Hz 样本：`angleX -0.1964..0.2215`、`angleZ -0.2462..0.2456`，均落在引擎钳位内，也落在上述审计包络内。
- **门禁结论**：`GATE: PASS`（`mixed=0`；腿/躯干/手臂全程 0 对；tail3-裙命中 0 且全类最小间距 ≥ 0.030 m；裙交叠 ≤ 473 对；最大穿入 ≤ 0.0691 m）；`audit_tail_skirt.py` 退出码 `0`。本轮**不改代码/不改模型**：裙体本身无独立弹簧骨，静止穿出属造型结构；若后续改尾几何、裙体、弹簧幅值、钳位或新增裙弹簧链，必须重跑该门禁。

## `surprised` 表情强度打磨（2026-12-22，发布前）

上一轮确认白名单链路已通，但 Q版 `surprised` 相对 neutral 观感偏弱。本轮只改 `build/build_qban.py` 中 Q版 ARKit 形状键并重新烘焙模型；**未改引擎、未重编壳、未动低打扰/Toon/尾裙逻辑**。

- 改动（`build/build_qban.py`，修改前备份 `build/qban_v1/_backup_build_qban_v_pre_surprise.py`）：
  - `EyeWide` 竖直因子 `1.14 → 1.30`、横向 `1.06 → 1.08`（引擎里仅 `surprised` 使用）；
  - `BrowOuterUp` 抬升 `0.032 → 0.055`（仅 `surprised` 使用）；
  - `BrowOuterUpLeft/Right` 新增对嘴部的惊讶专用形变：`Mouth` 顶点 `z*1.14-0.005 / x*0.92`、`MouthTongue` `z-0.005`，用于大 O 形张嘴/收窄，不依赖 `JawOpen`；
  - `JawOpen`、`MouthFunnel`、`BrowInnerUp` 均保持原值，所以 TTS 说话、happy、sad、neutral 路径不变。
- 几何实证（同脚本旧/新 GLB morph 最大位移）：`EyeWideLeft/Right` `0.01344 → 0.02880 m`（2.14×）；`BrowOuterUpLeft/Right` `0.032 → 0.055 m`（1.72×）；对照键 `BrowInnerUp` `0.02414 m`、`JawOpen` `0.03555 m`、`MouthFunnel` `0.01158 m`、`MouthSmileLeft` `0.02800 m`、`MouthFrownLeft` `0.02200 m`、`EyeSquintLeft` `0.04992 m` 均 1.00× 未变。旧版 GLB 由备份脚本以 `QBAN_OUT=build/qban_v1/_surprise_old_glb` 重建，没有覆盖成品。
- 真实壳抓帧（`build/qban_v1/_test_surprised_strength.py`，`WHALE3D_WANDER=0 / GREET=0 / FACE=open`，450×660 与 150×220，UDP 四包 `Emotion ignored=0`）：
  - 450×660：`surprised` 相对 neutral 面部 ROI 三通道均值差 旧 `31.67/29.93/27.28` → 新 `33.43/31.54/28.53`；全帧 旧 `4.51/4.79/4.98` → 新 `4.72/4.97/5.12`；
  - 150×220：面部 ROI 旧 `29.56/27.89/31.15` → 新 `30.94/28.83/32.42`；全帧 旧 `4.31/4.63/5.55` → 新 `4.44/4.73/5.68`；
  - 说明：像素差受 idle 摆动/头部姿态噪声影响，增幅约 4–6%，不能当作强效应量；强证据是只落 `EyeWide/BrowOuterUp` 的几何变化与新旧对照图（`actions/surprised_face_compare_450x660_{old,new}.png`、`actions/surprised_face_compare_150x220_{old,new}.png`）：450×660 下新 `surprised` 眼睛明显更大、眉毛抬高、O 形张嘴更明显；150×220 仍可区分但较细腻。
- 成品模型：`whale_girl_qban.wgm` SHA-256 `B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（35,488 tris / 28 joints / 408 morph targets，与旧版面数/关节/键数一致）。
- 回归：`_release_e2e.py` 用发布目录新模型跑 8 场景 `exit=0`（`actions_release/actions_sheet.png`、`summary.json`）；`audit_tail_skirt.py` 重跑 `GATE: PASS`（`actions/tail_skirt_audit.txt`，顶点 25,329 / 三角 35,488 未变）；壳未变，SHA-256 仍 `12B4A56...`。
- 发布演示素材已用新模型重拍：`_clean_hi.py` → `hi_clean_face_sheet.png`、`_make_poster.py` → `qban_final_poster.png`、`_make_showcase.py` → `qban_current_showcase.png`、`_make_action_gif.py` → `qban_actions.gif`（56 帧，末帧 `actions/qban_actions_lastframe_x2.png` 可见新 surprised 大眼/O 形嘴）；发布前旧演示素材仍是旧 `surprised`，已在 `v3.5.2-qban` 包中替换。

## 「转个圈」托盘主动作（2026-12-22，v3.5.3-qban）

上一轮已关闭低打扰/轻养成/尾裙门禁/`surprised` 强度等主项，当前主矛盾为已知限制“待机仅呼吸/微摆/眨眼，尚无新增主动作”。本轮只给 Q版壳增加一个可测的原地旋转主动作，**未改模型、未改引擎 DLL、未动低打扰/轻养成/Toon/尾裙逻辑**。

- 源码改动（`F:\whale3d\WhaleGirl3DEngine-0156-build\hosts\win-shell\`，修改前备份 `build/qban_v1/_backup_shell_pre_spin/`）：
  - `shell_ui.h` / `shell_ui.cpp`：新增托盘命令 `ID_TRAY_SPIN=1023`，菜单「打个招呼」后新增「转个圈」；`handleCommand` 置位请求并写 `Spin: requested from the tray`，`WM_COMMAND` 分发范围放宽到 `ID_TRAY_SHOW..ID_TRAY_SPIN`。
  - `main.cpp`：`traySpin` 原子标志 + `Spin` 状态机；时长 `1.15 s`，`smoothstep u→s` 映射 `0→2π`；`busy` 条件纳入 `spinStart >= 0`，避免其它主动作叠加；显式托盘动作，免打扰下允许。
- 关键工程事实（避免假补丁）：QBan 日志为 `animator=self clip=idle`，引擎 `model.cpp:4705` 在 self 路径命中 `updateSelf()` 后直接 `return true`，因此 `Model::setNodeRotation("hips" / "ChibiRig")` 虽返回 `ok=1`，但落在 `applyNodeRotationOverrides()` 之前就被绕过；实测节点旋转日志角度走完 `0→346.6°`，抓帧仍是正面（`actions/spin_test_sheet.png`、`actions/spin_hips_sheet.png`）。最终改为在壳的绘制循环中对节点世界矩阵左乘绕 Y 轴四元数 `matFromQuat(0, sin(half), 0, cos(half))`，命中掩码由同一 GL 渲染回读，因此自动跟随；旋转结束归零，无残留。
- 真实壳抓帧（`build/qban_v1/_test_spin.py`，新壳 `936DC997...`，`WHALE3D_MULTI_INSTANCE=1 / GREET=0 / WANDER=0 / AMBIENT=0 / FACE=open / SPIN_TRACE=1`，`PostMessageW(hwnd, WM_COMMAND, 1023, 0)`）：日志 `Spin: requested from the tray`、`Spin: start duration=1.15s nodes=30 self_path=1`、trace `angle=0.0 → 33.5 → 107.5 → 199.5 → 286.8 → 346.6`、`Spin: done elapsed=1.15s`；fps 25.3–30.0，无报错；联系表 `actions/spin_yaw_sheet.png` 可见正面→侧面→背面→正面完整旋转。
- 真实托盘鼠标路径（`build/qban_v1/_test_tray_spin_realmouse.py`）：真实右键桌宠弹出 `#32768` 菜单，读取 13 个条目矩形，第 6 项为「转个圈」（截图 `actions/tray_menu_spin.png`）；真实左键点击后日志 `Spin: requested from the tray` → `Spin: start ... self_path=1` → `Spin: done elapsed=1.15s`；抓帧 `actions/tray_spin_realmouse_sheet.png`（19 帧）清晰展示正面→侧面→背面→侧面→正面，落地后回到待机姿态。
- 发布演示素材：`_make_action_gif.py` 在末尾追加一次 `WM_COMMAND 1023` 旋转实拍，重新录制 `qban_actions.gif`（76 帧 / 330×480 / 1,552,227 B，SHA-256 `CD72C047CF198005330B87681F48C373B11804C02743603F0558126AB2A72593`），关键帧拼图 `actions/qban_spin_contact.png`；发布目录 `演示/动作演示.gif` 已同步。
- 回归：`_release_e2e.py` 用发布目录新壳跑到 `exit=0`，8 场景日志正常（`actions_release/`）；模型未变，仍为 `B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（35,488 tris / 28 joints / 408 morph targets / 0 animations）。
- 新壳二进制：`build/win-shell-0165/whale3d.exe` = 3,744,672 B，SHA-256 `936DC997117801B295DEA8C76B10ECD5AFA4FEFCF214B3F5EE34551559960ABA`，链接 `stage-0.165.0`（`wg3d.dll` 未变，`60162C51...`）；已同步到 `release/WhaleGirlQBan/3d/whale3d.exe` 与 `3d/whale3d.exe`。常驻旧进程未结束，仍持有重命名后的 `3d/whale3d.exe.pre-spin-old` 句柄，重启后即使用新壳；启动前如看到该旧文件可直接删除。
- 已知打磨点：当前旋转是整模型绕世界 Y 轴的干转（无裙摆/尾巴惯性滞后、无起跳挤压或小跳），观感干净但偏机械；后续若增强演出，可在 `Spin` 状态机上加一个短促 squash/小跳或让尾/裙弹簧吃到角速度冲量，不改变现有接口。

## 「转个圈」表现打磨：下蹲 / 小跳 / 落地缓冲 + 组合路径实测（2026-12-22，v3.5.4-qban）

v3.5.3 的旋转链路已通，但观感是匀速干转、偏机械；且上一轮标了两个未单独实测项：DND 下旋转、旋转中点击。本轮只改 Q版壳 `main.cpp` 的旋转时间轴，**未改模型、未改引擎 DLL、未动托盘命令 ID/菜单/低打扰逻辑**。

- 改动（`hosts/win-shell/main.cpp`，仅此一个文件）：
  - `kSpinDuration` `1.15 → 1.25 s`；新增 `spinScaleX/spinScaleY/spinHopY` 三个绘制期变换量；
  - 起跳前 0–16% 与落地 84–100% 走 `sin(π·t)` 挤压包络（峰值 `sx=1.055/sy=0.925`），腾空 12–88% 走 `sin(π·t)` 抬升与轻微拉伸（峰值 `hop=0.045 m`、`sx=0.975/sy=1.040`）；
  - 绘制循环中按 `T(0,hop,0)·S(sx,sy,sx)·Ry(yaw)` 左乘节点世界矩阵；旋转/缩放/抬升都由同一 GL 结果回读命中掩码，`Model::draw()` 也会保存 `lastModel/lastViewProj`，所以 `projectJoint/pickJoint` 与实际画面同源，旋转中点击不会打成旧位置。
- trace 实证（`WHALE3D_SPIN_TRACE=1`，新壳 `6ECF6E4C...`/3,747,528 B）：`u=0.00 angle=0.0 hop=0.000 sx=1.000 sy=1.000` → `u=0.16 angle=24.7 hop=0.007 sx=0.996 sy=1.007` → `u=0.33 angle=93.3 hop=0.035 sx=0.981 sy=1.031` → `u=0.48 angle=169.2 hop=0.045 sx=0.975 sy=1.040` → `u=0.80 angle=322.6 hop=0.015 sx=0.992 sy=1.013` → `u=0.96 angle=358.3 hop=0.000 sx=1.039 sy=0.947` → `Spin: done elapsed=1.25s`；fps 24.5–30.1。
- 450×660 干净背景逐帧量测（`build/qban_v1/_test_spin_clean.py` → `actions/spin_clean_450_f00..f14.png`、`spin_clean_450_sheet.png`）：相对 backdrop 取阈值 `|ΔRGB|>30` 的包围盒，基线 `top=218 / bottom=612 / h=395 / w=327`；腾空帧 `f04 top=189 / bottom=595`（整体上移约 17–29 px，对应 hop 0.045 m）；落地缓冲帧 `f08 h=374 / w=313`→`f09` 回到基线，下蹲/拉宽与回弹可见且无残影。
- DND + 转个圈真实鼠标实测（`build/qban_v1/_test_dnd_spin_realmouse.py` → `actions/dnd_spin_realmouse.log`、`_sheet.png`）：真实右键菜单点第 2 项开免打扰，日志 `LowDisturb: dnd on`；同菜单点「转个圈」后 `Spin: requested from the tray` → `start duration=1.25s` → `done`；测试用 `WHALE3D_MULTI_INSTANCE=1`（不写持久化偏好），最后再次点击关闭 `LowDisturb: dnd off`。
- 旋转中点击实测（`actions/spin_click.log`）：旋转开始约 0.28 s 后对窗口头部位置做 3 次真实左键点击，日志依次 `pick: joint=Head(proximity) ... kind=head`、`Wave: triggered by head pat`、`Care: pat ok ...`，随后两次因 15 s 冷却 `Care: pat rejected: cooldown=15.0s`；证明旋转中命中掩码与头部投影跟随新姿态，不是旧坐标假命中。
- 演示素材刷新：`_make_action_gif.py` 重录 `qban_actions.gif` 为 76 帧 / 330×480 / 1,568,010 B（SHA-256 `A0FCE44611B85FC589494BB2D7AA8EFA551BB41E60FE2172BB49BE60A8F694E0`），旋转段已含下蹲/小跳；发布目录 `演示/动作演示.gif` 已同步，关键帧 `actions/qban_spin_contact.png`。
- 回归：发布目录新壳 `_release_e2e.py` 8 场景 `exit=0`；真实鼠标托盘路径 `_test_tray_spin_realmouse.py` 通过（菜单 13 项第 6 项「转个圈」，日志 `Spin: start duration=1.25s ...` → `done`）；模型未变（`B8D0FB5E...`，35,488 tris / 28 joints / 408 morph targets）。
- 保留打磨点：仍无裙摆/尾巴惯性滞后（绘制期整体变换不会驱动引擎弹簧骨），也没有旋转角速度驱动粒子；若后续想要更夸张的“转圈带风/尾摆”，再考虑在引擎 self 路径给 spring 注入冲量。

## 独立主动作「蹦一下」托盘小跳（2026-12-22，v3.5.5-qban）

v3.5.4 已让「转个圈」带上起跳前下蹲、腾空小跳与落地缓冲，但独立跳跃仍是已知限制；本轮新增托盘「蹦一下」主动作，**未改模型、未改 `wg3d.dll`、未改低打扰/轻养成/Toon 逻辑**。

- 改动（`hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`）：
  - 新增 `ID_TRAY_JUMP = 1024`、`ShellUi::setJumpFlag`、`trayJump` 原子标志与 `jumpStart/jumpHopY/jumpScaleX/jumpScaleY` 状态量，`kJumpDuration = 0.78 s`；托盘菜单在「转个圈」之后追加「蹦一下」（共 14 项，第 7 项即「蹦一下」），`WM_COMMAND` 范围扩到 `ID_TRAY_JUMP`。
  - 时间轴：0–18% 与 82–100% 走 `sin(π·t)` 下蹲/落地挤压（峰值 `sx=1.080 / sy=0.900`）；18–82% 走 `sin(π·t)` 腾空与轻微拉伸（峰值 `hop=0.150 m / sx=0.965 / sy=1.060`）；结束时 `jumpHopY=0 / sx=1 / sy=1` 全部归零，无残影。
  - 绘制期与旋转共用同一矩阵族：`T(0, spinHopY+jumpHopY, 0)·S(spinScaleX·jumpScaleX, spinScaleY·jumpScaleY, …)·Ry(spinYaw)` 左乘节点世界矩阵；命中掩码与 `lastModel/lastViewProj` 同源，跳跃中点击仍跟随新姿态。
  - `busy` 条件纳入 `jumpStart >= 0`，且双向忙保护：旋转中请求跳跃 → `Jump: ignored (busy)`；跳跃中请求旋转 → `Spin: ignored (busy)`；各自完成后正常结束。
- 实测 trace（`WHALE3D_JUMP_TRACE=1`，新壳 `8C545A16...` / 3,749,108 B）：`u=0.00 hop=0.000 sx=1.000 sy=1.000` → `u=0.17 hop=0.000 sx=1.013 sy=0.984` → `u=0.34 hop=0.107 sx=0.975 sy=1.043` → `u=0.51 hop=0.150 sx=0.965 sy=1.060` → `u=0.68 hop=0.093 sx=0.978 sy=1.037` → `u=0.85 hop=-0.000 sx=1.046 sy=0.943` → `Jump: done elapsed=0.80s`。
- 450×660 干净背景逐帧（`_test_jump_clean.py` → `actions/jump_clean_450_f00..f13.png` / `_sheet.png`）：阈值 `|ΔRGB|>30` 包围盒基线 `top=217 / bottom=611 / h=395 / w=327`；腾空峰值帧 `f05 top=161 / bottom=565`（整体上移约 49–56 px，对应 `hop=0.150 m`）；落地缓冲帧 `f07 h=352 / w=290`，`f08` 回稳 `h=396 / w=333`，无残影。
- 真实鼠标托盘实测（`_test_tray_jump_realmouse.py` → `actions/tray_jump_realmouse.log`、`tray_jump_realmouse_sheet.png`、`tray_menu_jump.png`）：真实右键菜单列出 14 项，第 7 项「蹦一下」；真实左键点击后日志 `Jump: requested from the tray` → `start duration=0.78s nodes=30 self_path=1` → `done elapsed=0.80s`，联系表可见离地、腾空与落地缓冲。
- DND 下真实鼠标（`_test_dnd_jump_realmouse.py` → `actions/dnd_jump_realmouse.log`、`_sheet.png`）：右键开免打扰 → `LowDisturb: dnd on`；同菜单点「蹦一下」→ `Jump: requested/start/done` 完整执行；测试用 `WHALE3D_MULTI_INSTANCE=1` 不写持久化偏好，最后关闭 `LowDisturb: dnd off`。
- 主动作互斥（`_test_action_busy.py` → `actions/action_busy.log`）：旋转中立即点「蹦一下」得到 `Jump: ignored (busy)`，跳跃中立即点「转个圈」得到 `Spin: ignored (busy)`，各自动作不受影响正常完成。
- 演示素材刷新：`_make_action_gif.py` 追加跳跃段后 `qban_actions.gif` 为 91 帧 / 330×480 / 1,858,840 B（SHA-256 `A4F07EE064AE145BB3FC68DC4801A157D71BD1CE0BCF50FAE470D544186B12D2`），旋转段 56–74、跳跃段 76–90；发布目录 `演示/动作演示.gif` 同步，关键帧 `actions/qban_jump_contact.png`。
- 回归：发布目录新壳 `_release_e2e.py` 8 场景 `exit=0`；模型未变（`B8D0FB5E...`，35,488 tris / 28 joints / 408 morph targets）；`wg3d.dll` 未变（`60162C51...`）。

## 主动作水环 / 气泡粒子反馈（2026-12-22，v3.5.6-qban）

v3.5.5 的两个主动作（转个圈、蹦一下）已可测，但观感仍是“模型自己在动”，缺少环境反馈；本轮给主动作补上轻量 2D 水环/气泡粒子，**未改模型、未改 `wg3d.dll`、未改低打扰/轻养成/Toon/点击逻辑**。

- 改动（`hosts/win-shell/{fx.h,main.cpp}`）：
  - `FxSystem` 新增 `spawnSwirl(cx, cy, cz, radius, count, dirSign, kind)`：在脚边环形布置粒子并给切向初速，形成绕身旋转/外扩的水环；`Ring` 为蓝色水环，`Circle` 为淡黄色光点。
  - 「转个圈」：启动时喷 6 枚 `Ring`（`y=0.06, radius=0.28`）+ 4 枚 `Ring`（`y=0.32, radius=0.24`）；旋转期间每 `0.11 s` 追加 2 枚 `Ring`，按 `y=0.06/0.17/0.28` 三档高度循环，半径 `0.28/0.255/0.23`；单粒子寿命 `0.52–0.72 s`，结束后自然消散并清零累加器。
  - 「蹦一下」：起跳瞬间在脚边喷 4 枚 `Circle`（`y=0.04, radius=0.13`）；落地阶段 `u>=0.82` 触发一次落地水花（6 枚 `Ring` `y=0.06, radius=0.17` + 3 枚 `Circle` `y=0.18, radius=0.13`），日志 `Jump: landing fx=on`；动作结束无残留粒子。
  - 粒子沿用 `FxSystem` 现有 2D billboard 通道，在模型 pass 与命中掩码回读之后绘制，不参与 picking；`screenRects` 会把粒子范围并入窗口 cutout，避免水环被窗口裁掉。
- 粒子实证（`WHALE3D_FX_TRACE=1`，新壳 `F90046E6...` / 3,751,964 B）：
  - 450×660 `_test_spin_clean.py`（`spin_fx2_450.log`）：待机 `particles=0` → 旋转中 `12 → 17 → 11` → 结束回 `0`；`actions/spin_fx2_450_f04.png` 可见裙摆/脚边蓝色水环，`_sheet.png` 全帧可查。
  - 450×660 `_test_jump_clean.py`（`jump_fx2_450.log`）：待机 `0` → 起跳 `4` → 落地 `9` → 结束回 `0`，日志含 `Jump: landing fx=on`；`actions/jump_fx2_450_f08.png` 可见落地蓝色水环 + 淡黄光点。
  - 150×220 真实鼠标复测：`_test_tray_spin_realmouse.py`（`tray_spin_fx2.log` / `tray_spin_fx2_sheet.png`）与 `_test_tray_jump_realmouse.py`（`tray_jump_fx2.log` / `tray_jump_fx2_sheet.png`）均走 14 项真实托盘菜单并完成动作；150 小窗下粒子为细小水环/光点，可辨识但较克制。
- 演示素材刷新：`_make_action_gif.py` 重录 `qban_actions.gif` 为 94 帧 / 330×480 / 1,979,309 B（SHA-256 `60E19EC85AECED6232B00AD8C7F54E57DCB21139E077B1CB2ABF6AC5795744BC`），旋转段与跳跃段均含粒子；关键帧 `actions/qban_fx_contact.png`，发布目录 `演示/动作演示.gif` 同步。
- 回归：发布目录新壳 `_release_e2e.py` 8 场景 `exit=0`；模型（`B8D0FB5E...`）与 `wg3d.dll`（`60162C51...`）未变。

## 「打个盹」休息状态：闭眼 / 慢呼吸 / Zzz（2026-12-22，v3.5.7-qban）

v3.5.6 已让两个主动作带水环/气泡反馈，但「睡觉/休息」仍是已知限制；本轮新增托盘「打个盹」轻量休息状态（20 秒自动醒，点击/托盘可提前唤醒），**未改模型、未改 `wg3d.dll`、未改旋转/跳跃/低打扰/轻养成主逻辑**。

- 改动（`hosts/win-shell/{shell_ui.cpp,shell_ui.h,fx.h,main.cpp}`）：
  - 托盘菜单在「蹦一下」之后新增第 9 项 `ID_TRAY_NAP = 1025`：未休息时显示「打个盹」，休息中显示带勾的「叫醒她」；`ShellUi::setNapFlags` 接收请求与当前状态两个原子量。
  - `fx.h` 新增 `Zzz = 3` 粒子与片元着色器程序化「Z」字形；`spawnZ(x,y,z)` 以 `vy≈0.24–0.28 m/s`、`life=1.35 s`、`size=0.09`、淡青蓝色漂浮。
  - `main.cpp` 新增 `napping` 状态：进入时保存原表情并 `applyFaceModeWithBlinkHold(&model, "blink")` 闭眼；慢呼吸按 3.2 s 周期作用于绘制矩阵（`sx=1-0.008·sin`、`sy=1+0.015·sin`）；每 1.25 s 在头顶 `y=1.50` 左右交替 `x=±0.10` 生成一个 Z；默认时长 20 s（`WHALE3D_NAP_SECONDS` 可覆盖，测试用 3.2 s）。
  - 唤醒路径：鼠标点击角色命中部位/头部邻近（`Nap: off reason=click`）、拖拽（`reason=press`）、托盘「叫醒她」（`reason=tray`）、计时到点（`reason=timer`）、显式「转个圈」/「蹦一下」/照顾动作（`reason=spin/jump/care`，先醒再执行动作）；旋转/跳跃/照顾窗口内请求打盹会被拒：`Nap: ignored (busy)`。打盹期间暂停漫步与自主微行为，动作结束恢复原表情。
- 实测证据：
  - 450×660 干净背景 `_test_nap_clean.py`（3.2 s 自动醒，`nap_clean_450.log` / `_sheet.png`）：`Nap: on duration=3.2s face=blink` → 粒子 `0 → 1 → 2 → 0` → `Nap: off reason=timer elapsed=3.2s`；联系表可见闭眼、头顶 Z、醒后睁眼。
  - 150×220 真实鼠标：`_test_nap_click_wake.py`（最终壳 `D21D...`，`nap_click.log`）经托盘命令进入 `Nap: on duration=20.0s face=blink` 后，真实左键点击头部 → `pick: joint=Head(proximity)` → `Nap: off reason=click elapsed=1.5s`；`_test_nap_realmouse.py`（`nap_realmouse.log`）经真实托盘菜单 15 项中的第 9 项进入打盹，打完盹后再次打开菜单标签变为「叫醒她」（旧脚本的勾选标志查询仍是假阴性，以标签与日志为准），点击后 → `Nap: off reason=tray elapsed=1.8s`。
  - 说明：`reason=press` 为拖拽分支；v3.5.8 用真实鼠标复核发现，从角色上开始的拖拽会先触发按下点击唤醒（日志为 `reason=click`），未观测到 `press` 日志（见 v3.5.8 节）。
  - 互斥与联动 `_test_nap_busy.py`（`nap_busy.log`）：旋转中请求打盹 → `Nap: ignored (busy)`；打盹中请求「转个圈」→ `Nap: off reason=spin` + `Spin: start/done`；打盹中请求「蹦一下」→ `Nap: off reason=jump` + `Jump: landing fx=on` + `Jump: done`。
  - 演示素材刷新：`_make_action_gif.py` 追加打盹段后 `qban_actions.gif` 为 112 帧 / 330×480 / 2,327,908 B（SHA-256 `13C54B516F0F5C6057A583BE45516A41D6B220CA451978B841E34B10F2A81222`），打盹段 94–107、醒后 108–111；关键帧 `actions/qban_nap_contact.png`。
  - 回归：发布目录新壳 `_release_e2e.py` 8 场景 `exit=0`；模型（`B8D0FB5E...`）与 `wg3d.dll`（`60162C51...`）未变。
- 边界说明：打盹是站姿闭眼 + 慢呼吸 + Zzz 的表现层状态，没有坐下/躺下姿态，也不驱动骨骼睡姿；450×660 下闭眼线条清晰，150×220 下闭眼幅度较细、主要靠 Zzz 与慢呼吸辨识（后续表现打磨项）；裙摆/尾巴惯性滞后仍未做。

## 「打个盹」150×220 可辨识度打磨（2026-12-22，v3.5.8-qban）

v3.5.7 上线后自评为“450×660 闭眼清晰，但 150×220 下闭眼偏细、Zzz 浅青近乎白底融掉、只靠微弱呼吸不易看出在打盹”。本轮只打磨表现层，**未改模型、未改 `wg3d.dll`、未改唤醒/互斥/低打扰逻辑**。

- 改动：
  - `fx.h`：Z 字形笔画加粗（横/斜笔画半宽 0.11→0.145、斜笔 0.14→0.185），`spawnZ` 尺寸 `0.090→0.125`、寿命 `1.35→1.45 s`，颜色由近白浅青 `(0.78,0.93,1.0)` 改为饱和蓝 `(0.16,0.47,0.95)`，浅色/深色桌面都可见。
  - `main.cpp`：慢呼吸幅度约加倍（`sx=1-0.015·sin`、`sy=1+0.028·sin`，周期 3.2 s 不变）；新增 6.4 s 周期的轻微左右倾斜 `napLean=0.055·sin(...)`（约 ±3.2°），在绘制矩阵中叠加 Z 轴旋转；Z 生成间隔 `1.25→1.10 s`，起始高度 `1.50→1.47`。
- 实测证据（新壳 `3,756,772 B / CE9723FA...`）：
  - 150×220 干净抓帧 `_test_nap2_150.py`（`nap2_150.log` / `nap2_150_sheet.png`）：`fx trace` 粒子 0→1→2→1→0，`Nap: off reason=timer elapsed=4.0s`；联系表可见蓝色 Z 与左右轻摆，醒后 Z 淡出、睁眼恢复。
  - 与 v3.5.7 同口径对比（相对各自开场睁眼基线 `f00` 的平均像素差，150×220 五帧）：旧版 `6.31 / 6.54 / 8.77 / 6.06 / 5.70` → 新版 `16.13 / 16.90 / 16.39 / 11.41 / 8.27`（约 2 倍）；450×660 同步提升（旧 `5.09–6.49` → 新 `7.95–11.96`），`nap2_clean_450_sheet.png` 可见闭眼、蓝 Z 与轻摆。
  - 真实鼠标复核：`_test_nap_click_wake.py`（`nap_click.log`）→ `pick: joint=Head(proximity)` + `Nap: off reason=click elapsed=1.5s`；`_test_nap_drag_wake.py` 尝试拖拽唤醒时同样先触发 `reason=click elapsed=1.2s`，说明从角色上开始的拖拽会走点击唤醒，`reason=press` 分支未观测到可达路径（如实保留为代码分支，不再宣称已实测）。
  - 回归：`_test_nap_busy.py` 通过（打盹中请求转圈/跳跃 → `reason=spin`/`reason=jump` 并正常完成）；`_release_e2e.py` 8 场景 `exit=0`。
  - 演示 GIF 重录：`qban_actions.gif` 112 帧 / 330×480 / 2,399,489 B（SHA-256 `6E3BDF957578F513A4EA6869DC75359EF0B6BE5909C94B8A3CC34F669A717E5D`）；关键帧 `actions/qban_nap2_contact.png`，可见蓝色 Z、闭眼与轻摆。
- 边界说明：仍是站姿闭眼 + 慢呼吸 + 轻摆 + Zzz 的表现层状态，没有坐下/躺下姿态；150×220 下闭眼线条本身仍细，但 Zzz 与轻摆已能清晰表达“在打盹”；裙摆/尾巴惯性滞后仍未做。

## 转圈/跳跃的头发与尾巴惯性滞后（2026-12-22，v3.5.9-qban）

v3.5.8 前旋转与跳跃都是整模型绘制矩阵，头发/尾巴弹簧链跟着刚体一起转，观感偏机械；本轮不改 `wg3d.dll`、不改模型，只复用引擎现有 `Model::setMotionInput(dx, dy)` 接口：它会把输入折算成三条 spring 链（`tail` / `hair.L` / `hair.R`，引擎日志 `Springs mapped: 3/3 chains`）的目标角与拖拽倾身。

- 改动（只改 `hosts/win-shell/main.cpp`）：
  - 转圈期间把平滑旋转角速度 `rate = 2π·6u(1−u)/T` 与腾空小跳速度 `hopV` 折算为虚拟位移 `virtX = spinRate·3.0 + 鼠标位移`、`virtY = hopV·40.0 + 鼠标位移`，在动作状态更新后调用 `model.setMotionInput(virtX, virtY)`（同时给 `formModel`）。
  - 跳跃期间把腾空速度 `jumpV = 0.150·π·cos(π·airU)/(0.64·T)` 折算为 `virtY = jumpV·12.0`，让起跳与落地时头发/尾巴先滞后再回弹。
  - 非动作状态 `virtX/virtY` 与原来的窗口位移完全一致，不改变拖拽/漫步/低打扰行为；新增 `WHALE3D_INERTIA_TRACE=1` 打印 `Inertia: ... rate=... spring0=(aX,aZ)`。
- 实测证据（新壳 `3,759,163 B / 6A8DD645325EC8468C2B0FB19DC09EBFB88A7D57458D8BBA7DF87627BBCC4AB1`）：
  - 450×660 干净转圈 `_test_spin_clean.py` → `inertia_spin_450.log` + `inertia_spin_450_sheet.png`：静止时 `spring[0] tail angleX=0.0000 angleZ=0.0027`，转圈中 `Inertia: rate=6.56 spring0=(-0.084,0.257)`；`WHALE3D_SPRING_TRACE` 采样到 `tail angleZ=0.2896`、`hair.L angleZ=0.2496`、`hair.R angleZ=0.3156`（接近目标上限 ±0.32 rad）；联系表可见头发向侧后甩起、尾巴抬起，落地后回落。
  - 450×660 干净跳跃 `_test_jump_clean.py` → `inertia_jump_450.log` + `inertia_jump_450_sheet.png`：起跳 `virtY=+7.9`、下落 `virtY=-8.9`，落地时 `spring[0] tail angleX=-0.1306 angleZ=-0.0958`（静止基线 0.0009），联系表可见发梢与尾巴的滞后摆动。
  - 互斥回归 `_test_action_busy.py`：蹦一下期间请求转圈 → `Spin: ignored (busy)`，跳跃正常 `Jump: done elapsed=0.80s`；`_release_e2e.py` 8 场景 `exit=0`。
  - 演示 GIF 重录：`qban_actions.gif` 112 帧 / 330×480 / 2,363,008 B（SHA-256 `9C4A4292BE6A924F17054576380219DBBEE768947239152E3B1F8DD51BAA6FE6`）；关键帧 `actions/qban_inertia_contact.png`。
- 边界说明：驱动的是引擎已有的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**，裙摆仍随裙装网格一起运动；惯性是虚拟位移折算，不是真实物理角速度积分。

## 动作惯性幅值收敛与逐三角穿插审计（2026-12-22，v3.5.10-qban）

v3.5.9 的惯性上线后，本轮补做了动作包络下的尾/发/裙逐三角定量审计，发现原增益会把 2 节发束链打到接近 clamp，头发切入裙/躯干，因此下调增益并复跑门禁。

- 审计脚本：`build/qban_v1/audit_action_springs.py`（Blender 4.5，基于 `whale_girl_qban.vrm`，与引擎 `applySpringBonesSelf` 相同的 local-rotation 分布数学建模；输出 `actions/action_spring_audit.txt/.json`）。门禁口径与旧 `audit_tail_skirt.py` 一致：tail 侧要求 legs/torso/arms=0、`tail3` 对裙 0 命中、tail3 最小间距 ≥0.030 m、裙重叠 ≤ 基线 1.20 倍且最大穿入 ≤ 基线 +5 mm；hair 侧要求相对 rest 对裙/躯干/腿的新增对为 0（rest 时头发贴臂的 258 对为固有基线，不计违规）；tail-hair 重叠仅作信息记录（旧尾/裙门禁从未含头发）。
- 原增益实测（v3.5.9）：`spin_mid` hair-skirt 63 对、hair-torso 34 对；幅值 ×0.65 起头发再切入裙；2 节发束链在角度 >约 0.16 rad 时会切入裙/躯干。
- 最终调参（只改 `hosts/win-shell/main.cpp`，引擎 `e0396ea`）：`virtX += spinRate * 0.25f`、`virtY += hopV * 8.0f`、`virtY += jumpV * 3.0f`；同时 `WHALE3D_INERTIA_TRACE=1` 日志扩展为三条链：`Inertia: ... tail=(ax,az) hairL=(ax,az) hairR=(ax,az)`。
- 审计按引擎 `applySpringBonesSelf` 的真实目标公式（`target = 运动项 + 待机摆动`，待机幅值 hair 0.10 / tail 0.14）取**最坏目标包络**并遍历左右发束 x/z 全符号组合（16 个姿态），不依赖单次采样相位：spin 下 hair |x|≤0.1214、|z|≤0.1138，tail |x|≤0.1614、|z|≤0.1458；jump 下 hair |x|≤0.1509、|z|≤0.080，tail |x|≤0.1909、|z|≤0.112。
- 实测证据（新壳 `3,759,163 B / 9251A3A92A6792686DDE0A49364B5480D211CDDFE6653A731F931B386CAF06B9`，`wg3d.dll` 未变）：
  - 450×660 干净转圈 `_test_spin_clean.py` → `inertia6_spin_450.log` + `inertia6_spin_450_sheet.png`：虚拟位移峰值 `virt=(1.9,-0.2)`；`tail` 由待机 `(0.126,0.079)` 摆到 `(-0.013,-0.010)`（ax 摆幅约 0.14、az 约 0.07），`hairL` 峰值 `-0.106`，`hairR` az 峰值 `0.055`；联系表可见发束与尾巴随转圈滞后摆动、落地回落。
  - 450×660 干净跳跃 `_test_jump_clean.py` → `inertia6_jump_450.log` + `inertia6_jump_450_sheet.png`：起跳/下落 `virtY=+2.0 / -2.4`，`hairL` 峰值 `-0.127`、`hairR` 峰值 `0.075`、`tail` ax 由 `0.083` 摆到 `0.001`；联系表可见落地缓冲与发梢尾巴滞后。
  - 审计复跑（最坏目标包络 16 姿态）：hair 对裙/躯干/腿新增均为 0（`hair-arms` 只增不减基线 258 对，不计）；`tail3` 对裙命中 0、tail3 最小间距 0.0679–0.0885 m（≥0.030）、裙重叠 380–398 对（基线 394，≤1.2×=472）、裙最大穿入 0.0585–0.0629 m（≤基线+5 mm=0.0691 m）；`GATE: PASS`，退出码 0。tail-hair 重叠仅作信息记录（最坏符号组合 332 对，旧尾/裙门禁不含），非门禁项。
  - 演示 GIF 重录：`qban_actions.gif` 112 帧 / 330×480 / 2,383,178 B（SHA-256 `4E65B0614BEA71AD66AF413BD884A7F8AC4A3AD97791C50195DD7203FE74DF3E`）。
- 边界说明：hair.R 为 2 节链、响应比 3 节尾链更猛（实测同输入下 hair 角位移约为尾链 2 倍），且待机摆动本身已占 hair 目标的大部分；按最坏目标包络把 hair |z| 压到 ≤0.114 后，尾巴惯性仍可见但幅度明显小于 v3.5.9 原增益。若后续想要更强惯性，需要引擎提供分链增益或裙体碰撞，而不是继续加全局系数。

## 惊讶表情的 Q 版“一缩”冲量（2026-12-22，v3.5.11-qban）

`surprised` 的白名单与引擎 morph 链路此前已实证可用，但相对 neutral 的像素差偏弱（早期 450×660 约 1.46–2.02）；本轮在不改 `wg3d.dll`、不改模型 morph 权重的前提下，给惊讶到达时补一个 Q 版身体的“一缩 + 回弹”表现层冲量，提高 150×220 小尺寸下的辨识度。

- 改动（只改 `hosts/win-shell/main.cpp`，引擎 `9b1752e`）：UDP emotion 成功应用且名称为 `surprised`/`surprise`、`intensity > 0.05` 且 dynamics 开启时，调用 `dynamics.applyImpulse(0, 0, clamp(0.45·intensity, 0.08, 0.55))`；日志 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40`。纯壳层表现，不改表情白名单、打盹/低打扰/动作互斥逻辑。
- 实测（`_test_surprised_strength.py`，标签 `startle`；`ignored_count 0`，日志两条 `Emotion startle`）：
  - 450×660 `surprised_face_compare_450x660_startle.png`：相对 neutral 全帧平均像素差 surprised `2.30 / 2.40 / 2.72`（happy `2.43 / 2.64 / 2.98`、sad `1.88 / 2.36 / 2.95`）；面部 ROI `14.89 / 13.60 / 13.54`。
  - 150×220 `surprised_face_compare_150x220_startle.png`：全帧平均像素差 surprised `4.84 / 5.12 / 5.96`（happy `4.29 / 4.50 / 5.02`、sad `1.86 / 1.97 / 2.51`）；面部 ROI `33.49 / 31.20 / 33.96`。对比此前 450 口径的 1.46–2.02，惊讶辨识度已不低于 happy。
- 新壳：`3,760,187 B / 3607BFEC56253B1639395B2D8D56FD06EBCA1EAE4D314535C46CAA99648912D1`；演示 GIF 重录 `2,458,971 B / 69CCFF40C78A70211D53E385F688AC29B5B659BDB9141F2068939EDBB95D4BF1`。
- 回归：`_release_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）`exit=0`，日志含 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40`。
- 边界说明：冲量由 dynamics 弹簧回弹，0.85 s 采样帧仍可见轻微压缩/倾斜；未加汗滴或漫画冲击符号，强度只按 packet 的 `intensity` 线性缩放，不持久化。

## 坐姿打盹：引擎 selfSkel 姿态 hook 最小闭环（2026-12-22，v3.5.12-qban）

上一轮探底证实壳层 `Model::setNodeRotation` 只作用于 `m.nodes`，对 Q版自绑定 wgm 的 `selfSkel` 关节无效。本轮把阻塞点收口到引擎侧最小接口，并在打盹状态落地坐姿：

- 引擎（`src/model.cpp` / `src/model_impl.h` / `include/wg3d/model.h`，工作区基于 0.168.0；本轮仅新增公开方法，未提交进引擎仓以免混入原有未提交改动）：
  - 新增 `Model::setSelfJointRotation(name,x,y,z,w)`、`clearSelfJointRotation(name)`、`clearSelfJointRotations()`，在 `selfLocals` 动画采样之后、`applyPoseOffsetsSelfSkel` 之前用 `applySelfJointOverrides` 将局部四元数乘到指定 selfSkel 关节上；按关节名精确匹配（`selfSkel.names`），非法/零四元数返回 false。
  - 重编 `wg3d.dll`：4,065,506 B / `D92CD31B8CFCC0E1EA0CE9A9544332637497EA27C3AEE0C9AA7C016A0B3EA4A6`（原 0.165.0 4,060,010 B）；新建 `build/dist/stage-0.168.0`（bin/include/lib 同步）。
- 壳（`hosts/win-shell/main.cpp`，默认值写在代码中，`WHALE3D_NAP_*` 仅作调试覆盖）：
  - 打盹开始时对 `leftUpperLeg/rightUpperLeg` 绕局部 X 轴 `+1.45 rad`、`leftLowerLeg/rightLowerLeg` 绕局部 X 轴 `-1.45 rad`（双腿前折收拢），并把绘制矩阵下移 `0.160` 让裙摆/鞋底贴回地面线；打盹结束/任何唤醒调用 `clearSelfJointRotations()` 恢复站姿。
  - 日志：`NapPose: self joint axis=x angle=1.45 lowerMul=-1.00 mirror=0.00 applied=4/4`、`NapPose: dropY=0.160`、`NapPose: self joint overrides cleared`。
- 实测：
  - 450×660 `_test_nap_clean.py` → `actions/nap_sit_release_sheet.png`（f00 站姿、f01–f06 坐姿闭眼+呼吸+Zzz、f07/after 站姿恢复）；底边像素基线 `612`、坐姿 `614`，没有悬空；小尺寸 150×220 `nap_sj_150_sheet.png` 同样可辨。
  - 截帧量化：坐姿后头顶从 `y=216` 降到 `y=260`，底边仍贴地；`applied=4/4` 证明 override 命中 selfSkel 关节（旧 `setNodeRotation` 方案为 0 变化）。
  - 演示 GIF 重录 `qban_actions.gif`：112 帧 / 330×480 / 2,317,981 B / `BC9E3507AE96F3C5B9F16F991E01CBD4993C98F69D133D17C5F469CDDE55ADC8`，打盹段已是坐姿。
- 壳/产物：壳 `3,761,859 B / 81C4EF6AE3CB376AB3D32272C3631FADF61FE54BBBAF0353A651FC821CEFA025`；引擎 `wg3d.dll` 见上。
- 回归：`_release_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）`exit=0`，日志保留 `Emotion startle`；发布目录默认启动打盹日志含 NapPose 三行。
- 边界说明：这是局部关节静态姿态 + 壳层下移，不是动画 clip；未做从站到坐的插值、手臂未另调（自然垂在身侧）、尾巴/头发仍由引擎弹簧接管；坐姿打盹期间若被唤醒会瞬间恢复站姿。

## 坐姿打盹的站↔坐缓动（2026-12-22，v3.5.13-qban）

v3.5.12 的坐姿打盹是瞬切（打盹开始一帧内腿全折、下移全量）。本轮只打磨壳层过渡，不改 `wg3d.dll`、模型、表情/唤醒/互斥逻辑：

- 实现（`hosts/win-shell/main.cpp`）：新增 `napPoseBlend`（0→1）/`napPoseTarget` 与 `applyNapPose(blend)`，按 smoothstep `eased = b²(3−2b)` 缩放四腿关节角与下移量；入座 0.36 s、计时自然醒 0.28 s 缓出（`Nap: off reason=timer ... poseOut=blend`），完全归零后才 `clearSelfJointRotations()`。
- 直接交互/动作唤醒（`press`/`spin`/`jump`/`tray`/`care`）仍立即清 override（`poseOut=clear`），避免拖动或转圈时腿还半折叠；打盹中触发旋转/跳跃实测仍先清后动作（`nap_busy.log`）。
- 实测：450×660 `_test_nap_blend.py` → `actions/nap_blend_450_sheet.png`（00_stand → 01/02 入座中段 → 03 坐稳 → 08_sit → 10–15 缓出中段 → 16 站姿）；日志 `NapPose: sit target=1.00 dropBase=0.160 blendIn=0.36s blendOut=0.28s`、`NapPose: self joint axis=x angle=1.45 ... blend=1.000 applied=4/4 dropY=0.160`、`NapPose: self joint overrides cleared`。150×220 `_test_nap_clean.py`（`nap_sit_release_v3513.log`）同样通过。
- 壳：`3,763,838 B / 7304FF45ACAF40C14F5A6A536ED25303EA4632445F02F6C6B427E9EBBE61FE1D`；`wg3d.dll` 未变（`D92CD31B...`）；GIF 重录 `2,348,961 B / D4E6A270F97587BEABFE353376EFBB3CE1EA08170DAE76D5C4A48048BB5D2A3E`。
- 回归：`_release_e2e.py` 8 场景 `exit=0`；`_test_nap_click_wake.py` 仍能点击唤醒（`reason=press poseOut=clear`）；`audit_action_springs.py` 模型/引擎未变沿用 `GATE: PASS`。
- 边界说明：缓动仅作用于四腿关节角与壳层下移，躯干/手臂不做 IK 贴合；手臂仍垂在身侧；按压唤醒按 `press` 立即清姿态（无缓出）。

## 坐姿打盹双手放膝（2026-12-22，v3.5.14-qban）

v3.5.13 的坐姿只有双腿折叠与下移，双臂仍垂在身侧，上半身看起来还像站着。本轮用同一 selfSkel hook 把双手收进膝上，只改壳层 `main.cpp`，不改 `wg3d.dll`/模型/唤醒/互斥逻辑：

- 姿态：`LeftArm`/`RightArm` 绕局部 X 轴 `-0.60 rad`（两侧同号内收；实测右臂也需同号 `-X`，旧 `mirror=-1` 会变成一侧外展），`ForeArm` 保持 0；角度乘以缓动 `eased`，随 v3.5.13 的 0.36 s 入座 / 0.28 s 计时醒一起平滑收放；直接交互/动作唤醒仍立即清除全部 override。
- 日志：`NapPose: self joint ... applied=4/4 dropY=0.160 arms=4/4 arm=x-0.60*1 fore=x0.00*1`。
- 实测：450×660 `_test_nap_blend.py` → `actions/nap_arms_blend_450_sheet.png`（入座中段可见手臂随腿一起从身侧收到膝上，计时醒平滑放回）；150×220 `_test_nap_clean.py`（`actions/nap_arms_150_sheet.png`）坐姿双手贴在围裙/膝上，小尺寸可辨。扫描记录：`actions/arm_sweep1..6.png`、`actions/arm_final3.png`（x `-0.5/-0.7/-0.9` 与 `-0.55/-0.60/-0.65` 对比，取 `-0.60` 双侧对称且不穿裙）。
- 壳：`3,766,398 B / C43B12F0F15695EDE43E71A8C1E07C87EC8E4620D649CEA9E09BFF06C71BCD96`；`wg3d.dll` 未变（`D92CD31B...`）；GIF 重录 `2,330,964 B / 99C6491C3F0DCEA5E2CFF7995C64AC3CA1792233223616BB1DE952B378ADB545`。
- 回归：`_release_e2e.py` 8 场景 `exit=0`；`_test_nap_busy.py` 打盹中触发转圈/跳跃仍 `poseOut=clear` 并清掉手臂 override；`audit_action_springs.py` 模型/引擎未变沿用 `GATE: PASS`。
- 边界说明：未加前臂弯曲（实测当前手位已在裙前，再折易穿裙）；头部/躯干未另做低头；按压唤醒仍即时清姿态。

## `surprised` 引擎权重续调（2026-12-22，v3.5.15-qban）

v3.5.11/v3.5.2 的模型侧形状键已经把 `EyeWide`、`BrowOuterUp`、嘴部惊讶形变做进 `whale_girl_qban.wgm`，但引擎 `buildMorphWeights` 仍按旧权重只给 `EyeWide 0.80`、`JawOpen 0.35`、`MouthFunnel 0.10`，导致瞪眼只用了八成、张嘴只开三成，150×220 下惊讶观感偏弱。本轮只改引擎权重，**不改模型、不改壳、不动其他情绪/TTS/低打扰/打盹逻辑**：

- 改动（`F:\whale3d\WhaleGirl3DEngine-0156-build\src\model.cpp` `buildMorphWeights` 的 surprise 组）：
  - `EyeWideLeft/Right` 权重 `0.80 → 1.00`；
  - `JawOpen` 权重 `0.35 → 0.90`（仍与 `speakingBlend` 取 `max`，不影响的 TTS 口型）；
  - `MouthFunnel` 权重 `0.10 → 0.70`（仍与 `speakingBlend*0.15` 取 `max`）；
  - `BrowOuterUpLeft/Right` 权重 `0.90 → 1.00`；`BrowInnerUp` 保持 `0.75`；
  - 加调试覆盖 `WHALE3D_SURPRISE_EYE/JAW/FUNNEL/BROW/BROWIN`（默认即上述正式值，仅用于 A/B 扫参，不设即可）；`WHALE3D_MORPH_TRACE=1` 新增 `MorphWeights surprise=... EyeWideL=... JawOpen=... MouthFunnel=...` 一行。
- 权重日志（`actions/surprised_strength_450x660_v3515.log`，攻击中段采样）：`MorphWeights surprise=0.625 BrowOuterUpL=0.625 BrowInnerUp=0.469 EyeWideL=0.625 JawOpen=0.563 MouthFunnel=0.438`（= 0.625 × 默认权重，公式生效）；随后 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40`。
- 同脚本 A/B（`_test_surprised_strength.py`，`before` 用旧权重 0.80/0.35/0.10/0.90，`v3515` 用新默认，同一新 DLL）：
  - 450×660 全帧 `neutral vs surprised` `2.94/3.15/3.70 → 3.04/3.42/3.85`；面部 ROI `17.35/16.42/17.26 → 18.69/17.33/16.86`；
  - 150×220 全帧 `3.26/3.60/4.31 → 4.78/5.06/5.94`；面部 ROI `20.69/18.92/20.63 → 33.11/30.74/33.62`（约 +60%，且高于同次 happy 面部 ROI `29.63/28.79/30.48` 与 sad `12.90/11.85/14.34`）；
  - 证据图：`actions/surprised_face_compare_450x660_before.png` 对 `..._v3515.png`、`actions/surprised_face_compare_150x220_before.png` 对 `..._v3515.png`：450×660 与 150×220 下睫毛线上抬、眼白更大、眉毛上挑、嘴从半开变成明显圆 O 形大张嘴；150 像素小人一眼可辨；未发生眼/嘴穿模到刘海或下巴。
- 参数扫描：B（眼 `1.0`/嘴 `0.65`/圆 `0.45`/眉 `1.0`）与 C（眼 `1.0`/嘴 `0.90`/圆 `0.70`/眉 `1.0`）在 450/150 对比后取 C，`before` 为旧值对照；截图 `surprised_face_compare_*_{B,C,before,v3515}.png`。
- 成品与回归：模型 `whale_girl_qban.wgm` 未变 `B8D0FB5E...`；壳 `3,766,398 B / C43B12F0...` 未变；`wg3d.dll` `4,070,832 B / DB67086E60740DBDF4792C14749180B00BBFF5D65C2A0B89347E6901AF4750EC`；`_release_e2e.py` 8 场景 `exit=0`；GIF 重录 `2,346,436 B / B7DD3F5B00B892D37293D18C7FA3606A0D7C529B246D80A9C1C6C0877D8F5C54`（112 帧，含 surprised 段）。
- 边界：未加汗滴/震惊符号/镜头抖动；攻击仍沿用 160 ms 壳层曲线与 startle squash；`surprised` 强度足够强后，不再把表情强弱列为主矛盾。

## 尾巴分链惯性增益与审计包络更新（2026-12-22，v3.5.16-qban）

v3.5.10 把虚拟位移驱动引入引擎 3 条弹簧链后，尾链与发链共用同一运动增益，尾巴在转圈/跳跃中的甩动偏保守。本轮只改引擎 spring 的逐链运动增益参数并让 Q版壳默认放大尾链，**不改模型、不改表情/打盹/低打扰/轻养成逻辑**：

- 引擎改动（`src/model_impl.h` + `src/model.cpp`）：
  - `SpringState` 新增 `float motionGain = 1.0f`；
  - 弹簧初始化时对名称含 `tail` 的链读取 `WHALE3D_SPRING_TAIL_GAIN`（clamp `0..3`，默认 `1.0`），发束链保持 `1.0`；
  - `applySpringBonesSelf` 的 `motionX/motionY` 项乘 `spring.motionGain`，idle 摆动项与硬钳位不变；`WHALE3D_SPRING_TRACE` 输出追加 `gain=%.2f`。
- 壳改动（`hosts/win-shell/main.cpp` 启动默认值区，紧邻 `WHALE3D_IDLE_POSE`）：未显式设置时写入 `WHALE3D_SPRING_TAIL_GAIN=3.0`（调用方仍可覆盖，便于 A/B）。
- 实测证据：
  - 默认启动日志（未设 `WHALE3D_SPRING_TAIL_GAIN`）`actions/v3516_spin.log`：`spring[0] tail angleX=0.0000 angleZ=0.0027 gain=3.00 root=4 tip=14`，确认壳默认生效且只作用于尾链；
  - 同环境 A/B（`WHALE3D_INERTIA_TRACE`）：跳跃 `virt=(0,2.0)` 帧尾链 x 响应由 gain=1 的 `0.042 → -0.002`（Δ≈0.044）扩大到 gain=3 的 `0.014 → -0.077`（Δ≈0.091，约 2×）；转圈全程尾链 x 摆幅约 `0.067 → -0.072`；测试联系表 `actions/tailg1/g2/g3_{spin,jump}_sheet.png` 与 `actions/v3516_{spin,jump}_sheet.png`。注：idle 相位每次启动不同，起止绝对值有噪声，故用同帧虚拟位移段对比响应量。
- 审计包络同步（`audit_action_springs.py`）：按 `WHALE3D_SPRING_TAIL_GAIN=3.0` 更新最坏目标包络——转圈尾链 `|x|≤0.2043, |z|≤0.2134`、跳跃 `|x|≤0.2928, |z|≤0.112`（`0.2928` 仍在硬钳位 `0.30` 内；发束包络不变）。Blender 4.5 headless 复跑结果 `violations: none`、`GATE: PASS`（`actions/action_spring_audit.txt` / `.json`）。
- 成品与回归：模型未变 `B8D0FB5E...`；壳 `3,766,398 B / 1CBEE4AC...`；`wg3d.dll` `4,071,156 B / 9563EC14...`；`_release_e2e.py` 8 场景 `exit=0`；GIF 重录 112 帧写入（GIF 实际 108 帧 / 6.72 s）/ `2,257,168 B / 75E427291AD6B6246BDCD65688168A4B2A23A3F9C3F8A45B167D9FF281D4B0D7`。
- 边界：只调尾链运动增益，不改刚度/阻尼/振幅；裙体独立弹簧仍缺；`surprised` 强度打磨已关闭，不混入本轮。

## 托盘「躺下睡会儿」（侧卧打盹，2026-12-22，v3.5.17-qban）

在 v3.5.14 坐姿打盹（selfSkel 折腿 + 双手放膝 + 缓动）基础上新增第二个睡姿入口，不改模型、不改引擎 DLL、不改低打扰/轻养成/表情逻辑：

- 菜单与状态：托盘/右键菜单在「打个盹」下新增「躺下睡会儿」（`ID_TRAY_LIE=1026`，日志 `Lie: requested from the tray`）；躺睡中该项显示「叫醒她（躺睡）」并勾选；从坐姿打盹直接点「躺下睡会儿」会先 `Nap: off reason=tray poseOut=clear`（v3.5.20 起日志原因为 `trayswitch`，仍为即时清姿），再进入躺睡（不卡死）；动作互斥/拖动/旋转/跳跃中以 `Lie: ignored (busy)` 拒绝。
- 姿态实现（只改壳 `hosts/win-shell/main.cpp` 绘制矩阵 + `shell_ui.cpp/.h` 菜单入口）：
  - 复用打盹计时（20 s）、闭眼、慢呼吸、Zzz 粒子、点击/拖动/托盘/轻养成提前唤醒与 0.36 s 入 / 0.28 s 出缓动；
  - 在渲染世界矩阵左乘内平面旋转与非等比平移：`lieBlend = smoothstep(napPoseBlend)`，`totalLean = napLean + (-85°) * lieBlend`，`hopX = -0.65 * lieBlend`、`hopY = ... - napDropY + 0.50 * lieBlend`；`napLying` 不随 `endNap` 立即清零，而是靠 `napPoseBlend` 缓出归零，退出不瞬弹；
  - 躺睡时 Zzz 改为在身体上方偏右生成（`zzX=0.35±0.07, zzY=1.30`），沿用 2D billboard 粒子；
  - 调试旋钮：`WHALE3D_LIE_ANGLE_DEG / _DX / _DY / _ZZ_X / _ZZ_Y`（默认即正式值 `-85 / -0.65 / 0.50 / 0.35 / 1.30`，仅作 A/B，不设即可）；`lieActive` 与 `napActive` 一并进入低打扰状态机。
- 实测证据：
  - `actions/nap_lie_450_sheet.png` / `actions/nap_lie_150_sheet.png`：450×660 与 150×220 从站立→旋转/平移入躺→闭眼 Zzz→缓出回站，全程不裁切；日志 `NapPose: lie target=1.00 dropBase=0.160 blendIn=0.36s blendOut=0.28s angle=-85.0 dx=-0.650 dy=0.500`、`Lie: on duration=3.2s face=blink`、`Nap: off reason=timer ... poseOut=blend`、`overrides cleared`；
  - `actions/lie_switch.log`：坐姿 1.5 s 后改点躺下，`Nap: off reason=tray ... poseOut=clear` → `NapPose: lie ...` → `Lie: on`，切姿无卡顿；
  - 真实鼠标点击唤醒（150×220，`actions/nap_lie_click.log`）：点中躺姿头部 `pick: joint=Head ... kind=head` → `Nap: off reason=click ... poseOut=blend`；命中掩码随姿态同步；
  - `_test_nap_realmouse.py` 真实菜单枚举已出现 `(9, '躺下睡会儿')`；`_release_e2e.py` 8 场景 `exit=0`；
  - 成品：壳 `3,768,568 B / 97B0E06F...`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 追加躺睡段后 130 帧 / 330×480 / 7.8 s / `2,808,556 B / 1901FA27AE3BB945B126FE4C4C6FAEDD02EFDF40D1487B2986C73474F2BC4FF1`。
- 边界：躺睡是「坐姿关节姿态 + 壳层 85° 整模倾斜/平移」的组合，不是独立动画 clip，没有翻身；v3.5.18 起另有枕头/小被子 2D billboard 叠加（见下节）；只验证 150×220 与 450×660；20 s 计时和唤醒仍沿用打盹逻辑；裙体独立弹簧仍缺。

## 躺睡枕头与小被子（v3.5.18-qban）

在 v3.5.17 躺睡姿态上补两层随姿态淡入淡出的 2D 道具，只改壳 `hosts/win-shell/{fx.h,main.cpp}`，不改模型 / `wg3d.dll` / 菜单 / 计时：

- 实现：`fx.h` 的 billboard 着色器新增 `Pillow`（椭圆软枕，浅蓝底 + 蓝色边圈）与 `Blanket`（椭圆小被子，蓝色主体 + 白色翻边 + 底部浅色被沿 + 轻微褶皱明暗）两种图元；枕头在模型**之前**绘制（被头部压住，只露出右侧枕角），小被子在模型**之后**、Zzz 粒子之前绘制（盖住腿与躯干左侧）。
- 联动：`fx.setLieProps(liePropBlend, ...)` 每帧按 `lieBlend = smoothstep(napPoseBlend)` 设置透明度，入躺淡入、缓出淡出、站立/坐姿/其他动作完全为 0；`screenRects` 在道具可见时把枕头与小被子包围盒加入窗口区域，避免 150×220 透明窗口把道具裁掉。
- 默认尺寸：枕头中心 `(0.65, 0.47)`、半宽高 `(0.25, 0.24)`；被子中心 `(-0.26, 0.50)`、半宽高 `(0.33, 0.245)`；调试旋钮 `WHALE3D_LIE_PILLOW_X/_Y/_W/_H` 与 `WHALE3D_LIE_BLANKET_X/_Y/_W/_H`。
- 实测证据：`actions/nap_lie_props_450_sheet.png` / `nap_lie_props_150_sheet.png`（站立→入躺→被枕+Zzz→缓出回站，450×660 与 150×220 均完整不裁切，退出后道具归零）；日志 `actions/nap_lie_props_450.log` / `nap_lie_props_150.log` 含 `Lie: on duration=4.6s face=blink`、`Nap: off reason=timer elapsed=4.6s poseOut=blend`、`overrides cleared`；真实鼠标点被子区域 `actions/nap_lie_props_click.log`：`Lie: on` → 点击 → `Nap: off reason=press elapsed=1.7s poseOut=clear`（可唤醒）；`_release_e2e.py` 8 场景 `exit=0`；演示 GIF 重录后 128 帧 / 330×480 / 7.8 s / `2,699,174 B / 2D0FDF11ABA7E88FB388E405B324ED266E11D51FB00682DCD8FA86ECCAB09FA1`；成品壳 `3,777,107 B / C21C4210F71CFAC5216C544E6923752ED08D456BD6EC88C616F9327A7E158135`。
- 边界：枕头/小被是屏幕朝向的 2D billboard 椭圆色块，不是 3D 布娃娃/蒙皮网格，不随呼吸起伏、不随视角透视变化；无翻身；在深色与浅色桌面上均为浅蓝/白配色；只在躺睡姿态显示。

## 躺睡点按缓出唤醒（v3.5.19-qban）

- **主矛盾**：v3.5.18 的被子/枕头会盖住身体，用户点被子区域时 `pickJoint` 常落空，代码落入 `dragging`→`endNap("press")` 的 `poseOut=clear` 路径，整个人和寝具瞬间弹回站姿。
- **修复（只改壳 `hosts/win-shell/main.cpp` 鼠标按下分支）**：左键按下时若 `napping && napLying`，直接置 `napWakeReason="click"; napWakeRequested=true;`，走与点头部相同的 0.28 s 缓出唤醒；拖拽仍可继续，移动窗口和唤醒不冲突；坐姿打盹逻辑不变。
- **实测证据**：450×660 真实鼠标点被子区域 `actions/nap_lie_wake_450_sheet.png`（0.00 s 躺睡 → 0.12 s 正在扶正、被子淡出 → 0.31 s 已站直、Zzz 消失 → 站立），日志 `actions/nap_lie_wake_450.log`：`Lie: requested from the tray` → `Lie: on duration=20.0s face=blink` → `Nap: off reason=click elapsed=2.3s poseOut=blend`（不再出现 `reason=press poseOut=clear`）；150×220 拖拽测试 `actions/nap_lie_drag.log`：按住被子拖 40 px → `Nap: off reason=click elapsed=1.6s poseOut=blend`，窗口位移 `(35, 0)`，进程存活；`_release_e2e.py` 8 场景 `exit=0`。
- **边界**：仅改唤醒缓出路径，不改姿态/道具/计时；瞬间长按拖拽仍以缓出姿态进行约 0.28 s。

## 打盹状态机过渡深挖与修复（v3.5.20-qban）

「深挖bug」对打盹/躺睡状态机做源码审计 + 真实窗口实测，锁定并修复 4 个同源过渡缺陷（只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp}`；不改模型、`wg3d.dll`、计时、表情权重、低打扰/轻养成逻辑）：

- **缺陷 1（实测）托盘唤醒硬切**：`endNap` 的 `smoothOut` 只认 `timer`/`click`，托盘「叫醒她 / 叫醒她（躺睡）」走 `reason=tray` 时直接 `napPoseBlend=0` + 立即清 override，日志 `poseOut=clear`；450×660 抓帧 `bug_traywake_450_sheet.png` 第 2 帧（约 40 ms 抓取）已整个人直立、被枕完全消失，与 v3.5.19 点按 0.28 s 缓出不一致。
- **缺陷 2（代码层风险，已实测拦截）残余 blend 复用**：平滑唤醒后的 0.28 s 内若再点「打个盹 / 躺下睡会儿」，旧逻辑会用残余 `napPoseBlend` 直接起步、同时立刻改 `napLying`，姿态/被枕会跳变。现 `napPoseBlend > 0` 时拒绝新打盹/躺睡，日志 `Nap: ignored (waking)` / `Lie: ignored (waking)`，约 0.28 s 归零后可正常进入（`nap_guard_wake_450_sheet.png`：躺睡→叫醒→立即请求被忽略→0.5 s 后直立→再次请求正常坐姿打盹）。
- **缺陷 3（实测）菜单双勾**：核心在躺睡时 `napActive` 与 `lieActive` 同时为 true（`NapOn` 与 `Lie` 共用一套计时状态），旧 `napChecked = napActive || lieActive` 导致「叫醒她」与「叫醒她（躺睡）」同时打勾。现菜单用 `sitActive = napRaw && !lieActive`：躺睡时「打个盹」未勾选且灰色，仅「叫醒她（躺睡）」勾选；真实菜单 `GetMenuState` 枚举（`nap_menu_checks.log`）：`S6 lie menu: [('打个盹','unchecked','grayed'),('叫醒她（躺睡）','checked','enabled')]`，坐姿为 `('叫醒她','checked','enabled') + ('躺下睡会儿','unchecked','enabled')`，空闲/唤醒后均恢复「打个盹 + 躺下睡会儿」未勾选。
- **缺陷 4（实测）照顾动作唤醒硬切**：躺睡时点「喂小鱼干」旧走 `reason=care poseOut=clear` 瞬起；现 `care` 纳入缓出，`nap_lie_care_450_sheet.png` 可见 0.08 s 时半起身、被枕半透明淡出、心形粒子与笑脸正常，日志 `Nap: off reason=care elapsed=1.6s poseOut=blend` → `Care: feed ok...`。
- **修复细节**：
  - `endNap` 平滑原因集合扩为 `timer / click / tray / care`；坐姿→躺睡直接切换改用独立 `reason=trayswitch` 仍即时清姿（否则会以坐姿 blend 直接乘 -85° 造成跳变）；
  - 鼠标左键按下时只要 `napping` 就置 `napWakeReason="click"; napWakeRequested=true`（不再限 `napLying`），坐姿/躺睡任意点按（含点到被子/枕头）都走 0.28 s 缓出，拖拽照常；
  - 转圈/跳跃/`trayswitch` 仍即时清姿（动作本身需要直立基准）。
- **实测证据（最终壳 `CDAB2FEB...`，450×660 干净背景）**：
  - 躺睡托盘唤醒 `actions/nap_traywake_lie_450_sheet.png` + `.log`：`Lie: on` → `Nap: off reason=tray elapsed=1.9s poseOut=blend` → `overrides cleared`；联系表 40 ms 帧为半起身中间态、被枕半透明；
  - 坐姿托盘唤醒 `actions/nap_traywake_sit_450_sheet.png` + `.log`：`Nap: off reason=tray elapsed=1.9s poseOut=blend`，联系表可见坐→半站→站；
  - 坐→躺切换 `actions/nap_switch_lie_450_sheet.png` + `.log`：`Nap: off reason=trayswitch elapsed=1.9s poseOut=clear` → `NapPose: lie ...` → `Lie: on`；
  - 真实菜单双勾修复 `actions/nap_menu_checks.log` + `_sheet.png`（真实鼠标点「躺下睡会儿」→ 菜单枚举 → 真实点「叫醒她（躺睡）」→ `Nap: off reason=tray ... poseOut=blend`）；
  - 回归：`_release_e2e.py` 8 场景 `exit=0`；`_test_nap_blend.py`（timer 仍 blend）、`_test_nap_click_wake.py`（真实点头部 `reason=click poseOut=blend`）、`_test_nap_busy.py`（spin/jump 仍 `poseOut=clear` 并正常转/跳）全部通过；`_test_nap_drag_wake.py` 仍 `reason=click poseOut=blend`（脚本收尾 `close_proc` 旧 KeyError 与程序无关，无残留进程）。
- **边界**：只治理打盹/躺睡的唤醒与切换过渡，不改 20 s 计时、不改坐/躺几何参数；被枕仍是 2D billboard；坐→躺直接切换仍经过一次直立基准（`trayswitch clear`），不是布料式连滑；`surprised` 强度、低打扰规则等不混入本轮。

## 低打扰暂停与显式主动作边界修复（v3.5.21-qban）

「深挖bug」第二轮沿低打扰/打盹状态机边界实测，确认并修复 3 个衔接缺陷（只改壳 `hosts/win-shell/main.cpp`，24 增 10 删；不改模型、`wg3d.dll`、计时、菜单 ID、低打扰判定与轻养成）：

- **缺陷 1（实测）免打扰/输入/全屏暂停时漫步动画冻在步行态**：旧循环 `if (!quietNow && !napping) wander.step(...)` 在暂停时跳过整个 `step`，窗口虽停住，`gait` 与 `setClipBlend(1.0)` 却留在 1.0，原地继续迈步；暂停结束瞬间又直接满步速走动。现 `WanderState::step` 增加 `paused` 参数：暂停时窗口不动，步态权重按原 6/s 速率回落到 0 并释放 override，解除后重新爬升；日志新增 `wander: paused=1/0 enabled=1`，`wander: gait=...` 仍可核对。证据 `actions/bug_wander_dnd_sheet.png`（修复前 DND 帧仍迈步）vs `actions/wander_dnd_final_sheet.png`（修复后 DND 帧为待机站姿、解除后恢复行走），日志 `bug_wander_dnd.log` / `wander_dnd_final.log`：窗口 x 在 DND 期间 `1518→1518` 冻结、解除后 `1398→1340` 恢复；修复前 DND 期间无任何 gait 递减日志，修复后 `wander: paused=1` → `gait=0.82→0.05`，解除后 `paused=0` → `gait=0.18→0.95`。
- **缺陷 2（实测）打盹时托盘「空投下来」继续睡着坠落**：旧逻辑 `dropIn.step` 不检查 `napping`，实测坐姿打盹时投递 1015：窗口被抬到屏外再落下，期间 `Nap: on` 未结束、仍闭眼带 Zzz 睡着；现 `dropIn.step` 前拦截 `napping && dropIn.flag && !dragging` → `endNap("drop")`（`poseOut=clear` 即时直立基准），日志 `Nap: off reason=drop ... poseOut=clear` 后紧接 `drop: from ... / landed ...`。证据 `actions/bug_nap_explicit_sheet.png`（修复前坠落中/落地仍是坐姿睡眠 + Zzz）vs `actions/nap_explicit_final_sheet.png`（修复后落地为直立睁眼站姿、无 Zzz），日志 `bug_nap_explicit.log` / `nap_explicit_final.log`。
- **缺陷 3（实测）打盹时托盘「打个招呼」只冒爱心不挥手**：旧 `trayGreet` 直接设 `waveUntil`，但打盹的坐/躺姿态 override 覆盖双臂，实测躺睡点 1016 出现 `Wave: triggered by tray greet` + `Wave: chain RightArm ready`，抓帧却无手臂动作，只飘一颗爱心、人物仍闭眼躺睡。现 `trayGreet` 处理时若 `napping` 先 `endNap("greet")`，并把 `greet` 纳入 0.28 s 缓出集合，随后立即挥手 + 爱心。证据同上前缀联系表：修复前 0.35 s / 0.85 s 帧仍躺睡带 Zzz 无挥手；修复后帧已站起睁眼、右臂抬挥、爱心出现，日志 `Nap: off reason=greet elapsed=1.1s poseOut=blend` → `Wave: triggered by tray greet` → `NapPose: self joint overrides cleared`。
- **回归**：`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 更新）；`_test_wander_dnd.py`、`_test_nap_explicit.py` 正反证据如上。
- **边界**：只修暂停时步态与打盹对「空投 / 打个招呼」两个显式托盘动作的衔接；不改 DND 菜单旧文案（旧名保留、实际不隐藏窗口，见低打扰规则小节），不改全屏/输入检测器、不改 20 s 计时与姿态/道具；`surprised` 强度仍登记为后续表现打磨。

## 启动问好打盹边界与轻养成文档校准（v3.5.22-qban）

「深挖bug」沿 v3.5.21 的「显式动作 × 打盹」边界继续排查，发现自动问好路径漏了同一类守卫，并顺手校准轻养成文档与实现不一致的表格：

- **缺陷（实测）启动自动问好撞上打盹只冒爱心不挥手**：`greetPending` 在启动约 4 秒后触发，旧条件只检查输入/全屏/免打扰，没有检查 `napping`。实测脚本 `_test_greet_nap.py`：启动后 1.5 秒投递 1025 打盹，日志先 `Nap: on duration=30.0s face=blink`，到 4 秒仍出现 `Wave: triggered by greeting` / `Wave: chain RightArm ready`，但抓帧 `actions/bug_greet_nap_sheet.png` 显示人物闭眼坐睡带 Zzz，只有第 4 帧飘出一颗爱心、右臂未抬起——与 v3.5.21 修掉的托盘打招呼问题同源，只是入口从显式托盘变成自动问好。
- **修复**：`main.cpp` 启动问好判断拆成先检查 `napping`：若已打盹/躺睡，则取消本次自动问好并写日志 `Wave: greeting skipped (sleeping)`，不生成爱心、不安装挥手 IK、不强行唤醒；未睡眠时仍走原有的输入/全屏/免打扰条件，正常挥手+爱心。只改 `hosts/win-shell/main.cpp`（17 增 6 删），不改模型、`wg3d.dll`、计时、菜单 ID、低打扰判定与 `pet_care.h`。
- **正反实测**：
  - 修复前 `actions/bug_greet_nap.log` / `bug_greet_nap_sheet.png`：`Nap: on` 期间 `Wave: triggered by greeting`，抓帧为闭眼坐睡带 Zzz + 爱心、无挥手；
  - 修复后 `actions/greet_nap_fixed.log` / `greet_nap_fixed_sheet.png`：同样 1.5 秒打盹，6 帧保持闭眼坐睡、无爱心、无挥手，日志只有 `Wave: greeting skipped (sleeping)`；
  - 正向对照 `actions/greet_normal_fixed.log` / `greet_normal_fixed_sheet.png`：不打盹启动仍 `Wave: triggered by greeting` → `Wave: chain RightArm ready`，抓帧可见右臂抬起 + 爱心；
  - 回归：`_test_nap_explicit.py nap_explicit_v3522` 仍通过（打盹→空投 `Nap: off reason=drop poseOut=clear`；躺睡→打招呼 `Nap: off reason=greet poseOut=blend` + 挥手）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 已更新）。
- **文档校准（轻养成表格）**：`pet_care.h` 实际实现与 `Q版说明.md` 旧表不一致——旧表写洗澡心情 +5、玩球心情 +12/清洁 -4/亲密度 +3、打工清洁 -6/心情 -3/亲密度 +1，且未列精力/经验；实现一直是喂食精力 +2/经验 +6，洗澡心情 +4/精力 +4/经验 +4，玩球心情 +15/清洁 -2/精力 -10/亲密度 +2/经验 +8，打工清洁 -4/心情 -2/精力 -12/经验 +10 且不加亲密度。本轮只按实现修正说明表格与每分钟衰减说明，**不改 `pet_care.h` 数值、不给打工补亲密度**，避免悄悄改玩法；玩球/打工门槛（精力 ≥ 8 / 饱食 ≥ 15 且精力 ≥ 15）也一并写明。
- **边界**：本轮只处理启动自动问好与打盹的重叠及文档失实；`surprised` 强度、全屏/输入/免打扰判定、打盹计时与姿态参数均不动；托盘双击隐藏态、DropIn 顶部边缘等仍未实测，不列为已修。

## 空投坠落途中打盹边界与轻养成满值文案校准（v3.5.23-qban）

「深挖bug」继续沿「显式托盘动作 × 空投坠落」衔接排查：v3.5.21 修的是“先打盹再空投”，本轮发现反向顺序“空投刚发出、角色还在半空时请求打盹/躺睡”没有守卫。

- **缺陷（实测）空投途中打盹，角色坐在半空睡着并带着 Zzz 落地**：旧 `trayNap` / `trayLie` 的 busy 条件只含 `dragging || spinStart >= 0 || jumpStart >= 0 || !careFace.empty()`，不含 `dropIn`。脚本 `_test_nap_during_drop.py`（修复前 tag `bug_nap_during_drop`）：450×660 启动 1.5 秒后先投递 1015「空投下来」，0.20 秒时窗口 y=-576 仍在半空，再投递 1025「打个盹」；日志出现 `Nap: on duration=30.0s face=blink` 与 `NapPose ... applied=4/4`，随后 `drop: landed at y=390 impact=2297 px/s`；抓帧 `actions/bug_nap_during_drop_sheet.png` 显示角色在半空与落地后都是闭眼坐睡带 Zzz（第 2 帧因窗口部分出屏幕发黑，后 3 帧清晰）。
- **修复**：`hosts/win-shell/main.cpp` 的 `trayNap` 与 `trayLie` busy 条件追加 `dropIn.active || dropIn.flag.load()`；坠落途中请求会被拒绝并写日志 `Nap: ignored (busy)` / `Lie: ignored (busy)`，落地后仍可正常打盹/躺睡。只改 `hosts/win-shell/main.cpp`（8 增 2 删），不改模型、`wg3d.dll`、计时、菜单 ID、低打扰判定、`pet_care.h`。
- **正反实测**：
  - 修复后 `actions/nap_during_drop_fixed.log` / `nap_during_drop_fixed_sheet.png`：同一时序投递 1015→1025→1026，日志只有 `Nap: ignored (busy)`、`Lie: ignored (busy)`，没有 `Nap: on`；随后 `drop: landed at y=390 impact=2297 px/s`、`drop: squash impulse=1.00 fx=on`；抓帧后 3 帧均为直立睁眼落地站姿（第 2 帧因窗口出画布区域发黑，属抓帧工具限制）；
  - 正向回归：`_test_nap_explicit.py nap_explicit_v3523` 仍通过（先打盹再空投 `Nap: off reason=drop poseOut=clear` 后直立落地；空投落地后躺睡 `Lie: on`，托盘打招呼 `Nap: off reason=greet poseOut=blend` → 挥手）；`_test_greet_nap.py greet_nap_v3523` 仍 `Wave: greeting skipped (sleeping)`；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 已更新）。
- **文档校准（轻养成满值文案）**：`_probe_care_full.py` 预置五维全 100 后实测喂食两次 + 洗澡一次仍成功扣币（金币 100→85，经验与亲密度按表累加），说明旧文案“属性已满会给出明确提示”与实现不符。实现上喂食/洗澡除主属性外还给心情/精力/亲密度/经验，满值时仍可互动并非纯浪费；本轮只把说明改为“主属性已满仍可互动并按需扣币、不给满值拒绝”，不改 `pet_care.h` 数值与拒绝逻辑。
- **边界**：本轮只处理“坠落途中请求打盹/躺睡”的重叠与满值文案失实；`surprised` 强度、全屏/输入/免打扰判定、打盹计时与姿态参数均不动；托盘双击隐藏态、DropIn 顶部边缘、设置模态打开时托盘退出的立即性仍未实测/未修，不列为已修。

## 打盹时被失败照顾/换性格无意义唤醒（v3.5.24-qban）

「深挖bug」沿「打盹 × 照顾命令」链路审计：旧代码只要 `careCmd` 非 0 就无条件 `napWakeRequested=true`（`reason=care`），在 `PetCare::apply` 之前就把打盹标成唤醒，导致被拒绝的动作和「换个性格」也会把睡着的角色叫起来。

- **缺陷（实测）**：脚本 `_probe_nap_care_reject.py`（修复前 tag `bug_nap_care_reject`，预置 `lastPlay=now` 使陪玩处于冷却）：
  - 打盹中投递 1019「陪她玩球」→ 日志 `Nap: off reason=care elapsed=2.0s poseOut=blend` 先于 `Care: play rejected: cooldown=13.2s`，抓帧 `actions/bug_nap_care_reject_sheet.png` 第 2 帧已直立睁眼，虽然动作并未执行；
  - 重新打盹后投递 1021「换个性格」→ `Nap: off reason=care elapsed=1.3s poseOut=blend` 后 `Care: personality ok: 黏人精 (id=1)`，角色同样被无意义叫醒；
  - 正向对照 1017「喂小鱼干」仍应唤醒并冒爱心/微笑。
- **修复**：`hosts/win-shell/main.cpp` 删除“`careCmd` 非 0 即请求唤醒”的预判块，改为在 `careCmd` 处理块里先 `care.apply(cmd)`，仅当 `cr.ok && napping && cmd != PetCare::kCyclePersonality` 时调用 `endNap("care")`；被拒绝的请求与换性格不再改变打盹/躺睡状态。9 增 4 删，不改 `pet_care.h` 数值/拒绝规则、模型、`wg3d.dll`、计时、菜单 ID、低打扰判定。
- **正反实测**：
  - 修复后 `actions/nap_care_reject_fixed2.log` / `nap_care_reject_fixed2_sheet.png`：打盹中 1019 → 仅 `Care: play rejected: cooldown=14.8s`，无 `Nap: off`，抓帧仍闭眼坐睡带 Zzz；再投 1021 → 仅 `Care: personality ok: 黏人精 (id=1)`，仍无 `Nap: off`、仍坐睡；随后 1017 → `Care: feed ok ...` → `Nap: off reason=care elapsed=1.3s poseOut=blend`，抓帧 0.15 s / 0.55 s 为起身睁眼 + 爱心 + 笑脸。
  - 回归：`_test_nap_explicit.py nap_explicit_v3524` 仍通过（打盹→空投 `reason=drop poseOut=clear` 直立落地；落地后躺睡 `Lie: on`；躺睡→打招呼 `reason=greet poseOut=blend` + 挥手）；`_test_greet_nap.py greet_nap_v3524` 仍 `Wave: greeting skipped (sleeping)`；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 已更新，日志 `actions/release_e2e_v3524.txt`）。
- **边界**：本轮只修“打盹/躺睡时照顾命令的唤醒条件”；成功喂食/洗澡/玩球/打工的缓出唤醒行为保持（现日志顺序为 `Care: ... ok` → `Nap: off reason=care ...`）；满值仍可互动、被拒绝不唤醒；`surprised` 强度、低打扰、计时与姿态参数未动；托盘双击隐藏态、DropIn 顶部边缘、设置模态打开时托盘退出立即性仍未实测/未修。

## 启动问好在低打扰解除后滞后补发（v3.5.25-qban）

「深挖bug」沿「启动问好 × 低打扰」链路审计：`greetPending` 只有在 napping 时才被清掉，被免打扰/输入/全屏抑制时保持挂起，条件解除后会补发启动问好。

- **缺陷（实测）**：脚本 `_probe_greet_dnd.py`（修复前 tag `bug_greet_dnd`，预置 `dnd=1`，`WHALE3D_MULTI_INSTANCE=0` + `WHALE3D_GREET=1` + `WHALE3D_LOWDISTURB=0`）：
  - 免打扰开启启动，等到 6.5 秒：没有 `Wave: triggered by greeting`，也没有任何“已跳过”日志（正确保持静默，但 `greetPending` 仍挂起）；
  - 投递 1022 关闭免打扰后 0.8 秒：日志立即出现 `Wave: triggered by greeting`、`Wave: chain RightArm ready`，抓帧 `actions/bug_greet_dnd_sheet.png` 第 2 帧冒出爱心、角色开始挥手——启动 7 秒后才突然补发“启动问好”。
  - 代码同样覆盖 typing / fullscreen 分支：任何在 4 秒触发点被低打扰抑制的情况都会留下挂起的问候。
- **修复**：`hosts/win-shell/main.cpp` 启动问好块改为到点必清 `greetPending=false`：已打盹 → `Wave: greeting skipped (sleeping)`；低打扰（DND / typing / fullscreen）→ `Wave: greeting skipped (low-disturb dnd=%d typing=%d fullscreen=%d)`；否则照常爱心+挥手 `Wave: triggered by greeting`。12 增 3 删，不改低打扰判定/走位/计时/模型/`wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/greet_dnd_fixed.log` / `greet_dnd_fixed_sheet.png`：DND 开启到 6.5 秒日志含 `Wave: greeting skipped (low-disturb dnd=1 typing=0 fullscreen=0)`，无 `Wave: triggered`；投递 1022 关闭 DND 后 0.8 s / 1.8 s 仍无 `Wave: triggered`、无爱心/挥手（3 帧均站立待机）。
  - 正向对照 `_test_greet_normal.py greet_normal_v3525`：普通桌面启动仍在 4 秒触发 `Wave: triggered by greeting` → `Wave: chain RightArm ready`，抓帧正常挥手+爱心。
  - 回归：`_test_greet_nap.py greet_nap_v3525` 仍 `Wave: greeting skipped (sleeping)`；`_test_nap_explicit.py nap_explicit_v3525` 通过（`reason=drop poseOut=clear` 落地、`Lie: on`、`reason=greet poseOut=blend` + 挥手）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3525.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只把“启动问好”明确为 4 秒处一次性事件：被低打扰抑制时取消并留日志，不再延后补发；环境微动作/漫步/注视的低打扰暂停逻辑、托盘显式「打个招呼」、打盹计时、模型与 `wg3d.dll` 均未动；托盘双击隐藏态、DropIn 顶部边缘、设置模态打开时托盘退出立即性仍未实测/未修。

## 全屏自动隐藏期间托盘显示/隐藏切换污染可见性（v3.5.26-qban）

「深挖bug」沿「全屏自动隐藏 × 托盘显示/隐藏」链路审计：`applyVisibility()` 的有效可见性为 `visible_ && !autoHidden_`，但全屏自动隐藏只置 `autoHidden_=true`，`visible_` 仍为 true；托盘单击和菜单 `ID_TRAY_SHOW` 却按 `!visible_` 切换，结果在全屏隐藏期间点一下托盘会把用户偏好 `visible_` 改成 false，退出全屏后桌宠不再恢复；同时菜单还错显示“隐藏窗口”。

- **缺陷（实测）**：探针 `_probe_fullscreen_tray_show.py`（修复前 tag `bug_fullscreen_tray`）：用真实鼠标点击全屏 Tk 背景布抢到前台，窗口标题 `backdrop`，日志出现 `LowDisturb: fullscreen=1 class=TkTopLevel pid=...`，此时 `visible_during_fs=False`（正常自动隐藏）；在全屏期间投递托盘显示/隐藏命令 `1001`，随后关闭背景布出现 `LowDisturb: fullscreen=0`，但 `visible_after_exit_fs=False`——桌宠退出全屏后仍隐藏，必须再点一次托盘“显示窗口”才出现；修复前日志顺序为 `LowDisturb: fullscreen=1` → `LowDisturb: fullscreen=0`，普通隐藏/显示切换本身有效。
- **修复**：`hosts/win-shell/shell_ui.cpp` 三处最小改动：托盘单击 `WM_LBUTTONUP` 与菜单命令 `ID_TRAY_SHOW` 统一改为 `setWindowVisible(autoHidden_ ? true : !visible_)`（全屏自动隐藏期间托盘操作视为“退出全屏后显示”，不把 `visible_` 改成 false）；`showTrayMenu()` 的菜单文案改按有效可见性 `shown = visible_ && !autoHidden_` 判断，全屏隐藏时显示“显示窗口”；`setWindowVisible()` 增加 `Tray visibility: visible=%d autoHidden=%d` 日志便于取证。仅改可见性状态机，不动全屏检测、自动隐藏判定、免打扰、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/fullscreen_tray_fixed2.log`：同探针输出 `fullscreen_log=True visible_during_fs=False` → 全屏期间 `1001` 记 `Tray visibility: visible=1 autoHidden=1` → 退出全屏 `LowDisturb: fullscreen=0` → `visible_after_exit_fs=True`（桌宠自动恢复可见）；随后普通状态 `1001` 记 `Tray visibility: visible=0 autoHidden=0` 隐藏、再 `1001` 记 `visible=1 autoHidden=0` 显示，普通显隐切换回归正常。
  - 回归：`_release_e2e.py` 用发布目录 exe 跑 8 场景全部 `exit=0`（`actions/release_e2e_v3526.txt`，`actions_release/summary.json` 更新）。
- **边界**：托盘双击隐藏态、设置模态打开时托盘退出立即性、DropIn 顶部边缘仍未修/未测；本轮不改全屏自动隐藏策略，也不改免打扰开关与启动问好逻辑。

## 空投坠落期间自动漫步仍在走位并保持行走步态（v3.5.27-qban）

「深挖bug」沿「空投下来 × 自动漫步（让她走走）」链路审计：`WanderState::step` 在自动漫步开启时每帧读取窗口位置并横向推进，但主循环只把 `dragging`、低打扰与打盹传给 `paused`，没有把空投 `dropIn` 算作暂停条件；结果空投把窗口传送到屏幕上方并纵向坠落时，漫步仍每帧改 x，与 `DropInState` 抢窗口位置，同时步态权重保持 1.0，角色在坠落途中摆腿走路。

- **缺陷（实测）**：探针 `_probe_drop_wander.py`（修复前 tag `bug_drop_wander`，`WHALE3D_WANDER=1` + `WHALE3D_WANDER_TRACE=1` + `WHALE3D_DROPIN_TRACE=1`，投递 `1015` 触发空投）：`drop: from y=-620 to y=390 (1010 px)` 到 `drop: landed at y=390 impact=2297 px/s` 之间共 51 行坠落日志，其中 `wander: x=` 25 行、`drop: y=` 24 行交替出现，`wander: x=1329/1328/1331` 与空投固定 x=1332 每帧互相覆盖；期间没有任何 `wander: gait` 下降记录（步态权重维持 1.0），抓帧 `actions/bug_drop_wander_sheet.png` 坠落段可见迈步姿态。
- **修复**：`hosts/win-shell/main.cpp` 三处：① `wander.step(...)` 的 `paused` 参数加入 `dropIn.active || dropIn.flag.load()`，空投请求当帧到落地整段暂停漫步（与打盹/低打扰一致），并让步态按原有逻辑淡出；② 环境微动作 `busy` 条件补上 `dropIn.active`（原来只查 `dropIn.flag.load()`，已消费标记后坠落中仍可能触发 glance/smile）；③ 不改 `DropInState` 本身、不改正 x/落地位置、不改漫步速度与步态参数、不改模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/drop_wander_fixed.log`：投递 1015 后立即 `wander: paused=1 enabled=1`，坠落段 `wander: gait` 从 `0.82 → 0.67 → 0.55 → 0.45 → 0.27 → 0.22 → 0.15 → 0.05` 淡出；`drop: from` 到 `drop: landed at y=390 impact=2253 px/s` 之间 `wander: x=` 0 行、`drop: y=` 24 行，窗口采样 x 全程固定 1358 无线程争抢；落地后 `wander: paused=0 enabled=1`，`wander: x=` 恢复推进、`wander: gait` `0.18 → 0.33 → 0.45 → 0.55 → 0.70 → 0.75` 重新淡入；抓帧 `actions/drop_wander_fixed_sheet.png` 显示坠落段双腿收直、落地后恢复行走。
  - 回归：`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3527.txt`，`actions_release/summary.json` 更新）；`_test_nap_during_drop.py nap_during_drop_v3527` 仍为 `Nap: ignored (busy)` / `Lie: ignored (busy)` 后正常落地。
- **边界**：本轮只让空投期间暂停自动漫步与环境微动作；空投本身重力/落点/挤压粒子、漫步启用状态与速度、低打扰判定、模型与 `wg3d.dll` 未动；顶部边缘空投无坠落空间（立即落地）仍为已知限制，托盘双击隐藏态瞬隐瞬显仍为已知限制。

## 自动漫步期间「转个圈 / 蹦一下」不再原地而是边滑边转跳（v3.5.28-qban）

「深挖bug」继续沿「自动漫步（让她走走）× 显式主动作」链路审计：v3.5.27 只把空投纳入漫步暂停条件；托盘「转个圈」（1.25 秒原地 360°）与「蹦一下」（0.78 秒原地跳）仍不在 `paused` 条件里，自动漫步开启时点这两个主动作，窗口会继续按 88 px/s 横向滑走，角色一边转圈/起跳一边平移，且步态权重维持 1.0。

- **缺陷（实测）**：探针 `_probe_spin_wander.py`（修复前 tag `bug_spin_wander`，`WHALE3D_WANDER=1` + `WHALE3D_WANDER_TRACE=1`，450×660）：
  - 点「转个圈」（1023）前窗口 `(1407,390)`；转圈段采样 x 从 `1398 → 1260` 持续左移（约 132 px），`Spin: start` 到 `Spin: done` 之间 38 行日志含 36 行 `wander: x=`、`wander: gait` 0 行，无 `wander: paused` 日志。
  - 点「蹦一下」（1024）前窗口 `(1174,390)`；跳跃段采样 x 从 `1165 → 1079` 持续左移（约 80 px），`Jump: start` 到 `Jump: done` 之间 25 行含 23 行 `wander: x=`、`wander: gait` 0 行。
  - 抓帧 `actions/bug_spin_wander_sheet.png` 与修复后对照可见主动作期间窗口位置漂移。
- **修复**：`hosts/win-shell/main.cpp` 的 `wander.step(...)` 暂停条件追加 `spinStart >= 0.0f || jumpStart >= 0.0f`（与 v3.5.27 的 `dropIn.active || dropIn.flag.load()` 同一处），主动作整段暂停自动漫步并让步态按原有逻辑淡出，结束后自动恢复；不改旋转/跳跃曲线、速度/步态参数、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/spin_wander_fixed.log`：点「转个圈」后进入 `wander: paused=1 enabled=1`，转圈段窗口 x 采样全程固定 `1424`（0.08–1.61 s），`Spin: start` 到 `Spin: done` 之间 13 行含 `wander: x=` 0 行、`wander: gait` 8 行（淡出），结束后 `wander: paused=0 enabled=1` 恢复移动（1.88 s 采样 x=1402）。
  - 点「蹦一下」后再次 `wander: paused=1`，跳跃段窗口 x 采样全程固定 `1351`（0.08–0.68 s），`Jump: start` 到 `Jump: done` 之间 12 行含 `wander: x=` 0 行、`wander: gait` 8 行，结束后恢复（0.93 s 起 x 继续左移）。
  - 抓帧 `actions/spin_wander_fixed_sheet.png`：转圈→跳跃→恢复行走；回归 `_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3528.txt`，`actions_release/summary.json` 更新）；`_probe_drop_wander.py drop_wander_v3528` 仍无坠落段 `wander: x=`、x 全程固定 1335。
- **边界**：本轮只让转圈/跳跃期间暂停自动漫步；空投/打盹/低打扰暂停逻辑、旋转/跳跃位移曲线与命中掩码、模型与 `wg3d.dll` 未动；旋转中再次点转圈仍会从头开始（未改）、空投期间点转圈/跳跃仍允许叠加（未改）；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 打盹/躺睡时仍被鼠标吸引转头（v3.5.29-qban）

「深挖bug」转到睡眠表现审计：v3.5.20–v3.5.24 修的是打盹/躺睡的状态机衔接，但 3D 注视链路的「是否允许跟鼠标转头」只判断了 `inside && !dragging && !quietNow`，没有排除睡眠中的 `napping`（坐姿打盹与躺睡共用）。结果角色闭眼睡着时，鼠标移到窗口内仍会把头转向鼠标；残留的环境注视也在睡眠中继续生效。

- **缺陷（实测）**：探针 `_probe_nap_gaze.py`（修复前 tag `bug_nap_gaze`，450×660，`WHALE3D_NAP_SECONDS=30`、`WHALE3D_GAZE_TRACE=1`、`WHALE3D_LOOKAT_TRACE=1`）：
  - 清醒时鼠标移入：`gaze: ... at=0.55`、`look: active=1 weight=0.55`，头部有倾斜，作为正向对照。
  - 打盹后鼠标移开，`gaze: ... at=0.00`、`look: active=0 weight=0.00`；再把鼠标移到窗口内，日志仍 `gaze: ... rel=(0.66,0.85) at=0.49→0.55`、`look: active=1 weight=0.55 ... axis=(0.16,0.28,0.95)`；换到另一侧 `axis=(-0.32,0.18,0.93)`。抓帧 `actions/bug_nap_gaze_sheet.png` 第 5/6 格可见睡眠中头部随鼠标左右偏转。
- **修复**：`hosts/win-shell/main.cpp` 注视目标权重两处增加 `!napping`：窗口内跟随 `(inside && !dragging && !quietNow && !napping)`；环境注视 `(!quietNow && !inside && !dragging && !napping && t < ambientLookUntil)`。仅改 6 行（备份 `build\qban_v1\_backup_shell_pre_napgaze.cpp`），不改睡眠姿态、计时、唤醒、粒子、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/nap_gaze_fixed.log`：打盹后鼠标移入/换侧 `gaze at=0.00`、`look: active=0 weight=0.00`，头部保持睡眠正姿；点托盘唤醒后鼠标在窗口内恢复 `gaze at=0.55`、`look: active=1 weight=0.55`。抓帧 `actions/nap_gaze_fixed_sheet.png`：清醒跟手→打盹全程不跟→唤醒后恢复跟手。
  - 躺睡同链路实测 `_probe_lie_gaze.py lie_gaze_fixed`：`Lie: on` 后鼠标移入 `at=0.00`、`look: active=0 weight=0.00`；唤醒后恢复 `at=0.55`、`look: active=1 weight=0.55`。抓帧 `actions/lie_gaze_fixed_sheet.png`。
  - 说明：进入睡眠最初约 0.3 s 内原有注视权重按既有 6/s 指数曲线淡出（修复后 `nap` 刚入姿态瞬时 `look weight=0.16`，`lie` 为 `0.07`，随后归零），不是新状态残留。
  - 回归：`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3529.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只关闭睡眠中的鼠标/环境注视（包括头 3D LookAt 与注视权重）；清醒时的跟随、情绪包自带 gaze 优先级、睡眠姿态/缓动/唤醒/照顾边界、低打扰判定、模型与 `wg3d.dll` 均未动；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 转圈进行中再次点「转个圈」会瞬间回正并重播下蹲（v3.5.30-qban）

「深挖bug」继续审计托盘主动作的重复触发一致性：v3.5.28 的已知限制里登记了“旋转中再次点转圈会从头开始”；对照「蹦一下」会拒绝重复请求，转圈这边只检查了 `jumpStart`，没有检查 `spinStart`。旋转中点第二次「转个圈」会把 `spinStart` 重置为当前时间，`u` 从旋转中段跳回 0，`spinYaw` 瞬间从约 160° 回到 0°（角色面朝正前），同时重新播放起手 0.16 段的下蹲挤压，并顺延整段时长。

- **缺陷（实测）**：`_probe_spin_repeat.py bug_spin_repeat`（450×660，`WHALE3D_SPIN_TRACE=1`；第一次 1023 后 0.45 s 再发一次 1023）：
  - 日志出现两次 `Spin: start duration=1.25s nodes=30 self_path=1`；第二次 start 后首条 trace 为 `u=0.08 angle=6.5 hop=0.000 sx=1.055 sy=0.925`（回正 + 下蹲），随后才继续 `u=0.24→0.89`，只出现一次 `Spin: done`。
  - 抓帧 `actions/bug_spin_repeat_sheet.png`：第 2 格已转到斜侧，第二击后 80 ms 第 3 格直接正对镜头，随后重新斜转/转身。
- **修复**：`hosts/win-shell/main.cpp` 的 `traySpin` busy 条件由 `jumpStart >= 0.0f` 改为 `spinStart >= 0.0f || jumpStart >= 0.0f`，旋转中重复请求记 `Spin: ignored (busy)` 并等当前旋转自然结束（与「蹦一下」一致；1.25 s 后再次点仍可正常开始）。仅 1 行条件 + 3 行注释（备份 `build\qban_v1\_backup_shell_pre_spinrepeat.cpp`），不改旋转角度/挤压曲线、粒子、命中掩码、漫步暂停、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `spin_repeat_final`：第二次 1023 记 `Spin: ignored (busy)`；trace 连续 `u=0.32 angle=87.0 → u=0.48 angle=169.2 → u=0.64 angle=253.6 → u=0.80 angle=322.6 → u=0.96 angle=358.3`，无回 0 跳变；单次 `Spin: done elapsed=1.27s`（首条 trace 延迟，计时按日志）；之后再次发 1023 正常 `Spin: start` 并在 1.27 s 后 `Spin: done`。
  - 抓帧 `actions/spin_repeat_final_sheet.png`：正面→斜侧→背面→斜侧→正面，第二击后 80 ms 继续转身而非回正；结束后再点可再转一圈。
  - 回归：`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3530.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只让旋转中重复点「转个圈」被拒绝（与「蹦一下」对齐）；不延长/叠加旋转、不改旋转与挤压曲线、粒子、命中掩码、漫步暂停、模型与 `wg3d.dll`；空投期间点转圈/跳跃仍允许叠加（未改）；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 照顾/环境表情窗口内点打盹/躺睡被误判忙（v3.5.31-qban）

「深挖bug」审计托盘打盹/躺睡的可用性：`trayNap`/`trayLie` 的 busy 条件把 `!careFace.empty()` 也算进去。`careFace` 是环境微笑（约 1.6 s）或喂食/洗澡/玩球/打工后的临时表情（`open`/`smile`，约 2.4 s）；用户在这段表情窗口内点「打个盹」或「躺下睡会儿」，请求被 `ignored (busy)` 且不会自动重试，表现为托盘操作失效。

- **缺陷（实测）**：探针 `_probe_care_nap.py`（修复前 tag `bug_care_nap` / `bug_care_lie`，450×660；先发 1017 喂食，0.2 s 后发 1025/1026）：日志先出现 `Care: feed ok: hunger=100 mood=86 energy=87 coins=24 exp=6/50 intimacy=11`，随后 `Nap: ignored (busy)` / `Lie: ignored (busy)`；抓帧 `actions/bug_care_nap_sheet.png`、`actions/bug_care_lie_sheet.png` 到 2.8 s 仍站立未睡。
- **修复**：`hosts/win-shell/main.cpp` 在 `trayNap`/`trayLie` 前新增 `cancelCareFaceForSleep()`：若 `careFace` 非空，清除临时 `careFace` 与到期时间，把 `napRestoreFace` 记为原基础表情（`careRestoreFace`，空则 `"auto"`）并清空 `careRestoreFace`，返回已接管；`trayNap`/`trayLie` 的 busy 条件移除 `!careFace.empty()`；入睡时无条件应用 `blink`，并在 `hadCareFace` 时不再用当前临时表情覆盖 `napRestoreFace`；唤醒仍由 `endNap` 恢复基础表情（备份 `build\qban_v1\_backup_shell_pre_carenap.cpp` 179,400 B）。仅改壳层表情衔接，不改睡眠姿态/计时/唤醒缓动、轻养成数值、低打扰、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/care_nap_fixed.log`：feed 后 0.2 s 发 1025 直接 `NapPose: sit target=1.00 ...`、`Nap: on duration=30.0s face=blink`，随后 `NapPose: ... blend=1.000 applied=4/4 arms=4/4`；`care_lie_fixed.log`：`NapPose: lie ...`、`Lie: on duration=30.0s face=blink`。抓帧 `care_nap_fixed_sheet.png` 显示 150 ms 半闭→600 ms/1.4 s/2.8 s 闭眼坐睡带 Zzz；`care_lie_fixed_sheet.png` 显示切入躺睡带枕头/被子与 Zzz。
  - 再次发同 ID 切醒：`care_nap_wake.log` 记 `Nap: off reason=tray elapsed=3.6s poseOut=blend`、`care_lie_wake.log` 记 `Nap: off reason=tray elapsed=3.7s poseOut=blend` 与 `NapPose: self joint overrides cleared`；抓帧 `care_nap_wake_sheet.png`/`care_lie_wake_sheet.png` 最后一格恢复站立睁眼正常表情，无 `blink`/临时表情残留。
  - 回归：`_probe_nap_care_reject.py nap_care_reject_v3531` 被拒绝照顾与换性格仍不叫醒、成功照顾仍唤醒；`_test_nap_explicit.py nap_explicit_v3531` 显式动作衔接正常；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3531.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只修复照顾/环境临时表情期间打盹/躺睡被误拒与唤醒表情恢复；不提前结束临时表情的视觉粒子（喂食爱心随既有生命周期淡出）、不改 2.4 s 表情时长或环境微动作、不改低打扰/睡眠姿态/计时；空投期间点转圈/跳跃仍允许叠加（未改）；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 空投坠落途中点转圈/蹦一下会边坠落边旋转跳跃（v3.5.32-qban）

「深挖bug」继续审计空投与托盘主动作的互斥一致性：v3.5.23 已让空投坠落途中拒绝打盹/躺睡，v3.5.27 已让空投整段暂停自动漫步与环境微动作，但 `traySpin`/`trayJump` 的 busy 条件只检查 `spinStart`/`jumpStart`，没有检查 `dropIn.active || dropIn.flag.load()`。结果空投尚未落地时点「转个圈」或「蹦一下」，角色会在空中旋转/起跳，与坠落位移叠加，落地后主动作还在继续。

- **缺陷（实测）**：探针 `_probe_drop_action.py`（450×660，`WHALE3D_DROPIN_TRACE=1`、`WHALE3D_SPIN_TRACE=1`、`WHALE3D_JUMP_TRACE=1`；1015 空投后 0.16 s 发 1023/1024）：
  - `bug_drop_spin_v3531 1023`：`drop: from y=-620 to y=390 (1010 px)` 后紧跟 `Spin: start duration=1.25s`，trace 已到 `u=0.32 angle=87.0 hop=0.033` 时日志才出现 `drop: landed at y=390 impact=2297 px/s`，随后继续 `u=0.48→0.88`。
  - `bug_drop_jump_v3531 1024`：`Jump: start duration=0.78s` 与坠落并行，`u=0.34 hop=0.107`、`u=0.51 hop=0.150` 时仍在半空，落地前后才 `Jump: landing fx=on` / `Jump: done elapsed=0.80s`。
- **修复**：`hosts/win-shell/main.cpp` 的 `traySpin` 与 `trayJump` busy 条件追加 `dropIn.active || dropIn.flag.load()`（与 `trayNap`/`trayLie` 的 v3.5.23 守卫一致），坠落中请求分别记 `Spin: ignored (busy)` / `Jump: ignored (busy)`，落地后再点恢复可用；顺带修正 `trayNap` 内“Reject the overlap like spin/jump”的旧注释指向（备份 `build\qban_v1\_backup_shell_pre_dropaction.cpp` 180,111 B）。仅改壳层互斥条件，不改空投重力/位移/落点粒子、旋转/跳跃曲线、粒子、漫步暂停、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/drop_spin_fixed_v3532.log`：坠落中 1023 记 `Spin: ignored (busy)`，日志全程无 `Spin: start` 直到 `drop: landed at y=390`；落地后再次发 1023 正常 `Spin: start`、trace `u=0.16→0.96`、`Spin: done elapsed=1.27s`。抓帧 `actions/drop_spin_fixed_v3532_sheet.png`：坠落段保持直立（无旋转/下蹲），落地后再点才转圈。
  - 修复后 `actions/drop_jump_fixed_v3532.log`：坠落中 1024 记 `Jump: ignored (busy)`，无 `Jump: start` 直到落地；落地后再次发 1024 正常 `Jump: start`、`u=0.34 hop=0.107 → u=0.53 hop=0.148`、`Jump: landing fx=on`、`Jump: done elapsed=0.78s`。抓帧 `actions/drop_jump_fixed_v3532_sheet.png`：坠落段直立，落地后跳。
  - 回归：`_probe_spin_repeat.py spin_repeat_v3532` 仍拒绝旋转中重复转圈并完成单次旋转；`_probe_care_nap.py care_nap_v3532 1025` 仍能在喂食后立即打盹/切醒；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3532.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只让空投坠落期间拒绝转圈/跳跃；不改空投本身的重力/落点/挤压粒子，不修改旋转/跳跃在落地后的曲线与粒子，不改打盹/躺睡/漫步暂停/低打扰；顶部边缘空投（仅窗口被拖到屏外更上方时立即落地）与托盘双击瞬隐瞬显仍为已知限制。

## 空投坠落途中「打个招呼」仍会半空挥手冒爱心（v3.5.33-qban）

「深挖bug」继续审计空投与托盘问候的互斥一致性：v3.5.32 已让空投坠落途中拒绝转圈/跳跃，但 `trayGreet` 与启动 4 秒自动问好都没有检查 `dropIn.active || dropIn.flag.load()`。坠落途中点托盘「打个招呼」会在半空安装挥手 IK 并冒出爱心；若启动问好恰好撞上坠落，也会半空触发 `Wave: triggered by greeting`。

- **缺陷（实测）**：探针 `_probe_greet_drop.py`（450×660，`WHALE3D_DROPIN_TRACE=1`；空投后 0.16 s 发 1016，或 `WHALE3D_MULTI_INSTANCE=0`+`WHALE3D_GREET=1` 在启动 4 秒前后发 1015）：
  - `bug_greet_drop_explicit_v3532`：`drop: from y=-620 to y=390 (1010 px)` 后 0.16 s 点 1016，日志 `Greet: requested from the tray` → `Wave: triggered by tray greet` → `Wave: chain RightArm ready ...`，随后才 `drop: landed at y=390`；抓帧 `actions/bug_greet_drop_explicit_v3532_sheet.png` 第 4–6 格可见半空中挥手与头顶爱心。
  - `bug_greet_drop_startup_3_4_v3532`（启动延迟 3.4 s 发 1015）：`drop: from ...` 后出现 `Wave: triggered by greeting`、`Wave: chain RightArm ready ...`，之后才 `drop: landed ...`，启动问好与坠落重叠。
- **修复**：`hosts/win-shell/main.cpp` 中 `trayGreet` 处理增加 `if (dropIn.active || dropIn.flag.load()) { SDL_Log("Greet: ignored (busy)"); } else { ...原逻辑... }`；启动 4 秒问好链增加 `else if (dropIn.active || dropIn.flag.load()) SDL_Log("Wave: greeting skipped (dropping)");`，在该触发点直接取消本次启动问好、不延后补发（备份 `build\qban_v1\_backup_shell_pre_greetdrop.cpp` 180,527 B）。仅改壳层问候守卫，不改挥手 IK/目标/爱心粒子、空投重力/落点、睡眠唤醒、低打扰判定、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/greet_drop_explicit_fixed_v3533.log`：坠落中 1016 记 `Greet: ignored (busy)`，无 `Wave: triggered by tray greet`/`Wave: chain` 直到 `drop: landed at y=390`；落地后再点 1016 正常 `Wave: triggered by tray greet` + `Wave: chain RightArm ready`。抓帧 `greet_drop_explicit_fixed_v3533_sheet.png`：坠落段无爱心/不挥手，落地后正常冒爱心挥手。
  - 修复后 `actions/greet_drop_startup_fixed_v3533.log`（延迟 3.3 s 发 1015）：日志 `drop: from ...` → `Wave: greeting skipped (dropping)` → `drop: landed ...`，全程无 `Wave: triggered by greeting`/`Wave: chain`；抓帧 `greet_drop_startup_fixed_v3533_sheet.png` 坠落段无挥手。
  - 回归：`_probe_greet_dnd.py greet_dnd_v3533` 启动问好遇免打扰仍取消且解除后不补发、`_test_nap_explicit.py nap_explicit_v3533` 打盹中点「打个招呼」仍先唤醒再挥手、打盹中点空投仍即时唤醒落地；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3533.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只拦截空投坠落期间新发起的显式/启动问候；不取消坠落开始前已经在播放的挥手，不改挥手 1.8 s 时长/IK/爱心粒子、空投本身、睡眠/低打扰/漫步逻辑；顶部边缘空投（仅窗口被拖到屏外更上方时立即落地）与托盘双击瞬隐瞬显仍为已知限制。

## 转圈/跳跃进行中点「空投下来」会边转边坠落/边跳边坠落（v3.5.34-qban）

「深挖bug」继续审计空投与主动作互斥的反方向：v3.5.32 已让空投坠落途中拒绝转圈/跳跃，但转圈/跳跃进行中再点托盘「空投下来」时，`DropInState` 没有 busy 守卫，窗口照样被移到屏幕上方开始坠落，而 `spinStart`/`jumpStart` 继续推进，出现半空旋转/起跳、落地前动作才结束的重叠。

- **缺陷（实测）**：探针 `_probe_drop_busy.py`（450×660，`WHALE3D_DROPIN_TRACE=1`、`WHALE3D_SPIN_TRACE=1`、`WHALE3D_JUMP_TRACE=1`；先发 1023/1024，0.28 s 后发 1015）：
  - `bug_drop_spin_busy_v3533 1023`：`Spin: start duration=1.25s` 后 trace 已到 `u=0.32 angle=87.0 hop=0.033`，随后出现 `drop: from y=-620 to y=390 (1010 px)`，坠落期间继续 `u=0.48→0.67→0.83→0.99`，最后 `Spin: done elapsed=1.27s` 后才 `drop: landed ...`；抓帧 `actions/bug_drop_spin_busy_v3533_sheet.png` 可见半空仍带旋转与蓝色水环。
  - `bug_drop_jump_busy_v3533 1024`：`Jump: start duration=0.78s` 后 `u=0.34 hop=0.107`，随后 `drop: from ...`，坠落中继续 `u=0.51 hop=0.150`、`u=0.71 hop=0.080`、`Jump: landing fx=on`、`Jump: done elapsed=0.78s`，才落地。
- **修复**：`hosts/win-shell/main.cpp` 在 `dropIn.step(...)` 之前增加 `if (dropIn.flag.load() && !dragging && (spinStart >= 0.0f || jumpStart >= 0.0f)) { dropIn.flag.store(false); SDL_Log("Drop: ignored (busy)"); }`，转圈/跳跃进行中请求空投会按 busy 忽略且不排队重试；动作结束后再点「空投下来」正常执行（备份 `build\qban_v1\_backup_shell_pre_dropbusy.cpp` 181,165 B）。仅改壳层空投入口互斥条件，不改空投重力/落点/粒子、旋转/跳跃曲线、打盹/漫步/低打扰、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/drop_spin_fixed_v3534.log`：1023 启动后 0.28 s 发 1015 只记 `Drop: ignored (busy)`，全程无 `drop: from` 直到 `Spin: done elapsed=1.25s`；动作结束后再次发 1015 正常 `drop: from ...` → `drop: landed at y=390 impact=2297 px/s`。抓帧 `drop_spin_fixed_v3534_sheet.png`：前半段在地面正常转完，后半段才空投落地。
  - 修复后 `actions/drop_jump_fixed_v3534.log`：跳跃中 1015 记 `Drop: ignored (busy)`，`Jump: landing fx=on` / `Jump: done elapsed=0.78s` 后才接受重试空投并落地。抓帧 `drop_jump_fixed_v3534_sheet.png`。
  - 回归：`_probe_drop_action.py drop_spin_reg_v3534 1023`（坠落中 1023 仍 `Spin: ignored (busy)`，落地后再点正常旋转）、`_probe_spin_repeat.py spin_repeat_v3534`（旋转中重复转圈仍拒绝并完成单次）、`_probe_greet_drop.py explicit greet_drop_explicit_v3534`（坠落中 1016 仍拒绝且落地后正常）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3534.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只补“转圈/跳跃 → 空投”这一反向互斥；不改空投坠落中已存在的其它允许行为（如正在播放的问候挥手、喂食/洗澡/玩球/打工粒子与表情窗口），不改空投本体重力/落点/粒子与旋转/跳跃曲线；顶部边缘空投（仅窗口被拖到屏外上方时无坠落空间立即落地）与托盘双击瞬隐瞬显仍为已知限制。

## 空投开始时已在播放的挥手会继续半空挥手（v3.5.35-qban）

「深挖bug」继续收口 v3.5.33 留下的边界：v3.5.33 只拦截空投坠落期间新发起的问候，没有取消坠落开始前已经在播放的 `waveUntil` 挥手（托盘问候 1.8 s / 摸头 1.8 s / 陪玩 1.4 s）。问候后 0.3 s 再点「空投下来」，挥手 IK 会持续到落地后才收势，出现半空挥手。

- **缺陷（实测）**：`_probe_drop_wave.py bug_drop_wave`（450×660，`WHALE3D_DROPIN_TRACE=1`；1016 问候 0.3 s 后发 1015）：日志 `Wave: triggered by tray greet` → `Wave: chain RightArm ready ...` → `drop: from y=-620 to y=390 (1010 px)` → `drop: landed ...`，全程无取消日志；抓帧 `actions/bug_drop_wave_sheet.png` 第 4–6 格可见坠落/落地过程中右臂仍保持挥手姿态。
- **修复**：`hosts/win-shell/main.cpp` 在空投入口 busy 守卫之后增加 `if (!dragging && (dropIn.flag.load() || dropIn.active) && t < waveUntil) { waveUntil = t; SDL_Log("Wave: cancelled (drop)"); }`，空投开始时立即结束挥手包络（沿用既有 0.50 s IK 淡出自然收臂，不瞬移手臂），并覆盖坠落中由照顾/陪玩新触发的挥手；空投请求本身仍正常执行，不排队、不改为拒绝（备份 `build\qban_v1\_backup_shell_pre_dropwave.cpp` 181,682 B）。仅改壳层挥手取消条件，不改挥手 IK/目标/爱心粒子、空投重力/落点/粒子、旋转/跳跃曲线、睡眠/漫步/低打扰、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/drop_wave_fixed_v3535.log`：`Wave: triggered by tray greet` 后 0.3 s 发 1015，日志立即出现 `Wave: cancelled (drop)` → `drop: from ...`；`WHALE3D_WAVE_TRACE=1` 显示取消后 `wave_left` 转负，落地帧手部位置已回到静止位 `(-0.383,0.396,0.048)`；抓帧 `drop_wave_fixed_v3535_sheet.png` 坠落/落地段手臂恢复下垂，不呈挥手姿态；落地后再点 1016 正常 `Wave: triggered by tray greet` + `Wave: chain RightArm ready`。
  - 回归：`_probe_drop_busy.py drop_spin_reg_v3535 1023`（转圈中空投仍 `Drop: ignored (busy)`、动作结束后重试正常落地）、`_probe_greet_drop.py explicit greet_drop_explicit_v3535`（坠落中问候仍 `Greet: ignored (busy)`、落地后正常）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3535.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只取消空投开始时正在播放的挥手包络；不提前清除已生成的爱心粒子（随既有生命周期淡出），不改挥手 1.8 s 时长/IK/目标与 0.50 s 淡出曲线、不改空投重力/落点/粒子；坠落中喂食/洗澡/玩球/打工的数值与粒子仍允许（其中玩球挥手会被本守卫取消，其它照顾粒子与表情窗口不改；此项已在 v3.5.36 统一收口）；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 空投坠落途中照顾动作仍会执行并消耗资源（v3.5.36-qban）

「深挖bug」继续统一空投坠落期间的互斥语义：v3.5.32–v3.5.35 已分别拦住坠落中/逆序的转圈、跳跃、问候与挥手，但托盘的喂食、洗澡、陪她玩球、去打工在坠落期间没有 busy 守卫。实测坠落中能成功执行照顾动作：半空冒出爱心/气泡/水环、切成微笑脸、触发挤压冲量并立即写入数值、扣金币/进展/冷却；落地后想再点还被冷却拒绝或已扣费，属于真实的状态与资源错位，不只是观感问题。

- **缺陷（实测）**：`_probe_drop_care.py bug_drop_care_feed_v3535 1017`（450×660，空投后约 0.18 s 发喂食）：日志 `drop: from y=-620 to y=390 (1010 px)` → `Care: requested from the tray: feed` → `Care: feed ok: hunger=100 mood=86 energy=87 coins=24 exp=6/50 intimacy=11` → 落地；抓帧 `actions/bug_drop_care_feed_v3535_sheet.png` 坠落段可见头顶爱心与微笑脸。`bug_drop_care_play_v3535 1019` 同样在半空 `Care: play ok`，落地后重试直接 `Care: play rejected: cooldown=19.0s`（冷却被空中这次提前消耗）。
- **修复**：`hosts/win-shell/main.cpp` 的 `careCmd` 处理入口（包裹 `care.apply(cmd)` 及其唤醒/粒子/冲量/表情/存档/UI 更新整段）前增加 `if (dropIn.flag.load() || dropIn.active) { SDL_Log("Care: ignored (busy)"); } else { ... }`；空投请求已排队或坠落进行中时，一切照顾命令（喂食/洗澡/陪玩/打工/换性格）都不执行、不扣费、不写存档、不生成粒子、不改表情与数值（备份 `build\qban_v1\_backup_shell_pre_dropcare.cpp` 182,147 B）。仅改壳层空投×照顾互斥，不改 `pet_care.h` 数值/冷却、不改照顾粒子与表情时长、不改空投/挥手/旋转/跳跃/睡眠/低打扰、模型与 `wg3d.dll` 未动。
- **正反实测**：
  - 修复后 `actions/drop_care_fixed_feed_v3536.log`、`drop_care_fixed_clean_v3536.log`、`drop_care_fixed_play_v3536.log`、`drop_care_fixed_work_v3536.log`：坠落中发 1017/1018/1019/1020 均只记 `Care: ignored (busy)` → `drop: landed ...`，落地后再发同一命令全部正常执行（`Care: feed ok` / `Care: clean ok` / `Care: play ok` / `Care: work ok`）；`drop_care_fixed_feed_v3536_sheet.png` 第 1–4 格坠落/落地段无爱心、无提前微笑，落地重试后才出现爱心。
  - 回归：`_probe_drop_busy.py drop_spin_reg_v3536 1023`（转圈中空投仍 `Drop: ignored (busy)`，结束后正常落地）、`_probe_drop_wave.py drop_wave_reg_v3536`（问候后空投仍 `Wave: cancelled (drop)`，落地后再问候正常）、`_probe_greet_drop.py greet_drop_explicit_v3536`（坠落中问候仍 `Greet: ignored (busy)`）、`_probe_care_nap.py`（非坠落时 `Care: feed ok` 与打盹唤醒链路未受影响）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3536.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只让空投排队/坠落期间的照顾命令统一 `Care: ignored (busy)`；不改坠落前已生成的粒子（随既有生命周期淡出）、不排队不补发、不改非坠落状态下照顾动作与冷却/数值/唤醒；托盘转圈/跳跃仍拒绝重复触发、空投/旋转/跳跃/问候互斥保持 v3.5.32–v3.5.35 行为；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 刚醒的 0.28 秒内转圈/跳跃/空投会带着坐姿启动（v3.5.37-qban）

「深挖bug」继续审计打盹唤醒后的 0.28 s 姿态缓出窗口：v3.5.20 已让窗口内再次点「打个盹」/「躺下睡会儿」记 `ignored (waking)`，但转圈、跳跃、空投没有这个守卫。点醒后立刻发动作时，`napping` 已为 false、`napPoseBlend` 仍在 1→0 的缓出中，转圈/跳跃/坠落直接开始，角色在缓出完成前仍保持盘腿坐姿：坐着旋转、坐着起跳、坐着下坠，随后才在动作中途站起。

- **缺陷（实测）**：`_probe_wake_spin.py bug_wake_spin_v3536 1023`：`Nap: off reason=tray ... poseOut=blend` 后 0.04 s 发 1023，日志立即 `Spin: start duration=1.25s`，约 0.3 s 后才 `NapPose: self joint overrides cleared`；抓帧 `actions/bug_wake_spin_v3536_sheet.png` 第 3–4 格可见角色仍盘腿坐在旋转中（约 87° 侧向）。`bug_wake_jump_v3536 1024` 同样在 `poseOut=blend` 窗口内 `Jump: start`，抓帧 `bug_wake_jump_v3536_sheet.png` 起跳蹲姿仍是坐姿。`bug_wake_drop_v3536 1015` 在缓出窗口内立即 `drop: from y=-620 to y=390 (1010 px)`，抓帧 `bug_wake_drop_v3536_sheet.png` 坠落初段仍保持坐姿，约 0.28 s 后才恢复正常站姿。
- **修复**：`hosts/win-shell/main.cpp` 在 `traySpin`/`trayJump` 的 busy 分支后增加 `else if (!napping && napPoseBlend > 0.0f) { SDL_Log("Spin: ignored (waking)"); }` / `Jump: ignored (waking)`；空投入口 busy 守卫后增加 `else if (dropIn.flag.load() && !dragging && !napping && napPoseBlend > 0.0f) { dropIn.flag.store(false); SDL_Log("Drop: ignored (waking)"); }`。与 `Nap/Lie: ignored (waking)` 保持一致；睡眠进行中（`napping=true`）点转圈/跳跃/空投仍即时 `poseOut=clear` 并正常执行，不受影响（备份 `build\qban_v1\_backup_shell_pre_wakespin.cpp` 182,738 B）。仅改壳层这三处唤醒缓出守卫，不改 Nap/Lie 缓出时长、姿态关节、转圈/跳跃/空投曲线与粒子、睡眠/低打扰/照顾逻辑，模型与 `wg3d.dll` 未动。
- **正反实测**：
  - 修复后 `actions/wake_spin_fixed_v3537.log`、`wake_jump_fixed_v3537.log`、`wake_drop_fixed_v3537.log`：点醒后 0.04 s 发动作分别只记 `Spin: ignored (waking)` / `Jump: ignored (waking)` / `Drop: ignored (waking)`，随后 `NapPose: self joint overrides cleared`；缓出结束（约 0.36 s）后重试分别正常 `Spin: start ... Spin: done`、`Jump: start ... Jump: done`、`drop: from ...` → `drop: landed`；`wake_spin_fixed_v3537_sheet.png` 第 3–4 格待机站立、第 5–7 格为站姿旋转。
  - 回归：`_test_nap_busy.py`（转圈中打盹仍 `Nap: ignored (busy)`；睡眠中点转圈/跳跃仍 `Nap: off reason=spin/jump ... poseOut=clear` 后正常执行）、`_probe_drop_busy.py drop_spin_reg_v3537 1023`（转圈中空投仍 `Drop: ignored (busy)`）、`_probe_drop_wave.py drop_wave_reg_v3537`（问候后空投仍 `Wave: cancelled (drop)`、落地后再问候正常）、`_probe_drop_care.py drop_care_reg_v3537 1017`（坠落中喂食仍 `Care: ignored (busy)`，落地后 `Care: feed ok`）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3537.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只拦唤醒缓出 0.28 s 内的转圈/跳跃/空投；不拦问候与照顾（仍按既有行为执行），不改缓出本身与睡眠中主动作的即时清理；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 问候在转圈/跳跃与刚醒的 0.28 秒内仍会触发（v3.5.38-qban）

「深挖bug」继续审计 v3.5.37 留下的问候边界：转圈、跳跃、打盹、空投都已经有 busy/waking 守卫，但「打个招呼」与启动 4 秒自动问好没有检查转圈/跳跃，也没有检查唤醒缓出。结果在旋转或起跳途中点「打个招呼」（或启动 4 秒问好正好落在动作中），挥手手臂与爱心会直接叠进旋转/半空；点醒后 0.04 s 内点「打个招呼」则会在角色还盘腿坐着、Z 还没散完时冒爱心。

- **缺陷（实测）**：
  - 显式问候：`_probe_greet_action.py bug_greet_spin_v3537 1023` 在 `Spin: start duration=1.25s` 后 0.12 s 发 1016，日志出现 `Greet: requested from the tray` → `Wave: triggered by tray greet` 夹在 `Spin: trace u=0.16` 与 `Spin: done` 之间；`bug_greet_jump_v3537 1024` 同样在 `Jump: start` 与 `Jump: done` 之间触发，抓帧 `actions/bug_greet_jump_v3537_sheet.png` 可见跳起途中头顶冒爱心。抓帧 `bug_greet_spin_v3537_sheet.png` 为旋转途中冒爱心。
  - 启动问好：`_probe_startup_action.py bug_startup_spin_v3537 1023 3.30` 日志顺序 `Spin: start` → `Wave: triggered by greeting` → `Wave: chain RightArm ready ...` → `Spin: done`，抓帧 `actions/bug_startup_spin_v3537_sheet.png` 与 `bug_startup_spin_v3537_05_t800ms.png` 可见旋转中爱心；`bug_startup_jump_v3537 1024 3.45` 同样在 `Jump: start` 与 `Jump: done` 之间触发 `Wave: triggered by greeting`。
  - 唤醒缓出：`_probe_wake_spin.py bug_wake_greet_v3537 1016` 点醒后 0.04 s 发 1016，日志 `Nap: off reason=tray ... poseOut=blend` → `Wave: triggered by tray greet` → 约 0.3 s 后才 `NapPose: self joint overrides cleared`；抓帧 `actions/bug_wake_greet_v3537_sheet.png` 第 2–3 格可见仍盘腿坐着、Z 未散尽时头顶冒爱心。
- **修复**：`hosts/win-shell/main.cpp` 的 `trayGreet` 在原有空投守卫后增加 `else if (spinStart >= 0.0f || jumpStart >= 0.0f) { SDL_Log("Greet: ignored (busy)"); }` 与 `else if (!napping && napPoseBlend > 0.0f) { SDL_Log("Greet: ignored (waking)"); }`；启动 4 秒问好的 `greetPending` 分支在空投守卫后增加 `else if (spinStart >= 0.0f || jumpStart >= 0.0f) { SDL_Log("Wave: greeting skipped (busy)"); }` 与 `else if (!napping && napPoseBlend > 0.0f) { SDL_Log("Wave: greeting skipped (waking)"); }`。睡眠中（`napping=true`）显式点「打个招呼」仍按既有行为先 0.28 s 缓出唤醒再挥手；启动问好撞打盹仍走 `greeting skipped (sleeping)`；不排队不补发。备份 `build\qban_v1\_backup_shell_pre_greetbusy.cpp`（183,686 B）。仅改壳层问候路径，不改转圈/跳跃/空投/睡眠/照顾/低打扰逻辑，模型与 `wg3d.dll` 未动。
- **正反实测**：
  - 修复后 `actions/greet_spin_fixed_v3538.log`、`greet_jump_fixed_v3538.log`：动作中 0.12 s 发 1016 分别只记 `Greet: ignored (busy)`，动作结束后重试 `Wave: triggered by tray greet` 正常；`greet_jump_fixed_v3538_sheet.png` 第 1–4 格跳跃段无爱心，第 5 格落地后重试才出现爱心；`greet_spin_fixed_v3538_sheet.png` 旋转段无爱心。
  - `actions/greet_wake_fixed_v3538.log`：点醒后 0.04 s 的问候记 `Greet: ignored (waking)`，约 0.36 s 后重试 `Wave: triggered by tray greet` 正常；`greet_wake_fixed_v3538_sheet.png` 第 3 格站立无爱心，第 4 格后才冒爱心。
  - `actions/startup_spin_fixed_v3538.log`、`startup_jump_fixed_v3538.log`：启动 4 秒问好撞转圈/跳跃只记 `Wave: greeting skipped (busy)`，无 `Wave: triggered by greeting`、无爱心；`greet_normal_reg_v3538`（转圈在 4 秒前结束）仍正常 `Wave: triggered by greeting`。
  - 回归：`_probe_drop_busy.py drop_spin_reg_v3538 1023`（转圈中空投仍 `Drop: ignored (busy)` 后正常落地）、`_probe_drop_care.py drop_care_reg_v3538 1017`（坠落中喂食仍 `Care: ignored (busy)`，落地后 `Care: feed ok`）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3538.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只补齐问候（显式 1016 与启动 4 秒自动问好）的转圈/跳跃 busy 与唤醒缓出 waking 守卫；不拦问候与空投（v3.5.33 已有守卫）、不拦问候与睡眠/照顾的既有组合，不改转圈/跳跃/空投/睡眠/照顾/低打扰逻辑；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制；只测 450×660 未复测 150×220。

## 摸头在转圈/跳跃与刚醒的 0.28 秒内仍会触发（v3.5.39-qban）

「深挖bug」继续补齐问候家族边界：v3.5.38 已把托盘「打个招呼」（1016）与启动 4 秒自动问好接入转圈/跳跃 busy 与唤醒缓出 waking 守卫，但**真实鼠标摸头**这条最常见的问候路径没有接入。结果在转圈/跳跃进行中点头部仍会 `Wave: triggered by head pat`、生成爱心并消耗/写入摸头状态；点醒后 0.28 s 内点仍盘腿坐姿的头部同样冒爱心、触发挥手并写入数值。

- **缺陷（实测）**：
  - `_probe_pat_action.py bug_pat_spin_v3538 1023 0.55`（450×660，真实鼠标点击）：先站立摸头校准命中头部，等待挥手结束后发 1023，0.55 s 时点击头部；日志在 `Spin: trace u=0.49` 与 `Spin: trace u=0.65` 之间出现 `pick: joint=Head(proximity)` → `Wave: triggered by head pat` → `Care: pat rejected: cooldown=12.0s`。`bug_pat_jump_v3538 1024 0.12` 同样在 `Jump: trace u=0.17` 与 `Jump: trace u=0.34` 之间出现 `pick: joint=Head(proximity)` → `Wave: triggered by head pat`（抓帧可对照修复后）。
  - `_probe_pat_wake.py bug_pat_wake_v3538`：托盘打盹 0.70 s 后点醒，0.03 s 后真实点击坐姿头部（client 225,350）；日志顺序 `Nap: off reason=tray ... poseOut=blend` → `pick: joint=Head(proximity)` → `Wave: triggered by head pat` → `Care: pat ok: mood=82 (+2) exp=2/50 intimacy=11` → `NapPose: self joint overrides cleared`，即在仍坐着、Z 未散尽时冒爱心、挥手并提前写入摸头数值。
- **修复**：`hosts/win-shell/main.cpp` 在左键头部命中处理中，把 `fx.spawnBurst`/`pick` 日志/`Wave: triggered by head pat`/`care.apply(kPat)` 整段放进守卫：`head && (spinStart >= 0.0f || jumpStart >= 0.0f)` → `Pat: ignored (busy)`；`head && !napping && napPoseBlend > 0.0f` → `Pat: ignored (waking)`；其余保持原逻辑。睡眠中（`napping=true`）点击仍按既有行为先唤醒并摸头；非头部点击的 Circle 粒子与拖动不受影响；不排队不补发。备份 `build\qban_v1\_backup_shell_pre_patbusy.cpp`（184,824 B）。仅改壳层摸头分支，不改转圈/跳跃/空投/睡眠/照顾/低打扰逻辑，模型与 `wg3d.dll` 未动。
- **正反实测**：
  - 修复后 `actions/pat_spin_fixed_v3539.log`：校准阶段站立摸头仍 `Wave: triggered by head pat` + `Care: pat ok ...`；转圈 0.55 s 点头只记 `Pat: ignored (busy)`，无 `pick:`/无第二次 `Wave: triggered by head pat`/无第二次 `Care: pat`；`pat_spin_fixed_v3539_sheet.png` 旋转段无爱心。
  - `actions/pat_jump_fixed_v3539.log`：跳跃中点头只记 `Pat: ignored (busy)`，无爱心/无挥手/无摸头数值；`pat_jump_fixed_v3539_sheet.png` 第 1–5 格跳跃段无爱心，落地后站立待机。
  - `actions/pat_wake_fixed_v3539.log`：点醒后 0.03 s 点坐姿头部只记 `Pat: ignored (waking)` → `NapPose: self joint overrides cleared`，无 `Wave: triggered by head pat`、无 `Care: pat`；`pat_wake_fixed_v3539_sheet.png` 醒来段无爱心。
  - 回归：`_test_nap_click_wake.py` 睡眠中真实点击仍 `Nap: off reason=click ... poseOut=blend`，随后点击可 `pick: joint=Head(proximity)`；`_probe_drop_busy.py drop_spin_reg_v3539 1023`（转圈中空投仍 `Drop: ignored (busy)` 后正常落地）；`_probe_care_nap.py`（`Care: feed ok` 与打盹链路不受影响）；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3539.txt`，`actions_release/summary.json` 更新）。
- **边界**：本轮只拦头部命中（摸头）在转圈/跳跃 busy 与唤醒缓出 waking 内的粒子/挥手/摸头数值；不拦睡眠中点击唤醒+摸头、非头部点击 Circle 粒子、拖拽；不改转圈/跳跃/空投/睡眠/照顾/低打扰逻辑；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制；只测 450×660 未复测 150×220。

## 唤醒缓出的 0.28 秒里仍盘腿坐着横向滑行（v3.5.40-qban）

「深挖bug」继续沿着唤醒缓出边界往下挖：v3.5.37–v3.5.39 已陆续拦住点醒后 0.28 s 内请求转圈/跳跃/空投/问候/摸头，但**漫步**这条持续行为没有接入 `napPoseBlend`。`wander.step` 的 `paused` 只包含 `napping`，点醒（托盘/点击/计时/照顾/问候走 `poseOut=blend`）后 `napping` 立即变 `false`，漫步马上恢复：窗口以 88–120 px/s 横移，步态 `gait` 从 0 往 1 爬升，角色在盘腿坐姿还没缓出完时就已经滑出去。默认不开启漫步时不可见，但一旦开启漫步，这是每次打盹醒来的必经路径。

- **缺陷（实测）**：`_probe_wake_wander.py bug_wake_wander_v3539`（450×660，`WHALE3D_WANDER=1`、`WHALE3D_WANDER_TRACE=1`、`WHALE3D_WANDER_SPEED=120`，托盘打盹 0.70 s 后发 1025 唤醒）日志顺序：`Nap: off reason=tray elapsed=0.9s poseOut=blend` → `wander: paused=0 enabled=1` → `x=1374 → 1370 → 1366 → 1362 → 1358 → 1354 → 1350 → 1346`（窗口相对打盹时 `x=1378` 已横移 32 px，8 帧 × 4 px）、`gait=0.18 → 0.33 → 0.45 → 0.55 → 0.70 → 0.75` → 之后才出现 `NapPose: self joint overrides cleared`。抓帧 `bug_wake_wander_v3539_sheet.png` 第 3 格（唤醒约 40 ms）仍是盘腿坐姿、Z 未散尽，对应的窗口位置却已经变化，说明在坐姿缓出窗口内就发生了横向滑行且步态权重同步爬升。入睡侧正常：`Nap: on` 后立即 `wander: paused=1 enabled=1`，`gait` 0.82 递减到 0.05。
- **修复**：`hosts/win-shell/main.cpp` 的 `wander.step(...)` 调用把 `napPoseBlend > 0.0f` 并入暂停条件：`quietNow || napping || napPoseBlend > 0.0f || dropIn.active || dropIn.flag.load() || spinStart >= 0.0f || jumpStart >= 0.0f`。这样睡眠中（`napping=true`）与所有缓出唤醒（`poseOut=blend`，`napPoseBlend` 1→0 的 0.28 s）期间漫步都保持暂停，`gait` 维持 0，窗口不移动；缓出结束、`NapPose: self joint overrides cleared` 后自动恢复漫步并正常起步。备份 `build\qban_v1\_backup_shell_pre_wakewander.cpp`（185,739 B）。仅改壳层一处条件（注释 + 5 行增 / 1 行改），不改 `WanderState` 算法、不改模型、`wg3d.dll`、`pet_care.h`、转圈/跳跃/空投/睡眠/照顾/低打扰逻辑。
- **正反实测**：
  - 修复后 `actions/wake_wander_fixed_v3540.log`：`Nap: on` → `wander: paused=1 enabled=1`、`gait` 递减；唤醒日志顺序变为 `Nap: off reason=tray elapsed=0.9s poseOut=blend` → `NapPose: self joint overrides cleared` → `wander: paused=0 enabled=1` → `x=1352`、`gait=0.26`；窗口位置采样 t≈0.04 s `dx=0`、t≈0.25 s `dx=0`，缓出结束后才开始移动（t≈0.49 s `dx=-30`、t≈1.20 s `dx=-114`），`gait` 从 0.26 正常爬升到 1.00，`x` 持续递减，说明恢复后起步/步态完好。抓帧 `wake_wander_fixed_v3540_sheet.png` 显示打盹→醒来站立→正常走动的姿态连续。
  - 回归：`_test_nap_click_wake.py` 点击唤醒仍 `Nap: off reason=click ... poseOut=blend`，随后点击可 `pick: joint=Head(proximity)`；`_probe_drop_wander.py drop_wander_reg_v3540` 空投落地正常（`drop: landed at y=390 impact=2297 px/s`）；`_probe_spin_wander.py spin_wander_reg_v3540` 转圈/跳跃期间漫步暂停正常（`spin span(lines, wander_x, gait): (12, 0, 8)`、`jump span: (12, 0, 8)`，4 次 `wander: paused=` 切换）；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3540.txt`，`actions_release/summary.json` 8 键）。
- **边界**：本轮只让漫步（窗口横移 + 步态混合）在打盹/躺睡及 `napPoseBlend > 0.0f` 的唤醒缓出窗口内保持暂停；不拦拖拽（`dragging` 单独条件照旧）、不拦用户主动点击/摸头/托盘动作，也不改睡眠中注视/唤醒缓出内鼠标注视（`targetWeight` 仍只检查 `!napping`，已登记为同边界后续观察项）；只实测 450×660 与 `WHALE3D_WANDER_SPEED=120`，未复测 150×220 与默认 88 px/s（按同一条件暂停，仅速度不同）；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 唤醒缓出的 0.28 秒里鼠标注视已经提前恢复（v3.5.41-qban）

「深挖bug」继续沿唤醒缓出边界收口：v3.5.29 起打盹/躺睡期间鼠标移入窗口不再让头部跟随（`targetWeight` 检查 `!napping`），但 v3.5.40 只补齐了自动漫步，**鼠标注视与环境注视**仍只看 `!napping`。点醒走 `poseOut=blend` 时 `napping` 立即变为 `false`，而 `napPoseBlend` 仍在 1→0 的 0.28 s 坐姿缓出中：鼠标本来就在窗口内（或残留环境注视尚未过期）时，`targetWeight` 立刻回到 0.55，`cursorGazeWeight` 以 6/s 爬升，头部在仍盘腿坐着、眼睛刚睁开时就转过去追随指针。

- **缺陷（实测）**：`_probe_wake_gaze.py bug_wake_gaze_v3540`（450×660，`WHALE3D_GAZE_TRACE=1`、`WHALE3D_LOOKAT_TRACE=1`、`WHALE3D_NAP_SECONDS=30`，指针停在窗口右上角屏幕 `(1780,500)`，连续 6 轮托盘 1025 打盹 0.85 s 后 1025 唤醒）：
  - 清醒基线 `look: active=1 weight=0.55 gaze=(0.75,0.84) ...`；睡眠中 `look: active=0 weight=0.00`（v3.5.29 行为）。
  - 6 轮中有 2 轮的 `look:` 采样正好落在 0.28 s 缓出窗口内：第 1 轮 `Nap: off reason=tray elapsed=1.0s poseOut=blend` → `look: active=1 weight=0.44 gaze=(0.75,0.85) layer=0.00 axis=1 (0.14,0.25,0.96)` → `NapPose: self joint overrides cleared`；第 4 轮 `Nap: off ...` → `gaze: mouse=(1780,500) ... rel=(0.75,0.85) at=0.44` → `look: active=1 weight=0.44 ...` → `cleared`。其余轮次因 `look`/`gaze` 每 30/60 帧才采样一次，没有日志行落在 0.28 s 内，但条件对所有轮次一致。
  - 抓帧 `bug_wake_gaze_v3540_sheet.png` 第 4 格（唤醒约 50 ms）仍是盘腿坐姿、Z 未散尽且眼睛已睁开，对应头部已开始向指针方向转动。
- **修复**：`hosts/win-shell/main.cpp` 在鼠标注视块引入 `const bool gazeSuppressed = napping || napPoseBlend > 0.0f;`，同时用于 `targetWeight`（`inside && !dragging && !quietNow && !gazeSuppressed`）与环境注视条件（`!quietNow && !inside && !dragging && !gazeSuppressed && t < ambientLookUntil`）。打盹/躺睡与整个 0.28 s 缓出窗口内目标权重保持 0，`look` 不激活；缓出结束 `NapPose: self joint overrides cleared` 后才重新跟随鼠标。备份 `build\qban_v1\_backup_shell_pre_wakegaze.cpp`（186,006 B）。仅改壳层两处条件 + 注释（+5 / -2 行），不改模型、`wg3d.dll`、`pet_care.h`、转圈/跳跃/空投/睡眠/照顾/低打扰/漫步逻辑。
- **正反实测**：
  - 修复后 `actions/wake_gaze_fixed_v3541.log`（同样 6 轮）：6/6 轮缓出窗口内无 `look: active=1`、无 `gaze ... at>0.02`；第 1 轮顺序 `Nap: off reason=tray elapsed=1.2s poseOut=blend` → `look: active=0 weight=0.00 gaze=(0.78,0.85) layer=0.00` → `NapPose: self joint overrides cleared`；缓出结束后 `gaze: ... rel=(0.75,0.84) at=0.54` → `look: active=1 weight=0.54 ...`，恢复正常跟随。清醒基线仍为 `look: active=1 weight=0.55 gaze=(0.75,0.84)`。抓帧 `wake_gaze_fixed_v3541_sheet.png` 显示打盹→醒来坐姿→站立→清醒跟随。
  - 回归：`_probe_nap_gaze.py nap_gaze_reg_v3541` 睡眠中仍 `look: active=0 weight=0.00`，唤醒缓出结束 `cleared` 后 `look: active=1 weight=0.50`；`_probe_wake_wander.py wake_wander_reg_v3541` 仍 `NapPose: self joint overrides cleared` → `wander: paused=0`，缓出期间 `dx=0`（t≈0.04/0.21 s），之后才移动；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3541.txt`，`actions_release/summary.json` 8 键）。
- **边界**：本轮只抑制打盹/躺睡及 `napPoseBlend > 0.0f` 唤醒缓出窗口内的鼠标注视与环境注视目标权重；不拦清醒后正常注视、不拦拖拽、不改情绪注视/照顾表情与挥手 IK、不改漫步/转圈/跳跃/空投/睡眠/照顾/低打扰逻辑；环境注视分支与鼠标分支共用 `gazeSuppressed`，但探针只直接验证了窗口内鼠标注视；只测 450×660、托盘 1025 唤醒，点击/计时/照顾/问候共用同一 `napPoseBlend` 路径但未逐一抓帧；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 启动 4 秒问好撞上拖拽仍会挥手冒爱心（v3.5.42-qban）

「深挖bug」离开唤醒缓出边界，转去审计启动问好的其它忙态：v3.5.22/25/33/38 已分别让启动 4 秒自动问好跳过打盹、低打扰、空投、转圈/跳跃与唤醒缓出，但**没有检查 `dragging`**。如果主人在启动后的前 4 秒内把桌宠拎起来（这是首次启动很常见的动作：先把桌子上的她拖到顺手的位置），到 4.0 秒时自动问好仍会执行：`waveUntil = t + 1.8f`、一次 `Wave: triggered by greeting`、9 颗爱心粒子、安装右臂挥手 IK——她一边被拎着一边抬手挥手并冒爱心，拖拽手感与抬臂动作相互打架。

- **缺陷（实测）**：`_probe_startup_drag.py bug_startup_drag_v3541`（450×660，`WHALE3D_MULTI_INSTANCE=0`、`WHALE3D_GREET=1`、`WHALE3D_LOWDISTURB=0`；1.1 s 时在窗口左下空白区按下左键并拖动 `+70,-30`，持续按住到 4 s 之后；按下点避开头部，日志无 `pick:`/`Wave: triggered by head pat` 干扰）。按住期间日志：`Wave: triggered by greeting` → `Wave: chain RightArm ready target=(-0.249,0.990,0.099)` → `Wave: finger frame unavailable on this body`，之后才是松手的 `Dynamics release`。抓帧 `bug_startup_drag_v3541_sheet.png` 可见被按住期间右手抬起并冒出粉色爱心。
- **修复**：`hosts/win-shell/main.cpp` 的启动 `greetPending && t >= 4.0f` 分支在 `waking` 守卫后、低打扰守卫前增加 `else if (dragging) { SDL_Log("Wave: greeting skipped (dragging)"); }`。沿用启动问好“一次性、跳过不补发”的既有语义：被拎着时取消本次问好，放下后不延迟补发。备份 `build\qban_v1\_backup_shell_pre_greetdrag.cpp`（186,259 B）。仅改壳层启动问好分支（+5 行），不改拖拽/动力学、挥手时长/IK/爱心粒子、显式托盘「打个招呼」与其它启动跳过条件，模型与 `wg3d.dll` 未动。
- **正反实测**：
  - 修复后 `actions/startup_drag_fixed_v3542.log`：同样从 1.12 s 按住左下空白区并拖到 5.4 s 之后，全程只出现 `Wave: greeting skipped (dragging)`，无 `Wave: triggered by greeting`、无 `Wave: chain RightArm ready`、无爱心；松手后的 `Dynamics release` 之后也没有延迟补发的 `Wave:` 行。抓帧 `startup_drag_fixed_v3542_sheet.png` 显示被按住期间双臂自然下垂、无爱心。
  - 回归：`_test_startup_greet_nodrag.py startup_nodrag_reg_v3542` 普通启动不拖拽仍正常 `Wave: triggered by greeting` → `Wave: chain RightArm ready ...`；`_probe_wake_gaze.py wake_gaze_reg_v3542` 唤醒缓出 6/6 轮无注视提前恢复（`cycles_with_gaze_active_before_pose_cleared=0`）；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3542.txt`，`actions_release/summary.json` 8 键）。
- **边界**：本轮只让启动 4 秒一次性问好检查 `dragging`；不拦用户显式托盘「打个招呼」、头部点击摸头在拖拽中的既有行为，不改拖拽动力学与挥手包络，不动打盹/低打扰/空投/转圈/跳跃/唤醒缓出的启动跳过逻辑；只实测 450×660 与左下空白区起拖，未复测 150×220；顶部边缘空投与托盘双击瞬隐瞬显仍为已知限制。

## 环境微行为撞上 0.28 秒唤醒缓出（v3.5.43-qban）

「深挖bug」继续审计所有只查 `napping`、不查 `napPoseBlend > 0.0f` 的忙态分支。v3.5.41 修了鼠标/环境注视、v3.5.40 修了自动漫步，本轮轮到**环境微行为状态机**（`Ambient:` glance / perk / sway）。

- **缺陷（实测）**：`hosts/win-shell/main.cpp` 的 ambient 调度里 `busy` 条件检查了 `dragging`、`waveUntil`、转圈/跳跃、`napping`、`careFace`、`greetPending`、`t < 4.5`、空投与 `quietNow`，但没有检查 `napPoseBlend > 0.0f`。点托盘叫醒或唤醒后 0.28 秒姿态缓出内 `napping` 已为 false、坐姿 override 仍在淡出，若微行为恰好在此时到期，就会在仍盘腿的过渡姿态上执行：`perk` 直接切 `smile` 表情、`glance` 设置 2.3 秒侧看计时（缓出期被 v3.5.41 的 `gazeSuppressed` 压住，缓出结束后才突然侧看）、`sway` 给动力学施加冲量。
- **修复前探针**：`_probe_ambient_wake.py bug_ambient_wake_v3542`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_AMBIENT=1`、`WHALE3D_AMBIENT_FIRST=0`、`WHALE3D_AMBIENT_GAP=0.08`、`WHALE3D_FACE=open`、`WHALE3D_NAP_SECONDS=30`；每轮托盘 1025 打盹 0.9 s 后再 1025 叫醒，共 8 轮）。结果 **8 轮中 6 轮在 `Nap: off ... poseOut=blend` 与 `NapPose: self joint overrides cleared` 之间出现 `Ambient:`**：cycle3/4/8 为 `Ambient: perk personality=小太阳`；cycle5/6 各 2 次 `Ambient: glance ...`；cycle7 为 `glance` + `perk`（kinds=`perk:3, glance:3`）。例：cycle3 `Nap: off reason=tray elapsed=0.9s poseOut=blend` → `Ambient: perk personality=小太阳` → `NapPose: self joint overrides cleared`。本轮样本未随机到 `sway`，但三类动作共用同一 `busy` 门控，修复同时覆盖。
- **修复**：ambient 的 `busy` 条件加入 `napPoseBlend > 0.0f`（+2 行注释，条件跨行重排）。备份 `build\qban_v1\_backup_shell_pre_ambientwake.cpp`（186,608 B）。只改微行为状态机门控，不改微行为权重/时长/表情、不改注视抑制、不改其它忙态条件、不动模型与 `wg3d.dll`。
- **修复后实测**：
  - `actions/ambient_wake_fixed_v3543.log`：同样 8 轮，`cycles_with_ambient_before_pose_cleared=0`，且 `NapPose: ... cleared` 之后到下一轮打盹前仍统计到 12 次 `Ambient:`（`ambient_after_cleared=12`），说明只是让出 0.28 s 缓出窗口，缓出结束后微行为照常触发。
  - 回归：`_test_startup_greet_nodrag.py startup_nodrag_reg_v3543` 普通启动仍 `Wave: triggered by greeting` → `Wave: chain RightArm ready`；`_probe_wake_gaze.py wake_gaze_reg_v3543` 6/6 轮 `cycles_with_gaze_active_before_pose_cleared=0`；`_probe_startup_drag.py startup_drag_reg_v3543g` 1.91 s 起按住到 6.35 s 后只记 `Wave: greeting skipped (dragging)`，无 `Wave: triggered by greeting`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3543.txt`，`actions_release/summary.json` 8 键）。
- **探针加固（仅测试脚本）**：`_probe_startup_drag.py` 发现分层窗口的透明像素会把鼠标命中透传到背景，原“22%/90% 空白区”在冷启动/焦点变化时偶发点不到鲸鱼娘窗口；现改为用 `WindowFromPoint` 选验证过的不透明下身点（本次落在 50%/90% `(1592,984)`，日志无 `pick:`/`Pat:`），并等 `Hit mask ready` 后才按下、把按住窗口延到 perf 6.35 s 以覆盖冷启动滞后。v3.5.42 的修复与旧结论不受影响，仅提升复测稳定性。
- **边界**：本轮只给环境微行为门控补 `napPoseBlend > 0.0f`；未改打盹前就设置、唤醒后仍可能残留的 `ambientLookUntil`（如睡前刚触发 glance，醒来缓出结束后仍可能在剩余时间内侧看），也未改睡眠中照顾唤醒缓出内立即可见粒子/表情的旧边界；均未定性为缺陷。只实测 450×660。

## 转圈/跳跃开始时已在播放的挥手会继续转着/跳着挥手（v3.5.44-qban）

「深挖bug」继续审计挥手 `waveUntil` 与主动作的互斥：v3.5.35 已在空投开始时取消正在播放的挥手（`Wave: cancelled (drop)`），v3.5.38 已在转圈/跳跃进行中拒绝新问候，但**反方向**——先「打个招呼」或摸头让挥手包络开始，0.35 秒后再点「转个圈」或「蹦一下」——`traySpin` / `trayJump` 都没有取消 `waveUntil`。结果右臂挥手 IK 继续带着爱心穿过整个旋转/跳跃。

- **缺陷（实测）**：`_probe_action_during_wave.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_SPIN_TRACE=1`、`WHALE3D_JUMP_TRACE=1`；先发 1016 托盘问候，0.35 s 后发 1023 转圈或 1024 跳跃）。
  - `bug_spin_during_wave_v3543 1023`：日志 `Wave: triggered by tray greet` → `Wave: chain RightArm ready target=(-0.250,0.990,0.098)` → `Spin: start duration=1.25s`，无取消日志；旋转到 `Spin: trace u=0.32` 时 `trace: wave_left=0.83 ... pos=1 (-0.237,0.864,0.065)`（静止位 y≈0.396），右臂仍高举、爱心随旋转淡出；抓帧 `bug_spin_during_wave_v3543_sheet.png`。
  - `bug_jump_during_wave_v3543 1024`：日志 `Jump: start duration=0.78s` 后 `Jump: trace u=0.34 hop=0.107` 时仍 `trace: wave_left=0.97 ... pos=1 (-0.238,0.863,0.064)`；抓帧 `bug_jump_during_wave_v3543_sheet.png` 可见跳起途中挥手包络仍在。
- **修复**：`hosts/win-shell/main.cpp` 的 `traySpin` 与 `trayJump` 允许分支、在 `endNap` 之前各增加同一守卫：`if (t < waveUntil) { waveUntil = t; SDL_Log("Wave: cancelled (spin)"); }`（跳跃为 `(jump)`）。沿用既有 0.50 s IK 零权淡出收臂，不瞬移手臂；转圈/跳跃本身照常立即执行，不排队不拒绝。备份 `build\qban_v1\_backup_shell_pre_actionwave.cpp`（186,883 B）。只改两处动作入口的挥手取消，不改挥手时长/IK/爱心粒子、旋转/跳跃曲线、空投取消与转圈/跳跃中拒绝问候的 v3.5.35/38 逻辑，模型与 `wg3d.dll` 未动。
- **正反实测**：
  - 修复后 `actions/spin_during_wave_fixed_v3544.log`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready ...` → `Wave: cancelled (spin)` → `Spin: start duration=1.25s`；`Spin: trace u=0.33` 时 `trace: wave_left=-0.42 ... pos=1 (-0.379,0.416,0.051)`，手已回到身侧；动作结束 0.8 s 后再发 1016 正常 `Wave: triggered by tray greet` + 新 chain。`SUMMARY triggered=2 cancelled=1 chain=2`；抓帧 `spin_during_wave_fixed_v3544_sheet.png`。
  - 修复后 `actions/jump_during_wave_fixed_v3544.log`：同样出现 `Wave: cancelled (jump)` → `Jump: start duration=0.78s`；`Jump: trace u=0.51` 时 `wave_left=-0.40 ... pos=1 (-0.377,0.426,0.052)`；落地后再问候正常。`SUMMARY triggered=2 cancelled=1 chain=2`；抓帧 `jump_during_wave_fixed_v3544_sheet.png`（动作最初约 0.5 s 为既有 IK 淡出，仍可能看到手臂回落过渡）。
  - 回归：`_probe_greet_action.py greet_spin_reg_v3544 1023` 与 `greet_jump_reg_v3544 1024` 转圈/跳跃中再点问候仍 `Greet: ignored (busy)`，动作结束后重试正常 `Wave: triggered by tray greet`；`_probe_ambient_wake.py ambient_wake_reg_v3544` 唤醒缓出窗口 `cycles_with_ambient_before_pose_cleared=0`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3544.txt`，`actions_release/summary.json` 8 键）。
- **边界**：本轮只取消转圈/跳跃开始时仍在播放的 `waveUntil` 包络（统一覆盖托盘问候、摸头、陪玩挥手；实测用托盘问候触发）；不提前清除已生成的爱心粒子（随既有生命周期淡出，与 v3.5.35 一致）；不改 0.50 s IK 淡出时长，因此动作开头仍可见手臂回落；不做 0.28 s 唤醒缓出/睡眠/空投/低打扰逻辑变更；只实测 450×660。

## 打盹/躺睡开始时已在播放的挥手会带着爱心睡去（v3.5.45-qban）

「深挖bug」沿着上一轮的动作×挥手互斥再查反方向：v3.5.35 在空投开始时取消 `waveUntil`，v3.5.44 在转圈/跳跃开始时取消 `waveUntil`，但**先「打个招呼」让挥手包络开始，0.35 秒后再点「打个盹」或「躺下睡会儿」**时，`trayNap`/`trayLie` 睡眠入口没有取消 `waveUntil`。右臂挥手 IK 在入睡最初约 1 秒仍保持高举（`wave_left=0.88` 时手部 `pos=(-0.238,0.863,0.064)`，静止位 y≈0.396），问候爱心继续在睡姿上方播放，且挥手计时会跨入睡眠、醒来若仍在 1.45 秒内会直接恢复举手。

- **缺陷（实测）**：`_probe_sleep_during_wave.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`；先发 1016 托盘问候，0.35 s 后发 1025 打盹或 1026 躺睡）。
  - `bug_nap_during_wave_v3544 1025`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready target=(-0.250,0.990,0.097)` → `Nap: on duration=30.0s face=blink`，无取消日志；`Nap: on` 后首条 trace 为 `trace: wave_left=0.88 hand=1 ... pos=1 (-0.238,0.863,0.064)`，其后 `wave_left=-0.12` 时手仍在 `(-0.250,0.852,0.096)`，直到约 1 秒后才落回 y≈0.387；抓帧 `bug_nap_during_wave_v3544_sheet.png`（第 2–3 格为盘腿入睡初段，头顶爱心仍在冒并淡出）。
  - `bug_lie_during_wave_v3544 1026`：`Lie: on duration=30.0s face=blink` 之后才出现 `Wave: finger frame unavailable on this body`（挥手链在躺睡入口后仍在安装），首条 trace `trace: wave_left=0.95 ... pos=1 (-0.238,0.865,0.064)`；抓帧 `bug_lie_during_wave_v3544_sheet.png`。
- **修复**：`hosts/win-shell/main.cpp` 在两处进入睡眠的分支各加同一守卫：`trayNap` 启动打盹的 `else` 分支、`trayLie` 的 `if (startLie)` 分支（同时覆盖直接躺下与坐睡→侧卧切换），在 `cancelCareFaceForSleep()` 之前执行 `if (t < waveUntil) { waveUntil = t; SDL_Log("Wave: cancelled (nap)"); }`（躺睡为 `(lie)`）。沿用既有 0.50 s IK 零权淡出收臂，不瞬移手臂；打盹/躺睡本身照常立即开始，不排队不拒绝。备份 `build\qban_v1\_backup_shell_pre_sleepwave.cpp`（187,592 B）。+13 行（含注释），不改挥手时长/IK/爱心粒子、睡眠姿态曲线、`pet_care.h`、模型与 `wg3d.dll`。
- **正反实测**：
  - 修复后 `actions/nap_during_wave_fixed_v3545.log`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready ...` → `Wave: cancelled (nap)` → `Nap: on duration=30.0s face=blink`；`Nap: on` 后首条 trace 为 `trace: wave_left=-0.18 ... pos=1 (-0.277,0.749,0.108)`，下一次采样 `wave_left=-1.18 ... pos=1 (-0.276,0.397,0.164)`（手套回到身侧）；`SUMMARY triggered=1 cancelled=1 chain=1`；抓帧 `nap_during_wave_fixed_v3545_sheet.png`。
  - 修复后 `actions/lie_during_wave_fixed_v3545.log`：`Wave: cancelled (lie)` → `Lie: on duration=30.0s face=blink`，不再出现 `Nap: on` 后的 `Wave: finger frame unavailable` 延迟安装；`Lie: on` 后首条 trace `wave_left=0.00 ... pos=1 (-0.238,0.864,0.069)`（0.50 s IK 淡出起点），下一次 `wave_left=-1.02 ... pos=1 (-0.276,0.400,0.166)`；`SUMMARY triggered=1 cancelled=1 chain=1`；抓帧 `lie_during_wave_fixed_v3545_sheet.png`。
  - 回归：`_probe_ambient_wake.py ambient_wake_reg_v3545` 正常 8 轮打盹/唤醒，`cycles_with_ambient_before_pose_cleared=0`、`post_cycles=8`、`ambient_after_cleared=19`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3545.txt`）。
- **边界**：本轮只取消打盹/躺睡开始时仍在播放的 `waveUntil`（统一覆盖托盘问候、摸头、陪玩挥手；实测用托盘问候触发）；不提前清除已生成的爱心粒子（随既有生命周期淡出，与 v3.5.35/v3.5.44 一致）；不缩短 0.50 s IK 淡出，因此入睡头 0.5 秒仍可见手臂从挥手位回落；未改 `ambientLookUntil` 跨睡眠残留、睡眠中照顾唤醒缓出内粒子/表情等旧候选；只实测 450×660。

## 打盹前触发的环境侧看会在醒来缓出后沿旧方向恢复（v3.5.46-qban）

「深挖bug」继续沿睡眠×注视边界收口：v3.5.29 让残留环境注视在打盹/躺睡期间不再驱动头部，v3.5.41 又把 `napPoseBlend > 0.0f` 的 0.28 秒唤醒缓出纳入 `gazeSuppressed`，但**睡前环境微行为 `glance` 写入的 `ambientLookUntil = t + 2.3f` 从未在醒来时清除**。若角色刚随机侧看（<2.3 秒前）、主人短打盹后马上叫醒，缓出结束的一帧旧计时仍有效，头部会在没有任何新环境动作的情况下立刻以满权重 0.55 转回睡前那个方向。

- **缺陷（实测）**：`_probe_ambient_glance_nap.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=1`、`WHALE3D_AMBIENT_FIRST=4.6`、`WHALE3D_AMBIENT_GAP=30`、`WHALE3D_FACE=open`、`WHALE3D_NAP_SECONDS=30`、`WHALE3D_LOOKAT_TRACE=1`、`WHALE3D_GAZE_TRACE=1`；鼠标固定在窗口外 `(2,2)`，等待日志出现 `Ambient: glance` 后立刻发 1025 打盹，0.58 s 后发 1025 叫醒，再观察缓出后的 `look:`）。
  - `bug_ambient_glance_nap_v3545`：第 1 次尝试即命中 `Ambient: glance x=-0.41 y=0.24 personality=小太阳` → `Nap: on duration=30.0s` → `Nap: off reason=tray elapsed=0.8s poseOut=blend` → `NapPose: self joint overrides cleared`；缓出结束后两条 `look:` 为 `active=1 weight=0.30 gaze=(-0.56,0.40)`、`active=1 weight=0.55 gaze=(-0.41,0.24)`，最终 gaze 精确回到睡前 glance 的 `(-0.41,0.24)`，`SUMMARY glance=(-0.41,0.24) post_cleared_look=2 stale_look=2 max_weight=0.55`；期间没有任何新的 `Ambient:` 日志。抓帧 `bug_ambient_glance_nap_v3545_sheet.png`。
- **修复**：`hosts/win-shell/main.cpp` 的 `endNap` lambda 在 `if (!napping) return;` 之后、`napping = false;` 之前加一行 `ambientLookUntil = -1.0f;`（+3 行注释）。醒来时（计时/托盘/点击/照顾/问候等所有走 `endNap` 的路径，含坐睡→侧卧切换）一律作废睡前遗留的环境侧看计时；不改 `gazeSuppressed`、鼠标跟随、新环境 glance 的 2.3 秒有效窗口或 `ambientNextAt` 调度。备份 `build\qban_v1\_backup_shell_pre_napambient.cpp`（188,290 B）。模型与 `wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/ambient_glance_nap_fixed_v3546.log`：`Ambient: glance x=-0.25 y=0.05` → `Nap: on` → `Nap: off ... poseOut=blend` → `NapPose: self joint overrides cleared`，缓出后 `look: active=0 weight=0.00 gaze=(-1.00,0.85) layer=0.00 axis=1 (0.00,0.01,1.00)`；`SUMMARY glance=(-0.25,0.05) post_cleared_look=1 stale_look=0 max_weight=0.00`；抓帧 `ambient_glance_nap_fixed_v3546_sheet.png`。
  - 回归：`_probe_wake_gaze.py wake_gaze_reg_v3546` 6 轮唤醒缓出期间 `cycles_with_gaze_active_before_pose_cleared=0`，缓出后鼠标注视仍恢复 `look: active=1 weight=0.30 gaze=(0.75,0.84)`；`_probe_ambient_wake.py ambient_wake_reg_v3546` 8 轮正常，`cycles_with_ambient_before_pose_cleared=0`、`post_cycles=8`、`ambient_after_cleared=20`（醒来后新环境微行为照常触发）；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3546.txt`）。
- **边界**：本轮只在 `endNap` 醒来路径清除睡前遗留的 `ambientLookUntil`；未改打盹/躺睡期间的 `gazeSuppressed`、唤醒缓出 0.28 秒、醒来后的新 glance（`ambientNextAt` 仍按原调度）或鼠标注视；未改输入区让位/免打扰期间被压制但不跨状态的旧计时（同一类残留未定性），未改睡眠中照顾唤醒缓出内粒子/表情旧候选；只实测 450×660。

## 免打扰关掉后，被打断的环境侧看会沿旧方向满权重恢复（v3.5.47-qban）

v3.5.46 只在 `endNap` 醒来时清除睡前遗留的 `ambientLookUntil`，但同一类「压制期间只暂停、解除后旧计时复活」还存在于**任意注视压制源**：环境 `Ambient: glance` 写入 2.3 秒侧看计时后，如果主人开启免打扰（或全屏/输入区 typing 让 `quietNow=true`，或按住拖拽 `dragging=true`）超过几百毫秒再解除，旧计时尚未过期，`gazeSuppressed`/`quietNow` 一撤，头部立刻以满权重 0.55 沿旧 glance 方向侧看，期间没有任何新的环境动作。

- **缺陷（实测）**：`_probe_ambient_glance_dnd.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=1`、`WHALE3D_AMBIENT_FIRST=4.6`、`WHALE3D_AMBIENT_GAP=30`、`WHALE3D_FACE=open`、`WHALE3D_LOOKAT_TRACE=1`、`WHALE3D_GAZE_TRACE=1`、`WHALE3D_DND_FILE` 指向临时文件；鼠标固定在窗口外 `(2,2)`，出现 `Ambient: glance` 后立刻发 1022 开免打扰，0.55 s 后发 1022 关免打扰）。
  - `bug_ambient_glance_dnd_v3546`：第 1 次尝试命中 `Ambient: glance x=0.22 y=0.19 personality=小太阳` → `LowDisturb: dnd on` → `LowDisturb: dnd off`；关免打扰后 1 条 `look: active=1 weight=0.55 gaze=(0.22,0.19) layer=0.00 axis=1 (0.09,0.35,0.93)`，gaze 精确回到旧 glance，`SUMMARY glance=(0.22,0.19) post_dnd_off_look=1 stale_look=1 max_weight=0.55`，期间无新 `Ambient:`；抓帧 `bug_ambient_glance_dnd_v3546_sheet.png`。
- **修复**：`hosts/win-shell/main.cpp` 去掉 v3.5.46 只写在 `endNap` 里的那 4 行清除，把不变量上移到 `const bool quietNow = ...;` 之后（环境状态机与注视块之前，每帧执行、不受 emoGaze 分支影响）：`if (napping || napPoseBlend > 0.0f || dragging || quietNow) ambientLookUntil = -1.0f;`（+5 行注释）。任何压制注视的状态（打盹/躺睡、唤醒缓出、拖拽、免打扰、全屏自动隐藏、输入区 typing）期间都作废待执行的环境侧看计时，解除后不会沿旧方向恢复；不改 `gazeSuppressed` 权重、鼠标跟随、未被打断的 glance 2.3 秒有效窗口或 `ambientNextAt` 调度。备份 `build\qban_v1\_backup_shell_pre_glancequiet.cpp`（188,584 B）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/ambient_glance_dnd_fixed_v3547.log`：`Ambient: glance x=-0.57 y=0.24` → `LowDisturb: dnd on` → `LowDisturb: dnd off`；解除后两条 `look:` 均 `active=0 weight=0.00`，`SUMMARY glance=(-0.57,0.24) post_dnd_off_look=2 stale_look=0 max_weight=0.00`；抓帧 `ambient_glance_dnd_fixed_v3547_sheet.png`。
  - 正向对照 `actions/ambient_glance_control_v3547.log`（不打断 normal glance）：`Ambient: glance x=-0.47 y=-0.12` → `look: active=1 weight=0.49 gaze=(-0.43,-0.11)`、`look: active=1 weight=0.55 gaze=(-0.47,-0.12)`，`SUMMARY glance=(-0.47,-0.12) look_after=2 glance_driven=2 max_weight=0.55`，`VERDICT PASS`，说明守卫生效但正常环境侧看未被误杀。
  - 回归：`_probe_ambient_glance_nap.py ambient_glance_nap_reg_v3547` 睡前侧看短打盹醒来仍 `post_cleared_look=2 stale_look=0 max_weight=0.00`（v3.5.46 修复由同一守卫覆盖）；`_probe_wake_gaze.py wake_gaze_reg_v3547` 6 轮 `cycles_with_gaze_active_before_pose_cleared=0`；`_probe_ambient_wake.py ambient_wake_reg_v3547` 8 轮正常，`cycles_with_ambient_before_pose_cleared=0`、`post_cycles=8`、`ambient_after_cleared=17`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3547.txt`）。
- **边界**：本轮把清除时机从 `endNap` 推广到所有注视压制状态；免打扰路径有修复前后对照与抓帧，打盹/躺睡路径有回归；拖拽、输入区 typing、全屏自动隐藏共用同一个每帧 `if` 条件但未单独做「旧 glance 被打断再恢复」的前后对照（只验证 DND 与既有回归）；不改未被打断 glance 的 2.3 秒窗口与调度，不改睡眠中照顾唤醒缓出内粒子/表情旧候选，只实测 450×660。

## 睡眠中点「打个招呼」在唤醒缓出未完成时就冒爱心挥手（v3.5.48-qban）

v3.5.38 已经禁止问候落在刚醒的 0.28 秒缓出里（`Greet: ignored (waking)`），理由是她仍盘腿坐着、Z 还在淡出时冒爱心/装挥手 IK 很违和；但**睡眠中直接点托盘「打个招呼」**走的是另一条分支：`trayGreet` 在 `napping` 为真时先 `endNap("greet")`（`smoothOut=true`，`napPoseBlend` 需 0.28 秒从 1 降到 0），却紧接着同一帧就设 `waveUntil=t+1.8`、`spawnBurst(...Heart,9)` 并装入右臂挥手 IK，和 v3.5.38 守住的场景是同一个问题。

- **缺陷（实测）**：新增 `_probe_nap_greet_fade.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_NAP_SECONDS=30`；1025 打盹 0.9 s 后发 1016 打招呼，连续抓帧）。
  - 修复前 `bug_nap_greet_fade_v3547`：日志顺序为 `Nap: off reason=greet elapsed=1.0s poseOut=blend` → `Wave: triggered by tray greet` → `Wave: chain RightArm ready target=(-0.250,0.990,0.088)` → `NapPose: self joint overrides cleared` → `Wave: finger frame unavailable on this body`，`SUMMARY greet_off=True wave_before_pose_cleared=True chain_before_pose_cleared=True triggered=1`，`ORDER greet_off=38 wave_trigger=39 wave_chain=40 pose_cleared=42`；抓帧 `bug_nap_greet_fade_v3547_sheet.png` 可见 Z 还在淡出、爱心已经冒出。
- **修复**：`hosts/win-shell/main.cpp` 新增 `bool wakeGreetPending = false;`；托盘「打个招呼」在 `napping` 分支只调用 `endNap("greet")` 并置 `wakeGreetPending=true`，记 `Greet: deferred (waking)`；在挥手块内待 `napPoseBlend <= 0.0f` 后再判断（若又睡回去记 `Greet: cancelled (sleeping)`；若正处于空投/转圈/跳跃/拖拽则记 `Greet: cancelled (busy)`），否则才设置 `waveUntil=t+1.8`、冒 9 颗爱心并记 `Wave: triggered by tray greet (deferred)`。清醒时托盘问候分支不变，并清掉可能残留的待触发标记。备份 `build\qban_v1\_backup_shell_pre_napgreet.cpp`（188,714 B）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/nap_greet_deferred_v3548.log`：`Nap: off reason=greet` → `Greet: deferred (waking)` → `NapPose: self joint overrides cleared` → `Wave: triggered by tray greet (deferred)` → `Wave: chain RightArm ready`；`SUMMARY greet_off=True wave_before_pose_cleared=False chain_before_pose_cleared=False triggered=1`；`ORDER greet_off=38 pose_cleared=40 wave_trigger=41 wave_chain=42`；抓帧 `nap_greet_deferred_v3548_sheet.png` 中 70/180 ms 帧仍坐着且无爱心，约 300 ms 坐姿消失后才出现爱心与挥手。
  - 取消路径：`_probe_nap_greet_drag.py`（打盹 → 1016 问候 → 0.05 s 后按住她拖拽）`nap_greet_drag_cancel_v3548`：`Greet: deferred (waking)` → `NapPose: self joint overrides cleared` → `Greet: cancelled (busy)`，`SUMMARY deferred=True cancelled=True wave_triggers=0 chain=False`，无挥手/无爱心。
  - 缓出期间其它动作仍被拒：`_probe_nap_greet_busy.py`（打盹 → 1016 → 0.06 s 发 1023 转圈）`nap_greet_busy_cancel_v3548`：`Spin: ignored (waking)` → `NapPose: self joint overrides cleared` → `Wave: triggered by tray greet (deferred)`，`SUMMARY deferred=True cancelled=False wave_triggers=1 chain=True`；说明转圈被拒后待触发问候仍按预期落位。
  - 清醒问候回归：`_probe_greet_action.py greet_spin_reg_v3548 1023`，转圈中 `Greet: ignored (busy)`，转圈结束后再次 1016 立即 `Wave: triggered by tray greet` + `Wave: chain RightArm ready`；`_probe_greet_dnd.py greet_dnd_reg_v3548` 启动问好在免打扰下跳过、恢复免打扰状态、`full wave triggers: 0`。
  - 发布回归：`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3548.txt`）。
- **边界**：本轮只改托盘「打个招呼」在睡眠中的唤醒路径；睡眠中点击头部（`pick: head` 分支）仍保留「醒来 + 摸头」原逻辑，本轮未改也未单独立项实测；未改照顾唤醒缓出内粒子/表情旧候选、`surprised` 表现或低打扰规则；只实测 450×660。

## 睡眠中点击头部在唤醒缓出未完成时就冒爱心挥手（v3.5.49-qban）

v3.5.39 已给清醒时点醒缓出窗口内的头部点击加了 `Pat: ignored (waking)` 守卫，避免仍盘腿坐着/Z 未散时冒爱心、装挥手 IK；但**睡眠中直接点击头部**时 `napping` 为真走到另一条分支：`pick` 块当场 `spawnBurst(...Heart,9)`、设 `waveUntil=t+1.5` 并输出 `Wave: triggered by head pat`，随后同帧末尾的 `napWakeRequested` 才调用 `endNap("click")` 开始 0.28 秒坐姿缓出。这是 v3.5.48 托盘问候同类问题的最后一条显式唤醒路径。

- **缺陷（实测）**：新增 `_probe_nap_pat_fade.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_NAP_SECONDS=30`；1025 打盹 0.9 s 后用 `ClientToScreen` 定位坐姿头部 client `(225,350)` 做 40 ms 真实左键点击，连续抓帧）。
  - 修复前 `bug_nap_pat_fade_v3548`：第 1 次尝试即命中 `pick: joint=Head(proximity) dist=0.000 kind=head`；日志顺序 38 `pick` → 39 `Wave: triggered by head pat` → 40 `Care: pat ok: mood=82 (+2) exp=2/50 intimacy=11` → 41 `Nap: off reason=click elapsed=1.2s poseOut=blend` → 42 `Wave: chain RightArm ready target=(-0.250,0.990,0.092)` → 44 `NapPose: self joint overrides cleared` → 45 `Wave: finger frame unavailable on this body`；`ORDER click_off=40 wave_trigger=38 wave_chain=41 pose_cleared=43`，`SUMMARY click_off=True wave_before_pose_cleared=False chain_before_pose_cleared=True triggered=1`（触发与装链都早于缓出清除）；抓帧 `bug_nap_pat_fade_v3548_sheet.png`。
- **修复**：`hosts/win-shell/main.cpp` 新增 `bool wakePatPending = false;`；`pick` 块中 `head && napping` 时保留 `pick:` 日志与 `Care: pat ok` 即时结算（数值/冷却不变），只记 `Pat: deferred (waking)` 并置 `wakePatPending=true`，跳过爱心粒子与 `waveUntil`；清醒分支不变。在挥手块内待 `napPoseBlend <= 0.0f` 再判断：若又睡回去记 `Pat: cancelled (sleeping)`；若正处空投/转圈/跳跃/拖拽记 `Pat: cancelled (busy)`；否则 `spawnBurst(...Heart,9)`，`waveOn` 时设 `waveUntil=t+1.5f` 并记 `Wave: triggered by head pat (deferred)`。非头部 body 点击的 Circle 粒子与醒后站立点击不变。备份 `build\qban_v1\_backup_shell_pre_nappat.cpp`（190,159 B / `A0FDC1CF6490428D28EED451A13C2F6B0F3BEE4071940691E30598D81A7939B4`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/nap_pat_deferred_v3549.log`：38 `pick: joint=Head(proximity) ... kind=head` → 39 `Pat: deferred (waking)` → 40 `Care: pat ok: mood=82 (+2) exp=2/50 intimacy=11` → 41 `Nap: off reason=click ... poseOut=blend` → 43 `NapPose: self joint overrides cleared` → 44 `Wave: triggered by head pat (deferred)` → 45 `Wave: chain RightArm ready`；`SUMMARY click_off=True wave_before_pose_cleared=False chain_before_pose_cleared=False triggered=1`，`ORDER click_off=40 wave_trigger=43 wave_chain=44 pose_cleared=42`；抓帧 `nap_pat_deferred_v3549_sheet.png`。
  - 取消路径：`_probe_nap_pat_drag.py`（打盹 → 真实按下坐姿头部后 0.06 s 拖拽并按住过缓出）`nap_pat_drag_cancel_v3549`：`pick` → `Pat: deferred (waking)` → `Care: pat ok` → `Nap: off reason=click` → `NapPose: self joint overrides cleared` → `Pat: cancelled (busy)`，`SUMMARY deferred=True care_pat=True cancelled=True wave_triggers=0 chain=False ok=True`，无挥手/无爱心。
  - 回归：`_probe_pat_action.py pat_spin_reg_v3549 1023 0.12` 站立摸头校准仍 `Wave: triggered by head pat` + `Care: pat ok`（`pat log count before/after 1 1`），转圈中点头只记 `Pat: ignored (busy)`；`_probe_nap_greet_fade.py nap_greet_reg_v3549` 睡眠托盘问候仍 `cleared=41 wave=42 chain=43`、`wave_before_pose_cleared=False`；`_test_nap_click_wake.py` 睡眠点击仍 `Nap: off reason=click ... poseOut=blend`、之后站立点击可 `pick: joint=Head(proximity)`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3549.txt`）。
- **边界**：本轮只改睡眠中头部点击（`head && napping`）的爱心/挥手时机；非头部 body 点击睡前仍立即冒 Circle 粒子（既有唤醒反馈，未改）；摸头数值、亲密度与冷却仍在点击当下结算，即使随后拖拽取消待触发爱心/挥手；未改照顾唤醒缓出内粒子/表情旧候选、`surprised` 表现或低打扰规则；只实测 450×660。

## 睡眠中成功照顾在唤醒缓出未完成时就冒粒子/切表情/挥手（v3.5.50-qban）

v3.5.48/49 关闭了睡眠中托盘问候与头部点击在 0.28 秒唤醒缓出内提前冒爱心/挥手的路径；但 `careCmd` 块仍有一条：睡眠中成功喂食/清洁/玩耍/工作（`cr.ok && napping && cmd != kCyclePersonality`）先 `endNap("care")`，随后**同帧**执行 `fx.spawnBurst`、`dynamics.applyImpulse`、`careFace` 2.4 秒表情覆盖，以及 `kPlay` 的 `waveUntil=t+1.4f`。抓帧可见盘腿 Z 未散就出现爱心/表情，`kPlay` 的右臂 IK 链路在 `NapPose: self joint overrides cleared` 之前就就绪。

- **缺陷（实测）**：新增 `_probe_nap_care_fade.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_NAP_SECONDS=30`；1025 打盹 0.9 s 后 `PostMessage` 1019 玩耍，50/130/230/330/480/780 ms 连续抓帧）。
  - 修复前 `bug_nap_care_fade_v3549`：38 `Care: play ok: mood=95 hunger=76 clean=83 energy=75 exp=8/50 intimacy=12` → 39 `Nap: off reason=care elapsed=1.1s poseOut=blend` → 40 `Wave: chain RightArm ready target=(-0.250,0.990,0.088)` → 43 `NapPose: self joint overrides cleared`；`SUMMARY nap_off=39 care_ok=38 deferred=None cleared=43 resumed=None first_chain=40 chain_before_cleared=True`，`ORDER care_ok=38 nap_off=39 cleared=43 chain=40`；抓帧 `bug_nap_care_fade_v3549_sheet.png`（50 ms 帧盘腿 Z 旁已有爱心）。
- **修复**：`hosts/win-shell/main.cpp` 新增 `int wakeCarePending = 0;`；把 `cr.ok` 后的粒子（feed 6 Heart / clean 9 Circle / play 9 Heart + `waveUntil=t+1.4f` / work 5 Ring）、`applyImpulse`、`careFace`（work `open`、其余 `smile`，2.4 秒，记住 `careRestoreFace`）提取为 lambda `applyCareVisual(act, now)`，并在 `kPlay` 设 `waveUntil` 时补 `Wave: triggered by care play` 日志。`careCmd` 中成功照顾仍即时 `care.apply`、写档、刷新面板与升级日志；若 `napPoseBlend > 0.0f`（睡眠中或唤醒缓出内）只记 `Care: deferred (waking)` 并暂存 `wakeCarePending`，否则立刻调用 `applyCareVisual`。挥手块内待 `napPoseBlend <= 0.0f` 再处理：又睡回去记 `Care: cancelled (sleeping)`；空投/转圈/跳跃/拖拽中记 `Care: cancelled (busy)`；否则记 `Care: visuals resumed` 并 `applyCareVisual(pending, t)`。备份 `build\qban_v1\_backup_shell_pre_napcare.cpp`（191,583 B / `F2C1D3943B324ED569F6830E06AFF2B488B3722FA9247C768420DDBD7D035F0B`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/nap_care_deferred_v3550.log`（1019 玩耍）：38 `Care: play ok: mood=95 hunger=76 clean=83 energy=75 exp=8/50 intimacy=12` → 39 `Nap: off reason=care ... poseOut=blend` → 40 `Care: deferred (waking)` → 42 `NapPose: self joint overrides cleared` → 43 `Care: visuals resumed` → 44 `Wave: triggered by care play` → 45 `Wave: chain RightArm ready`；`SUMMARY nap_off=39 care_ok=38 deferred=40 cleared=42 resumed=43 first_chain=45 chain_before_cleared=False`，`ORDER care_ok=38 nap_off=39 cleared=42 chain=45`；抓帧 `nap_care_deferred_v3550_sheet.png`（50/130 ms 帧盘腿/起身过渡时无新爱心，缓出结束后才冒爱心）。
  - 喂食同类：`nap_care_feed_v3550`：38 `Care: feed ok` → 39 `Nap: off reason=care` → 40 `Care: deferred (waking)` → 42 `cleared` → 43 `Care: visuals resumed`，无 `Wave: chain`。
  - 取消路径：`_probe_nap_care_drag.py`（打盹中 1019 玩耍，50 ms 后在身体处真实按下并拖拽过缓出）`nap_care_drag_cancel_v3550`：`Care: play ok` → `Nap: off reason=care` → `Care: deferred (waking)` → `NapPose: self joint overrides cleared` → `Care: cancelled (busy)`；`SUMMARY care_play=True deferred=True cancelled=True resumed=False wave_triggers=0 chain=False ok=True`，无挥手/无延迟爱心。
  - 回归：`_probe_care_awake_reg.py care_awake_play_reg_v3550` 清醒玩耍仍即时 `Care: play ok`（32）→ `Wave: triggered by care play`（33）→ `Wave: chain`（34），无 `Care: deferred`；`_probe_nap_care_reject.py nap_care_reject_reg_v3550` 冷却中拒绝 play、人格切换仍保持睡眠（`still_asleep=True`），有效 feed 才 `Nap: off reason=care` → `Care: deferred (waking)` → `Care: visuals resumed`；`_probe_nap_pat_fade.py nap_pat_reg_v3550` 睡眠头部点击仍 `cleared=43` 后 `wave_trigger=44`/`chain=45`；`_test_nap_click_wake.py` 睡眠点击仍 `Nap: off reason=click ... poseOut=blend`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3550.txt`）。
- **边界**：本轮只改成功照顾在睡眠/唤醒缓出内的视觉时机；数值、金币、经验、冷却、存档与面板仍即时结算，即使随后拖拽取消视觉；`kCyclePersonality` 与拒绝的照顾不进延迟队列，也不会唤醒；未改 `surprised` 表现、低打扰规则、非头部点击粒子或 `trayNap` 等其他候选；只实测 450×660。

## 睡眠中非头部身体点击在唤醒缓出未完成时就冒 Circle 粒子（v3.5.51-qban）

v3.5.48/49/50 依次关闭了睡眠中托盘问候、头部点击与成功照顾在 0.28 秒唤醒缓出内提前冒爱心/表情/挥手的路径；但 `pick` 块对**非头部身体点击**仍走即时分支：睡眠中 `napping=true` 点中身体（`picked || headHint` 且 `head=false`）会立刻 `fx.spawnBurst(0, 1.18, -0.06, Circle, 5)`，与同帧末尾的 `endNap("click")` 0.28 秒缓出并行；清醒后再点头部唤醒的缓出窗口内点身体也会立刻冒同样粒子。抓帧可见盘腿 Z 未散时身上已冒 5 颗黄色 Circle。

- **缺陷（实测）**：新增 `_probe_nap_body_fade.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_NAP_SECONDS=30`；1025 打盹 0.9 s 后用 `ClientToScreen` 定位坐姿身体 client `(225,470)` 做 40 ms 真实左键点击；坐标扫描确认 470 命中 `pick: joint=leftShoulder dist=3.336 kind=body`，430 命中头部、500 落在透明区）。
  - 修复前 `bug_nap_body_fade_v3550`：37 `pick: joint=leftShoulder dist=3.336 kind=body` → 38 `Nap: off reason=click elapsed=1.1s poseOut=blend` → 42 `NapPose: self joint overrides cleared`，期间无延迟日志；抓帧 `bug_nap_body_fade_v3550_sheet.png`（50 ms 帧盘腿 Z 上方已有黄色 Circle）。
- **修复**：`hosts/win-shell/main.cpp` 新增 `bool wakeBodyPending = false;`；`pick` 块的 `!head && (napping || napPoseBlend > 0.0f)` 分支只记 `pick:` 日志与 `Tap: deferred (waking)` 并置 pending，跳过即时 `spawnBurst(...Circle,5)`；头部点击走原有 `Pat: deferred (waking)` / `Pat: ignored (waking)` 不变。挥手块内待 `napPoseBlend <= 0.0f` 再处理：又睡回去记 `Tap: cancelled (sleeping)`；空投/转圈/跳跃/拖拽中记 `Tap: cancelled (busy)`；否则记 `Tap: visuals resumed` 并 `spawnBurst(0, 1.18, -0.06, Circle, 5)`。备份 `build\qban_v1\_backup_shell_pre_napbody.cpp`（192,911 B / `0A8AB8D8E7EB30B066AD7EA9A43B1B1058D55BB931E3DF494166E67104B60E53`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/nap_body_deferred_v3551.log`：37 `pick: joint=leftShoulder dist=3.336 kind=body` → 38 `Tap: deferred (waking)` → 39 `Nap: off reason=click ... poseOut=blend` → 42 `NapPose: self joint overrides cleared` → 43 `Tap: visuals resumed`；`SUMMARY y=470 pick=37 kind=body off=39 tap_deferred=38 cleared=42 tap_resumed=43 pick_before_cleared=True resumed_before_cleared=False`；抓帧 `nap_body_deferred_v3551_sheet.png`（50 ms 帧仍盘腿 Z 无粒子，缓出后才冒 Circle）。
  - 取消路径：`_probe_nap_body_drag.py`（打盹 → 真实按住坐姿身体后 0.06 s 拖拽并按住过缓出）`nap_body_drag_cancel_v3551`：`pick kind=body` → `Tap: deferred (waking)` → `Nap: off reason=click` → `NapPose: self joint overrides cleared` → `Tap: cancelled (busy)`，`SUMMARY deferred=True cancelled=True resumed=False ok=True`，无延迟粒子。
  - 回归：`_probe_body_awake_reg.py body_awake_reg_v3551` 清醒身体点击仍 `pick: joint=leftShoulder dist=3.271 kind=body` 且无 `Tap:` 延迟日志；`_probe_nap_pat_fade.py nap_pat_reg_v3551` 睡眠头部点击仍 `click_off=39`、`pose_cleared=42`、`wave_trigger=43`、`chain=44`；`_probe_nap_care_fade.py nap_care_reg_v3551 1019` 仍 `care_ok=38` → `nap_off=39` → `deferred=40` → `cleared=41` → `resumed=42` → `chain=44`、`chain_before_cleared=False`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3551.txt`）。
- **边界**：本轮只改非头部身体点击的 5 颗 Circle 粒子时机；点击本身仍在按下当下唤醒（`Nap: off reason=click ... poseOut=blend`），`MOUSE_BUTTON_DOWN` 的 `applyImpulse(0.75)` 按压反馈保持既有行为；头部点击、睡眠中成功照顾、托盘问候、清醒身体点击均不变；未改 `surprised` 表现、低打扰规则或 `trayNap` 等其他候选；只实测 450×660。

## 转圈/跳跃进行中照顾动作仍被接受并冒爱心/挥手（v3.5.52-qban）

v3.5.36 起空投坠落途中已拒绝照顾请求（`Care: ignored (busy)`），v3.5.39 起转圈/跳跃中点击头部记 `Pat: ignored (busy)`，v3.5.44 起转圈/跳跃开始时会取消已播放的挥手；但 `careCmd` 块只检查了 `dropIn.flag.load() || dropIn.active`，没有检查 `spinStart`/`jumpStart`。因此转圈或蹦一下进行中点「陪玩」会立即 `care.apply` 成功、冒 9 颗爱心、切笑脸并在旋转/腾空途中装挥手 IK，形成“边转圈边挥手冒心”的叠动作。

- **缺陷（实测）**：新增 `_probe_care_spin_busy.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_SPIN_TRACE=1`、`WHALE3D_JUMP_TRACE=1`、`WHALE3D_CARE_FILE=<tag>.care`；先 PostMessage `1023` 转圈，0.14 s 后 PostMessage `1019` 陪玩，按 50–670 ms 抓帧）。
  - 修复前 `bug_care_spin_v3551`：32 `Spin: start duration=1.25s` → 37 `Care: play ok: mood=95 ... coins=30` → 38 `Wave: triggered by care play` → 39 `Wave: chain RightArm ready ...` → 48 `Spin: done elapsed=1.27s`；`SUMMARY action_id=1023 start=32 care_ok=37 ignored=None wave_trig=38 chain=39 done=48 care_during_action=True wave_during_action=True`；抓帧 `bug_care_spin_v3551_sheet.png`（旋转 140–420 ms 帧头顶已有粉色爱心，`bug_care_spin_v3551_02_care_50ms.png` 等单帧可查）。
- **修复**：`hosts/win-shell/main.cpp` 的 `careCmd` 忙碌守卫扩展为 `dropIn.flag.load() || dropIn.active || spinStart >= 0.0f || jumpStart >= 0.0f`，命中即记 `Care: ignored (busy)`，在 `care.apply` 之前返回，不扣金币/冷却、不写照顾存档、不冒粒子、不改表情/挥手。备份 `build\qban_v1\_backup_shell_pre_carespin.cpp`（194,111 B / `E0B13943AE37D431100CCC91C67C69432E192B9F8298A465F2578AFFC76C8DEC`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 转圈修复后 `actions/care_spin_fixed_v3552.log`：32 `Spin: start` → 38 `Care: requested from the tray: play` → 38 `Care: ignored (busy)` → 46 `Spin: done`，无 `Care: play ok`、无 `Wave: triggered by care play`、无 `Wave: chain`；`SUMMARY action_id=1023 start=32 care_ok=None ignored=38 wave_trig=None chain=None done=46 care_during_action=False wave_during_action=False`；抓帧 `care_spin_fixed_v3552_sheet.png` 全程无爱心无挥手；`care_spin_fixed_v3552.care` 保持默认 `mood=79.995 coins=30 lastPlay=0.000 exp=0 dayPlay=0`（对比正常照顾 `care_awake_reg_v3552.care`：`mood=94.996 coins=30 lastPlay=1797948029 exp=8 dayPlay=1`）。
  - 跳跃修复后 `actions/care_jump_fixed_v3552.log`：32 `Jump: start duration=0.78s` → 37 `Care: ignored (busy)` → 44 `Jump: done elapsed=0.80s`，无 `Care: play ok`/`Wave:`；`SUMMARY action_id=1024 start=32 care_ok=None ignored=37 wave_trig=None chain=None done=44 care_during_action=False wave_during_action=False`；重复一次 `bug_care_jump_v3552`（同样修复后执行）得 `start=32 ignored=36 done=44`，结果一致。跳跃与转圈共用同一 `careCmd` 分支，修复前未单独抓帧。
  - 回归：`_probe_care_awake_reg.py care_awake_reg_v3552` 清醒陪玩仍 `care_ok=34` → `wave_trig=35` → `chain=36`、`deferred=False ok=True`；`_probe_nap_care_fade.py nap_care_reg_v3552 1019` 睡眠中陪玩仍 `care_ok=38` → `nap_off=39` → `deferred=40` → `cleared=43` → `resumed=44` → `chain=46`、`chain_before_cleared=False`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3552.txt`）。
- **边界**：本轮只补齐 `careCmd` 对转圈/跳跃的忙碌守卫；空投、睡眠中照顾延迟、清醒照顾、摸头守卫均沿用既有行为；非头部身体点击、`MOUSE_BUTTON_DOWN` 的 `applyImpulse(0.75)`、转圈/跳跃本身的冲量/粒子未改；动作结束（`spinStart/jumpStart` 回到 -1）后再点照顾正常执行；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。

## 启动 4 秒自动问好与进行中的照顾表情/挥起重叠（v3.5.53-qban）

启动约 4 秒的一次性自动问好已依次避开睡眠（v3.5.22）、免打扰/输入/全屏（v3.5.25）、空投（v3.5.33）、唤醒缓出（v3.5.38）、转圈/跳跃（v3.5.38）、拖动（v3.5.42）；但触发前只清 `greetPending`，没有检查 `!careFace.empty()` 或 `t < waveUntil`。用户在启动前 4 秒内点喂食/清洁/陪玩/打工，或摸头/托盘「打个招呼」，4 秒到点仍会额外 `Wave: triggered by greeting`：陪玩/托盘问候的挥手包络被重置并再冒 9 颗爱心；喂食/清洁/打工的临时表情窗口内又叠加一次启动问好挥手 + 爱心。

- **缺陷（实测）**：新增 `_probe_startup_busy_greet.py`（450×660，`WHALE3D_MULTI_INSTANCE=0`、`WHALE3D_GREET=1`、`WHALE3D_LOWDISTURB=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_CARE_FILE=<tag>.care`；窗口出现 2.65 s 后通过 `PostMessage(WM_COMMAND)` 触发动作，随后每 160 ms 抓帧）。
  - 陪玩重叠 `bug_startup_care_v3552`：`Care: play ok` → 37 `Wave: triggered by care play` → 38 `Wave: chain RightArm ready` → 42 `Wave: triggered by greeting`；`SUMMARY mode=play first_wave=37 greeting_wave=42 skipped=None overlap=True`；抓帧 `bug_startup_care_v3552_sheet.png` 可见 160–480 ms 首轮爱心散尽后，约 800 ms 又冒出第二轮启动问好爱心。
  - 喂食重叠 `bug_startup_feed_v3552`：`Care: feed ok` → 39 `Wave: triggered by greeting` → 40 `Wave: chain RightArm ready`；`SUMMARY mode=feed first_wave=None greeting_wave=39 skipped=None`；抓帧 `bug_startup_feed_v3552_sheet.png` 可见喂食爱心后又在 4 秒点冒启动问好爱心。
  - 托盘问候重叠 `bug_startup_greet_v3552`：36 `Wave: triggered by tray greet` → 37 `Wave: chain` → 42 `Wave: triggered by greeting`；`SUMMARY mode=greet first_wave=36 greeting_wave=42 skipped=None overlap=True`。
- **修复**：`hosts/win-shell/main.cpp` 的 `greetPending && t >= 4.0f` 块在 low-disturb 分支之后、正常触发之前新增两条跳过判断：`!careFace.empty()` → `SDL_Log("Wave: greeting skipped (care)")`；`t < waveUntil` → `SDL_Log("Wave: greeting skipped (waving)")`。`greetPending` 已在块首清零，按既有“跳过不补发”语义取消本次一次性问好；不重置 `waveUntil`、不再 `spawnBurst(...Heart, 9)`。备份 `build\qban_v1\_backup_shell_pre_startupbusy.cpp`（194,416 B / `AED32F4ADF60BE5FB76B780C88B2281F23144F01F03150308978194BBCE33B11`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/startupbusy_play_v3553.log`：`Care: play ok` → 38 `Wave: triggered by care play` → 43 `Wave: greeting skipped (care)`，无 `Wave: triggered by greeting`；`SUMMARY mode=play first_wave=38 greeting_wave=None skipped=43 overlap=False`；抓帧 `startupbusy_play_v3553_sheet.png` 仅首轮爱心。
  - 修复后 `actions/startupbusy_feed_v3553.log`：`Care: feed ok` → 40 `Wave: greeting skipped (care)`，无 `Wave: triggered by greeting` / 无 `Wave: chain`；`SUMMARY mode=feed first_wave=None greeting_wave=None skipped=40 overlap=False`。
  - 修复后 `actions/startupbusy_greet_v3553.log`：36 `Wave: triggered by tray greet` → 42 `Wave: greeting skipped (waving)`；`SUMMARY mode=greet first_wave=36 greeting_wave=None skipped=42 overlap=False`。
  - 正常启动回归 `actions/startup_greet_normal_v3553.log`（不触发任何动作）：38 `Wave: triggered by greeting` → `Wave: chain RightArm ready target=(-0.249,0.990,0.099)`，无 skipped；`SUMMARY mode=none greeting_wave=38 skipped=None`。
  - DND 回归 `_probe_greet_dnd.py greet_dnd_reg_v3553`：`DND_on_at_6.5s: wave_triggered= False dnd_restored= True skipped_logged= True`，关 DND 后 `full wave triggers: 0`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3553.txt`）。
- **边界**：本轮只给启动一次性问好补 `careFace`/`waveUntil` 跳过守卫；既有的睡眠、空投、转圈/跳跃、唤醒缓出、拖动、低打扰跳过分支顺序与日志保持不变；显式托盘问候/摸头/陪玩不受影响；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。

## 转圈/跳跃进行中非头部身体点击仍即时冒 Circle（v3.5.54-qban）

「深挖bug」沿 v3.5.39 摸头与 v3.5.52 照顾的主动作 busy 守卫继续排查：v3.5.39 只拦 `head && (spinStart || jumpStart)`，v3.5.52 只拦 `careCmd`；但真实鼠标点非头部身体在转圈/跳跃中仍进入 `pick` 普通分支，立即 `fx.spawnBurst(0, 1.18, -0.06, Circle, 5)`，在旋转/腾空身体上额外冒 5 颗淡黄色光点（旋转水环与跳跃起跳/落地粒子本身仍在）。

- **缺陷（实测）**：新增 `_probe_body_spin_busy.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`、`SPIN_TRACE=1`、`JUMP_TRACE=1`、`FX_TRACE=1`、`CARE_FILE=<tag>.care`；启动后 PostMessage `1023/1024`，0.18 s 后真实左键点 `(225,430)`，随后按 70–350 ms 抓帧，第 5 参数 `0` 为无点击基线）。
  - 转圈修复前 `bug_body_spin_v3553`：34 `Spin: start duration=1.25s nodes=30 self_path=1` → 37 `pick: joint=chest dist=3.312 kind=body` → 48 `Spin: done elapsed=1.27s`；`fx trace` 动作期间峰值 21；`SUMMARY ... pick_during_action=True particle_max_after_pick=21`；抓帧 `bug_body_spin_v3553_sheet.png` 170 ms 帧头部前方出现额外淡黄色 Circle（旋转水环之外）。
  - 跳跃修复前 `bug_body_jump_v3553`：34 `Jump: start duration=0.78s nodes=30 self_path=1` → 39 `pick: joint=spine dist=3.381 kind=body` → 48 `Jump: done elapsed=0.80s`；`fx trace` 点击前 4、点击后 8；`SUMMARY ... pick_during_action=True particle_max_after_pick=8`；抓帧 `bug_body_jump_v3553_sheet.png` 70 ms 帧额头前方出现额外淡黄色 Circle。
- **修复**：`hosts/win-shell/main.cpp` 的 `pick` 头部分支守卫把条件从 `head && (spinStart >= 0.0f || jumpStart >= 0.0f)` 扩为 `spinStart >= 0.0f || jumpStart >= 0.0f`，命中时按 `head` 分别写 `Pat: ignored (busy)` / `Tap: ignored (busy)`，整段 `pick:` 日志、粒子、deferred 与摸头数值均不执行。备份 `build\qban_v1\_backup_shell_pre_bodybusy.cpp`（195,035 B / `E3A64F4C8DF0BC3071A36631EE1D5554FE7B461B1A9D9EE1C84A057B540FD1B2`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 `actions/body_spin_fixed_v3554.log`：34 `Spin: start` → 39 `Tap: ignored (busy)` → 48 `Spin: done`，无 `pick:`；`SUMMARY action_id=1023 delay_ms=180 y=430 click=True start=34 pick=None kind=none ignored=39 ignored_kind=tap done=48 pick_during_action=False particle_max_during_action=14`；无点击基线 `body_spin_noclick_v3554` 为 `particle_max_during_action=18`（同一旋转水环区间，采样帧相位不同）；抓帧 `body_spin_fixed_v3554_sheet.png` 旋转中头部额外黄点消失。
  - 修复后 `actions/body_jump_fixed_v3554.log`：34 `Jump: start` → 40 `Tap: ignored (busy)` → 48 `Jump: done`，无 `pick:`；`SUMMARY action_id=1024 delay_ms=180 y=430 click=True start=34 pick=None kind=none ignored=40 ignored_kind=tap done=48 pick_during_action=False particle_max_during_action=4`，与无点击基线 `body_jump_noclick_v3554` 的 `particle_max_during_action=4` 相同（仅保留起跳/落地特效）；抓帧 `body_jump_fixed_v3554_sheet.png` 额外黄点消失。
  - 回归：`_probe_body_awake_reg.py body_awake_reg_v3554` 清醒身体点击仍 `pick: joint=leftShoulder dist=3.271 kind=body`、`SUMMARY body_pick=True deferred=False ok=True`；`_probe_pat_action.py pat_spin_reg_v3554 1023 0.12` 站立摸头仍 `Wave: triggered by head pat`，转圈中点头只记 `Pat: ignored (busy)`；`_probe_nap_body_fade.py nap_body_reg_v3554 470` 睡眠身体点击仍 `SUMMARY y=470 pick=37 kind=body off=39 tap_deferred=38 cleared=43 tap_resumed=44 pick_before_cleared=True resumed_before_cleared=False`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3554.txt`）。
- **边界**：本轮只拦转圈/跳跃进行中的非头部点击粒子；`MOUSE_BUTTON_DOWN` 的 `applyImpulse(0.75)` 按压反馈、旋转水环与跳跃起跳/落地粒子、醒来缓出内身体点击延迟（v3.5.51）、头部摸头（v3.5.39）与照顾守卫（v3.5.52）保持既有行为；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。

## 托盘双击隐藏态会短暂显示、并在设置关闭后反向切换（v3.5.55-qban）

「深挖bug」复查已知限制里的托盘双击：隐藏态双击托盘时，Windows 先派发一次 `WM_LBUTTONUP`，`shell_ui.cpp` 立即 `setWindowVisible(true)` 把桌宠显示出来；随后 `WM_LBUTTONDBLCLK` 打开阻塞式设置窗，主窗在设置期间保持可见；设置关闭后，双击尾随的第二次 `WM_LBUTTONUP` 才被处理，又把 `visible_` 从 true 切回 false（可见态双击则相反，关闭设置后桌宠消失）。用户看到隐藏桌宠闪出、停在设置窗后面，关掉设置后又莫名回到隐藏/消失，属于托盘双击“打开设置”与单击“显示/隐藏”语义冲突。

- **缺陷（实测）**：`_probe_tray_dbl_hidden.py`（真实鼠标点托盘）修复前输出 `before True` → 单次点击隐藏 `False` → 双击第一下抬起 `True`（设置 0）→ 第二次按下 `True`（设置 0）→ 第二次抬起 `True`（设置 1、设置窗打开）→ 关闭设置 `False` → 再单次点击 `True`；日志依次 `Tray visibility: visible=1` → `Settings models: ...` → `Tray visibility: visible=0`，即设置窗打开期间隐藏桌宠被强制显示，关闭设置后又被尾随抬起事件反向隐藏。
- **修复**：`hosts/win-shell/shell_ui.cpp` 与 `shell_ui.h` 记录首次 `WM_LBUTTONUP` 前的 `visible_`/`autoHidden_`；`WM_LBUTTONDBLCLK` 时若前一次抬起已翻转可见性，则先恢复原状态再 `showSettings()`，并置 `traySuppressNextUp_` 吞掉双击尾随的那次 `WM_LBUTTONUP`；`WM_LBUTTONDOWN` 清除陈旧的抑制标记，避免影响下一次真实单击。日志新增 `Tray: double-click restored visibility visible=... autoHidden=...` 与 `Tray: double-click trailing up ignored`。备份 `build\qban_v1\_backup_shellui_pre_dblclick.cpp`（52,070 B / `BB55BB69E6AC8BF6626B3577B282AB2A01AF3E465D43A9CB80118FEEED266B9E`）与 `_backup_shellui_pre_dblclick.h`（5,511 B / `10DD79E06CEA5279EFA6ADAEFAA86796C6574A4A92B46C6B197423DB573F36AF`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：新增 `_probe_tray_dbl_fix.py`（450×660，真实鼠标点托盘；hidden/visible/single 三场景）。
  - 隐藏态双击 `tray_dbl_fixed_hidden_v3555`：`before visible=1` → 单次隐藏 `0` → 第一下抬起 `1` → 第二次按下恢复 `0`（设置 0）→ 第二次抬起 `0`（设置 1）→ 关闭设置 `0` → 再单次点击 `1`；日志 `Tray visibility: visible=1` → `Tray: double-click restored visibility visible=0 autoHidden=0` → `Settings models: ...` → `Tray: double-click trailing up ignored`，设置窗期间桌宠保持隐藏，关闭后不再反向切换。
  - 可见态双击 `tray_dbl_fixed_visible_v3555`：`before visible=1` → 第一下抬起 `0` → 第二次按下恢复 `1`（设置 0）→ 第二次抬起 `1`（设置 1）→ 关闭设置 `1` → 再单次点击 `0`；设置窗期间与关闭后桌宠都保持原可见状态，下一次单击仍能隐藏。
  - 单击回归 `tray_single_reg_v3555`：`before 1` → 单次隐藏 `0` → 再次单击显示 `1`（设置 0），单击即时显示/隐藏语义不变。
  - 回归：`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3555.txt`）。
- **边界**：本轮只修托盘双击的可见性恢复与尾随抬起抑制；双击第一下抬起仍会短暂显示/隐藏到第二次按下触发 `WM_LBUTTONDBLCLK` 为止（系统双击间隔内的瞬时闪动仍属已知限制），但不再在设置窗打开期间保持错误可见性，也不会在设置关闭后反相切换；单击显示/隐藏、全屏自动隐藏、免打扰、设置窗本身、托盘菜单均未改；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。

## 打盹时切「表情」会把睡脸顶开，醒来后又丢掉所选表情（v3.5.56-qban）

「深挖bug」沿着睡眠边界检查托盘/设置里的非动作命令：托盘「表情」子菜单（Auto/Open/Blink/Smile）与设置窗 Apply 会直接调 `applyFaceModeWithBlinkHold(model_, ...)` 改脸，但打盹的闭眼 `blink` 是壳在入睡时设置并另外用 `EyeBlinkLeft/Right` morph 保持的。睡眠中点「Smile」会先把闭眼 morph 清掉，把熟睡中的脸切成瞪眼微笑（头顶 Z 还在）；醒来时 `endNap` 又按入睡前保存的 `napRestoreFace` 恢复旧表情，用户刚选的 Smile 被静默丢弃。睡眠中点「Blink」也有后半段：醒来恢复成入睡前的 `open`，不是所选的 Blink。

- **缺陷（实测）**：新增 `_probe_face_nap.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`、`WHALE3D_NAP_SECONDS=30`，先 PostMessage `1025` 打盹，0.9 s 后发 `1013` Smile 或 `1012` Blink，再发 `1025` 唤醒）。
  - 修复前 Smile `bug_face_nap_v3555`：日志 `Nap: on ... face=blink` → `fps=... face=smile` → `Nap: off reason=tray ... poseOut=blend` → `fps=... face=open`，`FPS_FACE_SEQUENCE ['blink','smile','open']`；抓帧 `bug_face_nap_v3555_sheet.png` 第 2 格为闭眼坐睡 + Z，第 3 格（点 Smile 后仍在睡）已睁眼张嘴、Z 仍在，第 4 格醒来恢复旧 `open`。
  - 修复前 Blink `bug_face_nap_blink_v3555`：`FPS_FACE_SEQUENCE ['blink','blink','open']`，选 Blink 在睡眠中外观未变但醒来被恢复成 `open`，用户选择丢失。
- **修复**：`shell_ui.h/.cpp` 新增 `setFaceFlag(std::atomic<int>*)`，托盘的 Auto/Open/Blink/Smile 命令与设置窗 Apply 在成功改脸后把选择（1–4）写入 `faceCmd`；`main.cpp` 新增 `std::atomic<int> faceCmd{0}` 与 `ui.setFaceFlag(&faceCmd)`，在 `trayNap` 之前消费：若 `napping` 则更新 `napRestoreFace=requested`、重新 `applyFaceModeWithBlinkHold(&model, "blink")` 保持闭眼并记 `Face: deferred while sleeping face=...`；清醒时记 `Face: selected ...`（模型已由 UI 立即改好）；同一帧内先选表情再唤醒时 `endNap` 会用刚刚更新的 `napRestoreFace`。备份 `build\qban_v1\_backup_shell_pre_napfacepref.cpp`（195,371 B / `D8337F9BF88BA458A6EEEAE9044C212FCDF9501B0D284248849822885BE87F05`）、`_backup_shellui_pre_napfacepref.cpp`（53,642 B / `0D1CCE0E4069ECC48FB265A09E89E8AD90AF1DF541A4B8F6729CF9A71BC2F12D`）与 `_backup_shellui_pre_napfacepref.h`（5,974 B / `344A44F06DE11B407BAE9C8857699EB07D9D41DA27D8708AEDFAC0B98742C491`）。模型、`wg3d.dll`、`pet_care.h` 未动。
- **正反实测**：
  - 修复后 Smile `actions/face_nap_smile_fixed_v3556.log`：`Nap: on ... face=blink` → `Face: deferred while sleeping face=smile` → `Nap: off ...` → `FPS_FACE_SEQUENCE ['blink','blink','smile']`；抓帧 `face_nap_smile_fixed_v3556_sheet.png` 第 3 格（点 Smile 后仍在睡）保持闭眼坐睡 + Z，第 4 格醒来为微笑嘴型（`face=smile`）。
  - 修复后 Blink `actions/face_nap_blink_fixed_v3556.log`：`Face: deferred while sleeping face=blink`，`FPS_FACE_SEQUENCE ['blink','blink','blink']`，醒来保持所选 Blink。
  - 清醒回归 `_probe_face_awake_reg.py` / `actions/face_awake_reg_v3556.log`：清醒时发 `1013` Smile → `1010` Auto，日志 `Face: selected smile` → `Face: selected auto`，`FPS_FACE_SEQUENCE ['smile','open']`，即时生效语义不变；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3556.txt`）。
- **边界**：本轮只修睡眠期间表情选择的暂存与醒来恢复；清醒改表情、自动眨眼、`WHALE3D_FACE` 启动默认脸、模型不支持某表情时的回退、睡眠姿态/计时/缓出均未改；设置窗 Apply 走同一 `faceCmd` 通道，但探针只直接覆盖了托盘 `1010–1013` 命令；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。

## 照顾/环境临时表情期间选「表情」，2.4 秒后会被旧基础表情覆盖（v3.5.57-qban）

「深挖bug」接着上一轮表情选择链路，检查清醒时与 `careFace` 临时表情的交互：喂食/洗澡/陪玩/打工成功后 `applyCareVisual` 会设 `careFace = "smile"/"open"` 2.4 秒，并在开始时把当前基础表情存进 `careRestoreFace`（例如 `open`）；环境状态机「小开心 perk」也会设 `careFace = "smile"` 1.6 秒。若用户在这段时间里从托盘「表情」选了 Blink，壳会立刻把脸改成 Blink 并写 `faceCmd`，但帧循环清醒分支只记了 `Face: selected blink`，没有同步 `careRestoreFace`。2.4 秒到期后 `if (!careFace.empty() && t >= careFaceUntil)` 又把旧的 `careRestoreFace`（`open`）重新套回模型，用户刚选的 Blink 被静默覆盖。

- **缺陷（实测）**：新增 `_probe_face_care_temp.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`、独立 `WHALE3D_CARE_FILE`）：启动后 PostMessage `1017` 喂食触发 2.4 秒临时 `smile`，0.55 秒后发 `1012` Blink，再等 2.1 秒跨过 `careFaceUntil`。修复前 `bug_face_care_temp_v3556`：`Care: feed ok ...` → `Face: selected blink` → 到期后 `FPS_FACE_SEQUENCE ['smile','blink','blink','open']`，抓帧 `bug_face_care_temp_v3556_sheet.png` 第 2 格临时微笑、第 3 格 Blink、第 4 格到期后回到 `open`，用户选择丢失。
- **修复**：只改 `hosts/win-shell/main.cpp` 的 `faceCmd` 清醒分支——若 `careFace` 非空（照顾/环境临时表情仍在计时），先执行 `careRestoreFace = requested`，再记 `Face: selected ...`。临时表情到期时便恢复用户最新选择；`applyCareVisual` 原本只在 `careFace.empty()` 时快照 `careRestoreFace`，所以期间再次照顾也不会把新选择冲掉。备份 `build\qban_v1\_backup_shell_pre_carefacepref.cpp`（`196,475 B / 200BA3248C441A18C3428EC3D2D396A670566D04402EC2AAF018C52D1161D8A7`）。模型、`wg3d.dll`、`pet_care.h`、`shell_ui.*` 未动；未改临时表情时长与触发概率。
- **正反实测**：
  - 修复后 `actions/face_care_fixed_v3557.log`：喂食 `smile` → 选 Blink → `Face: selected blink` → 跨过到期点后仍为 `blink`，`FPS_FACE_SEQUENCE ['smile','blink','blink','blink']`；抓帧 `face_care_fixed_v3557_sheet.png` 第 4 格保持 Blink，不再回退 `open`。
  - 回归：v3.5.56 打盹选表情路径 `_probe_face_nap.py` / `actions/face_nap_reg_v3557.log` 仍为 `Face: deferred while sleeping face=smile`、`FPS_FACE_SEQUENCE ['blink','blink','smile']`；清醒菜单 `_probe_face_awake_reg_v3557.py` / `face_awake_reg_v3557.log` 仍为 `Face: selected smile` → `Face: selected auto`、`FPS_FACE_SEQUENCE ['smile','open']`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3557.txt`）。
- **边界**：本轮只修清醒时 `careFace`（照顾/环境小开心）窗口内的基础表情恢复；打盹内选择仍沿用 v3.5.56 的暂存/醒来恢复；未改 `WHALE3D_FACE` 启动默认脸、不支持表情回退、环境“小开心”的随机权重、照顾反馈时长或 `surprised` 表现；环境 perk 与照顾共用同一 `careFace`/`careRestoreFace` 路径但探针只直接触发喂食；只实测 450×660。

## 全屏自动隐藏期间右键托盘菜单，会把桌宠弹出来并抢走全屏应用焦点（v3.5.58-qban）

「深挖bug」检查低打扰的全屏自动隐藏与托盘菜单交互：右键托盘图标时 `ShellUi::showTrayMenu()` 为了 `TrackPopupMenu` 能正常关闭，会调用 `forceForeground(hwnd_)` 把桌宠窗口设为前台。若此时正在全屏应用里、桌宠已因全屏自动隐藏（`LowDisturb: fullscreen=1`，`autoHidden_=true`），窗口过程会阻塞在弹出菜单里；主循环的低打扰轮询看到 `GetForegroundWindow()` 变成自己进程的 `SDL_app`，跳过全屏判断并按 `fs=false` 处理，`fs != lowDisturbFullscreen` 成立后执行 `setAutoHidden(false)` 并记 `LowDisturb: fullscreen=0 class=SDL_app`。结果菜单还开着/关闭后桌宠就被从自动隐藏中放出来（在全屏应用上方弹出），且菜单关闭后前台仍停在桌宠窗口，没有还给原全屏应用。

- **缺陷（实测）**：新增 `_probe_fullscreen_menu.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`LOWDISTURB=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`、独立 `WHALE3D_DND_FILE`），用 `_backdrop.py` 建一个 1920×1080 无边框置顶 Tk 窗口并点击激活。修复前 `actions/bug_fullscreen_tray_menu.log`：`LowDisturb: fullscreen=1 class=TkTopLevel` → 窗口隐藏；PostMessage 托盘右键（`WM_APP+42`，`lParam=WM_RBUTTONUP`）后 `after_menu visible False fg_is_pet True`；ESC 关菜单后 `after_esc visible True fg_is_pet True`，日志出现 `LowDisturb: fullscreen=0 class=SDL_app pid=...`，全屏状态被清、桌宠变为可见且前台没还给 Tk 全屏窗口。
- **修复**：两处最小改动。① `hosts/win-shell/shell_ui.cpp` 的 `showTrayMenu()`：在 `forceForeground(hwnd_)` 前记录 `previousForeground = GetForegroundWindow()`，菜单关闭、恢复 `WS_EX_NOACTIVATE` 并 `PostMessage(WM_NULL)` 后，若 `previousForeground` 有效且不是自己，则 `forceForeground(previousForeground)` 把前台还回去；这同时避免全屏应用因托盘菜单失去焦点。② `hosts/win-shell/main.cpp` 低打扰轮询：记录检测到的全屏窗口 `lowDisturbFullscreenHwnd`；当 `GetForegroundWindow()` 是自己进程时，不再直接判 `fs=false`，而是仅当这个已记录的全屏窗口仍然 `IsWindow && IsWindowVisible && !IsIconic` 时保持 `fs=true`，否则才清掉自动隐藏并恢复显示（兜底 `forceForeground(previousForeground)` 失败的情况）。备份 `build\qban_v1\_backup_shell_pre_fullscreenmenu.cpp`（`197,001 B / 7EEB21A00BE6A6EE28D9EB75B7121E339B8BD559A9A7D991515B22A157153A57`）与 `build\qban_v1\_backup_shellui_pre_fullscreenmenu.cpp`（`54,122 B / E90A672D01A99D402693AC8732AEE110D02CF4A8988FCEA1E55C7FF2D26676A0`）。模型、`wg3d.dll`、`pet_care.h`、`face_mode.h` 未动；未改全屏判定阈值（窗口矩形覆盖整个显示器）、轮询周期 0.35 秒或 DND 逻辑。
- **正反实测**：
  - 修复后 `actions/fullscreen_menu_fixed_v3558.log`：进入全屏 `LowDisturb: fullscreen=1 class=TkTopLevel`，窗口隐藏；托盘右键菜单打开时 `after_menu visible False fg_is_pet True`（菜单需要临时前台）；ESC 关闭后 `after_esc visible False fg_is_pet False fg_is_backdrop True`（前台已还给全屏窗口，窗口仍隐藏）；关闭全屏后 `exit_fs_log True visible_restored True`，日志 `LowDisturb: fullscreen=0 class=Chrome_WidgetWin_1` 并恢复可见。
  - 回归：`_probe_fullscreen_tray_show.py` / `actions/fullscreen_tray_reg_v3558.log`：进入全屏 `visible_during_fs=False`，全屏中发 `1001` 显示切换仍保持 `visible=False`（按既有设计延迟到退出全屏再显示），退出全屏 `visible_after_exit_fs=True`，普通状态托盘显示/隐藏切换 `False/True` 正常；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3558.txt`）。
- **边界**：本轮只修全屏自动隐藏下的托盘右键菜单路径；不改变全屏应用的检测方式（仍看前台窗口矩形是否覆盖整个显示器且排除桌面壳），不处理全屏中点击托盘「显示窗口」以外的其他托盘动作，也不涉及 `surprised` 视觉强度、`WHALE3D_CARE=0` 门控或 `WHALE3D_MULTI_INSTANCE` 语义；全屏测试用置顶无边框 Tk 窗口模拟，未在独占全屏游戏/多显示器混合 DPI 下逐一验证；仅实测 450×660 窗口与 1920×1080 主屏。

## WHALE3D_CARE=0 并未整体关闭：托盘照顾命令仍扣数值、改表情并写存档（v3.5.59-qban）

「深挖bug」继续审计低打扰/开关边界：`Q版说明.md` 写的是 `WHALE3D_CARE=0` 可整体关闭，但 `main.cpp` 里 `careEnabled` 只门控了 `care.tick`、60 秒周期保存、摸头结算和退出保存。若同时用 `WHALE3D_CARE_FILE=<路径>` 指定存档位置（该分支在 `careEnabled` 外，无条件设置 `carePath`），进程仍会加载/写回该文件；托盘 `careCmd` 块也没有检查 `careEnabled`，喂食/洗澡/陪玩/打工/换性格仍会 `care.apply(cmd)`、`care.save(carePath)`、发 `Care: feed ok` 等日志、改表情/冒粒子/切挥手。同时启动时的 `ui.setCareStatus(care.statusLine())`/`setCareMeta` 与托盘 `showTrayMenu()` 的「照顾她」子菜单都不看开关，关掉照顾后菜单仍显示并触发以上动作。

- **缺陷（实测）**：新增 `_probe_care_disabled.py`（450×660，`WHALE3D_CARE=0`、`WHALE3D_CARE_FILE=<tag>.care`、`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`），启动后依次 PostMessage `1017` 喂食、`1018` 洗澡、`1019` 陪玩、`1020` 打工、`1021` 换性格，再右键托盘菜单截图后 ESC 关闭。修复前 `actions/bug_care_disabled.log`：`STATE_LINES ['Care: state ... (new)']`，`CARE_LINES` 包含 `Care: requested from the tray: feed`、`Care: feed ok: ...`、`Care: clean ok: ...`、`Care: play ok: ...`、`Care: work ok: ...`、`Care: personality ok: ...`，`FACE_SEQ ['open','smile','open','open']`，`CARE_FILE_EXISTS True SIZE 287`，`RESULT FAIL`；`bug_care_disabled_menu.png` 右键菜单仍有「照顾她」子菜单。
- **修复**：三处最小改动。① `hosts/win-shell/main.cpp`：`carePath` 生成整体包进 `if (careEnabled)`（`WHALE3D_CARE=0` 时即使给了 `WHALE3D_CARE_FILE` 也不加载/不保存，走 `Care: ephemeral session state`）；启动只在 `careEnabled` 时设置照顾状态/元信息；`careCmd` 块最前增加 `if (!careEnabled) SDL_Log("Care: disabled (ignored)");`，不执行 `care.apply`。② `hosts/win-shell/shell_ui.h`：新增 `setCareEnabled(bool)` 与 `bool careEnabled_ = true`。③ `hosts/win-shell/shell_ui.cpp`：`showTrayMenu()` 只在 `careEnabled_` 时创建并追加「照顾她」子菜单/分隔线（关闭时记 `Tray care: disabled`）；`handleCommand()` 在 `!careEnabled_` 时对 `ID_TRAY_CARE_FEED..ID_TRAY_CARE_PERSONALITY` 直接记 `Care: disabled (command ignored)` 返回。备份 `build\qban_v1\_backup_shell_pre_caredisabled.cpp`（`198,061 B / B702C8D128DD4F21F114D37D92A1E26EBFB45C06CE6470050F23572BE5A97F9D`）、`build\qban_v1\_backup_shellui_pre_caredisabled.cpp`（`54,670 B / AAF7A7D7E22E7C75692B8D97D9A5E0F83EFB18CDBD1F8DEDEFFA3E7342FFE24C`）、`build\qban_v1\_backup_shellui_pre_caredisabled.h`（`6,239 B / D7C5499A89DB2B4B2BA523DF5D0738AE66062818ECBB528CFBACAF7053D487E3`）。模型、`wg3d.dll`、`pet_care.h`、`face_mode.h` 未动；未改 `careEnabled=1` 默认行为、照顾数值/冷却/粒子/表情时长、其他托盘动作或低打扰逻辑。
- **正反实测**：
  - 修复后 `actions/care_disabled_fixed_v3559.log`：`STATE_LINES ['Care: ephemeral session state']`；`CARE_LINES` 为 `Care: ephemeral session state` + 5 条 `Care: disabled (command ignored)` + `Tray care: disabled`；`FACE_SEQ ['open','open','open','open']`；`CARE_FILE_EXISTS False SIZE 0`；`RESULT PASS`。截图 `care_disabled_fixed_v3559_menu.png` 可见右键菜单只剩 隐藏窗口/免打扰/动画/让她走走/空投下来/打个招呼/转个圈/蹦一下/打个盹/躺下睡会儿/表情/设置/退出，没有「照顾她」。
  - 回归：`care_enabled_reg_v3559`（不设 `WHALE3D_CARE`，默认启用，独立 `WHALE3D_CARE_FILE`）：仍 `Care: state ... (new)`、`Care: requested from the tray: feed`、`Care: feed ok: ...`、`Face: selected blink`、`FPS_FACE_SEQUENCE ['smile','blink','blink','blink']`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3559.txt`）。
- **边界**：本轮只修 `WHALE3D_CARE=0` 这个显式开关（含与 `WHALE3D_CARE_FILE` 组合）；默认启用照顾路径不变；菜单截图是整屏抓图人工核对，未做菜单项文本自动枚举；只实测 450×660；未改 `surprised` 表现、`WHALE3D_MULTI_INSTANCE` 语义、托盘表情临时表情显示、`dragging` 边界、代码签名或本地引擎 main 未 push。

## 打盹时设置窗把临时闭眼「Blink」当成用户选择，直接点应用后醒来基础表情被改成 Blink（v3.5.60-qban）

「深挖bug」沿表情选择链路继续审计：`ShellUi::buildSettingsControls()` 与 `showTrayMenu()` 的表情下拉/勾选都直接读 `model_->faceMode()`。打盹/躺睡时主循环会把模型切到闭眼 `blink`，照顾/环境临时表情期间也会临时切成 `smile`/`open`。若用户原本选的是 `Open`，打盹中右键托盘会看到「表情」勾在 Blink；打开设置窗会看到表情下拉选中 Blink。若此时直接点「应用」（即使只改动画/采样器或什么都没改），`applySettings()` 把下拉文本 Blink 解析成 `faceKey="blink"`，调用 `applyFaceModeWithBlinkHold(model_,"blink")` 并 `face_->store(3)`；主循环打盹分支随即把 `napRestoreFace` 设为 `blink` 并在醒来时恢复——用户的基础表情被静默改成了 Blink，原来的 Open 丢失。

- **缺陷（实测）**：新增 `_probe_face_nap_settings.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`、独立 `WHALE3D_CARE_FILE`、`NAP_SECONDS=20`）：PostMessage `1025` 打盹，0.8 秒后 PostMessage `1003` 打开设置窗，用 `FindWindowW("WhaleGirl3DSettings")` + `GetDlgItem(2002)`（`IDC_SET_FACE`）+ `CB_GETCURSEL` 读下拉索引，再对 `2004`（应用）与 `2005`（关闭）发 `BM_CLICK`，最后再发 `1025` 唤醒。修复前 `actions/bug_face_nap_settings.log`：`NAP_FACES ['blink']`，`COMBO_INDEX 2`（1=Open、2=Blink，错误），`Settings applied: ... face=blink ...`，`Face: deferred while sleeping face=blink`，`AFTER_WAKE_FACES ['blink','blink','blink','blink']`，`RESULT FAIL`。
- **修复**：只改 `hosts/win-shell/shell_ui.cpp` 与 `shell_ui.h`。① `ShellUi` 新增 `std::string facePref_ = "auto"`，在 `init()` 里用 `model_->faceMode()` 初始化（此时启动 `WHALE3D_FACE` 已应用）；② 托盘四个表情命令与 `applySettings()` 成功时更新 `facePref_`；③ `showTrayMenu()` 的勾选与 `buildSettingsControls()` 的下拉初值改为读 `facePref_`，不再读会被打盹/照顾临时覆盖的 `model_->faceMode()`。备份 `build\qban_v1\_backup_shellui_pre_facepref.cpp`（`55,092 B / 1127513552A246F135BE4BD14E96FFAE2106AE11038AC56F2F54CB75970CE6AC`）与 `_backup_shellui_pre_facepref.h`（`6,477 B / F8AC1247EF10AD8170B8963349AB1912E76DA7D9926F672FA93236E14CA60354`）。`main.cpp`、模型、`wg3d.dll`、`pet_care.h`、`face_mode.h` 未动；未改打盹/照顾临时表情的施加与恢复时序（仍按 v3.5.56/v3.5.57 暂存与恢复）。
- **正反实测**：
  - 修复后 `actions/face_nap_settings_fixed_v3560.log`：`NAP_FACES ['blink']`，`COMBO_INDEX 1`（Open），`Settings applied: ... face=open ...`，`Face: deferred while sleeping face=open`，`AFTER_WAKE_FACES ['blink','blink','open','open']`，`RESULT PASS`；打盹中直接点应用不再把基础表情改成 Blink。
  - 回归：`face_care_reg_v3560`（默认照顾启用）仍 `Care: feed ok`、`Face: selected blink`、`FPS_FACE_SEQUENCE ['smile','blink','blink','blink']`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3560.txt`）。
- **边界**：本轮只修用户基础表情显示/应用来源；托盘「表情」勾选与设置窗下拉共用同一 `facePref_`，但探针直接断言的是设置窗下拉索引、`Settings applied` 记录与醒来后的实际 `fps face=` 序列，未单独对托盘二级菜单勾选做像素/文本自动断言；未改临时表情在打盹/照顾期间的视觉表现、`WHALE3D_CARE=0` 逻辑、低打扰规则、`surprised` 表现或签名；只实测 450×660。

## WHALE3D_MULTI_INSTANCE=0 仍跳过单实例互斥锁，第二次启动会再开一个桌宠和托盘图标（v3.5.61-qban）

「深挖bug」沿环境变量解析继续审计：`WHALE3D_MULTI_INSTANCE` 在照顾存档路径（1783）、启动问好（1875）、环境微行为（1898）与低打扰（1915）四处都按 `atoi(v) == 1` 判断，注释也写的是“Set WHALE3D_MULTI_INSTANCE=1”；但最前面的单实例互斥锁（699）用的是 `std::getenv("WHALE3D_MULTI_INSTANCE") != nullptr`。结果显式设成 `=0` 仍被当成开启多实例：跳过 `shell.claimInstance()`，第二次启动不会静默退出，而是再建一个窗口、一个托盘图标，并进入同一个 UDP 情绪 socket 竞争。

- **缺陷（实测）**：新增 `_probe_multi_instance.py`（450×660，两者都设 `WHALE3D_MULTI_INSTANCE=0`、`WHALE3D_CARE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`）：先启动 A 等 `Hit mask ready` 并确认有一个“鲸鱼娘”窗口，再启动 B，最多等 6 秒看 B 是否自行退出。修复前 `actions/bug_multi_instance_0.log` 对应 summary：`A_READY True A_ALIVE True A_WINDOWS 1`，`B_RC None B_ALIVE_AFTER True B_WINDOWS 1 B_READY True`，`B_LOG_LINES 35`，`RESULT FAIL`（B 正常跑起来，重复窗口与托盘）。
- **修复**：只改 `hosts/win-shell/main.cpp`（2 增 1 删）：`const char* multiInstanceEnv = std::getenv("WHALE3D_MULTI_INSTANCE"); const bool multiInstance = multiInstanceEnv && std::atoi(multiInstanceEnv) == 1;`，与另外四处 `atoi==1` 口径统一。备份 `build\qban_v1\_backup_main_pre_multi0.cpp`（`197,832 B / FDB74A7F90CD6D4AB7F7CB24D30506A3B240A01FA9362D74988E51474058442E`）。`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未动；互斥锁名 `Local\WhaleGirlPet3D`、`claimInstance()`/`releaseInstance()` 与静默退出路径未改。
- **正反实测**：
  - 修复后 `actions/multi_instance_0_fixed_v3561.summary.txt`：`A_READY True A_ALIVE True A_WINDOWS 1`，`B_RC 0 B_ALIVE_AFTER False B_WINDOWS 0 B_READY False`，`B_LOG_LINES 0`，`RESULT PASS`；第二次启动静默退出、没有日志、没有窗口，A 保持运行。
  - 回归 `multi_instance_1_reg_v3561`：`=1` 时 A、B 均存活且各有 1 个窗口（`B_RC None B_ALIVE_AFTER True B_WINDOWS 1`），`RESULT PASS`；`face_nap_reg_v3561` 仍 `COMBO_INDEX 1`、醒来 `open`，`RESULT PASS`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3561.txt`）。
- **边界**：本轮只验证 `WHALE3D_MULTI_INSTANCE=0`（应单实例）与 `=1`（允许多实例）两个值；沿用其它四处既有的 `atoi(v)==1` 约定，`true`/非数字/空字符串均视为非 1（单实例）；未改 mutex 作用域或 headless 豁免逻辑，未测试多用户会话/跨会话同时运行；只实测 450×660。

## 窗口拖到工作区顶部以上时「空投下来」会先向下闪一帧再弹回（v3.5.62-qban）

「深挖bug」继续检查空投落点边界。`DropInState::step()` 在触发空投时无条件把起点设成 `yv = usable.y - wh - 8`，再算 `fallHeight = targetY - yv`。当宠物窗口被拖到工作区上方、当前顶边 `targetY` 已经高于这条常规起落线时（本机 work.top=48、窗口高 660，常规起点 y=-620；把窗口拖到 y=-640，只剩底部 20px 可见），`targetY < yv`，`fallHeight` 变成负数（-20 px）：第一帧 `SDL_SetWindowPosition(x, -620)` 把窗口向下移 20px，下一帧 `yv += vy*dt` 立刻 `>= targetY`，又跳回 -640，形成一帧可见的向下闪烁。

- **缺陷（实测）**：新增 `_probe_drop_top_offscreen.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_CARE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_DROPIN_TRACE=1`；`SetWindowPos` 把窗口放到 x=300,y=-640 后用 2ms 采样线程记录窗口 top，同时 PostMessage `1015` 触发空投）。修复前 `actions/bug_drop_top_offscreen.log` 对应 summary：`WORK_TOP 48 START_Y_FORMULA -620`，`BEFORE_Y -640 TARGET_Y -640 AFTER_Y -640`，`DROP_FROM_TO_FALL -620 -640 -20`，`EARLY_MIN_MAX_Y -640 -620`，`SAMPLES_BEYOND_TARGET [-620, ...] COUNT 13`，日志 `drop: from y=-620 to y=-640 (-20 px)`，`RESULT FAIL`。
- **修复**：只改 `hosts/win-shell/main.cpp`（8 增 1 删）：`const int launchY = usable.y - wh - 8; yv = static_cast<float>(std::min(launchY, targetY));`，保证起点永不低于落点；落点高于常规起落线时 `fallHeight=0`、下一步原地落地，不再先向下弹一帧。备份 `build\qban_v1\_backup_main_pre_drop_top.cpp`（`197,911 B / C5EA0E402EBBDBAC65811208621ED10B91ED7201BAC91EA9837AFEF5B14CB4C8`）。`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未动；空投重力、目标 x/y、落地挤压粒子与 `onLand` 回调未改。
- **正反实测**：
  - 修复后 `actions/drop_top_offscreen_fixed_v3562.summary.txt`：`EXPECTED_FROM -640`，`DROP_FROM_TO_FALL -640 -640 0`，`EARLY_MIN_MAX_Y -640 -640`，`SAMPLES_BEYOND_TARGET [] COUNT 0`，日志 `drop: from y=-640 to y=-640 (0 px)` → `drop: landed at y=-640 impact=87 px/s`，`RESULT PASS`；不再出现 -620 帧。
  - 回归：`reg_drop_top_v3562` 普通顶部窗口（y=0）仍 `drop: from y=-620 to y=0 (620 px)`，随后逐帧下落；`_probe_drop_busy.py` 仍 `Drop: ignored (busy)`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3562.txt`）。
- **边界**：本轮只修“窗口顶边高于常规起落线”时的第一帧向下闪烁，落点仍保持当前 targetY（不把窗口拉回屏内）；无坠落空间时 `fallHeight=0` 并立即落地，日志仍写 `from y=... to y=... (0 px)`；未改空投重力/粒子/落点/与打盹·转圈·跳跃·问候的既有守卫；只实测 450×660、work.top=48、y=-640 与 y=0，未测 150×220、多显示器或其它 DPI。

## 窗口被拖出屏幕左/右边缘后开启漫步会一帧瞬移到边缘（v3.5.63-qban）

「深挖bug」继续沿「窗口越界 × 自动漫步」审计。`WanderState::step()` 在漫步开启时先算 `nextX = wx + dir * speed * dt`，随后用 `if (nextX <= minX) nextX = minX; if (nextX >= maxX) nextX = maxX;` 夹回工作区。当用户把宠物拖出屏幕左侧（例如 x=-250，仍有 200px 可见）或右侧（x=1600，maxX=1470）后再点托盘「让她走走」，窗口当前已在边界外，第一帧取整后的 `nextX` 仍越界，于是被直接夹到 0 或 1470——等于把「离屏多远」一次性瞬移掉，看起来像宠物跳回屏幕边缘，而不是从屏外走回来。

- **缺陷（实测）**：新增 `_probe_wander_offscreen.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`CARE=0`、`WHALE3D_WANDER=0`、`WHALE3D_WANDER_TRACE=1`、`WHALE3D_WANDER_SPEED=88`；准备好后 `SetWindowPos` 把窗口移到 x=-250 或 x=1600、y=390，2ms 采样线程记录 left，再 PostMessage `1014` 打开漫步）。修复前 `actions/wander_offscreen_before_left.summary.txt`：`MIN_X 0 MAX_X 1470`、`BEFORE_X -250 AFTER_X 316`、`FIRST_TRACE_X 0 FIRST_JUMP 250`、`TRACE_HEAD [(0, 1), (3, 1), (6, 1), ...]`、`SAMPLE_COUNT 1337 MAX_FRAME_UP 250`、`NO_TELEPORT False`、`RESULT FAIL`；`wander_offscreen_before_right.summary.txt`：`BEFORE_X 1600 AFTER_X 1149`、`FIRST_TRACE_X 1470 FIRST_JUMP -130`、`TRACE_HEAD [(1470, -1), (1467, -1), ...]`、`MAX_FRAME_DOWN -130`、`NO_TELEPORT False`、`RESULT FAIL`。两例日志均 `Wander: on` 后第一行 `wander: x=0` / `wander: x=1470`，单帧位移 250px / 130px，远超 88px/s 下每帧 3px 的正常步长。
- **修复**：只改 `hosts/win-shell/main.cpp` 的 `WanderState::step()` 边界分支（16 增 3 删）：窗口已在 `minX` 左侧时 `dir=+1` 且 `nextX=min(minX, wx+step)`，在 `maxX` 右侧时 `dir=-1` 且 `nextX=max(maxX, wx-step)`，其中 `step = lround(speed*dt)`；窗口在工作区内时仍走原来的 `nextX = wx + lround(dir*speed*dt)` 与双向边界反弹，不改速度、步态权重、暂停条件、空投/转圈/跳跃/打盹/低打扰守卫。备份 `build\qban_v1\_backup_main_pre_wander_offscreen.cpp`（`198,409 B / 091E51A064E6AF099C8A024666C3C4B55876CC788B4F133F005ED8C8DAF6041D`）。`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未动。
- **正反实测**：
  - 修复后 `actions/wander_offscreen_fixed_left2.summary.txt`：`BEFORE_X -250 AFTER_X 72`、`FIRST_TRACE_X -247 FIRST_JUMP 3`、`TRACE_HEAD [(-247, 1), (-244, 1), (-241, 1), ...]`、`MAX_FRAME_UP 3`、`NO_TELEPORT True MOVED_EXPECTED True IN_BOUNDS True`、`RESULT PASS`；每帧约 3px 向右走回，2.2s 时仍在 x=-52、3.6s 时已进入屏内 x=72，不再瞬移。
  - 修复后 `actions/wander_offscreen_fixed_right2.summary.txt`：`BEFORE_X 1600 AFTER_X 1289`、`FIRST_TRACE_X 1596 FIRST_JUMP -4`、`MAX_FRAME_DOWN -9`、`NO_TELEPORT True MOVED_EXPECTED True IN_BOUNDS True`、`RESULT PASS`；方向自动取 -1 向左走回并在进入工作区后继续正常漫步。
  - 回归：`_test_wander_dnd.py reg_wander_dnd_v3563`（150×220）工作区内到右边界仍正常反弹 `wander: x=1767 → 1770 dir=-1 → 1766`，DND 期间 `x=1536→1536`、解除后恢复 `1536→1359`，`gait` 仍 0.82→0.05 淡出/0.18→0.95 淡入；`_probe_spin_wander.py reg_spin_wander_v3563` 转圈/跳跃 `span(lines, wander_x, gait): (12, 0, 8)`、4 行 `paused=1/0` 切换；`_probe_drop_wander.py reg_drop_wander_v3563` 仍 `drop: from y=-620 to y=390 (1010 px)`、坠落段无 `wander: x=`；`_probe_drop_top_offscreen.py reg_drop_top_v3563`（y=-640）仍 `DROP_FROM_TO_FALL -640 -640 0`、`RESULT PASS`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3563.txt`）。
- **边界**：本轮只修“漫步开启时窗口已在工作区左/右边界外”的一帧瞬移；已在工作区内的正常边界反弹、速度、步态、暂停与 DND 逻辑不变。离屏越远走回时间越长（250px 约 2.8s，期间窗口保持部分可见，不会进一步移出屏幕）；窗口宽度不小于工作区宽（`maxX <= minX`）时仍保持原行为不移动；只实测 450×660、work=(0,48,1920,1080)、x=-250 与 x=1600，未测 150×220、多显示器或其它 DPI。

## `WHALE3D_WAVE=0` 时睡眠唤醒后的待播放视觉永久挂起（v3.5.64-qban）

「深挖bug」沿唤醒缓出 × 视觉待处理队列继续审计。壳的 `wakePatPending` / `wakeCarePending` / `wakeBodyPending` 负责把打盹中被点醒/叫醒时延迟的爱心、照顾粒子/表情/冲量、身体点击 Circle 等 0.28 秒姿态缓出结束后补播；但它们原先与挥手 IK 一起放在 `if (aimModel && waveOn)` 块内。`waveOn` 来自 `WHALE3D_WAVE`，默认开启、设为 `0` 时关闭（旧 A/B 开关）。于是 `WHALE3D_WAVE=0` 下三个 pending 标志虽然会被置位并记录 `deferred (waking)`，对应的处理器却永远不执行：标志永久残留，醒来后既无爱心/粒子，也无照顾临时 `smile` 表情。

- **缺陷（实测，修复前 v3.5.63 壳）**：
  - 新增 `_probe_waveoff_wake_care.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_WAVE=0`、`WHALE3D_FACE=open`、`WHALE3D_NAP_SECONDS=20`；PostMessage `1025` 打盹 0.9 s 后 PostMessage `1019` 陪玩）。`actions/bug_waveoff_wake_care.summary.txt`：`NAP_LAST_FACE blink`，关键日志 `Care: play ok` → `Nap: off reason=care elapsed=0.9s poseOut=blend` → `Care: deferred (waking)` → `NapPose: self joint overrides cleared` 后**没有** `Care: visuals resumed` / `Wave: triggered by care play`；`AFTER_PLAY_FACES ['open', 'open'] LAST open`，`CHECK resumed=False play_wave=False smile=False`，`RESULT FAIL`。即照顾数值已结算并醒来，但本应持续 2.4 s 的 `smile` 没播放，待播放标志永久残留。
  - 新增 `_probe_waveoff_wake_click.py`（同环境 `WHALE3D_WAVE=0`；用背景布 + 真实鼠标点击身体 (225,520) 或头部 (225,350)）。修复前 `actions/bug_waveoff_wake_body.summary.txt`：`pick: ... kind=body`、`Tap: deferred (waking)`、`Nap: off reason=click`、`NapPose: self joint overrides cleared`，但无 `Tap: visuals resumed`，`CHECK kind_body=True deferred=True resumed=False`，`RESULT FAIL`。`actions/bug_waveoff_wake_pat.summary.txt`：`pick: ... kind=head`、`Pat: deferred (waking)`、`Care: pat ok`，但无 `Pat: visuals resumed (wave=off)`，`CHECK kind_head=True deferred=True resumed_waveoff=False no_wave=True`，`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（59 增 49 删）：把 `wakePatPending` / `wakeCarePending` / `wakeBodyPending` 三个处理器整体移出 `if (aimModel && waveOn)`，放到前面的独立 `if (aimModel)` 块中；挥手包络与托盘问候/启动问好仍留在 `waveOn` 块内。`wakePat` 仍无条件冒 9 颗爱心，仅 `waveOn` 时才设 `waveUntil` 并记 `Wave: triggered by head pat (deferred)`，关闭时改记 `Pat: visuals resumed (wave=off)`；`wakeCare` 直接调用 `applyCareVisual`；`wakeBody` 仍冒 5 颗 `Circle`。`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未动。备份 `build\qban_v1\_backup_main_pre_waveoff_pending.cpp`（`199,135 B / B1E81265437AC3E2F490EAE1112E5CE56A5D01C7DB79215ED3B59F5AEDEFB5B7`）；新 `main.cpp` 为 `199,697 B / 6123014E8BBFF4E4A0ABDC42B32165B16CEE3D944EA6E8FD172917F1368F5DC0`。
- **正反实测（修复后 v3.5.64 壳）**：
  - `actions/bug_waveoff_wake_care_fixed.summary.txt`：`NAP_LAST_FACE blink`，`Care: deferred (waking)` → `NapPose: self joint overrides cleared` → `Care: visuals resumed` → `Wave: triggered by care play`；`AFTER_PLAY_FACES ['open', 'smile'] LAST smile`，`CHECK resumed=True play_wave=True smile=True`，`RESULT PASS`。
  - `actions/bug_waveoff_wake_body_fixed.summary.txt`：`kind=body`、`Tap: deferred (waking)` → `cleared` → `Tap: visuals resumed`，`CHECK kind_body=True deferred=True resumed=True`，`RESULT PASS`。
  - `actions/bug_waveoff_wake_pat_fixed.summary.txt`：`kind=head`、`Pat: deferred (waking)` → `cleared` → `Pat: visuals resumed (wave=off)`，且 `WHALE3D_WAVE_TRACE=1` 全程无 `Wave: triggered`，`CHECK kind_head=True deferred=True resumed_waveoff=True no_wave=True`，`RESULT PASS`。
  - 默认挥手（不设 `WHALE3D_WAVE`，`waveOn=1`）回归：`actions/reg_nap_care_fade_v3564.summary.txt` 仍 `nap_off=39 care_ok=38 deferred=40 cleared=43 resumed=44 first_chain=46 chain_before_cleared=False`；`actions/reg_nap_body_fade_v3564_520.summary.txt`（450×660 点身体 y=520）`kind=body tap_deferred=38 cleared=41 tap_resumed=42 resumed_before_cleared=False`；`actions/reg_nap_pat_fade_v3564.summary.txt` `click_off=True triggered=1`，顺序 `click_off=40 pose_cleared=42 wave_trigger=43 wave_chain=44`；`actions/reg_nap_greet_fade_v3564.summary.txt` `greet_off=True triggered=1`，顺序 `greet_off=38 pose_cleared=40 wave_trigger=41 wave_chain=42`；`actions/reg_face_care_temp_v3564.summary.txt` 清醒照顾临时表情仍 `FPS_FACE_SEQUENCE ['smile', 'blink', 'blink', 'blink']`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3564.txt`）。
- **边界**：本轮只修 `WHALE3D_WAVE=0` 时三个待播放视觉处理器被误耦合进 `waveOn` 块的问题；默认 `waveOn=1` 的行为、日志文本与顺序保持不变。`WHALE3D_WAVE=0` 下托盘「打个招呼」与启动问好仍按原 A/B 语义跳过（本轮未改，不宣称支持关闭挥手后的问候）；`WHALE3D_WAVE` 不是公开 UI 开关，仅环境变量 A/B 路径。只实测 450×660、`work=(0,48,1920,1080)`；未测 150×220、多显示器或其它 DPI。

## 空投下坠途中点击头部/身体仍触发摸头/点击反馈（v3.5.65-qban）

「深挖bug」沿主动作忙碌互斥矩阵继续审计。空投坠落期间，转圈/跳跃/照顾/托盘问候都已有 busy 守卫，但真实鼠标左键点击头/身体这条路径只检查 `spinStart` / `jumpStart`，没有检查 `dropIn.active || dropIn.flag`。于是桌宠还在半空下落时点它，会先结算摸头/身体点击并冒出爱心/Circle、装挥手 IK（摸头还会写照顾数值并尝试临时表情），随后左键按下又触发原有的“接在手里”取消空投逻辑，表现成“半空摸头/半空冒粒子后直接停在半空”。

- **缺陷（实测，修复前 v3.5.64 壳）**：
  - 新增 `_probe_drop_click_busy.py`（真实鼠标 + 背景布，450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`、`DROPIN_TRACE=1`、`FX_TRACE=1`、`WAVE_TRACE=1`；使用 `WHALE3D_DROPIN_GRAVITY=40` 放慢下坠以保证点击确实发生在落地前，`active_at_click=True`；身体模式设 `WHALE3D_DYNAMICS=0` 固定拾取点）。脚本分两段：Phase A 先让常规空投落地再真实点击作为正对照，Phase B 再空投并在窗口进入屏内、尚未 `drop: landed` 时点击头部 (225,350) 或身体 (225,450)。
  - 修复前头部（默认动力学，慢速空投）`actions/bug_drop_click_head_v3564_slow.summary.txt`：`PHASE_B y_at_click=-136`、`active_at_click=True`、`fxmax=9`，日志出现 `pick: joint=Head ... kind=head`、`Care: pat rejected: cooldown=9.0s`、`Wave: triggered by head pat`、`drop: cancelled, the pet is in hand`；`CHECK busy=False phaseB_bad=True`，`RESULT FAIL`。默认重力下的 `actions/bug_drop_click_head_v3564.summary.txt` 同样复现：`y_at_click=-125`、`active_at_click=True`、`fxmax=9`，且 `Care: pat ok: mood=82 (+2)`，随后 `drop: cancelled`、`y_end=177`（目标 390，停在下坠中途）；抓帧 `actions/bug_drop_click_head_v3564_slow_midfall_after_click.png` 可见头顶仍冒出爱心。
  - 修复前身体 `actions/bug_drop_click_body_v3564_slow.summary.txt`：`PHASE_B y_at_click=-136`、`active_at_click=True`、`fxmax=5`，日志 `pick: joint=chest ... kind=body`、`drop: cancelled`；`CHECK busy=False phaseB_bad=True`，`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（7 增 1 删）：在真实鼠标点击的 busy 判断 `if (spinStart >= 0.0f || jumpStart >= 0.0f)` 中补上 `|| dropIn.active || dropIn.flag.load()`，命中时沿用既有日志 `Pat: ignored (busy)` / `Tap: ignored (busy)`，不进入 `pick`、不冒粒子、不装挥手 IK、不写照顾数值/冷却。`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未动；备份 `build\qban_v1\_backup_main_pre_drop_click_busy.cpp`（`199,697 B / 6123014E8BBFF4E4A0ABDC42B32165B16CEE3D944EA6E8FD172917F1368F5DC0`）；新 `main.cpp` 为 `200,167 B / C9F52E096057BC80E6FBFC7BA7DFAFDC353AD8BD031153A8F97CC864F4ACDA97`。
- **正反实测（修复后 v3.5.65 壳）**：
  - `actions/bug_drop_click_head_v3565.summary.txt`：Phase A 正常空投落地后点头部仍 `pick kind=head` + `Care: pat ok` + `Wave: triggered by head pat`；Phase B 空投中途 `y_at_click=-139`、`active_at_click=True`、`fxmax=0`，只出现 `Pat: ignored (busy)` 与 `drop: cancelled, the pet is in hand`，`CHECK phaseA_ok=True busy=True phaseB_bad=False`，`RESULT PASS`；抓帧 `actions/bug_drop_click_head_v3565_midfall_after_click.png` 头顶无爱心。
  - `actions/bug_drop_click_body_v3565.summary.txt`：Phase A 落地后点身体仍 `pick kind=body` + `fxmax>0`；Phase B 中途 `y_at_click=-136`、`active_at_click=True`、`fxmax=0`，只出现 `Tap: ignored (busy)` 与 `drop: cancelled`，`CHECK phaseA_ok=True busy=True phaseB_bad=False`，`RESULT PASS`。
  - 回归：`actions/reg_nap_body_fade_v3565.summary.txt` 仍 `y=520 pick=37 kind=body off=39 tap_deferred=38 cleared=42 tap_resumed=43 pick_before_cleared=True resumed_before_cleared=False`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3565.txt`）。
- **边界**：本轮只修坠落期间摸头/身体点击反馈与统计被提前触发的问题；左键按下取消空投并把桌宠接在手里、松手停在当前位置的原有“接住”行为保持不变。`dropIn.flag` 已置位但尚未开始下坠的同帧也按 busy 处理。证据用 `WHALE3D_DROPIN_GRAVITY=40` 放慢下坠以便稳定命中；身体探针用 `WHALE3D_DYNAMICS=0` 固定拾取点，头部探针保持默认动力学。只实测 450×660、`work=(0,48,1920,1080)`；未测 150×220、多显示器或其它 DPI。

## 打盹中收到 UDP 情绪会顶开睡眼并保持睁眼（v3.5.66-qban）

「深挖bug」沿睡眠表情边界继续审计：v3.5.56 已让打盹中从托盘/设置改选表情不再顶开睡脸，但 UDP 情绪总线这条路径没有睡眠守卫。打盹中壳虽然把模型强制切成闭眼 `blink`，可 `Model::applyEmotion()` 开头会把 `forcedFace` 清成 `-1`（并可能把 `emotionFrame` 设为微笑帧、设置悲伤/惊讶 morph）；下一帧 `updateFace()` 不再走强制闭眼，而是按眨眼定时器/微笑叠层选帧，于是桌宠仍保持坐姿打盹和 Zzz 粒子，眼睛却睁开并一直停留在睁眼状态（happy 还会变成微笑，neutral 直接变成默认睁眼）。`surprised` 同理会顶开睡眼并触发 `dynamics.applyImpulse` 的惊讶 squash 冲量。

- **缺陷（实测，修复前 v3.5.65 壳）**：
  - 新增 `_probe_nap_emotion.py`（背景布 + 真实窗口，450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`、`NAP_SECONDS=30`、`EMOTION_PORT=47941`、`DYNAMICS=0`、`FX_TRACE=1`）：先经托盘 1025 进入打盹等待 1.0 秒抓 `01_napping`，发 UDP `happy`（intensity 0.90、attack 160ms、release 420ms）后抓 380ms / 1630ms，再发 `neutral` 抓 500ms / 1400ms；随后托盘 1025 唤醒并在清醒状态再发 `happy` 作正对照。
  - 修复前运行在回下载的 v3.5.65 exe（`B6FE076D...`）上，`actions/bug_nap_emotion_v3565.summary.txt`：`Emotion: happy ... face=blink`、`Emotion: neutral ... face=smile` 两包均在 `Nap: on` 之后且期间没有 `Nap: off`，`applied_total=3`（睡眠中 2 包 + 醒后 1 包）、`ignored_sleeping=0`、`sleep_bad=True`、`RESULT FAIL`。注意日志里的 `face=blink` 是 `applyEmotion()` 已清 `forcedFace`、但模型尚未 `update()` 刷新 `faceFrame` 时读到的旧值，不能据此误判睡脸未被破坏。
  - 画面证据：`actions/bug_nap_emotion_v3565_face_zoom.png` 四格为脸部 2× 放大——`01_napping` 闭眼；`03_happy_1630ms` 与 `05_neutral_1400ms` 仍是打盹坐姿和 Zzz，但眼睛已睁开（happy 带微笑弧线，neutral 恢复默认睁眼）；`07_awake_happy_350ms` 为醒后正对照，正常大眼微笑。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（9 增 0 删）：在 `emotionFrames` 的逐包循环最前加睡眠守卫——若 `napping` 为真，打印 `Emotion ignored (sleeping): <name> intensity=... source=... face=...` 后 `continue`，整包跳过：不调用 `applyEmotion`、不写 viseme、不更新 emote gaze/lean/performance、不切 `form`、不显示卡片、不触发 `surprised` 冲量；不排队不补发，醒来后的新包正常生效。`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未动；备份 `build\qban_v1\_backup_main_pre_nap_emotion_ignore.cpp`（`200,167 B / C9F52E096057BC80E6FBFC7BA7DFAFDC353AD8BD031153A8F97CC864F4ACDA97`）；新 `main.cpp` 为 `200,638 B / D16AB6DAF715F8F2CA6362200DE99D05E5546E17B566B6CC424F958338663C17`。
- **正反实测（修复后 v3.5.66 壳）**：
  - `actions/bug_nap_emotion_fixed_v3566.summary.txt`：打盹中两包分别记 `Emotion ignored (sleeping): happy ... face=blink` 与 `Emotion ignored (sleeping): neutral ... face=blink`，期间无 `Emotion:` 生效日志、无 `Emotion startle`；托盘 1025 唤醒后记 `Nap: off reason=tray ... poseOut=blend` 与 `NapPose: self joint overrides cleared`，随后清醒 `happy` 仍记 `Emotion: happy ... face=smile`；`SUMMARY nap_on=True nap_off=1 applied_total=1 ignored_sleeping=2 startle=0 sleep_bad=False awake_ok=True PASS=True`，`RESULT PASS`。
  - 画面证据：`actions/bug_nap_emotion_fixed_v3566_face_zoom.png` 中 `03_happy_1630ms`、`05_neutral_1400ms` 与 `01_napping` 一样保持闭眼睡脸（头部仅随呼吸/摇摆在像素级偏移），`07_awake_happy_350ms` 正常显示醒后微笑大眼。
  - 回归：`_release_e2e.py` 8 场景（idle / wave / wander / gazeR / drag / dropin / happy / surprised）全部跑完（`actions/release_e2e_v3566.txt`），清醒 `happy` 仍记 `Emotion: happy ... face=smile`，清醒 `surprised` 仍记 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40` 与 `Emotion: surprised ... face=open`。
- **边界**：守卫只覆盖 `napping=true` 的坐姿打盹与躺睡；`endNap()` 后 0.28 秒唤醒缓出窗口内 `napping` 已为假，此时新到的情绪包按清醒路径立即生效（未单独验证该窗口，属预期行为）。打盹中情绪包被直接丢弃、不排队；显式唤醒仍走点击/托盘问候/照顾/空投/转圈/跳跃的既有路径，不由情绪包唤醒。探针设 `WHALE3D_DYNAMICS=0` 以便固定画面，因此 `surprised` 冲量在睡眠中的抑制由代码位置（守卫在 `applyTo`/冲量之前）保证、未单独用 `surprised` 抓帧实测；只测 450×660，未测 150×220、多显示器或其它 DPI。

## UDP 情绪后进入打盹/照顾临时表情，醒来/到期丢失用户基础表情（v3.5.67-qban）

「深挖bug」沿 v3.5.66 的睡眠表情边界继续审计：`Model::applyEmotion()` 为了让情绪临时覆盖表情，会在开头把 `forcedFace` 清成 `-1`，于是 `Model::faceMode()` 立刻变成 `"auto"`，即使用户原本通过托盘/设置选了 `Smile`/`Blink`/`Open`。之前 `trayNap`、`trayLie`、`applyCareVisual` 与环境小开心 `perk` 都用 `model.faceMode()` 快照“醒来/临时表情到期要恢复的基础表情”。因此刚收到 UDP 情绪（如 `happy`）后进入打盹，醒来时 `napRestoreFace` 是 `auto` 而不是用户所选的 `Smile`/`Blink`；清醒时情绪期间喂食，2.4 秒临时微笑到期后也会回到 `auto`，把 `Smile` 覆盖掉。托盘/设置仍按 `facePref_` 勾选原基础表情，与实际画面不一致。

- **缺陷（实测，修复前 v3.5.66 壳 `DAC50D36...`）**：
  - 新增 `_probe_nap_face_pref.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`NAP_SECONDS=30`、`EMOTION_PORT=47941`、`DYNAMICS=0`、`WHALE3D_FACE=smile|blink`）：启动 0.55 s 抓 `00_awake_base`，发 UDP `happy`（intensity 0.90、attack 160ms、release 420ms）后抓 `01_after_udp_happy`，托盘 `1025` 打盹 1.05 s 抓 `02_napping`，再发 `1025` 唤醒并抓 `03_woke_650ms` / `04_woke_2000ms`，同时从 `fps=... face=` 采样醒来后的表情序列。
  - 修复前 Smile：`actions/bug_nap_face_pref_v3566.summary.txt`：`Emotion: happy ... face=smile` → `Nap: on ... face=blink` → `Nap: off reason=tray ... poseOut=blend`，醒来 `AFTER_WAKE_FACES ['blink','open','open']`、`wake_ok=False`、`RESULT FAIL`；`actions/bug_nap_face_pref_v3566_face_zoom.png` 最后两格为默认睁眼脸，不再是 Smile 的笑脸。修复前 Blink：`actions/bug_nap_face_pref_blink_v3566.summary.txt` 醒来 `['blink','open']`，从闭眼偏好变成 Auto 的默认眨眼/睁眼，`RESULT FAIL`。
  - 同伴探针 `_probe_care_face_pref.py`（`FACE=smile` → UDP happy → 托盘 `1017` 喂食 → 等 3.1 s 跨过 2.4 s 临时 `smile`）：修复前 `actions/bug_care_face_pref_v3566.summary.txt` 末尾 `FACES_TAIL ['smile','smile','smile','open']`，临时微笑到期回到 `auto`，`PASS=False`。
- **修复**：只改壳 `hosts/win-shell/shell_ui.h` 与 `hosts/win-shell/main.cpp`。`shell_ui.h` 增加只读访问器 `std::string facePref() const`，返回 UI 已维护的用户基础选择；`main.cpp` 把 6 处“基础表情快照/兜底”从 `model.faceMode()` / `"auto"` 改为 `ui.facePref()`：`trayNap` 与 `trayLie` 的 `napRestoreFace` 快照、`endNap` 的 `napRestoreFace.empty()` 兜底、`cancelCareFaceForSleep` 的 `careRestoreFace.empty()` 兜底、`applyCareVisual` 的 `careRestoreFace` 快照、环境 `perk` 的 `careRestoreFace` 快照。未改 `shell_ui.cpp`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `build\qban_v1\_backup_main_pre_napfacepref.cpp`（`200,638 B / D16AB6DAF715F8F2CA6362200DE99D05E5546E17B566B6CC424F958338663C17`）与 `build\qban_v1\_backup_shellui_pre_napfacepref.h`（`6,753 B / 874AB0CBCA67685BE5DF5967C93E555CA293BE16F502707E4EA533FD9EF9A60D`）；新 `main.cpp` `200,640 B / 9540F33B7AF9A182396FFCACF47D2FC53A41FF4F70A2A1D8ECDC7E9BCADEB8A9`，新 `shell_ui.h` `7,046 B / 08E9A14866C239A58D5C2E29C49725B8EF53425D97F6A7463F3C92AAEB7C25B6`。
- **正反实测（修复后 v3.5.67 壳 `82EEA0DF...`）**：
  - `actions/bug_nap_face_pref_fixed_v3567.summary.txt`（Smile）：`Emotion: happy ... face=smile` → `Nap: on ... face=blink` → `Nap: off reason=tray ... poseOut=blend` → 醒来 `AFTER_WAKE_FACES ['smile','smile']`，`PASS=True`；`actions/bug_nap_face_pref_fixed_v3567_face_zoom.png` 最后两格恢复 Smile 笑脸。
  - `actions/bug_nap_face_pref_blink_fixed_v3567.summary.txt`（Blink）：醒来 `AFTER_WAKE_FACES ['blink','blink']`，`PASS=True`。
  - `actions/bug_care_face_pref_fixed_v3567.summary.txt`（喂食临时微笑）：`FACES_TAIL ['smile','smile','smile','smile']`，到期后回到用户 Smile，`PASS=True`。
  - 无 UDP 对照 `actions/bug_nap_face_pref_noemo_reg_v3567.summary.txt`：不设情绪直接打盹/唤醒，`BASE_FACES ['smile']` → `AFTER_WAKE_FACES ['smile','smile','smile']`，`PASS=True`。
  - 回归：v3.5.66 睡眠情绪守卫 `_probe_nap_emotion.py` / `actions/nap_emotion_reg_v3567.summary.txt` 仍 `ignored_sleeping=2`、`awake_ok=True`、`PASS=True`；`_release_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）全部 `done`（`actions/release_e2e_v3567.txt`），清醒 happy 仍 `face=smile`、清醒 surprised 仍 `Emotion startle` 与 `face=open`。
- **边界**：本轮只修“临时覆盖结束后的基础表情恢复来源”，不改 `Model::applyEmotion()` 清醒时清 `forcedFace` 后情绪期间的表情优先级，也不新增清醒时情绪结束后自动重套基础表情的逻辑（仍沿用原情绪优先语义）；只直接验证 `Smile`/`Blink` 两种基础偏好的打盹/唤醒与 `Smile` + 喂食临时表情，环境 `perk` 共用同一 `careRestoreFace` 快照路径但未单独触发抓帧；未验证托盘/设置菜单勾选显示（仍读 `facePref_`）、`Open` 的眨眼时序、躺睡（`trayLie` 共用同一快照）与 `150×220` / 多显示器 / 其它 DPI。

## 中文/非 ANSI 包目录下 `content.json` 内容清单被静默判为 absent（v3.5.133-qban）

v3.5.132 修了照顾状态/日记的 Unicode 路径，但启动阶段的包完整性校验 `hosts/win-shell/content_manifest.cpp` 仍用窄 `std::ifstream(std::string)` 打开 `content.json`、清单内文件和参与哈希的文件。`main.cpp` 把 `SDL_GetBasePath()` 返回的 UTF-8 目录直接传进来；在中文/非 ANSI 包目录（例如 `中文包\3d`）下，第一处打开 `content.json` 就失败，函数却以 `if (!in) return true; found=false` 把“打不开”等同于“没有清单”，主程序打印 `Content manifest: absent; legacy asset paths` 后继续启动。结果是：**存在 `content.json` 时整段哈希校验被跳过，哪怕清单里的模型哈希被改坏也不会拦截（fail-open）**，用户看不到任何报错。

- **缺陷（实测，v3.5.132 壳 `EAF6750B...`）**：新增 `_probe_content_manifest_v3633.py`，把发布包复制到临时 ASCII/中文目录，在 `3d/content.json` 生成 `whale3d-content-package-v1` 清单（3 个文件：QBan 模型、atlas、card manifest；`cards.count=1`；`3d/assets/2d_bridge` 从包内 `assets/2d_bridge` 复制进临时副本以满足路径必须在 `3d` 下的约束）。基线：`valid_ascii` 对照 `Content manifest: verified package hashes`、`PASS=True`（证明清单 schema 有效）；`valid_cn` 却打印 `Content manifest: absent; legacy asset paths`、`PASS=False`；`corrupt_cn`（模型 sha 末位改坏）同样 `absent`，窗口仍出现、退出码 0、`PASS=False`，确认为静默 fail-open。
- **修复（只改壳 `hosts/win-shell/content_manifest.cpp`）**：引入 `<filesystem>`，新增 `manifestFsPath(utf8) = std::filesystem::u8path(utf8)`，把 `sha256File()`、`validate()` 读取 `content.json`、读取清单文件大小共 3 处窄流改为按 `filesystem::path` 打开，使 Win32 收到正确 UTF-16 路径。未改 `main.cpp` 调用约定、`wg3d.dll`、模型、设置窗、照顾/DND、relaunch 或表情逻辑；备份 `hosts/win-shell/content_manifest.cpp.bak_v3633`（`728C2C3C3F73AD6BCADD5E5BC7EFB322E1D96326E9705307A6A491F9B60E6980`）。
- **正反实测**：修复后（新壳 `8240388A...`）`valid_ascii`、`valid_cn` 均打印 `Content manifest: verified package hashes`、窗口出现、`PASS=True`；`corrupt_cn` 打印 `Content manifest: FAIL (content.json model sha mismatch)`，不创建窗口、退出码 1、`PASS=True`，fail-open 关闭。关键旧回归 11 项 `PASS=True`：`reg_care_explicit_cn_v3633`、`reg_care_explicit_unicode_v3633`、`reg_care_explicit_unicode_reload_v3633`、`reg_care_appdata_unicode_v3633`（v3.5.132）、`reg_cn_package_cn_othercwd_v3633`（v3.5.131，`PROBE_WAIT=8`）、`reg_unicode_model_inplace_v3633` / `reg_unicode_model_relaunch_v3633`（v3.5.130）、`reg_settings_model_load_fail_v3633`（v3.5.125）、`reg_settings_model_rollback_v3633`（v3.5.126）、`reg_settings_relaunch_broken_v3633` / `reg_settings_relaunch_valid_v3633`（v3.5.127）。
- **新资产**：壳 `whale3d.exe` `3,826,091 B / 8240388A7A03B745926B6F324B6781F554F5FD23BD800836B2EADBA3CB9798B4`；`wg3d.dll` 仍 `EF7102CF...`；QBan 模型仍 `B8D0FB5E...`；正式包仍不含 `content.json`，仍只有 `whale_girl_qban.wgm` 一个模型。
- **边界**：正式 QBan 发布包没有 `content.json`，中文目录清单校验只在临时副本验证；临时副本额外把 `assets/2d_bridge` 复制到 `3d/assets/2d_bridge` 供清单引用，未改正式包结构；未重测设置窗淡入淡出数值/组合框等其余旧回归（本轮只改启动清单读取，不涉及这些逻辑）；未改 `--shot` 等测试输出路径；代码签名仍为未签名；旧 v66/0.97 成人线仅归档。

## 重启后窗口位置丢失、总回到屏幕右下角（v3.5.168-qban）

壳启动时只在 `placeBottomRight(win, 80, 30)` 放一次默认位置，退出也不记录当前位置。用户把桌宠拖到顺手的位置（例如屏幕左侧/聊天窗旁边），下次启动它仍回到右下角，每次都要重新拖。

- **缺陷（实测，v3.5.167 壳 `223AC39C...`）**：新增 `_probe_window_pos_v3668.py`。`persist`：450×450 窗口启动后移到 `(320,180)` 再退出，重新启动回到 `(1390,600)`，无保存日志、无位置文件、无恢复日志，`restarted_at_target=False`、`PASS=False`；`clamp`/`invalid`/`minimized` 同样 `PASS=False`（`actions\base_window_pos_v3668.summary.txt`）。
- **修复（只改 `hosts/win-shell/main.cpp`）**：新增窗口位置持久化。退出时用已有的 `petCareWriteAtomic()` 临时文件写完再原子替换（失败保留旧文件），写入 `x y` 一行；路径优先级 `WHALE3D_WINDOW_POS_FILE` → `%APPDATA%\WhaleGirlQBan\window_pos.txt`，`WHALE3D_MULTI_INSTANCE=1` 且未指定覆盖路径时保持临时（不写真实文件），日志 `Window position: ephemeral session position`。启动时严格解析两个整数（拒绝多余字段、越界 `±100000`、损坏文本），按窗口中心找最近显示器 `SDL_GetDisplayForPoint`，再用拖拽松手同一套“每轴至少保留 40%、最低 96 px 可见”规则夹回工作区；最小化退出（`SDL_WINDOW_MINIMIZED` 或 `-32000` 图标哨兵）跳过保存，避免把旧位置覆盖成屏幕外。日志：`Window position: saved x=.. y=.. -> ...`、`skip save (minimized=1 ...)`、`save FAIL`、`no saved position`、`ignored invalid data '...'`、`restored x=.. y=.. (saved ..,..; clamped) from ...`。构建时仍从独立副本还原 `pet_care.h` 为 `HEAD`，未带入并行工作区未提交的照顾金币改动。新壳 `D9317FD5...`（`4,038,716 B`）；备份 `main.cpp.bak_v3668`（`5570C7735BAB1373DD358BC69B3BB2E6D4AB7AFCD21F4C49607AFF1EC92922CA`，`244,531 B`）。
- **正反实测（新壳 `D9317FD5...`）**：`persist` 移动到 `(320,180)` 后退出，位置文件内容 `320 180`，日志 `Window position: saved x=320 y=180`；重启恢复 `(320,180)` 并记 `restored x=320 y=180`。`clamp` 预置 `-5000 180`，恢复为 `(-270,180)`、保留 180 px 可见宽度并记 `; clamped`。`invalid` 预置 `garbage`，忽略并回退默认右下角 `(1390,600)`。`minimized` 启动恢复 `(300,200)` 后最小化退出，日志 `skip save (minimized=1 x=-32000 y=-32000)`，文件仍为 `300 200`。四项全 `PASS=True`（`actions\fixed_window_pos_v3668.summary.txt`）。
- **回归**：`reg_future_day_v3668`、`reg_cooldown_pat_v3668`、`reg_dnd_atomic_v3668`、`probe_diary_order_cap_v3654`、`reg_diary_rollover_v3668`、`reg_savedat_v3668`、`reg_drag_capture_v3668`、`fixed_reg_env_v3668`、`_test_care_behavior.py`、`_test_care_round2.py` 全 PASS（`actions\regress_v3668.txt`）。
- **边界**：只在正常退出路径保存（崩溃/断电来不及保存）；默认只写真实用户 `%APPDATA%` 文件，自动化保持临时；本机只验单主屏 1920×1080，未验多显示器重启恢复、混合 DPI；未改 `pet_care.h`、`shell_ui.cpp`、模型/引擎/内容清单；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 环境调节量超大值让漫步冻结、空投落地冲量溢出（v3.5.167-qban）

`WanderState::readEnv()` 与 `DropIn::readEnv()` 解析 `WHALE3D_WANDER_SPEED` / `WHALE3D_DROPIN_GRAVITY` 时只判断 `parsed > 0.0f` 就接受，`1e30` 这类有限但超大的值可以直接进入运动积分：漫步用 `std::lround(speed*dt)` 算每帧位移，整数溢出回绕后窗口卡在 `x=0`；空投用 `gravity` 积分下落速度，落地 `impact` 达到 `1.67e28`。

- **缺陷（实测，v3.5.165 壳 `C32C0929...`）**：新增 `_probe_env_nonfinite_v3667.py`。`wander_huge`（`WHALE3D_WANDER_SPEED=1e30`，450×450，先定位到 `(300,300)` 再测 2 秒）：窗口 `r0=[0,300,450,750]`、`r1=[0,300,450,750]`，`dx_2s=0`，`walks_normally=False`，`PASS=False`（`actions\base_env_nonfinite_v3667_wander_huge.summary.txt`）。`drop_huge`（`WHALE3D_DROPIN_GRAVITY=1e30`）：`drop: landed ... impact=16666668098049391048689451008`，`impact_sane_500_5000=False`，`PASS=False`（`actions\base_env_nonfinite_v3667_drop_huge.summary.txt`）。注：MinGW 的 `atof("inf")` 返回 `0`，已被旧逻辑自然忽略；可复现输入是有限超大值 `1e30`。
- **修复（只改 `hosts/win-shell/main.cpp`）**：两处 `readEnv()` 都改为 `std::isfinite(parsed) && parsed > 0.0f && parsed <= cap`，漫步上限 `2000` px/s、空投重力上限 `100000`；不合法时保持默认并记录 `Wander: ignored invalid WHALE3D_WANDER_SPEED=%s (fallback %.1f)` 或 `DropIn: ignored invalid WHALE3D_DROPIN_GRAVITY=%s (fallback %.0f)`。构建时把 `hosts/win-shell` 拷到独立目录并把 `pet_care.h` 还原为 `HEAD` 版本，未带入并行工作区里未提交的照顾金币改动。新壳 `223AC39C...`（`4,031,097 B`）；备份 `main.cpp.bak_v3667`（`5BCD528CF7EF8204407698B6DBB3634C2E2E8AD57AAEDD311BCBC3EAD97D77F4`，`243,578 B`）。
- **正反实测（新壳 `223AC39C...`）**：`wander_huge` 回退默认 88 px/s，窗口 `[346,300,796,750]` → `[523,300,973,750]`，`dx_2s=177`，日志 `Wander: ignored invalid WHALE3D_WANDER_SPEED=1e30 (fallback 88.0)`，`PASS=True`（`actions\fixed_env_nonfinite_v3667_wander_huge.summary.txt`）。`drop_huge` 回退默认重力 2600，`impact=2253`（`impact_sane_500_5000=True`、`impact_finite=True`），日志 `DropIn: ignored invalid WHALE3D_DROPIN_GRAVITY=1e30 (fallback 2600)`，`PASS=True`（`actions\fixed_env_nonfinite_v3667_drop_huge.summary.txt`）。旧回归全过：`reg_future_day_v3667`、`reg_cooldown_pat_v3667`（真实点头）、`reg_dnd_atomic_v3667`、`probe_diary_order_cap_v3654`、`reg_diary_rollover_v3667`、`reg_savedat_v3667`、`reg_drag_capture_v3667`（正常拖拽与失焦释放 `stuck_delta=(0,0)`）、`_test_care_behavior.py`、`_test_care_round2.py`（`actions\regress_v3667.txt`）。
- **边界**：只防环境变量手改或脚本传错值，正常范围内的速度/重力行为不变；`1e30` 虽为有限数仍会被上限拒绝；未改 `pet_care.h`、`shell_ui.cpp`、模型/引擎/清单；未测混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 照顾升级时 `CareResult::leveled` 永不置位，升级日志从不输出（v3.5.165-qban）

`pet_care.h` 的 `CareResult` 定义了 `bool leveled = false`，`main.cpp` 两处照顾入口（托盘/点击）都在 `if (cr.leveled / pr.leveled)` 后输出 `Care: level up -> Lv.%d coins=%d`。但 `addExp()` 只累计经验、涨等级、加金币，从未把 `leveled` 置为 true，`apply()` 的五个成功分支（feed/clean/play/work/pat）也没有回填；结果等级、经验、金币和菜单状态都正常，唯独“升级”这件事从未被报告，相关日志是死代码，后续排查/反馈升级问题也没有可核对的事件。

- **缺陷（实测，v3.5.164 壳 `EDE57753...`）**：新增 `_probe_levelup_v3665.py`。状态 `level=1 exp=44 coins=100`，发托盘喂食命令；基线壳确实升到 `level=2 exp=0 coins=109`（喂食日志 `Care: feed ok: ... coins=109 exp=0/100`），但 `Care: level up ->` 日志缺失，`leveled_to_2=True`、`levelup_logged=False`、`PASS=False`（`actions\base_levelup_v3665.summary.txt`）。对照例 `exp=0` 喂食后仍 `Lv.1 exp=6 coins=94`，不得出现升级日志。
- **修复（只改 `hosts/win-shell/pet_care.h`）**：`addExp(int n, bool* leveled = nullptr)` 在 `while (level < kMaxLevel && exp >= expNeed())` 实际 `++level` 后置 `if (leveled) *leveled = true;`；五个调用点改为 `addExp(6/4/8/10/2, &r.leveled)`。不改经验曲线、升级金币 +15、金币/等级上限、状态行或 UI；`kWork` 的 `coins += 10` 未加 `kMaxCoins` 夹取属另一条超界候选项，本轮不动。备份 `pet_care.h.bak_v3665`（`C4AE19B75DBEAC6BF9FE7CDB71980D192356BAAE5F680D917C91E8DEA5B2551A`，`26,831 B`）；未改 `main.cpp`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `C32C0929...`，`4,031,577 B`）**：同一探针升级例得到 `level=2 exp=0 coins=109` 且日志 `Care: level up -> Lv.2 coins=109`，`PASS=True`；对照例 `level=1 exp=6 coins=94` 且无升级日志，`PASS=True`（`actions\fixed_levelup_v3665.summary.txt`）。旧回归全过：`reg_savedat_v3665`、`reg_future_day_v3665`、`reg_cooldown_stamp_v3665`、`reg_dnd_atomic_v3665`、`reg_diary_rollover_v3665`、`probe_diary_order_cap_v3654`、`reg_drag_capture_v3665`、`reg_drag_offscreen_v3665`、`_test_care_behavior.py`、`_test_care_round2.py`（`actions\regress_v3665.txt`）。
- **边界**：只修正 `leveled` 标志和日志，不改照顾数值、升级阈值或菜单显示；一次动作连升多级仍只输出一条升级后的等级/金币日志（`while` 循环后等级已到最终值）；`CareResult::leveled` 目前唯一消费者是两处 `SDL_Log`，所以这是诊断事件缺失而非数值错误；未新增 UI 升级弹窗/气泡；`WHALE3D_WANDER_SPEED` 非有限值、`kWork` 金币上限漏夹仍未处理；未测混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 桌宠拖到屏幕外沿后只剩透明边且无法拉回（v3.5.164-qban）

拖拽路径在 `SDL_EVENT_MOUSE_MOTION` 里直接按全局鼠标位移调用 `SDL_SetWindowPosition`，没有屏幕边界钳制。Q版窗口 450×450 的左缘约 110 px 是命中掩码透明/点击穿透区，把宠物拖到最右侧显示器外沿再松手后，窗口只剩约 111 px 在屏内（几乎全是透明边），鼠标点不到宠物本体；托盘“显示窗口”只切换可见性、不重置位置，用户只能重启恢复。

- **缺陷（实测，v3.5.163 壳 `D33A67B1...`）**：新增 `_probe_drag_offscreen_v3664.py`（真实鼠标拖拽）。窗口先放到主屏 `(240,180)`，抓住窗口左缘不透明处 `(+110,+280)` 一直拖到虚拟桌面右缘 `x=3359`（本机跨到右侧副屏），松手后窗口矩形 `[3249,180,3699,630]` 落在副屏工作区 `[1920,48,3360,900]` 内仅 `111 px` 宽（可见比例 `24.67%`），低于 40% 门槛 `[180,180]`，`keeps_min_visible=False`，`PASS=False`（`actions\base_drag_offscreen_v3664.summary.txt`）。
- **修复（只改 `hosts/win-shell/main.cpp`）**：左键松手时读取窗口位置/尺寸与所在显示器（`SDL_GetDisplayForWindow`，为 0 时回退 `SDL_GetPrimaryDisplay`），`SDL_GetDisplayUsableBounds` 取工作区；每轴按 `keep = min(max(96, size*2/5), usable/2)` 钳制窗口位置（`minPos = lo - size + keep`，`maxPos = hi - keep`），越界才 `SDL_SetWindowPosition` 并记录 `drag: clamped window ...`。备份 `main.cpp.bak_v3664`（`7DEBF0DB11192D50CFD80E9427CDD7F59BCE80440891A3690CFE6B927BD184C5`，`241,470 B`）；未改 `pet_care.h`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `EDE57753...`，`4,031,065 B`）**：同一探针在修复壳上把窗口从 `[3249,180,3699,630]` 夹回 `[3180,180,3630,630]`，副屏工作区可见 `180 px`（`40.0%`），日志 `drag: clamped window 3249,180 -> 3180,180 (keep 180,180)`，`PASS=True`（`actions\fixed_drag_offscreen_v3664.summary.txt`）。正常拖拽/失焦释放回归 `reg_drag_capture_v3664`：普通拖拽移动 `(36,24)`、拖拽中切前台后松手不粘鼠标 `stuck_delta=(0,0)`，`PASS=True`（`actions\reg_drag_capture_v3664.summary.txt`）。旧回归全过：`reg_future_day_v3664`、`reg_cooldown_pat_v3664`（真实点头）、`reg_dnd_atomic_v3664`、`probe_diary_order_cap_v3654`、`reg_diary_rollover_v3664`、`reg_savedat_v3664`、`_test_care_behavior.py`、`_test_care_round2.py`（`actions\regress_v3664.txt`）。
- **边界**：只钳制松手瞬时位置，拖拽过程中窗口仍跟随光标；每轴保留 `40%`（最低 `96 px`，且不超过工作区一半），在 450×450 下为 `180 px`，可露出约 70 px 宠物本体便于再次抓回；多显示器下按窗口所在/最近显示器工作区计算；`WHALE3D_WANDER_SPEED` 非有限值仍未处理；未测混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 未来日期 `day=` 注入未来日记行并挤掉真实历史（v3.5.163-qban）

v3.5.161 起 `PetCare::load()` 只接受真实日历格式的 `day=`（YYYY-MM-DD），但格式合法不等于日期合理：`day=2099-01-01` 仍会通过 `isValidDayString`，`ensureDay()` 把它当成“已完成的一天”快照成 `2099-01-01` 的日记行。若日记已有 30 天真实记录，这条未来行会参与“保留最新 30 天”排序，把最早的真实日期挤掉。

- **缺陷（实测，v3.5.162 壳 `FBB418F4...`）**：新增 `_probe_future_day_v3663.py`。`future_empty`：空日记 + `day=2099-01-01` 与五项互动计数，基线退出后写出两行 `['2026-12-24', '2099-01-01']`；`future_cap`：预置 30 天真实日记（2026-11-25 至 2026-12-24）+ 同样状态，基线退出后 30 行中最旧的真实 `2026-11-25` 被挤掉、末尾多出 `2099-01-01`，`PASS=False`（`actions\base_future_day_v3663.summary.txt`）。
- **修复（只改 `hosts/win-shell/pet_care.h`）**：`load()` 循环前取 `today = todayStr()`，新增 `validDay = [&today](const std::string& s) { return isValidDayString(s) && s <= today; }`；`day=` 读取改为 `day = validDay(val) ? val : std::string()`。YYYY-MM-DD 补零后可直接按文本比较，晚于当天的日期一律视为无效，不进入 `finishedDiaryLines_`。备份 `pet_care.h.bak_v3663`（`4E95008287925DCB66527DF91C0EDA900E290B1E1DC300A43C1A8E27CD445CB6`，`26,232 B`）；未改 `main.cpp`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `D33A67B1...`，`4,029,865 B`）**：`future_empty` 退出只剩 `['2026-12-24']` 一行，`PASS=True`；`future_cap` 仍为 30 行、无未来日期、`2026-11-25` 至 `2026-12-24` 全部保留且无重复，`PASS=True`（`actions\fixed_future_day_v3663.summary.txt`）。回归：`reg_corrupt_day_v3663`（`bad day` / `2026-13-40` 仍只写当天行）`PASS=True`、`reg_corrupt_care_v3663`（`saved_level=1/exp=6`）`PASS=True`、`reg_cooldown_stamp_v3663`（`huge_future`/`clock_rollback` 成功、`recent_valid` 仍拒 `13.1s`/`28.1s`）`PASS=True`、`reg_cooldown_pat_v3663`（真实点头 `Care: pat ok: mood=54 (+4)`）`PASS=True`、`probe_diary_order_cap_v3654`、`reg_diary_rollover_v3663`（跨天快照保留昨日计数）、`reg_dnd_atomic_v3663`、`_test_care_behavior.py`、`_test_care_round2.py` 全部 `PASS`/退出 0（`actions\regress_v3663.txt`）。
- **边界**：判定为 `day > 本机当天`（文本比较，无宽限）；系统时钟回拨后原先保存的“未来日”会被丢弃并清零当日计数，这是与 v3.5.162 冷却时间戳一致的取舍；`savedAt` 仍未做范围校验；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 异常冷却时间戳永久锁死玩耍/打工/摸头（v3.5.162-qban）

`PetCare::load()` 读取 `lastPlay`、`lastWork`、`lastPat` 时只检查 `isfinite`，直接接受任意有限值。冷却判断是 `last + 20/60/15 - now > 0`，因此手工编辑/异常写入的 `1e308`，或系统时钟曾经超前、之后被校正回去留下的未来时间戳，都会让对应动作在启动后持续几年甚至永远被“冷却中”拒绝，且退出时还会把巨大时间戳原样写回状态文件。

- **缺陷（实测，v3.5.161 壳 `A998F6E3...`）**：新增 `_probe_cooldown_stamp_v3662.py`（`huge_future`：`lastPlay/lastWork/lastPat=1e308`；`clock_rollback`：`lastPlay/lastWork=now+86400`、`lastPat=now+120`；`recent_valid`：`lastPlay=now-5`、`lastWork=now-30` 作为合法冷却正对照）与 `_probe_cooldown_pat_v3662.py`（`lastPat=1e308` 后真实鼠标点头部）。基线：`huge_future` 玩耍/打工分别 `Care: play rejected: cooldown=1e308` / `Care: work rejected: cooldown=1e308`；`clock_rollback` 分别被拒 `86418.7s` / `86458.7s`；`lastPat=1e308` 点头得到 `Care: pat rejected: cooldown=1e308`；退出写回仍为巨大值，两探针 `PASS=False`（`actions\base_cooldown_stamp_v3662.summary.txt`、`actions\base_cooldown_pat_v3662.summary.txt`）。
- **修复（只改 `hosts/win-shell/pet_care.h`）**：`load()` 循环前计算一次 `now = nowSec()`，新增 `validStamp = [now](double d) { return (std::isfinite(d) && d >= 0.0 && d <= now) ? d : 0.0; }`；`lastPlay/lastWork/lastPat` 的读取改为 `lastPlay = validStamp(d)` 等，负数、非有限数与晚于当前时间的未来时间戳一律清零，正常过去时间戳保持不变，合法冷却仍按原规则拒绝。离线补算复用同一个 `now`。备份 `pet_care.h.bak_v3662`（`F6A0B462AA7CC504864A196BBE8C62109C1B8877F5AD6812D13FDCBFFE41BCE6`，`25,697 B`）；未改 `main.cpp`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `FBB418F4...`，`4,029,865 B`）**：`huge_future` 玩耍/打工均 `Care: play ok` / `Care: work ok`，退出后 `lastPlay/lastWork` 重写为当前时间、`lastPat=0`，`PASS=True`；`clock_rollback` 同样两项成功、三个时间戳全部合理，`PASS=True`；`recent_valid` 仍被拒且剩余冷却 `13.4s`/`28.4s` 合理、原时间戳保留，`PASS=True`（`actions\fixed_cooldown_stamp_v3662.summary.txt`）。真实点头 `lastPat=1e308`：修复后 `Care: pat ok: mood=54 (+4) exp=2/50 intimacy=21`，退出 `lastPat` 约为当前时间 `PASS=True`（`actions\fixed_cooldown_pat_v3662.summary.txt`）。回归：`reg_corrupt_day_v3662` `PASS=True`、`reg_corrupt_care_v3662` `PASS=True`（两例 `saved_level=1/exp=6`）、`_test_care_behavior.py`/`_test_care_round2.py`/`_probe_care_full.py` 退出 0、`probe_diary_order_cap_v3654` `PASS=True`、`reg_dnd_unicode_v3662` `PASS=True`、`reg_fullscreen_tray_v3662` `PASS=True`。
- **边界**：未来时间戳判定为 `> 启动时刻 now`（未设宽限，因为正常保存的时间戳必不晚于下次启动）；本轮未做真实系统时钟回拨，只构造等价未来时间戳；`savedAt` 仍只用于离线补算且本来就夹在 7200 秒内，未改；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 损坏的照顾状态日期向宠物日记注入假日期行（v3.5.161-qban）

`PetCare::load()` 读取 `care_state.txt` 的 `day=` 时直接 `day = val`，不做格式校验；下一次 `ensureDay()` 发现 `day != 今天`，就先 `finishedDiaryLines_.push_back(diaryLine())` 快照“前一天”，退出或跨天落盘时这条用损坏日期生成的假日记就被写进 `diary.txt`，还会参与日期排序和 30 天上限。手工编辑、截断或异常写入留下 `day=bad day`、`day=2026-13-40` 都会触发。

- **缺陷（实测，v3.5.160 壳 `4CC334EF...`）**：新增 `_probe_corrupt_day_v3661.py`，构造两份 `care_state.txt`（`bad_word`：`day=bad day`，`dayFeed=1/dayClean=1/dayPat=2`；`bad_date`：`day=2026-13-40`，同样带当日计数），真实启动后 `WM_CLOSE` 退出写日记。基线两例均 `line_count=2`、`bogus_count=1`：`bad_word` 写出 `bad day Q版陪伴小结：喂食1次、洗澡1次…`，`bad_date` 写出 `2026-13-40 Q版陪伴小结：…`，`only_today_line=False`、`no_bogus_day_line=False`，`PASS=False`（`actions\base_corrupt_day_v3661.summary.txt`）。
- **修复（只改 `hosts/win-shell/pet_care.h`）**：新增 `PetCare::isValidDayString(const std::string&)`，要求恰好 10 字符 `YYYY-MM-DD`、数字位全为 ASCII 数字、年份 `1970..9999`、月份 `1..12`、日号不超过当月天数（含闰年 2 月 29 日）；`load()` 的 `day=` 分支改为 `day = isValidDayString(val) ? val : std::string();`，损坏值直接丢弃，`ensureDay()` 只把今天设为 `day`，不会再快照假日期行；合法历史日期保持原行为。备份 `pet_care.h.bak_v3661`（`041C17F67F09893AFA5D9B87564C2D7E1D6464F7C6E3A7D96B9A03F9ED394A18`，`24,594 B`）；未改 `main.cpp`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `A998F6E3...`，`4,029,865 B`）**：同一探针修复后两例均 `line_count=1`、`prefixes=['2026-12-24']`、`bogus_count=0`，日记只保留今天真实一行（`only_today_line=True`、`no_bogus_day_line=True`、`today_line_kept=True`），`PASS=True`（`actions\fixed_corrupt_day_v3661.summary.txt`）。回归：`_test_care_behavior.py`、`_test_care_round2.py`、`_probe_care_full.py` 全退出 0；v3.5.159 损坏等级探针 `reg_corrupt_care_v3661` `PASS=True`（两例均 `saved_level=1/exp=6`）；v3.5.158 原子日记 `reg_atomic_diary_v3661` `PASS=True`（`monitor_min_size=121635960`、`small_samples=0`、`zero_samples=0`）；v3.5.154 跨天日记 `reg_diary_rollover_v3661` `PASS=True`、排序/去重/30 天上限 `probe_diary_order_cap_v3654` `PASS=True`；v3.5.132 Unicode 照顾路径 `reg_unicode_care_v3661` `PASS=True`。
- **边界**：本轮只覆盖两种损坏 `day` 字符串（非日期单词、越界月日）；合法日期、正常跨天快照与 30 天裁剪由现有回归覆盖；未做真实磁盘损坏注入；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 免打扰开关状态原地截断，写入中途会短暂变成空文件（v3.5.160-qban）

`ShellUi::saveDndPref()` 原来直接 `std::ofstream(path, std::ios::trunc)` 打开 `%APPDATA%\WhaleGirlQBan\dnd_state.txt` 再写一行 `dnd=0/1`。打开瞬间旧文件被清空；`out << ...` 只是写进缓冲区，真正的落盘在析构刷新时发生，中间还夹着一次 `SDL_Log()`。若此时进程退出、断电或磁盘写入失败，旧免打扰开关状态就丢失或留下空文件；下次启动会退回默认的关闭状态。另外 `loadDndPref()` 用 `line.find('1') != npos` 判断，`dnd=10`、`dnd=abc1` 这类异常内容会被误判为开启。

- **缺陷（实测，v3.5.159 壳 `6F52E2FE...`）**：新增 `_probe_dnd_atomic_v3660.py`。`large` 案例预置约 64 MB 的 `dnd_state.txt`（`dnd=0` + 填充行），真实启动后投递 `WM_COMMAND 1022`（`ID_TRAY_DND`）打开免打扰，同时紧循环监控文件大小；基线 `monitor_samples=122175`、`monitor_min_size=0`、`zero_samples=5`、`small_samples=120800`，最终内容 `dnd=1`（`final_size=7`），`large_atomic_ok=False`。`parse` 案例预置 `dnd=10`，日志 `LowDisturb: dnd restored=1`，被误判为开启，`parse_strict_ok=False`；合计 `PASS=False`（`actions\base_dnd_atomic_v3660.summary.txt`）。
- **修复（只改 `hosts/win-shell/shell_ui.cpp`）**：新增匿名命名空间辅助 `writeDndPrefAtomic(path, payload)`：同目录写 `<target>.tmp.<pid>`（二进制模式，避免 CRLF 转换），`flush` 后检查 `good()`、`close()` 后再检查 `fail()`，最后 Windows `MoveFileExW(tmp, target, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)` 原子替换；任一步失败删除临时文件并保留旧状态。`saveDndPref()` 改用该辅助函数，写入失败打印 `LowDisturb: dnd save failed`，成功才打印 `dnd saved`。`loadDndPref()` 只接受去掉行尾空白后的精确 `0` 或 `1`，忽略 `dnd=10` 等异常值并保持默认关闭。备份 `shell_ui.cpp.bak_v3660`（`E7813E408EAB9B97122BB5E4ABDEB494D2BB3B39269A17972C1585627F38A678`，`85,194 B`）；未改 `main.cpp`、`pet_care.h`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `4CC334EF...`，`4,028,566 B`）**：同一探针修复后 `large` 案例 `monitor_samples=131010`、`monitor_min_size=6`、`zero_samples=0`、`small_samples=128115`，最终 `dnd=1`（`final_size=6`），旧文件被一次性原子替换而不是先清空；`parse` 案例 `dnd=10` 不再输出 `restored=1`，保持默认关闭；`large_atomic_ok=True`、`parse_strict_ok=True`，`PASS=True`（`actions\fixed_dnd_atomic_v3660.summary.txt`）。回归：v3.5.134 Unicode 路径免打扰持久化 `reg_dnd_unicode_v3660` `PASS=True`（开→重启 `restored1`→关→重启 `restored0`）；v3.5.157 全屏/任务栏保持 `reg_fullscreen_tray_v3660` `PASS=True`；v3.5.156 托盘/输入避让 `reg_tray_typing_v3660` `PASS=True`；v3.5.92 托盘菜单免打扰文案与可见性 `reg_dnd_menu_v3660` `PASS=True`。
- **边界**：`large` 案例用 64 MB 旧文件放大截断窗口，正常约 6 字节的偏好文件仍走同一路径；未做真实断电/磁盘写满注入（写失败分支通过 `flush/close/MoveFileExW` 返回值与临时文件清理覆盖，未逐项故障注入）；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 损坏的照顾状态让等级/经验溢出，喂食写出负数等级（v3.5.159-qban）

`PetCare::load()` 原来把 `care_state.txt` 里的每个字段直接 `std::atof` 后 `static_cast<int>`：`level` 只做 `std::max(1, int(d))`，不检查数值是否有限或落在合理范围；`addExp()` 又用 `exp >= level * 50` 作为升级循环条件。只要状态文件被手工编辑、磁盘损坏或异常写入带来越界 `level`/`exp`，一次普通喂食就会触发有符号整数溢出，日志和写回状态出现负经验、负等级或超过上限的等级。

- **缺陷（实测，v3.5.158 壳 `CACA042D...`）**：新增 `_probe_corrupt_care_v3659.py`，构造两份 `care_state.txt`（`huge_level`：`level=50000000`、`exp=0`；`max_int`：`level=2147483647`、`exp=0`），真实启动后投递喂食（`ID_TRAY_CARE_FEED=1017`）。基线：`huge_level` 日志 `Care: feed ok: ... exp=-2115098856/-1794966996`，退出后写回 `level=50000006`、`exp=-2115098856`；`max_int` 日志 `exp=6/100`，写回 `level=-2147483646`；两例 `level_sane=False`，`PASS=False`（`actions\probe_corrupt_care_base_v3659.summary.txt`）。本次运行两例 `ui_not_hung=True`，但等级/经验已被污染并写回，属于真实状态损坏风险。
- **修复（只改 `hosts/win-shell/pet_care.h`）**：新增上限常量 `kMaxLevel=100000`、`kMaxCoins=1000000000`、`kMaxDayCount=10000000` 与 `loadInt(d, lo, hi, fallback)`（非有限数返回默认值、越界夹紧再转 `int`）；`load()` 对非有限 `hunger/clean/mood/energy/intimacy` 忽略、对 `level` 越界或非有限重置为 `1`、`exp` 夹到 `[0, kMaxLevel*50]`、`coins` 夹到 `[0, kMaxCoins]`、五个日计数夹到 `[0, kMaxDayCount]`、`personality` 先夹再取模、`lastPlay/lastWork/lastPat/savedAt` 仅接受有限值；解析后再保证 `exp < expNeed()`。`addExp()` 升级循环增加 `level < kMaxLevel` 守卫并在达到上限时把 `exp` 夹到 `expNeed()-1`，金币累加封顶 `kMaxCoins`。备份 `pet_care.h.bak_v3659`（`3AF40B2D436ECEB21097D0DEBFDE069A3DD2C20F59D5BE73ABD69742E79B5881`，`22,864 B`）；未改 `main.cpp`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `6F52E2FE...`，`4,026,518 B`）**：同一探针两例均 `feed_completed=True`、`ui_not_hung=True`、`level_sane=True`：`huge_level` 与 `max_int` 日志均为 `Care: feed ok: hunger=100 mood=72 energy=57 coins=24 exp=6/50 intimacy=22`，写回 `level=1`、`exp=6`，6 项检查全 True `PASS=True`（`actions\probe_corrupt_care_fixed_v3659.summary.txt`）。回归：`_test_care_behavior.py`、`_test_care_round2.py`、`_probe_care_full.py` 全退出 0 且状态/日记正常；v3.5.158 原子日记探针 `reg_atomic_diary_v3659` `PASS=True`（`monitor_min_size=121635960`、`small_samples=0`）；v3.5.154 跨天 `reg_diary_rollover_v3659`、排序/去重/30 天上限 `probe_diary_order_cap_v3654` `PASS=True`；v3.5.137 照顾状态保存 blocked/ok `PASS=True`；v3.5.132 中文/Unicode 照顾路径 explicit_unicode `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3659.txt`）。
- **边界**：本轮探针只覆盖 `huge_level` / `max_int` 两种越界等级案例，非有限字段与日计数夹紧逻辑通过同一 `loadInt`/`dOk` 路径但未逐项构造探针；正常状态文件行为不变（见 care 三项回归）；未做真实磁盘损坏注入；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 退出写日记时旧日记短暂变成空文件/半截文件（v3.5.158-qban）

`PetCare::writeDiary()` 与 `PetCare::save()` 原来直接对目标路径以 `std::ios::trunc` 打开再逐行写：打开瞬间旧文件就被清空，写完前其他程序读到空文件或半截文件；如果写到一半崩溃、断电或磁盘写满，旧日记/旧照顾状态会直接丢失。日记是用户跨天留下的记录，这种原地截断写不属于可接受的数据风险。

- **缺陷（实测，v3.5.157 壳 `5FAEB9E4...`）**：新增 `_probe_atomic_diary_v3658.py`，把既有日记放大为 30 行 × 4 MB（约 125.8 MB）以拉宽可采样窗口，正常启动后用 `WM_CLOSE` 触发退出写日记，同时由紧循环线程持续 `stat` 日记大小。基线：`initial_size=125830090`、`final_size=121635960`、`monitor_samples=79853`、`monitor_min_size=0`、`monitor_small_samples=10482`、`monitor_zero_samples=4`，`no_transient_partial=False`，`PASS=False`（`actions\probe_atomic_diary_base_v3658.summary.txt`）；最终内容虽正确（30 行、今天行替换、昨天行保留），但写入过程中旧日记确实被清零并逐步回填。
- **修复（只改 `hosts/win-shell/pet_care.h`）**：新增 `petCareWriteAtomic(target, payload)`：在目标同目录写 `<target>.tmp.<pid>`（进程独占后缀避免多实例互踩），`flush` + `close` 并检查失败，随后 Windows 用 `MoveFileExW(tmp, target, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)` 一次替换，POSIX 走 `std::filesystem::rename`；任何一步失败都删除临时文件并返回 `false`，旧目标保持不动。`writeDiary()` 先拼完整 `ostringstream` 再原子替换；`save()` 同样先拼完整内容再原子替换。备份 `pet_care.h.bak_v3658`（`936ECF8F691B2F3A01DF2D99457BC0D452624EBC56B1C78467402D2A04BFFA87`，`20,592 B`）；未改 `main.cpp`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `CACA042D...`，`4,024,982 B`）**：同一探针 `probe_atomic_diary_fixed_v3658`：`initial_size=125830090`、`final_size=121635960`、`monitor_samples=98256`、`monitor_min_size=121635960`、`monitor_small_samples=0`、`monitor_zero_samples=0`，6 项断言全 True `PASS=True`（`actions\probe_atomic_diary_fixed_v3658.summary.txt`）；采样到的体积只出现过旧完整值与新完整值，没有空/半截中间态。回归：v3.5.154 日记跨天 `reg_diary_rollover_v3658`、v3.5.154 排序/去重/30 天上限 `probe_diary_order_cap_v3654`、v3.5.155 日记路径失败退避恢复（4 秒仅 1 条 FAIL、约 60 秒后自动补写）`reg_diary_fail_flood_v3658`、v3.5.137 照顾状态保存 blocked/ok 两种模式、v3.5.132 中文/Unicode 照顾路径（explicit_unicode、appdata_unicode）、v3.5.157 全屏/托盘保持、v3.5.156 托盘输入避让全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3658.txt`）；失败/成功路径均未残留 `.tmp.` 临时文件。
- **边界**：本轮探针用 30×4 MB 大日记放大写入窗口来稳定采样“截断中间态”，真实日记通常只有几 KB，窗口极小但原实现的风险相同；原子替换只保证单文件完整性，不提供多文件事务（日记与照顾状态分别替换）；`WHALE3D_DND_FILE` 等偏好文件未纳入本次改动；未测试磁盘写满/断电瞬间的真实故障注入（通过 blocked 目录路径验证写失败时旧文件与日志行为）；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 全屏应用前台时点任务栏/托盘，桌宠被弹出压在全屏应用上（v3.5.157-qban）

v3.5.58 让本进程窗口短暂成为前台时保留全屏自动隐藏（检查之前记录的全屏窗口仍存活、可见、未最小化），但低打扰轮询里的「外部 shell 窗口」分支没有同样保护：全屏应用在前台、桌宠已自动隐藏时，只要用户点一下任务栏/托盘区域，Explorer 的 `Shell_TrayWnd` 会短暂成为前台，轮询把它当普通非全屏窗口，立刻记 `LowDisturb: fullscreen=0 class=Shell_TrayWnd` 并调用 `setAutoHidden(false)`，桌宠就被显示到仍在前台的全屏应用上方。

- **缺陷（实测，v3.5.156 壳 `A8A02428...`）**：新增 `_probe_fullscreen_tray_keep_v3657.py`，用真实顶层全屏 Tk backdrop 点击成为前台，等桌宠 `LowDisturb: fullscreen=1` 且主窗隐藏后，把 `Shell_TrayWnd` 设为前台跨过一次 0.35 秒轮询，再切到普通窗口验证恢复。基线：`fs_on=True`、`hidden_before=True`、`tray_fg=True` 但 `LowDisturb: fullscreen=0 class=Shell_TrayWnd`、`fs0_from_tray=True`、`visible_with_tray=True`、`backdrop_alive=True`，`PASS=False`（`actions\probe_fullscreen_tray_base_v3657.summary.txt`）。
- **修复**：只改 `hosts/win-shell/main.cpp` 低打扰轮询的 `trayClass` 分支。任务栏/托盘为前台时，除沿用 v3.5.156 的 `typing = lowDisturbTyping` 外，若此前已处于全屏自动隐藏且 `lowDisturbFullscreenHwnd` 仍 `IsWindow`、`IsWindowVisible` 且非 `IsIconic`，保持 `fs = true`（不改 `lowDisturbFullscreenHwnd`、不重复触发日志）；原全屏窗口已关闭或最小化时仍按正常退出处理并恢复显示；`Progman/WorkerW` 桌面分支不变。备份 `main.cpp.bak_v3657`（`CB1DD4E059AD3062223BF0190E08D48A5846350FE537D0CBA668C9A6FF2E1382`，`240,845 B`）；未改 `pet_care.h`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `5FAEB9E4...`，`3,862,101 B`）**：同一探针 `fs_on=True`、`hidden_before=True`、`tray_fg=True`、`fs0_from_tray=False`、`tray_log=[]`、`visible_with_tray=False`、`backdrop_alive=True`、`fs0_on_leave=True`、`visible_after_leave=True`，10 项断言全 True `PASS=True`（`actions\probe_fullscreen_tray_fixed_v3657.summary.txt`）。回归：v3.5.156 任务栏/托盘保留输入避让、v3.5.145 设置窗环境暂停/关闭恢复、v3.5.149 设置窗保留输入、v3.5.151 隐藏安静、v3.5.152 隐藏渲染跳过、v3.5.154 跨天日记保留与排序/去重/30 天上限全 `PASS=True`；v3.5.153 最小化恢复首跑 `visible_fps_normal=False`（`fps_last=19.8` 边缘）复跑全项 True；`action_e2e.py` 退出 0（`actions\action_e2e_v3657.txt`）。
- **边界**：用 `SetForegroundWindow(Shell_TrayWnd)` 模拟点任务栏/托盘接管前台，未做真实物理鼠标点击任务栏；只保护任务栏/托盘两类 shell 窗口，桌面 `Progman/WorkerW` 仍按原规则退出全屏隐藏；旧 v3.5.114 聚焦恢复探针本轮点击落在全屏 backdrop 上导致 `fg_target_before=False`、无法作为判据，离开全屏恢复改由本轮探针的 `fs0_on_leave=True` / `visible_after_leave=True` 覆盖；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 点任务栏/托盘后再关设置窗回到输入区，0.35 秒内仍漏出环境微动作（v3.5.156-qban）

v3.5.149 在低打扰轮询里让「本进程设置窗为前台」沿用已检测到的 `typing` 状态，避免关闭设置窗回到文本编辑器时被清掉输入避让。但实际从任务栏/托盘打开设置窗时，Explorer 的 `Shell_TrayWnd` 会短暂成为前台，轮询会走「外部 shell 窗口」分支把 `typing` 清成 0 并只把 `ambientNextAt` 顺延 6 秒；设置窗保持打开超过 6 秒后环境动作已到期，关窗回到编辑器时又要等下一次 0.35 秒轮询才重新识别到输入光标，这段空窗里 `Ambient:` 会连续触发。

- **缺陷（实测，v3.5.155 壳 `7456F22F...`）**：新增 `_probe_tray_typing_settings_v3656.py`，在文本输入目标已处于前台（`LowDisturb: typing=1`、环境动作安静）后，把系统任务栏 `Shell_TrayWnd` 短暂切为前台跨过一次 0.35 秒轮询，再打开设置窗保持 7 秒并关闭、立即把焦点还给编辑器。基线：日志出现 `LowDisturb: typing=0 class=Shell_TrayWnd pid=30812`，关窗后约 0.9 秒内漏出 4 条 `Ambient:`（glance/sway/glance/perk），`typing_cleared_by_tray=True`、`ambient_after_close=4`、`PASS=False`（`actions\probe_tray_typing_settings_base_v3656.summary.txt`）。
- **修复**：只改 `hosts/win-shell/main.cpp` 的低打扰前台轮询。把任务栏类前台拆成 `trayClass`（`Shell_TrayWnd` / `Shell_SecondaryTrayWnd`），仍保留原有 `shellClass` 对全屏和输入检测的排除规则；当 `trayClass` 为前台且未进入全屏时，沿用 `typing = lowDisturbTyping`（与 v3.5.149 本进程设置窗分支同规则），不再把输入避让清成 0，也不改动 `ambientNextAt` 的 6 秒顺延、全屏隐藏、桌面 `Progman/WorkerW` 判定或其他低打扰逻辑。备份 `main.cpp.bak_v3656`（`999C7062E3C2F5AD22E3070D3DC6EE9F6E85333D36429FBECABA3322ABAB2B36`，`240,391 B`）；未改 `pet_care.h`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `A8A02428...`，`3,861,077 B`）**：同一探针 `typing_seen=True`、`ambient_while_typing=0`、`tray_fg=True`、`typing_cleared_by_tray=False`（无 `typing=0` 日志）、`ambient_during_settings=0`、`settings_closed=True`、`typing_focus_after_close=True`、`typing_state_after_close=1`、`ambient_after_close=0`，9 项断言全 True `PASS=True`（`actions\probe_tray_typing_settings_fixed_v3656.summary.txt`）。回归：v3.5.149 设置窗保留输入避让 `PASS=True`；v3.5.145 设置窗期间环境暂停、关闭后约 2 秒内正常恢复 `PASS=True`；v3.5.151 隐藏安静、v3.5.152 隐藏渲染跳过、v3.5.154 跨天日记保留与排序/去重/30 天上限、v3.5.153 最小化恢复（首跑 `fps=18.4` 低于阈值边缘，复跑全项 True）`PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3656.txt`）。
- **边界**：只覆盖任务栏/托盘 `Shell_TrayWnd`、`Shell_SecondaryTrayWnd` 短暂前台；桌面 `Progman/WorkerW` 前台仍按原规则清输入避让；探针用 `SetForegroundWindow(Shell_TrayWnd)` 模拟任务栏/托盘接管前台，未做真实物理鼠标点击托盘图标；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 跨天日记写入失败时逐帧重试并刷日志（v3.5.155-qban）

v3.5.154 让 `writeDiary()` 在写失败时保留 `finishedDiaryLines_` 以便重试，同时 `main.cpp` 每帧检查 `hasPendingFinishedDays()` 并立即调用 `writeDiary()`。如果日记路径持续不可写（例如被目录占用或权限/磁盘异常），待写队列永远不会清空，主循环就以约 30 次/秒反复尝试写文件并输出 `Care: diary day rollover FAIL -> ...`，日志被刷屏并持续产生无效 I/O。

- **缺陷（实测，v3.5.154 壳 `2B037FA7...`）**：新增 `_probe_diary_fail_flood_v3655.py`，预写 `day=前一天` 且计数为 `喂食3次、洗澡2次、玩球1次、打工1次、摸头4次` 的 care 存档，把 `WHALE3D_DIARY_FILE` 指向一个已存在目录使 `writeDiary()` 失败，正常启动后观察 4 秒。基线结果：4 秒内 `Care: diary day rollover FAIL` **116 条**、`fails_total=116`，仅 1 条 `ok`（把目录换成普通文件后立刻写入）；`rollover_fail_not_flooded=False`、`exactly_one_fail_before_path_repair=False`、`PASS=False`（`actions\probe_diary_fail_flood_base_v3655.summary.txt`）。
- **修复**：只改 `hosts/win-shell/main.cpp`。新增 `float diaryRetryTimer = 0.0f;`；主循环 `care.tick(dt)` 后仅当 `hasPendingFinishedDays()` 为真时：若 `diaryRetryTimer > 0` 先按 `dt` 递减，只有归零才调用 `writeDiary()`；写入失败把 `diaryRetryTimer` 置为 `60.0f` 秒，成功时队列由 `writeDiary()` 清空、计时器保持 0，因此正常跨天路径仍是当帧立即写入。退出路径仍无条件尝试写一次当天/待写日记并保留 `Care: diary FAIL` 明确失败日志。备份 `main.cpp.bak_v3655`（`51D88BC89240DC8D97CE26F0CF8C0E11BB585AE57097EFEE787989C7D771B909`，`239,857 B`）；未改 `pet_care.h`、`shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `7456F22F...`，`3,861,589 B`）**：同一探针 4 秒窗口内 `fails_in_4s_window=1`、`fails_total=1`；随后把目录换成普通文件，待写队列在 60 秒退避到期后（`recover_elapsed_s=57.1`，加启动前约 3 秒即满 60 秒）写出 `Care: diary day rollover ok`，日记含完整昨天行与今天行；5 项断言 `rollover_fail_not_flooded=True`、`exactly_one_fail_before_path_repair=True`、`recovered_after_path_repair=True`、`yesterday_line_written_after_recovery=True`、`today_line_present_after_exit=True`，`PASS=True`（`actions\probe_diary_fail_flood_fixed_v3655.summary.txt`）。回归：v3.5.154 跨天日记保留与排序/去重/30 天上限探针 `PASS=True`；v3.5.132 Unicode care、v3.5.137 care/日记失败上报 blocked+ok、v3.5.153 最小化恢复、v3.5.152 隐藏渲染跳过/卡面 overlay、v3.5.151 隐藏安静全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3655.txt`）。
- **边界**：失败场景通过把 `WHALE3D_DIARY_FILE` 指向目录再替换为普通文件模拟；未覆盖真实磁盘满/权限拒绝；若进程在路径持续不可写时退出，未写出的前一天行仍会丢失（退出日志明确 `Care: diary FAIL`，不谎报成功）；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 跨天运行时前一天宠物日记丢失，且旧日记未按日期排序/去重（v3.5.154-qban）

`pet_care.h` 的 `ensureDay()` 在本地日期变化时直接把 `day` 改成今天并把 `dayFeed/dayClean/dayPlay/dayWork/dayPat` 清零，没有先保存前一天的小结；`writeDiary()` 又只在主循环退出时调用，并且只写当天一行。结果桌宠跨午夜继续运行（或带着昨天的存档在今天启动）时，前一天已完成的互动计数和日记整段消失，当天日记还会把昨天的喂食/洗澡/摸头记成「安静地陪着主人，没有打扰」。

- **缺陷（实测，v3.5.153 壳 `CB291CB9...`）**：新增 `_probe_diary_rollover_v3654.py`，预写 `care` 存档 `day=当天-1` 且 `dayFeed=3/dayClean=2/dayPlay=1/dayWork=1/dayPat=4`、`personality=1`（黏人精）、`level=2`，以 `MULTI_INSTANCE=0` 正常加载并退出。基线结果：运行中日记文件为空；退出后只有 `2026-12-24 Q版陪伴小结：今天安静地陪着主人，没有打扰...`，昨天的 `2026-12-23` 行完全缺失，`yesterday_diary_preserved=False`、`PASS=False`（`actions\probe_diary_rollover_base_v3654.summary.txt`）。
- **修复**：只改 `hosts/win-shell/pet_care.h` 与 `main.cpp`。`ensureDay()` 在 `day` 非空且日期变化时先 `finishedDiaryLines_.push_back(diaryLine())` 快照前一天（含计数、性格、等级与当时四项数值），再重置日期和计数；新增 `hasPendingFinishedDays()`。`writeDiary()` 把已完成日与当天一起合并写入：同日期行原位替换、重复日期折叠为一行、按 `YYYY-MM-DD` 前缀 `stable_sort` 保持时间顺序、仍只保留最新 30 行，写成功后才清空待写队列（失败保留以便重试）。`main.cpp` 在 `care.tick(dt)` 后若 `hasPendingFinishedDays()` 立即 `writeDiary()` 并记 `Care: diary day rollover ok/FAIL -> ...`，不再等到干净退出才写；退出路径仍保留 `Care: diary -> ...` 覆盖当天最终状态。备份 `pet_care.h.bak_v3654`（`76786806BBC4AE931F9085E89DA3CB852162D5E24FD96FC936BCA26FE6592936`，`19,105 B`）与 `main.cpp.bak_v3654`（`315D7C832F554B98F69E90DC3BE3CB0850933D50EB4021D1E13943A3498E8721`，`239,453 B`）；未改 `shell_ui.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `2B037FA7...`，`3,862,101 B`）**：同一探针运行中即写出两行，退出后 `2026-12-23` 行保留完整 `喂食3次、洗澡2次、玩球1次、打工1次、摸头4次。性格：黏人精；结束时 Lv.2，饱食90 清洁80 心情70 精力60，亲密度20`，`2026-12-24` 行同时存在且 `Care: diary day rollover ok -> ...`、`Care: diary -> ...` 均记录；`yesterday_diary_preserved=True`、`today_diary_present=True`、`rollover_flushed_while_running=True`、`PASS=True`（`actions\probe_diary_rollover_fixed_v3654.summary.txt`）。另新增 `_probe_diary_order_cap_v3654.py`：预置 31 条旧日记（含过期今天行）再加载昨天存档，修复后恰为 30 行、日期严格递增为最近 30 天、昨天行带计数、今天旧行被替换无重复、最旧两条被裁掉，5 项断言全 True `PASS=True`（`actions\probe_diary_order_cap_v3654.summary.txt`）。回归：v3.5.132 Unicode 路径 care 探针 `PASS=True`、v3.5.137 care 保存/日记失败上报 blocked 与 ok 双模 `PASS=True`、v3.5.153 最小化恢复、v3.5.152 隐藏渲染跳过/卡面 overlay、v3.5.151 隐藏安静全 `PASS=True`，`action_e2e.py` 退出 0（`actions\action_e2e_v3654.txt`）。
- **边界**：跨天由预置昨天日期存档触发（走同一条 `ensureDay()` 路径），未改系统时钟实测真实跨午夜；未覆盖运行中连续跨多天；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 窗口被最小化后仍以 30 fps 渲染、继续漫步/环境/问好，且托盘无法恢复（v3.5.153-qban）

v3.5.152 只把托盘隐藏（`!ui.petShown()` 或 `SDL_WINDOW_HIDDEN`）纳入 `stageHidden`。当桌宠窗口被最小化（Win+D / Win+M / 显示桌面或外部 `SC_MINIMIZE`）时，窗口仍处于 `IsIconic=True`、`IsWindowVisible=1`，SDL 标记为 `SDL_WINDOW_MINIMIZED` 而不是 `HIDDEN`：渲染循环照常 30 fps、漫步/环境动作/问好照常触发；更严重的是托盘「隐藏/显示」只翻 `visible_`，`SDL_ShowWindow` 不会取消最小化，用户点一次反而进入隐藏、点两次仍处于 `IsIconic=True`，桌宠彻底无法从托盘恢复。

- **缺陷（实测，v3.5.152 壳 `01016E25...`）**：新增 `_probe_minimized_restore_v3653.py`，发布包副本 450x660，`WANDER=1 + TRACE`、`AMBIENT=1 FIRST=0.2 GAP=0.5`、`GREET=1`、`MULTI_INSTANCE=0`、`LOWDISTURB=0`；确认可见时行走正常后发 `WM_SYSCOMMAND SC_MINIMIZE`（`0xF020`），保持 4.8 s 跨过 4 s 问好与 4.5 s 环境门禁，再发一次托盘 `ID_TRAY_SHOW`（`WM_COMMAND 1001`）。基线：可见 `dx_norm=45`、`fps_last=23.9`；最小化后 `IsIconic=True`，4.8 s 内 CPU `0.500 s / 10.4%`、`fps=[30.0,30.2,29.8,30.1]`、`wander_logs=144`、`ambient=2`、`greet_triggered=True`、`greet_skip=False`；一次托盘点击后 `restored=False`、`tray_log=False`、`fps=[0.0,0.0]`；8 项行为断言 `False`、`PASS=False`（`actions\probe_minimized_restore_base_v3653.summary.txt`）。
- **修复**：只改 `hosts/win-shell/main.cpp` 与 `shell_ui.cpp`。`main.cpp` 在主循环计算 `minimizedNow = (SDL_GetWindowFlags(win) & SDL_WINDOW_MINIMIZED) != 0`，令 `hiddenNow = !ui.petShown() || minimizedNow` 并入 `quietNow`（复用既有漫步暂停、注视/环境侧看屏蔽、环境动作 busy 门禁与环境临时脸取消），启动问好在最小化时记 `Wave: greeting skipped (minimized)` 并消费、不补发；`stageHidden` 同时检查 `SDL_WINDOW_HIDDEN | SDL_WINDOW_MINIMIZED`，最小化期间跳过 GL 渲染/回读/交换并节流到约 10 Hz。`shell_ui.cpp` 在 `applyVisibility()` 显示路径中若 `IsIconic(hwnd_)` 则 `ShowWindow(hwnd_, SW_SHOWNOACTIVATE)` 并记 `Tray visibility: restored from minimized iconic=%d visible=%d`；托盘菜单在最小化时显示「显示窗口」；`ID_TRAY_SHOW` 与托盘单击定时器在最小化时请求 `visible=true` 而不是翻转隐藏。备份 `main.cpp.bak_v3653`（`B5026233B19362C17CBF3F9AAF1E2FA1E774498B89DEA7DF9665C848579BDF99`，`238,772 B`）与 `shell_ui.cpp.bak_v3653`（`E143DEB10EB7C9DBBECD49B7DC92472F216073087E03B84A7710412151D68CC4`，`83,952 B`）；未改 `wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `CB291CB9...`，`3,843,594 B`）**：同一探针最小化后 `IsIconic=True`、CPU `0.031 s / 0.6%`、`fps=[5.8,0.0,0.0,0.0,0.0]`、`wander_logs=0`、`ambient=0`、`greet_triggered=False`、`Wave: greeting skipped (minimized)`；一次托盘 `WM_COMMAND 1001` 后 `restored=True`、`tray_log=True`、`IsIconic=False`、`fg_before=fg_after=74908978`（未抢焦点，`restore_does_not_steal_focus=True`）、`dx=-67`、`wander_after=39`、`ambient_after=2`、CPU `1.484 s / 92.0%`、`fps=[21.0,24.5]`；13 项断言全 `True`、`PASS=True`（`actions\probe_minimized_restore_fixed_v3653.summary.txt`）。回归：v3.5.152 隐藏渲染跳过/卡面 overlay、v3.5.151 隐藏安静、v3.5.149 设置窗输入避让、v3.5.148 注视暂停、v3.5.147 打盹计时、v3.5.146 问好跳过、v3.5.145 环境暂停、v3.5.144 漫步暂停、v3.5.140 设置窗托盘退出全 `PASS=True`；v3.5.113 DND 取消自动问好日志仍为 `Wave: cancelled (low-disturb dnd=1 typing=0 fullscreen=0)`、`action_e2e.py` 退出 0（`actions\action_e2e_v3653.txt`）。
- **边界**：最小化路径由 `WM_SYSCOMMAND SC_MINIMIZE` 直接验证，未用 Win+D 系统快捷键自动触发；托盘单击定时器路径与 `WM_COMMAND 1001` 共用同一条恢复规则但未单独注入鼠标消息；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 托盘隐藏后仍以 30 fps 渲染不可见帧，隐藏期间持续消耗 CPU（v3.5.152-qban）

v3.5.151 已让隐藏期间的主动行为安静下来，但主循环仍每帧执行 GL 清屏、模型绘制、透明命中掩码回读、窗口区域重建与 `SDL_GL_SwapWindow`，只是目标窗口不可见。实测隐藏时仍写 `fps=30.0`，3 秒内消耗约 0.33 s CPU（单核约 10.9%，探索性测量约 7.3%），对日常挂着但长期隐藏的桌宠是不必要的常驻开销。

- **缺陷（实测，v3.5.151 壳 `31EF8E30...`）**：新增 `_probe_hidden_render_skip_v3652.py`，在发布包临时副本上以 `MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WANDER=0`、450x660 启动，先用 `psutil` 测可见 3 秒的 CPU 与 `fps=` 日志，再发托盘 `ID_TRAY_SHOW`（`WM_COMMAND 1001`）隐藏并测 3 秒，最后显示并测 2 秒。基线：可见 CPU `2.078 s / 69.2%`、`fps=[30.0,30.2,29.9]`；隐藏 CPU `0.328 s / 10.9%`、`fps=[30.0,30.0,30.0]`，隐藏日志仍是 `fps=30.0 ...`；显示后 CPU `2.203 s / 110.1%`、`fps=[25.4,24.3]`；`hidden_cpu_below_2_5pct=False`、`hidden_fps_zero=False`、`PASS=False`（`actions\probe_hidden_render_skip_base_v3652.summary.txt`；探索性测量 `actions\measure_hidden_cpu_base.summary.txt` 为隐藏 `7.3%`、`fps=29.9`）。
- **修复**：只改 `hosts/win-shell/main.cpp`。在模型更新/粒子更新之后、构造渲染 `viewProj` 之前计算 `stageHidden = !ui.petShown() || (SDL_GetWindowFlags(win) & SDL_WINDOW_HIDDEN) != 0`，把 GL viewport/clear、模型绘制、命中掩码回读、区域重建、主窗交换与 overlay 绘制整段包进 `if (!stageHidden)`；隐藏时若 `spriteOverlay && overlayShown` 则 `SDL_HideWindow(overlayWin)` 并清 `overlayShown`；隐藏帧不再 `++frames`，所以 `fps=` 日志自然为 `0.0`；帧尾节流由固定 33 ms 改为 `stageHidden ? 100 : 33`（约 10 Hz）。逻辑更新、隐藏安静规则、启动问好消费、打盹计时与 SDL/托盘事件轮询仍照常运行，只是频率约为 10 Hz。备份 `main.cpp.bak_v3652`（`EE24E829B1E70809ED7188C6AF53A09CBE3E742668BD5F1D28E82ADAD20DA97B`，`237,755 B`）；未改 `shell_ui.h/.cpp`、`wg3d.dll`、模型、贴图或清单。
- **正反实测（新壳 `01016E25...`，`3,843,082 B`）**：同一探针可见 CPU `1.969 s / 65.6%`、`fps=[29.9,29.9,30.1]`；隐藏 CPU `0.000 s / 0.0%`、`fps=[0.0,0.0,0.0]`，隐藏日志 `fps=0.0 ... update_us=234.91 ... frame_last=0.22ms`；显示后 CPU `2.172 s / 108.6%`、`fps=[11.5,23.8]`（首个 1 秒窗口含 10 Hz 节流尾巴，随后恢复 23.8），六项断言全 `True`、`PASS=True`（`actions\probe_hidden_render_skip_fixed_v3652.summary.txt`）。新增 `_probe_hidden_overlay_v3652.py` 用 `WHALE3D_CARD=expression/happy`（TTL 12 s）验证 2D 卡面 overlay：`overlay_visible_before=True`、隐藏后 `overlay_hides_with_stage=True`、显示后 `overlay_restored_after_show=True`、`PASS=True`（`actions\probe_hidden_overlay_fixed_v3652.summary.txt`）。回归：v3.5.151 隐藏安静探针（隐藏漫步/环境动作/问好抑制与显示恢复）`PASS=True`、v3.5.149 设置窗打开保留输入避让、v3.5.148 注视暂停、v3.5.147 打盹计时、v3.5.146 问好跳过、v3.5.145 环境暂停、v3.5.144 漫步暂停、v3.5.140 设置窗托盘退出、v3.5.113 DND 取消自动问好、v3.5.150 `surprised` 绷直姿态全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3652.txt`）。
- **边界**：隐藏时不是完全休眠，逻辑仍以约 10 Hz 运行（保留打盹计时、托盘/SDL 事件与隐藏问好消费响应）；本次只验证隐藏手动路径与卡面 overlay 显隐，未单独复测全屏自动隐藏下卡面全屏探针；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 成人线仅归档。

## 托盘隐藏桌宠后仍在后台自动漫步、触发环境动作与启动问好（v3.5.151-qban）

通过托盘「隐藏窗口」把桌宠隐藏后，主窗 `IsWindowVisible=0`，但壳的主循环没有把「用户手动隐藏」并入低打扰/安静条件：隐藏期间漫步状态机继续按 88 px/s 改窗口 X 坐标，环境微动作状态机继续触发并写日志，启动 4 秒问好也在不可见窗口上播完 1.8 秒挥手与爱心。结果是隐藏几分钟后再显示，桌宠可能已经「瞬移」到屏幕另一处，隐藏期间的环境/问好也都被静默消费掉。

- **缺陷（实测，v3.5.150 壳 `88518801...`）**：新增 `_probe_hidden_quiet_v3651.py`，在发布包临时副本上以 `WHALE3D_WANDER=1`、`WHALE3D_WANDER_TRACE=1`、`WHALE3D_AMBIENT=1`（FIRST=0.2/GAP=0.5）、`WHALE3D_GREET=1`、`WHALE3D_LOWDISTURB=0`、`WHALE3D_MULTI_INSTANCE=0`、450x660 启动；先确认可见时正常行走，再发托盘 `ID_TRAY_SHOW`（`WM_COMMAND 1001`）隐藏并保持 5.5 秒（跨过 4 秒问好与 4.5 秒环境门禁），最后再次 `WM_COMMAND 1001` 显示。基线：`dx_norm=54`、`hidden=True`、`Tray visibility: visible=0`、隐藏期间 `dx_hidden=464`、`wander_logs_hidden=156`、`ambient_hidden=2`、`greet_hidden=True`、`greet_skipped_hidden=False`；重新显示后 `dx_resume=66`、`ambient_after=2`，`walking_before_hide=True` 但隐藏三项断言全 `False`、`PASS=False`（`actions\probe_hidden_quiet_base_v3651.summary.txt`）。
- **修复**：只改 `hosts/win-shell/shell_ui.h` 与 `hosts/win-shell/main.cpp`。`ShellUi` 新增 `bool petShown() const { return visible_; }`（只读托盘手动可见性，不包含全屏自动隐藏 `autoHidden_`，后者仍由 `lowDisturbFullscreen` 负责）；`main.cpp` 在 `quietNow` 前加 `const bool hiddenNow = !ui.petShown();` 并把 `hiddenNow` 并入 `quietNow`，从而复用既有的漫步暂停、注视/环境侧看屏蔽、环境动作 busy 门禁与环境临时表情取消逻辑；`waveAutoGreeting` 取消分支新增 `Wave: cancelled (hidden)`；环境临时表情取消日志标签在隐藏时为 `hidden`；启动问好分支在隐藏时写 `Wave: greeting skipped (hidden)` 并照常消费 `greetPending`，重新显示后不补发。用户主动点击、托盘显式动作（转圈/跳跃/问候/喂食等）与 UDP 情绪指令不受影响。备份 `main.cpp.bak_v3651`（`DCEAD404D0D32BB0B66A8AC47C544BE3FF78FBEE2D3A4FDB95F79BE1E9582A5C`，`237,010 B`）与 `shell_ui.h.bak_v3651`（`2CF8A67CE5BCDCEA7D45B05BBFF36E8AF1F5F261423671A2CCD2ED3C1DD91CC5`，`9,880 B`）；未改 `shell_ui.cpp`、`wg3d.dll`、模型、贴图或哈希清单。
- **正反实测（新壳 `31EF8E30...`，`3,844,386 B`）**：同一探针 `dx_norm=51`、`hidden=True`、`Tray visibility: visible=0`、`dx_hidden=0`、`wander_logs_hidden=0`、`ambient_hidden=0`、`greet_hidden=False`、`greet_skipped_hidden=True`（日志 `Wave: greeting skipped (hidden)`）；重新显示后 `shown=True`、`Tray visibility: visible=1`、`dx_resume=68`、`wander_logs_after=55`、`ambient_after=2`、`greet_after=False`，十一项断言全 `True`、`PASS=True`（`actions\probe_hidden_quiet_fixed_v3651.summary.txt`）。回归：v3.5.149 设置窗打开保留输入避让（`typing_state_after_close=1`）、v3.5.148 设置窗注视暂停、v3.5.147 打盹计时暂停（关闭后到点）、v3.5.146 设置窗跳过启动问好且不补发、v3.5.145 环境动作暂停、v3.5.144 自动漫步暂停、v3.5.140 设置窗托盘退出、v3.5.113 DND 取消自动问好、v3.5.150 `surprised` 绷直姿态全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3651.txt`）。
- **边界**：只处理托盘手动隐藏（`visible_=false`），因此隐藏期间主循环仍跑渲染帧（本次未做隐藏降帧/省电）；全屏自动隐藏仍走原有 `lowDisturbFullscreen` 路径；隐藏不暂停打盹计时、用户主动托盘动作或显式对话；隐藏瞬间正在播放的自动问好会以 `Wave: cancelled (hidden)` 收尾，显式托盘问候保留；只验证 450x660 单显示器，未测多显示器/混合 DPI 与代码签名；旧 v66/0.97 成人线仅归档。

## Q版 `surprised` 持续表情观感偏弱，一次性 startle 衰减后辨识度回落到接近 neutral（v3.5.150-qban）

`surprised` 白名单与表情链路已在前轮实证关闭，但 Q版在 `WHALE3D_DYNAMICS=0`（排除一次性 `Emotion startle` 冲量）下进入稳态后，只有睁眼/张嘴/抬眉的局部面部变化；相对 `WHALE3D_FACE=open` 基线的全窗口平均像素差低于 happy/sad，且整只宠物的轮廓高度几乎没有变化。为不改 `wg3d.dll`/模型权重，本版在壳层给持续惊讶加一个轻量 Q版“绷直”姿态：惊讶表情持有期间把鲸鱼节点在基础缩放上竖拉 5.0%、横向收窄 2.4%，用 10/s 进入、7/s 释放的平滑包络，`neutral@0` 释放后回到基础变换。

- **缺陷（实测，v3.5.149 壳 `ACDE9C85...`）**：新增 `_probe_surprised_strength_v3650.py`，`WHALE3D_DYNAMICS=0`、`WHALE3D_FACE=open`、450x660，先截 neutral，再发 `surprised@0.90` 等待 2.6 s 截稳态，随后 happy/sad 对照，最后 `neutral@0` 等待 2.6 s 截 released。基线：`surprised_vs_neutral_mean=2.753`、`surprised_vs_neutral_pixels=8928`、轮廓高度 `neutral=397 px` / `surprised=398 px`（`surprised_height_gain=1`），低于阈值（mean>=3.5、pixels>=14000、身高增量>=10 px）；happy `3.965`、sad `5.554`；无 `Surprise posture:` 日志，`PASS=False`。基线摘要 `actions\probe_surprised_strength_base_v3650.summary.txt`。
- **修复**：`main.cpp` 新增 `surprisePose` 包络与 `Surprise posture: on/off` 日志：当 `emotionFaceActive()` 为真、`lastEmotionCommandIntensity > 0.001` 且 `model.emotionName()` 为 surprised/surprise/shock/shocked（大小写不敏感）时目标为 1，否则为 0；在 `whaleNode` 渲染变换上乘 `scaleY = 1 + 0.050*pose`、`scaleX/Z = 1 - 0.024*pose`；`dynamicsOn=0` 时也先复位到 `whaleBasePosition/whaleBaseScale` 再叠加姿态，保证两种动力学模式一致。备份 `main.cpp.bak_v3650`（`58A182B4...`）；本版只改 `main.cpp`，未改引擎/模型/贴图/哈希清单。
- **正反实测（新壳 `88518801...`，`3,844,386 B`）**：同一探针 `surprised_vs_neutral_mean=12.533`、`surprised_vs_neutral_pixels=34298`；轮廓 `neutral=397 px`、`surprised=418 px`（`surprised_height_gain=21`）、`released=399 px`（`released_height_delta=2`）；日志出现 `Emotion: surprised` → `Surprise posture: on pose=0.000`，切 happy 时 `Surprise posture: off pose=1.000`，`neutral@0` 后回到基础高度；happy `3.856`、sad `5.560` 未变，`PASS=True`（`actions\probe_surprised_strength_fixed_v3650.summary.txt`）。抓帧 `probe_surprised_strength_base_v3650_surprised.png` / `probe_surprised_strength_fixed_v3650_surprised.png` 可见惊讶时整只 Q版更“绷直”。回归：`_probe_surprised_startle_alias.py`（`shock` 别名仍 `Emotion startle`）、v3.5.113 设置窗惊讶表情/关怀窗口、v3.5.149 设置窗关闭后输入避让、v3.5.148 设置窗注视暂停、v3.5.147 打盹计时暂停（关闭后 `elapsed=7.2s`）、v3.5.146 跳过启动问好、v3.5.145 设置窗环境动作暂停、v3.5.144 设置窗自动漫步暂停（`dx_settings=0`）、v3.5.143 同名外部模型、v3.5.140 设置窗托盘退出全 `PASS=True`；7.5 s 版 typing 探针 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3650.txt`）。
- **边界**：姿态只在壳层缩放映像，不改骨骼、碰撞、命中掩码（命中掩码由每帧渲染同步）、模型权重、表情混合或引擎；只覆盖 `surprised/surprise/shock/shocked`，其他情绪不受影响；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间误清输入避让，关闭回到输入窗口后漏出环境微动作（v3.5.149-qban）

低打扰的 `typing` 状态来自每 0.35 秒一次的前台窗口轮询：检测到前台线程有文本 caret 时记 `LowDisturb: typing=1`，暂停环境微动作/漫步/注视。但设置窗是本进程窗口，轮询进入 `fgPid == GetCurrentProcessId()` 分支时只保留全屏状态，`typing` 却保持局部默认值 false；于是用户从文本编辑器打开设置窗后，最多 0.35 秒就被误记 `LowDisturb: typing=0`。若设置窗打开超过 6 秒（`typing` 变 0 时把 `ambientNextAt` 顺延 6 秒，随后到点），关闭设置窗回到编辑器时，在下一次前台轮询之前 `subtle` 的 `quietNow` 仍为 false，环境状态机会在输入窗口前补发 `Ambient:` 张望/小开心。

- **缺陷（实测，v3.5.148 壳 `45732AF9...`）**：新增 `_probe_settings_close_typing_v3649.py`，以 `WHALE3D_LOWDISTURB=1`、`WHALE3D_AMBIENT=1`、`WHALE3D_AMBIENT_FIRST=0.2`、`WHALE3D_AMBIENT_GAP=0.08` 启动，聚焦带 EDIT 光标的 `WG3DTypingTarget` 直到日志 `LowDisturb: typing=1`；打开设置窗 0.9 秒后出现 `LowDisturb: typing=0`（`typing_cleared_on_open=True`），保持设置窗 7 秒后再关闭并把前台与焦点交还 EDIT；关闭后 0.9 秒内仍出现 `Ambient: perk personality=小太阳`（`ambient_after_close=1`），随后才 `LowDisturb: typing=1`，`typing_state_after_close=0`、`PASS=False`。基线摘要 `actions\probe_settings_close_typing_base_v3649.summary.txt`。
- **修复**：`main.cpp` 的低打扰轮询在本进程窗口为前台的分支（设置窗打开/重新聚焦）里令 `typing = lowDisturbTyping`，保留此前检测到的输入避让状态，不再把 `typing` 清成 0；关闭设置窗回编辑器后下一次轮询直接读到真实状态，不会经历“typing 已清 0 但尚未重新检测”的 0.35 秒盲区。备份 `main.cpp.bak_v3649`（`20F5F3F8...`）；本版只改 `main.cpp`。
- **正反实测（新壳 `ACDE9C85...`）**：同一探针设置窗期间不再出现 `LowDisturb: typing=0`（`typing_cleared_on_open=False`），设置窗 7 秒内无 `Ambient:`（`ambient_during_settings=0`）；关闭后前台/焦点回到 EDIT 并保持 `LowDisturb: typing=1`（`typing_state_after_close=1`），关闭后 0.9 秒内无 `Ambient:`（`ambient_after_close=0`），`PASS=True`（`actions\probe_settings_close_typing_fixed_v3649.summary.txt`）。回归：v3.5.148 设置窗鼠标注视暂停、v3.5.147 打盹计时暂停（关闭后 `elapsed=7.2s`）、v3.5.146 设置窗跳过启动问好、v3.5.145 设置窗环境动作暂停、v3.5.144 设置窗自动漫步暂停（`dx_settings=0`）、v3.5.143 同名外部模型、v3.5.140 设置窗托盘退出全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3649.txt`）。旧 `_probe_typing_v3634.py` 等待 3.2 秒短于低打扰规则规定的输入结束后 6 秒顺延，在 v3.5.148 与 v3.5.149 上同样 `ambient_after_plain=0 PASS=False`（不是本轮回归）；按同一探针仅把等待改为 7.5 秒的 `_probe_typing_defer_v3649.py` 输出 `ambient_during_typing=0`、`ambient_after_plain=1`、`PASS=True`。
- **边界**：只保留设置窗/本进程窗口为前台时的 `typing` 判定，不改 0.35 秒轮询周期、6 秒顺延、全屏自动隐藏、DND、环境状态机或设置窗界面；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间宠物仍跟随设置窗里的鼠标转头（v3.5.148-qban）

设置窗是居中覆盖在宠物窗口上的独立非模态窗口；用户移动鼠标操作设置窗控件时，光标在几何上仍位于宠物窗口矩形内（`inside=true`），而鼠标注视的抑制条件 `gazeSuppressed` 只包含打盹与唤醒缓出，没有包含设置窗。结果设置窗打开时宠物仍在背后把头和视线转向设置窗里的鼠标，旧模态循环时代主循环冻结不会这样跟随。

- **缺陷（实测，v3.5.147 壳 `83202735...`）**：新增 `_probe_settings_gaze_hold_v3648.py`，以 `WHALE3D_LOOKAT_TRACE=1`、`WHALE3D_MULTI_INSTANCE=1` 启动并把宠物窗口置于 `(600,250)-(1050,910)`；光标停在宠物中心时最后一条 `look:` 为 `active=1 weight=0.55`；打开设置窗（`rect=(612,370)-(1038,789)`）把光标移到设置窗中心 `(825,579)`，2.4 秒后最后一条 `look:` 仍为 `active=1 weight=0.55`，`gaze_suppressed_in_settings=False`，关闭设置窗后仍 `active=1 weight=0.55`，`PASS=False`。基线摘要 `actions\probe_gaze_settings_base_v3648.summary.txt`。
- **修复**：`main.cpp` 的 `gazeSuppressed` 改为 `napping || napPoseBlend > 0.0f || ui.settingsOpen()`；设置窗打开时 `targetWeight=0`、环境侧看分支同样被 `!gazeSuppressed` 阻断，权重按原 6/s 指数衰减并在 `<=0.02` 后调用 `clearLookAt()`。备份 `main.cpp.bak_v3648`（`85EF7414...`）；本版只改 `main.cpp`。
- **正反实测（新壳 `45732AF9...`）**：同一探针设置窗前 `active=1 weight=0.55`；光标停在设置窗中心 2.4 秒后最后一条 `look:` 为 `active=0 weight=0.00`（`gaze_suppressed_in_settings=True`）；关闭设置窗并把光标移回宠物中心后恢复 `active=1 weight=0.55`（`gaze_resumes_after_close=True`），`PASS=True`（`actions\probe_gaze_settings_fixed_v3648.summary.txt`）。回归：v3.5.147 打盹计时设置窗暂停（关闭后 `elapsed=7.3s`）、v3.5.146 设置窗跳过启动问好、v3.5.145 设置窗环境动作暂停、v3.5.144 设置窗自动漫步暂停（`dx_settings=0`）、v3.5.143 同名外部模型、v3.5.140 设置窗托盘退出全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3648.txt`）。
- **边界**：只持有鼠标/环境注视与头部 look-at，不冻结主循环、不改变设置窗操作、显式 UDP 情绪 gaze 与摸头/挥手 IK；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间打盹倒计时照常到点自动醒（v3.5.147-qban）

设置窗非模态化后主循环继续运行，打盹/躺睡的 `Nap: off reason=timer` 计时没有检查设置窗是否打开。用户打盹后打开设置窗编辑设置，倒计时到点仍会在设置窗背后自动醒来并播放 0.28 秒坐姿缓出，关闭设置窗后宠物已经醒了；旧模态循环时代主循环冻结，计时不会在设置期间流逝。

- **缺陷（实测，v3.5.146 壳 `4BFA53E3...`）**：新增 `_probe_settings_nap_timer_v3647.py`，以 `WHALE3D_NAP_SECONDS=3` 启动并通过 `WM_COMMAND 1025` 开始坐姿打盹；`Nap: on duration=3.0s` 后约 0.4 秒打开设置窗并保持 4.2 秒。基线在设置窗仍打开时记录 `Nap: off reason=timer elapsed=3.0s poseOut=blend`，关闭设置窗后不再有计时唤醒；`nap_does_not_timeout_while_settings_open=False`、`nap_resumes_and_times_out_after_close=False`、`PASS=False`。基线摘要 `actions\probe_nap_timer_settings_base_v3647.summary.txt`。
- **修复**：`main.cpp` 新增 `float napSettingsHold = 0.0f;`，在坐姿打盹与躺睡两个开始分支清零；每帧 `if (napping && ui.settingsOpen()) napSettingsHold += dt;`，计时条件改为 `(t - napStart - napSettingsHold) >= napDuration`。这样设置窗打开期间倒计时冻结，关闭后按剩余时间继续。备份 `main.cpp.bak_v3647`（`8397F041...`）；本版只改 `main.cpp`。
- **正反实测（新壳 `83202735...`）**：同一探针设置窗保持打开 4.2 秒期间没有 `Nap: off`，关闭设置窗后按剩余时间触发 `Nap: off reason=timer elapsed=7.3s poseOut=blend`（`elapsed` 为含 4.2 秒暂停的墙钟时间），`nap_started=True`、`settings_still_open_during_hold=True`、`nap_does_not_timeout_while_settings_open=True`、`nap_resumes_and_times_out_after_close=True`、`PASS=True`（`actions\probe_nap_timer_settings_fixed_v3647.summary.txt`）。回归：v3.5.87 打盹裁剪与设置窗应用（`PASS=True`，`Nap: off reason=tray` 手动唤醒仍工作）、v3.5.146 设置窗跳过启动问好、v3.5.145 设置窗环境动作暂停、v3.5.144 设置窗自动漫步暂停、v3.5.143 同名外部模型、v3.5.140 设置窗托盘退出全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3647.txt`）。
- **边界**：只暂停打盹/躺睡的自动醒计时，不冻结主循环、不改变呼吸/轻微晃动/Zzz 描画，也不改变手动唤醒（点击/托盘/照顾/拖动/主动作）；探针只实测坐姿打盹（`Nap:`），躺睡与坐姿共用同一 `napping`/`napStart` 路径但未单独测量；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间仍触发启动 4 秒自动问好（v3.5.146-qban）

启动约 4 秒后的一次性自动问好只检查打盹、空投、转圈/跳跃、唤醒缓出、拖拽、低打扰和既有挥手，没有检查设置窗是否打开。用户在启动后 4 秒内打开设置窗时，设置窗持有并禁用主宠物窗口，宠物仍会在设置窗背后触发 `Wave: triggered by greeting`、挥手并冒爱心。

- **缺陷（实测，v3.5.145 壳 `1602FDA8...`）**：新增 `_probe_settings_greeting_skip_v3646.py`，按真实单实例启动（`GREET=1`，不设 `MULTI_INSTANCE`），启动后约 `2.2–3.1 s` 打开设置窗并保持到 4 秒问好点之后。基线在设置窗仍打开时于约 `7.24 s`（墙钟，含模型加载）记录 `Wave: triggered by greeting`，没有 `greeting skipped (settings)`，`greeting_skipped_settings=False`、`greeting_not_triggered=False`、`PASS=False`；基线摘要 `actions\probe_greeting_settings_base_v3646.summary.txt`。
- **修复**：`main.cpp` 启动问好分支在 `dragging` 之后、低打扰之前新增 `else if (ui.settingsOpen())`，记 `Wave: greeting skipped (settings)` 并消费 `greetPending`（不延后补发）；同时 `waveAutoGreeting` 进行中若设置窗打开，记 `Wave: cancelled (settings)` 并清零 `waveUntil`。备份 `main.cpp.bak_v3646`（`8559EE5B...`）；本版只改 `main.cpp`。
- **正反实测（新壳 `4BFA53E3...`）**：同一探针在设置窗于约 `2.07 s` 打开并保持到问好点时，日志只出现 `Wave: greeting skipped (settings)`，无 `Wave: triggered by greeting`；随后关闭设置窗再等 1.6 秒仍无补发，`settings_still_open_at_trigger=True`、`greeting_skipped_settings=True`、`greeting_not_triggered=True`、`no_greeting_after_settings_close=True`、`PASS=True`（`actions\probe_greeting_settings_fixed_v3646.summary.txt`）。正向对照 `_probe_reg_v3606_greet_on.py`：不打开设置窗时正常 `Wave: triggered by greeting` 且后续 `Ambient:` 2 条，`PASS=True`；DND 取消已播放问好回归 `_probe_dnd_cancel_greeting_wave_v3613.py` `PASS=True`。设置窗相关回归：v3.5.145 环境微动作暂停（`ambient_during_settings=0`）、v3.5.144 自动漫步暂停（`dx_settings=0`）、v3.5.143 同名外部模型标签、v3.5.142 外部模型保留路径、v3.5.141 下拉重扫、v3.5.140 托盘退出全 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3646.txt`）。
- **边界**：只改启动一次性自动问好在设置窗打开时的跳过/已播放取消，不改变显式托盘「打个招呼」、摸头/陪玩挥手、打盹/空投/低打扰跳过条件；`Wave: cancelled (settings)` 分支已写入代码但未单独用探针命中（探针覆盖的是问好触发前打开设置窗的跳过路径）；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间宠物仍在做环境微动作（v3.5.145-qban）

v3.5.144 已让设置窗打开期间自动漫步暂停，但环境状态机（`Ambient:` 张望/小开心/晃动）的 `busy` 条件未包含设置窗打开，`quietNow` 也只覆盖免打扰/输入/全屏。设置窗打开时主宠物窗口已被禁用，宠物仍会在背后继续触发 `Ambient:` 主动小动作，与旧模态循环“设置期间主循环冻结”的语义不一致。

- **缺陷（实测，v3.5.144 壳 `C5CF3B7A...`）**：新增 `_probe_settings_ambient_pause_v3645.py`，以 `WHALE3D_AMBIENT=1`、`WHALE3D_AMBIENT_FIRST=0.2`、`WHALE3D_AMBIENT_GAP=0.35` 启动并等到至少 2 条 `Ambient:` 日志；打开设置窗后 2.5 秒内仍出现 3 条 `Ambient:`（`glance`、`perk`、`glance`），`ambient_while_settings_zero=False`，关闭设置窗后恢复 1 条，`PASS=False`。基线摘要 `actions\probe_ambient_settings_base_v3645.summary.txt`。
- **修复**：`main.cpp` 在主循环内新增 `const bool settingsHold = ui.settingsOpen();`；环境状态机 `busy` 条件追加 `|| settingsHold`；`ambientLookUntil` 失效条件与 `careFaceAmbient` 取消条件同步包含 `settingsHold`，取消日志按来源区分 `(low-disturb)` 与 `(settings)`。备份 `main.cpp.bak_v3645`（`F280F924...`）；本版只改 `main.cpp`。
- **正反实测（新壳 `1602FDA8...`）**：同一探针 `ambient_before=2`、`ambient_during_settings=0`（`ambient_while_settings_zero=True`）、`ambient_after_close=2`（`Ambient: glance` / `Ambient: perk`），`PASS=True`（`actions\probe_ambient_settings_fixed_v3645.summary.txt`）。回归：v3.5.144 设置窗漫步暂停 `PASS=True`（`dx_settings=0`，暂停/恢复日志齐全）；v3.5.143 同名外部模型标签、v3.5.142 外部模型保留路径、v3.5.141 下拉重扫、v3.5.140 设置窗打开时托盘退出全部 `PASS=True`；`action_e2e.py` 退出 0（`actions\action_e2e_v3645.txt`）。
- **边界**：只暂停主动环境微动作并取消进行中的环境张望/环境微笑，不冻结主循环、不改变设置窗内模型切换/托盘/键盘操作，也不改变免打扰、输入、全屏低打扰规则；显式点击/托盘命令仍可用；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间宠物仍在自动漫步（v3.5.144-qban）

v3.5.98 把设置窗从模态循环改为非模态后，主循环继续运行，但 `main.cpp` 的 `wander.step(...)` 暂停条件没有包含“设置窗打开”。设置窗打开时主宠物窗口已被 `EnableWindow(hwnd_, FALSE)` 禁用，语义上应停住，实际宠物仍沿着自动漫步继续走开，甚至走出设置窗附近。

- **缺陷（实测，v3.5.143 壳 `5F373DC5...`）**：新增 `_probe_settings_wander_pause_v3644.py`，以 `WHALE3D_WANDER=1` 启动并把宠物窗口移到 `x=500,y=300`，先测 1.2 秒正常移动位移 `dx_norm=53`；打开设置窗后 1.2 秒仍移动 `dx_settings=111`（`settings_open_pauses_wander=False`），日志没有 `wander: paused=1`；关闭设置窗后 `dx_resume=72` 恢复行走，`PASS=False`。基线摘要 `actions\probe_wander_settings_base_v3644.summary.txt`。
- **修复**：`shell_ui.h` 增加 `bool settingsOpen() const { return settings_ != nullptr; }`，注释说明非模态设置窗打开期间主宠物窗口被禁用、自动漫步应暂停；`main.cpp` 的 `wander.step(...)` 暂停条件追加 `|| ui.settingsOpen()`。暂停/恢复复用 `WanderState::step` 已有的 `wander: paused=%d enabled=%d` 状态日志。备份 `shell_ui.h.bak_v3644`（`94F05F8C...`）；本版改动 `shell_ui.h` 与 `main.cpp`。
- **正反实测（新壳 `C5CF3B7A...`）**：同一探针 `dx_norm=53`、`dx_settings=0`（`settings_open_pauses_wander=True`）、`dx_resume=72`；打开设置窗日志出现 `wander: paused=1 enabled=1`，关闭后出现 `wander: paused=0 enabled=1`，`PASS=True`（`actions\probe_wander_settings_fixed_v3644.summary.txt`）。回归：v3.5.143 同名外部模型标签、v3.5.142 外部模型保留路径、v3.5.141 下拉重扫、v3.5.140 托盘退出（`233 ms`）全部 `PASS=True`。
- **边界**：只暂停自动漫步，不冻结主循环、不改变设置窗内模型切换/托盘/键盘操作，也不改变打盹、空投、拖动等既有暂停条件；仅当设置窗对象存在时暂停（该对象由设置窗关闭时释放，全屏自动隐藏时本身已由低打扰规则暂停）。旧 v66/0.97 仅归档；未接入代码签名。

## 外部模型与包内模型同名时，设置窗仍选中包内 QBan（v3.5.143-qban）

v3.5.142 已让外部启动的模型进入设置窗列表并保留真实路径，但“按文件集恢复选中”的实现有问题：选中项匹配在同一个循环里先按全路径、后按文件名回退，包内 QBan 排在第 0 行且文件名与外部同名文件相同，于是第 0 行的文件名回退先命中并结束了匹配；结果外部同名模型虽在列表中，默认仍选中包内 QBan，原样点“应用”会切回包内模型，而且两行标签完全相同、无法区分。

- **缺陷（实测，v3.5.142 壳 `E11CAC37...`）**：新增 `_probe_external_model_label_v3643.py`，在临时目录把包内 `whale_girl_qban.wgm` 再复制一份到 `outside/whale_girl_qban.wgm` 并通过位置参数启动，日志确认 `Model loaded: ...\outside\whale_girl_qban.wgm`。打开设置窗后下拉为 `['鲸鱼娘 Q版 · whale_girl_qban.wgm', '鲸鱼娘 Q版 · whale_girl_qban.wgm']`（两行同字），`selected_index=0`、选中项无外部标记；不操作控件原样点“应用”日志出现 `In-place model switch requested: ...\assets/models/whale_girl_qban.wgm` 并切到包内 QBan，`PASS=False`。
- **修复**：`shell_ui.cpp` 的 `refreshModelChoices()` 改为先把当前选中项按全路径在 `modelChoicePaths_` 全表匹配，全部未命中才退回按文件名匹配；重建下拉标签时，若某行真实路径不等于 `<assetBase>/assets/models/<显示文件名>`，追加 `（外部）` 后缀，使外部队列与包内同名模型可区分。备份 `shell_ui.cpp.bak_v3643`（`7FD9391C...`）；本版只改此文件。
- **正反实测（新壳 `5F373DC5...`）**：同一探针中外部队列模型启动后，下拉为 `['鲸鱼娘 Q版 · whale_girl_qban.wgm', '鲸鱼娘 Q版 · whale_girl_qban.wgm（外部）']`，`selected_index=1`、选中项带 `（外部）`；原样点“应用”后日志仍为 `Settings applied: model=whale_girl_qban.wgm ... ok=1` 且没有 `In-place model switch requested`，选中项保持外部行；随后显式选第 0 行（包内 QBan）再点“应用”，日志出现 `In-place model switch requested: ...\assets/models/whale_girl_qban.wgm`，选中切到不带后缀的包内行，外部行仍带 `（外部）` 保留在列表中，`PASS=True`。回归：v3.5.142 外部唯一文件、v3.5.141 下拉重扫、真实鼠标展开下拉、设置窗键盘下拉、托盘同步、打盹裁剪、打盹中切 `realistic_v33.wgm` 保持闭眼、设置窗打开时托盘退出（`250 ms`）、顶部边缘/正常空投、Unicode 场景 JSON 全 `PASS=True`；`action_e2e.py` 退出 0。
- **边界**：只改设置窗模型下拉的选中优先级与外部行标签，不改模型加载/切换、Clip/Face/Animator、打包资产、启动器与低打扰；外部模型探针仍用复制 QBan 模型，未新增真正不同的外部模型文件；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 外部路径启动的模型在设置窗里消失，点“应用”被静默切回 QBan（v3.5.142-qban）

壳支持从命令行位置参数加载 `assets/models` 目录之外的 `.wgm`。设置窗的“模型”下拉只枚举 `<assetBase>/assets/models/*.wgm`，且 `applySettings()` 把下拉行号映射回 `<assetBase>/assets/models/<文件名>`；因此从外部路径启动时，设置窗默认选中并显示 QBan，用户哪怕只改过渡/动画后点“应用”，也会因为“看似没改模型”而重新加载 QBan，外部模型被悄悄替换。

- **缺陷（实测，v3.5.141 壳 `E0546BD8...`）**：新增 `_probe_settings_external_model_v3642.py`，在临时目录把一份 `whale_girl_qban.wgm` 复制到 `outside/custom_ext.wgm` 并通过位置参数启动，确认启动日志 `Model loaded: ...\outside\custom_ext.wgm`。打开设置窗后模型下拉只有 `['鲸鱼娘 Q版 · whale_girl_qban.wgm']`、选中索引 0、`has_external=False`；不碰任何控件直接点“应用”，日志出现 `In-place model switch requested: ...\assets/models/whale_girl_qban.wgm` 与 `Settings applied: model=whale_girl_qban.wgm ... ok=1`，`PASS=False`。
- **修复**：`shell_ui.h` 增加与 `modelChoices_` 对齐的 `modelChoicePaths_`；`shell_ui.cpp` 新增 `normalizedFsPath()`/`sameFsPath()`，`refreshModelChoices()` 扫描后用全路径建表，若当前加载模型的真实路径不在 `assets/models` 列表内（外部启动或运行中被删除）则保留其条目与真实路径，插入 QBan 之后并优先按全路径恢复选中项；`applySettings()` 改为从 `modelChoicePaths_` 取新模型全路径（缺省才回退拼接），并用 `normalizedFsPath()` 判等；`syncSettingsCombos()` 按全路径回同步模型下拉。备份 `shell_ui.cpp.bak_v3642`（`83F278A3...`）与 `shell_ui.h.bak_v3642`（`CC4E2767...`）。
- **正反实测（新壳 `E11CAC37...`）**：同一探针中模型下拉为 `['鲸鱼娘 Q版 · whale_girl_qban.wgm', '鲸鱼娘 v1 · custom_ext.wgm']`，选中索引 1；原样点“应用”后日志为 `Settings applied: model=custom_ext.wgm ... ok=1` 且没有 `In-place model switch requested`，下拉仍选中 `custom_ext.wgm`；随后显式选回 QBan 再点“应用”仍能正常切到 `model=whale_girl_qban.wgm`，外部条目保留在列表中，`PASS=True`。回归：v3.5.141 新模型发现与真实鼠标展开下拉均 `PASS=True`；设置窗键盘下拉、托盘同步、打盹裁剪、打盹中设置窗切 `realistic_v33.wgm` 保持闭眼、设置窗打开时托盘退出（`284 ms`）、顶部边缘/正常空投、Unicode 场景 JSON 全 `PASS=True`；`action_e2e.py` 退出 0。
- **边界**：只改设置窗模型下拉的路径映射与选中恢复，不改模型加载/切换、Clip/Face/Animator、打包资产、启动器与低打扰；外部模型只验证了复制 `whale_girl_qban.wgm` 到包外目录并用位置参数启动（既有 `realistic_v45.wgm` 副本在当前引擎 stage 下加载报 `cooked: truncated file`，与本修复无关）；未测同名外部文件与 `assets/models` 内文件并存时的标签歧义；未测多显示器/混合 DPI，未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗打开期间新放入的 `.wgm` 模型不显示在模型下拉列表（v3.5.141-qban）

设置窗的“模型”下拉列表在 `buildSettingsControls()` 创建对话框时只扫描一次 `assets/models/*.wgm`。如果用户让设置窗保持打开、把新的 `.wgm` 模型文件复制进 `assets/models/`，再点开“模型”下拉，列表仍是旧内容：新模型不可选，直到关闭并重新打开设置窗。对“下载模型后直接往目录里放”的便携使用方式，这是可复现的可见缺陷。

- **缺陷（实测，v3.5.140 壳 `07D2D1D8...`）**：新增 `_probe_model_refresh_v3641.py`，在临时独立目录运行壳与 2 个模型（`whale_girl_qban.wgm`、`realistic_v45.wgm`），先把模型下拉选到第 2 项 `写实 v45`，再向 `assets/models/` 复制 `zz_probe_model_refresh.wgm` 并发送下拉展开通知 `WM_COMMAND(CBN_DROPDOWN=7)`。基线：`before_count=2` → `after_dropdown_count=2`、`new_visible=False`、选中项 `写实 v45` 不变，`PASS=False`；再删除临时模型并展开下拉仍为 2 项。
- **修复**：`hosts/win-shell/shell_ui.cpp` 抽出 `ShellUi::refreshModelChoices(HWND, bool initial)`，统一负责扫描、重建下拉项、按文件名恢复当前选中项与日志；`shell_ui.h` 增加声明。`buildSettingsControls()` 改调 `refreshModelChoices(modelCombo, true)`，保留原 `Settings models: N [...]` 初始日志；`handleSettingsMessage()` 收到 `IDC_SET_MODEL` 的 `CBN_DROPDOWN` 通知时调用 `refreshModelChoices(combo)`，文件集合未变则直接返回。备份 `shell_ui.cpp.bak_v3641`（`D6049C28...`）与 `shell_ui.h.bak_v3641`（`E3FFAF81...`）。
- **正反实测（新壳 `E0546BD8...`）**：同一探针在临时目录中 `before_count=2` → 展开下拉 `after_dropdown_count=3`、`new_visible=True`、选中项仍为 `写实 v45`（索引 1）；删除临时模型后再次展开回到 `after_remove_count=2`、`new_still_visible=False`、选中项仍保持 `写实 v45`，`PASS=True`。回归：`action_e2e.py` 退出 0；打盹中设置窗原样应用（`walk` 偏好保持）`PASS=True`；设置窗下拉随托盘同步、打盹切模型与设置窗键盘下拉选择均 `PASS=True`；设置窗打开时托盘退出 `234 ms`；顶部边缘空投/正常空投与 Unicode 场景 JSON 回归全 `PASS=True`。
- **边界**：只改设置窗模型下拉的刷新时机与重建逻辑，不改模型加载/切换、Clip/Face/Animator 逻辑、包内资产与启动器；下拉通知用程序化 `WM_COMMAND(CBN_DROPDOWN)` 复现，未用物理鼠标点击下拉箭头；未测模型文件在设置窗打开期间被删除后仍提交切换（`applySettings` 仍按原加载失败/回滚路径处理）；未测多显示器/混合 DPI；未接入代码签名；旧 v66/0.97 仅归档。

## 顶部无坠落空间时“空投下来”仍触发落地冲量与粒子（v3.5.140-qban）

窗口被拖到屏幕上方、当前顶部高于常规起落点时，“空投下来”的 `fallHeight` 为 0，但旧 `DropInState::step()` 仍把状态置为 `active` 并让下一帧执行一次重力积分，随后走 `onLand()`：`impact≈gravity×dt`（实测 87 px/s）被 `clamp(impact/1600, 0.35, 1.0)` 抬到最小 **0.35**，打印 `drop: squash impulse=0.35 fx=on` 并冒 10 颗 Circle 粒子。用户看到的是“原地没掉下来却抖一下、冒一圈粒子”。

- **缺陷（实测，v3.5.139 壳 `780F4F4E...`）**：新增 `_probe_drop_top_edge_v3640.py`，把窗口移到 `y=-900`（450×660）后投递托盘命令 1015。日志 `drop: from y=-900 to y=-900 (0 px)` → `drop: landed at y=-900 impact=87 px/s` → `drop: squash impulse=0.35 fx=on`，`PASS=False`。
- **修复**：`hosts/win-shell/main.cpp` 的 `DropInState::step()` 在计算 `launchY = usable.y - wh - 8` 后判断 `targetY <= launchY`，直接原地落位：`yv=targetY`、`vy=0`、`fallHeight=0`、`active=false`，打印 `drop: landed in place at y=<targetY> (no fall room)` 并返回，不调用 `onLand()`、不产生 squash/粒子。备份 `main.cpp.bak_v3640`（`24383BD5...`）。
- **正反实测（新壳 `07D2D1D8...`）**：顶部边缘模式仅输出 `drop: landed in place at y=-900 (no fall room)`，`zero_fall=True`、`fake_impact_or_squash=False`、`PASS=True`；正常空投对照（`_probe_drop_normal_v3640.py`）仍 `drop: from y=-620 to y=390 (1010 px)` → `drop: landed at y=390 impact=2253 px/s` → `drop: squash impulse=1.00 fx=on`、`PASS=True`。回归：`action_e2e.py` 退出 0；设置窗打开时托盘退出 `238 ms` 立即退出 `PASS=True`（同时实证关闭旧边界“设置模态打开时托盘退出立即性未测/未修”）；Unicode 场景 JSON、无头诊断三路径、照顾存档失败、模型顺序回归全 `PASS=True`。
- **边界**：只改 `DropInState` 的零坠落分支，不改正常重力、落点、squash 强度曲线与粒子；未测多显示器/混合 DPI 下 `SDL_GetDisplayUsableBounds` 与窗口坐标换算；未接入代码签名；旧 v66/0.97 仅归档。

## 场景 JSON 在非 ANSI 路径下被当作不存在（v3.5.139-qban）

`--node2=<scene.json>` 走 `scene_json.h` 的 `loadSceneJson()`，仍用窄路径 `std::ifstream(path)`。Windows CRT 按 ANSI 代码页解释 UTF-8 路径，场景文件目录里含 `🐟` 等码页外字符时打开失败：日志打印 `Scene: scene: cannot open <路径>`，仍退回单节点并打印 `Scene: 1 nodes`，进程退出 0，场景描述被静默忽略。

- **缺陷（实测，v3.5.138 壳 `8F7D8A55...`）**：新增 `_probe_unicode_scene_json_v3639.py`，用最小单对象 `scene.json` 与 `--headless --frames=2 --fixed-dt=0.016667 --node2=<目录>\scene.json`。`ascii` 模式日志 `Scene: main (main) t=(0.00,0.00,0.00) yaw=0.0`、`PASS=True`；`unicode` 模式目录 `🐟场景` 下 `scene_lines=['Scene: scene: cannot open ...\🐟场景\scene.json', 'Scene: 1 nodes']`、`scene_opened=False`、`scene_cannot_open=True`、`PASS=False`。
- **修复**：`hosts/win-shell/scene_json.h` 新增 `readSceneTextUtf8()`：Windows 下把 UTF-8 路径经 `MultiByteToWideChar(CP_UTF8, ...)` 转 UTF-16 后用 `_wfopen(..., L"rb")` 分块读入 `std::string`（非 Windows 仍 `std::fopen`），`loadSceneJson()` 改为 `nlohmann::json::parse(text)`。备份 `scene_json.h.bak_v3639`（`35EE4D72FF3A2D076C8022822DF6A05910E39615F89CC70F732E0BEF5CD1D782`）。
- **正反实测（新壳 `780F4F4E...`）**：`unicode` 模式 `🐟场景\scene.json` 正常解析，`scene_lines=['Scene: main (main) t=(0.00,0.00,0.00) yaw=0.0', 'Scene: 1 nodes']`、`scene_opened=True`、`scene_cannot_open=False`、`PASS=True`；`ascii` 对照 `PASS=True`。旧回归：无头诊断 `ascii`/`unicode` 三文件、照顾存档失败 `blocked`/`ok`、Unicode 照顾三模式、设置窗模型顺序、包根清单 `root_cn` 全 `PASS=True`；`action_e2e.py` 退出 0。
- **边界**：只修 `--node2=<scene.json>` 的读取路径，不改场景对象变换/加载逻辑与正常可见运行时；未测超过 MAX_PATH 的超长路径或网络盘；未接入代码签名；旧 v66/0.97 仅归档。

## 无头诊断输出在非 ANSI 路径下静默失败（v3.5.138-qban）

无头模式的三路诊断输出 `--shot=<路径>`、`--summary=<路径>`、`WHALE3D_TRACE=<路径>` 仍走 `std::fopen` / `std::getenv` 窄路径。Windows CRT 按 ANSI 代码页解释这些 UTF-8 路径，目录里含 `🐟` 等码页外字符时打开失败：`--shot` 会打印 `shot: cannot open <路径>`，`--summary` 与 `WHALE3D_TRACE` 则静默不落盘，进程仍以 0 退出并打印 `headless done`，排查时像是没有采集到数据。

- **缺陷（实测，v3.5.137 壳 `E7A3DBDB...`）**：新增 `_probe_unicode_diag_paths_v3638.py`，以 `--headless --frames=3 --fixed-dt=0.016667 --summary=<目录>\summary.json --shot=<目录>\frame.ppm` 并设 `WHALE3D_TRACE=<目录>\trace.jsonl`、`WHALE3D_STAT=1`。`ascii` 模式三文件齐全、`PASS=True`；`unicode` 模式输出目录 `🐟诊断` 下 `summary_exists=False`、`trace_exists=False`、`shot_exists=False`，日志 `shot: cannot open ...\🐟诊断\frame.ppm`，`PASS=False`。
- **修复**：① `hosts/win-shell/perf_stats.h` 新增 `openUtf8()`，Windows 下把 UTF-8 路径转 UTF-16 用 `_wfopen` 打开，供 `writeSummary()` 的 `--summary` 使用；构造函数的 `WHALE3D_TRACE` 改用 `_wgetenv` + `_wfopen`。② `hosts/win-shell/main.cpp` 的 `--shot` 输出在 Windows 下改用 `wideFromUtf8(shotPath)` + `_wfopen`。非 Windows 保持 `std::fopen`。备份 `perf_stats.h.bak_v3638`（`E43912F96E8F9F59A3A170BE4B742BE2398917D8E35340F13F32CFAFF87F841C`）与 `main.cpp.bak_v3638`（`91BBF630FC91B4DF33F2E9CEB29A1038685F17F0585FD0590782DC099E885086`）。
- **正反实测（新壳 `8F7D8A55...`）**：`unicode` 模式三文件均生成，`summary_ok=True`、`trace_ok=True`、`trace_frames=3`、`shot_size=99015`、`shot_ok=True`、无 `shot: cannot open`、`PASS=True`；`ascii` 模式仍 `PASS=True`。旧回归：照顾存档失败 `blocked`/`ok`、Unicode 照顾三模式、设置窗模型顺序、包根清单 `root_ascii` 全 `PASS=True`；`action_e2e.py` 退出 0。
- **边界**：只修无头/诊断文件落盘路径，不改正常可见运行时的窗口、模型、存档、低打扰行为；未测超过 MAX_PATH 的超长路径或网络盘；未接入代码签名；旧 v66/0.97 仅归档。

## 照顾状态/日记写入失败时日志仍报成功（v3.5.137-qban）

`PetCare::save()` 与 `PetCare::writeDiary()` 在路径不可写时会返回 false，但 `main.cpp` 的退出、喂食/摸头等动作、60 秒定时保存四处调用点都不检查返回值；退出时无论日记是否写成，都会打印 `Care: diary -> <路径>`，看起来像已保存。若存档或日记路径被不可写目录、权限或磁盘问题挡住，照顾数值和日记会静默丢失。

- **缺陷（实测，v3.5.136 壳 `665BD25D...`）**：新增 `_probe_care_save_fail_v3637.py`，`blocked` 模式把 `WHALE3D_CARE_FILE` 与 `WHALE3D_DIARY_FILE` 指向已存在目录，使 `save()` / `writeDiary()` 必然失败；托盘喂食后退出，基线输出 `Care: diary -> <目录>`（虚假成功）、无任何 `FAIL` 行、`care_exists=False`、`diary_exists=False`、`PASS=False`；`ok` 模式正常临时文件 `PASS=True` 作对照。
- **修复（只改壳 `hosts/win-shell/main.cpp`）**：新增 `saveCareChecked(where)` lambda，`save()` 失败时打印 `Care: state save FAIL (<where>) -> <路径>` 并返回 false；喂食/摸头/托盘动作、定时保存、退出统一走该 lambda；退出时按 `writeDiary()` 返回值打印 `Care: diary ->`（成功，保留原日志）或 `Care: diary FAIL ->`（失败）。备份 `main.cpp.bak_v3637`（`AF079EA0F93F64EFD43D416CA0FB3871FCEB4F964AEFB903E72DD544DFAC200B`）。
- **正反实测（新壳 `E7A3DBDB...`）**：`blocked` 模式输出 `Care: diary FAIL -> <目录>`、`Care: state save FAIL (action) -> <目录>`、`Care: state save FAIL (exit) -> <目录>`，无虚假成功行，`PASS=True`；`ok` 模式仍 `Care: diary -> <文件>`、无 FAIL 行、文件内容有效，`PASS=True`。旧回归：Unicode 照顾路径 `explicit_cn` / `explicit_unicode` / `appdata_unicode` 全 `PASS=True`；设置窗模型顺序 `PASS=True`、标签探针 `PASS=True`；包根清单 `root_ascii` 与畸形清单 `missing_fields` 仍 `PASS=True`；`action_e2e.py` 退出 0。
- **边界**：只改失败日志与返回值检查，不改变存档格式、写入时机或成功日志文本；未测磁盘满/权限拒绝的系统错误码细节；未接入代码签名；旧 v66/0.97 仅归档。

## 设置窗模型列表把旧模型排在 QBan 之前（v3.5.136-qban）

正式包只有一个 `whale_girl_qban.wgm`，所以下载用户不会看到顺序问题；但开发机根目录 `3d/assets/models` 里有 `whale_girl.wgm` 等旧模型，设置窗下拉会把旧模型排在前面。`shell_ui.cpp` 的 `listCookedModels()` 注释写着 product model first，实际排序比较的却是 `a == "whale_girl.wgm"`；空列表兜底和 `applySettings()` 的默认模型也仍是旧文件名。

- **缺陷（实测，v3.5.135 壳 `C9648D23...`）**：新增 `_probe_model_order_v3636.py`，复制正式发布包到临时目录，并额外复制出 `whale_girl.wgm` 与 `aa_custom.wgm`，启动后打开设置窗读取模型下拉：`items=['鲸鱼娘 v1 · whale_girl.wgm', '鲸鱼娘 v1 · aa_custom.wgm', '鲸鱼娘 Q版 · whale_girl_qban.wgm']`、`selected=2`、`first_qban=False`、`rest_sorted=False`、`PASS=False`。
- **修复（只改壳 `hosts/win-shell/shell_ui.cpp`）**：① `listCookedModels()` 排序比较改为 `a == "whale_girl_qban.wgm"` / `b == "whale_girl_qban.wgm"` 优先，其余仍按文件名排序；② 空列表兜底改为 `whale_girl_qban.wgm`；③ `applySettings()` 默认 `modelFile` 改为 `whale_girl_qban.wgm`。备份 `shell_ui.cpp.bak_v3636`（`2555E7819F7B1B8A24ECB56BBD761B94584658B5078E830599A90721C03CF2EA`）。
- **正反实测（新壳 `665BD25D...`）**：同一探针输出 `items=['鲸鱼娘 Q版 · whale_girl_qban.wgm', '鲸鱼娘 v1 · aa_custom.wgm', '鲸鱼娘 v1 · whale_girl.wgm']`、`selected=0`、`first_qban=True`、`rest_sorted=True`、`selected_ok=True`、`status_ok=True`、`PASS=True`；`_probe_model_label_qban_v3611.py` 在正式发布目录与根 `3d` 均 `PASS=True`（点击 Apply 显示“已应用：鲸鱼娘 Q版 · idle / open / self”）；畸形清单 6 模式、包根清单 5 模式、旧清单 3 模式全 `PASS=True`；`action_e2e.py` 8 场景退出 0。
- **边界**：只改排序/兜底/默认模型，没改 `modelDisplayName()` 对未知 `.wgm` 的旧回退名，也没删旧模型；旧模型仍可在下拉中手动选择，只是排在 QBan 之后。单模型正式包的可见行为不变。未接入代码签名；旧 v66/0.97 仅归档。

## 畸形 `content.json` 导致启动崩溃而非干净 FAIL（v3.5.135-qban）

v3.5.134 让正式包每次启动都读包根 `content.json`，但 `content_manifest::validate()` 只捕获了 `json::parse` 的语法错误；`files` / `cards` / `model` 缺失或类型不对时，`doc.at(...)` / `.value(...)` 会抛 `nlohmann::json` 异常并逃出函数，进程以未处理异常终止（实测退出码 3221225501 / `0xC000001D`），而不是返回 `Content manifest: FAIL` + 退出码 1。

- **缺陷（实测，v3.5.134 壳 `4969075A...`）**：新增 `_probe_bad_manifest_v3635.py`，在临时包根写入 `schema` 正确但缺少 `files` 的 `content.json`：进程退出码 3221225501、日志无 `Content manifest:` 行、`PASS=False`；缺少 `model`、`cards` 为数组同样崩溃（三项基线均 `PASS=False`）；`wrong_types`（`files` 计数错误）与 `bad_json` 仍能干净 FAIL。
- **修复（只改壳 `hosts/win-shell/content_manifest.cpp`）**：在解析成功后的整段 schema/字段校验外增加 `try { ... } catch (const std::exception& exc)`，异常统一转成 `Content manifest: FAIL (content.json malformed: ...)` 并返回 false；不改变正常清单的校验顺序与原有错误文本；备份 `content_manifest.cpp.bak_v3635`（`F20E63E77A01D3782888A9F628761E1DC50A4E5BB04B6883B5DFFF9B58D5B508`）。
- **正反实测（新壳 `C9648D23...`）**：`missing_fields` → `FAIL (content.json malformed: ... key 'files' not found)`、退出 1、无崩溃标记、`PASS=True`；`missing_model` / `bad_cards` 同样干净 FAIL、`PASS=True`；`wrong_types`、`bad_json`、`missing_file` 均 `PASS=True`。旧回归：v3.5.134 包根清单 `root_ascii` / `root_cn` / `legacy_exe` / `corrupt_cn` / `absent_ascii` 与 v3.5.133 旧布局 `valid_ascii` / `corrupt_cn` 全 `PASS=True`；正式发布目录启动仍 `verified package hashes`；`action_e2e.py` 8 场景完成。
- **新资产**：壳 `whale3d.exe` `3,827,833 B / C9648D239102401D8DC8026E47B01CDC0C872F157C65A114531F8E915241822B`；`wg3d.dll` 仍 `EF7102CF...`；QBan 模型仍 `B8D0FB5E...`；包根 `content.json`（`1,477 B / 82AFFA8E...`）结构未变。
- **边界**：只兜底 `nlohmann::json` 异常，不改变 JSON schema 字段定义；未测超大/深层嵌套恶意 JSON 的内存上限；未做启动耗时基准；未接入代码签名；旧 v66/0.97 仅归档。

## 正式 QBan 包接入包根 `content.json` 完整性校验（v3.5.134-qban）

v3.5.133 修好了清单读取的 Unicode 路径，但正式 QBan 包仍然没有 `content.json`，每次启动都打印 `Content manifest: absent; legacy asset paths`。原因是清单根固定在 `SDL_GetBasePath()`（即 `3d/`），而 QBan 发布包把 exe 放在 `3d/`、精灵卡面放在同级 `assets/2d_bridge/`（`assets/2d_bridge` 中的 `atlas.png` 与 `manifest.json`），清单不能引用 `3d/` 以上的目录，所以发布包只能跳过校验。

- **缺陷（实测，v3.5.133 壳 `8240388A...`）**：新增 `_probe_content_root_v3634.py`，在临时包根写入合法 `content.json`（3 个文件：`3d/assets/models/whale_girl_qban.wgm`、`assets/2d_bridge/atlas.png`、`assets/2d_bridge/manifest.json`，`cards` 使用真实 18 个 card id）。基线 `root_ascii` 与 `root_cn` 都打印 `Content manifest: absent; legacy asset paths`、窗口正常出现、`PASS=False`：包根清单完全未生效。
- **修复（只改壳 `hosts/win-shell/main.cpp`）**：新增 `wideFromUtf8()`、`fileExistsUtf8()` 与 `packageRootForBase()`；启动时先按原逻辑校验 exe 所在目录 `3d/content.json`（旧布局优先、保持兼容），若未发现清单，且 exe 目录名恰为 `3d`（大小写不敏感）并且上一级目录存在 `content.json`，再按包根校验一次；包根命中时先打印 `Content manifest: package root=<路径>`，再打印 `Content manifest: verified package hashes`；两处都没有时维持 `absent; legacy asset paths`。另新增 `_write_qban_content_json_v3634.py` 生成正式包根清单，并把 `content.json` 加入 `_rebuild_zip_v3613.py` 的发布文件列表。未改 `content_manifest.cpp`、`wg3d.dll`、模型、设置窗、低打扰、照顾或表情逻辑；备份 `main.cpp.bak_v3634`（`CC33370E873D215AC995C70FA2A3FDF58F86C5C5E23C9978E80D6498A336A6A2`）。
- **正反实测**（新壳 `4969075A...`）：`root_ascii`、`root_cn`、`legacy_exe`（旧 `3d/content.json` 布局）均 `verified package hashes`、窗口出现、`PASS=True`；`corrupt_cn`（把清单 `model.sha256` 末位改坏）打印 `Content manifest: FAIL (content.json model sha mismatch)`、不创建窗口、退出码 1、`PASS=True`；`absent_ascii` 仍打印 `absent` 并正常启动、`PASS=True`。正式发布目录直接启动：`Content manifest: package root=F:\WhaleGirlPet\release\WhaleGirlQBan\`、`Content manifest: verified package hashes`、窗口出现、退出码 0、`PASS=True`（`actions/release_root_manifest_live_v3634.summary.txt`）。
- **旧回归**：`_probe_content_manifest_v3633.py` 的 `valid_ascii` 与 `corrupt_cn` 仍 `PASS=True`（旧布局 `3d/content.json` 优先，损坏仍 `FAIL`）；`action_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）全部完成，日志 `build/qban_v1/run_actions_e2e_v3634.txt`，`actions/summary.json` 已更新。
- **新资产**：壳 `whale3d.exe` `3,828,345 B / 4969075A697D088DCE9DD4738851987B46A1DA53A00574BB75137B3FC60126C7`；包根 `content.json` `1,477 B / 82AFFA8E0AA1DEB94B9367C21A2F49E8AE0201E156F5844B65167B6A9B232E5B`；`wg3d.dll` 仍 `EF7102CF...`；QBan 模型仍 `B8D0FB5E...`；发布 zip 新增 `content.json`（共 17 条目，目录条目 4 + 文件 13）。
- **边界**：包根回退只在 exe 目录名为 `3d` 且上级确实有 `content.json` 时触发；正式包每次启动会读取并校验 3 个文件哈希（模型约 2.1 MB、图集约 0.38 MB、清单约 5.7 KB），未单独做启动耗时基准；未改引擎/模型/设置/低打扰逻辑；未接入代码签名；旧 v66/0.97 成人线仅归档，不参与当前决策。

## 非 CP936 Unicode 的存档/日记路径下照顾状态与日记不落盘（v3.5.132-qban）

v3.5.131 修了日志与资源存在性的中文路径，但照顾状态 `care_state.txt` 和日记 `diary.txt` 仍走 `std::getenv("WHALE3D_CARE_FILE"/"WHALE3D_DIARY_FILE"/"APPDATA")` + `std::ifstream` / `std::ofstream` 窄路径。CRT `getenv` 会把环境块从 UTF-16 转成当前 ANSI 代码页（本机 CP936），`🐟` 这类码页外字符变成 `?`；随后窄流按 ANSI 打开变形的路径，写文件静默失败。用户配置目录（`%APPDATA%`）或显式存档/日记路径含这类字符时，照顾数值与日记不会落盘，日志却仍打印 `Care: diary ->` 与 `Care: feed ok`，看起来像已保存。

- **缺陷（实测，v3.5.131 壳 `46F451E7...`）**：新增 `_probe_unicode_care_v3632.py`，从发布包 exe 启动、托盘喂食一次后正常关闭。`explicit_cn` 对照（`WHALE3D_CARE_FILE/WHALE3D_DIARY_FILE` 在 `中文目录`）基线 `PASS=True`（`care_size=268`、`diary_size=188`）；`explicit_unicode`（同样路径改为 `🐟存档`）基线 `care_exists=False`、`diary_exists=False`、日志路径行显示 `??存档`、`PASS=False`；`appdata_unicode`（`APPDATA` 指向 `🐟用户\AppData\Roaming`，不设两个覆盖变量）基线 `care_exists=False`、`diary_exists=False`、`PASS=False`。
- **修复（只改壳 `hosts/win-shell/main.cpp` 与 `hosts/win-shell/pet_care.h`）**：① `main.cpp` 新增 `envPathUtf8(wideName, narrowName)`：Windows 用 `_wgetenv` 读 `WHALE3D_CARE_FILE` / `WHALE3D_DIARY_FILE` / `APPDATA` 后用现有 `utf8FromWide()` 转 UTF-8；`APPDATA` 下用 `CreateDirectoryW` 建 `WhaleGirlQBan` 目录，`carePath`/`diaryPath` 全程以 UTF-8 传给 `PetCare`，日志因此也能显示真实 Unicode 路径。② `pet_care.h` 新增 `petCarePath(path) = std::filesystem::u8path(path)`，`writeDiary()`、`load()`、`save()` 共 4 处 `std::ifstream/ofstream` 改用该 `filesystem::path` 打开，让 Win32 收到正确 UTF-16 路径。未改 `wg3d.dll`、模型、设置窗、低打扰/DND、relaunch、表情或照顾数值逻辑；备份 `main.cpp.bak_v3632`（`BFA60454F64C41B4954A33A17A6DAC203D74F43105A4340F6A54930C79DE8EC2`）、`pet_care.h.bak_v3632`（`F7F33C5F7B4D79BE16BA7FEB0B116653C9B853AA11184002C6615AD81DF43631`）。
- **正反实测**：修复后（新壳 `EAF6750B...`）`bug_unicode_care_explicit_cn_final_v3632`、`bug_unicode_care_explicit_unicode_final_v3632`、`bug_unicode_care_appdata_unicode_final_v3632` 均 `PASS=True`，`care_size=268`、`diary_size=188`，日志路径行显示真实 `🐟存档`/`🐟用户`；两个 Unicode 场景第二次启动（`--keep --expect-loaded`）日志均为 `Care: state ... (loaded)`，`state_loaded=True`、`care_size=269`、`PASS=True`（`*_reload_v3632`），证明读回也走通而非只写成功。回归 19 项全 `PASS=True`：`reg_settings_fade_hex_v3632`（v3.5.128）、`reg_settings_fade_trailing_v3632`（v3.5.124）、`reg_settings_fade_precision_v3632`（v3.5.123）、`reg_settings_fade_reject_v3632`（v3.5.122）、`reg_settings_apply_sleep_v3632`（v3.5.119）、`reg_settings_combo_sync_v3632`（v3.5.120）、`reg_settings_model_load_fail_v3632`（v3.5.125）、`reg_settings_model_rollback_v3632`（v3.5.126）、`reg_settings_relaunch_broken_v3632` / `reg_settings_relaunch_valid_v3632`（v3.5.127）、`reg_relaunch_fade_fresh_v3632` / `reg_relaunch_fade_stale_v3632`（v3.5.129）、`reg_model_label_v3632`（v3.5.111）、`reg_unicode_model_inplace_v3632` / `reg_unicode_model_relaunch_v3632`（v3.5.130）、`reg_cn_package_{cn_othercwd,ascii_othercwd,cn_localcwd,cn_envlog}_v3632`（v3.5.131 四模式）。
- **新资产**：壳 `whale3d.exe` `3,822,291 B / EAF6750B07EB85CB109948872FF507C0BC4537DA979993E8982FEBE06F7E9F8D`；`wg3d.dll` 仍 `4,072,644 B / EF7102CF...`；QBan 模型仍 `B8D0FB5E...`；正式包仍只有 `whale_girl_qban.wgm` 一个模型。
- **边界**：只验了照顾状态/日记的显式路径和 `APPDATA` 默认目录，未重测 DND 状态文件（其代码已用 `GetEnvironmentVariableW` + `std::filesystem::path`，本轮未改）、未改 `--shot` 等测试输出路径；`WHALE3D_CARE_FILE` 含 `🐟` 等非 CP936 字符只在临时副本验证，正式包仍默认使用真实 `%APPDATA%`；代码签名仍为未签名；旧 v66/0.97 成人线仅归档。

## 中文安装目录下 `whale3d.log` 不生成、从非 `3d` 工作目录启动时 QBan 模型加载失败（v3.5.131-qban）

把完整 QBan 发布包解压到中文目录（如 `鲸鱼娘测试`）本身可以显示模型，但如果通过快捷方式/启动器以“其他工作目录”启动（Windows 快捷方式默认“起始位置”为空时就会用别处 cwd），`resolveAssetPath()` 的 `fileExists()` 用 `std::ifstream` 按 ANSI 检查 UTF-8 基目录路径会失败，路径退回相对路径 `assets\models\whale_girl_qban.wgm`，随后引擎报 `Cooked load failed`，桌宠无法出现；同时 `initLog()` 对 UTF-8 的模块日志路径调用窄 `std::fopen`，中文目录下 `whale3d.log` 根本不会创建，日志只落在 GUI 启动看不到的 stderr。`WHALE3D_LOG` 指向中文路径时也会把路径按 ANSI 写成乱码。

- **缺陷（实测，v3.5.130 壳 `7637F0CA...`）**：新增 `_probe_cn_package_dir_v3631.py`，把发布包原样复制到中文目录 `_probe_cn_dir_env\鲸鱼娘测试` 与 ASCII 对照 `_probe_ascii_dir_env\whalegirl_test`。基线 `cn_othercwd`（中文目录包、cwd=仓库根，模拟快捷方式起始位置不对）：`log_created=False`、stderr 出现 `Cooked load failed (assets\models\whale_girl_qban.wgm)`、`model_loaded=False`、`PASS=False`；ASCII 对照 `ascii_othercwd` 同 cwd：`log_created=True`、`Model loaded: ...whalegirl_test\3d\assets\models\whale_girl_qban.wgm`、`PASS=True`。`cn_localcwd`（中文目录、cwd=`3d`）：模型能加载但 `log_created=False`（日志只在 stderr）、`PASS=False`。`cn_envlog`（ASCII 包、`WHALE3D_LOG=...\中文日志\运行.log`）：日志文件虽生成但路径行乱码、没有完整模型加载日志，`log_path_utf8_ok=False`、`PASS=False`。
- **修复（只改壳 `hosts/win-shell/main.cpp`）**：① `fileExists()` 改用 `SDL_IOFromFile(p.c_str(), "rb")`（内部按 UTF-8 转 wide Win32 路径），使中文目录的 `base + assets/models/...` 存在性判断可用，不依赖进程 cwd；`resolveAssetPath()` 逻辑不变。② `initLog()` 在 Windows 下直接使用宽路径：新增 `moduleLogPathWide()` 返回 `wchar_t` 日志路径，`WHALE3D_LOG` 用 `_wgetenv(L"WHALE3D_LOG")` 读取，`_wfopen` 以 `L"a"`/`L"w"` 打开，再用 `utf8FromWide()` 生成日志里显示的 UTF-8 路径；非 Windows 保留原 `std::fopen` 分支。未改引擎 `wg3d.dll`（仍 `EF7102CF...`）、模型、设置逻辑或 relaunch 逻辑。备份 `main.cpp.bak_v3631`（`7B17135FF571E7209120D8DE2FD67266EB0F60ED561F8EFB02F80B4D322D8776`）。
- **正反实测**：修复后 `actions/bug_cn_package_cn_othercwd_final_v3631.summary.txt`：中文目录 + cwd 仓库根，`log_created=True`、`log_has_session_header=True`、`model_loaded=True`、`no_cooked_load_failed=True`、`PASS=True`；`actions/bug_cn_package_ascii_othercwd_final_v3631.summary.txt`、`bug_cn_package_cn_localcwd_final_v3631.summary.txt`（中文目录 cwd=`3d` 也写日志）、`bug_cn_package_cn_envlog_final_v3631.summary.txt`（中文 `WHALE3D_LOG` 写入完整日志且路径显示 `中文日志\运行.log`）均 `PASS=True`。回归 v3.5.130 中文模型名 in-place/relaunch、v3.5.128 十六进制拒绝、v3.5.124 尾随字符拒绝、v3.5.123 过渡精度、v3.5.122 过渡拒绝、v3.5.125 损坏模型失败路径、v3.5.126 合法切换后续失败回滚、v3.5.127 relaunch 坏/好模型、v3.5.129 relaunch 空过渡 fresh/stale、v3.5.119 打盹 Apply、v3.5.120 combo 同步、v3.5.111 模型标签共十五项 `PASS=True`。
- **新资产**：壳 `whale3d.exe` `3,817,029 B / 46F451E714443F351769D9614F11EFF8C53C5D360E1E18D6E93261946375AF49`；`wg3d.dll` 仍 `4,072,644 B / EF7102CF...`；QBan 模型仍 `B8D0FB5E...`；正式包仍只有 `whale_girl_qban.wgm` 一个模型。
- **边界**：中文目录测试只在发布包临时副本验证，未改引擎/模型/设置/relaunch；只验了模型加载与日志文件生成，未逐个测试 `content.json` 内容清单或 `--shot` 等测试输出在中文路径下的行为（正式 QBan 包无 `content.json`）；代码签名仍为未签名；旧 v66/0.97 成人线仅归档。

## 中文/非 ASCII 文件名的 `.wgm` 模型在设置窗可见但无法加载（v3.5.130-qban）

模型下拉框用 `FindFirstFileW` 枚举 `assets/models/*.wgm` 并把文件名转成 UTF-8，因此用户把中文名的 `.wgm` 放进模型目录后，设置窗能正常列出并选中它；但按下“应用”后加载失败，状态栏提示组合不支持并退回原模型。原因分两层：引擎 cooked 读取仍用窄路径 `std::fopen(path.c_str(), "rb")`，在中文 Windows（CP936）下把 UTF-8 路径字节当 ANSI 解析，文件打不开；另外壳 `main()` 直接使用 CRT 的 `char** argv`，宽命令行里的中文在进入 `main` 前就被 ANSI 窄化，导致 `WHALE3D_SWITCH=relaunch` 辅助进程转发给新宠的路径变成 `???????.wgm`。

- **缺陷（实测，v3.5.129 壳 `BD7B007B...` + 引擎 DLL `7AC4BC8B...`）**：新增 `_probe_unicode_model_v3630.py`，临时副本 `_probe_unicode_model_env` 里把 `whale_girl_qban.wgm` 原样复制成 `测试模型.wgm` 与 ASCII 对照 `zz_ascii_copy.wgm`。设置窗模型列表为 `鲸鱼娘 Q版 · whale_girl_qban.wgm`、`鲸鱼娘 v1 · zz_ascii_copy.wgm`、`鲸鱼娘 v1 · 测试模型.wgm`，中文文件确实可见。`inplace` 基线选 `测试模型.wgm` 点 Apply：日志 `In-place model load: 测试模型.wgm ok=0 ms=0`，状态 `未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版`，模型下拉退回 `whale_girl_qban.wgm`、`PASS=True`（失败被复现）；同样内容的 ASCII 对照 `zz_ascii_copy.wgm` 为 `ok=1 ms=43` 且 `已应用`。`relaunch` 基线预检 `Relaunch model precheck: 测试模型.wgm ok=0 ms=0`，直接报错并保留旧宠；修复第一部分后预检 `ok=1` 并能重启，但子进程日志 `Cooked load failed (...\???????.wgm)`，新窗口未出现（`child_loaded_target=False`）。
- **修复（两处）**：① 引擎 `src/model.cpp` 新增 `openCookedFile(path, write)`，Windows 下用 `MultiByteToWideChar(CP_UTF8, ...)` 转成 UTF-16 再 `_wfopen`，替换 cooked 读写与纹理 sidecar 的 6 处 `std::fopen`；当前活跃引擎源码与 `build/v168-clean` 构建副本同步修改，用原 `v168-clean` 构建目录增量重编得到新 `wg3d.dll`（其余代码与构建配置不动）。② 壳 `hosts/win-shell/main.cpp` 在进入参数解析前用 `CommandLineToArgvW(GetCommandLineW(), ...)` 重新读取宽命令行并转成 UTF-8 的 `argv`，覆盖直接 CLI 与 `--relaunch` 辅助进程。备份 `main.cpp.bak_v3630`（`353501DF2B2DEFDE2A202EB9F18ED7F6F3EB3CBC6B19F395785A9ACEE7D39AA6`）与 `build/v168-clean/build/wg3d.dll.bak_v3630`（旧 `7AC4BC8B...`）。
- **正反实测**：修复后 `actions/bug_unicode_model_final_v3630.summary.txt`（inplace）：`In-place model load: 测试模型.wgm ok=1 ms=39`、`Settings applied: model=测试模型.wgm model_ok=1 ... ok=1`、状态 `已应用：鲸鱼娘 v1 · idle / open / self`、下拉保留 `鲸鱼娘 v1 · 测试模型.wgm`，五项断言全 `True`、`PASS=True`；`actions/ctrl_ascii_model_final_v3630.summary.txt` 同样 `PASS=True`；`actions/bug_unicode_relaunch_final_v3630.summary.txt`（relaunch）：`Relaunch model precheck: 测试模型.wgm ok=1 ms=41`，新窗口出现且 `child_model_selected=鲸鱼娘 v1 · 测试模型.wgm`，子进程日志 `Model loaded: ...\测试模型.wgm (...)`，五项断言全 `True`、`PASS=True`；`actions/cli_unicode_model_final_v3630.summary.txt`：直接 `--clips assets/models/测试模型.wgm` 日志 `Model loaded: ...\测试模型.wgm`、`Clips (2): idle walk`。回归 v3.5.128 十六进制拒绝、v3.5.124 尾随字符拒绝、v3.5.123 过渡精度、v3.5.122 过渡拒绝、v3.5.125 损坏模型失败路径、v3.5.126 合法切换后续失败回滚、v3.5.127 relaunch 坏/好模型、v3.5.129 relaunch 空过渡 fresh/stale、v3.5.119 打盹 Apply、v3.5.120 combo 同步、v3.5.111 模型标签共十三项 `PASS=True`。
- **新资产**：壳 `whale3d.exe` `3,819,433 B / 7637F0CA04882FB05F7568BDCC3BEE6F23BA007EA66A2BF25CEF4DDD40FD3C72`；`wg3d.dll` `4,072,644 B / EF7102CF074D07801939D9172E2F4B4A18BAA9F5E217952B3362507B35D54692`；QBan 模型仍 `B8D0FB5E...`；正式包仍只有 `whale_girl_qban.wgm` 一个模型。
- **边界**：中文名加载只在发布包临时副本中验证（额外复制 `测试模型.wgm` 与 `zz_ascii_copy.wgm`），正式包未加入额外模型；验证了 in-place、relaunch 与 `--clips`，未测带中文名纹理 sidecar 的独立模型；未改渲染/动画/表情逻辑、未改非 Windows 分支；代码签名仍为未签名；旧 v66/0.97 成人线仅归档。

## `WHALE3D_SWITCH=relaunch` 下清空过渡后切换模型，新宠继承旧宠的 `WHALE3D_CLIP_FADE` 覆盖值（v3.5.129-qban）

`WHALE3D_SWITCH=relaunch` 换模型时，辅助进程等旧宠退出后再启动新宠，新宠通过父进程环境变量继承 `WHALE3D_CLIP` / `WHALE3D_FACE` / `WHALE3D_ANIMATOR` / `WHALE3D_CLIP_FADE`。设置窗“过渡”编辑框被清空时，`applySettings()` 解析为“未指定过渡”（`fadeRequest=kFadeNone`），本意是不覆盖新模型自带的默认过渡；但此前 `useRelaunch` 分支只在 `kFadeSet` 与 `kFadeRestoreDefault` 时写环境变量，`kFadeNone` 时没有清理进程环境里上一次 Apply 留下的 `WHALE3D_CLIP_FADE`。如果用户先在 QBan 上把过渡应用到 `0.50`，再清空编辑框并切到第二模型，旧宠预检并重启后，新宠会继承 `WHALE3D_CLIP_FADE=0.50`，把新模型默认的 `0.18` 秒覆盖成 `0.50` 秒；而全新进程（没有旧环境变量）同样操作得到 `0.18` 秒，两条路径不一致。

- **缺陷（实测，v3.5.128 壳 `8DEE69A7...`）**：新增 `_probe_relaunch_fade_none_v3629.py`（临时副本 `_probe_relaunch_env`，含 6 字节 `zz_broken_test.wgm` 与复制自 QBan 的 `zz_copy_test.wgm`，正式包仍只有 QBan 一个模型；450×660、`WHALE3D_SWITCH=relaunch`、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`，启动前清空 `WHALE3D_CLIP_FADE`）。`fresh` 场景：清空过渡框、选 `zz_copy_test.wgm`、Face=`Smile` 点 Apply，基线新宠 `new_fade=0.18`（对照正常）；`stale` 场景：先把过渡设为 `0.5` 点 Apply（模型不变，日志 `Clip fade: 0.500s (was 0.180s)`，编辑框回显 `0.50`），再清空过渡框、选 `zz_copy_test.wgm`、Face=`Smile` 点 Apply；基线 `actions/bug_relaunch_fade_empty_stale_baseline_v3629.summary.txt`：`pre_fade=0.50`、`old_exited=True`、`new_model=鲸鱼娘 v1 · zz_copy_test.wgm`、`new_face_sel=3`，但 `new_fade=0.50`，子进程日志 `Clip fade: 0.500s (asset default 0.180s)`，`new_fade_is_model_default_018=False`、`PASS=False`。
- **修复**：只改 `hosts/win-shell/shell_ui.cpp` 的 `applySettings()` `useRelaunch` 分支。`fadeRequest` 三种情况都显式处理：`kFadeSet` 写 `formatFadeSeconds(fadeValue)`、`kFadeRestoreDefault` 写 `-1`、新增 `else`（`kFadeNone`，即编辑框为空）调用 `SetEnvironmentVariableW(L"WHALE3D_CLIP_FADE", nullptr)` 删除继承的旧覆盖，并记 `Relaunch fade: inherited override cleared (empty edit)`；随后才调用 `restartWithModel()`。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h`、`0x` 十六进制拒绝逻辑或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3629`（`47CA78048ECCA8D8EB635663D422DE54501012F9184258E5ECC241ABE090DB80`）。
- **正反实测**：修复后 `actions/bug_relaunch_fade_empty_fresh_final_v3629.summary.txt`：`new_fade=0.18`、八项断言全 `True`、`PASS=True`；`actions/bug_relaunch_fade_empty_stale_final_v3629.summary.txt`：先 `Clip fade: 0.500s (was 0.180s)` 再切模型，日志出现 `Relaunch fade: inherited override cleared (empty edit)`，子进程无 `Clip fade: 0.500s (asset default ...)`，`new_fade=0.18`、`new_model=鲸鱼娘 v1 · zz_copy_test.wgm`、`new_face_sel=3`，八项断言全 `True`、`PASS=True`。回归 v3.5.128 十六进制拒绝、v3.5.124 尾随字符拒绝、v3.5.123 过渡精度、v3.5.122 过渡拒绝/失败 Apply、v3.5.125 损坏模型失败路径、v3.5.126 合法切换后续失败回滚、v3.5.127 relaunch 坏模型保留旧宠与合法重启过渡精度、v3.5.119 打盹 Apply、v3.5.120 同时改动画+表情、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,812,883 B / BD7B007B16FB23901C8D296F805AC81C40DAEBF4D1F3B6A4F4B77938AD3F5FF3`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`；正式发布包仍只含 `whale_girl_qban.wgm` 一个模型。
- **边界**：双模型/坏模型只在发布包临时副本中验证（额外 6 字节 `zz_broken_test.wgm` 与复制自 QBan 的 `zz_copy_test.wgm`），正式包未加入额外模型；用 `CB_SETCURSEL` 模拟下拉、`WM_SETTEXT` 写过渡、`BM_CLICK` 点“应用”，未用真实鼠标/键盘输入；只验 450×660；本版只修 relaunch 路径的空过渡继承，未改非 relaunch 路径、未测其它环境变量组合、非 ASCII 模型文件名、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗过渡输入接受十六进制浮点（如 `0x1p0` 被当成 1 秒、`-0x1p-1` 反而触发恢复默认）（v3.5.128-qban）

设置窗“过渡”编辑框走 `std::wcstod()` 解析，v3.5.124 只补了“整串必须被消费 + 结果有限”，但 C 运行库的 `wcstod()` 同时接受 C99 十六进制浮点字面量。用户按界面提示输入十进制秒数（`秒（0–2）`）时，输入 `0x1p0` 会被当成 `1.0` 秒直接应用，`0x1.8p0` 被当成 `1.5` 秒，`-0x1p-1` 解析成 `-0.5` 后反而走进“负数恢复默认过渡”分支，` 0X1P0 `（前后空格、大写）也照常应用。这些都不是界面承诺的十进制输入，却会静默改变交叉淡入长度，或者让本应报无效的值触发恢复默认。

- **缺陷（实测，v3.5.127 壳 `84CC481A...`）**：新增 `_probe_settings_fade_hex_v3628.py`（450×660、`WHALE3D_MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`，通过 `WM_SETTEXT` 写过渡框、`BM_CLICK` 点“应用”、`WM_GETTEXT` 读回过渡框与状态行）。基线 `actions/bug_fade_hex_baseline_v3628.summary.txt`：初始 `a_fade=0.18`；输入 `0x1p0` 后 `b_fade=1.00`、日志 `Clip fade: 1.000s (was 0.180s)`；输入 `0x1.8p0` 后 `c_fade=1.50`、日志 `Clip fade: 1.500s (was 1.000s)`；输入 `-0x1p-1` 后 `d_fade=0.18`、日志 `Clip fade: restored asset default 0.180s`（本应报无效）；输入 ` 0X1P0 ` 后 `e_fade=1.00`、日志 `Clip fade: 1.000s (was 0.180s)`；后续有效十进制 `0.25`/`1e-1`/` 0.5 ` 正常应用，`1,5` 被拒绝；四项十六进制断言均为 `False`、`PASS=False`。状态行在这些输入后仍显示“已应用”，因为过渡被拒不算整次 Apply 失败（既有行为）。
- **修复**：只改 `hosts/win-shell/shell_ui.cpp`。在 `formatFadeSeconds()` 旁新增 `hasHexFloatPrefix()`：跳过前导空白与可选 `+/-` 后检查 `0x`/`0X` 前缀；`applySettings()` 在调用 `wcstod()` 前先检测，命中则不再调用 `wcstod()` 且强制 `consumesWholeText=false`，走原有 `Clip fade: '<原输入>' is not a number; keeping <当前>s` 日志与保留原值路径，不新增分支、不改范围校验和其他合法十进制（含 `1e-1`、前后空白、负数恢复默认）行为。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3628`（`7CEA8F6D406795DDEC09B2C357D8BB22F5B7F9880E086BC64026E806CA85C397`）。
- **正反实测**：修复后 `actions/bug_fade_hex_final_v3628.summary.txt`：`0x1p0`、`0x1.8p0`、`-0x1p-1`、` 0X1P0 ` 四次均保留 `0.18`，各自只新增 `Clip fade: '<输入>' is not a number; keeping 0.180s` 日志、没有新的 `Clip fade: ... (was ...)` 或 `restored asset default` 变更日志；随后 `0.25` 应用为 `0.25`（`0.250s (was 0.180s)`）、`1e-1` 应用为 `0.10`（`0.100s (was 0.250s)`）、` 0.5 ` 应用为 `0.50`（`0.500s (was 0.100s)`）、`1,5` 仍被拒绝并保留 `0.50`；十项断言全 `True`、`PASS=True`。回归 v3.5.124 过渡尾随字符拒绝、v3.5.123 过渡小数精度、v3.5.122 过渡拒绝/失败 Apply、v3.5.125 损坏模型失败路径、v3.5.126 合法切换后续失败回滚、v3.5.127 relaunch 坏模型保留旧宠与合法重启过渡精度、v3.5.119 打盹 Apply、v3.5.120 同时改动画+表情、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,812,883 B / 8DEE69A7895E1918CDFCE9BAFD151BCBE0EEBD5840ED0C85CE2C68AA412009DB`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`；正式发布包仍只含 `whale_girl_qban.wgm` 一个模型。
- **边界**：用 `WM_SETTEXT` 写过渡框、`BM_CLICK` 点“应用”，未用真实键盘输入；只验 450×660；非法过渡不会让整次 Apply 失败，所以状态行仍显示“已应用”（既有设计，本版未改）；未测其它 locale 的小数分隔符行为；未测非 ASCII 模型文件名；代码签名仍未处理；旧 v66/0.97 成人线仅归档。

## `WHALE3D_SWITCH=relaunch` 下选中损坏模型会先关掉旧宠、新进程加载失败后无宠物可用，且合法切换的过渡小数被截断（v3.5.127-qban）

`WHALE3D_SWITCH=relaunch` 是设置窗换模型时的可选重启路径：Apply 时先设置 `WHALE3D_CLIP` / `WHALE3D_FACE` / `WHALE3D_ANIMATOR` / `WHALE3D_CLIP_FADE` 环境变量，`restartWithModel()` 启动一个 `--relaunch <旧PID> <新模型>` 辅助进程，辅助进程等旧宠物退出后再用新模型启动新宠物，旧进程收到 `WM_CLOSE` 退出。此前该路径不校验新模型就直接重启：选中损坏/不兼容 `.wgm` 时旧宠被关闭，新进程加载失败退出，用户桌面上没有任何宠物窗口，也没有“未应用”提示；同时 `WHALE3D_CLIP_FADE` 用 `%.3f` 传值，合法切到第二模型时输入的 `0.1234` 秒被截成 `0.123` 秒。

- **缺陷（实测，v3.5.126 壳 `51CC9502...`）**：在发布包临时拷贝 `_probe_relaunch_env` 中额外放一个 6 字节损坏文件 `zz_broken_test.wgm` 与复制自 QBan 的合法第二模型 `zz_copy_test.wgm`（正式包仍只有 QBan 一个模型），新增 `_probe_settings_relaunch_v3627.py`（450×660、`WHALE3D_SWITCH=relaunch`、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；broken 场景选 `zz_broken_test.wgm`、Face=`Smile`、过渡 `0.5` 点 Apply；valid 场景选 `zz_copy_test.wgm`、Face=`Smile`、过渡 `0.1234` 点 Apply，等旧进程退出后找新窗口再开设置窗读状态）。基线 `actions/bug_relaunch_broken_baseline_v3627.summary.txt`：`old_exited=True after_s=0.28`，日志有 `Restart helper requested for model: ...zz_broken_test.wgm` 与子进程 `Cooked load failed (...zz_broken_test.wgm): load failed`，旧宠已退出且旧设置窗已不存在，九项断言全 `False`、`PASS=False`；valid 基线 `actions/explore_relaunch_valid_baseline_v3627.summary.txt`：旧进程退出、新窗口出现、新模型 `zz_copy_test.wgm`、Face=`Smile`，但 `new_fade=0.123`（输入 `0.1234` 被 `%.3f` 截断），子进程日志 `Clip fade: 0.123s (asset default 0.180s)`。
- **修复**：只改 `shell_ui.cpp` 的 `applySettings()`。`useRelaunch` 分支在调用 `restartWithModel()` 前先 `model_->loadCookedAsset(newModelPath)` 预检并记录 `Relaunch model precheck: <file> ok=<0|1> ms=<ms>`：预检失败则置 `requestedModelFailed=true`，按原有失败路径回退 `loadCookedAsset(oldModelPath)`、不启动辅助进程、不关闭设置窗，整次 Apply 走“未应用…已保留”并同步下拉；预检成功才设置环境变量并重启（辅助进程启动失败则原地继续应用新模型）。同时 `WHALE3D_CLIP_FADE` 改用 `formatFadeSeconds()` 传值（`%.6f` 裁尾零），不再用 `%.3f` 截断；Apply 成功后写回环境变量也改为同函数。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3627`（`9AA5499F4327591E30488B3BAEBB00E338414C911845259C054B4508DAED2DCF`）。
- **正反实测**：修复后 `actions/bug_relaunch_broken_final_v3627.summary.txt`：`old_exited=False after_s=3.31`、`kept_open=True`、`kept_model=鲸鱼娘 Q版 · whale_girl_qban.wgm`、`kept_fade=0.18`、`kept_status=未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版 · idle / open`、`new_window=None`；日志 `Relaunch model precheck: zz_broken_test.wgm ok=0 ms=1`、`Model '...zz_broken_test.wgm' failed: ...; restoring assets\models\whale_girl_qban.wgm`、`Settings applied: model=whale_girl_qban.wgm model_ok=1 clip=idle face=open animator=self ok=0`，无 `Restart helper requested`；九项断言全 `True`、`PASS=True`。`actions/bug_relaunch_valid_final_v3627.summary.txt`：`old_exited=True after_s=0.38`、`new_window=(..., '鲸鱼娘', ...)`、`new_model=鲸鱼娘 v1 · zz_copy_test.wgm`、`new_face_sel=3`、`new_fade=0.1234`、`new_status=当前：鲸鱼娘 v1 · idle / smile / self　35488 三角形 / 28 关节`；日志 `Relaunch model precheck: zz_copy_test.wgm ok=1 ms=31`、`Restart helper requested for model: ...zz_copy_test.wgm`、子进程 `Model loaded: ...zz_copy_test.wgm (...)`；九项断言全 `True`、`PASS=True`。回归 v3.5.126 合法切换后续失败回滚、v3.5.125 损坏模型失败路径、v3.5.124 过渡严格数字、v3.5.123 小数精度、v3.5.122 过渡拒绝/失败 Apply、v3.5.121 采样器失败恢复、v3.5.120 同时改动画+表情、v3.5.119 打盹 Apply 状态行、v3.5.117 状态行、v3.5.118 TaskbarCreated 提示、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,812,371 B / 84CC481AF36955647169C4394B6A007363DB66930F234107FFCD6FFE575E2B2D`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`；正式发布包仍只含 `whale_girl_qban.wgm` 一个模型。
- **边界**：双模型/坏模型只在发布包临时副本中验证（额外 6 字节 `zz_broken_test.wgm` 与复制自 QBan 的 `zz_copy_test.wgm`），正式包未添加任何额外模型文件；用 `CB_SETCURSEL` 模拟下拉、`WM_SETTEXT` 写过渡、`BM_CLICK` 触发“应用”，未用真实鼠标/键盘输入；只验 450×660；重启路径验证了预检失败保留旧进程、预检成功后重启与过渡精度，但未测辅助进程启动成功而子进程在预检与启动之间遇到文件被删/被替换的竞态、模型加载中崩溃/超时、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 合法切换模型后若后续步骤失败，模型已切走但状态报“未应用”、旧表情/过渡丢失（v3.5.126-qban）

设置窗允许在 `3d/assets/models/*.wgm` 之间切换模型。如果选中的新模型本身合法、`loadCookedAsset()` 成功，但同一次 Apply 的后续步骤失败（例如新模型不支持所选的采样器 `ozz`，或后续 clip/face 设置被拒），`applySettings()` 会在模型已经原地换成新文件之后才把 `ok` 置为 `false`。结果出现“半生效”：模型实际已经切到新文件并套用了新模型的默认状态，状态行却写 `未应用：所选模型/采样器不支持该组合，已保留 …`，旧的 Face=`Smile`、过渡 `0.132` 丢失为新模型默认的 `auto` / `0.18`，模型下拉也停在新模型上；而 Face 下拉因为 `facePref_` 未变仍显示 `Smile`，界面内部与真实状态分叉。

- **缺陷（实测，v3.5.125 壳 `B56B487E...`）**：在发布包临时拷贝 `_probe_second_model_env` 中额外放一个复制自 QBan 的合法第二模型 `zz_copy_test.wgm`（正式包仍只有 QBan 一个模型），新增 `_probe_settings_model_rollback_v3626.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；开设置窗：A 在 QBan 上设 Face=`Smile`、过渡 `0.132` 点 Apply 建立非默认旧状态；B 选 `zz_copy_test.wgm`、Animator=`ozz`（index 0）、Face=`Blink`、过渡 `0.5` 点 Apply；C 在弹回后的对话框上改 Face=`Blink`、过渡 `0.25` 点 Apply；D 选 `zz_copy_test.wgm`、Face=`Smile`、过渡 `0.132` 点 Apply 验证合法切换仍可用；读 `IDC_SET_STATUS`、模型/表情/采样器下拉、`IDC_SET_FADE` 与日志）。基线 `actions/bug_settings_model_rollback_baseline_v3626.summary.txt`：`model_items=2 copy_idx=1`；A `a_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`a_face=3`、`a_fade=0.132`；B `b_status=未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 v1 · idle / auto`、`b_model=鲸鱼娘 v1 · zz_copy_test.wgm`、`b_face=3`、`b_fade=0.18`；C `c_status=已应用：鲸鱼娘 v1 · idle / blink / self`、`c_model=zz_copy_test.wgm`、`c_fade=0.25`；日志 `In-place model load: zz_copy_test.wgm ok=1 ms=35`、`Settings applied: model=zz_copy_test.wgm model_ok=1 clip=idle face=auto animator=self ok=0`，无 `Model rollback`；断言 `b_reports_not_applied_old_model`、`b_model_rolled_back_to_qban`、`b_preserves_old_fade_0132`、`b_no_fade_change_logged`、`b_rollback_logged`、`c_apply_on_rolled_back_dialog_succeeds` 均 `False`、`PASS=False`。
- **修复**：只改 `shell_ui.cpp` 的 `applySettings()`。在加载新模型前捕获旧模型的 `oldClipName` / `oldFaceName` / `oldAnimatorName` / `oldFadeSeconds`，并加 `switchedToNewModel` 标记；新模型 `loadCookedAsset()` 成功后置位。若后续 animator/clip/face 任一步让 `ok` 变成 `false` 且 `switchedToNewModel` 为真，则在写状态行前调用 `loadCookedAsset(oldModelPath)` 回滚旧模型，成功后恢复旧 clip、face（沿用 `applyFaceModeWithBlinkHold`）、animator（`setAnimator`）和过渡秒数，并记 `Model rollback:` / `Model rollback ok: ... clip=... face=... animator=... fade=...` 日志；回滚失败记 `Model rollback failed: ...`。`ok` 保持 `false`，后续失败状态行、`syncSettingsCombos()` 和 `IDC_SET_FADE` 写回会展示回滚后的真实模型/旧状态。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3626`（`94F92975B2D1EBC6643E232AD317A5C84A2D358035988875431E8B0C808849C4`）。
- **正反实测**：修复后 `actions/bug_settings_model_rollback_final_v3626.summary.txt`：B `b_status=未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版 · idle / smile`、`b_model=鲸鱼娘 Q版 · whale_girl_qban.wgm`、`b_face=3`、`b_anim=1`、`b_fade=0.132`；日志 `In-place model load: zz_copy_test.wgm ok=1 ms=33`、`Model rollback: restoring assets\models\whale_girl_qban.wgm after failed Apply`、`Model rollback ok: whale_girl_qban.wgm clip=idle face=smile animator=self fade=0.132s`、`Settings applied: model=whale_girl_qban.wgm model_ok=1 clip=idle face=smile animator=self ok=0`，B 步区间内无任何 `Clip fade` 改值日志；C 在已回滚对话框上改 Face=`Blink`、过渡 `0.25` 成功：`c_status=已应用：鲸鱼娘 Q版 · idle / blink / self`、`c_model=鲸鱼娘 Q版 · whale_girl_qban.wgm`、`c_fade=0.25`；D 合法切到第二模型成功：`d_status=已应用：鲸鱼娘 v1 · idle / smile / self`、`d_model=鲸鱼娘 v1 · zz_copy_test.wgm`、`d_fade=0.132`；十项断言全 `True`、`PASS=True`。回归 v3.5.125 损坏模型失败路径、v3.5.124 过渡严格数字、v3.5.123 小数精度、v3.5.122 过渡拒绝/失败 Apply、v3.5.121 采样器失败恢复、v3.5.120 同时改动画+表情、v3.5.119 打盹 Apply 状态行、v3.5.117 状态行、v3.5.118 TaskbarCreated 提示、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,812,883 B / 51CC950285A2075F61E1612CEA2A0B60C668898B68A8CE67DDA3CC339D889C23`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`；正式发布包仍只含 `whale_girl_qban.wgm` 一个模型。
- **边界**：双模型探针用发布包临时副本 + 复制自 QBan 的合法 `zz_copy_test.wgm`，正式包未添加任何额外模型文件；用 `CB_SETCURSEL` 模拟下拉选择、`WM_SETTEXT` 写过渡、`BM_CLICK` 触发“应用”，未用真实鼠标/键盘输入；只验 450×660；本轮只覆盖原地加载路径，未测 `WHALE3D_SWITCH=relaunch` 路径、模型加载中崩溃/超时、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗选中损坏模型加载失败仍报“已应用”，且模型下拉卡在坏文件反复重试（v3.5.125-qban）

设置窗的模型下拉会枚举 `3d/assets/models/*.wgm`，用户可以放入自己的模型文件。如果选中的 `.wgm` 损坏或格式不兼容，`applySettings()` 会按设计回退重新加载旧模型，但回退成功后 `modelOk` 又被置回 `true`：于是同一次“应用”继续把 Face、过渡等设置套到旧模型上，状态行还显示 `已应用：鲸鱼娘 Q版 · idle / smile / self`，模型下拉仍停在坏文件上；之后每次“应用”都会再次尝试加载坏文件、再次失败、再次显示“已应用”，用户看不到“模型没换成”的真相，下拉框也回不到真正在用的模型。

- **缺陷（实测，v3.5.124 壳 `354B9ACE...`）**：在发布包临时拷贝中额外放入一个 21 字节的损坏文件 `zz_broken_test.wgm`（不改正式包，正式包仍只有 QBan 一个模型），新增 `_probe_settings_model_load_fail_v3625.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；开设置窗：A 读初始模型/表情/过渡/状态；B 选 `zz_broken_test.wgm`、Face=`Smile`、过渡 `0.5` 点 Apply；C 不动模型下拉，只改 Face=`Smile`、过渡 `0.5` 再点 Apply；读 `IDC_SET_STATUS`、模型/表情下拉选中文本、`IDC_SET_FADE`、日志）。基线 `actions/bug_settings_model_load_fail_baseline_v3625.summary.txt`：初始 `a_model=鲸鱼娘 Q版 · whale_girl_qban.wgm`、`a_face=1`、`a_fade=0.18`；B `b_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`b_model=鲸鱼娘 v1 · zz_broken_test.wgm`、`b_face=3`、`b_fade=0.50`、`b_fade_changes=['Clip fade: 0.500s (was 0.180s)']`，日志有 `In-place model load: zz_broken_test.wgm ok=0`、`Model '...zz_broken_test.wgm' failed: ...; restoring ...whale_girl_qban.wgm`、`Settings applied: model=whale_girl_qban.wgm model_ok=1 clip=idle face=smile animator=self ok=1`；C 再次出现 `In-place model load: zz_broken_test.wgm ok=0` 与 `Clip fade: 0.500s (was 0.500s)`，`c_model` 仍是坏文件；七项断言全 `False`、`PASS=False`。
- **修复**：只改 `shell_ui.cpp`。在 `applySettings()` 新增 `requestedModelFailed`，请求的模型加载失败即置 `true`（即使旧模型回退成功也保留），把 `ok` 改为 `modelOk && !requestedModelFailed`，使整次 Apply 走“未应用…已保留”路径，不再改动过渡/动画/表情；`syncSettingsCombos()` 末尾新增把 `IDC_SET_MODEL` 同步回当前 `model_->sourcePath()` 对应行的逻辑（按 `fileNameOf` 在 `modelChoices_` 中查找），失败后下拉自动弹回真正在用的模型，后续 Apply 不再重试坏文件。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3625`（`000E723D9E2234F99E657E8BFE01167D23E77D3AD3190D54C80EEAC8F934D109`）。
- **正反实测**：修复后 `actions/bug_settings_model_load_fail_final_v3625.summary.txt`：B `b_status=未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版 · idle / open`、`b_model=鲸鱼娘 Q版 · whale_girl_qban.wgm`、`b_face=1`、`b_fade=0.18`、`b_fade_changes=[]`，日志 `Model '...zz_broken_test.wgm' failed: ...; restoring ...` 与 `Settings applied: model=whale_girl_qban.wgm model_ok=1 clip=idle face=open animator=self ok=0`；C 在模型下拉已弹回 QBan 后只改 Face=`Smile`、过渡 `0.5` 点 Apply，`c_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`c_model=鲸鱼娘 Q版 · whale_girl_qban.wgm`、`c_face=3`、`c_fade=0.50`，全程只有一次 `In-place model load: zz_broken_test.wgm`（不再重复重试）与一次 `Clip fade: 0.500s (was 0.180s)`；七项断言全 `True`、`PASS=True`。回归 v3.5.124 过渡严格数字、v3.5.123 小数精度、v3.5.122 过渡拒绝/失败 Apply、v3.5.121 采样器失败恢复、v3.5.120 同时改动画+表情、v3.5.119 打盹 Apply 状态行、v3.5.117 状态行、v3.5.118 TaskbarCreated 提示、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,810,799 B / B56B487EE6EC57010654BCCA205F37D2C7421BB320A51E6ECB5B035414CF4803`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`；正式发布包仍只含 `whale_girl_qban.wgm` 一个模型。
- **边界**：损坏模型探针用发布包的临时副本 + 额外坏文件验证（`zz_broken_test.wgm` 21 字节），正式包未添加任何坏文件；用 `CB_SETCURSEL` 模拟下拉选择、`WM_SETTEXT` 写过渡、`BM_CLICK` 触发“应用”，未用真实鼠标/键盘输入；只验 450×660；未测合法双模型切换（`WHALE3D_SWITCH=relaunch` 路径）、模型加载中崩溃/超时、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗过渡输入只解析数字前缀，`0.5s` / `1,5` 被静默当成 0.5 / 1.0 应用（v3.5.124-qban）

设置窗过渡解析用的是 `std::wcstod()`，但只检查了“有没有读到一个数”，没检查尾部是否还有字符。于是 `0.5abc`、`0.5s` 会被解析成 `0.5` 并真的应用，`1,5`（中文用户常见的逗号小数写法）会被解析成 `1.0` 并真的应用，而用户本意更可能是 `0.5` 秒或 `1.5` 秒；状态行仍显示 `已应用`，日志记录 `Clip fade: 0.500s (was 0.180s)` / `Clip fade: 1.000s (was 0.500s)`，编辑框随后被写回 `0.50` / `1.00`，把非法输入伪装成了合法结果。语义上与既有“非数字输入拒绝并保留原值”不一致。

- **缺陷（实测，v3.5.123 壳 `C40AA6C2...`）**：新增 `_probe_settings_fade_trailing_v3624.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；开设置窗：A 读初始过渡 `0.18`；B 填 `0.5abc` 点 Apply；C 填 `0.5s` 点 Apply；D 填 `1,5` 点 Apply；E 填 ` 0.5 ` 点 Apply（合法，前后空白应仍接受）；F 填 `0.25` 点 Apply（合法）；G 填 `0.25xyz` 点 Apply；每步读 `IDC_SET_STATUS`、`IDC_SET_FADE` 与日志 `Clip fade:`）。基线 `actions/bug_settings_fade_trailing_baseline_v3624.summary.txt`：`a_fade=0.18`；B `b_fade=0.50`、日志 `Clip fade: 0.500s (was 0.180s)`；C `c_fade=0.50`、日志再追加 `Clip fade: 0.500s (was 0.500s)`；D `d_fade=1.00`、日志追加 `Clip fade: 1.000s (was 0.500s)`；E `e_fade=0.50`；F `f_fade=0.25`；G `g_fade=0.25`、日志再追加 `Clip fade: 0.250s (was 0.250s)`；`trailing_alpha_rejected/trailing_sec_suffix_rejected/comma_decimal_rejected/trailing_after_valid_keeps_025` 均 `False`、`PASS=False`。
- **修复**：只改 `shell_ui.cpp`。过渡解析在 `wcstod` 后跳过尾部空白，要求 `*end == L'\0'`（整段内容必须是一个完整数字），并加 `std::isfinite(parsed)`；不满足时沿用原有 `'%ls' is not a number; keeping %.3fs` 日志并保留当前过渡，不产生 `FadeRequest`。新增 `#include <cmath>`。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3624`（`CC96F5274CC73C4D59E7E94B09086D2D6216693FCE70F1C4A1B7556B92EF6275`）。
- **正反实测**：修复后 `actions/bug_settings_fade_trailing_final_v3624.summary.txt`：`a_fade=0.18`；B `b_fade=0.18`、日志 `Clip fade: '0.5abc' is not a number; keeping 0.180s`；C `c_fade=0.18`、日志 `Clip fade: '0.5s' is not a number; keeping 0.180s`；D `d_fade=0.18`、日志 `Clip fade: '1,5' is not a number; keeping 0.180s`；E `e_fade=0.50`、日志 `Clip fade: 0.500s (was 0.180s)`；F `f_fade=0.25`、日志 `Clip fade: 0.250s (was 0.500s)`；G `g_fade=0.25`、日志 `Clip fade: '0.25xyz' is not a number; keeping 0.250s`、无新的改值日志；八项断言全 `True`、`PASS=True`。回归 v3.5.123 小数精度（`actions/reg_settings_fade_precision_v3624.summary.txt`）、v3.5.122 过渡拒绝/失败 Apply、v3.5.121 采样器失败恢复、v3.5.120 同时改动画+表情、v3.5.119 打盹 Apply 状态行、v3.5.117 状态行、v3.5.118 TaskbarCreated 提示、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,810,799 B / 354B9ACEB1E601C54478602D25F35EB654900B4CD47005A05149DE50BC394522`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮用 `WM_SETTEXT` 写过渡编辑框、`BM_CLICK` 触发“应用”，未用真实鼠标/键盘输入；只验 450×660、QBan 单模型；未测科学计数法（`1e0` 按完整数字仍合法）、十六进制浮点（`0x1p0` 仍被 `wcstod` 接受）、`nan`/`inf`（非有限值现统一走“not a number”并保留原值）、`--relaunch` 换模型路径叠加过渡、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗过渡小数被 `%.2f` 截断，原样再“应用”会静默改值（v3.5.123-qban）

v3.5.122 让设置窗把过渡编辑框写回“实际生效值”，但写回格式仍是 `%.2f`，只能显示两位小数。输入合法的三位小数 `0.123` 点“应用”后，真实过渡确实变成 `0.123s`，编辑框却被写成 `0.12`；此时不动任何控件再点一次“应用”，程序会按编辑框里的 `0.12` 提交，把真实过渡从 `0.123` 静默改成 `0.120`；关闭重开设置窗也只显示 `0.12`，再“应用”又提交 `0.120`。用户看到的值和真实值不一致，且“只是再确认一下”会改掉自己的设置。

- **缺陷（实测，v3.5.122 壳 `9E680FAF...`）**：新增 `_probe_settings_fade_precision_v3623.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；开设置窗：A 读初始过渡；B 填 `0.123` 点 Apply；C 不动控件再点 Apply；D 关闭重开设置窗读过渡后再点 Apply；每步读 `IDC_SET_STATUS`、`IDC_SET_FADE` 并统计日志 `Clip fade:`）。基线 `actions/bug_settings_fade_precision_baseline_v3623.summary.txt`：`a_fade=0.18`；`b_fade=0.12`、`b_logs=['Clip fade: 0.123s (was 0.180s)']`；`c_fade=0.12`、`c_logs` 追加 `Clip fade: 0.120s (was 0.123s)`；`reopen_fade=0.12`；`d_fade=0.12`、`d_logs` 追加 `Clip fade: 0.120s (was 0.120s)`；`b_edit_keeps_0123/second_apply_keeps_0123/reopen_fade_0123/reopen_apply_keeps_0123` 均 `False`、`PASS=False`。
- **修复**：只改 `shell_ui.cpp`。匿名命名空间新增 `formatFadeSeconds(float)`：用 `%.6f` 格式化后裁剪末尾多余的 0，但**至少保留两位小数**（`0.18` → `0.18`、`0.5` → `0.50`、`0` → `0.00`、`2` → `2.00`，保持旧界面观感与 v3.5.122 探针断言兼容；`0.123` → `0.123`、`0.123456` → `0.123456`），把 `buildSettingsControls()` 初始化 `IDC_SET_FADE` 与 `applySettings()` 末尾写回 `IDC_SET_FADE` 两处 `%.2f` 都换成该 helper。引擎 `Model::setClipFadeSeconds` 内部按毫秒浮点存储（`clamp(seconds,0,2)*1000.0f`），6 位小数足以覆盖 8 字符输入上限内的往返。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3623`（`05B6ACF02996B35D04F587DFCA50D0511FFA73C0C1F84CC88BAE2E85DE95C1AF`）。
- **正反实测**：修复后 `actions/bug_settings_fade_precision_final_v3623.summary.txt`：`a_fade=0.18`；B `b_fade=0.123`、日志一次 `Clip fade: 0.123s (was 0.180s)`；C 不动控件再 Apply `c_fade=0.123`、日志追加 `Clip fade: 0.123s (was 0.123s)`（值不再漂移）；重开 `reopen_fade=0.123`；D 重开后原样 Apply `d_fade=0.123`、日志追加 `Clip fade: 0.123s (was 0.123s)`；八项断言全 `True`、`PASS=True`。回归 v3.5.122 过渡拒绝/失败 Apply（`actions/reg_settings_fade_reject_v3623.summary.txt`，其中重开后有效 `0.5` 仍显示 `0.50`）、v3.5.121 采样器失败恢复、v3.5.120 同时改动画+表情、v3.5.119 打盹 Apply 状态行、v3.5.117 状态行、v3.5.118 TaskbarCreated 提示、v3.5.111 模型标签/已应用确认均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,810,622 B / C40AA6C252F8B025A1A821FAF0E83209B2D535C11C1B226D88EA3CF8F1907BB3`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮用 `WM_SETTEXT` 写过渡编辑框、`BM_CLICK` 触发“应用”、`CB_SETCURSEL` 模拟下拉选择，未用真实鼠标/键盘输入；只验 450×660、QBan 单模型；未测 7 位及以上小数（编辑框限 8 字符，实际不可达）、科学计数法、`--relaunch` 换模型路径叠加过渡、多显示器/其它 DPI、代码签名、真实时间轴观察三位小数过渡手感；旧 v66/0.97 成人线仅归档。

## 设置窗过渡输入被拒或“应用”失败后仍显示/生效（v3.5.122-qban）

设置窗的“过渡”编辑框有两个不给用户真相的问题：一是输入超范围/非数字/负数后点“应用”，真实过渡值仍是 `0.18`，编辑框却继续显示 `5` / `abc` / `-1`，状态行还写 `已应用`；二是 `applySettings()` 在检查模型加载与采样器切换**之前**就执行了过渡段，所以同时选 `0.5` 和 QBan 不支持的 `ozz` 点“应用”时，状态行明确写 `未应用：…已保留 鲸鱼娘 Q版 · idle / open`，真实过渡值却已从 `0.18` 改成 `0.50`（关闭重开设置窗显示 `0.50`，日志也有 `Clip fade: 0.500s (was 0.180s)`），与“未应用/已保留”矛盾。

- **缺陷（实测，v3.5.121 壳 `1B9BF86D...`）**：新增 `_probe_settings_fade_reject_v3622.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；开设置窗依次：A 读初始过渡；B 填 `5` 点 Apply；C 填 `abc` 点 Apply；D 填 `-1` 点 Apply；E 填 `0.5` 并把采样器选成 `ozz` 点 Apply；关闭再重开设置窗读过渡框；F 重开后填 `0.5` 点 Apply；每步读 `IDC_SET_STATUS`、`IDC_SET_FADE`、`IDC_SET_ANIMATOR` 与日志 `Clip fade:`）。基线 `actions/bug_settings_fade_reject_baseline_v3622.summary.txt`：`a_fade=0.18`；`b_fade=5`、`c_fade=abc`、`d_fade=-1`，三次状态行均为 `已应用：鲸鱼娘 Q版 · idle / open / self`；E `e_status=未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版 · idle / open` 但 `e_fade=0.5`，`e_fade_logs` 含 `Clip fade: 0.500s (was 0.180s)`；重开 `reopen_fade=0.50`、`reopen_anim=1`；F `f_fade=0.5`；`out_of_range_edit_normalized_018/invalid_edit_normalized_018/negative_restore_edit_normalized_018/rejected_apply_keeps_fade_edit_018/rejected_apply_leaves_018_and_no_050_log/reopen_after_reject_shows_018/valid_apply_succeeds` 均 `False`、`PASS=False`。
- **修复**：只改 `shell_ui.cpp`。把过渡从“边解析边写入”改为：先只解析成请求（`kFadeNone` / `kFadeSet` / `kFadeRestoreDefault`，非法/超范围只记日志、不产生请求）；若是 `--relaunch` 换模型路径，则在重启前把请求写入 `WHALE3D_CLIP_FADE`（有效值写数值，负数写 `-1.000`）；在模型加载和 `setAnimator` 都成功（`ok`）后才真正执行过渡写入、记录 `Clip fade:` 日志并导出环境变量；`applySettings()` 末尾在 `syncSettingsCombos()` 之后把 `IDC_SET_FADE` 文本写回实际生效值 `%.2f`，使被拒/非数字/超范围/负数的输入以及失败 Apply 提议的过渡不会留在编辑框里冒充已生效。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3622`（`5542A62CAFFDF46BBBB4AF3446199BF7FBA9438C4EA3B4063A96A7180A7BDB4A`）。
- **正反实测**：修复后 `actions/bug_settings_fade_reject_final_v3622.summary.txt`：`a_fade=0.18`；B/C/D 后 `b_fade=c_fade=d_fade=0.18`；E `e_status=未应用：…已保留 鲸鱼娘 Q版 · idle / open`、`e_fade=0.18`、`e_fade_logs` 不含任何 `0.500s`；重开 `reopen_fade=0.18`、`reopen_anim=1`；F `f_status=已应用：鲸鱼娘 Q版 · idle / open / self`、`f_fade=0.50`、日志出现一次 `Clip fade: 0.500s (was 0.180s)`；十项断言全 `True`、`PASS=True`。回归 v3.5.121 采样器失败恢复（`actions/reg_settings_failed_animator_v3622.summary.txt`）、v3.5.120 同时改动画+表情（`actions/reg_settings_combo_sync_v3622.summary.txt`）、v3.5.119 打盹 Apply 状态行（`actions/reg_settings_apply_sleep_v3622.summary.txt`）、v3.5.117 状态行（`actions/reg_settings_status_sleep_v3622.summary.txt`）、v3.5.118 TaskbarCreated 提示（`actions/reg_taskbar_created_tooltip_v3622.summary.txt`）、v3.5.111 模型标签/已应用确认（`actions/reg_model_label_apply_v3622.summary.txt`）均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,809,522 B / 9E680FAF7802386115565F022D9AC20495D9C11A302DE81A03820F5846151D14`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮用 `CB_SETCURSEL` 模拟下拉选择、`WM_SETTEXT` 写过渡编辑框、`BM_CLICK` 触发“应用”，未用真实鼠标/键盘输入；只验 450×660、QBan 单模型（包内仅一个模型）；未测改模型与改过渡同时提交（`WHALE3D_SWITCH=relaunch` 分支只做了代码保留，未实跑）、非法过渡叠加模型加载失败、真实时间轴观察 0.5s 过渡手感、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗选到不支持的采样器 ozz 失败后卡死（v3.5.121-qban）

QBan 设置窗的“采样器”下拉框仍列出 `ozz` 与 `self`，但 QBan 模型只支持 `self`。选 `ozz` 点“应用”后状态行会正确提示 `未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版 · idle / open`；问题是失败后 **采样器下拉框仍停在 `ozz`**（`applySettings()` 原来只在 `ok` 时调用 `syncSettingsCombos()`，而该函数当时也只同步 Clip/Face 两个下拉框）。之后即使用户只改表情为 `Smile` 再点“应用”，`animatorChanged` 仍因下拉框里的旧 `ozz` 成立，再次 `setAnimator("ozz")` 失败，所有后续“应用”全部被拒；用户必须自己发现采样器框还停在 ozz 并手动切回 self 才能恢复。

- **缺陷（实测，v3.5.120 壳 `A06A4E7D...`）**：新增 `_probe_settings_failed_animator_recover_v3621.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；开设置窗→读初始 `(Clip,Face,Animator)`→只选 Animator=`ozz` 点 Apply→只改 Face=`Smile` 点 Apply→同时选 Face=`Blink`+Animator=`ozz` 点 Apply→不动控件再点 Apply；每步读 `IDC_SET_STATUS` 与 `CB_GETCURSEL(2001/2002/2003)` 并统计日志 `ok=1/ok=0`）。基线 `actions/bug_settings_failed_animator_baseline_v3621.summary.txt`：初始 `a_cur=(0, 1, 1)`；选 ozz 后 `b_status=未应用：…已保留 鲸鱼娘 Q版 · idle / open`、`b_cur1=(0, 1, 0)`、`b_cur2=(0, 1, 0)`（Animator 仍停在 ozz）；随后只改 Face=Smile 仍 `c_status=未应用…`、`c_cur=(0, 3, 0)`（下拉保留 Smile 但没应用）；`d_cur1=(0, 2, 0)`、`d_cur2=(0, 2, 0)`、`e_status=未应用…`、`e_cur=(0, 2, 0)`；`apply_events=4 rejected=4 accepted=0`；`animator_combo_reverts_to_self_after_reject/face_apply_after_reject_succeeds/...` 均 `False`、`PASS=False`。
- **修复**：只改 `shell_ui.cpp`。`syncSettingsCombos()` 在同步 Clip/Face 后补同步 Animator 下拉框到 `model_->animatorName()`（`self`=1，其它=0）；`applySettings()` 在写完“已应用 / 未应用”状态文本后改为**无条件**调用 `syncSettingsCombos()`（原为 `if (ok)`），成功与失败都把三个下拉框收口到实际生效状态；失败时的“未应用：… 已保留 …”提示仍保留，不调用 `updateSettingsStatusLine()` 覆盖提示。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3621`（`8672382CC3E9F7DF3CEC3E983C4E38475E907D7EA5A8DA36850A577791E8360D`）；`shell_ui.h.bak_v3621`（`E3FFAF8199C009BFE248529DC0AFB28696329B6BB450BB2917248485F4B2654A`）为未改动的同源备份。
- **正反实测**：修复后 `actions/bug_settings_failed_animator_final_v3621.summary.txt`：初始 `(0, 1, 1)`；选 ozz 失败后 `b_status=未应用：…已保留 鲸鱼娘 Q版 · idle / open`、`b_cur1=(0, 1, 1)`、`b_cur2=(0, 1, 1)`（采样器回到 self）；随后只改 Face=Smile 点 Apply 成功 `c_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`c_cur=(0, 3, 1)`；同时选 Blink+ozz 被拒 `d_status=未应用：…已保留 鲸鱼娘 Q版 · idle / smile`、`d_cur1=(0, 3, 1)`、`d_cur2=(0, 3, 1)`（两个下拉都回退到实际生效的 smile/self）；不动控件再 Apply 成功 `e_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`e_cur=(0, 3, 1)`；`rejected=2 accepted=2`，十一项断言全 `True`、`PASS=True`。回归 v3.5.120 同时改动画+表情（`actions/reg_settings_combo_sync_v3621.summary.txt`）、v3.5.119 打盹 Apply 状态行（`actions/reg_settings_apply_sleep_v3621.summary.txt`）、v3.5.117 状态行（`actions/reg_settings_status_sleep_v3621.summary.txt`）、v3.5.118 TaskbarCreated 提示（`actions/reg_taskbar_created_tooltip_v3621.summary.txt`）、v3.5.111 模型标签/已应用确认（`actions/reg_model_label_apply_v3621.summary.txt`）均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,809,522 B / 1B9BF86DB0E73BEC0840931E8C19994312ACD8EBEC4564AEEF42515A486E4E98`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮用 `CB_SETCURSEL` 模拟下拉选择、`BM_CLICK` 触发“应用”，未用真实鼠标点开下拉；只验 450×660、QBan 单模型；未测模型加载失败后的下拉回退、其它不支持的 Clip/Face 组合、时间轴动画运行中的采样器失败、真实键盘方向键选下拉后 Apply、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗同时改动画+表情点“应用”后表情下拉框回退（v3.5.120-qban）

`applySettings()` 先执行 `applyClip`，其中 `notifyClipChoice()` 会调用 `syncSettingsControls()` 把 Clip/Face 两个下拉框同步成当前偏好；但此时 `facePref_` 还没有更新为新选的表情。结果是：同时改动画（如 Idle→Walk）和表情（如 Open→Smile）点“应用”后，模型与状态行确实应用了 smile，`已应用：… · walk / smile / self`，但表情下拉框被回写成旧的 `Open`；用户再点一次“应用”，程序按下拉框当前值读取到 `Open`，静默把表情改回 Open。清醒与打盹中都能复现，打盹中唤醒后也保留错误表情。

- **缺陷（实测，v3.5.119 壳 `914D7C98...`）**：新增 `_probe_settings_combo_sync_clipface_v3620.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；打开设置窗，清醒阶段选 `Walk`+`Smile` 点一次 Apply、再点一次；随后发 `1011` 恢复 Open、发 `1025` 打盹，再选 `Idle`+`Smile` 点一次 Apply、再点一次并唤醒；每步读 `IDC_SET_STATUS`、`CB_GETCURSEL(2001/2002)` 与日志）。基线 `actions/bug_settings_combo_sync_baseline_v3620.summary.txt`：清醒 `awake_status1=已应用：鲸鱼娘 Q版 · walk / smile / self` 但 `awake_cur1=(1, 1)`（Face 下拉回到 Open），`awake_status2=... walk / open / self`；打盹 `nap_status1=... idle / smile / self · 打盹` 但 `nap_cur1=(0, 1)`，`nap_status2=... idle / open / self · 打盹`，`wake=... idle / open / self`；`awake_face_combo_stays_smile/awake_second_apply_keeps_smile/nap_face_combo_stays_smile/nap_second_apply_keeps_smile/wake_keeps_chosen_smile` 均 `False`、`PASS=False`；`apply_events=4`，四次点击帧完整。
- **修复**：`shell_ui.h` 新增私有 `void syncSettingsCombos();`；`shell_ui.cpp` 把 `syncSettingsControls()` 拆为“只同步 Clip/Face 下拉框”的 `syncSettingsCombos()` 和“同步下拉框 + 刷新状态行”的 `syncSettingsControls()`；`applySettings()` 在写完“已应用/未应用”状态文本、且 `ok` 时调用 `syncSettingsCombos()`，再 `updateTrayTip()`，既让两个下拉框落在最终 `clipPref_/facePref_` 上，又不覆盖“已应用”确认行。未改 `wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3620`、`shell_ui.h.bak_v3620`。
- **正反实测**：修复后 `actions/bug_settings_combo_sync_final_v3620.summary.txt`：清醒 `awake_cur1=(1, 3)`、`awake_status2=已应用：鲸鱼娘 Q版 · walk / smile / self`；打盹 `nap_status1=已应用：鲸鱼娘 Q版 · idle / smile / self · 打盹`、`nap_cur1=(0, 3)`、`nap_status2` 同样保留 smile、`wake=当前：鲸鱼娘 Q版 · idle / smile / self　35488 三角形 / 28 关节`；十五项断言（含 `awake_selection_readback_walk_smile/awake_face_combo_stays_smile/awake_second_apply_keeps_smile/nap_face_combo_stays_smile/nap_second_apply_keeps_smile/wake_keeps_chosen_smile/four_apply_events_logged`）全部 `True`、`PASS=True`。回归 v3.5.119 打盹 Apply 状态行（`actions/reg_settings_apply_sleep_v3620.summary.txt`）、v3.5.117 设置窗状态行（`actions/reg_settings_status_sleep_v3620.summary.txt`）、v3.5.118 TaskbarCreated 提示（`actions/reg_taskbar_created_tooltip_v3620.summary.txt`）、v3.5.111 模型标签/已应用确认（`actions/reg_model_label_apply_v3620.summary.txt`）均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,809,010 B / A06A4E7D724872224E60DCD66D4EB109A8B00BAA20EAAFE6670242E9AEA8899F`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮用 `CB_SETCURSEL` 模拟下拉选择、`BM_CLICK` 触发“应用”，未用真实鼠标点开下拉；只验 450×660、QBan 单模型；未测改动画/采样器/过渡同时改模型（QBan 包内仅一个模型）、真实键盘方向键选下拉后 Apply、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 打盹中点设置窗“应用”后状态行丢失打盹状态（v3.5.119-qban）

v3.5.117 让设置窗状态行显示 ` · 打盹` / ` · 躺睡`，但设置窗的“应用”按钮仍允许在睡眠中点击。`applySettings()` 结束后会把 `IDC_SET_STATUS` 直接写成 `已应用：模型 · clip / face / animator`，没有带睡眠段；于是打开设置窗时能看到 `… · 打盹　35488 三角形 / 28 关节`，点一下“应用”就退回 `已应用：鲸鱼娘 Q版 · idle / open / self`，睡眠状态显示丢失，直到下一次托盘 Clip/Face/睡眠切换才回来。v3.5.119 把睡眠段抽成 `ShellUi::currentSleepSuffix()`，普通状态行与“已应用”确认共用同一判断（躺睡优先）。

- **缺陷（实测，v3.5.118 壳 `A67F9A60...`）**：新增 `_probe_settings_apply_sleep_v3619.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；打开非模态设置窗，清醒时点一次 Apply，再发 `1025` 打盹，读取状态行与托盘提示，再点 Apply 并读取）。基线 `actions/bug_settings_apply_sleep_baseline_v3619.summary.txt`：`nap_before=当前：鲸鱼娘 Q版 · idle / open / self · 打盹　35488 三角形 / 28 关节`，`nap_after=已应用：鲸鱼娘 Q版 · idle / open / self`，`nap_after_apply_keeps_doze=False`、`PASS=False`；同时 `tip_after` 仍含 `打盹`，说明只有设置窗确认行漏状态。
- **修复**：`hosts/win-shell/shell_ui.h` 新增私有 `const wchar_t* currentSleepSuffix() const;`；`shell_ui.cpp` 实现它（`lieActive_` 优先返回 ` · 躺睡`，其次 `napActive_` 返回 ` · 打盹`），`updateSettingsStatusLine()` 与 `applySettings()` 的“已应用”文本共用；未改 `wg3d.dll`、模型、`pet_care.h` 或睡眠状态机。备份 `shell_ui.cpp.bak_v3619`、`shell_ui.h.bak_v3619`。
- **正反实测**：修复后 `actions/bug_settings_apply_sleep_final_v3619.summary.txt`：`nap_after=已应用：鲸鱼娘 Q版 · idle / open / self · 打盹`，`awake_apply=已应用：鲸鱼娘 Q版 · idle / open / self`，`wake=当前：鲸鱼娘 Q版 · idle / open / self　35488 三角形 / 28 关节`；`awake_apply_confirms/awake_apply_no_sleep/nap_before_apply_shows_doze/nap_after_apply_keeps_doze/nap_after_apply_still_confirms/nap_after_apply_keeps_prefs/tray_tip_before_has_doze/tray_tip_after_apply_has_doze/wake_clears_sleep/apply_logged_twice/nap_on_logged` 全部 `True`、`PASS=True`。回归 v3.5.117 设置窗状态行（`actions/reg_settings_status_sleep_v3619.summary.txt`）、v3.5.118 TaskbarCreated 提示（`actions/reg_taskbar_created_tooltip_v3619.summary.txt`）、v3.5.111 模型标签/已应用确认（`actions/reg_model_label_apply_v3619.summary.txt`）均 `PASS=True`。
- **新壳**：`whale3d.exe` `3,809,452 B / 914D7C98CEB15774C0CC1B5D6DDBD7F51F09740F359D231A0F2BB72C02A53DF9`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮只验证 450×660、QBan 单模型、`open` 偏好下的设置窗 Apply（清醒/打盹/唤醒），未测打盹中改选 Clip/Face 后 Apply 的组合（v3.5.89/107/117 旧回归仍覆盖打盹设置），未测躺睡中 Apply、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## Explorer 重启后托盘图标提示退回通用文案（v3.5.118-qban）

`handleWindowMessage` 的 `TaskbarCreated` 分支原先只做 `if (!g_hosted) addTrayIcon();`。`addTrayIcon()` 写入的是通用提示 `鲸鱼娘 · 桌面宠物`，而完整提示 `鲸鱼娘 · clip · face · 照顾状态 · 打盹/躺睡 · 免打扰` 只在 `updateTrayTip()` 中生成，且只在 clip/face/DND/睡眠等状态变化时调用。于是 Explorer 重启、托盘图标被重新添加后，悬停提示会一直停在通用文案，丢失 `idle/open/Lv.1/打盹/免打扰`，直到用户碰巧触发某个状态变化才恢复。v3.5.118 在 `TaskbarCreated` 重新添加成功后立即调用 `updateTrayTip()`，并打日志 `Tray: re-added after TaskbarCreated; tooltip refreshed`。

- **缺陷（实测，v3.5.117 壳 `24A86393...`）**：新增 `_probe_taskbar_created_tooltip_v3618.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`，先开免打扰再打盹，令初始提示含 `打盹` 与 `免打扰`；外部用 `shell32.Shell_NotifyIconW(NIM_DELETE, hWnd=宠物窗, uID=1)` 模拟 Explorer 重启后旧图标已丢失，UIA 确认“鲸鱼娘”托盘按钮消失；再向主窗 `PostMessage` 注册消息 `TaskbarCreated`）。基线 `actions/bug_taskbar_created_tooltip_baseline_v3618.summary.txt`：`after_delete=[]`、`after_taskbar=['鲸鱼娘 · 桌面宠物']`，`restored_tip_full=False`、`readd_logged=False`、`PASS=False`；随后发 `ID_TRAY_DND` 才恢复成 `鲸鱼娘 · idle · open · 打盹 · Lv.1 ...`，证明图标已重加但提示没刷新。
- **修复**：`hosts/win-shell/shell_ui.cpp` 的 `TaskbarCreated` 分支改为 `if (!g_hosted && addTrayIcon()) { updateTrayTip(); SDL_Log("Tray: re-added after TaskbarCreated; tooltip refreshed"); }`。只改 `shell_ui.cpp`，未改 `wg3d.dll`、模型或 `pet_care.h`。
- **正反实测**：修复后 `actions/bug_taskbar_created_tooltip_final_v3618.summary.txt`：`after_taskbar=['鲸鱼娘 · 桌面宠物 鲸鱼娘 · idle · open · 打盹 · Lv.1 饱食80 清洁85 心情80 金币30 · 免打扰']`，`initial_tip_has_full_state/delete_removed_icon/readded_after_taskbar/restored_tip_full/dnd_toggle_after_still_works/wake_keeps_full_without_sleep/readd_logged` 全部 `True`、`PASS=True`；日志 `Tray: re-added after TaskbarCreated; tooltip refreshed`。回归 `actions/reg_tray_tip_sleep_v3618.summary.txt`（v3.5.116 六项）`PASS=True`；`actions/reg_settings_status_sleep_v3618.summary.txt`（v3.5.117 八项）`PASS=True`。
- **新壳**：`whale3d.exe` `3,808,869 B / A67F9A60C04208CB6BE9B4CAF4CE28CCCCA2D9955C4A6DB241B61D3CCFA0E0C8`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮用外部 `Shell_NotifyIconW(NIM_DELETE)` + `PostMessage(TaskbarCreated)` 模拟 Explorer 重启，未真正结束/重启本机 `explorer.exe`，未验证 Windows 11 托盘“提升图标”在真实 Explorer 重启后的排序/位置；未测多显示器/其它 DPI、Windows 10 托盘 UIA、代码签名；旧 v66/0.97 成人线仅归档。

## 设置窗状态行不显示打盹/躺睡状态（v3.5.117-qban）

v3.5.116 已让托盘悬停提示显示打盹/躺睡，但设置窗 `IDC_SET_STATUS`（控件 2006）仍只写“当前：鲸鱼娘 Q版 · clip / face / animator　三角形 / 关节”。打开设置窗（非模态，可一边挂机一边看）后打盹或躺睡时，状态行仍停在 `idle / open / self`，和托盘提示不一致。v3.5.117 在 `updateSettingsStatusLine()` 的 animator 后追加同样的 ` · 打盹` / ` · 躺睡`（`lieActive` 优先），并把原 `refreshTrayTip()` 扩为 `refreshSleepUi()`：睡眠进入/退出时同时刷新托盘提示与设置窗状态行；设置窗在睡眠中途打开时初始状态行也直接带睡眠段。

- **缺陷（实测，v3.5.116 壳 `4320B883...`）**：新增 `_probe_settings_status_sleep_v3617.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`FACE=open`；托盘命令 1003 打开非模态设置窗，向控件 2006 发 `WM_GETTEXT` 依次读醒着/打盹/躺睡/唤醒四段状态）。基线 `actions/bug_settings_status_sleep_baseline_v3617.summary.txt`：四段均为 `当前：鲸鱼娘 Q版 · idle / open / self　35488 三角形 / 28 关节`，`nap_shows_doze=False`、`lie_shows_lie=False`、`PASS=False`，其余模型/计数/偏好断言均 True，确认不是设置窗未刷新或模型重载。
- **修复**：`hosts/win-shell/shell_ui.h` 把 `refreshTrayTip()` 改为 `refreshSleepUi() { updateTrayTip(); updateSettingsStatusLine(); }`；`shell_ui.cpp` 的 `updateSettingsStatusLine()` 在 animator 后拼 `sleepSuffix`（` · 躺睡` / ` · 打盹`）；`main.cpp` 三处睡眠进入/退出调用同步改为 `ui.refreshSleepUi()`。未改 `wg3d.dll`、模型或 `pet_care.h`。
- **正反实测**：修复后 `actions/bug_settings_status_sleep_final_v3617.summary.txt`：`nap=当前：鲸鱼娘 Q版 · idle / open / self · 打盹　35488 三角形 / 28 关节`，`lie=... / self · 躺睡　...`，`awake`/`wake` 无睡眠段；`awake_no_sleep/nap_shows_doze/lie_shows_lie/wake_clears_sleep/keeps_model_and_counts/keeps_saved_prefs_awake/keeps_saved_prefs_nap/keeps_saved_prefs_lie=True`、`PASS=True`。回归 `actions/reg_tray_tip_sleep_v3617.summary.txt`（v3.5.116 托盘提示六项）`PASS=True`；`actions/reg_settings_status_nap_v3617.summary.txt`（v3.5.89 打盹中保存 Walk 偏好）`PRE walk NAP idle/blink COMBO 1/1 SHOWN ('walk','open') PASS=True`，状态行现为 `... · walk / open / self · 打盹　...`，说明新增睡眠段未破坏 clip/face 偏好解析。
- **新壳**：`whale3d.exe` `3,808,869 B / 24A86393392C4C339F19F1B734C1E3058A006E5B2509F492FD27981CE85C0D46`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：只验证 450×660、QBan 模型、`FACE=open`、`self` animator、程序化 `WM_COMMAND` 触发，未用真实鼠标操作设置窗/托盘、未抓设置窗像素截图；未测 `ozz` animator、150×220、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 托盘悬停提示不显示打盹/躺睡状态（v3.5.116-qban）

托盘图标悬停提示原本只拼接 `clip · face · 照顾状态 · 免打扰`。打盹/躺睡时模型 clip 被压回 `idle`、临时强制 `blink`，而提示为了显示用户偏好仍写 `idle · auto`，整个提示里没有任何睡眠状态，看起来和清醒时完全一样。v3.5.116 在 `ShellUi::updateTrayTip()` 中读取主循环维护的 `napActive/lieActive` 原子标志，打盹追加 ` · 打盹`、躺睡追加 ` · 躺睡`（`lieActive` 优先，因为核心在躺睡期间仍保持 `napActive=true`）；并新增 `ShellUi::refreshTrayTip()`，由主循环在打盹/躺睡进入与 `endNap` 退出时主动刷新。

- **缺陷（实测，v3.5.115 壳 `6B020178...`）**：新增 `_probe_tray_tip_sleep_v3616.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`，scratch `WHALE3D_DND_FILE/CARE_FILE`；用 UI Automation 读取 Windows 11 任务栏托盘按钮名称中附带的提示文本）。基线 `actions/bug_tray_tip_sleep_baseline_v3616.summary.txt`：`awake`、`nap`、`nap_dnd`（带 ` · 免打扰`）、`nap_after_dnd`、`lie`、`wake` 六段提示均无 `打盹`/`躺睡`；`nap_shows_doze=False`、`nap_dnd_shows_both=False`、`lie_shows_lie=False`、`PASS=False`，日志同时有 `Nap: on duration=20.0s face=blink`、`Lie: on duration=20.0s face=blink`。
- **修复**：`hosts/win-shell/shell_ui.h` 新增公有 `void refreshTrayTip() { updateTrayTip(); }`；`shell_ui.cpp` 的 `updateTrayTip()` 在 face 之后、照顾状态之前按 `lieActive`/`napActive` 追加 ` · 躺睡` 或 ` · 打盹`；`main.cpp` 在 `endNap` 清掉 active 后，以及打盹、躺睡进入设置 active 后各调用 `ui.refreshTrayTip()`。未改 `wg3d.dll`、模型或 `pet_care.h`。
- **正反实测**：修复后 `actions/bug_tray_tip_sleep_final_v3616.summary.txt`：`nap` 为 `鲸鱼娘 · idle · auto · 打盹 · Lv.1 ...`，`nap_dnd` 同时含 `打盹` 与 `免打扰`，`nap_after_dnd` 保留 `打盹` 且去掉 `免打扰`，`lie` 为 `... · 躺睡 · Lv.1 ...` 且不含 `打盹`，`wake` 两者皆无；`awake_no_sleep=True`、`nap_shows_doze=True`、`nap_dnd_shows_both=True`、`nap_after_dnd_keeps_doze=True`、`lie_shows_lie=True`、`wake_clears_sleep=True`、`PASS=True`；日志保留 `Nap: on duration=20.0s face=blink`、`Nap: off reason=trayswitch elapsed=2.0s poseOut=clear`、`Lie: on duration=20.0s face=blink`、`Nap: off reason=tray elapsed=1.5s poseOut=blend`。回归 `actions/reg_tray_single_then_pet_click_v3616.summary.txt`（v3.5.115 的托盘单击取消路径）`pending=True pet_click=True fired_after_pet_click=False visible_after=True PASS=True`。
- **新壳**：`whale3d.exe` `3,808,869 B / 4320B88395D3A3607D5E1F8368581F07B7F9CD8AC9B21F7EFBCB051E5E257730`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：提示文本通过本机 Windows 11 托盘 UIA 名称读取（名称包含窗口名与提示文本两部分，用子串断言），未在 Windows 10/其它 shell 或物理悬停 tooltip 截图上验证；未测多显示器/其它 DPI、大字体/溢出托盘收起时的显示、代码签名；旧 v66/0.97 成人线仅归档。

## 托盘单击待定期间点击桌宠，500ms 后仍被延迟单击隐藏（v3.5.115-qban）

托盘图标左键单击为了等待双击，会先起 500ms 定时器并打 `Tray: single-click pending delay=500 ms`。v3.5.110/v3.5.114 只覆盖了托盘图标右键与桌宠右键打开菜单这两条路径，没有覆盖用户直接左键点击桌宠。于是用户点一下托盘（待定 500ms）后马上点击桌宠（摸头、拖拽或普通点按），延迟单击定时器仍会在 500ms 后触发 `Tray: single-click toggle`，把正在被点击/拖拽的桌宠隐藏掉；基线实测 `Dynamics release` 之后仍出现 `Tray: single-click toggle` 且窗口隐藏。v3.5.115 把取消逻辑收敛为 `ShellUi::cancelPendingTrayClick(const char* why)`，并在 SDL 左键按下处理分支开头调用 `ui.cancelPendingTrayClick("pet click")`。

- **缺陷（实测，v3.5.114 壳 `D400A86B...`）**：新增 `_probe_tray_single_then_pet_click_v3615.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=1`，scratch `WHALE3D_DND_FILE/CARE_FILE`；向主窗发托盘回调 `WM_APP+42` `WM_LBUTTONUP` 制造待定单击，等 `Tray: single-click pending` 后向主窗客户区 `(340,300)` 发 `WM_LBUTTONDOWN/WM_LBUTTONUP` 点击桌宠，等待超过系统双击时间 `GetDoubleClickTime()=500ms` 后检查日志和窗口可见性）。基线 `actions/bug_tray_single_then_pet_click_baseline_v3615.summary.txt`：`pending=True pet_click=True fired_after_pet_click=True visible_after=False PASS=False`；日志可见 `Dynamics release: ...` 之后仍出现 `Tray: single-click toggle`，无任何取消日志。
- **修复**：`hosts/win-shell/shell_ui.h` 新增公有方法声明 `void cancelPendingTrayClick(const char* why);`；`shell_ui.cpp` 实现统一取消方法（`KillTimer` + 清 `trayClickPending_` + 日志 `Tray: single-click cancelled (%s)`），托盘 WndProc 的取消 lambda 与 `showTrayMenu()` 的重复代码改为调用该方法；`main.cpp` 的 `SDL_EVENT_MOUSE_BUTTON_DOWN` 左键分支开头调用 `ui.cancelPendingTrayClick("pet click")`。未改 `wg3d.dll`、模型或 `pet_care.h`。
- **正反实测**：修复后 `actions/bug_tray_single_then_pet_click_final_v3615.summary.txt`（新壳 `3d/whale3d.exe`）：`pending=True pet_click=True fired_after_pet_click=False visible_after=True PASS=True`；日志为 `Tray: single-click pending delay=500 ms` → `Tray: single-click cancelled (pet click)` → `Dynamics release: ...`，桌宠保持可见。回归 `actions/reg_tray_single_click_v3615.summary.txt`（普通托盘单击）：`pending1=True toggle1=True visible1=False pending2=True toggle2=True visible2=True cancelled=False PASS=True`；`actions/reg_tray_single_pet_menu_v3615.summary.txt`（托盘单击待定期间右键桌宠）：`fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`，日志 `cancelled (pet menu opened)`；`actions/reg_tray_single_menu_v3615.summary.txt`（托盘单击待定期间托盘右键）：`fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`，日志 `cancelled (menu opened)`。
- **新壳**：`whale3d.exe` `3,808,357 B / 6B02017842672875486B3623B529C65EE483C58C39A3EFD26A6B930335A10573`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮为自动化消息复现（托盘回调 `WM_LBUTTONUP` + 主窗 `WM_LBUTTON*`），未用物理鼠标；未测多显示器/其它 DPI、不同系统双击时间、代码签名；旧 v66/0.97 成人线仅归档。

## 托盘单击待定期间右键桌宠打开菜单会被延迟单击隐藏（v3.5.114-qban）

托盘图标左键单击为了等待双击，会先起 500ms 定时器并打 `Tray: single-click pending delay=500 ms`。v3.5.110 只修了“托盘图标右键打开菜单”这一条路径：在托盘 WndProc 收到右键时先取消待定定时器。但桌宠窗口自身的右键也会通过 SDL `SDL_EVENT_MOUSE_BUTTON_DOWN` 调 `ShellUi::showTrayMenu()`，这条路径没有取消待定定时器。于是用户点一下托盘（待定 500ms）后马上右键桌宠，菜单刚弹出，延迟单击定时器就在 `TrackPopupMenu` 的模态循环里触发 `Tray: single-click toggle`，把桌宠窗口隐藏掉，菜单还停留在屏幕上。v3.5.114 在 `ShellUi::showTrayMenu()` 开头同样取消待定单击定时器并记录原因 `pet menu opened`。

- **缺陷（实测，v3.5.113 壳 `CD63F142...`）**：新增 `_probe_tray_single_then_pet_menu_v3614.py`（450×660、`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=1`，scratch `WHALE3D_DND_FILE/CARE_FILE`；向主窗发托盘回调 `WM_APP+42` `WM_LBUTTONUP` 制造待定单击，等待日志 `Tray: single-click pending` 后向主窗客户区发 `WM_RBUTTONDOWN/WM_RBUTTONUP` 走 SDL 右键 → `showTrayMenu()`，等待超过系统双击时间 `GetDoubleClickTime()=500ms` 后检查可见性和日志，再 Esc 关闭菜单）。基线 `actions/bug_tray_single_then_pet_menu_baseline_v3614.summary.txt`：`pending=True menu_fg=True fired_while_menu=True visible_while_menu=False visible_after=False PASS=False`；日志只有 `Tray: single-click pending delay=500 ms` → `Tray: single-click toggle`，没有取消日志。
- **修复**：`hosts/win-shell/shell_ui.cpp` `ShellUi::showTrayMenu()` 开头新增 `if (trayClickPending_) { KillTimer(hwnd_, kTraySingleClickTimer); trayClickPending_ = false; SDL_Log("Tray: single-click cancelled (%s)", "pet menu opened"); }`。托盘图标右键原有取消路径保持不变；未改 `main.cpp`、`wg3d.dll`、模型或 `pet_care.h`。
- **正反实测**：修复后 `actions/bug_tray_single_then_pet_menu_final_v3614.summary.txt`（新壳 `3d/whale3d.exe`）：`pending=True menu_fg=True fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`；日志为 `Tray: single-click pending delay=500 ms` → `Tray: single-click cancelled (pet menu opened)`，菜单在屏幕上期间桌宠保持可见，Esc 关闭后仍可见。回归 `actions/reg_tray_single_then_menu_v3614.summary.txt`（v3.5.110 探针，托盘图标右键）：`fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`，日志 `Tray: single-click cancelled (menu opened)`；回归 `actions/reg_tray_single_click_v3614.summary.txt`（普通托盘单击）：`pending1=True toggle1=True visible1=False pending2=True toggle2=True visible2=True cancelled=False PASS=True`，两次普通单击仍能正常隐藏/显示。
- **新壳**：`whale3d.exe` `3,807,769 B / D400A86BA0FA0AE4BC8BB236CA8634DA9891DB5024C55C5043CD4C78A7F0ED6E`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮为自动化消息复现（`WM_LBUTTONUP` 托盘回调 + 主窗 `WM_RBUTTON*`），未用物理鼠标点托盘/桌宠；未测多显示器/其它 DPI、不同系统双击时间、代码签名；旧 v66/0.97 成人线仅归档。

## 启动自动问好挥手进行中开启免打扰不取消（v3.5.113-qban）

4 秒一次性启动问候触发后会把 `waveUntil = t + 1.8f` 并打 `Wave: triggered by greeting`。现有低打扰只检查 4 秒触发点（`greetPending` 遇到 DND / 输入区 / 全屏会跳过问好），触发后却没有任何 `waveUntil` 取消路径；`quietNow` 只驱动 ambient/glance 与 careFaceAmbient，不碰自动问候挥手。于是自动问好已经开始挥手、爱心已经飘出时，用户马上开启免打扰（或进入输入区 / 全屏），这只主动挥手仍会继续到 1.8 秒自然结束，违反“免打扰开启时所有主动动作静默”。v3.5.113 给自动问候挥手加 `waveAutoGreeting` 标记，在 `quietNow` 每帧检查时立即取消；用户显式触发的托盘「打个招呼」、摸头、照顾陪玩挥手仍保留。

- **缺陷（实测，v3.5.112 壳 `58A80829...`，从预修复 `release/WhaleGirlQBan_v1.zip` 解压执行）**：新增 `_probe_dnd_cancel_greeting_wave_v3613.py`（450×660、`MULTI_INSTANCE=0`、`GREET=1`、`AMBIENT=0`、`LOWDISTURB=0`、`WANDER=0`、`CARE=0`、`WAVE_TRACE=1`，scratch `WHALE3D_DND_FILE/CARE_FILE`；启动等 `Wave: triggered by greeting` 后 0.22 秒发 `WM_COMMAND 1022` 开 DND，再在 DND 仍开着时发 `WM_COMMAND 1016` 显式托盘问候作对照）。基线 `actions/bug_dnd_cancel_greeting_wave_baseline_v3613.summary.txt`：`greeted=True dnd_on=True cancel_logged=False traces_after_dnd=3 positive_after=1 tray_triggered=True tray_positive=1 tray_cancel=False PASS=False`；开 DND 后第一帧 trace 仍为 `wave_left=0.73 hand=1`，日志没有 `Wave: cancelled`，阳性残留一直延续到自然结束；显式托盘问候 trace `0.87` 正常（`PASS=False` 仅由自动问候未取消造成）。抓帧 `actions/bug_dnd_cancel_greeting_wave_baseline_{00..04}.png` 与 `_sheet.png`。
- **修复**：`hosts/win-shell/main.cpp` 新增 `bool waveAutoGreeting = false;`，只在 4 秒启动问候触发处置 `true`；托盘问候、摸头、照顾陪玩、延迟摸头、延迟托盘问候以及 nap/lie/drop/spin/jump 取消处均清零。`quietNow = ui.dndEnabled() || lowDisturbFullscreen || lowDisturbTyping` 之后每帧检查：若 `waveAutoGreeting && quietNow` 且 `t < waveUntil`，立即 `waveUntil = t` 并打 `Wave: cancelled (low-disturb dnd=… typing=… fullscreen=…)`，清洁标记；沿用现有 0.50 秒 IK 权重淡出收臂，不硬切姿势或抢焦点。未改 `shell_ui.cpp`、`wg3d.dll`、模型或 `pet_care.h`。
- **正反实测**：修复后 `actions/bug_dnd_cancel_greeting_wave_final_v3613.summary.txt` 使用的是新壳 `3d/whale3d.exe`：`greeted=True dnd_on=True cancel_logged=True traces_after_dnd=3 positive_after=0 tray_triggered=True tray_positive=1 tray_cancel=False PASS=True`。日志顺序 `Wave: triggered by greeting` → `LowDisturb: dnd on` → `Wave: cancelled (low-disturb dnd=1 typing=0 fullscreen=0)`；开 DND 后三帧 trace 为 `-0.70 / -1.70 / -2.70`（均不再为正），显式托盘问候在 DND 下仍 `wave_left=0.93` 且无取消日志。抓帧 `actions/bug_dnd_cancel_greeting_wave_final_{00..04}.png` 与 `_sheet.png`：0.35 秒只有已生成的爱心淡出，1.0 秒手臂已落回。回归 `actions/reg_greet_dnd_startup_v3613.summary.txt`（启动前 DND 已开）：`wave_triggered=False dnd_restored=True skipped_logged=True`、`full wave triggers: 0`，即启动前免打扰仍跳过问好，关掉免打扰后也不会补触发。
- **新壳**：`whale3d.exe` `3,807,769 B / CD63F1424E372BC8F4AF4C71914C957FE03BF11323C66E2D936E16E3E7347E9F`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：本轮实测只覆盖“DND 在启动问候挥手进行中打开 + DND 下显式托盘问候”与“启动前 DND 已开跳过问好”两种场景；输入区/全屏与 DND 共用同一 `quietNow` 分支但未分别单独复跑探针；摸头/照顾陪玩/延迟问好路径的 `waveAutoGreeting=false` 为代码审查，未单独复跑物理点击探针；未测多显示器/其它 DPI、物理托盘鼠标点击、代码签名；旧 v66/0.97 成人线仅归档。

## 空投落地把托盘/设置手选的 Walk 重置为 Idle（v3.5.112-qban）

`hosts/win-shell/main.cpp` 的 `dropIn.onLand` 回调在落地时仍保留旧逻辑：只要 `model.clipName() == "walk"` 就调用 `wander.requestClip(model, "idle")`。当前漫步（v0.81 起）已经改为 `setClipBlend` 连续步态混合，漫步本身不会把 base clip 切成 `walk`；因此空投落地时出现 `walk` 只会来自用户手选（托盘「动画」子菜单 / 设置窗动画下拉 / W 键）。旧回调在落地瞬间把用户选择的 Walk 改成 Idle，并把托盘 tooltip、菜单勾选和设置窗状态一起带回 Idle，用户没有任何操作却丢了动画偏好。v3.5.112 删除 `dropIn.onLand` 里的 walk→idle 重置（保留注释说明），落地的 squash、粒子、落点位置不变；未改 `shell_ui.cpp`、`wg3d.dll`、模型或 `pet_care.h`。

- **缺陷（实测，v3.5.111 壳 `86A42A45...`）**：新增 `_probe_drop_walk_pref_v3612.py`（450×660、`MULTI_INSTANCE=0`、`LOWDISTURB=0`、`CARE=0`、`AMBIENT=0`、`GREET=0`、`DYNAMICS=0`、`WANDER=0`；向主窗发 `WM_COMMAND 1101` 选择托盘 Clip > walk，打开设置读取状态行后关闭；再发 `WM_COMMAND 1015` 触发托盘 Drop，等待 `drop: landed` 后重开设置读取状态行）。基线 `actions/bug_drop_walk_pref_baseline_v3612.summary.txt`：`status_before='当前：鲸鱼娘 Q版 · walk / open / self  35488 三角形 / 28 关节'`、`status_after='当前：鲸鱼娘 Q版 · idle / open / self  35488 三角形 / 28 关节'`、`before_walk=True after_walk=False PASS=False`；日志顺序 `Tray clip: walk` → `drop: landed at y=390 impact=2253 px/s` → `anim base: idle (source=wander)` → `clip fade end: idle`。
- **修复**：`main.cpp` 的 `dropIn.onLand` 删除 `if (clipName=="walk") wander.requestClip(model,"idle")` 两行；落地只保留 `dynamics.applyImpulse`、`fx.spawnBurst` 和日志。漫步步态混合、DropIn 起落、手动 walk 的 pin 逻辑均未动。
- **正反实测**：修复后 `actions/bug_drop_walk_pref_final_v3612.summary.txt`：`walk_ok=True drop_started=True drop_landed=True`，前后状态均为 `'当前：鲸鱼娘 Q版 · walk / open / self ...'`，`before_walk=True after_walk=True PASS=True`；落地后日志不再出现 `anim base: idle (source=wander)`。回归 `actions/reg_drop_wander_v3612.summary.txt`（`WHALE3D_WANDER=1` + 空投：下落期间步态 `0.67→0.05`、`wander: cadence reset rate=1.00`、`drop: landed at y=390 impact=2340 px/s`，窗口由 y=150 落回 y=390）通过；回归截图 `actions/reg_drop_wander_v3612_sheet.png`。
- **新壳**：`whale3d.exe` `3,809,513 B / 58A80829E254ABD7AF53DCA971B1AAFB0F7FA68FA5D531481F86B747D1A32FE7`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：只验 QBan 模型、450×660、托盘 Clip > walk + 托盘 Drop；未单独复跑 W 键和设置窗手选 walk 的空投路径（同走 `model.clipName()=="walk"` 旧回调，已删除）；`reg_drop_wander` 只验证漫步暂停/落地回归；未测多显示器/其它 DPI、物理鼠标托盘点击、代码签名；旧 v66/0.97 成人线仅归档。

## Q版设置窗把产品模型 whale_girl_qban.wgm 显示成「鲸鱼娘 v1」（v3.5.111-qban）

`hosts/win-shell/shell_ui.cpp` 的 `modelDisplayName()` 只为旧模型写了显示名：`whale_girl.wgm` →「鲸鱼娘 v1」、`whale_girl_chibi*.wgm` →「鲸鱼娘 Q版 ...」等，但当前 Q 版发布包唯一的产品模型 `whale_girl_qban.wgm` 没有分支，落到函数末尾默认值 `"鲸鱼娘 v1"`。因此设置窗的模型下拉框显示「鲸鱼娘 v1 · whale_girl_qban.wgm」，初始状态行显示「当前：鲸鱼娘 v1 · ...」，点“应用”后的状态行显示「已应用：鲸鱼娘 v1 · ...」；功能不受影响，但全年龄 Q版 产品在唯一可见的设置界面里被标成了旧版成人线模型，容易让用户误判当前模型。v3.5.111 只在 `modelDisplayName()` 的 `whale_girl.wgm` 分支后新增 `whale_girl_qban.wgm` →「鲸鱼娘 Q版」，其余模型显示名、文件名行、状态行其它字段、托盘 tooltip 均不变；未改 `main.cpp`、`wg3d.dll`、模型或 `pet_care.h`。

- **缺陷（实测，v3.5.110 壳 `282B554D...`）**：新增 `_probe_model_label_qban_v3611.py`（450×660、`MULTI_INSTANCE=0`、`LOWDISTURB=0`、`CARE=0`、`DYNAMICS=0`；`WM_COMMAND 1003` 打开设置窗，分别读取模型下拉 `WM_GETTEXT`、初始状态行 `2006` 和点击应用 `2004` 后的状态行）。基线 `actions/bug_model_label_baseline_v3611.summary.txt`：下拉 `'鲸鱼娘 v1 · whale_girl_qban.wgm'`，状态 `'当前：鲸鱼娘 v1 · idle / open / self  35488 三角形 / 28 关节'`，应用后 `'已应用：鲸鱼娘 v1 · idle / open / self'`，`combo_label_ok=False status_label_ok=False PASS=False`；基线截屏 `actions/bug_card_over_settings_baseline_settings_with_card.png` 可见旧标签。
- **修复**：`shell_ui.cpp` 的 `modelDisplayName()` 新增 `if (file == "whale_girl_qban.wgm") return "鲸鱼娘 Q版";`，只影响 Q版产品模型显示名；旧 `whale_girl.wgm` / `whale_girl_chibi*.wgm` / `realistic*.wgm` 分支不变，设置窗控件 ID、布局、按键、Apply 逻辑、托盘 tooltip、多模型回退与 `pet_care.h` 未改。
- **正反实测**：修复后 `actions/bug_model_label_final_v3611.summary.txt`：下拉 `'鲸鱼娘 Q版 · whale_girl_qban.wgm'`，初始状态 `'当前：鲸鱼娘 Q版 · idle / open / self  35488 三角形 / 28 关节'`，应用后 `'已应用：鲸鱼娘 Q版 · idle / open / self'`，`combo_label_ok=True status_label_ok=True PASS=True`；截屏 `actions/bug_card_over_settings_final_settings_with_card.png`。回归 `actions/reg_v3611_settings_status_tray.summary.txt`（设置窗打开时托盘切 Walk/Smile，下拉与状态行仍同步 `PASS=True`）、`actions/reg_v3611_settings_keyboard.summary.txt`（初始焦点 2007、Tab 顺序、Enter 应用、Esc 关闭 `PASS=True`）、`actions/reg_v3611_settings_apply_walk_reset.summary.txt`（未改采样器 Apply 不重置 Walk `PASS=True`）。
- **新壳**：`whale3d.exe` `3,809,513 B / 86A42A45DE6204EA80926376F0C20E6B1A613E8616A9BD54ECD7C00700FDCD02`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：只改 Q版产品模型在设置窗模型下拉与状态行的显示名；未改设置窗布局、控件 ID、键盘/鼠标交互、Apply/Apply 后日志、托盘 tooltip、其它模型显示名或设置持久化；只验 450×660、单显示器、开发工作区和 Q版发布包；未测多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 托盘单击待定期间右键打开菜单，延迟单击在菜单中触发并隐藏桌宠（v3.5.110-qban）

托盘单击为避免和双击设置冲突，会在 `kTrayMessage` 的 `WM_LBUTTONUP` 后启动 `GetDoubleClickTime()` 定时器（本机 500 ms），到期才执行显示/隐藏。右键分支 `WM_RBUTTONUP || WM_CONTEXTMENU` 原先只调用 `showTrayMenu()`，没有取消这个待定单击；`TrackPopupMenu` 的模态消息循环仍会派发 `WM_TIMER`，于是等待中的单击在右键菜单还开着时触发 `setWindowVisible(!visible_)`，桌宠在用户操作菜单期间被隐藏，菜单关闭后也保持隐藏。v3.5.110 在 `hosts/win-shell/shell_ui.cpp` 的托盘消息处理里增加 `cancelPendingSingleClick()`：收到 `WM_RBUTTONDOWN` 或 `WM_RBUTTONUP`/`WM_CONTEXTMENU` 时先 `KillTimer(kTraySingleClickTimer)` 并清空 `trayClickPending_`，记录 `Tray: single-click cancelled (menu ...)` 后再打开菜单；单击延迟、双击打开设置和全屏菜单让位逻辑均不变，未改 `main.cpp`、引擎 DLL、模型。

- **缺陷（实测，v3.5.109 壳 `5B0F2EE8...`）**：新增 `_probe_tray_single_then_menu_v3610.py`（450×660、`MULTI_INSTANCE=0`、`LOWDISTURB=1`；向桌宠窗口发 `WM_APP+42` 的 `WM_LBUTTONUP` 产生待定单击，随后立即发 `WM_RBUTTONUP` 打开托盘菜单，等待超过系统双击时间）。基线 `actions/bug_tray_single_then_menu_baseline_v3610.summary.txt`：`pending_ok=True menu_fg=True double_click_ms=500 single_toggle_fired_while_menu=True visible_while_menu=False visible_after=False`，日志 `Tray: single-click pending delay=500 ms` → `Tray: single-click toggle`，`SUMMARY ... fired_while_menu=True visible_while_menu=False visible_after=False PASS=False`。
- **修复**：`shell_ui.cpp` 托盘回调新增 `cancelPendingSingleClick()`。右键按下 `WM_RBUTTONDOWN` 提前取消待定单击（避免长按右键期间先触发），右键抬起 `WM_RBUTTONUP` 与 `WM_CONTEXTMENU` 打开菜单前再取消一次；日志 `Tray: single-click cancelled (menu button)` / `(menu opened)`。未改窗口显示、DND、全屏或设置逻辑。
- **正反实测**：修复后 `actions/bug_tray_single_then_menu_final_v3610.summary.txt`：`pending_ok=True menu_fg=True single_toggle_fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`，日志为 `Tray: single-click pending delay=500 ms` → `Tray: single-click cancelled (menu opened)`。回归 `actions/reg_tray_dbl_flicker_v3610.summary.txt`（双击开设置、单击早/晚延迟与隐藏后双击：`PASS=True`）、`actions/reg_tray_dbl_hidden_v3610.summary.txt`（隐藏窗口双击开设置 `after_up=0 after_close=1 PASS=True`）、`actions/reg_fullscreen_menu_v3610.summary.txt`（全屏自动隐藏时右键菜单仍可见隐藏、ESC 后前台还给全屏窗口、退出全屏恢复）均通过。
- **新壳**：`whale3d.exe` `3,809,513 B / 282B554DD84FA7287AD8A0E7CC3621C0B81C8E5D3EDF3ED6B4E2A11D14DB2DDF`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：只覆盖 QBan 模型、450×660、本机双击时间 500 ms；托盘点击由 `WM_APP+42` 的 `WM_LBUTTONUP`/`WM_RBUTTONUP` 消息模拟，未用物理鼠标点真实托盘图标，未测不同系统双击时间、触摸输入、Explorer 通知版本差异、全屏中「单击后立即右键」与多显示器/混合 DPI、代码签名。

## 全屏自动隐藏期间的设置窗二次状态切换不完整（v3.5.109-qban）

v3.5.108 只在 `ShellUi::setAutoHidden()` 的状态切换瞬间同步隐藏/恢复设置窗，但设置窗本身和主循环还留下两个后续状态缺口：① 全屏自动隐藏已激活时，设置窗若已被隐藏，托盘再次显式打开仍走 `showSettings()` 的「`settings_` 已存在」分支，只调用 `SetForegroundWindow` 不重新 `ShowWindow`，窗口无法回到屏幕；② 全屏应用已经在前台时用户显式新开（或重开）设置窗，之后点击切回全屏应用，`fs` 状态仍为 true，主循环不会再次调用 `setAutoHidden`，设置窗继续压在全屏窗口上方。v3.5.109 让 `setAutoHidden()` 的状态同步幂等（设置窗可见性单独校正，不再因主窗状态未变提前返回）、`showSettings()` 对已隐藏的同一窗口先 `ShowWindow(SW_SHOW)` 再 `forceForeground()`，新建设置窗也改用 `forceForeground()`，主循环在前台仍是外部全屏窗口时重复调用 `ui.setAutoHidden(true)` 以再藏设置窗。改动 `hosts/win-shell/shell_ui.cpp` 与 `hosts/win-shell/main.cpp`，未改引擎 DLL、模型与全屏检测。

- **缺陷（实测，v3.5.108 壳 `BCD9B923...`）**：`_probe_fullscreen_settings_reentry_v3609.py`（450×660、`LOWDISTURB=1`；先让 Tk 无边框置顶窗口进入模拟全屏并确认主窗隐藏，再发 `1003` 新建设置窗，随后真实点击全屏 backdrop 切回）基线 `actions/bug_fullscreen_settings_reentry_baseline_v3609.summary.txt`：`after_open settings_visible=True settings_above=True fg_is_settings=False`、`after_return_to_fs settings_visible=True settings_above=True fg_is_backdrop=True new_logs=[]`，`SUMMARY fullscreen=True main_hidden=True settings_hidden_after_return=False PASS=False`。新增 `_probe_fullscreen_settings_reopen_v3609.py`（先打开设置窗→进入全屏隐藏→全屏仍在前台时再发 `1003` 重开）基线 `actions/bug_fullscreen_settings_reopen_baseline_v3609.summary.txt`：`fullscreen=True settings_hidden_during_fs=True`、`after_reopen settings_visible=False fg_is_settings=False new_logs=[]`，`SUMMARY fullscreen=True hidden_during_fs=True reopened=False fg_is_settings=False PASS=False`。
- **修复**：`ShellUi::setAutoHidden()` 去掉「同状态直接 return」，仅主窗 `applyVisibility()` 在状态变化时执行；每次调用都按 `settings_` 实际可见性校正（隐藏时 `SW_HIDE` + `Settings: hidden (fullscreen auto-hide)`，退出时 `SW_SHOWNA` + `Settings: restored (fullscreen auto-hide ended)`）。`showSettings()` 对已存在但隐藏的 `settings_` 执行 `ShowWindow(SW_SHOW)` + `Settings: re-shown after fullscreen auto-hide` 并 `forceForeground(settings_)`；首次新建也用 `forceForeground(settings_)`，确保全屏期间显式打开时焦点落在设置窗而不是仍停在全屏应用上。`main.cpp` 低打扰轮询新增 `externalFullscreenFg`：状态不变但前台仍是外部全屏窗口时重复 `ui.setAutoHidden(true)`，把用户切回全屏应用后仍可见的设置窗再藏起来。
- **正反实测**：v3.5.108 原有场景 `actions/bug_fullscreen_settings_final_v3609.summary.txt`：`fullscreen=True settings_during_fs=False restore=True settings_restored=True settings_closed=True PASS=True`；重入场景 `actions/bug_fullscreen_settings_reentry_final_v3609.summary.txt`：`fullscreen=True main_hidden=True settings_hidden_after_return=True PASS=True`，`after_open ... fg_is_settings=True`，`after_return_to_fs settings_visible=False ... new_logs=['Settings: hidden (fullscreen auto-hide)']`；重开场景 `actions/bug_fullscreen_settings_reopen_final_v3609.summary.txt`：`fullscreen=True hidden_during_fs=True reopened=True fg_is_settings=True PASS=True`，新日志 `Settings: re-shown after fullscreen auto-hide`。回归 `actions/reg_fullscreen_tray_show_v3609.summary.txt`（全屏中托盘显示切换保持隐藏、退出恢复、普通隐藏/显示正常）、`actions/reg_fullscreen_menu_v3609.summary.txt`（全屏托盘菜单后前台还给全屏窗口、退出恢复）、`actions/reg_settings_exit_v3609.summary.txt`（`SUMMARY exited=True rc=0 settings_alive=False PASS=True`）、`actions/reg_settings_kbd_v3609.summary.txt`（真实键盘 Shift+Tab / 下拉 / Apply：`PASS=True`）均通过。
- **新壳**：`whale3d.exe` `3,809,513 B / 5B0F2EE8CBB27D21A067562A1EDBFBF773C4A4CD3426D04EECDB073DED1537FD`；`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`，QBan 模型仍 `B8D0FB5E...`。
- **边界**：只覆盖 QBan 模型、450×660、单显示器 1920×1080、置顶无边框 Tk 窗口模拟全屏；托盘路径由 `PostMessage 1003` 触发（非物理托盘双击），未测独占全屏游戏、多显示器/混合 DPI、设置窗隐藏期间被外部进程关闭的极端时序与代码签名。

## 全屏自动隐藏只藏主窗，非模态设置窗仍悬在全屏应用上方（v3.5.108-qban）

低打扰规则的全屏自动让位只通过 `ShellUi::setAutoHidden(true)` → `applyVisibility()` 隐藏桌宠主窗。v3.5.98 之后设置窗是非模态独立顶层窗口（拥有者为主窗但不受主窗隐藏影响）；用户在设置窗打开时切到全屏应用，`LowDisturb: fullscreen=1` 会隐藏主窗，设置窗却继续可见并压在无边框全屏窗口上层。v3.5.108 在 `setAutoHidden()` 的切换瞬间同步隐藏设置窗，退出全屏时以 `SW_SHOWNA` 无激活恢复同一窗口（控件与未应用的选择不丢）。只改 `hosts/win-shell/shell_ui.cpp`。

- **缺陷（实测，v3.5.107 壳 `3E6470DF...`）**：新增 `_probe_fullscreen_settings_v3608.py`（450×660，`MULTI_INSTANCE=0`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=1`、独立 `WHALE3D_DND_FILE`；先发 `1003` 打开设置窗，再用 `_backdrop.py` 建 1920×1080 无边框置顶 Tk 窗口并点击激活）。基线 `actions/bug_fullscreen_settings_baseline_v3608.summary.txt`：`fullscreen_log=True main_visible=False settings_visible=True fg_is_backdrop=True settings_above_backdrop_in_zorder=True`，`SUMMARY fullscreen=True settings_left_visible=True zorder_above=True restore=True PASS=False`。
- **修复**：`ShellUi::setAutoHidden()` 在 `applyVisibility()` 后检查 `settings_`：进入隐藏时 `ShowWindow(settings_, SW_HIDE)` 并打 `Settings: hidden (fullscreen auto-hide)`；退出隐藏时 `ShowWindow(settings_, SW_SHOWNA)` 并打 `Settings: restored (fullscreen auto-hide ended)`。原非模态主循环、设置窗控件状态与 `EnableWindow` 禁用关系均不变。壳 `whale3d.exe` 新 `3,809,432 B / BCD9B923DB66B3C31F59401DAB4B8FBFBED29AFCB6860C075894963ECCD8140B`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：修复后 `actions/bug_fullscreen_settings_final_v3608.summary.txt`：`fullscreen=True settings_during_fs=False zorder_above=False restore=True settings_restored=True settings_closed=True PASS=True`；设置窗经 `2005` 关闭后主窗 `main_enabled=True`。回归 `actions/reg_fullscreen_tray_show_v3608.summary.txt`（无设置窗的全屏自动隐藏：全屏中 `visible=False`、托盘显示切换仍保持隐藏、退出全屏恢复、普通隐藏/显示正常）、`actions/reg_fullscreen_menu_v3608.summary.txt`（全屏托盘右键菜单期间窗口仍隐藏，按 ESC 后 `fg_is_backdrop=True`，退出全屏窗口恢复）、`actions/reg_settings_exit_v3608.summary.txt`（普通设置窗打开→关闭→退出：`SUMMARY exited=True rc=0 settings_alive=False PASS=True`）。
- **边界**：只修复「设置窗已打开后进入全屏」的自动隐藏一致性；不改全屏应用检测方式（仍看前台窗口矩形覆盖整屏且排除桌面壳），也不改变全屏期间用户显式双击托盘新开设置窗的路径；只验 QBan 模型、450×660、单显示器 1920×1080、置顶无边框 Tk 模拟全屏，未测独占全屏游戏、多显示器/混合 DPI、设置窗隐藏期间被外部关闭的极端时序与代码签名。

## 打盹中在设置窗改选 Walk 并应用，醒来仍回到 Idle（v3.5.107-qban）

v3.5.98 把设置窗改成非模态后，`ShellUi::applySettings()` 在打盹时不再直接调用 `Model::setClip()`，而是通过 `notifyClipChoice()` 发 `clipCmd` 原子命令延后处理。`clipCmd` 的睡眠分支里 Walk 只打日志 `Clip: deferred while sleeping clip=walk`，没有写入 `napRestoreClip`；而 `holdNapBaseClip()` 只会从模型当前 clip（这里始终是 idle）推导暂存值，于是「选 Walk」既没有改变模型 clip，也没有记下恢复值，醒来后 `restoreNapBaseClip()` 空跑，仍停在 Idle。设置窗里改选 Walk 的保存意图在睡眠期间被静默丢失。v3.5.107 在 `clipCmd` 的睡眠 Walk 分支补上 `napRestoreClip = "walk"`。只改 `hosts/win-shell/main.cpp`。

- **缺陷（实测，v3.5.106 壳 `DB5A224C...`）**：`actions/reg_nap_clip_settings_v3607.summary.txt`（沿用 v3.5.87 回归探针）：Case A（已存 Walk→打盹→设置选 Idle）通过；Case B（Idle→打盹→设置选 Walk→Apply）`napB=('idle','blink') beforeB=0 appliedB=... clip=walk`，但醒来 `wakeB=('idle','open')`，日志只有 `Clip: deferred while sleeping clip=walk`，无 `Nap: base clip restored walk`，`PASS=False`。
- **修复**：`clipCmd` 睡眠分支 `names[index] == "walk"` 时先写 `napRestoreClip = "walk"` 再打延后日志；`idle` 分支原有 `napRestoreClip.clear()` 保留。壳 `whale3d.exe` 新 `3,809,432 B / 3E6470DF60F497D4593C8EED2FAC9912D1C471C05D4926293096CC4032568B6D`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_napclip_settings_final_v3607.summary.txt`：Case A 仍 `wakeA=('idle','open')`、Case B `wakeB=('walk','open')`，日志出现 `Clip: deferred while sleeping clip=walk` → `Nap: base clip restored walk`，`PASS=True`；回归 `actions/reg_napclip_retoggle_v3607.summary.txt`（托盘打盹中 walk→idle→walk 再切，醒来仍恢复 walk，`PASS=True`）、`actions/reg_settings_walk_reset_v3607.summary.txt`（清醒时设置窗未改动 Apply 仍保持 Walk，`PASS=True`）、`actions/reg_settings_realkbd_v3607.summary.txt`（真实 `SendInput` 键盘 Shift+Tab 2007→2005、F4 展开下拉后 Down+Enter 只选值不应用、再 Enter 应用 Walk，`PASS=True`）。
- **边界**：只修复打盹中通过设置窗改选 Walk 后醒来不恢复的问题；不改打盹保持 idle 的姿态逻辑，也不改托盘切 clip 的原有路径；只验 QBan 模型、450×660、单显示器、ASCII 路径；未测多显示器/其它 DPI、三连以上 clip 切换与代码签名。

## `WHALE3D_WAVE=0` 兼容回退下启动问候标志永远不消费，环境微行为整体停摆（v3.5.106-qban）

`WHALE3D_WAVE=0` 是文档保留的 pre-0.76 兼容开关（关闭挥手 IK 包络）。但启动问候 `greetPending`、托盘问候 `trayGreet` 和延后问候 `wakeGreetPending` 的消费逻辑全部写在 `if (aimModel && waveOn)` 块内：关闭挥手（或没有可用 aim 模型）后，`greetPending` 在 4 秒后不会被清掉，一直保持 `true`；而 ambient 调度器的 `busy` 条件包含 `greetPending`，导致 ambient 的 glance/perk/sway 永久不触发。v3.5.106 在挥手路径不可用时显式消费/取消这三个一次性标志并记录日志，让 ambient 调度恢复。仅改 `hosts/win-shell/main.cpp`。

- **缺陷（实测，v3.5.105 壳 `041CAC64...`）**：`WHALE3D_WAVE=0`、`GREET=1`、`AMBIENT=1`、`AMBIENT_FIRST=4.6`、`AMBIENT_GAP=0.9`，启动 8.6 秒后 `actions/bug_waveoff_ambient_baseline_v3606.summary.txt`：`ambient_count=0`、`greet_skip_logged=False`、`PASS=False`，无任何 `Ambient:` 或问候跳过日志。
- **修复**：在 `if (aimModel && waveOn)` 前新增 `if (!(aimModel && waveOn))` 分支：`trayGreet` 命中打印 `Greet: ignored (wave unavailable)`；`greetPending && t >= 4.0f` 清标志并打印 `Wave: greeting skipped (wave unavailable)`；`wakeGreetPending` 清标志并打印 `Greet: cancelled (wave unavailable)`。壳 `whale3d.exe` 新 `3,808,920 B / DB5A224C94AD39A62ED2C2BECEAB946DA1745103EE3BE5645EC822B2376CD12B`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_waveoff_ambient_final_v3606.summary.txt`：`Wave: greeting skipped (wave unavailable)`、3 条 ambient（glance/sway/glance）、`ambient_count=3`、`PASS=True`；回归 `actions/reg_v3606_greet_on.summary.txt`（默认 WAVE=1 仍 `Wave: triggered by greeting` 且后续 ambient 2 条，`PASS=True`）、`actions/reg_v3606_waveoff_tray.summary.txt`（WAVE=0 托盘问候被消费并记 `Greet: ignored (wave unavailable)`，后续 ambient 3 条，`PASS=True`）。
- **边界**：只修复挥手路径不可用时问候标志不消费导致 ambient 卡死；不改默认 WAVE=1 的问候/挥手/粒子表现，也不让 WAVE=0 补出挥手；只验 QBan 模型、450×660、单显示器、ASCII 路径；未测无有效 aimModel 的真实模型、多显示器/其它 DPI 与代码签名。

## 醒来缓出窗口内按调试键 E，会睁开闭眼睡脸并永久切到笑脸（v3.5.105-qban）

v3.5.82 已让调试键 E 在打盹中忽略，并让打盹中的 B 立即维持闭眼；但没有覆盖醒来后的 0.28 秒坐姿缓出窗口。用户基础偏好保存为 Blink 时，托盘点一下叫醒后模型仍保持闭眼（`face=blink`）并开始缓出；若在缓出窗口内按 E，`Model::toggleSmile()` 会清掉闭眼并直接切到 `smile/open`，醒来后一直保持笑脸，和保存的 Blink 偏好及托盘勾选不一致。v3.5.105 在 `SDLK_E` 分支新增 `napPoseBlend > 0.0f` 判断：醒来缓出期间忽略 E，打印 `Face: key E ignored (waking)`，不改当前脸、不清活跃情绪跟踪；完全清醒后 E 仍按原逻辑切换表情。仅改 `hosts/win-shell/main.cpp`。

- **缺陷（实测，v3.5.104 壳 `C7A0FCFE...`）**：`WHALE3D_FACE=blink`，托盘打盹 1.3 秒后再次点打盹唤醒，延迟 60 ms 投递 E。`actions/bug_key_wake_e_baseline_v3605.summary.txt`：`nap_face=blink mid_face=blink after_face=smile`、`Nap: off reason=tray ... poseOut=blend`、`face: smile`、`PASS=False`。
- **修复**：`SDLK_E` 在 `napping` 之后、调用 `toggleSmile()` 之前增加 `else if (napPoseBlend > 0.0f)` 分支，仅记录 `Face: key E ignored (waking)`；打盹分支保留原 v3.5.82 行为（重持闭眼、清情绪跟踪并打印 `face: blink`），完全清醒分支保留 `toggleSmile()` 与 v3.5.77 跟踪清零。壳 `whale3d.exe` 新 `3,809,432 B / 041CAC6481582F874DB299672FE14A054BE58A575AD0BCDD32307164786706BA`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_key_wake_e_final_v3605.summary.txt`：`Face: key E ignored (waking)`、`nap_face=blink mid_face=blink after_face=blink`、`PASS=True`；回归 `actions/reg_v3605_awake_e.summary.txt`（完全清醒后 E 仍从 `open` 切到 `smile`，`PASS=True`）、`actions/reg_v3605_sleep_e.summary.txt`（打盹中 E 仍被忽略，`key_lines=['Face: key E ignored while sleeping', 'face: blink']`、`PASS=True`）。
- **边界**：只处理醒来缓出窗口内的 E；B 键原有 0.18–0.22 秒眨眼逻辑不变；不改变清醒状态 E 的调试切换语义，也不改变托盘/设置保存偏好；只验 QBan 模型、450×660、Blink/Open 偏好与托盘坐姿打盹；未测躺睡、打盹中连续按键、多显示器/其它 DPI 与代码签名。

## 主动“小太阳”微笑在开启免打扰后仍会残留约 1.6 秒（v3.5.104-qban）

低打扰规则里，DND/打字/全屏应立刻压掉主动行为。原实现只清除了待执行的侧目（`ambientLookUntil = -1`），但 ambient 的“perk”会写入独立的临时表情 `careFace = "smile"` 并持续 1.6 秒；在它到期前打开免打扰，微笑仍继续挂在脸上，直到 1.6 秒窗口自然结束。v3.5.104 新增 `careFaceAmbient` 标记区分“主动 ambient 微笑”和“用户主动照顾微笑”：仅当 ambient 微笑仍有效且 `quietNow`（DND / 打字输入区 / 全屏）成立时，立即恢复基础脸并清掉临时表情；用户自己点喂食/清洁/陪玩/工作产生的 2.4 秒表情不受影响。仅改 `hosts/win-shell/main.cpp`。

- **缺陷（实测，v3.5.103 壳 `54201BD6...`）**：`actions/bug_ambient_perk_dnd_baseline_v3604.summary.txt`：`Ambient: perk` 触发后立刻 `LowDisturb: dnd on`，`fps=` 的 `face=` 序列仍为 `['smile', 'open']`（微笑残留到 1.6 秒到期），没有取消日志，`PASS=False`；`actions/bug_ambient_perk_dnd_baseline_v3604_01_dnd_on_350ms.png` 可见 DND 已开仍为笑脸。
- **修复**：新增 `bool careFaceAmbient`；ambient 的 `perk` 置 `true`，用户 care 视觉、睡眠取消与自然到期都清零。`quietNow` 分支命中时对 ambient 微笑立即调用 `applyFaceModeWithBlinkHold` 恢复 `careRestoreFace/ui.facePref`，清空 `careFace/careRestoreFace/careFaceUntil`，并打印 `Face: ambient care cancelled (low-disturb) rest=... emotion=...`。壳 `whale3d.exe` 新 `3,808,920 B / C7A0FCFEF76331CD945B0DEDC0728B2DB81842FF036FD562CBC74356FC2402FE`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_ambient_perk_dnd_final_v3604.summary.txt`：`cancel_log=True`、`faces_after_dnd_on=['open']`、`PASS=True`，脸部对比 `actions/bug_ambient_perk_dnd_final_v3604_face_zoom.png`。回归 `actions/reg_v3604_care_dnd.summary.txt`：DND 开启时用户主动喂食仍 `mid_faces=['smile']`，2.4 秒后恢复 `open`，`ambient_cancel=False PASS=True`；`actions/reg_v3604_ambient_glance_dnd.summary.txt`：DND 关闭后 `stale_look=0 max_weight=0.00`。
- **边界**：只取消“主动 ambient 微笑”的残留；不改变用户主动照顾、打招呼/挥手等显式命令的既有表现，也不回滚已生成粒子；`quietNow` 只覆盖 DND、输入区打字、全屏三类；只验 QBan 模型、450×660、单显示器、英文/ASCII 路径的 Q版包；未测多显示器/其它 DPI、真实键盘输入法边界与代码签名。

## 设置窗未改动任何选项直接点 Apply，会悄悄把 Walk 基础动画重置回 Idle（v3.5.103-qban）

引擎 `Model::setAnimator("self")` 会把 `activeClip` 重置为 0（Idle）。设置窗 `applySettings()` 原先每次点 Apply 都无条件调用 `model_->setAnimator(animatorKey)`，而后续 `applyClip` 只在 `modelChanged || clipKey != clipPref_` 时才重新应用动画。用户保存 Walk 基础动画后打开设置、什么都不改直接点 Apply：状态行仍打印 `Settings applied: ... clip=walk`，托盘/设置显示也还是 walk，但实际模型已被静默重置成 Idle，`fps=` 日志的 `clip=` 从 walk 变成 idle。v3.5.103 只在 `modelChanged || animatorKey != model_->animatorName()` 时才调用 `setAnimator`，并在 `animatorChanged` 时强制重新应用选中的 clip，未改引擎/模型。

- **缺陷（实测，v3.5.102 壳 `ADEC0604...`）**：启动参数 `WHALE3D_CLIP=walk`，`fps=` 日志 `clip=walk`；打开设置窗，不改任何选项，点 Apply。`actions/bug_settings_apply_walk_reset_baseline_v3603.summary.txt`：`Settings applied: ... clip=walk ... animator=self ok=1`，但 `BEFORE=walk AFTER=idle`，`SUMMARY ... PASS=False`。
- **修复**：只改 `hosts/win-shell/shell_ui.cpp` 的 `applySettings()`：新增 `animatorChanged = modelChanged || animatorKey != model_->animatorName()`；仅在 `animatorChanged` 时调用 `model_->setAnimator(animatorKey)`；`applyClip` 条件增加 `animatorChanged`，切采样器后重新应用 clip 偏好。壳 `whale3d.exe` 新 `3,807,384 B / 54201BD636D256EC631D6187A64B91CA0B5C6A5982C01CCFC7048884395A28B6`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_settings_apply_walk_reset_final_v3603.summary.txt`：`SETTINGS_WINDOW=True BEFORE=walk AFTER=walk`、`Settings applied: ... clip=walk ... ok=1`、`SUMMARY before=walk after=walk applied=2 PASS=True`；回归 `actions/reg_v3603_settings_status_tray_v3590.summary.txt`（`PASS=True`）、`actions/reg_v3603_settings_stale_tray_v3588.summary.txt`（`PASS=True`）。
- **边界**：只修复“未改变采样器时 Apply 不再重置基础 clip”；不改变模型切换、睡眠期间延迟应用 clip/face 的既有逻辑；只验 QBan 模型、`WHALE3D_CLIP=walk`、未改动设置的 Apply、450×660 与单显示器；未测 ozz 采样器（本构建不可用）、多显示器/其它 DPI、代码签名。

## 醒来缓出窗口内点击头部，第二下被直接丢弃（v3.5.102-qban）

打盹/躺睡中真实鼠标点头部会唤醒，并把 9 颗 Heart 粒子与挥手延后到 `napPoseBlend` 0.28 s 姿态缓出结束。v3.5.39 为了避免在坐姿缓出中立刻挥手/喷心，新增了 `head && !napping && napPoseBlend > 0` 的 `Pat: ignored (waking)` 早退分支，于是缓出窗口内的第二下真实点头被整次丢弃：既不累计 Heart，也不结算摸头照顾统计。身体点击在同一窗口却会延后恢复（v3.5.101 计数），两者行为不一致。v3.5.102 移除该早退，把睡着或缓出中的头部点击都计入 `wakePatPending` 计数；缓出结束且非繁忙时按次数循环生成 9 颗 Heart，并只触发一次延后挥手，日志 `Pat: visuals resumed (bursts=N)`；睡眠中/繁忙取消时清零计数并保留原日志。

- **缺陷（实测，v3.5.101 壳 `BAD2209D...`）**：`actions/bug_wake_head_double_baseline_v3602.summary.txt`：打盹中真实鼠标在头部坐标 `x=225,y=430` 连点两次，第一下 `pick: joint=Head kind=head`、`Pat: deferred (waking)`；第二下 `Pat: ignored (waking)`，`SUMMARY deferred=1 resumed=0 bursts2=0 PASS=False`。
- **修复**：`hosts/win-shell/main.cpp`：`wakePatPending` 由 `bool` 改为 `int` 计数；删除 waking 忽略分支，头部点击在 `napping || napPoseBlend > 0` 时一律 `+= 1` 并 `Pat: deferred (waking)`；缓出结束且非繁忙取 `bursts` 清零，循环 `spawnBurst(0.0f, 1.47f, -0.06f, FxSystem::Heart, 9)` `bursts` 次，`waveOn` 时触发一次 `waveUntil` 并日志 `Wave: triggered by head pat (deferred)`，同时打印 `Pat: visuals resumed (bursts=N)`；`waveOn=0` 保持既有 `Pat: visuals resumed (wave=off)` 日志且不触发挥手。壳 `whale3d.exe` 新 `3,807,384 B / ADEC0604DD28BF36BB33BA030CF8216E7519DFA69611DCB222B127135CB016DA`（`wg3d.dll` 仍 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_wake_head_double_final_v3602.summary.txt`：两次 `pick: joint=Head kind=head`、两次 `Pat: deferred (waking)`、`Pat: visuals resumed (bursts=2)`、`SUMMARY deferred=2 resumed=1 bursts2=1 PASS=True`；`actions/reg_v3602_waveoff_pat.summary.txt`（`wave=off` 时不触发挥手、`ok=True`）、`actions/reg_v3602_waveoff_body.summary.txt`（身体延后 `ok=True`）、`actions/reg_v3602_wake_body_double_v3601.summary.txt`（身体两连点 `PASS=True`）、`actions/reg_v3602_wake_care_overlap_v3600.summary.txt`（照顾两命令 `PASS=True`）。
- **边界**：只影响醒来缓出窗口内头部点击的延后反馈；不改变摸头冷却/统计规则（每下点击仍即时尝试结算照顾），不改变身体点击与照顾命令队列；只验 450×660、QBan 模型、`open` 偏好、单显示器和真实鼠标两次点击坐标（`y=430`）；未测三连及以上连点、150×220/多显示器/其它 DPI、代码签名。

## 醒来缓出窗口内连续两次身体点击，第二次粒子反馈被合并丢失（v3.5.101-qban）

打盹/躺睡中点击头部或身体会先唤醒，并把爱心/圆环粒子延后到 `napPoseBlend` 0.28 s 姿态缓出结束。v3.5.51 用单个 `bool wakeBodyPending` 记录身体点击，但缓出窗口内连续点两次身体（真实鼠标两次点击均 `pick: joint=spine kind=body`、两次 `Tap: deferred (waking)`）只恢复一次 `Tap: visuals resumed` 与一次 5 颗 Circle 粒子，第二次点击的反馈被合并丢弃。v3.5.101 将 `wakeBodyPending` 改为计数 `int`，每次延后 `+= 1`，缓出结束且非繁忙时按次数循环 `spawnBurst(..., FxSystem::Circle, 5)` 并打印 `Tap: visuals resumed (bursts=N)`；睡眠中/繁忙取消时清零计数，日志语义与 v3.5.51 一致。只改壳 `hosts/win-shell/main.cpp`，未改引擎 DLL 与模型。

- **缺陷（实测，v3.5.100 壳 `E354726F...`）**：`actions/bug_wake_body_double_baseline_v3601b.summary.txt`：打盹中真实鼠标在身体坐标连点两次，日志两次 `pick: ... kind=body`、两次 `Tap: deferred (waking)`，但只有一次 `Tap: visuals resumed`，`SUMMARY deferred=2 resumed=1 bursts2=0 PASS=False`。
- **修复**：`wakeBodyPending` 改 `int` 计数，延后点击 `+= 1`；缓出结束取 `bursts` 并清零，非繁忙时循环 `spawnBurst(0.0f, 1.18f, -0.06f, FxSystem::Circle, 5)` `bursts` 次并日志 `Tap: visuals resumed (bursts=N)`；取消路径零值复位。壳 `whale3d.exe` 新 `3,807,384 B / BAD2209DAC2DA66FB3C6BAE209D4610E351ADFCD2060DBDE366146B3B9929456`（`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_wake_body_double_final_v3601.summary.txt`：`Tap: visuals resumed (bursts=2)`、`deferred=2 resumed=1 bursts2=1 PASS=True`；`actions/reg_v3601_nap_body_drag.summary.txt`（缓出中拖拽取消 `Tap: cancelled (busy)`、`resumed=False ok=True`）、`actions/reg_v3601_body_awake.summary.txt`（清醒身体点击即时反馈 `deferred=False ok=True`）均通过。
- **边界**：只保证缓出窗口内多次身体点击各自恢复 5 颗 Circle 粒子，不改变头部摸头逻辑、不新增数值/冷却；计数只在单次缓出窗口内累计，窗口前/后的点击即时或另行处理；只验 450×660、QBan 模型、`open` 偏好、单显示器与真实鼠标两次点击坐标（`y=520`）；未测三连及以上连点、多显示器/其它 DPI、代码签名。

## 睡眠醒来缓出窗口内连续两个照顾动作，第一个动作的视觉被覆盖（v3.5.100-qban）

`trayNap`/`trayLie` 睡眠中成功执行照顾动作会先 `endNap` 唤醒，并把粒子、冲量、临时表情、玩耍挥手等视觉延后到 `napPoseBlend` 0.28 s 姿态缓出结束。原实现用单个 `int wakeCarePending` 保存待播放命令：缓出窗口内先点「喂食」再点「陪她玩球」，两次 `Care: feed ok`、`Care: play ok` 与两次 `Care: deferred (waking)` 都成立，但后一次把前一次覆盖，最终只出现一次 `Care: visuals resumed` 与玩耍的挥手/爱心，喂食的心形粒子被静默丢掉。v3.5.100 将单槽改为按顺序保存全部已接受命令的 `std::vector<int> wakeCarePending`，缓出结束且非繁忙时逐个打印 `Care: visuals resumed` 并调用 `applyCareVisual()`；缓出期间再次入睡则清空并记一次 `Care: cancelled (sleeping)`，有拖拽/转圈/跳跃/空投占用时取消整批并记一次 `Care: cancelled (busy)`。只改壳 `hosts/win-shell/main.cpp`，未改引擎 DLL 与模型。

- **缺陷（实测，v3.5.99 壳 `6742F92F...`）**：`actions/bug_wake_care_overlap_baseline_v3600.summary.txt`：打盹中先发喂食 1017，40 ms 后发陪玩 1019，日志 `feed_ok=True play_ok=True deferred=2 resumed=1 play_wave=True PASS=False`，第一个动作视觉被后一个覆盖。
- **修复**：`wakeCarePending` 改为 `std::vector<int>`，受理时 `push_back(cmd)`；缓出结束复制清空后按受理顺序逐个 `applyCareVisual(cmd, t)`；睡眠/繁忙取消路径语义不变。壳 `whale3d.exe` 新 `3,807,896 B / E354726F7207C640022E1C2DC862D074F5064C92F4231A9A6917E47E0FFA6141`（`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_wake_care_overlap_final_v3600.summary.txt`：同样喂食+陪玩序列现在 `deferred=2 resumed=2 play_wave=True PASS=True`；`actions/reg_v3600_nap_care_fade.summary.txt`（单次陪玩缓出：`deferred → self joint overrides cleared → resumed → Wave: triggered by care play`）、`actions/reg_v3600_nap_care_drag.summary.txt`（缓出期间拖拽取消：`Care: cancelled (busy)`、`resumed=False`）、`actions/reg_v3600_waveoff_wake_care.summary.txt`（`WHALE3D_WAVE=0` 仍恢复粒子与笑脸 `RESULT PASS`）均符合预期。
- **边界**：只处理缓出窗口内多个**已受理**照顾命令的视觉不再互相覆盖；每个命令仍按“粒子/冲量/临时表情/玩耍挥手”顺序执行，多个动作共用同一个 2.4 s 临时表情窗口（最后受理的 careFace 生效），不新增冷却、不改数值/金币/存档；只验 450×660、QBan 模型、`open` 偏好、单显示器与 `WM_COMMAND` 模拟托盘命令；未测真实鼠标托盘连点、三连及以上命令、多显示器/其它 DPI、代码签名。

## 活跃 surprised 的照顾日志省略情绪名与命令强度，易误判为幽灵情绪（v3.5.99-qban）

本轮先按“单发 `surprised@0.90` 后 release 420 ms 会自然衰减，`emotionFaceActive()` 却仍为真”的假设写了探针。实测推翻了这个前提：`Model::applyEmotion("surprised", 0.9)` 把 `morphSurpriseTarget` 设为 0.9，`releaseMs` 只在目标降到 0 后控制淡出速度；没有收到 `neutral@0` 等新命令时，惊讶睁眼/张嘴/抬眉的 morph 会一直保持，并非“链路通了但壳状态残留”。抓帧对比（`actions/diag_surprised_hold_v3599_face_sheet.png`）中，发 `surprised@0.90` 后 1.7 s 及喂食后 1.6 s 仍是明显惊讶脸，发 `neutral@0` 后才回落基础 `open`。因此 `emotionFaceActive()` 对 `surprised` 追踪最近命令强度是符合引擎语义的，本轮**不修改**该判定，也不把喂食被 `care entry kept active emotion` 跳过当作行为缺陷。

真正遗留的是诊断信息缺失：旧日志只打印 `emotion=0.000 face=open`，而 `emotionIntensity()` 只反映正向微笑层、`faceName()` 不返回 `surprised`，排查时看不到“当前持有的是 surprised、命令强度 0.90”，这正是本轮误判的直接来源。v3.5.99 在 `Face: care entry kept active emotion` 与 `Face: care expiry kept active emotion` 两条日志中补充 `name=<emotionName>` 与 `cmd=<lastEmotionCommandIntensity>`，并在 `emotionFaceActive()` 上方注明单包保持语义；未改判定条件、未改情绪/照顾/表情行为，未改引擎 DLL 与模型。

- **缺陷（实测，v3.5.98 壳 `B1C5A87D...`）**：`actions/bug_surprised_care_log_baseline_v3599.summary.txt`：单发 `surprised@0.90` 等待 1.7 s 后喂食，入口日志 `Face: care entry kept active emotion (emotion=0.000 face=open care=smile)`、到期日志 `Face: care expiry kept active emotion (emotion=0.000 face=open care=smile rest=open)`，缺少情绪名与命令强度，`entry_ok=False expiry_ok=False PASS=False`。
- **前提核验**：`actions/diag_surprised_hold_v3599.summary.txt` 记录 1.7 s 后 `face=open` 但抓帧仍为惊讶 morph，喂食不改变惊讶脸；`neutral@0.0` 后 `Face: restored open after emotion release (pref=open)`。旧 `actions/bug_surprised_stale_care_baseline_v3599.summary.txt` 的 `PASS=False` 是探针把“单包应自然衰减”写进断言造成的假阳性，不是产品缺陷。
- **修复**：`hosts/win-shell/main.cpp` 两条 kept-active 日志加 `name=%s cmd=%.2f`，并补充单包保持语义注释；壳 `whale3d.exe` 新 `3,806,360 B / 6742F92FE7DEC7394052033BF98210AF743132E75C03D40EE1039E16FC09DE22`（`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`、QBan 模型 `B8D0FB5E...` 未动）。
- **正反实测**：`actions/bug_surprised_care_log_v3599.summary.txt`：入口 `name=surprised cmd=0.90 care=smile`、到期 `name=surprised cmd=0.90 care=smile rest=open`，`PASS=True`；`actions/reg_v3599_manual_face_surprised.summary.txt`（惊讶中手动选 Open 后喂食显示 `smile` 并按时回 `open`）与 `actions/reg_v3599_surprised_nap_wake_care.summary.txt`（惊讶中打盹→醒来→喂食）均 `PASS=True`。
- **边界**：行为与 v3.5.98 完全一致，仍保持“单包 `surprised` 持续到 `neutral@0` 释放”的协议语义；本版只提升日志可诊断性，不调整 `surprised` 视觉强度，不扩照顾优先级；只验证 450×660、QBan 模型、`open` 偏好、单显示器；未复测真实键盘、多显示器/其它 DPI 或代码签名。

## 设置窗模态循环冻结主循环，打开期间停止渲染且 UDP 情绪不响应（v3.5.98-qban）

`ShellUi::showSettings()` 原先在 `CreateWindowExW` 后自己跑一个嵌套 `GetMessageW` 模态循环，主帧循环被整体阻塞：设置窗打开期间不再渲染、不再输出 `fps` 日志、UDP 情绪包也不处理；关闭设置后的首个性能统计帧 `frame_last_ms` 约 860 ms（只是主循环停摆期间的时间差）。v3.5.98 将设置窗改为非阻塞：`showSettings()` 创建并显示窗口后立即返回，主循环继续渲染与处理 UDP/环境/照顾逻辑；主宠物窗口仍 `EnableWindow(FALSE)` 保持模态输入语义，关闭时恢复。为保留键盘导航，给设置窗子控件装了轻量子类，仅把 `Tab`/`Enter`/`Esc`（下拉框未展开时）交给 `IsDialogMessageW`，方向键仍由控件自身处理（避免抢走下拉开框选值）；下拉展开时按键交还控件。另在打盹/躺睡时从设置窗点「应用」不再直接写模型 clip/face，而是走既有 `clipCmd`/`faceCmd` 原子命令由主循环延后处理（日志 `Face: deferred while sleeping face=... (settings)`），避免非模态后眼皮被设置窗直接顶开或睡姿下切 walk。仅改壳 `hosts/win-shell/shell_ui.cpp`，未改引擎 DLL、模型与主循环源代码。

- **缺陷（实测，v3.5.97 壳 `E13DBDF6...`）**：`actions/bug_settings_modal_baseline_v3598.summary.txt`：设置窗保持打开 2.29 s 期间 `FPS_LINES_WHILE_SETTINGS_OPEN=0`、向 UDP 端口发 `happy@0.90` 后 `EMOTION_HAPPY_WHILE_OPEN=0`、`SUMMARY fps_idle=1 fps_during=0 emotion_during=0 settings_open=True PASS=False`；旧回归 `actions/bug_settings_apply_emotion_fixed_v3579.summary.txt` 也记录关闭设置首帧 `max_frame_last_ms=860.03`。
- **修复**：`shell_ui.cpp` 移除 `showSettings()` 的嵌套 `GetMessageW` 循环与 `EnableWindow(hwnd_, TRUE)` 收尾；新增文件内 `g_settingsWindow` 与 `settingsChildProc` 子类（`createChild`/`createCombo` 创建后安装），焦点控件收到 `Tab`/`Enter`/`Esc` 时构造 `MSG` 调用 `IsDialogMessageW(g_settingsWindow, &m)`，下拉框已展开（`CB_GETDROPPEDSTATE`）则不拦截；`closeSettings()` / `WM_DESTROY` 清全局窗口句柄并重新启用主窗口；`applySettings()` 用 `napActive_`/`lieActive_` 判断睡眠，睡眠时 clip/face 只写原子命令，不直接改模型。未改引擎 `wg3d.dll` 与模型；壳 `whale3d.exe` 新 `3,806,748 B / B1C5A87D466BC2C7896DA1A4B913AC2022A3C2FDC8A05C32576F11345EE2DCCC`。
- **正反实测**：`actions/bug_settings_modal_final_v3598.summary.txt`：设置窗打开 2.34 s 期间 `FPS_LINES_WHILE_SETTINGS_OPEN=2`、`EMOTION_HAPPY_WHILE_OPEN=1`、`SETTINGS_STILL_OPEN=True`、`SUMMARY fps_idle=1 fps_during=2 emotion_during=1 settings_open=True PASS=True`；`actions/reg_v3598_settings_apply_emotion2.txt`：活跃 happy 中直点应用仍保留情绪，`max_frame_last_ms=26.85 PASS=True`（此前 860.03）；键盘 `actions/reg_v3598_settings_keyboard3.txt`：初始焦点 2007、Enter 触发应用、Tab 序列 `2001,2002,2003,2008,2004,2005,2007,2001`、Esc 关闭，`PASS=True`；方向键选值 `actions/reg_v3598_kbd_combo4.txt`：`before=0 after=1 applied=... clip=walk ... PASS=True`；其余 `actions/reg_v3598_settings_exit2.txt`、`reg_v3598_settings_controls2.txt`、`reg_v3598_settings_stale_tray2.txt`、`reg_v3598_face_nap_settings2.txt`、`reg_v3598_nap_clip_settings2.txt`、`reg_v3598_status_nap2.txt`、`reg_v3598_status_tray2.txt`、`reg_v3598_nap_face_apply2.txt`、`reg_v3598_face_nap_change.txt` 全部 `PASS=True`。
- **边界**：设置窗非模态后主循环持续运行，但主宠物窗口在设置窗打开期间仍被禁用并等待设置窗关闭，保留原有模态输入语义；键盘只转发 `Tab`/`Enter`/`Esc`（下拉框未展开时），未用真实键盘测试 `Shift+Tab` 与下拉展开时 `Enter` 选值；探针使用 `PostMessage` 投递按键；只验 450×660、QBan 模型、`open` 偏好、`CARE=0`、单显示器；未改 `surprised` 表现与代码签名。

## 发布脚本重建 zip 后不更新 .sha256，校验值停在旧包（v3.5.97-qban）

`build/qban_v1/_rebuild_release_zip.py` 只重写 `release/WhaleGirlQBan_v1.zip`，不更新同目录的 `release/WhaleGirlQBan_v1.zip.sha256`。只要本次发布改动了包内文件（例如 `Q版说明.md` 或壳 exe），新 zip 的 SHA-256 就与 sidecar 里的旧值不一致，用户按下载页/README 校验会失败。v3.5.95 与 v3.5.96 两轮都实际踩到：脚本跑完后 `WhaleGirlQBan_v1.zip.sha256` 仍保留上一版的 64 位哈希，只能手工改写；v3.5.97 修复构建脚本，在写完 zip 后立即计算 SHA-256 并写回 `sha256  WhaleGirlQBan_v1.zip\n`（87 B），让包与校验值始终同源生成；**未改壳/引擎 DLL/模型**。

- **缺陷（实测，v3.5.96 发布脚本）**：`_rebuild_release_zip.py` 末尾只打印 zip 字节数和条目清单，没有任何 sidecar 写入逻辑；在把 `Q版说明.md` 更新为 v3.5.97 后先用旧脚本重建 zip，sidecar 仍为 v3.5.96 的 `b1a92d6a...`，而新 zip 已是不同哈希，`_probe_release_sidecar_v3597.py` 记录 `STALE True PASS False`。
- **修复**：`_rebuild_release_zip.py` 在 `zipfile.ZipFile` 关闭后读取新 zip 字节，计算 `hashlib.sha256`，写入同目录 `release/WhaleGirlQBan_v1.zip.sha256`（小写哈希 + 两空格 + `WhaleGirlQBan_v1.zip` + 换行，87 B），并打印 `sha256` 与字节数。未改产品源码/壳/引擎/模型。
- **正反实测**：`_probe_release_sidecar_v3597.py` 修复前 `actions/bug_release_sidecar_baseline_v3596.summary.txt` 为 `STALE True PASS False`；修复后运行同一脚本重建 zip 与 sidecar，`actions/bug_release_sidecar_fixed_v3597.summary.txt` 为 `STALE False PASS True`；从 GitHub Release 回下载的 zip 与 sidecar 再做同样检查仍为 `PASS True`。
- **边界**：本轮只修发布脚本与说明文档，不改壳/引擎/模型/运行行为；脚本仍按固定文件清单与固定时间戳（2026-12-23 00:00:00）打包；只验证本机脚本与本次 GitHub 回下载资产，未模拟磁盘写满/权限拒绝等 sidecar 写入失败场景；未动 `surprised` 表现与代码签名。

## 托盘双击第一下就切换可见性，设置窗打开前出现瞬时隐藏/闪现（v3.5.96-qban）

v3.5.55 让托盘双击打开设置并在 `WM_LBUTTONDBLCLK` 时恢复第一次 `WM_LBUTTONUP` 已经翻转的可见性，但瞬时翻转仍发生在两次点击之间：桌宠可见时双击，第一下抬起窗口立刻隐藏，第二次点击 `WM_LBUTTONDBLCLK` 才恢复并打开设置；桌宠隐藏时双击则第一下抬起先闪出窗口，再立即隐藏。人体能感知这段“闪一下”。v3.5.96 改为单次点击延迟消抖：`WM_LBUTTONUP` 只记录 `trayClickPending_` 并启动 `GetDoubleClickTime()`（当前系统约 500 ms）的 `WM_TIMER`；`WM_LBUTTONDBLCLK` 到达则取消定时器直接 `showSettings()`，全程不碰可见性；只有定时器真正到期才执行一次单击切换。**未改引擎 DLL/模型/发布启动器**。

- **缺陷（实测，v3.5.95 壳 `DFE5015C...`）**：`_probe_tray_dbl_flicker_v3596.py` 通过 `kTrayMessage` 投递 `WM_LBUTTONDOWN/UP/DBLCLK` 并读 `IsWindowVisible`：`actions/bug_tray_dbl_flicker_baseline_v3595.summary.txt` 记录可见态双击 `before=1 after_up=0 during=1 after_close=1`、隐藏态双击 `before=0 after_up=1 during=0 after_close=0`，`PASS=False`；日志出现 `Tray visibility: visible=0` → `Tray: double-click restored visibility`，证明中间存在一次可见性翻转。
- **修复**：`shell_ui.h` 用 `trayClickPending_` 替代 `trayClickToggled_`/`trayPreClickVisible_`/`trayPreClickAutoHidden_`；`shell_ui.cpp` 新增 `kTraySingleClickTimer=1`，`handleWindowMessage()` 处理 `WM_TIMER`：到期且 `trayClickPending_` 时调用 `setWindowVisible(autoHidden_ ? true : !visible_)`；`WM_LBUTTONUP` 启动定时器并记 `Tray: single-click pending delay=... ms`；`WM_LBUTTONDBLCLK` `KillTimer` 后记 `Tray: double-click opens settings (single click cancelled)` 并打开设置，保留 `traySuppressNextUp_` 吞掉关闭设置后的尾随抬起。备份 `shell_ui.h.bak_v3596`、`shell_ui.cpp.bak_v3596`、`main.cpp.bak_v3596`；引擎 main commit `1d6b87c`（仅这两个文件，+33/-29 行）。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,805,377 B / SHA-256 `E13DBDF6331DA3F3723E5FC0C183EEEE1412E06C34C56FEA8F37EA5F41DB45B7`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_tray_dbl_flicker_baseline_v3595.summary.txt` `VISIBLE_DBL ... after_up=0`、`HIDDEN_DBL ... after_up=1`，`PASS=False`。
  - 修复后（`actions/bug_tray_dbl_flicker_fixed_v3596.summary.txt`）：可见态 `before=1 after_up=1 during=1 after_close=1`；单击 `early=1 late=0 late2=1`（延迟约 500 ms 后才切换）；隐藏态 `before=0 after_up=0 during=0 after_close=0`，`PASS=True`。
  - 真实鼠标回归：`_probe_tray_dbl_fix.py` 的 hidden/visible/single 三组全部符合预期（`actions/reg_tray_dbl_hidden_v3596.txt`、`reg_tray_dbl_visible_v3596.txt`、`reg_tray_dbl_single_v3596.txt`）：双击第一下抬起可见性不再变化，设置窗打开期间与关闭后保持原状态；单击仍可隐藏/显示；双击关闭后的下一次单击不再被吞（注：旧探针最后一次单击只等 0.5 s，v3.5.96 单击延迟约 500 ms，需把该等待改为 0.8 s）。
  - 旧回归：`actions/reg_v3596_tray_tip.txt`（tooltip）、`reg_v3596_kbd_combo.txt`（设置窗键盘/下拉应用）、`reg_v3596_dnd_menu.txt`（免打扰菜单文案与窗口可见）全部 `RESULT PASS`。
- **边界**：单击托盘图标现在要等系统双击时间（当前约 500 ms）到期后才切换显隐，这是与双击共用一个托盘图标按键的固有取舍；若用户在这段窗口内点第二次，系统按双击处理（打开设置）而不是连续两次单击。只验 450×660 QBan、`FACE=open`、`CARE=0`、`DYNAMICS=0`；真实鼠标回归覆盖本机托盘图标 rect `(1611,0)-(1643,48)`，但未录屏测肉眼闪动、未验 150×220/多显示器/其它 DPI、未动 `surprised` 表现与代码签名。

## 托盘 tooltip 不随 W/打盹等状态刷新，停在旧 clip/face（v3.5.95-qban）

托盘悬停提示（NIF_TIP）只在托盘命令/设置应用/免打扰切换等少数路径调用 `ShellUi::updateTrayTip()`，而主循环按 W 切 walk、打盹/唤醒、UDP 情绪等偏好变化每帧只经 `ShellUi::setClipPref()` 更新 `clipPref_`，不刷新 tooltip；且 `updateTrayTip()` 原本读取 live `model_->clipName()/faceName()`，与托盘的偏好勾选和设置状态行不一致。结果是按 W 后模型已经在走 `walk`，真实托盘 tooltip 仍显示 `idle · open`，直到开启免打扰等别的托盘动作间接触发刷新。v3.5.95 只改壳 `hosts/win-shell/shell_ui.h` 与 `shell_ui.cpp`：`setClipPref()` 仅在实际变化时调用 `updateTrayTip()`；`updateTrayTip()` 改为用 `clipPref_`/`facePref_`（带 null 兜底）拼提示，显示与托盘勾选/设置状态行一致的用户偏好（打盹期间仍显示保存的 walk/face，不显示临时 held idle/blink）；**未改引擎 DLL/模型/发布启动器**。

- **缺陷（实测，v3.5.94 壳 `DAF8CED7...`）**：`_probe_tray_tip_stale_v3595.py` 启动 450×660 QBan（`WHALE3D_FACE=open`、`WHALE3D_CARE=0`、`WHALE3D_DYNAMICS=0`），通过 Windows UI Automation 读真实 `SystemTray.NormalButton` Name：`actions/bug_tray_tip_baseline_v3594.summary.txt` 记录 `INITIAL TIP '鲸鱼娘 · 桌面宠物 鲸鱼娘 · idle · open'`、按 W 后日志 `CLIP_NOW walk` 但 `AFTER_W TIP '... 鲸鱼娘 · idle · open'`（陈旧）；开免打扰后 `AFTER_DND_ON TIP '... whale · walk · open · 免打扰'` 才被间接触发刷新，`clip_stale=True dnd_stale=False refresh_ok=True PASS=False`。
- **修复**：`shell_ui.h::setClipPref()` 改为空值/未变化直接返回，只有 `clip` 实际变化才更新 `clipPref_` 并调用 `updateTrayTip()`（避免每帧通知托盘）；`shell_ui.cpp::updateTrayTip()` 用 `clipPref_`/`facePref_` 并在为空时回退到 `model_->clipName()`/`faceName()`（再做 `idle`/`auto` 兜底）。备份同目录 `shell_ui.h.bak_v3595`、`shell_ui.cpp.bak_v3595`、`main.cpp.bak_v3595`；引擎仓库 main commit `1fb4fc0`（仅这两个文件，+15/-3 行）。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,804,294 B / SHA-256 `DFE5015CDFA3FE79C9233CE9B4550B36CA818D459D2A914E7C3A5F77BDB35A42`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_tray_tip_baseline_v3594.summary.txt` `AFTER_W TIP '... idle · open'`、`clip_stale=True PASS=False`。
  - 修复后：`actions/bug_tray_tip_fixed_v3595.summary.txt` `INITIAL TIP '... idle · open'` → 按 W `AFTER_W TIP '... walk · open'` → 开免打扰 `AFTER_DND_ON TIP '... walk · open · 免打扰'` → 强制 wander 刷新后不变，`clip_stale=False dnd_stale=False refresh_ok=True PASS=True`。
  - 偏好一致性回归：`_probe_tray_tip_face_reg_v3595.py` + `actions/reg_tray_tip_face_v3595.summary.txt`：初始 `idle · open` → 托盘 Face Smile 后 `idle · smile` → 打盹（日志 `Nap: on ... face=blink`）期间 tooltip 保持 `idle · smile` → 唤醒（face 尾部 `smile`）后仍 `idle · smile`，`PASS=True`。
  - 旧回归：`actions/reg_status_tray_v3595.txt`（设置窗状态行+托盘同步）、`actions/reg_kbd_combo_v3595.txt`（设置窗键盘/下拉 Enter 应用）、`actions/reg_dnd_menu_v3595.txt`（免打扰菜单文案与窗口可见）全部 `RESULT PASS`。
- **边界**：tooltip 现展示用户偏好而非瞬时 live 状态，因此打盹/临时 blink 或 UDP 临时情绪期间不会在 tooltip 里闪现临时 `blink/smile`（与托盘勾选/设置状态行一致，为有意取舍）；只读真实 UIA tooltip 文本、未做悬停截屏像素断言；只验 450×660 QBan、`FACE=open`、`WHALE3D_CARE=0`、`WHALE3D_DYNAMICS=0` 与 `PostMessage` 托盘命令，未验真实鼠标托盘点选、150×220、多显示器/其它 DPI；未动 `surprised` 表现与代码签名。

## 发布包快捷方式写死开发机绝对路径，解压到别处无法启动（v3.5.94-qban）

`WhaleGirlQBan_v1.zip` 根目录原有的 `启动鲸鱼娘.lnk` 是从发布目录生成的 Windows 快捷方式，内部保存的是开发机绝对路径 `F:\WhaleGirlPet\release\WhaleGirlQBan\3d\whale3d.exe`，工作目录同为绝对路径，图标还指向旧 `WhaleGirlLoli` 目录。用户把 zip 解压到别的目录或别的电脑后双击该快捷方式，要么找不到目标，要么在本机仍启动旧目录里的那一份，不是解压目录里的新副本。v3.5.94 用便携批处理 `启动鲸鱼娘.bat` 替换 `.lnk`：`cd /d "%~dp03d"` 设定工作目录，再用 `%~dp0` 启动同目录 `3d\whale3d.exe`，不写任何绝对路径；**未改壳/引擎/模型**。

- **缺陷（实测，v3.5.93 下载包解压到 `build/qban_v1/_release_dl_v3593_ex`）**：`_probe_shortcut_portable_v3594.py` 读取包内快捷方式，`actions/bug_launcher_portable_baseline_v3593.summary.txt` 记录 `LNK_TARGET F:\WhaleGirlPet\release\WhaleGirlQBan\3d\whale3d.exe`、`LNK_WD F:\WhaleGirlPet\release\WhaleGirlQBan\3d`、`LNK_ICON F:\WhaleGirlPet\release\WhaleGirlLoli\3d\whale3d.exe,0`、`LNK_INSIDE_PACKAGE False`、`LNK_LEGACY_ICON True`、`BAT_EXISTS False`、`PASS=False`。
- **修复**：发布目录新增 60 字节 UTF-8 无 BOM 的 `启动鲸鱼娘.bat`（`cd /d "%~dp03d"` + `start "" "%~dp03d\whale3d.exe"`），旧 `.lnk` 移出发布包并备份到 `build/qban_v1/backup_launcher_v3594/`；`_rebuild_release_zip.py` 改为打包 `.bat`，`Q版说明.md` 启动方式与内容清单同步改为 `.bat`。
- **正反实测**：
  - 修复前：`actions/bug_launcher_portable_baseline_v3593.summary.txt` 为 `bat_ok=False lnk_absent=False inside=False legacy_icon=True PASS=False`。
  - 修复后（发布目录与 zip 解压目录）：`actions/bug_launcher_portable_fixed_v3594.summary.txt`、`actions/v3594_zip_launcher_package.summary.txt` 均为 `BAT_EXISTS True`、`BAT_CD_OK True`、`BAT_START_OK True`、`LNK_EXISTS False`、`GOOD_LAUNCHER True PASS=True`。
  - 便携启动实测：把 zip 解压到含空格与中文的独立目录、从无关工作目录用 `cmd /c` 运行 `启动鲸鱼娘.bat`，`actions/v3594_zip_launcher_launch.summary.txt` 验证启动的 `whale3d.exe` 路径位于该解压目录、日志出现 `Model loaded: ...` 与 `Hit mask ready`、窗口可见；关闭测试实例后无残留。
- **边界**：只替换包根启动器并同步说明，不改壳/引擎/模型与程序行为；便携实测覆盖 Windows 10/11 桌面、同一台机器不同目录（含空格/中文路径）与无关当前工作目录，未在第二台未装开发环境的电脑或其它系统代码页实机验证；未动 `surprised` 表现与代码签名。

## 已发布 v3.5.92 的 Q版说明仍写旧免打扰文案，与包内实际菜单不一致（v3.5.93-qban）

v3.5.92 只修正了壳 `showTrayMenu()` 的菜单文案（`免打扰（隐藏桌宠）` → `免打扰（静默主动行为）`），但打包进 `WhaleGirlQBan_v1.zip` 的 `Q版说明.md` 里，低打扰功能说明仍写旧菜单名并称“文案保留旧名以免用户找不到”；历史托盘真鼠标测试记录也只写旧菜单名，导致 v3.5.92 发布包的说明与实际菜单不一致。v3.5.93 只更新说明与历史记录表述，**未改壳/引擎/模型**。

- **缺陷（实测，v3.5.92 下载包内 `Q版说明.md`）**：`_probe_doc_dnd_label_v3593.py` 读取下载包解压出的说明，`actions/bug_doc_dnd_baseline_v3592.summary.txt` 记录 `feature_ok=False mouse_ok=False PASS=False`；功能段仍写「免打扰（隐藏桌宠）」+「文案保留旧名」，历史真鼠标记录仍只写旧菜单名。
- **修复**：功能段改为「托盘菜单可勾选『免打扰（静默主动行为）』」；历史真鼠标记录加注“以下为 v3.5.25 历史实测（当时文案为旧名，现菜单文案已改为『免打扰（静默主动行为）』）”；两者同步到发布目录 `release/WhaleGirlQBan/Q版说明.md`。未改 `shell_ui.cpp`、`main.cpp`、`wg3d.dll`、`whale_girl_qban.wgm`。
- **正反实测**：修复后 `_probe_doc_dnd_label_v3593.py` 对打包后的 `Q版说明.md` 运行，`actions/bug_doc_dnd_fixed_v3593.summary.txt` 记录 `feature_ok=True mouse_ok=True PASS=True`；菜单文字仍由 `actions/bug_dnd_menu_fixed_v3592.summary.txt` 证明为 `免打扰（静默主动行为）`。
- **边界**：本轮是文档与发布包一致性修复，不改变 DND 行为；未重跑真实鼠标右键托盘（历史实测仍标为 v3.5.25 证据），未改 `surprised` 表现与代码签名。

## 托盘“免打扰”菜单文案承诺隐藏桌宠，实际只静默主动行为（v3.5.92-qban）

托盘菜单的免打扰项一直写作“免打扰（隐藏桌宠）”，但低打扰规则与 `applyVisibility()` 的实际语义是**只静默主动气泡/主动动作/非用户触发音频，不隐藏窗口**（隐藏由“隐藏窗口”或全屏自动让位负责）。用户点下后桌宠仍在原地可见，文案与行为矛盾，容易被误判为开关失效。修复只改壳 `hosts/win-shell/shell_ui.cpp` 的 `showTrayMenu()` 文案为“免打扰（静默主动行为）”，DND 状态、持久化与行为未改。

- **缺陷（实测，v3.5.91 壳 `0F4C6972...`）**：`_probe_dnd_menu_label_v3592.py` 向主窗口投递托盘回调 `kTrayMessage`+`WM_RBUTTONUP`，用 `FindWindow("#32768")`+`MN_GETHMENU` 读取真实弹出菜单项；`actions/bug_dnd_menu_baseline_v3591.summary.txt` 记录 `DND_TEXT 免打扰（隐藏桌宠）`、`VISIBLE_AFTER_DND True`、`DND_LOG LowDisturb: dnd saved=1`、`PASS=False`。
- **修复**：`showTrayMenu()` 的 `ID_TRAY_DND` 菜单文案改为 `L"免打扰（静默主动行为）"`，并补注释说明隐藏只属于 `ID_TRAY_SHOW`/全屏自动让位。备份 `main.cpp.bak_v3592`、`shell_ui.cpp.bak_v3592`、`shell_ui.h.bak_v3592`；引擎仓库 commit `9239d59`（+4/-1 行，仅 `shell_ui.cpp`）。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,803,782 B / SHA-256 `DAF8CED7051ECE049255617BADC4202F7021A0F0F30FCB10400C97C678616A61`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_dnd_menu_baseline_v3591.summary.txt` `DND_TEXT 免打扰（隐藏桌宠）`、`VISIBLE_AFTER_DND True`、`good_label=False PASS=False`。
  - 修复后：`actions/bug_dnd_menu_fixed_v3592.summary.txt` `DND_TEXT 免打扰（静默主动行为）`、`VISIBLE_AFTER_DND True`、`good_label=True PASS=True`，且 DND 打开后窗口仍 `IsWindowVisible=True`、日志 `LowDisturb: dnd saved=1`。
  - 回归：`actions/reg_v3592_keyboard.summary.txt`、`reg_v3592_status_tray.summary.txt`、`reg_v3592_stale_tray.summary.txt`、`reg_v3592_apply_emotion.summary.txt`、`reg_v3592_controls.summary.txt`、`reg_v3592_exit.summary.txt` 全部 `RESULT PASS`；另 `_probe_settings_keyboard_combo_v3592.py` 验证设置窗 Tab 到 Clip 下拉后方向键 Down 将 `CB_GETCURSEL` 从 `0` 改到 `1`、Enter 应用日志 `clip=walk ... ok=1 PASS=True`。
- **边界**：探针用 `PostMessage` 触发托盘回调并读取真实菜单 `HMENU`，未做真实鼠标右键托盘图标与勾选像素截图；DND 静默主动行为本身未改，沿用既有低打扰回归；只验 450×660、QBan 模型、初始 `open`、`WHALE3D_CARE=0`、自定义 `WHALE3D_DND_FILE`，未测 150×220、多显示器/其它 DPI；未动 `surprised` 表现与代码签名。

## 设置窗无法用键盘操作：Tab 不切焦点、Esc 不关闭、Enter 不应用（v3.5.91-qban）

设置窗是壳层自建 Win32 模态窗口，但 `showSettings()` 的模态循环只做 `TranslateMessage`/`DispatchMessageW`，没有 `IsDialogMessageW`；且四个下拉框与“应用/关闭”按钮创建时都没带 `WS_TABSTOP`（只有“过渡”输入框带）。结果打开设置窗后初始焦点为 0，按 Tab 焦点原地不动，按 Esc 关不掉窗口，按 Enter 也不会触发默认“应用”，键盘用户无法操作。修复只改壳 `hosts/win-shell/shell_ui.cpp`：`createCombo()` 与“应用/关闭”按钮补 `WS_TABSTOP`；`showSettings()` 显示后把初始焦点交给模型下拉，并在模态循环里先 `IsDialogMessageW(settings_, &msg)`；`handleSettingsMessage()` 兼容 `IDOK` 作为“应用”。

- **缺陷（实测，v3.5.90 下载包 `whale3d.exe` `0A70BEF3...`）**：`_probe_settings_keyboard_v3591.py` 打开设置窗后用 `GetGUIThreadInfo` 读当前焦点控件 ID，向焦点控件 `PostMessage` 发 Enter/Tab/Esc；`actions/bug_settings_keyboard_baseline_v3590.summary.txt` 记录 `initial=0 enter_applied=False seq=[0,0,0,0,0,0,0,0] esc_closed=False PASS=False`。
- **修复**：`shell_ui.cpp` 的 `createCombo()` 样式加 `WS_TABSTOP`；“应用”“关闭”按钮样式加 `WS_TABSTOP`；`showSettings()` 在 `ShowWindow` 后 `SetFocus(IDC_SET_MODEL)`，模态循环里 `if (IsDialogMessageW(settings_, &msg)) continue;`；`handleSettingsMessage()` 把 `IDOK` 与 `IDC_SET_APPLY` 同样走 `applySettings(hwnd)`。备份 `main.cpp.bak_v3591`、`shell_ui.cpp.bak_v3591`、`shell_ui.h.bak_v3591`；引擎仓库 commit `ccc145b`（+11/-4 行）。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,803,782 B / SHA-256 `0F4C69720D20B027F6F1BECDE5CDA30576312355514663FA87004227956D359A`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_settings_keyboard_baseline_v3590.summary.txt` `initial=0 enter_applied=False seq=[0,...] esc_closed=False PASS=False`。
  - 修复后：`actions/bug_settings_keyboard_fixed_v3591.summary.txt` `initial=2007 enter_applied=True seq=[2001,2002,2003,2008,2004,2005,2007,2001] moved=True esc_closed=True PASS=True`，即初始焦点在模型下拉，Tab 依次经过 Clip/Face/采样器/过渡/应用/关闭并循环，Enter 触发应用，Esc 关闭。
  - 回归：`actions/reg_v3591_status_tray.summary.txt`、`reg_v3591_status_nap.summary.txt`、`reg_v3591_stale_tray.summary.txt`、`reg_v3591_face_nap_change.summary.txt`、`reg_v3591_nap_clip.summary.txt`、`reg_v3591_apply_emotion.summary.txt`、`reg_v3591_settings_controls.summary.txt` 全部 `RESULT PASS`。
- **边界**：探针用 `PostMessage` 向当前焦点控件发送 Enter/Tab/Esc，未用真实键盘硬件输入；未验证 Shift+Tab 反向循环、下拉框展开后用方向键选项、Tab 到“过渡”输入框输入数值、`WM_GETDLGCODE` 自定义控件或多显示器/其它 DPI。

## 设置窗打开期间从托盘改选 Clip/Face，窗内下拉变了但顶部状态行不刷新（v3.5.90-qban）

v3.5.88 已让模态设置窗打开时托盘改选 Clip/Face 会同步刷新窗内下拉，但 `syncSettingsControls()` 只更新两个下拉，不更新顶部 `IDC_SET_STATUS` 状态行。用户在设置窗打开时从托盘切 Walk/Smile，会看到下拉已经变成 Walk/Smile，顶部“当前”却仍是旧的 idle / open；并且因为模态期间主循环暂停，托盘 Face 选择还停在 `faceCmd` 待应用，单读 live 模型同样无法与下拉一致。修复只改壳 `hosts/win-shell/shell_ui.cpp/.h`：抽出 `updateSettingsStatusLine()`，状态行与下拉统一按保存偏好 `clipPref_` / `facePref_` 生成（偏好为空才回退 live 模型），`buildSettingsControls()` 与 `syncSettingsControls()` 共用。

- **缺陷（实测，v3.5.89 下载包 `whale3d.exe` `68C9CDF9...`）**：`_probe_settings_status_tray_v3590.py` 在 450×660、`open`、`WHALE3D_CARE=0` 下打开设置窗（初始 idle/open），再发托盘 `WM_COMMAND 1101`（Clip Walk）与 `1013`（Face Smile），读取下拉与状态行；`actions/bug_settings_status_tray_baseline_v3589.summary.txt` 记录 `combo0=0/1 shown0=('idle','open')`、改选后 `combo1=1/3 shown1=('idle','open')`、`PASS=False`。
- **修复**：`shell_ui.cpp` 新增 `ShellUi::updateSettingsStatusLine()`，用保存偏好生成“当前：… · clip / face / animator”文本并 `SetWindowTextW(IDC_SET_STATUS)`；`buildSettingsControls()` 建好静态控件后调用，`syncSettingsControls()` 刷新下拉后调用。偏好为空时回退 live `clipName()/faceName()`。备份 `main.cpp.bak_v3590`、`shell_ui.cpp.bak_v3590`、`shell_ui.h.bak_v3590`；引擎仓库 commit `5a8fb48`（+33/-20 行）。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,802,891 B / SHA-256 `0A70BEF376B1FB28B747DD6CA721A14522344D88A2EF0225EAA99CDDB8F22882`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_settings_status_tray_baseline_v3589.summary.txt` `combo1=1/3 shown1=('idle','open') PASS=False`。
  - 修复后：`actions/bug_settings_status_tray_fixed_v3590.summary.txt` `combo0=0/1 shown0=('idle','open')`、`combo1=1/3 shown1=('walk','smile')`，状态行 `当前：鲸鱼娘 v1 · walk / smile / self　35488 三角形 / 28 关节`、`PASS=True`。
  - 回归：`actions/reg_v3590_status_nap_exe.summary.txt`、`reg_v3590_stale_tray.summary.txt`、`reg_v3590_face_nap_change.summary.txt`、`reg_v3590_nap_clip.summary.txt`、`reg_v3590_apply_emotion.summary.txt`、`reg_v3590_settings_controls.summary.txt`、`reg_v3590_nap_clip_retoggle.summary.txt`、`reg_v3590_status_tray_exe.summary.txt` 全部 `RESULT PASS`。
- **边界**：只验证 450×660、QBan 模型、初始 `open` 偏好、`WHALE3D_CARE=0`、设置窗打开期间经 `WM_COMMAND` 模拟托盘切 Walk/Smile 并读取下拉与状态行；未验证真实鼠标托盘右键菜单/勾选像素、模态期间改选模型/采样器/过渡值、躺睡状态行、150×220、多显示器/其它 DPI。v3.5.89 遗留的“模态期间托盘点选后状态行即时刷新”由本轮覆盖。

## 打盹中打开设置窗：下拉显示保存的 Walk/Open，但顶部状态行仍显示临时 idle / blink（v3.5.89-qban）

v3.5.87/v3.5.88 已让打盹中设置窗的 Clip/Face 下拉显示保存偏好（Walk/Open），但 `showSettings()` 初始状态行仍读 `model_->clipName()` / `model_->faceName()`；睡眠期间模型被临时压在 held idle + blink，于是同一窗口出现“下拉是 Walk/Open、当前状态行是 idle / blink”的自相矛盾。修复只改壳 `hosts/win-shell/shell_ui.cpp`，只影响睡眠期间打开设置窗时的初始状态行。

- **缺陷（实测，v3.5.88 下载包 `whale3d.exe` `89C39DD1...`）**：`_probe_settings_status_nap_v3589.py` 在 450×660、`open`、`WHALE3D_CARE=0` 下按 W 切 walk 后打盹，打开设置窗读取 Clip/Face 下拉与 `IDC_SET_STATUS=2006` 文本；`actions/bug_settings_status_nap_baseline_v3588.summary.txt` 记录 `pre=walk nap=idle/blink combo=1/1`，状态行为 `当前：鲸鱼娘 v1 · idle / blink / self　35488 三角形 / 28 关节`、`shown=('idle','blink')`、`PASS=False`。
- **修复**：`shell_ui.cpp` 的 `buildSettingsControls()` 中，若 `napActive_` 或 `lieActive_` 为真且 `clipPref_`/`facePref_` 非空，初始状态行改用保存的 `clipPref_` / `facePref_`；清醒或偏好为空时仍回退显示 `model_->clipName()` / `model_->faceName()` 实际状态。备份 `main.cpp.bak_v3589`、`shell_ui.cpp.bak_v3589`、`shell_ui.h.bak_v3589`；引擎仓库 commit `032eaed`（+13/-2 行）。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,803,327 B / SHA-256 `68C9CDF9644057E7B99F16678C755E87503BD9C3D4AA2E561E7D19DCFCE2F9B8`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_settings_status_nap_baseline_v3588.summary.txt` `combo=1/1 shown=('idle','blink') PASS=False`。
  - 修复后：`actions/bug_settings_status_nap_fixed_v3589.summary.txt` `pre=walk nap=idle/blink combo=1/1`，状态行 `当前：鲸鱼娘 v1 · walk / open / self　35488 三角形 / 28 关节`、`shown=('walk','open')`、`PASS=True`。
  - 回归：`actions/reg_v3589_settings_stale_tray.summary.txt`、`reg_v3589_nap_clip_settings.summary.txt`、`reg_v3589_face_nap_settings.summary.txt`、`reg_v3589_settings_apply_emotion.summary.txt`、`reg_v3589_settings_controls.summary.txt` 全部 `RESULT PASS`。
- **边界**：只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、按 W 切 walk 后托盘坐姿打盹并在设置窗内读取状态行；未单独验证躺睡状态行、150×220、打盹中状态行随托盘改选即时刷新（模态打开期间主循环暂停）、清醒时 UDP 情绪/临时照顾表情下的状态行、多显示器/其它 DPI。

## 设置窗打开期间托盘点 Clip/Face，窗内下拉不刷新，点“应用”把新选择回滚（v3.5.88-qban）

设置窗的 `showSettings()` 会跑一个自己的模态消息循环，期间主帧循环暂停；但托盘命令仍经 `handleCommand` 同步执行。若先打开设置窗（显示 idle / Open），再从托盘把 Clip 选成 Walk、Face 选成 Smile，设置窗里的下拉仍是旧值；点“应用”时 `applySettings` 按窗内旧下拉重新 `setClip("idle")` / `applyFaceModeWithBlinkHold(..., "open")`，并通过 `clipCmd`/`faceCmd` 写回偏好，等于把用户刚选的 Walk/Smile 回滚。修复只改壳 `hosts/win-shell/{shell_ui.cpp,shell_ui.h}`，不改引擎 `wg3d.dll`、模型或主循环。

- **缺陷（实测，v3.5.87 下载包 `whale3d.exe` `DAC6BBB0...`）**：`_probe_settings_stale_tray_v3588.py` 在 450×660、`open`、`WHALE3D_CARE=0` 下先打开设置窗（Clip 下拉=0 Idle、Face 下拉=1 Open），再用托盘命令把 Clip 切 Walk（`1101`）、Face 切 Smile（`1013`），最后在设置窗原样点“应用”；`actions/bug_settings_stale_tray_baseline_v3587.summary.txt` 记录 `stale_combo=0/1`、`Settings applied ... clip=idle face=open`、`after_apply=idle/open`、`PASS=False`；日志 `Tray clip: walk` 后紧接 `Settings applied ... clip=idle face=open`。
- **修复**：`shell_ui.h` 新增私有 `syncSettingsControls()` 声明；`shell_ui.cpp` 实现该函数，在 `settings_` 存在时按 `clipPref_`/`facePref_`（Clip 空时回退 `model_->clipName()`）用 `CB_SETCURSEL` 刷新设置窗的 Clip/Face 下拉；`notifyClipChoice()` 更新 `clipPref_` 后调用，`handleCommand` 的 Auto/Open/Blink/Smile 四个托盘 Face 分支更新 `facePref_` 后调用。这样托盘点选后窗内下拉立即跟着变，原样点“应用”时 `applyClip`/`applyFace` 均为 false，不再回滚。备份 `hosts/win-shell/main.cpp.bak_v3588`、`shell_ui.cpp.bak_v3588`、`shell_ui.h.bak_v3588`；引擎仓库 commit `4785bb8`。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,802,815 B / SHA-256 `89C39DD157013E8DB1BCEB0F335A94464A622ACCE57BC8273E1CD9F006922069`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_settings_stale_tray_baseline_v3587.summary.txt` `stale_combo=0/1`、`Settings applied ... clip=idle face=open`、`PASS=False`。
  - 修复后：`actions/bug_settings_stale_tray_fixed_v3588.summary.txt` 窗内下拉立即变为 `1/3`（Walk/Smile），原样点“应用”得到 `Settings applied ... clip=walk face=smile`，`after_apply=idle/smile`（唤醒后自动基础 clip 回到 idle，Face 保持 smile），`PASS=True`。
  - 回归：`actions/reg_v3588_nap_clip_settings.summary.txt`、`reg_v3588_nap_clip_settings_change.summary.txt`、`reg_v3588_settings_apply_emotion.summary.txt`、`reg_v3588_face_nap_settings.summary.txt`、`reg_v3588_face_nap_settings_change.summary.txt`、`reg_v3588_nap_clip_retoggle.summary.txt`、`reg_v3588_settings_controls.summary.txt` 全部 `RESULT PASS`。
- **边界**：只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、设置窗模态打开期间用 `WM_COMMAND` 模拟托盘 Clip/Face 选择再点“应用”；托盘真实鼠标右键菜单与菜单勾选像素未单独断言；未测设置窗打开期间改选模型/采样器/过渡值、打盹中托盘改选后窗内下拉再应用、150×220、多显示器/其它 DPI。

## 打盹中打开设置窗：Clip 下拉显示临时 idle，点“应用”会取消暂存 Walk（v3.5.87-qban）

v3.5.86 起打盹时若暂存了 Walk，模型实际 clip 会被压成 idle、醒来再由 `napRestoreClip` 恢复 Walk。但 `ShellUi` 的设置窗 Clip 下拉与托盘 Clip 勾选仍读 `model_->clipName()`，打盹中显示的是临时 idle；用户在设置窗不改任何东西直接点“应用”，`applySettings` 会把下拉里的 idle 当选择重新 `setClip("idle")` 并通过 `notifyClipChoice` 通知主循环，主循环按新规则清掉 `napRestoreClip`，醒来就从本该 Walk 变成 Idle。修复只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`，不改引擎 `wg3d.dll`、模型、表情或睡眠姿态逻辑。

- **缺陷（实测，v3.5.86 下载包 `whale3d.exe` `98E71269...`）**：`_probe_nap_clip_settings_v3587.py` 在 450×660、`open`、`WHALE3D_CARE=0` 下按 W 切 walk 后打盹，打开设置窗读取 Clip 下拉选中项（`IDC_SET_CLIP=2001`）并原样点“应用”再唤醒；`actions/bug_nap_clip_settings_baseline_v3586.summary.txt` 记录 `pre=walk nap=idle/blink clip_combo_index=0 wake=idle/open`、`PASS=False`；日志 `Nap: base clip hold walk -> idle (restore on wake)` 后出现 `Settings applied: ... clip=idle ...`、`Clip: deferred while sleeping clip=idle`，唤醒时没有恢复 walk。
- **修复**：
  - `shell_ui.h` 新增 `setClipPref(clip)` 与 `clipPref_`；`main.cpp` 每帧在打盹/姿态更新后调用 `ui.setClipPref(napRestoreClip.empty() ? actualModelClip : napRestoreClip)`，让“用户期望选中的 clip”在打盹中优先显示暂存的 walk；`notifyClipChoice` 也同步更新 `clipPref_`。
  - `shell_ui.cpp` 的托盘 Clip 勾选与设置窗 Clip 下拉初值改读 `clipPref_`；`applySettings` 新增 `applyClip = modelChanged || clipKey != clipPref_`，只有真正改选或重载模型才 `setClip`/`notifyClipChoice`，原样点“应用”不再清掉暂存 walk，也不会在设置窗打开期间把睡眠模型短暂切回 walk；成功状态与日志的 clip 字段改显示 `clipPref_`。
  - 备份 `hosts/win-shell/main.cpp.bak_v3587`、`shell_ui.cpp.bak_v3587`、`shell_ui.h.bak_v3587`；引擎仓库 commit `ac6fddf`。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,801,207 B / SHA-256 `DAC6BBB0617F3C235E701848B11B8999ECC619707AAD6BA0F491F7B7257AFF3D`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_nap_clip_settings_baseline_v3586.summary.txt` `clip_combo_index=0 wake=idle`、`PASS=False`。
  - 修复后：`actions/bug_nap_clip_settings_fixed_v3587.summary.txt` `pre=walk nap=idle/blink clip_combo_index=1 wake=walk/open`、`PASS=True`；日志 `Settings applied: ... clip=walk ...` 后无 `Clip: deferred while sleeping clip=idle`，唤醒 `Nap: base clip restored walk`。
  - 设置窗显式改选回归：`actions/reg_nap_clip_settings_change_v3587.summary.txt` 打盹中从 Walk 改选 Idle → `wake=idle/open`；从 Idle 改选 Walk → 睡眠保持 `idle/blink`、`wake=walk/open`、`PASS=True`。
  - 旧回归：`actions/reg_v3587_nap_clip_latest.summary.txt`、`reg_v3587_nap_clip_retoggle.summary.txt`、`reg_v3587_nap_from_walk.summary.txt`、`reg_v3587_nap_tray_clip.summary.txt`、`reg_v3587_settings_apply_emotion.summary.txt` 全部 `PASS=True`。
- **边界**：只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP` 与设置窗 Clip 下拉/应用；托盘勾选改读 `clipPref_` 但未单独做菜单勾选像素断言；未测 150×220、躺睡中打开设置窗、非 walk 资产 clip、自动漫步、计时/点击/拖动/空投等其它唤醒原因、多显示器/其它 DPI；设置窗通过 `CB_SETCURSEL` + `BM_CLICK` 模拟，未用真实鼠标点下拉。

## 打盹中改选 Clip：先 Walk 再 Idle，醒来仍恢复旧 Walk（v3.5.86-qban）

v3.5.85 用 `napRestoreClip` 暂存打盹前的 walk，醒来后恢复；但 `shell_ui.cpp` 的托盘 Clip/设置窗 Clip 直接 `model_->setClip()`，主循环只知道“当前 clip 变成 walk 就重新压回 idle”，不知道用户又选了 `idle`。于是打盹中先选 Walk、再选 Idle 时，暂存的 walk 一直没被清掉，醒来仍恢复成 walk；另外 `holdNapBaseClip()` 开头 `if (!napRestoreClip.empty()) return;` 会在暂存已存在时跳过再次压回，导致第二次选 Walk 也可能让睡眠模型直接停在 walk。修复只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`，不改引擎 `wg3d.dll`、模型、表情或睡眠姿态逻辑。

- **缺陷（实测，v3.5.85 下载包 `whale3d.exe` `62DDC55D...`）**：`_probe_nap_clip_latest_v3586.py` 在 450×660、`open`、`WHALE3D_CARE=0` 下从 idle 打盹，依次发托盘 `WM_COMMAND 1101`（Walk）与 `1100`（Idle），再唤醒；`actions/bug_nap_clip_latest_baseline_v3585.summary.txt` 记录 `nap_clip=idle → after_walk=idle → after_idle=idle`，但 `wake_clip=walk`、`PASS=False`；日志出现 `Tray clip: walk`、`Nap: base clip hold walk -> idle (restore on wake)`、`Tray clip: idle`，唤醒时仍 `Nap: base clip restored walk`。`after_walk`/`after_idle` 面部均保持 `blink`，问题只在醒来恢复了已被改选的旧 walk。
- **修复**：
  - `shell_ui.h` 新增 `setClipCmdFlag(std::atomic<int>*)`、私有 `clipCmd_` 与 `notifyClipChoice(name)`；`shell_ui.cpp` 在托盘动态 Clip 子菜单、旧 `ID_TRAY_CLIP` 的 `nextClip()`、设置窗应用 Clip 三处成功后把所选 clip 的下标 +1 写入 `clipCmd_`（0 表示无选择）。
  - `main.cpp` 新增 `std::atomic<int> clipCmd{0}` 并 `ui.setClipCmdFlag(&clipCmd)`；在每帧 `trayNap` 处理前消费：处于 `napping` 时选 `idle` 清空 `napRestoreClip` 并记 `Clip: deferred while sleeping clip=idle`，选 `walk` 记 `Clip: deferred while sleeping clip=walk`。`holdNapBaseClip()` 去掉“暂存非空就直接 return”，改为只要当前 clip 仍是 walk 就重新压回 idle 并暂存，保证先 Walk→Idle→Walk 时最后一次选择仍生效。
  - 备份 `hosts/win-shell/main.cpp.bak_v3586`、`shell_ui.cpp.bak_v3586`、`shell_ui.h.bak_v3586`；引擎仓库 commit `7b51ef1`。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,800,695 B / SHA-256 `98E71269A9DA6D51A1A7D7C3B807E6ED7BD7A799754F2D8540FCBD835F8739E9`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_nap_clip_latest_baseline_v3585.summary.txt` `wake_clip=walk`、`PASS=False`。
  - 修复后：`actions/bug_nap_clip_latest_fixed_v3586.summary.txt` `nap=idle/blink after_walk=idle/blink after_idle=idle/blink wake=idle/open`、`PASS=True`；日志出现 `Clip: deferred while sleeping clip=walk`、`Clip: deferred while sleeping clip=idle`，唤醒时无 `Nap: base clip restored walk`，保持 `clip=idle face=open`。
  - 回归：`actions/reg_v3586_nap_from_walk.summary.txt` `walk_pre=walk nap_clip=idle wake_clip=walk`、`PASS=True`；`actions/reg_v3586_nap_tray_clip.summary.txt` `after_clip=idle wake_clip=walk`、`PASS=True`；`actions/reg_v3586_nap_lie.summary.txt` `sit=idle/blink → lie=idle/blink → wake=walk/open`、`PASS=True`；`actions/reg_v3586_key_sleep_w.summary.txt` 打盹中按 W 仍 `Anim: key W ignored (sleeping)`、`PASS=True`；`actions/reg_nap_clip_retoggle_v3586.summary.txt` 打盹中 Walk→Idle→Walk 最终 `wake=walk/open`、`PASS=True`。
- **边界**：只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP` 与托盘动态 Clip 子菜单（`1100`/`1101`）；设置窗应用 Clip 与旧 `ID_TRAY_CLIP` 的 `nextClip()` 已接 `notifyClipChoice` 但未单独做 E2E；未测 150×220、躺睡中连续改选 Clip、自动漫步、非 walk 资产 clip、计时/点击/拖动/空投等其它唤醒原因、多显示器/其它 DPI。行为约定：打盹中最后一次选 Idle 会取消此前暂存的 Walk，醒来保持 Idle；最后一次选 Walk 则醒来恢复 Walk。

## 打盹没有冻结 base clip：打盹前已在 walk 或打盹中从托盘选 Walk 会睡梦走并带进醒来后（v3.5.85-qban）

`walk` 是 base clip，打盹只叠加闭眼表情与腿/手臂关节姿态，不冻结 base clip。因此有两条路径会让睡眠模型继续跑 `walk`：一是清醒时按调试 `W` 切到 walk 后再打盹，`startNap`/`trayLie` 不清已有 clip；二是打盹中从托盘「动作」子菜单选 Walk，`shell_ui.cpp` 直接调用 `model_->setClip()`，不检查打盹状态。两条路径都会睡梦中摆臂、并让 `clip=walk` 残留到醒来后。修复只改壳 `hosts/win-shell/main.cpp`，不改引擎 `wg3d.dll`、模型、表情或睡眠姿态逻辑。

- **缺陷（实测，v3.5.84 下载包 `whale3d.exe` `BB051253...`）**：
  - 打盹前已 walk：`_probe_nap_from_walk_v3585.py` 在 450×660、`open`、`WHALE3D_CARE=0` 下先按 W 切 walk，再经托盘 `ID_TRAY_NAP` 打盹/唤醒；`actions/bug_nap_from_walk_baseline_v3584.summary.txt` 记录 `walk_pre=walk nap_clip=walk nap_face=blink wake_clip=walk wake_face=open`、`PASS=False`，日志 `Nap: on duration=20.0s face=blink` 后仍 `fps ... clip=walk`。
  - 打盹中从托盘选 Walk：`_probe_nap_tray_clip_v3585.py` 在坐姿打盹中发 `WM_COMMAND 1101`（托盘 Clip 子菜单 index 1 = `walk`）；`actions/bug_nap_tray_clip_baseline_v3584.summary.txt` 记录 `nap_clip=idle → after_clip=walk`、`wake_clip=walk`、`PASS=False`，日志 `Tray clip: walk` 后 `fps ... clip=walk`。
  - 截帧对比 `actions/v3585_nap_clip_compare.png`（2×2）：上排修复前可见睡眠姿态下手臂/身体仍走 walk 动画；下排修复后保持同一坐睡姿态。睡眠单帧 diff 受呼吸/Zzz 相位影响，不作阈值，判据以 `clip=`/`face=` 日志与截帧对照为准。
- **修复（只改壳 `hosts/win-shell/main.cpp`，引擎仓库 commit `d9b54c8`）**：新增 `napRestoreClip` 与两个 lambda：`holdNapBaseClip()` 在打盹时若 base clip 为 `walk`，经 `animation.request("idle", "nap", ...)` 切回 idle 并保存 walk（失败时回退 `model.setClip("idle")`），日志 `Nap: base clip hold walk -> idle (restore on wake)`；`restoreNapBaseClip()` 在 `endNap` 中经 `animation.request("walk", "nap-restore", ...)` 恢复（回退 `model.setClip("walk")`），日志 `Nap: base clip restored walk`。入口处（`trayNap`、`trayLie`）各调用一次，打盹帧循环中每帧再调用一次，用于兜住 `shell_ui.cpp` 直接 `model_->setClip()` 绕过主循环的情况；坐→躺 `trayswitch` 只切换睡姿、不恢复 clip，暂存一直保留到真正醒来。备份 `hosts/win-shell/main.cpp.bak_v3585`。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,799,550 B / SHA-256 `62DDC55D8CF797E0B4C74AD1DF174656ADB9097E0EA10DF364940E67D5B778EE`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 打盹前已 walk：`actions/bug_nap_from_walk_fixed_v3585.summary.txt` `walk_pre=walk nap_clip=idle nap_face=blink wake_clip=walk wake_face=open`、`PASS=True`；日志按顺序出现 `anim base: idle (source=nap)`、`Nap: base clip hold walk -> idle (restore on wake)`、`Nap: on duration=20.0s face=blink`，唤醒时 `anim base: walk (source=nap-restore)`、`Nap: base clip restored walk`。
  - 打盹中托盘选 Walk：`actions/bug_nap_tray_clip_fixed_v3585.summary.txt` `nap_clip=idle after_clip=idle after_face=blink wake_clip=walk wake_face=open`、`PASS=True`；日志先 `Tray clip: walk`，同帧/下一帧被 `Nap: base clip hold walk -> idle (restore on wake)` 拉回 idle，醒来恢复 walk。
  - v3.5.84 回归：`actions/reg_v3585_key_sleep_w.summary.txt` 打盹中按 W 仍 `Anim: key W ignored (sleeping)`、`after_clip=idle`、`wake_clip=idle`、`PASS=True`。
  - 坐→躺切换回归：`actions/reg_nap_lie_from_walk_v3585.summary.txt` `pre=walk → sit=idle/blink → lie=idle/blink → wake=walk/open`、`PASS=True`；`trayswitch` 不提前恢复 walk，最终躺睡叫醒后恢复。
- **边界**：只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP`/`ID_TRAY_LIE` 与 W/托盘 Clip 子菜单；未测 150×220、自动漫步开启、计时/点击/拖动/空投等其它唤醒原因、非 `walk` 的资产 clip、多显示器/其它 DPI；行为约定为打盹中选 Walk 会延迟到醒来生效，而不是丢弃该选择。

## 打盹中按调试 W 键会切到 walk 并带进醒来后（v3.5.84-qban）

`SDLK_W` 是壳的调试 clip 切换键：直接把 `model.clipName()` 在 `idle`/`walk` 间切换，未检查 `napping`/`napPoseBlend`。打盹只额外压住睡眠表情与腿/手臂关节姿态，不冻结 base clip；因此打盹中按 W 会把 base clip 切到 `walk`（睡梦中摆臂/身体动），打盹结束或托盘叫醒后 `clip=walk` 仍残留，变成原地走路。修复只改壳 `hosts/win-shell/main.cpp`，未改引擎 `wg3d.dll`、模型、表情或睡眠姿态逻辑。

- **缺陷（实测，v3.5.83 下载包 `whale3d.exe` `16C65EB7...`）**：`_probe_key_sleep_w_v3584.py` 在 450×660、`open`、默认照顾关闭下先经托盘 `ID_TRAY_NAP` 打盹，再发 W 键：`actions/bug_key_sleep_w_baseline_v3583.summary.txt` 记录 `nap_clip=idle → after_clip=walk`、`wake_clip=walk`、`PASS=False`；日志出现 `anim request: base=walk active=walk clip=walk`，随后 `fps ... clip=walk`。截帧 `actions/v3584_key_sleep_w_compare.png` 上排为修复前打盹/按 W 后，可见右臂与上身姿态明显改变；修复后下排保持同一坐睡姿态。
- **修复（只改壳 `hosts/win-shell/main.cpp`，引擎仓库 commit `913d3cf`）**：`SDLK_W` 分支先判 `napping || napPoseBlend > 0.0f`，命中时只记 `Anim: key W ignored (sleeping/waking)`，不请求 walk/idle；清醒时保持原有 `animation.request(...)` / `model.nextClip()` 逻辑不变。备份 `hosts/win-shell/main.cpp.bak_v3584`。
- **新二进制**：`build/win-shell-0168/whale3d.exe` = 3,796,419 B / SHA-256 `BB051253344E4E7BBAD06B13E68403556E98458E915DAA4AB053003822547D60`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍 `7AC4BC8B...`，模型仍 `B8D0FB5E...`。
- **正反实测**：
  - 修复前：`actions/bug_key_sleep_w_baseline_v3583.summary.txt` `after_clip=walk`、`wake_clip=walk`、`PASS=False`。
  - 修复后：`actions/bug_key_sleep_w_fixed_v3584.summary.txt` `nap_face=blink`、`after_face=blink`、`after_clip=idle`、`wake_clip=idle`，日志 `Anim: key W ignored (sleeping)`，`PASS=True`。
  - 清醒回归：`actions/reg_key_awake_w_v3584.summary.txt` `base=idle → after1=walk → after2=idle`，日志两条 `anim request` 正常，`PASS=True`。
- **边界**：只验证 450×660、QBan 模型、`open` 偏好、默认照顾关闭、托盘坐姿打盹（`ID_TRAY_NAP`）与 W 键；未测 150×220、躺睡（`ID_TRAY_LIE`）、打盹中先按 W 再按 E/B 的组合、打盹前已处于 walk clip 的状态、其它 DPI/多显示器；睡眠截图 diff 受呼吸/Zzz 相位影响（本轮实测约 29.6–30.4，不能作阈值），判据以 `clip=` 日志与姿态截帧为准。

## 中文解压路径下 2D 卡面层不可用（v3.5.83-qban）

壳原先用窄字符 `std::ifstream` 探测并读取 `assets/2d_bridge/manifest.json`，`SpriteLayer::loadAtlas()` 又用 `stbi_load(atlasPath.c_str())` 读图集；Windows 下 `std::ifstream`/`fopen` 会把 UTF-8 路径按 ANSI 代码页解释，包解压到中文目录后清单打开失败，2D 卡面层整体不可用。核心 3D 模型与启动问好不受影响。修复只改壳 `hosts/win-shell/{main.cpp,sprite.cpp}`，未改引擎 `wg3d.dll`、模型、照顾/存档或低打扰逻辑。

- **缺陷（实测，v3.5.82 下载包 `whale3d.exe` `40504B9C...`）**：把 `release/WhaleGirlQBan` 原样复制到 `build/qban_v1/中文路径测试_基线/`，运行 `_probe_chinese_path_v3583.py v3583_chinese_baseline ...`：日志 `Sprite overlay init failed: manifest missing: ...\中文路径测试_基线dssets/2d_bridge/manifest.json`、`Sprite layer unavailable: manifest missing ...`，`actions/v3583_chinese_baseline.summary.txt` `PASS=False`；同一 exe 在纯英文路径正常 `Sprite layer: ready`（`actions/v3583_ascii_reg.summary.txt`）。
- **根因**：`main.cpp` 的 `std::ifstream localManifest/parentManifest` 在中文路径下都探测失败，`spriteBase` 停在 `3d/`，于是去读不存在的 `3d/assets/2d_bridge/manifest.json`；即使选对父目录，`sprite.cpp` 的 `std::ifstream` 与 `stbi_load` 仍会在 `atlas.png` 解码前失败。
- **修复（只改壳，引擎仓库 commit `80e12e5`，`wg3d.dll` 仍为 v3.5.81 `7AC4BC8B...`）**：
  - `main.cpp` 的 2D 清单探测改用 `SDL_IOFromFile`（SDL3 在 Windows 把 UTF-8 路径转宽字符打开），能正确选中 `../assets/2d_bridge` 父目录。
  - `sprite.cpp` 的 `loadAtlas()` 改用 `SDL_LoadFile` 读 `manifest.json` 与图集，再把图集字节交给 `stbi_load_from_memory` 解码，不再走窄字符 `ifstream`/`fopen`。
  - 备份 `hosts/win-shell/main.cpp.bak_v3583`、`hosts/win-shell/sprite.cpp.bak_v3583`；新壳 `build/win-shell-0168/whale3d.exe` = 3,796,419 B / SHA-256 `16C65EB78765C3BBCDAF3D283CF41BEB6F9EE493A197AD88B3841E6737B8FDEE`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；模型仍为 `B8D0FB5E...`。
- **正反实测**：
  - 修复前（中文路径）：`actions/v3583_chinese_baseline.summary.txt` `PASS=False`，`Sprite overlay init failed: manifest missing ...`；截帧 `actions/v3583_chinese_baseline.png` 仅桌宠、无卡面。
  - 修复后（同一中文路径 `build/qban_v1/中文路径测试/`）：`actions/v3583_chinese_fixed.summary.txt` 日志 `Sprite layer: ready (overlay ...d\../assets/2d_bridge)`、`Sprite forced: expression/angry ttl=4000ms`，`PASS=True`；截帧 `actions/v3583_chinese_fixed.png` 在移动窗口到屏幕内后可见右上角 `angry` 卡面。
  - 回归（修复后纯英文路径 `release/WhaleGirlQBan/3d/whale3d.exe`）：`actions/v3583_ascii_reg.summary.txt` 日志 `Sprite layer: ready`、`Sprite forced: expression/angry`，`PASS=True`。
- **边界**：只验证 450×660、QBan 模型、Windows 中文目录 `中文路径测试/` 与强制 `WHALE3D_CARD=expression/angry`；未测默认 150×220、非中文系统代码页、多个非 ASCII 路径相互嵌套、其它卡面 ID 或情绪自动触发卡面；日志路径仍按 UTF-8 打印；`WHALE3D_NO_SPRITE=1` 与无卡面正常启动路径未单列回归。

## 打盹中按调试 E/B 键会把睡眼弄成睁眼（v3.5.82-qban）

`SDLK_E` 直接调用 `Model::toggleSmile()`：该函数会把 `forcedFace` 清成 `-1` 并切到 `smile/open` 帧；`SDLK_B` 的 `triggerBlink()` 也清 `forcedFace`，0.18 s blink 结束后到 0.22 s 恢复定时器之间存在约 40 ms 的睁眼窗口。壳在打盹中只用 `applyFaceModeWithBlinkHold(&model,"blink")` 维持闭眼（`forcedFace=1`），两个调试键都没检查 `napping`。

- **缺陷（实测，修复前 v3.5.81 下载包 `whale3d.exe` `8FD13DC6...`）**：
  - `actions/bug_key_sleep_e_baseline_v3581.summary.txt`（探针 `_probe_key_sleep_face_v3582.py`，450×660、`open`、`WHALE3D_CARE=0`）：托盘 `ID_TRAY_NAP` 打盹 1.4 s 后 `nap_face=blink`；按 `E` 0.6 s 后 `after_face=smile`，按键日志 `face: smile`，`PASS=False`、`RESULT FAIL`。截帧对比 `actions/v3582_key_sleep_compare.png` 第 1 张为打盹闭眼，第 2 张按 E 后明显睁眼张嘴微笑。
  - `B` 键在打盹中虽最终会被 220 ms 的 `napping` 分支拉回 `blink`，但 `triggerBlink` 到恢复定时器之间约 40 ms 的 `forcedFace=-1` 窗口存在睁眼闪现风险；本轮一并改为立即重按 `blink`。
- **修复（只改壳 `hosts/win-shell/main.cpp`，引擎 `wg3d.dll` 未变）**：
  - `SDLK_E` 分支先检查 `napping`：打盹中不调用 `toggleSmile()`，改为 `applyFaceModeWithBlinkHold(&model,"blink")`，记 `Face: key E ignored while sleeping`，再照常清 `lastEmotionCommandIntensity/lastEmotionActive` 并打印 `face: blink`；清醒时保持原 `toggleSmile()` 行为。
  - `SDLK_B` 分支在 `triggerBlink` 后若 `napping` 立即再次 `applyFaceModeWithBlinkHold(&model,"blink")`、`blinkRestoreAtMs=0`，记 `Face: key B kept sleeping blink`；清醒时仍安排 220 ms 后恢复 `careFace` 或 `ui.facePref()`。
  - 备份 `hosts/win-shell/main.cpp.bak_v3582`；引擎仓库 commit `38dad6e`。新壳 `build/win-shell-0168/whale3d.exe` = 3,796,916 B / SHA-256 `40504B9C6B544AA34676E36DB34326EE1E645A98BEC9CD2A5497C802E2EE4DE1`，同步 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe`；`wg3d.dll` 仍为 `7AC4BC8B...`，模型仍为 `B8D0FB5E...`。
- **正反实测**：
  - `actions/bug_key_sleep_e_baseline_v3581.summary.txt`：`nap_face=blink` → `after_face=smile`，`key_lines=['face: smile']`，`PASS=False`。
  - `actions/bug_key_sleep_e_fixed_v3582.summary.txt`：`nap_face=blink` → `after_face=blink`，`key_lines=['Face: key E ignored while sleeping', 'face: blink']`，`PASS=True`、`RESULT PASS`；截帧对比第 3 张保持闭眼。
  - `actions/bug_key_sleep_b_fixed_v3582.summary.txt`：`nap_face=blink` → `after_face=blink`，`key_lines=['Face: key B kept sleeping blink', 'face: blink']`，`PASS=True`、`RESULT PASS`；截帧对比第 4 张保持闭眼。
  - 清醒回归：`actions/reg_key_face_tracking_v3582_E.summary.txt` PASS（E 仍切换笑脸）；`actions/reg_key_face_tracking_v3582_B.summary.txt` PASS（B 后恢复 pref）；`actions/reg_key_b_emotion_v3582.summary.txt` 五 case 全 PASS（B 仍清除活跃情绪并恢复 `open`）。
- **边界**：只验证 450×660、QBan 模型、`open` 基础表情、默认照顾关闭、坐姿打盹（`ID_TRAY_NAP`）下按 E/B；未测 150×220、躺睡、其它 DPI/多显示器、打盹中按 E 后再醒来是否保持原表情的完整回归（当前实现为忽略 E，不应改基础 pref）；截帧脸部像素差受姿态/呼吸相位影响（本轮实测 diff 32–49 不可作阈值），判据以 `face:` 日志和截帧观感为准。

## 调试 B 键在活跃情绪下不眨眼且不恢复基础表情（v3.5.81-qban）

`Model::triggerBlink()` 原先只把 `forcedFace` 设为 `-1` 并写 0.18 s 的 blink 帧，没有清除 `emotionActive/emotionCurrent/emotionIntensity/emotionFrame`、负向贴图状态（`negativeFace*`）和 `morphSorrow/Angry/Joy/Surprise*`。壳 `main.cpp` 的 B 键处理又在 v3.5.77 里先清了 shell 侧的 `lastEmotionCommandIntensity/lastEmotionActive`，造成引擎与壳状态不一致。

- **缺陷（实测，修复前 v3.5.80 发布包 `whale3d.exe` + `wg3d.dll` `8A9C71E3...`）**：
  - `actions/bug_key_b_emotion_baseline_v3580_open.summary.txt`（探针 `_probe_key_b_emotion_v3581.py`，450×660，`WHALE3D_FACE=open`）：B 键前 `sad@0.90` → `before=sad`，按键日志 `face: sad`（不是 `face: blink`），1.2 s 后 `after=sad`；`angry@0.90` 同样 `face: angry` / `after=angry`；`happy@0.90` 虽然日志 `face: blink`，但 1.2 s 后 `after=smile`，旧笑脸在 blink 后弹回。5 个 case 全部 `PASS=False`、`RESULT FAIL`。
  - 根因：`src/model.cpp`（0.168.0 快照 2502 行、主源码 2725 行）的 `triggerBlink()` 只清 `forcedFace`，负向层/正向 smile/惊讶 morph 全部保留；`faceName()` 先看负向层，所以 sad/angry 下 B 键连日志都是旧情绪；happy 的 `emotionActive=true, emotionFrame=2` 在 0.18 s blink 结束后重新占据脸部。另一方面，B 键清掉 `forcedFace` 后没有恢复用户基础表情（`ui.facePref()` 的 `open/blink/smile`），B 键在 `Smile` 偏好下会把基础笑脸丢成 auto/open。
- **修复**：
  - 引擎 `Model::triggerBlink()`（`src/model.cpp` 与 0.168.0 快照 `build/v168-clean/src/model.cpp` 同步改，备份 `.bak_v3581`；引擎仓库 commit `c62f781`，主源码 21 行新增）：像 `toggleSmile()` 一样清除 `emotionActive/Current/Intensity/Frame`、`negativeFaceFrame=-1/negativeFaceTarget=0/negativeFaceCurrent=0`，把 4 个 `morph*Target` 与 `morph*Current` 归零，再设置 blink 帧与 `blinkUntil=timeSeconds+0.18`；这样 blink 真正可见，旧情绪不会在 0.18 s 后弹回。
  - 壳 `hosts/win-shell/main.cpp`（备份 `main.cpp.bak_v3581`）：B 键仍清 `lastEmotionCommandIntensity/lastEmotionActive`，并新增 `blinkRestoreAtMs = SDL_GetTicks() + 220`；主循环在 220 ms 后恢复 `careFace` 或 `ui.facePref()`（`applyFaceModeWithBlinkHold`），日志 `Face: restored <face> after blink (pref=<pref>)`；若按键期间仍 `napping` 则重新按住 `blink`，避免打盹中被 B 键弄成睁眼；若期间收到新的 UDP 情绪则让新情绪优先、不覆盖。
  - 新壳 `build/win-shell-0168/whale3d.exe` = 3,796,404 B / SHA-256 `8FD13DC6C74B61382891CE4BE9DEC6D6B9151741040EACEE01F609A1D316ACD1`；新 `wg3d.dll` = 4,071,668 B / SHA-256 `7AC4BC8B26CB2CC7F7B63AD6BD355A1DDABB89BFB8958EB6E276DC5C4A269E2D`（旧 DLL `8A9C71E3...` 备份在 `actions/wg3d_v3580_backup.dll`）。同步到 `3d/whale3d.exe`、`3d/whale3d_qban_patched.exe`、`release/WhaleGirlQBan/3d/whale3d.exe` 与两份 `3d/wg3d.dll`。
- **正反实测（修复后 v3.5.81）**：
  - `actions/bug_key_b_emotion_fixed_v3581_open.summary.txt`：基础 `open` 下 base/sad/angry/happy/surprised 五个 case 全部 `face: blink` + `Face: restored open after blink (pref=open)`，最终 `after=open`，`PASS=True`；修复前对应 `sad/angry` 最终仍 `sad/angry`、`happy` 最终仍 `smile`。
  - `actions/bug_key_b_emotion_fixed_v3581_smile.summary.txt`：基础 `smile` 下五个 case 均 `face: blink` + `Face: restored smile after blink (pref=smile)`，最终 `after=smile`，`PASS=True`，验证 B 键不再丢失 Smile 基础表情。
  - 既有回归：`actions/reg_key_face_tracking_v3581_E.summary.txt` `PASS=True`；`actions/reg_key_face_tracking_v3581_B.summary.txt` `PASS=True`；`actions/reg_emotion_release_face_v3581.summary.txt`（`happy@0.90` → `neutral@0` 恢复 `smile`）`PASS=True`。
- **边界**：只验证 450×660、QBan 模型、`open`/`smile` 两种基础表情、`sad/angry/happy/surprised@0.90` 带 160 ms attack / 420 ms release 的手动 UDP 包；未测 150×220、其它 DPI/多显示器、`Blink` 基础表情、打盹中按 B 的完整截图回归（代码已加 `napping` 保持 `blink`，但未单列探针）；`surprised` 视觉强度偏弱仍是后续表现打磨项，不混入本修复。

## 情绪切换残留 smile：happy 后切 sad/surprised 旧笑脸不释放（v3.5.80-qban）

`Model::applyEmotion()` 对任何情绪都把 `impl_->emotionIntensity` 设成新情绪的 `target`。正向情绪（如 `happy@0.90`）把 `emotionCurrent` 推到 0.90 后，再切 `sad@0.90` 或 `surprised@0.90`，原逻辑因 `emotionCurrent > 0.001f` 继续保留 `emotionFrame = 2; emotionActive = true`，但释放目标被钉在新情绪的 0.90，于是旧 smile 叠加层一直不衰减：`surprised` 没有负向贴图遮挡，`fps ... face=smile` 一直残留；`sad` 的 `faceName()` 虽被负向层优先显示为 `sad`，底层 smile 仍以 0.90 混在负向贴图下面。根因在 `src/model.cpp` 的 `Model::applyEmotion()`（0.168.0 快照 2569 行、主源码 2792 行）。

- **缺陷（实测，修复前 v3.5.79 的 `wg3d.dll` `9563EC14...`）**：
  - `actions/bug_emotion_switch_baseline.summary.txt`：`happy@0.90` 后切 `surprised@0.90`，1.3s 后 `fps ... face=smile`（直接 `surprised` 对照为 `face=open`）；脸部像素差 `direct_surprised vs surprised_after_happy mean=14.326 n=3654`，`direct_sad vs sad_after_happy mean=11.568 n=2921`（对照呼吸/姿态噪声 `base vs released mean=8.222 n=2227`）。
  - `actions/bug_emotion_switch_face_baseline_v3579.summary.txt`：同探针 `FACES_LAST8 ['open', 'open', 'open', 'smile', 'smile', 'smile', 'blink', 'smile']`，`last_face=smile PASS=False`，`RESULT FAIL`。
- **修复**：只改 `src/model.cpp` 的 `Model::applyEmotion()` 一行（4 增 1 删，引擎仓库 commit `441adce`；同步改 0.168.0 构建快照 `build/v168-clean/src/model.cpp`）：`impl_->emotionIntensity = positive ? target : 0.0f;`。非正向情绪不再驱动 smile 叠加层，而是把旧 smile 的释放目标设为 0，由现有 `updateEmotion()` 按新包的 `releaseMs`（探针 300 ms）自然衰减到 0 并清除 `emotionActive/emotionFrame`；`negativeFaceTarget`、`morphSorrow/Angry/Joy/SurpriseTarget` 各自独立目标不变。备份 `src/model.cpp.bak_v3580`（主源码）与 `build/v168-clean/src/model.cpp.bak_v3580`（构建快照）。
- **重建**：用 `build/v168-clean/build/cmake-win` 的 ninja 重新编译 0.168.0 共享库；新 `wg3d.dll` `4,071,668 B / 8A9C71E3F47C2B3DF6340D9B5D71C46284FBEF1813128B934C330F72E4919E02`（旧 `4,071,156 B / 9563EC14...` 备份于 `actions/wg3d_v3579_backup.dll`）；同步到 `3d/wg3d.dll` 与 `release/WhaleGirlQBan/3d/wg3d.dll`。壳未改（`3,796,916 B / 370EF721...`），`main.cpp`、`shell_ui.cpp`、`shell_ui.h`、模型、`pet_care.h`、`face_mode.h` 未改。
- **正反实测（修复后 v3.5.80 `wg3d.dll` `8A9C71E3...`）**：
  - `actions/bug_emotion_switch_face_fixed_v3580.summary.txt`：同一 `happy@0.90` → `surprised@0.90` 探针 `FACES_LAST8 ['open', 'open', 'open', 'smile', 'smile', 'smile', 'open', 'open']`，`last_face=open PASS=True`，`RESULT PASS`；应用瞬间日志仍可短暂出现旧 `face=smile`（300 ms 释放窗口内），稳定后转 `open`。
  - 截帧 `actions/bug_emotion_switch_face_fixed_v3580_face_zoom.png`：`04_sad_after_happy` 与 `01_direct_sad` 同为负向半闭眼/O 嘴；`06_surprised_after_happy` 与 `05_direct_surprised` 同为睁大眼/O 嘴，不再出现 happy 残留笑脸。1.3s 短等待版 `bug_emotion_switch_fixed_v3580_1p3s.summary.txt` 因释放窗口未走完仍拍到了 smile 过渡帧，不作为失败；以稳定态 `face=open` 与截帧为准。
  - 回归 `actions/reg_emotion_release_face_v3580.summary.txt`：基础 `Smile` 下 `happy@0.90` → `neutral@0` 仍恢复 `smile`，`PASS=True`；`actions/reg_settings_apply_emotion_v3580.summary.txt`（v3.5.79 设置窗直点应用）`kept_emotion=True no_manual_face=True release_ok=True no_reload=True PASS=True`；`actions/reg_emotion_four_udp_v3580.summary.txt` 四表情包 `ignored_count 0`，neutral 对 happy/sad/surprised 均有可辨像素差（mean 2.02–3.42）。
- **边界**：只验证 450×660、`WHALE3D_FACE=open`、QBan 模型、UDP `happy@0.90` → `sad@0.90` / `surprised@0.90`（attack 100 ms / release 300 ms）与既有回归；像素差受呼吸/姿态相位影响，本轮以 `fps face` 日志与截帧观感作判据，不把单帧像素阈值当硬门禁；未测 150×220、其它 DPI/多显示器、双形态、连续快速切换、其它正向→负向组合；`surprised` 视觉强度偏弱仍是后续表现打磨项。

## 设置窗“应用”在未改模型/表情时仍原地重载并清掉活跃情绪（v3.5.79-qban）

设置窗点“应用”时，`applySettings()` 把设置列表拼出的模型路径 `F:\WhaleGirlPet\3d\assets/models/whale_girl_qban.wgm`（绝对路径 + 正斜杠）与 `Model::sourcePath()` 保留的启动参数写法 `assets\models\whale_girl_qban.wgm`（相对路径 + 反斜杠）直接做字符串比较，结果永远判定为“换了模型”。于是即使只改淡入淡出、模型和表情下拉都没动，点“应用”也会原地重新加载同一个模型（实测 19–28 ms），把正在显示的 UDP 情绪和临时照顾表情一并清掉；同时 `applySettings()` 无条件再调用 `applyFaceModeWithBlinkHold(model_, faceKey)` 并把 `faceCmd` 写回主循环，即使表情选择没变也会被当成一次手动选表情，触发 `Face: selected open` 并清掉情绪跟踪。两项叠加后，外部伴侣发来的 `happy@0.90` 在用户点一次“应用”后就突然消失。

- **缺陷（实测，修复前 v3.5.78 壳 `2BFD16CF...`）**：
  - `actions/bug_settings_apply_emotion_baseline_v3578.summary.txt`：`WHALE3D_FACE=open`，发 `happy@0.90` 后脸为 `smile`；打开设置窗（表情下拉索引 1=Open）直接点“应用”，日志出现 `In-place model switch requested: F:\WhaleGirlPet\build\qban_v1\_release_dl_v3578\_ex\3d\assets/models/whale_girl_qban.wgm`、`In-place model load: whale_girl_qban.wgm ok=1 ms=19`、`Settings applied: ... face=open`、`Face: selected open`；抓到的 `fps` 脸序列 `FACES_BEFORE ['smile']` → `FACES_AFTER_APPLY ['smile', 'open']`；摘要 `kept_emotion=False no_manual_face=False no_reload=False max_frame_last_ms=855.70 PASS=False`，`RESULT FAIL`。
  - 关闭模态设置窗后首帧 `frame_last` 约 850–860 ms（设置窗模态消息循环阻塞主渲染循环的既有行为）；本轮修复消除了其中本不该发生的模型重载（`In-place model load` 19 ms），但模态对话框本身的阻塞未改。
- **修复**：只改 `hosts/win-shell/shell_ui.cpp`（29 增 5 删，commit `9f16dd7`）。① 用 Win32 `GetFullPathNameW` 解析相对/绝对路径、把 `/` 统一成 `\`，再用 `CompareStringOrdinal(..., TRUE)` 做大小写不敏感比较，得到真实的 `modelChanged`；② `applyFace = modelChanged || (faceKey != facePref_)`，只有模型或表情选择确实变化时才调用 `applyFaceModeWithBlinkHold()` 并写 `faceCmd`，只改其它设置时不再覆盖活跃 UDP 情绪/照顾临时表情，也不再把未改的表情当成手动选择；③ 成功状态文本与 `Settings applied:` 日志改报用户基础选择 `facePref_`，避免在打盹/活跃情绪时把临时的 `blink`/`smile` 误记成已应用的表情。备份 `hosts/win-shell/_backup_shellui_pre_applyface.cpp`（`55,285 B / 2562CB01BBAF94399927940EDB56369A556D380C1D4D1ED13D8CDFB697B1E822`）；新 `shell_ui.cpp` `56,643 B / B0CE46D703C052A122E8AD00E3A68AB8562809B2FFAB541E85A702FF1E4330A8`；新壳 `3,796,916 B / 370EF7218664FA8F8CEE89B625B7BF5628DA8CF81AD900ACC8AC26BE77025C02`。未改 `main.cpp`（`209,147 B / B76824B1EEF4B4BFA7420A2B256F63A236AD3B53C02EA1BC30755E8A478AD362`）、`shell_ui.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`。
- **正反实测（修复后 v3.5.79 壳 `370EF721...`）**：
  - `actions/bug_settings_apply_emotion_fixed_v3579.summary.txt`：同样发 `happy@0.90`、打开设置不碰表情直接点“应用”，日志只有 `Settings applied: model=whale_girl_qban.wgm model_ok=1 clip=idle face=open animator=self ok=1`，无 `In-place model`、无 `Face: selected open`；`FACES_AFTER_APPLY ['smile', 'smile']`，随后 `neutral@0` 正常收束并 `Face: restored open after emotion release (pref=open)`、`FACES_AFTER_RELEASE [..., 'open']`；摘要 `kept_emotion=True no_manual_face=True release_ok=True no_reload=True max_frame_last_ms=860.03 PASS=True`，`RESULT PASS`（860 ms 为模态设置窗关闭首帧，无模型重载）。
  - 显式改表情对照 `actions/reg_settings_controls_v3579.summary.txt` A 段：活跃 `happy@0.90` 中打开设置把表情从 Open 改成 Blink 再点“应用”，日志 `Settings applied: ... face=blink`、`Face: selected blink`，脸序列 `['smile', 'blink', 'blink']`，`A_PASS True`。
  - 换模型对照同文件 B 段：模型下拉从索引 140（qban）改选 139，日志 `In-place model switch requested: ...whale_girl_chibi_v47.wgm`、`In-place model load: whale_girl_chibi_v47.wgm ok=1 ms=132`、`Settings applied: model=whale_girl_chibi_v47.wgm ...`，`B_PASS True`，`RESULT PASS`。
  - 打盹回归 `actions/reg_face_nap_settings_v3579.summary.txt`：打盹中设置窗表情下拉仍显示索引 1（Open），直接点“应用”不再写 `Face: deferred while sleeping`，醒来恢复 `open`，`RESULT PASS`（`AFTER_WAKE_FACES ['blink', 'blink', 'open', 'open']`）。
  - 8 场景冒烟 `actions/release_e2e_v3579.txt`：`EXIT=0`，happy/surprised 等场景正常。
- **边界**：只验证 450×660 清醒态与“活跃 UDP happy + 设置窗直点应用 / 显式改 Blink / 切到 chibi_v47 / 打盹中应用”四类路径；设置窗是模态对话框，打开期间阻塞主循环、关闭首帧仍约 860 ms（未改）；未测只改 clip fade 数值的效果、`WHALE3D_SWITCH=relaunch` 重启换模分支、真实鼠标点下拉、其它分辨率/DPI/多显示器；`surprised` 观感偏弱仍是后续表现打磨项。

## 惊讶别名/大写漏掉 Q 版 squash 冲量（v3.5.78-qban）

`Model::applyEmotion()` 与壳的 `emotionFaceActive()` 都按小写识别 `surprised`/`surprise`/`shock`/`shocked` 四种惊讶名，但 Q 版辨识度用的 startle 冲量只匹配了小写 `surprised`/`surprise`。于是 `shock`、`shocked` 和大写 `Surprised` 虽然被引擎接受并应用表情（日志有 `Emotion: ...`），却完全不触发 `Emotion startle:` 的短促 squash/回弹；在 150×220 Q 版上等于少掉最明显的“一惊”。本轮只改壳，不动 `wg3d.dll` 权重。

- **缺陷（实测，修复前 v3.5.77 壳 `7F3C7D79...`）**：
  - `actions/bug_alias_baseline_shock.summary.txt`（`shock@0.90`）：日志有 `Emotion: shock intensity=0.90 ... face=open`，无 `Emotion startle:`，`RESULT FAIL`。
  - `actions/bug_alias_baseline_shocked.summary.txt`（`shocked@0.80`）：`Emotion: shocked intensity=0.80` 已被应用，无 startle，`RESULT FAIL`。
  - `actions/bug_alias_baseline_upper.summary.txt`（`Surprised@0.90`）：`Emotion: Surprised intensity=0.90` 已被应用，无 startle，`RESULT FAIL`。
  - 同基线对照 `actions/bug_alias_baseline_surprised.summary.txt`（小写 `surprised@0.90`）有 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40`，`RESULT PASS`。
- **修复**：只改 `hosts/win-shell/main.cpp`（7 增 1 删，commit `dfd61f9`）。`surprisedEmote` 复用已有的 `emoLower`（小写化后的 `emotion.emotion`）判断 `surprised`/`surprise`/`shock`/`shocked`，与引擎及 `emotionFaceActive()` 的别名集合一致。备份 `hosts/win-shell/_backup_main_pre_startle_alias.cpp` 与 `build/qban_v1/_backup_main_pre_startle_alias.cpp`（v3.5.77 main，`208,671 B / BCEF66251F1CC290BD2306E9DA66F9ED262B7AEE8BEB26623162E2730036BE25`）；新 `main.cpp` `209,147 B / B76824B1EEF4B4BFA7420A2B256F63A236AD3B53C02EA1BC30755E8A478AD362`；新壳 `3,794,968 B / 2BFD16CF6D6D47CCD9FC6F1506E87518619B53D32AB4FEFC344D6F7ACEA21F36`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`。
- **正反实测（修复后 v3.5.78 壳 `2BFD16CF...`，`WHALE3D_DYNAMICS=1`）**：
  - `actions/bug_alias_fixed_surprised.summary.txt`（`surprised@0.90`）`Emotion startle: surprised ... squashImpulse=0.40`，`PASS=True`。
  - `actions/bug_alias_fixed_shock.summary.txt`（`shock@0.90`）新增 `Emotion startle: shock ... squashImpulse=0.40`，`PASS=True`。
  - `actions/bug_alias_fixed_shocked.summary.txt`（`shocked@0.80`）新增 `Emotion startle: shocked ... squashImpulse=0.36`，`PASS=True`。
  - `actions/bug_alias_fixed_upper.summary.txt`（`Surprised@0.90`）新增 `Emotion startle: Surprised ... squashImpulse=0.40`，`PASS=True`。
  - 非惊讶对照 `actions/bug_alias_fixed_happy_ctrl.summary.txt`（`happy@0.90`）有 `Emotion: happy ...`、无 `Emotion startle:`，`PASS=True`。
  - 核心回归（全部 `RESULT PASS`）：`actions/reg_neutral_smile_v3578.summary.txt`、`reg_neutral_blink_v3578.summary.txt`、`reg_happy_neutral_blink_v3578.summary.txt`、`reg_manual_face_surprised_v3578.summary.txt`、`reg_surprised_nap_v3578.summary.txt`、`reg_surprised_lie_v3578.summary.txt`、`reg_emotion_release_smile_v3578.summary.txt`、`reg_care_entry_v3578.summary.txt`、`reg_care_expiry_v3578.summary.txt`、`reg_care_face_pref_v3578.summary.txt`、`reg_key_e_tracking_v3578.summary.txt`、`reg_key_b_smile_tracking_v3578.summary.txt`。
- **边界**：本轮只验证 UDP 到达时的 `Emotion startle:` 日志与冲量数值，未抓帧/未测像素位移；`surprise` 小写、`SHOCK` 全大写、零强度/低强度（≤0.05）不触发、其它情绪别名未逐一穷举；未改引擎权重，Q 版 `surprised` 表情本身观感偏弱（相对 neutral 像素差约 1.46–2.02）仍是后续独立打磨项；未测双形态、多显示器/其它 DPI。

## 调试表情键 E/B 留下过期情绪跟踪（v3.5.77-qban）

v3.5.74（托盘/设置手动选表情）和 v3.5.75（惊讶中入睡）都在 `setFace()` 清掉引擎情绪后同步清零壳侧的 `lastEmotionCommandIntensity`/`lastEmotionActive`。但键盘调试键 `E`（`toggleSmile()`）和 `B`（`triggerBlink()`）只设了 `faceTouchedThisFrame`：引擎的 `emotionActive`/负向脸已被清，`emotionName()` 却仍是上一条 UDP 命令（如 `surprised`），壳侧跟踪强度仍保留 0.9，于是 `emotionFaceActive()` 永久幻真，后续喂食等照顾表情被误判“保留活跃情绪”而跳过，基础表情偏好也回不来。

- **缺陷（实测，修复前 v3.5.76 壳 `F7E269D1...`）**：
  - 基础 `Open`，发 `surprised` 0.90 后向窗口投递扫描码 `E`：`actions/bug_key_e_tracking_v3576.summary.txt` 有 `face: smile`、`Care: feed ok`，随后 `Face: care entry kept active emotion (emotion=0.000 face=blink care=smile)`、`Face: care expiry kept active emotion (emotion=0.000 face=smile care=smile rest=open)`；`TAIL_FACES ['smile','smile','smile','smile']`，`RESULT FAIL`。
  - 基础 `Smile`，发 `surprised` 0.90 后投递扫描码 `B`：`actions/bug_key_b_smile_tracking_v3576.summary.txt` 有 `face: blink`，同样两条 `kept active emotion`（`rest=smile`）；`TAIL_FACES ['open','open','open','open']`，`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（11 增 0 删，commit `dbc74a0`）。`SDLK_E` 与 `SDLK_B` 分支在改表情后同步 `lastEmotionCommandIntensity = 0.0f; lastEmotionActive = false;`，与 v3.5.74 托盘/设置手动选表情的清理保持一致。备份 `hosts/win-shell/_backup_main_pre_key_face_tracking.cpp` 与 `build/qban_v1/_backup_main_pre_key_face_tracking.cpp`（v3.5.76 main，`207,908 B / ADCF612D130D4F7D6AE2BE14B284FB7E4A29E634A920A87FB18B44072CE46C3B`）；新 `main.cpp` `208,671 B / BCEF66251F1CC290BD2306E9DA66F9ED262B7AEE8BEB26623162E2730036BE25`；新壳 `3,794,968 B / 7F3C7D79B6830548AC4D343E9D2AE0B024665DA73859339039D6C092735764CC`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`。
- **正反实测（修复后 v3.5.77 壳 `7F3C7D79...`）**：
  - `actions/bug_key_e_tracking_fixed_v3577.summary.txt`（Open + surprised 0.90 + E）`face: smile`、`Care: feed ok`、无 `kept active emotion`，`TAIL_FACES ['smile','smile','smile','open']`、`PASS=True`。
  - `actions/bug_key_b_smile_tracking_fixed_v3577.summary.txt`（Smile + surprised 0.90 + B）`face: blink`、`Care: feed ok`、无 `kept active emotion`，`TAIL_FACES ['open','smile','smile','smile']`、`PASS=True`。
  - 核心回归 `actions/reg_neutral_smile_v3577.summary.txt`、`reg_neutral_blink_v3577.summary.txt`、`reg_happy_neutral_blink_v3577.summary.txt`、`reg_manual_face_surprised_v3577.summary.txt`、`reg_surprised_nap_v3577.summary.txt`、`reg_surprised_lie_v3577.summary.txt`、`reg_emotion_release_smile_v3577.summary.txt`、`reg_care_entry_v3577.summary.txt`、`reg_care_expiry_v3577.summary.txt`、`reg_care_face_pref_v3577.summary.txt` 全部 `RESULT PASS`。
- **边界**：`E`/`B` 是壳的键盘调试表情键，本轮探针用 `PostMessage(WM_KEYDOWN/UP, VK+扫描码)` 直接投递 SDL 窗口（窗口置顶/non-activating，真实前台键盘未测）；只验证 `surprised@0.90` 下 `E`/`B` 两键与一次喂食照顾窗口，未测 `happy`/`sad`/`angry` 活跃中按键、`auto` 基础脸、双形态、多显示器/其它 DPI；未抓帧，仅 `fps face` 与日志证据。

## 非零强度 neutral/calm/idle 清掉基础表情（v3.5.76-qban）

v3.5.73 修了零强度情绪包（`neutral@0`/`happy@0`/`surprised@0`）清 `forcedFace` 丢基础表情的问题，但 `Model::applyEmotion()` 收到非零强度的中性包（如 `neutral@0.5`、`calm@0.7`、`idle@0.3`）时同样会无条件 `forcedFace = -1`。中性名不会驱动 `emotionCurrent` 或负向脸，`emotionFaceActive()` 返回 false；而 v3.5.73 的恢复标记只在 `intensity <= 0.001` 时置位，所以基础 `Smile`/`Blink`/`Open` 会被永久清成 Auto（睁眼/自动眨眼），没有任何恢复触发；若此前有正向情绪残留，`neutral@0.5` 还会把引擎目标强度留在 0.5，让笑脸一直不释放。

- **缺陷（实测，修复前 v3.5.75 壳 `CCFDD68C...`）**：`_probe_neutral_nonzero_face.py`（450×660、`WHALE3D_FACE=smile`、`EMOTION_PORT=47946`、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`DYNAMICS=0`）启动日志 `Animator: self; clip: idle; face: smile`；发单个 `neutral` 0.50 后 1.4 秒内抓 `fps face`：`actions/bug_neutral_nonzero_face_v3575.summary.txt` 得 `AFTER_FACES ['open', 'blink']`、`RESULT FAIL`；先 `happy` 0.90 再 `neutral` 0.50、基础 `Blink`：`actions/bug_happy_neutral050_old_v3575.summary.txt` 中 `AFTER_RELEASE_FACES ['smile', ...]`、`restored_ok=False`、`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（24 增 8 删，含 `<cctype>`）。情绪包应用前把 `neutral`/`calm`/`idle` 统一规范为 lowercase 判定 `neutralEmotion`，传给 `Model::applyEmotion()` 的强度改用 `effectiveIntensity = neutralEmotion ? 0.0f : emotion.intensity`（中性名只释放情绪，不再把正向残留目标抬高）；`lastEmotionCommandIntensity` 记录实际应用强度；恢复标记条件扩展为 `(emotion.intensity <= 0.001f || neutralEmotion) && faceMode()=="auto"`，同帧走既有恢复块重套 `ui.facePref()`/`careFace`。备份 `hosts/win-shell/_backup_main_pre_neutral_nonzero_restore.cpp` 与 `build/qban_v1/_backup_main_pre_neutral_nonzero_restore.cpp`（v3.5.75 main，`206,862 B / BE6448E7429594BEDA1C70660D4A5C7528D6FD006F2778C805CB7A4502D0F258`）；新 `main.cpp` `207,908 B / ADCF612D130D4F7D6AE2BE14B284FB7E4A29E634A920A87FB18B44072CE46C3B`；新壳 `3,794,968 B / F7E269D1B20E713F2C72CF979730A0D3112B8B3152E24B1EBF12DC71B7C105DC`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`。
- **正反实测（修复后 v3.5.76 壳 `F7E269D1...`）**：
  - `actions/bug_neutral_nonzero_face_fixed_v3576.summary.txt`（Smile + `neutral` 0.50）：`AFTER_FACES ['smile','smile']`、`Face: restored smile after emotion release (pref=smile)`、`RESULT PASS`。
  - `actions/bug_blink_neutral_050_v3576.summary.txt`（Blink + `neutral` 0.50，`AFTER_FACES ['blink','blink']`）、`actions/bug_open_calm_070_v3576.summary.txt`（Open + `calm` 0.70，`['open','open']`）、`actions/bug_smile_idle_030_v3576.summary.txt`（Smile + `idle` 0.30，`['smile','smile']`）均 `RESULT PASS`。
  - `actions/reg_happy_neutral050_new_v3576.summary.txt`（Blink 先 `happy` 0.90 再 `neutral` 0.50）：`AFTER_RELEASE_FACES ['blink','blink']`、`restored_ok=True`、`RESULT PASS`（对照旧壳 `bug_happy_neutral050_old_v3575` 仍 FAIL）。
  - `actions/reg_neutral_smile_050_v3576.summary.txt`、`reg_neutral_blink_050_v3576.summary.txt`、`reg_manual_face_v3576.summary.txt`、`reg_surprised_nap_v3576.summary.txt`、`reg_surprised_lie_v3576.summary.txt`、`reg_care_entry_v3576.summary.txt`、`reg_care_expiry_v3576.summary.txt`、`reg_care_emotion_release_v3576.summary.txt`、`reg_care_face_pref_v3576.summary.txt`、`reg_emotion_release_smile/blink/auto_v3576.summary.txt`、`reg_zero_neutral_smile_v3576.summary.txt`、`reg_surprised_release_smile_v3576.summary.txt`、`reg_sad_release_smile_v3576.summary.txt`、`reg_angry_release_smile_v3576.summary.txt`、`reg_nap_face_pref_v3576.summary.txt` 全部 `RESULT PASS`；`reg_face_awake_v3576` 托盘选表情 `FPS_FACE_SEQUENCE ['smile','blink']`、`Face lines ['Face: selected smile','Face: selected auto']` 正常；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3576.txt`）。
- **边界**：探针用 UDP 本机 47946 端口与 `WM_COMMAND` 模拟托盘命令，未真实鼠标展开托盘；只验证 450×660 与 `WHALE3D_FACE` 的 `smile`/`blink`/`open`，未测 `auto` 之外的动画/多显示器/其它 DPI；未改引擎对 `neutral` 名字的 `.emotion` 记录（包强度仍原样写入日志，仅应用强度规范为 0）；`calm`/`idle` 与 `neutral` 同族处理，未单独抓截图，仅以 `fps face` 与恢复日志验证；未覆盖 `formModel`（双形态）场景。

## 惊讶情绪中入睡后残留“活跃情绪”（v3.5.75-qban）

v3.5.74 修了托盘表情菜单的假象，但 `trayNap` / `trayLie` 进入睡眠时同样直接调用 `applyFaceModeWithBlinkHold(&model, "blink")` → `Model::setFace("blink")`，会清掉引擎情绪状态，却不清 `Model::emotion` 名字。如果入睡前最后一条 UDP 情绪是 `surprised`，壳侧 `lastEmotionCommandIntensity` 仍保留旧强度 0.9；睡醒后 `emotionFaceActive()` 仍因 `emotionName()=="surprised" && lastEmotionCommandIntensity > 0.001` 返回 true，后续喂食的临时 smile 被误判“保留活跃情绪”而跳过，照顾到期也误走保留分支。

- **缺陷（实测，修复前 v3.5.74 壳 `B84E4493...`）**：`_probe_surprised_nap_wake_care.py`（450×660、`WHALE3D_FACE=open`、`EMOTION_PORT=47945`、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`DYNAMICS=0`、`CARE=1`）：发 `surprised` 0.90 → 等 `Emotion: surprised` → `WM_COMMAND 1025` 托盘 Nap，等 `Nap: on` → 再发 1025 唤醒，等 `Nap: off` → 等 0.9 秒过醒姿淡出 → `WM_COMMAND 1017` 喂食，1.5 秒窗口中部采样 → 过 2.4 秒窗口后采样 → 发 `neutral` 0.0 再喂食对照。可选第 3 参数传 1026 则走 Lie（`Lie: on` / `Nap: off`）。
  - `actions/bug_surprised_nap_wake_care_v3574.summary.txt`（Nap）：`Face: care entry kept active emotion (emotion=0.000 face=open care=smile)`、`Face: care expiry kept active emotion (...)`；`CARE1_FACES ['open','open']`、`CARE1_AFTER_WINDOW ['open','open','open','open']`、`CARE2_FACES ['smile','smile']`；`care1_face_ok=False kept_entry=True kept_expiry=True care2_face_ok=True PASS=False`、`RESULT FAIL`。
  - `actions/bug_surprised_lie_wake_care_v3574.summary.txt`（Lie）：同样 `CARE1_FACES ['open','open']`、`kept_entry=True kept_expiry=True`、`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（10 增 0 删）。在 `trayNap` 与 `trayLie` 的 `applyFaceModeWithBlinkHold(&model, "blink")` 之前各新增 `lastEmotionCommandIntensity = 0.0f; lastEmotionActive = false;`：睡眠本身会清掉引擎情绪并强制闭眼，壳同步清掉旧的惊讶强度与活跃标记，醒后 `emotionFaceActive()` 不再幽灵为真；`endNap` 仍按 `napRestoreFace`（`ui.facePref()` 或取消照顾前的快照）恢复基础表情。备份 `hosts/win-shell/_backup_main_pre_nap_emotion_tracking_reset.cpp` 与 `build/qban_v1/_backup_main_pre_nap_emotion_tracking_reset.cpp`（v3.5.74 main，`206,196 B / 159BF7C371FD595DD6F4A59BFE8CCF6059CEEBAC182F94F352BB808D1504CE7C`）；新 `main.cpp` `206,862 B / BE6448E7429594BEDA1C70660D4A5C7528D6FD006F2778C805CB7A4502D0F258`；新壳 `3,795,480 B / CCFDD68C84281C58629B48ED3D6747460DD3EAC1569A6BF87B07E6518AFAC1DC`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`。
- **正反实测（修复后 v3.5.75 壳 `CCFDD68C...`）**：
  - `actions/bug_surprised_nap_wake_care_fixed_v3575.summary.txt`（Nap）：不再出现 `kept active emotion`；`CARE1_FACES ['smile','smile']`、`CARE1_AFTER_WINDOW ['smile','smile','open','open']`、`CARE2_FACES ['smile','smile']`；`care1_face_ok=True kept_entry=False kept_expiry=False after_window_ok=True care2_face_ok=True PASS=True`、`RESULT PASS`。
  - `actions/bug_surprised_lie_wake_care_fixed_v3575.summary.txt`（Lie）：同样 PASS。
  - `actions/reg_manual_face_during_surprised_v3575.summary.txt`（v3.5.74 回归）：`care1_face_ok=True kept_entry=False kept_expiry=False PASS=True`；`actions/reg_face_awake_v3575.txt` 普通托盘选表情 `FPS_FACE_SEQUENCE ['smile','open']` 正常。
  - `actions/reg_surprised_release_smile_v3575.summary.txt`、`actions/reg_surprised_release_blink_v3575.summary.txt`、`actions/reg_sad_release_face_v3575.summary.txt`、`actions/reg_angry_release_face_v3575.summary.txt`、`actions/reg_neutral_zero_face_v3575.summary.txt`、`actions/reg_happy_zero_face_v3575.summary.txt`、`actions/reg_surprised_zero_face_v3575.summary.txt` 全部 `RESULT PASS`。
  - `actions/reg_care_entry_emotion_v3575.summary.txt`（`happy_survives=True`、`PASS=True`）、`actions/reg_care_expiry_emotion_v3575.summary.txt`（`happy_survives=True`、`PASS=True`）、`actions/reg_care_emotion_release_v3575.summary.txt`（`during_restored=True`、`PASS=True`）、`actions/reg_emotion_release_smile/blink/auto_v3575.summary.txt`、`actions/reg_nap_face_pref_v3575.summary.txt`、`actions/reg_nap_emotion_v3575.summary.txt`、`actions/reg_care_face_pref_v3575.summary.txt` 全部 PASS；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3575.txt`）。
- **边界**：探针用 `WM_COMMAND` 1025/1026/1017 模拟托盘 Nap/Lie/feed，未真实鼠标展开托盘；只覆盖“惊讶活跃中入睡→手动唤醒→喂食”，未单独测睡眠中直接点醒（`click`）、计时器自然醒（`timer`）、greet 唤醒后的照顾入口（共用同一入睡重置路径，但未逐路径抓帧）；未测 `happy`/`sad`/`angry` 活跃中入睡后的照顾入口（它们不依赖 `emotionName()+lastEmotionCommandIntensity`）、`surprised`+已有 `careFace` 入睡、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。睡眠中 UDP 整包忽略行为不变（v3.5.66）。

## 惊讶情绪中手动选表情后残留“活跃情绪”（v3.5.74-qban）

托盘/设置里的「表情」菜单由 `ShellUi` 直接调用 `applyFaceModeWithBlinkHold(model_, ...)` → `Model::setFace()`，按下时会清掉引擎内的 `emotionActive/emotionCurrent/negativeFaceCurrent`，但 **不会清掉 `Model::emotion` 名字**。如果当时最后一条 UDP 情绪是 `surprised`，壳侧的 `lastEmotionCommandIntensity` 仍保留旧强度 0.9，`emotionFaceActive()` 仍满足 `emotionName()=="surprised" && lastEmotionCommandIntensity > 0.001`，于是手动表情已经生效、实际已无情绪时，壳仍误判“情绪活跃”。

- **缺陷（实测，修复前 v3.5.73 壳 `430B714E...`）**：`_probe_manual_face_during_surprised.py`（450×660、`WHALE3D_FACE=open`、`EMOTION_PORT=47945`、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`DYNAMICS=0`）：① 发 `surprised` 0.90，等日志 `Emotion: surprised`；② `WM_COMMAND 1011` 选托盘表情 Open，等 `Face: selected open`；③ `WM_COMMAND 1017` 触发喂食，采样 2.4 秒照顾窗口；④ 超过窗口后看是否回到 Open；⑤ 再发 `neutral` 0.0，重复喂食作对照。
  - `actions/bug_manual_face_during_surprised_v3573.summary.txt`：`Face: care entry kept active emotion (emotion=0.000 face=open care=smile)`、`Face: care expiry kept active emotion (emotion=0.000 face=open care=smile rest=open)`；`CARE1_FACES ['open','open']`（窗口内本应 `smile`）、`CARE1_AFTER_WINDOW ['open','open','open','open']`、`CARE2_FACES ['smile','smile']`；`care1_face_ok=False kept_entry=True kept_expiry=True care2_face_ok=True PASS=False`、`RESULT FAIL`。说明手动表情后幽灵活跃状态一直残留，直到后续 `neutral` 才被清掉；期间照顾入口与到期都误走“保留活跃情绪”分支。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（9 增 0 删）。`faceCmd` 块在 `faceTouchedThisFrame = true` 后新增 `lastEmotionCommandIntensity = 0.0f; lastEmotionActive = false;`：托盘表情已由 `ShellUi` 的 `setFace()` 清掉引擎情绪，壳同步清掉自己的惊讶强度与活跃标记，`emotionFaceActive()` 不再被旧 `emotionName()`+旧强度误触发；后续照顾入口/到期及手动表情本身恢复正常。备份 `hosts/win-shell/_backup_main_pre_manual_face_emotion_reset.cpp` 与 `build/qban_v1/_backup_main_pre_manual_face_emotion_reset.cpp`（v3.5.73 main，`205,573 B / B27A1D2C46E7B15F9F1890D03A65F1052DD06AD5BB7110E5AD8AA5D7B3D08D3D`）；新 `main.cpp` `206,196 B / 159BF7C371FD595DD6F4A59BFE8CCF6059CEEBAC182F94F352BB808D1504CE7C`；新壳 `3,794,968 B / B84E44937436446CCD59EAB39F04423ED59370C8CEC271DF491D6FB05E0AE6E3`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`。
- **正反实测（修复后 v3.5.74 壳 `B84E4493...`）**：
  - `actions/bug_manual_face_during_surprised_fixed_v3574.summary.txt`：不再出现 `kept active emotion`；`CARE1_FACES ['smile']`、`CARE1_AFTER_WINDOW ['smile','open','open','open']`、`CARE2_FACES ['smile','smile']`；`care1_face_ok=True kept_entry=False kept_expiry=False after_window_ok=True care2_face_ok=True PASS=True`、`RESULT PASS`。
  - `actions/reg_face_awake_v3574.txt`：`FPS_FACE_SEQUENCE ['smile','open']`、`Face lines: ['Face: selected smile','Face: selected auto']`，普通清醒托盘选表情仍即时生效。
  - `actions/reg_surprised_release_smile_v3574.summary.txt`、`actions/reg_surprised_release_blink_v3574.summary.txt`、`actions/reg_sad_release_face_v3574.summary.txt`、`actions/reg_angry_release_face_v3574.summary.txt`、`actions/reg_neutral_zero_face_v3574.summary.txt`、`actions/reg_happy_zero_face_v3574.summary.txt`、`actions/reg_surprised_zero_face_v3574.summary.txt` 全部 `RESULT PASS`。
  - v3.5.70 照顾入口 `actions/reg_care_entry_emotion_v3574.summary.txt`（`happy_survives=True`、`PASS=True`）、v3.5.69 照顾到期 `actions/reg_care_expiry_emotion_v3574.summary.txt`（`happy_survives=True`、`PASS=True`）、照顾窗口同伴 `actions/reg_care_emotion_release_v3574.summary.txt`（`during_restored=True`、`PASS=True`）；v3.5.68 归零 `actions/reg_emotion_release_smile/blink/auto_v3574.summary.txt` 均 PASS；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3574.summary.txt`、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3574.summary.txt`、喂食临时表情 `actions/reg_care_face_pref_v3574.summary.txt` 均 PASS；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3574.txt`）。
- **边界**：修复点覆盖托盘/设置表情菜单的 `faceCmd` 路径；探针没有真实鼠标展开托盘菜单，而是向主窗发送了 ShellUi 已注册的 `WM_COMMAND` 1011/1017；未测该场景叠加 `careFace` 窗口内再次选表情、`surprised` 还处于 morph 淡出时的截帧观感，未测真实托盘点击、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。首次探针在窗口中部只采到 1 条 `fps face` 导致 `care1_face_ok` 误报 FAIL，放宽为窗口内至少 1 条非 blink `smile` 且无 `open` 后 PASS，不是应用回退。

## 零强度情绪包清掉基础表情（v3.5.73-qban）

`Model::applyEmotion()` 每次都会把 `forcedFace` 清成 `-1`，即使 `intensity=0.0` 且此前没有任何生效中的情绪。因此基础表情为用户所选 `Smile` 时：**直接发 `neutral` 0.0 空包**（例如控制器空闲心跳）就会立刻落回 Auto `open/blink`，且因为 `lastEmotionActive` 从未为 true，v3.5.68 的归零恢复不会触发；**用 `surprised` 0.0 代替 `neutral` 释放**时，v3.5.72 的 `emotionFaceActive()` 只看 `Model::emotionName()` 等于 `surprised`，即使强度已归零仍判活跃，既不恢复基础表情，也会在后续 2.4 秒照顾窗口入口错误跳过 `careFace`。

- **缺陷（实测，修复前 v3.5.72 壳 `47EC0C0A...`）**：`_probe_negative_release_face.py` 扩展参数 `RELEASE REL_INT INIT_INT`（`INIT_INT` 为初始包强度，默认 0.90；`baseline_count` 之后只取释放后的 `fps face`），450×660、`WHALE3D_FACE=smile`、`EMOTION_PORT=47946`、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`DYNAMICS=0`。
  - `actions/bug_neutral_zero_face_v3572.summary.txt`（初始与释放均为 `neutral` 0.0）：`Emotion: neutral ... face=open`，`EMO_FACES ['open']`、`AFTER_RELEASE_FACES ['blink','open','open','open','open','open']`、`restored_ok=False`、`RESULT FAIL`。
  - `actions/bug_surprised_zero_release_v3572.summary.txt`（先 `surprised` 0.90，再用 `surprised` 0.0 释放）：`EMO_FACES ['open']`、`AFTER_RELEASE_FACES ['open','open','open','open','open','open']`、`restored_ok=False`、`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（34 增 14 删）。① 循环外新增 `float lastEmotionCommandIntensity = 0.0f`；UDP `applyTo(model)` 成功时更新为该包 `emotion.intensity`。② `emotionFaceActive()` 的 `surprised`/`surprise`/`shock`/`shocked` 分支改为 `surprisedName && lastEmotionCommandIntensity > 0.001f`，`surprised@0` 不再算活跃。③ 每帧新增 `bool zeroEmotionClearedFace = false`；UDP 包已应用且 `emotion.intensity <= 0.001f` 且 `strcmp(model.faceMode(), "auto") == 0` 时置 true（说明该零强度包刚清掉基础 `forcedFace` 且当前无情绪脸部占用）。④ 归零恢复条件扩展为 `((lastEmotionActive && !emotionNowActive) || (zeroEmotionClearedFace && !emotionNowActive))`，恢复目标仍为 `careFace.empty() ? ui.facePref() : careFace`，日志仍 `Face: restored %s after emotion release (pref=%s)`；`napping` 跳过与 `faceTouchedThisFrame` 守卫不变。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `hosts/win-shell/_backup_main_pre_zero_emotion_restore.cpp` / `build/qban_v1/_backup_main_pre_zero_emotion_restore.cpp`（v3.5.72 main，`204,315 B / 8D7499AC4BED1A93A158DC7689C5DA2C91A43A22F24D5660C62C28131576ACEB`）；新 `main.cpp` `205,573 B / B27A1D2C46E7B15F9F1890D03A65F1052DD06AD5BB7110E5AD8AA5D7B3D08D3D`；新壳 `3,794,968 B / 430B714E11E83826FC52D6ED2C3FEBF8AEF94863A2B1C21B99C7C5196B9D1FD1`。
- **正反实测（修复后 v3.5.73 壳 `430B714E...`）**：
  - `actions/bug_neutral_zero_face_fixed_v3573.summary.txt`：`Face: restored smile after emotion release (pref=smile)`、`EMO_FACES ['smile']`、`AFTER_RELEASE_FACES ['smile','smile']`、`restored_ok=True`、`RESULT PASS`。
  - `actions/bug_surprised_zero_release_fixed_v3573.summary.txt`：`Face: restored smile after emotion release (pref=smile)`、`AFTER_RELEASE_FACES ['smile','smile']`、`restored_ok=True`、`RESULT PASS`。
  - `actions/reg_happy_zero_face_v3573.summary.txt`（初始与释放均为 `happy` 0.0）：`AFTER_RELEASE_FACES ['smile','smile']`、`restored_ok=True`、`RESULT PASS`。
  - `actions/reg_surprised_release_smile_v3573.summary.txt`、`actions/reg_surprised_release_blink_v3573.summary.txt`（正常 `neutral@0` 释放）均 `RESULT PASS`。
- **回归**：v3.5.71 负向 `actions/reg_sad_release_face_v3573.summary.txt`、`actions/reg_angry_release_face_v3573.summary.txt` 均 `PASS=True`；v3.5.70 照顾入口 `actions/reg_care_entry_emotion_v3573.summary.txt`（`happy_survives=True`、`released_ok=True`、`PASS=True`）；v3.5.69 照顾到期 `actions/reg_care_expiry_emotion_v3573.summary.txt`（`happy_survives=True`、`PASS=True`）；v3.5.68 归零 `actions/reg_emotion_release_smile_v3573.summary.txt`、`actions/reg_emotion_release_blink_v3573.summary.txt`、`actions/reg_emotion_release_auto_v3573.summary.txt` 均 `PASS=True`；照顾窗口同伴 `actions/reg_care_emotion_release_v3573.summary.txt`（`during_restored=True`、`PASS=True`）；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3573.summary.txt`（`wake_ok=True`）、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3573.summary.txt`（`ignored_sleeping=2`、`awake_ok=True`）、喂食临时表情 `actions/reg_care_face_pref_v3573.summary.txt`（`judged=['smile','smile','smile','smile']`）均 `PASS=True`；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3573.txt`）。
- **边界**：零强度包只在 `model.faceMode()=="auto"` 时视为“清掉了基础脸”；若此前有其他强制脸部状态（如打盹中忽略 UDP、或照顾窗口的临时脸）不触发此分支；未单独测“零强度包 + 照顾窗口内”的恢复目标（代码按 `careFace` 优先，未抓帧），未测真实托盘点击选表情、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。`_probe_negative_release_face.py` 扩展了 `RELEASE/REL_INT/INIT_INT` 参数与初始零强度证据判定（用 `Emotion:` 日志行），不放宽核心判据；`happy` 0.0 初始回归首次因 `negative_seen` 只认 `faceName == happy` 误报 FAIL（实际已恢复 smile），补 `INIT_INT <= 0.001` 时用日志行作为已应用证据后 PASS。`surprised` Q版视觉强度偏弱仍为后续表现打磨项，不在本版范围。

## surprised 释放后未恢复基础表情（v3.5.72-qban）

v3.5.71 的 `emotionFaceActive()` 只覆盖正向 `emotionIntensity > 0.001` 与负向 `faceName()` 为 `sad`/`angry`。`surprised` 两类信号都不产生：`Model::applyEmotion()` 中它只设 `morphSurpriseTarget`，`emotionCurrent` 保持 0、`negativeFaceCurrent` 不动，`faceName()` 在 `forcedFace=-1` 后返回 Auto 的 `open`；因此基础表情为用户所选 `Smile` 时，`surprised` 阶段已提前掉成 Auto `open`，发 `neutral` 0.0 释放后也没有任何 `Face: restored ...`，`Smile` 丢失。

- **缺陷（实测，修复前 v3.5.71 壳 `893751E7...`）**：复用 `_probe_negative_release_face.py`（450×660、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_FACE=smile`、`EMOTION_PORT=47946`、`DYNAMICS=0`），发 `surprised` 0.90 等 1.2 秒记录 `Emotion: surprised` 后 `fps face`，再发 `neutral` 0.0 轮询释放后脸部回 `smile`（最长 6 秒）。修复前 `actions/bug_surprised_release_face_v3571.summary.txt`：`EMO_FACES ['open']`、`AFTER_RELEASE_FACES ['open','open','open','open','open','open']`、`tail=['open',...]`、`restored_ok=False`、`RESULT FAIL`；日志 `Emotion: neutral ... face=open` 后无 `Face: restored ...`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（9 增 4 删）。`emotionFaceActive()` 在正向 `emotionIntensity > 0.001f` 与负向 `faceName()` 为 `sad`/`angry` 之外，再取 `Model::emotionName()`，等于 `surprised`/`surprise`/`shock`/`shocked` 时返回 true；v3.5.71 的归零恢复 `lastEmotionActive && !emotionNowActive`、v3.5.70 的入口保护、v3.5.69 的到期保护随之覆盖 `surprised`。`neutral` 命令会覆盖 `emotionName()`，因此释放时触发 `Face: restored <pref> after emotion release (pref=<pref>)`；`surprised` 阶段的惊讶 morph 仍按 `morphSurpriseCurrent` 在 420 ms 内自然淡出，壳没有额外等待该 morph 归零（公开 API 未暴露 `morphSurpriseCurrent`）。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `hosts/win-shell/_backup_main_pre_surprised_emotion_guard.cpp` / `build/qban_v1/_backup_main_pre_surprised_emotion_guard.cpp`（v3.5.71 main，`203,939 B / 79C5AE44E8D9F97DD267FF042DEA484BCCC53A81770F5FFA759284185016B183`）；新 `main.cpp` `204,315 B / 8D7499AC4BED1A93A158DC7689C5DA2C91A43A22F24D5660C62C28131576ACEB`；新壳 `3,794,968 B / 47EC0C0AB88830AF320EA251781F7AF0508801212F90E636B1642D61464153AB`。
- **正反实测（修复后 v3.5.72 壳 `47EC0C0A...`）**：`actions/bug_surprised_release_face_fixed_v3572.summary.txt`：`EMO_FACES ['open']` → `Emotion: neutral ... face=open` → `Face: restored smile after emotion release (pref=smile)` → `AFTER_RELEASE_FACES ['smile','smile']`、`tail=['smile','smile']`、`restored_ok=True`、`RESULT PASS`；`actions/reg_surprised_release_blink_v3572.summary.txt`：`AFTER_RELEASE_FACES ['blink','blink']`、`Face: restored blink after emotion release (pref=blink)`、`restored_ok=True`、`RESULT PASS`。
- **回归**：v3.5.71 负向 `actions/reg_sad_release_face_v3572.summary.txt`、`actions/reg_angry_release_face_v3572.summary.txt` 均 `PASS=True`；v3.5.70 照顾入口 `actions/reg_care_entry_emotion_v3572.summary.txt`（`happy_survives=True`、`released_ok=True`、`PASS=True`）；v3.5.69 照顾到期 `actions/reg_care_expiry_emotion_v3572.summary.txt`（`happy_survives=True`、`PASS=True`）；v3.5.68 归零 `actions/reg_emotion_release_smile_v3572.summary.txt`、`actions/reg_emotion_release_blink_v3572.summary.txt`、`actions/reg_emotion_release_auto_v3572.summary.txt` 均 `PASS=True`；照顾窗口同伴 `actions/reg_care_emotion_release_v3572.summary.txt`（`during_restored=True`、`PASS=True`）；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3572.summary.txt`（`wake_ok=True`）、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3572.summary.txt`（`ignored_sleeping=2`、`awake_ok=True`）、喂食临时表情 `actions/reg_care_face_pref_v3572.summary.txt`（`judged=['smile','smile','smile','smile']`）均 `PASS=True`；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3572.txt`）。
- **边界**：`surprised` 的活跃判定来自最近一条 UDP 情绪命令名 `Model::emotionName()`，不是 `morphSurpriseCurrent` 的瞬时值；`neutral` 命令到达即恢复基础表情，惊讶 morph 仍在 420 ms 内淡出，未测“释放后立刻再发另一个情绪”的叠加观感。未单独跑 `surprised` + 照顾入口/到期组合探针（共用同一 `emotionFaceActive()` lambda），未测真实托盘点击选表情、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。探针 `_probe_negative_release_face.py` 已扩展：对 `surprised` 用 `Emotion: surprised` 日志行作为已应用证据（`faceName` 仍为 `open`），Smile 判据忽略自然眨眼帧并要求至少 2 帧 `smile`，Blink 判据不再过滤 `blink` 帧；只是采样/判定适配，不放宽核心缺陷。`surprised` Q版视觉强度偏弱（相对 neutral 平均像素差约 1.46–2.02，低于 sad/happy）仍登记为后续表现打磨项，不在本版范围。

## 负向情绪释放后未恢复基础表情（v3.5.71-qban）

v3.5.68 的“情绪归零恢复基础表情”只检查 `model.emotionIntensity()`；但 `Model::applyEmotion()` 中只有正向情绪驱动 `emotionCurrent/emotionActive`，`sad`/`angry` 由 `negativeFaceCurrent` 驱动，`emotionIntensity()` 始终为 0。因此当基础表情为用户所选 `Smile` 时，先发 `sad` 0.90 再发 `neutral` 0.0，情绪释放后壳没有触发恢复，脸部落回引擎 Auto 的 `open/blink`，基础 `Smile` 丢失；v3.5.69/v3.5.70 的照顾入口/到期保护也因同一盲区漏掉负向情绪。

- **缺陷（实测，修复前 v3.5.70 壳 `4B2A3866...`）**：新增 `_probe_negative_release_face.py`（450×660、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_FACE=smile`、`EMOTION_PORT=47946`、`DYNAMICS=0`）：启动后发 `sad` 0.90 等 1.2 秒，确认日志 `Emotion: sad` 并采样 `fps face=`；再发 `neutral` 0.0，轮询直到释放后脸部回 `smile`（最长 6 秒）。修复前 `actions/bug_sad_release_face_v3570.summary.txt`：`EMO_FACES ['sad']`、`AFTER_RELEASE_FACES ['sad','open','open','open','open','open']`、`tail=['open',...]`、`restored_ok=False`、`RESULT FAIL`；日志 `Emotion: neutral ... face=sad` 后无 `Face: restored ...`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（26 增 17 删）。循环外状态由 `float lastEmotionCurrent` 改为 `bool lastEmotionActive`；在 `applyTemporaryCareFace` 前新增 lambda `emotionFaceActive()`：`model.emotionIntensity() > 0.001f` 或 `model.faceName()` 为 `"sad"`/`"angry"` 时返回 true。`applyTemporaryCareFace` 与 `careFace` 到期块统一改用 `emotionFaceActive()`，日志增加 `face=%s`（`Face: care entry kept active emotion (emotion=%.3f face=%s care=%s)`、`Face: care expiry kept active emotion (emotion=%.3f face=%s care=%s rest=%s)`）；归零恢复块改为 `emotionNowActive = emotionFaceActive()`，`lastEmotionActive && !emotionNowActive` 时恢复 `careFace` 或 `ui.facePref()`，日志仍为 `Face: restored %s after emotion release (pref=%s)`；末尾更新 `lastEmotionActive = emotionNowActive`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `hosts/win-shell/_backup_main_pre_negative_emotion_guard.cpp` / `build/qban_v1/_backup_main_pre_negative_emotion_guard.cpp`（`203,327 B / E18F12F2C25C581D646690E17A3283A8C182C8A242F828EE1B561E6368E20D49`）；新 `main.cpp` `203,939 B / 79C5AE44E8D9F97DD267FF042DEA484BCCC53A81770F5FFA759284185016B183`；新壳 `3,794,944 B / 893751E727D35A50FE30A05234752EA5972CBE0832F00B4CCA96D16C014AC1C7`。
- **正反实测（修复后 v3.5.71 壳 `893751E7...`）**：`actions/bug_sad_release_face_fixed_v3571.summary.txt`：`EMO_FACES ['sad']` → `Emotion: neutral ... face=sad` → `Face: restored smile after emotion release (pref=smile)` → `AFTER_RELEASE_FACES ['sad','smile']`、`tail=['sad','smile']`、`restored_ok=True`、`RESULT PASS`；`actions/reg_angry_release_face_fixed_v3571.summary.txt`：`EMO_FACES ['angry']` → `Face: restored smile after emotion release (pref=smile)` → `AFTER_RELEASE_FACES ['angry','smile']`、`RESULT PASS`。
- **回归**：v3.5.70 照顾入口 `actions/reg_care_entry_emotion_v3571.summary.txt`（`happy_survives=True`、`released_ok=True`、`PASS=True`）；v3.5.69 照顾到期 `actions/reg_care_expiry_emotion_v3571.summary.txt`（`tail=['smile','blink','smile','smile','smile']`、`happy_survives=True`、`PASS=True`）；v3.5.68 归零 `actions/reg_emotion_release_smile_v3571.summary.txt`、`actions/reg_emotion_release_blink_v3571.summary.txt`、`actions/reg_emotion_release_auto_v3571.summary.txt` 均 `PASS=True`（Blink 首次运行因 3.5 秒窗口内只采到 2 条 `release_faces` 被判 FAIL，日志已有 `Face: restored blink`，重跑采到 3 条全 `blink` 后 PASS）；照顾窗口同伴 `actions/reg_care_emotion_release_v3571.summary.txt`（`during_restored=True`、`PASS=True`）；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3571.summary.txt`（`wake_ok=True`）、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3571.summary.txt`（`ignored_sleeping=2`、`awake_ok=True`）、喂食临时表情 `actions/reg_care_face_pref_v3571.summary.txt`（`judged=['smile','smile','smile','smile']`）均 `PASS=True`；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3571.txt`），清醒 `happy` 仍 `face=smile`、`surprised` 仍 `Emotion startle` 与 `face=open`。
- **边界**：`emotionFaceActive()` 只认正向 `emotionIntensity > 0.001` 与负向 `faceName()` 为 `sad`/`angry`；`surprised` 不驱动 `emotionCurrent` 或 `negativeFaceCurrent`，`faceName()` 也不返回 `surprised`，本轮未覆盖其释放后恢复；`Model::emotionName()` 存在但未用于本轮判定。未单独跑“负向 sad/angry + 照顾入口/到期”组合探针（代码与正向共用同一 `emotionFaceActive()` lambda），未测真实托盘点击选表情、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。`surprised` Q版视觉强度偏弱（相对 neutral 平均像素差约 1.46–2.02，低于 sad/happy）仍登记为后续表现打磨项，不在本版范围。

## 照顾临时表情入口清零仍在生效的 UDP 情绪（v3.5.70-qban）

继续补全 v3.5.68/v3.5.69 的“临时表情 × UDP 情绪”状态机：v3.5.69 修好了“先临时表情、后情绪”的到期保护；反过来“先情绪、后临时表情”时，`applyCareVisual()` / 环境 perk 入口仍无条件 `applyFaceModeWithBlinkHold(careFace)`，经 `Model::setFace()` 清掉 `forcedFace=-1`、`emotionActive`、`emotionCurrent`，把已经在生效的 UDP 情绪（如 happy 0.95）在点喂食的瞬间清零；2.4 秒后临时表情到期回到基础表情，情绪没有收到 `neutral` 却已消失。

- **缺陷（实测，修复前 v3.5.69 壳 `67D4CE60...`）**：新增 `_probe_care_entry_emotion.py`（450×660、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_FACE=auto`、`EMOTION_PORT=47945`、`DYNAMICS=0`）：启动后先发 `happy` 0.95 等 0.6 秒，再托盘 `1017` 喂食（2.4 秒临时 `smile`），不发 `neutral`，跨过窗口采样 `Care: feed ok` 之后的 `fps=... face=` 尾部。修复前 `actions/bug_care_entry_emotion_v3569.summary.txt`：`tail=['smile','smile','open','open','open']`、`happy_survives=False`、`RESULT FAIL`；随后发 `neutral` 0.0 时日志 `Emotion: neutral ... face=open`，说明 happy 在喂食入口已被清掉。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（15 增 2 删）。新增局部 lambda `applyTemporaryCareFace(face)`：取 `model.emotionIntensity()`，`> 0.001f` 时只记 `Face: care entry kept active emotion (emotion=0.950 care=smile)` 并返回，不调用 `applyFaceModeWithBlinkHold`；情绪不活跃时照旧调用。`applyCareVisual()` 与 `Ambient: perk` 两个临时表情入口统一改走该 lambda；窗口到期仍由 v3.5.69 保护、情绪归零仍由 v3.5.68 恢复。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `build\qban_v1\_backup_main_pre_care_entry_emotion.cpp`（`202,613 B / F67D39A314DE7611BD26260110B00D9EFD572D3FF3B76D8FE54D8836D60BF03A`）；新 `main.cpp` `203,327 B / E18F12F2C25C581D646690E17A3283A8C182C8A242F828EE1B561E6368E20D49`；新壳 `3,793,373 B / 4B2A386696EB8DD011C1541E50016F33040FCC3EC808FCD301914279D7C720FE`。
- **正反实测（修复后 v3.5.70 壳 `4B2A3866...`）**：`actions/bug_care_entry_emotion_fixed_v3570.summary.txt`：`Emotion: happy ... face=smile` → `Care: feed ok` → `Face: care entry kept active emotion (emotion=0.950 care=smile)` → `Face: care expiry kept active emotion (emotion=0.950 care=smile rest=auto)`；窗口后 `tail=['smile','smile','smile','smile','smile']`、`happy_survives=True`；发 `neutral` 0.0 后 `FACES_FINAL_AFTER_NEUTRAL ['open']`、`released_ok=True`、`RESULT PASS`。
- **回归**：v3.5.69 照顾到期 `actions/reg_care_expiry_emotion_v3570.summary.txt` 仍 `happy_survives=True`、`released_ok=True`、`PASS=True`；v3.5.68 归零 `actions/reg_emotion_release_smile_v3570.summary.txt`、`actions/reg_emotion_release_blink_v3570.summary.txt`、`actions/reg_emotion_release_auto_v3570.summary.txt` 均 `PASS=True`；照顾窗口同伴 `actions/reg_care_emotion_release_v3570.summary.txt` 仍 `during_restored=True`、`PASS=True`；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3570.summary.txt`（`wake_ok=True`）、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3570.summary.txt`（`ignored_sleeping=2`、`awake_ok=True`）、喂食临时表情 `actions/reg_care_face_pref_v3570.summary.txt`（`judged=['smile','smile','smile','smile']`）均 `PASS=True`；`_release_e2e.py` 8 场景全部 `done`（`actions/release_e2e_v3570.txt`），清醒 `happy` 仍 `face=smile`、`surprised` 仍 `Emotion startle` 与 `face=open`。
- **边界**：只直接实测了 `happy` 生效时喂食进入临时 `smile`；工作 `open` 临时表情、环境 perk 入口与 v3.5.70 共用同一 lambda 但未单独抓帧。情绪活跃期间脸部由情绪层驱动，仍会自然眨眼（`fps face=blink` 帧），不是丢表情；因此 `_probe_care_face_pref.py` 对 Smile 的判据改为忽略 blink 帧并要求至少两个 smile 帧（旧版本因喂食清掉情绪、强制 `forcedFace=2` 才无眨眼）。未改 `Model::setFace()` 会清情绪的内部语义；未单独测 `Open` 归零时序、真实托盘点击选表情、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。

## 照顾临时表情到期切断仍在生效的 UDP 情绪（v3.5.69-qban）

承接 v3.5.68 的清醒情绪收束边界：喂食/玩耍/环境 perk 会进入 1.6–2.4 秒的临时表情窗口（`careFace`）。如果窗口内收到 UDP 情绪且一直不释放，旧的到期处理会无条件 `applyFaceModeWithBlinkHold(careRestoreFace)`；该调用经 `Model::setFace()` 清掉 `forcedFace=-1`、`emotionActive`、`emotionCurrent`，于是情绪在临时表情到期那一刻被提前切断，而不是等发送方的 `neutral` 0.0 release 自然结束。

- **缺陷（实测，修复前 v3.5.68 壳 `2D71F212...`）**：新增 `_probe_care_expiry_emotion.py`（450×660、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_FACE=auto`、`EMOTION_PORT=47944`、`DYNAMICS=0`）：启动后托盘消息 `1017` 喂食进入 2.4 s 临时 `smile`，0.35 s 后发 `happy` 0.95 且不发 `neutral`；跨过窗口后采样 `Emotion: happy` 之后的 `fps=... face=` 尾部。修复前：`actions/bug_care_expiry_emotion_v3568.summary.txt` 中 `tail=['smile','smile','blink','open','open']`、`happy_survives=False`、`RESULT FAIL`；随后发 `neutral` 0.0 时日志 `Emotion: neutral ... face=open`，说明 happy 已被窗口到期清掉。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（13 增 1 删）。`careFace` 到期块先取 `model.emotionIntensity()`：若 `> 0.001f`，跳过基础表情写回，仅记 `Face: care expiry kept active emotion (emotion=0.950 care=smile rest=auto)` 并清 `careFace`；情绪之后由 v3.5.68 的 `lastEmotionCurrent` 归零检测恢复 `ui.facePref()`。若情绪不活跃，仍走原来的 `applyFaceModeWithBlinkHold(careRestoreFace)`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `build\qban_v1\_backup_main_pre_care_expiry_emotion.cpp`（`201,843 B / E711FA986AD28846C3D7B78763168762BA4562EE3A88B0875DC000C43AE9F4EB`）；新 `main.cpp` `202,613 B / F67D39A314DE7611BD26260110B00D9EFD572D3FF3B76D8FE54D8836D60BF03A`；新壳 `3,793,261 B / 67D4CE60653DAC33DE864BDB56CF615E764F70CAA6EB040228AED27B8686B344`。
- **正反实测（修复后 v3.5.69 壳 `67D4CE60...`）**：`actions/bug_care_expiry_emotion_fixed_v3569.summary.txt`：`Care: feed ok` → `Emotion: happy ... face=smile` → `Face: care expiry kept active emotion (emotion=0.950 care=smile rest=auto)` → 窗口后 `tail=['smile','smile','smile','smile','smile']`、`happy_survives=True`；发 `neutral` 0.0 后 `FACES_FINAL_AFTER_NEUTRAL ['smile','smile','smile','smile','open']`、`released_ok=True`、`RESULT PASS`。
- **回归**：v3.5.68 清醒归零 `actions/reg_emotion_release_smile_v3569.summary.txt`（`release_faces=['smile','smile','smile']`）、`actions/reg_emotion_release_blink_v3569.summary.txt`（`['blink','blink','blink']`）、`actions/reg_emotion_release_auto_v3569.summary.txt`（`['open','open','open']`）均 `PASS=True`；照顾窗口同伴 `actions/reg_care_emotion_release_v3569.summary.txt` 仍 `during_restored=True`、`tail=['smile','smile','open']`、`PASS=True`；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3569.summary.txt`（`wake_ok=True`）、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3569.summary.txt`（`ignored_sleeping=2`、`awake_ok=True`）、喂食临时表情 `actions/reg_care_face_pref_v3569.summary.txt`（`tail=['smile','smile','smile','smile']`）均 `PASS=True`；`_release_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）全部 `done`（`actions/release_e2e_v3569.txt`），清醒 `happy` 仍 `face=smile`、`surprised` 仍 `Emotion startle` 与 `face=open`。
- **边界**：只覆盖 `careFace` 窗口到期与仍在生效的 UDP 情绪重叠；若窗口到期时情绪刚好已归零，仍走原基础表情恢复。探针的 5 秒固定等待按墙钟计，高负载下固定步长模拟时钟可能稍慢，但本轮基线/修复日志均出现完整窗口到期 `Face:` 行；发 `neutral` 后改为轮询 `fps` 直到脸部回 `open`（最长 6 秒）。未改 `Model::setFace()` 会清情绪的内部语义；未单独测环境 perk 重叠加情绪、`Open` 归零时序、真实托盘点击选表情、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。

## 清醒时 UDP 情绪归零后丢失用户基础表情（v3.5.68-qban）

「深挖bug」继续沿 v3.5.67 的基础表情边界推进：对已处于清醒状态的桌宠发送 UDP `happy`（intensity 0.90）后再发送 `neutral`（intensity 0.0，release 420ms），`Model::updateEmotion()` 会把 `emotionCurrent` 降回 0 并置 `emotionActive=false`；但 `Model::applyEmotion()` 开始时已把 `forcedFace` 清成 `-1`，因此 `updateFace()` 之后走普通眨眼定时器，画面落在 Auto 的睁眼/自动眨眼，而不是用户选的 `Smile`/`Blink`/`Open`。v3.5.67 只修了“打盹醒来/照顾临时表情到期”快照，没有覆盖清醒情绪自然结束的路径。

- **缺陷（实测，修复前 v3.5.67 壳 `82EEA0DF...`）**：
  - 新增 `_probe_emotion_release_face.py`（450×660，`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`EMOTION_PORT=47942`、`DYNAMICS=0`、`FX_TRACE=1`）：启动后发 UDP `happy` 0.90 抓 `01_happy`，0.50 s 后发 `neutral` 0.0 并依次抓 `02_released_750ms` / `03_released_2000ms` / `04_released_3500ms`，采样 `fps=... face=` 序列。
  - 修复前 Smile：`actions/bug_emotion_release_face_v3567.summary.txt`：`BASE_FACES ['smile', 'smile', 'open']`（启动早期含过渡帧）、`AFTER_RELEASE_FACES ['smile', 'open', 'open', 'open']`，跳过归零前残留的 `smile` 后 `release_faces=['open','open','open']`、`release_ok=False`、`RESULT FAIL`。
  - 修复前 Blink：`actions/bug_emotion_release_face_blink_v3567.summary.txt`：`AFTER_RELEASE_FACES ['smile', 'open', 'open', 'open']`，`release_faces=['open','open','open']`、`RESULT FAIL`。
- **修复**：只改壳 `hosts/win-shell/main.cpp`（21 增 0 删）。新增 `lastEmotionCurrent` 跟踪上一帧 `model.emotionIntensity()`；在照顾临时表情到期逻辑之后检测 `lastEmotionCurrent > 0.001f && emotionNow <= 0.001f`，且 `!napping`、本帧没有托盘表情选择或 `E`/`B` 调试热键改动（`faceTouchedThisFrame`）；恢复目标为 `careFace`（照顾临时表情仍在窗口内时）否则 `ui.facePref()`，若 `model.faceMode()` 已等于目标则跳过，否则调用 `applyFaceModeWithBlinkHold()` 并记 `Face: restored <face> after emotion release (pref=<pref>)`。未改 `shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h`；备份 `build\qban_v1\_backup_main_pre_emotion_release_face.cpp`（`200,640 B / 9540F33B7AF9A182396FFCACF47D2FC53A41FF4F70A2A1D8ECDC7E9BCADEB8A9`）；新 `main.cpp` `201,843 B / E711FA986AD28846C3D7B78763168762BA4562EE3A88B0875DC000C43AE9F4EB`；新壳 `3,792,749 B / 2D71F2123368919DF2E6C9426ECA1D75B8B378FB0BA734EDC23AAF05283993C8`。
- **正反实测（修复后 v3.5.68 壳 `2D71F212...`）**：
  - `actions/bug_emotion_release_face_fixed_v3568.summary.txt`（Smile）：`Emotion: neutral ... intensity=0.00 ...` → `Face: restored smile after emotion release (pref=smile)` → `AFTER_RELEASE_FACES ['open', 'smile', 'smile', 'smile']`（首个 `open` 是 release 跨零点当帧、恢复前采样），`release_faces=['smile','smile','smile']`、`PASS=True`。
  - `actions/bug_emotion_release_face_blink_fixed_v3568.summary.txt`（Blink）：`Face: restored blink after emotion release (pref=blink)` → `AFTER_RELEASE_FACES ['blink', 'blink', 'blink', 'blink']`，`PASS=True`。
  - Auto 对照 `actions/reg_emotion_release_auto_v3568.summary.txt`：`Face: restored` 不出现（`faceMode` 已是 `auto`），`AFTER_RELEASE_FACES ['open', 'open', 'open', 'open']`，`PASS=True`。
  - 照顾临时表情同伴探针 `_probe_care_emotion_release.py` / `actions/reg_care_emotion_release_v3568.summary.txt`（基础 Auto，先喂食进入 2.4s 临时 `smile`，期间发 happy 0.90 再发 neutral 0.0）：`Care: feed ok` → `Emotion: happy ...` → `Emotion: neutral ...` → `Face: restored smile after emotion release (pref=auto)`，`DURING_RESTORED_CARE True`，跨过 2.4s 窗口后 `FACES_TAIL ['smile','smile','smile','open']`、`PASS=True`。
  - 回归：v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3568.summary.txt` 与 `actions/reg_nap_face_pref_blink_v3568.summary.txt` 仍 `wake_ok=True`、`PASS=True`；`actions/reg_care_face_pref_v3568.summary.txt` 仍 `tail=['smile','smile','smile','smile']`、`PASS=True`；v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3568.summary.txt` 仍 `ignored_sleeping=2`、`awake_ok=True`、`PASS=True`；`_release_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）全部 `done`（`actions/release_e2e_v3568.txt`），清醒 happy 仍 `face=smile`、surprised 仍 `Emotion startle` 与 `face=open`。
- **边界**：恢复依赖 `model.emotionIntensity()` 从 >0.001 降到 <=0.001；若外部发送方一直发正 intensity 不收束，不会触发恢复。未改 `Model` 内部 `applyEmotion` 清 `forcedFace` 的语义，不改情绪期间的表情优先级；未新增引擎 getter。基础表情用 `WHALE3D_FACE=smile|blink|auto` 启动设置验证，未用真实托盘点击选择；`Open` 归零后时序、`E`/`B` 调试热键在情绪中主动改脸的 UI 语义、拖拽/转圈/空降进行中跨零点、150×220、多显示器与其它 DPI 未单独验证；固定步长探针在高负载下模拟时钟会落后墙钟，照顾窗口回归改为轮询日志直到脸部回到 `open`。

## 重新烘焙（三步）

```powershell
$env:CHIBI_EXPR='1'
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python build\build_qban.py *> build\qban_v1\build_facev2.log
& .venv\Scripts\python.exe build\wrap_qban_vrm.py
& 3d\engine\build\whale3d-cook.exe build\qban_v1\whale_girl_qban.vrm build\qban_v1\whale_girl_qban.wgm
Copy-Item build\qban_v1\whale_girl_qban.wgm 3d\assets\models\whale_girl_qban.wgm -Force
```

建模脚本每轮备份在 `build/qban_v1/_backup_build_qban_v*.py`。

## 壳源码与构建

- 源码：`F:\whale3d\WhaleGirl3DEngine-0156-build\hosts\win-shell\main.cpp`（副本 `F:\whale3d\WhaleGirl3DEngine\hosts\win-shell\main.cpp`）
- 已含补丁：默认模型 `whale_girl_qban.wgm`、默认窗口 150×220、默认 Toon + 1px 描边、轻养成 `pet_care.h`、低打扰规则（免打扰开关 / 全屏自动让位 / 输入避让）、托盘「转个圈」原地旋转、`RightArm/RightForeArm/RightHand` rig 回退、挥手指向头部外侧偏上（`outX=clamp(reach×0.70,0.24,0.44)`、`ty=hy+0.29`，150×220 下右手明显伸出）、默认 `WHALE3D_IDLE_POSE=0`、进程优先级 ABOVE_NORMAL（`WHALE3D_NO_PRIORITY=1` 可关）、真实启动自动问好挥手（`WHALE3D_GREET=0` 可关）
- 当前构建目录：`F:\whale3d\WhaleGirl3DEngine-0156-build\build\win-shell-0168`（链接 `build\dist\stage-0.168.0`；`win-shell-0165`/stage-0.165.0 为 v3.5.11 及之前历史）
- 构建命令：`F:\whale3d\WhaleGirl3DEngine-0156-build\hosts\win-shell\build.ps1 -EngineStage F:\whale3d\WhaleGirl3DEngine-0156-build\build\dist\stage-0.168.0 -SdlRoot F:\WhaleGirlPet\.toolchains\SDL3\SDL3-3.4.2 -DevkitRoot F:\WhaleGirlPet\.toolchains\w64devkit\w64devkit -BuildDir F:\whale3d\WhaleGirl3DEngine-0156-build\build\win-shell-0168`
- 引擎重编：`F:\WhaleGirlPet\.toolchains\w64devkit\w64devkit\bin\ninja.exe -C F:\whale3d\WhaleGirl3DEngine-0156-build\build\cmake-win wg3d_shared`（输出 `build\wg3d.dll` 与 `build\libwg3d.dll.a`，再同步 `stage-0.168.0`）
- 壳改动仅提交 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`，不混入引擎仓其它未提交工作

## 回归验收

- `build/qban_v1/action_e2e.py`：idle / wave / wander / gazeR / drag / dropin / happy / surprised 共 8 场景，最近结果 `exit=0`，联系表 `build/qban_v1/actions/actions_sheet.png`
- `build/qban_v1/_test_default.py`：无参启动抓帧 `default_qban.png`，验证默认模型、150×220 窗口、稳态约 29–31 fps
- `build/qban_v1/_hi_face.py` + `_hi_face_sheet.py`：450×660 三表情近景 `hi_face_sheet.png`
- `build/qban_v1/_make_showcase.py`：总览图 `qban_current_showcase.png`
- `build/qban_v1/_make_poster.py`：最终汇总海报 `qban_final_poster.png`（1500×1190，四视图 + 实机待机 + 实机启动问好 + 三表情 + 规格要点）
- `build/qban_v1/audit_tail_skirt.py`：尾/裙逐三角碰撞定量门禁（25 组弹簧极限 + 2 组步行摆腿），最近一次 `GATE: PASS`、退出码 `0`，记录见 `actions/tail_skirt_audit.txt`
- `build/qban_v1/audit_action_springs.py`：动作惯性包络下尾/左右发束逐三角穿插审计（rest + 转圈/跳跃最坏包络 + 16 组信息性 clamp；v3.5.16 按尾链 gain=3.0 更新包络），最近一次 `GATE: PASS`、退出码 `0`，记录见 `actions/action_spring_audit.txt`
- 摸头日志：`Wave: triggered by head pat`、`Wave: chain RightArm ready target=(-0.150,0.890,0.081)`

## 已知限制

- v3.5.89 打盹设置窗状态行只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、按 W 切 walk 后打盹；未单独验证躺睡状态行、设置窗模态打开期间托盘点选后状态行即时刷新（主循环暂停）、清醒 UDP 情绪/临时照顾表情下的实际状态行、150×220 与多显示器/其它 DPI；v3.5.88 设置窗下拉同步未验真实鼠标右键菜单与菜单勾选像素，未测改模型/采样器/过渡值、打盹中托盘改选后再应用与真实鼠标点下拉
- v3.5.83 中文路径修复只覆盖 2D 卡面层（`main.cpp` 清单探测 + `sprite.cpp` 清单/图集读取）；核心 3D、照顾/存档、低打扰与托盘逻辑未改。中文路径仅验证 450×660、QBan 模型、强制 `expression/angry` 卡面；默认 150×220、其它卡面 ID、非中文系统代码页与多级非 ASCII 路径未测
- `surprised` 在小尺寸下已由 v3.5.15 加强到可一眼辨认（150×220 面部 ROI 相对 neutral 约 `30.74–33.62`，约为旧权重 `18.92–20.69` 的 1.6 倍，高于同次 happy/sad）；仍未加汗滴/漫画冲击符号，后续如需更强可再评估
- 头发/花边为参数化体块拼接，并非布料级褶皱；小比例下星星、肩饰等细节辨识度有限
- 已有托盘「转个圈」原地 360° 旋转主动作（带下蹲/小跳/落地缓冲、蓝色水环粒子）、托盘「蹦一下」独立原地跳（0.78 s，峰值 0.15 m，含起跳光点与落地水花）与托盘「打个盹」休息状态（20 s 闭眼慢呼吸 + 轻摆 + 蓝色 Zzz 气泡，点击/托盘/主动作可提前唤醒）；v3.5.12 起打盹为坐姿：引擎新增 `Model::setSelfJointRotation/clearSelfJointRotations` 作用 selfSkel，壳在打盹时折叠双腿并将绘制矩阵下移 `0.160` 贴地（`NapPose` 日志 `applied=4/4`、450/150 抓帧验证；旧版壳层 `setNodeRotation` 方案已证实对自绑定关节无效并废弃）；v3.5.17 起新增托盘「躺下睡会儿」：复用同一套打盹计时/闭眼/缓动/关节姿态，壳层叠加 `-85°` 内平面旋转与 `(-0.65, +0.50)` 平移，150×220/450×660 抓帧、真实鼠标点击头部唤醒与坐→躺切换均已验证；v3.5.18 起躺睡叠加 2D 椭圆软枕与小被子，v3.5.19 起躺睡时任意左键按下均走 0.28 s 缓出唤醒（点被子/枕头不再瞬时弹起）；躺睡仍是姿态组合而非独立动画 clip，无翻身；坐姿为关节姿态 + 壳层下移而非动画 clip；v3.5.13 起托盘点按入座有 0.36 s 缓动、计时醒有 0.28 s 缓出，v3.5.14 起打盹时双臂内收 `-0.60 rad` 双手放在膝上（与缓动同步收放）；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘「叫醒她 / 叫醒她（躺睡）」、计时到点与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`；仅转圈/跳跃/坐→躺直接切换仍即时清除姿态；转圈/跳跃时已通过虚拟位移驱动引擎现有 3 条弹簧链（尾/左右发）产生惯性滞后，v3.5.16 起尾链运动增益 `motionGain=3.0`（发束 `1.0`），但裙体本身仍无独立弹簧骨；水环/气泡为 2D billboard 表现层粒子，不是布料物理（后续表现打磨项）
- 若外部干净构建管线重新覆盖 `3d/whale3d.exe`，可从 `3d/whale3d_qban_patched.exe` 恢复，或从两个私有仓 HEAD 重新构建
- v3.5.21 边界修复：免打扰/输入/全屏/打盹暂停自动漫步时，步态权重同步淡出而非停在步行态；打盹中点「空投下来」会即时唤醒（clear）后落下，点「打个招呼」会先 0.28 s 缓出唤醒再挥手
- v3.5.22 边界修复：启动约 4 秒的自动问好若撞上已开始的打盹/躺睡，会取消并记录 `Wave: greeting skipped (sleeping)`，不再在睡眠姿态上只冒爱心、不挥手；同时修正轻养成表格与 `pet_care.h` 实际数值不一致
- v3.5.23 边界修复：空投坠落途中请求打盹/躺睡会被拒绝（`Nap: ignored (busy)` / `Lie: ignored (busy)`），不会半空坐睡或带 Zzz 落地；轻养成说明修正“属性已满会提示”旧文案（实际无满值拒绝）
- v3.5.24 打盹/躺睡边界修复：只有成功执行的喂食/洗澡/玩球/打工才会唤醒打盹（`Nap: off reason=care ... poseOut=blend`）；被拒绝的照顾请求与「换个性格」不再无意义叫醒角色
- v3.5.25 启动问好边界修复：4 秒触发点若处于免打扰/输入/全屏低打扰，取消本次自动问好并记 `Wave: greeting skipped (low-disturb ...)`，解除后不再滞后补发；打盹时仍 `Wave: greeting skipped (sleeping)`
- v3.5.26 全屏托盘边界修复：全屏自动隐藏期间点托盘显示/隐藏不再把 `visible_` 置为 false，退出全屏后桌宠正常恢复；在此期间托盘菜单按有效可见性显示“显示窗口”，并新增 `Tray visibility: visible=… autoHidden=…` 日志
- v3.5.27 空投×漫步边界修复：空投坠落整段暂停自动漫步与环境微动作，不再与 `DropInState` 争抢窗口 x 或保持行走步态摆腿，落地后自动恢复漫步与步态
- v3.5.30 转圈重复触发边界修复：旋转进行中再次点「转个圈」记 `Spin: ignored (busy)`，不再瞬间回正重播下蹲，当前旋转结束后再点可正常开始（与「蹦一下」一致）
- v3.5.31 照顾/环境表情窗口边界修复：喂食/洗澡/玩球/打工或环境微笑的临时表情期间点「打个盹」/「躺下睡会儿」不再被误判 `ignored (busy)`，会立即取消临时表情进入睡眠，唤醒后恢复原基础表情
- v3.5.32 空投×主动作边界修复：空投坠落途中点「转个圈」/「蹦一下」记 `Spin: ignored (busy)` / `Jump: ignored (busy)`，不再边坠落边旋转/起跳，落地后再点正常执行
- v3.5.33 空投×问候边界修复：空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并直接取消，不再半空挥手冒爱心；落地后再点「打个招呼」正常执行
- v3.5.34 转圈/跳跃×空投边界修复：转圈或跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常空投；与 v3.5.32 的“坠落中拒绝转圈/跳跃”形成双向互斥
- v3.5.35 挥手×空投边界修复：空投开始时若已有问候/摸头/陪玩挥手的 `waveUntil` 包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），坠落/落地段不再挥手；空投请求仍正常执行，落地后再问候正常
- v3.5.36 照顾×空投边界修复：空投请求已排队或坠落进行中时，喂食/洗澡/陪她玩球/去打工/换性格统一记 `Care: ignored (busy)`，不执行、不扣金币/冷却、不写存档、不生成爱心/气泡/水环粒子、不改临时表情与数值；落地后再点正常执行（修复前半空会 `Care: feed/play ok`、冒爱心微笑，并提前消耗冷却/金币）
- v3.5.37 唤醒缓出×主动作边界修复：点醒（托盘/点击/计时）后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)` 并拒绝，不再带着盘腿坐姿旋转/起跳/下坠；缓出结束后重试正常执行，睡眠进行中点这些动作仍即时清除姿态并正常执行
- v3.5.38 问候×主动作/唤醒缓出边界修复：转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`，点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`；启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，不再在旋转/半空/坐姿上挥手冒爱心。动作结束后再点「打个招呼」正常执行；睡眠进行中点「打个招呼」仍先缓出唤醒再挥手
- v3.5.39 摸头×主动作/唤醒缓出边界修复：转圈或跳跃进行中真实鼠标点击头部只记 `Pat: ignored (busy)`，点醒后 0.28 s 姿态缓出内点击坐姿头部只记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常。睡眠中点击仍先唤醒并摸头，非头部点击粒子与拖拽不受影响
- v3.5.40 漫步×唤醒缓出边界修复：打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在盘腿坐姿缓出时横向滑行、步态不再爬升；`NapPose: self joint overrides cleared` 后自动恢复漫步。拖拽与用户主动动作不受影响
- v3.5.41 注视×唤醒缓出边界修复：打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针；`NapPose: self joint overrides cleared` 后恢复正常跟随。清醒注视、拖拽与用户主动动作不受影响
- v3.5.42 启动问好×拖拽边界修复：启动约 4 秒的一次性自动问好若正好撞上主人按住拖动宠物，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里抬手挥手或冒爱心；放下后不延迟补发。普通不拖拽启动仍正常 `Wave: triggered by greeting`，显式托盘「打个招呼」不受影响
- v3.5.43 微行为×唤醒缓出边界修复：打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间，环境微行为（glance/perk/sway）暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量；缓出结束后 `Ambient:` 照常触发。启动问好×拖拽、鼠标/环境注视×唤醒缓出的既有修复回归保持通过
- v3.5.44 转圈/跳跃×已播放挥手边界修复：在托盘问候/摸头等挥手包络尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络（沿用 0.50 s IK 淡出收臂），转圈/跳跃照常执行，动作结束后再问候正常；转圈/跳跃中再点问候仍按 v3.5.38 记 `Greet: ignored (busy)`
- v3.5.45 打盹/躺睡×已播放挥手边界修复：在托盘问候/摸头/陪玩等挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络（沿用 0.50 s IK 淡出收臂），打盹/躺睡照常立即开始，不再带着高举手臂和爱心入睡
- v3.5.46 睡前环境侧看残留边界修复：`endNap` 醒来时把睡前 `Ambient: glance` 写入的 `ambientLookUntil` 清零，短打盹后叫醒不再在缓出结束瞬间沿旧方向以满权重（0.55）侧看；醒来后的新环境 glance 与鼠标注视照常生效
- v3.5.47 注视压制×环境侧看残留边界修复：把 `ambientLookUntil` 清零从仅 `endNap` 上移到每帧检查（`napping || napPoseBlend > 0 || dragging || quietNow`），免打扰/输入区/全屏/拖拽解除后不再沿旧 glance 方向以满权重 0.55 侧看；未被中断的正常环境侧看仍按 2.3 秒窗口生效
- v3.5.48 睡眠中托盘问候×唤醒缓出边界修复：打盹中点托盘「打个招呼」先醒来，等 `napPoseBlend` 0.28 秒缓出结束后再冒爱心并装右臂挥手 IK；缓出期间若开始拖拽则取消待触发问候（`Greet: cancelled (busy)`）
- v3.5.49 睡眠中头部点击×唤醒缓出边界修复：打盹中点击头部先醒来，等 `napPoseBlend` 0.28 秒缓出结束后再冒爱心并装右臂挥手 IK（`Pat: deferred (waking)` → `Wave: triggered by head pat (deferred)`）；摸头数值仍在点击当下结算，缓出期间开始拖拽则取消待触发爱心/挥手（`Pat: cancelled (busy)`）
- v3.5.50 睡眠中成功照顾×唤醒缓出边界修复：打盹中喂食/清洁/玩耍/工作成功先醒来，数值/金币/存档/面板即时结算，粒子、冲量、表情与玩耍挥手等 `napPoseBlend` 0.28 秒缓出结束后再播放（`Care: deferred (waking)` → `Care: visuals resumed`）；缓出期间开始拖拽则取消待播放视觉（`Care: cancelled (busy)`）
- v3.5.51 睡眠中/唤醒缓出内身体点击×唤醒缓出边界修复：打盹中或缓出窗口内点非头部身体，5 颗 Circle 粒子等 `napPoseBlend` 0.28 秒缓出结束后再冒（`Tap: deferred (waking)` → `Tap: visuals resumed`）；缓出期间若开始拖拽则取消延迟粒子（`Tap: cancelled (busy)`）
- v3.5.52 转圈/跳跃进行中照顾动作×主动作边界修复：转圈或跳跃播放中点喂食/清洁/玩耍/工作统一记 `Care: ignored (busy)`，不扣金币/冷却、不写照顾存档、不冒粒子/改表情/挥手，动作结束后再点正常执行
- v3.5.53 启动自动问好×照顾临时表情/已播放挥手边界修复：启动约 4 秒问好撞上 `careFace` 窗口记 `Wave: greeting skipped (care)`，撞上 `waveUntil` 挥手包络记 `Wave: greeting skipped (waving)`，取消本次问好、不重置挥手计时、不重复冒爱心
- v3.5.54 转圈/跳跃进行中非头部身体点击×主动作边界修复：转圈或跳跃播放中点非头部身体只记 `Tap: ignored (busy)`，不再额外冒 5 颗 Circle 粒子，动作结束后再点正常执行
- v3.5.55 托盘双击可见性边界修复：隐藏态或可见态双击托盘时，首次单击造成的可见性翻转会在 `WM_LBUTTONDBLCLK` 恢复原状态并吞掉尾随的抬起事件，设置窗期间保持原隐藏/可见状态、关闭设置后不再反相切换，下一次单击仍即时生效；第一次抬起至第二次按下之间仍会有系统双击间隔内的瞬时闪动（已知限制）
- v3.5.56 睡眠表情选择边界修复：打盹中从托盘「表情」选 Auto/Open/Blink/Smile 不再切掉闭眼 morph，只更新醒来要恢复的基础表情并记 `Face: deferred while sleeping face=...`；醒来后按最新选择恢复，选择 Blink 也不会在醒来时退回旧 `open`。清醒时表情菜单仍即时生效
- v3.5.57 临时表情期间选表情边界修复：清醒时照顾/环境小开心临时表情（`careFace`）生效的 1.6–2.4 秒内改选 Blink/Open/Smile，会同步更新 `careRestoreFace`；到期后恢复用户最新选择，不再按旧基础表情覆盖（环境 perk 与照顾共用同一路径，但直接实测用的是喂食触发）
- v3.5.58 全屏自动隐藏×托盘右键菜单边界修复：全屏自动隐藏期间右键托盘不再把桌宠自身进程顶成前台清掉 `fullscreen`/把窗口弹出，菜单关闭后前台还给原窗口；全屏应用退出/最小化后即使前台仍停在桌宠自身进程也会恢复显示。仅在 1920×1080 置顶无边框 Tk 模拟全屏下实测，未覆盖独占全屏游戏或多显示器混合 DPI
- v3.5.59 `WHALE3D_CARE=0` 关闭边界修复：关闭后托盘隐藏「照顾她」子菜单与照顾状态、忽略全部照顾命令、不加载/不写 `WHALE3D_CARE_FILE`（即使显式指定）、不扣数值/不切表情/不冒粒子；默认照顾路径与 `WHALE3D_CARE=1` 不变
- v3.5.60 基础表情偏好显示边界修复：托盘「表情」勾选与设置窗表情下拉改读用户基础选择 `facePref_`，不再显示打盹闭眼或照顾临时表情；打盹中打开设置直接点「应用」不会再把基础表情改成 Blink，醒来仍恢复 `Open`（只验证设置窗下拉/应用/醒来链路，托盘勾选仅代码同源）
- v3.5.61 多实例开关解析修复：`WHALE3D_MULTI_INSTANCE` 全部按 `atoi(v)==1` 判断，`=0`/非 1 不再绕过单实例互斥锁，第二次窗口化启动静默退出；`=1` 仍允许多实例（只验证 0/1 两个值，沿用既有数值语义）
- v3.5.62 空投顶部边界修复：窗口被拖到工作区顶部以上、落点高于常规起落线时，空投起点取 `min(usable.y - wh - 8, targetY)`，不再先向下闪一帧再弹回；无坠落空间时原地落地（`from y=... to y=... (0 px)`）；未改空投重力/粒子/落点（只验证 450×660 与 y=-640/y=0）
- v3.5.63 漫步越界走回修复：窗口被拖到工作区左/右边界外后开启「让她走走」，不再一帧瞬移到边界，而是按 `speed*dt` 每帧走回屏内并在进入工作区后正常反弹；只验证 450×660、x=-250 与 x=1600，未测 150×220、多显示器或其它 DPI
- v3.5.64 `WHALE3D_WAVE=0` 唤醒待播放视觉修复：关闭挥手包络后，睡眠中被点醒/叫醒的摸头爱心、照顾粒子/临时表情/冲量、身体点击 5 颗 Circle 仍按 0.28 s 姿态缓出结束后恢复，不再永久挂起；默认 `waveOn=1` 不变，托盘问候/启动问好仍受 `waveOn` 控制；只验证 450×660
- v3.5.65 空投坠落期间点击修复：下坠中点击头部/身体不再触发摸头爱心/数值、挥手 IK、身体 5 颗 Circle 或 `pick`，统一记 `Pat/Tap: ignored (busy)`；左键按下仍按原有“接在手里”逻辑取消空投，落地后点击不变；证据使用慢速重力（40）与身体探针关闭动力学固定拾取点
- v3.5.66 打盹中 UDP 情绪边界修复：`napping=true` 期间收到的情绪包整包忽略并记 `Emotion ignored (sleeping)`，不再清掉闭眼 `forcedFace`、顶开睡眼或触发 `surprised` 冲量；不排队，醒来后新包恢复生效；只验证 450×660，未单独用 `surprised` 抓帧
- v3.5.67 情绪后基础表情恢复修复：打盹/躺睡与照顾/环境临时表情的基础表情快照改用 `ShellUi::facePref()`，不再使用被 UDP 情绪清成 `auto` 的 `Model::faceMode()`；UDP `happy` 后打盹醒来仍恢复用户所选 `Smile`/`Blink`，喂食临时微笑到期仍恢复 `Smile`；未改清醒时情绪覆盖显式基础表情的既有优先级，环境 perk 未单独抓帧，只验证 450×660
- v3.5.68 清醒情绪归零基础表情恢复：UDP 情绪以 `neutral` intensity 0.0 收束到 0 后，壳重新套用 `ShellUi::facePref()`（照顾临时表情窗口内优先保持 `careFace`），不再停在 Auto 的睁眼/自动眨眼；验证 `Smile`/`Blink` 与 Auto 对照及照顾窗口同伴场景；不改情绪期间优先级，未用真实托盘点击选表情，未测 `Open` 归零时序、拖拽/空投跨零点、150×220、多显示器/其它 DPI
- v3.5.69 照顾临时表情到期保留活跃情绪：`careFace` 1.6–2.4 s 窗口到期时若 UDP 情绪仍生效（`emotionIntensity > 0.001`），跳过基础表情写回，避免 `Model::setFace()` 清掉仍在进行的情绪；验证基础 Auto 喂食窗口内 happy 0.95 跨窗口仍保持 smile、发 neutral 0.0 后回落 open，以及 v3.5.65~v3.5.68 既有回归；未单测环境 perk 重叠加情绪、真实托盘点击、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.70 临时表情入口保留已生效情绪：UDP 情绪已生效时再触发喂食/玩耍/环境 perk，不再经 `Model::setFace()` 清掉情绪，记 `Face: care entry kept active emotion`；验证先 happy 0.95 再喂食、跨过 2.4 s 窗口后仍 smile，发 neutral 0.0 后回落 open，以及 v3.5.65~v3.5.69 回归；仅直接验证喂食入口，工作 `open` 与环境 perk 共用同一路径但未单独抓帧，未测真实托盘点击、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.71 负向情绪释放恢复基础表情：`emotionFaceActive()` 统一覆盖正向 `emotionIntensity` 与负向 `faceName()` 为 `sad`/`angry`；验证基础 Smile 下发 sad/angry 0.90 再 neutral 0.0 均恢复 smile，并复跑 v3.5.65~v3.5.70 回归；`surprised` 仍不在判定范围（无 `emotionCurrent`/`negativeFaceCurrent`，`faceName()` 不返回 `surprised`），未单测负向 + 照顾入口/到期组合、真实托盘点击、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.72 surprised 释放恢复基础表情：`emotionFaceActive()` 增查 `Model::emotionName()` 为 `surprised`/`surprise`/`shock`/`shocked`；验证基础 Smile/Blink 下 surprised 0.90 再 neutral 0.0 恢复对应基础表情，并复跑 v3.5.65~v3.5.71 回归；按命令名在 neutral 到达时恢复，惊讶 morph 仍 420 ms 淡出，未单测 surprised + 照顾组合、释放后立刻叠加另一情绪、真实托盘点击、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.73 零强度情绪包恢复基础表情：`Model::applyEmotion()` 对 `neutral@0`/`happy@0`/`surprised@0` 都会清 `forcedFace`，壳记录最后已应用包强度并要求 `surprised` 活跃时强度 > 0.001，零强度包把 `faceMode()` 清成 `auto` 时同帧重套 `facePref()`/`careFace`；验证基础 Smile 下 neutral@0、happy@0、surprised@0 均保持/恢复 smile，并复跑 v3.5.65~v3.5.72 回归；未单测零强度包 + 照顾窗口组合、真实托盘点击、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.74 惊讶中手动选表情：`faceCmd` 托盘表情选择时清 `lastEmotionCommandIntensity`/`lastEmotionActive`，避免 `setFace()` 清掉引擎情绪后 `emotionName()` 仍为 surprised 导致 `emotionFaceActive()` 幽灵为真、照顾入口和到期被错误跳过；验证 surprised 中选 Open 后喂食显示 smile 并按时回 Open，`neutral@0` 后喂食对照正常；未测照顾窗口内再次选表情、真实托盘鼠标展开、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.75 惊讶中入睡：`trayNap`/`trayLie` 进入睡眠强制 `blink` 前清 `lastEmotionCommandIntensity`/`lastEmotionActive`，修复 `setFace("blink")` 清掉引擎情绪但 `emotionName()` 仍为 surprised 导致醒后照顾入口/到期被错误跳过；验证 Nap/Lie 两种入睡后喂食显示 smile 并按时回 Open、`neutral@0` 后对照正常；未测点击/计时器/greet 唤醒、已有 careFace 时入睡、拖拽/空投跨窗口、150×220、多显示器/其它 DPI
- v3.5.76 非零中性情绪：`neutral`/`calm`/`idle` 包应用强度规范为 0 并把恢复标记扩展到任意强度的中性包，修复 `neutral@0.5` 等把基础 `Smile`/`Blink`/`Open` 永久清成 Auto 以及正向情绪残留被 `neutral@0.5` 卡在 smile 的问题；验证 Smile/Blink/Open 三种基础脸、三种中性名、`happy`→`neutral@0.5` 与既有情绪/照顾/睡眠回归；仅 `fps face`+日志证据，未测双形态、多显示器或其它 DPI
- v3.5.77 调试键 E/B：`SDLK_E`（toggleSmile）/`SDLK_B`（triggerBlink）改表情后同步清 `lastEmotionCommandIntensity`/`lastEmotionActive`，修复惊讶活跃中按 E/B 后 `emotionFaceActive()` 仍幻真、照顾表情被跳过且基础脸不恢复的问题；验证 E（Open）与 B（Smile）两例及 10 项核心回归；探针用 `PostMessage` 投递扫描码，未测真实前台键盘、其它活跃情绪、双形态、多显示器/其它 DPI
- v3.5.78 惊讶别名 startle：Q 版 squash 冲量改按已有的小写化 `emoLower` 判断并覆盖 `surprised`/`surprise`/`shock`/`shocked` 四种引擎已接受的惊讶名，修复 `shock`/`shocked`/大写包只应用表情、不触发 `Emotion startle:` 的缺口；验证四种惊讶输入与 `happy` 非惊讶对照、12 项核心回归；只验 startle 日志与冲量数值，未抓帧、未改表情权重、未穷举全部大小写组合，双形态/多显示器/其它 DPI 未测
- v3.5.79 设置窗应用：模型路径改按 `GetFullPathNameW` + 大小写不敏感比较，只有模型或表情选择变化才重设表情并写 `faceCmd`，修复未改模型/表情直点“应用”仍原地重载同一模型并清掉活跃 UDP 情绪/临时照顾表情的问题；验证活跃 happy 直点应用、显式改 Blink、切 chibi_v47、打盹设置回归与 8 场景 E2E；设置窗模态期间仍阻塞主循环、关闭首帧约 860 ms 未改，未测只改 clip fade、relaunch 换模、真实鼠标点下拉、其它分辨率/DPI/多显示器
- v3.5.80 情绪切换残留 smile：非正向情绪不再把 `emotionIntensity` 设成自身强度，而将旧 smile 释放目标置 0，修复 happy 后切 sad/surprised 旧笑脸叠加层不释放、`surprised` 一直 `face=smile` 的缺陷（`surprised` 实测稳定后 `face=open`，sad 截帧与直接 sad 一致）；只验 450×660、QBan 单模型、手动 UDP 100/300ms 包与三类既有回归，未测 150×220、其它 DPI/多显示器、双形态、连续快速切换，单帧像素阈值未作为判据
- v3.5.81 调试 B 键 blink：`triggerBlink()` 现在清除所有情绪/负向层/morph 状态，壳在 220 ms 后恢复 `careFace` 或 `ui.facePref()`，修复 sad/angry 下 B 键日志仍是旧情绪且不眨眼、happy 下 blink 结束后旧笑脸弹回、Smile 基础表情被丢成 auto 的问题；只验 450×660、QBan 模型、`open/smile` 偏好与 `sad/angry/happy/surprised@0.90` 手动 UDP 包，未测 150×220、其它 DPI/多显示器、Blink 偏好、打盹中按 B 的单列探针，`surprised` 视觉强度弱仍为后续打磨项
- v3.5.82 打盹中按调试 E/B 键：壳在 `napping` 下对 E 忽略 `toggleSmile`、对 B 立即重按 `blink`，修复按 E 把睡眼切成 `smile` 睁眼、按 B 在 0.18–0.22 s 间可能闪现睁眼的问题；只验 450×660、QBan 模型、`open` 偏好、坐姿打盹下 E/B，未测 150×220、躺睡、其它 DPI/多显示器、打盹中 E 后醒来的完整回归，`surprised` 视觉强度弱仍为后续打磨项
- v3.5.83 中文解压路径下 2D 卡面层不可用：壳的 2D 清单探测与图集读取改走 `SDL_IOFromFile` / `SDL_LoadFile`（UTF-8 → 宽字符）并用 `stbi_load_from_memory` 解码，修复中文目录下 `Sprite layer unavailable: manifest missing`；只验 450×660、QBan 模型、中文目录与强制 `expression/angry` 卡面，未测 150×220、非中文系统代码页、多级非 ASCII 路径、其它卡面 ID 与情绪自动触发卡面
- v3.5.84 打盹中按调试 W 键：`SDLK_W` 在 `napping || napPoseBlend > 0.0f` 时记 `Anim: key W ignored (sleeping/waking)` 并保持当前 clip，不再把睡梦中切到 `walk`、醒来后继续原地走；清醒 W 切换 walk/idle 回归通过；未测 150×220、躺睡、打盹前已 walk、与 E/B 组合及多显示器
- v3.5.85 打盹 base clip 冻结：打盹前已在 walk 或打盹中从托盘 Clip 选 Walk，都会在睡眠中保持 `idle`（日志 `Nap: base clip hold walk -> idle (restore on wake)`），醒来后恢复 `walk`（日志 `Nap: base clip restored walk`）；坐→躺 `trayswitch` 不提前恢复；只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘坐/躺打盹与 W/托盘 Clip 菜单，未测 150×220、自动漫步、其它唤醒原因、非 walk 资产 clip 与多显示器
- v3.5.86 打盹 Clip 最新选择同步：托盘/设置窗选 Clip 后经 `clipCmd` 通知主循环，打盹中选 Idle 清掉暂存 Walk（`Clip: deferred while sleeping clip=idle`）、选 Walk 重新压回 idle 并暂存，修复先 Walk 再 Idle 醒来仍恢复旧 Walk 与重复选 Walk 跳过保持；验证 1 条缺陷探针 + 5 条回归，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘动态 Clip 子菜单，设置窗/旧 `ID_TRAY_CLIP` 仅接线未单独 E2E，未测 150×220、躺睡连续改选、非 walk 资产 clip、其它唤醒原因与多显示器
- v3.5.87 打盹设置窗 Clip 偏好同步：主循环每帧把有效偏好（有暂存 walk 则 walk，否则当前 clip）同步给 `ShellUi::clipPref_`，托盘勾选/设置窗下拉显示 Walk，设置窗原样点“应用”不再清掉暂存 Walk；验证原样应用、显式改选 Idle/Walk 与 5 条旧回归，全部 `PASS=True`，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘坐姿打盹，托盘勾选未单独像素断言，未测 150×220、躺睡设置窗、非 walk 资产 clip、其它唤醒原因与多显示器
- v3.5.88 设置窗下拉同步：设置窗模态打开期间托盘点 Clip/Face 会立即用 `CB_SETCURSEL` 刷新窗内下拉，原样点“应用”不再回滚新选择；验证 idle/open→托盘 Walk/Smile→原样应用日志为 `clip=walk face=smile`，7 条回归全部 `PASS=True`，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、`WM_COMMAND` 模拟托盘选择，未验真实鼠标托盘菜单与菜单勾选像素，未测设置窗打开期间改模型/采样器/过渡、打盹中托盘改选后再应用、150×220 与多显示器
- v3.5.89 打盹设置窗状态行同步：睡眠期间初始状态行改显示保存偏好 `clipPref_`/`facePref_`，与下拉 Walk/Open 一致，不再显示临时 held idle/blink；验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、按 W 切 walk 后打盹，`shown=('walk','open') PASS=True`，5 条设置回归 PASS，未单独验躺睡状态行、150×220、模态打开期间状态行即时刷新、清醒 UDP 情绪/临时表情状态行与多显示器
- v3.5.90 设置窗状态行随托盘同步：模态设置窗打开时经 `WM_COMMAND` 改选 Clip Walk/Face Smile，下拉 `1/3` 与状态行统一显示 `walk / smile`（`shown=('walk','smile') PASS=True`），修复前 v3.5.89 状态行停在 `idle / open`；验证 450×660、QBan 模型、初始 `open`、`WHALE3D_CARE=0`，8 条回归 PASS；未验证真实鼠标托盘右键菜单/勾选像素、模态期间改模型/采样器/过渡值、躺睡状态行、150×220 与多显示器/其它 DPI
- v3.5.91 设置窗键盘导航：自建模态窗改用 `IsDialogMessageW`，下拉框和按钮补 `WS_TABSTOP`，初始焦点给模型下拉；实测初始焦点 `2007`、Enter 触发 `Settings applied`、Tab 序列 `2001,2002,2003,2008,2004,2005,2007,2001`、Esc 关闭窗口，7 条设置/打盹回归 PASS；探针用 `PostMessage` 而非真实键盘，未测 Shift+Tab、方向键选下拉项、输入过渡数值与多显示器/其它 DPI
- v3.5.92 托盘免打扰文案纠偏：菜单项从“免打扰（隐藏桌宠）”改为“免打扰（静默主动行为）”，与“只静默主动行为、不隐藏窗口”的实际语义一致；实测菜单文本切换、DND 开启后窗口仍可见、6 条设置/退出回归 PASS，并顺带验证设置窗下拉方向键选值与 Enter 应用；探针用 `PostMessage`+`MN_GETHMENU` 而非真实鼠标右键/勾选像素，只验 450×660、QBan、初始 `open`、`WHALE3D_CARE=0`
- v3.5.93 说明文案与包内菜单对齐：修正低打扰功能段仍写旧菜单名及“文案保留旧名”的过时描述，历史托盘真鼠标记录加注现菜单文案；说明探针修复前 `feature_ok=False mouse_ok=False PASS=False`、修复后 `PASS=True`，壳/引擎/模型未改；只验说明文本，未重跑真实鼠标托盘
- v3.5.94 发布包启动器便携化：包根 `启动鲸鱼娘.lnk` 写死开发机绝对路径且图标指向旧 `WhaleGirlLoli` 目录，改用 `%~dp0` 的 `启动鲸鱼娘.bat` 并从 zip 移除旧 `.lnk`，同步 Q版说明；探针修复前 `PASS=False`、修复后发布目录/zip 解压目录 `PASS=True`，并从空格+中文独立目录经批处理实测启动到解压目录内的 exe；壳/引擎/模型未改，未在第二台电脑实机验证
- v3.5.95 托盘 tooltip 刷新：`setClipPref()` 仅在 clip 实际变化时调用 `updateTrayTip()`，`updateTrayTip()` 改用 `clipPref_`/`facePref_`（null 兜底）显示与托盘勾选/设置状态行一致的用户偏好；修复前按 W 后 `CLIP_NOW walk` 但真实 UIA tooltip 仍 `idle · open`（`PASS=False`），修复后变为 `walk · open`、开免打扰追加 `· 免打扰`（`PASS=True`）；Face Smile→打盹→唤醒 tooltip 稳定 `idle · smile`；3 条旧回归 PASS；只验 450×660 QBan、`CARE=0`、`DYNAMICS=0` 与 UIA 文本读取，未做悬停截屏像素断言、真实鼠标托盘点选、150×220、多显示器/其它 DPI；未动 `surprised` 表现与代码签名
- v3.5.96 托盘双击消抖：第一次 `WM_LBUTTONUP` 不再立即翻转可见性，改为 `GetDoubleClickTime()`（约 500 ms） `WM_TIMER` 到期后才切单击；`WM_LBUTTONDBLCLK` 取消定时器直接打开设置，消除双击时桌宠瞬时隐藏/闪现；探针修复前可见/隐藏态 `after_up` 分别为 `0/1`（`PASS=False`），修复后 `1/0`（`PASS=True`）；真实鼠标 hidden/visible/single 三组回归符合预期；旧 tooltip/键盘/DND 回归 PASS；只验 450×660 QBan、本机托盘 rect、未录屏测肉眼闪动、未验 150×220/多显示器/其它 DPI；未动 `surprised` 与代码签名
- v3.5.97 发布 sidecar 同源：`_rebuild_release_zip.py` 重建 zip 后自动重算并写回 `WhaleGirlQBan_v1.zip.sha256`，修复 `Q版说明.md`/壳变化后 sidecar 仍停在上一版哈希的问题；探针修复前 `STALE True PASS False`，修复后 `STALE False PASS True`，回下载包复验同样通过；只改发布脚本与说明，未改壳/引擎/模型，未测 sidecar 写入失败场景；未动 `surprised` 表现与代码签名
- v3.5.98 设置窗非模态：`showSettings()` 移除嵌套 `GetMessageW`，设置窗改为非阻塞并用子类转发 `Tab`/`Enter`/`Esc` 保留键盘导航；修复打开设置期间主循环停摆（`fps_during=0`、UDP `happy` 不响应），关闭后 `max_frame_last_ms` 从 860.03 降至 26.85；睡眠中设置窗应用表情/clip 改走原子命令延后，避免睡眼被顶开；键盘/Tab/方向键/关闭设置/打盹设置/状态行/托盘同步回归 PASS；只改壳 `shell_ui.cpp`，未改引擎/模型；未测真实键盘 Shift+Tab、下拉展开 Enter、150×220、多显示器/其它 DPI；未动 `surprised` 与代码签名
- v3.5.99 惊讶照顾日志可诊断性：单发 `surprised@0.9` 实测为引擎持续保持（直到 `neutral@0` 才释放），判定 `emotionFaceActive()` 追踪命令强度符合语义，未改行为；仅给照顾入口/到期 kept-active 日志补 `name=surprised cmd=0.90`，避免 `emotion=0.000 face=open` 被误读成幽灵情绪；手动表情/打盹醒来照顾回归 PASS；只改壳 `main.cpp` 日志与注释，未动引擎/模型；未调 `surprised` 视觉强度与代码签名
- v3.5.100 唤醒缓出多照顾命令队列：`wakeCarePending` 单槽改 `std::vector<int>`，缓出内连续喂食+陪玩不再丢掉第一个动作视觉，两个 `Care: visuals resumed` 依次执行；睡眠/繁忙取消路径不变；单次陪玩、拖拽取消、`WAVE=0` 回归通过；只改壳 `main.cpp`，未动引擎/模型；未测真实鼠标连点、三连命令、150×220/多显示器/其它 DPI 与代码签名
- v3.5.101 唤醒缓出多身体点击计数：`wakeBodyPending` 单布尔改计数，缓出内连续两次身体点击不再合并成一次 Circle 粒子，恢复日志 `Tap: visuals resumed (bursts=2)`；拖拽取消与清醒即时点击回归通过；只改壳 `main.cpp`，未动引擎/模型；未测三连及以上连点、150×220/多显示器/其它 DPI 与代码签名
- v3.5.102 唤醒缓出头部点击不再丢弃：移除 `Pat: ignored (waking)` 早退，`wakePatPending` 改计数，缓出内第二下真实点头也延后恢复 Heart 与挥手；只改壳 `main.cpp`，未动引擎/模型；未测三连及以上连点、150×220/多显示器/其它 DPI 与代码签名
- v3.5.103 设置窗未改动 Apply 不再重置 Walk：仅在采样器实际变化或换模型时调用 `setAnimator`，避免 `activeClip=0` 静默回 Idle；只改壳 `shell_ui.cpp`，未动引擎/模型；未测 ozz、多显示器/其它 DPI 与代码签名
- v3.5.104 免打扰立即取消主动 ambient 微笑：新增 `careFaceAmbient` 区分主动微笑与用户照顾，DND/打字/全屏命中时立刻恢复基础脸并清临时表情；不改用户主动照顾/打招呼的既有表现，不回滚已生成粒子；只改壳 `main.cpp`，未测多显示器/其它 DPI 与代码签名
- v3.5.105 醒来缓出期按 E 不再破坏闭眼偏好：`napPoseBlend > 0` 时忽略 E 并记录日志，清醒后 E 仍可切换；只改壳 `main.cpp`，不改 B 键眨眼语义；未测躺睡、多显示器/其它 DPI 与代码签名
- v3.5.106 `WHALE3D_WAVE=0` 兼容回退下显式消费启动/托盘/延后问候标志，避免 `greetPending` 常驻导致 ambient 永不触发；只改壳 `main.cpp`，不改默认 WAVE=1 表现；未测无有效 aimModel 的真实模型、多显示器/其它 DPI 与代码签名
- v3.5.107 打盹中设置窗改选 Walk 醒来仍 Idle：在睡眠 `clipCmd` 的 walk 分支补写 `napRestoreClip="walk"`，使非模态设置窗的延后选择在醒来时恢复；基线 v3.5.87 回归 `wakeB=('idle','open')`、`PASS=False`，修复后 `wakeB=('walk','open')`、`PASS=True`，retoggle / 清醒 Walk Reset / 真实键盘 Shift+Tab 与下拉 Enter 回归 PASS；只改壳 `main.cpp`，未动引擎/模型；未测多显示器/其它 DPI、三连以上 clip 切换与代码签名
- v3.5.108 全屏自动隐藏漏掉非模态设置窗：`ShellUi::setAutoHidden()` 进入全屏时同步 `ShowWindow(settings_, SW_HIDE)`，退出时 `SW_SHOWNA` 无激活恢复同一窗口；基线 `settings_visible=True zorder_above=True PASS=False`，修复后 `settings_during_fs=False restore=True settings_restored=True PASS=True`，全屏托盘切换/全屏托盘菜单/普通设置退出回归 PASS；只改壳 `shell_ui.cpp`，未测独占全屏、多显示器/混合 DPI、全屏期间新开设置窗与代码签名
- v3.5.109 全屏自动隐藏与设置窗的二次状态切换：`setAutoHidden()` 对设置窗可见性做幂等同步（同状态不再提前返回），`showSettings()` 可重新显示已隐藏的同一设置窗并 `forceForeground()`（新建也改用它），`main.cpp` 在外部全屏应用重新拿到前台时重复 `ui.setAutoHidden(true)`；重入基线 `settings_hidden_after_return=False PASS=False`、重开基线 `reopened=False PASS=False`，修复后两场景均 PASS，v3.5.108 原场景与托盘显示/菜单/设置退出/真实键盘回归 PASS；改 `shell_ui.cpp` 与 `main.cpp`，未测独占全屏、多显示器/混合 DPI、物理托盘双击与代码签名
- v3.5.110 托盘单击待定期间右键打开菜单：右键分支先 `KillTimer` 并清空 `trayClickPending_`（`WM_RBUTTONDOWN` 与 `WM_RBUTTONUP`/`WM_CONTEXTMENU` 均取消）再 `showTrayMenu()`；基线 `fired_while_menu=True visible_while_menu=False PASS=False`，修复后 `fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`，双击防闪烁/隐藏双击/全屏菜单回归 PASS；只改 `shell_ui.cpp`，托盘点击为消息模拟，未验物理鼠标、不同双击时间与代码签名
- v3.5.111 Q版产品模型显示名：设置窗 `modelDisplayName()` 为 `whale_girl_qban.wgm` 补「鲸鱼娘 Q版」分支；基线下拉 `'鲸鱼娘 v1 · whale_girl_qban.wgm'`、状态行「当前：鲸鱼娘 v1」`PASS=False`，修复后「鲸鱼娘 Q版」下拉/初始状态/应用后状态均 `PASS=True`；设置窗同步/键盘/Apply 回归 PASS；只改 `shell_ui.cpp`，未验多显示器/其它 DPI、代码签名
- v3.5.112 空投落地不再重置手选 Walk：删除 `main.cpp` `dropIn.onLand` 里 `clipName=="walk" → wander.requestClip(idle)` 旧逻辑（当前漫步已是 gait blend，不会切 base clip 到 walk）；基线选中 Walk 后空投落地状态 `walk → idle`、`before_walk=True after_walk=False PASS=False`，修复后前后均 `walk`、`PASS=True`；`WHALE3D_WANDER=1` 空投暂停/落地回归通过；只改 `main.cpp`，未单独复跑 W/设置窗 Walk 路径、多显示器/其它 DPI、代码签名
- v3.5.113 免打扰中途取消自动问候挥手：启动 4 秒自动问候挥手进行中开 DND，不再继续播到 1.8 秒；新增 `waveAutoGreeting` 并在 `quietNow` 帧检查时打 `Wave: cancelled (low-disturb …)` 立即收臂，显式托盘问候/摸头/照顾陪玩不受影响；基线 `positive_after=1 cancel_logged=False PASS=False`，修复后 `positive_after=0 cancel_logged=True PASS=True`，DND 下显式托盘问候 `wave_left=0.93` 仍正常；启动前 DND 回归仍跳过问好；只改 `main.cpp`，输入区/全屏未分别单测、物理托盘点击/多显示器/代码签名未验
- v3.5.114 托盘单击待定期间右键桌宠打开菜单不再被延迟单击隐藏：`ShellUi::showTrayMenu()` 开头同样 KillTimer 并记录 `Tray: single-click cancelled (pet menu opened)`，覆盖 SDL 右键桌宠路径；基线 `fired_while_menu=True visible_while_menu=False PASS=False`，修复后 `fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`；托盘图标右键与普通单击双回归均 PASS；只改 `shell_ui.cpp`，自动化消息复现、未用物理鼠标/多显示器/代码签名未验
- v3.5.115 托盘单击待定期间点击桌宠不再 500ms 后隐藏桌宠：新增 `ShellUi::cancelPendingTrayClick(why)` 统一取消待定单击，SDL 左键按下时调用并记录 `Tray: single-click cancelled (pet click)`；基线 `fired_after_pet_click=True visible_after=False PASS=False`，修复后 `fired_after_pet_click=False visible_after=True PASS=True`；普通托盘单击、托盘右键、桌宠右键三回归均 PASS；改 `main.cpp/shell_ui.cpp/shell_ui.h`，自动化消息复现、未用物理鼠标/多显示器/代码签名未验
- v3.5.116 托盘悬停提示补充打盹/躺睡状态：`updateTrayTip()` 按 `napActive/lieActive` 追加 ` · 打盹` 或 ` · 躺睡`（躺睡优先），主循环在进入/退出睡眠时调用 `ui.refreshTrayTip()`；基线六段提示均无睡眠字样 `PASS=False`，修复后打盹/躺睡/唤醒与免打扰叠加六项断言全 True `PASS=True`，v3.5.115 托盘单击回归 PASS；只改壳 `main.cpp/shell_ui.cpp/shell_ui.h`，UIA 读提示文本、未测 Windows 10 物理悬停/多显示器/代码签名
- v3.5.117 设置窗状态行补充打盹/躺睡状态：`updateSettingsStatusLine()` 在 animator 后追加 ` · 打盹`/` · 躺睡`，`refreshTrayTip()` 扩为 `refreshSleepUi()` 同时刷新托盘提示与设置窗；基线四段状态行均无睡眠字样 `PASS=False`，修复后打盹/躺睡/唤醒八项断言全 True `PASS=True`，v3.5.116 托盘提示与 v3.5.89 打盹 Walk 偏好回归均 PASS；只改壳 `main.cpp/shell_ui.cpp/shell_ui.h`，程序化 WM_COMMAND、未测真实鼠标/`ozz`/多显示器/代码签名
- v3.5.118 Explorer 重启后托盘图标提示立即恢复完整状态：`TaskbarCreated` 分支在 `addTrayIcon()` 成功后补调 `updateTrayTip()` 并记录 `Tray: re-added after TaskbarCreated; tooltip refreshed`；基线外部删图标后重加只显示 `鲸鱼娘 · 桌面宠物`、`restored_tip_full=False PASS=False`，修复后恢复含 `idle/open/打盹/Lv.1/免打扰` 的完整提示，七项断言全 True `PASS=True`，v3.5.116/117 两回归均 PASS；只改 `shell_ui.cpp`，模拟 `NIM_DELETE`+`TaskbarCreated`、未真实重启 Explorer/多显示器/代码签名
- v3.5.119 打盹中设置窗点“应用”后状态行保留打盹/躺睡：新增 `currentSleepSuffix()` 供 `updateSettingsStatusLine()` 与 `applySettings()` 的“已应用”确认共用；基线 `nap_before` 含 `打盹`、`nap_after=已应用：... / self` 无睡眠段 `PASS=False`，修复后 `nap_after=已应用：... / self · 打盹` 十一项断言全 True `PASS=True`，v3.5.117/118/111 三回归均 PASS；只改 `shell_ui.h/cpp`，未测打盹中改 Clip/Face 后 Apply 组合与躺睡中 Apply
- v3.5.120 设置窗同时改动画+表情点“应用”后表情下拉框不再回退：新增 `syncSettingsCombos()` 只同步 Clip/Face 下拉框，`applySettings()` 在写入“已应用”后 `ok` 时补调它；基线 `awake_cur1=(1,1)`、`awake_status2=walk / open`、打盹同理且唤醒仍 open `PASS=False`，修复后 `awake_cur1=(1,3)`、二次 Apply 仍 `walk / smile`、打盹二次 Apply 仍 `idle / smile · 打盹`、唤醒保留 smile，十五项断言全 True `PASS=True`，v3.5.119/117/118/111 四回归均 PASS；只改 `shell_ui.h/cpp`，未用真实鼠标操作下拉
- v3.5.121 设置窗选到不支持的采样器 ozz 失败后不再卡死：`syncSettingsCombos()` 补同步 Animator 下拉框到实际 `model_->animatorName()`，`applySettings()` 写完状态文本后无条件调用它（原仅 `ok` 时）；基线选 ozz 失败后下拉停在 `(0,1,0)`，随后只改 Face=Smile 的点 Apply 仍被拒，四次 Apply 全 `ok=0` `PASS=False`；修复后失败后下拉回 `(0,1,1)`，改 Face=Smile 成功 `idle / smile / self`，再次选 Blink+ozz 失败回退 `(0,3,1)`、不动控件 Apply 成功，`rejected=2 accepted=2`、十一项断言全 True `PASS=True`，v3.5.120/119/117/118/111 五回归均 PASS；只改 `shell_ui.cpp`，未用真实鼠标操作下拉
- v3.5.122 设置窗过渡输入被拒或 Apply 失败后不再显示/改动错误过渡：`applySettings()` 把过渡解析与写入拆开，先在 `ok` 成立后（模型加载/采样器切换成功）才 `setClipFadeSeconds` 并导出 `WHALE3D_CLIP_FADE`，末尾把 `IDC_SET_FADE` 写回实际生效值；基线 `b_fade=5/c_fade=abc/d_fade=-1`，选 `0.5`+`ozz` 失败后状态 `未应用…已保留` 但 `e_fade=0.5`、重开 `0.50` `PASS=False`；修复后 B/C/D/E 均 `0.18`，失败后重开 `0.18`、无 0.500 日志，重开后有效 `0.5` Apply 成功 `0.50`，十项断言全 True `PASS=True`，v3.5.121/120/119/117/118/111 六回归均 PASS；只改 `shell_ui.cpp`，未用真实键鼠输入
- v3.5.123 设置窗过渡编辑框保留合法小数精度：新增 `formatFadeSeconds()`（`%.6f` 后裁尾零、至少保留两位小数），替换初始化与 Apply 写回两处 `%.2f`；基线填 `0.123` 后编辑框被截成 `0.12`、原样再 Apply 把真实过渡 `0.123` 静默改成 `0.120`、重开也显示 `0.12` `PASS=False`；修复后填 `0.123` 显示并生效 `0.123`，原样再 Apply 与重开后 Apply 均保持 `0.123`，八项断言全 True `PASS=True`，v3.5.122/121/120/119/117/118/111 七回归均 PASS；只改 `shell_ui.cpp`，未用真实键鼠输入
- v3.5.124 设置窗过渡输入要求完整有限数字：`wcstod` 后检查尾部只允许空白且 `isfinite`，拒绝 `0.5abc`、`0.5s`、`1,5`、`0.25xyz` 并保留原值、记 `not a number` 日志；前后空白的 ` 0.5 ` 与 `0.25` 仍正常应用，基线 `0.5abc` 应用 0.50、`1,5` 应用 1.00、原值后加后缀再应用一次 `PASS=False`；修复后八项断言全 True `PASS=True`，v3.5.123/122/121/120/119/117/118/111 八回归均 PASS；只改 `shell_ui.cpp`，未用真实键鼠输入
- v3.5.125 设置窗损坏模型 Apply 失败不再假报“已应用”：`applySettings()` 用 `requestedModelFailed` 标记请求模型加载失败，`ok` 改为 `modelOk && !requestedModelFailed`，失败时整次 Apply 拒绝、过渡/动画/表情保持原值并显示 `未应用…已保留 鲸鱼娘 Q版 · idle / open`；`syncSettingsCombos()` 同步 `IDC_SET_MODEL` 回当前模型，坏文件不再反复重试；基线选坏模型后仍 `已应用 idle / smile / self`、过渡变 `0.50`、模型下拉卡在坏文件并第二次重试 `PASS=False`；修复后七项断言全 True `PASS=True`，九项旧回归均 PASS；只改 `shell_ui.cpp`，坏文件只存在于探针临时副本
- v3.5.126 设置窗合法切换模型后若后续步骤失败则回滚旧模型：`applySettings()` 在加载新模型前捕获旧 clip/face/animator/fade，`switchedToNewModel` 标记新模型已成功加载；后续 animator/clip/face 任一步使 `ok=false` 时 reload 旧模型并恢复旧状态，记 `Model rollback` / `Model rollback ok` 日志；基线切到 `zz_copy_test.wgm` 后因 Animator=`ozz` 失败仍停在新模型、旧 Smile/0.132 丢成 auto/0.18、状态写 `未应用…已保留 鲸鱼娘 v1 · idle / auto`（PASS=False）；修复后回滚到 QBan 并保留 `idle / smile / self` 与 `0.132`，C/D 后续操作与合法切换均通过（十项断言全 True `PASS=True`），十项旧回归均 PASS；只改 `shell_ui.cpp`
- v3.5.127 修复 `WHALE3D_SWITCH=relaunch` 模型切换路径：`applySettings()` 在 `restartWithModel()` 前先 `loadCookedAsset(newModelPath)` 预检并记 `Relaunch model precheck`，坏模型不再关闭旧宠而是按失败路径保留旧模型、设置窗和“未应用…已保留”状态；合法模型预检成功才重启；`WHALE3D_CLIP_FADE` 改用 `formatFadeSeconds()` 传值，`0.1234` 不再被 `%.3f` 截成 `0.123`；基线坏模型旧宠退出且无宠物窗口（九项断言全 False `PASS=False`）、合法切换过渡变 `0.123`；修复后坏模型旧宠存活并显示未应用、合法切换新宠 `0.1234` 保留（两项各九项断言全 True `PASS=True`），十一项旧回归均 PASS；只改 `shell_ui.cpp`
- v3.5.128 修复设置窗过渡输入接受 C99 十六进制浮点：`applySettings()` 在 `wcstod()` 前用 `hasHexFloatPrefix()` 拒绝可选空白/正负号后的 `0x`/`0X` 前缀，`0x1p0` 不再应用为 `1.00` 秒、`0x1.8p0` 不再为 `1.50`、`-0x1p-1` 不再触发恢复默认，` 0X1P0 ` 同样拒绝；`0.25`、`1e-1`、` 0.5 ` 仍正常应用，`1,5` 仍拒绝；基线四项十六进制断言全 False `PASS=False`，修复后十项断言全 True `PASS=True`，九项旧回归均 PASS；只改 `shell_ui.cpp`
- v3.5.129 修复 `WHALE3D_SWITCH=relaunch` 清空过渡后切换模型时新宠继承旧 `WHALE3D_CLIP_FADE` 的问题：`applySettings()` 在 `fadeRequest==kFadeNone` 时删除该环境变量并记 `Relaunch fade: inherited override cleared (empty edit)`；基线先 Apply `0.5` 再清空过渡切到第二模型，新宠 `new_fade=0.50` 且子进程日志 `Clip fade: 0.500s (asset default 0.180s)`，修复后 `new_fade=0.18`（与 fresh 对照一致）；`fresh`/`stale` 两场景八项断言全 True `PASS=True`，十项旧回归均 PASS；只改 `shell_ui.cpp`
- v3.5.130 修复中文/非 ASCII 文件名的 `.wgm` 在设置窗可见但无法加载的问题：引擎 `src/model.cpp` 新增 `openCookedFile()` 在 Windows 下转 UTF-16 后 `_wfopen`（替换 cooked 读取/sidecar 6 处窄路径 `fopen`，用 `v168-clean` 增量重编 `wg3d.dll`），壳 `main.cpp` 用 `CommandLineToArgvW(GetCommandLineW())` 重建 UTF-8 `argv` 以保住 relaunch 子进程路径；基线 in-place `ok=0 ms=0` / ASCII 对照 `ok=1`，修复后 in-place `ok=1`、relaunch 子进程加载 `测试模型.wgm`、`--clips` 直读中文路径，十三项旧回归 PASS
- v3.5.131 修复中文安装目录下的两处窄路径问题：`fileExists()` 改用 `SDL_IOFromFile` 支持 UTF-8 基目录，避免非 `3d` 工作目录启动时报 `Cooked load failed`；`initLog()` 改用 `moduleLogPathWide()` + `_wgetenv(L"WHALE3D_LOG")` + `_wfopen`，中文目录下 `whale3d.log` 正常生成；中文目录/ASCII 对照四模式 `PASS=True`，十五项旧回归 PASS；只改 `main.cpp`
- v3.5.132 修复非 CP936 Unicode 路径下照顾状态/日记不落盘：`main.cpp` 通过 `_wgetenv` + `utf8FromWide` 读取 `WHALE3D_CARE_FILE` / `WHALE3D_DIARY_FILE` / `APPDATA` 并用 `CreateDirectoryW` 建目录；`pet_care.h` 用 `std::filesystem::u8path` 打开 4 处流；`🐟存档` 显式路径与 `🐟用户\AppData\Roaming` 默认目录读写及重启加载均 `PASS=True`，十九项旧回归 PASS；只改 `main.cpp` 与 `pet_care.h`
- v3.5.133 修复中文/非 ANSI 包目录下 `content.json` 被静默判成 absent 的 fail-open：`content_manifest.cpp` 新增 `manifestFsPath`（`std::filesystem::u8path`），3 处窄 `std::ifstream` 改为 `filesystem::path`；中文目录有效清单 `verified`、损坏清单 `FAIL` 退出 1，ASCII 对照与 11 项关键旧回归 PASS；只改 `content_manifest.cpp`
- v3.5.134 正式 QBan 包接入包根 `content.json`：壳 `main.cpp` 新增 `packageRootForBase()`，旧 `3d/content.json` 未命中时若 exe 目录名为 `3d` 且上级有清单则按包根校验；正式包生成 `content.json`（模型/图集/卡面清单 3 文件 + 18 个 card id）并纳入 zip；基线 `root_ascii`/`root_cn` 均 `absent`（PASS=False），修复后 `root_ascii`/`root_cn`/`legacy_exe`/正式发布目录均 `verified`、`corrupt_cn` 退出 1、`absent_ascii` 正常；旧清单 `valid_ascii`/`corrupt_cn` 与 `action_e2e.py` 8 场景回归通过；只改壳 `main.cpp` 与发布清单
- v3.5.135 畸形 `content.json` 不再启动崩溃：`content_manifest.cpp` 在解析成功后的 schema/字段校验外增加 `try/catch (std::exception)`，缺失 `files`/`model` 或 `cards` 类型错误由未处理异常（退出码 3221225501 / 0xC000001D、无 `Content manifest:` 日志）改为 `Content manifest: FAIL (content.json malformed: ...)` 退出 1；`missing_fields`/`missing_model`/`bad_cards` 三项基线 `PASS=False` → 修复后 `PASS=True`，`wrong_types`/`bad_json`/`missing_file` 与 v3.5.133/v3.5.134 清单回归全 PASS，`action_e2e.py` 8 场景完成；只改 `content_manifest.cpp`
- v3.5.136 设置窗模型列表 QBan 优先：`shell_ui.cpp` 的 `listCookedModels()` 排序由优先 `whale_girl.wgm` 改为优先 `whale_girl_qban.wgm`，空列表兜底与 `applySettings()` 默认模型同步改为 QBan；基线探针三项多模型顺序为旧模型在前、`selected=2`、`PASS=False`，修复后 QBan 第一、`selected=0`、`PASS=True`；正式包/根目录标签探针与清单、动作回归全 PASS
- v3.5.137 照顾状态/日记写入失败不再假报成功：`main.cpp` 增加 `saveCareChecked(where)`，动作/定时/退出保存失败打印 `Care: state save FAIL`，退出日记按 `writeDiary()` 返回值打印成功或 `Care: diary FAIL`；基线阻塞路径仍打印 `Care: diary ->` 且 `PASS=False`，修复后失败路径三项 FAIL 日志齐全 `PASS=True`，正常路径与 Unicode 照顾、模型、清单、动作回归全 PASS
- v3.5.138 无头诊断输出支持非 ANSI 路径：`perf_stats.h` 的 `WHALE3D_TRACE` 改 `_wgetenv`+`_wfopen`、`--summary` 经 `openUtf8()` 转 UTF-16 打开，`main.cpp` 的 `--shot` 改 `wideFromUtf8`+`_wfopen`；基线 `🐟诊断` 目录 `summary/trace` 缺失、`shot: cannot open`、`PASS=False`，修复后三文件齐全且 `PASS=True`，ASCII 对照与照顾/模型/清单/动作回归全 PASS
- v3.5.139 场景 JSON 支持非 ANSI 路径：`scene_json.h` 的 `loadSceneJson()` 在 Windows 下经 `MultiByteToWideChar` 转 UTF-16 后用 `_wfopen` 读入文本再 `nlohmann::json::parse`；基线 `🐟场景\scene.json` 报 `Scene: scene: cannot open`、`PASS=False`，修复后正常解析 `Scene: main (main)`、`PASS=True`，ASCII 对照与无头诊断/照顾/模型/清单/动作回归全 PASS
- v3.5.140 顶部边缘空投不再假落地：`DropInState::step()` 在 `targetY <= launchY` 时原地落位并打印 `drop: landed in place ... (no fall room)`，不调用 `onLand()`；基线 0 px 坠落仍 `impact=87 px/s`、`squash impulse=0.35`、`PASS=False`，修复后无冲量/粒子且 `PASS=True`，正常空投仍 `impact=2253 px/s`、`squash impulse=1.00`，设置窗打开时托盘退出 238 ms 实测通过
- v3.5.141 设置窗模型下拉即时发现新模型：`shell_ui.cpp` 新增 `refreshModelChoices()`，`CBN_DROPDOWN` 时重扫 `assets/models/*.wgm` 并保留当前选中项；基线新增 `zz_probe_model_refresh.wgm` 后下拉仍 2 项 `PASS=False`，修复后展开即 3 项并可见新模型、删除后回到 2 项，选中项 `写实 v45` 始终保留，`PASS=True`；设置/打盹/键盘下拉/动作回归全 PASS
- v3.5.142 设置窗保留外部启动模型：`shell_ui.cpp` 增加 `modelChoicePaths_` 与 `normalizedFsPath()/sameFsPath()`，`refreshModelChoices()` 收录当前外部模型真实路径，`applySettings()` 按路径映射而不是拼 `assets/models/<文件名>`；基线外部启动 `custom_ext.wgm` 后下拉只显示 QBan、原样应用日志切回 QBan `PASS=False`，修复后外部模型显示并选中、原样应用不切换，显式选 QBan 仍可切换，`PASS=True`；新模型重扫/真实鼠标下拉/设置键盘/打盹/退出/空投/Unicode/动作回归全 PASS
- v3.5.143 外部同名模型不再误选包内行：`refreshModelChoices()` 先按全路径全表匹配、再回退文件名，并给非 `assets/models` 行加 `（外部）` 后缀；基线外部同名 `whale_girl_qban.wgm` 启动时两行标签相同、默认选中包内第 0 行、原样应用触发 `In-place` 切回包内 QBan `PASS=False`；修复后外部行选中并标注、原样应用不切换，显式选包内行仍正常切换，`PASS=True`
- v3.5.144 设置窗打开期间暂停自动漫步：`shell_ui.h` 增加 `settingsOpen()`，`main.cpp` 的 `wander.step(...)` 暂停条件加入 `ui.settingsOpen()`；基线设置窗打开后 1.2 秒仍走 `111 px`、无暂停日志 `PASS=False`；修复后同场景位移 `0 px`，日志 `wander: paused=1 enabled=1`，关闭后 `paused=0` 且恢复行走 `72 px`，外部模型/下拉重扫/托盘退出回归全 PASS
- v3.5.145 设置窗打开期间暂停环境微动作：`main.cpp` 增加 `settingsHold = ui.settingsOpen()`，环境状态机 `busy`、环境张望失效与环境微笑取消均纳入；基线设置窗打开后 2.5 秒仍触发 3 条 `Ambient:`（张望/小开心/张望）`PASS=False`；修复后同场景 0 条，关闭后恢复 2 条，设置窗漫步暂停与外部模型/重扫/托盘退出回归全 PASS
- v3.5.146 设置窗打开期间跳过启动自动问好：`main.cpp` 启动问好分支新增 `ui.settingsOpen()` 跳过并记 `Wave: greeting skipped (settings)`，已播放的启动挥手则记 `Wave: cancelled (settings)`；基线设置窗保持打开时仍 `Wave: triggered by greeting` `PASS=False`；修复后只记跳过、关闭后不补发，正常启动问候与 DND 取消问好回归均 PASS
- v3.5.147 设置窗打开期间暂停打盹自动醒计时：`main.cpp` 新增 `napSettingsHold`，每帧把设置窗打开时长累加并从打盹计时条件扣除；基线 `WHALE3D_NAP_SECONDS=3` 设置窗打开 4.2 秒内仍 `Nap: off reason=timer elapsed=3.0s` `PASS=False`；修复后设置窗期间无自动醒，关闭后 `elapsed=7.3s` 按剩余时间醒，打盹裁剪/问候/环境/漫步/外部模型/托盘退出回归全 PASS
- v3.5.148 设置窗打开期间暂停鼠标注视/环境侧看：`main.cpp` 的 `gazeSuppressed` 加入 `ui.settingsOpen()`；基线光标停在设置窗中心时 `look: active=1 weight=0.55` `PASS=False`；修复后设置窗期间 `active=0 weight=0.00`，关闭设置窗光标回宠物后恢复 `active=1 weight=0.55`，打盹计时/问候/环境/漫步/外部模型/托盘退出回归全 PASS
- v3.5.149 设置窗打开期间保留输入避让状态：低打扰轮询在本进程窗口（设置窗）为前台时令 `typing = lowDisturbTyping`；基线从 EDIT 打开设置窗后误清 `LowDisturb: typing=0`，保持 7 秒再关闭回 EDIT 时 0.9 秒内漏出 `Ambient: perk` `PASS=False`；修复后设置窗期间与关闭后均无 `typing=0`/`Ambient:`，`typing_state_after_close=1` `PASS=True`，旧设置窗/注视/打盹计时/问好/环境/漫步/托盘退出回归全 PASS
- v3.5.150 增强 Q版 `surprised` 稳态辨识度：壳层在惊讶持有期间叠加轻微绷直拉伸（竖 +5.0%、横/纵 -2.4%，10/s 进入 7/s 释放）；基线 `WHALE3D_DYNAMICS=0` 稳态 `surprised_vs_neutral_mean=2.753`、`pixels=8928`、身高增量 1 px `PASS=False`；修复后 `mean=12.533`、`pixels=34298`、`height_gain=21`、释放回归 `delta=2`，`Surprise posture: on/off` 日志齐全，全部设置窗/情绪/动作回归 PASS
- v3.5.151 托盘隐藏桌宠后保持安静：`ShellUi::petShown()` 暴露手动可见性并并入 `quietNow`，隐藏期间暂停自动漫步、环境微动作/侧看/注视，跳过并消费启动问好，重新显示后恢复且不补发；基线隐藏 5.5 秒内 `dx_hidden=464`、`wander_logs_hidden=156`、`ambient_hidden=2`、`greet_hidden=True` `PASS=False`；修复后 `dx_hidden=0`、两项隐藏计数 0、`Wave: greeting skipped (hidden)`、显示后 `dx_resume=68`/`ambient_after=2`/`greet_after=False` `PASS=True`，旧设置窗/低打扰/情绪/动作回归全 PASS
- v3.5.152 隐藏期间停止不可见渲染并节流：`main.cpp` 在 `stageHidden = !ui.petShown() || SDL_WINDOW_HIDDEN` 时跳过 GL 绘制/命中回读/区域重建/交换并把帧尾间隔改为 100 ms，卡面 overlay 同步隐藏、显示后恢复；基线隐藏 CPU `0.328 s/3s (10.9%)`、`fps=30.0` `PASS=False`；修复后隐藏 CPU `0.000 s (0.0%)`、`fps=0.0`，显示后 `108.6%`、`23.8 fps`，隐藏安静与卡面 overlay 探针 `PASS=True`，旧设置窗/低打扰/情绪/动作回归全 PASS
- v3.5.153 最小化窗口纳入隐藏安静与渲染跳过，并让托盘一次点击恢复：`main.cpp` 以 `SDL_WINDOW_MINIMIZED` 计算 `minimizedNow` 并入 `hiddenNow/quietNow` 与 `stageHidden`，最小化时跳过 GL 渲染/回读/交换并节流，漫步/环境/启动问好被暂停并记 `Wave: greeting skipped (minimized)`；`shell_ui.cpp` 在 `applyVisibility()` 对 `IsIconic` 调 `SW_SHOWNOACTIVATE`、菜单最小化时显示「显示窗口」、托盘点击在最小化时请求显示而非隐藏；基线最小化 CPU `10.4%`、`fps=30.0`、漫步 144 条、环境 2 次、问好触发、一次托盘点击无法恢复 `PASS=False`；修复后最小化 CPU `0.6%`、`fps=0.0`、三项主动行为计数 0、一次点击 `IsIconic=False` 且不抢焦点、恢复后 `92.0%`/`24.5 fps`、`PASS=True`，旧隐藏/设置窗/低打扰/情绪/动作回归全 PASS
- v3.5.154 宠物日记跨天不丢前一天：`pet_care.h` 的 `ensureDay()` 改日期前快照次日落的 `diaryLine()`（含当日喂食/洗澡/玩球/打工/摸头计数），`writeDiary()` 合并已完成日与当天并按日期排序/去重/保留最新 30 行；`main.cpp` 在 `care.tick(dt)` 后检测 `hasPendingFinishedDays()` 立即落盘并记 `Care: diary day rollover ok/FAIL`；基线预置昨天存档启动后只写出今天「安静地陪着主人」行、昨天丢失 `PASS=False`；修复后昨天行带 `喂食3次、洗澡2次、玩球1次、打工1次、摸头4次` 且运行中即写出，排序/去重/30 天上限探针 5 项全 True，care Unicode/保存失败与最小化/隐藏回归全 PASS
- v3.5.155 跨天日记写入失败退避：`main.cpp` 新增 `diaryRetryTimer`，待写队列非空时仅在计时器归零才尝试 `writeDiary()`，失败置 60 秒冷却，正常跨天仍当帧写入；基线日记路径为目录时 4 秒刷出 116 条 `Care: diary day rollover FAIL` `PASS=False`；修复后 4 秒仅 1 条、路径恢复后约 60 秒退避到期自动写出昨天行与今天行、5 项断言全 True，v3.5.154 日记跨天/排序探针与 care/最小化/隐藏回归全 PASS
- v3.5.156 任务栏/托盘前台不再清掉输入避让：`main.cpp` 低打扰轮询新增 `trayClass` 分支，`Shell_TrayWnd`/`Shell_SecondaryTrayWnd` 短暂前台时沿用 `typing=lowDisturbTyping`；基线从任务栏打开设置窗再切回编辑器时日志出现 `LowDisturb: typing=0 class=Shell_TrayWnd` 且关窗后漏出 4 条 `Ambient:` `PASS=False`；修复后无 typing=0、关窗后 `ambient_after_close=0`、9 项断言全 True，设置窗环境暂停/关闭恢复、设置窗保留输入、隐藏安静/渲染跳过、跨天日记与最小化恢复回归全 PASS
- v3.5.157 任务栏/托盘短暂前台保持全屏自动隐藏：`main.cpp` 低打扰轮询 `trayClass` 分支在之前记录的全屏窗口仍存活/可见/未最小化时继续 `fs=true`；基线全屏应用前台点 `Shell_TrayWnd` 时日志 `LowDisturb: fullscreen=0 class=Shell_TrayWnd`、`visible_with_tray=True` 桌宠被弹到全屏上方 `PASS=False`；修复后 `fs0_from_tray=False`、`visible_with_tray=False`、离开全屏后 `fs0_on_leave=True` / `visible_after_leave=True`，10 项断言全 True，任务栏输入避让、设置窗环境暂停/输入、隐藏安静/渲染跳过、跨天日记与最小化恢复回归全 PASS
- v3.5.158 日记/照顾状态原子写入：`pet_care.h` 新增 `petCareWriteAtomic`（临时文件 `<target>.tmp.<pid>` 写完 `flush/close` 后 Windows `MoveFileExW` 原子替换、失败清理临时文件并保留旧文件），`writeDiary()` 与 `save()` 均改为先构建完整内容再原子替换；基线 125.8 MB 放大日记退出写入时监控到 `monitor_min_size=0`、`small_samples=10482`、`zero_samples=4` `PASS=False`；修复后 `monitor_min_size=121635960`、`small_samples=0` 6 项断言全 True，日记跨天/排序去重/失败退避恢复、照顾状态保存 blocked/ok、Unicode 路径、全屏托盘与托盘输入避让回归全 PASS
- v3.5.159 照顾状态读取清理越界整数：`pet_care.h` 新增 `kMaxLevel/kMaxCoins/kMaxDayCount` 与 `loadInt`，`load()` 拒绝 NaN/inf、越界 `level` 重置为 1、`exp/coins/日计数` 夹紧、解析后保证 `exp<expNeed()`，`addExp()` 加 `level<kMaxLevel` 守卫与金币封顶；基线 `level=50000000` 喂食写出 `level=50000006/exp=-2115098856`、`level=2147483647` 写出 `level=-2147483646` `PASS=False`；修复后两例均 `exp=6/50`、写回 `level=1/exp=6` 6 项检查全 True，care 行为/round2/full、原子日记、跨天/排序、保存失败、Unicode 路径与 action E2E 回归全 PASS
- v3.5.160 免打扰偏好原子写入与严格解析：`shell_ui.cpp` 新增 `writeDndPrefAtomic`（同目录临时文件写完 `flush/close` 后 `MoveFileExW` 原子替换，失败清理临时文件并保留旧状态），`saveDndPref()` 改用原子写，`loadDndPref()` 只接受精确 `dnd=0/1`；基线 64 MB 偏好文件 toggle 时 `monitor_min_size=0/zero_samples=5` 且 `dnd=10` 被误判 `restored=1` `PASS=False`；修复后 `monitor_min_size=6/zero_samples=0`、`dnd=10` 保持关闭 `PASS=True`，Unicode 免打扰持久化、全屏托盘保持、托盘输入避让与托盘菜单文案回归全 PASS
- v3.5.161 照顾状态损坏日期清理：`pet_care.h` 新增 `isValidDayString`（严格 `YYYY-MM-DD`、年份 1970–9999、月份 1–12、含闰年的当月天数），`load()` 对 `day=` 只接受合法日期否则清空；基线 `day=bad day` / `day=2026-13-40` 退出时各写出 2 行且含 1 行假日期 `PASS=False`；修复后两例均只保留今天 1 行 `PASS=True`，损坏等级、原子日记、跨天/排序、Unicode 照顾路径回归全 PASS
- v3.5.162 异常冷却时间戳清理：`pet_care.h` 在 `load()` 中对 `lastPlay/lastWork/lastPat` 用 `validStamp` 拒绝负数、非有限数或晚于当前时间的值并清零；基线 `1e308` 与 `now+86400` 让玩耍/打工/摸头被拒 `cooldown=1e308` 或 `86418s` 且写回巨大值 `PASS=False`；修复后玩耍/打工/真实点头均成功、退出时间戳合理，合法冷却正对照仍按剩余 13–28 秒拒绝 `PASS=True`，损坏日期/损坏等级/日记排序/Unicode 免打扰/全屏托盘回归全 PASS
- v3.5.163 未来日期日记防护：`pet_care.h` 在 `load()` 中对 `day=` 增加 `s <= today` 校验，拒绝晚于当天的未来日期；基线 `day=2099-01-01` 会写出未来日记行并在 30 天上限挤掉真实 `2026-11-25` `PASS=False`；修复后空日记只留当天、30 天历史完整保留且无未来行 `PASS=True`，损坏日期/损坏等级/冷却时间戳/真实摸头/跨天快照/免打扰/照顾行为回归全 PASS
- v3.5.164 拖拽边界防护：`main.cpp` 左键松手时按所在显示器工作区钳制窗口位置（每轴保留 40%、最低 96 px）；基线把 Q版拖到右侧副屏外沿后窗口只剩 111 px 透明边不可抓回 `PASS=False`；修复后夹回 `3180,180` 并保留 180 px 可见区、日志记录 `drag: clamped` `PASS=True`，正常拖拽/失焦释放/日记/冷却/免打扰/照顾回归全 PASS
- v3.5.165 照顾升级事件修复：`pet_care.h` 的 `addExp()` 在实际升级时置位 `CareResult::leveled`（五个动作分支传 `&r.leveled`）；基线 `level=1 exp=44` 喂食升到 `Lv.2 exp=0 coins=109` 但 `Care: level up` 日志缺失 `PASS=False`；修复后输出 `Care: level up -> Lv.2 coins=109`，对照例不误报，`PASS=True`；旧回归（日记/存档/冷却/免打扰/拖拽/照顾行为）全 PASS
- v3.5.167 环境调节量上限防护：`main.cpp` 的 `WanderState::readEnv` / `DropIn::readEnv` 拒绝非有限或超大值（`WANDER_SPEED > 2000`、`DROPIN_GRAVITY > 100000`）并记录 `ignored invalid`；基线 `1e30` 让漫步冻结在 `x=0`（`dx=0`）与空投 `impact≈1.67e28` `PASS=False`，修复后回退默认 88 px/s（2 秒位移 177 px）与重力 2600（`impact=2253`）`PASS=True`，旧回归全 PASS
- v3.5.168 窗口位置持久化：`main.cpp` 退出时原子保存 `x y` 到 `%APPDATA%\WhaleGirlQBan\window_pos.txt`（可用 `WHALE3D_WINDOW_POS_FILE` 覆盖），启动严格解析并夹回最近显示器工作区（每轴 40%/最低 96 px 可见），最小化退出跳过保存；基线移到 `(320,180)` 重启回 `(1390,600)`、无文件 `PASS=False`，修复后恢复 `(320,180)`、`-5000 180` 夹到 `(-270,180)`、损坏文件回退默认、最小化保留旧值四项 `PASS=True`，旧回归全 PASS
- v3.5.29 睡眠注视边界修复：坐姿打盹与躺睡期间鼠标移入窗口或残留环境注视不再让头部跟随转动，唤醒后恢复
- v3.5.28 转圈/跳跃×漫步边界修复：自动漫步开启时点「转个圈」或「蹦一下」，主动作整段暂停自动漫步并淡出步态，窗口保持原地，结束后恢复行走
- 性能与系统负载：修复前 CPU 占用 100% 时单实例 15 秒采样 fps 仅 12.6–25.9（均 19.9）；壳加入 `ABOVE_NORMAL` 优先级后同一负载下 15 秒采样为 24.8–30.0（均 29.5）；整机负载 37%→80% 时 33 秒复测 30 个采样均值 29.54（仅 1 次瞬时 18.6）；空闲时可达 28.3–30.9。常驻占用约单核 13%、稳态内存约 78–79 MB（启动问好粒子首次出现时瞬时约 86–90 MB，之后会回落到 78.6 MB，非持续泄漏）；多开实例仍会分摊帧率

## 展示素材与干净抓帧

- `build/qban_v1/_backdrop.py`：全屏纯色背景布（`#232a38`，25 秒后自动销毁），配合透明桌宠窗口抓帧可排除桌面干扰
- `build/qban_v1/_clean_hi.py`：在背景布上以 450×660 启动真实桌宠，抓取 `actions/hi_clean_idle/happy/surprised.png`
- `build/qban_v1/_make_clean_face_sheet.py` + `_make_showcase.py`：生成 `actions/hi_clean_face_sheet.png` 与总览 `qban_current_showcase.png`
- `build/qban_v1/_make_action_gif.py`：录制 `qban_actions.gif`（128 帧 / 330×480 / 7.8 秒，2,699,174 B），依次展示待机 → 点击摸头挥手 → happy → surprised → 托盘「转个圈」360° 旋转（含下蹲/小跳/落地缓冲；关键帧 `actions/qban_spin_contact.png`）→ 「蹦一下」→ 「打个盹」（坐姿）→ 「躺下睡会儿」（侧卧 + 枕头小被子）→ 托盘唤醒
- `build/qban_v1/_test_spin.py`、`_test_tray_spin_realmouse.py`、`_test_spin_clean.py`、`_test_dnd_spin_realmouse.py`：验证托盘「转个圈」命令链路、真实鼠标路径、450×660 干净背景逐帧、DND 下旋转；证据 `actions/spin_yaw_sheet.png`、`actions/tray_menu_spin.png`、`actions/tray_spin_realmouse_v354_sheet.png`、`actions/spin_clean_450_sheet.png`、`actions/dnd_spin_realmouse_sheet.png`、`actions/qban_spin_contact.png`
- `build/qban_v1/_cap_greet.py`：等待启动问好日志后抓取 `actions/hi_greet.png`（450×660，右手抬起挥手 + 头顶爱心）
- `build/qban_v1/_cap_live_greet.py`：以实际桌面尺寸 150×220 在问好触发后抓取 `actions/live_greet.png`（头顶爱心、张嘴笑、右手抬起，小尺寸下仍可辨识）
- `build/qban_v1/_test_tray_greet.py`：向窗口投递菜单命令 1016 验证「打个招呼」链路并抓取 `actions/hi_tray_greet.png`
- `build/qban_v1/_shot_tray_menu.py`：在桌面常驻实例上真实鼠标右键，截屏 `actions/tray_menu_live.png` 可见托盘菜单中的「打个招呼」项
- `build/qban_v1/_test_tray_realmouse.py`：端到端真实鼠标路径——真实右键弹出菜单 → 读取 `#32768` 菜单窗口 10 个条目矩形 → 真实鼠标左键点中第 4 项「打个招呼」→ 日志出现 `Greet: requested from the tray`、`Wave: triggered by tray greet`、`Wave: chain`（测试时 `WHALE3D_GREET=0` 隔离启动问好）
- `build/qban_v1/_make_greet_gif.py`：录制启动问好动画 `qban_greet.gif`（330×480，56 帧，约 0.89 MB，含待机→挥手冒出爱心→收势；已用挥手目标外移后的壳重录），关键帧拼图 `actions/greet_contact.png`；录制需先关闭桌面常驻实例再启动无 `WHALE3D_MULTI_INSTANCE` 的真实启动
- `build/qban_v1/size_compare.png`：目标尺寸参考与当前 150×220 实机 1:1 对照

