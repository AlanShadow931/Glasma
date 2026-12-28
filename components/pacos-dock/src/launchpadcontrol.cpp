// SPDX-License-Identifier: GPL-3.0-or-later
#include "launchpadcontrol.h"

#include <QDBusConnection>

LaunchpadControl::LaunchpadControl(QWindow *launchpad)
    : QObject(launchpad)
    , m_launchpad(launchpad)
{
    QDBusConnection bus = QDBusConnection::sessionBus();
    bus.registerObject(QStringLiteral("/Launchpad"), this, QDBusConnection::ExportScriptableSlots);
    bus.registerService(QStringLiteral("local.pacos.dock"));
}

void LaunchpadControl::open()
{
    if (m_launchpad)
        m_launchpad->setVisible(true);
}

bool LaunchpadControl::close()
{
    if (!m_launchpad || !m_launchpad->isVisible())
        return false;
    m_launchpad->setVisible(false);
    return true;
}
