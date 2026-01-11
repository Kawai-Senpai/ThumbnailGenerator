from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from thumbnail_generator.core.fs import iter_image_files, make_output_path
from thumbnail_generator.core.models import BatchResult, JobSpec
from thumbnail_generator.core.optimizer import save_with_optimization, strip_metadata
from thumbnail_generator.core.thumbnailer import apply_overlay, draw_number, open_image, resize_to_spec


def _resolve_output_extension(output_format: str, source_path: Path) -> str:
    fmt = output_format.lower()
    if fmt == "keep":
        return source_path.suffix.lstrip(".")
    return fmt


def process_folder(spec: JobSpec) -> BatchResult:
    files = iter_image_files(spec.input_dir, spec.recursive)
    failures: list[str] = []
    saved = 0

    for idx, path in enumerate(files, start=1):
        try:
            img = open_image(path)

            needs_rgba = spec.resize is not None or spec.overlay is not None or spec.numbering.enabled
            if spec.resize is not None:
                img = resize_to_spec(img, spec.resize)
            elif needs_rgba:
                img = img.convert("RGBA")

            if spec.overlay is not None:
                img = apply_overlay(img, spec.overlay)

            if spec.numbering.enabled:
                img = draw_number(img, spec.numbering.start + (idx - 1), spec.numbering)

            if spec.strip_metadata:
                img = strip_metadata(img)

            out_ext = _resolve_output_extension(spec.output_format, path)
            out_path = make_output_path(
                input_path=path,
                input_root=spec.input_dir,
                output_root=spec.output_dir,
                suffix=spec.filename_suffix,
                output_ext=out_ext,
            )

            warning = None
            if spec.output_format.lower() == "keep":
                ext = path.suffix.lower()
                if ext in {".jpg", ".jpeg"}:
                    effective_fmt = "jpeg"
                elif ext == ".png":
                    effective_fmt = "png"
                elif ext == ".webp":
                    effective_fmt = "webp"
                else:
                    effective_fmt = "png"

                # Save with conversions appropriate for the effective format.
                no_opt = replace(spec.optimize, enabled=False)
                _, warning = save_with_optimization(
                    img,
                    out_path,
                    effective_fmt,
                    no_opt,
                    background_for_flatten=spec.background_for_flatten,
                )
            else:
                _, warning = save_with_optimization(
                    img,
                    out_path,
                    spec.output_format,
                    spec.optimize,
                    background_for_flatten=spec.background_for_flatten,
                )
            saved += 1
            if warning:
                failures.append(f"{path}: {warning}")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{path}: {exc}")

        if idx % 10 == 0:
            print(f"Processed {idx}/{len(files)}")

    return BatchResult(processed=len(files), saved=saved, failures=failures)
