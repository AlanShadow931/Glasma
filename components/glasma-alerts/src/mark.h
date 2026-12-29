// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <QStringList>
#include <QWidget>

// Union, the engine of the Glasma application style, looks up the style of a
// widget by the names in this property, from the outermost to its own. With one
// more in front, the style sheet can tell a widget apart as if it were inside
// something of that name. Widgets of other styles have no names.
inline void mark(QWidget *widget, const QString &name, bool on)
{
    static const char *const property = "_union_member_list";
    QStringList names = widget->property(property).toStringList();
    if (names.isEmpty() || names.contains(name) == on)
        return;
    if (on)
        names.prepend(name);
    else
        names.removeAll(name);
    widget->setProperty(property, names);
}
