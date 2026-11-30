#!/usr/bin/env python3
"""Extract a self-contained GTK3 dark base (yaru-base.css + assets/) for GTA-VI-Vice.

By bundling the extracted CSS and relative assets directly in themes/GTA-VI-Vice/gtk-3.0/,
GTK3 apps on the host, Flatpak Qt/GTK apps (via libqgtk3.so, e.g. qBittorrent), and KDE/GNOME
sessions on Ubuntu 22.04 / 24.04 / 26.04+ load the theme with zero external gresource dependencies.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GTK3_DIR = ROOT / "themes" / "GTA-VI-Vice" / "gtk-3.0"
ASSETS_DIR = GTK3_DIR / "assets"
BASE_CSS_OUT = GTK3_DIR / "yaru-base.css"

CANDIDATE_GRESOURCES = [
    Path("/usr/share/themes/Yaru-magenta-dark/gtk-3.0/gtk.gresource"),
    Path("/usr/share/themes/Yaru-purple-dark/gtk-3.0/gtk.gresource"),
    Path("/usr/share/themes/Yaru-dark/gtk-3.0/gtk.gresource"),
]


def find_gresource() -> Path | None:
    if shutil.which("gresource") is None:
        return None
    for candidate in CANDIDATE_GRESOURCES:
        if candidate.is_file():
            return candidate
    return None


def main() -> None:
    GTK3_DIR.mkdir(parents=True, exist_ok=True)
    gres = find_gresource()

    if gres is None:
        if BASE_CSS_OUT.is_file():
            print(f"Using pre-bundled GTK3 base CSS: {BASE_CSS_OUT}")
            return
        raise FileNotFoundError(
            "No Yaru gtk.gresource found and no pre-bundled yaru-base.css exists."
        )

    entries = [
        line.strip()
        for line in subprocess.check_output(["gresource", "list", str(gres)], text=True).splitlines()
        if line.strip()
    ]

    css_candidates = [e for e in entries if e.endswith("/gtk-dark.css")] or [
        e for e in entries if e.endswith("/gtk.css")
    ]
    if not css_candidates:
        raise RuntimeError(f"Could not locate gtk.css inside {gres}")

    # Pick gtk-dark.css if non-trivial, otherwise gtk.css
    chosen_css_res = css_candidates[0]
    css_bytes = subprocess.check_output(["gresource", "extract", str(gres), chosen_css_res])
    if len(css_bytes) < 1024:
        fallback = [e for e in entries if e.endswith("/gtk.css")]
        if fallback:
            chosen_css_res = fallback[0]
            css_bytes = subprocess.check_output(["gresource", "extract", str(gres), chosen_css_res])

    BASE_CSS_OUT.write_bytes(css_bytes)

    if ASSETS_DIR.exists():
        shutil.rmtree(ASSETS_DIR)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    asset_count = 0
    for res in entries:
        if "/assets/" not in res:
            continue
        rel_asset = res.split("/assets/", 1)[1]
        dest = ASSETS_DIR / rel_asset
        dest.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(["gresource", "extract", str(gres), res])
        dest.write_bytes(data)
        asset_count += 1

    print(
        f"Extracted GTK3 base from {gres.name} ({chosen_css_res}, "
        f"{len(css_bytes)} bytes, {asset_count} assets) -> {GTK3_DIR}"
    )


if __name__ == "__main__":
    main()
