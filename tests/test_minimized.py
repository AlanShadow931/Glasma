# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

module = Path(__file__).resolve().parents[1] / "components/glasma-dock/qml/minimized.mjs"
qml = shutil.which("qml6") or shutil.which("qml", path="/usr/lib/qt6/bin")

script = """
import QtQml
import "%s" as Minimized
QtObject {
    Component.onCompleted: {
        const steps = [["a"], ["b", "a"], ["b", "c", "a"], ["b", "c"], ["c", "b", "a"], ["a", "b"], []]
        const states = []
        let order = []
        for (const ids of steps) {
            const next = Minimized.follow(order, ids)
            order = next.order
            states.push(next)
        }
        // The Trash and the two before it in a row of 9, then the next one in a row of 10.
        const places = [0, 1, 2].map(i => Minimized.place(i, 9, 48, 7, 30, 1280))
        // The length of a Dock too full for icons of 48, as it opens for one
        // more window: from 15 icons, which fit, to 30.
        const sizeFor = slots => Math.min(48, Math.floor((1000 - slots * 7) / slots))
        const openings = []
        for (let slots = 15; slots < 30; slots++)
            openings.push(Array.from({length: 21}, (_, i) => (slots + i / 20) * (Minimized.sizeBetween(slots + i / 20, sizeFor) + 7)))
        console.log("RESULT" + JSON.stringify({states: states, openings: openings, places: places, next: Minimized.place(1, 10, 48, 7, 30, 1280)}))
        Qt.quit()
    }
}
"""


@unittest.skipUnless(qml, "Qt's qml tool is not installed")
class MinimizedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.qml"
            path.write_text(script % module.as_uri())
            result = subprocess.run([qml, path], capture_output=True, text=True, timeout=60, env={
                **os.environ, "QT_QPA_PLATFORM": "offscreen", "QT_FORCE_STDERR_LOGGING": "1"})
        line = next((x for x in result.stderr.splitlines() if "RESULT" in x), None)
        if line is None:
            raise AssertionError(result.stderr)
        cls.result = json.loads(line.split("RESULT", 1)[1])

    def test_windows_keep_the_order_they_were_minimized_in(self):
        # Whatever order the task manager lists them in, the newest is last,
        # beside the Trash, also when it was minimized before.
        self.assertEqual([state["order"] for state in self.result["states"]],
                         [["a"], ["a", "b"], ["a", "b", "c"], ["b", "c"], ["b", "c", "a"], ["b", "a"], []])

    def test_the_row_opens_and_closes_where_the_window_is(self):
        # New ones open it beside the Trash; one that goes closes it in its place.
        self.assertEqual([state["gap"] for state in self.result["states"]], [1, 2, 3, 0, 3, 1, 0])

    def test_a_full_dock_does_not_shrink_and_grow_back(self):
        for lengths in self.result["openings"]:
            low, high = sorted((lengths[0], lengths[-1]))
            self.assertGreater(min(lengths), low - 1)
            self.assertLess(max(lengths), high + 1)
            self.assertLess(max(abs(a - b) for a, b in zip(lengths, lengths[1:])), 6)

    def test_places(self):
        # 9 icons of 48 with 7 between them and 30 for the dividers: 518 wide.
        self.assertEqual(self.result["places"], [851, 796, 741])
        # One more makes the centred row wider by half an icon on each side.
        self.assertEqual(self.result["next"], 851 + 27.5 - 55)


if __name__ == "__main__":
    unittest.main()
