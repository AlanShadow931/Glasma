// SPDX-License-Identifier: GPL-3.0-or-later
// The minimized windows beside the Trash.

// Their order: those that stay keep it and new ones follow, next to the
// Trash. `gap` is where the row opens or closes for the change.
export function follow(order, ids) {
    const kept = order.filter(id => ids.includes(id))
    const added = ids.filter(id => !order.includes(id))
    const gone = order.findIndex(id => !ids.includes(id))
    return {order: kept.concat(added), gap: gone >= 0 && added.length === 0 ? gone : kept.length + added.length}
}

// The size of the icons in a row on its way from one number of them to the
// next, `sizeFor` being their size in a row at rest.
export function sizeBetween(slots, sizeFor) {
    const whole = Math.floor(slots), part = slots - whole
    return part > 0 ? sizeFor(whole) * (1 - part) + sizeFor(whole + 1) * part : sizeFor(whole)
}

// Where an icon stands along the row at rest, counted from the Trash (0). The
// row, with its dividers, is centred in `width`; a divider never comes after
// the first minimized window.
export function place(fromEnd, count, size, gap, dividers, width) {
    const row = count * (size + gap) - gap + dividers
    return (width + row) / 2 - size - fromEnd * (size + gap)
}
