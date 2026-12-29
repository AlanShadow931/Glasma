// SPDX-License-Identifier: GPL-3.0-or-later
#include "glasmakcm.h"

#include <KConfigGroup>
#include <KSharedConfig>
#include <kconfig_version.h>

#include <algorithm>

static KConfigGroup dockGroup()
{
    return KConfigGroup(KSharedConfig::openConfig(QStringLiteral("glasma-dockrc")), QStringLiteral("General"));
}

// KConfig 6.33 split sync() into syncNow() and syncLater(); older
// Frameworks, still shipped by most distributions, only have sync().
static void writeNow(KConfigGroup &group)
{
#if KCONFIG_VERSION >= QT_VERSION_CHECK(6, 33, 0)
    group.syncNow();
#else
    group.sync();
#endif
}

GlasmaKcm::GlasmaKcm(QObject *parent, const KPluginMetaData &data, QList<Entry> entries)
    : KQuickConfigModule(parent, data)
    , m_entries(std::move(entries))
{
    setButtons(Apply | Default);
}

QVariantMap GlasmaKcm::bounded(QVariantMap values) const
{
    for (const Entry &entry : m_entries)
        values[entry.key] = std::clamp(values.value(entry.key, entry.defaultValue).toInt(), entry.minimum, entry.maximum);
    return values;
}

QVariantMap GlasmaKcm::defaultValues() const
{
    QVariantMap values;
    for (const Entry &entry : m_entries)
        values[entry.key] = entry.defaultValue;
    return bounded(values);
}

void GlasmaKcm::setValues(const QVariantMap &values)
{
    const QVariantMap next = bounded(values);
    if (next != m_values) {
        m_values = next;
        Q_EMIT valuesChanged();
    }
    setNeedsSave(m_values != m_saved);
    setRepresentsDefaults(m_values == defaultValues());
}

void GlasmaKcm::set(const QString &key, int value)
{
    QVariantMap values = m_values;
    values[key] = value;
    setValues(values);
}

void GlasmaKcm::load()
{
    KSharedConfig::openConfig(QStringLiteral("glasma-dockrc"))->reparseConfiguration();
    const KConfigGroup group = dockGroup();
    QVariantMap values;
    for (const Entry &entry : m_entries) {
        const QByteArray name = entry.key.toUtf8();
        const char *key = name.constData();
        if (entry.flag) {
            values[entry.key] = group.readEntry(key, entry.defaultValue != 0) ? 1 : 0;
        } else if (!entry.choices.isEmpty()) {
            const int index = entry.choices.indexOf(group.readEntry(key, entry.choices.value(entry.defaultValue)));
            values[entry.key] = index >= 0 ? index : entry.defaultValue;
        } else {
            values[entry.key] = group.readEntry(key, entry.defaultValue);
        }
    }
    m_saved = bounded(values);
    setValues(m_saved);
}

void GlasmaKcm::save()
{
    KConfigGroup group = dockGroup();
    const auto flags = KConfig::Notify | KConfig::Persistent;
    for (const Entry &entry : m_entries) {
        const QByteArray key = entry.key.toUtf8();
        const int value = m_values.value(entry.key).toInt();
        if (entry.flag)
            group.writeEntry(key.constData(), value != 0, flags);
        else if (!entry.choices.isEmpty())
            group.writeEntry(key.constData(), entry.choices.value(value), flags);
        else
            group.writeEntry(key.constData(), value, flags);
    }
    writeNow(group);
    m_saved = m_values;
    setValues(m_values);
}

void GlasmaKcm::defaults()
{
    setValues(defaultValues());
}
