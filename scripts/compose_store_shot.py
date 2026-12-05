#!/usr/bin/env python3
"""Compose a store listing screenshot: brand background + title + framed capture."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def parse_size(value: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)x(\d+)", value.strip().lower())
    if not m:
        raise argparse.ArgumentTypeError("size must look like 1206x2622")
    return int(m.group(1)), int(m.group(2))


def parse_color(value: str) -> tuple[int, int, int]:
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        raise argparse.ArgumentTypeError("color must be #RRGGBB")
    return tuple(int(v[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def gradient_bg(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size, top)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=color)
    return img


def round_resize(im: Image.Image, max_w: int, max_h: int, radius: int) -> Image.Image:
    im = im.convert("RGBA")
    im.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0], im.size[1]), radius=radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0))
    out.putalpha(mask)
    return out


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_centered_block(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    center_x: int,
    top: int,
    line_gap: int,
) -> int:
    y = top
    for line in lines:
        w = draw.textlength(line, font=font)
        draw.text((center_x - w / 2, y), line, font=font, fill=fill)
        bbox = font.getbbox(line)
        y += (bbox[3] - bbox[1]) + line_gap
    return y


def add_device_chrome(content: Image.Image, device: str, bezel: int, accent: tuple[int, int, int]) -> Image.Image:
    cw, ch = content.size
    outer_w, outer_h = cw + bezel * 2, ch + bezel * 2
    frame = Image.new("RGBA", (outer_w, outer_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(frame)
    radius = max(48, bezel * 3)
    draw.rounded_rectangle((0, 0, outer_w - 1, outer_h - 1), radius=radius, fill=(12, 14, 18, 255))
    inner = content.copy()
    frame.paste(inner, (bezel, bezel), inner)

    if device == "iphone":
        # Dynamic Island
        island_w, island_h = int(cw * 0.28), max(28, bezel)
        ix = (outer_w - island_w) // 2
        iy = bezel // 2 + 8
        draw.rounded_rectangle((ix, iy, ix + island_w, iy + island_h), radius=island_h // 2, fill=(0, 0, 0, 255))
    elif device == "android":
        # thin accent punch-hole
        r = max(10, bezel // 2)
        cx, cy = outer_w // 2, bezel // 2 + r + 4
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 255))
        draw.ellipse((cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2), fill=(*accent, 180))

    return frame


def compose(
    capture: Path,
    out: Path,
    size: tuple[int, int],
    title: str,
    subtitle: str,
    bg: tuple[int, int, int],
    accent: tuple[int, int, int],
    device: str,
) -> None:
    w, h = size
    # Slightly darker bottom for depth
    bottom = tuple(max(0, c - 30) for c in bg)
    canvas = gradient_bg(size, bg, bottom)  # type: ignore[arg-type]
    draw = ImageDraw.Draw(canvas)

    margin = int(w * 0.07)
    title_font = load_font(max(52, w // 14), bold=True)
    sub_font = load_font(max(28, w // 28), bold=False)

    title_lines = wrap_text(draw, title, title_font, w - margin * 2)
    sub_lines = wrap_text(draw, subtitle, sub_font, w - margin * 2)

    y = int(h * 0.06)
    y = draw_centered_block(draw, title_lines, title_font, (255, 255, 255), w // 2, y, 12)
    y += 10
    # accent underline
    uw = int(w * 0.12)
    draw.rounded_rectangle((w // 2 - uw // 2, y, w // 2 + uw // 2, y + 8), radius=4, fill=accent)
    y += 28
    y = draw_centered_block(draw, sub_lines, sub_font, (220, 228, 240), w // 2, y, 8)

    cap = Image.open(capture)
    max_device_w = int(w * 0.78)
    max_device_h = int(h * 0.62)
    radius = max(36, w // 30)
    rounded = round_resize(cap, max_device_w - 40, max_device_h - 40, radius=radius)
    bezel = max(14, w // 70)
    framed = add_device_chrome(rounded, device=device, bezel=bezel, accent=accent)

    # shadow
    shadow = Image.new("RGBA", (framed.size[0] + 40, framed.size[1] + 40), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        (20, 24, framed.size[0] + 20, framed.size[1] + 28),
        radius=radius + bezel,
        fill=(0, 0, 0, 110),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))

    dx = (w - framed.size[0]) // 2
    dy = max(y + int(h * 0.03), int(h * 0.32))
    # If still overflowing, push up slightly
    if dy + framed.size[1] > h - 40:
        dy = h - framed.size[1] - 40

    base = canvas.convert("RGBA")
    base.alpha_composite(shadow, (dx - 20, dy - 16))
    base.alpha_composite(framed, (dx, dy))

    final = base.convert("RGB")
    out.parent.mkdir(parents=True, exist_ok=True)
    final.save(out, format="PNG", optimize=True)
    print(f"Wrote {out} ({final.size[0]}x{final.size[1]})")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capture", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--size", type=parse_size, default="1206x2622")
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="")
    p.add_argument("--bg", type=parse_color, default="#0B1B33")
    p.add_argument("--accent", type=parse_color, default="#00C2A8")
    p.add_argument("--device", choices=("iphone", "android", "ipad", "none"), default="iphone")
    args = p.parse_args()
    compose(
        capture=args.capture,
        out=args.out,
        size=args.size,
        title=args.title,
        subtitle=args.subtitle,
        bg=args.bg,
        accent=args.accent,
        device=args.device,
    )


if __name__ == "__main__":
    main()
