#!/usr/bin/env python3
"""Episode 2 — مصر القديمة: سر الكحل (Maryam & Arwa), VOICED (Iraqi). ~1080x1920.
Timeline driven by per-line VO durations. NO on-screen captions (voices only).
usage: python3 ep2.py out.mp4   (needs out/vo_ep2/L1..L12.mp3)"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M
import character as CH
import char_body as CB
import scenes_bg as BG
import egypt2_bg as EG

W, H, FPS, SR = 1080, 1920, 30, 44100
PLUM = M.PLUM; TEAL = (36, 112, 117); INK = (40, 20, 30); GOLD = (170, 120, 40)
VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/vo_ep2')
ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
def spring(t):
    t = max(0., min(1., t)); return 1 - math.exp(-6 * t) * math.cos(8.5 * t)


def _dur(n):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'default=nw=1:nk=1', f'{VO}/L{n}.mp3'], capture_output=True, text=True)
    return float(out.stdout.strip())
DUR = {n: _dur(n) for n in range(1, 13)}

# lineid -> speaker  (mystic = ethereal narrator, no on-screen figure speaking)
SPK = {1: 'maryam', 2: 'arwa', 3: 'maryam', 4: 'arwa', 5: 'maryam', 6: 'arwa',
       7: 'mystic', 8: 'maryam', 9: 'arwa', 10: 'maryam', 11: 'arwa', 12: 'maryam'}


def paste(c, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def _sched():
    arr = []; t = 0.7
    for n in (1, 2, 3):
        arr.append((n, t)); t += DUR[n] + 0.5
    arr_dur = t + 0.6
    exp = []; t = 0.6
    for n in (4, 5, 6):
        exp.append((n, t)); t += DUR[n] + 0.5
    exp_dur = t + 0.6
    rev = []; t = 1.2
    for n, gap in ((7, 0.6), (8, 0.4), (9, 0.0)):
        rev.append((n, t)); t += DUR[n] + gap
    rev_dur = t + 0.8
    end = []; t = 0.6
    for n in (10, 11, 12):
        end.append((n, t)); t += DUR[n] + 0.5
    end_dur = t + 1.8
    return {'arrive': (arr, arr_dur), 'explain': (exp, exp_dur), 'reveal': (rev, rev_dur), 'end': (end, end_dur)}
SCHED = _sched()

_bgc = {}
def egy():
    if 'egy' not in _bgc:
        _bgc['egy'] = EG.egypt2().convert('RGBA')
    return _bgc['egy'].copy()

FEET = 1800; BSZ = 340
_bodyc = {}
def _body(who, expr, headexpr, gq, wq):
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
            return SPK[n]
    return None


def figure(c, who, base_expr, cx, t, enter_t=0.0, enter_from=0, speaking=False, surprised=False, pose=None):
    e = ease((t - enter_t) / .6) if enter_t else 1.0
    if e <= 0:
        return
    walking = enter_t and e < 1.0
    wq = int(((t - enter_t) / .6 * 4) % 8) if walking else 0
    x = cx + enter_from * (1 - e)
    if pose:
        im = _pose_body(who, base_expr, pose, base_expr)
    elif surprised:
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


# Eye-of-Horus location on the stela (see egypt2_bg.stela): panel px=330,pw=440; eye at px+pw/2-20, py+250
EYE_CX, EYE_CY = 330 + 440 / 2 - 20, 150 + 250


def eye_glow(c, g):
    """Golden magical glow over the Eye of Horus on the stela. g = 0..1."""
    if g <= 0:
        return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(7, 0, -1):
        r = int((60 + k * 26) * (0.7 + 0.5 * g))
        a = int(26 * g * (k / 7))
        d.ellipse((EYE_CX - r, EYE_CY - r * 0.8, EYE_CX + r, EYE_CY + r * 0.8), fill=(255, 226, 120, a))
    ov = ov.filter(ImageFilter.GaussianBlur(10))
    # sparkles
    import random
    rnd = random.Random(7)
    d2 = ImageDraw.Draw(ov)
    if g > 0.35:
        for _ in range(12):
            sx = EYE_CX + rnd.uniform(-220, 220); sy = EYE_CY + rnd.uniform(-170, 170)
            r = rnd.uniform(4, 11) * g
            d2.polygon([(sx, sy - r), (sx + r * 0.3, sy), (sx, sy + r), (sx - r * 0.3, sy)], fill=(255, 248, 210, int(230 * g)))
    c.alpha_composite(ov)


def title_card(t, dur=0):
    c = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    gmask = Image.new('L', (W, H), 0); ImageDraw.Draw(gmask).ellipse((-200, 400, W + 200, H - 200), fill=255)
    c = Image.composite(Image.new('RGBA', (W, H), (250, 244, 246, 255)), c, gmask.filter(ImageFilter.GaussianBlur(220)))
    paste(c, M.logo(PLUM, 240), W / 2, 430, 1, min(1, t * 2))
    e = ease((t - .3) / .7)
    if e > 0:
        paste(c, M.ttext(['مريم وأروى', 'أسرار عالم الجمال'], 92, PLUM, 800, gap=.1, maxw=940), W / 2, 820, 1, e)
    e2 = ease((t - .9) / .7)
    if e2 > 0:
        paste(c, M.tpill('الحلقة ٢: سر الكحل', 50, (255, 255, 255), PLUM, w=800), W / 2, 1050, 1, e2)
    return c


def sc_arrive(t, dur):
    c = egy()
    spk = active_speaker(SCHED['arrive'][0], t)
    # maryam points at the stela during L3
    m_pose = 'point_r' if (SCHED['arrive'][0][2][1] <= t <= SCHED['arrive'][0][2][1] + DUR[3]) else None
    figure(c, 'maryam', 'wow', 330, t, 0.2, -520, speaking=spk == 'maryam', pose=m_pose)
    figure(c, 'arwa', 'smile', 750, t, 0.4, 520, speaking=spk == 'arwa')
    badge(c); return c


def sc_explain(t, dur):
    c = egy()
    spk = active_speaker(SCHED['explain'][0], t)
    a_pose = 'present' if spk == 'arwa' else None
    figure(c, 'maryam', 'think' if spk != 'maryam' else 'smile', 330, t, 0, 0, speaking=spk == 'maryam')
    figure(c, 'arwa', 'smile', 750, t, 0, 0, speaking=spk == 'arwa', pose=a_pose)
    badge(c); return c


def sc_reveal(t, dur):
    c = egy()
    # glow ramps up during the mystic line (L7 starts at rev[0][1])
    t7 = SCHED['reveal'][0][0][1]
    g = ease((t - t7) / 1.2) * max(0.0, 1 - max(0.0, (t - (t7 + DUR[7] + 1.2)) / 1.5))
    g = max(0.0, min(1.0, g))
    eye_glow(c, g)
    spk = active_speaker(SCHED['reveal'][0], t)
    sup = (t7 <= t <= t7 + DUR[7] + 0.3)  # both look up/surprised while the voice speaks
    figure(c, 'maryam', 'surprised' if sup else 'wow', 330, t, 0, 0, speaking=spk == 'maryam', surprised=sup and spk != 'maryam')
    figure(c, 'arwa', 'wow', 750, t, 0, 0, speaking=spk == 'arwa', surprised=sup and spk != 'arwa')
    badge(c); return c


def sc_end(t, dur):
    c = egy()
    spk = active_speaker(SCHED['end'][0], t)
    figure(c, 'maryam', 'happy' if t < DUR[10] + 2 else 'smile', 330, t, 0, 0, speaking=spk == 'maryam')
    figure(c, 'arwa', 'happy', 750, t, 0, 0, speaking=spk == 'arwa')
    badge(c)
    e = ease((t - (dur - 2.4)) / 1.0)
    if e > 0:
        paste(c, M.tpill('نشوفكم بالحلقة الجاية', 46, (255, 255, 255), PLUM, w=800), W / 2, H - 120, 1, e)
    return c


SCENES = [('title', 3.5, title_card), ('arrive', SCHED['arrive'][1], sc_arrive),
          ('explain', SCHED['explain'][1], sc_explain), ('reveal', SCHED['reveal'][1], sc_reveal),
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
    # warm music bed (Egyptian-ish minor-ish drone)
    music = np.zeros(N)
    for f in (174.61, 220.0, 293.66):
        music += 0.045 * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
    # soft hand-drum pulse
    beat = (np.sin(2 * np.pi * 2.0 * t) > 0.9).astype(float)
    drum = np.zeros(N)
    idx = np.where(np.diff(beat) > 0)[0]
    for i in idx:
        L = min(N - i, int(0.12 * SR)); tt = np.arange(L) / SR
        drum[i:i + L] += 0.12 * np.exp(-tt / 0.05) * np.sin(2 * np.pi * 90 * tt)
    music += drum
    stereo = np.stack([music, np.roll(music, 400)], 1)

    def place(buf, ts):
        i0 = int(ts * SR); L = min(N - i0, buf.shape[0])
        if L > 0:
            stereo[i0:i0 + L] += buf[:L]

    scene_start = {'arrive': starts[1], 'explain': starts[2], 'reveal': starts[3], 'end': starts[4]}
    # whoosh/shimmer when the Eye of Horus glows (reveal, mystic line)
    rev_t = scene_start['reveal'] + SCHED['reveal'][0][0][1]
    Lk = int(SR * 2.4); tk = np.arange(Lk) / SR; spk = np.zeros(Lk)
    for k, f in enumerate([1000, 1400, 1800, 2300, 2800]):
        a = int(k * 0.16 * SR); spk[a:] += 0.09 * np.exp(-(tk[:Lk - a]) / .5) * np.sin(2 * np.pi * f * tk[:Lk - a])
    place(np.stack([spk, spk], 1), rev_t - 0.3)
    # gentle whoosh into arrive
    Lw = int(SR * 1.2); tw = np.arange(Lw) / SR; env = np.sin(np.pi * tw / (Lw / SR)) ** 2
    sweep = np.cumsum(180 + 1200 * tw / (Lw / SR)) / SR
    wh = 0.12 * env * (np.random.RandomState(2).randn(Lw) * 0.3 + np.sin(2 * np.pi * sweep))
    place(np.stack([wh, wh], 1), starts[1] - 0.4)

    # voices
    for scene, (sched, _d) in SCHED.items():
        for (n, t0) in sched:
            clip = load_mp3(f'{VO}/L{n}.mp3')
            if SPK[n] == 'mystic':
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
        ff.stdin.close(); assert ff.wait() == 0; os.replace(f + '.t.mp4', f); lst.append(f); print('scene', name, 'ok', round(dur, 1))
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in lst))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', f'{tmp}/silent.mp4'], check=True)
    build_audio(f'{tmp}/a.wav', total, starts)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/silent.mp4', '-i', f'{tmp}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    sc_reveal(SCHED['reveal'][0][0][1] + 0.8, SCHED['reveal'][1]).convert('RGB').save(out.replace('.mp4', '_cover.jpg'), quality=92)
    subprocess.run(['rm', '-rf', tmp]); print('EP2 voiced ok', out, round(total, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1])
