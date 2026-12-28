#!/usr/bin/env python3
"""MUSE / Elham core design engine — rebuilt 2026-12-28.
Arabic RTL text shaping, pills, QR, product cut-out, floor shadow, price badge, brand kits.
Interface consumed by cards.py (tip/routine/question) and muse_lux.py (reel) and story5.py.
usage (product post): python3 muse.py single spec.json outdir
"""
import os, sys, json, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FONT = os.path.join(HERE, 'assets', 'fonts', 'Cairo-VF.ttf')

# ---- palette ----
WHITE  = (255, 255, 255)
PLUM   = (107, 43, 71)      # MUSE primary
PLUM_D = (62, 22, 42)       # MUSE dark (gradient end)
PINK   = (247, 225, 232)    # soft light (disc / tints)
ROSE   = (193, 116, 143)    # accent rose
BLUE   = (0, 0, 255)        # Elham primary

W, H = 1080, 1350
AR = '٠١٢٣٤٥٦٧٨٩'

_reshaper = arabic_reshaper.ArabicReshaper(configuration={'delete_harakat': False, 'support_ligatures': True})


@functools.lru_cache(maxsize=512)
def _font(size, weight):
    f = ImageFont.truetype(FONT, int(size))
    try:
        f.set_variation_by_axes([max(200, min(1000, int(weight))), 0])
    except Exception:
        pass
    return f


def _shape(t):
    # Pillow here has libraqm (complex text layout): native Arabic shaping + bidi.
    # Pre-reshaping/bidi would double-process and break it, so draw raw.
    return str(t)


def _rgba(c):
    return tuple(c) + (255,) if len(c) == 3 else tuple(c)


def tline(text, size, color, weight=700):
    """Single shaped line -> tight RGBA image."""
    s = _shape(text); f = _font(size, weight)
    d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    b = d0.textbbox((0, 0), s, font=f)
    w = (b[2] - b[0]) + 8; h = (b[3] - b[1]) + 8
    im = Image.new('RGBA', (max(1, w), max(1, h)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), s, font=f, fill=_rgba(color))
    return im


def _wrap(text, size, weight, maxw):
    words = str(text).split()
    if not words:
        return ['']
    f = _font(size, weight); d = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    lines = []; cur = words[0]
    for w in words[1:]:
        t = cur + ' ' + w
        if d.textlength(_shape(t), font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def ttext(text, size, color, weight=700, gap=.12, maxw=900):
    """Multiline centered RTL text block."""
    if isinstance(text, (list, tuple)):
        lines = [str(x) for x in text]
    else:
        lines = _wrap(text, size, weight, maxw)
    f = _font(size, weight); asc, desc = f.getmetrics()
    lh = asc + desc + int(size * gap)
    ims = [tline(l, size, color, weight) for l in lines]
    w = max(i.width for i in ims); tot = lh * len(ims)
    out = Image.new('RGBA', (w, tot), (0, 0, 0, 0))
    y = 0
    for i in ims:
        out.alpha_composite(i, ((w - i.width) // 2, y + (lh - i.height) // 2)); y += lh
    return out


def tpill(text, size, color, bg, w=700, padx=None, pady=None):
    """Rounded pill: `w` is font WEIGHT (not width)."""
    t = tline(text, size, color, w)
    px = int(size * 0.9) if padx is None else padx
    py = int(size * 0.42) if pady is None else pady
    W_ = t.width + px * 2; H_ = t.height + py * 2
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, W_ - 1, H_ - 1), H_ // 2, fill=_rgba(bg))
    im.alpha_composite(t, ((W_ - t.width) // 2, (H_ - t.height) // 2))
    return im


def slogan_seal(fg, size=28):
    """«أصلي مضمون» + check badge."""
    txt = tline('أصلي مضمون', size, fg, 700)
    bd = int(size * 1.5)
    badge = Image.new('RGBA', (bd, bd), (0, 0, 0, 0)); d = ImageDraw.Draw(badge)
    d.ellipse((0, 0, bd - 1, bd - 1), fill=_rgba(fg))
    lw = max(2, bd // 11)
    d.line((bd * 0.27, bd * 0.52, bd * 0.43, bd * 0.68), fill=WHITE, width=lw)
    d.line((bd * 0.43, bd * 0.68, bd * 0.75, bd * 0.33), fill=WHITE, width=lw)
    gap = int(size * 0.3)
    W_ = txt.width + gap + badge.width; H_ = max(txt.height, badge.height)
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    im.alpha_composite(txt, (0, (H_ - txt.height) // 2))
    im.alpha_composite(badge, (txt.width + gap, (H_ - badge.height) // 2))
    return im


def qr_card(size, label=True, url='https://musestore.beauty/app', color=PLUM):
    import qrcode
    qr = qrcode.QRCode(border=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(url or 'https://musestore.beauty/app'); qr.make(fit=True)
    m = qr.get_matrix(); n = len(m)
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.12), fill=(255, 255, 255, 255))
    pad = int(size * 0.10); cell = (size - 2 * pad) / n; col = _rgba(color)
    for y in range(n):
        for x in range(n):
            if m[y][x]:
                d.rectangle((pad + x * cell, pad + y * cell, pad + (x + 1) * cell, pad + (y + 1) * cell), fill=col)
    return img


# ---- logos (white/blue-ink alpha masks, tinted on demand) ----
_muse_logo  = Image.open(os.path.join(HERE, 'assets', 'muse_logo.png')).convert('RGBA')
_elham_word = Image.open(os.path.join(HERE, 'assets', 'elham_word.png')).convert('RGBA')
_elham_mark = Image.open(os.path.join(HERE, 'assets', 'elham_mark_a.png')).convert('RGBA')


def _tint(mask, color, width):
    s = width / mask.width
    m = mask.resize((int(width), max(1, int(mask.height * s))), Image.LANCZOS)
    a = m.getchannel('A')
    base = Image.new('RGBA', m.size, _rgba(color)[:3] + (0,))
    solid = Image.new('RGBA', m.size, _rgba(color))
    return Image.composite(solid, base, a)


def logo(color, width):       return _tint(_muse_logo, color, width)
def elham_logo(color, width): return _tint(_elham_word, color, width)
def elham_mark(color, width): return _tint(_elham_mark, color, width)


def kit_cfg(kit='muse'):
    if kit == 'elham':
        return dict(fg=BLUE, logo=elham_logo, wm=0.09, logo_w=430,
                    link='art-inspiration.com/app', url='https://art-inspiration.com/app', qrc=BLUE)
    return dict(fg=PLUM, logo=logo, wm=0.10, logo_w=200,
                link='musestore.beauty/app', url='https://musestore.beauty/app', qrc=PLUM)


# ---- product cut-out + shadow + price ----
_sess = None


def cut_ai(path, w, h):
    """Background-removed product, fit within (w,h), RGBA."""
    global _sess
    im = Image.open(path).convert('RGBA')
    try:
        from rembg import remove, new_session
        if _sess is None:
            _sess = new_session('u2netp')
        out = remove(im, session=_sess, post_process_mask=True)
    except Exception:
        out = _white_cut(im)
    bb = out.getchannel('A').getbbox()
    if bb:
        out = out.crop(bb)
    s = min(w / out.width, h / out.height)
    return out.resize((max(1, int(out.width * s)), max(1, int(out.height * s))), Image.LANCZOS)


def _white_cut(im):
    import numpy as np
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    near = (a.min(2) > 232) & (a.max(2) - a.min(2) < 18)
    alpha = np.where(near, 0, 255).astype('uint8')
    # feather edges
    from PIL import Image as _I
    al = _I.fromarray(alpha, 'L').filter(ImageFilter.GaussianBlur(1))
    out = im.convert('RGBA'); out.putalpha(al)
    return out


def floor_shadow(img):
    w = img.width; h = max(8, int(w * 0.24))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((w * 0.14, 0, w * 0.86, h), fill=(60, 28, 44, 120))
    return sh.filter(ImageFilter.GaussianBlur(max(3, int(w * 0.03))))


def price_badge(price, was=None, size=210):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=_rgba(PLUM))
    d.ellipse((6, 6, size - 7, size - 7), outline=ROSE + (160,), width=2)
    pr = tline(f'{int(price):,}', int(size * 0.26), WHITE, 800)
    un = tline('دينار', int(size * 0.13), PINK, 600)
    cy = size // 2
    if was:
        ws = tline(f'{int(was):,}', int(size * 0.13), PINK, 500)
        ImageDraw.Draw(ws).line((0, ws.height // 2, ws.width, ws.height // 2), fill=PINK, width=2)
        im.alpha_composite(ws, ((size - ws.width) // 2, int(size * 0.23)))
    im.alpha_composite(pr, ((size - pr.width) // 2, int(cy - pr.height * 0.58)))
    im.alpha_composite(un, ((size - un.width) // 2, int(cy + pr.height * 0.48)))
    return im


# ---- single product post (python3 muse.py single spec.json outdir) ----
def single(spec, outdir):
    import adkit as K
    os.makedirs(outdir, exist_ok=True)
    KC = kit_cfg(spec.get('kit', 'muse')); fg = KC['fg']
    c = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    # watermark
    wm = KC['logo'](fg, 1040); al = wm.getchannel('A').point(lambda v: int(v * KC['wm'] * .7)); wm.putalpha(al)
    K.paste(c, wm, W / 2, 760)
    # header
    lg = KC['logo'](fg, KC['logo_w']); K.paste(c, lg, 60 + lg.width / 2, 92)
    sl = slogan_seal(fg, 28); K.paste(c, sl, 60 + sl.width / 2, 92 + lg.height / 2 + 26 + sl.height / 2)
    if spec.get('kicker'):
        kk = tpill(spec['kicker'], 34, WHITE, fg, w=700); K.paste(c, kk, W - 70 - kk.width / 2, 92)
    # product
    pr = cut_ai(spec.get('src') or spec['img'], 600, 650)
    ybot = 900
    K.paste(c, floor_shadow(pr), W / 2, ybot + 4)
    c.alpha_composite(pr, (int(W / 2 - pr.width / 2), int(ybot - pr.height)))
    # price badge
    if spec.get('price'):
        K.paste(c, price_badge(spec['price'], spec.get('was'), 230), W - 210, 430, rot=-6)
    # name + brand + tagline
    y = ybot + 60
    if spec.get('brand'):
        br = tline(spec['brand'].upper(), 32, ROSE, 700); K.paste(c, br, W / 2, y); y += 50
    nm = ttext(spec['name'], 56, fg, 800, maxw=900); K.paste(c, nm, W / 2, y + nm.height / 2); y += nm.height + 30
    if spec.get('tagline'):
        tg = ttext(spec['tagline'], 34, (120, 90, 105), 500, maxw=880); K.paste(c, tg, W / 2, y + tg.height / 2)
    # footer link + qr
    K.paste(c, tpill(KC['link'], 32, WHITE, fg, w=700), W / 2, H - 66)
    c.alpha_composite(qr_card(104, label=False, url=KC['url'], color=KC['qrc']), (44, H - 104 - 38))
    c.convert('RGB').save(f'{outdir}/post.jpg', quality=93)
    print('single ok', outdir)


if __name__ == '__main__':
    if sys.argv[1] == 'single':
        single(json.load(open(sys.argv[2])), sys.argv[3])
