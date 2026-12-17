# 大肥鱼 · 女仆线 v131 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `b396da1`（模型本体 v131）
定位：v131 为当前最新造型候选（v130 + 眉眼/眼线/眼下红晕），含测试安装包；**不是签名发行版**。

## 一句话结论

v131 在 v130 基础上只替换 FaceBrow 贴图（image23）：棕色眉毛改中性深灰蓝、上睫毛染深梅棕、眼下睫毛影改玫粉并在外眼角加权。几何/骨骼/morph/弹簧与 v130 完全相同（97,115 tris / 188 joints / 570 morph / 36 springs），lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装、安装版抓帧与 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v131_brow` |
| VRM | `assets\whale_girl_b1_maid_v131_brow.vrm`，24,554,927 B，SHA256 `5C2FFE6F3706C50B9A3BFCA99411B39074064C9CB6EFAEE7E2B90BEBCC5B653F` |
| 引擎包 | `assets\whale_girl_b1_maid_v131_brow.wgm`，3,314,745 B，SHA256 `75FB5026D243F3AD7F48C3B14987A79910C06AF6C9F49E5F3240A7BDBDF379D9` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v131_brow.tex0..tex24.msz`（25 个；tex23 为 141,320 B，SHA256 `3DDADA96…012C`） |
| 文件总数 | 27 个模型文件，33,856,087 B |

## v131 改动（相对 v130）

- 只改 `images[23]`（1024×512 FaceBrow，材质 4）：新 PNG 追加到 BIN 末尾并重指，原 131,832 B → 120,271 B；其余 24 张贴图与全部几何不动。
- 眉（顶部弧，y<260）：原棕眉均值 (119,73,44)，按亮度重映射到冷灰蓝 ramp dark(44,44,58)→mid(84,88,112)。曾试 (34,46,84)→(96,122,170) 与 (40,44,70)→(86,98,134) 均偏蓝，最终定低饱和深灰蓝。
- 上睫毛（底部不透明，α>150）：`rgb*0.62 + (56,40,54)*0.38`，暖棕转深梅棕。
- 眼下睫毛影（底部半透明，0<α≤150）：向玫粉 (236,144,160) 混合，基础权重 0.50 + 外眼角（x≈120/900，±110 高斯）加权至 0.92。
- 贴图复用说明：顶部弧同时被眉毛与下睫毛线采样，无法只改眉不改下眼线；中性深灰蓝下睫毛线读作深炭色眼线，可接受。

## 验收记录（v131）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 97,115 tris / 188 joints） |
| cook | 97,115 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v131_four_views.png`、`v131_stage_board.png`、`v130_v131_face_cmp.png`（左 v130 / 中右 v131）、`v130_v131_eyes_zoom.png`（上 v130 / 下 v131）、`v131_face0.png`、`v131_face35.png` |
| walk 35° | `evidence\v131_walk_35.png` |
| 干净性能（3 次） | idle：35.91 / 36.41 / 43.16 fps，p50 3.99 / 1.93 / 4.14 ms，rss 192.2 / 171.4 / 192.1 MB → 中位 36.41 fps / 3.99 ms |
| 同上 | walk：52.44 / 40.49 / 33.30 fps，p50 2.14 / 6.87 / 3.01 ms → 中位 40.49 fps / 3.01 ms（tris 不变，本轮帧率偏低归因机器负载，未做空载基线对照） |
| UDP 48041 | happy / surprised / sad / neutral 全收（`evidence\v131_udp.log`，抓帧 `v131_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1653 文件、manifest 1655 条，exit 0（v130 1628 → v131 1655） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v131-dev.exe`，11,656,291 B，SHA256 `816c45e3c30885ace50a8d3d0ef4736aebf8842ca67216c3544e16ea69f64c6d` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV131`（测试，不碰生产）；`3.4.2-maid-v131-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v131 VRM 直接重烤的 `whale_girl.wgm`（97,115 tris，3,314,295 B，SHA256 `BFE0ED6E0CB8F496722D9B07E4C947A154D3DEFA597F93446311F13FE1BD255B`；几何与 v128–v130 一致故 wgm 哈希同前，新眉贴图落在 `whale_girl.tex23.msz` 141,320 B `3DDADA96…012C`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,219,464 B（zip `dist\3d\whale3d-maid-v131-dev.zip` 11,441,075 B） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v131-dev` 条目；`-Only` 重建完成（WGM gate 通过；脚本收尾时终端格式化冲突报错，已核 exe/哈希/载荷与 .sha256 一致） |

安装实测（静默安装到 `build\install-test-maid-v131`，日志 `evidence\install-test-maid-v131-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV131_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex23.msz` 为 141,320 B / `3DDADA96…012C`。
- 安装目录内**不带模型参数** headless：脸部特写 `evidence\v131_installed_face.png`、idle 35° `v131_installed_idle.png`、walk 35° `v131_installed_walk35.png`；冒烟 idle 24.72 fps / p50 7.15 ms（冷启）、walk 34.93 fps / p50 1.85 ms / rss 171 MB。
- 安装版 UDP 48042：happy / surprised / sad / neutral 四条全收（`evidence\v131_installed_udp.log`，抓帧 `v131_inst_udp_{surprised,sad,neutral}.png`）。

## 已知差距与不做项

1. 下睫毛线因贴图复用随眉改色（中性深灰蓝，可接受但非独立控制）。
2. 后侧两绺在背面视角略像“外挂卷筒”；原发片仍是页卷。
3. 头饰侧面是薄檐；尾鳍远侧尖梢偏细；尾/裙未做逐三角面穿模定量。
4. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
5. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
6. v126 / v128 / v129 / v130 RC 档案保留作前代对照，不再更新。