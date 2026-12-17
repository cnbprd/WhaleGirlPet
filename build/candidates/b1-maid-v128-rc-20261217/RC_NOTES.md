# 大肥鱼 · 女仆线 v128 发布候选（RC）档案

日期：2026-12-17
分支/提交：`feat/v3.3-observe` @ `bc5cdb0`（模型本体 v128）
定位：v128 为当前最新造型候选（v126 + 四绺程序化螺旋卷发），含测试安装包；**不是签名发行版**。

## 一句话结论

v128 在 v126 基础上追加 4 条程序化螺旋卷发筒（前侧 ×2 + 后侧 ×2），挂到现有发束弹簧链上随动；lint/cook/四视图/walk/UDP/性能全过（97,115 tris / 188 joints / 570 morph / 36 springs），性能与 v126 同档略好，已打测试安装包并通过安装+默认模型启动冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v128_hairringlet` |
| VRM | `assets\whale_girl_b1_maid_v128_hairringlet.vrm`，24,065,720 B，SHA256 `6CF30531CBE9BB2A07C21957D746C8F988FC4F19F01852C89720B7F912379053` |
| 引擎包 | `assets\whale_girl_b1_maid_v128_hairringlet.wgm`，3,314,920 B，SHA256 `65AD1C85B714EF54CB82BF77E746CB506DDB7687EC8655A2E99D7442BE2021CC` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v128_hairringlet.tex0..tex24.msz`（25 个，须与 wgm 同目录） |
| 文件总数 | 27 个模型文件，33,267,183 B |

## v128 改动（相对 v126）

- 不改原发片，只追加几何：Hair001（mesh5 prim0）新增 4 条锥形螺旋管卷发（8 边圆截面 × 72 段 + 两端锥形封帽，每绺 586 顶点 / 1168 三角）。
  - frontR/frontL：链 24-27 / 34-37，R 0.030、管径 0.0175、3.25 圈，y 1.470→1.030，挂脸侧肩前。
  - backR/backL：链 30-33 / 38-41，R 0.024、管径 0.016、3.0 圈，y 1.455→1.015，第一版 0.030 偏大偏外后收紧内收。
- 蒙皮：按世界 y 在链 4 关节间线性混合，权重行和 1.0000；JOINTS 仍 uint8。UV 取发色贴图蓝区 (0.20..0.30, 0.28..0.58)。
- 结果：mesh5 prim0 24870v/31384tri → 27214v/36056tri；cook 97,115 tris / 188 joints / 570 morph；hair bbox x±0.284 y1.012..1.755 z−0.315..0.100。

## 验收记录（v128）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 97,115 tris / 188 joints） |
| cook | 97,115 tris / 188 joints / 570 morph targets |
| shell 加载 | `Springs mapped: 36/36`；`draw plan: primitives=31 batches=15 merged=4 max_batch=13`；无 ignored |
| asset_guard | 扫描 1572 文件、manifest 1574 条，exit 0（v126 1547 → v128 1574） |
| 干净性能（3 次） | idle：59.15 / 48.47 / 74.73 fps，p50 2.03 / 1.69 / 1.26 ms，rss 192.2 MB → 中位 59.15 fps / 1.69 ms |
| 同上 | walk：67.65 / 66.48 / 78.53 fps，p50 1.22 / 1.28 / 1.13 ms，rss 192.1 MB → 中位 67.65 fps / 1.22 ms（v126 RC：idle 57.41/1.79、walk 55.20/2.13） |
| UDP 48035 | happy / surprised / sad / neutral 全收（`evidence\v128_udp.log`，抓帧 surprised/surprised2/sad/neutral）；卷发随头身运动保持贴附 |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v128-dev.exe`，11,437,880 B，SHA256 `a48c273e5f4a3650071465a1e7350eeb36ecd9bf367db12e6438e2915d0b7bd0` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV128`（测试，不碰生产）；`3.4.2-maid-v128-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v128 VRM 直接重烤的 `whale_girl.wgm`（97,115 tris，SHA256 `BFE0ED6E0CB8F496722D9B07E4C947A154D3DEFA597F93446311F13FE1BD255B`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,119,592 B（zip `dist\3d\whale3d-maid-v128-dev.zip` 11,342,045 B） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v128-dev` 条目；`-Only` 重建 exit 0 |

安装实测（静默安装到 `build\install-test-maid-v128`，日志 `evidence\install-test-maid-v128-install.log`）：

- 安装器 exit=0，`Installation process succeeded`，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV128_is1` 存在；安装目录 `whale_girl.wgm` 哈希与载荷一致。
- 安装目录内**不带模型参数** headless：`Cooked model loaded: assets\models\whale_girl.wgm (97115 triangles, 208 nodes, 15 meshes)`、`188 joints, 570 morph targets`、`Springs mapped: 36/36`、`draw plan: primitives=31 batches=15 merged=4 max_batch=13`、`gl_error=0x0 center_alpha=255`；安装后首跑 idle 34.31 fps / p50 2.73 ms / rss 194.1 MB（冷启+读取抖动 p99 49.96 ms，仅冒烟），walk 31.72 fps / p50 3.18 ms / rss 191.9 MB。
- 安装版 UDP 48036：happy / surprised / sad / neutral 四条全收（`evidence\v128_installed_udp.log`，抓帧 `v128_installed_udp_{surprised,sad,neutral}.png`）。

## 已知差距与不做项

1. 后侧两绺在背面视角略像“外挂卷筒”，正面/35°/侧面效果最好；原发片本身仍是 v126 的页卷，未做成整片螺旋大卷。
2. 脸、眼、皮肤仍是 VRoid 原贴图，未重绘。
3. 头饰侧面是立在头顶的薄檐，未做向后披散的多层蕾丝。
4. 尾鳍远侧尖梢在 35° 下仍偏细；尾/裙间隙未做逐三角面穿模定量。
5. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
6. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
7. v126 RC 档案（`build\candidates\b1-maid-v126-rc-20261217\`）保留作前代对照，不再更新。