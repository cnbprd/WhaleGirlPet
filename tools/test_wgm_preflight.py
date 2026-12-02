#!/usr/bin/env python3
"""Host-layer WGM preflight tests; no Qt, no renderer, no network."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

import pet3d_host  # noqa: E402

MAGIC = b"WGM1"
SIZE = pet3d_host.WGM_MIN_BYTES


def make_payload(root: Path, magic: bytes = MAGIC, size: int = SIZE) -> Path:
    exe = root / "whale3d.exe"
    exe.write_bytes(b"stub")
    model = root / "assets" / "models" / "whale_girl.wgm"
    model.parent.mkdir(parents=True, exist_ok=True)
    model.write_bytes(magic + b"\0" * max(0, size - len(magic)))
    return exe


def write_manifest(exe: Path, digest: str) -> None:
    (exe.parent / "content.json").write_text(
        json.dumps({"runtime_model": {"path": "assets/models/whale_girl.wgm",
                                      "sha256": digest}}),
        encoding="utf-8",
    )


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        exe = root / "whale3d.exe"
        ok, _ = pet3d_host.verify_wgm(str(exe))
        assert not ok, "missing model must fail"

        exe = make_payload(root, size=SIZE - 1)
        ok, message = pet3d_host.verify_wgm(str(exe))
        assert not ok and "过小" in message, message

        exe = make_payload(root, magic=b"NOPE")
        ok, message = pet3d_host.verify_wgm(str(exe))
        assert not ok and "魔数" in message, message

        exe = make_payload(root)
        ok, message = pet3d_host.verify_wgm(str(exe))
        assert ok and "包清单无 WGM 哈希" in message, message

        model = exe.parent / "assets" / "models" / "whale_girl.wgm"
        digest = hashlib.sha256(model.read_bytes()).hexdigest().upper()
        write_manifest(exe, digest)
        ok, message = pet3d_host.verify_wgm(str(exe))
        assert ok and "SHA256" in message, message

        write_manifest(exe, "0" * 64)
        ok, message = pet3d_host.verify_wgm(str(exe))
        assert not ok and "哈希不符" in message, message

        (exe.parent / "content.json").write_text(
            json.dumps({"files": [{"path": "assets/models/whale_girl.wgm",
                                   "sha256": digest}]}),
            encoding="utf-8",
        )
        ok, message = pet3d_host.verify_wgm(str(exe))
        assert ok and "SHA256" in message, message

        # Optional chibi body: explicit path wins and is validated by magic.
        chibi = root / "chibi.wgm"
        chibi.write_bytes(MAGIC + b"\0" * max(0, SIZE - len(MAGIC)))
        os.environ["WHALE3D_FORM2"] = str(chibi)
        assert pet3d_host.find_form2(str(exe)) == str(chibi)
        os.environ.pop("WHALE3D_FORM2", None)

        # Host.start must refuse before spawning when the model is bad.
        bad = make_payload(root, magic=b"NOPE")
        os.environ["WHALE3D_PET"] = "hosted"
        host = pet3d_host.Pet3DHost(exe=str(bad))
        assert host.start() is False
        assert host.state == "degraded" and "魔数" in host.last_error

    print("wgm_preflight_ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
