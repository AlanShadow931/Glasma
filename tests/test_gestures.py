# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

package = Path(__file__).resolve().parents[1] / "components/pacos-gestures"
qml = shutil.which("qml6") or shutil.which("qml", path="/usr/lib/qt6/bin")

# A pretend org.kde.kwin: its gestures are made by the test, and World answers
# the D-Bus calls as KWin, the Dock and Plasma do. Animations are fast.
module = {
    "qmldir": "module org.kde.kwin\nsingleton World 1.0 World.qml\nsingleton Workspace 1.0 Workspace.qml\nDBusCall 1.0 DBusCall.qml\n"
              "PinchGestureHandler 1.0 PinchGestureHandler.qml\nSwipeGestureHandler 1.0 SwipeGestureHandler.qml\n",
    "Workspace.qml": """pragma Singleton
import QtQml
QtObject { property int desktopGridHeight: 1; property var activeWindow: null; signal windowAdded(var window); signal windowRemoved(var window) }""",
    "DBusCall.qml": """import QtQml
QtObject {
    property string service; property string path; property string dbusInterface; property string method
    property var arguments: []
    signal finished(var values)
    signal failed()
    function call() { World.answer(this) }
}""",
    "PinchGestureHandler.qml": """import QtQml
QtObject {
    enum Direction { Expanding, Contracting }
    property int direction; property int fingerCount; property real progress
    signal activated(); signal cancelled()
    Component.onCompleted: World.handlers.push({name: fingerCount + (direction === PinchGestureHandler.Direction.Contracting ? " together" : " apart"), handler: this})
}""",
    "SwipeGestureHandler.qml": """import QtQml
QtObject {
    enum Direction { Invalid, Down, Left, Up, Right }
    property int direction; property int fingerCount
    signal activated()
    Component.onCompleted: World.handlers.push({name: fingerCount + " " + ["", "down", "left", "up", "right"][direction], handler: this})
}""",
    "World.qml": """pragma Singleton
import QtQml
QtObject {
    property var handlers: []
    property var active: []
    property string mode: "ModeAllDesktops"
    property bool desktop: false
    property var launchpad: null
    property bool dock: true
    property bool panelLauncher: false
    property var held: null
    // "4 apart" is a whole gesture, "4 apart 0.5" stops there and "lift" ends
    // it; "dock" opens the launchpad with the Dock.
    function make(step) {
        if (step === "dock") { openLaunchpad(); return true }
        if (step === "lift") { if (held.progress >= 1) held.activated(); else held.cancelled(); return true }
        const [fingers, way, to] = step.split(" ")
        const found = handlers.filter(h => h.name === fingers + " " + way)
        if (found.length !== 1) return false
        held = found[0].handler
        if (fingers === "3") { held.activated(); return true }
        for (const part of [0.1, 0.5, 1]) held.progress = part * (to || 2)
        if (!to) held.activated()
        return true
    }
    function openLaunchpad() {
        if (launchpad) return
        const screen = {width: 1920, height: 1080}
        launchpad = {resourceClass: "pacos-dock", normalWindow: true, width: 1920, height: 1080, output: {geometry: screen}, opacity: 1}
        Workspace.windowAdded(launchpad)
    }
    function closeLaunchpad() {
        const window = launchpad
        launchpad = null
        if (window) Workspace.windowRemoved(window)
        return window !== null
    }
    function toggle(effect) { active = active.includes(effect) ? active.filter(e => e !== effect) : active.concat(effect) }
    function answer(call) {
        const a = call.arguments, what = [call.service, call.path, call.dbusInterface, call.method].join(" ")
        switch (what) {
        case "org.kde.KWin /Effects org.freedesktop.DBus.Properties Get":
            if (a.join() !== "org.kde.kwin.Effects,activeEffects") throw what + a
            return call.finished([active])
        case "org.kde.KWin /KWin org.freedesktop.DBus.Properties Get":
            if (a.join() !== "org.kde.KWin,showingDesktop") throw what + a
            return call.finished([desktop])
        case "org.kde.KWin /Effects org.kde.kwin.Effects supportInformation":
            return call.finished(["windowview:\\nactiveView: \\nmode: " + mode + "\\nsearchText: \\n"])
        case "org.kde.KWin /KWin org.kde.KWin showDesktop":
            desktop = a[0]
            return call.finished([])
        case "org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component invokeShortcut":
            if (a[0] === "Overview") toggle("overview")
            // As in KWin: the windows are put up, taken over or put back.
            else if (a[0] === "ExposeClass" && active.includes("windowview") && mode !== "ModeWindowClass") mode = "ModeWindowClass"
            else if (a[0] === "ExposeClass") { mode = "ModeWindowClass"; toggle("windowview") }
            else throw what + a
            return call.finished([])
        case "local.pacos.dock /Launchpad local.pacos.dock.Launchpad open":
            if (!dock) return call.failed()
            Qt.callLater(openLaunchpad)
            return call.finished([])
        case "local.pacos.dock /Launchpad local.pacos.dock.Launchpad close":
            if (!dock) return call.failed()
            return call.finished([closeLaunchpad()])
        case "org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell activateLauncherMenu":
            panelLauncher = true
            return call.finished([])
        }
        throw what
    }
}""",
}

main = """
import QtQuick
import org.kde.kwin
Item {
    function state() {
        const solid = World.launchpad ? Math.round(World.launchpad.opacity * 100) : 0
        return [...World.active, World.desktop ? "desktop" : "", solid === 100 ? "launchpad" : solid ? "launchpad " + solid + "%" : "",
                World.panelLauncher ? "panel launcher" : ""].filter(s => s).join(" ")
    }
    Component.onCompleted: {
        const setup = SETUP
        Object.assign(World, setup.world || {}); Object.assign(Workspace, setup.workspace || {})
        const script = Qt.createComponent("SCRIPT")
        if (script.status !== Component.Ready) { console.log("RESULT", JSON.stringify([script.errorString()])); return Qt.exit(0) }
        kept = script.createObject(this)
        steps.start()
    }
    property var kept: null
    property var result: []
    Timer {
        id: steps
        property var left: GESTURES
        interval: 100
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            if (made !== undefined) result.push(made ? state() : "no such gesture")
            if (!left.length) { stop(); console.log("RESULT", JSON.stringify(result)); Qt.exit(0); return }
            made = World.make(left.shift())
        }
        property var made
    }
}
"""


@unittest.skipUnless(qml, "needs the qml tool of Qt 6")
class GesturesTest(unittest.TestCase):
    app = {"activeWindow": {"normalWindow": True, "dialog": False}}

    def states(self, gestures, duration=20, **setup):
        """What is open after each of the gestures."""
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            kwin = folder / "org/kde/kwin"
            kwin.mkdir(parents=True)
            for name, text in module.items():
                (kwin / name).write_text(text)
            kirigami = folder / "org/kde/kirigami"
            kirigami.mkdir()
            (kirigami / "qmldir").write_text("module org.kde.kirigami\nsingleton Units 1.0 Units.qml\n")
            (kirigami / "Units.qml").write_text(f"pragma Singleton\nimport QtQml\nQtObject {{ property int longDuration: {duration} }}")
            script = (package / "contents/ui/main.qml").as_uri()
            (folder / "main.qml").write_text(main.replace("SETUP", json.dumps(setup)).replace("SCRIPT", script)
                                             .replace("GESTURES", json.dumps(gestures)))
            environment = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "QT_FORCE_STDERR_LOGGING": "1", "HOME": str(folder),
                           "XDG_CACHE_HOME": str(folder), "QT_QPA_GENERIC_PLUGINS": ""}
            run = subprocess.run([qml, "-I", str(folder), str(folder / "main.qml")], env=environment, text=True,
                                 capture_output=True, timeout=30)
        result = [line.split("RESULT ", 1)[1] for line in run.stderr.splitlines() if "RESULT " in line]
        self.assertTrue(result, run.stderr)
        self.assertNotIn("Error", run.stderr)
        return json.loads(result[0])

    def test_pinch_and_spread(self):
        self.assertEqual(self.states(["4 together", "4 apart", "4 apart", "4 together", "4 together"]),
                         ["launchpad", "", "desktop", "", "launchpad"])

    def test_the_launchpad_follows_the_fingers(self):
        self.assertEqual(self.states(["4 together 0.75", "4 together 0.3", "4 together 1.2", "lift", "4 apart 0.75", "lift", "4 apart 1.2", "lift"]),
                         ["launchpad 50%", "launchpad 20%", "launchpad 80%", "launchpad", "launchpad 50%", "launchpad", "launchpad 20%", ""])

    def test_lifted_early_it_closes_again(self):
        self.assertEqual(self.states(["4 together 0.75", "lift", "4 together"]), ["launchpad 50%", "", "launchpad"])

    def test_without_animations(self):
        self.assertEqual(self.states(["4 together 0.75", "lift", "4 together", "4 apart"], duration=0), ["launchpad 50%", "", "launchpad", ""])

    def test_opened_by_the_dock(self):
        self.assertEqual(self.states(["dock", "4 together", "4 apart", "dock", "4 apart 0.75", "lift"]),
                         ["launchpad", "launchpad", "", "launchpad", "launchpad 50%", "launchpad"])

    def test_three_fingers(self):
        self.assertEqual(self.states(["3 up", "3 up", "3 down", "3 down", "3 down", "3 up"], workspace=self.app),
                         ["overview", "overview", "", "windowview", "windowview", ""])

    def test_nothing_opens_over_the_overview(self):
        self.assertEqual(self.states(["4 together", "4 apart"], world={"active": ["blur", "overview"]}),
                         ["blur overview", "blur overview"])

    def test_windows_put_up_by_the_dock_go_back(self):
        self.assertEqual(self.states(["3 up"], world={"active": ["windowview"], "mode": "ModeWindowGroup"}), [""])

    def test_no_app_in_front(self):
        self.assertEqual(self.states(["3 down"]), [""])
        self.assertEqual(self.states(["3 down"], workspace={"activeWindow": {"normalWindow": False, "dialog": False}}), [""])

    def test_without_the_standalone_dock(self):
        self.assertEqual(self.states(["4 apart", "4 together", "4 together 0.75", "lift", "4 together"], world={"dock": False}),
                         ["desktop", "", "", "", "panel launcher"])

    def test_rows_of_desktops_stay_with_kwin(self):
        self.assertEqual(self.states(["3 up", "3 down", "4 together"], workspace={"desktopGridHeight": 2}),
                         ["no such gesture", "no such gesture", "launchpad"])

    def test_package(self):
        metadata = json.loads((package / "metadata.json").read_text())
        self.assertEqual(metadata["X-Plasma-API"], "declarativescript")
        self.assertTrue((package / "contents" / metadata["X-Plasma-MainScript"]).is_file())


if __name__ == "__main__":
    unittest.main()
