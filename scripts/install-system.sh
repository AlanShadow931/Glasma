#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Builds Glasma and installs its files system-wide, for a distribution package:
#   scripts/install-system.sh build BUILD-DIR
#   scripts/install-system.sh install BUILD-DIR DESTDIR [PREFIX]
# Each account then turns Glasma on with glasma-setup. The opt-in Inner Corners
# effect and Dock input helper are left out; install.sh still offers them.
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
components=(glasma-decoration glasma-dock glasma-kcm glasma-alerts)

case ${1:-} in
build)
    build=$2
    for component in "${components[@]}"; do
        cmake -S "$root/components/$component" -B "$build/$component" \
            -DCMAKE_BUILD_TYPE=None -DCMAKE_INSTALL_PREFIX=/usr -Wno-dev
        cmake --build "$build/$component"
    done
    ;;
install)
    build=$2 dest=$3 prefix=${4:-/usr}
    share=$dest$prefix/share lib=$dest$prefix/lib
    install -d "$share/plasma/plasmoids" "$share/plasma/shells" "$share/plasma/look-and-feel" \
        "$share/kwin/scripts" "$share/kwin/effects" "$share/kwin/decorations" "$share/wallpapers"

    for id in local.glasma.dock local.glasma.systemmenu local.glasma.appname; do
        cp -r "$root/components/$id" "$share/plasma/plasmoids/"
    done
    cp -r "$root/components/local.glasma.shell" "$share/plasma/shells/"
    cp -r "$root/components/glasma-workspaces" "$root/components/glasma-gestures" "$share/kwin/scripts/"
    cp -r "$root/components/glasma-motion" "$root/components/glasma-genie" "$share/kwin/effects/"
    cp -r "$root/components/kwin4_decoration_qml_glasma" "$share/kwin/decorations/"
    cp -r "$root"/components/wallpapers/Glasma-* "$share/wallpapers/"
    cp -r "$root/local.glasma.desktop" "$share/plasma/look-and-feel/"
    # Glasma Light is Glasma Dark with its own defaults, names and previews.
    cp -r "$root/local.glasma.desktop" "$share/plasma/look-and-feel/local.glasma.light.desktop"
    cp -r "$root/local.glasma.light.desktop/." "$share/plasma/look-and-feel/local.glasma.light.desktop/"
    python3 "$root/components/glasma-glass/build.py" /usr/share/plasma/desktoptheme/default \
        "$share/plasma/desktoptheme/glasma-glass"
    python3 "$root/components/glasma-colors/build.py" /usr/share/color-schemes "$share/color-schemes"
    python3 "$root/components/glasma-icons/build.py" /usr/share/icons "$share/icons"
    install -d "$share/union/styles"
    cp -r "$root/components/glasma-style" "$share/union/styles/glasma"

    for po in "$root"/po/*.po; do
        lang=$(basename "$po" .po)
        install -d "$share/locale/$lang/LC_MESSAGES"
        msgfmt -o "$share/locale/$lang/LC_MESSAGES/glasma.mo" "$po"
    done

    install -Dm755 "$build/glasma-decoration/org.kde.glasma.so" "$lib/qt6/plugins/org.kde.kdecoration3/org.kde.glasma.so"

    # Does nothing until an account turns it on with glasma-setup --alerts.
    install -Dm755 "$build/glasma-alerts/glasmaalerts.so" "$lib/qt6/plugins/generic/glasmaalerts.so"
    install -Dm755 "$build/glasma-alerts/glasmaalerts_widgets.so" "$lib/qt6/plugins/glasma/glasmaalerts_widgets.so"
    install -Dm755 "$build/glasma-alerts/glasmaalerts_menus.so" "$lib/qt6/plugins/glasma/glasmaalerts_menus.so"
    install -Dm755 "$build/glasma-alerts/glasmaalerts_auth.so" "$lib/qt6/plugins/glasma/glasmaalerts_auth.so"

    install -Dm755 "$build/glasma-dock/glasma-dock" "$dest$prefix/bin/glasma-dock"
    # KWin grants the Dock window management, and pictures of the minimized
    # windows, only through a desktop file whose Exec names its absolute path.
    install -d "$share/applications"
    printf '%s\n' '[Desktop Entry]' 'Type=Application' 'Name=Glasma Dock' "Exec=$prefix/bin/glasma-dock" \
        'Icon=view-app-grid-symbolic' 'NoDisplay=true' \
        'X-KDE-Wayland-Interfaces=org_kde_plasma_window_management,org_kde_plasma_activation_feedback' \
        'X-KDE-DBUS-Restricted-Interfaces=org.kde.KWin.ScreenShot2' \
        > "$share/applications/local.glasma.dock.desktop"
    install -d "$lib/systemd/user"
    sed "s|^ExecStart=.*|ExecStart=$prefix/bin/glasma-dock|" "$root/components/glasma-dock/glasma-dock.service" \
        > "$lib/systemd/user/glasma-dock.service"

    for page in dock glass; do
        install -Dm755 "$build/glasma-kcm/bin/plasma/kcms/systemsettings/kcm_glasma_$page.so" \
            "$lib/qt6/plugins/plasma/kcms/systemsettings/kcm_glasma_$page.so"
        install -m644 "$build/glasma-kcm/$page/kcm_glasma_$page.desktop" "$share/applications/"
    done
    install -Dm644 "$root/components/glasma-kcm/settings-glasma.desktop" "$share/systemsettings/categories/settings-glasma.desktop"

    # glasma-setup: the account-side half of install.sh and uninstall.sh.
    install -d "$share/glasma/scripts"
    install -m755 "$root/install.sh" "$root/uninstall.sh" "$share/glasma/"
    install -m644 "$root/scripts/qdbus-compat.sh" "$root/scripts/migrate-from-pacos.py" \
        "$root/scripts/virtualbox-launcher.py" "$share/glasma/scripts/"
    install -Dm755 "$root/scripts/glasma-setup" "$dest$prefix/bin/glasma-setup"
    find "$share/plasma" "$share/kwin" "$share/wallpapers" "$share/color-schemes" "$share/union" "$share/icons" -type f -exec chmod 644 {} +
    ;;
*)
    echo 'Usage: install-system.sh build BUILD-DIR | install BUILD-DIR DESTDIR [PREFIX]' >&2
    exit 2
    ;;
esac
