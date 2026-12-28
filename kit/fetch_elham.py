#!/usr/bin/env python3
"""Fetch Elham (art-inspiration) products from llms-full.txt -> ld+json -> image.
usage: python3 fetch_elham.py N seed out.json  (excludes ids in state/used_elham.txt)"""
import sys, os, re, json, subprocess, random

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'img'); os.makedirs(IMG, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
CATS = ['مكياج الشفاه', 'العناية بالبشرة', 'مكياج الوجه', 'مكياج العيون', 'العناية بالشعر', 'واقي شمس']


def get(url):
    return subprocess.run(['curl', '-s', '-m', '30', '-A', UA, url], capture_output=True, text=True).stdout


def dl(url, path):
    subprocess.run(['curl', '-s', '-m', '40', '-A', UA, '-o', path, url], check=False)
    return os.path.exists(path) and os.path.getsize(path) > 1500


def main(n, seed, outp):
    used = set()
    uf = os.path.join(HERE, 'state', 'used_elham.txt')
    if os.path.exists(uf):
        used = set(x.strip() for x in open(uf) if x.strip())
    txt = get('https://art-inspiration.com/llms-full.txt')
    cand = []
    for sec in txt.split('\n## ')[1:]:
        lines = sec.split('\n'); cat = lines[0].strip()
        if cat not in CATS:
            continue
        for l in lines:
            m = re.match(r'^- \[(.+?)\]\((https://art-inspiration\.com/product/[^)]+-(\d+))\)(?::\s*(.*))?$', l)
            if not m:
                continue
            pid = m.group(3)
            if pid in used:
                continue
            cand.append(dict(id=pid, name=m.group(1), url=m.group(2), brand=(m.group(4) or '').strip(), cat=cat))
    random.Random(seed).shuffle(cand)
    out = []
    for c in cand:
        if len(out) >= n:
            break
        h = get(c['url'])
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
        prod = None
        for b in blocks:
            try:
                j = json.loads(b)
                for x in (j.get('@graph', [j]) if isinstance(j, dict) else [j]):
                    if 'Product' in str(x.get('@type', '')):
                        prod = x
            except Exception:
                pass
        if not prod:
            continue
        imgs = prod.get('image'); imgs = imgs if isinstance(imgs, list) else [imgs] if imgs else []
        if not imgs:
            continue
        p = os.path.join(IMG, f"e_{c['id']}.jpg")
        if not dl(imgs[0], p):
            continue
        about = re.sub(r'\s+', ' ', prod.get('description') or '').strip()
        br = c['brand'] or ((prod.get('brand') or {}).get('name', '') if isinstance(prod.get('brand'), dict) else '')
        out.append(dict(id=c['id'], name=c['name'], brand=br, cat=c['cat'], about=about[:600], img=p, url=c['url']))
    json.dump(out, open(outp, 'w'), ensure_ascii=False, indent=1)
    print(f'elham: {len(out)} products ->', outp)
    for o in out:
        print(' ', o['id'], o['brand'], '|', o['name'][:40])


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3])
