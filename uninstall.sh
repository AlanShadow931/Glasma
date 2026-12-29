#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Removes what install.sh put in the user's home and switches Plasma back to
# Breeze. Only exact Glasma paths are deleted. The configuration it changes is
# backed up first, and install.sh's backups are kept.
set -euo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/scripts/qdbus-compat.sh"
data=${XDG_DATA_HOME:-$HOME/.local/share}
config=${XDG_CONFIG_HOME:-$HOME/.config}
state=${XDG_STATE_HOME:-$HOME/.local/state}/glasma
plugins="$HOME/.local/lib/qt6/plugins"
dry_run=false
purge=false
restore=
usage() {
    cat >&2 <<'EOF'
Usage: uninstall.sh [--dry-run] [--purge] [--restore BACKUP_DIR]
  --dry-run           print what would be done, change nothing
  --purge             also delete Glasma settings (glasma-dockrc, glasmadecorationrc,
                      glasmaalertsrc)
  --restore DIR       afterwards, copy back the configuration saved in DIR,
                      one of the backups install.sh made under
                      ~/.local/state/glasma/backups/
EOF
    exit 2
}
while (($#)); do
    case $1 in
        --dry-run) dry_run=true ;;
        --purge) purge=true ;;
        --restore) shift; (($#)) || usage; restore=$1 ;;
        *) usage ;;
    esac
    shift
done
if [[ -n $restore && ! -d $restore ]]; then
    echo "No such backup: $restore" >&2
    exit 1
fi

run() {
    if $dry_run; then
        printf '  would run: %s\n' "$*"
    else
        "$@"
    fi
}
remove() { # paths; only existing ones are reported
    local path
    for path in "$@"; do
        [[ -e $path || -L $path ]] || continue
        if $dry_run; then printf '  would remove: %s\n' "$path"; else rm -rf -- "$path"; echo "  removed: $path"; fi
    done
}
read_key() { kreadconfig6 --file "$1" --group "$2" --key "$3" 2>/dev/null || true; }
# Deletes a key only if it still holds the value Glasma set.
reset_if() { # file group key glasma-value
    if [[ $(read_key "$1" "$2" "$3") == "$4" ]]; then
        run kwriteconfig6 --file "$1" --group "$2" --key "$3" --delete
    fi
}

backup="$state/backups/$(date +%Y%m%d-%H%M%S)-uninstall-$$"
echo "Saving the current configuration to $backup"
if ! $dry_run; then
    mkdir -p "$backup"
    chmod 700 "$backup"
    for name in kdeglobals plasmarc plasmashellrc kwinrc auroraerc glasma-dockrc glasmadecorationrc \
        plasma-local.glasma.shell-appletsrc plasma-org.kde.plasma.desktop-appletsrc; do
        if [[ -f "$config/$name" ]]; then cp -a "$config/$name" "$backup/"; fi
    done
fi

echo 'Stopping the standalone Dock'
if systemctl --user cat glasma-dock.service >/dev/null 2>&1; then
    run systemctl --user disable --now glasma-dock.service
fi

echo 'Switching Plasma away from Glasma'
if [[ $(read_key plasmashellrc Shell ShellPackage) == local.glasma.shell ]]; then
    run kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage org.kde.plasma.desktop
fi
# install.sh points the default desktop's layout at the Glasma one for Plasma's
# Wallpaper page when it had no desktops; put the original back.
default_layout=$config/plasma-org.kde.plasma.desktop-appletsrc
if [[ -L $default_layout && $(readlink "$default_layout") == plasma-local.glasma.shell-appletsrc ]]; then
    remove "$default_layout"
    if [[ -e $default_layout.glasma-saved ]]; then run mv "$default_layout.glasma-saved" "$default_layout"; fi
fi
case $(read_key kdeglobals KDE LookAndFeelPackage) in
    local.glasma.desktop) run plasma-apply-lookandfeel --apply org.kde.breezedark.desktop ;;
    local.glasma.light.desktop) run plasma-apply-lookandfeel --apply org.kde.breeze.desktop ;;
esac
# Also when a Glasma colour scheme was picked by itself, under another theme.
case $(read_key kdeglobals General ColorScheme) in
    GlasmaDark) run plasma-apply-colorscheme BreezeDark ;;
    GlasmaLight) run plasma-apply-colorscheme BreezeLight ;;
esac
# The icon theme: plasma-changeicons also tells running apps, but is in a
# folder of its own on each distribution.
change_icons() {
    local tool
    for tool in /usr/lib/plasma-changeicons /usr/libexec/plasma-changeicons /usr/lib/*/libexec/plasma-changeicons; do
        if [[ -x $tool ]]; then run "$tool" "$1"; return; fi
    done
    run kwriteconfig6 --file kdeglobals --group Icons --key Theme "$1"
}
case $(read_key kdeglobals Icons Theme) in
    Glasma-Dark) change_icons breeze-dark ;;
    Glasma-Light) change_icons breeze ;;
esac
if [[ $(read_key kdeglobals KDE unionStyle) == glasma ]]; then
    run kwriteconfig6 --file kdeglobals --group KDE --key unionStyle --delete
    reset_if kdeglobals KDE widgetStyle Union
fi
reset_if kdeglobals KDE DefaultLightLookAndFeel local.glasma.light.desktop
reset_if kdeglobals KDE DefaultDarkLookAndFeel local.glasma.desktop
reset_if plasmarc Theme name glasma-glass
library=$(read_key kwinrc org.kde.kdecoration2 library)
theme=$(read_key kwinrc org.kde.kdecoration2 theme)
if [[ $library == org.kde.glasma || $theme == kwin4_decoration_qml_glasma ]]; then
    run kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
    run kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
    reset_if kwinrc org.kde.kdecoration2 ButtonsOnLeft XIA
    reset_if kwinrc org.kde.kdecoration2 ButtonsOnRight ''
fi
motion=$(read_key kwinrc Plugins glasma-motionEnabled)
genie=$(read_key kwinrc Plugins glasma-genieEnabled)
for plugin in glasma-workspaces glasma-gestures glasma-motion glasma-genie glasmainner; do
    if [[ -n $(read_key kwinrc Plugins "${plugin}Enabled") ]]; then
        run kwriteconfig6 --file kwinrc --group Plugins --key "${plugin}Enabled" --delete
    fi
done
for script in glasma-workspaces glasma-gestures; do
    if [[ $(qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.isScriptLoaded "$script" 2>/dev/null) == true ]]; then
        run qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript "$script"
    fi
done
for effect in glasma-motion glasma-genie glasmainner; do
    if [[ $(qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.isEffectLoaded "$effect" 2>/dev/null) == true ]]; then
        run qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.unloadEffect "$effect"
    fi
done
# Plasma's own window animations come back: Scale and Squash are its defaults.
if [[ $motion == true ]]; then
    for effect in scale fade glide; do reset_if kwinrc Plugins "${effect}Enabled" false; done
    run qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect scale
fi
if [[ $genie == true ]]; then
    for effect in squash magiclamp; do reset_if kwinrc Plugins "${effect}Enabled" false; done
    run qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect squash
fi
run kwriteconfig6 --file auroraerc --group kwin4_decoration_qml_glasma --key innerCorners --delete
for key in WorkspacePrefix ExcludedClasses FullScreenClasses; do
    run kwriteconfig6 --file kwinrc --group Script-glasma-workspaces --key "$key" --delete
done

echo 'Removing Glasma packages'
remove_package() { # type id directory
    [[ -d "$data/$3/$2" ]] || return 0
    run kpackagetool6 --type "$1" --remove "$2"
}
remove_package Plasma/LookAndFeel local.glasma.desktop plasma/look-and-feel
remove_package Plasma/LookAndFeel local.glasma.light.desktop plasma/look-and-feel
remove_package Plasma/Shell local.glasma.shell plasma/shells
remove_package Plasma/Applet local.glasma.dock plasma/plasmoids
remove_package Plasma/Applet local.glasma.systemmenu plasma/plasmoids
remove_package Plasma/Applet local.glasma.appname plasma/plasmoids
remove_package KWin/Script glasma-workspaces kwin/scripts
remove_package KWin/Script glasma-gestures kwin/scripts
remove_package KWin/Effect glasma-motion kwin/effects
remove_package KWin/Effect glasma-genie kwin/effects

echo 'Removing Glasma files'
remove \
    "$data/plasma/desktoptheme/glasma-glass" \
    "$data/union/styles/glasma" \
    "$data/color-schemes/GlasmaDark.colors" \
    "$data/color-schemes/GlasmaLight.colors" \
    "$data/icons/Glasma-Dark" \
    "$data/icons/Glasma-Light" \
    "$data/kwin/decorations/kwin4_decoration_qml_glasma" \
    "$plugins/org.kde.kdecoration3/org.kde.glasma.so" \
    "$plugins/kwin/effects/plugins/glasmainner.so" \
    "$plugins/generic/glasmaalerts.so" \
    "$plugins/glasma/glasmaalerts_widgets.so" \
    "$plugins/glasma/glasmaalerts_menus.so" \
    "$plugins/glasma/glasmaalerts_auth.so" \
    "$plugins/plasma/kcms/systemsettings/kcm_glasma_dock.so" \
    "$plugins/plasma/kcms/systemsettings/kcm_glasma_glass.so" \
    "$HOME/.local/lib/qt6/qml/org/glasma/dock" \
    "$HOME/.local/bin/glasma-dock" \
    "$data/applications/local.glasma.dock.desktop" \
    "$data/applications/kcm_glasma_dock.desktop" \
    "$data/applications/kcm_glasma_glass.desktop" \
    "$data/systemsettings/categories/settings-glasma.desktop" \
    "$config/systemd/user/glasma-dock.service" \
    "$config/systemd/user/plasma-kwin_wayland.service.d/zz-glasma.conf" \
    "$config/systemd/user/plasma-plasmashell.service.d/zz-glasma.conf" \
    "$config/plasma-workspace/env/glasma.sh" \
    "$config/plasma-workspace/env/glasma-alerts.sh" \
    "$state/build" \
    "$data"/wallpapers/Glasma-*
for mo in "$data"/locale/*/LC_MESSAGES/glasma.mo; do remove "$mo"; done
$dry_run || rmdir "$plugins/glasma" 2>/dev/null || true
# Only the launcher Glasma made for VirtualBox, not one of the user's own.
if grep -qsx 'X-Glasma-Launcher=virtualbox' "$data/applications/virtualbox.desktop"; then
    remove "$data/applications/virtualbox.desktop"
fi
if $purge; then
    remove "$config/glasma-dockrc" "$config/glasmadecorationrc" "$config/glasmaalertsrc" "$state/dockrc"
fi

if [[ -n $restore ]]; then
    echo "Restoring the configuration saved in $restore"
    for file in "$restore"/*; do
        [[ -f $file ]] || continue
        run cp -a "$file" "$config/"
    done
fi

echo 'Reloading Plasma and KWin'
run systemctl --user daemon-reload
run systemctl --user restart plasma-plasmashell.service
run qdbus6 org.kde.KWin /KWin org.kde.KWin.reconfigure

if $dry_run; then
    echo 'Dry run: nothing was changed.'
else
    echo "Glasma removed. Configuration before removal: $backup"
    echo 'Log out and back in so KWin unloads the Glasma plugins.'
fi
