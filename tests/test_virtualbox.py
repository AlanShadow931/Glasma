# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import tempfile
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("virtualbox_launcher", root / "scripts/virtualbox-launcher.py")
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)

original = """[Desktop Entry]
Name=Oracle VirtualBox
Exec=VirtualBox %U
TryExec=VirtualBox
Actions=Manager;

[Desktop Action Manager]
Exec=VirtualBox
"""


class VirtualBoxTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home, self.system = Path(folder.name) / "home", Path(folder.name) / "system"
        self.own = self.home / "applications/virtualbox.desktop"
        self.source = self.system / "applications/virtualbox.desktop"
        self.source.parent.mkdir(parents=True)
        self.source.write_text(original, encoding="utf-8")

    def update(self):
        return launcher.update(self.home, [self.home / "none", self.system])

    def test_every_way_to_start_it_has_the_setting(self):
        self.assertEqual(self.update(), "written")
        lines = self.own.read_text(encoding="utf-8").splitlines()
        self.assertEqual([line for line in lines if line.startswith("Exec=")],
                         ["Exec=env AT_SPI_BUS_ADDRESS=disabled: VirtualBox %U",
                          "Exec=env AT_SPI_BUS_ADDRESS=disabled: VirtualBox"])
        self.assertIn("TryExec=VirtualBox", lines)
        self.assertEqual(lines[:2], ["[Desktop Entry]", launcher.MARK])

    def test_a_second_run_follows_the_one_of_virtualbox(self):
        self.update()
        self.source.write_text(original.replace("Oracle ", ""), encoding="utf-8")
        self.assertEqual(self.update(), "written")
        text = self.own.read_text(encoding="utf-8")
        self.assertIn("Name=VirtualBox\n", text)
        self.assertEqual(text.count(launcher.MARK), 1)
        self.assertEqual(text.count("AT_SPI_BUS_ADDRESS"), 2)

    def test_the_users_own_launcher_stays(self):
        self.own.parent.mkdir(parents=True)
        self.own.write_text(original, encoding="utf-8")
        self.assertEqual(self.update(), "kept")
        self.assertEqual(self.own.read_text(encoding="utf-8"), original)

    def test_it_goes_with_virtualbox(self):
        self.update()
        self.source.unlink()
        self.assertEqual(self.update(), "removed")
        self.assertFalse(self.own.exists())
        self.assertEqual(self.update(), "absent")

    def test_the_uninstaller_knows_the_mark(self):
        self.assertIn(launcher.MARK, (root / "uninstall.sh").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
