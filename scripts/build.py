#!/usr/bin/env python3
"""Build the Coral Drift theme XPI from src/."""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def zip_dir(src: Path, out: Path) -> None:
    """Zip src into out, atomically.

    Firefox memory-maps an XPI that was loaded as a temporary add-on
    (about:debugging) and reads images from it lazily. Rewriting that file in
    place makes later reads (e.g. the dark-mode images on the first switch to
    dark mode) fall outside the shrunken file and crashes Firefox with
    KERN_MEMORY_ERROR. So write a new file and rename it over the old one: the
    running Firefox keeps the old inode, and a reload picks up the new one.
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(src.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(src)
            if any(part.startswith(".") or part == "__pycache__" for part in rel.parts):
                continue
            archive.write(path, rel)
    os.replace(tmp, out)


def main() -> None:
    zip_dir(ROOT / "src", DIST / "Coral-Drift.xpi")
    print("Built dist/Coral-Drift.xpi")


if __name__ == "__main__":
    main()
