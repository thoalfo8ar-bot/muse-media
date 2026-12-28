#!/usr/bin/env python3
"""adkit — paste helper + app-store pills + Elham product fetch (rebuilt 2026-12-28)."""
import os, sys, json, subprocess, hashlib, re
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'img')


def paste(canvas, img, cx, cy, scale=1.0, alpha=1.0, rot=0):
    """Paste img centred at (cx,cy) onto an RGBA canvas, with optional scale/alpha/rotation."""
    im = img
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1.0:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def store_pill(name, bg=(255, 255, 255, 30)):
    import muse as M
    t = M.tline(name, 26, M.WHITE, 600)
    px, py = 30, 16
    W_ = t.width + px * 2; H_ = t.height + py * 2
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, W_ - 1, H_ - 1), H_ // 2, fill=bg, outline=(255, 255, 255, 90), width=2)
    im.alpha_composite(t, ((W_ - t.width) // 2, (H_ - t.height) // 2))
    return im


# ---------- Elham / Art Inspiration product fetch ----------
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
API = 'https://art-inspiration.com'


def _get(url):
    try:
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', UA, url], capture_output=True, text=True)
        return r.stdout
    except Exception:
        return ''


def _dl(url, path):
    subprocess.run(['curl', '-s', '-m', '40', '-A', UA, '-o', path, url], check=False)
    return os.path.exists(path) and os.path.getsize(path) > 500


def products(n=3, seed=0, exclude=()):
    """Fetch n Elham products: returns list of {id,name,brand,price,img(local path),url}.
    Tries the storefront product API; downloads images to kit/img/."""
    os.makedirs(IMG, exist_ok=True)
    exclude = set(str(x) for x in exclude)
    out = []
    # storefront 2 = Elham on Awtad
    raw = _get(f'{API}/api/products?limit=60') or _get(f'{API}/products.json?limit=60')
    items = []
    try:
        j = json.loads(raw)
        items = j.get('products') or j.get('data') or (j if isinstance(j, list) else [])
    except Exception:
        items = []
    import random
    rnd = random.Random(seed)
    rnd.shuffle(items)
    for it in items:
        pid = str(it.get('id') or it.get('product_id') or '')
        if not pid or pid in exclude:
            continue
        img_url = (it.get('image') or it.get('thumbnail') or (it.get('images') or [{}])[0].get('src', '')
                   if it.get('images') else it.get('image'))
        if not img_url:
            continue
        p = os.path.join(IMG, f'e_{pid}.png')
        if not _dl(img_url, p):
            continue
        out.append(dict(id=pid, name=it.get('name') or it.get('title') or '',
                        brand=(it.get('brand') or {}).get('name', '') if isinstance(it.get('brand'), dict) else (it.get('brand') or ''),
                        price=it.get('price'), img=p, url=f"{API}/product/{pid}"))
        if len(out) >= n:
            break
    return out


def product_info(pid):
    raw = _get(f'{API}/api/products/{pid}')
    try:
        return json.loads(raw)
    except Exception:
        return {}
