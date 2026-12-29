// SPDX-License-Identifier: GPL-3.0-or-later
#include "windowpicture.h"

#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCallWatcher>
#include <QDBusPendingReply>
#include <QDBusUnixFileDescriptor>
#include <QIconEngine>
#include <QPainter>
#include <QPointer>
#include <QThread>

#include <algorithm>
#include <memory>

#include <cerrno>
#include <fcntl.h>
#include <unistd.h>

namespace
{
// Enough for the largest icon of the Dock on a screen of three times the pixels.
constexpr int Largest = 288;
// As on macOS: the app's icon against the window's place in the Dock, and how
// far it hangs out below the window.
constexpr qreal Badge = 0.4, Below = 0.17;

class PictureEngine : public QIconEngine
{
public:
    PictureEngine(const QImage &picture, const QIcon &app, qreal radius)
        : m_picture(picture)
        , m_app(app)
        , m_radius(radius)
    {
    }

    QPixmap pixmap(const QSize &size, QIcon::Mode mode, QIcon::State state) override
    {
        const int side = std::min(size.width(), size.height());
        if (side <= 0)
            return {};
        QPixmap result(side, side);
        result.fill(Qt::transparent);
        if (m_picture.isNull())
            return result;
        // Small windows are not blown up.
        const QSize drawn = m_picture.size().scaled(QSize(side, side), Qt::KeepAspectRatio).boundedTo(m_picture.size()).expandedTo(QSize(1, 1));
        const QRect at(QPoint((side - drawn.width()) / 2, (side - drawn.height()) / 2), drawn);
        const qreal radius = m_radius * drawn.width() / m_picture.width();

        QPainter painter(&result);
        painter.setRenderHint(QPainter::Antialiasing);
        QBrush window(m_picture.scaled(drawn, Qt::IgnoreAspectRatio, Qt::SmoothTransformation));
        window.setTransform(QTransform::fromTranslate(at.x(), at.y()));
        painter.setBrush(window);
        painter.setPen(Qt::NoPen);
        painter.drawRoundedRect(at, radius, radius);
        // A fine line keeps a white window apart from light glass.
        painter.setBrush(Qt::NoBrush);
        painter.setPen(QColor(0, 0, 0, 46));
        painter.drawRoundedRect(QRectF(at).adjusted(0.5, 0.5, -0.5, -0.5), radius, radius);

        const int badge = qRound(side * Badge);
        const int right = at.right() + 1, bottom = std::min(side, qRound(at.bottom() + 1 + side * Below));
        painter.drawPixmap(std::max(0, right - badge), bottom - badge, m_app.pixmap(QSize(badge, badge), 1.0, mode, state));
        return result;
    }

    QPixmap scaledPixmap(const QSize &size, QIcon::Mode mode, QIcon::State state, qreal) override
    {
        return pixmap(size, mode, state);
    }

    void paint(QPainter *painter, const QRect &rect, QIcon::Mode mode, QIcon::State state) override
    {
        const qreal ratio = painter->device() ? painter->device()->devicePixelRatio() : 1;
        painter->drawPixmap(rect, pixmap((QSizeF(rect.size()) * ratio).toSize(), mode, state));
    }

    QSize actualSize(const QSize &size, QIcon::Mode, QIcon::State) override { return size; }
    bool isNull() override { return false; }
    QString key() const override { return QStringLiteral("GlasmaWindow"); }
    QIconEngine *clone() const override { return new PictureEngine(m_picture, m_app, m_radius); }

private:
    QImage m_picture;
    QIcon m_app;
    // In pixels of m_picture.
    qreal m_radius;
};

// The picture KWin writes into the pipe, made small; null if it is not whole
// or shows nothing. Closes the pipe.
QImage readPicture(int pipe, int width, int height, int stride, QImage::Format format)
{
    QByteArray data(qsizetype(stride) * height, Qt::Uninitialized);
    qsizetype size = 0;
    while (size < data.size()) {
        const ssize_t got = read(pipe, data.data() + size, data.size() - size);
        if (got < 0 && errno == EINTR)
            continue;
        if (got <= 0)
            break;
        size += got;
    }
    close(pipe);
    if (size < data.size())
        return {};
    QImage picture(reinterpret_cast<const uchar *>(data.constData()), width, height, stride, format);
    if (width > Largest || height > Largest)
        picture = picture.scaled(Largest, Largest, Qt::KeepAspectRatio, Qt::SmoothTransformation);
    picture = picture.convertToFormat(QImage::Format_ARGB32_Premultiplied);
    picture.detach(); // from data
    for (int y = 0; y < picture.height(); ++y) {
        const auto *row = reinterpret_cast<const QRgb *>(picture.constScanLine(y));
        if (std::any_of(row, row + picture.width(), [](QRgb p) { return qAlpha(p) > 0; }))
            return picture;
    }
    return {};
}
}

void WindowPicture::setWindowId(const QString &id)
{
    if (m_windowId == id)
        return;
    m_windowId = id;
    Q_EMIT windowIdChanged();
    if (!id.isEmpty())
        take();
}

void WindowPicture::setAppIcon(const QIcon &icon)
{
    m_appIcon = icon;
    Q_EMIT iconChanged();
}

void WindowPicture::setCornerRadius(qreal radius)
{
    if (m_cornerRadius == radius)
        return;
    m_cornerRadius = radius;
    Q_EMIT iconChanged();
}

QIcon WindowPicture::icon() const
{
    // Until KWin has answered, a few milliseconds later, there is nothing to
    // see: the app's icon would only flash.
    return m_state == Failed ? m_appIcon : QIcon(new PictureEngine(m_picture, m_appIcon, m_cornerRadius * m_scale));
}

void WindowPicture::take()
{
    m_state = Waiting;
    int ends[2];
    if (pipe2(ends, O_CLOEXEC) != 0) {
        finish({}, 1);
        return;
    }
    QDBusMessage message = QDBusMessage::createMethodCall(QStringLiteral("org.kde.KWin"), QStringLiteral("/org/kde/KWin/ScreenShot2"),
                                                          QStringLiteral("org.kde.KWin.ScreenShot2"), QStringLiteral("CaptureWindow"));
    message << m_windowId
            << QVariantMap{{QStringLiteral("include-decoration"), true}, {QStringLiteral("include-shadow"), false}}
            << QVariant::fromValue(QDBusUnixFileDescriptor(ends[1]));
    // The message has a copy of its own. With this one open, the end of the
    // picture would never come.
    close(ends[1]);
    const int pipe = ends[0];
    auto *watcher = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(message));
    // Not this object's child: the pipe is to be closed even if the window is
    // back by then.
    const QString id = m_windowId;
    QPointer<WindowPicture> self(this);
    connect(watcher, &QDBusPendingCallWatcher::finished, watcher, [self, id, pipe](QDBusPendingCallWatcher *watcher) {
        watcher->deleteLater();
        const QDBusPendingReply<QVariantMap> reply = *watcher;
        const bool wanted = self && self->m_windowId == id;
        const QVariantMap about = reply.isError() ? QVariantMap() : reply.value();
        const auto number = [&about](const char *name) { return about.value(QLatin1String(name)).toInt(); };
        const int width = number("width"), height = number("height"), stride = number("stride"), format = number("format");
        const bool sound = width > 0 && height > 0 && width <= 32768 && height <= 32768
            && format > QImage::Format_Invalid && format < QImage::NImageFormats
            && stride >= (qint64(width) * QImage::toPixelFormat(QImage::Format(format)).bitsPerPixel() + 7) / 8
            && qint64(stride) * height <= 1 << 30;
        if (!wanted || !sound) {
            if (reply.isError())
                qWarning("Glasma Dock: no picture of a minimized window: %s", qPrintable(reply.error().message()));
            close(pipe);
            if (wanted)
                self->finish({}, 1);
            return;
        }
        // Reading waits for KWin, so it is not done here.
        const qreal ratio = std::max(1.0, about.value(QStringLiteral("scale"), 1.0).toDouble());
        auto picture = std::make_shared<QImage>();
        QThread *reader = QThread::create([=] { *picture = readPicture(pipe, width, height, stride, QImage::Format(format)); });
        connect(reader, &QThread::finished, reader, &QObject::deleteLater);
        connect(reader, &QThread::finished, self.data(), [self, id, picture, width, ratio] {
            if (self->m_windowId == id)
                self->finish(*picture, picture->isNull() ? 1 : picture->width() * ratio / width);
        });
        reader->start(QThread::LowPriority);
    });
}

void WindowPicture::finish(const QImage &picture, qreal scale)
{
    m_picture = picture;
    m_scale = scale;
    m_state = picture.isNull() ? Failed : Taken;
    Q_EMIT iconChanged();
}
