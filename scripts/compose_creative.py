#!/usr/bin/env python3
"""Compose App Store Header / Search Result and Play Feature Graphic (opaque RGB)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

# Allow running as a file: python compose_creative.py ...
sys.path.insert(0, str(Path(__file__).resolve().parent))

from compose_store_shot import (  # noqa: E402
    add_device_chrome,
    gradient_bg,
    load_font,
    parse_color,
    round_resize,
    wrap_text,
)


SIZES = {
    "header": (3840, 1646),
    "search": (3840, 2560),
    "feature": (1024, 500),
}


def compose_creative(
    kind: str,
    out: Path,
    title: str,
    subtitle: str,
    bg: tuple[int, int, int],
    accent: tuple[int, int, int],
    capture: Path | None,
) -> None:
    w, h = SIZES[kind]
    bottom = tuple(max(0, c - 35) for c in bg)
    canvas = gradient_bg((w, h), bg, bottom)  # type: ignore[arg-type]
    draw = ImageDraw.Draw(canvas)

    if kind == "feature":
        title_font = load_font(56, bold=True)
        sub_font = load_font(28, bold=False)
        left = 56
        y = 150 if not subtitle else 120
        draw.text((left, y), title, font=title_font, fill=(255, 255, 255))
        if subtitle:
            draw.text((left, y + 70), subtitle, font=sub_font, fill=(210, 220, 235))
        draw.rounded_rectangle((left, h - 90, left + 120, h - 78), radius=4, fill=accent)
        if capture and capture.exists():
            cap = round_resize(Image.open(capture), 280, 420, radius=36)
            framed = add_device_chrome(cap, device="iphone", bezel=10, accent=accent)
            canvas_rgba = canvas.convert("RGBA")
            canvas_rgba.alpha_composite(framed, (w - framed.size[0] - 40, (h - framed.size[1]) // 2))
            canvas = canvas_rgba.convert("RGB")
        else:
            canvas = canvas.convert("RGB")
    elif kind == "header":
        title_font = load_font(140, bold=True)
        sub_font = load_font(56, bold=False)
        left = 180
        y = 480
        title_lines = wrap_text(draw, title, title_font, int(w * 0.48))
        for i, line in enumerate(title_lines):
            draw.text((left, y + i * 150), line, font=title_font, fill=(255, 255, 255))
        sy = y + 150 * max(1, len(title_lines)) + 20
        draw.rounded_rectangle((left, sy, left + 160, sy + 14), radius=6, fill=accent)
        if subtitle:
            for j, line in enumerate(wrap_text(draw, subtitle, sub_font, int(w * 0.45))):
                draw.text((left, sy + 50 + j * 70), line, font=sub_font, fill=(220, 228, 240))
        canvas_rgba = canvas.convert("RGBA")
        if capture and capture.exists():
            cap = round_resize(Image.open(capture), 900, 1400, radius=64)
            framed = add_device_chrome(cap, device="iphone", bezel=22, accent=accent)
            shadow = Image.new("RGBA", (framed.size[0] + 60, framed.size[1] + 60), (0, 0, 0, 0))
            ImageDraw.Draw(shadow).rounded_rectangle(
                (20, 24, framed.size[0] + 20, framed.size[1] + 28),
                radius=80,
                fill=(0, 0, 0, 120),
            )
            shadow = shadow.filter(ImageFilter.GaussianBlur(36))
            dx = w - framed.size[0] - 220
            dy = (h - framed.size[1]) // 2 + 40
            canvas_rgba.alpha_composite(shadow, (dx - 20, dy - 10))
            canvas_rgba.alpha_composite(framed, (dx, dy))
        canvas = canvas_rgba.convert("RGB")
    else:  # search 3840x2560
        title_font = load_font(180, bold=True)
        sub_font = load_font(64, bold=False)
        lines = wrap_text(draw, title, title_font, int(w * 0.7))
        total_h = len(lines) * 200
        y = (h - total_h) // 2 - 80
        for i, line in enumerate(lines):
            tw = draw.textlength(line, font=title_font)
            draw.text(((w - tw) / 2, y + i * 200), line, font=title_font, fill=(255, 255, 255))
        uy = y + len(lines) * 200 + 20
        draw.rounded_rectangle((w // 2 - 100, uy, w // 2 + 100, uy + 16), radius=6, fill=accent)
        if subtitle:
            sw = draw.textlength(subtitle, font=sub_font)
            draw.text(((w - sw) / 2, uy + 50), subtitle, font=sub_font, fill=(220, 228, 240))
        canvas = canvas.convert("RGB")

    assert canvas.mode == "RGB"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG", optimize=True)
    print(f"Wrote {out} ({canvas.size[0]}x{canvas.size[1]}) mode={canvas.mode}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--type", choices=sorted(SIZES), required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="")
    p.add_argument("--bg", type=parse_color, default="#0B1B33")
    p.add_argument("--accent", type=parse_color, default="#00C2A8")
    p.add_argument("--capture", type=Path, default=None)
    args = p.parse_args()
    compose_creative(
        kind=args.type,
        out=args.out,
        title=args.title,
        subtitle=args.subtitle,
        bg=args.bg,
        accent=args.accent,
        capture=args.capture,
    )


if __name__ == "__main__":
    main()
