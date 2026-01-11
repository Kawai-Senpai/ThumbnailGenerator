# ThumbnailGenerator

A **menu-driven** Python tool to mass-generate thumbnails in different modes.

Primary workflow (your main mode):
- Choose an **input folder** containing many images
- Choose an **overlay image** (PNG recommended)
- The tool resizes each image to a target thumbnail size (default: **YouTube 1280×720**, cover-fill)
- The tool **scales the overlay to the canvas by default** and composites it on top
- Optional: draw **numbering** (1, 2, 3, …) on the thumbnails (default: off)
- Default: **strip EXIF/metadata** and **optimize to YouTube limits** (resolution + file size)

## Requirements

- Windows / macOS / Linux
- Python 3.10+ recommended

## Install

```bash
pip install -r requirements.txt
```

## Run

From the project folder:

```bash
python -m thumbnail_generator
```

Or:

```bash
python main.py
```

## Menu options

### 1) Generate thumbnails (overlay mode)

- Resizes each input image to the chosen size (default: 1280×720)
- Resize mode:
  - `cover` (default): fills the whole canvas (may crop edges)
  - `contain`: fits inside canvas (adds background bars)
- Overlay options:
  - scaling mode (default: `scale_to_canvas`)
  - opacity (0-100)
- Optional numbering:
  - position (e.g. bottom-right)
  - start number
  - font size (0 = auto)
  - colors + stroke

### 2) Optimize existing images (YouTube preset)

Batch utility to resize and compress existing images so they fit:
- Max resolution (default: 1280×720)
- Max file size (default: 2MB)
- EXIF/metadata stripped

### 3) Strip EXIF/metadata (copy to output)

Copies images to an output folder while removing EXIF/metadata. Useful when you only want the metadata removal.

## Notes

- Default output format is `jpeg` because it’s the most reliable way to hit a max file size.
- If you choose `png` or `webp`, the tool will still try, but strict max-bytes may not always be achievable without format conversion.
