#!/usr/bin/env python3
"""Kit-aware EDITORIAL reel (MUSE + Elham) — 2026-12-28 (v3 'magazine').
Radical layout: full-bleed brand-colour gradient, giant ghost word behind, oversized
left-aligned Arabic name that slides in line by line, product cut-out bleeding from the
bottom-right with parallax, rotated spring price sticker (muse), top strip with logo +
brand label + index, accent rule that draws on, drifting particles, panel-push transitions.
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
        return dict(dark=(32, 40, 220), dark2=(8, 10, 90), accent=(120, 200, 255), soft=(170, 185, 255),
                    white=M.WHITE, ghost='فن', logo=M.elham_logo, logo_latin=True,
                    link='ART-INSPIRATION.COM/APP', brandline='ART INSPIRATION',
                    qr_url='https://art-inspiration.com/app', cta=['اطلب الحين', 'من تطبيق الهام'])
    return dict(dark=(122, 52, 82), dark2=(60, 20, 40), accent=M.ROSE, soft=(214, 170, 188),
                white=M.WHITE, ghost='MUSE', logo=M.logo, logo_latin=False,
                link='MUSESTORE.BEAUTY/APP', brandline='MUSE',
                qr_url='https://musestore.beauty/app', cta=['حمّلي الحين', 'تطبيق ميوز'])


ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
ease_io = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., t)))
def spring(t):
    t = max(0., min(1., t)); return 1 - math.exp(-6 * t) * math.cos(8.5 * t)


def spaced(t, size, color, w=700, sp=6):
    ims = [M.tline(ch, size, color, w) if ch != ' ' else Image.new('RGBA', (int(size * .5), int(size * 2.6)), (0, 0, 0, 0)) for ch in t]
    ims = [i.crop(i.getbbox()) if i.getbbox() else i for i in ims]
    hh = max(i.height for i in ims); ww = sum(i.width for i in ims) + sp * (len(ims) - 1)
    out = Image.new('RGBA', (ww + 4, hh + 4), (0, 0, 0, 0)); x = 2
    for i in ims:
        out.alpha_composite(i, (x, 2 + hh - i.height)); x += i.width + sp
    return out


def blurpair(im, pad=28, rad=10):
    big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
    return big, big.filter(ImageFilter.GaussianBlur(rad))


class SlideLines:
    """left-aligned oversized lines, each sliding in from the side with blur->sharp, staggered."""
    def __init__(self, lines, size, color, weight=800, gap=.02, from_right=True):
        self.items = []
        self.from_right = from_right
        for l in lines:
            im = M.tline(l, size, color, weight)
            self.items.append((im,) + blurpair(im))
        self.lh = max(it[0].height for it in self.items) + int(size * gap)
        self.size = size
        self.w = max(it[0].width for it in self.items)

    @property
    def height(self):
        return self.lh * len(self.items)

    def draw(self, c, x_anchor, y_top, t, t0, step=.13, dur=.5):
        # x_anchor is the RIGHT edge (RTL): lines align to the right
        for i, (im, sharp, blur) in enumerate(self.items):
            p = (t - (t0 + i * step)) / dur
            if p <= 0:
                continue
            e = ease(p)
            cur = sharp if e >= 1 else Image.blend(blur, sharp, e)
            if e < 1:
                a = cur.getchannel('A').point(lambda v: int(v * min(1, e * 1.4))); cur = cur.copy(); cur.putalpha(a)
            dx = (60 if self.from_right else -60) * (1 - e)
            y = y_top + i * self.lh
            pad = (cur.width - im.width) // 2
            c.alpha_composite(cur, (int(x_anchor - im.width - pad + dx), int(y - pad)))


class Pop:
    def __init__(self, im):
        self.im = im

    def draw(self, c, cx, cy, t, t0, dur=.6, rot=0):
        p = (t - t0) / dur
        if p <= 0.0:
            return
        s = 0.5 + 0.5 * spring(p); al = min(1, ease(p) * 1.6)
        im = self.im.resize((max(1, int(self.im.width * s)), max(1, int(self.im.height * s))), Image.LANCZOS)
        if rot:
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        if al < 1:
            a = im.getchannel('A').point(lambda v: int(v * al)); im = im.copy(); im.putalpha(a)
        c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


class Fade:
    def __init__(self, im):
        self.sharp, self.blur = blurpair(im, 22, 8); self.im = im

    def draw(self, c, cx, cy, t, t0, dur=.5, rise=22, align=None, alpha=1.):
        p = (t - t0) / dur
        if p <= 0:
            return
        e = ease(p); cur = self.sharp if e >= 1 else Image.blend(self.blur, self.sharp, e)
        if e < 1 or alpha < 1:
            a = cur.getchannel('A').point(lambda v: int(v * min(1, e * 1.3) * alpha)); cur = cur.copy(); cur.putalpha(a)
        x = cx - cur.width / 2 if align is None else (align - cur.width if align == 'rightval' else align)
        c.alpha_composite(cur, (int(cx - cur.width / 2), int(cy - cur.height / 2 + rise * (1 - e))))


def grad(c1, c2):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(c1, float) * (1 - a) + np.array(c2, float) * a).repeat(W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')


def soft_dot(r, color, a=70):
    d = r * 2; im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=color + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * 0.5))


def make_particles(n, seed):
    rnd = np.random.RandomState(seed)
    return [dict(x=rnd.uniform(0, W), y=rnd.uniform(0, H), r=rnd.uniform(3, 8), sp=rnd.uniform(6, 20),
                 ph=rnd.uniform(0, 6.28), dx=rnd.uniform(-8, 8)) for _ in range(n)]


def draw_particles(c, parts, sprites, t):
    for p in parts:
        y = (p['y'] - p['sp'] * t) % (H + 40) - 20
        x = p['x'] + p['dx'] * math.sin(t * 0.5 + p['ph'])
        spr = sprites[min(len(sprites) - 1, int(p['r'] / 3) - 1)]
        c.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))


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
    out += np.convolve(np.random.RandomState(1).randn(N), np.ones(60) / 60, 'same') * .01
    fade = np.minimum(1, np.minimum(t / .4, (dur - t) / 1.2)); out *= fade
    out = out / max(1e-6, np.abs(out).max()) * .7
    wavfile.write(path, SR, (np.stack([out, np.roll(out, 300)], 1) * 32767).astype(np.int16))


def wrap_lines(text, size, weight, maxw):
    return M._wrap(text, size, weight, maxw)


def _linew(s, size, weight):
    im = M.tline(s, size, weight if False else size, weight) if False else M.tline(s, size, (0, 0, 0), weight)
    return im.width


def fit_size(lines, base, weight, maxw):
    """shrink font so the widest line fits maxw."""
    size = base
    while size > 56:
        if max(_linew(l, size, weight) for l in lines) <= maxw:
            break
        size -= 6
    return size


def reel(spec, out):
    P = palette(spec.get('kit', 'muse'))
    DARK, DARK2, ACC, SOFT, WHITE = P['dark'], P['dark2'], P['accent'], P['soft'], P['white']
    prods = spec['products'][:3]
    MARGIN = 70
    BG = grad(DARK, DARK2)
    # ghost word (huge, faint)
    if P['ghost'].isascii():
        gw = spaced(P['ghost'], 300, WHITE, 800, 10)
    else:
        gw = M.tline(P['ghost'], 560, WHITE, 800)
    ga = gw.getchannel('A').point(lambda v: int(v * 0.08)); gw.putalpha(ga)
    # top strip
    logo_top = P['logo'](WHITE, 300 if spec.get('kit') == 'elham' else 150)
    brandlbl = spaced(P['brandline'], 24, SOFT, 600, 5)
    # particles
    sprites = [soft_dot(r, WHITE, 55) for r in (3, 6)]
    parts = make_particles(26, 7)

    AVAIL = W - 2 * MARGIN
    # per-product assets
    Pd = []
    for i, p in enumerate(prods):
        img = M.cut_ai(p.get('src') or p['img'], 820, 1120)
        nm_lines = wrap_lines(p['name'], 128, 800, 720)[:3]
        nsize = fit_size(nm_lines, 128, 800, AVAIL)
        Pd.append(dict(
            img=img,
            name=SlideLines(nm_lines, nsize, WHITE, 800),
            br=Fade(spaced(p.get('brand', '').upper(), 34, ACC, 700, 5)) if p.get('brand') else None,
            tag=Fade(M.ttext(p['tagline'], 40, SOFT, 500, maxw=760)) if p.get('tagline') else None,
            idx=spaced(f"0{i + 1} / 0{len(prods)}", 30, SOFT, 600, 4),
            sticker=Pop(M.price_badge(p['price'], p.get('was'), 230)) if p.get('price') else None,
        ))

    hook_lines = spec['hook'] if isinstance(spec['hook'], (list, tuple)) else wrap_lines(spec['hook'], 140, 800, AVAIL)
    hsize = fit_size(hook_lines, 140, 800, AVAIL)
    hookK = SlideLines(hook_lines, hsize, WHITE, 800)
    kick = Fade(M.ttext(spec.get('kicker', ''), 44, ACC, 700)) if spec.get('kicker') else None
    csize = fit_size(P['cta'], 120, 800, AVAIL)
    ctaK = SlideLines(P['cta'], csize, WHITE, 800)
    bens = spec.get('benefits') or ['منتجات أصلية', 'توصيل لكل المحافظات', 'الدفع عند الاستلام']
    benT = Fade(M.ttext('  ·  '.join(bens[:3]), 32, SOFT, 500, maxw=960))
    q = M.qr_card(300, url=P['qr_url'], color=DARK)
    linkT = Fade(spaced(P['link'], 28, SOFT, 700, 5))
    stores = [K.store_pill(n, (255, 255, 255, 28)) for n in ['App Store', 'Google Play', 'AppGallery']]

    MARGIN = 70

    def top_strip(c, t, idx_img=None):
        K.paste(c, logo_top, MARGIN + logo_top.width / 2, 90, 1, min(1, t * 3))
        if idx_img is not None:
            c.alpha_composite(idx_img, (int(W - MARGIN - idx_img.width), int(80 - idx_img.height / 2)))
        # accent rule draws from right
        e = ease_io((t - .2) / .6); lw = int(240 * e)
        if lw > 2:
            ImageDraw.Draw(c).rectangle((W - MARGIN - lw, 150, W - MARGIN, 156), fill=ACC + (255,))

    def ghost(c, t, cy):
        dx = 70 * math.sin(t * 0.5)
        c.alpha_composite(gw, (int(W / 2 - gw.width / 2 + dx), int(cy - gw.height / 2)))

    def render(kind, idx, t, dur):
        c = BG.copy()
        draw_particles(c, parts, sprites, t + (idx + 1) * 3)
        if kind == 'hook':
            ghost(c, t, 820)
            top_strip(c, t)
            if kick:
                kick.draw(c, W / 2, 470, t, .2)
            hookK.draw(c, W - MARGIN, 560, t, .4, step=.17, dur=.6)
            return c
        if kind == 'end':
            ghost(c, t, 820)
            top_strip(c, t)
            ctaK.draw(c, W - MARGIN, 300, t, .25, step=.15, dur=.55)
            benT.draw(c, W / 2, 640, t, .6)
            qe = spring((t - .6) / .7)
            if qe > 0.02:
                K.paste(c, q, W / 2, 1020, (.7 + .3 * qe), min(1, qe * 1.4))
            linkT.draw(c, W / 2, 1280, t, 1.0)
            x = W / 2 - (sum(s.width for s in stores) + 40) / 2
            for k, pl in enumerate(stores):
                se = spring((t - 1.1 - k * .13) / .5)
                if se > 0.02:
                    K.paste(c, pl, x + pl.width / 2, 1430 + 22 * (1 - ease((t - 1.1 - k * .13) / .4)), 1, min(1, se * 1.4))
                x += pl.width + 20
            return c
        # product
        Pp = Pd[idx]
        ghost(c, t, 620)
        # product bleeding bottom-right, slide up + parallax + slight rotate
        pe = ease((t - .05) / .8); img = Pp['img']
        rot = 6 * (1 - ease((t - .05) / .7))
        px = W - img.width + 150; py = H - img.height + 140 + 120 * (1 - pe)
        im = img if rot == 0 else img.rotate(rot, expand=True, resample=Image.BICUBIC)
        if pe > 0.02:
            a = im.getchannel('A').point(lambda v: int(v * min(1, pe * 1.4))); im2 = im.copy(); im2.putalpha(a)
            c.alpha_composite(im2, (int(px), int(py)))
        top_strip(c, t, Pp['idx'])
        # brand label (right-aligned) then oversized name block
        if Pp['br']:
            Pp['br'].draw(c, W - MARGIN - Pp['br'].im.width / 2, 250, t, .35)
        yname = 320
        Pp['name'].draw(c, W - MARGIN, yname, t, .45, step=.13, dur=.52)
        ytag = yname + Pp['name'].height + 40
        if Pp['tag']:
            Pp['tag'].draw(c, W - MARGIN - Pp['tag'].im.width / 2, ytag, t, .9)
        if Pp['sticker'] is not None:
            Pp['sticker'].draw(c, 250, 1250, t, .95, rot=-8)
        return c

    def transition(prev, cur, p):
        e = ease_io(p); sh = int(W * e)
        fr = Image.new('RGBA', (W, H)); fr.paste(prev, (-sh, 0)); fr.paste(cur, (W - sh, 0))
        return fr

    scenes = [('hook', 2.7)] + [('prod', 3.1)] * len(Pd) + [('end', 3.9)]
    starts = np.cumsum([0] + [d for _, d in scenes]).tolist()
    TR = .45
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
    render('prod', 0, 2.7, 3.1).convert('RGB').save(out.replace('.mp4', '_cover.jpg'), quality=93)
    subprocess.run(['rm', '-rf', tmp])
    print('reel v3 editorial ok', out, round(starts[-1], 2), 's')


if __name__ == '__main__':
    reel(json.load(open(sys.argv[1])), sys.argv[2])
