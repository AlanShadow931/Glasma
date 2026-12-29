#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Give VirtualBox a launcher of the account's own that keeps it from crashing.

    virtualbox-launcher.py DATA_HOME

When the work area changes, as it does when a workspace opens or closes, VirtualBox
measures it with a hidden window. It cuts all signals of the one before, also
the signal by which Qt forgets that window's accessibility data, so with
accessibility on a later window at the same address gets the data of a deleted
one, and VirtualBox and its VMs crash (seen with VirtualBox 7.2 and Qt 6.12).

Qt turns accessibility on for every X11 program that finds the accessibility
bus, and VirtualBox runs on X11. An address that leads nowhere keeps it off,
for VirtualBox and the VMs it starts only.
"""
import os
import sys
from pathlib import Path

NAME = "virtualbox.desktop"
MARK = "X-Glasma-Launcher=virtualbox"
OLD_MARK = "X-PacOS-Launcher=virtualbox"  # Glasma was called PacOS up to 0.3.0
SETTING = "env AT_SPI_BUS_ADDRESS=disabled: "


def adapt(text):
    lines = []
    for line in text.splitlines():
        if line.startswith("Exec="):
            line = "Exec=" + SETTING + line[len("Exec="):]
        lines.append(line)
        if line == "[Desktop Entry]":
            lines.append(MARK)
    return "\n".join(lines) + "\n"


def update(data_home, data_dirs):
    """Write, refresh or drop the launcher; return what was done."""
    own = Path(data_home) / "applications" / NAME
    if own.exists() and not {MARK, OLD_MARK} & set(own.read_text(encoding="utf-8").splitlines()):
        return "kept"  # the user's own
    source = next((path for path in (Path(folder) / "applications" / NAME for folder in data_dirs) if path.is_file()), None)
    if source is None:
        if own.exists():
            own.unlink()
            return "removed"
        return "absent"
    own.parent.mkdir(parents=True, exist_ok=True)
    own.write_text(adapt(source.read_text(encoding="utf-8")), encoding="utf-8")
    return "written"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folders = (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")
    done = update(sys.argv[1], [folder for folder in folders if folder])
    if done == "written":
        print("VirtualBox: added a launcher that keeps it from crashing when a workspace opens or closes."
              " It counts once VirtualBox and all its VMs were closed.")
    elif done == "kept":
        print(f"VirtualBox: left your own {NAME} alone. To keep VirtualBox from crashing when a workspace opens"
              f" or closes, begin its Exec lines with: {SETTING}")
