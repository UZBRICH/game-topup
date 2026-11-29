"""Build the storefront CSS with the pinned Tailwind standalone CLI.

No Node.js is needed. The CLI binary is downloaded once into ``bin/`` (git-ignored) and its
SHA-256 checksum is verified against the values pinned below.

    python scripts/build_css.py            # one-off minified build (used at deploy time)
    python scripts/build_css.py --watch    # rebuild on change while developing
"""

from __future__ import annotations

import argparse
import hashlib
import platform
import stat
import subprocess
import sys
import urllib.request
from pathlib import Path

VERSION = "v4.3.5"
ROOT = Path(__file__).resolve().parent.parent
BIN_DIR = ROOT / "bin"
INPUT = ROOT / "app" / "web" / "static" / "css" / "input.css"
OUTPUT = ROOT / "app" / "web" / "static" / "css" / "app.css"

# (sys.platform prefix, normalised machine) -> (release asset, sha256)
ASSETS = {
    ("linux", "x64"): (
        "tailwindcss-linux-x64",
        "e47695cee3f0d90623a91f3939b08bdee610eb5ad99340adff9d4145b284d6cc",
    ),
    ("linux", "arm64"): (
        "tailwindcss-linux-arm64",
        "ffcd0d21dbd7c605dc12743ff0c0b47debc963c86b399674084c1c8f2c96ecad",
    ),
    ("win32", "x64"): (
        "tailwindcss-windows-x64.exe",
        "2803583268c53f4713e89943e211081fddb186c0a4a7d07b5c342c6ae853ec95",
    ),
    ("darwin", "x64"): (
        "tailwindcss-macos-x64",
        "a63702686a3ed048b3135d84a73be49ea9d47f880c9b20e54b3ef60934ad8cdf",
    ),
    ("darwin", "arm64"): (
        "tailwindcss-macos-arm64",
        "f3f4f5d1727e2b693b8f1c9a1492b5dd87008c86ea286bee1589cb458e6235fc",
    ),
}


def _platform_key() -> tuple[str, str]:
    machine = platform.machine().lower()
    arch = "arm64" if machine in {"arm64", "aarch64"} else "x64"
    for prefix in ("linux", "win32", "darwin"):
        if sys.platform.startswith(prefix):
            return prefix, arch
    raise SystemExit(f"Unsupported platform: {sys.platform}/{machine}")


def ensure_cli() -> Path:
    key = _platform_key()
    if key not in ASSETS:
        raise SystemExit(f"No pinned Tailwind CLI for {key}")
    asset, expected = ASSETS[key]
    target = BIN_DIR / f"{asset}-{VERSION}"
    if target.exists():
        return target
    BIN_DIR.mkdir(exist_ok=True)
    url = f"https://github.com/tailwindlabs/tailwindcss/releases/download/{VERSION}/{asset}"
    print(f"Downloading {url}")
    partial = target.with_suffix(".part")
    urllib.request.urlretrieve(url, partial)  # noqa: S310 - fixed https URL
    digest = hashlib.sha256(partial.read_bytes()).hexdigest()
    if digest != expected:
        partial.unlink()
        raise SystemExit(f"Checksum mismatch for {asset}: {digest}")
    partial.rename(target)
    target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--watch", action="store_true", help="rebuild when files change")
    args = parser.parse_args()
    cli = ensure_cli()
    command = [str(cli), "-i", str(INPUT), "-o", str(OUTPUT)]
    command.append("--watch") if args.watch else command.append("--minify")
    return subprocess.call(command, cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
