# 大肥鱼 · 女仆线 v134 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `c457026`（模型本体 v134）
定位：v134 为当前最新造型候选（v133 头饰厚度/衬边 + 冠褶金边），含测试安装包；**不是签名发行版**。

## 一句话结论

v134 与 v133 同源重建头饰：5 个单层连通块挤出背层封边 + 浅灰蓝第二层衬边保持不变，只把冠褶 582v 的 202 条边界封边条带换成独立金边顶点（MaidPalette cell2 金），形成沿扇贝蕾丝轮廓的一圈细金边，与衣装领口/围裙/裙摆的金边呼应。三角数不变 103,739，lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装、安装版抓帧与 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v134_headdress_trim` |
| VRM | `assets\whale_girl_b1_maid_v134_headdress_trim.vrm`，24,921,388 B，SHA256 `DAA7164C0E66B1892EB41615968DFD884E7BE8255C8799013CF48FAD5AF86F6B` |
| 引擎包 | `assets\whale_girl_b1_maid_v134_headdress_trim.wgm`，3,475,663 B，SHA256 `61D1C6E66E79ED50725AE48AB16B3AAAF7961EF6A914E0478C70FB4046565353` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v134_headdress_trim.tex0..tex24.msz`（25 个；未改贴图，金边用 MaidPalette 16×1 内 cell2，tex23 仍为 141,320 B `3DDADA96…012C`） |
| 文件总数 | 27 个模型文件，34,383,466 B |

## v134 改动（相对 v133）

- 与 v133 的唯一差异：冠褶（582v）的边界封边条带使用独立顶点（前/后层各复制一份、UV 固定为 MaidPalette cell2 金 (0.15625,0.5)，共 404 个金边顶点）。
- 其余 4 块（内层蕾丝 325v×2、前额带 291v、头箍环 192v）的封边与浅灰蓝第二层衬边与 v133 一致；三角数仍为 103,739（404 gold rim tri 替代原白 rim tri）。
- 金边为 8 mm 厚封边条带本身，不是另加的描边几何；MaidPalette 为受光 PBR（非 unlit），金边随光照有明暗。

## 验收记录（v134）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 103,739 tris / 188 joints） |
| cook | 103,739 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v134_four_views.png`、`v134_stage_board.png`、`v133_v134_head_cmp.png`（上排 v133 白边 / 下排 v134 金边：前/侧/后/顶）、`v134_head_strip.png` |
| walk 35° | `evidence\v134_walk_35.png` |
| 干净性能（3 次） | idle：75.36 / 76.21 / 64.72 fps，p50 1.50 / 1.39 / 1.44 ms，rss 193.2 / 197.1 / 197.0 MB → 中位 75.36 fps / 1.44 ms |
| 同上 | walk：78.62 / 70.17 / 75.32 fps，p50 1.44 / 1.71 / 1.49 ms，rss 193.1 / 193.2 / 193.1 MB → 中位 75.32 fps / 1.49 ms |
| UDP 48047 | happy / surprised / sad / neutral 全收（`evidence\v134_udp.log`，抓帧 `v134_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1734 文件、manifest 1736 条，exit 0（v133 1709 → v134 1736） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v134-dev.exe`，11,702,890 B，SHA256 `19f71b36f875adaf326692750b8cde342749472a4f83e2819db556b0b74d98f6` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV134`（测试，不碰生产）；`3.4.2-maid-v134-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v134 VRM 直接重烤的 `whale_girl.wgm`（103,739 tris，3,474,963 B，SHA256 `6D97EC284F3E07E4D14D93021823AFE0CB430BD48EE7BEDE0121F38AA192E2C0`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,380,132 B（zip `dist\3d\whale3d-maid-v134-dev.zip` 11,509,471 B，32 条目） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v134-dev` 条目；`-Only` 重建完成，exit 0，WGM gate 通过 |

安装实测（静默安装到 `build\install-test-maid-v134`，日志 `evidence\install-test-maid-v134-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV134_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex12.msz` 哈希与模型侧车一致。
- 安装目录内**不带模型参数** headless：脸部特写 `evidence\v134_installed_face.png`、头饰 3/4 后 `v134_installed_head34b.png`、idle 35° `v134_installed_idle.png`（50.68 fps / 1.55 ms / rss 171.9 MB）、walk 35° `v134_installed_walk35.png`（48.94 fps / 2.26 ms / rss 192.7 MB），冷启冒烟 idle 57.41 fps / 1.61 ms。
- 安装版 UDP 48048：happy / surprised / sad / neutral 四条全收（`evidence\v134_inst_udp.log`，抓帧 `v134_inst_udp_{surprised,surprised2,sad,neutral}.png`）。

## 已知差距与不做项

1. 金边是头饰封边条带本身；头饰仍为 MaidPalette 实色，无蕾丝花纹贴图。
2. 尾鳍仍为单叶月牙，未做鲸尾双叶分叉。
3. 后侧两绺在背面视角略像“外挂卷筒”；原发片仍是页卷。
4. 尾/裙/头发未做逐三角面穿模定量。
5. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
6. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
7. v126 / v128 / v129 / v130 / v131 / v132 / v133 RC 档案保留作前代对照，不再更新。