# 双形态架构 v0（adult / chibi）

日期：2026-12-03
状态：双形态脚手架通过；第一版真 Q 版资产已生成并通过双形态视觉验收（候选描边 pass 已开启）。

## 1. 目标与边界

“大肥鱼”有两种身体：

- `adult`：成年鲸鱼娘，当前 v15b 生产资产。
- `chibi`：Q 版宠物形态，第一版自制资产 `build/qform/whale_girl_chibi.wgm`，28 joints。

本阶段解决“同一渲染器能不能同时装两副身体、按协议切换、两副身体都接收情绪/表演”，并交付第一版可读的 Q 版资产；不替换生产 exe，也不把成年形态降级。

## 2. 协议

`EmotionBus::Frame` 新增可选字段：

```json
{"emotion":"neutral","intensity":0.0,"source":"form-accept","form":"chibi"}
```

- `form=adult` / `form=chibi`：显式切换。
- 缺省或空字符串：保持当前形态，不重置。
- 旧渲染器会忽略未知字段，协议保持向下兼容。

Python 侧：
- `payload_for(signal, form="")` 只在 form 合法时写入 `form`。
- `UdpSender.send(signal, form="")`。
- `EmotionBridge.set_form("adult"|"chibi")` 立即发一包当前情绪，不必等下一次情绪变化。
- `app/main.py` 的 2D 形态 `loli/mature` 映射到 3D 的 `chibi/adult`。

## 3. 渲染器

CLI：

```
whale3d_dual.exe F:\WhaleGirlPet\3d\assets\models\whale_girl.wgm \
  --form2=F:\WhaleGirlPet\build\qform\whale_girl_chibi.wgm \
  --form2-scale=1.30 --form2-y=-0.02
```

- `--form2=`：第二副身体，加载为独立 `Model`，节点名 `form_chibi`。相对路径在这个候选 exe 下解析不可靠，验收统一用绝对路径。
- 默认 `setVisible(false)`，只显示 `whale`。
- 收到 `form=chibi`：`whale` 隐藏，`form_chibi` 显示；`form=adult` 反向。
- 两副身体都接收 emotion、speaking、gaze/lean、performance 的目标值；隐藏的一副不在 drawList，不会每帧更新，但切换回来时会用最新目标在 attack/release 包络内追上来，不会从旧姿势硬跳。
- `Scene::drawList()` 只收集可见节点，hitMask 同步跟随可见性。
- 退出时两副身体都 `shutdown()`。

当前是“预加载 + 硬切”。内存约 2×，切换无加载卡顿。以后如果 Q 版资产大到不可接受，再评估懒加载/共享骨架。

## 4. 代理验收

因为还没有 Q 版 WGM，验收用 v15b 成人资产加载两次，第二副缩到 0.72 作为代理。

命令：

```
.venv\Scripts\python.exe 3d\tools\form_accept.py
```

结果（`docs/dual-form-accept/form_accept.json`）：

- `second_body_ready=true`
- `scene_two_nodes=true`
- `switch_chibi_logged=true`
- `switch_adult_logged=true`
- `python_set_form_chibi=true`
- `python_set_form_adult=true`
- adult→chibi 全图平均差 `3.650`
- adult→adult_back 残差 `0.098`（同一资产、同一姿势，差异来自冻结状态下的微小渲染抖动）

结论：加载、默认隐藏、双向切换、切换后回位都成立。**这不是 Q 版视觉验收**，只是管线验收。

headless 双体代理：`build/perf/headless_dual_final5.json`，180 帧，p50 1.71 ms、p95 12.08 ms、p99 18.76 ms，RSS 94.3 MB；重复采样 RSS 在 94.2–105.3 MB。单体表演候选是 85.8 MB。RSS 不含完整 GPU 显存，不能据此推断两套资产的真实总量。

### 4.1 真 Q 版验收（2026-12-03）

资产：`build/qform/whale_girl_chibi.wgm`，17,844 triangles、28 joints、15 primitives、3 条 spring chain、0 morph targets。GLB 2,318,976 B；VRM 2,320,284 B；WGM 1,423,023 B。生成与复现命令见 `docs/qform-accept/README.md`。

命令：

```
.venv\Scripts\python.exe 3d\tools\chibi_form_accept.py
```

结果（`docs/qform-accept/chibi_form_accept.json`）：

- `second_body_ready=true`
- `scene_two_nodes=true`
- `switch_chibi_logged=true`
- `switch_adult_logged=true`
- `python_set_form_chibi=true`
- `python_set_form_adult=true`
- adult→chibi 全图平均差 `5.276`
- adult→adult_back 残差 `0.160`
- `form2_scale=1.30`、`form2_y=-0.02`

截图：`docs/qform-accept/chibi_form_chibi.png`。五个识别点可读：深蓝发、鳍耳、鲸尾、白围裙、鲸鱼刺绣。成年形态仍是主形态，Q 版只是第二节点，没有替换或降级。

注意：候选 `build/perf/assets/passes.json` 的 inverted-hull 描边已随验收开启，成年和 Q 版都保持彩色，描边只落在轮廓边缘。旧候选 `whale3d_dual.exe`（1,411,072 B）是静态链接引擎的构建，内嵌的旧引擎在 outline 开启时把整个人物铺成黑壳；换成 `3d/build.ps1` 产出的动态链接候选（1,308,160 B，依赖 `wg3d.dll`）后问题消失。根因是旧候选内嵌的静态旧引擎，不是 Q 版材质、顶点色或 `wg3d.dll`。

宿主侧已经接上：`app/pet3d_host.py` 启动时按 `WHALE3D_FORM2` → exe 旁 `assets/models/whale_girl_chibi.wgm` → `build/qform/whale_girl_chibi.wgm` → `3d/assets/models/whale_girl_chibi.wgm` 查找 Q 体；找到就带 `--form2`、`--form2-scale=1.30`、`--form2-y=-0.02` 拉起，找不到就退回单体。Q 体缺失或损坏不会阻止成年形态启动。

### 4.2 Q 版表情候选（2026-12-03）

Q 原资产仍是 0 morph；表情候选 `build/qform/expr/whale_girl_chibi.wgm` 加入 11 个 ARKit 命名键，cook 成 **165 morph targets**（15 primitives × 11），2,063,641 B。`3d/tools/build_chibi.py` 用 `CHIBI_EXPR=1` 显式开启，默认重跑不会覆盖原 Q 资产。

已实测：

- 自然眨眼调度：`WHALE3D_FACE=auto`，140 帧连续抓取，约 21 秒内多次闭眼；日志 `face=blink` 出现，单帧完全闭合。证据 `docs/qform-accept/q_natural_blink.png`。
- happy/sad：通过 UDP `EmotionBridge` 发给当前 Q 体，嘴部形变成立；眼部只有轻微收窄，属于 11 键近似。
- 性能初步 A/B：同一单形态场景，0 morph `update_us_avg=60.55`，165 morph `update_us_avg=103.64`（3 次抓帧，样本 4/6，不是浸泡结论）；增加约 43 µs/帧，18k 三角形下可接受，但 GPU 显存未计入。
- GLB 自检：`3d/tools/check_chibi_expr.py` 通过，15 primitives × 11 targets，最大位移 0.07568；报告 `docs/qform-accept/chibi_expr_check.json`。
- 表情 + 描边组合：测试 payload 临时放 `passes.json` 抓 happy/sad/blink，silhouette 像素 +1.0%、平均亮度 -3.5%、蓝色主导像素保留 97.5%，表情形状不受影响；证据 `docs/qform-accept/q_expr_outline_compare.png`。测试后已移除 `passes.json`，未重打 outline-on 安装包。
- 安装候选：`3.3.0-dual-expr-dev`，Q WGM `B6EBDB...`，隔离安装、双形态切换、Q 表情抓帧、卸载均通过。详见 `docs/dual-install-accept/README.md`。

## 5. 候选与生产

- 候选：`build/perf/whale3d_dual.exe`，1,308,160 B，SHA256 `34408A0B4D41046DCBEE7A7E5F29C1C866AE0A761DE002BA4BCE48BFEE635CED`；动态链接 `wg3d.dll`。旧静态候选保留为 `whale3d_dual.static-broken.exe`（1,411,072 B / `7D095D6E...`），仅用于复现描边全黑。
- 生产：`3d/whale3d.exe` 未动，仍是 1,397,760 B / 2026-11-30 15:14:12。
- v15b 24 h 浸泡仍用生产 exe 跑，双形态测试走 47834，未注入 47832。

## 6. 未决

1. 切换表现：当前硬切；现有“萝莉形态”已经映射到 `form=chibi`，宿主也能带 Q 体，Q 体已进隔离测试安装器，但还没做缩放 pop / 淡入 / 变身动画，也还没进生产包。
2. 两副身体是否共用骨架与 BlendShape 名称：Q 版是 28 joints、基础资产 0 morph，表情候选 165 targets；成年是 65 joints、114 morphs。目前不共用，Q 版已有 blink/happy/sad 近似，但完整表情集和 target 数量仍未定。
3. 切换入口：目前是 Python `set_form` / 2D 形态菜单联动；是否加托盘菜单或全局热键。
4. Q 版 WGM 已进 `3.3.0-dual-dev` 与 `3.3.0-dual-expr-dev` 隔离测试安装器（独立 AppId），安装后可切换；但还没进生产包，也没进 `content.json` 的哈希层。详见 `docs/dual-install-accept/README.md`。
5. 候选 inverted-hull 描边已确认是旧静态候选的引擎状态问题；动态候选开启描边后彩色正常。生产 `3d/whale3d.exe` 仍是静态链接旧引擎，且 `3d/assets` 没有 `passes.json`，所以安装版当前不画描边；要在安装版启用，必须换成动态链接构建并随包带 `wg3d.dll`，同时改 payload 校验和安装器。
6. Q 版造型仍是程序化低模：头发像圆盖、围裙偏围兜、尾巴偏小；要不要转手工雕刻/更细的 Blender 资产，尚未拍板。
