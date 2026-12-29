// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <QIcon>
#include <QImage>
#include <QObject>
#include <QtQml/qqmlregistration.h>

// A window as a small picture with its app's icon in the corner, as macOS
// shows minimized windows in the Dock. KWin takes one picture of the window
// when its id is set; it is kept in memory, no larger than the Dock needs, and
// goes with this object. KWin lets the Dock do so by its desktop file
// (X-KDE-DBUS-Restricted-Interfaces). Without a picture, the icon is the app's.
class WindowPicture : public QObject
{
    Q_OBJECT
    QML_ELEMENT
    // The window's id as the task manager gives it.
    Q_PROPERTY(QString windowId MEMBER m_windowId WRITE setWindowId NOTIFY windowIdChanged)
    Q_PROPERTY(QIcon appIcon MEMBER m_appIcon WRITE setAppIcon NOTIFY iconChanged)
    // The corner radius of windows on the screen.
    Q_PROPERTY(qreal cornerRadius MEMBER m_cornerRadius WRITE setCornerRadius NOTIFY iconChanged)
    Q_PROPERTY(QIcon icon READ icon NOTIFY iconChanged)

public:
    using QObject::QObject;
    void setWindowId(const QString &id);
    void setAppIcon(const QIcon &icon);
    void setCornerRadius(qreal radius);
    QIcon icon() const;

Q_SIGNALS:
    void windowIdChanged();
    void iconChanged();

private:
    void take();
    void finish(const QImage &picture, qreal scale);

    enum State { Waiting, Taken, Failed };
    State m_state = Waiting;
    QString m_windowId;
    QIcon m_appIcon;
    qreal m_cornerRadius = 0;
    QImage m_picture;
    // The size of m_picture against the window's on the screen.
    qreal m_scale = 1;
};
