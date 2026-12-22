#!/usr/bin/env python3
"""Bikin docs/demo.gif dari output CLI asli.

Bukan dependensi runtime - hanya untuk maintainer yang mau membuat ulang GIF demo.
Butuh Pillow (`pip install pillow`), font DejaVu Sans Mono.

    python scripts/make_demo_gif.py            # hasil: docs/demo.gif
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "demo.gif"

W, H = 860, 470
BG = (13, 17, 23)
BAR = (22, 27, 34)
LINE = (48, 54, 61)
FG = (201, 209, 217)
GREEN = (63, 185, 80)
BLUE = (88, 166, 255)
GREY = (139, 148, 158)

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
try:
    FONT = ImageFont.truetype(FONT_PATH, 18)
    FONT_SMALL = ImageFont.truetype(FONT_PATH, 13)
except OSError:  # macOS / Windows fallback
    FONT = ImageFont.load_default()
    FONT_SMALL = FONT

FONT_B = FONT


def sh(args: list[str]) -> str:
    """Jalankan CLI asli supaya isi GIF benar-benar output program, bukan gambar tangan."""
    r = subprocess.run(
        [sys.executable, "-m", "cuankit", *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
    )
    return r.stdout.rstrip("\n")


def build_lines() -> list[tuple[str, str]]:
    nik = sh(["nik", "1", "--seed", "1"])
    return [
        ("cmd", "cuankit nik 3 --seed 1"),
        *[("out", x) for x in sh(["nik", "3", "--seed", "1"]).splitlines()],
        ("cmd", f"cuankit validate nik {nik}"),
        ("ok", sh(["validate", "nik", nik]).splitlines()[0]),
        ("dim", sh(["validate", "nik", nik]).splitlines()[1]),
        ("cmd", "cuankit phone 2 --format sql --table users --column phone --seed 3"),
        *[
            ("out", x)
            for x in sh(
                ["phone", "2", "--format", "sql", "--table", "users", "--column", "phone", "--seed", "3"]
            ).splitlines()
        ],
    ]


def render(visible: list[tuple[str, str]], cursor: bool) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # title bar
    d.rectangle([0, 0, W, 34], fill=BAR)
    d.line([0, 34, W, 34], fill=LINE)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=c)
    d.text((W / 2, 17), "cuankit · demo", font=FONT_SMALL, fill=GREY, anchor="mm")

    y = 56
    for kind, text in visible:
        if kind == "cmd":
            d.text((22, y), "$", font=FONT_B, fill=GREEN)
            d.text((44, y), text, font=FONT, fill=FG)
        elif kind == "ok":
            d.text((44, y), text, font=FONT_B, fill=GREEN)
        elif kind == "dim":
            d.text((44, y), text, font=FONT, fill=BLUE)
        else:
            d.text((44, y), text, font=FONT, fill=FG)
        y += 27
    if cursor:
        d.rectangle([22, y, 34, y + 20], fill=GREEN)
    return img


def main() -> None:
    lines = build_lines()
    frames: list[Image.Image] = []
    durations: list[int] = []
    visible: list[tuple[str, str]] = []

    for kind, text in lines:
        if kind == "cmd":
            # prompt "$ " lalu ketik per 2 karakter
            for i in range(0, len(text) + 1, 3):
                visible.append(("cmd", text[:i]))
                frames.append(render(visible, cursor=True))
                durations.append(45)
                visible.pop()
            visible.append(("cmd", text))
            frames.append(render(visible, cursor=False))
            durations.append(320)
        else:
            visible.append((kind, text))
            frames.append(render(visible, cursor=False))
            durations.append(160)

    # tahan frame terakhir diam sebentar sebelum GIF mengulang
    for _ in range(6):
        frames.append(render(visible, cursor=True))
        durations.append(400)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    # kuantisasi 48 warna -> file jauh lebih kecil, tampilan nyaris sama
    pal = frames[-1].quantize(colors=32, method=Image.MEDIANCUT, dither=Image.NONE)
    qframes = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    qframes[0].save(
        OUT,
        save_all=True,
        append_images=qframes[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"ditulis: {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB, {len(frames)} frame)")


if __name__ == "__main__":
    main()
