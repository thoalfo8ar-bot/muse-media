#!/usr/bin/env python3
"""EP2 Egypt scene extras — a sandstone stela with the Eye of Horus + a kohl-lined
profile head, and a kohl pot + applicator prop. Flat cairo, matches scenes_bg style."""
import cairocffi as cairo
import math
from PIL import Image
import scenes_bg as BG

W, H = 1080, 1920


def _wedjat(c, cx, cy, s, ink=(0.12, 0.08, 0.10), gold=(0.80, 0.60, 0.28)):
    """Eye of Horus (wedjat), the kohl-lined eye. s = overall scale in px."""
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # eyeball white
    c.set_source_rgb(0.98, 0.95, 0.88)
    c.save(); c.translate(cx, cy); c.scale(1.0, 0.62); c.arc(0, 0, 0.62 * s, 0, 2 * math.pi); c.fill(); c.restore()
    # kohl-lined almond eye (thick black outline) + long tail to the right
    c.set_source_rgb(*ink); c.set_line_width(0.14 * s)
    c.move_to(cx - 0.65 * s, cy)
    c.curve_to(cx - 0.3 * s, cy - 0.42 * s, cx + 0.3 * s, cy - 0.42 * s, cx + 0.62 * s, cy - 0.12 * s)
    c.curve_to(cx + 0.9 * s, cy - 0.02 * s, cx + 1.15 * s, cy + 0.06 * s, cx + 1.35 * s, cy - 0.02 * s)  # outer tail
    c.stroke()
    c.move_to(cx - 0.65 * s, cy)
    c.curve_to(cx - 0.3 * s, cy + 0.40 * s, cx + 0.3 * s, cy + 0.40 * s, cx + 0.62 * s, cy - 0.12 * s)
    c.stroke()
    # pupil
    c.set_source_rgb(*ink); c.arc(cx, cy, 0.24 * s, 0, 2 * math.pi); c.fill()
    # eyebrow (gold, arched above)
    c.set_source_rgb(*gold); c.set_line_width(0.16 * s)
    c.move_to(cx - 0.68 * s, cy - 0.52 * s)
    c.curve_to(cx - 0.2 * s, cy - 0.78 * s, cx + 0.5 * s, cy - 0.72 * s, cx + 0.95 * s, cy - 0.5 * s)
    c.stroke()
    # the vertical drop + the spiral curl (the signature marks)
    c.set_source_rgb(*ink); c.set_line_width(0.1 * s)
    c.move_to(cx - 0.15 * s, cy + 0.34 * s); c.line_to(cx - 0.2 * s, cy + 0.9 * s); c.stroke()  # straight drop
    c.move_to(cx + 0.35 * s, cy + 0.3 * s)
    c.curve_to(cx + 0.45 * s, cy + 0.75 * s, cx + 0.9 * s, cy + 0.85 * s, cx + 0.85 * s, cy + 0.5 * s)  # curl
    c.stroke()


def _profile_head(c, cx, cy, s, ink=(0.12, 0.08, 0.10)):
    """Classic Egyptian profile head (facing right) with a bold kohl-lined eye + wig + gold collar."""
    SKIN = (0.80, 0.56, 0.38)
    # wig (black, blocky)
    c.set_source_rgb(0.10, 0.08, 0.12)
    c.move_to(cx - 0.55 * s, cy - 0.9 * s)
    c.curve_to(cx - 0.75 * s, cy - 0.2 * s, cx - 0.72 * s, cy + 0.5 * s, cx - 0.5 * s, cy + 0.95 * s)
    c.line_to(cx - 0.1 * s, cy + 0.95 * s)
    c.line_to(cx - 0.1 * s, cy - 0.7 * s)
    c.curve_to(cx - 0.2 * s, cy - 0.95 * s, cx - 0.45 * s, cy - 0.98 * s, cx - 0.55 * s, cy - 0.9 * s)
    c.close_path(); c.fill()
    # face profile (skin)
    c.set_source_rgb(*SKIN)
    c.move_to(cx - 0.1 * s, cy - 0.72 * s)      # forehead top
    c.curve_to(cx + 0.35 * s, cy - 0.68 * s, cx + 0.42 * s, cy - 0.35 * s, cx + 0.38 * s, cy - 0.1 * s)  # brow->nose bridge
    c.line_to(cx + 0.52 * s, cy + 0.12 * s)     # nose tip
    c.line_to(cx + 0.33 * s, cy + 0.2 * s)      # under nose
    c.curve_to(cx + 0.4 * s, cy + 0.32 * s, cx + 0.33 * s, cy + 0.45 * s, cx + 0.22 * s, cy + 0.5 * s)  # lips/chin
    c.curve_to(cx + 0.1 * s, cy + 0.72 * s, cx - 0.05 * s, cy + 0.7 * s, cx - 0.1 * s, cy + 0.72 * s)
    c.close_path(); c.fill()
    # bold kohl eye (the point of the episode)
    c.set_source_rgb(*ink); c.set_line_width(0.07 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    ex, ey = cx + 0.12 * s, cy - 0.18 * s
    c.move_to(ex - 0.18 * s, ey); c.curve_to(ex - 0.05 * s, ey - 0.14 * s, ex + 0.12 * s, ey - 0.12 * s, ex + 0.2 * s, ey - 0.03 * s); c.stroke()
    c.move_to(ex - 0.18 * s, ey); c.curve_to(ex - 0.05 * s, ey + 0.1 * s, ex + 0.12 * s, ey + 0.1 * s, ex + 0.2 * s, ey - 0.03 * s); c.stroke()
    c.arc(ex + 0.02 * s, ey - 0.01 * s, 0.05 * s, 0, 2 * math.pi); c.fill()
    # long kohl tail toward the wig
    c.move_to(ex + 0.2 * s, ey - 0.03 * s); c.line_to(ex + 0.42 * s, ey - 0.06 * s); c.stroke()
    # eyebrow
    c.move_to(ex - 0.16 * s, ey - 0.15 * s); c.curve_to(ex, ey - 0.26 * s, ex + 0.15 * s, ey - 0.22 * s, ex + 0.24 * s, ey - 0.14 * s); c.stroke()
    # gold broad collar
    c.set_source_rgb(0.86, 0.68, 0.30)
    c.move_to(cx - 0.5 * s, cy + 0.95 * s)
    c.curve_to(cx - 0.1 * s, cy + 1.25 * s, cx + 0.3 * s, cy + 1.2 * s, cx + 0.5 * s, cy + 0.98 * s)
    c.line_to(cx + 0.5 * s, cy + 0.95 * s); c.line_to(cx - 0.5 * s, cy + 0.95 * s); c.close_path(); c.fill()
    c.set_source_rgb(0.30, 0.45, 0.72); c.set_line_width(0.05 * s)
    c.move_to(cx - 0.45 * s, cy + 1.02 * s); c.curve_to(cx - 0.1 * s, cy + 1.28 * s, cx + 0.3 * s, cy + 1.22 * s, cx + 0.45 * s, cy + 1.02 * s); c.stroke()


def _glyph_row(c, x0, y, n, s, col=(0.45, 0.34, 0.20)):
    """A row of tiny decorative hieroglyph-like marks."""
    c.set_source_rgb(*col); c.set_line_width(0.1 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        x = x0 + i * 1.5 * s
        m = i % 4
        if m == 0:   # ankh-ish
            c.arc(x, y - 0.3 * s, 0.22 * s, 0, 2 * math.pi); c.stroke()
            c.move_to(x, y - 0.08 * s); c.line_to(x, y + 0.5 * s); c.move_to(x - 0.22 * s, y + 0.12 * s); c.line_to(x + 0.22 * s, y + 0.12 * s); c.stroke()
        elif m == 1:  # wave (water)
            c.move_to(x - 0.3 * s, y); c.curve_to(x - 0.1 * s, y - 0.25 * s, x + 0.1 * s, y + 0.25 * s, x + 0.3 * s, y); c.stroke()
        elif m == 2:  # bird-ish chevrons
            c.move_to(x - 0.3 * s, y + 0.3 * s); c.line_to(x, y - 0.3 * s); c.line_to(x + 0.3 * s, y + 0.3 * s); c.stroke()
        else:         # sun disk
            c.arc(x, y, 0.26 * s, 0, 2 * math.pi); c.stroke(); c.arc(x, y, 0.06 * s, 0, 2 * math.pi); c.fill()


def stela(c):
    """Sandstone stela panel in the sky area with a bold Eye of Horus + glyph rows."""
    px, py, pw, ph = 330, 150, 440, 470
    # panel
    c.set_source_rgb(0.90, 0.80, 0.55); BG._rr(c, px, py, pw, ph, 20); c.fill()
    c.set_source_rgb(0.72, 0.58, 0.34); c.set_line_width(14); BG._rr(c, px, py, pw, ph, 20); c.stroke()
    c.set_source_rgba(0.55, 0.42, 0.22, 0.25); BG._rr(c, px + 14, py + 14, pw - 28, ph - 28, 12); c.set_line_width(4); c.stroke()
    # glyph row (top)
    _glyph_row(c, px + 70, py + 70, 6, 46)
    # big Eye of Horus (center)
    _wedjat(c, px + pw / 2 - 20, py + 250, 150)
    # glyph row (bottom)
    _glyph_row(c, px + 70, py + ph - 70, 6, 46)


def kohl_pot(c, x, y, s=1.0):
    """A small alabaster kohl pot + applicator stick on the sand."""
    # pot body
    c.set_source_rgb(0.92, 0.88, 0.80);
    c.save(); c.translate(x, y); c.scale(1, 0.9)
    c.arc(0, 0, 46 * s, math.pi, 2 * math.pi);
    c.move_to(-46 * s, 0); c.line_to(-38 * s, 55 * s); c.line_to(38 * s, 55 * s); c.line_to(46 * s, 0); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(0.80, 0.74, 0.62); c.rectangle(x - 50 * s, y - 10 * s, 100 * s, 14 * s); c.fill()  # rim
    c.set_source_rgb(0.1, 0.07, 0.09);
    c.save(); c.translate(x, y - 6 * s); c.scale(1, 0.4); c.arc(0, 0, 40 * s, 0, 2 * math.pi); c.fill(); c.restore()  # black kohl inside
    # applicator stick leaning
    c.set_source_rgb(0.45, 0.32, 0.2); c.set_line_width(7 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x + 30 * s, y - 4 * s); c.line_to(x + 95 * s, y - 70 * s); c.stroke()
    c.set_source_rgb(0.1, 0.07, 0.09); c.arc(x + 95 * s, y - 70 * s, 8 * s, 0, 2 * math.pi); c.fill()


def egypt2():
    """Egypt background + stela + kohl pot prop."""
    base = BG.egypt()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    stela(c)
    kohl_pot(c, 150, int(H * 0.70), 1.0)
    overlay = Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1)
    base = base.convert('RGBA'); base.alpha_composite(overlay)
    return base


if __name__ == '__main__':
    egypt2().convert('RGB').save('/tmp/bg_egypt2.jpg', quality=88); print('ok')
