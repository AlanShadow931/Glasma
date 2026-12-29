#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Take an account over from PacOS, the name of Glasma up to 0.3.0.

    migrate-from-pacos.py settings CONFIG STATE BACKUP
    migrate-from-pacos.py clean HOME DATA CONFIG STATE

"settings" gives Glasma the panels, wallpaper and settings PacOS had; run it
while plasmashell is stopped, or it writes its old layout over them. Files that
Glasma has already are left alone. "clean" then removes the files install.sh of
PacOS made. Its backups of the configuration stay in STATE/pacos/backups.
install.sh --apply runs both, and moves the keys in kwinrc and kdeglobals.
"""
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

OLD_LAYOUT = "plasma-local.pacos.shell-appletsrc"
NEW_LAYOUT = "plasma-local.glasma.shell-appletsrc"
DEFAULT_LAYOUT = "plasma-org.kde.plasma.desktop-appletsrc"
SETTINGS = ("dockrc", "decorationrc", "alertsrc")
OLD_SETTINGS = {"dockrc": "pacos-dockrc", "decorationrc": "pacosdecorationrc", "alertsrc": "pacosalertsrc"}
NEW_SETTINGS = {"dockrc": "glasma-dockrc", "decorationrc": "glasmadecorationrc", "alertsrc": "glasmaalertsrc"}
WALLPAPERS = [name + kind for name in ("Dunes", "Aurora", "Ribbons") for kind in ("", "-Ocean")]
# Whole names only: a path of the user's may well have "PacOS" in it.
RENAMES = (
    (rb"(?m)^(plugin=)local\.pacos\.(dock|systemmenu|appname)(?=\r?$)", rb"\1local.glasma.\2"),
    (rb"(?m)^(shell=|ShellPackage=)local\.pacos\.shell(?=\r?$)", rb"\1local.glasma.shell"),
    (rb"(/wallpapers/)PacOS-(?=(?:Dunes|Aurora|Ribbons)(?:-Ocean)?(?:[/,\s]|$))", rb"\1Glasma-"),
    (rb"(?m)^\[kwin4_decoration_qml_pacos\](?=\r?$)", rb"[kwin4_decoration_qml_glasma]"),
    # The icon theme GTK apps use, which Plasma writes there.
    (rb"(?m)^((?:gtk-icon-theme-name=|Net/IconThemeName )\"?)PacOS-(?=(?:Dark|Light)\"?\r?$)", rb"\1Glasma-"),
)


def write_atomic(path, data, mode):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(data)
    try:
        temporary.chmod(mode & 0o777)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def renamed(data):
    for old, new in RENAMES:
        data = re.sub(old, new, data)
    return data


def migrate_settings(config, state, backup):
    backup.mkdir(parents=True, exist_ok=True)

    def save(path):
        copy = backup / path.relative_to(config)
        if path.is_file() and not copy.exists():
            copy.parent.mkdir(exist_ok=True)
            shutil.copy2(path, copy)

    # The old layout stays until clean, should the new shell not start.
    old, new = config / OLD_LAYOUT, config / NEW_LAYOUT
    save(old)
    if old.is_file() and not (new.is_file() and b"[Containments]" in new.read_bytes()):
        save(new)
        write_atomic(new, renamed(old.read_bytes()), old.stat().st_mode)
    # The one of Plasma's own desktop is a link to it on an account that never
    # ran that desktop, for the Wallpaper page of System Settings.
    default = config / DEFAULT_LAYOUT
    if default.is_symlink() and os.readlink(default) == OLD_LAYOUT:
        default.unlink()
        default.symlink_to(NEW_LAYOUT)
    saved = config / (DEFAULT_LAYOUT + ".pacos-saved")
    if saved.is_file():
        saved.rename(config / (DEFAULT_LAYOUT + ".glasma-saved"))

    for name in ("plasmashellrc", "kscreenlockerrc", "auroraerc", "gtkrc", "gtkrc-2.0", "gtk-3.0/settings.ini",
                 "gtk-4.0/settings.ini", "xsettingsd/xsettingsd.conf"):
        path = config / name
        if path.is_file():
            data = path.read_bytes()
            if renamed(data) != data:
                save(path)
                write_atomic(path, renamed(data), path.stat().st_mode)
    for name in SETTINGS:
        old, new = config / OLD_SETTINGS[name], config / NEW_SETTINGS[name]
        save(old)
        if old.is_file() and not new.exists():
            old.rename(new)
    # The recent apps of the Dock.
    old, new = state / "pacos/dockrc", state / "glasma/dockrc"
    if old.is_file() and not new.exists():
        new.parent.mkdir(parents=True, exist_ok=True)
        old.rename(new)


def leftovers(home, data, config, state):
    plugins = home / ".local/lib/qt6/plugins"
    units = config / "systemd/user"
    yield from (data / "plasma/plasmoids" / f"local.pacos.{name}" for name in ("dock", "systemmenu", "appname"))
    yield data / "plasma/shells/local.pacos.shell"
    yield from (data / "plasma/look-and-feel" / name for name in ("local.pacos.desktop", "local.pacos.light.desktop"))
    yield data / "plasma/desktoptheme/pacos-glass"
    yield data / "union/styles/pacos"
    yield from (data / "color-schemes" / name for name in ("PacOSDark.colors", "PacOSLight.colors"))
    yield from (data / "icons" / name for name in ("PacOS-Dark", "PacOS-Light"))
    yield from (data / "wallpapers" / f"PacOS-{name}" for name in WALLPAPERS)
    yield from (data / "kwin/scripts" / name for name in ("pacos-spaces", "pacos-workspaces", "pacos-gestures"))
    yield from (data / "kwin/effects" / name for name in ("pacos-motion", "pacos-genie"))
    yield data / "kwin/decorations/kwin4_decoration_qml_pacos"
    yield from sorted(data.glob("locale/*/LC_MESSAGES/pacos.mo"))
    yield from (data / "applications" / name for name in
                ("local.pacos.dock.desktop", "kcm_pacos_dock.desktop", "kcm_pacos_glass.desktop", "kcm_pacos_wallpaper.desktop"))
    yield data / "systemsettings/categories/settings-pacos.desktop"
    yield plugins / "org.kde.kdecoration3/org.kde.pacos.so"
    yield plugins / "kwin/effects/plugins/pacosinner.so"
    yield plugins / "generic/pacosalerts.so"
    yield plugins / "pacos"
    yield from (plugins / "plasma/kcms/systemsettings" / f"kcm_pacos_{name}.so" for name in ("dock", "glass", "wallpaper"))
    yield home / ".local/lib/qt6/qml/org/pacos"
    yield home / ".local/bin/pacos-dock"
    yield units / "pacos-dock.service"
    yield units / "plasma-kwin_wayland.service.d/zz-pacos.conf"
    yield units / "plasma-plasmashell.service.d/zz-pacos.conf"
    yield from (config / "plasma-workspace/env" / name for name in ("pacos.sh", "pacos-alerts.sh"))
    yield config / OLD_LAYOUT
    yield state / "pacos/build"


def clean(home, data, config, state):
    removed = 0
    for path in leftovers(home, data, config, state):
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        elif path.exists() or path.is_symlink():
            path.unlink()
        else:
            continue
        removed += 1
    return removed


if __name__ == "__main__":
    paths = [Path(argument) for argument in sys.argv[2:]]
    if sys.argv[1:2] == ["settings"] and len(paths) == 3:
        migrate_settings(*paths)
    elif sys.argv[1:2] == ["clean"] and len(paths) == 4:
        print(f"Removed {clean(*paths)} files and folders of PacOS.")
    else:
        sys.exit(__doc__)
