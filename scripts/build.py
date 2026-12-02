#!/usr/bin/env python3
"""Build the Coral Drift theme XPI from src/."""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def zip_dir(src: Path, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(src.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(src)
            if any(part.startswith(".") or part == "__pycache__" for part in rel.parts):
                continue
            archive.write(path, rel)


def main() -> None:
    zip_dir(ROOT / "src", DIST / "Coral-Drift.xpi")
    print("Built dist/Coral-Drift.xpi")


if __name__ == "__main__":
    main()
