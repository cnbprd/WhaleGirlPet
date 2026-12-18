# 大肥鱼 · 女仆线 v142 发布候选（RC）档案

日期：2026-12-18
分支/提交：`feat/v3.3-observe` @ `ec45bab`（模型本体 v142）
定位：v142 为当前最新造型候选（v141 双叶沿 z 分离 + 张角拉大/加宽），含测试安装包；**不是签名发行版**。

## 一句话结论

v136–v139 单板鳍片在 420px 级小图里始终读不出缺口，v140/v141 把鳍片改左右双叶并沿 z 分离后仅得“缺口趋势”，v142 把两叶控制点外移到 ±0.115/±0.240、最大半宽加到 0.098 m，侧视近景首次明确读出双叶+下凹缺口；lint/穿模/cook/UDP/四视图/walk/性能/入库/安装包+静默安装+安装版抓帧全过。

## 资产身份
- VRM：whale_girl_b1_maid_v142_flukewide.vrm，24,972,312 B，SHA256 D8052C00…308D
- WGM：whale_girl_b1_maid_v142_flukewide.wgm，3,481,514 B，SHA256 02422CF3…5762，103,871 tri / 188 joints / 570 morph / 36 springs / 8 材质
- 安装包内 whale_girl.wgm：3,480,939 B，SHA256 02420DA4…BD03（安装后实测一致）
- manifest：3d/assets_manifest.json 1952 条，asset_guard 扫描 1950 / 黑名单 30 / 感知哈希 28 OK

## 源码态验收
- cook：103,871 triangles, 188 joints, 570 morph targets
- 静态穿模（tail 组）：×MaidOutfit 231/31、×ApronFrill 0、×Hair001 34/8、×LongHair1+2 47/18，全在 y≤1.082 尾干区，双叶零命中
- UDP 48058：happy / surprised / sad / neutral 四情绪全收
- 性能：idle 46.95 / 36.07 / 37.83 fps，walk 48.14 / 38.14 fps，p50 2.5–3.9 ms，rss 168–193 MB（较 v141 偏低，判为宿主机负载抖动，把握不大）

## 安装包
- dist/3d/whale3d-maid-v142-dev.zip：11,511,728 B，32 条目，SHA256 C1535BB1EB9B6EFE8D92C971BA5F11AA053FEC9CEAAFA22F16B13C9642EF861D
- dist/3d/WhaleGirlPet-Setup-3.4.2-maid-v142-dev.exe：11690860 B，SHA256 5853DDF2FEE647D96E46BBC90B4EEE32FC76D1992DDDDD3C95B50F99442570F7
- AppId：WhaleGirlPet3D-Test-MaidV142；未签名，安装前请核对 SHA256
- 静默安装：exit 0，39 文件，卸载键 WhaleGirlPet3D-Test-MaidV142_is1 已写入

## 安装版验收
- idle 38.78 / 41.56 / 55.91 fps，walk 59.64 / 47.17 fps，p50 1.2–2.7 ms，rss 168–193 MB
- UDP 48059：四情绪全收
- 抓帧：v142_installed_idle.png / v142_installed_side.png / v142_installed_walk35.png

## 未决 / 风险
- 性能读数波动大（源码态与安装版 p50 均 ≤4 ms），未复测锁频口径
- 穿模仅静态 rest，未做 walk/UDP 逐帧
- 无代码签名；对外分发须附 SHA256 与手动校验说明