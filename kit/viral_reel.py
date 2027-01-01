#!/usr/bin/env python3
"""Fast-cut EDITORIAL 'viral' reel (MUSE / Elham) — one big word/phrase per card,
persistent hook caption, blur->sharp reveal, high-contrast colour cards, 2-layer end CTA + QR.
Built to the reference lessons in kit/REEL_LESSONS.md and the safe zones in kit/SAFE_ZONES.md.

usage: python3 viral_reel.py spec.json out.mp4
spec.json = {
  "kit": "muse"|"elham",
  "hook": "persistent top caption (short benefit/curiosity)",
  "cards": [ {"text": "big line", "bg": "plum|dark|rose|cream"}, ... ],   # 6-10 cards
  "end":  {"l1":"...","l2":"..."}            # optional; else palette default
}
"""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M
try:
    import reel as R          # reuse its chime_music
    chime = R.chime_music
except Exception:
    chime = None

W, H, FPS = 1080, 1920, 30
# Safe zones (see SAFE_ZONES.md): keep key content inside these.
TOP_DEAD, BOT_DEAD, SIDE = 270, 400, 90
SAFE_X = (SIDE, W - SIDE)                 # 90..990
HOOK_Y = 320                             # below top dead zone
MID_Y = 560                              # headline band top
BOT_SAFE = H - BOT_DEAD                  # 1520 -> nothing important below


def palette(kit):
    if kit == 'elham':
        return dict(ink=(0, 0, 200), rose=(70, 90, 230), dark=(0, 0, 120), cream=(238, 240, 251),
                    link='ART-INSPIRATION.COM/APP', url='https://art-inspiration.com/app',
                    brand='الهام الفن', cta=('اطلب الآن', 'توصلك لباب محلك'))
    return dict(ink=M.PLUM, rose=M.ROSE, dark=M.PLUM_D, cream=(250, 244, 242),
                link='MUSESTORE.BEAUTY/APP', url='https://musestore.beauty/app',
                brand='MUSE', cta=('حمّلي تطبيق ميوز', 'كل الأصلي يوصلچ لباب البيت'))


def bg_for(name, P):
    """return (base RGB image, text color) for a card background."""
    if name == 'cream':
        base = Image.new('RGB', (W, H), P['cream']); tc = P['ink']
    elif name == 'rose':
        base = Image.new('RGB', (W, H), P['rose']); tc = (255, 255, 255)
    elif name == 'dark':
        base = _grad(P['dark'], tuple(max(0, c - 25) for c in P['dark'])); tc = P['cream']
    else:  # plum
        base = _grad(P['ink'], P['dark']); tc = P['cream']
    # soft radial glow for depth
    glow = Image.new('L', (W, H), 0); d = ImageDraw.Draw(glow)
    d.ellipse((W * .1, H * .18, W * .9, H * .72), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    lift = Image.new('RGB', (W, H), (255, 255, 255))
    base = Image.composite(lift, base, glow.point(lambda v: int(v * .18)))
    return base, tc


def _grad(top, bot):
    a = np.array(top, float); b = np.array(bot, float)
    ramp = (a[None, :] * (1 - np.linspace(0, 1, H)[:, None]) + b[None, :] * np.linspace(0, 1, H)[:, None])
    return Image.fromarray(np.repeat(ramp[:, None, :], W, 1).astype('uint8'), 'RGB')


def blurpair(im, pad=40, rad=16):
    big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(im, (pad, pad))
    return big, big.filter(ImageFilter.GaussianBlur(rad))

ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3


def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]
    kit = spec.get('kit', 'muse'); P = palette(kit)
    hook = spec.get('hook', '').strip()
    cards = spec['cards']
    end = spec.get('end') or {}
    endl1 = end.get('l1', P['cta'][0]); endl2 = end.get('l2', P['cta'][1])

    CARD_F = int(1.45 * FPS)          # fast cut ~1.45s
    END_F = int(3.6 * FPS)
    # pre-render headline images (sharp + blurred) per card
    prepared = []
    for c in cards:
        txt = c['text']
        size = 150 if len(txt) <= 14 else (120 if len(txt) <= 26 else 96)
        im = M.ttext(txt, size, (255, 255, 255), weight=800, maxw=W - 2 * SIDE - 40)
        if im.width > W - 2 * SIDE:
            im = im.resize((W - 2 * SIDE, int(im.height * (W - 2 * SIDE) / im.width)))
        base, tc = bg_for(c.get('bg', 'plum'), P)
        tint = Image.new('RGBA', im.size, M._rgba(tc)); tint.putalpha(im.split()[3])
        sharp, blur = blurpair(tint)
        prepared.append((base, sharp, blur, tc))

    # persistent hook pill (consistent style on every frame) + soft shadow
    hook_im = None
    if hook:
        pill = M.tpill(hook, 40, P['ink'], (255, 255, 255), w=800)
        if pill.width > W - 2 * SIDE:
            pill = pill.resize((W - 2 * SIDE, int(pill.height * (W - 2 * SIDE) / pill.width)))
        sh = Image.new('RGBA', (pill.width + 60, pill.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 34, sh.width - 30, sh.height - 26), pill.height // 2, fill=(0, 0, 0, 70))
        hook_im = sh.filter(ImageFilter.GaussianBlur(10)); hook_pill = pill

    # end-card static pieces
    qr = M.qr_card(300, label=False, url=P['url'], color=P['ink'])
    try:
        logo = M.logo((255, 255, 255), 420) if kit == 'muse' else M.elham_mark((255, 255, 255), 230)
    except Exception:
        logo = None

    tmp = out + '.frames'; os.makedirs(tmp, exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                           '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.silent.mp4'],
                          stdin=subprocess.PIPE)
    starts = []; tsec = 0.0

    def put_hook(canvas):
        if not hook_im:
            return
        x = (W - hook_im.width) // 2
        canvas.alpha_composite(hook_im, (x, HOOK_Y - 20))
        canvas.alpha_composite(hook_pill, ((W - hook_pill.width) // 2, HOOK_Y))

    def emit(canvas):
        ff.stdin.write(canvas.convert('RGB').tobytes())

    # content cards
    for (base, sharp, blur, tc) in prepared:
        starts.append(tsec)
        for f in range(CARD_F):
            p = f / CARD_F
            canvas = base.convert('RGBA').copy()
            rp = ease(min(1, (f / FPS) / 0.4))        # reveal in 0.4s
            cur = sharp if rp >= 1 else Image.blend(blur, sharp, rp)
            dy = int((1 - rp) * 34)
            y = MID_Y + ((H - BOT_DEAD) - MID_Y - cur.height) // 2
            canvas.alpha_composite(cur, ((W - cur.width) // 2, max(MID_Y, y) + dy))
            put_hook(canvas)
            emit(canvas)
        tsec += CARD_F / FPS

    # end card
    starts.append(tsec)
    ebase = _grad(P['ink'], P['dark'])
    l1 = M.ttext(endl1, 104, (255, 255, 255), weight=800, maxw=W - 2 * SIDE)
    l2 = M.ttext(endl2, 56, P['cream'], weight=600, maxw=W - 2 * SIDE)
    linkp = M.tpill(P['link'], 40, P['ink'], (255, 255, 255), w=800)
    for f in range(END_F):
        rp = ease(min(1, (f / FPS) / 0.5))
        canvas = ebase.convert('RGBA').copy()
        y = 470
        if logo is not None:
            canvas.alpha_composite(logo, ((W - logo.width) // 2, y)); y += logo.height + 40
        canvas.alpha_composite(l1, ((W - l1.width) // 2, y)); y += l1.height + 26
        canvas.alpha_composite(l2, ((W - l2.width) // 2, y)); y += l2.height + 50
        # QR + link pill, kept above bottom dead zone
        qy = min(y + 10, BOT_SAFE - qr.height - linkp.height - 40)
        canvas.alpha_composite(qr, ((W - qr.width) // 2, qy))
        canvas.alpha_composite(linkp, ((W - linkp.width) // 2, qy + qr.height + 24))
        a = int(255 * rp)
        fade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        fade.alpha_composite(canvas); fade.putalpha(a)
        base_black = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        base_black.alpha_composite(fade)
        emit(base_black)
    tsec += END_F / FPS

    ff.stdin.close(); ff.wait()
    # audio: reuse kit chime_music if available, else silent
    if chime is not None:
        try:
            chime(out + '.music.wav', starts + [tsec], tsec)
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.silent.mp4', '-i', out + '.music.wav',
                            '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                            '-shortest', out], check=True)
            os.remove(out + '.music.wav')
        except Exception:
            os.replace(out + '.silent.mp4', out)
    else:
        os.replace(out + '.silent.mp4', out)
    for fn in (out + '.silent.mp4',):
        if os.path.exists(fn):
            os.remove(fn)
    try:
        os.rmdir(tmp)
    except Exception:
        pass
    print('wrote', out, f'({tsec:.1f}s)')


if __name__ == '__main__':
    main()
