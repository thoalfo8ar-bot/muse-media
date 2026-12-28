#!/usr/bin/env python3
"""Episode 1 — المرآة السحرية (Maryam & Arwa). Flat cartoon, ~60s, 1080x1920.
Composes scenes_bg + character + animated Arabic speech bubbles + music/SFX.
usage: python3 ep1.py out.mp4"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M
import character as CH
import scenes_bg as BG

W, H, FPS = 1080, 1920, 30
PLUM = M.PLUM; TEAL = (36, 112, 117); INK = (40, 20, 30); GOLD = (210, 165, 70)
ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
def spring(t):
    t = max(0., min(1., t)); return 1 - math.exp(-6 * t) * math.cos(8.5 * t)


def paste(c, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------- speech bubble ----------
def bubble(text, border, maxw=760, tail='left', mystic=False):
    fg = (235, 235, 245) if mystic else INK
    bg = (28, 16, 40) if mystic else (255, 255, 255)
    txt = M.ttext(text, 46, fg, 700, gap=.16, maxw=maxw)
    padx, pady = 46, 40
    bw, bh = txt.width + padx * 2, txt.height + pady * 2
    im = Image.new('RGBA', (bw + 8, bh + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 4 + bw, 4 + bh), 40, fill=bg + (255,), outline=border + (255,), width=6)
    # tail
    if tail == 'left':
        d.polygon([(70, 4 + bh - 6), (110, 4 + bh - 6), (60, 4 + bh + 44)], fill=bg + (255,))
    else:
        d.polygon([(bw - 70, 4 + bh - 6), (bw - 110, 4 + bh - 6), (bw - 50, 4 + bh + 44)], fill=bg + (255,))
    im.alpha_composite(txt, (4 + padx, 4 + pady))
    return im


def title_card(t, dur=0):
    c = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    # soft plum tint top/bottom
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((-200, 400, W + 200, H - 200), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(220))
    c = Image.composite(Image.new('RGBA', (W, H), (250, 244, 246, 255)), c, g)
    paste(c, M.logo(PLUM, 240), W / 2, 430, 1, min(1, t * 2))
    s1 = M.ttext(['مريم وأروى', 'أسرار عالم الجمال'], 92, PLUM, 800, gap=.1, maxw=940)
    e = ease((t - .3) / .7)
    if e > 0:
        paste(c, s1, W / 2, 820, 1, e)
    e2 = ease((t - .9) / .7)
    if e2 > 0:
        pill = M.tpill('الحلقة ١: المرآة السحرية', 50, (255, 255, 255), PLUM, w=800)
        paste(c, pill, W / 2, 1050, 1, e2)
    # sparkles
    for k in range(6):
        st = (t - 1.2 - k * .1)
        if st > 0:
            a = max(0, math.sin(st * 3)) * 0.8
            x = 200 + k * 130; y = 1250 + (k % 2) * 80
            dd = ImageDraw.Draw(c); r = 14
            dd.polygon([(x, y - r), (x + 4, y), (x, y + r), (x - 4, y)], fill=(PLUM[0], PLUM[1], PLUM[2], int(a * 255)))
            dd.polygon([(x - r, y), (x, y - 4), (x + r, y), (x, y + 4)], fill=(PLUM[0], PLUM[1], PLUM[2], int(a * 255)))
    return c


def logo_badge():
    lg = M.logo((255, 255, 255), 150)
    pad = Image.new('RGBA', (lg.width + 40, lg.height + 28), (0, 0, 0, 0))
    ImageDraw.Draw(pad).rounded_rectangle((0, 0, pad.width - 1, pad.height - 1), 18, fill=(PLUM[0], PLUM[1], PLUM[2], 150))
    pad.alpha_composite(lg, (20, 14)); return pad


# ---------- cache backgrounds (static) ----------
_bgc = {}
def get_bg(name):
    if name not in _bgc:
        _bgc[name] = (BG.room() if name == 'room' else BG.egypt()).convert('RGBA')
    return _bgc[name].copy()


# ---------- cache characters ----------
_cache = {}
def ch(who, expr, phone=False, size=560):
    k = (who, expr, phone, size)
    if k not in _cache:
        _cache[k] = CH.draw(expr, size=size, phone=phone, who=who)
    return _cache[k]


def char_at(c, who, expr, cx, cy, t, enter_t=0, phone=False, size=560, bob=True):
    im = ch(who, expr, phone, size)
    e = ease((t - enter_t) / .5) if enter_t else 1.0
    if e <= 0:
        return
    dy = 20 * (1 - e) + (math.sin(t * 2 + (0 if who == 'maryam' else 1.5)) * 6 if bob else 0)
    paste(c, im, cx, cy + dy, 1, min(1, e * 1.3))


# ---------- scenes ----------
BADGE = None
def badge(c):
    global BADGE
    if BADGE is None:
        BADGE = logo_badge()
    c.alpha_composite(BADGE, (W - BADGE.width - 36, 44))


def sc_room(t, dur):
    c = get_bg("room")
    # mirror on wall (faint, not yet active)
    m = BG.mirror(0.0, 300); paste(c, m, W / 2 + 250, 470)
    char_at(c, 'maryam', 'talk' if t < 5 else 'smile', 330, H - 360, t, 0.2)
    char_at(c, 'arwa', 'smile' if t < 9 else 'talk', 760, H - 360, t, 4.6)
    badge(c)
    show_bubbles(c, t, [
        (0.6, 5.2, bubble('منين بدأت قصة المكياج أصلاً يمّه؟ شوفي شكد عندي منتجات!', PLUM, tail='left'), 300, 720),
        (5.6, 4.0, bubble('تتوقعين المكياج اختراع حديث؟', TEAL, tail='right'), 720, 760),
        (9.8, 4.6, bubble('ما أدري... بس أكيد مو من زمان هواية!', PLUM, tail='left'), 300, 720),
    ])
    return c


def sc_mirror(t, dur):
    glow = ease((t - 1.0) / 2.5)
    c = get_bg("room")
    m = BG.mirror(glow, 360); paste(c, m, W / 2 + 250, 500, 1 + 0.15 * glow)
    char_at(c, 'maryam', 'surprised' if t > 2 else 'smile', 330, H - 360, t, 0, bob=True)
    char_at(c, 'arwa', 'wow' if t > 1 else 'talk', 760, H - 360, t, 0, bob=True)
    badge(c)
    show_bubbles(c, t, [
        (0.5, 3.2, bubble('مريم! شوفي المرآة! شنو هذا؟', TEAL, tail='right'), 720, 740),
        (4.0, 4.2, bubble('إذا تريدن تعرفن أسرار الجمال... عليكن العودة إلى الماضي!', GOLD, tail='left', mystic=True), 540, 300),
        (8.6, 3.4, bubble('يا ساتر! مرآة تحچي؟!', PLUM, tail='left'), 300, 760),
    ])
    return c


def sc_portal(t, dur):
    # portal swirl then egypt fades in
    c = BG.portal(t).convert('RGBA')
    egy = ease((t - 5.0) / 2.0)
    if egy > 0:
        e = get_bg('end'); e.putalpha(e.getchannel('A').point(lambda v: int(v * egy))); c.alpha_composite(e)
    if egy > 0.5:
        char_at(c, 'maryam', 'wow', 330, H - 360, t, 5.6)
        char_at(c, 'arwa', 'surprised', 760, H - 360, t, 5.8)
        badge(c)
    show_bubbles(c, t, [
        (7.0, 3.0, bubble('مستحيل! إحنا وين وصلنا؟', TEAL, tail='right'), 720, 760),
        (10.2, 2.6, bubble('أعتقد رجعنا آلاف السنين للوراء!', PLUM, tail='left'), 300, 720),
    ])
    return c


def sc_end(t, dur):
    c = get_bg("end")
    char_at(c, 'maryam', 'think' if t < 5 else 'smile', 330, H - 360, t, 0)
    char_at(c, 'arwa', 'happy', 760, H - 360, t, 0)
    badge(c)
    show_bubbles(c, t, [
        (0.5, 4.2, bubble('حتى قبل آلاف السنين كانت النساء يستخدمن المكياج؟', PLUM, tail='left'), 300, 700),
        (5.0, 3.6, bubble('إي، ويبدو أن رحلتنا توّها بادية!', TEAL, tail='right'), 720, 740),
        (8.8, 4.6, bubble('بس شنو سر الكحل عند المصريات القدماء؟ نشوفكم بالحلقة الجاية!', PLUM, tail='left'), 300, 680),
    ])
    # end tag
    e = ease((t - 12.0) / 1.2)
    if e > 0:
        tag = M.tpill('نشوفكم بالحلقة الجاية', 46, (255, 255, 255), PLUM, w=800)
        paste(c, tag, W / 2, H - 120, 1, e)
    return c


def show_bubbles(c, t, items):
    for (t0, d, im, bx, by) in items:
        p = t - t0
        if p < 0 or p > d:
            continue
        a = min(1, ease(p / .3), ease((d - p) / .3))
        s = 0.7 + 0.3 * spring(min(1, p / .4))
        # keep bubble fully on screen: bias toward speaker (bx) but clamp within margins
        half = (im.width * s) / 2
        cxp = min(W - half - 30, max(half + 30, bx))
        paste(c, im, cxp, by, s, a)


SCENES = [('title', 3.5, title_card), ('room', 15.5, sc_room), ('mirror', 13.0, sc_mirror), ('portal', 13.5, sc_portal), ('end', 14.5, sc_end)]


def audio(path, total):
    SR = 44100; N = int(SR * total); t = np.arange(N) / SR; out = np.zeros(N)
    # gentle pad (slow chord)
    for f in (196.0, 246.94, 329.63):
        out += 0.06 * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * t))
    # sparkle at mirror glow (~ t=19-22) and portal whoosh (~ t=32)
    def at(ts, fn):
        i0 = int(ts * SR); seg = fn(SR); i1 = min(N, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    def sparkle(SR):
        L = int(SR * 2.5); tt = np.arange(L) / SR; s = np.zeros(L)
        for k, f in enumerate([1200, 1600, 2000, 2500]):
            a = int(k * 0.2 * SR); s[a:] += 0.12 * np.exp(-(tt[:L - a]) / .4) * np.sin(2 * np.pi * f * tt[:L - a])
        return s
    def whoosh(SR):
        L = int(SR * 1.8); tt = np.arange(L) / SR
        noise = np.random.RandomState(2).randn(L)
        env = np.sin(np.pi * tt / (L / SR)) ** 2
        sweep = np.cumsum(200 + 1500 * tt / (L / SR)) / SR
        return 0.18 * env * (noise * 0.3 + np.sin(2 * np.pi * sweep))
    at(19.0, sparkle); at(31.5, whoosh)
    # soft chime at each scene start
    starts = np.cumsum([0] + [d for _, d, _ in SCENES])
    for s in starts[:-1]:
        i0 = int(s * SR); L = min(N - i0, int(SR * 1.2)); tt = np.arange(L) / SR
        out[i0:i0 + L] += 0.1 * np.exp(-tt / .5) * np.sin(2 * np.pi * 880 * tt)
    fade = np.minimum(1, np.minimum(t / .5, (total - t) / 1.0)); out *= fade
    out = out / max(1e-6, np.abs(out).max()) * 0.72
    from scipy.io import wavfile
    wavfile.write(path, SR, (np.stack([out, np.roll(out, 400)], 1) * 32767).astype(np.int16))


def main(out):
    tmp = out + '_p'; os.makedirs(tmp, exist_ok=True); lst = []
    total = sum(d for _, d, _ in SCENES)
    for si, (name, dur, fn) in enumerate(SCENES):
        fn_out = f'{tmp}/s{si}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', fn_out + '.t.mp4'], stdin=subprocess.PIPE)
        nf = round(dur * FPS)
        for fi in range(nf):
            c = fn(fi / FPS, dur)
            ff.stdin.write(c.convert('RGB').tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.replace(fn_out + '.t.mp4', fn_out); lst.append(fn_out)
        print('scene', name, 'done')
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in lst))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', f'{tmp}/silent.mp4'], check=True)
    audio(f'{tmp}/a.wav', total)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/silent.mp4', '-i', f'{tmp}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    sc_mirror(3.0, 13).convert('RGB').save(out.replace('.mp4', '_cover.jpg'), quality=92)
    subprocess.run(['rm', '-rf', tmp])
    print('EP1 ok', out, round(total, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1])
