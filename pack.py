#!/usr/bin/env python3
"""Build and pack this plugin into dist/<id>-v<version>.irisplugin plus dist/SHA256SUMS,
and the same files unpacked in dist/dev/ for Iris developer mode (hot reload).

    python3 pack.py               # cargo build (if plugin.json has an entry), then pack
    python3 pack.py --no-build    # pack an already built release wasm
    python3 pack.py --release-tag v0.1.0   # CI: also check the tag and the plugin id

Only needs Python 3.9+ and, for Rust plugins, cargo. The archive is byte-for-byte
reproducible: same inputs, same SHA-256.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST_LIMIT = 64 * 1024
WASM_LIMIT = 16 * 1024 * 1024
EXPANDED_LIMIT = 64 * 1024 * 1024
WASM_MAGIC = b"\x00asm\x01\x00\x00\x00"
ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)
TEMPLATE_ID_PREFIX = "yourname."


def fail(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def wasm_path() -> Path:
    meta = json.loads(
        subprocess.run(
            ["cargo", "metadata", "--no-deps", "--format-version", "1"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        ).stdout
    )
    target_dir = Path(meta["target_directory"])
    (pkg,) = meta["packages"]
    stem = pkg["name"].replace("-", "_")
    return target_dir / "wasm32-unknown-unknown" / "release" / f"{stem}.wasm"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--release-tag", help="fail unless this tag is v<version> and the id was renamed")
    args = ap.parse_args()

    raw = (ROOT / "plugin.json").read_bytes()
    if len(raw) > MANIFEST_LIMIT:
        fail("plugin.json is larger than 64 KiB")
    manifest = json.loads(raw)
    pid, version = manifest["id"], manifest["version"]
    if pid.lower().startswith("iris."):
        fail("`iris.*` ids are reserved for official plugins")
    if args.release_tag is not None:
        if args.release_tag != f"v{version}":
            fail(f"tag {args.release_tag} does not match plugin.json version {version}")
        if pid.startswith(TEMPLATE_ID_PREFIX):
            fail(f"rename the template id `{pid}` in plugin.json before releasing")

    parts = {
        "plugin.json": (
            json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        ).encode("utf-8")
    }
    if manifest.get("entry") == "plugin.wasm":
        if not args.no_build:
            subprocess.run(
                ["cargo", "build", "--locked", "--release", "--target", "wasm32-unknown-unknown"],
                cwd=ROOT, check=True,
            )
        wasm = wasm_path().read_bytes()
        if not wasm.startswith(WASM_MAGIC):
            fail("built module is not Wasm v1")
        if len(wasm) > WASM_LIMIT:
            fail("plugin.wasm is larger than 16 MiB")
        parts["plugin.wasm"] = wasm
    elif manifest.get("entry") is not None:
        fail('plugin.json `entry` must be "plugin.wasm" or null')

    assets = ROOT / "assets"
    if assets.is_dir():
        for p in sorted(assets.rglob("*")):
            if p.is_symlink():
                fail(f"{p} is a symlink")
            if p.is_file():
                parts[p.relative_to(ROOT).as_posix()] = p.read_bytes()
    if sum(len(b) for b in parts.values()) > EXPANDED_LIMIT:
        fail("package contents exceed 64 MiB")

    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    name = f"{pid}-v{version}.irisplugin"
    archive = out / name
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as zf:
        for entry, data in sorted(parts.items()):
            info = zipfile.ZipInfo(entry, ZIP_EPOCH)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (out / "SHA256SUMS").write_bytes(f"{digest}  {name}\n".encode())
    print(f"{archive.relative_to(ROOT)}  sha256 {digest}")

    dev = out / "dev"
    shutil.rmtree(dev, ignore_errors=True)
    for entry, data in parts.items():
        target = dev / entry
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"{dev.relative_to(ROOT)}/  (Iris developer mode folder)")


if __name__ == "__main__":
    main()
