#!/usr/bin/env python3
"""Build the GTA-VI-Vice icon theme overlay (Scale=1 & Scale=2 HiDPI ready).

Creates standalone (symlink-free) neon SVG icons in GTA VI Vice City palette
(#FF8A3D Sunset Orange, #FF4FA3 Neon Pink, #7C3AED Deep Purple, #00E5FF Cyan Neon)
for all Dock items, Trash (empty & full), and missing desktop app IDs, while
inheriting Sweet-Purple folders and candy-icons for the rest of the desktop.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_THEME = ROOT / "icons" / "GTA-VI-Vice"
CANDY_APPS = Path.home() / ".local" / "share" / "icons" / "candy-icons" / "apps" / "scalable"
SWEET_TRASH = Path.home() / ".local" / "share" / "icons" / "Sweet-Purple" / "Places" / "16" / "user-trash.svg"

SUBDIRS = [
    "apps/scalable",
    "apps/scalable@2x",
    "places/48",
    "places/48@2x",
    "places/16",
    "places/16@2x",
    "status/scalable",
    "status/scalable@2x",
]

INDEX_THEME = """[Icon Theme]
Name=GTA-VI-Vice
Comment=GTA VI / Vice City neon gradient icons & Sweet-Purple folders (HiDPI ready)
Inherits=Sweet-Purple,candy-icons,Yaru-magenta-dark,Adwaita,hicolor
FollowsColorScheme=true
Example=folder
Directories=apps/scalable,apps/scalable@2x,places/48,places/48@2x,places/16,places/16@2x,status/scalable,status/scalable@2x

[apps/scalable]
Size=64
Context=Applications
MinSize=8
MaxSize=512
Type=Scalable
Scale=1

[apps/scalable@2x]
Size=64
Context=Applications
MinSize=8
MaxSize=512
Type=Scalable
Scale=2

[places/48]
Size=48
Context=Places
MinSize=24
MaxSize=512
Type=Scalable
Scale=1

[places/48@2x]
Size=48
Context=Places
MinSize=24
MaxSize=512
Type=Scalable
Scale=2

[places/16]
Size=16
Context=Places
MinSize=8
MaxSize=32
Type=Scalable
Scale=1

[places/16@2x]
Size=16
Context=Places
MinSize=8
MaxSize=32
Type=Scalable
Scale=2

[status/scalable]
Size=48
Context=Status
MinSize=8
MaxSize=512
Type=Scalable
Scale=1

[status/scalable@2x]
Size=48
Context=Status
MinSize=8
MaxSize=512
Type=Scalable
Scale=2
"""


def write_icon(subdirs: list[str], names: list[str], svg_text: str) -> None:
    # Normalize width="48pt" -> width="48" so every SVG renderer scales cleanly
    svg_clean = re.sub(r'\b(width|height)="(\d+)pt"', r'\1="\2"', svg_text)
    for sd in subdirs:
        target_dir = OUT_THEME / sd
        target_dir.mkdir(parents=True, exist_ok=True)
        for name in names:
            (target_dir / f"{name}.svg").write_text(svg_clean, encoding="utf-8")


def recolor_stops(svg: str, stops: list[str]) -> str:
    """Replace sequential stop-color definitions in an SVG with GTA VI palette hex colors."""
    idx = 0

    def repl_attr(m: re.Match[str]) -> str:
        nonlocal idx
        color = stops[idx % len(stops)]
        idx += 1
        return f'stop-color="{color}"'

    def repl_style(m: re.Match[str]) -> str:
        nonlocal idx
        color = stops[idx % len(stops)]
        idx += 1
        return f"stop-color:{color}"

    if "stop-color:" in svg:
        return re.sub(r"stop-color:\s*(?:rgb\([^)]+\)|#[0-9a-fA-F]{3,8})", repl_style, svg)
    return re.sub(r'stop-color="(?:rgb\([^)]+\)|#[0-9a-fA-F]{3,8})"', repl_attr, svg)


def build_trash_svgs() -> tuple[str, str]:
    # Hollow neon line-art trash bin in GTA VI palette (empty = Purple->Cyan, full = Orange->Pink + paper rim)
    empty_svg = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">
  <defs>
    <linearGradient id="gtaTrashEmpty" x1="4" y1="4" x2="44" y2="46" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FF4FA3"/>
      <stop offset="52%" stop-color="#7C3AED"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>
  </defs>
  <path fill="url(#gtaTrashEmpty)" fill-rule="evenodd" d="M 37.075 17.986 L 37.075 17.463 C 37.075 16.308 38.012 15.371 39.167 15.371 L 40.213 15.371 C 41.367 15.371 42.305 16.308 42.305 17.463 L 42.305 38.905 C 42.305 40.987 41.478 42.984 40.003 44.449 C 38.539 45.924 36.541 46.75 34.46 46.75 L 13.54 46.75 C 11.459 46.75 9.461 45.924 7.997 44.449 C 6.522 42.984 5.695 40.987 5.695 38.905 L 5.695 17.463 C 5.695 16.308 6.633 15.371 7.787 15.371 L 8.833 15.371 C 9.988 15.371 10.925 16.308 10.925 17.463 L 10.925 38.905 C 10.925 39.596 11.197 40.265 11.689 40.757 C 12.18 41.248 12.85 41.52 13.54 41.52 L 34.46 41.52 C 35.15 41.52 35.82 41.248 36.311 40.757 C 36.803 40.265 37.075 39.596 37.075 38.905 Z M 18.917 7.526 L 18.917 11.71 C 18.917 12.864 17.979 13.802 16.825 13.802 L 4.126 13.802 C 2.683 13.802 1.511 12.63 1.511 11.187 C 1.511 9.744 2.683 8.572 4.126 8.572 L 13.687 8.572 L 13.687 5.957 C 13.687 4.712 14.178 3.509 15.057 2.631 C 15.946 1.742 17.138 1.25 18.394 1.25 L 28.655 1.25 C 29.91 1.25 31.102 1.742 31.991 2.631 C 32.87 3.509 33.361 4.712 33.361 5.957 L 33.361 8.572 L 43.874 8.572 C 45.317 8.572 46.489 9.744 46.489 11.187 C 46.489 12.63 45.317 13.802 43.874 13.802 L 30.224 13.802 C 29.069 13.802 28.132 12.864 28.132 11.71 L 28.132 7.526 C 28.132 6.949 27.663 6.48 27.086 6.48 L 19.963 6.48 C 19.385 6.48 18.917 6.949 18.917 7.526 Z M 16.155 19.555 L 21.385 19.555 L 21.385 37.336 L 16.155 37.336 Z M 26.615 19.555 L 31.845 19.555 L 31.845 37.336 L 26.615 37.336 Z"/>
</svg>
"""
    full_svg = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">
  <defs>
    <linearGradient id="gtaTrashFull" x1="4" y1="2" x2="44" y2="46" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FFB067"/>
      <stop offset="45%" stop-color="#FF4FA3"/>
      <stop offset="100%" stop-color="#7C3AED"/>
    </linearGradient>
    <linearGradient id="gtaTrashGlow" x1="12" y1="14" x2="36" y2="24" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#00E5FF"/>
      <stop offset="100%" stop-color="#FF4FA3"/>
    </linearGradient>
  </defs>
  <path fill="none" stroke="url(#gtaTrashGlow)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" d="M 13.5 16.2 L 18.2 12.4 L 24.0 16.8 L 30.2 12.2 L 34.8 16.2"/>
  <path fill="url(#gtaTrashFull)" fill-rule="evenodd" d="M 37.075 18.5 L 37.075 17.8 C 37.075 16.6 38.012 15.7 39.167 15.7 L 40.213 15.7 C 41.367 15.7 42.305 16.6 42.305 17.8 L 42.305 38.905 C 42.305 40.987 41.478 42.984 40.003 44.449 C 38.539 45.924 36.541 46.75 34.46 46.75 L 13.54 46.75 C 11.459 46.75 9.461 45.924 7.997 44.449 C 6.522 42.984 5.695 40.987 5.695 38.905 L 5.695 17.8 C 5.695 16.6 6.633 15.7 7.787 15.7 L 8.833 15.7 C 9.988 15.7 10.925 16.6 10.925 17.8 L 10.925 38.905 C 10.925 39.596 11.197 40.265 11.689 40.757 C 12.18 41.248 12.85 41.52 13.54 41.52 L 34.46 41.52 C 35.15 41.52 35.82 41.248 36.311 40.757 C 36.803 40.265 37.075 39.596 37.075 38.905 Z M 18.917 6.2 L 18.917 9.8 C 18.917 10.9 17.979 11.8 16.825 11.8 L 4.5 11.8 C 3.1 11.8 2.0 10.7 2.0 9.3 C 2.0 7.9 3.1 6.8 4.5 6.8 L 13.687 6.8 L 13.687 5.2 C 13.687 3.0 15.5 1.25 18.0 1.25 L 29.0 1.25 C 31.5 1.25 33.361 3.0 33.361 5.2 L 33.361 6.8 L 43.5 6.8 C 44.9 6.8 46.0 7.9 46.0 9.3 C 46.0 10.7 44.9 11.8 43.5 11.8 L 30.224 11.8 C 29.069 11.8 28.132 10.9 28.132 9.8 L 28.132 6.2 C 28.132 5.6 27.663 5.2 27.086 5.2 L 19.963 5.2 C 19.385 5.2 18.917 5.6 18.917 6.2 Z M 16.155 21.0 L 21.385 21.0 L 21.385 37.336 L 16.155 37.336 Z M 26.615 21.0 L 31.845 21.0 L 31.845 37.336 L 26.615 37.336 Z"/>
</svg>
"""
    return empty_svg, full_svg


def main() -> None:
    if OUT_THEME.exists():
        shutil.rmtree(OUT_THEME)
    for sd in SUBDIRS:
        (OUT_THEME / sd).mkdir(parents=True, exist_ok=True)
    (OUT_THEME / "index.theme").write_text(INDEX_THEME, encoding="utf-8")

    # 1. Dock & Core GTA VI Vice City Recolored App Icons (standalone SVGs, zero symlinks)
    dock_specs: list[tuple[str, list[str], list[str]]] = [
        (
            "firefox.svg",
            ["firefox", "firefox_firefox", "org.mozilla.firefox", "org.mozilla.Firefox"],
            ["#FFB067", "#FF8A3D", "#FF6B6B", "#FF4FA3", "#E11D74", "#C81E68", "#9333EA", "#7C3AED", "#6D28D9"],
        ),
        (
            "thunderbird.svg",
            ["thunderbird", "thunderbird_thunderbird", "org.mozilla.Thunderbird", "org.mozilla.thunderbird"],
            ["#FF4FA3", "#7C3AED", "#00E5FF", "#7C3AED", "#00E5FF", "#66F0FF", "#FF4FA3", "#7C3AED", "#00E5FF", "#FF8A3D", "#FF4FA3"],
        ),
        (
            "system-file-manager.svg",
            ["org.gnome.Nautilus", "system-file-manager", "nautilus"],
            ["#FF8A3D", "#FF4FA3", "#7C3AED"],
        ),
        (
            "ubuntusoftware.svg",
            ["ubuntusoftware", "org.gnome.Software", "software-store", "snap-store"],
            ["#FF8A3D", "#FF4FA3"],
        ),
        (
            "dev.warp.Warp.svg",
            ["dev.warp.Warp", "warp-terminal"],
            ["#FF4FA3", "#7C3AED", "#00E5FF", "#FF8A3D", "#FF4FA3"],
        ),
        (
            "utilities-terminal.svg",
            ["org.gnome.Ptyxis", "utilities-terminal", "org.gnome.Terminal", "terminal"],
            ["#00E5FF", "#7C3AED", "#FF4FA3", "#FFB067", "#FF8A3D", "#FF4FA3"],
        ),
        (
            "help-browser.svg",
            ["org.gnome.Yelp", "help-browser"],
            ["#7C3AED", "#00E5FF", "#FF4FA3", "#FFB067", "#FF8A3D", "#FF4FA3"],
        ),
        (
            "utilities-system-monitor.svg",
            ["net.nokyan.Resources", "utilities-system-monitor", "org.gnome.SystemMonitor"],
            ["#00E5FF", "#FF4FA3", "#FF8A3D", "#FFB067", "#FF4FA3", "#7C3AED"],
        ),
        (
            "bitwarden.svg",
            ["bitwarden", "com.bitwarden.desktop"],
            ["#00E5FF", "#FF4FA3"],
        ),
        (
            "gnome-control-center.svg",
            ["org.gnome.Settings", "gnome-control-center", "preferences-system"],
            ["#00E5FF", "#FF8A3D", "#FF4FA3"],
        ),
        (
            "org.qbittorrent.qBittorrent.svg",
            ["org.qbittorrent.qBittorrent", "qbittorrent"],
            ["#00E5FF", "#FF4FA3", "#00E5FF", "#FF4FA3"],
        ),
        (
            "vscode.svg",
            ["vscode", "code", "visual-studio-code"],
            ["#00E5FF", "#7C3AED", "#FF4FA3", "#FF8A3D"],
        ),
        (
            "telegram.svg",
            ["telegram", "telegram-desktop", "org.telegram.desktop"],
            ["#00E5FF", "#7C3AED", "#FF4FA3"],
        ),
    ]

    app_dirs = ["apps/scalable", "apps/scalable@2x"]
    for src_name, target_names, palette in dock_specs:
        src_path = CANDY_APPS / src_name
        if not src_path.is_file():
            continue
        raw_svg = src_path.resolve().read_text(encoding="utf-8")
        recolored = recolor_stops(raw_svg, palette)
        write_icon(app_dirs, target_names, recolored)

    # 2. Additional Installed Snap/Flatpak/GNOME Apps Missing Direct candy-icons Names
    extra_mappings: list[tuple[str, list[str]]] = [
        ("evince.svg", ["org.gnome.Papers"]),
        ("totem.svg", ["org.gnome.Showtime"]),
        ("heroic.svg", ["com.heroicgameslauncher.hgl"]),
        ("tor-browser.svg", ["org.torproject.torbrowser-launcher"]),
        ("solaar.svg", ["io.github.pwr_solaar.solaar"]),
        ("localsend.svg", ["localsend_app"]),
        ("OpenRGB.svg", ["org.openrgb.OpenRGB"]),
        ("gitkraken.svg", ["gitkraken"]),
        ("retroarch.svg", ["retroarch"]),
        ("system-software-update.svg", ["firmware-updater"]),
    ]
    for src_name, target_names in extra_mappings:
        src_path = CANDY_APPS / src_name
        if src_path.is_file():
            svg_text = src_path.resolve().read_text(encoding="utf-8")
            write_icon(app_dirs, target_names, svg_text)

    # 3. Trash Empty & Full (Places 48/16, Status, and Apps @1x and @2x)
    empty_svg, full_svg = build_trash_svgs()
    trash_dirs = [
        "places/48",
        "places/48@2x",
        "places/16",
        "places/16@2x",
        "status/scalable",
        "status/scalable@2x",
        "apps/scalable",
        "apps/scalable@2x",
    ]
    write_icon(trash_dirs, ["user-trash", "trash-empty", "gnome-fs-trash-empty"], empty_svg)
    write_icon(trash_dirs, ["user-trash-full", "gnome-fs-trash-full", "folder-trash"], full_svg)

    print(f"Built GTA-VI-Vice icon theme overlay at {OUT_THEME}")


if __name__ == "__main__":
    main()
