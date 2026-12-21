# 大肥鱼 · 女仆线 v135 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `06a63e2`（模型本体 v135）
定位：v135 为当前最新造型候选（v134 + 耳鳍调色），含测试安装包；**不是签名发行版**。

## 一句话结论

v135 在 v134 基础上只改 MaidPalette 色板两个独占格：cell10（耳鳍上鳍）由亮中蓝 (30,86,170) 改深靛蓝 (40,56,116)，cell11（耳鳍下缘白腹）改冷白 (252,252,255)，贴合参考立绘上深蓝/下白腹。几何、UV、骨骼、表情、弹簧全部不变（103,739 tris），lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装、安装版抓帧与 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v135_earpal` |
| VRM | `assets\whale_girl_b1_maid_v135_earpal.vrm`，24,921,568 B，SHA256 `5C7EE5D14E05B37AA4147077A5BA168992C61AAF8607FF11459806E54AC020E7` |
| 引擎包 | `assets\whale_girl_b1_maid_v135_earpal.wgm`，3,475,463 B，SHA256 `84FBE2135861CE3915184647B49ED839CEBD936714A841CFD99644FDF7034E39` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v135_earpal.tex0..tex24.msz`（25 个；仅 tex22（MaidPalette）变化，97 B，SHA256 `CD0305AC170371D4FC02078928F83E22FDBBFCCDACE3A1A3139AA5B61F9DD649`） |
| 文件总数 | 27 个模型文件，34,383,446 B |

## v135 改动（相对 v134）

- 逐格统计 MaidPalette 16×1 色板使用方：cell10 只为 EarFinL/R prim0 使用、cell11 只为 EarFinL/R prim1 使用（其余格被多件共用，不动）。
- cell10 (30,86,170) → (40,56,116) 深靛蓝；cell11 (240,246,252) → (252,252,255) 冷白。PIL 重存 16×1 PNG（129→128 B）追加 BIN 末尾、新增 bufferView 重指。
- 首版 cell10 (56,58,108) 偏紫、像茄紫，改 (40,56,116) 后读作深靛蓝。
- 因几何未变，wgm 哈希与 v134 相同（3,474,963 B `6D97EC28…92E2C0`），变化落在 tex22。

## 验收记录（v135）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 103,739 tris / 188 joints） |
| cook | 103,739 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v135_four_views.png`、`v135_stage_board.png`、`v134_v135_ear_cmp.png`（上排 v134 亮蓝鳍 / 下排 v135 深靛蓝鳍，左前侧与右后侧两机位）、`v135_face0.png` |
| walk 35° | `evidence\v135_walk_35.png` |
| 干净性能（3 次） | idle：66.43 / 72.48 / 71.59 fps，p50 1.43 / 1.53 / 1.58 ms，rss 172.2 / 193.3 / 193.0 MB → 中位 71.59 fps / 1.53 ms |
| 同上 | walk：76.70 / 74.78 / 74.10 fps，p50 1.64 / 1.46 / 1.64 ms，rss 197.0 / 193.2 / 193.3 MB → 中位 74.78 fps / 1.64 ms |
| UDP 48049 | happy / surprised / sad / neutral 全收（`evidence\v135_udp.log`，抓帧 `v135_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1761 文件、manifest 1763 条，exit 0（v134 1736 → v135 1763） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v135-dev.exe`，11,706,381 B，SHA256 `4087a8ecb50fdbfc40b1f1a031d6db95d61e3bb24ae8ff19f2bdc570e065b255` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV135`（测试，不碰生产）；`3.4.2-maid-v135-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v135 VRM 重烤的 `whale_girl.wgm`（103,739 tris，3,474,963 B，SHA256 `6D97EC28…92E2C0`，与 v134 相同）+ 25 个 `whale_girl.texN.msz`（tex22 为 v135 新色板 97 B）+ README/LICENSE/第三方声明/pet.ico，共 32 文件 22,380,132 B（zip `dist\3d\whale3d-maid-v135-dev.zip` 11,509,471 B，32 条目） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v135-dev` 条目；`-Only` 重建完成，exit 0，WGM gate 通过 |

安装实测（静默安装到 `build\install-test-maid-v135`，日志 `evidence\install-test-maid-v135-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV135_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex22.msz` 哈希与模型侧车一致。
- 安装目录内**不带模型参数** headless：耳鳍特写 `evidence\v135_installed_ear.png`、脸部特写 `v135_installed_face.png`、idle 35° `v135_installed_idle.png`（70.60 fps / 1.65 ms / rss 192.8 MB）、walk 35° `v135_installed_walk35.png`（75.62 fps / 1.17 ms / rss 192.7 MB），冷启冒烟 idle 79.00 fps / 1.42 ms。
- 安装版 UDP 48050：happy / surprised / sad / neutral 四条全收（`evidence\v135_inst_udp.log`，抓帧 `v135_inst_udp_{surprised,surprised2,neutral,sad}.png`）。

## 已知差距与不做项

1. 耳鳍下缘白腹在现光照下仍读作浅灰（色值已提纯，属受光着色所致）。
2. 尾鳍仍为单叶月牙，未做鲸尾双叶分叉。
3. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
4. 静态穿模基线见台账第 145 节，未做动态（walk/UDP）逐帧复测。
5. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
6. v126 / v128 / v129 / v130 / v131 / v132 / v133 / v134 RC 档案保留作前代对照，不再更新。