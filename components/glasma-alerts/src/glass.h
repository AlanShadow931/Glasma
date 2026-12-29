// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

class QColor;
class QPainter;
class QRectF;
class QWindow;

// The glass of Glasma alerts and menus, after the settings of the window decoration (its
// corner radius) and of the Dock (transparency and highlight).
struct Glass {
    int radius = 22;
    double opacity = 0.8;
    double highlight = 1;
    static Glass current();
};

// Draws the glass of the Dock and app grid (FrostedSheen.qml) in a colour.
void paintGlass(QPainter *painter, const QRectF &rect, const QColor &color, const Glass &glass, int radius);
// Blurs what is behind the window, within its rounded corners.
void blurBehind(QWindow *window, int radius);
// Gives it the shadow of the Glasma window decoration, or a lighter one for
// something as small as a menu.
struct Shadow {
    int size = 36;
    int drop = 8;
    double strength = 0.55;
};
void castShadow(QWindow *window, int radius, const Shadow &shadow = {});
