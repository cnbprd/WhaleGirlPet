# -*- coding: utf-8 -*-
"""鲸鱼娘桌宠 · 归属与广告清单门禁（只依赖 Python 标准库）。

用途：
1. verify           校验主人策略、衣橱哈希清单、赞助零食清单；
2. refresh-wardrobe 由 owner 重新批准并写入衣橱哈希清单；
3. import-sponsor   由 owner 审核后把厂家商品候选导入正式清单。

安全边界说明：
- 本地脚本只能做“一致性/审核痕迹”门禁，不能替代 GitHub 权限；
- 真正的“别人不能改”由仓库分支规则集 + CODEOWNERS（@cnbprd）保证；
- 发布工作流在打包前跑 verify，防止未批准资产混入正式 Release。
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_POLICY = ROOT / "data" / "ownership" / "owner_policy.json"
CODEOWNERS_REL = ".github/CODEOWNERS"
KEY_RE = re.compile(r"^sp_[a-z0-9_]{2,40}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class GuardError(Exception):
    pass


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def load_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise GuardError(f"文件不存在: {path}")
    except json.JSONDecodeError as e:
        raise GuardError(f"JSON 解析失败 {path}: {e}")
    if not isinstance(data, dict):
        raise GuardError(f"JSON 顶层必须是对象: {path}")
    return data


def write_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


TEXT_ASSET_EXTS = {".json", ".txt", ".md", ".csv", ".yaml", ".yml"}


def asset_bytes(path: Path) -> bytes:
    """读取资产字节；文本类资产统一成 LF，避免 Windows CRLF / Linux LF 造成哈希漂移。"""
    raw = path.read_bytes()
    if path.suffix.lower() in TEXT_ASSET_EXTS:
        raw = raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return raw


def sha256_bytes(raw: bytes) -> str:
    h = hashlib.sha256()
    for chunk in range(0, len(raw), 1024 * 1024):
        h.update(raw[chunk:chunk + 1024 * 1024])
    return h.hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_asset(path: Path) -> str:
    return sha256_bytes(asset_bytes(path))


def canonical_item_hash(item: dict[str, Any]) -> str:
    body = copy.deepcopy(item)
    body.pop("review", None)
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def git_user_name(root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "config", "user.name"], cwd=str(root), text=True, stderr=subprocess.DEVNULL
        )
        return out.strip()
    except Exception:  # noqa: BLE001
        return ""


def require_owner_identity(policy: dict[str, Any], approved_by: str, root: Path) -> None:
    owner = policy.get("owner")
    if approved_by != owner:
        raise GuardError(f"--approved-by 必须是 owner={owner!r}，收到 {approved_by!r}")
    git_user = git_user_name(root)
    if git_user != owner:
        raise GuardError(
            f"当前 git user.name={git_user!r} 不是 owner={owner!r}；拒绝执行主人写入操作"
        )


def parse_date(value: Any, field: str) -> date | None:
    if value in (None, ""):
        return None
    if not isinstance(value, str) or not DATE_RE.match(value):
        raise GuardError(f"{field} 必须是 YYYY-MM-DD，收到 {value!r}")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise GuardError(f"{field} 不是合法日期: {value!r}")


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def validate_policy(policy: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    for k in ("schema", "repository", "owner", "protected_paths", "wardrobe_roots",
              "wardrobe_manifest", "sponsor_catalog", "sponsor_allowed_categories",
              "sponsor_limits", "sponsor_required_ad_fields"):
        if k not in policy:
            issues.append(f"owner_policy 缺少字段: {k}")
    if issues:
        return issues
    if policy["schema"] != 1:
        issues.append(f"owner_policy schema 只支持 1，收到 {policy['schema']!r}")
    if not isinstance(policy["owner"], str) or not policy["owner"].strip():
        issues.append("owner_policy.owner 不能为空")
    if not isinstance(policy["protected_paths"], list) or not policy["protected_paths"]:
        issues.append("owner_policy.protected_paths 必须是非空数组")
    if not isinstance(policy["wardrobe_roots"], list) or not policy["wardrobe_roots"]:
        issues.append("owner_policy.wardrobe_roots 必须是非空数组")
    if not isinstance(policy["sponsor_allowed_categories"], list) or not policy["sponsor_allowed_categories"]:
        issues.append("owner_policy.sponsor_allowed_categories 必须是非空数组")
    return issues


def validate_codeowners(root: Path, policy: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    path = root / CODEOWNERS_REL
    owner = policy.get("owner", "")
    if not path.exists():
        return [f"缺少 {CODEOWNERS_REL}"]
    text = path.read_text(encoding="utf-8")
    if f"* @{owner}" not in text:
        issues.append(f"CODEOWNERS 缺少兜底规则 `* @{owner}`")
    for protected in policy.get("protected_paths", []):
        # CODEOWNERS 支持目录/文件前缀匹配；检查显式出现了受保护路径前缀
        if f"{protected} @{owner}" not in text and f"{protected.rstrip('/')} @{owner}" not in text:
            issues.append(f"CODEOWNERS 缺少受保护路径规则: {protected} @{owner}")
    return issues


def list_wardrobe_files(root: Path, roots: list[str]) -> list[Path]:
    out: list[Path] = []
    for rel_root in roots:
        base = root / rel_root
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and not p.is_symlink():
                out.append(p)
    return out


def build_wardrobe_manifest(root: Path, policy: dict[str, Any], approved_by: str) -> dict[str, Any]:
    files: dict[str, dict[str, Any]] = {}
    total = 0
    for p in list_wardrobe_files(root, policy["wardrobe_roots"]):
        rel = p.relative_to(root).as_posix()
        raw = asset_bytes(p)
        size = len(raw)
        total += size
        files[rel] = {"sha256": sha256_bytes(raw), "bytes": size}
    return {
        "schema": 1,
        "owner": policy["owner"],
        "roots": list(policy["wardrobe_roots"]),
        "generated_at": now_iso(),
        "approved_by": approved_by,
        "count": len(files),
        "total_bytes": total,
        "files": files,
    }


def verify_wardrobe(root: Path, policy: dict[str, Any], manifest: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if manifest.get("schema") != 1:
        issues.append(f"wardrobe_manifest.schema 只支持 1，收到 {manifest.get('schema')!r}")
    if manifest.get("owner") != policy.get("owner"):
        issues.append(
            f"wardrobe_manifest.owner={manifest.get('owner')!r} 与策略 owner={policy.get('owner')!r} 不一致"
        )
    if manifest.get("approved_by") != policy.get("owner"):
        issues.append(
            f"wardrobe_manifest.approved_by={manifest.get('approved_by')!r} 不是 owner，清单未获主人批准"
        )
    if manifest.get("roots") != policy.get("wardrobe_roots"):
        issues.append("wardrobe_manifest.roots 与 owner_policy.wardrobe_roots 不一致")
    listed = manifest.get("files")
    if not isinstance(listed, dict):
        return issues + ["wardrobe_manifest.files 必须是对象"]

    actual = {}
    for p in list_wardrobe_files(root, policy["wardrobe_roots"]):
        rel = p.relative_to(root).as_posix()
        actual[rel] = p
    for rel in sorted(set(actual) - set(listed)):
        issues.append(f"衣橱目录出现未登记文件: {rel}")
    for rel in sorted(set(listed) - set(actual)):
        issues.append(f"衣橱清单登记的文件不存在: {rel}")
    for rel in sorted(set(actual) & set(listed)):
        meta = listed[rel]
        if not isinstance(meta, dict) or not isinstance(meta.get("sha256"), str):
            issues.append(f"衣橱清单条目格式错误: {rel}")
            continue
        p = actual[rel]
        raw = asset_bytes(p)
        if len(raw) != meta.get("bytes"):
            issues.append(f"衣橱文件大小不符: {rel}")
        got = sha256_bytes(raw)
        if got != meta["sha256"]:
            issues.append(f"衣橱文件哈希不符: {rel} (期望 {meta['sha256'][:12]}…, 实际 {got[:12]}…)")
    if manifest.get("count") != len(listed):
        issues.append(f"wardrobe_manifest.count={manifest.get('count')!r} 与条目数 {len(listed)} 不一致")
    total = sum(int(m.get("bytes", 0)) for m in listed.values() if isinstance(m, dict))
    if manifest.get("total_bytes") != total:
        issues.append(f"wardrobe_manifest.total_bytes={manifest.get('total_bytes')!r} 与合计 {total} 不一致")
    return issues


def _clamp_cost(cost: int, hunger: int, mood: int, min_cost: int, max_cost: int) -> int:
    c = int(cost)
    if hunger >= 35:
        c = max(c, 22)
    elif hunger >= 20:
        c = max(c, 12)
    if mood >= 20:
        c = max(c, 20)
    return max(min_cost, min(max_cost, c))


def validate_sponsor_item(item: Any, policy: dict[str, Any], *, require_review: bool = True) -> list[str]:
    issues: list[str] = []
    if not isinstance(item, dict):
        return ["条目必须是对象"]
    lim = policy.get("sponsor_limits", {})
    owner = policy.get("owner")
    allowed_cats = policy.get("sponsor_allowed_categories", [])
    min_cost = int(lim.get("min_cost", 4))
    max_cost = int(lim.get("max_cost", 45))

    key = item.get("key")
    if not isinstance(key, str) or not KEY_RE.match(key):
        issues.append(f"key 必须匹配 {KEY_RE.pattern}: {key!r}")
    name = item.get("name")
    if not isinstance(name, str) or not name.strip():
        issues.append("name 不能为空")
    elif len(name) > int(lim.get("max_name_len", 12)):
        issues.append(f"name 超过 {lim.get('max_name_len', 12)} 字: {name!r}")
    emoji = item.get("emoji")
    if not isinstance(emoji, str) or not emoji.strip() or len(emoji) > 12:
        issues.append(f"emoji 必须是非空短字符串: {emoji!r}")
    if item.get("cat") not in allowed_cats:
        issues.append(f"cat={item.get('cat')!r} 不在允许分类 {allowed_cats} 内")
    status = item.get("status")
    if status not in ("active", "paused", "retired"):
        issues.append(f"status 必须是 active/paused/retired，收到 {status!r}")

    nums = {}
    for field, upper_key, default_max in (
        ("cost", None, None),
        ("hunger", "max_hunger", 40),
        ("mood", "max_mood", 20),
        ("intimacy", "max_intimacy", 4),
        ("exp", "max_exp", 25),
        ("water", "max_water", 30),
    ):
        v = item.get(field)
        if not _is_int(v) or v < 0:
            issues.append(f"{field} 必须是非负整数，收到 {v!r}")
            continue
        nums[field] = v
        if field == "cost":
            if not (min_cost <= v <= max_cost):
                issues.append(f"cost={v} 超出允许区间 {min_cost}~{max_cost}")
        else:
            mx = int(lim.get(upper_key, default_max))
            if v > mx:
                issues.append(f"{field}={v} 超过上限 {mx}")
    if all(k in nums for k in ("cost", "hunger", "mood")):
        expected = _clamp_cost(nums["cost"], nums["hunger"], nums["mood"], min_cost, max_cost)
        if nums["cost"] != expected:
            issues.append(
                f"cost={nums['cost']} 违反通胀护栏：按 hunger={nums['hunger']} / mood={nums['mood']} 应为 {expected}"
            )

    ad = item.get("ad")
    if not isinstance(ad, dict):
        issues.append("缺少 ad 对象")
    else:
        if ad.get("is_ad") is not True:
            issues.append("ad.is_ad 必须为 true（赞助商品必须显式标广告）")
        for field in policy.get("sponsor_required_ad_fields", []):
            if field == "is_ad":
                continue
            v = ad.get(field)
            if not isinstance(v, str) or not v.strip():
                issues.append(f"ad.{field} 不能为空")
        label = ad.get("label") or ""
        partner = ad.get("partner") or ""
        disclosure = ad.get("disclosure") or ""
        if isinstance(label, str) and len(label) > int(lim.get("max_label_len", 6)):
            issues.append(f"ad.label 超过 {lim.get('max_label_len', 6)} 字")
        if isinstance(partner, str) and len(partner) > int(lim.get("max_partner_len", 24)):
            issues.append(f"ad.partner 超过 {lim.get('max_partner_len', 24)} 字")
        if isinstance(disclosure, str) and len(disclosure) > int(lim.get("max_disclosure_len", 24)):
            issues.append(f"ad.disclosure 超过 {lim.get('max_disclosure_len', 24)} 字")
        url = ad.get("landing_url")
        if url not in (None, ""):
            if not isinstance(url, str) or not url.startswith("https://") or any(c.isspace() for c in url):
                issues.append(f"ad.landing_url 必须是 https:// 且不含空白: {url!r}")

    contract = item.get("contract")
    if contract not in (None, {}):
        if not isinstance(contract, dict):
            issues.append("contract 必须是对象")
        else:
            try:
                start = parse_date(contract.get("start"), "contract.start")
                end = parse_date(contract.get("end"), "contract.end")
                if start and end and end < start:
                    issues.append(f"contract.end {end} 早于 contract.start {start}")
            except GuardError as e:
                issues.append(str(e))

    if require_review:
        rev = item.get("review")
        if not isinstance(rev, dict):
            issues.append("缺少 review 审核记录")
        else:
            if rev.get("reviewed_by") != owner:
                issues.append(f"review.reviewed_by={rev.get('reviewed_by')!r} 不是 owner={owner!r}")
            if not isinstance(rev.get("reviewed_at"), str) or not rev.get("reviewed_at"):
                issues.append("review.reviewed_at 不能为空")
            got = canonical_item_hash(item)
            if rev.get("review_hash") != got:
                issues.append(
                    f"review.review_hash 不匹配（记录 {str(rev.get('review_hash'))[:12]}…，当前内容 {got[:12]}…）；条目被改过，需主人重新审核"
                )
    return issues


def verify_catalog(policy: dict[str, Any], catalog: dict[str, Any]) -> tuple[list[str], list[str]]:
    issues: list[str] = []
    warnings: list[str] = []
    if catalog.get("schema") != 1:
        issues.append(f"sponsor_catalog.schema 只支持 1，收到 {catalog.get('schema')!r}")
    if catalog.get("catalog") != "sponsor_snacks":
        issues.append(f"sponsor_catalog.catalog 必须是 'sponsor_snacks'，收到 {catalog.get('catalog')!r}")
    if catalog.get("owner") != policy.get("owner"):
        issues.append(
            f"sponsor_catalog.owner={catalog.get('owner')!r} 与策略 owner={policy.get('owner')!r} 不一致"
        )
    items = catalog.get("items")
    if not isinstance(items, list):
        return issues + ["sponsor_catalog.items 必须是数组"], warnings
    seen_keys: set[str] = set()
    active = 0
    today = date.today()
    for idx, item in enumerate(items):
        label = f"items[{idx}]"
        if isinstance(item, dict) and item.get("key"):
            label = f"{label}({item.get('key')})"
        item_issues = validate_sponsor_item(item, policy, require_review=bool(policy.get("review_required", True)))
        for msg in item_issues:
            issues.append(f"{label}: {msg}")
        if not isinstance(item, dict):
            continue
        key = item.get("key")
        if key in seen_keys:
            issues.append(f"{label}: key 重复: {key}")
        if isinstance(key, str):
            seen_keys.add(key)
        if item.get("status") == "active":
            active += 1
            contract = item.get("contract") if isinstance(item.get("contract"), dict) else {}
            try:
                start = parse_date(contract.get("start"), "contract.start")
                end = parse_date(contract.get("end"), "contract.end")
            except GuardError:
                start = end = None
            if end and end < today:
                warnings.append(f"{label}: 合作已到期（end={end}）但 status 仍为 active，客户端会隐藏")
            elif start and start > today:
                warnings.append(f"{label}: 合作尚未开始（start={start}）但 status 已为 active，客户端会隐藏")
    max_active = int(policy.get("sponsor_limits", {}).get("max_active", 24))
    if active > max_active:
        issues.append(f"active 广告条目 {active} 超过上限 {max_active}")
    return issues, warnings


def cmd_verify(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    policy_path = Path(args.policy).resolve() if args.policy else root / "data/ownership/owner_policy.json"
    policy = load_json(policy_path)
    issues = validate_policy(policy)
    warnings: list[str] = []
    if not issues:
        issues += validate_codeowners(root, policy)
        manifest_path = root / policy["wardrobe_manifest"]
        try:
            manifest = load_json(manifest_path)
            issues += verify_wardrobe(root, policy, manifest)
        except GuardError as e:
            issues.append(str(e))
        catalog_path = Path(args.catalog).resolve() if args.catalog else root / policy["sponsor_catalog"]
        try:
            catalog = load_json(catalog_path)
            c_issues, c_warn = verify_catalog(policy, catalog)
            issues += c_issues
            warnings += c_warn
        except GuardError as e:
            issues.append(str(e))
    if args.strict:
        issues += warnings
        warnings = []
    if args.json:
        print(json.dumps({"ok": not issues, "issues": issues, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        for w in warnings:
            print(f"WARN  {w}")
        for i in issues:
            print(f"FAIL  {i}")
        if issues:
            print(f"OWNER_GUARD FAILED: {len(issues)} issue(s), {len(warnings)} warning(s)")
        else:
            print(f"OWNER_GUARD OK: policy + CODEOWNERS + wardrobe({policy.get('wardrobe_roots')}) + sponsor_catalog; warnings={len(warnings)}")
    return 1 if issues else 0


def cmd_refresh_wardrobe(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    policy = load_json(Path(args.policy).resolve() if args.policy else root / "data/ownership/owner_policy.json")
    require_owner_identity(policy, args.approved_by, root)
    manifest = build_wardrobe_manifest(root, policy, args.approved_by)
    out = root / policy["wardrobe_manifest"]
    write_json_atomic(out, manifest)
    print(
        f"WARDROBE_MANIFEST OK: {manifest['count']} files, {manifest['total_bytes']} bytes, "
        f"approved_by={manifest['approved_by']} -> {out}"
    )
    return 0


def _extract_candidates(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        raw = data["items"]
    elif isinstance(data, dict):
        raw = [data]
    elif isinstance(data, list):
        raw = data
    else:
        raise GuardError("候选文件必须是条目对象、条目数组，或 {\"items\": [...]}")
    out: list[dict[str, Any]] = []
    for i, x in enumerate(raw):
        if not isinstance(x, dict):
            raise GuardError(f"候选第 {i} 项不是对象")
        out.append(x)
    if not out:
        raise GuardError("候选文件为空")
    return out


def cmd_import_sponsor(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    policy = load_json(Path(args.policy).resolve() if args.policy else root / "data/ownership/owner_policy.json")
    require_owner_identity(policy, args.approved_by, root)
    candidates = _extract_candidates(load_json(Path(args.file)))
    catalog_path = Path(args.catalog).resolve() if args.catalog else root / policy["sponsor_catalog"]
    if catalog_path.exists():
        catalog = load_json(catalog_path)
    else:
        catalog = {"schema": 1, "catalog": "sponsor_snacks", "owner": policy["owner"],
                   "updated_at": now_iso(), "items": []}
    if catalog.get("owner") != policy["owner"]:
        raise GuardError("现有 catalog owner 与策略不一致，拒绝写入")
    items: list[dict[str, Any]] = list(catalog.get("items") or [])
    by_key = {it.get("key"): i for i, it in enumerate(items) if isinstance(it, dict)}

    incoming: dict[str, dict[str, Any]] = {}
    for raw in candidates:
        item = copy.deepcopy(raw)
        if "review" in item:
            item.pop("review", None)
        if "status" not in item:
            item["status"] = "paused"
        if "kind" not in item:
            item["kind"] = "sponsor"
        pre_issues = validate_sponsor_item(item, policy, require_review=False)
        if pre_issues:
            raise GuardError(f"候选 {item.get('key') or item.get('name')!r} 审核前校验失败:\n  - " + "\n  - ".join(pre_issues))
        key = item["key"]
        if key in incoming:
            raise GuardError(f"候选里 key 重复: {key}")
        item["review"] = {
            "reviewed_by": policy["owner"],
            "reviewed_at": now_iso(),
            "review_hash": canonical_item_hash(item),
        }
        incoming[key] = item

    for key, item in incoming.items():
        if key in by_key:
            items[by_key[key]] = item
        else:
            by_key[key] = len(items)
            items.append(item)

    new_catalog = {
        "schema": 1,
        "catalog": "sponsor_snacks",
        "owner": policy["owner"],
        "updated_at": now_iso(),
        "items": items,
    }
    issues, warnings = verify_catalog(policy, new_catalog)
    if issues:
        raise GuardError("导入后清单校验失败:\n  - " + "\n  - ".join(issues))
    write_json_atomic(catalog_path, new_catalog)
    for key, item in incoming.items():
        print(f"IMPORTED {key}: {item['name']} / cat={item['cat']} / status={item['status']} / review_hash={item['review']['review_hash'][:12]}…")
    for w in warnings:
        print(f"WARN  {w}")
    print(f"SPONSOR_CATALOG OK: {len(items)} item(s) -> {catalog_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="鲸鱼娘桌宠 · 归属与广告清单门禁")
    p.add_argument("--root", default=str(ROOT), help="仓库根目录（默认脚本所在仓库）")
    sub = p.add_subparsers(dest="cmd")

    v = sub.add_parser("verify", help="校验策略/CODEOWNERS/衣橱清单/赞助清单")
    v.add_argument("--policy", default="")
    v.add_argument("--catalog", default="")
    v.add_argument("--strict", action="store_true", help="把警告也当失败（到期广告等）")
    v.add_argument("--json", action="store_true")
    v.set_defaults(func=cmd_verify)

    rw = sub.add_parser("refresh-wardrobe", help="owner 批准并重写衣橱哈希清单")
    rw.add_argument("--approved-by", required=True)
    rw.add_argument("--policy", default="")
    rw.set_defaults(func=cmd_refresh_wardrobe)

    im = sub.add_parser("import-sponsor", help="owner 审核后导入厂家商品候选")
    im.add_argument("file", help="候选 JSON 文件")
    im.add_argument("--approved-by", required=True)
    im.add_argument("--policy", default="")
    im.add_argument("--catalog", default="", help="可选：写入另一个 catalog 路径（用于演练）")
    im.set_defaults(func=cmd_import_sponsor)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        args = parser.parse_args(["--root", args.root, "verify"])
    try:
        return int(args.func(args))
    except GuardError as e:
        print(f"OWNER_GUARD ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())