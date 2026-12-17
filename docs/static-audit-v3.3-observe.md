# v3.3 observe 安装 payload 静态完整性审计

日期：2026-11-30  
范围：`WhaleGirlPet-Setup-3.3.0-observe.exe` 安装后的 3D payload。  
方法：只读文件、清单、注册表、签名和 CI/ISS 脚本；**不启动 3D、不编译、不发 UDP**，不干扰 `soak_24h_payload_iso`。

## 结论

结构完整，安装隔离正确；发现两个 defense-in-depth 缺口，均不阻塞当前受控测试候选，但应在下一个 payload 前决定是否修：

1. **WGM 没有纳入运行时 `content.json` 哈希校验**：manifest 只校验 VRM、atlas、sprite manifest 三项，实际加载的 7.25 MB `whale_girl.wgm` 只靠构建期 WGM1/≥1 MB 闸门。
2. **本地安装器构建脚本不复核 ZIP 里的 WGM**：WGM1 和 ≥1 MB 检查在 CI `3d-build.yml` 里，`build_3d_installers.ps1` 直接展开传入 ZIP；如果本地替换 ZIP，绕过了该闸门。

## 对象与哈希

| 项 | 值 | 来源 |
|---|---|---|
| 安装器 | 7,041,236 B / SHA-256 `108A644FC82B2EC572FC088BAC07ADAD0D5CB50E73FECD48E4AEC5F4C6AE135D` | `dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe` |
| payload exe | 1,379,840 B / `3.3.0.0` / SHA-256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD` | `F:\WhaleGirlPetInstallTest\soakpayload\whale3d.exe` |
| cooked WGM | 7,249,597 B / 魔数 `WGM1` / SHA-256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD` | 同上 `assets\models\whale_girl.wgm` |
| 安装器签名 | `NotSigned` | `Get-AuthenticodeSignature` |
| payload 签名 | `NotSigned` | 同上 |

## 安装隔离

注册表确认两个 AppId 分开：

| AppId | 版本 | 安装位置 |
|---|---|---|
| `WhaleGirlPet3D-Test-Observe_is1` | 3.3.0 | `F:\WhaleGirlPetInstallTest\soakpayload\` |
| `WhaleGirlPet3D_is1` | 3.2.0 | `F:\WhaleGirlPetApp\` |

`installer\whale3d.iss` 的 `GetPreferredDir` 在 `BuildSuffix` 非空时使用 `{localappdata}\{AppId}`，生产构建才用 `F:\WhaleGirlPetApp`；测试安装器的隔离逻辑成立。

## 运行时 manifest 校验范围

`content.json` 的 `files` 只有 3 项，逐项复核全部匹配：

| 路径 | 字节 | 哈希匹配 |
|---|---:|---|
| `assets/models/whale_girl.vrm` | 3,117,976 | 是 |
| `assets/2d_bridge/manifest.json` | 5,661 | 是 |
| `assets/2d_bridge/atlas.png` | 375,475 | 是 |

卡片声明 `count=18`，`ids` 也是 18 项；atlas / manifest 哈希与 `cards` 字段一致。

实际渲染默认加载的是：

```text
3d/main.cpp:370  assets/models/whale_girl.wgm
```

而 `3d/content_manifest.cpp:110` 把 `files.size()` 固定为 3，`modelPath` 指向 `.vrm`（`content_manifest.cpp:177-184`）。因此：

- `.wgm` 的内容哈希**不在**运行时校验范围；
- `.glb`、`placeholder.glb`、`_whale_girl_atlas.png` 也不在 manifest 覆盖范围；
- 构建期闸门在 `.github/workflows/3d-build.yml:166-169`（stage 里 WGM1 + ≥1 MB）和 `:187-189`（ZIP 条目 ≥1 MB）。

## 构建脚本补的 ZIP 闸门

`installer/build_3d_installers.ps1` 之前直接 `Expand-Archive`，不复核 ZIP 里的 WGM；本地替换 ZIP 就能绕过 CI 的 `WGM1 + ≥1 MB` 闸门。本轮补了 `Get-ZipWgmInfo`：

- 只对显式 `WgmGate = $true` 的包执行（当前是 `3.3.0-observe`；`3.3.0-negface-dev` 只有 VRM，不套 WGM 闸门）；
- ZIP 内必须恰好一个 `assets/models/whale_girl.wgm`；
- 未压缩长度必须 ≥ 1 MiB；
- 前 4 字节必须是 `WGM1`；
- 计算并打印 ZIP 内 WGM 的 SHA-256；
- 新增 `-ValidateOnly`，可只验 ZIP 不构建安装器。

验证命令与输出：

```powershell
.\installer\build_3d_installers.ps1 -Only 3.3.0-observe -ValidateOnly
```

```text
WGM gate 3.3.0-observe: 7249597 bytes, magic WGM1, SHA256 a6cff46c4f28ee99a4aefd5ff6ba27cdcaa7b49b279d4c4c1c53832245f4cddd
3.3.0   (validate only) 7249597 a6cff46c4f28ee99a4aefd5ff6ba27cdcaa7b49b279d4c4c1c53832245f4cddd
```

边界：

- 这是**构建期闸门**，不是运行时校验；`content.json` 仍只校验 3 个文件，WGM 仍没有运行时哈希。
- 现有 `WhaleGirlPet-Setup-3.3.0-observe.exe` 是在补闸门之前构建的，哈希不变；重新构建才会经过该闸门。
- 负例已单独跑：1 MiB 全零 WGM 的临时 ZIP 被拒，报 `negative WGM magic is '', expected 'WGM1'`。

## 其他观察

- 安装目录没有 `assets/shaders`；运行日志显示 `shader: model.frag missing on disk, using built-in fallback`。这是内置 fallback 路径，不是启动失败，但意味着安装版不做磁盘 shader 热更新。
- 安装器与 payload 均未签名，SmartScreen 未知发布者问题仍在；与本轮静态结构无关。
- `content.json` 的 `model.path` 指向 VRM，而引擎加载 WGM；当前两文件都在包内，manifest 仍可通过。若未来删除 VRM，manifest 会先失败，即使 WGM 存在。

## 判定

- 静态结构：**PASS（带缺口）**
- 24 h 长稳：仍进行中，不能用本审计替代
- 公开发布：仍不做
- WGM 运行时哈希修复：需要改 `content_manifest` 的固定 3 项逻辑、更新 `content.json`、重出 payload 并重新做 24 h 浸泡；本轮不动，避免干扰当前浸泡。

## 证据命令

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe'
Get-AuthenticodeSignature -LiteralPath 'dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe'
Get-FileHash -Algorithm SHA256 -LiteralPath 'F:\WhaleGirlPetInstallTest\soakpayload\assets\models\whale_girl.wgm'
Format-Hex -LiteralPath 'F:\WhaleGirlPetInstallTest\soakpayload\assets\models\whale_girl.wgm' -Count 4
```
