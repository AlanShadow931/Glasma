// SPDX-License-Identifier: GPL-3.0-or-later
#include "appgridcontrol.h"

#include <QDBusConnection>

AppGridControl::AppGridControl(QWindow *appGrid)
    : QObject(appGrid)
    , m_appGrid(appGrid)
{
    QDBusConnection bus = QDBusConnection::sessionBus();
    bus.registerObject(QStringLiteral("/AppGrid"), this, QDBusConnection::ExportScriptableSlots);
    bus.registerService(QStringLiteral("local.glasma.dock"));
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
