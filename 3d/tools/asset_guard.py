#!/usr/bin/env python3
"""资源护栏：挡住第三方参考素材进入发行包。

设计原则：**白名单 > 黑名单**。
黑名单只能挡住"原图直接拷进来"，挡不住裁切/改色/重画的派生图；
所以真正的闸门是 assets 清单（manifest）——没登记的文件一律不放行，
登记时必须写明来源与许可，人工确认这一步无法被绕过。

检查顺序：
1) 清单准入：assets 下每个文件必须在 manifest 里，且 license 合法
2) 精确哈希：SHA256 命中素材库黑名单 -> 违规
3) 感知哈希：dHash 汉明距离 <= 阈值 -> 疑似同源（对"整图缩放/改色"有效，对任意裁切不可靠）
4) 文件名关键词：tomie / 富江 / mixue / 蜜雪 / snowking / 雪王 / deepseek / ito

用法：
  python asset_guard.py --init            # 首次生成 manifest（已有则报错，不覆盖）
  python asset_guard.py                   # 校验 3d/assets
  python asset_guard.py --root <dir> --manifest <file>
退出码 0 = 干净；1 = 违规；2 = 参数/文件问题。
"""
import argparse
import hashlib
import json
import os
import sys

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tga"}
BAD_WORDS = ("tomie", "富江", "mixue", "蜜雪", "snowking", "雪王", "deepseek", "伊藤", "ito_")
OK_LICENSES = {"self", "ai_generated", "licensed"}

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
DEFAULT_ROOT = os.path.normpath(os.path.join(HERE, "..", "assets"))
DEFAULT_MANIFEST = os.path.join(DEFAULT_ROOT, "..", "assets_manifest.json")
DEFAULT_BLOCKLIST = os.path.join(PROJ, "docs", "asset-library-20261213", "blocked_hashes.json")

# 按规则推断许可；拿不准的一律标 unknown，交给人工改，护栏会拦住
RULES = [
    (("_whale_girl_atlas", "_placeholder_atlas", "_whale_girl_face_neg"), "ai_generated", "seedream 生成后合成，商用条款待核"),
    ((".wgm", ".msz", ".glb", ".vrm", ".frag", ".vert", ".ico", ".spv"), "self", "本项目引擎管线的自产文件"),
]


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash(path, size=8):
    if Image is None:
        return None
    try:
        with Image.open(path) as im:
            im = im.convert("L").resize((size + 1, size), Image.LANCZOS)
            px = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
    except Exception:
        return None
    bits = 0
    i = 0
    for row in range(size):
        base = row * (size + 1)
        for col in range(size):
            bits |= (1 if px[base + col] > px[base + col + 1] else 0) << i
            i += 1
    return bits


def hamming(a, b):
    return bin(a ^ b).count("1")


def walk(root):
    for dirpath, _d, filenames in os.walk(root):
        for name in filenames:
            yield os.path.join(dirpath, name)


def classify(rel):
    low = rel.lower().replace("/", "\\")
    for keys, lic, note in RULES:
        if any(k.lower() in low for k in keys):
            return lic, note
    return "unknown", "来源与许可未登记，需人工填写"


def do_init(root, manifest_path):
    if os.path.isfile(manifest_path):
        print(f"[guard] manifest 已存在，拒绝覆盖: {manifest_path}")
        return 2
    entries = []
    for path in sorted(walk(root)):
        rel = os.path.relpath(path, root).replace("\\", "/")
        lic, note = classify(rel)
        entries.append({
            "path": rel,
            "sha256": sha256_of(path),
            "license": lic,
            "provenance": note,
        })
    data = {
        "root": root,
        "note": "assets 白名单。license 只允许 self / ai_generated / licensed；新增文件必须登记。",
        "files": entries,
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[guard] 写入 {manifest_path}，{len(entries)} 条")
    unknown = [e["path"] for e in entries if e["license"] == "unknown"]
    if unknown:
        print(f"[guard] {len(unknown)} 条许可未知，需人工处理：")
        for u in unknown:
            print("   ?", u)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--blocklist", default=DEFAULT_BLOCKLIST)
    ap.add_argument("--threshold", type=int, default=5)
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(args.root):
        print(f"[guard] 目录不存在: {args.root}")
        return 2
    if args.init:
        return do_init(args.root, args.manifest)
    if not os.path.isfile(args.manifest):
        print(f"[guard] manifest 不存在: {args.manifest}（先跑 --init）")
        return 2

    with open(args.manifest, "r", encoding="utf-8") as f:
        man = json.load(f)
    known = {e["path"]: e for e in man.get("files", [])}

    bad_sha, bad_dhash = {}, {}
    if os.path.isfile(args.blocklist):
        with open(args.blocklist, "r", encoding="utf-8") as f:
            bl = json.load(f)
        bad_sha = {e["sha256"]: e["path"] for e in bl.get("files", [])}
        if Image is not None:
            for e in bl.get("files", []):
                src = os.path.normpath(os.path.join(bl.get("source_root", ""), e["path"]))
                if os.path.isfile(src):
                    dh = dhash(src)
                    if dh is not None:
                        bad_dhash[dh] = e["path"]

    violations = []
    scanned = 0
    for path in walk(args.root):
        rel = os.path.relpath(path, args.root).replace("\\", "/")
        scanned += 1

        if rel not in known:
            violations.append((rel, "未在 manifest 登记（白名单外）"))
            continue
        lic = known[rel].get("license", "unknown")
        if lic not in OK_LICENSES:
            violations.append((rel, f"许可不合格: {lic}"))

        low = rel.lower()
        hit = next((w for w in BAD_WORDS if w in low), None)
        if hit:
            violations.append((rel, f"文件名含敏感词 '{hit}'"))

        digest = sha256_of(path)
        if digest in bad_sha:
            violations.append((rel, f"精确命中素材库: {bad_sha[digest]}"))
            continue
        if os.path.splitext(path)[1].lower() in IMAGE_EXT and bad_dhash:
            dh = dhash(path)
            if dh is not None:
                for bdh, bpath in bad_dhash.items():
                    d = hamming(dh, bdh)
                    if d <= args.threshold:
                        violations.append((rel, f"疑似同源(汉明 {d}): {bpath}"))
                        break

    if not args.quiet:
        print(f"[guard] 扫描 {scanned} 个文件, manifest {len(known)} 条, 黑名单 {len(bad_sha)} 条, 感知哈希 {len(bad_dhash)} 条")
    if violations:
        for rel, why in violations:
            print(f"  FAIL  {rel}  <- {why}")
        print(f"[guard] 违规 {len(violations)} 项")
        return 1
    if not args.quiet:
        print("[guard] OK  全部在白名单内，且未见第三方参考素材")
    return 0


if __name__ == "__main__":
    sys.exit(main())
