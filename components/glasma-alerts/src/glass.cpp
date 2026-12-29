// SPDX-License-Identifier: GPL-3.0-or-later
#include "glass.h"

#include <KWindowEffects>
#include <KWindowShadow>

#include <QImage>
#include <QPainter>
#include <QSettings>
#include <QStandardPaths>
#include <QWindow>

#include <algorithm>
#include <cmath>

Glass Glass::current()
{
    const QString config = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation);
    const QSettings decoration(config + QStringLiteral("/glasmadecorationrc"), QSettings::IniFormat);
    const QSettings dock(config + QStringLiteral("/glasma-dockrc"), QSettings::IniFormat);
    Glass glass;
    glass.radius = qBound(14, decoration.value(QStringLiteral("CornerRadius"), 22).toInt(), 40);
    glass.opacity = qBound(0.8, dock.value(QStringLiteral("glassOpacity"), 60).toInt() / 100.0, 1.0);
    glass.highlight = qBound(0, dock.value(QStringLiteral("glassHighlight"), 100).toInt(), 200) / 100.0;
    return glass;
}

static QColor faded(QColor color, qreal alpha)
{
    color.setAlphaF(std::min(1.0, alpha));
    return color;
}

void paintGlass(QPainter *p, const QRectF &rect, const QColor &color, const Glass &glass, int radius)
{
    const bool light = qGray(color.rgb()) > 127;
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);
    p->setBrush(faded(color, glass.opacity));
    p->drawRoundedRect(rect, radius, radius);
    if (glass.highlight > 0) {
        QLinearGradient sheen(rect.topLeft(), rect.bottomLeft());
        sheen.setColorAt(0, faded(Qt::white, (light ? 0.22 : 0.09) * glass.highlight));
        sheen.setColorAt(0.45, faded(Qt::white, 0));
        p->setBrush(sheen);
        p->drawRoundedRect(rect.adjusted(1, 1, -1, -1), radius - 1, radius - 1);
        p->setBrush(Qt::NoBrush);
        p->setPen(faded(Qt::white, (light ? 0.5 : 0.2) * glass.highlight));
        p->drawRoundedRect(rect.adjusted(1.5, 1.5, -1.5, -1.5), radius - 1.5, radius - 1.5);
    }
    p->setBrush(Qt::NoBrush);
    p->setPen(faded(Qt::black, light ? 0.12 : 0.45));
    p->drawRoundedRect(rect.adjusted(0.5, 0.5, -0.5, -0.5), radius - 0.5, radius - 0.5);
}

// A rounded rectangle as a region, one row of pixels at a time.
static QRegion roundedRegion(const QRect &rect, int radius)
{
    QRegion region(rect.adjusted(0, radius, 0, -radius));
    for (int i = 0; i < radius; ++i) {
        const qreal dy = radius - (i + 0.5);
        const int inset = int(std::ceil(radius - std::sqrt(radius * radius - dy * dy)));
        region += QRect(rect.left() + inset, rect.top() + i, rect.width() - 2 * inset, 1);
        region += QRect(rect.left() + inset, rect.bottom() - i, rect.width() - 2 * inset, 1);
    }
    return region;
}

// The shadow, as the eight pieces around the
// window. Nothing of it is under the glass.
static KWindowShadow *makeShadow(int radius, const Shadow &look, QObject *parent)
{
    const int pad = look.size;
    const int corner = pad + radius;
    const int size = 2 * corner + 1;
    QImage image(size, size, QImage::Format_ARGB32_Premultiplied);
    image.fill(Qt::transparent);
    QPainter p(&image);
    p.setRenderHint(QPainter::Antialiasing);
    p.setPen(Qt::NoPen);
    for (int i = pad; i >= 1; --i) {
        const qreal t = qreal(i) / pad;
        p.setBrush(QColor(0, 0, 0, int(look.strength * 0.14 * (1 - t) * (1 - t) * 255)));
        p.drawRoundedRect(QRectF(pad, pad + look.drop, size - 2 * pad, size - 2 * pad - look.drop).adjusted(-i, -i, i, i),
                          radius + i, radius + i);
    }
    p.setCompositionMode(QPainter::CompositionMode_Clear);
    p.setBrush(Qt::black);
    p.drawRoundedRect(QRectF(pad, pad, size - 2 * pad, size - 2 * pad), radius, radius);
    p.end();

    const auto tile = [&image](int x, int y, int width, int height) {
        auto tile = KWindowShadowTile::Ptr::create();
        tile->setImage(image.copy(x, y, width, height));
        return tile;
    };
    auto *shadow = new KWindowShadow(parent);
    const int far = corner + 1;
    shadow->setTopLeftTile(tile(0, 0, corner, corner));
    shadow->setTopTile(tile(corner, 0, 1, corner));
    shadow->setTopRightTile(tile(far, 0, corner, corner));
    shadow->setRightTile(tile(far, corner, corner, 1));
    shadow->setBottomRightTile(tile(far, far, corner, corner));
    shadow->setBottomTile(tile(corner, far, 1, corner));
    shadow->setBottomLeftTile(tile(0, far, corner, corner));
    shadow->setLeftTile(tile(0, corner, corner, 1));
    shadow->setPadding(QMargins(pad, pad, pad, pad));
    return shadow;
}

void blurBehind(QWindow *window, int radius)
{
    KWindowEffects::enableBlurBehind(window, true, roundedRegion(QRect(QPoint(0, 0), window->size()), radius));
}

void castShadow(QWindow *window, int radius, const Shadow &look)
{
    static const QString name = QStringLiteral("glasmaAlertShadow");
    delete window->findChild<KWindowShadow *>(name, Qt::FindDirectChildrenOnly);
    auto *shadow = makeShadow(radius, look, window);
    shadow->setObjectName(name);
    shadow->setWindow(window);
    shadow->create();
}
