#!/usr/bin/env python3
"""Backgrounds & props for the Maryam & Arwa cartoon series (flat cairo). 1080x1920 RGBA."""
import cairocffi as cairo
import math
from PIL import Image

W, H = 1080, 1920


def _ctx():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def _img(s):
    return Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1)


def _vgrad(c, c1, c2, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()


def _rr(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def room():
    """Maryam's bedroom: warm wall, window, shelf of cosmetics, floor, rug."""
    s, c = _ctx()
    _vgrad(c, (0.99, 0.93, 0.93), (0.96, 0.86, 0.88))
    # floor
    c.set_source_rgb(0.86, 0.74, 0.74); c.rectangle(0, H - 430, W, 430); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(0, H - 430, W, 10); c.fill()
    # rug
    c.set_source_rgba(0.72, 0.45, 0.55, 0.5); c.save(); c.translate(W / 2, H - 150); c.scale(1, 0.32)
    c.arc(0, 0, 380, 0, 2 * math.pi); c.fill(); c.restore()
    # window (left)
    _rr(c, 70, 230, 330, 420, 24); c.set_source_rgb(0.72, 0.88, 0.96); c.fill()
    g = cairo.LinearGradient(70, 230, 400, 650); g.add_color_stop_rgb(0, 0.80, 0.92, 0.98); g.add_color_stop_rgb(1, 0.62, 0.82, 0.93)
    c.set_source(g); _rr(c, 70, 230, 330, 420, 24); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(300, 330, 46, 0, 2 * math.pi); c.fill()  # moon/sun
    c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(10)
    c.move_to(235, 230); c.line_to(235, 650); c.move_to(70, 440); c.line_to(400, 440); c.stroke()
    c.set_source_rgb(0.86, 0.55, 0.62); c.set_line_width(16); _rr(c, 70, 230, 330, 420, 24); c.stroke()
    # shelf of cosmetics (right)
    c.set_source_rgb(0.80, 0.60, 0.64); _rr(c, 640, 560, 380, 26, 8); c.fill()
    cols = [(0.86, 0.36, 0.48), (0.55, 0.3, 0.5), (0.95, 0.7, 0.4), (0.4, 0.6, 0.75)]
    for i, col in enumerate(cols):
        x = 680 + i * 86; hh = 90 + (i % 2) * 40
        c.set_source_rgb(*col); _rr(c, x, 560 - hh, 46, hh, 10); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5); _rr(c, x + 8, 560 - hh + 10, 10, hh - 24, 5); c.fill()
    return _img(s)


def mirror(glow=0.0, size=620):
    """Ornate oval mirror prop (transparent). glow 0..1 lights it up magically."""
    sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, int(size * 1.4))
    c = cairo.Context(sm); w = size; h = int(size * 1.4); cx, cy = w / 2, h / 2
    # outer glow
    if glow > 0:
        for k in range(6, 0, -1):
            a = 0.10 * glow * (k / 6)
            c.set_source_rgba(1.0, 0.95, 0.6, a)
            c.save(); c.translate(cx, cy); c.scale(1, 1.38)
            c.arc(0, 0, w * 0.44 + k * 16, 0, 2 * math.pi); c.fill(); c.restore()
    # ornate frame (gold)
    c.save(); c.translate(cx, cy); c.scale(1, 1.4)
    c.set_source_rgb(0.80, 0.60, 0.28); c.arc(0, 0, w * 0.46, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.92, 0.75, 0.40); c.arc(0, 0, w * 0.42, 0, 2 * math.pi); c.fill()
    c.restore()
    # glass
    c.save(); c.translate(cx, cy); c.scale(1, 1.4)
    if glow > 0:
        gg = cairo.RadialGradient(0, 0, 10, 0, 0, w * 0.4)
        gg.add_color_stop_rgba(0, 1, 1, 0.9, 0.9 * glow + 0.1)
        gg.add_color_stop_rgba(1, 0.7, 0.8, 1.0, 0.2 + 0.3 * glow)
        c.set_source(gg)
    else:
        c.set_source_rgb(0.80, 0.86, 0.92)
    c.arc(0, 0, w * 0.38, 0, 2 * math.pi); c.fill()
    c.restore()
    # highlight streak
    c.set_source_rgba(1, 1, 1, 0.4 + 0.3 * glow); c.save(); c.translate(cx - w * 0.12, cy); c.rotate(-0.5)
    c.scale(0.3, 1.8); c.arc(0, 0, w * 0.18, 0, 2 * math.pi); c.fill(); c.restore()
    # sparkles when glowing
    if glow > 0.4:
        import random
        rnd = random.Random(3)
        for _ in range(10):
            sx, sy = rnd.uniform(w * 0.2, w * 0.8), rnd.uniform(h * 0.2, h * 0.8)
            r = rnd.uniform(4, 10) * glow
            c.set_source_rgba(1, 1, 0.85, 0.9 * glow)
            c.move_to(sx, sy - r); c.line_to(sx + r * 0.3, sy); c.line_to(sx, sy + r); c.line_to(sx - r * 0.3, sy); c.close_path(); c.fill()
    return Image.frombuffer('RGBA', (w, h), bytes(sm.get_data()), 'raw', 'BGRA', 0, 1)


def portal(t=0.0):
    """Swirling time portal full-frame background."""
    s, c = _ctx()
    _vgrad(c, (0.10, 0.03, 0.18), (0.02, 0.0, 0.08))
    cx, cy = W / 2, H / 2
    cols = [(0.55, 0.25, 0.85), (0.25, 0.55, 0.95), (0.95, 0.75, 0.35), (0.85, 0.35, 0.7)]
    for k in range(14, 0, -1):
        r = k * 62 + 30 * math.sin(t * 2 + k)
        col = cols[k % len(cols)]
        a = 0.5 * (k / 14)
        c.set_source_rgba(*col, a); c.set_line_width(16 + 6 * math.sin(t + k))
        c.arc(cx, cy, max(10, r), t * 1.5 + k, t * 1.5 + k + math.pi * 1.4); c.stroke()
    # bright core
    gg = cairo.RadialGradient(cx, cy, 10, cx, cy, 260)
    gg.add_color_stop_rgba(0, 1, 1, 1, 1); gg.add_color_stop_rgba(0.5, 1, 0.95, 0.8, 0.7); gg.add_color_stop_rgba(1, 0.8, 0.6, 1, 0)
    c.set_source(gg); c.arc(cx, cy, 260, 0, 2 * math.pi); c.fill()
    return _img(s)


def egypt():
    """Ancient Egypt: warm sky, sun, pyramids, dunes, palm."""
    s, c = _ctx()
    _vgrad(c, (0.98, 0.78, 0.45), (0.96, 0.62, 0.40), 0, H * 0.62)
    # sun
    c.set_source_rgba(1, 0.96, 0.75, 0.95); c.arc(W / 2, 430, 150, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 0.95, 0.7, 0.3); c.arc(W / 2, 430, 240, 0, 2 * math.pi); c.fill()
    # sand base
    c.set_source_rgb(0.93, 0.78, 0.52); c.rectangle(0, int(H * 0.60), W, H); c.fill()
    # pyramids
    def pyr(bx, by, w, col, colsh):
        c.set_source_rgb(*col); c.move_to(bx, by); c.line_to(bx + w / 2, by - w * 0.8); c.line_to(bx + w, by); c.close_path(); c.fill()
        c.set_source_rgb(*colsh); c.move_to(bx + w / 2, by - w * 0.8); c.line_to(bx + w, by); c.line_to(bx + w / 2, by); c.close_path(); c.fill()
    py = int(H * 0.64)
    pyr(80, py, 420, (0.85, 0.68, 0.42), (0.74, 0.57, 0.34))
    pyr(560, py + 40, 520, (0.80, 0.63, 0.38), (0.69, 0.52, 0.30))
    # dunes
    c.set_source_rgb(0.88, 0.72, 0.46)
    c.move_to(0, H * 0.78); c.curve_to(W * 0.3, H * 0.72, W * 0.7, H * 0.84, W, H * 0.76); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    c.set_source_rgb(0.82, 0.66, 0.40)
    c.move_to(0, H * 0.9); c.curve_to(W * 0.4, H * 0.84, W * 0.75, H * 0.94, W, H * 0.88); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    # palm (left)
    c.set_source_rgb(0.45, 0.32, 0.2); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
    px, pbase = 170, int(H * 0.78); c.move_to(px, pbase); c.curve_to(px - 20, pbase - 180, px + 10, pbase - 300, px + 40, pbase - 360); c.stroke()
    c.set_source_rgb(0.25, 0.55, 0.32)
    for ang in (-1.2, -0.6, 0.0, 0.6, 1.2):
        c.save(); c.translate(px + 40, pbase - 360); c.rotate(ang)
        c.move_to(0, 0); c.curve_to(90, -30, 170, -10, 230, 40); c.curve_to(165, 5, 85, 15, 0, 20); c.close_path(); c.fill(); c.restore()
    return _img(s)


if __name__ == '__main__':
    room().convert('RGB').save('/tmp/bg_room.jpg', quality=88)
    e = egypt(); e.convert('RGB').save('/tmp/bg_egypt.jpg', quality=88)
    p = portal(0.6); p.convert('RGB').save('/tmp/bg_portal.jpg', quality=88)
    m = mirror(0.9); base = room(); base.alpha_composite(m, (int(W / 2 - m.width / 2), 560)); base.convert('RGB').save('/tmp/bg_mirror.jpg', quality=88)
    print('ok')
