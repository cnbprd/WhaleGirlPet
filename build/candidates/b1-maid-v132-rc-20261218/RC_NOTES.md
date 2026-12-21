# 大肥鱼 · 女仆线 v132 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `927a1f0`（模型本体 v132）
定位：v132 为当前最新造型候选（v131 + 尾鳍加厚加宽重做），含测试安装包；**不是签名发行版**。

## 一句话结论

v132 在 v131 基础上只重做 FinTail（mesh4 prim0）的 38 顶点月牙鳍片：原单层薄带沿宽度 ×1.85、长度 ×1.06 并沿法线 ±0.0085 m 挤出为闭合双层壳，UV 由浅灰蓝 cell13 改深灰蓝 cell12 与尾干同色；尾干 361v 不动。几何 97,115 → 97,227 tris，关节/表情/弹簧数不变，lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装、安装版抓帧与 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v132_tailfin` |
| VRM | `assets\whale_girl_b1_maid_v132_tailfin.vrm`，24,585,624 B，SHA256 `150CC6B04BDE117FF3819CE8440C91EB3E62A748ECA1EE97078CFB27BB2AD67D` |
| 引擎包 | `assets\whale_girl_b1_maid_v132_tailfin.wgm`，3,318,228 B，SHA256 `E8DA83685E1895273CA72E990B7B177F877F39F9AC2714F0B74F6296590AE49B` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v132_tailfin.tex0..tex24.msz`（25 个；本轮未改贴图，tex23 仍为 141,320 B，SHA256 `3DDADA96…012C`）；新尾鳍用 MaidPalette 16×1 内 cell12，无新贴图 |
| 文件总数 | 27 个模型文件，33,890,267 B |

## v132 改动（相对 v131）

- 只改 mesh4 `FinTail` 的 prim0，且只动其中 38 顶点（36 tri）的月牙鳍片连通块，尾干 361v/708tri 不动。
- 鳍片 PCA：长轴 [-0.876,-0.024,-0.481]、宽轴 y、法线 [0.482,-0.019,-0.876]；沿宽轴居中 ×1.85（y 1.161..1.304 → 1.097..1.363，约 14 cm → 26 cm），沿长轴自根端 ×1.06（x 低端 0.069 → 0.040）。
- 沿 ±法线挤出 ±0.0085 m（总厚 1.7 cm）成双层闭合壳 + 38 条边界边侧壁封边，法线 ±n；三角绕序按面法线与径向判向。
- 新顶点 JOINTS/WEIGHTS 复制原鳍片 38 顶点（JOINTS 保持 uint8 5121、indices uint16 5123）；UV 改 `MaidPalette` cell12 深灰蓝 (0.78125,0.5)，与尾干同色。
- FinTail 399v/744tri → 475v/856tri；鳍片 bbox x0.036..0.541 y1.097..1.363 z−0.510..−0.200。

## 验收记录（v132）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 97,227 tris / 188 joints） |
| cook | 97,227 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v132_four_views.png`、`v132_stage_board.png`、`v131_v132_tail_close.png`（左二 v131 薄须 / 右二 v132 厚鳍，tail_a 与 tail_b 机位）、`v132_tail_a.png`、`v132_tail_b.png`、`v131_tail_head_inspect.png` |
| walk 35° | `evidence\v132_walk_35.png` |
| 干净性能（3 次） | idle：46.89 / 41.84 / 42.63 fps，p50 2.04 / 2.23 / 2.74 ms，rss 171.4 / 192.3 / 192.1 MB → 中位 42.63 fps / 2.23 ms |
| 同上 | walk：51.72 / 55.90 / 42.88 fps，p50 1.94 / 1.63 / 2.24 ms，rss 192.3 / 171.3 / 192.2 MB → 中位 51.72 fps / 1.94 ms |
| UDP 48043 | happy / surprised / sad / neutral 全收（`evidence\v132_udp.log`，抓帧 `v132_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1680 文件、manifest 1682 条，exit 0（v131 1655 → v132 1682） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v132-dev.exe`，11,671,922 B，SHA256 `2e64bf87df19f50f86fefbe6728ecc9a847c9fc009814f0fb8a08cb74f55e557` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV132`（测试，不碰生产）；`3.4.2-maid-v132-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v132 VRM 直接重烤的 `whale_girl.wgm`（97,227 tris，3,317,703 B，SHA256 `D83C2F858D8217B7BD337D96867845411CFC0DB99C5A845C49809370679FFC74`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,222,872 B（zip `dist\3d\whale3d-maid-v132-dev.zip` 11,442,009 B，32 条目） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v132-dev` 条目；`-Only` 重建完成，exit 0，WGM gate 通过，终端无格式化报错 |

安装实测（静默安装到 `build\install-test-maid-v132`，日志 `evidence\install-test-maid-v132-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV132_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex12.msz` 哈希与模型侧车一致。
- 安装目录内**不带模型参数** headless：脸部特写 `evidence\v132_installed_face.png`、idle 35° `v132_installed_idle.png`、walk 35° `v132_installed_walk35.png`；idle 40.25 fps / p50 1.84 ms / rss 192 MB，walk 68.03 fps / p50 1.52 ms / rss 191.9 MB，冒烟 idle 65.68 fps / p50 1.65 ms。
- 安装版 UDP 48044：happy / surprised / sad / neutral 四条全收（`evidence\v132_inst_udp.log`，抓帧 `v132_inst_udp_{surprised,surprised2,sad,neutral}.png`）。

## 已知差距与不做项

1. 尾鳍仍为单叶月牙，未做鲸尾双叶分叉。
2. 后侧两绺在背面视角略像“外挂卷筒”；原发片仍是页卷。
3. 头饰侧面是薄檐；尾/裙未做逐三角面穿模定量（本轮鳍片加宽后未做与裙摆/头发穿模检查）。
4. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
5. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
6. v126 / v128 / v129 / v130 / v131 RC 档案保留作前代对照，不再更新。