#!/usr/bin/env python3
"""Generate 4K GTA VI / Vice City-inspired wallpapers using SVG + ImageMagick/librsvg."""

import math
import os
import subprocess
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "wallpapers"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def palm_tree_svg(x: float, y: float, scale: float, flip: bool = False, color: str = "#090414") -> str:
    sx = -scale if flip else scale
    # Trunk curve + 7 tropical fronds
    return f'''
    <g transform="translate({x},{y}) scale({sx},{scale})" fill="{color}">
      <path d="M -14 0 Q 10 -220 48 -420 L 66 -418 Q 32 -220 14 0 Z"/>
      <path d="M 55 -415 Q -30 -465 -140 -400 Q -55 -420 45 -402 Z"/>
      <path d="M 55 -415 Q -10 -515 -115 -505 Q -25 -478 48 -405 Z"/>
      <path d="M 55 -415 Q 55 -535 -35 -570 Q 25 -500 52 -408 Z"/>
      <path d="M 58 -415 Q 130 -530 225 -485 Q 140 -485 60 -406 Z"/>
      <path d="M 60 -415 Q 170 -465 255 -375 Q 160 -415 62 -402 Z"/>
      <path d="M 58 -410 Q 155 -380 215 -285 Q 135 -345 58 -398 Z"/>
      <path d="M 50 -410 Q -40 -385 -110 -305 Q -35 -355 48 -398 Z"/>
    </g>'''


def skyline_svg(y_base: int, color: str) -> str:
    buildings = [
        (300, 90, 260), (410, 65, 190), (490, 110, 340), (620, 75, 230),
        (710, 120, 410), (850, 80, 280), (950, 95, 320), (1065, 70, 200),
        (1155, 130, 370), (1305, 85, 250), (1410, 105, 310), (2420, 100, 290),
        (2540, 80, 220), (2640, 125, 390), (2785, 90, 260), (2895, 110, 340),
        (3025, 75, 210), (3120, 130, 360), (3270, 85, 240), (3375, 100, 300),
    ]
    rects = []
    for x, w, h in buildings:
        rects.append(f'<rect x="{x}" y="{y_base - h}" width="{w}" height="{h}" fill="{color}"/>')
        # Subtle neon window accent
        rects.append(f'<rect x="{x + 8}" y="{y_base - h + 14}" width="{w - 16}" height="3" fill="#FF4FA3" opacity="0.45"/>')
        rects.append(f'<rect x="{x + 8}" y="{y_base - h + 28}" width="{w - 16}" height="2" fill="#00E5FF" opacity="0.35"/>')
    return "\n".join(rects)


def write_sunset_svg(path: Path) -> None:
    sun_cx, sun_cy, sun_r = 1920, 1120, 430
    scanlines = []
    for i in range(9):
        ly = sun_cy + 40 + i * 44
        lh = 10 + i * 3
        scanlines.append(f'<rect x="{sun_cx - sun_r - 10}" y="{ly}" width="{(sun_r + 10)*2}" height="{lh}" fill="#1C0933"/>')

    stars = []
    for i in range(70):
        sx = (i * 547 + 131) % 3840
        sy = (i * 293 + 47) % 850
        sr = 1.5 + (i % 3) * 0.9
        op = 0.25 + (i % 5) * 0.12
        stars.append(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#FFFFFF" opacity="{op:.2f}"/>')

    water_lines = []
    for i in range(28):
        wy = 1430 + i * 26
        ww = max(120, 920 - i * 24 + (i % 3) * 70)
        wx = 1920 - ww / 2 + math.sin(i * 1.4) * 35
        col = "#FF4FA3" if i % 2 == 0 else "#00E5FF"
        op = max(0.08, 0.55 - i * 0.015)
        water_lines.append(f'<rect x="{wx:.1f}" y="{wy}" width="{ww:.1f}" height="4" rx="2" fill="{col}" opacity="{op:.2f}"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="3840" height="2160" viewBox="0 0 3840 2160">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0B0618"/>
      <stop offset="32%" stop-color="#280D47"/>
      <stop offset="52%" stop-color="#6D28D9"/>
      <stop offset="64%" stop-color="#FF4FA3"/>
      <stop offset="72%" stop-color="#FF8A3D"/>
      <stop offset="100%" stop-color="#090414"/>
    </linearGradient>
    <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFE082"/>
      <stop offset="45%" stop-color="#FF8A3D"/>
      <stop offset="100%" stop-color="#FF4FA3"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="50%" cy="52%" r="45%">
      <stop offset="0%" stop-color="#FF4FA3" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#6D28D9" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#0B0618" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ocean" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#220A3D"/>
      <stop offset="30%" stop-color="#120624"/>
      <stop offset="100%" stop-color="#070310"/>
    </linearGradient>
  </defs>
  <rect width="3840" height="2160" fill="url(#sky)"/>
  {"".join(stars)}
  <rect width="3840" height="2160" fill="url(#sunGlow)"/>
  <circle cx="{sun_cx}" cy="{sun_cy}" r="{sun_r}" fill="url(#sun)"/>
  {"".join(scanlines)}
  {skyline_svg(1405, "#110622")}
  <rect x="0" y="1400" width="3840" height="760" fill="url(#ocean)"/>
  <line x1="0" y1="1400" x2="3840" y2="1400" stroke="#00E5FF" stroke-width="3" opacity="0.65"/>
  {"".join(water_lines)}
  {palm_tree_svg(180, 2160, 2.35, flip=False, color="#070310")}
  {palm_tree_svg(560, 2160, 1.55, flip=False, color="#0B0518")}
  {palm_tree_svg(3660, 2160, 2.35, flip=True, color="#070310")}
  {palm_tree_svg(3260, 2160, 1.55, flip=True, color="#0B0518")}
</svg>'''
    path.write_text(svg)


def write_night_svg(path: Path) -> None:
    grid_lines = []
    # Perspective horizon grid
    horizon_y = 1360
    for i in range(-18, 19):
        x_bottom = 1920 + i * 240
        x_top = 1920 + i * 42
        grid_lines.append(f'<line x1="{x_top}" y1="{horizon_y}" x2="{x_bottom}" y2="2160" stroke="#6D28D9" stroke-width="2" opacity="0.45"/>')
    for j in range(1, 16):
        t = (j / 15.0) ** 1.85
        gy = horizon_y + t * (2160 - horizon_y)
        col = "#00E5FF" if j % 3 == 0 else "#FF4FA3"
        grid_lines.append(f'<line x1="0" y1="{gy:.1f}" x2="3840" y2="{gy:.1f}" stroke="{col}" stroke-width="2" opacity="0.32"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="3840" height="2160" viewBox="0 0 3840 2160">
  <defs>
    <linearGradient id="nightSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#06030E"/>
      <stop offset="50%" stop-color="#130826"/>
      <stop offset="65%" stop-color="#2B104E"/>
      <stop offset="100%" stop-color="#070310"/>
    </linearGradient>
    <radialGradient id="neonMist" cx="50%" cy="62%" r="48%">
      <stop offset="0%" stop-color="#FF4FA3" stop-opacity="0.35"/>
      <stop offset="45%" stop-color="#00E5FF" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#06030E" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="3840" height="2160" fill="url(#nightSky)"/>
  <rect width="3840" height="2160" fill="url(#neonMist)"/>
  {skyline_svg(1360, "#0A0416")}
  <rect x="0" y="1360" width="3840" height="800" fill="#080312" opacity="0.9"/>
  {"".join(grid_lines)}
  <line x1="0" y1="1360" x2="3840" y2="1360" stroke="#FF4FA3" stroke-width="4" opacity="0.85"/>
  {palm_tree_svg(140, 2160, 2.2, flip=False, color="#05020C")}
  {palm_tree_svg(3700, 2160, 2.2, flip=True, color="#05020C")}
</svg>'''
    path.write_text(svg)


def render(svg_path: Path, out_path: Path, resize: str | None = None) -> None:
    cmd = ["magick", str(svg_path)]
    if resize:
        cmd.extend(["-resize", resize])
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        cmd.extend(["-quality", "94"])
    cmd.append(str(out_path))
    subprocess.check_call(cmd)


def main() -> None:
    sunset_svg = OUT_DIR / "vice-sunset-4k.svg"
    night_svg = OUT_DIR / "vice-night-4k.svg"
    write_sunset_svg(sunset_svg)
    write_night_svg(night_svg)

    render(sunset_svg, OUT_DIR / "vice-sunset-4k.png")
    render(night_svg, OUT_DIR / "vice-night-4k.png")
    render(night_svg, OUT_DIR / "vice-warp-bg.jpg", resize="1920x1080")
    print("Generated wallpapers in", OUT_DIR)


if __name__ == "__main__":
    main()
