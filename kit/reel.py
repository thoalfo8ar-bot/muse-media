#!/usr/bin/env python3
"""Kit-aware premium reel with MOTION GRAPHICS (MUSE + Elham) — 2026-12-28 (v2 'balanced mix').
Adds: drifting particles, rotating accent ring + arcs around the product disc, kinetic
line-staggered typography (slide+blur+scale), spring product reveal with slight rotation,
spring price-badge pop, animated brand-motif pulse, zoom-through scene transitions.
usage: python3 reel.py spec.json out.mp4   (spec.kit = muse|elham; products may carry price/was for muse)"""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M
import adkit as K

W, H, FPS = 1080, 1920, 30


def palette(kit):
    if kit == 'elham':
        return dict(dark=(0, 0, 205), dark2=(0, 0, 120), light=(239, 241, 250), disc=(222, 227, 250),
                    accent=(90, 110, 255), soft=(110, 120, 165), white=M.WHITE,
                    logo_big=M.elham_mark, logo_top=M.elham_logo, motif='drop',
                    link='ART-INSPIRATION.COM/APP', brandline='ART-INSPIRATION.COM',
                    qr_url='https://art-inspiration.com/app', cta='اطلب من تطبيق الهام')
    return dict(dark=M.PLUM, dark2=M.PLUM_D, light=(248, 243, 240), disc=M.PINK, accent=M.ROSE,
                soft=(150, 105, 125), white=M.WHITE, logo_big=M.logo, logo_top=M.logo, motif='spark',
                link='MUSESTORE.BEAUTY/APP', brandline='MUSESTORE.BEAUTY',
                qr_url='https://musestore.beauty/app', cta='حمّلي تطبيق ميوز')


ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
ease_io = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., t)))
def spring(t):  # overshoot then settle, 0->1
    t = max(0., min(1., t))
    return 1 - math.exp(-6 * t) * math.cos(8.5 * t)


def spaced(t, size, color, w=700, sp=6):
    ims = [M.tline(ch, size, color, w) if ch != ' ' else Image.new('RGBA', (int(size * .45), int(size * 2.6)), (0, 0, 0, 0)) for ch in t]
    ims = [i.crop(i.getbbox()) if i.getbbox() else i for i in ims]
    hh = max(i.height for i in ims); ww = sum(i.width for i in ims) + sp * (len(ims) - 1)
    out = Image.new('RGBA', (ww + 4, hh + 4), (0, 0, 0, 0)); x = 2
    for i in ims:
        out.alpha_composite(i, (x, 2 + hh - i.height)); x += i.width + sp
    return out


class Txt:
    """text that fades up from a soft blur with a small rise (single block)."""
    def __init__(self, im):
        pad = 24
        big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
        self.im = im; self.sharp = big; self.blur = big.filter(ImageFilter.GaussianBlur(9))

    def draw(self, c, cx, cy, t, t0, dur=.55, rise=26, alpha=1.):
        p = (t - t0) / dur
        if p <= 0:
            return
        e = ease(p)
        im = self.sharp if e >= 1 else Image.blend(self.blur, self.sharp, e)
        if e < 1 or alpha < 1:
            a = im.getchannel('A').point(lambda v: int(v * min(1, e * 1.3) * alpha)); im = im.copy(); im.putalpha(a)
        c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2 + rise * (1 - e))))


class KTxt:
    """kinetic multiline: each line slides up from blur with a scale pop, staggered."""
    def __init__(self, lines, size, color, weight=800, gap=.15, maxw=900):
        self.lines = [Txt(M.ttext(l, size, color, weight, maxw=maxw)) for l in lines]
        self.lh = max(t.im.height for t in self.lines) + int(size * gap)
        self.size = size

    @property
    def height(self):
        return self.lh * len(self.lines)

    def draw(self, c, cx, cy, t, t0, step=.14, dur=.5):
        top = cy - self.height / 2
        for i, ln in enumerate(self.lines):
            lt0 = t0 + i * step
            p = (t - lt0) / dur
            if p <= 0:
                continue
            e = ease(p)
            im = ln.sharp if e >= 1 else Image.blend(ln.blur, ln.sharp, e)
            sc = 0.86 + 0.14 * spring(p)        # scale pop
            rise = 44 * (1 - e)
            if sc != 1.0:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            if e < 1:
                a = im.getchannel('A').point(lambda v: int(v * min(1, e * 1.4))); im = im.copy(); im.putalpha(a)
            yc = top + i * self.lh + ln.im.height / 2
            c.alpha_composite(im, (int(cx - im.width / 2), int(yc - im.height / 2 + rise)))


def frame_line(c, col, inset=40, width=2):
    ImageDraw.Draw(c).rounded_rectangle((inset, inset, W - inset, H - inset), 28, outline=col, width=width)


# ---------- motion-graphics pieces ----------
def soft_dot(r, color, a=90):
    d = r * 2
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=color + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * 0.5))


def make_particles(n, seed):
    rnd = np.random.RandomState(seed)
    return [dict(x=rnd.uniform(0, W), y=rnd.uniform(0, H), r=rnd.uniform(3, 9),
                 sp=rnd.uniform(8, 26), ph=rnd.uniform(0, 6.28), dx=rnd.uniform(-10, 10)) for _ in range(n)]


def draw_particles(c, parts, sprites, t):
    for p in parts:
        y = (p['y'] - p['sp'] * t) % (H + 40) - 20
        x = p['x'] + p['dx'] * math.sin(t * 0.5 + p['ph'])
        spr = sprites[min(len(sprites) - 1, int(p['r'] / 3) - 1)]
        c.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))


def dashed_ring(d, color, segs=28, gap_ratio=0.45, width=4, a=150):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    step = 360 / segs
    for i in range(segs):
        a0 = i * step
        dr.arc((width, width, d - width - 1, d - width - 1), a0, a0 + step * (1 - gap_ratio), fill=color + (a,), width=width)
    return im


def arc_img(d, color, start, extent, width=6, a=220):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(im).arc((width, width, d - width - 1, d - width - 1), start, start + extent, fill=color + (a,), width=width)
    return im


def motif(kind, color, size, t):
    """small animated brand motif: pulsing droplet (elham) or sparkle (muse)."""
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); c = size / 2
    puls = 0.85 + 0.15 * math.sin(t * 3)
    if kind == 'drop':
        r = size * 0.3 * puls
        dr.ellipse((c - r, c - r * 0.7, c + r, c + r * 1.3), fill=color + (230,))
        dr.polygon([(c, c - r * 1.4), (c - r * 0.7, c - r * 0.1), (c + r * 0.7, c - r * 0.1)], fill=color + (230,))
    else:  # sparkle (4-point star)
        for ang in (0, 90):
            for s in (1, -1):
                pass
        L = size * 0.42 * puls; w = size * 0.07
        dr.polygon([(c, c - L), (c + w, c), (c, c + L), (c - w, c)], fill=color + (230,))
        dr.polygon([(c - L, c), (c, c - w), (c + L, c), (c, c + w)], fill=color + (230,))
        dr.ellipse((c - w, c - w, c + w, c + w), fill=color + (255,))
    return im


def bg_light(P):
    c = Image.new('RGBA', (W, H), P['light'] + (255,))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((-300, 300, W + 300, H + 200), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(220))
    c = Image.composite(Image.new('RGBA', (W, H), (255, 255, 255, 255)), c, g)
    return c


def bg_dark(P):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(P['dark'], float) * (1 - a) + np.array(P['dark2'], float) * a).repeat(W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')


def moving_glow(base, cx, cy, col, rad=460, a=70):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=a)
    g = g.filter(ImageFilter.GaussianBlur(170))
    out = base.copy(); out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), col[0]), Image.new('L', (W, H), col[1]), Image.new('L', (W, H), col[2]), g]))
    return out


def disc(d, P):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=P['disc'] + (255,))
    return im


def chime_music(path, starts, dur):
    from scipy.io import wavfile
    SR = 44100; N = int(SR * dur); t = np.arange(N) / SR; out = np.zeros(N)
    chords = [[220.0, 277.18, 329.63, 440.0], [196.0, 246.94, 293.66, 392.0], [174.61, 220.0, 261.63, 349.23], [196.0, 246.94, 329.63, 392.0]]
    seg = dur / 4
    for k, ch in enumerate(chords):
        a, b = int(k * seg * SR), min(N, int((k + 1) * seg * SR + SR * .8))
        tt = np.arange(b - a) / SR; L = len(tt)
        env = np.minimum(1, tt / .9) * np.minimum(1, (L / SR - tt) / .9)
        for f in ch:
            out[a:b] += .05 * env * (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.003 * tt))
    bells = [880.0, 987.77, 1174.66, 1318.51, 1174.66, 987.77]
    for i, s in enumerate(starts[:-1]):
        i0 = int(s * SR); L = min(N - i0, SR * 2)
        if L <= 0:
            continue
        tt = np.arange(L) / SR; f = bells[i % len(bells)]
        out[i0:i0 + L] += .16 * np.exp(-tt / .5) * (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / .15))
    noise = np.convolve(np.random.RandomState(1).randn(N), np.ones(60) / 60, 'same') * .01
    out += noise
    fade = np.minimum(1, np.minimum(t / .4, (dur - t) / 1.2)); out *= fade
    out = out / max(1e-6, np.abs(out).max()) * .7
    st = np.stack([out, np.roll(out, 300)], 1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))


def reel(spec, out):
    P = palette(spec.get('kit', 'muse'))
    DARK, LIGHT, DISC, ACC, SOFT, WHITE = P['dark'], P['light'], P['disc'], P['accent'], P['soft'], P['white']
    prods = spec['products'][:3]
    # assets
    kick = Txt(M.ttext(spec.get('kicker', ''), 40, ACC, 700)) if spec.get('kicker') else None
    hookK = KTxt(spec['hook'] if isinstance(spec['hook'], (list, tuple)) else [spec['hook']], 112, WHITE, 800, maxw=940)
    lgW = P['logo_big'](WHITE, 300 if P['logo_big'] is M.elham_mark else 210)
    Pd = []
    for i, p in enumerate(prods):
        img = M.cut_ai(p.get('src') or p['img'], 560, 640)
        Pd.append(dict(img=img, sh=M.floor_shadow(img),
                       num=Txt(spaced(f'0{i + 1} / 0{len(prods)}', 26, ACC, 700, 4)),
                       br=Txt(spaced(p.get('brand', '').upper(), 30, SOFT, 700, 6)) if p.get('brand') else None,
                       name=KTxt([p['name']], 56, DARK, 800, maxw=880),
                       tag=Txt(M.ttext(p['tagline'], 38, SOFT, 500)) if p.get('tagline') else None,
                       pb=M.price_badge(p['price'], p.get('was'), 210) if p.get('price') else None))
    D = disc(700, P)
    RING = dashed_ring(820, ACC, segs=30, width=5, a=140)       # spins around disc
    ARC = arc_img(880, ACC, 0, 90, width=8, a=230)             # accent arc sweeps
    ctaT = Txt(M.ttext(spec.get('cta') or P['cta'], 70, WHITE, 800, maxw=900))
    bens = spec.get('benefits') or ['منتجات أصلية', 'توصيل لكل المحافظات', 'الدفع عند الاستلام']
    benT = Txt(M.ttext('  ·  '.join(bens[:3]), 32, DISC, 500, maxw=960))
    q = M.qr_card(360, url=P['qr_url'], color=DARK)
    linkT = Txt(spaced(P['link'], 28, DISC, 700, 5))
    brandT = Txt(spaced(P['brandline'], 22, SOFT, 500, 5))
    stores = [K.store_pill(n, (255, 255, 255, 30)) for n in ['App Store', 'Google Play', 'AppGallery']]
    lgTop = P['logo_top'](DARK, 220 if P['logo_top'] is M.elham_logo else 170)
    lgEnd = P['logo_big'](WHITE, 430 if P['logo_big'] is M.elham_mark else 330)
    # particle sprites (sizes 3,6,9)
    spr_d = [soft_dot(r, WHITE, 70) for r in (3, 6, 9)]
    spr_l = [soft_dot(r, ACC, 60) for r in (3, 6, 9)]
    parts = make_particles(34, 7)
    BL, BD = bg_light(P), bg_dark(P)

    scenes = [('hook', 2.8)] + [('prod', 3.1)] * len(Pd) + [('end', 3.9)]
    starts = np.cumsum([0] + [d for _, d in scenes]).tolist()
    TR = .5

    def render(kind, idx, t, dur):
        if kind == 'hook':
            cx = W / 2 + 120 * math.sin(t * 0.7)
            c = moving_glow(BD, cx, 760, (255, 255, 255), 500, 70)
            draw_particles(c, parts, spr_d, t + 2)
            frame_line(c, ACC + (90,))
            K.paste(c, lgW, W / 2, 300, 1 + 0.03 * math.sin(t * 2), min(1, t * 2.5))
            K.paste(c, motif(P['motif'], ACC, 120, t), W / 2, 470, 1, ease((t - .2) / .6))
            yl = 960 - hookK.height / 2 - 70
            e = ease_io((t - .25) / .9); lw = int(300 * e)
            if lw > 2:
                ImageDraw.Draw(c).line((W / 2 - lw / 2, yl, W / 2 + lw / 2, yl), fill=ACC, width=3)
            hookK.draw(c, W / 2, 960, t, .4, step=.16, dur=.55)
            e2 = ease_io((t - 1.0) / .8); lw2 = int(160 * e2); yb = 960 + hookK.height / 2 + 60
            if lw2 > 2:
                ImageDraw.Draw(c).line((W / 2 - lw2 / 2, yb, W / 2 + lw2 / 2, yb), fill=ACC, width=3)
            return c
        if kind == 'prod':
            Pp = Pd[idx]; c = BL.copy()
            draw_particles(c, parts, spr_l, t + idx * 3)
            frame_line(c, DARK + (45,))
            K.paste(c, lgTop, W / 2, 150, 1, min(1, t * 3))
            de = ease(t / .7); discy = 840
            K.paste(c, D, W / 2, discy, .86 + .14 * de + .02 * t / dur, min(1, t * 3))
            # rotating dashed ring + sweeping arc around disc
            rr = RING.rotate(-t * 40, resample=Image.BICUBIC)
            K.paste(c, rr, W / 2, discy, 1, min(1, t * 2) * .9)
            asweep = ARC.rotate(-t * 150 - 90, resample=Image.BICUBIC)
            K.paste(c, asweep, W / 2, discy, 1, ease((t - .2) / .5))
            # product spring-in with slight rotation + parallax
            pe = spring((t - .1) / .9); z = (0.6 + 0.4 * pe) * (1 + .05 * t / dur)
            rot = 8 * (1 - ease((t - .1) / .8))
            ybot = discy + 330
            img = Pp['img']
            if pe > 0.02:
                K.paste(c, Pp['sh'], W / 2, ybot + 4, z, min(1, pe * 1.5))
                K.paste(c, img, W / 2, ybot - img.height * z / 2 + 40 * (1 - ease(t / .7)), z, min(1, pe * 1.5), rot=rot)
            Pp['num'].draw(c, W / 2, 330, t, .25)
            y = 1300
            if Pp['br']:
                Pp['br'].draw(c, W / 2, y, t, .5); y += 70
            y += Pp['name'].height / 2
            Pp['name'].draw(c, W / 2, y, t, .62, step=.0, dur=.5); y += Pp['name'].height / 2 + 46
            if Pp['tag']:
                Pp['tag'].draw(c, W / 2, y, t, .85)
            if Pp['pb'] is not None:
                q2 = spring((t - .9) / .6)
                if q2 > 0.02:
                    K.paste(c, Pp['pb'], W - 215, 560, (.6 + .4 * q2), min(1, q2 * 1.5), rot=-6)
            return c
        # end
        cx = W / 2 + 120 * math.sin(t * 0.7 + 1)
        c = moving_glow(BD, cx, 1060, (255, 255, 255), 460, 60)
        draw_particles(c, parts, spr_d, t + 5)
        frame_line(c, ACC + (90,))
        K.paste(c, lgEnd, W / 2, 330, .94 + .06 * ease(t / .8) + .02 * math.sin(t * 2), min(1, t * 2.5))
        ctaT.draw(c, W / 2, 560, t, .25)
        benT.draw(c, W / 2, 660, t, .45)
        qe = spring((t - .55) / .7)
        if qe > 0.02:
            K.paste(c, q, W / 2, 1060, (.7 + .3 * qe) * (1 + .01 * t), min(1, qe * 1.4))
        linkT.draw(c, W / 2, 1360, t, .95)
        tot = sum(s.width for s in stores) + 40; x = W / 2 - tot / 2
        for k, pl in enumerate(stores):
            se = spring((t - 1.15 - k * .13) / .5)
            if se > 0.02:
                K.paste(c, pl, x + pl.width / 2, 1490 + 24 * (1 - ease((t - 1.15 - k * .13) / .4)), 1, min(1, se * 1.4))
            x += pl.width + 20
        return c

    def transition(prev, cur, p):
        """zoom-through: previous zooms/fades out, current zooms in from small."""
        e = ease_io(p)
        out = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        zp = 1 + 0.5 * e
        pv = prev.resize((int(W * zp), int(H * zp)), Image.LANCZOS)
        a = pv.getchannel('A').point(lambda v: int(v * (1 - e))); pv.putalpha(a)
        out.alpha_composite(pv, (int((W - pv.width) / 2), int((H - pv.height) / 2)))
        zc = 0.7 + 0.3 * e
        cv = cur.resize((int(W * zc), int(H * zc)), Image.LANCZOS)
        a2 = cv.getchannel('A').point(lambda v: int(v * e)); cv.putalpha(a2)
        out.alpha_composite(cv, (int((W - cv.width) / 2), int((H - cv.height) / 2)))
        return out

    tmp = out + '_parts'; os.makedirs(tmp, exist_ok=True); lst = []; prev_last = None
    for si, (kind, dur) in enumerate(scenes):
        idx = si - 1; fn = f'{tmp}/s{si:02d}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', fn + '.tmp.mp4'], stdin=subprocess.PIPE)
        nf = round(dur * FPS)
        for fi in range(nf):
            t = fi / FPS; c = render(kind, idx, t, dur)
            if prev_last is not None and t < TR:
                c = transition(prev_last, c, t / TR)
            if fi == nf - 1:
                prev_last = c.copy()
            ff.stdin.write(c.convert('RGB').tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.replace(fn + '.tmp.mp4', fn); lst.append(fn)
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in lst))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', f'{tmp}/silent.mp4'], check=True)
    chime_music(f'{tmp}/music.wav', starts, starts[-1])
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/silent.mp4', '-i', f'{tmp}/music.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    render('prod', 0, 2.6, 3.1).convert('RGB').save(out.replace('.mp4', '_cover.jpg'), quality=93)
    subprocess.run(['rm', '-rf', tmp])
    print('reel v2 ok', out, round(starts[-1], 2), 's')


if __name__ == '__main__':
    reel(json.load(open(sys.argv[1])), sys.argv[2])
