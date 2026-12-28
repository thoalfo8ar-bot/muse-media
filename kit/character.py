#!/usr/bin/env python3
"""Maryam — flat 2D character for the MUSE daily story (cairo vector). Returns RGBA PIL images.
draw(expr, pose, size) -> transparent PNG of Maryam (head+torso)."""
import cairocffi as cairo
import math
from PIL import Image

# palette
SKIN = (0.97, 0.84, 0.76)
SKIN_SH = (0.93, 0.76, 0.67)
HAIR = (0.28, 0.14, 0.22)
HAIR_HI = (0.38, 0.20, 0.30)
TOP = (0.42, 0.17, 0.32)       # plum top
TOP_HI = (0.54, 0.28, 0.42)
BLUSH = (0.95, 0.60, 0.62)
LIP = (0.74, 0.28, 0.40)
INK = (0.18, 0.08, 0.13)
WHITE = (1, 1, 1)


def _ctx(w, h):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return surf, cairo.Context(surf)


def _rgba(surf, w, h):
    buf = surf.get_data()
    img = Image.frombuffer('RGBA', (w, h), bytes(buf), 'raw', 'BGRA', 0, 1)
    return img


def _rr(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def draw(expr='smile', pose='front', size=900, phone=False, who='maryam'):
    """who: maryam|arwa. expr: smile|happy|laugh|wink|love|wow|surprised|think|sad|cool|talk ; phone=True holds a MUSE-app phone."""
    W = size; H = int(size * 1.25)
    surf, c = _ctx(W, H)
    cx = W / 2
    u = size / 900.0  # unit scale
    # per-character palette
    if who == 'arwa':  # the mother — mature, elegant
        HAIR = (0.33, 0.19, 0.13); HAIR_HI = (0.46, 0.29, 0.18)
        TOP = (0.40, 0.25, 0.40); TOP_HI = (0.52, 0.35, 0.52)
    else:
        HAIR = (0.28, 0.14, 0.22); HAIR_HI = (0.38, 0.20, 0.30)
        TOP = (0.42, 0.17, 0.32); TOP_HI = (0.54, 0.28, 0.42)
    # ---- torso / shoulders (plum top) ----
    ty = H - 10
    c.set_source_rgb(*TOP)
    c.move_to(cx - 300 * u, H)
    c.curve_to(cx - 300 * u, H - 230 * u, cx - 190 * u, H - 300 * u, cx, H - 300 * u)
    c.curve_to(cx + 190 * u, H - 300 * u, cx + 300 * u, H - 230 * u, cx + 300 * u, H)
    c.close_path(); c.fill()
    # collar highlight
    c.set_source_rgb(*TOP_HI)
    c.move_to(cx - 120 * u, H - 290 * u)
    c.curve_to(cx - 40 * u, H - 250 * u, cx + 40 * u, H - 250 * u, cx + 120 * u, H - 290 * u)
    c.curve_to(cx + 60 * u, H - 230 * u, cx - 60 * u, H - 230 * u, cx - 120 * u, H - 290 * u)
    c.close_path(); c.fill()
    # ---- neck ----
    c.set_source_rgb(*SKIN_SH)
    c.rectangle(cx - 45 * u, H - 360 * u, 90 * u, 90 * u); c.fill()
    # ---- hair back ----
    hy = 360 * u
    c.set_source_rgb(*HAIR)
    c.arc(cx, hy, 250 * u, 0, 2 * math.pi); c.fill()
    c.move_to(cx - 250 * u, hy)
    c.curve_to(cx - 290 * u, hy + 260 * u, cx - 210 * u, hy + 380 * u, cx - 150 * u, hy + 380 * u)
    c.line_to(cx + 150 * u, hy + 380 * u)
    c.curve_to(cx + 210 * u, hy + 380 * u, cx + 290 * u, hy + 260 * u, cx + 250 * u, hy)
    c.close_path(); c.fill()
    # ---- face ----
    c.set_source_rgb(*SKIN)
    c.arc(cx, hy + 10 * u, 195 * u, 0, 2 * math.pi); c.fill()
    # ears
    c.arc(cx - 192 * u, hy + 30 * u, 34 * u, 0, 2 * math.pi); c.fill()
    c.arc(cx + 192 * u, hy + 30 * u, 34 * u, 0, 2 * math.pi); c.fill()
    # ---- hair front (bangs) ----
    c.set_source_rgb(*HAIR)
    c.move_to(cx - 205 * u, hy - 20 * u)
    c.curve_to(cx - 180 * u, hy - 210 * u, cx + 180 * u, hy - 210 * u, cx + 205 * u, hy - 20 * u)
    c.curve_to(cx + 120 * u, hy - 120 * u, cx + 60 * u, hy - 95 * u, cx + 30 * u, hy - 70 * u)
    c.curve_to(cx + 10 * u, hy - 120 * u, cx - 60 * u, hy - 120 * u, cx - 90 * u, hy - 60 * u)
    c.curve_to(cx - 140 * u, hy - 90 * u, cx - 170 * u, hy - 70 * u, cx - 205 * u, hy - 20 * u)
    c.close_path(); c.fill()
    c.set_source_rgba(*HAIR_HI, 0.6)
    c.move_to(cx + 40 * u, hy - 150 * u)
    c.curve_to(cx + 120 * u, hy - 120 * u, cx + 160 * u, hy - 60 * u, cx + 150 * u, hy + 10 * u)
    c.curve_to(cx + 120 * u, hy - 50 * u, cx + 80 * u, hy - 90 * u, cx + 40 * u, hy - 110 * u)
    c.close_path(); c.fill()
    # ---- Arwa (mother): top bun + gold earrings ----
    if who == 'arwa':
        c.set_source_rgb(*HAIR); c.arc(cx, hy - 170 * u, 72 * u, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*HAIR_HI, 0.7); c.arc(cx - 20 * u, hy - 190 * u, 34 * u, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.86, 0.68, 0.28)  # earrings
        for sx in (-192 * u, 192 * u):
            c.arc(cx + sx, hy + 78 * u, 13 * u, 0, 2 * math.pi); c.fill()

    # ---- face features ----
    ey = hy + 20 * u; ex = 78 * u
    browy = ey - 55 * u
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)

    # eyebrows (per expression)
    c.set_source_rgb(*INK); c.set_line_width(7 * u)
    def brow(sx, raise_=0, tilt=0):
        c.move_to(cx + sx - 28 * u, browy - raise_ + tilt)
        c.curve_to(cx + sx, browy - 14 * u - raise_, cx + sx, browy - 14 * u - raise_, cx + sx + 28 * u, browy - raise_ - tilt)
    if expr == 'think':
        c.move_to(cx - ex - 30 * u, browy + 6 * u); c.line_to(cx - ex + 30 * u, browy - 10 * u)
        c.move_to(cx + ex - 30 * u, browy - 12 * u); c.line_to(cx + ex + 30 * u, browy - 2 * u)
    elif expr == 'sad':
        c.move_to(cx - ex - 28 * u, browy - 12 * u); c.line_to(cx - ex + 30 * u, browy + 10 * u)
        c.move_to(cx + ex - 30 * u, browy + 10 * u); c.line_to(cx + ex + 28 * u, browy - 12 * u)
    elif expr in ('wow', 'surprised', 'love'):
        brow(-ex, 20 * u); brow(ex, 20 * u)
    elif expr == 'cool':
        c.move_to(cx - ex - 28 * u, browy + 4 * u); c.line_to(cx - ex + 28 * u, browy + 2 * u)
        brow(ex, 6 * u)
    else:
        brow(-ex); brow(ex)
    c.stroke()

    def eye_open(exx, scale=1.0):
        c.set_source_rgb(*WHITE); c.save(); c.translate(cx + exx, ey); c.scale(1, 1.25)
        c.arc(0, 0, 34 * u * scale, 0, 2 * math.pi); c.fill(); c.restore()
        c.set_source_rgb(*INK); c.arc(cx + exx + 4 * u, ey, 20 * u * scale, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*WHITE); c.arc(cx + exx + 12 * u, ey - 8 * u, 7 * u * scale, 0, 2 * math.pi); c.fill()

    def eye_closed(exx):
        c.set_source_rgb(*INK); c.set_line_width(7 * u)
        c.move_to(cx + exx - 32 * u, ey + 4 * u)
        c.curve_to(cx + exx - 10 * u, ey - 20 * u, cx + exx + 10 * u, ey - 20 * u, cx + exx + 32 * u, ey + 4 * u); c.stroke()

    def eye_heart(exx):
        c.set_source_rgb(0.86, 0.22, 0.38); s = 22 * u; x0 = cx + exx; y0 = ey
        c.move_to(x0, y0 + s)
        c.curve_to(x0 - s * 1.6, y0 - s * 0.4, x0 - s * 0.6, y0 - s * 1.4, x0, y0 - s * 0.5)
        c.curve_to(x0 + s * 0.6, y0 - s * 1.4, x0 + s * 1.6, y0 - s * 0.4, x0, y0 + s); c.close_path(); c.fill()

    if expr == 'wink':
        eye_closed(-ex); eye_open(ex)
    elif expr == 'laugh':
        eye_closed(-ex); eye_closed(ex)
    elif expr == 'love':
        eye_heart(-ex); eye_heart(ex)
    elif expr in ('wow', 'surprised'):
        eye_open(-ex, 1.18); eye_open(ex, 1.18)
    elif expr == 'cool':
        eye_open(-ex, 0.9); eye_open(ex, 0.9)
    else:
        eye_open(-ex); eye_open(ex)

    # lashes
    c.set_source_rgb(*INK); c.set_line_width(5 * u)
    c.move_to(cx - ex - 34 * u, ey - 8 * u); c.line_to(cx - ex - 46 * u, ey - 18 * u)
    c.move_to(cx + ex + 34 * u, ey - 8 * u); c.line_to(cx + ex + 46 * u, ey - 18 * u); c.stroke()
    # blush (stronger for love/laugh)
    ba = 0.8 if expr in ('love', 'laugh', 'wink') else 0.55
    c.set_source_rgba(*BLUSH, ba)
    c.arc(cx - 120 * u, ey + 60 * u, 36 * u, 0, 2 * math.pi); c.fill()
    c.arc(cx + 120 * u, ey + 60 * u, 36 * u, 0, 2 * math.pi); c.fill()
    # nose
    c.set_source_rgba(*SKIN_SH, 0.9); c.set_line_width(6 * u)
    c.move_to(cx, ey + 40 * u); c.line_to(cx - 10 * u, ey + 62 * u); c.line_to(cx + 6 * u, ey + 64 * u); c.stroke()
    # mouth
    my = ey + 120 * u; c.set_line_width(9 * u)
    if expr in ('happy', 'wink', 'laugh'):
        c.set_source_rgb(*LIP)
        o = 60 * u if expr == 'laugh' else 46 * u
        c.move_to(cx - 50 * u, my); c.curve_to(cx - 22 * u, my + o, cx + 22 * u, my + o, cx + 50 * u, my)
        c.curve_to(cx + 22 * u, my + 8 * u, cx - 22 * u, my + 8 * u, cx - 50 * u, my); c.close_path(); c.fill()
        if expr == 'laugh':  # teeth
            c.set_source_rgb(*WHITE); c.move_to(cx - 40 * u, my + 6 * u); c.line_to(cx + 40 * u, my + 6 * u)
            c.line_to(cx + 30 * u, my + 20 * u); c.line_to(cx - 30 * u, my + 20 * u); c.close_path(); c.fill()
    elif expr in ('wow', 'surprised'):
        c.set_source_rgb(*LIP); c.save(); c.translate(cx, my + 20 * u); c.scale(0.7, 1.0)
        c.arc(0, 0, 30 * u, 0, 2 * math.pi); c.fill(); c.restore()
        c.set_source_rgb(0.5, 0.12, 0.2); c.save(); c.translate(cx, my + 24 * u); c.scale(0.55, 0.8)
        c.arc(0, 0, 20 * u, 0, 2 * math.pi); c.fill(); c.restore()
    elif expr == 'love':
        c.set_source_rgb(*LIP)
        c.move_to(cx - 44 * u, my); c.curve_to(cx - 18 * u, my + 40 * u, cx + 18 * u, my + 40 * u, cx + 44 * u, my)
        c.curve_to(cx + 18 * u, my + 6 * u, cx - 18 * u, my + 6 * u, cx - 44 * u, my); c.close_path(); c.fill()
    elif expr == 'talk':
        c.set_source_rgb(*LIP); c.save(); c.translate(cx, my + 16 * u); c.scale(0.6, 0.9)
        c.arc(0, 0, 26 * u, 0, 2 * math.pi); c.fill(); c.restore()
    elif expr == 'sad':
        c.set_source_rgb(*LIP); c.move_to(cx - 40 * u, my + 24 * u); c.curve_to(cx - 14 * u, my - 6 * u, cx + 14 * u, my - 6 * u, cx + 40 * u, my + 24 * u); c.stroke()
    elif expr == 'cool':
        c.set_source_rgb(*LIP); c.move_to(cx - 48 * u, my + 10 * u); c.curve_to(cx - 10 * u, my + 20 * u, cx + 28 * u, my + 8 * u, cx + 50 * u, my - 14 * u); c.stroke()
    elif expr == 'think':
        c.set_source_rgb(*LIP); c.move_to(cx - 20 * u, my + 14 * u); c.line_to(cx + 44 * u, my + 6 * u); c.stroke()
    else:  # smile
        c.set_source_rgb(*LIP); c.move_to(cx - 44 * u, my); c.curve_to(cx - 16 * u, my + 34 * u, cx + 16 * u, my + 34 * u, cx + 44 * u, my); c.stroke()

    # ---- phone (held up, showing MUSE app) ----
    if phone:
        pw, ph = 180 * u, 350 * u
        pxc, pyc = cx + 90 * u, H - 140 * u
        # hand behind phone (palm + fingers wrapping near edge)
        c.set_source_rgb(*SKIN)
        c.save(); c.translate(pxc, pyc); c.rotate(math.radians(-12))
        c.arc(-pw / 2 + 6 * u, ph * 0.18, 52 * u, 0, 2 * math.pi); c.fill()
        c.restore()
        c.save(); c.translate(pxc, pyc); c.rotate(math.radians(-12))
        _rr(c, -pw / 2, -ph / 2, pw, ph, 30 * u); c.set_source_rgb(0.12, 0.05, 0.09); c.fill()
        _rr(c, -pw / 2 + 12 * u, -ph / 2 + 22 * u, pw - 24 * u, ph - 44 * u, 16 * u); c.set_source_rgb(1, 1, 1); c.fill()
        # app top bar (plum) + faux logo dot
        _rr(c, -pw / 2 + 12 * u, -ph / 2 + 22 * u, pw - 24 * u, 60 * u, 16 * u); c.set_source_rgb(*TOP); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(0, -ph / 2 + 52 * u, 14 * u, 0, 2 * math.pi); c.fill()
        # product card
        c.set_source_rgb(0.96, 0.91, 0.93); _rr(c, -pw / 2 + 26 * u, -ph / 2 + 100 * u, pw - 52 * u, 130 * u, 14 * u); c.fill()
        c.set_source_rgb(*BLUSH); c.save(); c.translate(0, -ph / 2 + 165 * u); c.scale(0.7, 1); c.arc(0, 0, 34 * u, 0, 2 * math.pi); c.fill(); c.restore()
        # buy button (rose)
        c.set_source_rgb(*LIP); _rr(c, -pw / 2 + 34 * u, ph / 2 - 90 * u, pw - 68 * u, 44 * u, 22 * u); c.fill()
        c.restore()
        # thumb over the front edge
        c.set_source_rgb(*SKIN_SH)
        c.save(); c.translate(pxc, pyc); c.rotate(math.radians(-12))
        c.save(); c.translate(-pw / 2 + 10 * u, 40 * u); c.scale(0.7, 1.4); c.arc(0, 0, 30 * u, 0, 2 * math.pi); c.fill(); c.restore()
        c.restore()

    surf.flush()
    return _rgba(surf, W, H)


if __name__ == '__main__':
    import sys
    exprs = ['smile', 'happy', 'think', 'wow']
    imgs = [draw(e, size=500) for e in exprs]
    W = sum(i.width for i in imgs); H = max(i.height for i in imgs)
    from PIL import Image as I
    sheet = I.new('RGBA', (W, H), (245, 240, 243, 255)); x = 0
    for im in imgs:
        sheet.alpha_composite(im, (x, H - im.height)); x += im.width
    sheet.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/maryam.jpg', quality=92)
    print('ok')
