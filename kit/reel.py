#!/usr/bin/env python3
"""Kit-aware premium reel (MUSE + Elham) — generalised from muse_lux 2026-12-28.
usage: python3 reel.py spec.json out.mp4   (spec.kit = muse|elham; products may carry price/was for muse)
Same calm/premium look: light stage + dark hook/end, one product per scene on a soft disc,
text fades up from blur, slow push-ins, one clean slide between scenes, chime music."""
import sys, os, json, subprocess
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
                    logo_big=M.elham_mark, logo_top=M.elham_logo,
                    link='ART-INSPIRATION.COM/APP', brandline='ART-INSPIRATION.COM',
                    qr_url='https://art-inspiration.com/app', cta='اطلب من تطبيق الهام')
    return dict(dark=M.PLUM, dark2=M.PLUM_D, light=(248, 243, 240), disc=M.PINK, accent=M.ROSE,
                soft=(150, 105, 125), white=M.WHITE,
                logo_big=M.logo, logo_top=M.logo,
                link='MUSESTORE.BEAUTY/APP', brandline='MUSESTORE.BEAUTY',
                qr_url='https://musestore.beauty/app', cta='حمّلي تطبيق ميوز')


ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
ease_io = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., t)))


def spaced(t, size, color, w=700, sp=6):
    ims = [M.tline(ch, size, color, w) if ch != ' ' else Image.new('RGBA', (int(size * .45), int(size * 2.6)), (0, 0, 0, 0)) for ch in t]
    ims = [i.crop(i.getbbox()) if i.getbbox() else i for i in ims]
    hh = max(i.height for i in ims); ww = sum(i.width for i in ims) + sp * (len(ims) - 1)
    out = Image.new('RGBA', (ww + 4, hh + 4), (0, 0, 0, 0)); x = 2
    for i in ims:
        out.alpha_composite(i, (x, 2 + hh - i.height)); x += i.width + sp
    return out


class Txt:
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


def frame_line(c, col, inset=40, width=2):
    ImageDraw.Draw(c).rounded_rectangle((inset, inset, W - inset, H - inset), 28, outline=col, width=width)


def bg_light(P):
    c = Image.new('RGBA', (W, H), P['light'] + (255,))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((-300, 300, W + 300, H + 200), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(220))
    c = Image.composite(Image.new('RGBA', (W, H), (255, 255, 255, 255)), c, g)
    frame_line(c, P['dark'] + (55,))
    K.paste(c, P['logo_top'](P['dark'], 220 if P['logo_top'] is M.elham_logo else 170), W / 2, 150)
    K.paste(c, spaced(P['brandline'], 22, P['soft'], 500, 5), W / 2, H - 110)
    return c


def bg_dark(P):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(P['dark'], float) * (1 - a) + np.array(P['dark2'], float) * a).repeat(W, axis=1).astype(np.uint8)
    c = Image.fromarray(arr, 'RGB').convert('RGBA')
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((140, 500, W - 140, 1300), fill=70)
    c.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [g.filter(ImageFilter.GaussianBlur(200))]))
    frame_line(c, P['accent'] + (90,))
    return c


def disc(d, P):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=P['disc'] + (255,))
    ImageDraw.Draw(im).ellipse((14, 14, d - 15, d - 15), outline=P['accent'] + (120,), width=2)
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
    kick = Txt(M.ttext(spec.get('kicker', ''), 40, ACC, 700)) if spec.get('kicker') else None
    hook = Txt(M.ttext(spec['hook'], 112, WHITE, 800, gap=.15, maxw=900))
    lgW = P['logo_big'](WHITE, 300 if P['logo_big'] is M.elham_mark else 210)
    Pd = []
    for i, p in enumerate(prods):
        img = M.cut_ai(p.get('src') or p['img'], 560, 640)
        Pd.append(dict(img=img, sh=M.floor_shadow(img),
                       num=Txt(spaced(f'0{i + 1} / 0{len(prods)}', 26, ACC, 700, 4)),
                       br=Txt(spaced(p.get('brand', '').upper(), 30, SOFT, 700, 6)) if p.get('brand') else None,
                       name=Txt(M.ttext(p['name'], 58, DARK, 800, maxw=880)),
                       tag=Txt(M.ttext(p['tagline'], 38, SOFT, 500)) if p.get('tagline') else None,
                       pb=M.price_badge(p['price'], p.get('was'), 210) if p.get('price') else None))
    D = disc(700, P)
    ctaT = Txt(M.ttext(spec.get('cta') or P['cta'], 70, WHITE, 800, maxw=900))
    bens = spec.get('benefits') or ['منتجات أصلية', 'توصيل لكل المحافظات', 'الدفع عند الاستلام']
    benT = Txt(M.ttext('  ·  '.join(bens[:3]), 32, DISC, 500, maxw=960))
    q = M.qr_card(360, url=P['qr_url'], color=DARK)
    linkT = Txt(spaced(P['link'], 28, DISC, 700, 5))
    stores = [K.store_pill(n, (255, 255, 255, 30)) for n in ['App Store', 'Google Play', 'AppGallery']]
    lgEnd = P['logo_big'](WHITE, 430 if P['logo_big'] is M.elham_mark else 330)
    BL, BD = bg_light(P), bg_dark(P)
    scenes = [('hook', 2.6)] + [('prod', 3.0)] * len(Pd) + [('end', 3.8)]
    starts = np.cumsum([0] + [d for _, d in scenes]).tolist()
    TR = .45

    def render(kind, idx, t, dur):
        if kind == 'hook':
            c = BD.copy()
            K.paste(c, lgW, W / 2, 300, 1, min(1, t * 2.5))
            yl = 960 - hook.im.height / 2 - 70
            if kick:
                kick.draw(c, W / 2, yl - 50, t, .15)
            e = ease_io((t - .25) / .9); lw = int(260 * e)
            if lw > 2:
                ImageDraw.Draw(c).line((W / 2 - lw / 2, yl, W / 2 + lw / 2, yl), fill=ACC, width=3)
            hook.draw(c, W / 2, 960 - 6 * t, t, .4, dur=.7, rise=40)
            e2 = ease_io((t - .9) / .8); lw2 = int(140 * e2); yb = 960 + hook.im.height / 2 + 60
            if lw2 > 2:
                ImageDraw.Draw(c).line((W / 2 - lw2 / 2, yb, W / 2 + lw2 / 2, yb), fill=ACC, width=3)
            return c
        if kind == 'prod':
            Pp = Pd[idx]; c = BL.copy(); de = ease(t / .7)
            K.paste(c, D, W / 2, 840, .86 + .14 * de + .02 * t / dur, min(1, t * 3))
            pe = ease((t - .1) / .7); z = 1 + .045 * t / dur
            if pe > 0:
                ybot = 840 + 330
                K.paste(c, Pp['sh'], W / 2, ybot + 4, z, pe)
                K.paste(c, Pp['img'], W / 2, ybot - Pp['img'].height * z / 2 + 50 * (1 - pe), z, pe)
            Pp['num'].draw(c, W / 2, 330, t, .25)
            y = 1290
            if Pp['br']:
                Pp['br'].draw(c, W / 2, y, t, .45); y += 70
            y += Pp['name'].im.height / 2
            Pp['name'].draw(c, W / 2, y, t, .6); y += Pp['name'].im.height / 2 + 50
            if Pp['tag']:
                Pp['tag'].draw(c, W / 2, y, t, .8)
            if Pp['pb'] is not None:
                q2 = ease((t - .95) / .5)
                if q2 > 0:
                    K.paste(c, Pp['pb'], W - 215, 560, .85 + .15 * q2, q2, rot=-6)
            return c
        c = BD.copy()
        K.paste(c, lgEnd, W / 2, 330, .94 + .06 * ease(t / .8), min(1, t * 2.5))
        ctaT.draw(c, W / 2, 560, t, .25); benT.draw(c, W / 2, 660, t, .45)
        qe = ease((t - .6) / .6)
        if qe > 0:
            K.paste(c, q, W / 2, 1060, (.94 + .06 * qe) * (1 + .01 * t), qe)
        linkT.draw(c, W / 2, 1360, t, .9)
        tot = sum(s.width for s in stores) + 40; x = W / 2 - tot / 2
        for k, pl in enumerate(stores):
            se = ease((t - 1.1 - k * .12) / .4)
            if se > 0:
                K.paste(c, pl, x + pl.width / 2, 1490 + 20 * (1 - se), 1, se)
            x += pl.width + 20
        return c

    tmp = out + '_parts'; os.makedirs(tmp, exist_ok=True); lst = []; prev_last = None
    for si, (kind, dur) in enumerate(scenes):
        idx = si - 1; fn = f'{tmp}/s{si:02d}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', fn + '.tmp.mp4'], stdin=subprocess.PIPE)
        nf = round(dur * FPS)
        for fi in range(nf):
            t = fi / FPS; c = render(kind, idx, t, dur)
            if prev_last is not None and t < TR:
                e = ease_io(t / TR); sh = int(W * e)
                fr = Image.new('RGBA', (W, H)); fr.paste(prev_last, (sh, 0)); fr.paste(c, (sh - W, 0)); c = fr
            if fi == nf - 1:
                prev_last = c.copy()
            ff.stdin.write(c.convert('RGB').tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.replace(fn + '.tmp.mp4', fn); lst.append(fn)
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in lst))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', f'{tmp}/silent.mp4'], check=True)
    chime_music(f'{tmp}/music.wav', starts, starts[-1])
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/silent.mp4', '-i', f'{tmp}/music.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    render('prod', 0, 2.5, 3.0).convert('RGB').save(out.replace('.mp4', '_cover.jpg'), quality=93)
    subprocess.run(['rm', '-rf', tmp])
    print('reel ok', out, round(starts[-1], 2), 's')


if __name__ == '__main__':
    reel(json.load(open(sys.argv[1])), sys.argv[2])
