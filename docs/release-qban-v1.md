# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.19-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版修复 v3.5.18 引入的交互回归：被子/枕头盖住身体后，真实鼠标点被子区域常 `pickJoint` 落空而走 `endNap("press")` 的 `poseOut=clear` 路径，导致整个人与寝具瞬间弹回站姿。现改为躺睡时左键按下即置 `napWakeReason="click"` 走 0.28 s 缓出唤醒，拖动仍可继续。只改壳 `hosts/win-shell/main.cpp` 鼠标按下分支，不改模型、不改 `wg3d.dll`、不改菜单/计时/表情/低打扰/轻养成逻辑；`v3.5.0-qban` ~ `v3.5.18-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,263,224 字节，约 9.26 MB，12 个文件 + `3d/assets/` 目录条目）
- SHA-256：`17b04e0fed476761a074b604c79da0c51b0f5ffd5767a8c1d8ba82736600d4dc`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 17B04E0FED476761A074B604C79DA0C51B0F5FFD5767A8C1D8BA82736600D4DC
```

## ⚠️ 未签名说明

本发布包与其中的 `3d\whale3d.exe` 均为**未签名（NotSigned）**。项目当前没有可用的代码签名证书；SignPath Foundation 申请已于 2026-11-27 因公开可见度不足被拒，且当前 Q版包含私有专有组件 `wg3d.dll` 与 PolyForm Noncommercial 应用层代码，不符合 Foundation 免费签名条款。

因此 Windows SmartScreen 可能弹出“Windows 已保护你的电脑 / 未知发布者”：

1. 先按上面步骤核对 SHA-256；
2. 点击“更多信息”；
3. 点击“仍要运行”。

不要把本包当作已签名正式发行版；自签名证书也不能解决公开用户的信任问题。

## 内容

- `启动鲸鱼娘.lnk`
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`（0.168.0）、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.18-qban` 的变化

- **躺睡点按缓出唤醒（只改壳 `hosts/win-shell/main.cpp`；`wg3d.dll` 与模型未变）**：
  - 左键按下时若 `napping && napLying`，直接置 `napWakeReason="click"` / `napWakeRequested=true`，走与点头部相同的 0.28 s 缓出唤醒（枕头、被子随 `lieBlend` 淡出），不再落入 `dragging`→`endNap("press")` 的 `poseOut=clear` 瞬时弹起路径；拖动仍可继续；坐姿打盹逻辑不变。
  - 证据：450×660 真实鼠标点被子区域 `actions/nap_lie_wake_450_sheet.png`（0.00 s 躺睡 → 0.12 s 扶正+被枕淡出 → 0.31 s 站直 → 站立），日志 `actions/nap_lie_wake_450.log`：`Lie: on duration=20.0s face=blink` → `Nap: off reason=click elapsed=2.3s poseOut=blend`；150×220 拖拽 `actions/nap_lie_drag.log`：按住被子拖 40 px → `Nap: off reason=click elapsed=1.6s poseOut=blend`、窗口位移 `(35, 0)`、进程存活；`_release_e2e.py` 8 场景 `exit=0`。
  - 成品：壳 `3,777,619 B / 8A75611D7121D38BF9E59BD27AC34BD88FF8CF1E50DA31F881AFFB9BCE2F7CFF`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18 相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版交互为点击唤醒，GIF 未重录）。
- 继续沿用 `v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」侧卧打盹（-85° 整模倾斜/平移、20 s 计时、缓动、点击/托盘/计时唤醒）、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强、`v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook 及全部低打扰/轻养成/Toon 逻辑。
- 保留 `v3.5.18-qban` 原本的变动记录如下（历史版本说明）：**躺睡枕头与小被子（只改壳 `hosts/win-shell/{fx.h,main.cpp}`；`wg3d.dll` 与模型未变）**：
  - 着色器新增 `Pillow` 与 `Blanket` 两种 billboard 图元：软枕为浅蓝底 + 蓝色边圈椭圆，小被子为蓝色主体 + 白色翻边 + 底部浅色被沿 + 轻微褶皱明暗；枕头在模型之前绘制（被头部压住、只露枕角），小被子在模型之后、Zzz 粒子之前绘制。
  - `fx.setLieProps(liePropBlend, ...)` 每帧用 `liePropBlend = smoothstep(napPoseBlend)` 设透明度，入躺淡入、缓出淡出、站立/坐姿/其他动作完全为 0；`screenRects` 在道具可见时把枕头与被子的包围盒加入窗口区域，避免 150×220 透明窗口裁切。
  - 默认：枕头中心 `(0.65, 0.47)`、半宽高 `(0.25, 0.24)`；被子中心 `(-0.26, 0.50)`、半宽高 `(0.33, 0.245)`；调试旋钮 `WHALE3D_LIE_PILLOW_X/_Y/_W/_H`、`WHALE3D_LIE_BLANKET_X/_Y/_W/_H`。
  - 证据：`actions/nap_lie_props_450_sheet.png` / `actions/nap_lie_props_150_sheet.png`（站立→入躺→被枕 + Zzz→缓出回站，450×660 与 150×220 均完整不裁切，退出后道具归零）；日志 `actions/nap_lie_props_450.log` / `nap_lie_props_150.log` 含 `Lie: on duration=4.6s face=blink`、`Nap: off reason=timer elapsed=4.6s poseOut=blend`、`overrides cleared`；真实鼠标点被子区域 `actions/nap_lie_props_click.log`：`Lie: on` → `Nap: off reason=press elapsed=1.7s poseOut=clear`；`_release_e2e.py` 8 场景 `exit=0`。
  - 成品：壳 `3,777,107 B / C21C4210F71CFAC5216C544E6923752ED08D456BD6EC88C616F9327A7E158135`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 重录后 128 帧 / 330×480 / 7.8 s / `2,699,174 B / 2D0FDF11ABA7E88FB388E405B324ED266E11D51FB00682DCD8FA86ECCAB09FA1`。
- 继续沿用 `v3.5.17-qban` 的托盘「躺下睡会儿」侧卧打盹（-85° 整模倾斜/平移、20 s 计时、缓动、点击/托盘/计时唤醒）、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强、`v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook 及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`8A75611D7121D38BF9E59BD27AC34BD88FF8CF1E50DA31F881AFFB9BCE2F7CFF`（3,777,619 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 重跑 `GATE: PASS`；`_release_e2e.py` 8 场景 `exit=0`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；直接点击/拖动/旋转/跳跃唤醒仍即时清除姿态（计时为缓出）；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。