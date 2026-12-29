// SPDX-License-Identifier: GPL-3.0-or-later
#include "defaultbutton.h"
#include "mark.h"

#include <QApplication>
#include <QEvent>
#include <QPushButton>

DefaultButton::DefaultButton(QObject *parent)
    : QObject(parent)
{
    qApp->installEventFilter(this);
}

bool DefaultButton::eventFilter(QObject *object, QEvent *event)
{
    switch (event->type()) {
    case QEvent::Paint:
        // Qt moves the default along with the focus and paints both buttons.
        if (auto *button = qobject_cast<QPushButton *>(object)) {
            static const QString name = QStringLiteral("glasmadefault");
            mark(button, name, button->isDefault() && button->isEnabled() && button->isActiveWindow());
        }
        return false;
    case QEvent::WindowActivate:
    case QEvent::WindowDeactivate:
        // It is plain while another window has the focus.
        if (auto *button = qobject_cast<QPushButton *>(object); button && button->isDefault())
            button->update();
        return false;
    default:
        return false;
    }
}
