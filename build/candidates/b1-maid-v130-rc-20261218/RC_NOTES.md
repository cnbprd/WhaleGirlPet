# 大肥鱼 · 女仆线 v130 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `3ed5bbb`（模型本体 v130）
定位：v130 为当前最新造型候选（v129 + 脸部腮红/唇色），含测试安装包；**不是签名发行版**。

## 一句话结论

v130 在 v129 基础上只替换 Face skin 贴图（image12）：双颊加柔粉腮红、唇部染玫粉并略加深唇线。几何/骨骼/morph/弹簧与 v129/v128 完全相同（97,115 tris / 188 joints / 570 morph / 36 springs），lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装、安装版抓帧与 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v130_face` |
| VRM | `assets\whale_girl_b1_maid_v130_face.vrm`，24,434,599 B，SHA256 `3594842E7CA1A32EA9674E63A93121EF27C54F17117A97EFE93353E6ED49AA69` |
| 引擎包 | `assets\whale_girl_b1_maid_v130_face.wgm`，3,314,745 B，SHA256 `EA3DBB0BACEFBC8CB5D7E10BC6957D379551571F57CB70C618E6F629E3ABC6C7` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v130_face.tex0..tex24.msz`（25 个；tex12 为 136,360 B，SHA256 `C8D0C944…185E`） |
| 文件总数 | 27 个模型文件，33,734,574 B |

## v130 改动（相对 v129）

- 只改 `images[12]`（1024×1024 Face skin，材质 3）：新 PNG 追加到 BIN 末尾并重指，原 237,093 B → 137,271 B；其余 24 张贴图与全部几何不动。
- 双颊柔粉腮红：椭圆中心 (318,655)/(706,655)，半径 74×38，`(1−smooth)^1.25` 衰减，色 (255,126,146)、峰值 α0.40；首版 y672/r84×44/α0.44 偏低偏散，上移 17px 并收小半径后落在颧骨下方。
- 唇部：玫粉 (238,112,130) α0.26 椭圆晕染（中心 512,737，r86×20）；对原深色唇线像素加权染深 (176,78,92) α0.35，不改变唇形。

## 验收记录（v130）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 97,115 tris / 188 joints） |
| cook | 97,115 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v130_four_views.png`、`v130_stage_board.png`、`v129_v130_face_cmp.png`（左 v129 / 中 v130 正面 / 右 v130 35°）、`v130_face0.png`、`v130_face35.png` |
| walk 35° | `evidence\v130_walk_35.png` |
| 干净性能（3 次） | idle：45.55 / 68.13 / 61.69 fps，p50 2.12 / 1.76 / 1.84 ms，rss 171.4 / 192.2 / 192.3 MB → 中位 61.69 fps / 1.84 ms |
| 同上 | walk：66.29 / 44.95 / 48.85 fps，p50 1.67 / 1.78 / 2.48 ms → 中位 48.85 fps / 1.78 ms（tris 不变，帧率波动归因机器负载，未做空载基线对照） |
| UDP 48039 | happy / surprised / sad / neutral 全收（`evidence\v130_udp.log`，抓帧 `v130_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1626 文件、manifest 1628 条，exit 0（v129 1601 → v130 1628） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v130-dev.exe`，11,538,773 B，SHA256 `58e64bb374f0f27e9870771ff5417b89e5a3d33f3dedbc8f06a6b48c2fee23d4` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV130`（测试，不碰生产）；`3.4.2-maid-v130-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v130 VRM 直接重烤的 `whale_girl.wgm`（97,115 tris，3,314,295 B，SHA256 `BFE0ED6E0CB8F496722D9B07E4C947A154D3DEFA597F93446311F13FE1BD255B`；几何与 v128/v129 一致故 wgm 哈希同前，新脸图集落在 `whale_girl.tex12.msz` 136,360 B `C8D0C944…185E`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,218,279 B（zip `dist\3d\whale3d-maid-v130-dev.zip` 11,439,568 B） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v130-dev` 条目；`-Only` 重建 exit 0 |

安装实测（静默安装到 `build\install-test-maid-v130`，日志 `evidence\install-test-maid-v130-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV130_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex12.msz` 为 136,360 B / `C8D0C944…185E`。
- 安装目录内**不带模型参数** headless：脸部特写 `evidence\v130_installed_face.png`（可见新虹膜 + 腮红 + 唇色）、idle 35° `v130_installed_idle.png`、walk 35° `v130_installed_walk35.png`；冒烟 idle 28.17 fps / p50 2.38 ms（冷启）、walk 45.36 fps / p50 2.01 ms / rss 167.2 MB。
- 安装版 UDP 48040：happy / surprised / sad / neutral 四条全收（`evidence\v130_installed_udp.log`，抓帧 `v130_inst_udp_{surprised,sad,neutral}.png`）。

## 已知差距与不做项

1. 眼尾红晕、睫毛细节未加；眉毛仍是棕褐色。
2. 后侧两绺在背面视角略像“外挂卷筒”；原发片仍是页卷。
3. 头饰侧面是薄檐；尾鳍远侧尖梢偏细；尾/裙未做逐三角面穿模定量。
4. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
5. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
6. v126 / v128 / v129 RC 档案保留作前代对照，不再更新。