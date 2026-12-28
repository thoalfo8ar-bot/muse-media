#!/usr/bin/env python3
"""QA a product cut-out: flags leftover white halo / weak alpha / tiny subject.
usage: python3 cutcheck.py img1.png [img2.png ...]   (nonzero exit if any fails)"""
import sys, numpy as np
from PIL import Image
import muse as M


def check(path):
    cut = M.cut_ai(path, 600, 650)
    a = np.asarray(cut.getchannel('A'))
    rgb = np.asarray(cut.convert('RGB'))
    cover = (a > 20).mean()
    # halo: opaque pixels that are near-white (leftover background)
    opaque = a > 160
    whiteish = (rgb.min(2) > 235) & (rgb.max(2) - rgb.min(2) < 16)
    halo = (opaque & whiteish).sum() / max(1, opaque.sum())
    # edge softness: fraction of partial alpha (healthy antialiasing, not a hard box)
    edge = ((a > 10) & (a < 245)).sum() / max(1, (a > 10).sum())
    ok = cover > 0.06 and halo < 0.06 and edge > 0.002
    print(f'{"OK " if ok else "BAD"} {path}  cover={cover:.3f} halo={halo:.3f} edge={edge:.3f}')
    return ok


if __name__ == '__main__':
    bad = [p for p in sys.argv[1:] if not check(p)]
    sys.exit(1 if bad else 0)
