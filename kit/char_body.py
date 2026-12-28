#!/usr/bin/env python3
"""Full-body flat characters (Maryam/Arwa) — T-shirt + jeans, pose-able arms + walk.
Reuses the face from character.py. body(who, expr, size, arms=.., walk=.., lean=..) -> RGBA PIL."""
import cairocffi as cairo
import math
from PIL import Image
import character as CH

SKIN = (0.97, 0.84, 0.76); SKIN_SH = (0.93, 0.76, 0.67)
DENIM = (0.27, 0.40, 0.62); DENIM_SH = (0.21, 0.32, 0.52)
SHOE = (0.96, 0.96, 0.98); SOLE = (0.75, 0.75, 0.80)
PAL = {
    'maryam': dict(tee=(0.42, 0.17, 0.32), tee_hi=(0.55, 0.28, 0.44)),
    'arwa':   dict(tee=(0.14, 0.44, 0.46), tee_hi=(0.22, 0.56, 0.58)),
}

_headc = {}
def head(who, expr, HS=520):
    k = (who, expr, HS)
    if k in _headc:
        return _headc[k]
    bust = CH.draw(expr, size=HS, who=who)
    h = bust.crop((int(HS / 2 - 0.31 * HS), int(0.09 * HS), int(HS / 2 + 0.31 * HS), int(0.66 * HS)))
    _headc[k] = h
    return h


def _cap(c, x0, y0, x1, y1, w, col):
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()


def _arm(c, sx, sy, ex, ey, hx, hy, S, tee):
    _cap(c, sx, sy, ex, ey, 0.085 * S, tee)      # short-sleeve upper
    _cap(c, ex, ey, hx, hy, 0.066 * S, SKIN)     # bare forearm
    c.set_source_rgb(*SKIN); c.arc(hx, hy, 0.048 * S, 0, 2 * math.pi); c.fill()  # hand


def body(who, expr='smile', size=360, arms=None, walk=0.0, lean=0.0, headexpr=None):
    S = size; Wb = int(S * 1.3); Hb = int(S * 2.25)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wb, Hb); c = cairo.Context(surf)
    cx = Wb / 2
    pal = PAL[who]; TEE = pal['tee']; TEE_HI = pal['tee_hi']
    ysh = 0.30 * Hb; waist = 0.52 * Hb; hip = 0.56 * Hb; ankle = 0.93 * Hb
    shw = 0.20 * S; hpw = 0.165 * S
    if arms is None:
        arms = {'l': (-0.07, 0.15, -0.10, 0.31), 'r': (0.07, 0.15, 0.10, 0.31)}
    c.save()
    if lean:
        c.translate(cx, ysh); c.rotate(math.radians(lean)); c.translate(-cx, -ysh)

    lsx, lsy = cx - shw, ysh + 0.015 * Hb
    rsx, rsy = cx + shw, ysh + 0.015 * Hb
    sw_ = math.sin(walk * 2 * math.pi) * 0.07 * S if walk else 0.0

    # back arm (left)
    lx = arms['l']; _arm(c, lsx, lsy, lsx + lx[0] * S, lsy + lx[1] * Hb, lsx + lx[2] * S, lsy + lx[3] * Hb, S, TEE)

    # ---- jeans (two legs) ----
    for side, off in ((-1, sw_), (1, -sw_)):
        lx0 = cx + side * 0.085 * S
        c.set_source_rgb(*DENIM)
        c.move_to(lx0 - 0.085 * S, hip)
        c.line_to(lx0 - 0.075 * S + off, ankle)
        c.line_to(lx0 + 0.075 * S + off, ankle)
        c.line_to(lx0 + 0.085 * S, hip); c.close_path(); c.fill()
        # shoe
        c.set_source_rgb(*SHOE); c.save(); c.translate(lx0 + off, ankle + 0.012 * Hb); c.scale(1.5, 1)
        c.arc(0, 0, 0.06 * S, math.pi, 2 * math.pi); c.fill(); c.restore()
        c.set_source_rgb(*SOLE); c.rectangle(lx0 + off - 0.09 * S, ankle + 0.012 * Hb, 0.18 * S, 0.012 * Hb); c.fill()
    # hip block (jeans top)
    c.set_source_rgb(*DENIM); c.move_to(cx - hpw, waist)
    c.curve_to(cx - hpw, hip + 0.01 * Hb, cx + hpw, hip + 0.01 * Hb, cx + hpw, waist); c.line_to(cx - hpw, waist); c.close_path(); c.fill()
    c.set_source_rgb(*DENIM_SH); c.rectangle(cx - hpw, waist - 0.008 * Hb, 2 * hpw, 0.016 * Hb); c.fill()  # waistband

    # ---- T-shirt ----
    c.set_source_rgb(*TEE)
    c.move_to(cx - shw, ysh)
    c.curve_to(cx - shw - 0.02 * S, ysh + 0.08 * Hb, cx - hpw - 0.02 * S, waist - 0.05 * Hb, cx - hpw, waist + 0.01 * Hb)
    c.line_to(cx + hpw, waist + 0.01 * Hb)
    c.curve_to(cx + hpw + 0.02 * S, waist - 0.05 * Hb, cx + shw + 0.02 * S, ysh + 0.08 * Hb, cx + shw, ysh)
    c.curve_to(cx + 0.11 * S, ysh - 0.028 * Hb, cx - 0.11 * S, ysh - 0.028 * Hb, cx - shw, ysh)
    c.close_path(); c.fill()
    # collar + side shade
    c.set_source_rgb(*SKIN_SH); c.save(); c.translate(cx, ysh - 0.01 * Hb); c.scale(1, 0.5); c.arc(0, 0, 0.065 * S, 0, math.pi); c.fill(); c.restore()
    c.set_source_rgba(*TEE_HI, 0.7); c.rectangle(cx - 0.02 * S, ysh + 0.02 * Hb, 0.03 * S, waist - ysh - 0.03 * Hb); c.fill()
    # neck
    c.set_source_rgb(*SKIN_SH); c.rectangle(cx - 0.045 * S, ysh - 0.05 * Hb, 0.09 * S, 0.06 * Hb); c.fill()

    # front arm (right)
    rx = arms['r']; _arm(c, rsx, rsy, rsx + rx[0] * S, rsy + rx[1] * Hb, rsx + rx[2] * S, rsy + rx[3] * Hb, S, TEE)
    c.restore()

    surf.flush()
    fig = Image.frombuffer('RGBA', (Wb, Hb), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1)
    hd = head(who, headexpr or expr)
    head_w = int(0.42 * S); head_h = int(hd.height * head_w / hd.width)
    hd = hd.resize((head_w, head_h), Image.LANCZOS)
    fig.alpha_composite(hd, (int(cx - head_w / 2), int(ysh - 0.05 * Hb - head_h + 0.02 * Hb)))
    return fig


POSES = {
    'idle':    {'l': (-0.07, 0.15, -0.10, 0.31), 'r': (0.07, 0.15, 0.10, 0.31)},
    'point_r': {'l': (-0.07, 0.15, -0.10, 0.31), 'r': (0.22, 0.09, 0.42, 0.05)},
    'present': {'l': (-0.07, 0.15, -0.10, 0.31), 'r': (0.22, 0.14, 0.40, 0.26)},
    'both_up': {'l': (-0.22, 0.03, -0.32, -0.16), 'r': (0.22, 0.03, 0.32, -0.16)},
    'think':   {'l': (-0.07, 0.15, -0.10, 0.31), 'r': (0.10, 0.14, 0.05, 0.00)},
    'wave':    {'l': (-0.07, 0.15, -0.10, 0.31), 'r': (0.20, 0.00, 0.30, -0.18)},
}
def pose(name):
    return {k: tuple(v) for k, v in POSES.get(name, POSES['idle']).items()}
def lerp_pose(a, b, t):
    pa, pb = pose(a), pose(b)
    return {k: tuple(pa[k][i] + (pb[k][i] - pa[k][i]) * t for i in range(4)) for k in ('l', 'r')}


if __name__ == '__main__':
    import sys
    from PIL import Image as I, ImageDraw
    items = [('maryam', 'smile', 'idle'), ('maryam', 'wow', 'both_up'), ('maryam', 'happy', 'point_r'),
             ('arwa', 'smile', 'present'), ('arwa', 'talk', 'wave'), ('maryam', 'happy', 'idle')]
    cells = []
    for who, e, ps in items:
        im = body(who, e, size=300, arms=pose(ps))
        cell = I.new('RGBA', (im.width, im.height + 36), (242, 238, 242, 255)); cell.alpha_composite(im, (0, 36))
        ImageDraw.Draw(cell).text((8, 8), f'{who}/{e}/{ps}', fill=(90, 40, 60)); cells.append(cell)
    Wt = sum(x.width for x in cells); Ht = max(x.height for x in cells)
    sheet = I.new('RGB', (Wt, Ht), (242, 238, 242)); x = 0
    for cc in cells:
        sheet.paste(cc, (x, 0)); x += cc.width
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/bodies.jpg', quality=90); print('ok')
