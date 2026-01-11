from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ResizeSpec:
    width: int
    height: int
    fit_mode: str = "cover"  # cover | contain
    background: str = "#000000"


@dataclass(frozen=True)
class OverlaySpec:
    path: Path
    mode: str = "scale_to_canvas"  # scale_to_canvas | none
    opacity: float = 1.0


@dataclass(frozen=True)
class NumberingSpec:
    enabled: bool = False
    start: int = 1
    position: str = "bottom-right"  # top-left | top-right | bottom-left | bottom-right | center
    margin: int = 24
    font_size: int = 0  # 0 = auto
    fill: str = "#ffffff"
    stroke_fill: str = "#000000"
    stroke_width: int = 4
    font_path: Path | None = None


@dataclass(frozen=True)
class OptimizeSpec:
    enabled: bool = True
    max_bytes: int = 2 * 1024 * 1024
    jpeg_quality_start: int = 92
    jpeg_quality_min: int = 30
    allow_format_change_to_jpeg: bool = True


@dataclass(frozen=True)
class JobSpec:
    input_dir: Path
    output_dir: Path
    recursive: bool = False
    output_format: str = "jpeg"  # jpeg | png | webp | keep (metadata-only mode)
    resize: ResizeSpec | None = None
    overlay: OverlaySpec | None = None
    numbering: NumberingSpec = NumberingSpec(enabled=False)
    optimize: OptimizeSpec = OptimizeSpec(enabled=True)
    strip_metadata: bool = True
    filename_suffix: str = "_thumb"
    background_for_flatten: str = "#000000"


@dataclass(frozen=True)
class BatchResult:
    processed: int
    saved: int
    failures: list[str]
