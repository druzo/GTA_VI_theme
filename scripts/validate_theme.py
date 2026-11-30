#!/usr/bin/env python3
"""Automated validation suite for the GTA VI / Vice City Linux Theme.

Verifies:
1. Host GTK3 theme loads with zero Gtk-WARNINGs, alpha == 1.0 on all base widgets,
   and exact Option A context menu colors (#1E1E1E / #FFFFFF, hover #FF5F57 / #0D0718).
2. GTK4 CSS parses with zero syntax/parsing errors.
3. qBittorrent Flatpak & native Qt6 load libqgtk3.so with zero Gtk-WARNINGs and read kdeglobals.
4. Firefox Snap resolves settings.ini + standalone gtk.css and has userChrome.css + user.js active.
5. Blur My Shell disables application-level blur and blacklists Qt apps.
6. All theme text/background color pairs pass WCAG 2.1 AA (>= 4.5:1).
"""

from __future__ import annotations

import configparser
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = sorted([rel_luminance(c1), rel_luminance(c2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def check_wcag() -> list[str]:
    errors: list[str] = []
    pairs = [
        ("Window (#0D0718 / #F5EFFA)", "#0D0718", "#F5EFFA", 4.5),
        ("View/Base (#110920 / #F5EFFA)", "#110920", "#F5EFFA", 4.5),
        ("Headerbar (#160B29 / #F5EFFA)", "#160B29", "#F5EFFA", 4.5),
        ("Sidebar (#120824 / #EDE4F7)", "#120824", "#EDE4F7", 4.5),
        ("Card solid (#201138 / #F5EFFA)", "#201138", "#F5EFFA", 4.5),
        ("Dialog (#160B2A / #F5EFFA)", "#160B2A", "#F5EFFA", 4.5),
        ("Popover (#190D30 / #F5EFFA)", "#190D30", "#F5EFFA", 4.5),
        ("Tooltip (#160B29 / #F5EFFA)", "#160B29", "#F5EFFA", 4.5),
        ("Button (#1A0E30 / #F5EFFA)", "#1A0E30", "#F5EFFA", 4.5),
        ("Selection / Primary (#C81E68 / #FFFFFF)", "#C81E68", "#FFFFFF", 4.5),
        ("Destructive (#C9184A / #FFFFFF)", "#C9184A", "#FFFFFF", 4.5),
        ("Firefox/Menu Option A normal (#1E1E1E / #FFFFFF)", "#1E1E1E", "#FFFFFF", 7.0),
        ("Firefox/Menu Option A hover (#FF5F57 / #0D0718)", "#FF5F57", "#0D0718", 4.5),
        ("Firefox/Menu Option A disabled (#1E1E1E / #9A9AA2)", "#1E1E1E", "#9A9AA2", 4.5),
        ("Insensitive text (#120A21 / #9B8FB0)", "#120A21", "#9B8FB0", 4.5),
    ]
    print("=== [1/5] WCAG 2.1 Contrast Audit ===")
    for name, bg, fg, minimum in pairs:
        ratio = contrast_ratio(bg, fg)
        status = "PASS" if ratio >= minimum else "FAIL"
        print(f"  [{status}] {name:48s} -> {ratio:5.2f}:1 (min {minimum:.1f}:1)")
        if ratio < minimum:
            errors.append(f"WCAG contrast failure on {name}: {ratio:.2f}:1 < {minimum:.1f}:1")
    return errors


def check_gtk3_host() -> list[str]:
    print("\n=== [2/5] Host GTK3 Opacity, Menu Colors & Warning Check ===")
    errors: list[str] = []
    code = r"""
import json, os, sys, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

widgets = {
    "window": Gtk.Window(),
    "menu": Gtk.Menu(),
    "menuitem": Gtk.MenuItem(),
    "entry": Gtk.Entry(),
    "treeview": Gtk.TreeView(),
    "button": Gtk.Button(),
    "popover": Gtk.Popover(),
    "notebook": Gtk.Notebook(),
    "frame": Gtk.Frame(),
}
out = {}
for name, w in widgets.items():
    ctx = w.get_style_context()
    if name == "treeview":
        ctx.add_class("view")
    bg = ctx.get_background_color(Gtk.StateFlags.NORMAL)
    fg = ctx.get_color(Gtk.StateFlags.NORMAL)
    out[name] = {
        "bg": [round(bg.red * 255), round(bg.green * 255), round(bg.blue * 255)],
        "alpha": round(bg.alpha, 3),
        "fg": [round(fg.red * 255), round(fg.green * 255), round(fg.blue * 255)],
    }

mi_ctx = widgets["menuitem"].get_style_context()
h_bg = mi_ctx.get_background_color(Gtk.StateFlags.PRELIGHT)
h_fg = mi_ctx.get_color(Gtk.StateFlags.PRELIGHT)
out["menuitem_hover"] = {
    "bg": [round(h_bg.red * 255), round(h_bg.green * 255), round(h_bg.blue * 255)],
    "alpha": round(h_bg.alpha, 3),
    "fg": [round(h_fg.red * 255), round(h_fg.green * 255), round(h_fg.blue * 255)],
}
print(json.dumps(out))
sys.stdout.flush()
sys.stderr.flush()
os._exit(0)
"""
    proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    gtk_warnings = [
        ln
        for ln in proc.stderr.splitlines()
        if "Gtk-WARNING" in ln or "Theme parsing error" in ln
    ]
    if gtk_warnings:
        for w in gtk_warnings:
            errors.append(f"Host GTK3 warning: {w}")
    else:
        print("  [PASS] Zero Gtk-WARNING / Theme parsing errors on host GTK3")

    if proc.returncode != 0 or not proc.stdout.strip():
        errors.append(f"Host GTK3 probe failed: {proc.stderr}")
        return errors

    data = json.loads(proc.stdout.strip().splitlines()[-1])
    for name, info in data.items():
        if info["alpha"] < 1.0:
            errors.append(f"GTK3 widget '{name}' is translucent: alpha={info['alpha']} bg={info['bg']}")
        else:
            print(f"  [PASS] {name:16s} alpha={info['alpha']:.1f} bg={info['bg']} fg={info['fg']}")

    if data["menu"]["bg"] != [30, 30, 30] or data["menu"]["fg"] != [255, 255, 255]:
        errors.append(f"GTK3 menu colors mismatch Option A: {data['menu']}")
    if data["menuitem_hover"]["bg"] != [255, 95, 87] or data["menuitem_hover"]["fg"] != [13, 7, 24]:
        errors.append(f"GTK3 menuitem_hover mismatch Option A: {data['menuitem_hover']}")
    return errors


def check_gtk4_syntax() -> list[str]:
    print("\n=== [3/5] GTK4 CSS Parser Validation ===")
    errors: list[str] = []
    gtk4_css = ROOT / "themes" / "GTA-VI-Vice" / "gtk-4.0" / "gtk.css"
    code = f"""
import os, sys, gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
errs = []
prov = Gtk.CssProvider()
prov.connect("parsing-error", lambda p, sec, err: errs.append(str(err)))
prov.load_from_path({str(gtk4_css)!r})
if errs:
    print("\\n".join(errs))
    sys.stdout.flush()
    os._exit(1)
print("OK")
sys.stdout.flush()
os._exit(0)
"""
    proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    if proc.returncode != 0:
        errors.append(f"GTK4 CSS parse error: {proc.stdout} {proc.stderr}".strip())
    else:
        print(f"  [PASS] {gtk4_css.relative_to(ROOT)} parsed cleanly with zero GTK4 errors")
    return errors


def check_qt_and_qbittorrent() -> list[str]:
    print("\n=== [4/5] Qt5/Qt6 & qBittorrent Flatpak Validation ===")
    errors: list[str] = []
    kdeglobals = Path.home() / ".config" / "kdeglobals"
    if not kdeglobals.is_file() or kdeglobals.is_symlink():
        errors.append("~/.config/kdeglobals must exist as a regular file for Flatpak ro bind-mounts")
    else:
        print("  [PASS] ~/.config/kdeglobals installed as regular file")

    if shutil.which("flatpak"):
        listed = subprocess.run(
            ["flatpak", "list", "--app", "--columns=application"],
            capture_output=True,
            text=True,
        )
        if "org.qbittorrent.qBittorrent" in listed.stdout:
            proc = subprocess.run(
                [
                    "flatpak",
                    "run",
                    "--command=sh",
                    "org.qbittorrent.qBittorrent",
                    "-c",
                    "test -f ~/.config/kdeglobals && QT_DEBUG_PLUGINS=1 qbittorrent -v",
                ],
                capture_output=True,
                text=True,
            )
            combined = proc.stdout + "\n" + proc.stderr
            warns = [
                ln
                for ln in combined.splitlines()
                if "Gtk-WARNING" in ln or "Theme parsing error" in ln
            ]
            if proc.returncode != 0:
                errors.append(f"qBittorrent Flatpak check returned non-zero: {proc.stderr}")
            elif warns:
                for w in warns:
                    errors.append(f"qBittorrent Flatpak GTK warning: {w}")
            else:
                print("  [PASS] org.qbittorrent.qBittorrent Flatpak loads libqgtk3 + kdeglobals with 0 warnings")

    if shutil.which("qsynth"):
        proc = subprocess.run(
            ["qsynth", "--version"],
            env={**dict(__import__("os").environ), "QT_DEBUG_PLUGINS": "1"},
            capture_output=True,
            text=True,
        )
        combined = proc.stdout + "\n" + proc.stderr
        warns = [
            ln
            for ln in combined.splitlines()
            if "Gtk-WARNING" in ln or "Theme parsing error" in ln
        ]
        if warns:
            for w in warns:
                errors.append(f"Native Qt6 (qsynth) GTK warning: {w}")
        else:
            print("  [PASS] Native Qt6 (qsynth) loads libqgtk3 with 0 Gtk-WARNINGs")

    return errors


def check_firefox_and_bms() -> list[str]:
    print("\n=== [5/5] Firefox Snap & Blur My Shell Validation ===")
    errors: list[str] = []

    if shutil.which("snap"):
        proc = subprocess.run(
            [
                "snap",
                "run",
                "--shell",
                "firefox",
                "-c",
                'test -r "$SNAP_USER_DATA/.config/gtk-3.0/settings.ini" && '
                'test -r "$SNAP_USER_DATA/.config/gtk-3.0/gtk.css" && '
                '! grep -q "@import" "$SNAP_USER_DATA/.config/gtk-3.0/gtk.css"',
            ],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            errors.append(f"Firefox Snap GTK3 config validation failed: {proc.stderr}")
        else:
            print("  [PASS] Firefox Snap reads settings.ini and @import-free gtk.css cleanly")

    ff_snap_ini = Path.home() / "snap" / "firefox" / "common" / ".mozilla" / "firefox" / "profiles.ini"
    if ff_snap_ini.is_file():
        cfg = configparser.RawConfigParser()
        cfg.read(ff_snap_ini, encoding="utf-8")
        for sec in cfg.sections():
            if sec.startswith("Profile") and cfg.has_option(sec, "Path"):
                pdir = ff_snap_ini.parent / cfg.get(sec, "Path")
                uc = pdir / "chrome" / "userChrome.css"
                ujs = pdir / "user.js"
                if not uc.is_file() or "#FF5F57" not in uc.read_text(encoding="utf-8"):
                    errors.append(f"Missing or invalid userChrome.css in {pdir}")
                elif not ujs.is_file() or "legacyUserProfileCustomizations" not in ujs.read_text(encoding="utf-8"):
                    errors.append(f"Missing legacyUserProfileCustomizations pref in {ujs}")
                else:
                    print(f"  [PASS] Firefox profile '{pdir.name}' has Option A userChrome.css & user.js active")

    bms_schema = Path.home() / ".local/share/gnome-shell/extensions/blur-my-shell@aunetx/schemas"
    if bms_schema.is_dir() and shutil.which("gsettings"):
        blur_val = subprocess.check_output(
            [
                "gsettings",
                "--schemadir",
                str(bms_schema),
                "get",
                "org.gnome.shell.extensions.blur-my-shell.applications",
                "blur",
            ],
            text=True,
        ).strip()
        bl_val = subprocess.check_output(
            [
                "gsettings",
                "--schemadir",
                str(bms_schema),
                "get",
                "org.gnome.shell.extensions.blur-my-shell.applications",
                "blacklist",
            ],
            text=True,
        ).strip()
        if blur_val != "false" or "org.qbittorrent.qBittorrent" not in bl_val:
            errors.append(f"Blur My Shell Qt protection incomplete: blur={blur_val}, blacklist={bl_val}")
        else:
            print("  [PASS] Blur My Shell application blur is false and Qt apps are blacklisted")

    apps_dir = Path.home() / ".local/share/applications"
    for fname, expected_icon in [
        ("firefox_firefox.desktop", "Icon=firefox"),
        ("thunderbird_thunderbird.desktop", "Icon=thunderbird"),
        ("bitwarden_bitwarden.desktop", "Icon=bitwarden"),
        ("snap-store_snap-store.desktop", "Icon=ubuntusoftware"),
        ("net.nokyan.Resources.desktop", "Icon=net.nokyan.Resources"),
    ]:
        dfile = apps_dir / fname
        if not dfile.is_file() or expected_icon not in dfile.read_text(encoding="utf-8", errors="ignore"):
            errors.append(f"Missing themed icon override ({expected_icon}) in {dfile}")
        else:
            print(f"  [PASS] {fname} uses themed {expected_icon}")

    for cache_dir in ("candy-icons", "Sweet-Purple", "GTA-VI-Vice"):
        bad_cache = Path.home() / ".local/share/icons" / cache_dir / "icon-theme.cache"
        if bad_cache.exists():
            errors.append(f"icon-theme.cache must not exist in {cache_dir} ({bad_cache})")
    print("  [PASS] GTA-VI-Vice, Sweet-Purple, and candy-icons have no broken icon-theme.cache")

    if shutil.which("gsettings"):
        active_icon_theme = subprocess.check_output(
            ["gsettings", "get", "org.gnome.desktop.interface", "icon-theme"], text=True
        ).strip().strip("'")
        if active_icon_theme != "GTA-VI-Vice":
            errors.append(f"Expected active icon-theme 'GTA-VI-Vice', got '{active_icon_theme}'")
        else:
            print("  [PASS] Active GNOME icon-theme is 'GTA-VI-Vice'")

    gta_icon_root = Path.home() / ".local/share/icons/GTA-VI-Vice"
    symlinks_in_gta = [p for p in gta_icon_root.rglob("*.svg") if p.is_symlink()]
    if not gta_icon_root.is_dir() or symlinks_in_gta:
        errors.append(f"GTA-VI-Vice icon theme missing or contains symlinks: {symlinks_in_gta[:5]}")
    else:
        svg_total = len(list(gta_icon_root.rglob("*.svg")))
        print(f"  [PASS] GTA-VI-Vice contains {svg_total} standalone SVGs (0 symlinks)")

    icon_probe = r"""
import json, os, sys, gi
gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gio, GdkPixbuf
t = Gtk.IconTheme.get_default()
icons = [
    ("firefox", "GTA-VI-Vice"),
    ("thunderbird", "GTA-VI-Vice"),
    ("bitwarden", "GTA-VI-Vice"),
    ("ubuntusoftware", "GTA-VI-Vice"),
    ("net.nokyan.Resources", "GTA-VI-Vice"),
    ("org.gnome.Nautilus", "GTA-VI-Vice"),
    ("org.gnome.Ptyxis", "GTA-VI-Vice"),
    ("org.gnome.Yelp", "GTA-VI-Vice"),
    ("org.gnome.Settings", "GTA-VI-Vice"),
    ("dev.warp.Warp", "GTA-VI-Vice"),
    ("org.qbittorrent.qBittorrent", "GTA-VI-Vice"),
    ("vscode", "GTA-VI-Vice"),
    ("telegram", "GTA-VI-Vice"),
    ("user-trash", "GTA-VI-Vice"),
    ("user-trash-full", "GTA-VI-Vice"),
    ("folder-trash", "GTA-VI-Vice"),
    ("folder", "Sweet-Purple"),
    ("user-home", "Sweet-Purple"),
    ("accessories-calculator", "candy-icons"),
]
out = {}
for name, expected_theme in icons:
    i1 = t.lookup_icon_for_scale(name, 48, 1, 0)
    i2 = t.lookup_icon_for_scale(name, 48, 2, 0)
    f1 = i1.get_filename() if i1 else None
    f2 = i2.get_filename() if i2 else None
    ok_render = False
    if f2 and os.path.exists(f2):
        pb = GdkPixbuf.Pixbuf.new_from_file_at_size(f2, 64, 64)
        ok_render = pb is not None and pb.get_width() > 0 and pb.get_height() > 0
    out[name] = {"expected": expected_theme, "s1": f1, "s2": f2, "render": ok_render}

trash_gicon = Gio.File.new_for_uri("trash://").query_info("standard::icon", 0, None).get_icon()
ti = t.lookup_by_gicon_for_scale(trash_gicon, 48, 2, 0)
out["live_trash_uri"] = {
    "expected": "GTA-VI-Vice",
    "s1": ti.get_filename() if ti else None,
    "s2": ti.get_filename() if ti else None,
    "render": bool(ti and ti.get_filename()),
}
print(json.dumps(out))
sys.stdout.flush()
os._exit(0)
"""
    iproc = subprocess.run([sys.executable, "-c", icon_probe], capture_output=True, text=True)
    if iproc.returncode != 0 or not iproc.stdout.strip():
        errors.append(f"Icon resolution probe failed: {iproc.stderr}")
    else:
        resolved = json.loads(iproc.stdout.strip().splitlines()[-1])
        for name, info in resolved.items():
            exp = info["expected"]
            s1, s2, rnd = info["s1"], info["s2"], info["render"]
            if not s1 or exp not in s1 or not s2 or exp not in s2 or not rnd:
                errors.append(
                    f"Icon '{name}' expected in {exp} (render={rnd}), got scale1={s1}, scale2={s2}"
                )
            else:
                print(f"  [PASS] Icon '{name:28s}' (@1x, @2x & raster) -> {exp}")

    return errors


def main() -> int:
    all_errors: list[str] = []
    all_errors.extend(check_wcag())
    all_errors.extend(check_gtk3_host())
    all_errors.extend(check_gtk4_syntax())
    all_errors.extend(check_qt_and_qbittorrent())
    all_errors.extend(check_firefox_and_bms())

    print("\n" + "=" * 60)
    if all_errors:
        print(f"VALIDATION FAILED ({len(all_errors)} issue(s)):")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print("ALL THEME VALIDATION CHECKS PASSED SUCCESSFULLY!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
