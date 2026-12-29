# Glasma

Glasma is a modular Plasma 6 desktop theme inspired by macOS-style interactions, with a centered Dock, application launcher, system menu, translucent panels and dedicated workspaces.

> **Version 0.4.0.** Up to version 0.3.0 Glasma was called PacOS; [`install.sh --apply`](#from-the-repository) switches an account that uses it. Glasma is made for current Plasma on Wayland; see [Supported systems](#supported-systems). [CHANGELOG.md](CHANGELOG.md) lists what is new. The installer changes your Plasma shell, theme, window decoration and panel layout; it saves a backup first, and `./uninstall.sh` switches Plasma back (see [Uninstallation](#uninstallation)).

![Glasma Dark and Glasma Light](docs/preview.png)

## Components

| Component | Purpose |
| --- | --- |
| Glasma Dock | Searchable launcher, pinned and recent apps, magnification, animated reordering |
| Glasma System Menu | A macOS-style system menu: About This Computer, settings, recent items, Force Quit, sleep, restart, shut down, lock and log out; built on the cascading menus of Plasma's Application Menu (Kicker) |
| Glasma App Name | The bold name of the active app beside the system menu, as in the macOS menu bar, with an app menu to hide it, hide the others, show all and quit; on the desktop it reads "File Manager", like Finder. It keeps the last app while a top-bar popup or the app grid is open |
| Glasma Desktop | Panel geometry, aligned reveal edge, native KWin blur |
| Glasma Workspaces | Dedicated desktops for maximized windows, window routing |
| Glasma Gestures | The touchpad gestures of macOS that KWin lacks: pinch with the thumb and three fingers for the app grid, spread them for the desktop, swipe up with three fingers for the overview and down for the windows of the active app. See [Touchpad gestures](#touchpad-gestures) |
| Glasma Motion | Windows open and close as on macOS: they grow into place and are solid early, and fade away quickly; question windows pop up. `--apply` turns it on in place of KDE's Scale; change it in System Settings › Animations. It follows the animation speed set in System Settings |
| Glasma Genie | Minimized windows bend into a funnel and pour into their place in the Dock, as on macOS, and come out of it the same way, at every edge of the screen; clicked again on the way, they turn round. `--apply` turns it on in place of KDE's Squash or Magic Lamp; change it in System Settings › Animations |
| Glasma Window Decoration | Native C++ (KDecoration3) decoration with concentric corners: the title bar is twice the corner radius tall, so the first red/yellow/green light sits at the centre of the corner arc, and a 1 px frame keeps the client corners concentric. The QML Aurorae decoration derived from KDE Plastik remains as a fallback |
| Glasma Inner Corners | Optional KWin effect that rounds the client-side corners of the QML decoration; shares its `cornerRadius` setting (`--inner-corners`) |
| Glasma Dock input helper | Optional QML module that limits the Dock panel's pointer input to the plate, so the autohiding Dock hides when the pointer rests beside it (`--dock-input`) |
| Glasma standalone Dock | Optional Qt/QML program on wlr-layer-shell that replaces the Plasma Dock panel: drag apps onto it to pin them, icons shrink to fit the screen, apps bounce while they open and when they need attention, and the strip it stands on is reserved. It sits at the bottom, left or right edge, hides only on a dedicated workspace, always shows or hides itself, and as on macOS puts open apps that are not pinned after the divider with up to three recent apps, each keeping its place. Files dropped on the Trash go into it, and its menu empties it after asking. An open app's menu lists its windows and can show them all side by side, and its icon shows the count of unread items or the progress an app reports; which apps may show a count is set in System Settings › Notifications. Beside the Trash, the newest downloads open as a grid or, on a bottom Dock, as a fan. Minimized windows go there too, as on macOS: each as a small picture of itself with its app's icon, the newest next to the Trash; click it to get the window back. They can go into their app's icon instead. The app grid is a centred glass panel. In both, app icons of other shapes go on a plate of the Glasma icons' shape, so all look alike; this can be turned off. These options, its size and magnification, and the glass transparency are set in the Glasma category of System Settings (`--standalone-dock`) |
| Glasma Wallpapers | Six original 4K wallpapers, Dunes, Aurora and Ribbons in a neon (violet and amber) and an ocean colourway, each with a light and a dark image that Plasma picks by the colour scheme. They are installed to `~/.local/share/wallpapers`; a new or reset layout gets Glasma Dunes, and `--apply` on an existing layout keeps your wallpaper. `scripts/draw-wallpapers.py` (needs numpy and Pillow) draws them again |
| Glasma icons | Flat icons in solid colours for the apps of KDE, the folders and the Trash, with Breeze for all others: the icon themes Glasma Dark and Glasma Light, which the global themes use. Another one can be chosen in System Settings › Icons. `scripts/draw-icons.py` draws them again |
| Glasma Frosted Glass | Translucent Breeze-derived panel and dialog backgrounds generated from the installed Plasma style, with a soft highlight without an outline for the lists and menus of widgets |
| Glasma Dark and Glasma Light colours | The installed Breeze Dark and Breeze Light colour schemes with the selection and accent blues of macOS, for apps, menus and Plasma. An accent colour set in System Settings › Colors still takes precedence |
| Glasma application style | Optional style for apps (`--union-style`): buttons and text fields filled with a tint instead of an outline, with Glasma Alerts the default button of a dialog in blue, solid menu selection, lists that light up only the chosen row, filled check boxes and radio buttons, white slider and switch knobs, and plain scroll bars. It is a small set of CSS rules over the installed Breeze for Union, KDE's new style engine, which Plasma 6.8 still marks as in development; it covers Qt Widgets and Qt Quick apps |
| Glasma Alerts | Optional plugin (`--alerts`) that draws the question windows of Qt and KDE apps, such as the ones before deleting a file or closing an unsaved document, like the alerts of macOS: a glass panel without a title bar, the icon above centred text, and wide buttons with the default one in blue. The password window of the system (KDE's polkit agent) gets the same look; the agent itself goes on handling the password. With the Glasma application style, menus that open as windows of their own, such as context menus and those of the menu bar, stand on the same glass. For question windows, it covers plain ones; windows with a list, details or other controls stay as they are, and so do those of GTK, Electron and Firefox |
| Ocean | Built-in KDE sound theme |

The published package leaves system fonts and the cursor theme to the user's existing KDE configuration. There are two Glasma global themes, Glasma Dark and Glasma Light, like the Dark and Light appearances of macOS. Each sets the Glasma colours and icons of its kind, the Glasma Frosted Glass Plasma style, the Glasma window decoration with the window buttons on the left (close, minimize, maximize; with the desktop layout) and Glasma Dunes as the default wallpaper of a desktop that has none of its own; the glass, the Dock, the app grid, the window decoration and the wallpapers follow the colours. `--apply` selects Glasma Dark, or keeps Glasma Light if it is in use; add `--light` or `--dark` to choose. `--install-only` only registers them. `--apply` also makes them the pair for Plasma's automatic light and dark switching (Plasma 6.5 and later), the counterpart of the Auto appearance of macOS: turn it on in System Settings › Global Theme. To change the wallpaper, use System Settings › Wallpaper, or right-click the desktop and choose Configure Desktop and Wallpaper…. Plasma's Wallpaper page reads the desktops from the default Plasma desktop's layout (`plasma-org.kde.plasma.desktop-appletsrc`), so the wallpaper it marks may be the one from before Glasma; choosing one still changes the Glasma desktop. On an account that never ran the default Plasma desktop that file has no desktops and the page would stay empty, so `--apply` points it at the Glasma layout instead (`uninstall.sh` puts the original back). It contains no Apple audio, font binaries or cursor files. The Ocean sound theme is provided by KDE.

## Supported systems

| System | Installation |
| --- | --- |
| Arch Linux | `install.sh`, or the [`glasma` package](#arch-linux-aur) |
| EndeavourOS | `install.sh`, or the [`glasma` package](#arch-linux-aur) |
| Fedora KDE | `install.sh` |
| openSUSE Tumbleweed | `install.sh` |
| KDE neon | `install.sh` |

Glasma has been tested on all of these. It is made on Arch Linux with Plasma 6.8 and needs a Wayland session. For the parts that are compiled, see [Build dependencies](#build-dependencies).

Older versions of Plasma are not supported, such as the 6.3 of Debian 13. The installer does not refuse them, but parts of Glasma are missing or look different there: the Glasma application style, with its glass menus, needs Plasma 6.8, and rounded lower window corners need 6.5.

Glasma may well work on other distributions with a current Plasma. Reports are welcome in the issue tracker.

## Installation

### Arch Linux (AUR)

The `glasma` package (tested on EndeavourOS) installs Glasma system-wide, with the native window decoration, the standalone Dock and the Glasma settings pages. Each user then turns it on:

```bash
glasma-setup            # switch this account to Glasma (--light or --dark picks the theme)
glasma-setup --undo     # switch back; run it before removing the package
glasma-setup --alerts   # also turn on Glasma Alerts, described below
```

`glasma-setup` does what `./install.sh --apply --standalone-dock` does below, but with the files from the package; Inner Corners and the Dock input helper are not in the package. If Glasma was installed from this repository before, run its `./uninstall.sh` first: copies in your home folder take precedence over the package. `packaging/aur/` holds the PKGBUILD, and `scripts/install-system.sh` builds and installs the files for other packages.

### From the repository

Requires KDE Plasma 6, KWin, `kpackagetool6`, `plasma-apply-lookandfeel`, Python 3, and the Breeze Plasma style installed. The window decoration is a native C++ plugin built by the installer; it needs `cmake`, a C++20 compiler, `extra-cmake-modules` and the KDecoration3 headers (`kdecoration` on Arch), falls back to the QML Aurorae decoration if they are missing (or with `--qml-decoration`), and requires a logout/login so KWin loads the new plugin. Its corner radius defaults to 22 px; set `CornerRadius=<14–40>` in the `[General]` group of `~/.config/glasmadecorationrc` and run `qdbus6 org.kde.KWin /KWin org.kde.KWin.reconfigure`.

The optional `--inner-corners` flag builds the Glasma Inner Corners KWin effect (same build requirements, plus the KWin headers) and enables it with `--apply`. It is only for the QML decoration, rounding its inside corners so the frame looks concentric; the native decoration does not need it. The corner radius defaults to half the title bar height; to change it for both the decoration and the effect, set `cornerRadius=<px>` in the `[kwin4_decoration_qml_glasma]` group of `~/.config/auroraerc` and reselect the decoration. Tested on Arch Plasma 6.8.4; fresh installations on other systems still need validation.

The optional `--dock-input` flag builds a small QML module (needs cmake, a C++ compiler and the Qt 6 Quick headers), installs it to `~/.local/lib/qt6/qml/org/glasma/dock`, and adds a `plasma-plasmashell` systemd drop-in that puts that folder on `QML_IMPORT_PATH`. Restart plasmashell afterwards. The Dock works without it.

The optional `--union-style` flag, with `--apply`, switches apps to the Glasma application style. It needs Union with Qt Widgets support (Plasma 6.8 and later); without it, the installer says so and keeps the current style. Everything else in Glasma works without Union. Restart open apps to see it. The choice stays when you switch between Glasma Dark and Glasma Light; to go back, choose Breeze in System Settings › Application Style.

The optional `--alerts` flag builds Glasma Alerts (needs cmake, a C++ compiler, and the Qt 6, Qt 6 Qml and KF6 WindowSystem headers) and turns it on for the apps you start after logging out and back in; `--no-alerts` removes it again. Every Qt app loads this plugin, so it leaves out KWin, the lock screen and apps that bring their own Qt; in Plasma it only draws the glass of the menus. That glass is as see-through as the Dock's, down to 80%, and menus are solid while the Blur effect of KWin is off. To see it in one app first, start that app with `QT_QPA_GENERIC_PLUGINS=glasmaalerts` set. For the password window it only adds a layout, and only if that fits the installed agent; otherwise the agent's own window appears. If the question windows or menus of an app look wrong, list its program name in `~/.config/glasmaalertsrc`, separated by commas: `ExcludedApps=kate,vlc`.

The optional `--standalone-dock` flag builds the standalone Dock (needs cmake, a C++ compiler, Qt 6 Quick, KF6 WindowSystem, Plasma and LayerShellQt headers), installs it to `~/.local/bin/glasma-dock` with a desktop file that lets KWin give it window management and pictures of minimized windows, and adds the `glasma-dock` systemd user service. It also builds a Glasma category for System Settings (needs the KF6 KCMUtils headers) with two pages: Dock (size, magnification, screen edge, visibility, where minimized windows go, open-app dots, the plates of the app icons, recent apps, the downloads and their grid or fan, and the app grid's categories; also from the app grid icon, right-click › Dock Settings…) and Frosted Glass (transparency, and the sheen and light rim of the Dock and app grid glass), which apply to the running Dock on Apply. With `--install-only` it restarts a Dock that is already running, and starts none otherwise. With `--apply` it enables the service and removes the Plasma Dock panel; on its first run the Dock copies that panel's launchers and settings to `~/.config/glasma-dockrc`. Its recent apps are kept in `~/.local/state/glasma/dockrc`. To go back to the Plasma Dock alone, run `systemctl --user disable --now glasma-dock` and restore the layout from the installer's backup.

```bash
./install.sh --install-only
```

This registers the packages at user level. To apply Glasma and its custom desktop shell:

```bash
./install.sh --apply
```

For a new desktop where you explicitly want the Glasma two-panel layout:

```bash
./install.sh --reset-layout
```

The last option uses KDE's layout reset and replaces the existing panel and widget arrangement. Configuration backups are stored under `$XDG_STATE_HOME/glasma/backups` (or `~/.local/state/glasma/backups`). Existing Glasma pinned apps remain intact when using `--apply`. On an account that uses PacOS, the name of Glasma up to 0.3.0, `--apply` moves its panels, pins and settings to Glasma and removes the files of PacOS; the old configuration is backed up.

## Build dependencies

The native decoration, the standalone Dock and its System Settings pages, and the optional Inner Corners effect are compiled from source. Without these packages the installer skips them and falls back to the QML decoration and the Plasma Dock. It then prints the command below that installs them on your distribution (identified from `/etc/os-release`), or points here on one it does not know.

KDE neon:

```bash
sudo apt install build-essential cmake extra-cmake-modules gettext qt6-base-dev qt6-declarative-dev qt6-wayland-dev libkdecorations3-dev libplasma-dev liblayershellqtinterface-dev libkf6config-dev libkf6coreaddons-dev libkf6i18n-dev libkf6iconthemes-dev libkf6windowsystem-dev libkf6kcmutils-dev
```

Add `kwin-dev` for `--inner-corners`.

On Plasma before 6.5 the native decoration builds, but KWin cannot round the window contents for it, so the lower corners stay square.

Fedora KDE (package names checked for Fedora 44 and 45):

```bash
sudo dnf install gcc-c++ cmake extra-cmake-modules qt6-qtbase-devel qt6-qtdeclarative-devel qt6-qtwayland-devel kdecoration-devel libplasma-devel layer-shell-qt-devel kf6-kconfig-devel kf6-kcoreaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel kf6-kwindowsystem-devel kf6-kcmutils-devel
```

Add `kwin-devel` for `--inner-corners`.

openSUSE Tumbleweed (package names checked against the Tumbleweed repository and tested in a fresh installation):

```bash
sudo zypper install gcc-c++ cmake kf6-extra-cmake-modules qt6-base-devel qt6-declarative-devel qt6-wayland-devel kdecoration6-devel libplasma6-devel layer-shell-qt6-devel layer-shell-qt6-imports kf6-kconfig-devel kf6-kcoreaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel kf6-kwindowsystem-devel kf6-kcmutils-devel
```

Add `kwin6-devel` for `--inner-corners`.

Arch Linux (KDE packages ship their headers):

```bash
sudo pacman -S --needed base-devel cmake extra-cmake-modules
```

`gettext` is optional on every distribution: without `msgfmt` the installer compiles the translations itself.

## Apps left out of Workspaces

Some apps should not get a workspace of their own when maximized. List their window classes (case-insensitive, partial match, comma-separated) in `ExcludedClasses`; such windows stay on the current desktop and are not moved above the Dock. The list is empty by default.

```bash
kwriteconfig6 --file kwinrc --group Script-glasma-workspaces --key ExcludedClasses 'steam,gimp'
qdbus6 org.kde.KWin /KWin reconfigure
```

When an excluded app or one listed in `FullScreenClasses` (default: `virtualbox`) goes full screen it gets a desktop of its own, named `⛶ <app> · N`, so your desktop stays one switch away; it is removed when the app leaves full screen. Unlike a workspace, it keeps the Dock's reserved strip and the panels. A VM in full screen takes the keyboard: press its host key (VirtualBox: Right Ctrl) first, then switch desktops with Ctrl+Meta+Left/Right.

## Touchpad gestures

| Fingers | Gesture | What it does | From |
| --- | --- | --- | --- |
| Thumb and three | Together | Opens the app grid; while the desktop shows, brings the windows back | Glasma Gestures |
| Thumb and three | Apart | Shows the desktop; while the app grid is open, closes it | Glasma Gestures |
| Three | Up | Opens the overview; puts the windows of an app back | Glasma Gestures |
| Three | Down | Shows all windows of the active app; closes the overview | Glasma Gestures |
| Three or four | Left or right | Changes the desktop | KWin |
| Four | Up or down | Overview, desktop grid | KWin |

`--apply` turns Glasma Gestures on. Otherwise do so in System Settings › Window Management › KWin Scripts, where it can also be turned off. The app grid follows the fingers: it draws together into its place as they do and spreads out again with them. That size comes from Glasma Motion; without it the app grid only fades. The other gestures of Glasma act when the fingers leave the touchpad; those of KWin follow the fingers. They need Wayland and a touchpad that tells four fingers apart. With desktops in several rows, three fingers up and down stay with KWin, which moves between the rows. Without the standalone Dock, pinching opens the launcher of the Plasma panel.

macOS differs in three points that KWin does not allow for: four fingers down show the desktop grid there is in KWin instead of the app's windows, two fingers from the right edge do not open the notifications, and there is no dragging with three fingers.

## VirtualBox

VirtualBox measures the screen with a hidden window whenever a workspace opens or closes. With accessibility on, a bug of VirtualBox crashes it and its VMs while it does so. The installer therefore gives VirtualBox a launcher of your own, `~/.local/share/applications/virtualbox.desktop`, that keeps it and its VMs off the accessibility bus; a screen reader cannot read them then. It counts once VirtualBox and all its VMs were closed. If you installed VirtualBox after Glasma, run the installer again. If you start it another way, such as from a script, set the same variable there:

```bash
env AT_SPI_BUS_ADDRESS=disabled: VirtualBox
```

## Languages

The interface is in English, Traditional Chinese and Simplified Chinese, following the language set in System Settings. The translations are in `po/` and are compiled by the installer into `~/.local/share/locale`, with `msgfmt` (gettext) when it is installed and otherwise with `scripts/compile-po.py`. KWin scripts cannot translate, so the installer names Glasma Workspaces desktops for the current language (`Workspace · `, `獨享 · ` or `独享 · `); run it again after changing the language.

## Uninstallation

For the AUR package, run `glasma-setup --undo` as each user, then remove the package. For a copy from this repository:

```bash
./uninstall.sh --dry-run   # list what would be removed
./uninstall.sh             # remove Glasma and switch Plasma back to Breeze
```

`uninstall.sh` saves the configuration it changes to a new backup first, then switches the shell, global theme, Plasma style and window decoration back to Plasma's defaults (only where Glasma settings are still in use), removes the Glasma packages, plugins, standalone Dock, wallpapers, translations and systemd drop-ins from your home, and restarts Plasma. Log out and back in afterwards so KWin unloads the Glasma plugins. `--purge` also deletes the Glasma settings files, and `--restore ~/.local/state/glasma/backups/<backup>` copies back the configuration saved by an earlier `install.sh` run, such as the one from before Glasma was first installed.

## Source and licensing

See [LICENSES](LICENSES/) and [NOTICE](NOTICE.md) for individual component licenses and upstream attribution. Glasma Frosted Glass builds from the user's installed Breeze files, so upstream artwork is not duplicated here.
