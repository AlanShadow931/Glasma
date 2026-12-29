// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <QObject>

// Lets the Glasma application style fill the default button of a dialog, the one
// Enter presses, with the accent colour, as on macOS. Union tells the style
// sheet only which buttons could become the default one, which are all of them.
class DefaultButton : public QObject
{
    Q_OBJECT

public:
    explicit DefaultButton(QObject *parent);
    bool eventFilter(QObject *object, QEvent *event) override;
};
