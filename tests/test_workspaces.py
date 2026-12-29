# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

source = Path(os.environ.get("WORKSPACES_SCRIPT") or
              Path(__file__).resolve().parents[1] / "components/glasma-workspaces/contents/code/main.js")
qml = shutil.which("qml6") or shutil.which("qml", path="/usr/lib/qt6/bin")

# Runs the script in a pretend KWin with one screen, whose panels are there on
# every desktop but a workspace, and with a clock that moves only when told to.
script = """
import QtQml
QtObject {
    function signal() { const f = []; return {connect: g => f.push(g), emit: (...a) => f.slice().forEach(g => g(...a))} }
    function kwin() {
        const k = {now: 1000, timers: [], windows: [], list: [{name: "Desktop 1"}]}
        const alone = () => k.current.name.startsWith("Workspace")
        const area = () => alone() ? {x: 0, y: 0, width: 1920, height: 1080} : {x: 0, y: 30, width: 1920, height: 980}
        k.current = k.list[0]
        const ws = k.ws = {
            get desktops() { return k.list }, windowList: () => k.windows, activeWindow: null,
            clientArea: kind => kind === 0 ? {x: 0, y: 0, width: 1920, height: 1080} : area(),
            createDesktop: (n, name) => { k.list = k.list.slice(); k.list.splice(n, 0, {name: name}); ws.desktopsChanged.emit() },
            removeDesktop: d => { k.list = k.list.filter(o => o !== d); ws.desktopsChanged.emit() },
            get currentDesktop() { return k.current },
            set currentDesktop(d) {
                if (d === k.current) return
                k.current = d; ws.currentDesktopChanged.emit()
                k.windows.filter(w => w.maximizeMode === 3).forEach(w => w.frameGeometry = area())
            }}
        for (const s of ["windowAdded", "windowRemoved", "windowActivated", "currentDesktopChanged", "desktopsChanged"]) ws[s] = signal()
        k.open = name => {
            let frame = area(), desktops = [k.current], mode = 3
            const w = {resourceClass: name, resourceName: name, normalWindow: true, moveable: true, transientFor: null,
                get frameGeometry() { return frame }, set frameGeometry(f) { frame = f; w.frameGeometryChanged.emit() },
                get desktops() { return desktops }, set desktops(d) { desktops = d; w.desktopsChanged.emit() },
                get maximizeMode() { return mode }, set maximizeMode(m) { mode = m; w.maximizedChanged.emit() }}
            for (const s of ["maximizedChanged", "frameGeometryChanged", "interactiveMoveResizeFinished", "fullScreenChanged",
                             "desktopsChanged", "minimizedChanged", "windowClassChanged"]) w[s] = signal()
            k.windows.push(w); ws.activeWindow = w; ws.windowAdded.emit(w)
            return w
        }
        k.rename = (w, name) => { w.resourceClass = name; w.windowClassChanged.emit() }
        k.close = w => { k.windows = k.windows.filter(o => o !== w); ws.windowRemoved.emit(w) }
        k.wait = ms => {
            for (const end = k.now + ms;;) {
                const next = k.timers.filter(t => t.at <= end).sort((a, b) => a.at - b.at)[0]
                if (!next) { k.now = end; return }
                k.now = next.at; k.timers = k.timers.filter(t => t !== next); next.timeout.emit()
            }
        }
        function QTimer() { this.timeout = signal(); this.stop = () => {}; this.start = ms => { this.at = k.now + ms; k.timers.push(this) } }
        new Function("workspace", "KWin", "readConfig", "callDBus", "QTimer", "Date", %s)(
            ws, {ScreenArea: 0, MaximizeArea: 1}, (key, preset) => key === "WorkspacePrefix" ? "Workspace · " : preset, () => {}, QTimer, {now: () => k.now})
        return k
    }
    function visit(first, last, delay) {
        const k = kwin(), w = k.open(first), out = {}
        if (last) { k.wait(delay); k.rename(w, last) }
        k.wait(2000)
        out.desktop = k.current.name
        k.ws.currentDesktop = k.list[0]; k.wait(1000)
        out.away = w.frameGeometry.height
        k.ws.currentDesktop = w.desktops[0]; k.wait(1000)
        k.close(w); k.wait(2500)
        out.left = k.list.map(d => d.name)
        return out
    }
    Component.onCompleted: {
        try {
            console.log("RESULT" + JSON.stringify({app: visit("kate"), vm: visit("VirtualBoxVM", "VirtualBox Machine", 1),
                                                   late: visit("VirtualBoxVM", "VirtualBox Machine", 300), probe: visit("VirtualBoxVM")}))
        } catch (e) { console.log("FAILED", e, e.stack) }
        Qt.quit()
    }
}
"""


@unittest.skipUnless(qml, "Qt's qml tool is not installed")
class WorkspacesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.qml"
            path.write_text(script % json.dumps(source.read_text(encoding="utf-8")), encoding="utf-8")
            result = subprocess.run([qml, path], capture_output=True, text=True, timeout=60, env={
                **os.environ, "QT_QPA_PLATFORM": "offscreen", "QT_FORCE_STDERR_LOGGING": "1",
                "XDG_CACHE_HOME": folder})
        line = next((line for line in result.stderr.splitlines() if "RESULT" in line), None)
        if line is None:
            raise AssertionError(result.stderr)
        cls.result = json.loads(line.split("RESULT", 1)[1])

    def check(self, name, desktop):
        self.assertEqual(self.result[name], {"desktop": desktop, "away": 1080, "left": ["Desktop 1"]})

    def test_a_window_keeps_its_size_while_its_workspace_is_left(self):
        self.check("app", "Workspace · kate · 2")

    # A VM's window opens under the name of VirtualBox's measuring window.
    def test_so_does_one_that_gets_its_name_after_it_opens(self):
        self.check("vm", "Workspace · VirtualBox Machine · 2")
        self.check("late", "Workspace · VirtualBox Machine · 2")

    def test_the_measuring_window_of_virtualbox_gets_no_workspace(self):
        self.assertEqual(self.result["probe"]["desktop"], "Desktop 1")


if __name__ == "__main__":
    unittest.main()
