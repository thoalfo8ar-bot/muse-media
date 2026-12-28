#!/usr/bin/env python3
"""Episode 1 — المرآة السحرية (Maryam & Arwa), VOICED (Iraqi). ~63s, 1080x1920.
Timeline driven by per-line VO durations so bubbles + speech sync.
usage: python3 ep1.py out.mp4   (needs out/vo_ep1/L1..L11.mp3)"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M
import character as CH
import char_body as CB
import scenes_bg as BG

W, H, FPS, SR = 1080, 1920, 30, 44100
PLUM = M.PLUM; TEAL = (36, 112, 117); INK = (40, 20, 30); GOLD = (170, 120, 40)
VO = 'out/vo_ep1'
ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
def spring(t):
    t = max(0., min(1., t)); return 1 - math.exp(-6 * t) * math.cos(8.5 * t)

DUR = {1: 4.84, 2: 3.09, 3: 3.32, 4: 3.17, 5: 4.84, 6: 2.59, 7: 2.51, 8: 4.68, 9: 4.68, 10: 3.40, 11: 5.26}


def paste(c, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def bubble(text, border, maxw=760, tail='left', mystic=False):
    fg = (235, 235, 245) if mystic else INK
    bg = (28, 16, 40) if mystic else (255, 255, 255)
    txt = M.ttext(text, 46, fg, 700, gap=.16, maxw=maxw)
    padx, pady = 46, 40
    bw, bh = txt.width + padx * 2, txt.height + pady * 2
    im = Image.new('RGBA', (bw + 8, bh + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 4 + bw, 4 + bh), 40, fill=bg + (255,), outline=border + (255,), width=6)
    if tail == 'left':
        d.polygon([(70, 4 + bh - 6), (110, 4 + bh - 6), (60, 4 + bh + 44)], fill=bg + (255,))
    else:
        d.polygon([(bw - 70, 4 + bh - 6), (bw - 110, 4 + bh - 6), (bw - 50, 4 + bh + 44)], fill=bg + (255,))
    im.alpha_composite(txt, (4 + padx, 4 + pady))
    return im


# lineid: (speaker, text, border, tail, bx, by, mystic)
LINES = {
    1: ('maryam', 'منين بدأت قصة المكياج أصلاً يمّه؟ شوفي شكد عندي منتجات!', PLUM, 'left', 300, 700, False),
    2: ('arwa', 'تتوقعين المكياج اختراع حديث؟', TEAL, 'right', 760, 740, False),
    3: ('maryam', 'ما أدري... بس أكيد مو من زمان هواية!', PLUM, 'left', 300, 700, False),
    4: ('arwa', 'مريم! شوفي المرآة! شنو هذا؟', TEAL, 'right', 760, 720, False),
    5: ('mystic', 'إذا تريدن تعرفن أسرار الجمال... عليكن العودة إلى الماضي!', GOLD, 'left', 540, 300, True),
    6: ('maryam', 'يا ساتر! مرآة تحچي؟!', PLUM, 'left', 300, 740, False),
    7: ('arwa', 'مستحيل! إحنا وين وصلنا؟', TEAL, 'right', 760, 740, False),
    8: ('maryam', 'أعتقد رجعنا آلاف السنين للوراء!', PLUM, 'left', 300, 700, False),
    9: ('maryam', 'حتى قبل آلاف السنين كانت النساء يستخدمن المكياج؟', PLUM, 'left', 300, 680, False),
    10: ('arwa', 'إي، ويبدو أن رحلتنا توّها بادية!', TEAL, 'right', 760, 720, False),
    11: ('maryam', 'بس شنو سر الكحل عند المصريات القدماء؟ نشوفكم بالحلقة الجاية!', PLUM, 'left', 300, 680, False),
}
BUB = {k: bubble(v[1], v[2], tail=v[3], mystic=v[6]) for k, v in LINES.items()}
HOLD = 0.6


def _sched():
    room = []; t = 0.8
    for n in (1, 2, 3):
        room.append((n, t)); t += DUR[n] + 0.5
    room_dur = t + 0.5
    mir = []; t = 2.0
    for n, gap in ((4, 0.5), (5, 0.9), (6, 0.0)):
        mir.append((n, t)); t += DUR[n] + gap
    mir_dur = t + 1.0
    por = []; t = 5.2
    for n in (7, 8):
        por.append((n, t)); t += DUR[n] + 0.5
    por_dur = t + 1.0
    end = []; t = 0.6
    for n in (9, 10, 11):
        end.append((n, t)); t += DUR[n] + 0.5
    end_dur = t + 1.6
    return {'room': (room, room_dur), 'mirror': (mir, mir_dur), 'portal': (por, por_dur), 'end': (end, end_dur)}
SCHED = _sched()

_bgc = {}
def get_bg(name):
    if name not in _bgc:
        _bgc[name] = (BG.room() if name == 'room' else BG.egypt()).convert('RGBA')
    return _bgc[name].copy()
FEET = 1800; BSZ = 340
_bodyc = {}
def _body(who, expr, headexpr, gq, wq):
    """cached body: gesture-quant gq (0..6), walk-quant wq (0..7)."""
    k = (who, expr, headexpr, gq, wq)
    if k not in _bodyc:
        arms = CB.lerp_pose('idle', 'present', 0.35 * gq / 6.0)
        _bodyc[k] = CB.body(who, expr, size=BSZ, arms=arms, walk=wq / 8.0, headexpr=headexpr)
    return _bodyc[k]


def _pose_body(who, expr, posename, headexpr):
    k = (who, expr, posename, headexpr, 'P')
    if k not in _bodyc:
        _bodyc[k] = CB.body(who, expr, size=BSZ, arms=CB.pose(posename), headexpr=headexpr)
    return _bodyc[k]


def active_speaker(sched, t):
    for (n, t0) in sched:
        if t0 <= t <= t0 + DUR[n] + 0.15:
            return LINES[n][0]
    return None


def figure(c, who, base_expr, cx, t, enter_t=0.0, enter_from=0, speaking=False, surprised=False):
    e = ease((t - enter_t) / .6) if enter_t else 1.0
    if e <= 0:
        return
    walking = enter_t and e < 1.0
    wq = int(((t - enter_t) / .6 * 4) % 8) if walking else 0
    x = cx + enter_from * (1 - e)
    if surprised:
        im = _pose_body(who, base_expr, 'both_up', base_expr)
    elif speaking:
        g = 0.5 + 0.5 * math.sin(t * 4.5); gq = int(round(g * 6))
        he = 'talk' if int(t * 6) % 2 == 0 else base_expr
        im = _body(who, base_expr, he, gq, wq if walking else 0)
    else:
        im = _body(who, base_expr, base_expr, 0, wq if walking else 0)
    bob = math.sin(t * 2 + (0 if who == 'maryam' else 1.3)) * 5
    paste(c, im, x, FEET - im.height / 2 + bob, 1, min(1, e * 1.3))


_BADGE = None
def badge(c):
    global _BADGE
    if _BADGE is None:
        lg = M.logo((255, 255, 255), 150)
        _BADGE = Image.new('RGBA', (lg.width + 40, lg.height + 28), (0, 0, 0, 0))
        ImageDraw.Draw(_BADGE).rounded_rectangle((0, 0, _BADGE.width - 1, _BADGE.height - 1), 18, fill=(PLUM[0], PLUM[1], PLUM[2], 150))
        _BADGE.alpha_composite(lg, (20, 14))
    c.alpha_composite(_BADGE, (W - _BADGE.width - 36, 44))


def show_bubbles(c, sched, t):
    return  # dialogue captions disabled (voices only)
    for (n, t0) in sched:
        d = DUR[n] + HOLD; p = t - t0
        if p < 0 or p > d:
            continue
        a = min(1, ease(p / .25), ease((d - p) / .3))
        s = 0.72 + 0.28 * spring(min(1, p / .35))
        im = BUB[n]; half = im.width * s / 2
        cxp = min(W - half - 28, max(half + 28, LINES[n][4]))
        paste(c, im, cxp, LINES[n][5], s, a)


def title_card(t, dur=0):
    c = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((-200, 400, W + 200, H - 200), fill=255)
    c = Image.composite(Image.new('RGBA', (W, H), (250, 244, 246, 255)), c, g.filter(ImageFilter.GaussianBlur(220)))
    paste(c, M.logo(PLUM, 240), W / 2, 430, 1, min(1, t * 2))
    e = ease((t - .3) / .7)
    if e > 0:
        paste(c, M.ttext(['مريم وأروى', 'أسرار عالم الجمال'], 92, PLUM, 800, gap=.1, maxw=940), W / 2, 820, 1, e)
    e2 = ease((t - .9) / .7)
    if e2 > 0:
        paste(c, M.tpill('الحلقة ١: المرآة السحرية', 50, (255, 255, 255), PLUM, w=800), W / 2, 1050, 1, e2)
    return c


def sc_room(t, dur):
    c = get_bg('room'); paste(c, BG.mirror(0.0, 320), W / 2 + 250, 560)
    spk = active_speaker(SCHED['room'][0], t)
    figure(c, 'maryam', 'smile', 330, t, 0.2, -520, speaking=spk == 'maryam')
    figure(c, 'arwa', 'smile', 750, t, 4.0, 520, speaking=spk == 'arwa')
    badge(c); show_bubbles(c, SCHED['room'][0], t); return c


def sc_mirror(t, dur):
    glow = ease((t - 0.8) / 2.2); c = get_bg('room')
    paste(c, BG.mirror(glow, 380), W / 2 + 250, 580, 1 + 0.15 * glow)
    spk = active_speaker(SCHED['mirror'][0], t); sup = t > 2.8
    figure(c, 'maryam', 'surprised' if t > 3 else 'smile', 330, t, 0, 0, speaking=spk == 'maryam', surprised=sup and spk != 'maryam')
    figure(c, 'arwa', 'wow' if t > 1.5 else 'smile', 750, t, 0, 0, speaking=spk == 'arwa', surprised=sup and spk != 'arwa')
    badge(c); show_bubbles(c, SCHED['mirror'][0], t); return c


def sc_portal(t, dur):
    c = BG.portal(t).convert('RGBA'); egy = ease((t - 3.8) / 1.8)
    if egy > 0:
        e = get_bg('end'); e.putalpha(e.getchannel('A').point(lambda v: int(v * egy))); c.alpha_composite(e)
    if egy > 0.5:
        spk = active_speaker(SCHED['portal'][0], t)
        figure(c, 'maryam', 'wow', 330, t, 4.6, -420, speaking=spk == 'maryam', surprised=spk != 'maryam')
        figure(c, 'arwa', 'surprised', 750, t, 4.8, 420, speaking=spk == 'arwa', surprised=spk != 'arwa')
        badge(c)
    show_bubbles(c, SCHED['portal'][0], t); return c


def sc_end(t, dur):
    c = get_bg('end'); spk = active_speaker(SCHED['end'][0], t)
    figure(c, 'maryam', 'think' if t < 6 else 'smile', 330, t, 0, 0, speaking=spk == 'maryam')
    figure(c, 'arwa', 'happy', 750, t, 0, 0, speaking=spk == 'arwa')
    badge(c); show_bubbles(c, SCHED['end'][0], t)
    e = ease((t - (dur - 2.2)) / 1.0)
    if e > 0:
        paste(c, M.tpill('نشوفكم بالحلقة الجاية', 46, (255, 255, 255), PLUM, w=800), W / 2, H - 120, 1, e)
    return c


SCENES = [('title', 3.5, title_card), ('room', SCHED['room'][1], sc_room),
          ('mirror', SCHED['mirror'][1], sc_mirror), ('portal', SCHED['portal'][1], sc_portal),
          ('end', SCHED['end'][1], sc_end)]


def load_mp3(path):
    wav = path + '.dec.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '2', wav], check=True)
    from scipy.io import wavfile
    _, d = wavfile.read(wav); os.remove(wav)
    if d.dtype == np.int16:
        d = d.astype(np.float32) / 32768.0
    if d.ndim == 1:
        d = np.stack([d, d], 1)
    return d


def reverb(x):
    y = x.copy()
    for dly, g in ((0.11, 0.5), (0.23, 0.32), (0.37, 0.18)):
        d = int(dly * SR)
        if d < len(x):
            y[d:] += g * x[:-d]
    return y / max(1.0, np.abs(y).max())


def build_audio(path, total, starts):
    N = int(total * SR); t = np.arange(N) / SR
    music = np.zeros(N)
    for f in (196.0, 246.94, 329.63):
        music += 0.05 * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t))
    for s in starts[:-1]:
        i0 = int(s * SR); L = min(N - i0, int(SR)); tt = np.arange(L) / SR
        music[i0:i0 + L] += 0.07 * np.exp(-tt / .5) * np.sin(2 * np.pi * 880 * tt)
    stereo = np.stack([music, np.roll(music, 400)], 1)

    def place(buf, ts):
        i0 = int(ts * SR); L = min(N - i0, buf.shape[0])
        if L > 0:
            stereo[i0:i0 + L] += buf[:L]
    # sparkle at mirror glow
    L = int(SR * 2.2); tt = np.arange(L) / SR; spk = np.zeros(L)
    for k, f in enumerate([1200, 1600, 2000, 2500]):
        a = int(k * 0.18 * SR); spk[a:] += 0.1 * np.exp(-(tt[:L - a]) / .4) * np.sin(2 * np.pi * f * tt[:L - a])
    place(np.stack([spk, spk], 1), starts[2] + 0.6)
    # whoosh at portal
    Lw = int(SR * 1.6); tw = np.arange(Lw) / SR; env = np.sin(np.pi * tw / (Lw / SR)) ** 2
    sweep = np.cumsum(200 + 1600 * tw / (Lw / SR)) / SR
    wh = 0.16 * env * (np.random.RandomState(2).randn(Lw) * 0.3 + np.sin(2 * np.pi * sweep))
    place(np.stack([wh, wh], 1), starts[3] + 0.2)
    # voices
    scene_start = {'room': starts[1], 'mirror': starts[2], 'portal': starts[3], 'end': starts[4]}
    for scene, (sched, _d) in SCHED.items():
        for (n, t0) in sched:
            clip = load_mp3(f'{VO}/L{n}.mp3')
            if LINES[n][6]:
                clip = reverb(clip)
            place(clip, scene_start[scene] + t0)
    fade = np.minimum(1, np.minimum(t / .4, (total - t) / 1.0))[:, None]; stereo *= fade
    stereo = stereo / max(1e-6, np.abs(stereo).max()) * 0.95
    from scipy.io import wavfile
    wavfile.write(path, SR, (stereo * 32767).astype(np.int16))


def main(out):
    tmp = out + '_p'; os.makedirs(tmp, exist_ok=True); lst = []
    durs = [d for _, d, _ in SCENES]; starts = list(np.cumsum([0] + durs)); total = float(starts[-1])
    for si, (name, dur, fn) in enumerate(SCENES):
        f = f'{tmp}/s{si}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', f + '.t.mp4'], stdin=subprocess.PIPE)
        for fi in range(round(dur * FPS)):
            ff.stdin.write(fn(fi / FPS, dur).convert('RGB').tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.replace(f + '.t.mp4', f); lst.append(f); print('scene', name, 'ok')
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in lst))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', f'{tmp}/silent.mp4'], check=True)
    build_audio(f'{tmp}/a.wav', total, starts)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/silent.mp4', '-i', f'{tmp}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    sc_mirror(4.0, SCHED['mirror'][1]).convert('RGB').save(out.replace('.mp4', '_cover.jpg'), quality=92)
    subprocess.run(['rm', '-rf', tmp]); print('EP1 voiced ok', out, round(total, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1])
