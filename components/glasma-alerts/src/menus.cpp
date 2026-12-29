// SPDX-License-Identifier: GPL-3.0-or-later
#include "menus.h"
#include "mark.h"

#include <KWindowEffects>

#include <QApplication>
#include <QEvent>
#include <QImage>
#include <QMenu>
#include <QPainter>
#include <QStyleOptionMenuItem>
#include <QWindow>

// The corner radius of a menu in the Glasma application style (glasma.css).
static constexpr int Radius = 10;

Menus::Menus()
{
    qApp->installEventFilter(this);
}

// The style sheet knows a menu inside "glasmaglass".
static const QString glassName = QStringLiteral("glasmaglass");

// Whether the style leaves out the panel of a marked menu, by drawing one.
static bool leavesPanel(const QStyle *style)
{
    QMenu menu;
    menu.ensurePolished();
    mark(&menu, glassName, true);
    QStyleOptionMenuItem option;
    option.initFrom(&menu);
    option.state = QStyle::State_None;
    option.rect = QRect(0, 0, 60, 60);
    QImage image(option.rect.size(), QImage::Format_ARGB32_Premultiplied);
    image.fill(Qt::transparent);
    QPainter p(&image);
    style->drawPrimitive(QStyle::PE_PanelMenu, &option, &p, &menu);
    p.end();
    return qAlpha(image.pixel(option.rect.center())) == 0;
}

bool Menus::wants(const QMenu *menu)
{
    QStyle *style = QApplication::style();
    // One with a style of its own, such as from a style sheet of the app.
    if (menu->style() != style || !menu->isWindow() || !menu->testAttribute(Qt::WA_TranslucentBackground)
        || !KWindowEffects::isEffectAvailable(KWindowEffects::BlurBehind))
        return false;
    if (m_style != style) {
        m_style = style;
        // Any other style draws no panel at all, or one it does not leave out.
        m_styleHasGlass = menu->property("_union_member_list").isValid() && leavesPanel(style);
    }
    return m_styleHasGlass;
}

void Menus::dress(QMenu *menu)
{
    if (QWindow *window = menu->windowHandle()) {
        window->resize(menu->size());
        blurBehind(window, Radius);
        castShadow(window, Radius, {24, 6, 0.3});
    }
}

bool Menus::eventFilter(QObject *object, QEvent *event)
{
    switch (event->type()) {
    case QEvent::Show: {
        // KWin is asked whether it blurs, and its answer comes later than the
        // first menu would need it. So ask with the app's first window.
        if (!m_asked && object->isWindowType()) {
            m_asked = true;
            KWindowEffects::isEffectAvailable(KWindowEffects::BlurBehind);
        }
        auto *menu = qobject_cast<QMenu *>(object);
        if (!menu)
            return false;
        // Each time: a new style or blur setting counts from the next menu on.
        const bool glass = wants(menu);
        mark(menu, glassName, glass);
        if (glass) {
            if (!m_menus.contains(menu)) {
                m_menus.insert(menu);
                connect(menu, &QObject::destroyed, this, [this](QObject *gone) { m_menus.remove(gone); });
            }
            m_glass = Glass::current();
            dress(menu);
        } else if (m_menus.remove(menu)) {
            disconnect(menu, &QObject::destroyed, this, nullptr);
            if (QWindow *window = menu->windowHandle())
                KWindowEffects::enableBlurBehind(window, false);
        }
        return false;
    }
    case QEvent::Resize:
        if (m_menus.contains(object) && static_cast<QWidget *>(object)->isVisible())
            dress(static_cast<QMenu *>(object));
        return false;
    case QEvent::Paint:
        // Under the items, which the menu draws after this.
        if (m_menus.contains(object)) {
            auto *menu = static_cast<QMenu *>(object);
            QPainter p(menu);
            paintGlass(&p, menu->rect(), menu->palette().color(QPalette::Window), m_glass, Radius);
        }
        return false;
    default:
        return false;
    }
}
