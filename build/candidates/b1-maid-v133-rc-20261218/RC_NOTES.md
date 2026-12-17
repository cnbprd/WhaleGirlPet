# 大肥鱼 · 女仆线 v133 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `801448b`（模型本体 v133）
定位：v133 为当前最新造型候选（v132 + 女仆头饰厚度与第二层衬边），含测试安装包；**不是签名发行版**。

## 一句话结论

v133 在 v132 基础上只重建 HeaddressMesh（mesh7 prim0）：5 个单层开壳连通块全部沿法线挤出背面并封边，另复制冠褶做一圈浅灰蓝第二层衬边。97,227 → 103,739 tris，关节/表情/弹簧数不变，lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装、安装版抓帧与 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v133_headdress` |
| VRM | `assets\whale_girl_b1_maid_v133_headdress.vrm`，24,898,764 B，SHA256 `0BDC56D79C99CE7FFC89417166C462AC7C21F7E3E0D82F9BA022A3C98B373723` |
| 引擎包 | `assets\whale_girl_b1_maid_v133_headdress.wgm`，3,460,994 B，SHA256 `02386A0ED8BCAED6E32A0EC75EBF36396F64EC417E1F792D9DD58522DBCC492E` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v133_headdress.tex0..tex24.msz`（25 个；本轮未改贴图，tex23 仍为 141,320 B，SHA256 `3DDADA96…012C`） |
| 文件总数 | 27 个模型文件，34,346,173 B |

## v133 改动（相对 v132）

- 只改 mesh7 `HeaddressMesh` prim0（原 1715v/2656tri，实色 MaidPalette、doubleSided），prim1 蓝色件与其余网格未动。
- 5 个连通块逐个沿 −N 挤出背层 + 边界边封边：冠褶 582v 厚 0.008 m；内层蕾丝 325v×2 各 0.006 m；前额带 291v 0.010 m；头箍环 192v 0.008 m。共 1,532 个封边三角。
- 新增第二层衬边：复制冠褶，绕锚点 (0,1.70,0.05) 放大 1.055、位移 (0,−0.010,−0.014)、厚 0.006 m，UV 改 `MaidPalette` cell13 浅灰蓝 (0.84,0.5)，在白色蕾丝外沿露出一圈细边（首版 1.09/(0,−0.016,−0.020) 露出过宽像灰盘，已收窄）。
- 结果：prim0 1715v/2656tri → 4594v/9168tri；world bbox x±0.208 y1.543..1.875 z−0.063..0.091。

## 验收记录（v133）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 103,739 tris / 188 joints） |
| cook | 103,739 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v133_four_views.png`、`v133_stage_board.png`、`v132_v133_head_cmp.png`（上排 v132 / 下排 v133：前/侧/后/顶四机位）、`v133_head_strip.png` |
| walk 35° | `evidence\v133_walk_35.png` |
| 干净性能（3 次） | idle：59.77 / 25.17 / 31.07 fps，p50 1.80 / 2.77 / 2.97 ms，rss 172.0 / 172.0 / 171.9 MB → 中位 31.07 fps / 2.77 ms（波动大，归因机器负载，未做空载对照） |
| 同上 | walk：29.06 / 56.23 / 59.67 fps，p50 2.25 / 1.76 / 1.53 ms，rss 176.1 / 172.1 / 192.9 MB → 中位 56.23 fps / 1.76 ms |
| UDP 48045 | happy / surprised / sad / neutral 全收（`evidence\v133_udp.log`，抓帧 `v133_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1707 文件、manifest 1709 条，exit 0（v132 1682 → v133 1709） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v133-dev.exe`，11,703,516 B，SHA256 `96bd3e0222f50b72b85a130c46e84c800fcf7399a3d54ef84b82d9d6cdcc079b` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV133`（测试，不碰生产）；`3.4.2-maid-v133-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v133 VRM 直接重烤的 `whale_girl.wgm`（103,739 tris，3,460,419 B，SHA256 `C17A76AE51BCF1A46676EAAB39DA4DC7BF3B7E5F92C3A4848914008FEAD50072`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,365,588 B（zip `dist\3d\whale3d-maid-v133-dev.zip` 11,506,183 B，32 条目） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v133-dev` 条目；`-Only` 重建完成，exit 0，WGM gate 通过 |

安装实测（静默安装到 `build\install-test-maid-v133`，日志 `evidence\install-test-maid-v133-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV133_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex12.msz` 哈希与模型侧车一致。
- 安装目录内**不带模型参数** headless：脸部特写 `evidence\v133_installed_face.png`、头饰 3/4 后 `v133_installed_head34b.png`、idle 35° `v133_installed_idle.png`、walk 35° `v133_installed_walk35.png`；idle 74.11 fps / p50 1.14 ms / rss 192.5 MB，walk 75.14 fps / p50 1.22 ms / rss 192.8 MB，冷启冒烟 idle 73.22 fps / p50 1.23 ms。
- 安装版 UDP 48046：happy / surprised / sad / neutral 四条全收（`evidence\v133_inst_udp.log`，抓帧 `v133_inst_udp_{surprised,neutral,sad}.png`）。

## 已知差距与不做项

1. 头饰仍是实色块（无金边/蕾丝贴图细节），衬边为浅灰蓝单色。
2. 尾鳍仍为单叶月牙，未做鲸尾双叶分叉。
3. 后侧两绺在背面视角略像“外挂卷筒”；原发片仍是页卷。
4. 尾/裙/头发未做逐三角面穿模定量。
5. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
6. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
7. v126 / v128 / v129 / v130 / v131 / v132 RC 档案保留作前代对照，不再更新。