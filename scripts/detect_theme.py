#!/usr/bin/env python3
"""Detect app brand colors and name from a project tree for store screenshot composition."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
SKIP_DIRS = {
    "node_modules",
    ".git",
    "dist",
    "build",
    ".next",
    "ios",
    "android",
    "Pods",
    "coverage",
    "__pycache__",
    ".expo",
    "Store-Assets",
    "vendor",
}

# Keys that usually mean brand / UI chrome
PRIMARY_HINTS = re.compile(
    r"(primary|brand|accent|tint|secondary|highlight|cta|action)",
    re.I,
)
BG_HINTS = re.compile(
    r"(background|bg|surface|canvas|splash|dark|navy|midnight|hero)",
    re.I,
)
NAME_KEYS = ("name", "slug", "displayName", "label")


def normalize_hex(value: str) -> str | None:
    v = value.strip().lstrip("#")
    if len(v) == 8:  # drop alpha
        v = v[:6]
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        return None
    try:
        int(v, 16)
    except ValueError:
        return None
    return f"#{v.upper()}"


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def chan(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    R, G, B = chan(r), chan(g), chan(b)
    return 0.2126 * R + 0.7152 * G + 0.0722 * B


def is_near_neutral(hex_color: str) -> bool:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return max(r, g, b) - min(r, g, b) < 18


def walk_files(root: Path) -> list[Path]:
    wanted_suffix = {
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        ".json",
        ".css",
        ".scss",
        ".mjs",
        ".cjs",
        ".kt",
        ".swift",
        ".xml",
        ".dart",
    }
    wanted_names = {
        "app.json",
        "app.config.js",
        "app.config.ts",
        "colors.ts",
        "colors.js",
        "Colors.ts",
        "theme.ts",
        "theme.js",
        "tailwind.config.js",
        "tailwind.config.ts",
        "tailwind.config.cjs",
    }
    out: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.name in wanted_names or path.suffix.lower() in wanted_suffix:
            # Keep theme-ish paths preferred later; still collect broadly but cap
            out.append(path)
    # Prefer likely theme files first
    def score(p: Path) -> tuple[int, int]:
        name = p.name.lower()
        path_s = str(p).lower()
        s = 0
        if "theme" in name or "color" in name:
            s += 50
        if "tailwind" in name:
            s += 40
        if name.startswith("app."):
            s += 45
        if "brand" in path_s:
            s += 30
        return (-s, len(path_s))

    out.sort(key=score)
    return out[:80]


def extract_labeled_hexes(text: str) -> tuple[list[str], list[str], list[str]]:
    """Return (primary_like, bg_like, all)."""
    primary: list[str] = []
    bg: list[str] = []
    all_hex: list[str] = []

    # key: '#hex' or key = "#hex"
    for m in re.finditer(
        r"([A-Za-z0-9_-]{2,40})\s*[:=]\s*['\"]?(#[0-9A-Fa-f]{3,8})['\"]?",
        text,
    ):
        key, raw = m.group(1), m.group(2)
        hx = normalize_hex(raw)
        if not hx:
            continue
        all_hex.append(hx)
        if PRIMARY_HINTS.search(key):
            primary.append(hx)
        if BG_HINTS.search(key):
            bg.append(hx)

    # CSS variables
    for m in re.finditer(
        r"--([A-Za-z0-9_-]*(?:primary|accent|brand|background|bg|surface)[A-Za-z0-9_-]*)\s*:\s*(#[0-9A-Fa-f]{3,8})",
        text,
        re.I,
    ):
        key, raw = m.group(1), m.group(2)
        hx = normalize_hex(raw)
        if not hx:
            continue
        all_hex.append(hx)
        if PRIMARY_HINTS.search(key):
            primary.append(hx)
        if BG_HINTS.search(key):
            bg.append(hx)

    for raw in HEX_RE.findall(text):
        hx = normalize_hex(raw)
        if hx:
            all_hex.append(hx)

    return primary, bg, all_hex


def read_app_json(root: Path) -> tuple[str | None, str | None, list[str]]:
    name = None
    tagline = None
    colors: list[str] = []
    for candidate in (root / "app.json", root / "app.config.json"):
        if not candidate.exists():
            continue
        try:
            data = json.loads(candidate.read_text(encoding="utf-8", errors="ignore"))
        except json.JSONDecodeError:
            continue
        expo = data.get("expo", data)
        if isinstance(expo, dict):
            name = name or expo.get("name") or expo.get("slug")
            for key in ("primaryColor",):
                if expo.get(key):
                    hx = normalize_hex(str(expo[key]))
                    if hx:
                        colors.append(hx)
            splash = expo.get("splash") or {}
            if isinstance(splash, dict) and splash.get("backgroundColor"):
                hx = normalize_hex(str(splash["backgroundColor"]))
                if hx:
                    colors.append(hx)
            android = expo.get("android") or {}
            if isinstance(android, dict) and android.get("adaptiveIcon"):
                ai = android["adaptiveIcon"]
                if isinstance(ai, dict) and ai.get("backgroundColor"):
                    hx = normalize_hex(str(ai["backgroundColor"]))
                    if hx:
                        colors.append(hx)
            desc = expo.get("description")
            if isinstance(desc, str) and desc.strip():
                tagline = desc.strip().split(".")[0][:80]
        break

    # package.json name fallback
    pkg = root / "package.json"
    if pkg.exists() and not name:
        try:
            pdata = json.loads(pkg.read_text(encoding="utf-8", errors="ignore"))
            name = pdata.get("name")
            if not tagline and isinstance(pdata.get("description"), str):
                tagline = pdata["description"].strip().split(".")[0][:80]
        except json.JSONDecodeError:
            pass
    return name, tagline, colors


def pick_accent(primaries: list[str], all_hex: list[str]) -> str:
    for c in primaries:
        if not is_near_neutral(c) and luminance(c) < 0.85:
            return c
    colorful = [c for c in all_hex if not is_near_neutral(c) and 0.08 < luminance(c) < 0.85]
    if colorful:
        return Counter(colorful).most_common(1)[0][0]
    return "#00C2A8"


def pick_bg(bgs: list[str], all_hex: list[str], accent: str) -> str:
    for c in bgs:
        if luminance(c) < 0.45:
            return c
    darks = [c for c in all_hex if luminance(c) < 0.25]
    if darks:
        return Counter(darks).most_common(1)[0][0]
    # Derive a dark companion from accent
    h = accent.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"#{max(r // 5, 8):02X}{max(g // 5, 12):02X}{max(b // 4, 24):02X}"


def detect(root: Path) -> dict:
    app_name, tagline, seed_colors = read_app_json(root)
    primaries: list[str] = []
    bgs: list[str] = list(seed_colors)
    all_hex: list[str] = list(seed_colors)
    sources: list[str] = []

    for path in walk_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if len(text) > 400_000:
            continue
        p, b, a = extract_labeled_hexes(text)
        if p or b or ("theme" in path.name.lower() or "color" in path.name.lower()):
            if p or b:
                sources.append(str(path.relative_to(root)))
            primaries.extend(p)
            bgs.extend(b)
            all_hex.extend(a)

    accent = pick_accent(primaries, all_hex)
    bg = pick_bg(bgs, all_hex, accent)
    primary = primaries[0] if primaries else accent

    return {
        "app_root": str(root.resolve()),
        "app_name": app_name or root.name,
        "tagline": tagline or "",
        "bg": bg,
        "accent": accent,
        "primary": primary,
        "sources": sources[:12],
        "fallback_used": not bool(primaries or bgs or seed_colors),
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("app_root", type=Path, help="Path to the app project root")
    p.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = p.parse_args()
    root = args.app_root
    if not root.exists():
        print(f"error: path not found: {root}", file=sys.stderr)
        sys.exit(1)
    result = detect(root.resolve())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"app_name: {result['app_name']}")
        print(f"tagline:  {result['tagline'] or '(none)'}")
        print(f"bg:       {result['bg']}")
        print(f"accent:   {result['accent']}")
        print(f"primary:  {result['primary']}")
        if result["fallback_used"]:
            print("note:     no theme colors found — using defaults")
        elif result["sources"]:
            print("sources:")
            for s in result["sources"]:
                print(f"  - {s}")


if __name__ == "__main__":
    main()
