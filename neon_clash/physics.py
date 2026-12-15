from math import hypot

from .content import H, R, W


def unit(x, y):
    n = hypot(x, y) or 1
    return x / n, y / n


def limit(x, y):
    return unit(x, y) if x * x + y * y > 1 else (x, y)


def clear(x, y, boxes, r=R):
    return (
        r <= x <= W - r
        and r <= y <= H - r
        and not any(a - r < x < a + w + r and b - r < y < b + h + r for a, b, w, h in boxes)
    )


def slide(t, dx, dy, boxes):
    # The fastest dash travels under half a radius per fixed tick.
    x = max(R, min(W - R, t.x + dx))
    y = max(R, min(H - R, t.y + dy))
    for a, b, w, h in boxes:
        if b - R < t.y < b + h + R and a - R < x < a + w + R:
            x = a - R if dx > 0 else a + w + R
    for a, b, w, h in boxes:
        if a - R < x < a + w + R and b - R < y < b + h + R:
            y = b - R if dy > 0 else b + h + R
    t.x, t.y = x, y


BORDER = ((-40, 0, 40, H), (W, 0, 40, H), (0, -40, W, 40), (0, H, W, 40))


def sweep(x, y, dx, dy, boxes, r=4):
    """Segment vs expanded rectangles. Return fraction, normal axis and index."""
    best, axis, index = 1.01, 0, -1
    hi = max(x, x + dx) + r
    lo = min(x, x + dx) - r
    top = max(y, y + dy) + r
    bottom = min(y, y + dy) - r
    for i, (a, b, w, h) in enumerate(boxes):
        if a > hi or a + w < lo or b > top or b + h < bottom:
            continue
        l, u = (a - r - x) / dx if dx else -2, (a + w + r - x) / dx if dx else 2
        if l > u:
            l, u = u, l
        d, v = (b - r - y) / dy if dy else -2, (b + h + r - y) / dy if dy else 2
        if d > v:
            d, v = v, d
        start = max(l, d, 0)
        if start < best and start <= min(u, v, 1):
            best, axis, index = start, int(d > l), i
    return best, axis, index


def contact(x, y, dx, dy, tx, ty, r):
    a = dx * dx + dy * dy
    b = (tx - x) * dx + (ty - y) * dy
    c = (x - tx) ** 2 + (y - ty) ** 2 - r * r
    if c <= 0:
        return 0
    det = b * b - a * c
    return (b - det**0.5) / a if b > 0 and det >= 0 and a else 2
