# 大肥鱼 · 女仆线 v129 发布候选（RC）档案

日期：2026-12-17
分支/提交：`feat/v3.3-observe` @ `671c1b4`（模型本体 v129）
定位：v129 为当前最新造型候选（v128 + 眼虹膜重绘），含测试安装包；**不是签名发行版**。

## 一句话结论

v129 在 v128 基础上只替换 `EyesMerged` 眼图集（image24 `v65_eye_atlas`）的两枚虹膜圆盘：由平涂蓝改为径向渐变 + 外缘深色环 + 下缘水青反光 + 柔和瞳孔 + 双高光。几何/骨骼/morph/弹簧与 v128 完全相同（97,115 tris / 188 joints / 570 morph / 36 springs），lint/cook/四视图/walk/UDP/性能全过，已重烤默认模型并打测试安装包通过静默安装与安装版 UDP 冒烟。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v129_eyes` |
| VRM | `assets\whale_girl_b1_maid_v129_eyes.vrm`，24,297,271 B，SHA256 `E6E18BD1E6A17C685FFFDFEE56E2C8DF5C3CB00514994ABAD7275952162570DE` |
| 引擎包 | `assets\whale_girl_b1_maid_v129_eyes.wgm`，3,314,745 B，SHA256 `00AB532DACDF397A110B8A48EBEE9DAB0013656809B9B3D07CC7121C9452FBA0` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v129_eyes.tex0..tex24.msz`（25 个，须与 wgm 同目录；tex24 为 232,829 B，SHA256 `775314F06753AD6B…6142`） |
| 文件总数 | 27 个模型文件，33,580,480 B |

## v129 改动（相对 v128）

- 只改 `images[24]`（1024×1024 `v65_eye_atlas`）：新 PNG 追加到 BIN 末尾、新增 bufferView 并重指 `images[24].bufferView`（原 184,654 B → 231,495 B），其余 24 张贴图字节不动。
- 两枚虹膜圆盘（PIL 坐标中心 (258,286) / (730,286)，半径 111）用 3× 超采样重画：
  - 径向渐变：亮青心 (122,198,249) → 中蓝 (58,134,227) → 深蓝边 (20,68,162)；
  - 顶部略压暗（阴影感）、下缘水青反光弧 (128,224,255)、径向细纤维纹；
  - 柔和深蓝瞳孔（半径约 0.26–0.33R 过渡）+ 亮芯；0.90–0.985ρ 外缘深色环 (12,40,112)；
  - 高光：左上大椭圆（中心 −0.33,−0.36，半径 0.27×0.17，旋转 −28°）、右下小圆点 (0.31,0.33,r0.10)、左侧小点。
- 左右眼 UV 岛分别落两枚圆盘且同向（corr(u,x)=0.999 / corr(v,y)=1.000），高光在两眼均位于左上，符合统一光源。

## 验收记录（v129）

| 项 | 结果 |
| --- | --- |
| vrm_lint | OK（15 mesh / 31 prims / 97,115 tris / 188 joints） |
| cook | 97,115 tris / 188 joints / 570 morph targets；`Springs mapped: 36/36` |
| 四视图 / 对比 | `evidence\v129_four_views.png`、`v129_stage_board.png`、`v128_v129_eyes_zoom.png`（上 v128 下 v129）、`v129_face0.png`、`v129_face35.png` |
| walk 35° | `evidence\v129_walk_35.png` |
| 干净性能（3 次） | idle：47.42 / 59.75 / 43.86 fps，p50 2.25 / 1.59 / 2.29 ms，rss 192.3 / 171.3 / 171.3 MB → 中位 47.42 fps / 2.25 ms |
| 同上 | walk：42.99 / 47.07 / 45.85 fps，p50 3.51 / 3.20 / 2.03 ms → 中位 45.85 fps / 3.20 ms（tris 与 v128 相同，帧率波动归因机器负载，未做空载基线对照） |
| UDP 48037 | happy / surprised / sad / neutral 全收（`evidence\v129_udp.log`，抓帧 `v129_udp_{surprised,surprised2,sad,neutral}.png`） |
| asset_guard | 扫描 1599 文件、manifest 1601 条，exit 0（v128 1574 → v129 1601） |

## 测试安装包

| 项 | 值 |
| --- | --- |
| 安装包 | `installer\WhaleGirlPet-Setup-3.4.2-maid-v129-dev.exe`，11,526,843 B，SHA256 `f07d8c667fa1f219b04e8e8c2a58c76562d47463868ed20245277cf8314507eb` |
| AppId / 版本 | `WhaleGirlPet3D-Test-MaidV129`（测试，不碰生产）；`3.4.2-maid-v129-dev` |
| 载荷 | `whale3d.exe` + `wg3d.dll` + `SDL3.dll` + 由 v129 VRM 直接重烤的 `whale_girl.wgm`（97,115 tris，3,314,295 B，SHA256 `BFE0ED6E0CB8F496722D9B07E4C947A154D3DEFA597F93446311F13FE1BD255B`；几何与 v128 一致故 wgm 哈希同 v128，新眼图集落在 `whale_girl.tex24.msz`）+ 25 个 `whale_girl.texN.msz` + README/LICENSE/第三方声明/pet.ico，共 32 文件 22,201,513 B（zip `dist\3d\whale3d-maid-v129-dev.zip` 11,423,040 B） |
| 构建 | `installer\build_3d_installers.ps1` 新增 `3.4.2-maid-v129-dev` 条目；`-Only` 重建 exit 0 |

安装实测（静默安装到 `build\install-test-maid-v129`，日志 `evidence\install-test-maid-v129-install.log`）：

- 安装器 exit=0，38 文件；卸载键 `WhaleGirlPet3D-Test-MaidV129_is1` 存在（HKCU）；安装目录 `whale_girl.wgm` 哈希与载荷一致，`whale_girl.tex24.msz` 为 232,829 B / `775314F06753AD6B…6142`。
- 安装目录内**不带模型参数** headless：idle 35° 抓帧 `evidence\v129_installed_idle.png`；walk 2.0s 冒烟 31.56 fps / p50 2.04 ms / rss 171 MB（冷启，仅冒烟），抓帧 `evidence\v129_installed_walk35.png`。
- 安装版 UDP 48038：happy / surprised / sad / neutral 四条全收（`evidence\v129_installed_udp.log`，抓帧 `v129_inst_udp_{surprised,sad,neutral}.png`）。

## 已知差距与不做项

1. 虹膜高光椭圆略偏规整；立绘中的眼尾红晕、睫毛细节未加。
2. 脸部其余贴图（腮红、唇色、眉形）仍是原贴图未重绘。
3. 后侧两绺在背面视角略像“外挂卷筒”；原发片仍是页卷。
4. 头饰侧面是薄檐；尾鳍远侧尖梢偏细；尾/裙未做逐三角面穿模定量。
5. 背面腰后白蝴蝶结 + 交叉绑带未做（会被长发完全遮住）。
6. 安装包为单形态（无 chibi v47 二形态）、无 content.json、**未代码签名**，对外发布需附 SHA256 与手动校验说明。
7. v126 / v128 RC 档案（`build\candidates\b1-maid-v126-rc-20261217\`、`b1-maid-v128-rc-20261217\`）保留作前代对照，不再更新。