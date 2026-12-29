# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "migrate_from_pacos", Path(__file__).resolve().parents[1] / "scripts/migrate-from-pacos.py"
)
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)

LAYOUT = b"""[Containments][1][Wallpaper][org.kde.image][General]
Image=file:///home/me/.local/share/wallpapers/PacOS-Aurora/
SlidePaths=/home/me/PacOS-Aurora,/home/me/.local/share/wallpapers/PacOS-Dunes-Ocean,/home/me/wallpapers/PacOS-Dunes-mine
[Containments][2][Applets][31]
plugin=local.pacos.systemmenu
[Containments][2][Applets][32]
plugin=local.pacos.appname
[Containments][2][General]
AppletOrder=31;29;30
[Containments][28][Applets][5]
plugin=local.pacos.dock
[Containments][28][Applets][5][Configuration][General]
launchers=applications:one.desktop,file:///home/me/PacOS/two.desktop
note=local.pacos.dock
"""


class MigrationTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.config, self.data, self.state = (self.home / name for name in (".config", ".local/share", ".local/state"))
        for path in (self.config, self.data, self.state):
            path.mkdir(parents=True)
        self.backup = self.state / "glasma/backups/now"

    def write(self, path, data=b"x\n"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def settings(self):
        migration.migrate_settings(self.config, self.state, self.backup)

    def test_the_layout_keeps_its_panels_and_pins(self):
        old = self.write(self.config / migration.OLD_LAYOUT, LAYOUT)
        old.chmod(0o600)
        shell = self.write(self.config / "plasmashellrc", b"[General]\nshell=local.pacos.shell\n[Shell]\nShellPackage=local.pacos.shell\n")
        self.settings()
        expected = LAYOUT
        for before, after in ((b"plugin=local.pacos.", b"plugin=local.glasma."), (b"share/wallpapers/PacOS-", b"share/wallpapers/Glasma-")):
            expected = expected.replace(before, after)
        new = self.config / migration.NEW_LAYOUT
        self.assertEqual(new.read_bytes(), expected)
        self.assertEqual(new.stat().st_mode & 0o777, 0o600)
        self.assertEqual(shell.read_bytes(), b"[General]\nshell=local.glasma.shell\n[Shell]\nShellPackage=local.glasma.shell\n")
        self.assertEqual((self.backup / migration.OLD_LAYOUT).read_bytes(), LAYOUT)
        self.assertIn(b"local.pacos.shell", (self.backup / "plasmashellrc").read_bytes())

    def test_what_glasma_has_already_stays(self):
        self.write(self.config / migration.OLD_LAYOUT, LAYOUT)
        self.write(self.config / "pacos-dockrc", b"old\n")
        layout = self.write(self.config / migration.NEW_LAYOUT, b"[Containments][1]\nplugin=mine\n")
        dock = self.write(self.config / "glasma-dockrc", b"new\n")
        self.settings()
        self.assertEqual(layout.read_bytes(), b"[Containments][1]\nplugin=mine\n")
        self.assertEqual(dock.read_bytes(), b"new\n")

    def test_settings_and_recent_apps_move(self):
        self.write(self.config / "pacos-dockrc", b"dock\n")
        self.write(self.config / "pacosdecorationrc", b"corners\n")
        self.write(self.config / "pacosalertsrc", b"alerts\n")
        self.write(self.state / "pacos/dockrc", b"recent\n")
        self.write(self.config / "auroraerc", b"[kwin4_decoration_qml_pacos]\ncornerRadius=20\n")
        self.settings()
        self.settings()  # a second time changes nothing
        for path, data in ((self.config / "glasma-dockrc", b"dock\n"), (self.config / "glasmadecorationrc", b"corners\n"),
                           (self.config / "glasmaalertsrc", b"alerts\n"), (self.state / "glasma/dockrc", b"recent\n"),
                           (self.config / "auroraerc", b"[kwin4_decoration_qml_glasma]\ncornerRadius=20\n")):
            self.assertEqual(path.read_bytes(), data)
        self.assertFalse((self.config / "pacos-dockrc").exists())

    def test_the_link_for_the_wallpaper_page_follows(self):
        self.write(self.config / migration.OLD_LAYOUT, LAYOUT)
        link = self.config / migration.DEFAULT_LAYOUT
        link.symlink_to(migration.OLD_LAYOUT)
        self.write(self.config / (migration.DEFAULT_LAYOUT + ".pacos-saved"), b"original\n")
        self.settings()
        self.assertEqual(os.readlink(link), migration.NEW_LAYOUT)
        self.assertEqual((self.config / (migration.DEFAULT_LAYOUT + ".glasma-saved")).read_bytes(), b"original\n")

    def test_gtk_apps_get_the_icons_too(self):
        gtk = self.write(self.config / "gtk-3.0/settings.ini", b"[Settings]\ngtk-icon-theme-name=PacOS-Dark\ngtk-theme-name=Breeze\n")
        gtk4 = self.write(self.config / "gtk-4.0/settings.ini", b"[Settings]\ngtk-icon-theme-name=PacOS-Dark-mine\n")
        x11 = self.write(self.config / "xsettingsd/xsettingsd.conf", b'Net/IconThemeName "PacOS-Light"\n')
        self.settings()
        self.assertEqual(gtk.read_bytes(), b"[Settings]\ngtk-icon-theme-name=Glasma-Dark\ngtk-theme-name=Breeze\n")
        self.assertEqual(gtk4.read_bytes(), b"[Settings]\ngtk-icon-theme-name=PacOS-Dark-mine\n")
        self.assertEqual(x11.read_bytes(), b'Net/IconThemeName "Glasma-Light"\n')
        self.assertIn(b"PacOS-Dark", (self.backup / "gtk-3.0/settings.ini").read_bytes())

    def test_clean_removes_only_what_pacos_installed(self):
        paths = list(migration.leftovers(self.home, self.data, self.config, self.state))
        for path in paths:
            self.write(path / "file" if path.suffix == "" or path.name.startswith("local.pacos") and "applications" not in path.parts else path)
        kept = [self.write(path) for path in (
            self.state / "pacos/backups/20261229/kwinrc", self.data / "wallpapers/PacOS-mine/a.jpg", self.data / "icons/PacOS-Dark-mine/index.theme",
            self.config / "systemd/user/plasma-kwin_wayland.service.d/other.conf", self.home / ".local/bin/other", self.home / "PacOS/install.sh")]
        self.assertEqual(migration.clean(self.home, self.data, self.config, self.state), len(paths))
        self.assertFalse([path for path in paths if path.exists()])
        self.assertTrue(all(path.exists() for path in kept))
        self.assertEqual(migration.clean(self.home, self.data, self.config, self.state), 0)


if __name__ == "__main__":
    unittest.main()
