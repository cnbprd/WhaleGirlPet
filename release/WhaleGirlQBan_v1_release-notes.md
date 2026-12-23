# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.122-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版修复设置窗“过渡”编辑框的两个谎报：超范围/非数字/负数输入点“应用”后仍显示 `5`/`abc`/`-1`（真实仍是 0.18），以及选 `0.5`+不支持的采样器 `ozz` 点“应用”被拒（状态写“未应用…已保留”）却把真实过渡从 0.18 改成 0.50；现在过渡先解析、在模型加载和采样器切换成功后才写入，`applySettings()` 末尾把编辑框写回实际生效值。基线超范围/非法/负数输入与失败 Apply 重开 0.50 均可复现，修复后四步均显示 0.18、失败后重开 0.18、正常 0.5 应用成功 0.50，十项断言全 True。只改 `shell_ui.cpp`，未改引擎 DLL、模型（`wg3d.dll` 仍 `7AC4BC8B...`、模型仍 `B8D0FB5E...`；壳 `whale3d.exe` 新 `3,809,522 B / 9E680FAF...`）。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,408,436 字节，约 9.40 MB，12 个文件 + 目录条目）
- SHA-256：`dda274224fc8bb4ce9c45add61747bef82a67bf18d10cf6adb46530d0f3c3e50`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 DDA274224FC8BB4CE9C45ADD61747BEF82A67BF18D10CF6ADB46530D0F3C3E50
```

## ⚠️ 未签名说明

本发布包与其中的 `3d\whale3d.exe` 均为**未签名（NotSigned）**。项目当前没有可用的代码签名证书；SignPath Foundation 申请已于 2026-11-27 因公开可见度不足被拒，且当前 Q版包含私有专有组件 `wg3d.dll` 与 PolyForm Noncommercial 应用层代码，不符合 Foundation 免费签名条款。

因此 Windows SmartScreen 可能弹出“Windows 已保护你的电脑 / 未知发布者”：

1. 先按上面步骤核对 SHA-256；
2. 点击“更多信息”；
3. 点击“仍要运行”。

不要把本包当作已签名正式发行版；自签名证书也不能解决公开用户的信任问题。

## 内容

- `启动鲸鱼娘.bat`（便携启动脚本，`%~dp0` 定位同目录 `3d\whale3d.exe`，不含绝对路径）
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`（0.168.0）、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.121-qban` 的变化

- **设置窗过渡输入被拒或 Apply 失败后仍显示/生效（只改 `shell_ui.cpp`）**：
  - **缺陷**：设置窗“过渡”编辑框输入超范围（`5`）/非数字（`abc`）/负数（`-1`）点 Apply，真实过渡仍是 `0.18`，编辑框却继续显示 `5`/`abc`/`-1`，状态行还写 `已应用`；更严重的是 `applySettings()` 在模型加载与采样器切换检查**之前**就执行过渡段，选 `0.5`+QBan 不支持的 `ozz` 点 Apply 时状态写 `未应用：…已保留 鲸鱼娘 Q版 · idle / open`，真实过渡却已从 `0.18` 改成 `0.50`（关闭重开显示 `0.50`，日志含 `Clip fade: 0.500s (was 0.180s)`）。基线（v3.5.121 壳 `1B9BF86D...`）`actions/bug_settings_fade_reject_baseline_v3622.summary.txt`：`a_fade=0.18`；`b_fade=5`、`c_fade=abc`、`d_fade=-1`，三次状态均 `已应用`；E `e_status=未应用…已保留 idle / open` 但 `e_fade=0.5`、`e_fade_logs` 含 `Clip fade: 0.500s (was 0.180s)`；重开 `reopen_fade=0.50`；`out_of_range_edit_normalized_018/invalid_edit_normalized_018/negative_restore_edit_normalized_018/rejected_apply_keeps_fade_edit_018/reopen_after_reject_shows_018/valid_apply_succeeds` 等 `False`、`PASS=False`。
  - **修复**：只改 `shell_ui.cpp`。把过渡从“边解析边写入”改为先解析为请求 `FadeRequest`（`kFadeNone`/`kFadeSet`/`kFadeRestoreDefault`，非法/超范围只记日志）；`--relaunch` 换模型路径在重启前把请求写入 `WHALE3D_CLIP_FADE`（有效值写数值，负数写 `-1.000`）；在模型加载和 `setAnimator` 都成功（`ok`）后才真正 `setClipFadeSeconds`、记录 `Clip fade:` 日志并导出环境变量；`applySettings()` 末尾在 `syncSettingsCombos()` 之后把 `IDC_SET_FADE` 写回实际生效值 `%.2f`。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3622`（`5542A62C...`）。
  - **修复后**：`actions/bug_settings_fade_reject_final_v3622.summary.txt`：`a_fade=0.18`；B/C/D 后 `b_fade=c_fade=d_fade=0.18`；E `e_status=未应用：…已保留 鲸鱼娘 Q版 · idle / open`、`e_fade=0.18`、`e_fade_logs` 无 `0.500s`；重开 `reopen_fade=0.18`、`reopen_anim=1`；F `f_status=已应用：鲸鱼娘 Q版 · idle / open / self`、`f_fade=0.50`、日志出现一次 `Clip fade: 0.500s (was 0.180s)`；十项断言全 `True`、`PASS=True`。回归 `actions/reg_settings_failed_animator_v3622.summary.txt`（v3.5.121）、`actions/reg_settings_combo_sync_v3622.summary.txt`（v3.5.120）、`actions/reg_settings_apply_sleep_v3622.summary.txt`（v3.5.119）、`actions/reg_settings_status_sleep_v3622.summary.txt`（v3.5.117）、`actions/reg_taskbar_created_tooltip_v3622.summary.txt`（v3.5.118）、`actions/reg_model_label_apply_v3622.summary.txt`（v3.5.111）均 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,408,436 B / dda27422...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `523,101 B / 79E6D706...`；`whale3d.exe` `3,809,522 B / 9E680FAF7802386115565F022D9AC20495D9C11A302DE81A03820F5846151D14`；`wg3d.dll`、模型与 v3.5.121 完全相同。
  - **边界**：用 `CB_SETCURSEL` 模拟下拉选择、`WM_SETTEXT` 写过渡编辑框、`BM_CLICK` 触发“应用”，未用真实鼠标/键盘输入；只验 450×660、QBan 单模型（包内仅一个模型）；未测改模型与改过渡同时提交（`WHALE3D_SWITCH=relaunch` 分支只做了代码保留，未实跑）、非法过渡叠加模型加载失败、真实时间轴观察 0.5s 过渡手感、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.120-qban` 的变化

- **设置窗选到不支持的采样器 ozz 失败后卡死（只改 `shell_ui.cpp`）**：
  - **缺陷**：QBan 设置窗“采样器”下拉仍列出 `ozz`/`self`，但 QBan 模型只支持 `self`。选 `ozz` 点 Apply 后状态行正确提示 `未应用：所选模型/采样器不支持该组合，已保留 鲸鱼娘 Q版 · idle / open`，但失败后采样器下拉框仍停在 `ozz`（`applySettings()` 原来只在 `ok` 时调用 `syncSettingsCombos()`，且该函数当时只同步 Clip/Face）。此后即使用户只改 Face=`Smile` 再 Apply，`animatorChanged` 仍因下拉里残留的 `ozz` 成立而再次失败；所有后续 Apply 全部被拒，必须手动把采样器切回 `self`。基线（v3.5.120 壳 `A06A4E7D...`）`actions/bug_settings_failed_animator_baseline_v3621.summary.txt`：初始 `a_cur=(0, 1, 1)`；选 ozz 后 `b_cur1=(0, 1, 0)`、`b_cur2=(0, 1, 0)`；随后只改 Face=Smile 仍 `c_status=未应用…`、`c_cur=(0, 3, 0)`；`d_cur1=(0, 2, 0)`、`e_status=未应用…`、`e_cur=(0, 2, 0)`；`apply_events=4 rejected=4 accepted=0`，多项断言 `False`、`PASS=False`。
  - **修复**：`syncSettingsCombos()` 在 Clip/Face 后补同步 Animator 下拉框到 `model_->animatorName()`（`self`=1，其它=0）；`applySettings()` 写完“已应用 / 未应用”状态文本后改为无条件调用 `syncSettingsCombos()`（原为 `if (ok)`），成功与失败都把三个下拉框收口到实际生效状态；失败提示行保持可见。未改 `shell_ui.h`、`wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。备份 `shell_ui.cpp.bak_v3621`（`8672382C...`）。
  - **修复后**：`actions/bug_settings_failed_animator_final_v3621.summary.txt`：选 ozz 失败后 `b_status=未应用：…已保留 鲸鱼娘 Q版 · idle / open`、`b_cur1=(0, 1, 1)`、`b_cur2=(0, 1, 1)`；只改 Face=Smile 成功 `c_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`c_cur=(0, 3, 1)`；选 Blink+ozz 被拒 `d_status=未应用：…已保留 鲸鱼娘 Q版 · idle / smile`、`d_cur1=(0, 3, 1)`、`d_cur2=(0, 3, 1)`；不动控件再 Apply 成功 `e_status=已应用：鲸鱼娘 Q版 · idle / smile / self`、`e_cur=(0, 3, 1)`；`rejected=2 accepted=2`、十一项断言全 `True`、`PASS=True`。回归 `actions/reg_settings_combo_sync_v3621.summary.txt`（v3.5.120）、`actions/reg_settings_apply_sleep_v3621.summary.txt`（v3.5.119）、`actions/reg_settings_status_sleep_v3621.summary.txt`（v3.5.117）、`actions/reg_taskbar_created_tooltip_v3621.summary.txt`（v3.5.118）、`actions/reg_model_label_apply_v3621.summary.txt`（v3.5.111）均 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,406,758 B / 8f140a40...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `517,787 B / 1A80A297...`；`whale3d.exe` `3,809,522 B / 1B9BF86DB0E73BEC0840931E8C19994312ACD8EBEC4564AEEF42515A486E4E98`；`wg3d.dll`、模型与 v3.5.120 完全相同。
  - **边界**：用 `CB_SETCURSEL` 模拟下拉选择、`BM_CLICK` 触发“应用”，未用真实鼠标点开下拉；只验 450×660、QBan 单模型；未测模型加载失败后的下拉回退、其它不支持的 Clip/Face 组合、时间轴动画运行中的采样器失败、真实键盘方向键选下拉后 Apply、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.119-qban` 的变化

- **设置窗同时改动画+表情点“应用”后表情下拉框回退（只改 `shell_ui.h/cpp`）**：
  - **缺陷**：`applySettings()` 先执行 `applyClip`，其中 `notifyClipChoice()` 调用 `syncSettingsControls()` 同步 Clip/Face 下拉框，但此时 `facePref_` 还是旧表情。同时改动画与表情点 Apply 后，模型和状态行应用了新表情（`已应用：… · walk / smile / self`），表情下拉框却被回写成旧 `Open`；再点一次 Apply 会按旧下拉值把表情改回 Open。基线（v3.5.119 壳 `914D7C98...`）`actions/bug_settings_combo_sync_baseline_v3620.summary.txt`：清醒 `awake_status1=… walk / smile / self`、`awake_cur1=(1, 1)`、`awake_status2=… walk / open / self`；打盹 `nap_status1=… idle / smile / self · 打盹`、`nap_cur1=(0, 1)`、`nap_status2=… idle / open / self · 打盹`；`wake=… idle / open / self`；`awake_face_combo_stays_smile/awake_second_apply_keeps_smile/nap_face_combo_stays_smile/nap_second_apply_keeps_smile/wake_keeps_chosen_smile` 均 `False`、`PASS=False`；`apply_events=4`。
  - **修复**：`shell_ui.h` 新增私有 `void syncSettingsCombos();`；`shell_ui.cpp` 把 `syncSettingsControls()` 拆成只同步下拉框的 `syncSettingsCombos()` 与“同步下拉框 + 刷新状态行”的 `syncSettingsControls()`；`applySettings()` 写完“已应用/未应用”状态文本且 `ok` 时调用 `syncSettingsCombos()`，再 `updateTrayTip()`，保留“已应用”确认行。未改 `wg3d.dll`、模型、`pet_care.h` 或偏好/睡眠逻辑。
  - **修复后**：`actions/bug_settings_combo_sync_final_v3620.summary.txt`：清醒 `awake_cur1=(1, 3)`、`awake_status2=已应用：鲸鱼娘 Q版 · walk / smile / self`；打盹 `nap_cur1=(0, 3)`、`nap_status2=… idle / smile / self · 打盹`；`wake=当前：鲸鱼娘 Q版 · idle / smile / self　35488 三角形 / 28 关节`；十五项断言全 `True`、`PASS=True`。回归 `actions/reg_settings_apply_sleep_v3620.summary.txt`（v3.5.119）、`actions/reg_settings_status_sleep_v3620.summary.txt`（v3.5.117）、`actions/reg_taskbar_created_tooltip_v3620.summary.txt`（v3.5.118）、`actions/reg_model_label_apply_v3620.summary.txt`（v3.5.111）均 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,405,136 B / 52bbebb6...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `512,518 B / 61164D04...`；`whale3d.exe` `3,809,010 B / A06A4E7D724872224E60DCD66D4EB109A8B00BAA20EAAFE6670242E9AEA8899F`；`wg3d.dll`、模型与 v3.5.119 完全相同。
  - **边界**：用 `CB_SETCURSEL` 模拟下拉选择、`BM_CLICK` 触发“应用”，未用真实鼠标点开下拉；只验 450×660、QBan 单模型；未测改动画/采样器/过渡同时改模型、真实键盘方向键选下拉后 Apply、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.118-qban` 的变化

- **打盹中设置窗点“应用”后状态行丢打盹状态（只改 `shell_ui.h/cpp`）**：
  - **缺陷**：v3.5.117 让设置窗状态行显示 ` · 打盹` / ` · 躺睡`，但 `applySettings()` 成功后会把 `IDC_SET_STATUS` 直接写成 `已应用：模型 · clip / face / animator`，没有睡眠段；打开设置窗时可见 `当前：… · 打盹`，点一下“应用”就退回 `已应用：… / self`。基线（v3.5.118 壳 `A67F9A60...`）`actions/bug_settings_apply_sleep_baseline_v3619.summary.txt`：`nap_before=当前：鲸鱼娘 Q版 · idle / open / self · 打盹　35488 三角形 / 28 关节`、`nap_after=已应用：鲸鱼娘 Q版 · idle / open / self`、`nap_after_apply_keeps_doze=False`、`PASS=False`；同次 `tip_after` 仍含 `打盹`，说明只有设置窗确认行漏状态。
  - **修复**：`shell_ui.h` 新增私有 `const wchar_t* currentSleepSuffix() const;`；`shell_ui.cpp` 实现 `lieActive_` 优先返回 ` · 躺睡`、否则 `napActive_` 返回 ` · 打盹`，`updateSettingsStatusLine()` 与 `applySettings()` 的“已应用”文本共用。未改 `wg3d.dll`、模型、`pet_care.h` 或睡眠状态机。
  - **修复后**：`actions/bug_settings_apply_sleep_final_v3619.summary.txt`：`awake_apply=已应用：鲸鱼娘 Q版 · idle / open / self`、`nap_after=已应用：鲸鱼娘 Q版 · idle / open / self · 打盹`、`wake=当前：鲸鱼娘 Q版 · idle / open / self　35488 三角形 / 28 关节`，`awake_apply_confirms/awake_apply_no_sleep/nap_before_apply_shows_doze/nap_after_apply_keeps_doze/nap_after_apply_still_confirms/nap_after_apply_keeps_prefs/tray_tip_before_has_doze/tray_tip_after_apply_has_doze/wake_clears_sleep/apply_logged_twice/nap_on_logged` 全部 `True`、`PASS=True`。回归 `actions/reg_settings_status_sleep_v3619.summary.txt`（v3.5.117）、`actions/reg_taskbar_created_tooltip_v3619.summary.txt`（v3.5.118）、`actions/reg_model_label_apply_v3619.summary.txt`（v3.5.111）均 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,403,796 B / 8298ceac...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `507,873 B / C80B1D4F...`；`whale3d.exe` `3,809,452 B / 914D7C98CEB15774C0CC1B5D6DDBD7F51F09740F359D231A0F2BB72C02A53DF9`；`wg3d.dll`、模型与 v3.5.118 完全相同。
  - **边界**：只验 450×660、QBan 单模型、`open` 偏好下的设置窗 Apply（清醒/打盹/唤醒），未测打盹中改选 Clip/Face 后 Apply 的组合（v3.5.89/107/117 旧回归仍覆盖打盹设置）、躺睡中 Apply、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.117-qban` 的变化

- **Explorer 重启后托盘图标提示退回通用文案（只改 `shell_ui.cpp`）**：
  - **缺陷**：`TaskbarCreated` 分支原只 `if (!g_hosted) addTrayIcon();`。`addTrayIcon()` 写入通用提示 `鲸鱼娘 · 桌面宠物`，完整提示只在 `updateTrayTip()` 中生成且只在状态变化时调用；Explorer 重启后图标重加，提示会丢失 `idle/open/Lv.1/打盹/免打扰`，直到某次状态变化碰巧刷新。基线（v3.5.117 壳 `24A86393...`）外部 `Shell_NotifyIconW(NIM_DELETE)` 删图标再 `PostMessage(TaskbarCreated)`：`actions/bug_taskbar_created_tooltip_baseline_v3618.summary.txt` 中 `after_delete=[]`、`after_taskbar=['鲸鱼娘 · 桌面宠物']`、`restored_tip_full=False`、`readd_logged=False`、`PASS=False`；再切一次 DND 才恢复完整提示。
  - **修复**：`TaskbarCreated` 分支改为 `if (!g_hosted && addTrayIcon()) { updateTrayTip(); SDL_Log("Tray: re-added after TaskbarCreated; tooltip refreshed"); }`。未改 `wg3d.dll`、模型或 `pet_care.h`。
  - **修复后**：`actions/bug_taskbar_created_tooltip_final_v3618.summary.txt`：`after_taskbar=['鲸鱼娘 · 桌面宠物 鲸鱼娘 · idle · open · 打盹 · Lv.1 饱食80 清洁85 心情80 金币30 · 免打扰']`，`initial_tip_has_full_state/delete_removed_icon/readded_after_taskbar/restored_tip_full/dnd_toggle_after_still_works/wake_keeps_full_without_sleep/readd_logged` 全部 `True`、`PASS=True`；日志 `Tray: re-added after TaskbarCreated; tooltip refreshed`。回归 `actions/reg_tray_tip_sleep_v3618.summary.txt`（v3.5.116 六项）`PASS=True`；`actions/reg_settings_status_sleep_v3618.summary.txt`（v3.5.117 八项）`PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,402,845 B / 55ab747e...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `504,069 B / 5CF28C28...`；`whale3d.exe` `3,808,869 B / A67F9A60C04208CB6BE9B4CAF4CE28CCCCA2D9955C4A6DB241B61D3CCFA0E0C8`；`wg3d.dll`、模型与 v3.5.117 完全相同。
  - **边界**：用外部 `Shell_NotifyIconW(NIM_DELETE)` + `PostMessage(TaskbarCreated)` 模拟 Explorer 重启，未真正结束/重启本机 `explorer.exe`，未验证真实重启后的托盘排序/提升图标位置；未测多显示器/其它 DPI、Windows 10 托盘 UIA、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.116-qban` 的变化

- **设置窗状态行不显示打盹/躺睡状态（改壳 `main.cpp/shell_ui.cpp/shell_ui.h`）**：
  - **缺陷**：v3.5.116 只给托盘悬停提示补了睡眠段；设置窗 `IDC_SET_STATUS`（控件 2006）仍只显示 `clip / face / animator`。非模态设置窗打开期间打盹/躺睡时，状态行一直停在 `idle / open / self`。基线（v3.5.116 壳 `4320B883...`）`actions/bug_settings_status_sleep_baseline_v3617.summary.txt`：醒着/打盹/躺睡/唤醒四段均为 `当前：鲸鱼娘 Q版 · idle / open / self　35488 三角形 / 28 关节`，`nap_shows_doze=False`、`lie_shows_lie=False`、`PASS=False`，其余模型/计数/偏好断言均 True。
  - **修复**：`shell_ui.h` 将 `refreshTrayTip()` 改为 `refreshSleepUi() { updateTrayTip(); updateSettingsStatusLine(); }`；`shell_ui.cpp` 的 `updateSettingsStatusLine()` 在 animator 后拼 `sleepSuffix`（`lieActive` 优先）；`main.cpp` 三处睡眠进入/退出调用同步改名。未改 `wg3d.dll`、模型或 `pet_care.h`。
  - **修复后**：`actions/bug_settings_status_sleep_final_v3617.summary.txt`：`nap=当前：鲸鱼娘 Q版 · idle / open / self · 打盹　35488 三角形 / 28 关节`、`lie=... / self · 躺睡　...`，`awake`/`wake` 无睡眠段；`awake_no_sleep/nap_shows_doze/lie_shows_lie/wake_clears_sleep/keeps_model_and_counts/keeps_saved_prefs_awake/keeps_saved_prefs_nap/keeps_saved_prefs_lie=True`、`PASS=True`。回归 `actions/reg_tray_tip_sleep_v3617.summary.txt`（v3.5.116 托盘提示六项）`PASS=True`；`actions/reg_settings_status_nap_v3617.summary.txt`（v3.5.89 打盹中保存 Walk 偏好）`PRE walk NAP idle/blink COMBO 1/1 SHOWN ('walk','open') PASS=True`，状态行现为 `... · walk / open / self · 打盹　...`，clip/face 偏好解析仍正常。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,401,575 B / 2d5f010f...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `500,361 B / F72875FE...`；`whale3d.exe` `3,808,869 B / 24A86393392C4C339F19F1B734C1E3058A006E5B2509F492FD27981CE85C0D46`；`wg3d.dll`、模型与 v3.5.116 完全相同。
  - **边界**：只验证 450×660、QBan 模型、`FACE=open`、`self` animator、程序化 `WM_COMMAND` 触发，未用真实鼠标操作设置窗/托盘、未抓设置窗像素截图；未测 `ozz` animator、150×220、多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.115-qban` 的变化

- **托盘悬停提示不显示打盹/躺睡状态（改壳 `main.cpp/shell_ui.cpp/shell_ui.h`）**：
  - **缺陷**：托盘提示只拼接 `clip · face · 照顾状态 · 免打扰`。打盹/躺睡时模型 clip 被压回 `idle`、临时强制 `blink`，提示为显示用户偏好仍写 `idle · auto`，没有任何睡眠状态，和清醒时一样。基线（v3.5.115 壳 `6B020178...`）用 UI Automation 读取本机 Windows 11 托盘按钮提示，`actions/bug_tray_tip_sleep_baseline_v3616.summary.txt`：`awake/nap/nap_dnd/nap_after_dnd/lie/wake` 均无 `打盹`/`躺睡`，`nap_shows_doze=False`、`nap_dnd_shows_both=False`、`lie_shows_lie=False`、`PASS=False`，日志同时有 `Nap: on duration=20.0s face=blink`、`Lie: on duration=20.0s face=blink`。
  - **修复**：`shell_ui.h` 新增公有 `void refreshTrayTip() { updateTrayTip(); }`；`shell_ui.cpp` 的 `updateTrayTip()` 在 face 后、照顾状态前按 `lieActive`/`napActive` 追加 ` · 躺睡`/` · 打盹`；`main.cpp` 在 `endNap` 清除 active 后以及打盹、躺睡进入设置 active 后各调用 `ui.refreshTrayTip()`。未改 `wg3d.dll`、模型或 `pet_care.h`。
  - **修复后**：`actions/bug_tray_tip_sleep_final_v3616.summary.txt`：`nap` 含 `idle · auto · 打盹 · Lv.1 ...`，`nap_dnd` 同时含 `打盹` 与 `免打扰`，`nap_after_dnd` 保留 `打盹` 且去掉 `免打扰`，`lie` 含 `躺睡` 不含 `打盹`，`wake` 两者皆无；`awake_no_sleep/nap_shows_doze/nap_dnd_shows_both/nap_after_dnd_keeps_doze/lie_shows_lie/wake_clears_sleep` 全部 `True`、`PASS=True`；日志保留 `Nap: on`、`Nap: off reason=trayswitch`、`Lie: on`、`Nap: off reason=tray`。回归 `actions/reg_tray_single_then_pet_click_v3616.summary.txt`：`pending=True pet_click=True fired_after_pet_click=False visible_after=True PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,401,378 B / a83c22fc...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `496,768 B / 9776706C...`；`whale3d.exe` `3,808,869 B / 4320B88395D3A3607D5E1F8368581F07B7F9CD8AC9B21F7EFBCB051E5E257730`；`wg3d.dll`、模型与 v3.5.115 完全相同。
  - **边界**：提示文本经本机 Windows 11 托盘 UIA 名称读取（含窗口名与提示文本，按子串断言），未在 Windows 10/其它 shell 或物理悬停截图上验证；未测多显示器/其它 DPI、大字体/溢出托盘收起、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.114-qban` 的变化

- **托盘单击待定期间点击桌宠，500ms 后仍被延迟单击隐藏（改壳 `main.cpp/shell_ui.cpp/shell_ui.h`）**：
  - **缺陷**：托盘图标左键单击为等待双击会先起 500ms 定时器（`Tray: single-click pending delay=500 ms`）。v3.5.110/v3.5.114 只覆盖托盘图标右键与桌宠右键打开菜单两条路径，未覆盖用户直接左键点击桌宠。于是点一下托盘后马上点击桌宠（摸头、拖拽或普通点按），定时器仍会在 500ms 后触发 `Tray: single-click toggle` 把桌宠隐藏。基线（v3.5.114 壳 `D400A86B...`）`actions/bug_tray_single_then_pet_click_baseline_v3615.summary.txt`：`pending=True pet_click=True fired_after_pet_click=True visible_after=False PASS=False`，日志在 `Dynamics release: ...` 之后仍出现 `Tray: single-click toggle`。
  - **修复**：`shell_ui.h` 新增公有 `void cancelPendingTrayClick(const char* why);`；`shell_ui.cpp` 实现统一取消方法（`KillTimer` + 清 `trayClickPending_` + 日志 `Tray: single-click cancelled (%s)`），托盘 WndProc 的取消 lambda 与 `showTrayMenu()` 重复代码改为调用该方法；`main.cpp` 的 `SDL_EVENT_MOUSE_BUTTON_DOWN` 左键分支开头调用 `ui.cancelPendingTrayClick("pet click")`。未改 `wg3d.dll`、模型或 `pet_care.h`。
  - **修复后**：`actions/bug_tray_single_then_pet_click_final_v3615.summary.txt`：`pending=True pet_click=True fired_after_pet_click=False visible_after=True PASS=True`，日志 `Tray: single-click pending delay=500 ms` → `Tray: single-click cancelled (pet click)` → `Dynamics release: ...`。回归 `actions/reg_tray_single_click_v3615.summary.txt`（普通托盘单击）`toggle1=True visible1=False toggle2=True visible2=True cancelled=False PASS=True`；`actions/reg_tray_single_pet_menu_v3615.summary.txt`（右键桌宠）`fired_while_menu=False visible_while_menu=True PASS=True`；`actions/reg_tray_single_menu_v3615.summary.txt`（托盘右键）`fired_while_menu=False visible_while_menu=True PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,399,334 B / c3dd47fc...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `493,021 B / 2BF61194...`；`whale3d.exe` `3,808,357 B / 6B02017842672875486B3623B529C65EE483C58C39A3EFD26A6B930335A10573`；`wg3d.dll`、模型与 v3.5.114 完全相同。
  - **边界**：本轮为自动化消息复现（托盘回调 `WM_LBUTTONUP` + 主窗 `WM_LBUTTON*`），未用物理鼠标；未测多显示器/其它 DPI、不同系统双击时间、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.113-qban` 的变化

- **托盘单击待定期间右键桌宠打开菜单被延迟单击隐藏（只改壳 `shell_ui.cpp`）**：
  - **缺陷**：托盘图标左键单击为等待双击会先起 500ms 定时器（`Tray: single-click pending delay=500 ms`）。v3.5.110 只在托盘图标 WndProc 收到右键时取消待定定时器；但桌宠窗口自身右键会通过 SDL 调 `ShellUi::showTrayMenu()`，这条路径没有取消。用户点一下托盘后马上右键桌宠，菜单刚弹出，延迟单击在 `TrackPopupMenu` 模态循环里触发 `Tray: single-click toggle`，把桌宠窗口隐藏掉。基线（v3.5.113 壳 `CD63F142...`）`actions/bug_tray_single_then_pet_menu_baseline_v3614.summary.txt`：`pending=True menu_fg=True fired_while_menu=True visible_while_menu=False visible_after=False PASS=False`。
  - **修复**：`ShellUi::showTrayMenu()` 开头新增 `if (trayClickPending_) { KillTimer(hwnd_, kTraySingleClickTimer); trayClickPending_ = false; SDL_Log("Tray: single-click cancelled (%s)", "pet menu opened"); }`。托盘图标右键原有取消路径保持不变；未改 `main.cpp`、`wg3d.dll`、模型或 `pet_care.h`。
  - **修复后**：`actions/bug_tray_single_then_pet_menu_final_v3614.summary.txt`：`pending=True menu_fg=True fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`，日志 `Tray: single-click pending delay=500 ms` → `Tray: single-click cancelled (pet menu opened)`。回归 `actions/reg_tray_single_then_menu_v3614.summary.txt`（托盘图标右键，v3.5.110 探针）`fired_while_menu=False visible_while_menu=True PASS=True`；回归 `actions/reg_tray_single_click_v3614.summary.txt`（普通托盘单击）`toggle1=True visible1=False toggle2=True visible2=True cancelled=False PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,398,304 B / bc2bbb07...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `488,926 B / 047DD72B...`；`whale3d.exe` `3,807,769 B / D400A86BA0FA0AE4BC8BB236CA8634DA9891DB5024C55C5043CD4C78A7F0ED6E`；`wg3d.dll`、模型与 v3.5.113 完全相同。
  - **边界**：本轮为自动化消息复现（`WM_LBUTTONUP` 托盘回调 + 主窗 `WM_RBUTTON*`），未用物理鼠标点托盘/桌宠；未测多显示器/其它 DPI、不同系统双击时间、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.112-qban` 的变化

- **启动自动问好挥手进行中开启免打扰不取消（只改壳 `main.cpp`）**：
  - **缺陷**：4 秒启动问候触发后写 `waveUntil = t + 1.8f` 并打 `Wave: triggered by greeting`，但低打扰只检查 4 秒触发点，触发后没有 `waveUntil` 取消路径。自动问好挥手已经开始或爱心已飘出时，用户马上开启 DND（或进入输入区/全屏），这只主动挥手仍会继续到 1.8 秒自然结束。基线（v3.5.112 壳 `58A80829...` 从旧 zip 解压）`actions/bug_dnd_cancel_greeting_wave_baseline_v3613.summary.txt`：`greeted=True dnd_on=True cancel_logged=False positive_after=1 PASS=False`，开 DND 后第一帧 trace 仍 `wave_left=0.73 hand=1`，无 `Wave: cancelled` 日志；DND 下显式托盘问候 `0.87` 正常。
  - **修复**：新增 `bool waveAutoGreeting = false;`，只在 4 秒启动问候触发时置 true；托盘问候、摸头、照顾陪玩、延迟摸头、延迟托盘问候以及 nap/lie/drop/spin/jump 取消处清零。`quietNow` 计算后每帧检查，若 `waveAutoGreeting && quietNow` 且 `t < waveUntil`，立即 `waveUntil = t` 并打 `Wave: cancelled (low-disturb dnd=… typing=… fullscreen=…)`；沿用现有 0.50 秒 IK 权重淡出收臂，不硬切姿势或抢焦点。显式托盘「打个招呼」、摸头、照顾陪玩仍可用。
  - **修复后**：`actions/bug_dnd_cancel_greeting_wave_final_v3613.summary.txt`：`greeted=True dnd_on=True cancel_logged=True positive_after=0 PASS=True`，开 DND 后 trace 为 `-0.70 / -1.70 / -2.70`，日志 `Wave: triggered by greeting` → `LowDisturb: dnd on` → `Wave: cancelled (low-disturb dnd=1 typing=0 fullscreen=0)`；DND 下显式托盘问候仍 `wave_left=0.93` 且无取消日志。回归 `actions/reg_greet_dnd_startup_v3613.summary.txt`（启动前 DND 已开）：`wave_triggered=False dnd_restored=True skipped_logged=True`、`full wave triggers: 0`。抓帧 `actions/bug_dnd_cancel_greeting_wave_{baseline,final}_sheet.png`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,397,320 B / 69c3964c...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `484,975 B / EC015995...`；`whale3d.exe` `3,807,769 B / CD63F1424E372BC8F4AF4C71914C957FE03BF11323C66E2D936E16E3E7347E9F`；`wg3d.dll`、模型与 v3.5.112 完全相同。
  - **边界**：本轮实测只覆盖 DND 中途开启取消自动问候 + DND 下显式托盘问候仍可用 + 启动前 DND 跳过问好；输入区/全屏与 DND 共用同一 `quietNow` 分支但未分别单独复跑探针；摸头/照顾陪玩/延迟问好的清零为代码审查，未单独复跑物理点击探针；未测多显示器/其它 DPI、物理托盘鼠标点击、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.111-qban` 的变化

- **空投落地把托盘/设置手选的 Walk 重置为 Idle（只改壳 `main.cpp`）**：
  - **缺陷**：`dropIn.onLand` 仍保留旧漫步切 clip 时代的 `if (clipName=="walk") wander.requestClip(model,"idle")`。当前漫步改为 `setClipBlend` 步态混合，不会把 base clip 切成 walk，所以落地时的 walk 只会是用户手选；旧回调在落地瞬间把手选 Walk 重置为 Idle，并让托盘 tooltip/菜单/设置状态一起同步为 Idle。基线 `actions/bug_drop_walk_pref_baseline_v3612.summary.txt`：选中 Walk 后状态为 walk，空投落地后变为 idle，`before_walk=True after_walk=False PASS=False`；日志 `Tray clip: walk` → `drop: landed` → `anim base: idle (source=wander)`。
  - **修复**：删除 `dropIn.onLand` 中的 walk→idle 重置两行，仅保留 squash 冲量、落地粒子与日志；漫步 gait blend、DropIn 起落和手选 clip 的 pin 逻辑不变。
  - **修复后**：`actions/bug_drop_walk_pref_final_v3612.summary.txt`：空投前后设置状态均为 `walk / open / self`，`before_walk=True after_walk=True PASS=True`；落地后不再出现 `anim base: idle (source=wander)`。回归 `actions/reg_drop_wander_v3612.summary.txt`：`WHALE3D_WANDER=1` 空投时步态 `0.67→0.05`、`wander: cadence reset rate=1.00`、`drop: landed at y=390 impact=2340 px/s`，落地位置与暂停行为保持。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,397,183 B / 7912e93f...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `480,181 B / 5DB5A6C0...`；`whale3d.exe` `3,809,513 B / 58A80829E254ABD7AF53DCA971B1AAFB0F7FA68FA5D531481F86B747D1A32FE7`；`wg3d.dll`、模型与 v3.5.111 完全相同。
  - **边界**：只验 QBan 模型、450×660、托盘 Clip > walk + 托盘 Drop；未单独复跑 W 键/设置窗手选 Walk 的空投路径（同一旧回调已删除）；未测多显示器/其它 DPI、物理鼠标托盘点击、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.110-qban` 的变化

- **Q版设置窗把产品模型 `whale_girl_qban.wgm` 显示成「鲸鱼娘 v1」（只改壳 `shell_ui.cpp`）**：
  - **缺陷**：`hosts/win-shell/shell_ui.cpp` 的 `modelDisplayName()` 没有 `whale_girl_qban.wgm` 分支，落到默认 `"鲸鱼娘 v1"`；设置窗模型下拉显示「鲸鱼娘 v1 · whale_girl_qban.wgm」，初始状态行显示「当前：鲸鱼娘 v1 · ...」，点应用后显示「已应用：鲸鱼娘 v1 · ...」。基线 `actions/bug_model_label_baseline_v3611.summary.txt`：`combo_label_ok=False status_label_ok=False PASS=False`。
  - **修复**：在 `whale_girl.wgm` 分支后新增 `if (file == "whale_girl_qban.wgm") return "鲸鱼娘 Q版";`；其它模型显示名、设置窗布局/控件 ID/键盘/Apply 逻辑、状态行其它字段、托盘 tooltip 均不变。
  - **修复后**：`actions/bug_model_label_final_v3611.summary.txt`：下拉 `'鲸鱼娘 Q版 · whale_girl_qban.wgm'`，初始状态「当前：鲸鱼娘 Q版 · ...」，应用后「已应用：鲸鱼娘 Q版 · ...」，`combo_label_ok=True status_label_ok=True PASS=True`；回归 `actions/reg_v3611_settings_status_tray.summary.txt`（托盘改 Walk/Smile 时下拉与状态行同步）、`actions/reg_v3611_settings_keyboard.summary.txt`（Tab/Enter/Esc）、`actions/reg_v3611_settings_apply_walk_reset.summary.txt`（未改采样器 Apply 不重置 Walk）均 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,397,026 B / 28f14d2b...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `476,509 B / 3C78C4B0...`；`whale3d.exe` `3,809,513 B / 86A42A45DE6204EA80926376F0C20E6B1A613E8616A9BD54ECD7C00700FDCD02`；`wg3d.dll`、模型与 v3.5.110 完全相同。
  - **边界**：只改 Q版产品模型在设置窗下拉与状态行的显示名；未改设置窗行为、键盘/鼠标交互、Apply 日志、其它模型显示名或设置持久化；未测多显示器/其它 DPI、代码签名；旧 v66/0.97 成人线仅归档。

## 相对 `v3.5.109-qban` 的变化

- **托盘单击待定期间右键打开菜单，待定单击在菜单中触发隐藏桌宠（只改壳 `shell_ui.cpp`）**：
  - **缺陷**：托盘单击为避免和双击设置冲突，会在 `WM_LBUTTONUP` 后启动系统双击时间（本机 500 ms）定时器；右键打开菜单分支没有取消这个待定单击，`TrackPopupMenu` 模态循环继续派发 `WM_TIMER`，于是单击在菜单还开着时触发 `setWindowVisible`，桌宠被隐藏且菜单关闭后仍隐藏。基线 `actions/bug_tray_single_then_menu_baseline_v3610.summary.txt`：`pending_ok=True menu_fg=True double_click_ms=500 single_toggle_fired_while_menu=True visible_while_menu=False visible_after=False PASS=False`。
  - **修复**：托盘回调新增 `cancelPendingSingleClick()`；收到 `WM_RBUTTONDOWN` 时提前取消（避免长按右键时先触发），`WM_RBUTTONUP`/`WM_CONTEXTMENU` 打开菜单前再取消，`KillTimer(kTraySingleClickTimer)` + 清空 `trayClickPending_`，记录 `Tray: single-click cancelled (menu button/menu opened)`。单击延迟、双击开设置、全屏菜单让位逻辑不变。
  - **修复后**：`actions/bug_tray_single_then_menu_final_v3610.summary.txt`：`pending_ok=True menu_fg=True single_toggle_fired_while_menu=False visible_while_menu=True visible_after=True PASS=True`；回归 `actions/reg_tray_dbl_flicker_v3610.summary.txt`（双击开设置/单击延迟/隐藏后双击 `PASS=True`）、`actions/reg_tray_dbl_hidden_v3610.summary.txt`（`after_up=0 after_close=1 PASS=True`）、`actions/reg_fullscreen_menu_v3610.summary.txt`（全屏菜单期间窗口保持隐藏、ESC 后前台还给全屏窗口、退出恢复）均通过。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,395,458 B / 4b57bac3...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `472,530 B / BC8BD80A...`；`whale3d.exe` `3,809,513 B / 282B554DD84FA7287AD8A0E7CC3621C0B81C8E5D3EDF3ED6B4E2A11D14DB2DDF`；`wg3d.dll`、模型与 v3.5.109 完全相同。
  - **边界**：只覆盖 QBan 模型、450×660、本机双击时间 500 ms；托盘点击由 `WM_APP+42` 的 `WM_LBUTTONUP`/`WM_RBUTTONUP` 消息模拟，未用物理鼠标点真实托盘图标；未测不同系统双击时间、触摸输入、Explorer 通知版本差异、全屏中「单击后立即右键」与多显示器/混合 DPI、代码签名。

## 相对 `v3.5.108-qban` 的变化

- **全屏自动隐藏期间设置窗的重开/重藏缺口（改壳 `shell_ui.cpp` + `main.cpp`）**：
  - **缺陷**：v3.5.108 只在全屏自动隐藏状态切换时处理设置窗。① 设置窗已被全屏隐藏后，用户在仍全屏时再次通过托盘打开，`showSettings()` 的已有窗口分支只调 `SetForegroundWindow`，不显示隐藏窗口，重开无效；② 全屏应用已在前台时显式新开设置窗，之后点击切回全屏应用，`fs` 仍为 true，主循环不再次调 `setAutoHidden`，设置窗继续压在全屏窗口上方。基线 `actions/bug_fullscreen_settings_reopen_baseline_v3609.summary.txt`：`fullscreen=True hidden_during_fs=True reopened=False fg_is_settings=False PASS=False`；`actions/bug_fullscreen_settings_reentry_baseline_v3609.summary.txt`：`fullscreen=True main_hidden=True settings_hidden_after_return=False PASS=False`。
  - **修复**：`ShellUi::setAutoHidden()` 对设置窗可见性做幂等同步（主窗状态未变也不提前 return）；`showSettings()` 对已存在但隐藏的同一窗口先 `ShowWindow(SW_SHOW)` 并记录 `Settings: re-shown after fullscreen auto-hide`，再 `forceForeground()`；首次新建设置窗也改用 `forceForeground()`；`main.cpp` 低打扰轮询在 `externalFullscreenFg`（前台仍是外部全屏窗口）时即使 `fs` 状态未变也重复 `ui.setAutoHidden(true)`，把设置窗再藏起来。
  - **修复后**：`actions/bug_fullscreen_settings_reopen_final_v3609.summary.txt`：`fullscreen=True hidden_during_fs=True reopened=True fg_is_settings=True PASS=True`；`actions/bug_fullscreen_settings_reentry_final_v3609.summary.txt`：`fullscreen=True main_hidden=True settings_hidden_after_return=True PASS=True`；v3.5.108 原场景 `actions/bug_fullscreen_settings_final_v3609.summary.txt` 仍 `settings_during_fs=False restore=True settings_restored=True settings_closed=True PASS=True`。回归 `actions/reg_fullscreen_tray_show_v3609.summary.txt`、`actions/reg_fullscreen_menu_v3609.summary.txt`、`actions/reg_settings_exit_v3609.summary.txt`（`exited=True rc=0 settings_alive=False PASS=True`）、`actions/reg_settings_kbd_v3609.summary.txt`（真实键盘操作设置窗 `PASS=True`）全部通过。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,394,218 B / 18f5ac2e...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `468,597 B / D5F581FA...`；`whale3d.exe` `3,809,513 B / 5B0F2EE8CBB27D21A067562A1EDBFBF773C4A4CD3426D04EECDB073DED1537FD`；`wg3d.dll`、模型与 v3.5.108 完全相同。
  - **边界**：只覆盖 QBan 模型、450×660、单显示器 1920×1080、置顶无边框 Tk 窗口模拟全屏；托盘路径由 `PostMessage 1003` 触发，非物理托盘双击；未测独占全屏游戏、多显示器/混合 DPI、设置窗隐藏期间被外部关闭的极端时序与代码签名。

## 相对 `v3.5.107-qban` 的变化

- **全屏自动隐藏漏掉非模态设置窗（只改壳 `shell_ui.cpp`）**：
  - **缺陷**：低打扰全屏自动让位只隐藏桌宠主窗，v3.5.98 起的非模态设置窗是独立顶层窗口，不会随主窗隐藏；设置窗打开时切到全屏应用，主窗隐藏但设置窗仍可见并压在全屏窗口上层。基线 `actions/bug_fullscreen_settings_baseline_v3608.summary.txt`：`fullscreen_log=True main_visible=False settings_visible=True fg_is_backdrop=True settings_above_backdrop_in_zorder=True`，`PASS=False`。
  - **修复**：`ShellUi::setAutoHidden()` 在切换时同步处理 `settings_`：进入隐藏 `ShowWindow(settings_, SW_HIDE)`，退出隐藏 `ShowWindow(settings_, SW_SHOWNA)`，保留同一窗口与控制项状态，不重新创建窗口、不抢焦点。未改引擎/模型/全屏检测逻辑。
  - **修复后**：`actions/bug_fullscreen_settings_final_v3608.summary.txt`：`fullscreen=True settings_during_fs=False zorder_above=False restore=True settings_restored=True settings_closed=True PASS=True`；回归 `actions/reg_fullscreen_tray_show_v3608.summary.txt`（全屏中托盘显示切换仍保持隐藏，退出后恢复，普通隐藏/显示正常）、`actions/reg_fullscreen_menu_v3608.summary.txt`（全屏托盘右键菜单后前台还给全屏窗口、窗口仍隐藏、退出恢复）、`actions/reg_settings_exit_v3608.summary.txt`（普通设置窗关闭与退出：`SUMMARY exited=True rc=0 settings_alive=False PASS=True`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,391,751 B / a40a297d...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `463,031 B`；`whale3d.exe` `3,809,432 B / BCD9B923DB66B3C31F59401DAB4B8FBFBED29AFCB6860C075894963ECCD8140B`；`wg3d.dll`、模型与 v3.5.107 完全相同。
  - **边界**：只修「设置窗已打开后进入全屏」的自动隐藏一致性；不改全屏检测，也不改变全屏期间用户显式双击托盘新开设置窗的路径；只验 QBan 模型、450×660、单显示器 1920×1080、置顶无边框 Tk 模拟全屏；未测独占全屏游戏、多显示器/混合 DPI、设置窗隐藏期间被外部关闭的极端时序与代码签名。

## 相对 `v3.5.106-qban` 的变化

- **打盹中设置窗改选 Walk 醒来仍 Idle（只改壳 `main.cpp`）**：
  - **缺陷**：v3.5.98 非模态设置窗在睡眠中不直接 `Model::setClip()`，而是走 `notifyClipChoice()` → `clipCmd`。睡眠分支对 Walk 只打印 `Clip: deferred while sleeping clip=walk`，没有写 `napRestoreClip`；`holdNapBaseClip()` 又因模型仍是 idle 无从推导，醒来 `restoreNapBaseClip()` 空跑，仍停 Idle。基线 `actions/reg_nap_clip_settings_v3607.summary.txt`：Case A 通过，Case B `wakeB=('idle','open')`、无 `Nap: base clip restored walk`、`PASS=False`。
  - **修复**：`clipCmd` 的 `names[index] == "walk"` 睡眠分支在日志前写入 `napRestoreClip = "walk"`；idle 分支原有 `clear()` 与托盘切 clip 路径不变。未改引擎/模型。
  - **修复后**：`actions/bug_napclip_settings_final_v3607.summary.txt`：Case A `wakeA=('idle','open')`，Case B `wakeB=('walk','open')`，出现 `Clip: deferred while sleeping clip=walk` → `Nap: base clip restored walk`，`PASS=True`；回归 `actions/reg_napclip_retoggle_v3607.summary.txt`（`PASS=True`）、`actions/reg_settings_walk_reset_v3607.summary.txt`（`PASS=True`）、`actions/reg_settings_realkbd_v3607.summary.txt`（真实键盘 Shift+Tab 与展开下拉 Enter，`PASS=True`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,390,333 B / 77504d01...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `459,341 B / C0D48180...`；`whale3d.exe` `3,809,432 B / 3E6470DF60F497D4593C8EED2FAC9912D1C471C05D4926293096CC4032568B6D`；`wg3d.dll`、模型与 v3.5.106 完全相同。
  - **边界**：只修睡眠中设置窗改选 Walk 的恢复；不改打盹保持 idle 与托盘切 clip 路径；只验 QBan 模型、450×660、单显示器、ASCII 路径；未测多显示器/其它 DPI、三连以上 clip 切换与代码签名。

## 相对 `v3.5.105-qban` 的变化

- **`WHALE3D_WAVE=0` 下问候标志常驻锁死 ambient（只改壳 `main.cpp`）**：
  - **缺陷**：`greetPending`/`trayGreet`/`wakeGreetPending` 只在 `if (aimModel && waveOn)` 内消费。`WHALE3D_WAVE=0`（文档保留的 pre-0.76 回退）下启动 4 秒后 `greetPending` 保持 `true`，而 ambient `busy` 含 `greetPending`，glance/perk/sway 永不触发。基线 `actions/bug_waveoff_ambient_baseline_v3606.summary.txt`：`ambient_count=0`、`greet_skip_logged=False`、`PASS=False`。
  - **修复**：在 `if (aimModel && waveOn)` 前新增 `if (!(aimModel && waveOn))`：`trayGreet` 打印 `Greet: ignored (wave unavailable)`；4 秒后清 `greetPending` 并打印 `Wave: greeting skipped (wave unavailable)`；`wakeGreetPending` 清标志并打印 `Greet: cancelled (wave unavailable)`。未改引擎/模型。
  - **修复后**：`actions/bug_waveoff_ambient_final_v3606.summary.txt`：`Wave: greeting skipped (wave unavailable)` + 3 条 ambient、`ambient_count=3`、`PASS=True`；回归 `actions/reg_v3606_greet_on.summary.txt`（默认 WAVE=1 仍 `Wave: triggered by greeting` + ambient 2 条、`PASS=True`）、`actions/reg_v3606_waveoff_tray.summary.txt`（WAVE=0 托盘问候被消费并记 ignored、后续 ambient 3 条、`PASS=True`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,389,273 B / 2584675b...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `456,186 B / 9DFB97BF...`；`whale3d.exe` `3,808,920 B / DB5A224C94AD39A62ED2C2BECEAB946DA1745103EE3BE5645EC822B2376CD12B`；`wg3d.dll`、模型与 v3.5.105 完全相同。
  - **边界**：只修挥手路径不可用时问候标志不消费导致 ambient 卡死；不改默认 WAVE=1 的问候/挥手/粒子，也不让 WAVE=0 补出挥手；只验 QBan 模型、450×660、单显示器、ASCII 路径；未测无有效 aimModel 的真实模型、多显示器/其它 DPI 与代码签名。

## 相对 `v3.5.104-qban` 的变化

- **醒来缓出期按调试键 E 破坏闭眼偏好（只改壳 `main.cpp`）**：
  - **缺陷**：基础偏好 Blink 时，托盘叫醒后 0.28 秒坐姿缓出窗口内模型保持 `face=blink`；此时按 E 调用 `toggleSmile()` 会清掉闭眼并切到 `smile/open`，醒来后永久笑脸，和保存偏好及托盘勾选不一致。基线 `actions/bug_key_wake_e_baseline_v3605.summary.txt`：`nap_face=blink mid_face=blink after_face=smile`、`Nap: off ... poseOut=blend`、`face: smile`、`PASS=False`。
  - **修复**：`SDLK_E` 在 `napping` 后新增 `else if (napPoseBlend > 0.0f)`，打印 `Face: key E ignored (waking)`，不改脸、不清活跃情绪跟踪；打盹分支保留 v3.5.82 重持闭眼/清跟踪/`face: blink`，完全清醒分支保留 `toggleSmile()` 与 v3.5.77 跟踪清零。未改引擎/模型。
  - **修复后**：`actions/bug_key_wake_e_final_v3605.summary.txt`：`Face: key E ignored (waking)`、`nap_face=blink mid_face=blink after_face=blink`、`PASS=True`；回归 `actions/reg_v3605_awake_e.summary.txt`（清醒 E `open -> smile`、`PASS=True`）、`actions/reg_v3605_sleep_e.summary.txt`（打盹 E 仍忽略、`PASS=True`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,387,966 B / 885d8f84...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `453,485 B / 3D809FBB...`；`whale3d.exe` `3,809,432 B / 041CAC6481582F874DB299672FE14A054BE58A575AD0BCDD32307164786706BA`；`wg3d.dll`、模型与 v3.5.104 完全相同。
  - **边界**：只处理醒来缓出窗口内 E；不改 B 键眨眼语义、不清醒状态 E 的调试切换语义；只验 QBan 模型、450×660、Blink/Open 偏好与托盘坐姿打盹；未测躺睡、打盹中连续按键、多显示器/其它 DPI 与代码签名。

## 相对 `v3.5.103-qban` 的变化

- **免打扰/打字/全屏立即取消主动 ambient 微笑（只改壳 `main.cpp`）**：
  - **缺陷**：低打扰只清 `ambientLookUntil` 侧目，但 ambient perk 写入的 `careFace = "smile"` 有 1.6 秒窗口；期间开 DND，笑脸继续挂到窗口到期。基线 `actions/bug_ambient_perk_dnd_baseline_v3604.summary.txt`：`Ambient: perk` 后立刻 DND，`fps=` 的 `face=` 序列仍 `['smile', 'open']`、`PASS=False`；`actions/bug_ambient_perk_dnd_baseline_v3604_01_dnd_on_350ms.png` 可见 DND 开仍笑脸。
  - **修复**：新增 `careFaceAmbient`；ambient perk 置 true，用户 care 视觉、睡眠取消与自然到期清零。`quietNow`（DND/打字/全屏）命中时立即 `applyFaceModeWithBlinkHold` 恢复基础脸、清 `careFace/careRestoreFace/careFaceUntil` 并打印 `Face: ambient care cancelled (low-disturb) rest=... emotion=...`。未改引擎/模型。
  - **修复后**：`actions/bug_ambient_perk_dnd_final_v3604.summary.txt`：`cancel_log=True`、`faces_after_dnd_on=['open']`、`PASS=True`；脸部对比 `actions/bug_ambient_perk_dnd_final_v3604_face_zoom.png`。回归 `actions/reg_v3604_care_dnd.summary.txt`（DND 下用户喂食仍 `smile` 并在 2.4 秒后回 `open`、未触发取消日志，`PASS=True`）、`actions/reg_v3604_ambient_glance_dnd.summary.txt`（DND 关后 `stale_look=0`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,386,881 B / a2e698b0...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `450,815 B / 077C1D28...`；`whale3d.exe` `3,808,920 B / C7A0FCFEF76331CD945B0DEDC0728B2DB81842FF036FD562CBC74356FC2402FE`；`wg3d.dll`、模型与 v3.5.103 完全相同。
  - **边界**：只取消主动 ambient 微笑残留；不改用户主动照顾、打招呼/挥手等显式命令，也不回滚已生成粒子；quiet 只覆盖 DND/输入区打字/全屏；只验 QBan 模型、450×660、单显示器、ASCII 路径；未测多显示器/其它 DPI 与代码签名。

## 相对 `v3.5.102-qban` 的变化

- **设置窗未改动 Apply 会把 Walk 静默重置回 Idle（只改壳 `shell_ui.cpp`）**：
  - **缺陷**：`Model::setAnimator("self")` 会把 `activeClip` 重置为 0（Idle）；`applySettings()` 原先每次 Apply 都无条件调用 `setAnimator`，而 `applyClip` 只在 `modelChanged || clipKey != clipPref_` 时重新应用。用户启动 `WHALE3D_CLIP=walk` 后打开设置、什么都不改直接点 Apply，状态行仍打印 `clip=walk`，但 `fps=` 日志的 `clip=` 已从 walk 变成 idle。基线 `actions/bug_settings_apply_walk_reset_baseline_v3603.summary.txt`：`Settings applied: ... clip=walk ... animator=self ok=1`，但 `BEFORE=walk AFTER=idle`、`PASS=False`。
  - **修复**：`applySettings()` 新增 `animatorChanged = modelChanged || animatorKey != model_->animatorName()`；只在 `animatorChanged` 时调用 `setAnimator`，并让 `applyClip` 在 `animatorChanged` 时强制重新应用 clip 偏好。未改引擎/模型。
  - **修复后**：`actions/bug_settings_apply_walk_reset_final_v3603.summary.txt`：`BEFORE=walk AFTER=walk`、`SUMMARY before=walk after=walk applied=2 PASS=True`；回归 `actions/reg_v3603_settings_status_tray_v3590.summary.txt`（`PASS=True`）、`actions/reg_v3603_settings_stale_tray_v3588.summary.txt`（`PASS=True`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,385,577 B / 9d0c2c6a...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `447,831 B / 8DEA51BF...`；`whale3d.exe` `3,807,384 B / 54201BD636D256EC631D6187A64B91CA0B5C6A5982C01CCFC7048884395A28B6`；`wg3d.dll`、模型与 v3.5.102 完全相同。
  - **边界**：只修复“采样器未变时 Apply 不再重置基础 clip”；不改变模型切换、睡眠期间延迟应用 clip/face 的既有逻辑；只验 QBan 模型、`WHALE3D_CLIP=walk`、未改动设置的 Apply、450×660 与单显示器；未测 ozz 采样器（本构建不可用）、多显示器/其它 DPI 或代码签名。

## 相对 `v3.5.101-qban` 的变化

- **醒来缓出窗口内点击头部，第二下被直接丢弃（只改壳 `main.cpp`）**：
  - **缺陷**：打盹/躺睡中点头部会先唤醒并把 9 颗 Heart 与挥手延后到 0.28 s 姿态缓出。v3.5.39 的 `head && !napping && napPoseBlend > 0` 早退分支会打印 `Pat: ignored (waking)` 并整次丢弃缓出内第二次点头，不补 Heart 也不结算摸头照顾；同一窗口的身体点击却会延后恢复。基线 `actions/bug_wake_head_double_baseline_v3602.summary.txt`：第一下 `Pat: deferred (waking)`，第二下 `Pat: ignored (waking)`，`deferred=1 resumed=0 bursts2=0 PASS=False`。
  - **修复**：`wakePatPending` 由 `bool` 改为 `int` 计数；移除 waking 忽略分支，`head && (napping || napPoseBlend > 0)` 一律 `+= 1` 并 `Pat: deferred (waking)`；缓出结束且非繁忙取 `bursts` 清零，循环 `spawnBurst(..., FxSystem::Heart, 9)` `bursts` 次，`waveOn` 时触发一次挥手并日志 `Pat: visuals resumed (bursts=N)`；`waveOn=0` 保持既有 `Pat: visuals resumed (wave=off)` 且不触发挥手。未改引擎/模型。
  - **修复后**：`actions/bug_wake_head_double_final_v3602.summary.txt`：两次 `pick: joint=Head kind=head`、两次 `Pat: deferred (waking)`、`Pat: visuals resumed (bursts=2)`、`deferred=2 resumed=1 bursts2=1 PASS=True`；回归 `actions/reg_v3602_waveoff_pat.summary.txt`（wave off 无挥手 `PASS`）、`actions/reg_v3602_waveoff_body.summary.txt`、`actions/reg_v3602_wake_body_double_v3601.summary.txt`、`actions/reg_v3602_wake_care_overlap_v3600.summary.txt`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,384,725 B / c9f5f0a9...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `445,129 B / E88E0ABA...`；`whale3d.exe` `3,807,384 B / ADEC0604DD28BF36BB33BA030CF8216E7519DFA69611DCB222B127135CB016DA`；`wg3d.dll`、模型与 v3.5.101 完全相同。
  - **边界**：只影响醒来缓出窗口内头部点击的延后反馈；不改变摸头冷却/统计规则（每下点击仍即时尝试结算照顾），不改变身体点击与照顾命令队列；只验 450×660、QBan 模型、`open` 偏好、单显示器与真实鼠标两次点击坐标（`y=430`）；未测三连及以上连点、多显示器/其它 DPI 或代码签名。

## 相对 `v3.5.100-qban` 的变化

- **醒来缓出窗口内连续两次身体点击，第二次粒子反馈被合并丢失（只改壳 `main.cpp`）**：
  - **缺陷**：打盹/躺睡时身体点击先唤醒并把 Circle 粒子延后到 0.28 s 姿态缓出；`wakeBodyPending` 是单个 `bool`。真实鼠标在 `y=520` 身体坐标连点两次，两次都 `pick: joint=spine kind=body`、两次 `Tap: deferred (waking)`，但缓出结束只出现一次 `Tap: visuals resumed` 与一次 5 颗 Circle 粒子。基线 `actions/bug_wake_body_double_baseline_v3601b.summary.txt`：`deferred=2 resumed=1 bursts2=0 PASS=False`。
  - **修复**：`wakeBodyPending` 改为 `int` 计数，延后点击 `+= 1`；缓出结束取 `bursts` 清零，非繁忙时循环 `spawnBurst(0.0f, 1.18f, -0.06f, FxSystem::Circle, 5)` `bursts` 次并日志 `Tap: visuals resumed (bursts=N)`；睡眠/繁忙取消清零并保持原日志。未改引擎/模型。
  - **修复后**：`actions/bug_wake_body_double_final_v3601.summary.txt`：`Tap: visuals resumed (bursts=2)`、`deferred=2 resumed=1 bursts2=1 PASS=True`；`actions/reg_v3601_nap_body_drag.summary.txt`（拖拽取消 `Tap: cancelled (busy)`、`resumed=False ok=True`）、`actions/reg_v3601_body_awake.summary.txt`（清醒即时点击 `deferred=False ok=True`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,383,966 B / b56a31d3...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `441,881 B / 1D2C7D3C...`；`whale3d.exe` `3,807,384 B / BAD2209DAC2DA66FB3C6BAE209D4610E351ADFCD2060DBDE366146B3B9929456`；`wg3d.dll`、模型与 v3.5.100 完全相同。
  - **边界**：只保证缓出窗口内多次身体点击各自恢复 5 颗 Circle 粒子，不改变头部摸头逻辑、不新增数值/冷却；计数只在单次缓出窗口内累计；只验 450×660、QBan 模型、`open` 偏好、单显示器与真实鼠标两次点击坐标（`y=520`）；未测三连及以上连点、多显示器/其它 DPI 或代码签名。

## 相对 `v3.5.99-qban` 的变化

- **睡眠醒来缓出窗口内连续两个照顾动作，第一个动作视觉被覆盖（只改壳 `main.cpp`）**：
  - **缺陷**：打盹/躺睡中成功执行照顾动作会唤醒并把粒子/冲量/临时表情/玩耍挥手延后到 0.28 s 姿态缓出结束；原 `wakeCarePending` 是单个 `int`。缓出窗口内先喂食 1017、40 ms 后再陪玩 1019，两次 `Care: feed ok`/`Care: play ok` 与两次 `Care: deferred (waking)` 都成立，但最终只出现一次 `Care: visuals resumed` 与玩耍挥手，喂食爱心被覆盖。基线 `actions/bug_wake_care_overlap_baseline_v3600.summary.txt`：`feed_ok=True play_ok=True deferred=2 resumed=1 play_wave=True PASS=False`。
  - **修复**：`wakeCarePending` 改为 `std::vector<int>`，受理时 `push_back(cmd)`；缓出结束且非繁忙时复制并清空队列，按受理顺序逐个 `SDL_Log("Care: visuals resumed")` 并调用 `applyCareVisual(cmd, t)`；睡眠中取消时清空队列并记一次 `Care: cancelled (sleeping)`，拖拽/转圈/跳跃/空投繁忙取消时清空并记一次 `Care: cancelled (busy)`。未改引擎/模型。
  - **修复后**：`actions/bug_wake_care_overlap_final_v3600.summary.txt`：同序列 `deferred=2 resumed=2 play_wave=True PASS=True`；`actions/reg_v3600_nap_care_fade.summary.txt`（单次陪玩缓出 `deferred → 缓出清除 → resumed → Wave: triggered by care play`）、`actions/reg_v3600_nap_care_drag.summary.txt`（缓出中拖拽取消 `Care: cancelled (busy)`、`resumed=False`）、`actions/reg_v3600_waveoff_wake_care.summary.txt`（`WAVE=0` 仍 `RESULT PASS`）。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,383,995 B / 4a196ec5...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `439,001 B / 82C7E89C...`；`whale3d.exe` `3,807,896 B / E354726F7207C640022E1C2DC862D074F5064C92F4231A9A6917E47E0FFA6141`；`wg3d.dll`、模型与 v3.5.99 完全相同。
  - **边界**：只保证缓出窗口内多个已受理照顾命令的视觉依次恢复，不新增冷却、不改数值/金币/存档；多个动作共用同一 2.4 s 临时表情窗口（最后受理的 `careFace` 生效）；只验 450×660、QBan 模型、`open` 偏好、单显示器与 `WM_COMMAND` 模拟托盘命令；未测真实鼠标连点、三连及以上命令、多显示器/其它 DPI 或代码签名。

## 相对 `v3.5.98-qban` 的变化

- **活跃 surprised 的照顾日志省略情绪名与命令强度，易误判为幽灵情绪（只改壳 `main.cpp` 日志与注释）**：
  - **前提核验**：实测单发 `surprised@0.90` 后 1.7 s 及喂食后 1.6 s 抓帧仍是明显惊讶脸，发 `neutral@0` 后才回基础 `open`；引擎 `morphSurpriseTarget` 会保持到新命令，`releaseMs` 只在目标归零后控制淡出。因此 `emotionFaceActive()` 追踪最近命令强度符合语义，**不修**该判定；旧探针 `actions/bug_surprised_stale_care_baseline_v3599.summary.txt` 的 `PASS=False` 是“单包应自然衰减”的错误假设，`actions/diag_surprised_hold_v3599.summary.txt` 与 `actions/diag_surprised_hold_v3599_face_sheet.png` 已推翻。
  - **缺陷**：旧照顾入口/到期日志只打 `emotion=0.000 face=open`，而 `emotionIntensity()` 只反映正向微笑层、`faceName()` 不返回 `surprised`，排查时看不到当前持有 surprised 与命令强度 0.90。基线 `actions/bug_surprised_care_log_baseline_v3599.summary.txt`：入口/到期日志均缺少 `name`/`cmd`，`entry_ok=False expiry_ok=False PASS=False`。
  - **修复**：`Face: care entry kept active emotion` 与 `Face: care expiry kept active emotion` 增加 `name=<emotionName> cmd=<lastEmotionCommandIntensity>`，并在 `emotionFaceActive()` 上方补单包保持注释；未改判定条件、情绪/照顾/表情行为，未改引擎/模型。
  - **修复后**：`actions/bug_surprised_care_log_v3599.summary.txt`：入口 `name=surprised cmd=0.90 care=smile`、到期 `name=surprised cmd=0.90 care=smile rest=open`，`PASS=True`；`actions/reg_v3599_manual_face_surprised.summary.txt`（惊讶中选 Open 后喂食显示 smile 并按时回 open）与 `actions/reg_v3599_surprised_nap_wake_care.summary.txt`（惊讶中打盹→醒来→喂食）均 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,382,422 B / 1c1201fa...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `435,697 B / DDAFB867...`；`whale3d.exe` `3,806,360 B / 6742F92FE7DEC7394052033BF98210AF743132E75C03D40EE1039E16FC09DE22`；`wg3d.dll`、模型与 v3.5.98 完全相同。
  - **边界**：行为与 v3.5.98 完全一致，单包 `surprised` 仍持续到 `neutral@0` 释放；本版只提升日志可诊断性，不调 `surprised` 视觉强度，不扩照顾优先级；只验 450×660、QBan 模型、`open` 偏好、单显示器；未复测真实键盘、多显示器/其它 DPI 或代码签名。

## 相对 `v3.5.97-qban` 的变化

- **设置窗模态循环冻结主循环，打开期间停止渲染且 UDP 情绪不响应（只改壳 `shell_ui.cpp`）**：
  - **缺陷**：`showSettings()` 在 `ShowWindow` 后进入嵌套 `GetMessageW` 模态循环，主帧循环被整体阻塞；设置窗打开期间 `fps` 日志为 0，UDP `happy` 也不被处理，关闭后的统计帧 `frame_last_ms` 约 860 ms。基线 `actions/bug_settings_modal_baseline_v3598.summary.txt`：设置窗保持打开 2.29 s 期间 `FPS_LINES_WHILE_SETTINGS_OPEN=0`、`EMOTION_HAPPY_WHILE_OPEN=0`、`PASS=False`。
  - **修复**：`shell_ui.cpp` 的 `showSettings()` 创建并显示设置窗后立即返回，不再跑嵌套 `GetMessageW`；主窗口仍 `EnableWindow(FALSE)` 保持模态输入，关闭时在 `closeSettings()`/`WM_DESTROY` 重新启用；新增 `g_settingsWindow` 与 `settingsChildProc` 子类，仅把未展开下拉框上的 `Tab`/`Enter`/`Esc` 交给 `IsDialogMessageW`，方向键交还控件；`applySettings()` 检测 `napActive_`/`lieActive_`，睡眠时 clip/face 只写既有原子命令延后（日志 `Face: deferred while sleeping face=... (settings)`），避免非模态后睡眼被顶开或睡姿切 walk。未改引擎/模型/主循环源码。
  - **修复后**：`actions/bug_settings_modal_final_v3598.summary.txt`：设置窗保持打开 2.34 s 期间 `FPS_LINES_WHILE_SETTINGS_OPEN=2`、`EMOTION_HAPPY_WHILE_OPEN=1`、`SETTINGS_STILL_OPEN=True`、`PASS=True`；`actions/reg_v3598_settings_apply_emotion2.txt`：活跃 happy 中应用设置仍保留情绪，`max_frame_last_ms=26.85 PASS=True`（此前 860.03）。
  - **回归**：键盘 `actions/reg_v3598_settings_keyboard3.txt`（焦点 2007、Enter 应用、Tab 序列、Esc 关闭）`PASS=True`；方向键选值 `actions/reg_v3598_kbd_combo4.txt`（`before=0 after=1 applied=... clip=walk`）`PASS=True`；`settings_exit`、`settings_controls`、`settings_stale_tray`、`face_nap_settings`、`nap_clip_settings`、`status_nap`、`status_tray`、`nap_face_apply`、`face_nap_change` 全部 `PASS=True`。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,380,619 B / 9efeb358...`；sidecar `87 B` 自动生成；两份 `Q版说明.md` 同步为 `431,654 B / D0B75132...`；`whale3d.exe` `3,806,748 B / B1C5A87D466BC2C7896DA1A4B913AC2022A3C2FDC8A05C32576F11345EE2DCCC`；`wg3d.dll`、模型与 v3.5.97 完全相同。
  - **边界**：主宠物窗口在设置窗打开期间仍禁用并等待关闭（保留模态输入语义）；键盘只转发 `Tab`/`Enter`/`Esc`（下拉展开时不拦截），未用真实键盘测 `Shift+Tab` 与下拉展开时 `Enter` 选值，探针用 `PostMessage` 投递；只验 450×660、QBan 模型、`open` 偏好、`CARE=0`、单显示器；未动 `surprised` 表现与代码签名。

## 相对 `v3.5.96-qban` 的变化

- **发布脚本重建 zip 后不更新 `.sha256`，校验值停在旧包（只改发布脚本与 `Q版说明.md`）**：
  - **缺陷**：`build/qban_v1/_rebuild_release_zip.py` 只重写 `release/WhaleGirlQBan_v1.zip`，不更新 `release/WhaleGirlQBan_v1.zip.sha256`；当新版 `Q版说明.md` 或壳 exe 改变后，新 zip 的 SHA-256 与 sidecar 里的旧值不一致，用户按 `.sha256` 校验失败。v3.5.95 与 v3.5.96 两轮实际都靠手工重写 sidecar 才发布。
  - **实测（修复前旧脚本）**：先把 `Q版说明.md` 更新到 v3.5.97，运行旧 `_rebuild_release_zip.py` 后用 `_probe_release_sidecar_v3597.py` 检查：`actions/bug_release_sidecar_baseline_v3596.summary.txt` 记录 `ZIP_SHA256=26242d74...`、`SIDECAR_SHA256=b1a92d6a...`、`STALE=True FORMAT_OK=False PASS=False`。
  - **修复**：`_rebuild_release_zip.py` 增加 `hashlib`，在 `zipfile.ZipFile` 关闭后读取刚写出的 zip 字节计算 SHA-256，并按 `f"{digest}  {out.name}\n"` 写入 `release/WhaleGirlQBan_v1.zip.sha256`，同时打印 `sha256` 与 sidecar 字节数。未改壳/引擎/模型。
  - **修复后**：重新运行修复后的 `_rebuild_release_zip.py`，`actions/bug_release_sidecar_fixed_v3597.summary.txt` 记录 `ZIP_SHA256=26242d74d9018788525b58977c8cbd6832374a6680d944a8a8b579d8ec2e2ddf`、`SIDECAR_SHA256` 相同、`STALE=False FORMAT_OK=True PASS=True`；`actions/rebuild_zip_v3597.txt` 输出 zip 9,378,058 B、sidecar 87 B。
  - **新资产**：`WhaleGirlQBan_v1.zip` `9,378,058 B / 26242d74...`；sidecar `87 B` 由脚本自动生成；两份 `Q版说明.md` 同步为 `426,923 B / 9B7292FC4EDB0CAF9576351AAA9A6AC7D8ADA0BFC4DCC1B4433249FD8E691B0B`；`whale3d.exe`、`wg3d.dll`、模型与 v3.5.96 完全相同。
  - **边界**：本轮只修发布构建脚本与说明文档，不改产品代码与运行行为；脚本仍按固定文件清单和固定时间戳（2026-12-23 00:00:00）打包；只验证本机脚本与本次回下载资产，未模拟磁盘写满/权限拒绝等 sidecar 写入失败场景；未动 `surprised` 表现与代码签名。

## 相对 `v3.5.95-qban` 的变化

- **托盘双击第一下就切换可见性，设置窗打开前瞬时隐藏/闪现（只改壳 `hosts/win-shell/{shell_ui.h,shell_ui.cpp}`）**：
  - **缺陷**：v3.5.55 让托盘双击在 `WM_LBUTTONDBLCLK` 时恢复第一次 `WM_LBUTTONUP` 已翻转的可见性，但翻转本身仍发生在两次点击之间：可见态双击第一下抬起窗口立刻隐藏，隐藏态双击第一下抬起先闪出窗口再收回，用户能感知“闪一下”。
  - **实测（修复前 v3.5.95 壳 `DFE5015C...`）**：`_probe_tray_dbl_flicker_v3596.py` 投递 `kTrayMessage` 的 `WM_LBUTTONDOWN/UP/DBLCLK` 并读 `IsWindowVisible`；`actions/bug_tray_dbl_flicker_baseline_v3595.summary.txt` 记录可见态双击 `before=1 after_up=0 during=1 after_close=1`、隐藏态双击 `before=0 after_up=1 during=0 after_close=0`，`PASS=False`；日志出现 `Tray visibility: visible=0` → `Tray: double-click restored visibility`，证明中间存在一次可见性翻转。
  - **修复**：`shell_ui.h` 用 `trayClickPending_` 替代旧的 `trayClickToggled_`/`trayPreClickVisible_`/`trayPreClickAutoHidden_`；`shell_ui.cpp` 新增 `kTraySingleClickTimer=1`，`handleWindowMessage()` 处理 `WM_TIMER` 到期才执行单击显隐切换；`WM_LBUTTONUP` 只启动定时器并记 `Tray: single-click pending delay=... ms`；`WM_LBUTTONDBLCLK` `KillTimer` 后记 `Tray: double-click opens settings (single click cancelled)` 并打开设置；保留 `traySuppressNextUp_` 吞掉关闭设置后的尾随抬起。备份 `shell_ui.h.bak_v3596`、`shell_ui.cpp.bak_v3596`、`main.cpp.bak_v3596`；引擎 main commit `1d6b87c`（仅这两个文件，+33/-29 行）。
  - **修复后**：`actions/bug_tray_dbl_flicker_fixed_v3596.summary.txt`：可见态 `before=1 after_up=1 during=1 after_close=1`；单击 `early=1 late=0 late2=1`（延迟约 500 ms 才切换）；隐藏态 `before=0 after_up=0 during=0 after_close=0`，`PASS=True`。
  - **回归**：真实鼠标 `_probe_tray_dbl_fix.py` 的 hidden/visible/single 三组（`actions/reg_tray_dbl_hidden_v3596.txt`、`reg_tray_dbl_visible_v3596.txt`、`reg_tray_dbl_single_v3596.txt`）均符合预期：双击第一下抬起可见性不再变化，设置窗打开/关闭后保持原状态；单击仍能隐藏/显示；关闭设置后的下一次单击不再被吞（旧探针最后一次单击只等 0.5 s，v3.5.96 需把等待改为 0.8 s）。`actions/reg_v3596_tray_tip.txt`、`reg_v3596_kbd_combo.txt`、`reg_v3596_dnd_menu.txt` 全部 `RESULT PASS`。
  - **新二进制**：`whale3d.exe` `3,805,377 B / E13DBDF6331DA3F3723E5FC0C183EEEE1412E06C34C56FEA8F37EA5F41DB45B7`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`；两份 `Q版说明.md` 同步为 `424,289 B / 867BA857B00B051030DC57D079C81A600BD5B5BBF63020A51361DE2DB423E5E7`。
  - **边界**：单击托盘图标现在要等系统双击时间（当前约 500 ms）到期才切换显隐，这是与双击共用一个托盘按键的固有取舍；在该窗口内点第二次会按双击打开设置。只验 450×660 QBan、`FACE=open`、`CARE=0`、`DYNAMICS=0`；真实鼠标覆盖本机托盘 rect，未录屏测肉眼闪动、未验 150×220/多显示器/其它 DPI；未动 `surprised` 表现与代码签名。

## 相对 `v3.5.94-qban` 的变化

- **托盘 tooltip 不随 W/打盹等状态刷新，停在旧 clip/face（只改壳 `hosts/win-shell/{shell_ui.h,shell_ui.cpp}`）**：
  - **缺陷**：托盘悬停提示（NIF_TIP）只在托盘命令/设置应用/免打扰切换等少数路径调用 `ShellUi::updateTrayTip()`；主循环按 W 切 walk、打盹/唤醒、UDP 情绪等只每帧经 `ShellUi::setClipPref()` 更新 `clipPref_`，不刷新 tooltip；`updateTrayTip()` 原本还读 live `model_->clipName()/faceName()`，与托盘偏好勾选/设置状态行不一致。结果按 W 后模型已在 `walk`，真实托盘 tooltip 仍 `idle · open`，直到开启免打扰等别的托盘动作间接触发刷新。
  - **实测（修复前 v3.5.94 壳 `DAF8CED7...`）**：`_probe_tray_tip_stale_v3595.py` 启动 450×660 QBan（`FACE=open`、`CARE=0`、`DYNAMICS=0`），用 Windows UI Automation 读真实 `SystemTray.NormalButton` Name：`actions/bug_tray_tip_baseline_v3594.summary.txt` 记录 `INITIAL TIP '鲸鱼娘 · 桌面宠物 鲸鱼娘 · idle · open'`、按 W 后日志 `CLIP_NOW walk` 但 `AFTER_W TIP '... 鲸鱼娘 · idle · open'`；开免打扰后 `AFTER_DND_ON TIP '... whale · walk · open · 免打扰'` 才被间接触发刷新，`clip_stale=True dnd_stale=False refresh_ok=True PASS=False`。
  - **修复**：`shell_ui.h::setClipPref()` 改为空值/未变化直接返回，只有 `clip` 实际变化才更新 `clipPref_` 并调用 `updateTrayTip()`（避免每帧通知托盘）；`shell_ui.cpp::updateTrayTip()` 改用 `clipPref_`/`facePref_`，为空时回退 `model_->clipName()/faceName()` 并做 `idle`/`auto` null 兜底。备份 `shell_ui.h.bak_v3595`、`shell_ui.cpp.bak_v3595`、`main.cpp.bak_v3595`；引擎 main commit `1fb4fc0`（仅两个文件，+15/-3 行）。
  - **修复后**：`actions/bug_tray_tip_fixed_v3595.summary.txt`：`INITIAL TIP '... idle · open'` → 按 W `AFTER_W TIP '... walk · open'` → 开免打扰 `AFTER_DND_ON TIP '... walk · open · 免打扰'` → 强制 wander 刷新后不变，`clip_stale=False dnd_stale=False refresh_ok=True PASS=True`。
  - **回归**：`actions/reg_tray_tip_face_v3595.summary.txt`：初始 `idle · open` → 托盘 Face Smile `idle · smile` → 打盹（日志 `Nap: on ... face=blink`）期间 tooltip 保持 `idle · smile` → 唤醒（face 尾部 `smile`）后仍 `idle · smile`，`PASS=True`；`actions/reg_status_tray_v3595.txt`（设置窗状态行+托盘同步）、`actions/reg_kbd_combo_v3595.txt`（设置窗键盘/下拉 Enter 应用）、`actions/reg_dnd_menu_v3595.txt`（免打扰菜单文案与窗口可见）全部 `RESULT PASS`。
  - **新二进制**：`whale3d.exe` `3,804,294 B / DFE5015CDFA3FE79C9233CE9B4550B36CA818D459D2A914E7C3A5F77BDB35A42`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`；两份 `Q版说明.md` 同步为 `419,537 B / B32E0607797CC00870181DCFEC2D1C25F90FE950D23B648F9DE1780051D30FD4`。
  - **边界**：tooltip 现展示用户偏好而非瞬时 live 状态，因此打盹/临时 blink 或 UDP 临时情绪期间不会闪现临时 `blink/smile`（与托盘勾选/设置状态行一致，为有意取舍）；只读 UIA tooltip 文本、未做悬停截屏像素断言；只验 450×660 QBan、`FACE=open`、`CARE=0`、`DYNAMICS=0` 与 `PostMessage` 托盘命令，未验真实鼠标托盘点选、150×220、多显示器/其它 DPI；未动 `surprised` 表现与代码签名。

## 相对 `v3.5.93-qban` 的变化

- **发布包根快捷方式写死开发机绝对路径，解压到别处无法启动（只改发布包启动器与文档，不改壳/引擎/模型）**：
  - **缺陷**：`WhaleGirlQBan_v1.zip` 根目录的 `启动鲸鱼娘.lnk` 是从发布目录生成的 Windows 快捷方式，内部保存绝对路径 `F:\WhaleGirlPet\release\WhaleGirlQBan\3d\whale3d.exe`、绝对工作目录 `F:\WhaleGirlPet\release\WhaleGirlQBan\3d`，图标还指向旧 `WhaleGirlLoli` 目录。用户把 zip 解压到别的目录或别的电脑后双击该快捷方式，要么找不到目标，要么仍启动旧目录里的那一份，不是解压目录里的新副本。
  - **实测（修复前 v3.5.93 下载包解压到 `build/qban_v1/_release_dl_v3593_ex`）**：`_probe_shortcut_portable_v3594.py` 读取包内快捷方式，`actions/bug_launcher_portable_baseline_v3593.summary.txt` 记录 `LNK_TARGET F:\WhaleGirlPet\release\WhaleGirlQBan\3d\whale3d.exe`、`LNK_WD F:\WhaleGirlPet\release\WhaleGirlQBan\3d`、`LNK_ICON F:\WhaleGirlPet\release\WhaleGirlLoli\3d\whale3d.exe,0`、`LNK_INSIDE_PACKAGE False`、`LNK_LEGACY_ICON True`、`BAT_EXISTS False`、`PASS=False`。
  - **修复**：发布目录新增 60 字节 UTF-8 无 BOM 的 `启动鲸鱼娘.bat`（`cd /d "%~dp03d"` 设定工作目录，`start "" "%~dp03d\whale3d.exe"` 启动同目录 exe，不含任何绝对路径）；旧 `.lnk` 移出发布包并备份到 `build/qban_v1/backup_launcher_v3594/`；`_rebuild_release_zip.py` 改为打包 `.bat`；`Q版说明.md` 启动方式与内容清单同步改为 `.bat`；两份 `Q版说明.md` 同步为 `414,724 B / 840F89779E146A71F200C4CB531F34C15D65472D657F85206488F31C84C40F03`。
  - **修复后**：`actions/bug_launcher_portable_fixed_v3594.summary.txt`（发布目录）与 `actions/v3594_zip_launcher_package.summary.txt`（zip 解压目录）均为 `BAT_EXISTS True`、`BAT_CD_OK True`、`BAT_START_OK True`、`LNK_EXISTS False`、`GOOD_LAUNCHER True PASS=True`；`actions/v3594_local_launcher_launch.summary.txt` 把包复制到含空格与中文的独立目录 `build/qban_v1/_portable_test_v3594/解压 目录`，从 `C:\Windows` 经 `cmd /c 启动鲸鱼娘.bat` 启动，验证 `EXE_INSIDE_COPY True`、`CWD_OK True`、`LOG_MODEL_LOADED True`、`LOG_HIT_MASK True`、`WINDOW_VISIBLE True`、`PASS=True`。
  - **包内容**：只把 `启动鲸鱼娘.lnk` 替换为 `启动鲸鱼娘.bat` 并同步 `Q版说明.md`；`whale3d.exe`、`wg3d.dll`、Q版模型与 v3.5.93 完全相同（壳 `3,803,782 B / DAF8CED7051ECE049255617BADC4202F7021A0F0F30FCB10400C97C678616A61`；`wg3d.dll` `7AC4BC8B...`；模型 `B8D0FB5E...`）。
  - **边界**：本轮只改发布包启动器与文档，不改壳/引擎/模型与运行行为；便携启动实测覆盖同一台机器的独立目录（含空格与中文路径）和无关当前工作目录，未在第二台未装开发环境的电脑或其它系统代码页实机验证，未做真实鼠标双击批处理的桌面录屏；未动 `surprised` 表现与代码签名。

## 相对 `v3.5.92-qban` 的变化

- **已发布 v3.5.92 的 Q版说明仍写旧免打扰文案，与包内实际菜单不一致（只改文档，不改壳/引擎/模型）**：
  - **缺陷**：v3.5.92 只改了壳 `showTrayMenu()` 的菜单文案（`免打扰（隐藏桌宠）` → `免打扰（静默主动行为）`），但打包进 zip 的 `Q版说明.md` 中低打扰功能说明仍写“免打扰（隐藏桌宠）”并称“文案保留旧名以免用户找不到”；历史托盘真鼠标测试记录也只写旧菜单名，导致发布包说明与实际菜单不一致。
  - **实测（修复前 v3.5.92 下载包内 `Q版说明.md`）**：`_probe_doc_dnd_label_v3593.py` 读取下载包解压出的说明，`actions/bug_doc_dnd_baseline_v3592.summary.txt` 记录 `feature_ok=False mouse_ok=False PASS=False`；`actions/bug_dnd_menu_fixed_v3592.summary.txt` 证明实际菜单为 `免打扰（静默主动行为）`。
  - **修复**：功能段改为“托盘菜单可勾选『免打扰（静默主动行为）』”；历史真鼠标记录加注“以下为 v3.5.25 历史实测（当时菜单文案为旧名『免打扰（隐藏桌宠）』，现菜单文案已改为『免打扰（静默主动行为）』）”；两份 `Q版说明.md` 同步更新，新文件 `411,358 B / 095ECE4FB634EF3F5E207646C80E4A688B3AA34F2E413557C6F4AAD5A6219E42`。
  - **修复后**：`actions/bug_doc_dnd_fixed_v3593.summary.txt` `feature_ok=True mouse_ok=True PASS=True`。
  - **包内容**：只更新 `Q版说明.md`；`whale3d.exe`、`wg3d.dll`、Q版模型与 v3.5.92 完全相同（壳 `3,803,782 B / DAF8CED7051ECE049255617BADC4202F7021A0F0F30FCB10400C97C678616A61`；`wg3d.dll` `7AC4BC8B...`；模型 `B8D0FB5E...`）。
  - **边界**：本轮是文档与发布包一致性修复，不改变 DND 行为；未重跑真实鼠标右键托盘（历史实测仍标为 v3.5.25 证据），未改 `surprised` 表现与代码签名。

## 相对 `v3.5.91-qban` 的变化（v3.5.92 修复）

- **托盘“免打扰”菜单文案承诺隐藏桌宠，实际只静默主动行为（只改壳 `hosts/win-shell/shell_ui.cpp`）**：
  - **缺陷**：`showTrayMenu()` 的 `ID_TRAY_DND` 菜单项文案为“免打扰（隐藏桌宠）”，但低打扰规则与 `applyVisibility()` 只静默主动气泡/主动动作/非用户触发音频，不隐藏窗口；用户点下后桌宠仍可见，文案与行为矛盾。
  - **实测（修复前 v3.5.91 壳 `0F4C6972...`）**：`_probe_dnd_menu_label_v3592.py` 投递托盘回调 `kTrayMessage`+`WM_RBUTTONUP`，用 `FindWindow("#32768")`+`MN_GETHMENU` 读取真实弹出菜单；`actions/bug_dnd_menu_baseline_v3591.summary.txt` 记录 `DND_TEXT 免打扰（隐藏桌宠）`、`VISIBLE_AFTER_DND True`、`good_label=False PASS=False`。
  - **修复**：`showTrayMenu()` 文案改为 `L"免打扰（静默主动行为）"`，补注释说明隐藏只属于 `ID_TRAY_SHOW`/全屏自动让位；备份 `main.cpp.bak_v3592`、`shell_ui.cpp.bak_v3592`、`shell_ui.h.bak_v3592`；引擎 commit `9239d59`（+4/-1 行）。
  - **修复后**：`actions/bug_dnd_menu_fixed_v3592.summary.txt` `DND_TEXT 免打扰（静默主动行为）`、`VISIBLE_AFTER_DND True`、`good_label=True PASS=True`；DND 打开后窗口仍 `IsWindowVisible=True`、日志 `LowDisturb: dnd saved=1`。
  - **回归**：`actions/reg_v3592_keyboard.summary.txt`、`reg_v3592_status_tray.summary.txt`、`reg_v3592_stale_tray.summary.txt`、`reg_v3592_apply_emotion.summary.txt`、`reg_v3592_controls.summary.txt`、`reg_v3592_exit.summary.txt` 全部 `RESULT PASS`；`_probe_settings_keyboard_combo_v3592.py` 验证设置窗 Tab 到 Clip 下拉后方向键 Down 将 `CB_GETCURSEL` 从 `0` 改到 `1`、Enter 应用 `clip=walk ... ok=1 PASS=True`。
  - **新二进制**：`whale3d.exe` `3,803,782 B / DAF8CED7051ECE049255617BADC4202F7021A0F0F30FCB10400C97C678616A61`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：探针用 `PostMessage` 触发托盘回调并读取真实菜单 `HMENU`，未做真实鼠标右键托盘图标与勾选像素截图；DND 静默主动行为本身未改，沿用既有低打扰回归；只验 450×660、QBan 模型、初始 `open`、`WHALE3D_CARE=0`、自定义 `WHALE3D_DND_FILE`，未测 150×220、多显示器/其它 DPI；未动 `surprised` 表现与代码签名。

## 相对 `v3.5.90-qban` 的变化（v3.5.91 修复）

- **设置窗无法用键盘操作：Tab 不切焦点、Esc 不关闭、Enter 不应用（只改壳 `hosts/win-shell/shell_ui.cpp`）**：
  - **缺陷**：`showSettings()` 的模态循环只有 `TranslateMessage`/`DispatchMessageW`，没有 `IsDialogMessageW`；四个下拉框和“应用/关闭”按钮创建时缺 `WS_TABSTOP`（仅“过渡”输入框带），打开后初始焦点为 0，Tab 不动、Esc 不关、Enter 不应用。
  - **实测（修复前 v3.5.90 下载包 `whale3d.exe` `0A70BEF3...`）**：`_probe_settings_keyboard_v3591.py`（450×660、`open`、`WHALE3D_CARE=0`，用 `GetGUIThreadInfo` 读焦点控件 ID，向焦点控件发 Enter/Tab/Esc）`actions/bug_settings_keyboard_baseline_v3590.summary.txt`：`initial=0 enter_applied=False seq=[0,0,0,0,0,0,0,0] esc_closed=False PASS=False`。
  - **修复**：`createCombo()` 与“应用/关闭”按钮补 `WS_TABSTOP`；`showSettings()` 显示后 `SetFocus(IDC_SET_MODEL)`，模态循环里 `if (IsDialogMessageW(settings_, &msg)) continue;`；`handleSettingsMessage()` 把 `IDOK` 与 `IDC_SET_APPLY` 同样走 `applySettings(hwnd)`。备份 `main.cpp.bak_v3591`、`shell_ui.cpp.bak_v3591`、`shell_ui.h.bak_v3591`；引擎 commit `ccc145b`（+11/-4 行）。
  - **修复后**：`actions/bug_settings_keyboard_fixed_v3591.summary.txt` `initial=2007 enter_applied=True seq=[2001,2002,2003,2008,2004,2005,2007,2001] moved=True esc_closed=True PASS=True`。
  - **回归**：`actions/reg_v3591_status_tray.summary.txt`、`reg_v3591_status_nap.summary.txt`、`reg_v3591_stale_tray.summary.txt`、`reg_v3591_face_nap_change.summary.txt`、`reg_v3591_nap_clip.summary.txt`、`reg_v3591_apply_emotion.summary.txt`、`reg_v3591_settings_controls.summary.txt` 全部 `RESULT PASS`。
  - **新二进制**：`whale3d.exe` `3,803,782 B / 0F4C69720D20B027F6F1BECDE5CDA30576312355514663FA87004227956D359A`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：探针用 `PostMessage` 而非真实键盘硬件；未验证 Shift+Tab 反向循环、展开下拉后用方向键选值、Tab 到“过渡”输入框输入数值、`WM_GETDLGCODE` 自定义控件、多显示器/其它 DPI。

## 相对 `v3.5.89-qban` 的变化（v3.5.90 修复）

- **设置窗打开期间从托盘改选 Clip/Face，下拉刷新但顶部状态行不刷新（只改壳 `hosts/win-shell/shell_ui.cpp/.h`）**：
  - **缺陷**：v3.5.88 已让 `syncSettingsControls()` 同步设置窗 Clip/Face 下拉，但没有更新 `IDC_SET_STATUS` 状态行；模态期间主循环暂停，托盘 Face 选择还停在 `faceCmd` 待应用，状态行停留在旧值，与下拉矛盾。
  - **实测（修复前 v3.5.89 下载包 `whale3d.exe` `68C9CDF9...`）**：`_probe_settings_status_tray_v3590.py`（450×660、`open`、`WHALE3D_CARE=0`，打开设置窗后发托盘 `WM_COMMAND 1101` Walk 与 `1013` Smile）`actions/bug_settings_status_tray_baseline_v3589.summary.txt`：`combo0=0/1 shown0=('idle','open')`、`combo1=1/3 shown1=('idle','open')`、`PASS=False`。
  - **修复**：`shell_ui.cpp` 新增 `ShellUi::updateSettingsStatusLine()`，按保存偏好生成状态文本并 `SetWindowTextW(IDC_SET_STATUS)`；`buildSettingsControls()` 与 `syncSettingsControls()` 共用，偏好为空回退 live `clipName()/faceName()`。备份 `main.cpp.bak_v3590`、`shell_ui.cpp.bak_v3590`、`shell_ui.h.bak_v3590`；引擎 commit `5a8fb48`（+33/-20 行）。
  - **修复后**：`actions/bug_settings_status_tray_fixed_v3590.summary.txt` `combo0=0/1 shown0=('idle','open')`、`combo1=1/3 shown1=('walk','smile')`，状态行 `当前：鲸鱼娘 v1 · walk / smile / self`、`PASS=True`。
  - **回归**：`actions/reg_v3590_status_nap_exe.summary.txt`、`reg_v3590_stale_tray.summary.txt`、`reg_v3590_face_nap_change.summary.txt`、`reg_v3590_nap_clip.summary.txt`、`reg_v3590_apply_emotion.summary.txt`、`reg_v3590_settings_controls.summary.txt`、`reg_v3590_nap_clip_retoggle.summary.txt`、`reg_v3590_status_tray_exe.summary.txt` 全部 `RESULT PASS`。
  - **新二进制**：`whale3d.exe` `3,802,891 B / 0A70BEF376B1FB28B747DD6CA721A14522344D88A2EF0225EAA99CDDB8F22882`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验证 450×660、QBan 模型、初始 `open` 偏好、`WHALE3D_CARE=0`、设置窗打开期间经 `WM_COMMAND` 模拟托盘切 Walk/Smile 并读取下拉与状态行；未验证真实鼠标托盘右键菜单/勾选像素、模态期间改选模型/采样器/过渡值、躺睡状态行、150×220、多显示器/其它 DPI。

## 相对 `v3.5.88-qban` 的变化（v3.5.89 修复）

- **打盹中打开设置窗：下拉显示保存的 Walk/Open，但顶部状态行仍显示临时 idle / blink（只改壳 `hosts/win-shell/shell_ui.cpp`）**：
  - **缺陷**：v3.5.87/v3.5.88 已让睡眠设置窗 Clip/Face 下拉显示保存偏好，但 `showSettings()` 初始状态行仍读 `model_->clipName()` / `model_->faceName()`；睡眠期间模型临时压在 held idle + blink，同一窗口出现“下拉 Walk/Open、状态行 idle / blink”矛盾。
  - **实测（修复前 v3.5.88 下载包 `whale3d.exe` `89C39DD1...`）**：`actions/bug_settings_status_nap_baseline_v3588.summary.txt`（`_probe_settings_status_nap_v3589.py`，450×660、`open`、`WHALE3D_CARE=0`，按 W 切 walk 后打盹，读设置窗下拉与 `IDC_SET_STATUS=2006` 文本）`pre=walk nap=idle/blink combo=1/1 shown=('idle','blink')`、状态行 `当前：鲸鱼娘 v1 · idle / blink / self`、`PASS=False`。
  - **修复**：`shell_ui.cpp` 的 `buildSettingsControls()` 中，若 `napActive_` 或 `lieActive_` 为真且 `clipPref_`/`facePref_` 非空，初始状态行改用保存的 `clipPref_` / `facePref_`；清醒或偏好为空时回退显示 `model_->clipName()` / `model_->faceName()`。备份 `main.cpp.bak_v3589`、`shell_ui.cpp.bak_v3589`、`shell_ui.h.bak_v3589`，引擎 commit `032eaed`（+13/-2 行）。
  - **修复后**：`actions/bug_settings_status_nap_fixed_v3589.summary.txt` `combo=1/1`、状态行 `当前：鲸鱼娘 v1 · walk / open / self`、`shown=('walk','open')`、`PASS=True`。
  - **回归**：`actions/reg_v3589_settings_stale_tray.summary.txt`、`reg_v3589_nap_clip_settings.summary.txt`、`reg_v3589_face_nap_settings.summary.txt`、`reg_v3589_settings_apply_emotion.summary.txt`、`reg_v3589_settings_controls.summary.txt` 全部 `RESULT PASS`。
  - **新二进制**：`whale3d.exe` `3,803,327 B / 68C9CDF9644057E7B99F16678C755E87503BD9C3D4AA2E561E7D19DCFCE2F9B8`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、按 W 切 walk 后托盘坐姿打盹并读取初始状态行；未单独验证躺睡状态行、150×220、模态打开期间托盘点选后状态行即时刷新（主循环暂停）、清醒时 UDP 情绪/临时照顾表情下的状态行、多显示器/其它 DPI。

## 相对 `v3.5.87-qban` 的变化（v3.5.88 修复）

- **设置窗打开期间托盘点 Clip/Face，窗内下拉不刷新，点“应用”把新选择回滚（只改壳 `hosts/win-shell/{shell_ui.cpp,shell_ui.h}`）**：
  - **缺陷**：设置窗的 `showSettings()` 跑自己的模态消息循环，期间主帧循环暂停，但托盘命令仍经 `handleCommand` 同步执行。先打开设置窗（显示 idle / Open），再从托盘把 Clip 选成 Walk、Face 选成 Smile，窗内下拉仍是旧值；原样点“应用”时按旧下拉重新 `setClip("idle")` / `applyFaceModeWithBlinkHold(..., "open")`，并通过 `clipCmd`/`faceCmd` 写回偏好，回滚用户刚选的新值。
  - **实测（修复前 v3.5.87 下载包 `whale3d.exe` `DAC6BBB0...`）**：`actions/bug_settings_stale_tray_baseline_v3587.summary.txt`（`_probe_settings_stale_tray_v3588.py`，450×660、`open`、`WHALE3D_CARE=0`，先打开设置窗读 Clip=0/Face=1，再用 `WM_COMMAND 1101/1013` 切 Walk/Smile 后原样点“应用”）`stale_combo=0/1`、`Settings applied ... clip=idle face=open`、`after_apply=idle/open`、`PASS=False`。
  - **修复**：`shell_ui.h` 新增私有 `syncSettingsControls()`；`shell_ui.cpp` 在 `settings_` 存在时按 `clipPref_`/`facePref_`（Clip 空时回退 `model_->clipName()`）用 `CB_SETCURSEL` 刷新设置窗 Clip/Face 下拉；`notifyClipChoice` 更新 `clipPref_` 后调用，`handleCommand` 的 Auto/Open/Blink/Smile 四个托盘 Face 分支更新 `facePref_` 后调用。备份 `main.cpp.bak_v3588`、`shell_ui.cpp.bak_v3588`、`shell_ui.h.bak_v3588`，引擎 commit `4785bb8`。
  - **修复后**：`actions/bug_settings_stale_tray_fixed_v3588.summary.txt` 窗内下拉立即变为 `1/3`（Walk/Smile），原样点“应用”得到 `Settings applied ... clip=walk face=smile`，`after_apply=idle/smile`（自动基础 clip 回 idle、Face 保持 smile），`PASS=True`。
  - **回归**：`actions/reg_v3588_nap_clip_settings.summary.txt`、`reg_v3588_nap_clip_settings_change.summary.txt`、`reg_v3588_settings_apply_emotion.summary.txt`、`reg_v3588_face_nap_settings.summary.txt`、`reg_v3588_face_nap_settings_change.summary.txt`、`reg_v3588_nap_clip_retoggle.summary.txt`、`reg_v3588_settings_controls.summary.txt` 全部 `RESULT PASS`。
  - **新二进制**：`whale3d.exe` `3,802,815 B / 89C39DD157013E8DB1BCEB0F335A94464A622ACCE57BC8273E1CD9F006922069`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、设置窗模态打开期间用 `WM_COMMAND` 模拟托盘 Clip/Face 选择再点“应用”；托盘真实鼠标右键菜单与菜单勾选像素未单独断言；未测设置窗打开期间改选模型/采样器/过渡值、打盹中托盘改选后窗内下拉再应用、150×220、多显示器/其它 DPI。

## 相对 `v3.5.86-qban` 的变化（v3.5.87 修复）

- **打盹中打开设置窗：Clip 下拉显示临时 idle，点“应用”会取消暂存 Walk（只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`）**：
  - **缺陷**：打盹中若暂存了 Walk，模型实际 clip 被压成 idle、醒来由 `napRestoreClip` 恢复 Walk；但设置窗 Clip 下拉与托盘 Clip 勾选读 `model_->clipName()`，显示临时 idle。原样点“应用”会把 idle 当选择 `setClip("idle")` 并通过 `notifyClipChoice` 通知主循环，主循环按新规则清掉 `napRestoreClip`，醒来变成 Idle。
  - **实测（修复前 v3.5.86 下载包 `whale3d.exe` `98E71269...`）**：`actions/bug_nap_clip_settings_baseline_v3586.summary.txt`（`_probe_nap_clip_settings_v3587.py`，450×660、`open`、`WHALE3D_CARE=0`，按 W 切 walk 后打盹，打开设置窗读 `IDC_SET_CLIP=2001` 选中项并原样点“应用”再唤醒）`pre=walk nap=idle/blink clip_combo_index=0 wake=idle/open`、`PASS=False`；日志 `Settings applied: ... clip=idle ...`、`Clip: deferred while sleeping clip=idle`。
  - **修复**：`shell_ui.h` 新增 `setClipPref(clip)` 与 `clipPref_`；`main.cpp` 每帧在打盹/姿态更新后调用 `ui.setClipPref(napRestoreClip.empty() ? actualModelClip : napRestoreClip)`，`notifyClipChoice` 同步更新 `clipPref_`；`shell_ui.cpp` 托盘 Clip 勾选与设置窗 Clip 下拉初值改读 `clipPref_`，`applySettings` 新增 `applyClip = modelChanged || clipKey != clipPref_`，仅在实际改选或重载模型时调用 `setClip`/`notifyClipChoice`，成功状态与日志的 clip 字段改显示 `clipPref_`。备份 `main.cpp.bak_v3587`、`shell_ui.cpp.bak_v3587`、`shell_ui.h.bak_v3587`，引擎 commit `ac6fddf`。
  - **修复后**：`actions/bug_nap_clip_settings_fixed_v3587.summary.txt` `pre=walk nap=idle/blink clip_combo_index=1 wake=walk/open`、`PASS=True`；日志 `Settings applied: ... clip=walk ...`，无 `Clip: deferred while sleeping clip=idle`，唤醒 `Nap: base clip restored walk`。
  - **回归**：`actions/reg_nap_clip_settings_change_v3587.summary.txt` 打盹中从 Walk 改选 Idle → `wake=idle/open`，从 Idle 改选 Walk → 睡眠 `idle/blink`、`wake=walk/open`、`PASS=True`；`actions/reg_v3587_nap_clip_latest.summary.txt`、`reg_v3587_nap_clip_retoggle.summary.txt`、`reg_v3587_nap_from_walk.summary.txt`、`reg_v3587_nap_tray_clip.summary.txt`、`reg_v3587_settings_apply_emotion.summary.txt` 全部 `PASS=True`。
  - **新二进制**：`whale3d.exe` `3,801,207 B / DAC6BBB0617F3C235E701848B11B8999ECC619707AAD6BA0F491F7B7257AFF3D`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP` 与设置窗 Clip 下拉/应用（`CB_SETCURSEL` + `BM_CLICK` 模拟）；托盘勾选改读 `clipPref_` 但未单独做菜单勾选像素断言；未测 150×220、躺睡中打开设置窗、真实鼠标点下拉、非 walk 资产 clip、自动漫步、计时/点击/拖动/空投等其它唤醒原因、多显示器/其它 DPI。

## 相对 `v3.5.85-qban` 的变化（v3.5.86 修复）

- **打盹中改选 Clip：先 Walk 再 Idle，醒来仍恢复旧 Walk（只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`）**：
  - **缺陷**：v3.5.85 用 `napRestoreClip` 暂存打盹前的 walk，醒来恢复；但 `shell_ui.cpp` 的托盘/设置窗 Clip 直接 `model_->setClip()`，主循环只知道当前 clip 变成 walk 就重新压回 idle，不知道用户又选了 `idle`。打盹中先选 Walk、再选 Idle 时暂存 walk 一直未清，醒来仍恢复旧 walk；`holdNapBaseClip()` 开头 `if (!napRestoreClip.empty()) return;` 也会在暂存已存在时跳过再次压回。
  - **实测（修复前 v3.5.85 下载包 `whale3d.exe` `62DDC55D...`）**：`actions/bug_nap_clip_latest_baseline_v3585.summary.txt`（`_probe_nap_clip_latest_v3586.py`，450×660、`open`、`WHALE3D_CARE=0`，从 idle 打盹后依次 `WM_COMMAND 1101` Walk / `1100` Idle 再唤醒）`nap_clip=idle → after_walk=idle → after_idle=idle`，但 `wake_clip=walk`、`PASS=False`；日志 `Tray clip: walk`、`Nap: base clip hold walk -> idle (restore on wake)`、`Tray clip: idle` 后仍 `Nap: base clip restored walk`。
  - **修复**：`shell_ui.h` 新增 `setClipCmdFlag(std::atomic<int>*)`、`clipCmd_`、`notifyClipChoice(name)`；`shell_ui.cpp` 在托盘动态 Clip 子菜单、旧 `ID_TRAY_CLIP` 的 `nextClip()`、设置窗应用 Clip 三处成功后把所选 clip 下标 +1 写入 `clipCmd_`。`main.cpp` 新增 `std::atomic<int> clipCmd{0}`，在每帧 `trayNap` 前消费：`napping` 时选 `idle` 清空 `napRestoreClip` 并记 `Clip: deferred while sleeping clip=idle`，选 `walk` 记 `Clip: deferred while sleeping clip=walk`；`holdNapBaseClip()` 去掉暂存非空就 return 的早退，保证 Walk→Idle→Walk 最后一次选择生效。备份 `main.cpp.bak_v3586`、`shell_ui.cpp.bak_v3586`、`shell_ui.h.bak_v3586`，引擎 commit `7b51ef1`。
  - **修复后**：`actions/bug_nap_clip_latest_fixed_v3586.summary.txt` `nap=idle/blink after_walk=idle/blink after_idle=idle/blink wake=idle/open`、`PASS=True`；日志出现 `Clip: deferred while sleeping clip=walk` 与 `clip=idle`，唤醒后保持 `clip=idle face=open`、不再出现 `Nap: base clip restored walk`。
  - **回归**：`actions/reg_v3586_nap_from_walk.summary.txt` `walk_pre=walk nap_clip=idle wake_clip=walk`、`PASS=True`；`actions/reg_v3586_nap_tray_clip.summary.txt` `after_clip=idle wake_clip=walk`、`PASS=True`；`actions/reg_v3586_nap_lie.summary.txt` `sit=idle/blink → lie=idle/blink → wake=walk/open`、`PASS=True`；`actions/reg_v3586_key_sleep_w.summary.txt` 打盹中按 W 仍忽略、`PASS=True`；`actions/reg_nap_clip_retoggle_v3586.summary.txt` 打盹中 Walk→Idle→Walk 最终 `wake=walk/open`、`PASS=True`。
  - **新二进制**：`whale3d.exe` `3,800,695 B / 98E71269A9DA6D51A1A7D7C3B807E6ED7BD7A799754F2D8540FCBD835F8739E9`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP` 与托盘动态 Clip 子菜单（`1100`/`1101`）；设置窗应用 Clip 与旧 `ID_TRAY_CLIP` 的 `nextClip()` 已接 `notifyClipChoice` 但未单独做 E2E；未测 150×220、躺睡中连续改选 Clip、自动漫步、非 walk 资产 clip、计时/点击/拖动/空投等其它唤醒原因、多显示器/其它 DPI。行为约定：打盹中最后一次选 Idle 会取消此前暂存的 Walk，醒来保持 Idle；最后一次选 Walk 则醒来恢复 Walk。

## 相对 `v3.5.84-qban` 的变化（v3.5.85 修复）

- **打盹没有冻结 base clip（只改壳 `hosts/win-shell/main.cpp`）**：
  - **缺陷**：`walk` 是 base clip，打盹只叠加闭眼与腿/手臂关节姿态，不冻结 base clip。打盹前已按 W 切到 walk（`startNap`/`trayLie` 不清已有 clip），或打盹中从托盘 Clip 子菜单选 Walk（`shell_ui.cpp` 直接 `model_->setClip()`、不检查 `napping`），都会睡梦摆臂并把 `clip=walk` 残留到醒来后。
  - **实测（修复前 v3.5.84 下载包 `whale3d.exe` `BB051253...`）**：`actions/bug_nap_from_walk_baseline_v3584.summary.txt`（`_probe_nap_from_walk_v3585.py`，W 切 walk 后托盘打盹）`walk_pre=walk nap_clip=walk nap_face=blink wake_clip=walk`、`PASS=False`；`actions/bug_nap_tray_clip_baseline_v3584.summary.txt`（`_probe_nap_tray_clip_v3585.py`，坐姿打盹中 `WM_COMMAND 1101` 选 Walk）`nap_clip=idle → after_clip=walk`、`wake_clip=walk`、`PASS=False`；日志出现 `Tray clip: walk`、`fps ... clip=walk`；截帧 `actions/v3585_nap_clip_compare.png` 上排可见睡眠姿态下手臂/身体仍走 walk 动画。
  - **修复**：新增 `napRestoreClip`、`holdNapBaseClip()`、`restoreNapBaseClip()`。打盹入口（`trayNap`/`trayLie`）与打盹帧循环中检查 `model.clipName()=="walk"`，经 `animation.request("idle","nap",...)` 切回 idle 并暂存 walk（失败回退 `model.setClip("idle")`）；`endNap` 时经 `animation.request("walk","nap-restore",...)` 恢复（回退 `model.setClip("walk")`）；`trayswitch` 坐→躺不恢复，暂存保留到最终醒来。备份 `main.cpp.bak_v3585`，引擎 commit `d9b54c8`。
  - **修复后**：`actions/bug_nap_from_walk_fixed_v3585.summary.txt` `walk_pre=walk nap_clip=idle nap_face=blink wake_clip=walk wake_face=open`、`PASS=True`；`actions/bug_nap_tray_clip_fixed_v3585.summary.txt` `nap_clip=idle after_clip=idle after_face=blink wake_clip=walk wake_face=open`、`PASS=True`；日志出现 `Nap: base clip hold walk -> idle (restore on wake)` 与 `Nap: base clip restored walk`。
  - **回归**：`actions/reg_v3585_key_sleep_w.summary.txt` 打盹中按 W 仍忽略、`after_clip=idle wake_clip=idle`、`PASS=True`；`actions/reg_nap_lie_from_walk_v3585.summary.txt` `pre=walk → sit=idle/blink → lie=idle/blink → wake=walk/open`、`PASS=True`。
  - **新二进制**：`whale3d.exe` `3,799,550 B / 62DDC55D8CF797E0B4C74AD1DF174656ADB9097E0EA10DF364940E67D5B778EE`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP`/`ID_TRAY_LIE` 与 W/托盘 Clip 子菜单；未测 150×220、自动漫步开启、计时/点击/拖动/空投等其它唤醒原因、非 walk 资产 clip、多显示器/其它 DPI；行为约定为打盹中选 Walk 延迟到醒来生效，不丢弃该选择。

## 相对 `v3.5.83-qban` 的变化（v3.5.84 修复）

- **打盹中按调试 W 键切到 walk 并带进醒来后（只改壳 `hosts/win-shell/main.cpp`）**：
  - **缺陷**：`SDLK_W` 是调试 clip 切换键，直接把 `model.clipName()` 在 `idle`/`walk` 间切换，未检查 `napping`/`napPoseBlend`。打盹只压住睡眼与腿/手臂关节姿态，不冻结 base clip；打盹中按 W 会切到 `walk`，打盹结束或被托盘叫醒后 `clip=walk` 仍残留，变成原地走路。
  - **实测（修复前 v3.5.83 下载包 `whale3d.exe` `16C65EB7...`）**：`actions/bug_key_sleep_w_baseline_v3583.summary.txt`（`_probe_key_sleep_w_v3584.py`，450×660、`open`、`WHALE3D_CARE=0`，托盘 `ID_TRAY_NAP` 打盹后发 W）`nap_clip=idle → after_clip=walk`、`wake_clip=walk`、`PASS=False`；日志 `anim request: base=walk active=walk clip=walk`、`fps ... clip=walk`；截帧 `actions/v3584_key_sleep_w_compare.png` 上排可见打盹中右臂/上身姿态改变。
  - **修复**：`SDLK_W` 分支先判 `napping || napPoseBlend > 0.0f`，命中时记 `Anim: key W ignored (sleeping)` 或 `(waking)` 并保持原 clip；清醒分支保持原 `animation.request(...)` / `model.nextClip()` 逻辑。备份 `main.cpp.bak_v3584`，引擎 commit `913d3cf`。
  - **修复后**：`actions/bug_key_sleep_w_fixed_v3584.summary.txt` `nap_face=blink`、`after_face=blink`、`after_clip=idle`、`wake_clip=idle`，日志 `Anim: key W ignored (sleeping)`，`PASS=True`；截帧对比下排保持坐睡姿态。清醒回归 `actions/reg_key_awake_w_v3584.summary.txt` `base=idle → after1=walk → after2=idle`、`PASS=True`。
  - **新二进制**：`whale3d.exe` `3,796,419 B / BB051253344E4E7BBAD06B13E68403556E98458E915DAA4AB053003822547D60`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open` 偏好、默认照顾关闭、托盘坐姿打盹（`ID_TRAY_NAP`）与 W 键；未测 150×220、躺睡（`ID_TRAY_LIE`）、打盹中先 W 再 E/B 的组合、打盹前已处于 walk clip 的状态、其它 DPI/多显示器；睡眠截帧 diff 受呼吸/Zzz 相位影响（实测约 29.6–30.4，不可作阈值），判据以 `clip=` 日志与姿态截帧为准。

## 相对 `v3.5.82-qban` 的变化（v3.5.83 修复）

- **中文解压路径下 2D 卡面层不可用（只改壳 `hosts/win-shell/{main.cpp,sprite.cpp}`）**：
  - **缺陷**：壳用 `std::ifstream` 探测本地/父目录 `assets/2d_bridge/manifest.json`，`SpriteLayer::loadAtlas()` 也用 `std::ifstream` 读清单、`stbi_load(atlasPath.c_str())` 读 `atlas.png`。Windows 中文目录 UTF-8 路径下两者按 ANSI 代码页打开失败，`spriteBase` 停在 `3d/`，日志 `Sprite layer unavailable: manifest missing`，卡面层不可用。
  - **实测（修复前 v3.5.82 下载包）**：`actions/v3583_chinese_baseline.summary.txt`（把发布目录复制到 `build/qban_v1/中文路径测试_基线/`，`_probe_chinese_path_v3583.py`）`Sprite overlay init failed: manifest missing ...`、`Sprite layer unavailable: manifest missing ...`、`PASS=False`；截帧 `actions/v3583_chinese_baseline.png` 仅桌宠、无卡面。同一 exe 在纯英文路径 `Sprite layer: ready`。
  - **修复**：`main.cpp` 的两处清单探测改用 `SDL_IOFromFile`（UTF-8→宽路径）；`sprite.cpp` 的 `loadAtlas()` 改用 `SDL_LoadFile` 读清单与图集，再交 `stbi_load_from_memory` 解码。备份 `main.cpp.bak_v3583`、`sprite.cpp.bak_v3583`，引擎 commit `80e12e5`。
  - **修复后**：`actions/v3583_chinese_fixed.summary.txt` 日志 `Sprite layer: ready (overlay ...\3d\../assets/2d_bridge)`、`Sprite forced: expression/angry ttl=4000ms`、`PASS=True`；截帧 `actions/v3583_chinese_fixed.png` 可见右上角 `angry` 卡面。纯英文路径回归 `actions/v3583_ascii_reg.summary.txt` `Sprite layer: ready`、`Sprite forced: expression/angry`、`PASS=True`。
  - **新二进制**：`whale3d.exe` `3,796,419 B / 16C65EB78765C3BBCDAF3D283CF41BEB6F9EE493A197AD88B3841E6737B8FDEE`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、Windows 中文目录 `中文路径测试/` 与强制 `WHALE3D_CARD=expression/angry`；未测 150×220、非中文系统代码页、多级非 ASCII 路径、其它卡面 ID 或情绪自动触发卡面；日志路径仍按 UTF-8 打印；`WHALE3D_NO_SPRITE=1` 与无卡面正常启动路径未单列回归。

## 相对 `v3.5.81-qban` 的变化（v3.5.82 修复）

- **打盹中按调试 E/B 键把睡眼弄成睁眼（只改壳 `hosts/win-shell/main.cpp`）**：
  - **缺陷**：`SDLK_E` 无检查调用 `Model::toggleSmile()`，该函数清 `forcedFace` 并切到 `smile/open` 帧；打盹依赖 `applyFaceModeWithBlinkHold("blink")` 的 `forcedFace=1` 维持闭眼，按 E 后眼睛保持睁开直到醒来。`SDLK_B` 的 `triggerBlink()` 同样清 `forcedFace`，0.18 s blink 结束后到 0.22 s 恢复定时器之间有约 40 ms 睁眼窗口。
  - **实测（修复前 v3.5.81 下载包）**：`actions/bug_key_sleep_e_baseline_v3581.summary.txt`：托盘打盹 `nap_face=blink`，按 E 后 `after_face=smile`、`key_lines=['face: smile']`、`PASS=False`；截帧 `actions/v3582_key_sleep_compare.png` 第 2 张明显睁眼张嘴微笑。
  - **修复**：E 分支在 `napping` 下不调 `toggleSmile()`，改用 `applyFaceModeWithBlinkHold(&model,"blink")` 并记 `Face: key E ignored while sleeping`；B 分支在 `triggerBlink()` 后若 `napping` 立即再次 `applyFaceModeWithBlinkHold(&model,"blink")`、取消延时恢复并记 `Face: key B kept sleeping blink`。清醒分支行为不变。备份 `main.cpp.bak_v3582`，引擎 commit `38dad6e`。
  - **修复后**：`actions/bug_key_sleep_e_fixed_v3582.summary.txt` `after_face=blink`、`PASS=True`；`actions/bug_key_sleep_b_fixed_v3582.summary.txt` `after_face=blink`、`PASS=True`；截帧对比第 3/4 张均保持闭眼。清醒回归：`reg_key_face_tracking_v3582_E.summary.txt` PASS、`reg_key_face_tracking_v3582_B.summary.txt` PASS、`reg_key_b_emotion_v3582.summary.txt` 五 case 全 PASS。
  - **新二进制**：`whale3d.exe` `3,796,916 B / 40504B9C6B544AA34676E36DB34326EE1E645A98BEC9CD2A5497C802E2EE4DE1`；`wg3d.dll` 未变 `7AC4BC8B...`；模型未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open` 偏好、默认照顾关闭、坐姿打盹下 E/B；未测 150×220、躺睡、其它 DPI/多显示器、打盹中 E 后醒来的完整回归；脸部单帧像素差受呼吸/姿态相位影响（实测 32–49 不可作阈值），判据以 `face:` 日志与截帧观感为准；`surprised` 视觉强度弱仍为后续打磨项。

## 相对 `v3.5.80-qban` 的变化（v3.5.81 修复）

- **调试 B 键在活跃情绪下不眨眼且不恢复基础表情（引擎 `src/model.cpp` + 壳 `hosts/win-shell/main.cpp`）**：
  - **缺陷**：`Model::triggerBlink()` 原先只把 `forcedFace = -1` 并写 0.18 s blink 帧，没有清 `emotionActive/emotionCurrent/emotionIntensity/emotionFrame`、`negativeFace*`、`morphSorrow/Angry/Joy/Surprise*`。`sad/angry@0.90` 下 `faceName()` 先看负向层，按 B 日志仍是 `face: sad/angry`，负向贴图盖住 blink；`happy@0.90` 下 blink 结束后 `emotionActive && emotionFrame==2` 又占回笑脸；同时 `forcedFace=-1` 后没有恢复基础表情，`Smile` 偏好会掉成 auto/open。
  - **实测（修复前 v3.5.80 下载包）**：`actions/bug_key_b_emotion_baseline_v3580_open.summary.txt`（450×660、`open`）：base `face: blink` 但无 `Face: restored`；sad `face: sad` / after `sad`；angry `face: angry` / after `angry`；happy `face: blink` 但 after `smile`；surprised after open；5 case 全 `PASS=False`、`RESULT FAIL`。
  - **修复**：`triggerBlink()` 像 `toggleSmile()` 一样清情绪/负向层/4 个 morph 的 target 与 current，再设置 blink 帧；壳 B 键新增 `blinkRestoreAtMs = SDL_GetTicks() + 220`，到时恢复 `careFace` 或 `ui.facePref()`，日志 `Face: restored <face> after blink (pref=<pref>)`；若仍 `napping` 则重新按住 `blink`，新 UDP 情绪到达时不覆盖。备份 `src/model.cpp.bak_v3581`、`build/v168-clean/src/model.cpp.bak_v3581`、`hosts/win-shell/main.cpp.bak_v3581`；引擎 commit `c62f781`。
  - **修复后**：`actions/bug_key_b_emotion_fixed_v3581_open.summary.txt` base/sad/angry/happy/surprised 五 case 全 `face: blink` + `Face: restored open after blink` + `after=open`，`PASS=True`；`actions/bug_key_b_emotion_fixed_v3581_smile.summary.txt` 五 case 全 `Face: restored smile after blink` + `after=smile`，`PASS=True`。回归：`reg_key_face_tracking_v3581_E.summary.txt` PASS、`reg_key_face_tracking_v3581_B.summary.txt` PASS、`reg_emotion_release_face_v3581.summary.txt` PASS。
  - **新二进制**：`wg3d.dll` `4,071,668 B / 7AC4BC8B26CB2CC7F7B63AD6BD355A1DDABB89BFB8958EB6E276DC5C4A269E2D`（旧 `8A9C...` 备份在 `actions/wg3d_v3580_backup.dll`）；`whale3d.exe` `3,796,404 B / 8FD13DC6C74B61382891CE4BE9DEC6D6B9151741040EACEE01F609A1D316ACD1`；模型 `whale_girl_qban.wgm` 未变 `B8D0FB5E...`。
  - **边界**：只验 450×660、QBan 模型、`open/smile` 偏好与 `sad/angry/happy/surprised@0.90` 手动 UDP 包（160 ms attack / 420 ms release）；未测 150×220、其它 DPI/多显示器、`Blink` 偏好、打盹中按 B 单列截图探针；`surprised` 视觉强度弱仍为后续打磨项。

## 相对 `v3.5.79-qban` 的变化（v3.5.80 修复）

- **情绪切换残留 smile：happy 后切 sad/surprised 旧脸不释放（只改引擎 `src/model.cpp` 一行，4 增 1 删，commit `441adce`；`hosts/win-shell/*`、模型、`pet_care.h`、`face_mode.h` 未变）**：
  - **缺陷**：`Model::applyEmotion()` 对任何情绪都执行 `impl_->emotionIntensity = target`。正向情绪 `happy@0.90` 把 `emotionCurrent` 推到 0.90 后，再切 `surprised@0.90`，旧逻辑因 `emotionCurrent > 0.001f` 继续保留 `emotionFrame = 2; emotionActive = true`，但释放目标是新情绪的 0.90，旧 smile 叠加层永不衰减；`surprised` 没有负向贴图，日志 `fps ... face=smile` 一直残留（直接 `surprised` 为 `face=open`）；切 `sad@0.90` 时 `faceName()` 被负向层优先显示成 `sad`，但底层 smile 仍以 0.90 混在负向贴图下面。修复前 v3.5.79 `wg3d.dll` `9563EC14...`：`actions/bug_emotion_switch_baseline.summary.txt` `direct_sad vs sad_after_happy mean=11.568 n=2921`、`direct_surprised vs surprised_after_happy mean=14.326 n=3654`（呼吸噪声 `base vs released mean=8.222 n=2227`）；`actions/bug_emotion_switch_face_baseline_v3579.summary.txt` `FACES_LAST8 ['open', 'open', 'open', 'smile', 'smile', 'smile', 'blink', 'smile']`、`last_face=smile PASS=False`、`RESULT FAIL`。
  - **修复**：`impl_->emotionIntensity = positive ? target : 0.0f;`。非正向命令把旧 smile 的释放目标设为 0，由现有 `updateEmotion()` 按新包 `releaseMs`（探针 300 ms）衰减到 0 并清除 `emotionActive/emotionFrame`；`negativeFaceTarget` 与 `morphSorrow/Angry/Joy/SurpriseTarget` 的独立目标不变。备份 `src/model.cpp.bak_v3580` 与 `build/v168-clean/src/model.cpp.bak_v3580`；同步修改 0.168.0 构建快照并用 ninja 重编。
  - **修复后**：`actions/bug_emotion_switch_face_fixed_v3580.summary.txt` 同一 `happy@0.90` → `surprised@0.90` 探针 `FACES_LAST8 ['open', 'open', 'open', 'smile', 'smile', 'smile', 'open', 'open']`、`last_face=open PASS=True`、`RESULT PASS`（应用瞬间 300 ms 释放窗口内仍可短暂看到旧 `face=smile`，稳定后转 `open`）。截帧 `actions/bug_emotion_switch_face_fixed_v3580_face_zoom.png`：`04_sad_after_happy` 与 `01_direct_sad` 同为负向半闭眼/O 嘴，`06_surprised_after_happy` 与 `05_direct_surprised` 同为睁大眼/O 嘴。1.3s 短等待版 `bug_emotion_switch_fixed_v3580_1p3s.summary.txt` 拍到释放过渡帧，不作为失败判据。
  - **回归**：`actions/reg_emotion_release_face_v3580.summary.txt` 基础 `Smile` 下 `happy@0.90` → `neutral@0` 仍恢复 `smile`、`PASS=True`；`actions/reg_settings_apply_emotion_v3580.summary.txt` 设置窗直点“应用”仍 `kept_emotion=True no_manual_face=True release_ok=True no_reload=True PASS=True`；`actions/reg_emotion_four_udp_v3580.summary.txt` 四表情包 `ignored_count 0`，neutral 对 happy/sad/surprised 均有可辨像素差（mean 2.02–3.42）。
  - **成品**：`wg3d.dll` `4,071,668 B / 8A9C71E3F47C2B3DF6340D9B5D71C46284FBEF1813128B934C330F72E4919E02`（0.168.0，本版更新；旧 `4,071,156 B / 9563EC14...` 备份于 `actions/wg3d_v3579_backup.dll`）；壳未变 `3,796,916 B / 370EF721...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
  - **边界**：只验证 450×660、`WHALE3D_FACE=open`、QBan 模型、UDP `happy@0.90` → `sad@0.90` / `surprised@0.90`（attack 100 ms / release 300 ms）与三类既有回归；单帧像素差受呼吸/姿态相位影响，本轮以 `fps face` 日志与截帧观感为判据，不把单帧像素阈值当硬门禁；未测 150×220、其它 DPI/多显示器、双形态、连续快速切换、其它正向→负向组合；`surprised` 视觉强度偏弱仍是后续表现打磨项。
- **说明同步**：`Q版说明.md` 顶部引擎 DLL SHA、新增 v3.5.80 小节与已知限制条目；压缩包 9,354,847 字节。
- 继续沿用 `v3.5.79-qban` 的设置窗应用修复、`v3.5.78-qban` 的惊讶别名 startle、`v3.5.77-qban` 的调试键 E/B 清理、`v3.5.76-qban` 的非零中性情绪恢复、`v3.5.75-qban` 的惊讶入睡清理、`v3.5.74-qban` 的手动表情清理、`v3.5.73-qban` 的零强度情绪包恢复、`v3.5.72-qban` 的 surprised 释放恢复、`v3.5.71-qban` 的负向 sad/angry 释放恢复、`v3.5.70-qban` 的临时表情入口保留活跃情绪、`v3.5.69-qban` 的照顾到期保留活跃情绪、`v3.5.68-qban` 的清醒情绪归零恢复、`v3.5.67-qban` 的 `facePref()` 快照修复、`v3.5.66-qban` 的睡眠 UDP 情绪整包忽略、`v3.5.65-qban` 的空投下坠点击 busy 守卫、`v3.5.64-qban` 的 `WHALE3D_WAVE=0` 唤醒待播放视觉修复、`v3.5.63-qban` 的漫步越界走回修复、`v3.5.62-qban` 的空投顶部边界修复、`v3.5.61-qban` 的 `WHALE3D_MULTI_INSTANCE=0` 单实例修复、`v3.5.60-qban` 的 `facePref_` 基础表情偏好显示修复、`v3.5.59-qban` 的 `WHALE3D_CARE=0` 关闭边界修复、`v3.5.58-qban` 的全屏自动隐藏×托盘右键菜单边界修复、`v3.5.57-qban` 的照顾/环境临时表情期间改选表情同步 `careRestoreFace` 修复、`v3.5.56-qban` 的睡眠表情选择暂存/醒来恢复修复、`v3.5.55-qban` 的托盘双击可见性边界修复、`v3.5.54-qban` 的转圈/跳跃×非头部身体点击粒子边界修复、`v3.5.53-qban` 的启动自动问好×照顾临时表情/已播放挥手边界修复、`v3.5.52-qban` 的转圈/跳跃×照顾动作边界修复、`v3.5.51-qban` 的睡眠中/唤醒缓出内身体点击×唤醒缓出边界修复、`v3.5.50-qban` 的睡眠中成功照顾×唤醒缓出边界修复、`v3.5.49-qban` 的睡眠中头部点击×唤醒缓出边界修复、`v3.5.48-qban` 的睡眠中托盘问候×唤醒缓出边界修复、`v3.5.47-qban` 的注视压制×环境侧看残留边界修复、`v3.5.46-qban` 的睡前环境侧看残留边界修复、`v3.5.45-qban` 的打盹/躺睡×已播放挥手边界修复、`v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的摸头×主动作/唤醒缓出守卫、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。
## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`happy@0.90` → `sad@0.90`/`surprised@0.90` 稳定后 `face=open`、截帧与直接 `sad`/`surprised` 一致（`bug_emotion_switch_face_fixed_v3580`），基础 `Smile` 释放恢复、设置窗直点应用与四表情包回归通过（`reg_emotion_release_face_v3580`、`reg_settings_apply_emotion_v3580`、`reg_emotion_four_udp_v3580`）；设置窗未改模型/表情直点“应用”不再原地重载或清掉活跃 `happy@0.90`，显式改 Blink 与切到 `chibi_v47` 仍生效，打盹中应用醒来仍恢复 Open，8 场景 E2E `EXIT=0`（`bug_settings_apply_emotion_fixed_v3579`、`reg_settings_controls_v3579`、`reg_face_nap_settings_v3579`、`release_e2e_v3579`）；`surprised`/`shock`/`shocked`/`Surprised` 四种输入均触发 `Emotion startle:`，`happy` 对照不触发，12 项核心回归通过（`bug_alias_fixed_*_v3578`、`reg_*_v3578`）；基础 `Open` 下 `surprised` 0.90 活跃中按 E、基础 `Smile` 下按 B，喂食照顾入口/到期均不再 `kept active emotion` 且回到基础表情（`bug_key_e_tracking_fixed_v3577`、`bug_key_b_smile_tracking_fixed_v3577`）；`_release_e2e.py` 8 场景全部跑完；基础 `Smile`/`Blink`/`Open` 下发 `neutral` 0.50（及 `calm` 0.70、`idle` 0.30）均保持/恢复基础表情，先 `happy` 0.90 再 `neutral` 0.50 也按时恢复 Blink；惊讶活跃中 Nap/Lie 入睡→手动唤醒后喂食窗口内显示 smile 并按时回 Open、`neutral@0` 后对照正常；托盘选表情在惊讶情绪中不再残留活跃标记；基础 Smile 下 neutral@0、happy@0、surprised@0 均保持/恢复 smile；基础 Smile/Blink 下发 surprised 0.90 再 neutral 0.0 均恢复对应基础表情；基础 Smile 下发 sad/angry 0.90 再 neutral 0.0 均恢复 smile；先 happy 0.95 再喂食跨过 2.4 s 窗口仍保持 smile、发 neutral 0.0 后回落 Auto open；v3.5.69 照顾到期、v3.5.68 清醒归零恢复所选 `Smile`/`Blink`（Auto 对照正常）、照顾窗口同伴、v3.5.67 打盹/喂食恢复与 v3.5.66 睡眠情绪忽略均通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`370EF7218664FA8F8CEE89B625B7BF5628DA8CF81AD900ACC8AC26BE77025C02`（3,796,916 字节，本版未变）
- `wg3d.dll` SHA-256：`8A9C71E3F47C2B3DF6340D9B5D71C46284FBEF1813128B934C330F72E4919E02`（4,071,668 字节，0.168.0，本版更新）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 中文路径已支持（v3.5.83）：2D 卡面层清单/图集改用 SDL UTF-8→宽字符读取，实测中文目录下 `Sprite layer: ready` 且 `expression/angry` 卡面可见；仍建议纯英文/数字路径以降低第三方工具与旧版备份误判风险。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；v3.5.45 起在挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，打盹/躺睡照常立即开始；v3.5.46 起 `endNap` 醒来时清零睡前 `Ambient: glance` 写入的 `ambientLookUntil`，短打盹后叫醒不再在缓出结束瞬间沿旧方向以满权重（0.55）侧看，醒来后的新环境 glance 与鼠标注视照常生效；v3.5.47 起把 `ambientLookUntil` 清零推广到每帧守卫（`napping || napPoseBlend > 0.0f || dragging || quietNow`），免打扰/全屏/输入区 typing/拖拽解除后也不再沿旧 glance 方向以满权重 0.55 侧看，未被中断的正常环境侧看仍按 2.3 秒窗口生效；v3.5.48 起睡眠中点托盘「打个招呼」先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Greet: deferred (waking)` → `Wave: triggered by tray greet (deferred)`），缓出期间若开始拖拽记 `Greet: cancelled (busy)` 不补发；v3.5.49 起睡眠中点击头部先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Pat: deferred (waking)` → `Wave: triggered by head pat (deferred)`），摸头数值仍在点击当下结算，缓出期间若开始拖拽记 `Pat: cancelled (busy)` 不补发；v3.5.50 起睡眠中成功喂食/清洁/玩耍/工作先醒来，数值/金币/存档/面板即时结算，粒子、冲量、表情与玩耍挥手等 0.28 s 姿态缓出结束后再播放（`Care: deferred (waking)` → `Care: visuals resumed`），缓出期间若开始拖拽记 `Care: cancelled (busy)` 不补发；v3.5.51 起睡眠中或唤醒缓出窗口内点非头部身体，5 颗 Circle 粒子等 0.28 s 姿态缓出结束后再冒（`Tap: deferred (waking)` → `Tap: visuals resumed`），缓出期间若开始拖拽记 `Tap: cancelled (busy)` 不补发；v3.5.52 起转圈或跳跃进行中点喂食/清洁/玩耍/工作统一记 `Care: ignored (busy)`，不扣金币/冷却、不写照顾存档、不冒粒子/改表情/挥手，动作结束后再点正常执行；v3.5.53 起启动约 4 秒自动问好撞上 `careFace` 窗口记 `Wave: greeting skipped (care)`、撞上 `waveUntil` 挥手包络记 `Wave: greeting skipped (waving)`，取消本次问好、不重置挥手计时、不重复冒爱心；v3.5.54 起转圈或跳跃进行中点非头部身体只记 `Tap: ignored (busy)`，不再额外冒 5 颗 Circle 粒子，动作结束后再点正常执行；v3.5.55 起托盘双击在 `WM_LBUTTONDBLCLK` 恢复首次单击前的可见性并吞掉尾随抬起事件，设置窗期间与关闭后保持原隐藏/可见状态（第一次抬起至第二次按下之间仍有双击间隔内瞬时闪动）；v3.5.56 起打盹中从托盘「表情」选 Auto/Open/Blink/Smile 不再切掉闭眼 morph，更新醒来要恢复的基础表情并记 `Face: deferred while sleeping face=...`，醒来后按最新选择恢复（选 Blink 也不再退回旧 `open`）；v3.5.57 起清醒时照顾/环境小开心临时表情（`careFace`）窗口内改选 Blink/Open/Smile 会同步 `careRestoreFace`，到期后恢复用户最新选择，不再按旧基础表情覆盖（环境 perk 与照顾共用同一路径，但直接实测用的是喂食触发）；v3.5.58 起全屏自动隐藏期间右键托盘菜单不再把桌宠自身进程顶成前台清掉 `fullscreen` 或把窗口弹出，菜单关闭后前台还给原窗口，全屏应用退出/最小化后自动恢复显示（全屏右键路径用 1920×1080 无边框置顶 Tk 窗口模拟，未覆盖独占全屏游戏或多显示器混合 DPI）；v3.5.59 起 `WHALE3D_CARE=0` 时托盘隐藏「照顾她」子菜单与照顾状态、忽略全部照顾命令、不读不写 `WHALE3D_CARE_FILE`、不扣数值/不切表情/不冒粒子（默认照顾路径不变）；v3.5.60 起托盘「表情」勾选与设置窗表情下拉改读用户基础选择 `facePref_`，打盹闭眼或照顾临时表情期间不再把临时 `blink`/`smile` 显示成当前选择，打盹中直接点「应用」也不会把基础表情静默改成 Blink、醒来仍恢复原选择（托盘二级菜单勾选未单独做像素断言）；v3.5.61 起 `WHALE3D_MULTI_INSTANCE` 全部按 `atoi==1` 解释，`=0`/非 1 时第二次窗口化启动会静默退出（只验证 0/1，`true`/非数字视为非 1）；v3.5.62 起空投起点取 `min(usable.y - wh - 8, targetY)`，窗口拖到工作区顶部以上时不再先向下闪一帧再弹回，落点高于常规起落线时原地落地（`0 px`，未测 150×220/多显示器/其它 DPI）；v3.5.63 起漫步开启时若窗口已在工作区左/右边界外，按 `speed*dt` 逐帧走回屏内并在进入后正常反弹，不再一帧瞬移到边缘（仅验证 450×660、x=-250 与 x=1600）；v3.5.64 起 `WHALE3D_WAVE=0` 下睡眠唤醒后的摸头爱心、照顾视觉与身体点击 Circle 仍按 0.28 s 姿态缓出结束后恢复，不再被 `waveOn` 块永久吞掉（默认 `waveOn=1` 与托盘问候/启动问好语义不变）；v3.5.65 起空投下坠途中点头部/身体不再触发摸头反馈/数值、挥手 IK、身体 Circle 或 `pick`，统一记 `Pat/Tap: ignored (busy)`，左键按下仍取消空投并接在手里；v3.5.66 起打盹/躺睡中收到 UDP 情绪包整包忽略并记 `Emotion ignored (sleeping)`，不再顶开睡眼或触发 `surprised` 冲量，醒来后新包恢复生效；v3.5.67 起打盹/躺睡与照顾/环境临时表情恢复基础表情改读 `ShellUi::facePref()`，UDP happy 后打盹醒来仍恢复所选 `Smile`/`Blink`、喂食临时笑脸到期仍恢复 `Smile`；v3.5.68 起清醒 UDP 情绪以 `neutral` intensity 0.0 收束到 0 时壳重套 `ui.facePref()`（照顾窗口内优先保持 `careFace`），不再停在 Auto 的睁眼/自动眨眼；v3.5.69 起照顾/环境临时表情 1.6–2.4 s 窗口到期时若 UDP 情绪仍生效（`emotionIntensity > 0.001`）则跳过基础表情写回，保留情绪并记 `Face: care expiry kept active emotion ...`；v3.5.70 起 UDP 情绪已生效时再触发喂食/玩耍/环境 perk 也不再经 `Model::setFace()` 清掉情绪，记 `Face: care entry kept active emotion ...`，待情绪收束后再恢复基础表情；v3.5.71 起壳用 `emotionFaceActive()` 同时覆盖正向 `emotionIntensity` 与负向 `sad`/`angry` 叠加层，负向情绪释放回 `neutral` 后也恢复 `ui.facePref()`；v3.5.72 起 `emotionFaceActive()` 增查 `Model::emotionName()` 为 `surprised`/`surprise`/`shock`/`shocked`，`surprised` 释放回 `neutral` 后也恢复 `ui.facePref()`（按命令名在 neutral 到达时恢复，惊讶 morph 仍 420 ms 淡出）；v3.5.73 起壳记录最后已应用 UDP 情绪包强度（`surprised` 活跃还要求 > 0.001），零强度包把 `faceMode()` 清成 `auto` 时同帧重套 `facePref()`/`careFace`，`neutral@0`/`happy@0`/`surprised@0` 不再清掉基础 `Smile`；v3.5.74 起 `faceCmd` 手动选表情时同步清 `lastEmotionCommandIntensity`/`lastEmotionActive`，修复惊讶情绪中手动选表情后 `emotionFaceActive()` 幽灵为真导致照顾入口/到期被跳过；v3.5.75 起 `trayNap`/`trayLie` 入睡强制闭眼前也清这两个标记，修复惊讶活跃中入睡、醒后照顾入口/到期仍被跳过；v3.5.76 起 `neutral`/`calm`/`idle` 的应用强度规范为 0 且恢复标记覆盖任意强度中性包，修复 `neutral@0.5` 等把基础 `Smile`/`Blink`/`Open` 永久清成 Auto 及正向残留卡在 smile；v3.5.77 起 `SDLK_E`/`SDLK_B` 改表情后也同步清 `lastEmotionCommandIntensity`/`lastEmotionActive`，修复惊讶活跃中按 E/B 后照顾入口/到期仍被跳过；v3.5.78 起 Q版 startle 按小写化 `emoLower` 覆盖 `surprised`/`surprise`/`shock`/`shocked`，修复别名/大写被应用却不触发 squash 冲量；本轮只验 startle 日志与冲量数值、未抓帧，未改表情权重，仅验证 450×660（未复测 150×220），不改情绪期间表情优先级；v3.5.79 起设置窗只有模型或表情选择变化才重设表情/写 `faceCmd`，修复未改设置点“应用”仍原地重载同一模型并清掉活跃情绪的缺陷；v3.5.80 起非正向情绪不再把 `emotionIntensity` 钉成自身强度，`happy` 后切 `sad`/`surprised` 的旧 smile 叠加层按新包 `releaseMs` 释放，稳定后 `surprised` 为 `face=open`；仅验证 450×660（未复测 150×220），模态设置窗打开期间仍阻塞主循环；v3.5.81 起调试 B 键的 `triggerBlink()` 清除全部情绪/负向层/morph 状态，壳 220 ms 后恢复 `careFace` 或 `ui.facePref()`，修复 sad/angry 下 B 键不眨眼、happy 下旧笑脸弹回与 Smile 偏好丢失；仅验证 450×660、`open/smile` 偏好与 `sad/angry/happy/surprised@0.90` 五 case，未测 150×220、其它 DPI/多显示器、`Blink` 偏好与打盹中按 B 单列截图探针，`surprised` 视觉强度弱仍为后续打磨项；v3.5.82 起打盹中按 E 忽略 `toggleSmile` 并重按 `blink`、按 B 立即重按 `blink`；仅验 450×660、QBan 模型、`open` 偏好、坐姿打盹下 E/B，未测 150×220、躺睡、其它 DPI/多显示器与打盹中 E 后醒来完整回归，`surprised` 视觉强度弱仍为后续打磨项；v3.5.83 起 2D 卡面层清单探测与图集读取改走 SDL UTF-8→宽字符（`SDL_IOFromFile`/`SDL_LoadFile` + `stbi_load_from_memory`），修复中文解压路径下 `Sprite layer unavailable: manifest missing`；只验 450×660、QBan 模型、中文目录 `中文路径测试/` 与强制 `expression/angry` 卡面，未测 150×220、非中文系统代码页、多级非 ASCII 路径、其它卡面 ID 与情绪自动触发卡面；v3.5.84 起 `SDLK_W` 在 `napping || napPoseBlend > 0.0f` 时记 `Anim: key W ignored (sleeping/waking)` 并保持当前 clip，修复打盹中按 W 切到 walk 及醒来后残留原地走路；清醒 W 切换 walk/idle 回归通过；只验 450×660、QBan 模型、`open` 偏好、托盘坐姿打盹，未测 150×220、躺睡、打盹前已 walk、与 E/B 组合及多显示器；v3.5.85 起打盹时若 base clip 为 walk 会经 `animation.request("idle", "nap", ...)` 暂存并切回 idle，醒来经 `animation.request("walk", "nap-restore", ...)` 恢复 walk；打盹帧循环也会兜住托盘 Clip 菜单直接 `setClip()` 的路径，坐→躺 `trayswitch` 不提前恢复；验证打盹前 walk、打盹中托盘选 Walk、打盹中 W 回归与坐→躺切换 4 条探针，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`，未测 150×220、自动漫步、其它唤醒原因、非 walk 资产 clip 与多显示器；v3.5.86 起壳通过 `clipCmd` 同步托盘/设置窗最新 Clip 选择：打盹中选 `idle` 清空 `napRestoreClip`（`Clip: deferred while sleeping clip=idle`）、选 `walk` 重新压回 idle 并暂存，`holdNapBaseClip()` 不再因暂存非空而跳过保持；修复先 Walk 再 Idle 醒来仍恢复旧 Walk 与重复选 Walk 跳过保持，验证 1 条缺陷探针 + 5 条回归，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘 `ID_TRAY_NAP` 与托盘动态 Clip 子菜单，设置窗/旧 `ID_TRAY_CLIP` 仅接线未单独 E2E，未测 150×220、躺睡连续改选、非 walk 资产 clip、其它唤醒原因与多显示器；v3.5.87 起主循环每帧把有效 clip 偏好（有暂存 walk 则 walk，否则当前 clip）同步给 `ShellUi::clipPref_`，托盘勾选/设置窗 Clip 下拉显示 Walk，`applySettings` 仅在模型重载或 Clip 实际改选时才 `setClip`/`notifyClipChoice`，原样点“应用”不再清掉暂存 Walk；验证原样应用、显式改选 Idle/Walk 与 5 条旧回归，全部 `PASS=True`，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、托盘坐姿打盹，托盘勾选未单独像素断言，未测 150×220、躺睡设置窗、真实鼠标点下拉、非 walk 资产 clip、其它唤醒原因与多显示器；v3.5.88 起设置窗模态打开期间，托盘点 Clip/Face 后通过 `ShellUi::syncSettingsControls()` 立即 `CB_SETCURSEL` 同步窗内下拉，原样点“应用”不再把 Walk/Smile 回滚成 Idle/Open；验证 `Settings applied` 为 `clip=walk face=smile`，7 条设置/打盹回归全部 `RESULT PASS`，只验 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、`WM_COMMAND` 模拟托盘选择，未验真实鼠标右键菜单、菜单勾选像素、改模型/采样器/过渡、打盹中托盘改选后再应用、150×220 与多显示器；v3.5.89 起睡眠期间（`napActive_`/`lieActive_` 为真）设置窗初始状态行也改显示保存偏好 `clipPref_`/`facePref_`，与 Clip/Face 下拉一致，不再显示临时 held idle/blink；验证 450×660、QBan 模型、`open` 偏好、`WHALE3D_CARE=0`、按 W 切 walk 后打盹，`shown=('walk','open') PASS=True`，5 条设置回归 PASS，未单独验躺睡状态行、150×220、模态打开期间状态行即时刷新（v3.5.90 已覆盖）、清醒 UDP 情绪/临时表情状态行与多显示器；v3.5.90 起设置窗打开期间托盘改选 Clip/Face 时状态行与下拉统一刷新为保存偏好（`shown=('walk','smile') PASS=True`），8 条设置/打盹回归 PASS，未验真实鼠标托盘右键菜单/勾选像素、模态期间改模型/采样器/过渡值、躺睡状态行、150×220 与多显示器/其它 DPI；v3.5.91 起设置窗模态循环改用 `IsDialogMessageW`，下拉框和按钮补 `WS_TABSTOP`，初始焦点给模型下拉，实测 `initial=2007 enter_applied=True`、Tab 序列 `2001,2002,2003,2008,2004,2005,2007,2001`、Esc 关闭窗口（`PASS=True`），7 条设置/打盹回归 PASS；探针用 `PostMessage`，未测 Shift+Tab、方向键选下拉项、输入过渡数值与多显示器/其它 DPI；v3.5.92 起托盘“免打扰”菜单项文案改为“免打扰（静默主动行为）”（`DND_TEXT 免打扰（静默主动行为）`、`VISIBLE_AFTER_DND True PASS=True`），与只静默主动行为、不隐藏窗口的语义一致，6 条设置/退出回归 PASS；探针用 `PostMessage`+`MN_GETHMENU`，未做真实鼠标右键托盘/勾选像素，只验 450×660、QBan、初始 `open`、`WHALE3D_CARE=0`；v3.5.93 起说明与发布包内实际菜单对齐：低打扰功能段改读『免打扰（静默主动行为）』、历史真鼠标记录加注当时旧名（`feature_ok=True mouse_ok=True PASS=True`），仅改文档，壳/引擎/模型未变；未重跑真实鼠标托盘；v3.5.94 起包根启动器改为 `启动鲸鱼娘.bat`（`cd /d "%~dp03d"` + `%~dp0` 启动同目录 exe），移除写死开发机绝对路径与旧 `WhaleGirlLoli` 图标的 `.lnk`，发布目录/zip 解压目录探针与空格+中文独立目录批处理启动均 `PASS=True`，壳/引擎/模型未变。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。