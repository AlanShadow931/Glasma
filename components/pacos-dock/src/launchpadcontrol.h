// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <QObject>
#include <QPointer>
#include <QWindow>

// Opens and closes the launchpad for other programs, such as PacOS Gestures:
// /Launchpad of the D-Bus service local.pacos.dock.
class LaunchpadControl : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "local.pacos.dock.Launchpad")

public:
    explicit LaunchpadControl(QWindow *launchpad);

public Q_SLOTS:
    Q_SCRIPTABLE void open();
    // Whether it was open.
    Q_SCRIPTABLE bool close();

private:
    QPointer<QWindow> m_launchpad;
};
