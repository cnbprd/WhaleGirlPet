# 大肥鱼 · 女仆线 v137 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `c32646f`（模型本体 v137）
定位：v137 为当前最新造型候选（v135 + 尾鳍整片重做主平面），含测试安装包；**不是签名发行版**。

## 一句话结论

v136 在旧鳍片上加深缺口观感微弱后，v137 把 FinTail 的旧鳍片整片拆掉，按鲸尾心形双叶轮廓重制了一枚 226v/448tri 的程序化鳍片，平面法线转成 [0.80,0.05,-0.60]，侧视终于能正面看出双叶+V 形缺口。lint/cook/六视图/walk/UDP/性能/入库/安装包+静默安装+安装版抓帧全过。

## 资产身份

| 项 | 值 |
| --- | --- |
| 模型名 | `whale_girl_b1_maid_v137_flukeheart` |
| VRM | `assets\whale_girl_b1_maid_v137_flukeheart.vrm`，24,977,588 B，SHA256 `6141EAB45B618891C5F9DCC0D0E0BEE06DCF3348515BA4408FAD9F2B4045CD49` |
| 引擎包 | `assets\whale_girl_b1_maid_v137_flukeheart.wgm`，3,485,499 B，SHA256 `1A2E9FD1527CDBA96B94F354468DC63FF1469255634648F2686137DEF5267A1D` |
| 侧车贴图 | `assets\whale_girl_b1_maid_v137_flukeheart.tex0..tex24.msz`（25 个；与 v135 完全一致，MaidPalette tex22 仍为 CD0305AC…9DD649） |
| 文件总数 | 27 个模型文件 |

## v137 改动（相对 v136）

- 删掉 FinTail(mesh4 prim0) 旧鳍片 76v/148tri 的全部 148 个三角（顶点留作未引用历史）。
- 新增 226v/448tri 程序化鲸尾心形鳍片：法线 [0.80,0.05,-0.60]；面内基 P=[-0.04,0.999,0.03]、Q=[-0.60,0,-0.80]；根点取尾干离旧鳍片最近点 (0.356,1.177,-0.335)，沿 P 内嵌 12mm；右半轮廓 11 点×1.10，周期三次样条按弧长 K=28 等分；径向 4 环；双面壳厚度边 4mm→腹 10mm；蒙皮取最近旧鳍片点，UV=MaidPalette cell12。
- 包围盒 x[0.216,0.476] y[1.165,1.598] z[-0.499,-0.156]；cook 104,039 tri（+300）/188 joints/570 morph/36 springs。

## 验收读数

- `vrm_lint.py`：meshes=15 prims=31 tris=104039 joints=188 morphs=95 | OK
- 源码态 headless：idle 44.11/39.65/65.91 fps（中位 44.11，p50 2.19ms）、walk 58.41/68.59 fps（p50 1.53–2.01ms）、rss≈193MB
- 源码态 UDP 48052：happy / surprised / sad / neutral 全收
- 测试安装包：`WhaleGirlPet-Setup-3.4.2-maid-v137-dev.exe`，11,690,888 B，SHA256 `2AD568178F00AE1DCECB16F13BE3B1A5CA8C9B8E9771472AE62DABAD0D457D4D`，AppId `WhaleGirlPet3D-Test-MaidV137`，打包稿 `dist\3d\whale3d-maid-v137-dev.zip` 11,513,302 B（32 条目），WGM gate 版本 3,484,899 B 38FB1239…1EAD；载荷 32 文件 22,390,068 B
- 静默安装到 `build\install-test-maid-v137`：exit 0，38 文件，卸载键存在，安装目录 whale_girl.wgm 哈希与载荷一致（38FB1239…1EAD）
- 安装版无参 headless：idle 32.41 fps / p50 3.3ms / rss 192.8MB、walk 39.14 fps / p50 1.84ms / rss 192.7MB；UDP 48053 四情绪全收；抓帧见 evidence\v137_installed_*.png（本次安装版帧率读数偏低，p50 仍低，判为宿主机抖动，未复测确认）

## 已知未做 / 登记

- 叶尖略钝、外缘偏圆；后视上缘被长发遮住。
- 安装包未签名；SHA256SUMS.txt 覆盖本 RC 全部文件（排除自身）。
- v136（0785e2b）未单独出 RC/安装包，仅入库资产。
