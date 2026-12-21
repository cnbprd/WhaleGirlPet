# 代码签名与 SmartScreen

## 2026-12-22 复核（Q版发布前）

- 当前 Q版发布文件 `release/WhaleGirlQBan/3d/whale3d.exe` 与 `3d/whale3d.exe` 用 `Get-AuthenticodeSignature` 实测均为 `NotSigned`；本机 `Cert:\CurrentUser\My`、`Cert:\LocalMachine\My` 代码签名证书数量为 0。
- 已生成 `release/WhaleGirlQBan_v1.zip.sha256`；发布页应同时给出 `.sha256` 与“未签名”说明，不能把未签名包描述为已签名。
- **SignPath Foundation 当前不适用**：其官方条款要求所有组件使用 OSI 认可开源许可证、不得包含专有组件；本项目 Q版主线的应用层是 PolyForm Noncommercial，3D 引擎 `wg3d.dll` 为私有专有组件。且 2026-11-27 的申请已因公开可见度不足被拒（当时仓库 stars=0、forks=0），不要以 MIT 历史归档名义替 PolyForm/私有引擎的新包重新申请。
- 其他路径按官方 Microsoft Learn 口径：Azure Artifact Signing 基本计划约 `$9.99/月`，个人开发者目前仅美国/加拿大，组织限美国/加拿大/欧盟/英国；OV 证书约 `$150–300/年`；EV `$400+/年` 且自 2024 年起不再即时绕过 SmartScreen；所有 OV/EV/Azure 签名仍需积累信誉；自签名仅用于开发测试，不能作为公开分发方案。
- 结论：Q版当前采用“未签名 + SHA-256 + 明确操作说明”发布；如要正式签名，优先评估 OV 证书，或把整条 Q版链路（含 3D 引擎）真正开源后再申请 SignPath Foundation。
- 参考（2026-12-22 检索）：[SignPath Foundation 条款](https://signpath.org/terms.html)、[Microsoft Learn 代码签名选项](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options)、[Microsoft Learn SmartScreen 信誉](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation)、[Azure Artifact Signing 定价](https://azure.microsoft.com/zh-cn/products/artifact-signing)。

## 当前状态

`whale3d.exe` 和 `WhaleGirlPet-Setup-3.2.0-sprite.exe` 目前都是**未签名**状态；2026-11-27 复查 `Get-AuthenticodeSignature` 结果均为 `NotSigned`。

- 本机证书库（`Cert:\CurrentUser\My`、`Cert:\LocalMachine\My`）没有可用的代码签名证书；2026-11-27 复查均为 0 张。
- 仓库里也没有 `.pfx` / `.p12` 代码签名私钥。
- 本机没有 `signtool.exe`；可先用 PowerShell 自带 `Set-AuthenticodeSignature`，但仍需要证书私钥。
- 因此当前只能提供同名 `.sha256` 做完整性校验，无法消除 Windows SmartScreen 的“未知发布者”提示。

## SignPath Foundation 申请状态

**2026-11-26 已提交，2026-11-27 收到审核回复：未通过。**

- 提交入口：`https://signpath.org/apply`（HubSpot 表单）。
- 项目：`WhaleGirlPet`；仓库 `https://github.com/cnbprd/WhaleGirlPet`；MIT；分类 `Gaming`；维护者类型 `Individual maintainer(s)`；构建系统 `GitHub Actions`。
- 提交后页面显示 `Form submitted / Thank you, we'll be in touch soon.`；没有返回申请编号，也没有单独的邮件回执号。
- 确认截图：`docs/_signpath_application_submitted.png`。
- 2026-11-27 15:18，SignPath 的 `Phillip Deng <oss-support@signpath.org>` 回复：`we're unable to approve your application at this time`。
- 拒绝理由：项目还没有足够的公开信任与可见度信号；对方列举的评估项包括 GitHub stars/forks/contributors、外部文章、独立引用或讨论（Reddit、Stack Overflow、YouTube 等）、机构背书，以及持续活动和社区互动。
- 对方鼓励继续开发，等获得更广泛认可后重新申请；也可以改用付费订阅（`https://docs.signpath.io/change-subscription`）。
- 在获得其他有效证书前，安装包和 exe **仍然是未签名状态**；不能把 Foundation 申请写成“已批准”或“审核中”。

### 2026-11-28 门户复查

登录 `app.signpath.io` 后，门户显示：

- `Currently there is no organization created for you to log in to.`
- `Choose an organization` 页面显示 `You are not part of any organization yet.`

这与“未通过”一致：该账号下没有 SignPath 组织、没有项目、没有签名请求。申请走的是 HubSpot 表单，审核结果只通过邮件通知，不会回写门户。

登录用户名就是申请仓库的提交邮箱；也可以用登录页的“通过 Microsoft 登录”直接进入，不必单独记用户名。完整回复摘要见 `docs/signpath-response-2026-11-27.md`。

## 为什么不能靠改安装脚本解决

SmartScreen 校验的是 Authenticode 签名及其证书链，不读取安装脚本里的说明文字。没有受信任证书时：

- 不签名：公开分发会出现较强的 SmartScreen 拦截。
- 自签名：默认只适合本机测试；公开用户没有安装你的根证书，仍会被拦截，不能当成正式发布方案。
- 只改 README / Release 文案：不会改变 SmartScreen 行为。

## 可选路径

| 方案 | 适用性 | 需要什么 |
|---|---|---|
| **SignPath Foundation**（开源免费，OV 级托管签名） | 最适合当前公开 MIT 项目 | 在 [signpath.org](https://signpath.org/) 申请，审核通过后把签名接入 GitHub Actions |
| **Azure Artifact Signing**（原 Trusted Signing） | 微软当前推荐的非商店分发方案 | Azure 订阅、身份验证和签名账户 |
| **传统 OV 代码签名证书**（DigiCert / Sectigo / GlobalSign 等） | 可脱离 Azure 使用 | 付费证书，通常配 HSM/硬件令牌；导出 PFX 或使用证书指纹 |
| **Microsoft Store MSIX** | 商店分发免签名 | 需要打包 MSIX 并通过商店认证，当前 EXE 发布链路不适用 |

参考：[Microsoft 代码签名选项](https://learn.microsoft.com/en-ca/windows/apps/package-and-deploy/code-signing-options)、[SignPath Foundation](https://signpath.org/)。

## 拿到证书后的签名顺序

1. 先签安装包内的 `whale3d.exe`，再重新打 ZIP / 安装包，避免只签外壳、内部 exe 仍是未签名。
2. 编译 `WhaleGirlPet-3D-Setup-<version>.exe`。
3. 签安装包。本机没有 `signtool.exe`，可先用 PowerShell 自带的 `Set-AuthenticodeSignature`（需要证书带私钥，且在 `Cert:\CurrentUser\My` 或 PFX 导入后）：
   ```powershell
   $cert = Get-Item Cert:\CurrentUser\My\<thumbprint>
   Set-AuthenticodeSignature -FilePath .\dist\3d\WhaleGirlPet-Setup-3.2.0-sprite.exe `
     -Certificate $cert -TimestampServer http://timestamp.digicert.com -HashAlgorithm SHA256
   ```
   如果使用 `signtool`，命令是 `signtool sign /fd SHA256 /tr <timestamp-url> /td SHA256 /sha1 <thumbprint> <file>`；有 PFX 时加 `/f`、`/p`。
4. 用 `Get-AuthenticodeSignature`（或 `signtool verify /pa /v`）复核，状态应为 `Valid`；自签名通常是 `UnknownError`，不能作为公开发布。
5. 重新生成 `.sha256` 并上传 Release，替换旧的未签名资产。

> OV/EV 签名解决“未知发布者”，但 SmartScreen 信誉仍需时间积累；不能承诺签名后所有机器立刻零提示。

## 最短路径（当前许可状态）

1. SignPath Foundation 主要面向开源项目。本仓库 `main` 是 MIT 历史归档，但新版本已改为 source-available / PolyForm Noncommercial，**不要以 MIT 开源项目名义为新版本申请 Foundation 免费签名**；是否仍符合资格需按对方规则如实说明。
2. 商业签名走 OV/EV 证书（DigiCert / Sectigo / Certum 等），把 PFX + 密码或证书指纹交给维护者，按上面的顺序签。
3. 若只想签 MIT 历史版本，可基于 `v3.2.0-sprite` tag 单独申请，并在申请里写明签名范围仅限该 MIT 版本。

## 需要提供的信息

要真正生成签名安装包，需要以下任一项：

- 代码签名 PFX 的路径和密码；或
- 证书库中代码签名证书的 SHA1 指纹；或
- SignPath / Azure Artifact Signing 的项目与签名凭据。
