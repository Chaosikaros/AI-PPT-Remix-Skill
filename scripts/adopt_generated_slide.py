# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import os
from pathlib import Path

from PIL import Image


VALID_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def latest_generated_image() -> Path:
    codex_home = os.environ.get("CODEX_HOME")
    if not codex_home:
        codex_home = str(Path.home() / ".codex")
    root = Path(codex_home) / "generated_images"
    if not root.exists():
        raise SystemExit(f"Generated image directory not found: {root}")
    candidates = [
        path
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in VALID_SUFFIXES
    ]
    if not candidates:
        raise SystemExit(f"No generated images found under {root}")
    return max(candidates, key=lambda path: path.stat().st_mtime)


def parse_size(raw: str) -> tuple[int, int]:
    width, height = raw.lower().split("x", 1)
    return int(width), int(height)


def cover(img: Image.Image, width: int, height: int) -> Image.Image:
    scale = max(width / img.width, height / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - width) // 2)
    top = max(0, (resized.height - height) // 2)
    return resized.crop((left, top, left + width, top + height))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_path", type=str, help="Path to save the adopted PNG slide image.")
    parser.add_argument("--source", type=str, help="Explicit generated image path. Defaults to the latest file under CODEX_HOME/generated_images.")
    parser.add_argument("--size", type=str, default="1280x720", help="Target output size. Default: 1280x720")
    args = parser.parse_args()

    source = Path(args.source) if args.source else latest_generated_image()
    if not source.exists():
        raise SystemExit(f"Source image not found: {source}")

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = parse_size(args.size)

    with Image.open(source) as raw:
        image = raw.convert("RGB")
        fitted = cover(image, width, height)
        fitted.save(output_path, format="PNG")

    print(str(output_path))
    print(str(source))


if __name__ == "__main__":
    main()
