# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


W = 2200
H = 1400
BG = (246, 242, 235)
PANEL = (255, 252, 247)
INK = (14, 35, 58)
MUTED = (92, 104, 118)
TEAL = (12, 128, 118)
ORANGE = (218, 96, 27)
LINE = (219, 209, 191)


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    font_dir = Path("C:/Windows/Fonts")
    candidates = {
        "bold": ["msyhbd.ttc", "simhei.ttf", "Dengb.ttf", "arialbd.ttf"],
        "regular": ["msyh.ttc", "simhei.ttf", "Deng.ttf", "arial.ttf"],
    }[kind]
    for candidate in candidates:
        path = font_dir / candidate
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


F_TITLE = font("bold", 44)
F_SUB = font("bold", 22)
F_BODY = font("regular", 20)
F_CAP = font("bold", 18)


def contain(img: Image.Image, width: int, height: int) -> Image.Image:
    copy = img.copy()
    copy.thumbnail((width, height), Image.Resampling.LANCZOS)
    return copy


def open_rgb(path: Path) -> Image.Image:
    return Image.open(path).convert("RGB")


def wrap(draw: ImageDraw.ImageDraw, text: str, max_width: int, font_obj: ImageFont.FreeTypeFont) -> list[str]:
    lines: list[str] = []
    line = ""
    for ch in text:
        if ch == "\n":
            lines.append(line)
            line = ""
            continue
        trial = line + ch
        if draw.textbbox((0, 0), trial, font=font_obj)[2] <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = ch
    if line:
        lines.append(line)
    return lines


def draw_block(draw: ImageDraw.ImageDraw, title: str, items: list[str], box: tuple[int, int, int, int], accent: tuple[int, int, int]) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=18, fill=PANEL, outline=LINE, width=2)
    draw.rounded_rectangle((x1 + 16, y1 + 14, x1 + 210, y1 + 50), radius=12, fill=accent)
    draw.text((x1 + 30, y1 + 21), title, font=F_CAP, fill=(255, 255, 255))
    y = y1 + 72
    width = x2 - x1 - 36
    for item in items:
        prefix = "- " if item else ""
        for line in wrap(draw, f"{prefix}{item}", width, F_BODY):
            if y > y2 - 28:
                return
            draw.text((x1 + 18, y), line, font=F_BODY, fill=INK if item else MUTED)
            y += 26
        y += 8


def resolve_style_path(group: dict, style_preview_dir: Path | None) -> Path | None:
    if group.get("style_slide_path"):
        return Path(group["style_slide_path"])
    if style_preview_dir and group.get("style_slide_no") is not None:
        return style_preview_dir / f"slide-{int(group['style_slide_no']):02d}.png"
    return None


def resolve_source_paths(group: dict, source_preview_dir: Path | None) -> list[Path]:
    if group.get("source_slide_paths"):
        return [Path(item) for item in group["source_slide_paths"]]
    if source_preview_dir and group.get("source_slides"):
        return [source_preview_dir / f"slide-{int(no):02d}.png" for no in group["source_slides"]]
    return []


def paste_labeled_image(canvas: Image.Image, source: Image.Image, box: tuple[int, int, int, int], caption: str, accent: tuple[int, int, int]) -> None:
    draw = ImageDraw.Draw(canvas)
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=18, fill=PANEL, outline=LINE, width=2)
    draw.rounded_rectangle((x1 + 14, y1 + 14, x1 + 260, y1 + 48), radius=10, fill=accent)
    draw.text((x1 + 28, y1 + 20), caption, font=F_CAP, fill=(255, 255, 255))
    inner = (x1 + 18, y1 + 62, x2 - 18, y2 - 18)
    fitted = contain(source, inner[2] - inner[0], inner[3] - inner[1])
    px = inner[0] + (inner[2] - inner[0] - fitted.width) // 2
    py = inner[1] + (inner[3] - inner[1] - fitted.height) // 2
    canvas.paste(fitted, (px, py))


def make_board(group: dict, style_preview_dir: Path | None, source_preview_dir: Path | None, output_dir: Path) -> None:
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    draw.text((56, 40), f"Slide {group['output_slide_no']:02d} · {group['title']}", font=F_TITLE, fill=INK)
    draw.text((58, 96), "Semantic remix board: style reference + source evidence + script guidance", font=F_SUB, fill=MUTED)

    style_path = resolve_style_path(group, style_preview_dir)
    source_paths = resolve_source_paths(group, source_preview_dir)

    if style_path and style_path.exists():
        paste_labeled_image(canvas, open_rgb(style_path), (56, 150, 1000, 780), f"Style reference · slide {group.get('style_slide_no', '?')}", TEAL)

    right_box = (1040, 150, 2144, 780)
    draw.rounded_rectangle(right_box, radius=18, fill=PANEL, outline=LINE, width=2)
    draw.rounded_rectangle((1054, 164, 1340, 198), radius=10, fill=ORANGE)
    source_label = group.get("source_slides") or group.get("source_slide_paths") or []
    draw.text((1072, 170), f"Source content reference · {source_label}", font=F_CAP, fill=(255, 255, 255))

    if source_paths:
        cols = 2 if len(source_paths) > 1 else 1
        rows = math.ceil(len(source_paths) / cols)
        gap = 18
        inner = (1058, 216, 2130, 764)
        cell_w = (inner[2] - inner[0] - gap * (cols - 1)) // cols
        cell_h = (inner[3] - inner[1] - gap * (rows - 1)) // rows
        for idx, source_path in enumerate(source_paths):
            if not source_path.exists():
                continue
            c = idx % cols
            r = idx // cols
            x1 = inner[0] + c * (cell_w + gap)
            y1 = inner[1] + r * (cell_h + gap)
            paste_labeled_image(canvas, open_rgb(source_path), (x1, y1, x1 + cell_w, y1 + cell_h), source_path.stem, ORANGE)

    blocks_y = 820
    block_gap = 20
    block_w = (W - 56 * 2 - block_gap * 2) // 3
    script_items = group.get("script_excerpt") or []
    if isinstance(script_items, str):
        script_items = [script_items]
    visible_items = group.get("visible_text") or []
    keep_items = list(group.get("must_keep") or [])
    fact_items = group.get("must_keep_facts") or []
    if fact_items:
        keep_items += ["Transcript facts:"] + fact_items
    semantic_items = group.get("semantic_rules") or []
    if semantic_items:
        keep_items += ["Semantic rules:"] + semantic_items

    draw_block(draw, "Script excerpt", script_items, (56, blocks_y, 56 + block_w, 1340), TEAL)
    draw_block(draw, "Visible text", visible_items, (56 + block_w + block_gap, blocks_y, 56 + block_w * 2 + block_gap, 1340), ORANGE)
    draw_block(draw, "Must keep / semantic rules", keep_items, (56 + (block_w + block_gap) * 2, blocks_y, 56 + block_w * 3 + block_gap * 2, 1340), TEAL)

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"slide-{int(group['output_slide_no']):02d}-board.png"
    canvas.save(out_path, quality=95)
    print(out_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest_path", type=str, help="JSON manifest path. See references/manifest-schema.md")
    parser.add_argument("--source-preview-dir", type=str, help="Directory containing rendered source slide PNGs.")
    parser.add_argument("--style-preview-dir", type=str, help="Directory containing rendered style-reference slide PNGs.")
    parser.add_argument("--output-dir", type=str, required=True, help="Directory to save reference boards.")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest_path).read_text(encoding="utf-8-sig"))
    groups = manifest.get("groups") or []
    if not groups:
        raise SystemExit("Manifest has no groups.")

    source_preview_dir = Path(args.source_preview_dir) if args.source_preview_dir else None
    style_preview_dir = Path(args.style_preview_dir) if args.style_preview_dir else None
    output_dir = Path(args.output_dir)

    for group in groups:
        if group.get("reuse_existing_image"):
            continue
        make_board(group, style_preview_dir, source_preview_dir, output_dir)


if __name__ == "__main__":
    main()
