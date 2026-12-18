# 大肥鱼 · 女仆线 v145 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `cdee076`（模型本体 v145）
定位：v145 为当前最新造型候选（v144 修复双叶索引偏移后的紧凑月牙双叶鲸尾），含测试安装包；**不是签名发行版**。本 RC 取代 v142 RC（v142 的尾鳍双叶带索引偏移 bug，画面为错位三角面）。

## 一句话结论

v137–v143 的双叶改造因脚本漏加 `len(P)=475` 索引偏移在引擎里从未真正显示；v144 修复后双叶首次真实渲染，v145 再把双叶收小成紧凑月牙（顶端到 1.497m，只到肩下），侧视/四视图都读得出双叶鲸尾。lint/穿模/cook/UDP/四视图/walk/性能/入库/安装包+静默安装+安装版抓帧全过。

## 资产身份
- VRM：whale_girl_b1_maid_v145_flukecompact.vrm，24,972,312 B，SHA256 A2C5CB2F…DD33
- WGM：whale_girl_b1_maid_v145_flukecompact.wgm，3,481,589 B，SHA256 14546D50…E572，103,871 tri / 188 joints / 570 morph / 36 springs / 8 材质
- 安装包内 whale_girl.wgm：3,480,939 B，SHA256 A65983FA…EA5D（安装后实测一致）
- manifest：3d/assets_manifest.json 2006 条，asset_guard 扫描 2004 / 黑名单 30 / 感知哈希 28 OK

## 源码态验收
- cook：103,871 triangles, 188 joints, 570 morph targets
- 静态穿模（tail 组）：×MaidOutfit 55/21、×ApronFrill 0、×Hair001 10/8、×LongHair1+2 24/18，全在 y≤1.079 尾干区，双叶零命中
- UDP 48061：happy / surprised / sad / neutral 四情绪全收
- 性能：idle 54.95 / 32.15 / 28.71 fps，walk 28.11 / 48.73 fps，p50 1.9–4.7 ms，rss 168–193 MB（宿主机持续抖动，把握不大）

## 安装包
- dist/3d/whale3d-maid-v145-dev.zip：11,511,873 B，32 条目，SHA256 30E409A4893A85C189797F99B6561B7B431DE5C691660EC2FB04ABD31E889D73
- dist/3d/WhaleGirlPet-Setup-3.4.2-maid-v145-dev.exe：11698804 B，SHA256 293828D8A48019AB71B9A4012E38BAA3DEA07E5C241F82AFFE0ED63365002716
- AppId：WhaleGirlPet3D-Test-MaidV145；未签名，安装前请核对 SHA256
- 静默安装：exit 0，39 文件，卸载键 WhaleGirlPet3D-Test-MaidV145_is1 已写入

## 安装版验收
- idle 64.01 / 64.78 / 41.42 fps，walk 31.77 / 41.02 fps，p50 1.5–2.2 ms，rss 168–197 MB
- UDP 48062：四情绪全收
- 抓帧：v145_installed_idle.png / v145_installed_side.png / v145_installed_walk35.png

## 未决 / 风险
- 性能读数波动大（p50 均 ≤4.7 ms），未做锁频/空载复测
- 穿模仅静态 rest，未做 walk/UDP 逐帧
- 无代码签名；对外分发须附 SHA256 与手动校验说明