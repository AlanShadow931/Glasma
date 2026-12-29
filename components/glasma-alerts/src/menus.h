// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "glass.h"

#include <QObject>
#include <QPointer>
#include <QSet>
#include <QStyle>
#include <QtPlugin>

class QMenu;

#define GlasmaMenus_iid "local.glasma.Menus"

// Puts the glass of Glasma Alerts behind the menus of an app, which are windows
// of their own. Only with the Glasma application style: it leaves the panel of a
// menu marked here empty, and draws the items as in any other menu. A menu
// inside a window, as Qt Quick has them, gets no mark and stays solid, since
// nothing blurs what is behind it.
class Menus : public QObject
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID GlasmaMenus_iid)

public:
    Menus();
    bool eventFilter(QObject *object, QEvent *event) override;

private:
    bool wants(const QMenu *menu);
    void dress(QMenu *menu);

    QSet<QObject *> m_menus;
    bool m_asked = false;
    QPointer<QStyle> m_style;
    bool m_styleHasGlass = false;
    Glass m_glass;
};
