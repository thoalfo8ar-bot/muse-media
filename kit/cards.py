#!/usr/bin/env python3
"""Content-type cards (2026-12-18): tip / routine / question posts, same brand kits as muse.single
(white background, MUSE maroon or Elham blue, logo top-left, link pill + QR bottom).
usage: python3 cards.py spec.json outdir   -> post.jpg + story.jpg
spec common: kit muse|elham, type tip|routine|question, kicker (small label e.g. 'نصيحة الشتاء'), title (list of lines)
 tip:      cols: [{"head":"يبقى","items":["..",".."]}, ...]  (2-3 columns)  OR  points: ["..",".."]
 routine:  steps: [{"img","label":"١ غسول","name","price"(muse only)}]  (3 steps)
 question: options: ["..","..","..",".."], ask: "اكتبيلي رقمك بالتعليقات"
"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M
import adkit as K

W, H = 1080, 1350
AR = '٠١٢٣٤٥٦٧٨٩'

def tint(fg, a):  # light tint of the brand colour
    return tuple(int(255 - (255 - v) * a) for v in fg)

def base(spec):
    KC = M.kit_cfg(spec.get('kit', 'muse')); fg = KC['fg']
    c = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    wm = KC['logo'](fg, 1040); al = wm.getchannel('A').point(lambda v: int(v * KC['wm'] * .7)); wm.putalpha(al)
    K.paste(c, wm, W / 2, 760)
    lg = KC['logo'](fg, KC['logo_w']); K.paste(c, lg, 60 + lg.width / 2, 92)
    sl = M.slogan_seal(fg, 28); K.paste(c, sl, 60 + sl.width / 2, 92 + lg.height / 2 + 26 + sl.height / 2)
    kk = M.tpill(spec.get('kicker', ''), 34, M.WHITE, fg, w=700); K.paste(c, kk, W - 70 - kk.width / 2, 92)
    t = M.ttext(spec['title'], 70, fg, 800, gap=.12, maxw=940); y = 250 + t.height / 2
    K.paste(c, t, W / 2, y)
    K.paste(c, M.tpill(KC['link'], 32, M.WHITE, fg, w=700), W / 2, H - 66)
    c.alpha_composite(M.qr_card(104, label=False, url=KC['url'], color=KC['qrc']), (44, H - 104 - 38))
    return c, KC, fg, int(250 + t.height + 40)

def tip(spec, c, fg, y0):
    if spec.get('cols'):
        cols = spec['cols']; n = len(cols); gap = 24; cw = (W - 120 - gap * (n - 1)) // n; ch = H - y0 - 200
        for i, col in enumerate(cols[::-1] if True else cols):  # RTL: first column on the right
            x0 = 60 + i * (cw + gap)
            d = ImageDraw.Draw(c); d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 36, fill=tint(fg, .07 + .05 * (i % 2)))
            hd = M.tpill(col['head'], 42, M.WHITE, fg, w=800); K.paste(c, hd, x0 + cw / 2, y0 + 60)
            yy = y0 + 130
            for it in col['items']:
                tx = M.ttext(it, 36, fg, 700, gap=.1, maxw=cw - 50)
                K.paste(c, tx, x0 + cw / 2, yy + tx.height / 2); yy += tx.height + 34
                ImageDraw.Draw(c).line((x0 + cw / 2 - 30, yy - 18, x0 + cw / 2 + 30, yy - 18), fill=tint(fg, .35), width=3)
    else:
        yy = y0 + 10
        for i, p in enumerate(spec['points']):
            num = M.tpill(AR[i + 1], 40, M.WHITE, fg, padx=26, w=800)
            tx = M.ttext(p, 40, fg, 700, gap=.12, maxw=800)
            rowh = max(num.height, tx.height)
            ImageDraw.Draw(c).rounded_rectangle((60, yy, W - 60, yy + rowh + 50), 30, fill=tint(fg, .07))
            K.paste(c, num, W - 60 - 40 - num.width / 2, yy + 25 + rowh / 2)
            K.paste(c, tx, W - 60 - 80 - num.width - tx.width / 2, yy + 25 + rowh / 2)
            yy += rowh + 74

def routine(spec, c, fg, y0):
    steps = spec['steps']; n = len(steps); cw = (W - 120) // n; ybot = y0 + 520
    for i, s in enumerate(steps):
        x = W - 60 - cw / 2 - i * cw   # RTL: step 1 on the right
        pr = M.cut_ai(s['img'], cw - 50, 420); sh = M.floor_shadow(pr); K.paste(c, sh, x, ybot + 4)
        c.alpha_composite(pr, (int(x - pr.width / 2), int(ybot - pr.height)))
        lb = M.tpill(s['label'], 38, M.WHITE, fg, w=800); K.paste(c, lb, x, ybot + 60)
        nm = M.ttext(s['name'], 30, fg, 700, gap=.1, maxw=cw - 30); K.paste(c, nm, x, ybot + 110 + nm.height / 2)
        if s.get('price'):
            K.paste(c, M.tline(s['price'] + ' د.ع', 34, fg, 800), x, ybot + 140 + nm.height + 10)
        if i < n - 1:
            ax = x - cw / 2; ImageDraw.Draw(c).polygon([(ax + 14, ybot - 200), (ax - 14, ybot - 216), (ax - 14, ybot - 184)], fill=tint(fg, .5))

def question(spec, c, fg, y0):
    opts = spec['options']; yy = y0 + 10
    for i, o in enumerate(opts):
        rh = 108
        ImageDraw.Draw(c).rounded_rectangle((110, yy, W - 110, yy + rh), rh // 2, fill=tint(fg, .08), outline=fg, width=3)
        num = M.tpill(AR[i + 1], 44, M.WHITE, fg, padx=28, pady=10, w=800); K.paste(c, num, W - 110 - 20 - num.width / 2, yy + rh / 2)
        tx = M.tline(o, 44, fg, 700); K.paste(c, tx, (110 + W - 110 - num.width - 30) / 2, yy + rh / 2)
        yy += rh + 30
    ask = M.ttext('💬 ' + spec.get('ask', 'اكتبيلي رقمك بالتعليقات') if False else spec.get('ask', 'اكتبيلي رقمك بالتعليقات'), 44, fg, 800)
    K.paste(c, ask, W / 2, yy + 50)

def story_of(c, fg, path, kit):
    st = Image.new('RGBA', (1080, 1920), (255, 255, 255, 255))
    K.paste(st, M.ttext('منشور جديد', 64, fg, 800), 540, 200)
    cd = c.resize((900, 1125), Image.LANCZOS); sh = Image.new('RGBA', (1020, 1245), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((60, 80, 960, 1205), 40, fill=fg + (70,)); sh = sh.filter(ImageFilter.GaussianBlur(24))
    m = Image.new('L', cd.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 899, 1124), 40, fill=255); cd.putalpha(m)
    sh.alpha_composite(cd, (60, 60)); K.paste(st, sh, 540, 960)
    st.convert('RGB').save(path, quality=93)

def build(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    c, KC, fg, y0 = base(spec)
    {'tip': tip, 'routine': routine, 'question': question}[spec['type']](spec, c, fg, y0)
    c.convert('RGB').save(f'{outdir}/post.jpg', quality=93)
    story_of(c, fg, f'{outdir}/story.jpg', spec.get('kit', 'muse'))
    print('card ok', outdir)

if __name__ == '__main__':
    build(json.load(open(sys.argv[1])), sys.argv[2])
