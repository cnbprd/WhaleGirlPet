# WGM host preflight（v3.3 observe）

日期：2026-11-30

## 背景

`content.json` 只校验 VRM、atlas、sprite manifest 三项；运行时实际加载 `assets/models/whale_girl.wgm`。C++ `content_manifest.cpp` 没有 WGM 项，因此安装包里的 WGM 被替换/截断时，运行时不会在哈希层拒绝。

## 本轮改动

`app/pet3d_host.py` 在启动渲染器前新增 `verify_wgm(exe_path)`：

- 模型路径：`<exe 目录>/assets/models/whale_girl.wgm`
- 不存在、读取失败、小于 1 MiB、魔数不是 `WGM1`：直接拒绝启动，`state=degraded`
- 若同目录 `content.json` 有 `runtime_model.sha256`，或 `files[]` 中有该 WGM 路径和 `sha256`：再做完整 SHA-256 比对
- 没有 WGM 哈希元数据时，至少做魔数 + 大小检查（当前旧 payload 属于这一类）

`tools/test_wgm_preflight.py` 覆盖：

- 缺失
- 小于 1 MiB
- 错误魔数
- 只有魔数/大小时通过
- `runtime_model` 正确哈希通过
- `runtime_model` 错误哈希拒绝
- `files[]` 正确哈希通过

输出：

```text
wgm_preflight_ok
```

真实 payload 抽查：

```text
F:\WhaleGirlPetInstallTest\soakpayload_iso\pet_soak.exe
(True, '3D 模型校验通过（WGM1，7249597 B；包清单无 WGM 哈希）')
F:\WhaleGirlPet\build\3d-installer-payload\3.3.0-observe\whale3d.exe
(True, '3D 模型校验通过（WGM1，7249597 B；包清单无 WGM 哈希）')
F:\WhaleGirlPet\3d\whale3d.exe
(True, '3D 模型校验通过（WGM1，7249597 B；包清单无 WGM 哈希）')
```

## 边界

这是宿主层防线，不是 C++ 运行时的完整哈希校验：

- 绕过 Python 宿主、直接启动 `whale3d.exe` 时仍不校验 WGM 哈希
- 当前安装包 `content.json` 没有 WGM 哈希，因此只做到魔数 + 大小
- 真正的完整修复仍需：`package_content.py` 写入 WGM 哈希、`content_manifest.cpp` 读取并校验、重出 payload 并重做 24 h

本轮只补宿主层，不动正在跑的 24 h payload。
