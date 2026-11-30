#!/usr/bin/env python3
"""Build a custom GTA VI / Vice City GDM gresource from Ubuntu's Yaru gresource."""

import shutil
import subprocess
from pathlib import Path

BASE_GRESOURCE = Path("/usr/share/gnome-shell/theme/Yaru/gnome-shell-theme.gresource")
ROOT = Path(__file__).resolve().parent.parent
GDM_DIR = ROOT / "gdm"
SRC_DIR = GDM_DIR / "src"
OUT_GRESOURCE = GDM_DIR / "gta-vi-gdm-theme.gresource"
WALLPAPER = ROOT / "wallpapers" / "vice-night-4k.png"

GDM_OVERRIDE_CSS = """
/* === GTA VI / Vice City GDM Login Screen Overrides === */
#lockDialogGroup {
  background: #090414 url("resource:///org/gnome/shell/theme/vice-bg.png");
  background-repeat: no-repeat;
  background-size: cover;
  background-position: center;
}

.login-dialog {
  background-color: rgba(11, 6, 22, 0.55);
}

.login-dialog-prompt-entry,
.unlock-dialog .login-dialog-prompt-entry {
  background-color: rgba(18, 10, 36, 0.85);
  border: 1px solid rgba(255, 79, 163, 0.50);
  border-radius: 12px;
  color: #FFFFFF;
}

.login-dialog-prompt-entry:focus,
.unlock-dialog .login-dialog-prompt-entry:focus {
  border-color: #00E5FF;
  box-shadow: 0 0 12px rgba(0, 229, 255, 0.45);
}

.login-dialog-user-list-item:selected .login-dialog-user-list-item-name,
.login-dialog-user-list-item:hover {
  background-color: rgba(255, 79, 163, 0.24);
  border-radius: 14px;
}

.modal-dialog-linked-button:last-child,
.button:default {
  background-color: #C81E68;
  color: #FFFFFF;
}
"""


def main() -> None:
    if SRC_DIR.exists():
        shutil.rmtree(SRC_DIR)
    SRC_DIR.mkdir(parents=True, exist_ok=True)

    resources = subprocess.check_output(
        ["gresource", "list", str(BASE_GRESOURCE)], text=True
    ).splitlines()

    extracted_paths: list[str] = []
    for res in resources:
        res = res.strip()
        if not res:
            continue
        rel = res.lstrip("/")
        dest = SRC_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(["gresource", "extract", str(BASE_GRESOURCE), res])
        dest.write_bytes(data)
        extracted_paths.append(rel)

    # Add Vice City background
    bg_rel = "org/gnome/shell/theme/vice-bg.png"
    shutil.copy2(WALLPAPER, SRC_DIR / bg_rel)
    if bg_rel not in extracted_paths:
        extracted_paths.append(bg_rel)

    # Append Vice City overrides to CSS files
    for css_rel in [
        "org/gnome/shell/theme/Yaru/gnome-shell.css",
        "org/gnome/shell/theme/Yaru/gnome-shell-dark.css",
        "org/gnome/shell/theme/gdm.css",
    ]:
        css_file = SRC_DIR / css_rel
        if css_file.exists():
            css_file.write_text(css_file.read_text() + "\n" + GDM_OVERRIDE_CSS)

    # Build gresource XML grouped by prefix
    prefixes: dict[str, list[str]] = {}
    for rel in extracted_paths:
        # e.g. org/gnome/shell/theme/Yaru/gnome-shell.css -> prefix /org/gnome/shell/theme
        prefix = "/org/gnome/shell/theme"
        if rel.startswith("org/gnome/shell/theme/"):
            sub = rel[len("org/gnome/shell/theme/"):]
            prefixes.setdefault(prefix, []).append(sub)
        else:
            prefixes.setdefault("/", []).append(rel)

    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<gresources>"]
    for prefix, files in prefixes.items():
        xml_lines.append(f'  <gresource prefix="{prefix}">')
        for f in sorted(files):
            xml_lines.append(f"    <file>{f}</file>")
        xml_lines.append("  </gresource>")
    xml_lines.append("</gresources>\n")

    xml_path = SRC_DIR / "org/gnome/shell/theme/gta-vi-gdm.gresource.xml"
    xml_path.write_text("\n".join(xml_lines))

    subprocess.check_call(
        [
            "glib-compile-resources",
            f"--sourcedir={SRC_DIR / 'org/gnome/shell/theme'}",
            f"--target={OUT_GRESOURCE}",
            str(xml_path),
        ]
    )
    print("Built GDM gresource:", OUT_GRESOURCE)


if __name__ == "__main__":
    main()
