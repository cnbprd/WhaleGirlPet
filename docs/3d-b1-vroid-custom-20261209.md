# B1：VRoid Studio 自建底模 v1（2026-12-09）

## 结论

B1 路线跑通：VRoid Studio 2.17.1 已安装并生成自有模型，导出 VRM 16,912,220 B，cook 成 WGM 4,928,257 B，引擎能加载并显示头部。这是第一个**许可证干净、可商用、可修改**的鲸鱼娘底模，不再依赖 `VRoid_V110_Female_v1.1.3.vrm` 样例资产。

它不是最终形象：发长只到肩、脸仍偏圆、校服不是女仆装、引擎里皮肤偏灰。下一轮按“先人物、后引擎”的顺序继续修。

> 后续：已在 v7 中完成瘦脸、压窄眼裂、重绘虹膜、腰长发与深海军蓝发色，见 `docs/3d-b1-v7-20261209.md`。

## 环境

| 项 | 值 |
| :--- | :--- |
| VRoid Studio | 2.17.1，`F:\VRoidStudio\VRoidStudio.exe` |
| 安装来源 | Steam app `1486350`，用户本机安装 |
| 模型 | `F:\WhaleGirlPet\build\route_b\whale_girl_b1_v1.vrm` |
| 引擎用 PBR 变体 | `...\whale_girl_b1_v1_pbr.vrm`（移除 `KHR_materials_unlit`） |
| Cook 输出 | `...\whale_girl_b1_v1.wgm` / `...\whale_girl_b1_v1_pbr.wgm` |
| Blender | 4.5.10 LTS，VRM addon `VRM_Addon_for_Blender-release` |

## 模型做法（可复现）

1. 新建女性基础模型。
2. 面部选第 3 行第 1 个“窄眼/冷脸”预设。
3. 眼睛参数：横长 `1.000`、纵长 `-0.350`、位置 `0.550`、眼距 `-0.278`、内眼角位置 `-1.000`。
4. 发型选长直发套组，主色 `#3A78D6`。
5. 服装选黑色西装校服套组，作为临时底衣。
6. 导出 VRM 1.0，元数据：名称“鲸鱼娘”、版本 1.0、作者 “WhaleGirl Project”、允许个人/法人商用、允许修改、版权标注无需。

## 授权元数据（实测）

```json
{
  "name": "鲸鱼娘",
  "version": "1.0",
  "authors": ["WhaleGirl Project"],
  "commercialUsage": "corporation",
  "modification": "allowModification",
  "creditNotation": "unnecessary",
  "allowRedistribution": false
}
```

说明：`allowRedistribution=false` 表示不允许第三方二次上传原始模型；作为游戏/桌宠资产随包分发属于商用使用范围。若要把裸 VRM 直接发给外部测试者，建议在 VRoid 导出设置里把“二次上传”改为允许，或在发布包里只放 cooked WGM。

## 验收数据

| 项 | 结果 |
| :--- | :--- |
| VRM | 16,912,220 B；SHA256 `1FD5368064256840821CE4B969CB63B8CC84C10D987A398DCADEDC9C39D3CA3D` |
| WGM | 4,928,257 B；SHA256 `48FD31963C477945CCD9988693243976CEB61DE9FBECCC1109499E9324D75E52` |
| Cook | 52,489 triangles / 150 joints / 342 morph targets / 14 materials |
| Blender 导入 | 成功：`Hair` 24,794 verts、`Body` 8,981、`Face` 4,107 |
| 引擎加载 | 成功，头部可见；日志 `cooked ... 52489 triangles, 150 joints, 342 morph targets` |
| 弹簧链 | 0 条；VRoid 导出未带 spring bone，需后续补 |
| 渲染 | `b1_eevee_face_0/30/45/90.png`、`b1_eevee_body_0.png` |

## 已知问题（按优先级）

1. **引擎皮肤偏灰**：引擎对 MToon/unlit 支持有限，Blender Eevee 里是正常肤色，引擎里脸和腿偏灰。下一步在 cook 前把皮肤材质的 `baseColorFactor` 烘成肤色，或把 MToon 的 `litColorFactor`/`shadeColorFactor` 写进 PBR。
2. **发长不够**：当前发尾到肩，2D 立绘是到腰。VRoid 发型页拉长“长度/发尾”参数后重导。
3. **脸仍偏圆**：需要继续压下颌、收颊、抬外眼角；目标是富江式窄长上挑眼。
4. **服装不是女仆装**：VRoid 自带服装里没有鲸鱼娘那套黑白女仆+围裙，后续从现有女仆模型移植或 Blender 重建。
5. **无 spring bone**：头发不会跟随晃动；需要在 Blender 里补 `VRMC_springBone` 或引擎侧代理弹簧。

## 产物

- `build/route_b/whale_girl_b1_v1.vrm`
- `build/route_b/whale_girl_b1_v1_pbr.vrm`
- `build/route_b/whale_girl_b1_v1.wgm`
- `build/route_b/whale_girl_b1_v1_pbr.wgm`
- `build/character-finish/b1_v1_20261209/`：Eevee 四角度、全身、引擎截图
- `docs/whale-b1-vs-v44-20261209.png`：2D / v44 / B1 对比板
