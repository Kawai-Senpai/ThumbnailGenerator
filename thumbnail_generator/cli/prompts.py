from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


def _clean_path(raw: str) -> str:
    # Handles drag-and-drop paths on Windows (often quoted).
    raw = raw.strip()
    if len(raw) >= 2 and ((raw[0] == '"' and raw[-1] == '"') or (raw[0] == "'" and raw[-1] == "'")):
        raw = raw[1:-1]
    return raw.strip()


def prompt_text(prompt: str, default: str | None = None) -> str:
    while True:
        suffix = f" [{default}]" if default is not None else ""
        value = input(f"{prompt}{suffix}: ").strip()
        if not value and default is not None:
            return default
        if value:
            return value


def prompt_yes_no(prompt: str, default: bool = False) -> bool:
    default_text = "Y/n" if default else "y/N"
    while True:
        raw = input(f"{prompt} ({default_text}): ").strip().lower()
        if not raw:
            return default
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False


def prompt_int(prompt: str, default: int | None = None, min_value: int | None = None) -> int:
    while True:
        raw = prompt_text(prompt, str(default) if default is not None else None)
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid integer.")
            continue
        if min_value is not None and value < min_value:
            print(f"Value must be >= {min_value}.")
            continue
        return value


def prompt_choice(prompt: str, choices: list[str], default: str | None = None) -> str:
    choice_map = {str(i + 1): c for i, c in enumerate(choices)}
    while True:
        print(prompt)
        for i, c in enumerate(choices, start=1):
            marker = " (default)" if default == c else ""
            print(f"  {i}. {c}{marker}")
        raw = input("Choose: ").strip()
        if not raw and default is not None:
            return default
        if raw in choice_map:
            return choice_map[raw]
        if raw in choices:
            return raw
        print("Invalid choice.")


def prompt_existing_file(prompt: str, default: Path | None = None) -> Path:
    while True:
        raw = prompt_text(prompt, str(default) if default else None)
        path = Path(_clean_path(raw))
        if path.is_file():
            return path
        print("File not found. Try again.")


def prompt_existing_dir(prompt: str, default: Path | None = None) -> Path:
    while True:
        raw = prompt_text(prompt, str(default) if default else None)
        path = Path(_clean_path(raw))
        if path.is_dir():
            return path
        print("Folder not found. Try again.")


def prompt_output_dir(prompt: str, default: Path | None = None) -> Path:
    while True:
        raw = prompt_text(prompt, str(default) if default else None)
        path = Path(_clean_path(raw))
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"Could not create folder: {exc}")
            continue
        return path


@dataclass(frozen=True)
class YoutubePreset:
    width: int = 1280
    height: int = 720
    max_bytes: int = 2 * 1024 * 1024
