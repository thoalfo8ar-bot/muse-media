// MUSE product picker — run in the BUILT-IN BROWSER on a https://www.musestore.beauty/ tab (javascript_tool).
// The workspace shell cannot reach musestore.beauty, so the catalogue is read here and only a compact JSON comes back.
// Edit the CONFIG line before running: cats = Arabic section names from llms-full.txt, n = candidates per category,
// exclude = product ids already used (from used_muse.txt), seed = date string.
// Returns [{id, url, cat, name, brand, price, was, about, images[]}] — in-stock only, price as shown on the site today.
(async () => {
  const CONFIG = {cats: ['العناية بالبشرة', 'مكياج الشفاه'], n: 4, exclude: [], seed: '2026-12-10'};
  let s = [...CONFIG.seed].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
  const rnd = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
  const t = await (await fetch('/llms-full.txt')).text();
  const out = [];
  for (const sec of t.split('\n## ').slice(1)) {
    const lines = sec.split('\n'), cat = lines[0].trim();
    if (!CONFIG.cats.includes(cat)) continue;
    let items = lines.filter(l => l.startsWith('- [') && l.includes('in stock')).map(l => {
      const m = l.match(/^- \[(.+?)\]\((https:\/\/www\.musestore\.beauty\/product\/[^)]+-(\d+))\):\s*(.*)$/);
      if (!m) return null;
      const rest = m[4], pr = rest.match(/([\d,]+) IQD/), was = rest.match(/was ([\d,]+) IQD/);
      const brand = rest.includes(' · ') && !/^[\d,]+ IQD/.test(rest) ? rest.split(' · ')[0] : '';
      return {id: +m[3], url: m[2], cat, name: m[1], brand, price: pr ? pr[1] : '', was: was ? was[1] : ''};
    }).filter(x => x && !CONFIG.exclude.includes(x.id));
    for (let i = items.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [items[i], items[j]] = [items[j], items[i]]; }
    for (const it of items.slice(0, CONFIG.n)) {
      try {
        const d = new DOMParser().parseFromString(await (await fetch(it.url)).text(), 'text/html');
        let p = null;
        d.querySelectorAll('script[type="application/ld+json"]').forEach(sc => { try { const j = JSON.parse(sc.textContent); (j['@graph'] || [j]).forEach(x => { if (String(x['@type']).includes('Product')) p = x; }); } catch (e) {} });
        if (!p) continue;
        it.about = (p.description || '').replace(/\n+/g, ' ').slice(0, 700);
        it.images = [].concat(p.image || []).slice(0, 3);
        if (!it.brand && p.brand) it.brand = p.brand.name || '';
        if (it.about.length > 40) out.push(it);
      } catch (e) {}
    }
  }
  return JSON.stringify(out);
})()
