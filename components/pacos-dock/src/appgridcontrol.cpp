// SPDX-License-Identifier: GPL-3.0-or-later
#include "appgridcontrol.h"

#include <QDBusConnection>

AppGridControl::AppGridControl(QWindow *appGrid)
    : QObject(appGrid)
    , m_appGrid(appGrid)
{
    QDBusConnection bus = QDBusConnection::sessionBus();
    bus.registerObject(QStringLiteral("/AppGrid"), this, QDBusConnection::ExportScriptableSlots);
    // Its names in PacOS 0.3.0: KWin keeps the gestures it has read until the
    // next login, and other programs may use them too.
    bus.registerObject(QStringLiteral("/Launchpad"), QStringLiteral("local.pacos.dock.Launchpad"), this,
                       QDBusConnection::ExportScriptableSlots);
    bus.registerService(QStringLiteral("local.pacos.dock"));
}

void AppGridControl::open()
{
    if (m_appGrid)
        m_appGrid->setVisible(true);
}

bool AppGridControl::close()
{
    if (!m_appGrid || !m_appGrid->isVisible())
        return false;
    m_appGrid->setVisible(false);
    return true;
}
