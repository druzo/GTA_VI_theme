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

echo "[1/5] Removing GTK4/GTK3, Qt/KDE, and theme files..."
rm -f "$HOME/.config/gtk-4.0/gtk.css" "$HOME/.config/gtk-4.0/gtk-dark.css" "$HOME/.config/gtk-4.0/settings.ini"
rm -f "$HOME/.config/gtk-3.0/gtk.css" "$HOME/.config/gtk-3.0/gtk-dark.css" "$HOME/.config/gtk-3.0/settings.ini"
rm -f "$HOME/.local/share/themes/GTA-VI-Vice" "$HOME/.themes/GTA-VI-Vice"
rm -f "$HOME/.local/share/icons/GTA-VI-Vice" "$HOME/.icons/GTA-VI-Vice"
rm -f "$HOME/.local/share/color-schemes/GTA-VI-Vice.colors"
rm -f "$HOME/.config/qt5ct/colors/GTA-VI-Vice.conf" "$HOME/.config/qt6ct/colors/GTA-VI-Vice.conf"

if [[ -f "$BACKUP_DIR/config/kdeglobals" ]]; then
  cp -a "$BACKUP_DIR/config/kdeglobals" "$HOME/.config/kdeglobals"
elif [[ -f "$HOME/.config/kdeglobals" ]] && grep -q "ColorScheme=GTA-VI-Vice" "$HOME/.config/kdeglobals" 2>/dev/null; then
  rm -f "$HOME/.config/kdeglobals"
fi

if [[ -d "$BACKUP_DIR/config/gtk-4.0" ]]; then
  cp -a "$BACKUP_DIR/config/gtk-4.0/." "$HOME/.config/gtk-4.0/"
fi
if [[ -d "$BACKUP_DIR/config/gtk-3.0" ]]; then
  cp -a "$BACKUP_DIR/config/gtk-3.0/." "$HOME/.config/gtk-3.0/"
fi

echo "[2/5] Restoring Firefox profile customizations..."
python3 - "$BACKUP_DIR" <<'PY'
import configparser
import shutil
import sys
from pathlib import Path

backup_root = Path(sys.argv[1]) / "firefox"
roots = [
    ("snap", Path.home() / "snap" / "firefox" / "common" / ".mozilla" / "firefox"),
    ("native", Path.home() / ".mozilla" / "firefox"),
]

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
        target_css = prof_dir / "chrome" / "userChrome.css"
        if (bdir / "userChrome.css").is_file():
            shutil.copy2(bdir / "userChrome.css", target_css)
        elif target_css.is_file() and "GTA VI / Vice City" in target_css.read_text(encoding="utf-8", errors="ignore"):
            target_css.unlink()
            try:
                target_css.parent.rmdir()
            except OSError:
                pass

        user_js = prof_dir / "user.js"
        if (bdir / "user.js").is_file():
            shutil.copy2(bdir / "user.js", user_js)
        elif user_js.is_file():
            lines = [
                ln for ln in user_js.read_text(encoding="utf-8", errors="ignore").splitlines()
                if "GTA-VI-Vice" not in ln
            ]
            if lines:
                user_js.write_text("\n".join(lines) + "\n", encoding="utf-8")
            else:
                user_js.unlink()

apps_dir = Path.home() / ".local" / "share" / "applications"
apps_backup = Path(sys.argv[1]) / "applications"
for fname in (
    "firefox_firefox.desktop",
    "thunderbird_thunderbird.desktop",
    "thunderbird.desktop",
    "bitwarden_bitwarden.desktop",
    "snap-store_snap-store.desktop",
    "net.nokyan.Resources.desktop",
    "code_code.desktop",
    "telegram-desktop_telegram-desktop.desktop",
    "retroarch_retroarch.desktop",
    "firmware-updater_firmware-updater.desktop",
    "desktop-security-center_desktop-security-center.desktop",
):
    user_file = apps_dir / fname
    bfile = apps_backup / fname
    if bfile.is_file():
        shutil.copy2(bfile, user_file)
    elif user_file.is_file() and "# GTA-VI-Vice-Icon" in user_file.read_text(encoding="utf-8", errors="ignore"):
        user_file.unlink()
PY
rm -f "$HOME/.local/share/icons/candy-icons/icon-theme.cache" \
      "$HOME/.local/share/icons/candy-icons/apps/scalable/net.nokyan.Resources.svg"
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
fi

echo "[3/5] Restoring Warp Terminal settings..."
if [[ -f "$BACKUP_DIR/config/warp-settings.toml" ]]; then
  cp -a "$BACKUP_DIR/config/warp-settings.toml" "$HOME/.config/warp-terminal/settings.toml"
fi
rm -f "$HOME/.local/share/warp-terminal/themes/gta_vi_vice.yaml" "$HOME/.local/share/warp-terminal/themes/vice-warp-bg.jpg"

echo "[4/5] Restoring dconf / GNOME settings..."
if [[ -f "$BACKUP_DIR/dconf-backup.ini" ]] && command -v dconf >/dev/null 2>&1; then
  dconf load / < "$BACKUP_DIR/dconf-backup.ini"
fi

if [[ "$SKIP_GDM" == "true" ]]; then
  echo "[5/5] Skipping GDM login screen rollback (--skip-gdm)."
elif command -v update-alternatives >/dev/null 2>&1; then
  echo "[5/5] Reverting GDM login screen theme (sudo required)..."
  if sudo update-alternatives --query gdm-theme.gresource 2>/dev/null | grep -q "/usr/share/gnome-shell/theme/GTA-VI-Vice/gnome-shell-theme.gresource"; then
    sudo update-alternatives --remove gdm-theme.gresource /usr/share/gnome-shell/theme/GTA-VI-Vice/gnome-shell-theme.gresource || true
    sudo update-alternatives --auto gdm-theme.gresource || true
  fi
  sudo rm -rf /usr/share/gnome-shell/theme/GTA-VI-Vice
fi

echo "Rollback complete! Log out and back in to refresh GNOME Shell."
