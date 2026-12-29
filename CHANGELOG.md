# Changelog

## 0.4.0 (2026-12-29)

- PacOS is now called Glasma, after glass and Plasma. `./install.sh --apply` switches an account that uses PacOS: the panels, the wallpaper, the pinned and recent apps and the settings stay, and the files of PacOS go. The backups PacOS made of your configuration stay in `~/.local/state/pacos/backups`. If you installed the `pacos` package, install the new one, run `glasma-setup` as each user, and then remove `pacos`.
- Every name changed with it: `pacos-dockrc` is `glasma-dockrc`, for example, `Script-pacos-spaces` in `kwinrc` is `Script-glasma-workspaces`, and the Dock's D-Bus service is `local.glasma.dock`.
- Two parts have new names of their own: the launchpad is now the app grid (`/AppGrid` over D-Bus), and PacOS Spaces is Glasma Workspaces.
- If the standalone Dock does not start, the installer goes back to the Plasma Dock also when the Dock left no message. It stopped halfway before.
- Licences and origins, corrected in NOTICE and in the files themselves: Glasma System Menu is GPL-2.0-or-later and derived from Plasma's Application Menu (Kicker); `Panel.qml` comes from plasma-desktop; every file changed from KDE's says so with the date; Glasma Frosted Glass names Glasma as its author and Breeze as its base.

## 0.3.0 (2026-12-29)

- PacOS Motion: windows open and close with an animation like that of macOS. They grow into place and are solid early, and fade away quickly; question windows pop up. `--apply` turns it on; otherwise choose it in System Settings › Animations.
- Standalone Dock: minimized windows go to the right end of the Dock, between the downloads and the Trash, as on macOS. Each is a small picture of the window with its app's icon in the corner; click it to get the window back. KWin takes that picture once, as the window is minimized; the Dock keeps it in memory only and drops it with the window's return. To send windows into their app's icon as before, turn on "Minimize windows into app icon" in System Settings › PacOS › Dock.
- PacOS Genie: minimized windows bend into a funnel and pour into their place in the Dock, like the genie effect of macOS, and come out of it the same way. It works at every edge of the screen and turns round when the icon is clicked on the way. `--apply` turns it on in place of the Magic Lamp; otherwise choose it in System Settings › Animations.
- PacOS Gestures: the touchpad gestures of macOS that KWin lacks. The thumb and three fingers together open the launchpad, and apart they show the desktop; three fingers up open the overview, and down they show the windows of the active app. Each is taken back by the opposite one. The launchpad follows the fingers while they open or close it, and with PacOS Motion it draws together into its place, also when it is opened from the Dock. `--apply` turns it on; otherwise turn it on in System Settings › Window Management › KWin Scripts.
- Standalone Dock: other programs can open and close the launchpad over D-Bus (`local.pacos.dock`, `/Launchpad`).
- PacOS Window Decoration: no dark rim inside the edges of a window while it fades in or out. Its shadow went on under the window. This counts from the next login.
- VirtualBox and its VMs no longer crash when another app's Space opens or closes. The installer gives VirtualBox a launcher that keeps it off the accessibility bus, where a bug of VirtualBox crashed it when the work area changed. Close VirtualBox and all its VMs once for it to count.
- PacOS Spaces: with VirtualBox open, an app that gets a Space no longer sends you straight back to the desktop before it. The hidden window with which VirtualBox measures the screen was taken for one of yours.
- PacOS Spaces: the window of a Space keeps its size while you are on another desktop. It used to shrink when the Dock and the panels came back there and grow again on your return, so a VM changed its resolution on every switch.
- PacOS Spaces: VirtualBox and its VMs get a Space when maximized, like any other app, now that it no longer crashes them. `ExcludedClasses` is empty by default; the new `FullScreenClasses` lists the apps that get a desktop of their own in full screen, by default VirtualBox.
- Lists light up as on macOS: only the row that is pressed or chosen, not the one under the pointer. This goes for the lists of the PacOS application style, the launchpad and the downloads; the titles of an app's menu bar light up only while their menu is open. The items of a menu still follow the pointer and the arrow keys. Plasma's widgets and the global menu in the panel stay as they are: there the same highlight also marks today in the calendar and the current search result, and the text turns white under the pointer.
- PacOS Style: buttons are filled like those of PacOS Alerts, without an outline or shadow, and text fields have a light fill in a thin outline that turns blue with the focus. As on macOS, a button does not change under the pointer, only when pressed; those in tool bars show their shape under the pointer. The password window's field and the buttons of question windows follow. Restart open apps to see it.
- PacOS Alerts: with the PacOS application style, the default button of any dialog, the one Enter presses, is blue, as on macOS. The blue follows the keyboard's focus from button to button and is gone while another window has the focus.
- PacOS Alerts: with the PacOS application style, menus are frosted glass with a soft shadow, as on macOS: context menus, the menus of the menu bar and their submenus, in apps, the Dock and Plasma. Those drawn inside a window, as in System Settings and the launchpad, stay solid, since nothing can blur what is behind them. Restart open apps to see it; the desktop and the panel follow at the next login.
- PacOS Style: the longest line of a menu with icons is no longer cut off at its end, such as a window's title in the menu of its Dock icon, and the arrow of a submenu keeps clear of the text.
- PacOS icons: a flat set in the colours of the launchpad icon, for the apps of KDE, the folders and the Trash, as the icon themes PacOS Dark and PacOS Light. They show what an app does, as those of macOS do: a gear for the settings, a camera for screenshots, a folder for the file manager, with the dolphin of Dolphin's own icon. Everything PacOS does not draw comes from Breeze. The global themes of the same names use them instead of the Breeze icons; if PacOS is already in use, apply its global theme once more, or choose the icons in System Settings › Icons.
- Standalone Dock and launchpad: all app icons have the same shape, as on macOS. Icons of other shapes go on a flat plate, light or, for a white picture, dark, and fill it up to an even margin; a disc or another full shape of one colour, such as Discord's or Steam's, spreads that colour over the whole plate; those that are rounded squares take its size and corners; and an app without an icon gets a general one. Turn it off in System Settings › PacOS › Dock.
- Standalone Dock: a new icon theme shows at once.
- Standalone Dock: the recent apps are still there after the Dock or the computer restarts. Before, it had only Plasma's history to start from, which leaves out apps that were not opened from Plasma. Nothing is kept if System Settings › Recent Files is set to not remember, or if recent apps are off in the Dock's settings.
- Standalone Dock: opening an app such as Gwenview no longer leaves a second icon of it among the recent apps.
- Standalone Dock: magnified icons are sharp. They are drawn anew at each size, on whole pixels of the screen, and the icons away from the pointer look just as they do at rest. Before, all of them were one larger picture scaled down while the pointer was on the Dock.
- Standalone Dock: the Trash and Downloads icons keep one picture while they are magnified. Breeze draws them differently at 48, 64 and 96 pixels, so they changed on the way. Building the Dock now needs the headers of KIconThemes as well; the lists in the README and `scripts/build-deps.sh` have them.
- Standalone Dock: at the left or right edge it no longer pushes the panel at the top aside while the launchpad or the downloads are open. As on macOS, the panel keeps the whole width of the screen and the Dock stands below it.
- Standalone Dock: hidden at the left edge, it comes back when the pointer is thrown all the way to that edge. It took no notice of the outermost column of pixels.
- Debian 13 is no longer supported, since its Plasma 6.3 is too old. The installer does not refuse it. The README has a list of the supported systems.

## 0.2.0 (2026-12-24)

- Standalone Dock: the newest downloads, beside the Trash as on macOS. They open as a grid on a glass panel or as a fan, level steps rising from the icon, chosen in System Settings › PacOS › Dock, where they can also be turned off; a Dock on a side edge always opens the grid. Pictures show themselves, and files browsers are still writing are left out.
- Standalone Dock, closer to that of macOS:
  - The Trash takes files dropped on it, shows whether it holds anything, and has a menu that empties it after asking, unless the file manager was told not to ask. Before, it seemed to take a file but did nothing with it.
  - The menu of an open app starts with its windows, the active one ticked. With several there is also Show All Windows, which lays them out side by side with KWin's Present Windows effect.
  - Icons show the count of unread items and the progress that apps report the way Unity's launcher takes them. Counts follow Plasma's own switches in System Settings › Notifications.
- Standalone Dock: magnifying opens the glass once, to a width that stays the same wherever the pointer is, and only the icons move on it, as on macOS.
- Optional PacOS application style for Union, KDE's CSS style engine in Plasma 6.8: `./install.sh --apply --union-style`, or `pacos-setup --union-style`. The PacOS global themes no longer set an application style, so choosing them keeps yours.
- Optional PacOS Alerts: the question windows of Qt and KDE apps, such as Dolphin's before deleting for good or Kate's about unsaved changes, and the password window of the system look like the alerts of macOS. Turn it on with `./install.sh --alerts` or `pacos-setup --alerts`, and off with `--no-alerts`.
- PacOS Dark and PacOS Light colour schemes, used by the global themes: Breeze with the selection and accent blues of macOS, and lighter status text on the selection. Accounts already using PacOS get them with `--apply` or by choosing the theme again.
- PacOS System Menu: the selected item is solid blue with white text and icons, like the menus of macOS, instead of a translucent outline. An item whose submenu is in use turns grey. An accent colour of your own is kept.
- PacOS Frosted Glass: the highlight in widgets, such as Add Widgets and the Wi-Fi list, is a soft rounded tint of the selection blue instead of an outlined box. The PacOS application style does the same for the pages of Plasma's settings windows.
- With `--install-only --standalone-dock` the installer restarts the Dock if it is running, so an update shows at once.
- When it skips a C++ component, the installer prints the command that installs the build dependencies on Arch Linux, Debian and Ubuntu (KDE neon), Fedora or openSUSE, by `scripts/build-deps.sh`.

## 0.1.1 (2026-12-21)

- `pacos` package for the AUR (`packaging/aur/`): PacOS installed system-wide by `scripts/install-system.sh`, turned on per user with `pacos-setup` and off with `pacos-setup --undo`. `install.sh --system` configures an account for the system-wide files. Tested on EndeavourOS.

## 0.1.0 (2026-12-21)

The first public version of PacOS, a modular macOS-inspired desktop for KDE Plasma 6. It has been tested on Wayland on Arch Linux, openSUSE Tumbleweed and KDE neon (Plasma 6.8), Fedora KDE, and Debian 13 (Plasma 6.3, the oldest supported).

### Desktop

- PacOS Desktop shell with a top panel and PacOS System Menu: the items of the macOS Apple menu, on the cascading menus of Plasma's Application Menu (Kicker).
- PacOS App Name widget: the bold name of the active app after the system menu, with Hide, Hide Others, Show All and Quit. On the desktop it reads "File Manager" and opens a file manager window, like Finder.
- PacOS Spaces KWin script. A maximized window gets a desktop of its own. Windows that are not maximized can only be moved up to the top of the Dock, and their title bar stays below the top panel, also when a window that opened maximized is restored.
- PacOS Dark and PacOS Light global themes: the Breeze Dark or Breeze colours and icons, the PacOS Frosted Glass Plasma style, the PacOS window decoration with the buttons on the left, and PacOS Dunes as the default wallpaper. `--light` and `--dark` choose one, and `--apply` makes them the pair for Plasma's automatic light and dark switching.
- PacOS Wallpapers: six original 4K wallpapers (Dunes, Aurora and Ribbons, in neon and ocean colours), each with a light and a dark image. A new or reset layout gets PacOS Dunes. They are drawn by `scripts/draw-wallpapers.py`.
- PacOS Frosted Glass Plasma style (formerly PacOS Glass): translucent panel and dialog backgrounds generated from the installed Breeze style.

### Window decoration

- A native C++ decoration (KDecoration3) is now the default.
  - Corners are concentric: the title bar is twice the corner radius tall, so the first traffic light sits at the centre of the corner arc.
  - A 1 px frame keeps the client corners concentric with the outer ones.
- Traffic lights look like macOS: glyphs in deep tints, shown on all three lights while any of them is hovered.
- The corner radius is set by `CornerRadius` in `~/.config/pacosdecorationrc` (default 22).
- `--qml-decoration` selects the QML Aurorae decoration instead. With it, the optional Inner Corners effect (`--inner-corners`) rounds the client corners.

### Dock

- PacOS Dock plasmoid: a searchable launcher, pinned and recent apps, magnification and animated reordering.
- Optional standalone Dock (`--standalone-dock`): a Qt Quick program on wlr-layer-shell that replaces the Plasma Dock panel.
  - Apps can be dragged onto the Dock to pin them.
  - Icons shrink to fit the screen width.
  - The Dock reserves its strip at the edge of the screen. It sits at the bottom, left or right edge, and by default hides only on a Spaces desktop; it can also always show or hide itself.
  - Icons are drawn at their own size when not magnified, so they stay sharp.
  - An app bounces while it opens and, after a pause between bounces, while it needs attention. A bounce in progress lands before it stops.
  - As on macOS, open apps that are not pinned sit after the divider with up to three recent apps. Each keeps its place: an app opened from there takes its recent icon's place, and one that quits stays as a recent app.
  - It starts with the session as the `pacos-dock` systemd user service.
  - On its first run it takes over the Plasma Dock's pinned apps and settings.
- Launchpad: a centred, blurred glass panel with search, categories (switched on in the Dock settings), and drag-to-pin.
- The Dock leaves a fifth of the icon size around its icons, as on macOS, and its plate has concentric corners: an app icon's corner radius plus that room. The launchpad uses the window decoration's corner radius.

### Settings

- A PacOS category in System Settings with two pages:
  - Dock: icon size and magnification (off when not above the icon size), the screen edge, visibility, the dots under open apps, recent apps, and the launchpad's categories.
  - Frosted Glass: transparency and highlight of the Dock and launchpad glass, which catches light along its top and edge. Its edge is a translucent dark outer line and light inner line, as on the macOS Dock.
- Dock and Frosted Glass changes take effect in the running Dock on Apply. The launchpad icon's context menu opens the Dock page.
- Plasma's own Wallpaper page shows the PacOS desktop. It reads the desktops from the default Plasma desktop's layout, which `--apply` points at the PacOS layout on an account that never ran that desktop, where the page was empty.

### Languages and removal

- The interface is in English, Traditional Chinese and Simplified Chinese (`po/`), following the language set in System Settings.
- `uninstall.sh` removes PacOS and switches Plasma back to its defaults. It first saves a backup, and can also restore the configuration saved before PacOS was installed. `--dry-run` lists what it would do.

### Spaces

- Apps listed in `ExcludedClasses` never get a Space. VirtualBox is excluded by default, because opening or closing a Space crashed it.
- Windows are kept off a Dock on the left or right edge as well as the bottom one.
- An excluded app in full screen moves to a desktop of its own, so the previous desktop stays reachable; the Dock and panels stay put there.

### Known limitations

- The native decoration and the standalone Dock need a C++ toolchain and the KDE development headers. Without them, the installer falls back to the QML decoration and the Plasma Dock.
- A new window decoration plugin is loaded only after logging out and back in.
