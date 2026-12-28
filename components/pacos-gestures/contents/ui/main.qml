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
        onFailed: panelLaunchpad.call()
    }
    DBusCall {
        id: panelLaunchpad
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
        onFinished: values => { if (!values[0]) gestures.spread() }
        onFailed: gestures.spread()
    }

    function spread() {
        effects.ask(active => {
            if (!overviewIn(active) && !windowsIn(active)) showDesktop.show(true)
        })
    }
    function overviewIn(active) { return active.indexOf("overview") !== -1 }
    function windowsIn(active) { return active.indexOf("windowview") !== -1 }

    PinchGestureHandler {
        direction: PinchGestureHandler.Direction.Contracting
        fingerCount: 4
        onActivated: desktopShown.ask(shown => {
            if (shown) {
                showDesktop.show(false)
                return
            }
            effects.ask(active => {
                if (!gestures.overviewIn(active) && !gestures.windowsIn(active)) openLaunchpad.call()
            })
        })
    }
    PinchGestureHandler {
        direction: PinchGestureHandler.Direction.Expanding
        fingerCount: 4
        onActivated: closeLaunchpad.call()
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
