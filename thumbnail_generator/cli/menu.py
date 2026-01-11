from __future__ import annotations

from pathlib import Path

from thumbnail_generator.cli.prompts import (
    YoutubePreset,
    prompt_choice,
    prompt_existing_dir,
    prompt_existing_file,
    prompt_int,
    prompt_output_dir,
    prompt_text,
    prompt_yes_no,
)
from thumbnail_generator.core.batch import process_folder
from thumbnail_generator.core.models import (
    JobSpec,
    NumberingSpec,
    OptimizeSpec,
    OverlaySpec,
    ResizeSpec,
)


def _print_header() -> None:
    print("\n=== ThumbnailGenerator ===")
    print("Menu-driven batch thumbnail generation + optimization")


def _menu_choice() -> str:
    return prompt_choice(
        "\nWhat do you want to do?",
        [
            "Generate thumbnails (overlay mode)",
            "Optimize existing images (YouTube preset)",
            "Strip EXIF/metadata (copy to output)",
            "Exit",
        ],
        default="Generate thumbnails (overlay mode)",
    )


def _prompt_common_io() -> tuple[Path, Path, bool]:
    input_dir = prompt_existing_dir("Input folder")
    output_dir = prompt_output_dir("Output folder")
    recursive = prompt_yes_no("Include subfolders?", default=False)
    return input_dir, output_dir, recursive


def _prompt_numbering() -> NumberingSpec:
    enabled = prompt_yes_no("Add numbering on the thumbnail?", default=False)
    if not enabled:
        return NumberingSpec(enabled=False)

    position = prompt_choice(
        "Number position",
        ["top-left", "top-right", "bottom-left", "bottom-right", "center"],
        default="bottom-right",
    )
    start = prompt_int("Start number", default=1, min_value=1)
    margin = prompt_int("Margin (px)", default=24, min_value=0)
    font_size = prompt_int("Font size (px, 0 = auto)", default=0, min_value=0)
    fill = prompt_text("Text color (hex, e.g. #ffffff)", default="#ffffff")
    stroke = prompt_text("Stroke color (hex)", default="#000000")
    stroke_width = prompt_int("Stroke width (px)", default=4, min_value=0)
    font_path_raw = prompt_text(
        "Font path (optional, press Enter to auto)",
        default="",
    )
    font_path = Path(font_path_raw).expanduser() if font_path_raw.strip() else None

    return NumberingSpec(
        enabled=True,
        start=start,
        position=position,
        margin=margin,
        font_size=font_size,
        fill=fill,
        stroke_fill=stroke,
        stroke_width=stroke_width,
        font_path=font_path,
    )


def _prompt_optimize(youtube_defaults: bool) -> OptimizeSpec:
    if youtube_defaults:
        enabled = prompt_yes_no("Apply YouTube size optimization by default?", default=True)
        if not enabled:
            return OptimizeSpec(enabled=False)
        max_bytes = prompt_int("Max file size (bytes)", default=YoutubePreset().max_bytes, min_value=1024)
        return OptimizeSpec(enabled=True, max_bytes=max_bytes)

    enabled = prompt_yes_no("Optimize file size?", default=True)
    if not enabled:
        return OptimizeSpec(enabled=False)
    max_bytes = prompt_int("Max file size (bytes)", default=2 * 1024 * 1024, min_value=1024)
    return OptimizeSpec(enabled=True, max_bytes=max_bytes)


def _generate_thumbnails_overlay() -> None:
    print("\n--- Generate thumbnails (overlay mode) ---")
    input_dir, output_dir, recursive = _prompt_common_io()
    overlay_path = prompt_existing_file("Overlay image (PNG recommended)")

    overlay_mode = prompt_choice(
        "Overlay scaling mode",
        ["scale_to_canvas", "fit_width", "fit_height", "center_original"],
        default="scale_to_canvas",
    )
    overlay_opacity = prompt_int("Overlay opacity (0-100)", default=100, min_value=0)

    preset = YoutubePreset()
    width = prompt_int("Thumbnail width", default=preset.width, min_value=16)
    height = prompt_int("Thumbnail height", default=preset.height, min_value=16)
    fit_mode = prompt_choice("Resize mode", ["cover", "contain"], default="cover")
    background = prompt_text("Background color (for contain/alpha flatten)", default="#000000")
    output_format = prompt_choice("Output format", ["jpeg", "png", "webp"], default="jpeg")

    numbering = _prompt_numbering()
    optimize = _prompt_optimize(youtube_defaults=True)
    strip_metadata = prompt_yes_no("Strip EXIF/metadata?", default=True)

    spec = JobSpec(
        input_dir=input_dir,
        output_dir=output_dir,
        recursive=recursive,
        output_format=output_format,
        resize=ResizeSpec(width=width, height=height, fit_mode=fit_mode, background=background),
        overlay=OverlaySpec(path=overlay_path, mode=overlay_mode, opacity=overlay_opacity / 100.0),
        numbering=numbering,
        optimize=optimize,
        strip_metadata=strip_metadata,
        filename_suffix="_thumb",
    )

    result = process_folder(spec)
    print("\nDone.")
    print(f"Processed: {result.processed}")
    print(f"Saved:     {result.saved}")
    print(f"Failed:    {len(result.failures)}")
    if result.failures:
        print("\nFailures:")
        for f in result.failures[:20]:
            print(f"- {f}")
        if len(result.failures) > 20:
            print(f"... ({len(result.failures) - 20} more)")


def _optimize_existing_images() -> None:
    print("\n--- Optimize existing images (YouTube preset) ---")
    input_dir, output_dir, recursive = _prompt_common_io()
    preset = YoutubePreset()
    width = prompt_int("Max width", default=preset.width, min_value=16)
    height = prompt_int("Max height", default=preset.height, min_value=16)
    max_bytes = prompt_int("Max file size (bytes)", default=preset.max_bytes, min_value=1024)
    output_format = prompt_choice("Output format", ["jpeg", "png", "webp"], default="jpeg")
    background = prompt_text("Background color (for alpha->JPEG)", default="#000000")
    strip_metadata = prompt_yes_no("Strip EXIF/metadata?", default=True)

    spec = JobSpec(
        input_dir=input_dir,
        output_dir=output_dir,
        recursive=recursive,
        output_format=output_format,
        resize=ResizeSpec(width=width, height=height, fit_mode="contain", background=background),
        overlay=None,
        numbering=NumberingSpec(enabled=False),
        optimize=OptimizeSpec(enabled=True, max_bytes=max_bytes),
        strip_metadata=strip_metadata,
        filename_suffix="",
    )
    result = process_folder(spec)
    print("\nDone.")
    print(f"Processed: {result.processed}")
    print(f"Saved:     {result.saved}")
    print(f"Failed:    {len(result.failures)}")


def _strip_metadata_only() -> None:
    print("\n--- Strip EXIF/metadata (copy to output) ---")
    input_dir, output_dir, recursive = _prompt_common_io()
    output_format = prompt_choice("Output format", ["keep", "jpeg", "png", "webp"], default="keep")
    background = prompt_text("Background color (for alpha->JPEG)", default="#000000")

    spec = JobSpec(
        input_dir=input_dir,
        output_dir=output_dir,
        recursive=recursive,
        output_format=output_format,
        resize=None,
        overlay=None,
        numbering=NumberingSpec(enabled=False),
        optimize=OptimizeSpec(enabled=False),
        strip_metadata=True,
        filename_suffix="",
        background_for_flatten=background,
    )
    result = process_folder(spec)
    print("\nDone.")
    print(f"Processed: {result.processed}")
    print(f"Saved:     {result.saved}")
    print(f"Failed:    {len(result.failures)}")


def run_menu() -> None:
    while True:
        try:
            _print_header()
            choice = _menu_choice()
            if choice == "Generate thumbnails (overlay mode)":
                _generate_thumbnails_overlay()
            elif choice == "Optimize existing images (YouTube preset)":
                _optimize_existing_images()
            elif choice == "Strip EXIF/metadata (copy to output)":
                _strip_metadata_only()
            else:
                print("Bye.")
                return
        except KeyboardInterrupt:
            print("\nCancelled. Returning to menu...")
