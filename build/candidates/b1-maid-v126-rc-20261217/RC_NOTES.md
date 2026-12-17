# 大肥鱼 · 女仆线 v126 发布候选（RC）档案

日期：2026-12-17
分支/提交：`feat/v3.3-observe` @ `75a3b65`（模型本体 `aa3cd69`/`75a3b65`）
定位：**女仆线（route_b / b1-maid）首个发布候选**，用于定版评审与后续打包；本档案仅为候选封装，**不是安装包**。

## 一句话结论

v66→v126 逐版精修后，v126 在硬限制内（8 材质 / 15 mesh / 31 primitives / 92,443 tris / 188 joints / 570 morph / 36 springs）、lint PASS、UDP 四情绪实收、Springs 36/36 全部通过；干净环境下 3 次复测 idle 中位 57.41fps（p50 1.79ms）、walk 中位 55.20fps（p50 2.13ms），建议以 v126 定为发布候选。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v126_haircurl` |
| VRM | `assets\whale_girl_b1_maid_v126_haircurl.vrm`，22,433,372 B，SHA256 `457F129981C4775A52A882DCBD28E22BF96132FCC5E34940ED4EE9F858FF2DE1` |
| 引擎包 | `assets\whale_girl_b1_maid_v126_haircurl.wgm`，3,202,429 B，SHA256 `D9F8E7D1FB3740ADD95B74077BC90AE5D299F3DA3A48F3EBCE6B57ECC816E72E` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v126_haircurl.tex0..tex24.msz`（25 个，必须与 wgm 同目录） |
| 文件总数 | 27 个模型文件，31,522,344 B |
| 本目录文件 | 39 个，31,857,343 B（含 evidence 与 SHA256SUMS.txt） |

完整逐文件校验：同目录 `SHA256SUMS.txt`（38 条，相对路径）。校验方法：`Get-FileHash -Algorithm SHA256 <文件>` 后与列表比对。

## 相对 v66 基线的累计改动（v66→v126）

- 服装金饰：袖筒腕口金边（v111）、裙摆金边金珠 23 颗（v112）、裙底白荷叶 96 段×16 瓣（v118）、白衬裙荷叶 96 段双层 12 瓣（v118）、围裙宽金带改双细线（v120）+ 中间 9 颗金珠（v121）。
- 鲸尾：尾鳍扇形月牙（v113）、深灰蓝/浅灰蓝腹配色（v114）、整体加粗 7mm（v115）、尾鳍瓣加厚（v116）、尾柄 22/19mm + 尾鳍 16mm 加厚放宽（v123）、尾鳍两瓣沿薄轴 2× 充气（v124）。
- 头饰：外层 12 瓣荷叶前檐 + 3 环内领（v122）。
- 发型：侧向 S 波（v125）+ 发绺错相页卷（v126）。
- 结构修复：v112 写坏的 prim0 JOINTS_0 accessor 已在 v119 修复（原始字节还原 + 全网格校验），并新增 `3d/tools/vrm_lint.py`。

## 验收记录（v126）

| 项 | 结果 |
| --- | --- |
| vrm_lint | PASS（15 mesh / 31 prims / 92,443 tris / 188 joints） |
| cook | 92,443 triangles / 188 joints / 570 morph targets |
| asset_guard | 扫描 1545 文件、manifest 1547 条，exit 0 |
| UDP 48033 | happy / surprised / sad / neutral 4 条 Emotion 全收；Springs mapped 36/36；draw plan `primitives=31 batches=15 merged=4 max_batch=13`；无 ignored |
| 干净性能（3 次） | idle：45.57 / 57.41 / 61.69 fps，p50 2.26 / 1.71 / 1.79 ms，rss 191.7 MB → 中位 57.41 fps / 1.79 ms |
| 同上 | walk：52.91 / 55.20 / 62.40 fps，p50 3.03 / 1.93 / 2.13 ms，rss 191.6 MB → 中位 55.20 fps / 2.13 ms |

## 证据（evidence\）

- `v126_stage_board.png`：四视图 + 参考立绘 + 四特写定版验收板（1800×1350）
- `v126_four_views.png`：正 / 35° / 侧 / 背 四视图
- `v125_vs_v126_haircurl.png`、`v125_vs_v126_haircurl_zoom.png`：发绺错相页卷前后对比与放大
- `v126_walk_35.png`：walk clip 抓帧
- `v126_release_udp.log` + `v126_release_udp_{surprised,neutral,sad}.png`：UDP 四情绪回归日志与抓帧
- `v126_rc_idle_{1,2,3}.json`、`v126_rc_walk_{1,2,3}.json`：干净性能 3 次原始读数

## 已知差距与不做项（提交评审时如实说明）

1. 发型是“发绺错相页卷”，不是参考立绘的螺旋大卷；v127 试验（绕链扭转）在侧面/背面翻车已废弃删除（台账第 128 节）。
2. 脸、眼、皮肤仍是 VRoid 原贴图，未重绘；瞳色比立绘浅、眼白偏多。
3. 头饰侧面是立在头顶的薄檐，未做向后披散的多层蕾丝。
4. 尾鳍远侧尖梢在 35° 下仍偏细；尾/裙间隙未做逐三角面穿模定量。
5. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住，收益低）。
6. 四视图为 idle clip（手臂外张）抓帧，不是自然站姿。
7. **安装包未做/未签名**：本 RC 档案不含 exe，不含安装器；若基于本 RC 打包，需在 Release 附 SHA256 与手动校验说明。