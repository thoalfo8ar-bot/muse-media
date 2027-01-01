#!/usr/bin/env python3
"""EP3 scene — Cleopatra's palace: papyrus columns, marble floor, an ornate raised
alabaster milk bath (creamy milk + floating lotus petals + steam) centered high, and
props: a red-ochre pot + a honey jar. Flat cairo, matches scenes_bg style. 1080x1920."""
import cairocffi as cairo
import math
from PIL import Image
import scenes_bg as BG

W, H = 1080, 1920


def _column(c, x, top, bot, w):
    """A papyrus/lotus column (warm sandstone with gold bands + papyrus capital)."""
    # shaft
    c.set_source_rgb(0.90, 0.82, 0.62)
    c.rectangle(x - w / 2, top, w, bot - top); c.fill()
    c.set_source_rgba(0.72, 0.60, 0.36, 0.55)
    c.rectangle(x - w / 2, top, w * 0.22, bot - top); c.fill()  # side shade
    # vertical fluting lines
    c.set_source_rgba(0.70, 0.58, 0.34, 0.5); c.set_line_width(4)
    for i in range(1, 5):
        fx = x - w / 2 + i * w / 5
        c.move_to(fx, top + 30); c.line_to(fx, bot - 10); c.stroke()
    # gold bands
    c.set_source_rgb(0.84, 0.66, 0.30)
    for by in (top + 40, bot - 60):
        c.rectangle(x - w / 2 - 6, by, w + 12, 26); c.fill()
    # papyrus capital (bell / fan of fronds)
    c.set_source_rgb(0.30, 0.55, 0.32)
    for ang in (-0.85, -0.42, 0.0, 0.42, 0.85):
        c.save(); c.translate(x, top); c.rotate(ang)
        c.move_to(0, 0); c.curve_to(26, -120, 60, -160, 40, -210)
        c.curve_to(20, -150, -20, -150, -40, -210)
        c.curve_to(-60, -160, -26, -120, 0, 0); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(0.84, 0.66, 0.30); c.save(); c.translate(x, top); c.scale(1, 0.5)
    c.arc(0, 0, w * 0.62, 0, 2 * math.pi); c.fill(); c.restore()


def _lotus(c, x, y, s, col=(0.93, 0.62, 0.72)):
    """A small floating lotus flower / petals."""
    c.set_source_rgb(*col)
    for ang in (-0.9, -0.3, 0.3, 0.9):
        c.save(); c.translate(x, y); c.rotate(ang); c.scale(0.5, 1)
        c.arc(0, -0.5 * s, 0.5 * s, 0, 2 * math.pi); c.fill(); c.restore()
    c.set_source_rgb(0.98, 0.90, 0.55); c.arc(x, y, 0.22 * s, 0, 2 * math.pi); c.fill()


def milk_bath(c):
    """An ornate raised alabaster basin full of creamy milk with lotus petals + steam.
    Centered high in the frame (sky area), so the reveal glow can sit over the milk."""
    bx, by, bw, bh = 300, 230, 480, 320
    # gold pedestal under the basin
    c.set_source_rgb(0.80, 0.62, 0.30)
    c.move_to(bx + 120, by + bh); c.line_to(bx + 90, by + bh + 130)
    c.line_to(bx + bw - 90, by + bh + 130); c.line_to(bx + bw - 120, by + bh); c.close_path(); c.fill()
    c.set_source_rgba(0.60, 0.44, 0.20, 0.5)
    c.rectangle(bx + 90, by + bh + 118, bw - 180, 16); c.fill()
    # basin bowl (alabaster)
    c.set_source_rgb(0.95, 0.92, 0.86)
    c.save(); c.translate(bx + bw / 2, by + bh * 0.62); c.scale(1.0, 0.78)
    c.arc(0, 0, bw / 2, 0, 2 * math.pi); c.fill(); c.restore()
    c.set_source_rgb(0.84, 0.66, 0.30); c.set_line_width(16)
    c.save(); c.translate(bx + bw / 2, by + bh * 0.62); c.scale(1.0, 0.78)
    c.arc(0, 0, bw / 2, 0, 2 * math.pi); c.stroke(); c.restore()
    # milk surface (creamy ellipse)
    c.set_source_rgb(0.99, 0.97, 0.92)
    c.save(); c.translate(bx + bw / 2, by + bh * 0.42); c.scale(1.0, 0.34)
    c.arc(0, 0, bw / 2 - 26, 0, 2 * math.pi); c.fill(); c.restore()
    c.set_source_rgba(0.90, 0.86, 0.78, 0.6)
    c.save(); c.translate(bx + bw / 2, by + bh * 0.42); c.scale(1.0, 0.34)
    c.arc(0, 0, bw / 2 - 26, 0, 2 * math.pi); c.stroke(); c.restore()
    # floating lotus petals on the milk
    cx0, cy0 = bx + bw / 2, by + bh * 0.42
    _lotus(c, cx0 - 120, cy0 - 6, 44)
    _lotus(c, cx0 + 110, cy0 + 10, 40, col=(0.96, 0.78, 0.60))
    _lotus(c, cx0 + 10, cy0 - 18, 34)
    # steam wisps
    c.set_source_rgba(1, 1, 1, 0.28); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (cx0 - 90, cx0 + 20, cx0 + 120):
        c.move_to(sx, cy0 - 20)
        c.curve_to(sx + 26, cy0 - 90, sx - 26, cy0 - 150, sx + 14, cy0 - 210); c.stroke()


def ochre_pot(c, x, y, s=1.0):
    """A small pot of red-ochre paste + a honey jar beside it on the floor."""
    # --- red-ochre pot ---
    c.set_source_rgb(0.86, 0.80, 0.70)
    c.save(); c.translate(x, y); c.scale(1, 0.9)
    c.arc(0, 0, 44 * s, math.pi, 2 * math.pi)
    c.move_to(-44 * s, 0); c.line_to(-36 * s, 52 * s); c.line_to(36 * s, 52 * s); c.line_to(44 * s, 0); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(0.74, 0.68, 0.58); c.rectangle(x - 48 * s, y - 10 * s, 96 * s, 13 * s); c.fill()
    c.set_source_rgb(0.72, 0.24, 0.18)  # red ochre paste inside
    c.save(); c.translate(x, y - 5 * s); c.scale(1, 0.4); c.arc(0, 0, 38 * s, 0, 2 * math.pi); c.fill(); c.restore()
    # applicator with red tip
    c.set_source_rgb(0.45, 0.32, 0.2); c.set_line_width(7 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x + 28 * s, y - 4 * s); c.line_to(x + 90 * s, y - 64 * s); c.stroke()
    c.set_source_rgb(0.72, 0.24, 0.18); c.arc(x + 90 * s, y - 64 * s, 8 * s, 0, 2 * math.pi); c.fill()
    # --- honey jar ---
    jx = x + 150 * s
    c.set_source_rgba(0.95, 0.66, 0.16, 0.92)
    BG._rr(c, jx - 40 * s, y - 56 * s, 80 * s, 96 * s, 16 * s); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); BG._rr(c, jx - 30 * s, y - 46 * s, 16 * s, 70 * s, 8 * s); c.fill()
    c.set_source_rgb(0.80, 0.52, 0.12); c.rectangle(jx - 46 * s, y - 70 * s, 92 * s, 20 * s); c.fill()  # lid
    # honey dipper
    c.set_source_rgb(0.55, 0.40, 0.22); c.set_line_width(7 * s)
    c.move_to(jx, y - 70 * s); c.line_to(jx + 34 * s, y - 128 * s); c.stroke()


def cleo():
    """Cleopatra palace background + columns + milk bath + ochre/honey props."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    # warm palace gradient
    BG._vgrad(c, (0.99, 0.92, 0.80), (0.93, 0.74, 0.58))
    # back wall band with a soft sun window
    c.set_source_rgba(1, 0.97, 0.80, 0.7); c.arc(W / 2, 250, 120, 0, 2 * math.pi); c.fill()
    # marble floor
    fy = int(H * 0.66)
    c.set_source_rgb(0.90, 0.84, 0.78); c.rectangle(0, fy, W, H - fy); c.fill()
    c.set_source_rgba(1, 1, 1, 0.3); c.rectangle(0, fy, W, 10); c.fill()
    # floor tile seams (perspective-ish)
    c.set_source_rgba(0.70, 0.62, 0.56, 0.4); c.set_line_width(3)
    for i in range(1, 7):
        y = fy + i * (H - fy) / 7
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    # columns (left + right)
    _column(c, 150, 300, fy + 40, 150)
    _column(c, W - 150, 300, fy + 40, 150)
    # ornate milk bath (centered high)
    milk_bath(c)
    # props on the floor (left side, clear of the figures at x≈330/750)
    ochre_pot(c, 120, int(H * 0.74), 1.0)
    overlay = Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1)
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    base.alpha_composite(overlay)
    return base


# milk-surface center, for the reveal glow
GLOW_CX, GLOW_CY = 300 + 480 / 2, 230 + 320 * 0.42


if __name__ == '__main__':
    cleo().convert('RGB').save('/tmp/bg_cleo.jpg', quality=88); print('ok', GLOW_CX, GLOW_CY)
