/*
    SPDX-FileCopyrightText: 2014 Eike Hein <hein@kde.org>
    SPDX-FileCopyrightText: 2026 AlanShadow931 (PacOS modifications)

    SPDX-License-Identifier: GPL-2.0-or-later

    Modified for PacOS on 2026-12-21: PacOS translations.
    Derived from Kicker, the Application Menu of Plasma 6.3 (plasma-desktop).
*/

import QtQuick 2.15

import org.kde.plasma.configuration 2.0

ConfigModel {
    ConfigCategory {
         name: i18nd("pacos", "General")
         icon: "preferences-desktop-plasma"
         source: "ConfigGeneral.qml"
    }
}
