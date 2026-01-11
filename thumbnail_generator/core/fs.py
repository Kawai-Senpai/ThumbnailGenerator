from __future__ import annotations

from pathlib import Path
from typing import Iterable


DEFAULT_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def iter_image_files(root: Path, recursive: bool, extensions: set[str] | None = None) -> list[Path]:
    exts = {e.lower() for e in (extensions or DEFAULT_EXTENSIONS)}
    pattern = "**/*" if recursive else "*"
    files = [p for p in root.glob(pattern) if p.is_file() and p.suffix.lower() in exts]
    files.sort(key=lambda p: str(p).lower())
    return files


def make_output_path(
    input_path: Path,
    input_root: Path,
    output_root: Path,
    suffix: str,
    output_ext: str,
) -> Path:
    rel = input_path.relative_to(input_root)
    out_dir = (output_root / rel.parent)
    out_dir.mkdir(parents=True, exist_ok=True)

    ext = output_ext if output_ext.startswith(".") else f".{output_ext}"
    return out_dir / f"{input_path.stem}{suffix}{ext}"
