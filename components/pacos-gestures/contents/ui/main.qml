// SPDX-License-Identifier: MIT
// The touchpad gestures of macOS that KWin has nothing for. A gesture made the
// other way round takes back what the first one did, as on macOS:
//   thumb and three fingers together: the launchpad, or the windows back
//   thumb and three fingers apart: the desktop, or the launchpad closed
//   three fingers up: the overview, or an app's windows put back
//   three fingers down: the windows of the active app, or the overview closed
// KWin's own gestures stay: three or four fingers sideways change the desktop,
// four up open the overview and four down the desktop grid.
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.kwin

Item {
    id: gestures

    // Asks for a property of KWin and hands its value to next.
    component Question: DBusCall {
        property var next: null
        service: "org.kde.KWin"
        dbusInterface: "org.freedesktop.DBus.Properties"
        method: "Get"
        function ask(then) {
            next = then
            call()
        }
        onFinished: values => next(values[0])
    }
    Question {
        id: effects
        path: "/Effects"
        arguments: ["org.kde.kwin.Effects", "activeEffects"]
    }
    Question {
        id: desktopShown
        path: "/KWin"
        arguments: ["org.kde.KWin", "showingDesktop"]
    }

    DBusCall {
        id: shortcut
        service: "org.kde.kglobalaccel"
        path: "/component/kwin"
        dbusInterface: "org.kde.kglobalaccel.Component"
        method: "invokeShortcut"
        function press(name) {
            // Named in full: in a function, arguments are the function's own.
            shortcut.arguments = [name]
            call()
        }
    }
    // Puts the windows of an app back. The shortcut that shows them does so,
    // but first takes them over if something else put them up, such as Show All
    // Windows of the Dock; KWin tells which only in its support information.
    DBusCall {
        id: windowView
        service: "org.kde.KWin"
        path: "/Effects"
        dbusInterface: "org.kde.kwin.Effects"
        method: "supportInformation"
        arguments: ["windowview"]
        onFinished: values => {
            if (!/^mode: ModeWindowClass$/m.test(values[0])) shortcut.press("ExposeClass")
            shortcut.press("ExposeClass")
        }
    }
    DBusCall {
        id: showDesktop
        service: "org.kde.KWin"
        path: "/KWin"
        dbusInterface: "org.kde.KWin"
        method: "showDesktop"
        function show(shown) {
            showDesktop.arguments = [shown]
            call()
        }
    }
    DBusCall {
        id: openLaunchpad
        service: "local.pacos.dock"
        path: "/Launchpad"
        dbusInterface: "local.pacos.dock.Launchpad"
        method: "open"
        // The Dock is a Plasma panel here, or there is none.
        onFailed: {
            launchpad.reset()
            if (hand.does === "open") hand.decide("panel launcher")
        }
    }
    DBusCall {
        id: panelLauncher
        service: "org.kde.plasmashell"
        path: "/PlasmaShell"
        dbusInterface: "org.kde.PlasmaShell"
        method: "activateLauncherMenu"
    }
    DBusCall {
        id: closeLaunchpad
        service: "local.pacos.dock"
        path: "/Launchpad"
        dbusInterface: "local.pacos.dock.Launchpad"
        method: "close"
    }

    function overviewIn(active) { return active.indexOf("overview") !== -1 }
    function windowsIn(active) { return active.indexOf("windowview") !== -1 }

    // The launchpad between open and closed. How solid it is says how far it
    // is; PacOS Motion gives it the size that goes with that.
    Item {
        id: launchpad
        property var window: null
        // Asked for here, but not there yet.
        property bool awaited: false
        readonly property bool there: window !== null || awaited
        property real shown: 1
        property real goal: 1
        // While the fingers lead, it keeps close to them.
        property bool led: false
        readonly property bool leaving: there && !led && goal === 0

        onShownChanged: apply()

        function isIt(window) {
            const screen = window.output.geometry
            return window.resourceClass === "pacos-dock" && window.normalWindow
                && window.width === screen.width && window.height === screen.height
        }
        function apply() {
            // Not quite 0: KWin need not draw what cannot be seen.
            if (window) window.opacity = Math.max(0.01, shown)
        }
        function open() {
            if (there) return
            awaited = true
            shown = 0
            openLaunchpad.call()
        }
        function lead(to) {
            if (!there) return
            led = true
            goal = to
        }
        function letGo(to) {
            if (!there) return
            led = false
            goal = to
            arrive()
        }
        function arrive() {
            if (window && leaving && shown === 0) closeLaunchpad.call()
        }
        function reset() {
            window = null
            awaited = led = false
            shown = goal = 1
        }

        Connections {
            target: Workspace
            function onWindowAdded(window) {
                if (!launchpad.isIt(window)) return
                // Opened another way, it is all there at once.
                if (!launchpad.awaited) launchpad.reset()
                launchpad.window = window
                launchpad.awaited = false
                launchpad.apply()
                launchpad.arrive()
            }
            function onWindowRemoved(window) {
                if (window === launchpad.window) launchpad.reset()
            }
        }
        // Waits for the window, so that none of the way is lost.
        FrameAnimation {
            running: launchpad.window !== null && launchpad.shown !== launchpad.goal
            onTriggered: {
                const speed = Kirigami.Units.longDuration / 200, pace = speed * (launchpad.led ? 0.035 : 0.06)
                const left = pace > 0 ? (launchpad.goal - launchpad.shown) * Math.exp(-frameTime / pace) : 0
                launchpad.shown = Math.abs(left) < 0.004 ? launchpad.goal : launchpad.goal - left
                launchpad.arrive()
            }
        }
    }

    // One pinch or spread, from the first move of the fingers to the last.
    QtObject {
        id: hand
        property int count: 0
        property bool down: false
        property real way: 0
        // What the gesture does, "" until that is known, and whether the
        // fingers went far enough for it.
        property string does: ""
        property bool done: false

        // KWin counts from 0, takes 1 as far enough and goes on from there.
        function move(together, progress) {
            if (!down) {
                down = true
                does = ""
                find(together, ++count)
            }
            way = Math.min(1, progress / 1.5)
            follow()
        }
        function follow() {
            if (does === "open") launchpad.lead(way)
            else if (does === "close") launchpad.lead(1 - way)
        }
        function lift(far) {
            if (!down) return
            down = false
            done = far
            if (does) act()
        }
        function find(together, turn) {
            if (launchpad.there && !(together && launchpad.leaving)) {
                decide(together || launchpad.leaving ? "nothing" : "close")
                return
            }
            desktopShown.ask(shown => effects.ask(active => {
                if (turn !== count) return
                if (gestures.overviewIn(active) || gestures.windowsIn(active)) decide("nothing")
                else if (shown) decide(together ? "windows back" : "nothing")
                else decide(together ? "open" : "desktop")
            }))
        }
        function decide(what) {
            does = what
            if (what === "open") launchpad.open()
            if (down) follow()
            else act()
        }
        function act() {
            if (does === "open") launchpad.letGo(done ? 1 : 0)
            else if (does === "close") launchpad.letGo(done ? 0 : 1)
            else if (does === "windows back" && done) showDesktop.show(false)
            else if (does === "desktop" && done) showDesktop.show(true)
            else if (does === "panel launcher" && done) panelLauncher.call()
        }
    }

    PinchGestureHandler {
        direction: PinchGestureHandler.Direction.Contracting
        fingerCount: 4
        onProgressChanged: hand.move(true, progress)
        onActivated: hand.lift(true)
        onCancelled: hand.lift(false)
    }
    PinchGestureHandler {
        direction: PinchGestureHandler.Direction.Expanding
        fingerCount: 4
        onProgressChanged: hand.move(false, progress)
        onActivated: hand.lift(true)
        onCancelled: hand.lift(false)
    }

    // With several rows of desktops KWin moves between the rows with three
    // fingers up and down.
    Loader {
        active: Workspace.desktopGridHeight === 1
        sourceComponent: Item {
            SwipeGestureHandler {
                direction: SwipeGestureHandler.Direction.Up
                fingerCount: 3
                onActivated: effects.ask(active => {
                    if (gestures.windowsIn(active)) {
                        windowView.call()
                    } else if (!gestures.overviewIn(active)) {
                        shortcut.press("Overview")
                    }
                })
            }
            SwipeGestureHandler {
                direction: SwipeGestureHandler.Direction.Down
                fingerCount: 3
                onActivated: effects.ask(active => {
                    if (gestures.overviewIn(active)) {
                        shortcut.press("Overview")
                    } else if (!gestures.windowsIn(active) && gestures.appInFront()) {
                        shortcut.press("ExposeClass")
                    }
                })
            }
        }
    }
    function appInFront() {
        const window = Workspace.activeWindow
        return window !== null && (window.normalWindow || window.dialog)
    }
}
