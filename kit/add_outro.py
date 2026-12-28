#!/usr/bin/env python3
"""Append a short MUSE logo outro to a reel. usage: python3 add_outro.py in.mp4 out.mp4
Outro: plum gradient, MUSE logo fade-in + app link; matches 1080x1920/30fps/yuv420p so it concats clean."""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import muse as M
import adkit as K

W, H, FPS, DUR = 1080, 1920, 30, 1.6
ease = lambda x: 1 - (1 - max(0., min(1., x))) ** 3


def bg_dark():
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(M.PLUM, float) * (1 - a) + np.array(M.PLUM_D, float) * a).repeat(W, axis=1).astype(np.uint8)
    c = Image.fromarray(arr, 'RGB').convert('RGBA')
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((140, 600, W - 140, 1320), fill=70)
    c.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [g.filter(ImageFilter.GaussianBlur(200))]))
    ImageDraw.Draw(c).rounded_rectangle((40, 40, W - 40, H - 40), 28, outline=M.ROSE + (90,), width=2)
    return c


def main(src, out):
    BG = bg_dark()
    lg = M.logo(M.WHITE, 360)
    link = M.tline('musestore.beauty/app', 34, M.PINK, 600)
    tmp = out + '_outro.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', tmp], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS; c = BG.copy()
        e = ease(min(1, t * 2.2))
        K.paste(c, lg, W / 2, H / 2 - 40, 0.92 + 0.08 * e, e)
        K.paste(c, link, W / 2, H / 2 + 150, 1, max(0, min(1, (t - 0.4) * 3)))
        ff.stdin.write(c.convert('RGB').tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    lst = out + '_list.txt'
    open(lst, 'w').write(f"file '{os.path.abspath(src)}'\nfile '{os.path.abspath(tmp)}'\n")
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
    if r.returncode != 0:  # fallback: re-encode concat
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', out], check=True)
    os.remove(tmp); os.remove(lst)
    print('outro ok', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
