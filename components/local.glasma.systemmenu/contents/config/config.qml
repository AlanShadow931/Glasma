/*
    SPDX-FileCopyrightText: 2014 Eike Hein <hein@kde.org>
    SPDX-FileCopyrightText: 2026 AlanShadow931 (Glasma modifications)

    SPDX-License-Identifier: GPL-2.0-or-later

    Modified for Glasma on 2026-12-21: Glasma translations.
    Derived from Kicker, the Application Menu of Plasma 6.3 (plasma-desktop).
*/

import QtQuick 2.15

import org.kde.plasma.configuration 2.0

ConfigModel {
    ConfigCategory {
         name: i18nd("glasma", "General")
         icon: "preferences-desktop-plasma"
         source: "ConfigGeneral.qml"
    }
}
