#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$ROOT_DIR/backup"
SKIP_GDM=false

for arg in "$@"; do
  case "$arg" in
    --skip-gdm) SKIP_GDM=true ;;
  esac
done

gsettings_try_set() {
  local schema="$1" key="$2" val="$3"
  if command -v gsettings >/dev/null 2>&1 && gsettings writable "$schema" "$key" >/dev/null 2>&1; then
    gsettings set "$schema" "$key" "$val" || true
  fi
}

echo "[1/7] Generating 4K wallpapers, self-contained GTK3 base & GTA-VI-Vice icon overlay..."
python3 "$ROOT_DIR/scripts/generate_wallpapers.py"
python3 "$ROOT_DIR/scripts/build_gtk3_theme.py"
python3 "$ROOT_DIR/scripts/build_gta_icons.py"

echo "[2/7] Installing GTA-VI-Vice Shell, GTK4, GTK3, and Icon themes (Host, Flatpak & Snap ready)..."
mkdir -p "$HOME/.local/share/themes" "$HOME/.themes" \
         "$HOME/.local/share/icons" "$HOME/.icons" \
         "$HOME/.config/gtk-4.0" "$HOME/.config/gtk-3.0" \
         "$BACKUP_DIR/config/gtk-3.0" "$BACKUP_DIR/config/gtk-4.0"

for ver in gtk-3.0 gtk-4.0; do
  if [[ -f "$HOME/.config/$ver/settings.ini" && ! -L "$HOME/.config/$ver/settings.ini" && ! -f "$BACKUP_DIR/config/$ver/settings.ini" ]]; then
    if ! grep -q "GTA-VI-Vice" "$HOME/.config/$ver/settings.ini" 2>/dev/null; then
      cp -a "$HOME/.config/$ver/settings.ini" "$BACKUP_DIR/config/$ver/settings.ini"
    fi
  fi
done

ln -sfn "$ROOT_DIR/themes/GTA-VI-Vice" "$HOME/.local/share/themes/GTA-VI-Vice"
ln -sfn "$ROOT_DIR/themes/GTA-VI-Vice" "$HOME/.themes/GTA-VI-Vice"
ln -sfn "$ROOT_DIR/icons/GTA-VI-Vice" "$HOME/.local/share/icons/GTA-VI-Vice"
ln -sfn "$ROOT_DIR/icons/GTA-VI-Vice" "$HOME/.icons/GTA-VI-Vice"

# GTK3 user override uses standalone gtk-override.css (no external @import) so Snap apps load cleanly
ln -sfn "$ROOT_DIR/themes/GTA-VI-Vice/gtk-3.0/gtk-override.css" "$HOME/.config/gtk-3.0/gtk.css"
ln -sfn "$ROOT_DIR/themes/GTA-VI-Vice/gtk-3.0/gtk-override.css" "$HOME/.config/gtk-3.0/gtk-dark.css"
cp -f "$ROOT_DIR/gtk-settings/settings.ini" "$HOME/.config/gtk-3.0/settings.ini"

ln -sfn "$ROOT_DIR/themes/GTA-VI-Vice/gtk-4.0/gtk.css" "$HOME/.config/gtk-4.0/gtk.css"
ln -sfn "$ROOT_DIR/themes/GTA-VI-Vice/gtk-4.0/gtk-dark.css" "$HOME/.config/gtk-4.0/gtk-dark.css"
cp -f "$ROOT_DIR/gtk-settings/settings.ini" "$HOME/.config/gtk-4.0/settings.ini"

echo "[3/7] Installing opaque Qt5/Qt6 & KDE color schemes (qBittorrent, KDE Plasma, qt5ct/qt6ct)..."
mkdir -p "$HOME/.config" "$HOME/.local/share/color-schemes" \
         "$HOME/.config/qt5ct/colors" "$HOME/.config/qt6ct/colors" \
         "$BACKUP_DIR/config"

if [[ -f "$HOME/.config/kdeglobals" && ! -f "$BACKUP_DIR/config/kdeglobals" ]]; then
  if ! grep -q "ColorScheme=GTA-VI-Vice" "$HOME/.config/kdeglobals" 2>/dev/null; then
    cp -a "$HOME/.config/kdeglobals" "$BACKUP_DIR/config/kdeglobals"
  fi
fi

# Regular file copy ensures Flatpak xdg-config/kdeglobals:ro bind mounts always resolve
cp -f "$ROOT_DIR/themes/GTA-VI-Vice/qt/kdeglobals" "$HOME/.config/kdeglobals"
cp -f "$ROOT_DIR/themes/GTA-VI-Vice/qt/kdeglobals" "$HOME/.local/share/color-schemes/GTA-VI-Vice.colors"
cp -f "$ROOT_DIR/themes/GTA-VI-Vice/qt/GTA-VI-Vice.conf" "$HOME/.config/qt5ct/colors/GTA-VI-Vice.conf"
cp -f "$ROOT_DIR/themes/GTA-VI-Vice/qt/GTA-VI-Vice.conf" "$HOME/.config/qt6ct/colors/GTA-VI-Vice.conf"

echo "[4/7] Applying Firefox Option A context menu styling & Snap desktop icons (Firefox & Thunderbird)..."
python3 - "$ROOT_DIR" <<'PY'
import configparser
import re
import shutil
import sys
from pathlib import Path

root = Path(sys.argv[1])
src_css = root / "firefox" / "userChrome.css"
backup_root = root / "backup" / "firefox"
pref_line = 'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true); // GTA-VI-Vice'

roots = [
    ("snap", Path.home() / "snap" / "firefox" / "common" / ".mozilla" / "firefox"),
    ("native", Path.home() / ".mozilla" / "firefox"),
]

updated = 0
for kind, ff_dir in roots:
    ini_path = ff_dir / "profiles.ini"
    if not ini_path.is_file():
        continue
    cfg = configparser.RawConfigParser()
    cfg.read(ini_path, encoding="utf-8")
    for sec in cfg.sections():
        if not sec.startswith("Profile") or not cfg.has_option(sec, "Path"):
            continue
        rel = cfg.get(sec, "Path")
        is_rel = cfg.get(sec, "IsRelative", fallback="1") == "1"
        prof_dir = (ff_dir / rel) if is_rel else Path(rel)
        if not prof_dir.is_dir():
            continue

        bdir = backup_root / kind / prof_dir.name
        bdir.mkdir(parents=True, exist_ok=True)

        chrome_dir = prof_dir / "chrome"
        chrome_dir.mkdir(parents=True, exist_ok=True)
        target_css = chrome_dir / "userChrome.css"
        if target_css.is_file() and not (bdir / "userChrome.css").exists():
            if "GTA VI / Vice City" not in target_css.read_text(encoding="utf-8", errors="ignore"):
                shutil.copy2(target_css, bdir / "userChrome.css")
        shutil.copy2(src_css, target_css)

        user_js = prof_dir / "user.js"
        if user_js.is_file():
            existing = user_js.read_text(encoding="utf-8", errors="ignore")
            if "GTA-VI-Vice" not in existing and not (bdir / "user.js").exists():
                shutil.copy2(user_js, bdir / "user.js")
            if "toolkit.legacyUserProfileCustomizations.stylesheets" not in existing:
                user_js.write_text(existing.rstrip() + "\n" + pref_line + "\n", encoding="utf-8")
            elif "GTA-VI-Vice" not in existing:
                lines = [
                    pref_line if "toolkit.legacyUserProfileCustomizations.stylesheets" in ln else ln
                    for ln in existing.splitlines()
                ]
                user_js.write_text("\n".join(lines) + "\n", encoding="utf-8")
        else:
            user_js.write_text(pref_line + "\n", encoding="utf-8")
        updated += 1

# Override desktop Icon= entries in ~/.local/share/applications without touching candy-icons
apps_dir = Path.home() / ".local" / "share" / "applications"
apps_dir.mkdir(parents=True, exist_ok=True)
apps_backup = root / "backup" / "applications"
apps_backup.mkdir(parents=True, exist_ok=True)

desktop_overrides = [
    ("firefox_firefox.desktop", "/var/lib/snapd/desktop/applications/firefox_firefox.desktop", "firefox"),
    ("thunderbird_thunderbird.desktop", "/var/lib/snapd/desktop/applications/thunderbird_thunderbird.desktop", "thunderbird"),
    ("thunderbird.desktop", "", "thunderbird"),
    ("bitwarden_bitwarden.desktop", "/var/lib/snapd/desktop/applications/bitwarden_bitwarden.desktop", "bitwarden"),
    ("snap-store_snap-store.desktop", "/var/lib/snapd/desktop/applications/snap-store_snap-store.desktop", "ubuntusoftware"),
    ("net.nokyan.Resources.desktop", "/usr/share/applications/net.nokyan.Resources.desktop", "net.nokyan.Resources"),
    ("code_code.desktop", "/var/lib/snapd/desktop/applications/code_code.desktop", "vscode"),
    ("telegram-desktop_telegram-desktop.desktop", "/var/lib/snapd/desktop/applications/telegram-desktop_telegram-desktop.desktop", "telegram"),
    ("retroarch_retroarch.desktop", "/var/lib/snapd/desktop/applications/retroarch_retroarch.desktop", "retroarch"),
    ("firmware-updater_firmware-updater.desktop", "/var/lib/snapd/desktop/applications/firmware-updater_firmware-updater.desktop", "firmware-updater"),
    ("desktop-security-center_desktop-security-center.desktop", "/var/lib/snapd/desktop/applications/desktop-security-center_desktop-security-center.desktop", "preferences-system-privacy"),
]

icon_overrides = 0
for fname, sys_path_str, icon_name in desktop_overrides:
    user_file = apps_dir / fname
    sys_file = Path(sys_path_str) if sys_path_str else None
    src_file = sys_file if (sys_file and sys_file.is_file()) else (user_file if user_file.is_file() else None)
    if src_file is None:
        continue

    if user_file.is_file() and not (apps_backup / fname).exists():
        raw_existing = user_file.read_text(encoding="utf-8", errors="ignore")
        if "# GTA-VI-Vice-Icon" not in raw_existing:
            shutil.copy2(user_file, apps_backup / fname)

    content = src_file.read_text(encoding="utf-8", errors="ignore")
    content = re.sub(r"(?m)^Icon=.*$", f"Icon={icon_name}", content)
    if "# GTA-VI-Vice-Icon" not in content:
        content = content.rstrip() + "\n# GTA-VI-Vice-Icon\n"
    user_file.write_text(content, encoding="utf-8")
    icon_overrides += 1

print(f"Configured {updated} Firefox profile(s) and {icon_overrides} desktop icon override(s).")
PY
# IMPORTANT: Never run gtk-update-icon-cache on candy-icons — it drops 1400+ symlinked SVGs in GNOME Shell!
rm -f "$HOME/.local/share/icons/candy-icons/icon-theme.cache" \
      "$HOME/.local/share/icons/candy-icons/apps/scalable/net.nokyan.Resources.svg"
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
fi

echo "[5/7] Configuring GNOME / Desktop settings & Blur My Shell Qt blacklist..."
if command -v gsettings >/dev/null 2>&1; then
  gsettings_try_set org.gnome.shell disable-user-extensions false
  if command -v gnome-extensions >/dev/null 2>&1; then
    gnome-extensions enable blur-my-shell@aunetx 2>/dev/null || true
    gnome-extensions enable clipboard-indicator@tudmotu.com 2>/dev/null || true
    gnome-extensions enable azwallpaper@azwallpaper.gitlab.com 2>/dev/null || true
    gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com 2>/dev/null || true
  fi

  gsettings_try_set org.gnome.desktop.interface color-scheme 'prefer-dark'
  # accent-color exists on GNOME 47+ (Ubuntu 24.10 / 26.04+); safely skipped on Ubuntu 22.04 / 24.04
  gsettings_try_set org.gnome.desktop.interface accent-color 'pink'
  gsettings_try_set org.gnome.desktop.interface gtk-theme 'GTA-VI-Vice'
  gsettings_try_set org.gnome.desktop.interface icon-theme 'GTA-VI-Vice'
  gsettings_try_set org.gnome.desktop.interface cursor-theme 'Bibata-Modern-Ice'
  gsettings_try_set org.gnome.desktop.interface monospace-font-name 'JetBrainsMono Nerd Font 11'
  gsettings_try_set org.gnome.desktop.wm.preferences theme 'GTA-VI-Vice'

  gsettings_try_set org.gnome.desktop.background picture-uri "file://$ROOT_DIR/wallpapers/vice-sunset-4k.png"
  gsettings_try_set org.gnome.desktop.background picture-uri-dark "file://$ROOT_DIR/wallpapers/vice-sunset-4k.png"
  gsettings_try_set org.gnome.desktop.background picture-options 'zoom'
  gsettings_try_set org.gnome.desktop.screensaver picture-uri "file://$ROOT_DIR/wallpapers/vice-night-4k.png"

  if command -v dconf >/dev/null 2>&1; then
    dconf write /org/gnome/shell/extensions/user-theme/name "'GTA-VI-Vice'" || true
  fi

  gsettings_try_set org.gnome.shell.extensions.dash-to-dock custom-background-color true
  gsettings_try_set org.gnome.shell.extensions.dash-to-dock background-color '#120824'
  gsettings_try_set org.gnome.shell.extensions.dash-to-dock transparency-mode 'FIXED'
  gsettings_try_set org.gnome.shell.extensions.dash-to-dock background-opacity 0.58
  gsettings_try_set org.gnome.shell.extensions.dash-to-dock extend-height false
  gsettings_try_set org.gnome.shell.extensions.dash-to-dock custom-theme-running-dots-color '#FF4FA3'
  gsettings_try_set org.gnome.shell.extensions.dash-to-dock custom-theme-running-dots-border-color '#00E5FF'

  BMS_SCHEMA="$HOME/.local/share/gnome-shell/extensions/blur-my-shell@aunetx/schemas"
  if [[ -d "$BMS_SCHEMA" ]]; then
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell sigma 25 || true
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell brightness 0.65 || true
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell.panel blur true || true
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell.overview blur true || true
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell.dash-to-dock blur true || true
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell.lockscreen blur true || true
    # Disable window-level blur and blacklist Qt apps that lack native blur
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell.applications blur false || true
    gsettings --schemadir "$BMS_SCHEMA" set org.gnome.shell.extensions.blur-my-shell.applications blacklist \
      "['Plank', 'Conky', 'qbittorrent', 'org.qbittorrent.qBittorrent', 'VirtualBox', 'VirtualBox Machine', 'kdenlive', 'org.kde.kdenlive', 'qtcreator', 'TelegramDesktop', 'org.telegram.desktop']" || true
  fi

  # Reload ubuntu-dock so pinned, running, and Trash actors immediately refresh their icons
  if command -v gnome-extensions >/dev/null 2>&1 && gnome-extensions info ubuntu-dock@ubuntu.com 2>/dev/null | grep -q "ACTIVE"; then
    gnome-extensions disable ubuntu-dock@ubuntu.com 2>/dev/null || true
    sleep 1
    gnome-extensions enable ubuntu-dock@ubuntu.com 2>/dev/null || true
  fi
fi

if [[ "${XDG_CURRENT_DESKTOP:-}" == *"KDE"* ]] && command -v plasma-apply-colorscheme >/dev/null 2>&1; then
  plasma-apply-colorscheme GTA-VI-Vice >/dev/null 2>&1 || true
fi

echo "[6/7] Installing Warp Terminal GTA VI theme..."
mkdir -p "$HOME/.local/share/warp-terminal/themes"
cp -a "$ROOT_DIR/warp/gta_vi_vice.yaml" "$HOME/.local/share/warp-terminal/themes/gta_vi_vice.yaml"
cp -a "$ROOT_DIR/wallpapers/vice-warp-bg.jpg" "$HOME/.local/share/warp-terminal/themes/vice-warp-bg.jpg"

if [[ "$SKIP_GDM" == "true" ]]; then
  echo "[7/7] Skipping GDM login screen update (--skip-gdm)."
elif [[ -f "/usr/share/gnome-shell/theme/Yaru/gnome-shell-theme.gresource" ]] && command -v update-alternatives >/dev/null 2>&1; then
  echo "[7/7] Updating GDM login screen (sudo required)..."
  python3 "$ROOT_DIR/scripts/build_gdm_theme.py"
  sudo mkdir -p /usr/share/gnome-shell/theme/GTA-VI-Vice
  sudo cp "$ROOT_DIR/gdm/gta-vi-gdm-theme.gresource" /usr/share/gnome-shell/theme/GTA-VI-Vice/gnome-shell-theme.gresource
  sudo update-alternatives --install /usr/share/gnome-shell/gdm-theme.gresource gdm-theme.gresource /usr/share/gnome-shell/theme/GTA-VI-Vice/gnome-shell-theme.gresource 50
  sudo update-alternatives --set gdm-theme.gresource /usr/share/gnome-shell/theme/GTA-VI-Vice/gnome-shell-theme.gresource
else
  echo "[7/7] GDM Yaru base not detected on this desktop environment; skipping GDM step."
fi

echo "Done! Restart Firefox and qBittorrent (or log out and back in) for all changes to take effect."
